---
id: 8923f04b-d7ad-460a-9077-a725971e99d0
---

# Background Jobs and Queues 3: A Scheduler You Can Trust

**A trustworthy schedule runs each named slot once, at the named local time, however many workers there are and however long they were down — and can answer afterwards whether a given slot ran.**

## Before you start
<!-- bite: 78e5c490-82b9-4274-bbf2-193c87e16fe2 -->

You should have the Postgres queue, planner tick, sweeper and polite shutdown from [[backend/frameworks/fastapi/05-what-real-products-need/040-background-jobs-2|Background Jobs and Queues 2]], and the injected `Clock` from [[backend/frameworks/fastapi/04-who-can-do-what/034-testing-1|Testing 1]].

After this lesson you will be able to:

1. Run daily work at 06:00 *Lagos* time everywhere, with `zoneinfo` names instead of fixed offsets or server clocks.
2. Guarantee one run per slot with a Postgres claim — lease, takeover, and finished rows that never rerun.
3. Catch up missed days by an explicit per-schedule policy (every / once / skip), planned from the database's own record.

## What a trustworthy schedule is
<!-- bite: 3055d1ab-463b-49ba-ba9f-7b13e7dd1971 -->

Part 2's planner tick enqueues scheduled jobs by slot name. But four things still go wrong with a daily summary run that simply way: the wrong 06:00, runs twice, missed days, and the wrong day. So how do you schedule work you can trust? Anything less is a timer hoping to be believed.

This is part 3 of 3. We fix the time zone, claim slots in Postgres, plan catch-ups per schedule, and keep schedules as code. Payments and Webhooks 5 adds the second daily task on this machinery.

## Where we stopped
<!-- bite: 0a724a75-4899-4944-acc7-2a7b571b8c83 -->

Part 2's planner enqueues hourly checks and the 10-minute sweeper by slot-named dedupe keys. That stops duplicates while workers are alive. It does not survive a worker dying mid-run (the job retries, fine), a three-day outage (slots pass unclaimed, silently), or a server in UTC calling 06:00 the wrong 06:00.

## Think of it like this
<!-- bite: e7eb5aa0-4756-42e0-bc09-832deb370276 -->

Mama's summary book has one page per day. Each morning's page must be written exactly once: if the cook who writes it falls asleep halfway, someone else finishes *that same page* — never a second page for the same day, never a page for a day that already has one. And the days the shop was closed for a funeral don't get pages written three weeks later; they get whatever policy Mama chose in advance.

`scheduled_runs` is that book. The slot is the page. The lease is "I'm writing this page". Finished is finished.

**Where the picture stops working.** Pages in a book can't be claimed by two people in two towns at once. Rows can be attempted by two workers in two processes — which is why the claim is one conditional `INSERT ... ON CONFLICT` statement and not a read-then-write.

## Terms used in this lesson
<!-- bite: 8118f597-25e8-4060-bff5-6475b0076f6b -->

1. **Slot**: This is the named run of a scheduled task: `daily-summary` for `2026-12-09`. One slot, one run, one row.
2. **Lease**: This is the claim's expiry. A worker holding a slot must finish (or release) before `lease_until`, or another worker may take the slot over.
3. **Catch-up policy**: This is what happens to slots that passed while nothing ran: **every** (run each missed slot), **once** (one run covering everything up to now), or **skip** (let the moment go).

## Step 1: what can still go wrong
<!-- bite: 529f2b67-f147-4ab6-9c74-c61a20b68f3b -->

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
<!-- bite: e48d5693-56d1-4bb4-bf84-e9a77832f82f -->

Python's `zoneinfo` looks zones up by **name** in the system tz database:

```python
from zoneinfo import ZoneInfo

LAGOS = ZoneInfo("Africa/Lagos")
```

Use the name, `Africa/Lagos`, not "UTC+1". Lagos has been UTC+1 all year for decades, but names are how every system looks a zone up, and if a country ever changes its clocks, the name follows the change and a fixed offset doesn't. Every slot computation in this lesson goes through `clock.now().astimezone(LAGOS)` — the injected `Clock` from Testing 1, so tests hold time still with `FakeClock` instead of waiting for a real 06:00.

