---
id: eea08c29-5f0e-4502-bacf-6bdd1e349ce0
---

# Background Jobs and Queues 3: A Scheduler You Can Trust

**A trustworthy schedule is a list of named slots, each claimed exactly once in shared storage, computed in the named time zone from one clock, with a written policy for the slots that passed while nobody ran.**

## Before you start
<!-- bite: 3da16417-3287-4c1b-bf96-0eb264ea7ac3 -->

You should have delayed jobs, the planner tick and the sweeper from [[backend/frameworks/flask/05-what-real-products-need/040-background-jobs-2|Background Jobs and Queues 2: Using Jobs Safely]].

After this lesson you will be able to:

1. Compute Lagos days by name with `zoneinfo`, from the injected clock, never the container's zone.
2. Claim one run per slot in Postgres (`scheduled_runs`), with leases, takeover and a finish that later claims respect.
3. Give each schedule a catch-up policy — every, once, or skip — and answer "did it run?" from the table.

## What a trustworthy schedule is
<!-- bite: 96e316de-3222-407d-82ab-8d1aa85573c5 -->

Part 2's planner names slots in dedupe keys, so a slot is never *queued* twice. But queued-twice-anyway jobs still exist, workers still die mid-run, and three-day outages still lose days. So how does a daily job run exactly once per day, in Lagos time, and catch up honestly? "It runs at 06:00" is not a schedule; it's a hope with a clock emoji.

This is part 3 of 3. We fix the four holes in part 2's planner one at a time, and the machinery built here is exactly what Payments and Webhooks 5's morning reconciliation will schedule itself with.

## Where we stopped
<!-- bite: 646d7c89-2f83-4f2f-9872-2c972a981217 -->

Part 2's planner enqueues maintenance slots by name, and dedupe stops double-*queueing*. But queueing isn't running: a job can be queued once and run twice (crash after the work, lease expires, another worker runs it), run in the wrong zone, or never run at all for the days every worker was down. The daily summary Mama actually cares about needs all four holes plugged.

## Think of it like this
<!-- bite: b90f976e-7133-4cac-aded-fb02ba458e1d -->

The order pad from part 1 has a page per day. The daily summary is a line that must be ticked exactly once per page: if the runner who took that page goes home sick halfway, the next runner takes the same page over — but nobody ever does Monday's page twice, and nobody works from yesterday's page number today. The page numbers are Lagos days, written on the pad in Lagos ink, whatever town the kitchen happens to be parked in.

**Where the picture stops working.** A pad page doesn't expire. Our slot claims do — a lease — because a runner who *looks* dead but is merely slow must have his page taken over eventually, and the takeover is counted and visible instead of silent.

## Terms used in this lesson
<!-- bite: 6ceabb4d-1c45-428c-90d1-70ce3ff7be99 -->

1. **Slot**: This is one named run of one task: `daily-summary` for `2026-12-09`. A slot is a day, in Lagos time, for daily jobs.
2. **Catch-up policy**: This is the written answer to "a slot passed while nothing ran": run every missed slot (`every`), run once for everything up to now (`once`), or let the moment go (`skip`).
3. **Claim**: This is taking a slot in `scheduled_runs`: one row, one holder, one lease. Finished is finished forever.

## Step 1: what can still go wrong
<!-- bite: 3041d328-9644-4d6f-b687-c7fd663debe6 -->

Here is the daily summary the simple way, as a schedule in code:

```python
SCHEDULES = [
    Schedule(task="daily-summary", hour=6, minute=0, catch_up="every"),
]
```

and a planner that enqueues it when the clock passes 06:00, counting "yesterday" from whenever it runs. Four things go wrong with that:

1. **The wrong 06:00.** A schedule read in the server's time zone runs at 06:00 in whatever zone the container happens to be. Your laptop is on Lagos time; a Docker container is usually on UTC. The email arrives at 7.
2. **Twice.** Jobs run *at least* once. A worker that dies mid-run, or stalls past its lease, gets its job run again — possibly by another worker, possibly overlapping the first.
3. **Missed days.** If every worker is down from Monday 05:00 to Wednesday 10:00, a naive planner runs the schedule once, late, when a worker comes back. Two summaries are never sent.
4. **The wrong day.** That late run on Wednesday at 10:00 counts "yesterday", which is Tuesday. Sunday's and Monday's numbers are never sent at all.

