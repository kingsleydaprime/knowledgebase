import pg from "pg";

export type Job = { id: string; kind: string; payload: any };
type Claim = (db: pg.Pool) => Promise<Job | null>;

// Adding a job is one INSERT. Pass a transaction's client to add it in the same transaction as the order,
// so an order that rolls back leaves no job behind.
export async function enqueue(db: pg.Pool | pg.PoolClient, kind: string, payload: object): Promise<string> {
  const { rows } = await db.query("INSERT INTO jobs (kind, payload) VALUES ($1, $2) RETURNING id", [kind, payload]);
  return rows[0].id;
}

// The wrong way: find a queued job, and mark it done only after doing it.
// Until then, every other worker that looks finds the same job.
export const claimNaive: Claim = async (db) => {
  const { rows } = await db.query(
    "SELECT id, kind, payload FROM jobs WHERE status = 'queued' ORDER BY id LIMIT 1");
  return rows[0] ?? null;
};

// The right way: pick a queued job and mark it running in one statement.
// FOR UPDATE locks the row it picks; SKIP LOCKED makes other workers pass over locked rows
// instead of waiting for them, so at the same moment each worker gets a different job.
export const claim: Claim = async (db) => {
  const { rows } = await db.query(`
    UPDATE jobs SET status = 'running'
    WHERE id = (SELECT id FROM jobs WHERE status = 'queued' ORDER BY id LIMIT 1 FOR UPDATE SKIP LOCKED)
    RETURNING id, kind, payload`);
  return rows[0] ?? null;
};

// A worker: claim a job, do it, mark it done, and repeat until no job is left. Returns how many it did.
export async function work(db: pg.Pool, handle: (job: Job) => Promise<void>, take: Claim = claim) {
  let done = 0;
  for (let job = await take(db); job; job = await take(db)) {
    await handle(job);
    await db.query("UPDATE jobs SET status = 'done' WHERE id = $1", [job.id]);
    done++;
  }
  return done;
}