"Yesterday" is worked out from that same Lagos clock, subtracting the schedule's run hour first so that before 06:00 today's summary isn't due yet:

```python
def last_due_day(now_lagos, run_hour: int) -> date:
    return (now_lagos - timedelta(hours=run_hour)).date() - timedelta(days=1)
```

One clock — the injected one, system time in production — decides for every worker, in the named zone, whatever the container's own zone is.

## Step 3: one run per slot, claimed in Postgres
<!-- bite: 648850d3-2d73-447d-8580-1c95032f6540 -->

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
import socket
from datetime import datetime, timedelta

import asyncpg


class PgScheduledRuns:
    def __init__(self, pool: asyncpg.Pool):
        self._pool = pool
        self.worker_name = f"{socket.gethostname()}-{os.getpid()}"

    async def claim(self, task: str, slot: str, lease_seconds: int = 1800) -> bool:
        """True if this worker now holds the slot: a new row, or a dead run's row taken over."""
        async with self._pool.acquire() as conn:
            row = await conn.fetchrow(
                """INSERT INTO scheduled_runs (task, slot, worker, lease_until)
                   VALUES ($1, $2, $3, now() + make_interval(secs => $4))
                   ON CONFLICT (task, slot) DO UPDATE
                      SET worker = EXCLUDED.worker, lease_until = EXCLUDED.lease_until,
                          attempts = scheduled_runs.attempts + 1, started_at = now()
                    WHERE scheduled_runs.finished_at IS NULL
                      AND scheduled_runs.lease_until < now()
                   RETURNING task""",
                task, slot, self.worker_name, lease_seconds,
            )
            return row is not None

    async def finish(self, task: str, slot: str) -> None:
        async with self._pool.acquire() as conn:
            await conn.execute(
                "UPDATE scheduled_runs SET finished_at = now() WHERE task = $1 AND slot = $2 AND worker = $3",
                task, slot, self.worker_name,
            )

    async def release(self, task: str, slot: str) -> None:          # after a failure: let the retry claim at once
        async with self._pool.acquire() as conn:
            await conn.execute(
                "UPDATE scheduled_runs SET lease_until = now() WHERE task = $1 AND slot = $2 AND worker = $3 AND finished_at IS NULL",
                task, slot, self.worker_name,
            )
```

The claim is one statement, so two workers can't both win. Postgres decides at the primary key:

1. **No row yet**: the `INSERT` succeeds. This worker holds the slot.
2. **A row, finished**: the `WHERE` is false, nothing changes, no row returns. Done is done.
3. **A row, lease still running**: also nothing. Someone is working on it.
4. **A row, lease ended, not finished**: the worker that held it is presumed dead. The `UPDATE` takes it over and counts the attempt.

And a small wrapper that every slot job goes through, in the same file:

```python
async def once_per_slot(runs: PgScheduledRuns, task: str, slot: str, work, lease_seconds: int = 1800):
    if not await runs.claim(task, slot, lease_seconds):
        return "skipped"
    try:
        result = await work()
        await runs.finish(task, slot)
        return result
    except Exception:
        await runs.release(task, slot)
        raise                    # the queue retries it, and the retry can claim straight away
