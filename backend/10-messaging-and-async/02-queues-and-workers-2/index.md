---
id: 56be9554-48ab-4d1c-820a-693c66541798
---

# Queues and Workers 2: Crashes, Retries and Shutting Down

**A worker can die holding a job, a job can fail, and a server can be told to stop mid-job; a reliable queue survives all three.**

## What goes wrong with jobs
<!-- bite: 027bdc8f-c651-4c39-80bb-8910a2c5a00f -->

[[backend/10-messaging-and-async/01-queues-and-workers-1/index|Queues and Workers 1]] built a job table that four workers share without doing any job twice. Every job there succeeded. Real jobs don't always.

Three things go wrong. A worker's process dies while it holds a job, and the job stays `running` with nobody working on it. A job fails because the SMS provider is down, and it should be tried again later, but not straight away and not for ever. And every deploy stops the workers, which shouldn't leave half-done jobs behind.

This lesson fixes all three with five new columns and one worker class: a **lease** that runs out, so a dead worker's job goes back to the others; **retries** that wait longer each time, then give up; and a **stop** that finishes the job in hand first.

## Before you start
<!-- bite: 0d01e82a-44cc-493b-8f98-dc264d9e7e60 -->

You should have finished [[backend/10-messaging-and-async/01-queues-and-workers-1/index|Queues and Workers 1]]: `jobs/` has `jobs.sql`, `sms.ts` and `queue.ts`, with `claim` using `SKIP LOCKED`.

After this lesson you will be able to:

1. Give each claim a lease, so a crashed worker's job is picked up by another.
2. Keep a slow job's lease alive with a heartbeat.
3. Retry a failed job with exponential backoff, and stop after a set number of attempts.
4. Stop a worker without leaving jobs `running`.
5. Explain why a job can still run twice, and what the handler must do about it.

## Where we stopped
<!-- bite: 06a0cb9e-8484-4476-9423-766b0a59a802 -->

`jobs/queue.ts` claims a job by setting it to `running`. Nothing ever sets it back. Today we add `jobs-2.sql`, which gives the table what it needs to recover, and `worker.ts`, a `Worker` class that replaces [[backend/10-messaging-and-async/01-queues-and-workers-1/index|lesson 01]]'s `work` loop.

## Think of it like this
<!-- bite: 82bb6d05-bd65-45bd-9d5c-6f38bf77214e -->

Mama Put's cousins sometimes wander off halfway through sending a text. A line in the notebook with a cousin's name next to it then stays untouched all afternoon.

So the rule changes: next to your name, write the time, and you own the line for 5 minutes only. If you're still busy, cross out the time and write a new one. Anyone who sees a time that has passed may take the line.

When the phone booth is broken, a cousin writes "try again at 1:05" next to the line, then "1:15", then "1:35", waiting longer each time. After five tries, the line gets a red mark, and Mama Put looks at it herself.

**Where the picture stops working.** A cousin who wandered off might come back and send the text anyway, after someone else already did. Workers do this too. The lease makes stuck jobs move on; it can't stop a slow worker from finishing late.

## Terms used in this lesson
<!-- bite: 0aecb508-51dd-4696-a29f-01911a71524b -->

1. **Lease**: This is a claim that lasts only until a set time. After that, another worker may take the job.
2. **Heartbeat**: This is a worker pushing its lease forward while it's still working, so a slow job isn't mistaken for a dead one.
3. **At-least-once**: This is the promise that every job runs, perhaps more than once. A queue with leases gives this, not exactly-once.
4. **Exponential backoff**: This is waiting longer after each failure, here 100, 200, then 400 ms, so a struggling service isn't hammered.
5. **Graceful shutdown**: This is a worker stopping on request by taking no new jobs and finishing the one in hand.
6. **SIGTERM**: This is the signal the operating system, Docker or Kubernetes sends a process to ask it to stop. A forced kill, which can't be caught, comes later if it doesn't.

## Step 1: a job stuck for ever
<!-- bite: b4edcb2d-6237-44dc-9bb3-12a674d3e205 -->

With [[backend/10-messaging-and-async/01-queues-and-workers-1/index|lesson 01]]'s `queue.ts`, add one job, call `claim(db)` once and do nothing else, as if the worker died right after claiming. Wait 400 ms and call `claim(db)` again.

<details><summary>What you should see</summary>

`null`, and the job's status is still `running`. `claim` only takes `queued` jobs, and nothing will ever set this one back. The customer never gets their text, and nothing anywhere says so.

</details>

**Done when** you've seen a job stuck in `running`.

## Step 2: what the table needs
<!-- bite: a1f446ec-8204-471b-bd2e-439982ea1ee4 -->

Create `jobs-2.sql`, which adds five columns to [[backend/10-messaging-and-async/01-queues-and-workers-1/index|lesson 01]]'s table:

```sql
-- Lesson 01's jobs table, plus what a worker needs to survive crashes and failures.
ALTER TABLE jobs
  ADD COLUMN attempts     int         NOT NULL DEFAULT 0,      -- how many times a worker has claimed it
  ADD COLUMN run_at       timestamptz NOT NULL DEFAULT now(),  -- not before this: how a retry waits
  ADD COLUMN locked_by    text,                                -- the worker that holds it now
  ADD COLUMN locked_until timestamptz,                         -- its lease: after this, another worker may take it
  ADD COLUMN last_error   text;
DROP INDEX jobs_queued;
CREATE INDEX jobs_waiting ON jobs (run_at) WHERE status = 'queued';
CREATE INDEX jobs_leased ON jobs (locked_until) WHERE status = 'running';
```

A claim now looks for two kinds of row: queued jobs that are due, and running jobs whose lease has passed. Each has its own small index.

**Done when** the table has the five columns.

## Step 3: the worker
<!-- bite: 4a1178c3-a15b-49cf-95a4-52fc63001968 -->

Create `worker.ts`:

```ts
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
```

## Step 3: what each part does
<!-- bite: 91fc9210-6795-4e82-a88a-f32bfbd25dc4 -->

1. **`claim`** is [[backend/10-messaging-and-async/01-queues-and-workers-1/index|lesson 01]]'s claim with two changes. It also takes `running` jobs whose `locked_until` has passed, and it writes who holds the job (`locked_by`), until when, and one more attempt.
2. **`runOne`** runs the handler. If it returns, the job is `done`. If it throws, the job goes back to `queued` with `run_at` pushed into the future, or to `failed` once `maxAttempts` is reached.
3. **`finish`** only changes the row if this worker still holds it (`locked_by = $2`). A worker whose lease ran out can't mark another worker's job done; it just counts one in `lost`.
4. **`extend`** is the heartbeat: every third of a lease, it moves `locked_until` forward again.
5. **`start` and `stop`** run `runOne` in a loop, waiting `pollMs` when there's nothing to do, until `stop` is called.

**Done when** `worker.ts` exists.

## Step 4: a worker dies, another takes over
<!-- bite: 68fb268c-4ded-4409-bb82-07fb0b4fbf3c -->

Add one job. Make worker A with a 300 ms lease, call `a.claim()` and nothing else: A has died. Make worker B, call `b.runOne()` at once, then again after 350 ms. Predict both results.

<details><summary>What you should see</summary>

The first `runOne` returns `false`: the job is A's for 300 ms. The second returns `true`: A's lease had passed, so B claimed the job, sent the text, and marked it `done` with `attempts = 2`. One text in all.

</details>

![Worker A claims the job and dies; its lease ends at 300 ms, and worker B takes the job as attempt 2](../../images/bq-lease.svg)

Choose the lease from how long a job normally takes. Too short, and slow jobs get taken while they're still running (next step). Too long, and a crashed worker's jobs wait that long.

**Done when** B finished A's job after the lease ran out.

## Step 5: a slow job runs twice
<!-- bite: 4f036f2a-615a-405e-9af9-d04ae2a4266c -->

Now make the handler take 600 ms, twice the lease. Start A on the job, and 50 ms later start B looping. Count the texts, and look at `a.lost`.

<details><summary>What you should see</summary>

2 texts. A was still working at 300 ms, but its lease ran out, so B claimed the job and sent it too. When A finished, its `finish` matched no row, so `a.lost` is 1 and the job shows `attempts = 2`.

</details>

Run it again with `heartbeat: true` on both workers.

<details><summary>What you should see</summary>

1 text, `a.lost` is 0, `attempts` is 1. Every 100 ms A pushed its lease 300 ms ahead, so B never saw it run out.

</details>

## Slow jobs, drawn
<!-- bite: 55815888-8b99-4398-a4cd-7c1b523e337c -->

![A 600 ms job with a 300 ms lease: without a heartbeat, worker B takes it at 300 ms and the text goes twice; with a beat every 100 ms, once](../../images/bq-slow.svg)

The heartbeat fixes slow jobs, not every duplicate. A worker can send the text and then die before `finish`, and the job will run again after the lease. That's why job queues promise **at-least-once**, and why handlers must be safe to run twice. For a text, pass the job's id to the provider as an idempotency key, as in [[backend/03-api-engineering/09-idempotency-and-retries-2/index|Idempotency and Retries 2]], so the provider sends it once.

**Done when** you've seen 2 texts without the heartbeat and 1 with it.

## Step 6: retrying with backoff
<!-- bite: d438f4f7-b22d-4143-8b93-fe74a71c3e1b -->

