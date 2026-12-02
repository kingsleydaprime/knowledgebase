---
id: bed12f30-9550-4dfa-ad8b-4893a34851d1
---

# A Distributed Job Scheduler: Once per Slot, However Many Copies

**A job scheduler runs work on a timetable, such as "release held promos every 5 minutes" or "reconcile payments every night"; a distributed one does it with several copies of the app running, so each slot must still run once, missed slots after an outage must be handled on purpose, and a slow run must never have a second one started on top of it.**

## What the system must do
<!-- bite: 48c7ee01-ddf6-468f-b932-cacc15a1a22a -->

Mama Put now has jobs that run on a clock: the notification platform's `release` every 5 minutes, retries of failed texts every minute, payment reconciliation every night, and cleaning up old short links once a week. The obvious way is a timer in the app, `setInterval(release, 300_000)`. That works with one copy. Mama Put runs three, so every job runs three times: three reconciliations writing three reports, three releases racing for the same promos.

**Must do**: run each job at its interval, once per slot, across every copy. **Must be**: still running when any one copy dies, sensible after all of them were down for a while, and never running one job twice at the same time. **Scale**: dozens of schedules, not millions; the hard part here is agreement, not volume.

This lesson builds the scheduler on the PostgreSQL that Mama Put already has, so no new system is needed to decide who runs what.

## Before you start
<!-- bite: 9d4559f9-cbd1-4abc-a206-3b588535515a -->

You should have finished [[backend/16-build-real-systems/03-a-notification-platform/index|A Notification Platform]]. This lesson uses [[backend/10-messaging-and-async/01-queues-and-workers-1/index|Queues and Workers 1]]'s `SKIP LOCKED` and [[backend/10-messaging-and-async/02-queues-and-workers-2/index|Queues and Workers 2]]'s leases, and the problem of several copies from [[backend/11-system-design/02-horizontal-scaling-2/index|Horizontal Scaling 2]].

After this lesson you will be able to:

1. Explain why a timer in each copy runs every job once per copy.
2. Make copies agree on who runs a slot with a row lock and a unique index.
3. Choose what happens to slots missed during an outage.
4. Stop a slow or dead run from overlapping with the next one, using a lease.

## Where we stopped
<!-- bite: 72bf1ad9-4f1d-4ca9-b5f4-b51b37c40d32 -->

The notification platform has a `release` function that something must call every few minutes. Today `scheduler.sql` and `scheduler.ts` are that something: a table of schedules, a table of runs, and a `tick` that every copy calls every few seconds.

## Think of it like this
<!-- bite: 6ef79f33-e8be-4f55-9d24-597f21ff7314 -->

Mama Put has three cooks on the morning shift, and the pot of beans must be stirred every 5 minutes. If each cook keeps their own watch, the beans get stirred three times every 5 minutes, and sometimes by two spoons at once.

So there's one card on the wall: "stir beans, next at 10:05". At 10:05, whichever cook reaches the card first turns it over, writes their name and "until 10:07", and stirs. The others see the card turned and carry on. If the stirring cook faints, the card's "until 10:07" tells the others when they may take over.

**Where the picture stops working.** Cooks can see each other reach for the card. Copies of a program can't; they need the database to make sure only one of them gets the card, even when they reach for it in the same millisecond.

## Terms used in this lesson
<!-- bite: 3ece6ae8-77ef-4d02-8b7a-1001d00fe460 -->

1. **Schedule**: This is a job and how often it runs, such as "release-promos, every 300 seconds".
2. **Slot**: This is one time a schedule is due, such as 10:05. Each slot should run once.
3. **Tick**: This is one check, by one copy, for schedules that are due. Every copy ticks every few seconds.
4. **Catch-up policy**: This is what happens to slots that passed while nothing was running: run each of them, run once, or skip them.
5. **Lease**: This is a time limit on a run's claim. Until it ends, no other copy starts the job; after it ends, the run is assumed dead.

## The design
<!-- bite: 082e7916-5b1b-4293-9a00-d213a34e27cf -->

![The scheduler: three copies tick every few seconds; each tick locks due schedule rows with SKIP LOCKED, so one copy claims a slot while the others skip it; the claim inserts a run, unique per schedule and slot, moves next_due on, and sets a lease that finish clears](../../images/br-scheduler.svg)

There's no leader to elect: every copy is equal, and the database's row lock decides each slot. A tick locks the schedules that are due, skipping any another copy has locked; for each one it records a run, moves `next_due` to the next slot, and sets a lease. The unique index on `(schedule, due)` is a second guard: even if something else goes wrong, a slot can only have one run.

## Step 1: tables
<!-- bite: 3f637193-1ad4-461f-bf89-e7b7fcf628e1 -->