Steps 2 to 4 fix these one at a time.

## Step 2: Lagos time, by name
<!-- bite: 962039e5-3451-4133-9535-521127db9eaa -->

Python's `zoneinfo` looks zones up by **name** in the system tz database:

```python
from zoneinfo import ZoneInfo

LAGOS = ZoneInfo("Africa/Lagos")
```

Use the name, `Africa/Lagos`, not "UTC+1". Lagos has been UTC+1 all year for decades, but names are how every system looks a zone up, and if a country ever changes its clocks, the name follows the change and a fixed offset doesn't. Every slot computation in this lesson goes through `now.astimezone(LAGOS)` on the injected `now` — the planner tick takes its moment as a parameter, so tests hold time still with a fixed aware datetime instead of waiting for a real 06:00. (Production passes `datetime.now(timezone.utc)`; the conversion to Lagos happens in exactly one place.)

"Yesterday" is worked out from that same Lagos clock, subtracting the schedule's run hour first so that before 06:00 today's summary isn't due yet:

```python
def last_due_day(now_lagos, run_hour: int) -> date:
    return (now_lagos - timedelta(hours=run_hour)).date() - timedelta(days=1)
```

One clock — the injected one, system time in production — decides for every worker, in the named zone, whatever the container's own zone is.

## Step 3: one run per slot, claimed in Postgres
<!-- bite: 56e8a0a0-5696-4b58-8450-1c4001fbd1ff -->

A dedupe key stops the same job being *queued* twice. It can't stop a job being *run* twice, after a stall or a crash. So the run itself must be claimed somewhere that never forgets: Postgres. The next migration after `013_jobs.sql`:

`migrations/014_scheduled_runs.sql`:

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

`app/jobs/runs.py`:

```python
import os
import socket


class PgScheduledRuns:
    def __init__(self, pool):
        self._pool = pool
        self.worker_name = f"{socket.gethostname()}-{os.getpid()}"

    def claim(self, task: str, slot: str, lease_seconds: int = 1800) -> bool:
        """True if this worker now holds the slot: a new row, or a dead run's row taken over."""
        with self._pool.connection() as conn:
            row = conn.execute(
                """
                INSERT INTO scheduled_runs (task, slot, worker, lease_until)
                VALUES (%s, %s, %s, now() + make_interval(secs => %s))
                ON CONFLICT (task, slot) DO UPDATE
                   SET worker = EXCLUDED.worker, lease_until = EXCLUDED.lease_until,
                       attempts = scheduled_runs.attempts + 1, started_at = now()
                 WHERE scheduled_runs.finished_at IS NULL
                   AND scheduled_runs.lease_until < now()
                RETURNING task
                """,
                (task, slot, self.worker_name, lease_seconds),
            ).fetchone()
            conn.commit()
            return row is not None

    def finish(self, task: str, slot: str) -> None:
        with self._pool.connection() as conn:
            conn.execute(
                "UPDATE scheduled_runs SET finished_at = now() "
                "WHERE task = %s AND slot = %s AND worker = %s",
                (task, slot, self.worker_name),
            )
            conn.commit()

    def release(self, task: str, slot: str) -> None:   # after a failure: let the retry claim at once
        with self._pool.connection() as conn:
            conn.execute(
                "UPDATE scheduled_runs SET lease_until = now() "
                "WHERE task = %s AND slot = %s AND worker = %s AND finished_at IS NULL",
                (task, slot, self.worker_name),
            )
            conn.commit()
```

The claim is one statement, so two workers can't both win. Postgres decides at the primary key:

1. **No row yet**: the `INSERT` succeeds. This worker holds the slot.
2. **A row, finished**: the `WHERE` is false, nothing changes, no row returns. Done is done.
3. **A row, lease still running**: also nothing. Someone is working on it.
4. **A row, lease ended, not finished**: the worker that held it is presumed dead. The `UPDATE` takes it over and counts the attempt.