Write a handler that throws `SMS provider unavailable` on its first three calls and sends on the fourth, recording the time of each call. Start a worker with `baseDelayMs: 100` and wait until the job is `done`. Predict the gaps between calls.

<details><summary>What you should see</summary>

About 106, 207 and 410 ms: the waits of 100, 200 and 400 ms from `backoffMs`, plus a few ms for polling. The job ends `done` with `attempts = 4`, and `last_error` still says `SMS provider unavailable`, so you can see why it took four tries.

</details>

![The provider fails three times; the worker waits 106, 207 and 410 ms between attempts, and attempt 4 succeeds](../../images/bq-backoff.svg)

Waiting longer each time gives a struggling provider room to recover. With many workers retrying at once, also add random jitter to each wait, as in [[backend/03-api-engineering/09-idempotency-and-retries-2/index|Idempotency and Retries 2]], or the retries arrive in bursts.

**Done when** the job succeeds on attempt 4.

## Step 7: giving up
<!-- bite: ea57daf9-f1b4-4c49-98c8-b4bd1650d307 -->

Now make the handler always throw, with `maxAttempts: 5`. Wait until the job is `failed`, wait a little more, and count the calls.

<details><summary>What you should see</summary>

5 calls, then status `failed`. No worker claims it again, because `claim` only takes `queued` and `running` jobs. With `baseDelayMs: 100`, the job would have waited 100 + 200 + 400 + 800 = 1,500 ms in all before giving up.

</details>

![The life of a job: queued, running, then done, back to queued to retry, or failed after the fifth failure](../../images/bq-states.svg)

A `failed` job is one no retry will fix: a phone number that doesn't exist, or a bug in the handler. It needs a person to look at it, fix the cause, and send it back to `queued`. This is a dead-letter queue in all but name, and lessons 08 and 09 of this section build proper ones.

**Done when** the job is `failed` after exactly 5 calls.

## Step 8: stopping cleanly
<!-- bite: 70aa1aaa-acce-423a-808c-7723f0f94657 -->

Add 20 jobs. Start a worker whose handler takes 100 ms, call `stop()` after 250 ms, and wait for it. Then count jobs by status. Predict the counts.

<details><summary>What you should see</summary>

3 `done`, 17 `queued`, 0 `running`. Jobs 1 and 2 finished before `stop()`; job 3 was in hand, so the worker finished it, then took no more.

</details>

![stop() at 250 ms: job 3 is in hand and finishes, and the other 17 stay queued](../../images/bq-shutdown.svg)

In the worker's process, connect it to the signal that deploys send:

```ts
process.on("SIGTERM", async () => {
  await worker.stop();
  await db.end();
  process.exit(0);
});
```

