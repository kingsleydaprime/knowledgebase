---
id: d7f987fe-56ca-45f2-8881-c1c13c7a236f
---

# Background Jobs and Queues 3: A Scheduler You Can Trust

Mama wants a short email at 6 every morning: how many orders yesterday, and how much money came in. One job, once a day. What could go wrong?

## Before you start
<!-- bite: 43d97eaf-ba2b-4582-b67f-9022f4a2eb73 -->

You should have the worker, the four queues and `upsertJobScheduler` from [[backend/frameworks/express/39-background-jobs-2|Background Jobs and Queues 2]].

After this lesson you will be able to:

1. Make a schedule run at Lagos time, whatever clock the server is set to.
2. Make each run happen once per slot, even when a job is run twice.
3. Catch up on runs that were missed while every worker was down, with a policy chosen per job.

## What a trustworthy schedule is
<!-- bite: 93353669-33b0-49dd-be83-d37db116f0f2 -->

**A trustworthy schedule is one where every run that was due happens once, at the right local time, even after crashes, deploys and outages. A timer only says "now". A trustworthy schedule also remembers which runs are done, so it can tell a run that's due from one that already happened.** BullMQ gives us the timer part. Postgres will give us the memory.

This is part 3 of 3 on background jobs. Part 1 built the queues and the worker, and part 2 used them safely. This part makes the jobs that run on a clock as reliable as the ones a customer starts.

## Where we stopped
<!-- bite: ed325a27-27cc-4c99-9cb6-7a52766e926c -->

Background Jobs and Queues 2 gave the worker two schedules with `upsertJobScheduler`: the hourly check on unsettled payments and the sweeper every 10 minutes. Both are forgiving. If the hourly check runs twice, `settle` is safe to call twice. If it misses an hour, the next hour catches the same payments.

Mama's morning summary isn't forgiving. Each day is its own email. If the worker is down on Tuesday morning, Monday's summary must still be sent, and it must say Monday's numbers, not Tuesday's.

## Think of it like this
<!-- bite: 44419114-1dd6-4cad-b664-fd7e1e026128 -->

Mama keeps a sales book with one page per day. Whoever opens the shop first in the morning counts yesterday's money and writes it on yesterday's page.

If Kemi opens and finds yesterday's page already written, she doesn't count again. If the shop was shut for two days because of a strike, whoever opens on the third day fills in *both* empty pages, oldest first. The book, not anyone's memory, says what's been done.

**Where the picture stops working.** In the shop, two people can see each other writing. Two workers can't. They need a rule that lets exactly one of them start a page, and a way to notice a page someone started and then abandoned, because a worker can die halfway through.

## Terms used in this lesson
<!-- bite: 4c4d45f8-c9f3-490b-a642-4c5af985f3c8 -->

1. **Schedule**: This is a job and when it runs, such as "the daily summary, at 06:00 Lagos time".
2. **Slot**: This is one particular run of a schedule. For the daily summary, a slot is a day: the 9 December summary is one slot.
3. **Time zone**: This is the rule for turning a moment into a local clock time. Lagos uses West Africa Time, one hour ahead of UTC all year, with no summer time.
4. **Lease**: This is a time limit on a claim. While it lasts, nobody else starts that slot; after it ends, the run is assumed dead and another worker may take over.
5. **Catch-up policy**: This is what a schedule does about slots that passed while nothing was running: run **every** missed slot, run **once**, or **skip** them.

## Step 1: what can still go wrong
<!-- bite: 43a12e33-92da-4f35-8007-2fcdd10aac2f -->

Here is the summary the simple way, as a third schedule in `worker.ts`:

```ts
await queues.maintenance.upsertJobScheduler(
  "daily-summary",
  { pattern: "0 6 * * *" },            // 06:00 every day
  { name: "daily-summary" },
);
```

and the job counts "yesterday" from the clock when it runs. Four things go wrong with that:

1. **The wrong 06:00.** Cron patterns are read in the server's time zone. Your laptop is on Lagos time; a Docker container, like the one Production Config and Docker 2 builds, is on UTC. The email arrives at 7.
2. **Twice.** BullMQ runs each job *at least* once. A worker that dies mid-run, or stalls, gets its job run again by another worker.
3. **Missed days.** If every worker is down from Monday 05:00 to Wednesday 10:00, BullMQ runs the schedule once, late, when a worker comes back. Two summaries are never sent.
4. **The wrong day.** That late run on Wednesday at 10:00 counts "yesterday", which is Tuesday. Sunday's and Monday's numbers are never sent at all.

Steps 2 to 4 fix these one at a time.

## Step 2: Lagos time
<!-- bite: 22d9bb18-cac5-4648-99a1-6eba8be31ed9 -->

BullMQ reads a cron pattern in the time zone you give it, and in the server's own zone if you give none. So always give one:

```ts
const LAGOS = "Africa/Lagos";

await queues.maintenance.upsertJobScheduler(
  "plan-daily-summaries",
  { pattern: "0 6 * * *", tz: LAGOS },
  { name: "plan-daily-summaries" },
);
```

Use the zone's **name**, `Africa/Lagos`, not "UTC+1". Lagos has been UTC+1 all year for decades, but names are how every system looks a zone up, and if a country ever changes its clocks, the name follows the change and a fixed offset doesn't.

Do the same for the hourly check (`{ pattern: "5 * * * *", tz: LAGOS }`). For a schedule like "every 10 minutes" (`every`), there's no clock time, so no zone is needed.

The job doesn't do the work itself any more; it's now a **planner**, which step 4 writes. And "yesterday" is worked out by Postgres, also in Lagos time, never from the server's clock:

```sql
SELECT ((now() AT TIME ZONE 'Africa/Lagos') - interval '6 hours')::date - 1 AS last_due_day
```

`now() AT TIME ZONE 'Africa/Lagos'` is the Lagos clock right now. Taking off 6 hours first means that before 06:00 the summary for yesterday isn't due yet, so the last due day is the day before. One clock, the database's, decides for every worker.

## Seeing the time zone
<!-- bite: 056b5cac-1d6f-4eda-ad01-9102090c38d8 -->

The same pattern in three places.

![The same pattern 0 6 * * * in three places: a laptop set to Lagos time runs it at 06:00 Lagos; a container on UTC runs it at 06:00 UTC, which is 07:00 in Lagos; with tz: Africa/Lagos it runs at 06:00 Lagos everywhere](../../images/ex-cron-tz.svg)

## Step 3: one run per slot
<!-- bite: 60bcd93f-ff43-49db-ab18-ace4f390346d -->

BullMQ's job id stops the same job being *queued* twice. It can't stop a job being *run* twice, after a stall or a crash. So the run itself must be claimed somewhere that never forgets: Postgres.

`migrations/013a_scheduled_runs.sql`:

```sql
CREATE TABLE scheduled_runs (
  task        text        NOT NULL,      -- 'daily-summary'
  slot        text        NOT NULL,      -- '2026-12-09': which run this is
  worker      text        NOT NULL,      -- who holds it
  attempts    integer     NOT NULL DEFAULT 1,
  started_at  timestamptz NOT NULL DEFAULT now(),
  lease_until timestamptz NOT NULL,
  finished_at timestamptz,
  PRIMARY KEY (task, slot)
);
```

The primary key is `(task, slot)`, so a slot can only ever have one row. That row is Mama's page in the book: started, by whom, until when, and whether it's finished. It's also the history: "did the 7 December summary go out, and when?" is now a query.

(The `013a_` name sits between lessons 18 and 24's `014`, like Batch A's `004a`. The whole subject is renumbered once at the end.)

## Step 3: claiming a slot
<!-- bite: 5f3d9c61-edc4-450d-91f5-a491b1f09d9f -->

`src/jobs/runs.ts`:

```ts
export function createRuns(pool: pg.Pool, worker: string) {
  return {
    // true if this worker now holds the slot: a new row, or a dead run's row taken over
    async claim(task: string, slot: string, lease: string) {
      const { rowCount } = await pool.query(
        `INSERT INTO scheduled_runs (task, slot, worker, lease_until)
         VALUES ($1, $2, $3, now() + $4::interval)
         ON CONFLICT (task, slot) DO UPDATE
            SET worker = EXCLUDED.worker, lease_until = EXCLUDED.lease_until,
                attempts = scheduled_runs.attempts + 1, started_at = now()
          WHERE scheduled_runs.finished_at IS NULL
            AND scheduled_runs.lease_until < now()`,
        [task, slot, worker, lease],
      );
      return rowCount === 1;
    },
    async finish(task: string, slot: string) {
      await pool.query(
        "UPDATE scheduled_runs SET finished_at = now() WHERE task = $1 AND slot = $2 AND worker = $3",
        [task, slot, worker],
      );
    },
    async release(task: string, slot: string) {          // after a failure: let the retry claim at once
      await pool.query(
        "UPDATE scheduled_runs SET lease_until = now() WHERE task = $1 AND slot = $2 AND worker = $3 AND finished_at IS NULL",
        [task, slot, worker],
      );
    },
  };
}
```

## Step 3: what the claim does
<!-- bite: 122e5fab-2312-48a0-8c78-83930aead914 -->

The claim is one statement, so two workers can't both win. Postgres decides at the primary key:

1. **No row yet**: the `INSERT` succeeds. This worker holds the slot.
2. **A row, finished**: the `WHERE` is false, nothing changes, `rowCount` is 0. Done is done.
3. **A row, lease still running**: also 0. Someone is working on it.
4. **A row, lease ended, not finished**: the worker that held it is presumed dead. The `UPDATE` takes it over and counts the attempt.

And a small wrapper that every slot job goes through, in the same file:

```ts
export async function oncePerSlot<T>(runs: Runs, task: string, slot: string, lease: string, work: () => Promise<T>) {
  if (!(await runs.claim(task, slot, lease))) return "skipped" as const;
  try {
    const result = await work();
    await runs.finish(task, slot);
    return result;
  } catch (err) {
    await runs.release(task, slot);
    throw err;                       // BullMQ retries it, and the retry can claim straight away
  }
}
```

The worker's name is its host name plus its process id (`${os.hostname()}-${process.pid}`), so two workers on one machine are still two names. `finish` and `release` check the name, so a slow worker that wakes up after its slot was taken over can't touch the new holder's row.

## Seeing a slot claimed
<!-- bite: e6c86428-9e29-4f01-a758-f46e1b917f7e -->

One slot, three workers, and a crash.

![One summary per day, whatever BullMQ does: worker A claims the 9 December slot at 06:00; the same job run again on B a minute later finds the lease held and skips; A dies, the 30-minute lease ends, B takes over as attempt 2 and finishes; a claim after that finds the slot finished and does nothing](../../images/ex-slot-claim.svg)

## Step 4: the runs you missed
<!-- bite: 1637d408-eaae-4178-b02c-c85165e437ac -->

What should happen to slots that passed while nothing ran? There's no single right answer; it depends on the job. So each schedule gets a **catch-up policy**, written down next to it:

1. **Every**: each slot is its own piece of work. Monday's summary and Tuesday's summary are two different emails. Run each missed slot, oldest first.
2. **Once**: the job always looks at "everything up to now". The hourly payment check after a 3-hour outage only needs one run, which sees all 3 hours.
3. **Skip**: the moment has gone. A "lunch is ready" text at 11:30 that would go out at 15:00 is worse than none.

BullMQ alone behaves like "once, late": when a worker comes back, the overdue job runs one time. For the summary we need "every", so the planner asks Postgres which days are due and not finished.

In `runs.ts`:

```ts
async missingDays(task: string, runHour: number, keepDays: number) {
  const { rows } = await pool.query<{ day: string }>(
    `WITH last_due AS (
       SELECT ((now() AT TIME ZONE 'Africa/Lagos') - make_interval(hours => $2))::date - 1 AS day
     )
     SELECT to_char(d, 'YYYY-MM-DD') AS day
       FROM last_due, generate_series(last_due.day - $3::int + 1, last_due.day, interval '1 day') AS d
      WHERE NOT EXISTS (
        SELECT 1 FROM scheduled_runs r
         WHERE r.task = $1 AND r.slot = to_char(d, 'YYYY-MM-DD') AND r.finished_at IS NOT NULL)
      ORDER BY d`,
    [task, runHour, keepDays],
  );
  return rows.map((r) => r.day);
},
```

## Step 4: the planner
<!-- bite: 9ebeee8e-4297-4347-bdb4-f0b7ec12059b -->