And a small wrapper that every slot job goes through, in the same file:

```python
def once_per_slot(runs, task: str, slot: str, work, lease_seconds: int = 1800):
    if not runs.claim(task, slot, lease_seconds):
        return "skipped"
    try:
        result = work()
        runs.finish(task, slot)
        return result
    except Exception:
        runs.release(task, slot)
        raise                    # the queue retries it, and the retry can claim straight away
```

The worker's name is its host name plus its process id (`socket.gethostname()` + `os.getpid()`), so two workers on one machine are still two names. `finish` and `release` check the name, so a slow worker that wakes up after its slot was taken over can't touch the new holder's row.

## Seeing a slot claimed
<!-- bite: c6c8ef24-214d-4124-b00c-42e0e7fcc132 -->

One slot, three workers, and a crash.

![One summary per day, whatever crashes happen: worker A claims the 9 December slot at 06:00 Lagos; the same job run again on B a minute later finds the lease held and skips; A dies, the 30-minute lease ends, B takes over as attempt 2 and finishes; a claim after that finds the slot finished and does nothing](../../../images/fl-timetable.svg)

## Step 4: the runs you missed
<!-- bite: 7b8d5248-6252-4a6a-b213-b52147d95958 -->

What should happen to slots that passed while nothing ran? There's no single right answer; it depends on the job. So each schedule gets a **catch-up policy**, written down next to it:

1. **Every**: each slot is its own piece of work. Monday's summary and Tuesday's summary are two different emails. Run each missed slot, oldest first.
2. **Once**: the job always looks at "everything up to now". The hourly payment check after a 3-hour outage only needs one run, which sees all 3 hours.
3. **Skip**: the moment has gone. A "lunch is ready" text at 11:30 that would go out at 15:00 is worse than none.

Part 2's planner behaves like "once, late" by default. For the summary we need "every", so the planner asks Postgres which days are due and not finished. The runs store gains the query (the day arithmetic is Python's, the finished check is SQL's):

```python
def missing_days(self, task: str, last_due: date, keep_days: int) -> list[str]:
    first = last_due - timedelta(days=keep_days - 1)
    with self._pool.connection() as conn:
        rows = conn.execute(
            """SELECT to_char(d, 'YYYY-MM-DD') AS day
                 FROM generate_series(%s::date, %s::date, interval '1 day') AS d
                WHERE NOT EXISTS (
                  SELECT 1 FROM scheduled_runs r
                   WHERE r.task = %s AND r.slot = to_char(d, 'YYYY-MM-DD') AND r.finished_at IS NOT NULL)
                ORDER BY d""",
            (first, last_due, task),
        ).fetchall()
    return [row[0] for row in rows]
```

## Step 5: schedules as code, and "did it run?"
<!-- bite: 2b96f913-22f9-4ec0-8895-efcce91eee01 -->

The planner turns missing days into jobs. Schedules live in one list, `app/jobs/schedules.py`, and the worker's planner tick (part 2's 60-second loop, now slot-aware — and still naming the maintenance slots from part 2, whose jobs carry no day) reads it:

```python
from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True)
class Schedule:
    task: str
    hour: int
    minute: int
    catch_up: Literal["every", "once", "skip"]


SCHEDULES = [
    Schedule(task="daily-summary", hour=6, minute=0, catch_up="every"),
]
```

```python
def plan_tick(store, runs, now) -> dict:
    # Part 2's maintenance slots, unchanged: dedupe keys name the slot.
    store.enqueue("check_unsettled", {}, dedupe_key=now.strftime("check-unsettled-%Y-%m-%dT%H"))
    store.enqueue("sweep_lost", {}, dedupe_key=now.strftime("sweep-lost-%Y-%m-%dT%H:%M")[:17] + "0")

    now_lagos = now.astimezone(LAGOS)
    planned = []
    for schedule in SCHEDULES:
        last_due = last_due_day(now_lagos, schedule.hour)
        if schedule.catch_up == "every":
            days = runs.missing_days(schedule.task, last_due, keep_days=7)
        elif schedule.catch_up == "once":
            days = [last_due.isoformat()] if runs.missing_days(schedule.task, last_due, 1) else []
        else:  # skip: only today's slot, only in its minute window
            due = now_lagos.replace(hour=schedule.hour, minute=schedule.minute, second=0, microsecond=0)
            days = [last_due.isoformat()] if now_lagos >= due and runs.missing_days(schedule.task, last_due, 1) else []
        for day in days:
            store.enqueue(schedule.task, {"day": day}, dedupe_key=f"{schedule.task}-{day}")
            planned.append(day)
    return {"planned": planned}
```