Create `scheduler.sql`:

```sql
-- One row per recurring job. next_due is the next slot; lease_until and run_id are set while a run is going.
CREATE TABLE schedules (
  name        text PRIMARY KEY,
  every_s     int NOT NULL CHECK (every_s > 0),
  lease_s     int NOT NULL CHECK (lease_s > 0),     -- the longest a run may take before another copy may start one
  next_due    timestamptz NOT NULL,
  lease_until timestamptz,
  run_id      bigint
);

-- One row per run. The unique index means one run per slot, whatever the copies do.
CREATE TABLE runs (
  id       bigserial PRIMARY KEY,
  schedule text NOT NULL REFERENCES schedules (name),
  due      timestamptz NOT NULL,
  copy     text NOT NULL,
  started  timestamptz NOT NULL,
  finished timestamptz,
  UNIQUE (schedule, due)
);
```

The `runs` table is also the history: which copy ran each slot, when it started, and whether it finished.

**Done when** `scheduler.sql` exists.

## Step 2: the core
<!-- bite: 9caa1eb9-5468-4f51-917d-0dd40c8d6c5a -->

Create `scheduler.ts`:

```ts
import type pg from "pg";

export type Outcome = { schedule: string; due: Date; status: "claimed" | "skipped: still running"; id?: number; missed: number };

// Every copy of the scheduler calls tick every few seconds. The row lock means only one copy handles a due
// schedule; the others skip it. Missed slots are run once, for the latest one, and a slot that comes due while
// the last run's lease still holds is skipped rather than run on top of it. The lab passes `now` so the test
// controls time; in production use PostgreSQL's now(), so copies whose clocks drift still agree.
export async function tick(db: pg.Pool, copy: string, now: Date): Promise<Outcome[]> {
  const c = await db.connect();
  try {
    await c.query("BEGIN");
    const due = await c.query(
      "SELECT name, every_s, lease_s, next_due, lease_until FROM schedules WHERE next_due <= $1 FOR UPDATE SKIP LOCKED", [now]);
    const out: Outcome[] = [];
    for (const s of due.rows) {
      const every = s.every_s * 1000;
      const missed = Math.floor((now.getTime() - s.next_due.getTime()) / every);   // slots passed with nobody running them
      const slot = new Date(s.next_due.getTime() + missed * every);              // the latest due slot stands for them all
      const next = new Date(slot.getTime() + every);
      if (s.lease_until && s.lease_until > now) {                                // the last run is still going
        await c.query("UPDATE schedules SET next_due = $2 WHERE name = $1", [s.name, next]);
        out.push({ schedule: s.name, due: slot, status: "skipped: still running", missed });
        continue;
      }
      const r = await c.query(
        "INSERT INTO runs (schedule, due, copy, started) VALUES ($1, $2, $3, $4) ON CONFLICT (schedule, due) DO NOTHING RETURNING id",
        [s.name, slot, copy, now]);
      const id = r.rows[0]?.id === undefined ? undefined : Number(r.rows[0].id);
      await c.query("UPDATE schedules SET next_due = $2, lease_until = $3, run_id = $4 WHERE name = $1",
        [s.name, next, id === undefined ? null : new Date(now.getTime() + s.lease_s * 1000), id ?? null]);
      if (id !== undefined) out.push({ schedule: s.name, due: slot, status: "claimed", id, missed });
    }
    await c.query("COMMIT");
    return out;
  } catch (e) {
    await c.query("ROLLBACK");
    throw e;
  } finally {
    c.release();
  }
}

// A run reports that it finished. The lease is cleared only if it's still this run's: a run that was given up
// for dead and finishes late must not end the lease of the run that replaced it.
export async function finish(db: pg.Pool, id: number, now: Date) {
  await db.query("UPDATE runs SET finished = $2 WHERE id = $1", [id, now]);
  await db.query("UPDATE schedules SET lease_until = NULL, run_id = NULL WHERE run_id = $1", [id]);
}
```

1. **`FOR UPDATE SKIP LOCKED`** lets one copy hold a due schedule while the others pass over it instead of waiting, as with jobs in Queues and Workers 1.
2. **`missed`** counts the slots nobody ran. This code folds them into the latest one; Step 4 is about that choice.
3. **The lease** is set on every claim and checked before the next one.
4. **`finish`** clears the lease only through `run_id`, so it clears its own lease and nobody else's.

**Done when** `scheduler.ts` exists.

## Step 3: three copies, one run per slot
<!-- bite: 54a5706e-fc21-4fae-813c-a0e831287ca1 -->

First count what a timer in each of 3 copies does in an hour of a 5-minute job. Then call `tick` from all 3 copies at once, at each of the 12 slots in that hour.

<details><summary>What you should see</summary>