```

The worker's name is its host name plus its process id (`socket.gethostname()` + `os.getpid()`), so two workers on one machine are still two names. `finish` and `release` check the name, so a slow worker that wakes up after its slot was taken over can't touch the new holder's row.

## Seeing a slot claimed
<!-- bite: bd412f99-5e2a-4461-827b-a9d1be4ea7a9 -->

One slot, three workers, and a crash.

![One summary per day, whatever crashes happen: worker A claims the 9 December slot at 06:00; the same job run again on B a minute later finds the lease held and skips; A dies, the 30-minute lease ends, B takes over as attempt 2 and finishes; a claim after that finds the slot finished and does nothing](../../../images/fa-timetable.svg)

## Step 4: the runs you missed
<!-- bite: d1d9474f-4457-4705-81ea-7961c0a90bcb -->

What should happen to slots that passed while nothing ran? There's no single right answer; it depends on the job. So each schedule gets a **catch-up policy**, written down next to it:

1. **Every**: each slot is its own piece of work. Monday's summary and Tuesday's summary are two different emails. Run each missed slot, oldest first.
2. **Once**: the job always looks at "everything up to now". The hourly payment check after a 3-hour outage only needs one run, which sees all 3 hours.
3. **Skip**: the moment has gone. A "lunch is ready" text at 11:30 that would go out at 15:00 is worse than none.

Part 2's planner behaves like "once, late" by default. For the summary we need "every", so the planner asks Postgres which days are due and not finished. The runs store gains the query (the day arithmetic is Python's, the finished check is SQL's):

```python
async def missing_days(self, task: str, last_due: date, keep_days: int) -> list[str]:
    first = last_due - timedelta(days=keep_days - 1)
    async with self._pool.acquire() as conn:
        rows = await conn.fetch(
            """SELECT to_char(d, 'YYYY-MM-DD') AS day
                 FROM generate_series($1::date, $2::date, interval '1 day') AS d
                WHERE NOT EXISTS (
                  SELECT 1 FROM scheduled_runs r
                   WHERE r.task = $3 AND r.slot = to_char(d, 'YYYY-MM-DD') AND r.finished_at IS NOT NULL)
                ORDER BY d""",
            first, last_due, task,
        )
        return [row["day"] for row in rows]
```

## Step 5: schedules as code, and "did it run?"
<!-- bite: 4174b316-4eca-4136-96d6-e83f92a7eab3 -->

The planner turns missing days into jobs. Schedules live in one list, `app/jobs/schedules.py`, and the worker's planner tick (part 2's 60-second loop, now slot-aware) reads it:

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
async def plan_tick(deps) -> dict:
    now_lagos = deps.clock.now().astimezone(LAGOS)
    planned = []
    for schedule in SCHEDULES:
        last_due = last_due_day(now_lagos, schedule.hour)
        if schedule.catch_up == "every":
            days = await deps.runs.missing_days(schedule.task, last_due, keep_days=7)
        elif schedule.catch_up == "once":
            days = [last_due.isoformat()] if await deps.runs.missing_days(schedule.task, last_due, 1) else []
        else:  # skip: only today's slot, only in its minute window
            due = now_lagos.replace(hour=schedule.hour, minute=schedule.minute, second=0, microsecond=0)
            days = [last_due.isoformat()] if now_lagos >= due and not await deps.runs.missing_days(schedule.task, last_due, 1) else []
        for day in days:
            await deps.jobs.enqueue(schedule.task, {"day": day}, dedupe_key=f"{schedule.task}-{day}")
            planned.append(day)
    return {"planned": planned}
```

Three details:

1. **The dedupe key names the day**, so planning twice queues nothing new — and the *slot claim* (Step 3) is what stops a queued-twice-anyway job running twice. Two layers, each honest about the other's job.
2. **A week at most** (`keep_days=7`). After a month-long outage, 30 summaries in a row would bury Mama's inbox. Older days are left for a person to decide about.
3. **The planner also runs when the worker starts**: after the schedules load, one `plan_tick` runs immediately. A worker coming back from an outage catches up at once, instead of waiting for tomorrow's 06:00.

And the daily-summary processor itself goes through the slot wrapper, with the day from the *job*, not the clock:

```python
async def daily_summary(deps, payload: dict) -> str:
    return await once_per_slot(
        deps.runs, "daily-summary", payload["day"],
        lambda: send_daily_summary(deps, payload["day"]),
    )
```

`send_daily_summary` reads that day's paid orders, with the Lagos day turned into two moments by Postgres (`paid_at` is `timestamptz`, so the range is exact): `WHERE paid_at >= $1::date::timestamp AT TIME ZONE 'Africa/Lagos' AND paid_at < ($1::date + 1)::timestamp AT TIME ZONE 'Africa/Lagos'`. The day comes from the job, so Monday's summary says Monday's numbers even when it's sent on Wednesday.

"Did it run?" is then one query — and one admin route behind the staff gate from Authorization 1, returning each schedule with its last finished slot (`SELECT task, max(slot) ... WHERE finished_at IS NOT NULL GROUP BY task`). Retiring a schedule is deleting its line from `SCHEDULES`: the planner stops planning it, finished rows stay as history, and nothing else changes. (This route adds one operation per mount: pin 73 → **76** on regeneration.)