Three details:

1. **The dedupe key names the day**, so planning twice queues nothing new — and the *slot claim* (Step 3) is what stops a queued-twice-anyway job running twice. Two layers, each honest about the other's job. (Kind names for daily jobs carry the hyphen of the task name — `"daily-summary"` — in `CONCURRENCY`, the handler registry, and the slot claim alike, so the string you schedule under is the string that runs.)
2. **A week at most** (`keep_days=7`). After a month-long outage, 30 summaries in a row would bury Mama's inbox. Older days are left for a person to decide about.
3. **The planner also runs when the worker starts**: after the schedules load, one `plan_tick` runs immediately. A worker coming back from an outage catches up at once, instead of waiting for tomorrow's 06:00.

And the daily-summary processor itself goes through the slot wrapper, with the day from the *job*, not the clock:

```python
def daily_summary(deps, payload: dict):
    return once_per_slot(
        deps.runs, "daily-summary", payload["day"],
        lambda: send_daily_summary(deps, payload["day"]),
    )
```

`send_daily_summary` reads that day's paid orders, with the Lagos day turned into two moments by Postgres (`paid_at` is `timestamptz`, so the range is exact): `WHERE paid_at >= (%s::date)::timestamp AT TIME ZONE 'Africa/Lagos' AND paid_at < ((%s::date + 1))::timestamp AT TIME ZONE 'Africa/Lagos'`. The day comes from the job, so Monday's summary says Monday's numbers even when it's sent on Wednesday.

"Did it run?" is then one query — and one admin route behind the staff gate from Authorization 1, returning each schedule with its last finished slot (`SELECT task, max(slot) ... WHERE finished_at IS NOT NULL GROUP BY task`). Retiring a schedule is deleting its line from `SCHEDULES`: the planner stops planning it, finished rows stay as history, and nothing else changes. (This route adds one operation: pin 42 → **43** on regeneration.)

## The Python in this lesson
<!-- bite: e53851e6-f37b-4506-affa-7e07eb252b2f -->

1. **`ZoneInfo("Africa/Lagos")`**: A named zone from the system tz database. `astimezone(LAGOS)` converts any aware datetime into it; offsets are computed per-date, so DST-rule changes follow the database, not your code. (Lagos observes no DST, but the habit is the lesson: names, not offsets.)
2. **`ON CONFLICT (task, slot) DO UPDATE … WHERE finished_at IS NULL AND lease_until < now()`**: One statement arbitrating four cases at the primary key. The conditional `DO UPDATE`'s `WHERE` is what makes "finished" and "lease held" return no row instead of overwriting — `RETURNING task` tells the caller which case happened.
3. **`generate_series(%s::date, %s::date, interval '1 day')`**: Postgres enumerates the due days; the `NOT EXISTS` keeps only unfinished ones. The calendar lives in SQL, the policy in Python.
4. **`now.strftime(...)` slot keys beside `missing_days`**: Two naming schemes, two jobs: maintenance slots are instants (name the hour), daily slots are days (name the date). Mixing them up is how a summary gets sent for the wrong day.
5. **`f"{socket.gethostname()}-{os.getpid()}"`**: Two workers on one host are two names, and `finish`/`release` check the name, so a displaced holder cannot finish someone else's run.

## Your project so far
<!-- bite: 4bf85e86-4303-4411-8cd0-9c06b9ecdf5e -->