Timers in each copy: 36 runs. The table: 12 runs, never more than 1 per slot, won by whichever copy locked the row first, which differs from slot to slot. That spread is useful: no single copy is "the scheduler", so any one of them can die without the jobs stopping.

</details>

![An hour of a 5-minute job on three copies: a timer in each copy runs it 36 times; ticking the shared table runs it 12 times, once per slot](../../images/br-copies.svg)

**Done when** the hour had 12 runs.

## Step 4: after an outage
<!-- bite: 9a21379a-1bf6-479b-bf0f-2cfbf4027615 -->

A deploy goes wrong and every copy is down from 10:00 to 10:32. The 5-minute job was due at 10:00. Tick once at 10:32.

<details><summary>What you should see</summary>

One run, for the 10:30 slot, with 6 older slots folded into it, and the next one due at 10:35. Seven slots passed, but releasing held promos seven times in a row does nothing the seventh can't. That's this lab's catch-up policy, "run once". It's wrong for jobs where each slot is its own piece of work: nightly reconciliation for 28, 29 and 30 November is three different reports, so that job must run every missed slot, oldest first. A third policy, "skip", suits jobs whose moment has gone, such as a lunch-rush reminder at 15:00. Choose per schedule, and write the choice down.

</details>

**Done when** the job ran once, for 10:30.

## Step 5: a run that's still going
<!-- bite: 7e659fac-7111-48e5-9087-9370c4ea1469 -->

Reconciliation runs every minute and may take up to 10. Claim it at 10:00, tick again at 10:01 while it's still running, finish it at 10:01:30, and tick at 10:02.

<details><summary>What you should see</summary>

10:00 claimed, 10:01 "skipped: still running", 10:02 claimed: 2 runs, never two at once. Two reconciliations at once would each read half-finished work from the other and could pay a refund twice. Skipping is the simplest rule; another is to wait and start as soon as the first finishes. Whichever you choose, a run that keeps overrunning its interval means the interval is too short or the job is too slow, so alert on it.

</details>

![A run from 10:00 to 10:01:30 holds the lease; the 10:01 slot is skipped; the 10:02 slot is claimed](../../images/br-overlap.svg)

**Done when** the 10:01 slot was skipped.

## Step 6: a copy dies mid-run
<!-- bite: 0eabba03-1260-4a70-8b94-d5d5ffdb3793 -->

With a lease of 5 minutes, copy `a` claims the 10:00 slot and goes quiet. Copy `b` ticks every minute. Then `a`'s run, which was only slow, finishes at 10:05:10.

<details><summary>What you should see</summary>

The 10:01 to 10:04 slots are skipped while `a`'s lease holds; at 10:05 it has run out and `b` claims the job, with a lease until 10:10. `a`'s late finish leaves `b`'s lease alone, because `finish` only clears the lease that names its own run.