## The Python in this lesson
<!-- bite: f27be4a1-1de8-45c9-be31-d8268c10209b -->

1. **`ZoneInfo("Africa/Lagos")`**: A named zone from the system tz database. `astimezone(LAGOS)` converts any aware datetime into it; offsets are computed per-date, so DST-rule changes follow the database, not your code.
2. **`INSERT ... ON CONFLICT DO UPDATE ... WHERE`**: The conditional-upsert claim: insert when absent, update only when unfinished-and-expired, otherwise return nothing. One statement is the atomicity — no read-then-write window for two workers.
3. **`socket.gethostname()` + `os.getpid()`**: A worker identity that is unique per process per machine, stored on the row so `finish`/`release` can refuse to touch another holder's claim.
4. **`generate_series($1::date, $2::date, interval '1 day')`**: Postgres generates the day range; bound dates keep it parameterised. `to_char` renders each day in the slot's `YYYY-MM-DD` shape.
5. **A frozen `Schedule` dataclass in a list**: Schedules as data, reviewed like code — adding, retiring or re-policing a task is a one-line diff in a table everyone can read.

## Your project so far
<!-- bite: 48cc305e-df0f-480d-850c-057caca10a75 -->

```text
mama-put/
├── migrations/
│   └── 014_scheduled_runs.sql      ← NEW: one row per (task, slot), lease, attempts, finished_at
├── openapi.json                    ← regenerated: 76 operations (schedules route x3)
└── app/
    ├── factory.py                  ← admin router gains GET /schedules (staff-gated)
    └── jobs/
        ├── schedules.py            ← NEW: SCHEDULES as code (task, hour, catch_up)
        ├── runs.py                 ← NEW: claim/finish/release + missing_days (PgScheduledRuns)
        ├── processors.py           ← daily_summary through once_per_slot
        └── worker_loop.py          ← planner tick slot-aware; runs once at startup
```

## Common mistakes
<!-- bite: 8f1cc542-790d-44cd-8066-82f7a5542b7b -->

1. **Fixed offsets instead of zone names.** `"UTC+1"` breaks the day Lagos ever changes its clocks; `ZoneInfo("Africa/Lagos")` follows the tz database.
2. **Trusting the dedupe key to stop double *runs*.** It stops double *queueing*. Only the slot claim stops double *running* after a stall.
3. **Letting `finish` ignore who holds the slot.** Without the worker check, a zombie worker finishing late overwrites the new holder's row.
4. **Catch-up without a bound.** `keep_days=7` (or your equivalent) is a decision: how much backlog is worth replaying after a long outage is a product call, made in code.
5. **Reading "yesterday" off job-run time.** The slot's day comes from the job payload (planned), never from `now()` inside the processor.

## Check your understanding
<!-- bite: f3c999c9-5974-4065-ba4b-2331cf800258 -->

Try each one before you open the answer.

1. <!-- q: open id="44d3ce37" -->
   The summary is scheduled for 06:00. The web container runs in UTC, the laptop in Lagos time. What does `{hour: 6}` alone do wrong, and what fixes it?

   <details><summary>Answer</summary>

   It fires at 06:00 container-local time — 07:00 Lagos in the container, 06:00 Lagos on the laptop. Computing slots through `ZoneInfo("Africa/Lagos")` (from the injected clock) makes 06:00 mean 06:00 Lagos everywhere.

   </details>

2. <!-- q: mcq id="a323c1f4" -->
   Worker B claims a slot whose row exists, is unfinished, and whose lease is still running. What does the claim statement do?

   - [x] Changes nothing and returns no row — B skips the job
   - [ ] Takes the slot over immediately
   - [ ] Queues a second copy of the job
   - [ ] Errors, so B retries the whole tick

   <details><summary>Answer</summary>

   The `WHERE finished_at IS NULL AND lease_until < now()` is false for a live lease, so the `ON CONFLICT DO UPDATE` matches nothing: exactly one holder at a time, by construction.

   </details>