```text
mama-put/
├── migrations/
│   └── 014_scheduled_runs.sql    ← NEW: scheduled_runs (task, slot) primary key
├── openapi.json                  ← regenerated: 43 operations (admin schedules route)
├── worker.py                     ← plan_tick once at startup, then every 60 s on the planner thread
└── app/
    ├── admin/routes.py           ← gains GET /schedules (last finished slot per task)
    └── jobs/
        ├── runs.py               ← NEW: PgScheduledRuns claim/finish/release/missing_days + once_per_slot
        ├── schedules.py          ← Schedule dataclass, SCHEDULES list, slot-aware plan_tick
        └── processors.py         ← gains daily_summary through once_per_slot
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: ba61af56-73c9-4930-8b93-ab98f066a896 -->

1. **Scheduling in the container's zone.** UTC containers make 06:00 Lagos jobs fire at 07:00. Convert through `ZoneInfo("Africa/Lagos")` from the injected clock, every time.
2. **Hand-rolled "+1 hour" offsets.** They go stale the day a zone's rules change, and they hide the conversion. Names and `astimezone`, always.
3. **Trusting dedupe to stop double *runs*.** Dedupe stops double queueing; only the slot claim stops double running. Both layers, on purpose.
4. **Letting a displaced worker finish.** `finish`/`release` check the holder name; without that check, a slow worker marks another's run done under it.
5. **Unbounded catch-up.** Thirty missed summaries at once bury the reader. `keep_days` caps catch-up; older days are a human decision.
6. **Reading "today" from the clock inside the processor.** The day travels in the job payload, so a Wednesday catch-up run still reports Monday.

## Check your understanding
<!-- bite: 87770680-1e61-48a0-9495-39b7023fcd8a -->

Try each one before you open the answer.

1. <!-- q: open id="650020cc" -->
   Workers are down Sunday 05:00 to Wednesday 10:00 Lagos. The summary schedule is 06:00 with catch-up `every`. What runs when a worker comes back Wednesday, in what order, and which days' summaries exist afterwards?

   <details><summary>Answer</summary>

   `plan_tick` finds Sunday, Monday and Tuesday due and unfinished, and enqueues each oldest-first (three jobs, dedupe-keyed by day). Each runs through `once_per_slot` with its own day from the payload, so Wednesday morning sees Sunday's, Monday's and Tuesday's summaries — three of them, in order, none doubled.

   </details>

2. <!-- q: mcq id="94268b5a" -->
   Worker A claims slot `2026-12-09` and is still running when worker B tries the same claim a minute later. B's claim returns…

   - [x] No row: `claim` returns False, and `once_per_slot` reports `"skipped"`
   - [ ] A row, because insert-or-update always succeeds
   - [ ] An error, because the primary key collides
   - [ ] The row, with A displaced immediately

   <details><summary>Answer</summary>

   The conditional `DO UPDATE`'s `WHERE` excludes rows whose lease is still running, so no row returns. Displacement only happens after the lease ends — that gap is the whole point of a lease.

   </details>

3. <!-- q: exact id="7b89d4e7" answer="7" -->
   Every worker is down for 10 days. `keep_days=7`. How many daily-summary jobs does the returning worker's first `plan_tick` enqueue?

   <details><summary>Answer</summary>

   7 — the most recent seven due days. Older missed days are deliberately left for a person, so a recovering system doesn't bury the reader in stale summaries.

   </details>

4. <!-- q: open id="08611b79" -->
   Why does the slot computation subtract the run hour before taking the date (`last_due_day`), instead of just using today's date?

   <details><summary>Answer</summary>

   At 05:30 Lagos the 06:00 summary for "yesterday" is not due yet, but today's date minus one day would say it is — and in the small hours the run for the day just ended must not fire early. Subtracting the run hour moves "now" to just before the schedule's daily boundary, so the arithmetic stays honest at every hour.

   </details>

5. <!-- q: mcq id="07be63c2" -->
   A worker takes over a slot after its holder's lease expired, then the original holder wakes up and calls `finish`. What happens?

   - [x] Nothing: `finish` checks the holder name, which is now the new worker's, so the stale finish matches no row
   - [ ] The slot is marked finished under the new holder
   - [ ] The new holder's lease is cancelled
   - [ ] Postgres raises a conflict error

   <details><summary>Answer</summary>

   Holder names are the ownership check: `finish` and `release` only touch rows whose `worker` still equals the caller. The displaced worker's late finish is a no-op, and the new holder finishes (or not) on its own merits.

   </details>

6. <!-- q: open id="808b67d3" -->
   "Did Tuesday's summary run?" — answer it with the machinery of this lesson, in one breath.

   <details><summary>Answer</summary>

   Query `scheduled_runs` for `task = 'daily-summary' AND slot = '<Tuesday's Lagos date>'`: no row means never claimed, a row with `finished_at` NULL means claimed but unfinished (and whose lease/worker it carries), and a finished row is the run — which is also what `GET /admin/schedules` summarises per task.

   </details>