Docker and Kubernetes wait a grace period, 10 and 30 seconds by default, before killing the process outright. Keep the longest job shorter than that. If the process is killed anyway, the lease brings its job back, as in Step 4.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py queues-and-workers-2/typescript` starts a throwaway PostgreSQL, runs the checks, and checks this page still shows the same code.

**Done when** `stop()` leaves nothing `running`.

## Step 9: your turn
<!-- bite: d8e52e6c-1dd7-4af8-a5dc-b11bfe51f4c8 -->

On your own, without the lab: an idle worker asks the database for a job every `pollMs`. With 10 workers polling every 10 ms, that's 1,000 empty queries a second. PostgreSQL can tell them instead. Make `enqueue` run `NOTIFY jobs` after its insert, give each worker its own client that runs `LISTEN jobs`, and when there's nothing to do, wait for a notification or 1 second, whichever comes first.

<details><summary>What you should see</summary>

An idle worker makes 1 query a second instead of 100, and a new job is picked up within a few milliseconds instead of up to `pollMs`. Inside a transaction, `NOTIFY` is only delivered at `COMMIT`, so workers aren't woken for a job they can't see yet. Keep the 1-second fallback: PostgreSQL holds notifications for a busy listener, but one sent while the worker's listening connection was down is lost.

</details>

**Done when** an idle worker makes about 1 query a second and still picks up new jobs at once.

## Check your understanding
<!-- bite: c6d2979a-e6d0-448e-a7c8-4a9ef029c6aa -->

Try each one before you open the answer.

1. <!-- q: mcq id="e1047508" -->
   A worker claims a job with a 60-second lease, and its server loses power. What happens to the job?

   - [ ] it's lost
   - [ ] it stays `running` until someone fixes it by hand
   - [x] after 60 seconds, another worker's claim finds the lease passed and runs it again
   - [ ] PostgreSQL rolls it back to `queued` straight away

   <details><summary>Answer</summary>

   The claim was committed, so the row says `running`, locked until 60 seconds from the claim. Once that time passes, the claim query's second condition, `status = 'running' AND locked_until < now()`, matches it, and another worker takes it as the next attempt.

   </details>

2. <!-- q: exact id="b455245a" answer="1500" -->
   A job is retried with a base delay of 100 ms, doubling each time, and gives up after 5 attempts. How many milliseconds does it spend waiting between attempts in all?

   <details><summary>Answer</summary>

   1,500: it waits after each of the first 4 failures, 100 + 200 + 400 + 800 ms. After the fifth, it's `failed`, with no more waiting.

   </details>

3. <!-- q: mcq id="9a5d4055" -->
   Jobs usually take 2 seconds, but a few take 45. The lease is 30 seconds and there's no heartbeat. What goes wrong?

   - [ ] the 45-second jobs fail
   - [x] each 45-second job is taken by a second worker at 30 seconds and runs twice
   - [ ] the 2-second jobs wait 30 seconds
   - [ ] nothing: the lease only matters when a worker crashes

   <details><summary>Answer</summary>

   The lease can't tell a slow worker from a dead one. At 30 seconds the job looks abandoned, another worker claims it, and both finish it. A heartbeat, or a lease longer than the slowest job, fixes it.

   </details>

4. <!-- q: mcq id="0a4ed7c4" -->
   Why does `finish` include `AND locked_by = $2`?

   - [ ] to make the update faster
   - [ ] so a worker can only finish jobs it created
   - [x] so a worker whose lease ran out can't change a job another worker now holds
   - [ ] because PostgreSQL requires it with `SKIP LOCKED`

   <details><summary>Answer</summary>

   In Step 5, A finished after B had taken the job. Without the check, A could mark it `done` while B was still running it, or set a retry time on B's job. With it, A's update matches no row, and the job stays B's.

   </details>

5. <!-- q: open id="e6c18106" -->
   A shop's worker charges customers' cards for subscription renewals. Explain why the charge could happen twice even with leases and heartbeats, and what you would change so that it can't.

   <details><summary>Answer</summary>

   The worker can call the payment provider, get the charge through, and then die before marking the job `done`, or lose its database connection at that moment. When the lease runs out, another worker runs the job again and charges again. Leases give at-least-once, never exactly-once. The fix is to make the charge itself idempotent: send the job's id (or "renewal for this subscription, this month") as the payment provider's idempotency key, so a second request with the same key returns the first charge instead of making a new one. Recording the charge in the database in the same transaction as finishing the job also helps, so a rerun can see it's been done.

   </details>

## Before moving on
<!-- bite: fd2f4b91-bcbe-4d3d-989c-8d9e55bda1d9 -->

The job table is a queue built from a database you already have, and for many backends it's enough. It has limits: every claim is a write to PostgreSQL, workers poll, and one job goes to one worker. When many services need to hear about the same order, or you need tens of thousands of messages a second, you use a message broker. Next in [[backend/10-messaging-and-async/index|this section]] is RabbitMQ, which pushes messages to workers and takes the place of the job table.

## Related
<!-- bite: ab523ba7-b4be-4ff4-b2a1-5845b37b67d8 -->

- [[backend/10-messaging-and-async/01-queues-and-workers-1/index|Queues and Workers 1]]: the job table and the `SKIP LOCKED` claim.
- [[backend/03-api-engineering/09-idempotency-and-retries-2/index|Idempotency and Retries 2]]: idempotency keys and retries with jitter.
- [[architecture/02-building-blocks/04-messaging-and-async/index|Messaging & Async]]: at-least-once delivery, in general.

## About this lesson
<!-- bite: be531a29-d4c2-4204-9677-78214aa05979 -->

- **Level:** intermediate. Part 2 of 2 on queues and workers, backend section 10.
- **Checked:** the lab runs against a throwaway PostgreSQL 18.6 and asserts: with [[backend/10-messaging-and-async/01-queues-and-workers-1/index|lesson 01]]'s claim, a claimed job is still `running` 400 ms later and can't be claimed; with a 300 ms lease, a second worker gets nothing at once and the job as attempt 2 after 350 ms, with 1 text; a 600 ms job with a 300 ms lease sends 2 texts without a heartbeat (the first worker's `lost` is 1, `attempts` 2) and 1 with a beat every 100 ms (`attempts` 1); a handler failing 3 times is retried after gaps within 80 ms above 100, 200 and 400 ms (106, 207, 410 ms or close in seven runs), succeeds on attempt 4 and keeps `last_error`; a handler that always fails is called exactly 5 times and the job is `failed` and never claimed again (the lab uses a 20 ms base to stay quick); `stop()` at 250 ms with 100 ms jobs leaves 3 `done`, 17 `queued` and none `running`. The 1,500 ms in Step 7 is 100 + 200 + 400 + 800. Docker's default stop timeout is 10 seconds and Kubernetes' `terminationGracePeriodSeconds` 30. Step 9 is the learner's own and isn't in the lab.