3. <!-- q: gap id="21379ae5" answers="lease" -->
   A worker dies holding a slot. Another worker can only take it over once the slot's ___ has expired.

   <details><summary>Answer</summary>

   The lease (`lease_until`). Until then the slot looks legitimately held; after it, the conditional update takes it with `attempts + 1`.

   </details>

4. <!-- q: exact id="4ba2b546" answer="7" accept="seven" -->
   The planner looks back at most how many days for missed daily summaries (`keep_days`)?

   <details><summary>Answer</summary>

   7 days — `missing_days(task, last_due, keep_days=7)`. Older gaps are a human decision, not a replay storm.

   </details>

5. <!-- q: open id="04d3295c" -->
   Workers are down Monday 05:00 to Wednesday 10:00. What does the daily-summary planner do on recovery, and why does the hourly payment check behave differently?

   <details><summary>Answer</summary>

   Daily summary is `every`: the planner finds the three unfinished days and enqueues one job each, oldest first, run at startup tick. The hourly check is `once`: one run now sees all accumulated hours, so replaying each missed hour separately would be pointless work.

   </details>

## Practice
<!-- bite: f5564d70-59d8-49af-ae81-5c48c701fdd7 -->

1. Set the daily summary's hour to two minutes from now (in Lagos terms, via your `FakeClock` in a scratch run first), stop the worker, let the slot pass, then start it and watch the planner catch up exactly that day — once.
2. Kill a worker mid-summary (start a slow scratch processor holding a slot, `SIGKILL` it), start a second worker, and watch the takeover happen only after the lease expires; check `attempts` incremented and `finished_at` set once.

**Done when** a passed slot recovers exactly once after downtime, a finished slot never reruns however often the planner ticks, the schedules route shows the last finished day per task, and both behaviours hold with the clock held by `FakeClock` in a test script (no real waiting).

## Before moving on
<!-- bite: 45013501-3010-4c82-9b8d-2721a6a6c62c -->

Daily work now runs once per Lagos day, survives outages by policy, and can prove afterwards whether it ran. Part 2's remaining piece — Payments and Webhooks 4 — reuses this queue for refunds and this ledger discipline for money, where "ran twice" stops being an annoyance and becomes a loss.

**Next:** [[backend/frameworks/fastapi/05-what-real-products-need/042-payments-and-webhooks-4|Payments and Webhooks 4: Refunds and a Ledger That Balances]]. Money only moves when Paystack says it processed, and every kobo is accounted for twice — once in the entries, once in the balance they imply.

## Related
<!-- bite: 598a4919-9fd4-4539-9ecf-7cc8b80928d8 -->

- [[backend/frameworks/fastapi/05-what-real-products-need/040-background-jobs-2|Previous: Background Jobs and Queues 2]]
- [[backend/05-database-internals/13-migrations-on-a-live-table/index|Migrations on a Live Table]] — the lock vocabulary this lesson's claims reuse

## About this lesson
<!-- bite: 46c5f298-28ca-44e1-823e-98a206593f49 -->

- **Not run yet:** written from [[backend/frameworks/express/05-what-real-products-need/041-background-jobs-3|Background Jobs and Queues 3]] adapted to the Postgres queue, and not run. Lagos time is `zoneinfo.ZoneInfo("Africa/Lagos")` over the injected `Clock` from Testing 1 (no server-local clocks anywhere in slot computations); slot claiming is the conditional-upsert pattern already taught three times in this subject (last plate, refresh single-use, idempotency claim), here with a lease and worker-name guard. Migration added: `014_scheduled_runs.sql`. The schedules admin route takes the contract pin 73 → 76. Live-check risks: `ON CONFLICT DO UPDATE ... WHERE` returning semantics in asyncpg, `generate_series` date binding, worker-name uniqueness assumptions, and planner tick behaviour when the clock crosses a slot boundary mid-tick.
- **Level:** Intermediate → Advanced. Lesson 41, part 3 of 3 on background jobs, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers Lagos time via `zoneinfo`, one run per slot claimed in Postgres with leases and takeover, catch-up policies (every/once/skip), a slot-aware planner, and schedules as code with a "did it run?" admin view.