The planner turns missing days into jobs. In `src/jobs/processors/maintenance.ts`, a new case:

```ts
case "plan-daily-summaries": {
  const days = await deps.runs.missingDays("daily-summary", 6, 7);   // look back a week at most
  for (const day of days) {
    const jobId = `daily-summary-${day}`;
    const existing = await deps.queues.maintenance.getJob(jobId);
    if (existing && (await existing.isFailed())) await existing.retry();
    else await deps.queues.maintenance.add("daily-summary", { day }, { jobId });
  }
  return { planned: days };
}
case "daily-summary":
  return oncePerSlot(deps.runs, "daily-summary", job.data.day, "30 minutes",
    () => sendDailySummary(deps, job.data.day));
```

Three details:

1. **The job id names the day**, so planning twice queues nothing new. But a job that failed for good stays in Redis for a week under its id (Background Jobs and Queues 1's `removeOnFail`), and adding that id again does nothing. So a failed one is retried instead.
2. **A week at most.** After a month-long outage, 30 summaries in a row would bury Mama's inbox. Older days are left for a person to decide about.
3. **The planner also runs when the worker starts**: one `queues.maintenance.add("plan-daily-summaries", {})` after the schedules are set. A worker coming back from an outage catches up at once, instead of waiting for tomorrow's 06:00.

`sendDailySummary` reads that day's paid orders, with the Lagos day turned into two moments by Postgres:

```sql
SELECT count(*)::int AS orders, coalesce(sum(total_kobo), 0)::int AS takings_kobo
  FROM orders
 WHERE paid_at >= $1::date::timestamp AT TIME ZONE 'Africa/Lagos'
   AND paid_at <  ($1::date + 1)::timestamp AT TIME ZONE 'Africa/Lagos'
```

The day comes from the **job**, not from the clock, so Monday's summary says Monday's numbers even when it's sent on Wednesday.

## Seeing the catch-up
<!-- bite: 3eb25e13-e7f2-45be-8def-d09cab525da4 -->

The outage from step 1, and what each policy does about it.

![Every worker down from Monday 05:00 to Wednesday 10:00: BullMQ alone runs the 06:00 schedule once, late, at 10:00; the planner finds three days with no finished summary (6, 7 and 8 December) and queues one job each; the hourly check needs one run, and a lunch reminder that is hours late is skipped](../../images/ex-catch-up.svg)

## Step 5: schedules as code, and "did it run?"
<!-- bite: d4187d91-ad28-48ae-8f20-dbf6e763ba6e -->

Schedules live in Redis. Delete one from `worker.ts` and it keeps running, because nothing told Redis. So the list goes in one file, and the worker makes Redis match it at start-up.

`src/jobs/schedules.ts`:

```ts
import type { Queue } from "bullmq";

const LAGOS = "Africa/Lagos";

export const SCHEDULES = [
  { id: "check-unsettled-payments", repeat: { pattern: "5 * * * *", tz: LAGOS }, catchUp: "once" },
  { id: "sweep-lost-jobs", repeat: { every: 10 * 60 * 1000 }, catchUp: "once" },
  { id: "plan-daily-summaries", repeat: { pattern: "0 6 * * *", tz: LAGOS }, catchUp: "every" },
] as const;

export async function applySchedules(queue: Queue) {
  for (const s of SCHEDULES) await queue.upsertJobScheduler(s.id, s.repeat, { name: s.id });
  const wanted = new Set<string>(SCHEDULES.map((s) => s.id));
  for (const existing of await queue.getJobSchedulers()) {
    if (!wanted.has(existing.key)) await queue.removeJobScheduler(existing.key);
  }
}
```

`catchUp` isn't read by BullMQ. It's there so the choice is written next to the schedule, where the next developer will look.

**Did it run?** A schedule that silently stops is the worst kind of bug: nothing errors, things just don't happen. Add the last finished slot per task to Background Jobs and Queues 2's admin route, `GET /v2/admin/queues`:

```sql
SELECT task, max(slot) AS last_finished_slot, max(finished_at) AS last_finished_at
  FROM scheduled_runs WHERE finished_at IS NOT NULL GROUP BY task
```

If `daily-summary`'s last finished slot is two days old, something is wrong. [[backend/frameworks/express/76-observability-3|Observability 3]] turns that into an alert.

## The TypeScript in this lesson
<!-- bite: 68731823-d342-4e04-b176-c91262ea4f4f -->

1. **`oncePerSlot<T>(..., work: () => Promise<T>)`**: A generic function. Whatever `work` returns, `oncePerSlot` returns the same type, or the text `"skipped"`.
2. **`as const` on `SCHEDULES`**: Keeps every id, pattern and policy as its exact value, so `catchUp` is `"once" | "every"`, not just `string`.
3. **`new Set<string>(...)`**: The `<string>` widens the set's type, so `wanted.has(existing.key)` accepts any text, not only the three exact ids.
4. **`pool.query<{ day: string }>(...)`**: Tells TypeScript the shape of each row, so `rows.map((r) => r.day)` is typed.

## Your project so far
<!-- bite: 06a4232b-714a-423a-9c07-912c24b9f174 -->

```text
mama-put-api/
├── migrations/
│   └── 013a_scheduled_runs.sql   ← NEW: one row per (task, slot), with a lease
└── src/
    ├── worker.ts                 ← applySchedules, then plans once at start-up
    ├── jobs/
    │   ├── schedules.ts          ← NEW: every schedule, its zone and its catch-up policy
    │   ├── runs.ts               ← NEW: claim, finish, release, missingDays, oncePerSlot
    │   └── processors/
    │       ├── maintenance.ts    ← plan-daily-summaries, daily-summary
    │       └── daily-summary.ts  ← NEW: one Lagos day's orders and takings, emailed to Mama
    ├── orders/                   ← totalsForLagosDay(day)
    └── admin/                    ← GET /v2/admin/queues shows the last finished slot per task
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 0528b5c6-38e1-46c7-a4c2-993087369d99 -->

1. **A cron pattern with no time zone.** It runs in the server's zone, which in a container is UTC. Always pass `tz`.
2. **Working out "yesterday" when the job runs.** A late run then does the wrong day. Put the slot in the job's data and compute from that.
3. **Trusting the queue to run a job once.** Queues run jobs at least once. Claim the slot in Postgres.
4. **A lease shorter than the slowest run.** A slow but healthy run gets taken over, and the work happens twice. Make the lease comfortably longer than the slowest normal run.
5. **Deleting a schedule from the code and nowhere else.** It keeps running from Redis. Remove what isn't in the list.

## Check your understanding
<!-- bite: ac9292ad-dc79-4027-8005-ea853c70881c -->

Try each one before you open the answer.

1. <!-- q: mcq id="775a1701" -->
   The worker runs in a Docker container whose clock is on UTC. A schedule has `{ pattern: "0 6 * * *" }` and no `tz`. When does it run, in Lagos time?

   - [x] 07:00
   - [ ] 06:00
   - [ ] 05:00
   - [ ] It depends on the day of the year

   <details><summary>Answer</summary>

   07:00. The pattern is read in the server's zone, so it runs at 06:00 UTC, and Lagos is one hour ahead of UTC all year. Adding `tz: "Africa/Lagos"` makes it 06:00 Lagos on any machine.

   </details>

2. <!-- q: open id="dffad88e" -->
   A `scheduled_runs` row for `('daily-summary', '2026-12-09')` has `finished_at` empty and `lease_until` at 06:30. At 06:10 another worker calls `claim` for the same slot, and again at 06:45. What happens each time, and why?

   <details><summary>Answer</summary>

   At 06:10 nothing changes and `claim` returns false: the lease is still running, so someone is working on it. At 06:45 the lease has ended and the run isn't finished, so the holder is presumed dead; the `UPDATE` takes it over, sets a new lease and makes `attempts` 2, and `claim` returns true.

   </details>

3. <!-- q: mcq id="7d61cc1f" -->
   Every worker is down from Monday 7 December 05:00 to Wednesday 9 December 10:00. The daily summary runs at 06:00 Lagos and covers the day before. Which summaries does the planner queue when a worker starts?

   - [x] 6, 7 and 8 December
   - [ ] 8 December only
   - [ ] 7 and 8 December
   - [ ] 9 December only

   <details><summary>Answer</summary>

   6, 7 and 8 December. The 06:00 runs on Monday, Tuesday and Wednesday all fell inside the outage, and they cover Sunday the 6th, Monday the 7th and Tuesday the 8th. None has a finished row, so each gets a job, oldest first.

   </details>

4. <!-- q: open id="be8f13f6" -->
   For each job, choose a catch-up policy (every, once or skip) and say why: a weekly sales report for each week; a check that settles any payment still unconfirmed; a "lunch is ready" text sent at 11:30.

   <details><summary>Answer</summary>

   The weekly report: **every**, because each week is a different report. The payment check: **once**, because one run looks at every unconfirmed payment, however long the gap. The lunch text: **skip**, because a lunch text at 15:00 is worse than none.

   </details>

5. <!-- q: mcq id="63d3d375" -->
   Why does `daily-summary` get the day in its job data, instead of working out "yesterday" when it runs?

   - [x] So a late run still sends the right day's numbers
   - [ ] Because Redis can't store dates
   - [ ] So BullMQ can sort the jobs by date
   - [ ] Because Postgres can't work out yesterday

   <details><summary>Answer</summary>

   A run that's late, after an outage or many retries, would otherwise count the wrong day. With the day in the job, Monday's summary says Monday's numbers even if it's sent on Wednesday.

   </details>

6. <!-- q: open id="2b059f69" -->
   A developer deletes the `sweep-lost-jobs` line from `worker.ts` and deploys. Without `applySchedules`, does the sweeper stop? What does `applySchedules` do about it?

   <details><summary>Answer</summary>

   It doesn't stop: the schedule lives in Redis, and nothing told Redis to remove it. `applySchedules` lists the schedules Redis has and removes any whose id isn't in `SCHEDULES`, so the code is the one list of what runs.

   </details>

## Practice
<!-- bite: 6c64bbd0-a009-425f-b32d-2b3d0f273450 -->

1. Add `013a_scheduled_runs.sql`, `runs.ts` and `schedules.ts`, and give every clock schedule `tz: "Africa/Lagos"`.
2. Write `sendDailySummary` and the planner, and call the planner once at worker start-up.
3. Stop the worker, insert finished rows for every day except two of the last seven, then start it again.

**Done when** the restarted worker queues exactly the two missing days, oldest first; running two workers against one slot sends one summary; and `GET /v2/admin/queues` shows the last finished slot for `daily-summary`.

## Before moving on
<!-- bite: 37a58b1c-d901-4f98-8ae5-496b80885f41 -->

Mama gets her summary at 6 every morning, Lagos time, once, and for the right day, even after a bad deploy or a two-day outage.

But her accountant reads it and asks harder questions. Ada paid twice for one order last week: was the second payment refunded? How much did Paystack keep in fees? Our `payments` table says what was *paid*. It can't say where the money went afterwards.

**Next:** [[backend/frameworks/express/41-payments-and-webhooks-4|Payments and Webhooks 4: Refunds and a Ledger That Balances]]. A double-entry ledger, Paystack's fees, and refunds that never go out twice.

## Related
<!-- bite: 64d5460b-1ab9-448f-abd3-20e1a3f44e95 -->

- [[backend/16-build-real-systems/04-a-distributed-job-scheduler/index|A Distributed Job Scheduler]]: the same ideas built on Postgres alone, with no queue
- [[backend/10-messaging-and-async/02-queues-and-workers-2/index|Queues and Workers 2]]: at-least-once delivery, in any language
- [[backend/frameworks/express/39-background-jobs-2|Previous: Background Jobs and Queues 2]]

## About this lesson
<!-- bite: a180bd93-c20b-4c94-b520-7b84f2e7c13b -->

**Level:** Intermediate → Advanced. Lesson 40, part 3 of 3 on background jobs, in [[backend/frameworks/express/index|Express]]. Covers time zones in cron schedules, claiming each slot once in Postgres with a lease, catch-up policies (every, once, skip), a planner that queues missed days, schedules kept as code, and checking that a schedule really ran. Added on 2026-12-10 as one of the missing Mama Put steps. Written against BullMQ 5, `pg` 8 and PostgreSQL 17; not run yet (see the subject's live-run list).
