import pg from "pg";
import { randomUUID } from "node:crypto";
import type { Job } from "./queue.ts";

export type Claimed = Job & { attempts: number };
export type Options = {
  leaseMs: number;       // how long a claim lasts before another worker may take the job
  heartbeat: boolean;    // push the lease forward while the job runs
  maxAttempts: number;   // after this many failures, stop retrying: status 'failed'
  baseDelayMs: number;   // the wait after the first failure; it doubles after each one
  pollMs: number;        // how long to wait before looking again when there's nothing to do
};
const sleep = (ms: number) => new Promise((z) => setTimeout(z, ms));

// The wait before trying again after attempt `attempt` failed: 1, 2, 4, 8 … times the base.
export const backoffMs = (attempt: number, baseMs: number) => baseMs * 2 ** (attempt - 1);

export class Worker {
  id = randomUUID();
  lost = 0;              // jobs this worker finished after its lease ran out and another worker took them
  db: pg.Pool;
  handle: (job: Claimed) => Promise<void>;
  o: Options;
  private stopping = false;
  private loop: Promise<void> = Promise.resolve();
  constructor(db: pg.Pool, handle: (job: Claimed) => Promise<void>, o: Options) {
    this.db = db;
    this.handle = handle;
    this.o = o;
  }

  // Take a job that is waiting and due, or a running one whose lease has run out: its worker crashed or hung.
  // Every claim counts as an attempt, and the lease says until when this worker owns the job.
  async claim(): Promise<Claimed | null> {
    const { rows } = await this.db.query(`
      UPDATE jobs SET status = 'running', attempts = attempts + 1, locked_by = $1,
                      locked_until = now() + $2 * interval '1 millisecond'
      WHERE id = (SELECT id FROM jobs
                  WHERE (status = 'queued' AND run_at <= now()) OR (status = 'running' AND locked_until < now())
                  ORDER BY id LIMIT 1 FOR UPDATE SKIP LOCKED)
      RETURNING id, kind, payload, attempts`, [this.id, this.o.leaseMs]);
    return rows[0] ?? null;
  }

  // Claim one job and do it. Returns false if there was nothing to do.
  async runOne(): Promise<boolean> {
    const job = await this.claim();
    if (!job) return false;
    // A third of the way through each lease, push it forward, so a slow job isn't mistaken for a dead one.
    const beat = this.o.heartbeat ? setInterval(() => this.extend(job.id), this.o.leaseMs / 3) : null;
    try {
      await this.handle(job);
      await this.finish(job.id, "done", null, 0);
    } catch (e) {
      const error = (e as Error).message;
      if (job.attempts >= this.o.maxAttempts) await this.finish(job.id, "failed", error, 0);
      else await this.finish(job.id, "queued", error, backoffMs(job.attempts, this.o.baseDelayMs));
    } finally {
      if (beat) clearInterval(beat);
    }
    return true;
  }

  // Only the worker that holds the lease may change the job. If the lease ran out and another worker
  // took the job, this matches no row: the job is the other worker's now.
  // A job that succeeds keeps its last error, so you can still see why it needed more than one attempt.
  private async finish(id: string, status: string, error: string | null, delayMs: number) {
    const r = await this.db.query(`
      UPDATE jobs SET status = $3, last_error = coalesce($4, last_error), locked_by = NULL, locked_until = NULL,
                      run_at = now() + $5 * interval '1 millisecond'
      WHERE id = $1 AND locked_by = $2`, [id, this.id, status, error, delayMs]);
    if (r.rowCount === 0) this.lost++;
  }

  private extend(id: string) {
    this.db.query("UPDATE jobs SET locked_until = now() + $3 * interval '1 millisecond' WHERE id = $1 AND locked_by = $2",
      [id, this.id, this.o.leaseMs]).catch(() => {}); // a missed beat only shortens the lease
  }

  // Keep working until stop(). When there's nothing to do, wait pollMs and look again.
  start() {
    this.loop = (async () => {
      while (!this.stopping) if (!(await this.runOne())) await sleep(this.o.pollMs);
    })();
  }

  // Stop taking jobs, let the one in hand finish, then resolve. Call it when the process gets SIGTERM.
  async stop() {
    this.stopping = true;
    await this.loop;
  }
}