This is why "exactly once" really means "claimed once": a run that looked dead may have done some or all of its work. Every job must be safe to run again, like a payment with an idempotency key in [[backend/15-testing-and-hardening/10-breaking-it-money-and-flaky-networks/index|Breaking It: Money and Flaky Networks]]. Pick a lease longer than the slowest normal run, and have long runs extend it as they go.

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py a-distributed-job-scheduler/typescript` runs the checks and checks this page still shows the same code. It needs PostgreSQL 16 or later installed (`initdb` and `pg_ctl` on the path); `labs/shared/with-postgres.sh` starts a throwaway one and deletes it afterwards.

**Done when** `b` took over at 10:05 and kept its lease.

## Where it fails, and what each section adds
<!-- bite: 9643da4c-9df3-4150-a36f-cef3add5de93 -->

1. **The database is down**: nothing is scheduled, but nothing else in Mama Put works either. If jobs must run without the database, the agreement has to come from somewhere else that is replicated, such as etcd or a cloud scheduler. Section 13.
2. **Thousands of schedules**: one row each is fine; the work itself should go onto a queue, so the tick only claims slots and workers do the jobs. Section 10.
3. **Clocks that disagree**: pass nothing and use the database's `now()`, so one clock decides. Section 05.
4. **Did it run?**: alert on a schedule whose `next_due` is far in the past, or whose runs started but never finished. Section 14's SLOs.
5. **Who changed the timetable?**: schedules live in a table, so changes are data changes; keep them in a migration or an admin screen with an audit log.

## Your turn
<!-- bite: f6a6a4f4-7eab-44ae-bc66-9c53308af44f -->

On your own, without the lab: nightly reconciliation must run for every missed day, oldest first, never two days at once, and a day that fails must not block the days after it forever. Change the design: what does `schedules` store, what does `tick` do after a 3-day outage, and what happens when 29 November fails?

<details><summary>What you should see</summary>

Add a `catch_up` column (`'every'`, `'once'` or `'skip'`). For `'every'`, a tick claims only the oldest unrun slot, `next_due` + 1 day, so the three days run one after another, each with its own row in `runs` and its own lease, and the `(schedule, due)` index still stops any day running twice. Each run reconciles the day in `due`, not "yesterday" worked out from the clock, so a late run still does the right day. A failed day gets a `failed` mark and an attempt count; the tick retries it with backoff and moves on to the next day after, say, three attempts, raising an alert so a person looks at 29 November. Test it by ticking once after a 3-day gap and checking the claimed `due` dates.

</details>

**Done when** your design says which day each tick runs after the outage.

## Check your understanding
<!-- bite: 76cae378-3ad1-4aac-bb14-843de51610f2 -->

Try each one before you open the answer.

1. <!-- q: mcq id="248ff773" -->
   Mama Put runs 4 copies of its app, each with `setInterval(job, 600_000)`. How often does the job run?

   - [ ] once every 10 minutes
   - [x] 4 times every 10 minutes, once per copy
   - [ ] once every 40 minutes
   - [ ] it depends on the load balancer

   <details><summary>Answer</summary>

   Each copy keeps its own timer, so each runs the job. The load balancer only spreads requests, not timers.

   </details>

2. <!-- q: exact id="0da09d19" answer="1" -->
   A 10-minute job was due at 14:00. Every copy is down until 14:47. With the "run once" catch-up policy, how many runs happen at 14:47?

   <details><summary>Answer</summary>

   1, for the 14:40 slot, standing for the five slots from 14:00 to 14:40.

   </details>

3. <!-- q: mcq id="f49c1cf5" -->
   Which job needs every missed slot run, one by one?

   - [ ] sending held promos
   - [ ] refreshing a cache of today's menu
   - [x] producing a sales report for each day
   - [ ] checking that the SMS provider is up

   <details><summary>Answer</summary>

   Each day's report is separate work. The others only care about now, so one run covers every missed slot.

   </details>

4. <!-- q: mcq id="2a7278f8" -->
   Copy A claims a job with a 5-minute lease and crashes. What happens?

   - [ ] the job never runs again
   - [ ] another copy starts it at once
   - [x] other copies skip it until the lease ends, then one of them claims it
   - [ ] PostgreSQL restarts copy A

   <details><summary>Answer</summary>

   The lease is the promise "I'm on it until then". After it ends, the run is presumed dead.

   </details>

5. <!-- q: open id="4a580291" -->
   The cleanup job's lease is 2 minutes, but on busy nights a run takes 3. Describe what goes wrong, and two ways to fix it.

   <details><summary>Answer</summary>

   After 2 minutes the lease ends while the run is still working, so another copy claims the next slot and two cleanups run at once, deleting from the same rows, and the first one's late finish is ignored. Fix it by making the lease longer than the slowest run with room to spare (say 10 minutes), or by having the run extend its lease every 30 seconds while it's working (a heartbeat), so the lease only ends when the run really stops. Either way, make the job safe to run twice, and alert when runs take longer than expected.

   </details>

## Before moving on
<!-- bite: 5c5793df-33b8-43fb-ba4b-74a8885434b0 -->

Every system so far answers when asked, or acts on a timer. The last one keeps a line open: [[backend/16-build-real-systems/05-a-real-time-messaging-system/index|A Real-Time Messaging System]] builds live order chat between a customer and a rider, across two servers.

## Related
<!-- bite: 09455914-1367-4dfa-a145-282a69dca664 -->

- [[backend/10-messaging-and-async/01-queues-and-workers-1/index|Queues and Workers 1]]: `SKIP LOCKED` for sharing work.
- [[backend/10-messaging-and-async/02-queues-and-workers-2/index|Queues and Workers 2]]: leases and workers that die.
- [[backend/11-system-design/02-horizontal-scaling-2/index|Horizontal Scaling 2]]: what breaks when there are several copies.

## About this lesson
<!-- bite: ce2c29df-f35d-4249-a622-dd7f2771ff3d -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Backend section 16.
- **Checked (once run):** the lab asserts: timers in 3 copies give 36 runs in an hour of a 5-minute job, where 3 copies ticking at once give 12, at most 1 per slot; after an outage from 10:00 to 10:32 one tick runs the 10:30 slot with 6 folded in and sets the next for 10:35; a run from 10:00 to 10:01:30 makes the 10:01 slot "skipped: still running" and 10:02 claimed; a silent claim at 10:00 with a 5-minute lease makes 4 slots skipped, `b` claim at 10:05, and `a`'s late finish leaves `b`'s lease until 10:10. The design exercise is the learner's own and isn't in the lab.