## Practice
<!-- bite: 658f7118-54cc-403b-879a-a5ff4083d115 -->

1. Set the planner's `now` to Wednesday 10:00 Lagos with Sunday–Tuesday unfinished (delete the runs, or backdate), and watch `plan_tick` enqueue the three days oldest-first, exactly once across two ticks.
2. Claim a slot as worker A, expire its lease by hand (`UPDATE scheduled_runs SET lease_until = now() - interval '1 minute'`), claim as worker B, and confirm `attempts` is 2 and A's `finish` is a no-op.

**Done when** the three missed days run once each in order with their own dates in the payload, a finished slot refuses every later claim, a takeover increments attempts and ignores the old holder's finish, and `/admin/schedules` shows the last finished slot per task.

## Before moving on
<!-- bite: b4a8dd0e-c4b5-47ea-9556-adcbbac5de3f -->

Schedules now run once per Lagos day, claim their slot in Postgres whatever crashes happen, catch up by written policy, and answer for themselves afterwards. The worker can be trusted with a timetable — which the next two lessons spend immediately: money first.

**Next:** [[backend/frameworks/flask/05-what-real-products-need/042-payments-and-webhooks-4|Payments and Webhooks 4: Refunds and a Ledger That Balances]]. Double-entry movements for captures and refunds, Paystack's fee in the books, staff refunds that can't over-refund, and a refund job that marks before it sends.

## Related
<!-- bite: ce00dd44-08bc-422e-b990-13eacac3d428 -->

- [[backend/frameworks/flask/05-what-real-products-need/040-background-jobs-2|Previous: Background Jobs and Queues 2]]
- [[backend/frameworks/flask/02-the-core-backend/016-transactions-and-isolation-2|Transactions and Isolation 2]] — conditional updates arbitrating at a key, again

## About this lesson
<!-- bite: d82beccd-d046-4194-86ef-f155337c2718 -->

- **Not run yet:** written from [[backend/frameworks/express/05-what-real-products-need/041-background-jobs-3|Background Jobs and Queues 3]] in Flask idiom (`zoneinfo` named-zone conversion from an injected `now` parameter instead of a clock service; the slot claim as one conditional `ON CONFLICT … DO UPDATE` statement; daily job kinds spelled with the task's hyphen throughout the registry), and not run as a whole. Verified in scratch while writing against real Postgres: first claim wins, second claim while leased returns nothing, finished slots refuse all later claims, an expired lease is taken over with `attempts` incremented and the old holder's `finish` a no-op, `missing_days` excludes finished days, and two `plan_tick` calls at a fixed Lagos morning enqueue each missing day exactly once. Scratch ran on `postgres:16-alpine`; lessons pin `postgres:17` (official runs queued in LIVE-RUNS). Migration added: `014_scheduled_runs.sql`. Contract pin 42 → 43 (admin schedules route, one mount in this subject). This lesson's Next points at Payments and Webhooks 4, completing the jobs arc into the money arc.
- **Level:** Intermediate → Advanced. Lesson 41, part 3 of 3 on background jobs, in [[backend/frameworks/flask/index|Flask]]. Covers the four ways a naive daily schedule fails, Lagos time by name via `zoneinfo`, one run per slot claimed in `scheduled_runs` with lease takeover and holder-checked finish, catch-up policies (every/once/skip) over `missing_days`, schedules as code, and answering "did it run?" from the table.
