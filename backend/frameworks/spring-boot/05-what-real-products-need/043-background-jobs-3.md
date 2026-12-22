---
id: d12ce6c4-1015-4151-9e10-104626a456ec
---

# Background Jobs and Queues 3: A Scheduler You Can Trust

**A trustworthy schedule is a list of named slots, each claimed exactly once in shared storage, computed in the named time zone from one clock, with a written policy for the slots that passed while nobody ran.**

## Before you start
<!-- bite: 41881986-e787-4ea9-a3f2-ff1ae796d2e7 -->

You should have delayed jobs, the planner tick and the sweeper from [[backend/frameworks/spring-boot/05-what-real-products-need/042-background-jobs-2|Background Jobs and Queues 2: Using Jobs Safely]].

After this lesson you will be able to:

1. Compute Lagos days by zone name with `ZoneId.of("Africa/Lagos")`, from the injected `Clock`, never the server's zone.
2. Claim one run per slot in Postgres (`scheduled_runs`), with leases, takeover and a finish that later claims respect.
3. Give each schedule a catch-up policy — every, once, or skip — wake it with `@Scheduled` but arbitrate it in the database, and answer "did it run?" from the table.

## What a trustworthy schedule is
<!-- bite: 7ac92edd-4d97-481c-a725-0581629bd1db -->

Part 2's planner names slots in dedupe keys, so a slot is never queued twice. But queued-twice-anyway jobs still exist, workers still die mid-run, and three-day outages still lose days. So how does a daily job run exactly once per day, in Lagos time, and catch up honestly? "It runs at 06:00" is not a schedule; it's a hope with a clock emoji.

This is part 3 of 3. We fix the four holes in part 2's planner one at a time, and the machinery built here is exactly what the morning reconciliation of the payments arc will schedule itself with, later.

## Where we stopped
<!-- bite: 527e9e1c-21c5-4536-9b12-78b676318784 -->

Part 2's planner enqueues maintenance slots by name, and dedupe stops double-queueing. But queueing isn't running: a job can be queued once and run twice (crash after the work, lease expires, another worker runs it), run in the wrong zone, or never run at all for the days every worker was down. The daily summary Mama actually cares about needs all four holes plugged.

## Think of it like this
<!-- bite: 733c2864-61e0-4622-bbbb-6a54da9c6ba0 -->

The order pad from part 1 has a page per day. The daily summary is a line that must be ticked exactly once per page: if the runner who took that page goes home sick halfway, the next runner takes the same page over — but nobody ever does Monday's page twice, and nobody works from yesterday's page number today. The page numbers are Lagos days, written on the pad in Lagos ink, whatever town the kitchen happens to be parked in.

**Where the picture stops working.** A pad page doesn't expire. Our slot claims do — a lease — because a runner who looks dead but is merely slow must have his page taken over eventually, and the takeover is counted and visible instead of silent.

## Terms used in this lesson
<!-- bite: a9562792-42d3-41c3-ab53-479443b216db -->

1. **Slot**: This is one named run of one task: `daily-summary` for `2026-12-09`. A slot is a day, in Lagos time, for daily jobs.
2. **Catch-up policy**: This is the written answer to "a slot passed while nothing ran": run every missed slot (`every`), run once for everything up to now (`once`), or let the moment go (`skip`).
3. **Claim**: This is taking a slot in `scheduled_runs`: one row, one holder, one lease. Finished is finished forever.

## Step 1: what can still go wrong
<!-- bite: 85f7a9f3-1668-4005-90e6-1a9f9b54925b -->

Here is the daily summary the simple way, as a schedule in code:

```java
record Schedule(String task, int hour, int minute, CatchUp catchUp) {
}
```

and a planner that enqueues it when the clock passes 06:00, counting "yesterday" from whenever it runs. Four things go wrong with that:

1. **The wrong 06:00.** A schedule read in the server's time zone runs at 06:00 in whatever zone the container happens to be. Your laptop is on Lagos time; a Docker container is usually on UTC. The email arrives at 7.
2. **Twice.** Jobs run at least once. A worker that dies mid-run, or stalls past its lease, gets its job run again — possibly by another worker, possibly overlapping the first.
3. **Missed days.** If every worker is down from Monday 05:00 to Wednesday 10:00, a naive planner runs the schedule once, late, when a worker comes back. Two summaries are never sent.
4. **The wrong day.** That late run on Wednesday at 10:00 counts "yesterday", which is Tuesday. Sunday's and Monday's numbers are never sent at all.

Steps 2 to 4 fix these one at a time. And one sentence of posture before the fixes, because it decides where the machinery lives: **`@Scheduled` merely wakes the planner; Postgres arbitrates.** A scheduled method firing in N worker copies is fine — waking is cheap and dedupe makes it harmless — but the run itself is claimed in the table, by a conditional insert whose primary key admits exactly one winner. The scheduler is the alarm clock; the database is the pad.

## Step 2: Lagos time, by name
<!-- bite: f011e3e8-5dc3-40c4-9e6f-f9b9c67c2951 -->

Java's `java.time` looks zones up by **name**:

```java
static final java.time.ZoneId LAGOS = java.time.ZoneId.of("Africa/Lagos");
```

Use the name, `Africa/Lagos`, not a `+01:00` offset. Lagos has been UTC+1 all year for decades, but names are how every system looks a zone up, and if a country ever changes its clocks, the name follows the change and a fixed offset doesn't. Every slot computation in this lesson goes through `ZonedDateTime.ofInstant(now, LAGOS)` on the injected `Clock`'s instant — the planner takes its moment from the seam, so tests hold time still with a fixed instant instead of waiting for a real 06:00. (Production's clock is the system clock in UTC; the conversion to Lagos happens in exactly one place.)

"Yesterday" is worked out from that same Lagos clock, subtracting the schedule's run hour first so that before 06:00 today's summary isn't due yet:

```java
    static java.time.LocalDate lastDueDay(java.time.ZonedDateTime nowLagos, int runHour) {
        return nowLagos.minusHours(runHour).toLocalDate().minusDays(1);
    }
```

One clock — the injected one, system time in production — decides for every worker, in the named zone, whatever the container's own zone is. The batch diagram script asserts the shape over a DST-less week: seven Lagos dates, every 06:00 slot at 05:00 UTC, offsets never moving — and at 05:30 Lagos the last due day is still the day before yesterday, because the run hour is subtracted first.

## Step 3: one run per slot, claimed in Postgres
<!-- bite: 365cc2f3-12ec-48ac-9603-ec9db1f353ae -->

A dedupe key stops the same job being queued twice. It can't stop a job being run twice, after a stall or a crash. So the run itself must be claimed somewhere that never forgets: Postgres. The Flyway derivation, printed because the numbering is a promise: V010 payments, V011 received events, V012 deliveries, V013 jobs, part 2 needed none (delayed work rode `available_at`, the sweeper rode existing tables), so this lesson's migration is **V014** — `src/main/resources/db/migration/V014__scheduled_runs.sql`:

```sql
CREATE TABLE scheduled_runs (
  task        text NOT NULL,
  slot        text NOT NULL,
  worker      text NOT NULL,
  attempts    integer NOT NULL DEFAULT 1,
  started_at  timestamptz NOT NULL DEFAULT now(),
  lease_until timestamptz NOT NULL,
  finished_at timestamptz,
  PRIMARY KEY (task, slot)
);
```

The primary key is `(task, slot)`, so a slot can only ever have one row. That row is Mama's page in the book: started, by whom, until when, and whether it's finished. It's also the history: "did the 7 December summary go out, and when?" is now a query.

`jobs/ScheduledRuns.java` — the claim store behind the usual pair, with the PostgreSQL twin printed and a synchronized in-memory twin (`@Profile("!postgres")`) for tests:

```java
package com.mamaput.mamaput.jobs;

import java.time.LocalDate;
import java.util.List;
import java.util.Map;

public interface ScheduledRuns {

    /** True if this worker now holds the slot: a new row, or a dead run's row taken over. */
    boolean claim(String task, String slot, String workerName);

    void finish(String task, String slot, String workerName);

    /** After a failure: let the retry claim at once instead of waiting out the lease. */
    void release(String task, String slot, String workerName);

    /** Due days in [lastDue - keepDays + 1, lastDue] with no finished row, oldest first. */
    List<LocalDate> missingDays(String task, LocalDate lastDue, int keepDays);

    /** Last finished slot per task, for the admin view. */
    Map<String, String> lastFinishedSlots();
}
```

```java
package com.mamaput.mamaput.jobs;

import java.net.InetAddress;
import java.net.UnknownHostException;
import java.sql.Timestamp;
import java.time.Duration;
import java.time.LocalDate;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Repository;

@Repository
@Profile("postgres")
public class PgScheduledRuns implements ScheduledRuns {

    private static final Duration LEASE = Duration.ofMinutes(30);

    private final NamedParameterJdbcTemplate jdbc;

    public PgScheduledRuns(NamedParameterJdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    public static String workerName() {
        String host;
        try {
            host = InetAddress.getLocalHost().getHostName();
        } catch (UnknownHostException ex) {
            host = "localhost";
        }
        return host + "-" + ProcessHandle.current().pid();
    }

    @Override
    public boolean claim(String task, String slot, String workerName) {
        List<Map<String, Object>> won = jdbc.queryForList(
                "INSERT INTO scheduled_runs (task, slot, worker, lease_until) "
                        + "VALUES (:task, :slot, :worker, now() + make_interval(secs => :leaseSeconds)) "
                        + "ON CONFLICT (task, slot) DO UPDATE "
                        + "SET worker = EXCLUDED.worker, lease_until = EXCLUDED.lease_until, "
                        + "attempts = scheduled_runs.attempts + 1, started_at = now() "
                        + "WHERE scheduled_runs.finished_at IS NULL "
                        + "AND scheduled_runs.lease_until < now() "
                        + "RETURNING task",
                Map.of("task", task, "slot", slot, "worker", workerName,
                        "leaseSeconds", LEASE.toSeconds()));
        return !won.isEmpty();
    }

    @Override
    public void finish(String task, String slot, String workerName) {
        jdbc.update(
                "UPDATE scheduled_runs SET finished_at = now() "
                        + "WHERE task = :task AND slot = :slot AND worker = :worker",
                Map.of("task", task, "slot", slot, "worker", workerName));
    }

    @Override
    public void release(String task, String slot, String workerName) {
        jdbc.update(
                "UPDATE scheduled_runs SET lease_until = now() "
                        + "WHERE task = :task AND slot = :slot AND worker = :worker "
                        + "AND finished_at IS NULL",
                Map.of("task", task, "slot", slot, "worker", workerName));
    }

    @Override
    public List<LocalDate> missingDays(String task, LocalDate lastDue, int keepDays) {
        LocalDate first = lastDue.minusDays(keepDays - 1L);
        return jdbc.query(
                "SELECT to_char(d, 'YYYY-MM-DD') AS slot "
                        + "FROM generate_series(CAST(:first AS date), CAST(:lastDue AS date), interval '1 day') AS d "
                        + "WHERE NOT EXISTS ("
                        + "  SELECT 1 FROM scheduled_runs r "
                        + "  WHERE r.task = :task AND r.slot = to_char(d, 'YYYY-MM-DD') "
                        + "  AND r.finished_at IS NOT NULL) "
                        + "ORDER BY d",
                Map.of("task", task, "first", first, "lastDue", lastDue),
                (rs, rowNum) -> LocalDate.parse(rs.getString("slot")));
    }

    @Override
    public Map<String, String> lastFinishedSlots() {
        Map<String, String> finished = new HashMap<>();
        jdbc.query(
                "SELECT task, max(slot) AS slot FROM scheduled_runs "
                        + "WHERE finished_at IS NOT NULL GROUP BY task",
                Map.of(),
                (rs, rowNum) -> finished.put(rs.getString("task"), rs.getString("slot")));
        return finished;
    }
}
```

The claim is one statement, so two workers can't both win. Postgres decides at the primary key:

1. **No row yet**: the `INSERT` succeeds. This worker holds the slot.
2. **A row, finished**: the `WHERE` is false, nothing changes, no row returns. Done is done.
3. **A row, lease still running**: also nothing. Someone is working on it.
4. **A row, lease ended, not finished**: the worker that held it is presumed dead. The `UPDATE` takes it over and counts the attempt.

And a small wrapper that every slot job goes through, in `jobs/OncePerSlot.java`:

```java
package com.mamaput.mamaput.jobs;

import java.util.function.Supplier;

public final class OncePerSlot {

    private OncePerSlot() {
    }

    public static String run(ScheduledRuns runs, String task, String slot, String workerName,
                             Supplier<String> work) {
        if (!runs.claim(task, slot, workerName)) {
            return "skipped";
        }
        try {
            String result = work.get();
            runs.finish(task, slot, workerName);
            return result;
        } catch (RuntimeException ex) {
            runs.release(task, slot, workerName);
            throw ex;   // the queue retries it, and the retry can claim straight away
        }
    }
}
```

The worker's name is its host name plus its process id, so two workers on one machine are still two names. `finish` and `release` check the name, so a slow worker that wakes up after its slot was taken over can't touch the new holder's row.

## Worked example 1: one slot, three workers, one crash
<!-- bite: 5439cafa-6993-4d80-8f35-6043fe31a23f -->

The slot is `daily-summary` for `2026-12-09`, lease 30 minutes:

| Moment | Caller | Claim result | Row afterwards |
|---|---|---|---|
| 06:00 | worker A (`host-a`) | inserts | attempts 1, holder A, lease to 06:30 |
| 06:01 | worker B (`host-b`) | no row returned | unchanged — B's job reports `"skipped"` |
| 06:31 | worker B retries (lease expired, A presumed dead) | takeover update | attempts **2**, holder B, lease to 07:01 |
| 06:40 | worker A wakes, calls `finish` | matches no row (holder is B) | unchanged |
| 06:45 | worker B calls `finish` | 1 row updated | `finished_at` set |
| 06:46 | anyone | no row returned, forever | finished is finished |

Counts: one completed run, one takeover, one ignored stale finish, zero double sends. The batch diagram script models exactly this sequence and asserts each transition; the scratch run of this claim SQL against a real database observed the same answers, including the plain duplicate insert refused by the primary key with SQLSTATE 23505.

## Seeing a slot claimed
<!-- bite: 74e0cf40-d69d-4436-9dff-51104e8ac5c4 -->

One slot, three workers, and a crash.

![One run per Lagos day: worker A claims the daily-summary slot, a second worker claim finds the lease held and skips, A dies and after the lease expires B takes over as attempt two and finishes, a stale finish from A matches no row, and any claim after finish finds the slot done forever.](../../../images/sb7-slot-claim.svg)

## Step 4: the runs you missed — catch-up policies
<!-- bite: afc50bff-1a6f-49eb-8fa9-79f6d5b06f60 -->

What should happen to slots that passed while nothing ran? There's no single right answer; it depends on the job. So each schedule gets a **catch-up policy**, written down next to it:

1. **Every**: each slot is its own piece of work. Monday's summary and Tuesday's summary are two different emails. Run each missed slot, oldest first.
2. **Once**: the job always looks at "everything up to now". The hourly payment check after a 3-hour outage only needs one run, which sees all 3 hours.
3. **Skip**: the moment has gone. A "lunch is ready" text at 11:30 that would go out at 15:00 is worse than none.

Part 2's planner behaves like "once, late" by accident. For the summary we need "every", so the planner asks Postgres which days are due and not finished — `missingDays` above, the day arithmetic in Java, the finished check in SQL — and `Planner` grows its schedule list and its policy switch. This lesson's version of `Planner` replaces part 2's `plan` (the maintenance slots from part 2 stay, unchanged, in the same method):

```java
    public enum CatchUp {
        EVERY, ONCE, SKIP
    }

    public record Schedule(String task, int hour, int minute, CatchUp catchUp) {
    }

    public static final List<Schedule> SCHEDULES = List.of(
            new Schedule("daily-summary", 6, 0, CatchUp.EVERY));

    static final int KEEP_DAYS = 7;

    private final ScheduledRuns runs;
    // ...store and clock from part 2, constructor gains runs...

    public java.util.List<String> plan(java.time.Instant now) {
        // Part 2's maintenance slots, unchanged: dedupe keys name the slot.
        store.enqueue("check_unsettled", "{}",
                "check-unsettled-" + HOUR_SLOT.format(now), 0);
        java.time.Instant bucket = now.minusSeconds(now.getEpochSecond() % 600);
        store.enqueue("sweep_lost", "{}",
                "sweep-lost-" + TEN_MINUTE_SLOT.format(bucket), 0);

        java.time.ZonedDateTime nowLagos = java.time.ZonedDateTime.ofInstant(now, LAGOS);
        java.util.List<String> planned = new java.util.ArrayList<>();
        for (Schedule schedule : SCHEDULES) {
            java.time.LocalDate lastDue = lastDueDay(nowLagos, schedule.hour());
            java.util.List<java.time.LocalDate> days = switch (schedule.catchUp()) {
                case EVERY -> runs.missingDays(schedule.task(), lastDue, KEEP_DAYS);
                case ONCE -> {
                    var missing = runs.missingDays(schedule.task(), lastDue, 1);
                    yield missing.isEmpty() ? List.of() : List.of(lastDue);
                }
                case SKIP -> {
                    java.time.ZonedDateTime dueToday = nowLagos
                            .withHour(schedule.hour()).withMinute(schedule.minute())
                            .withSecond(0).withNano(0);
                    var missing = runs.missingDays(schedule.task(), lastDue, 1);
                    yield (!nowLagos.isBefore(dueToday) && !missing.isEmpty())
                            ? List.of(lastDue) : List.of();
                }
            };
            for (java.time.LocalDate day : days) {
                store.enqueue(schedule.task(), "{\"day\":\"" + day + "\"}",
                        schedule.task() + "-" + day, 0);
                planned.add(day.toString());
            }
        }
        return planned;
    }
```

Three details, each argued with its counts:

1. **The dedupe key names the day**, so planning twice queues nothing new — and the slot claim (Step 3) is what stops a queued-twice-anyway job running twice. Two layers, each honest about the other's job.
2. **A week at most** (`KEEP_DAYS = 7`). After a ten-day outage the planner enqueues the most recent seven due days — seven jobs, not ten: 7 = min(missed, 7). Older days are left for a person to decide about, because thirty stale summaries burying Mama's inbox helps nobody, and "every" unbounded is a policy nobody actually chose.
3. **The planner also runs when the worker starts**: `Planner` implements `ApplicationRunner`, whose `run` calls `plan(clock.instant())` once — a worker returning from an outage catches up at once instead of waiting for tomorrow's 06:00. The `@Scheduled` tick then keeps planning every minute, and dedupe makes the overlap harmless. This is the posture from Step 1 in code: `@Scheduled` wakes, Postgres arbitrates, the startup run is just the first wake.

## Worked example 2: the outage, counted
<!-- bite: fa7fe28d-1cd4-47cc-933d-61fdabb12b64 -->

Every worker is down from Tuesday 2026-12-08 05:00 to Friday 2026-12-11 10:00, Lagos time. The Sunday slot (for 2026-12-06, due Monday 06:00) finished before the outage. A worker comes back Friday 10:00 and its startup `plan` runs:

| Step | Working | Result |
|---|---|---|
| `nowLagos` | `ZonedDateTime.ofInstant(Fri 09:00Z, Africa/Lagos)` | Fri 2026-12-11 10:00 |
| `lastDueDay`, run hour 6 | (Fri 10:00 − 6 h) = Fri 04:00 → date Fri, minus 1 day | **Thu 2026-12-10** |
| Window, keep 7 | Thu − 6 days … Thu | 2026-12-04 … 2026-12-10 |
| Finished in window | through Sun 2026-12-06 | exclude 04, 05, 06 |
| Missing | the rest, oldest first | **Mon 07, Tue 08, Wed 09, Thu 10 — 4 jobs** |

Four jobs, each carrying its own day in the payload, each run through the slot claim: Friday morning sees Monday's, Tuesday's, Wednesday's and Thursday's summaries, in order, none doubled, and Friday's own summary is not due until Saturday 06:00. Had the outage lasted ten days, the same arithmetic enqueues exactly the last seven due days — the cap is the policy, printed above the loop rather than discovered in an inbox.

## Seeing the catch-up
<!-- bite: 15891ab5-1a0e-46ef-af6e-fdf8af104b24 -->

The outage from the worked example, and the planner's answer to it.

![Catch-up after an outage in Lagos time: workers return Friday at 10:00 after being down since Tuesday, the last due day is Thursday, the planner finds the four unfinished due days Monday to Thursday and enqueues each oldest first with its own day in the payload, capped at seven days however long the outage lasted.](../../../images/sb7-catchup.svg)

## Step 5: schedules as code, and "did it run?"
<!-- bite: ebfee5c3-43e8-45c9-8fb9-721b3f4abdac -->

The daily-summary processor goes through the slot wrapper, with the day from the job, not the clock:

```java
    public String dailySummary(Job job) throws Exception {
        String day = objectMapper.readTree(job.payloadJson()).get("day").asText();
        return OncePerSlot.run(runs, "daily-summary", day, PgScheduledRuns.workerName(),
                () -> sendDailySummary(java.time.LocalDate.parse(day)));
    }

    private String sendDailySummary(java.time.LocalDate day) {
        var summary = payments.summarizeDay(day);
        mailer.send(summaryEmail,
                "Mama Put daily summary for " + day,
                summary.paidOrders() + " paid orders, ₦" + (summary.totalKobo() / 100)
                        + " taken on " + day + ".");
        return "sent";
    }
```

(`Processors` gains the `ScheduledRuns` store and the summary address — `@Value("${mama.put.summary-email:mama@example.com}")` — by constructor injection, appended after part 2's five: the Testing-1-style constructions of `Processors` in tests gain those two arguments in this same change, nulls where the test never touches them, exactly as part 2's test already does for its five; the worker's kind table gains `"daily-summary"` at concurrency 1 and `runOne`'s switch gains its case, so the string scheduled under is the string that runs. `summarizeDay` joins `PaymentsRepository` in this lesson: one `SELECT count(*), coalesce(sum(amount_kobo), 0)` over `status = 'succeeded'` with `settled_at` in the Lagos day's range — `(CAST(:day AS date)::timestamp AT TIME ZONE 'Africa/Lagos')` to the same expression a day later — returning a `DaySummary` record. (The interface growing means the hand fake in part 2's `ProcessorsTest` grows with it — one `summarizeDay` returning `new DaySummary(0, 0)` — the fake breaking loudly when an interface grows, Testing 1's compile gate doing its honest work.) The day comes from the job, so Monday's summary says Monday's numbers even when it's sent on Friday.)

"Did it run?" is then one query — and one admin route beside part 2's counts, behind the same `JOBS_READ` permission (part 2 argued for a permission of its own; schedules and queues are the same staff question, so they share it rather than minting a second action for a second look at the worker):

```java
    public record ScheduleStatus(String task, String lastFinishedSlot) {
    }

    @GetMapping("/schedules")
    @RequiresPermission(Action.JOBS_READ)
    public Envelope<List<ScheduleStatus>> schedules(AuthUser currentUser) {
        Map<String, String> finished = runs.lastFinishedSlots();
        return new Envelope<>(Planner.SCHEDULES.stream()
                .map(schedule -> new ScheduleStatus(schedule.task(),
                        finished.get(schedule.task())))
                .toList(), null);
    }
```

(added to `AdminQueuesController`, which gains the `ScheduledRuns` store and reads `Planner.SCHEDULES` — the schedules as code and the schedules as reported are the same list, so they cannot drift). Retiring a schedule is deleting its line from `SCHEDULES`: the planner stops planning it, finished rows stay as history, and nothing else changes.

(This route adds one operation: pin 43 → **44**, permission set 22 → **23** — 14 public + 7 login + 23 permission, the batch's final derivation, moved in the contract test in the same change.)

## The Java in this lesson
<!-- bite: 9e8af151-b1d4-45fa-894d-5b2350b11ea7 -->

1. **`ZoneId.of("Africa/Lagos")` with `ZonedDateTime.ofInstant`**: A named zone from the JDK's zone database. Converting an instant through it computes the offset for that date; Lagos observes no DST, but the habit is the lesson — names, not offsets, because a fixed `+01:00` goes stale the day a zone's rules change.
2. **`ON CONFLICT (task, slot) DO UPDATE … WHERE finished_at IS NULL AND lease_until < now()`**: One statement arbitrating four cases at the primary key. The conditional `DO UPDATE`'s `WHERE` is what makes "finished" and "lease held" return no row instead of overwriting — the returned row's presence is the claim answer.
3. **`generate_series(CAST(:first AS date), CAST(:lastDue AS date), interval '1 day')`**: Postgres enumerates the due days; the `NOT EXISTS` keeps only unfinished ones. The calendar lives in SQL, the policy in Java.
4. **`ProcessHandle.current().pid()` in the worker name**: Two workers on one host are two names, and `finish`/`release` check the name, so a displaced holder cannot finish someone else's run.
5. **`ApplicationRunner.run(...)` planning at startup**: Boot calls the runner once the context is ready, so a returning worker catches up immediately; the `@Scheduled` tick afterwards is the same plan, deduped.
6. **`switch (schedule.catchUp())` with arrow cases**: The three policies are an enum, so a fourth policy tomorrow is a compile error in this planner until it is answered — the exhaustive-switch habit, pointed at time itself.

## Your project so far
<!-- bite: 16ce04b4-5e38-4e98-8850-9f7456cf6f03 -->

```text
mama-put/
├── src/main/resources/db/migration/
│   └── V014__scheduled_runs.sql      ← NEW: scheduled_runs (task, slot) primary key
└── src/main/java/com/mamaput/mamaput/
    ├── payments/
    │   └── PaymentsRepository.java   ← + summarizeDay(day) over the Lagos range
    └── jobs/
        ├── ScheduledRuns.java        ← NEW: claim/finish/release/missingDays/lastFinishedSlots
        ├── PgScheduledRuns.java      ← NEW @Profile("postgres"): conditional upsert claim
        ├── InMemoryScheduledRuns.java ← NEW @Profile("!postgres"): synchronized twin
        ├── OncePerSlot.java          ← NEW: claim, run, finish-or-release wrapper
        ├── Planner.java              ← + SCHEDULES as code, policies, Lagos slots, startup plan
        ├── Processors.java           ← + dailySummary through OncePerSlot
        ├── WorkerLoop.java           ← kind table gains "daily-summary" (concurrency 1)
        └── AdminQueuesController.java ← + GET /admin/schedules (pin 44, final)
```

Only the new and changed files are shown.

## Common pitfalls
<!-- bite: b3cdc56c-e13f-417e-b89a-1c79b7e37112 -->

1. **Scheduling in the container's zone.** UTC containers make 06:00 Lagos jobs fire at 07:00 Lagos. Convert through `ZoneId.of("Africa/Lagos")` from the injected clock, every time.
2. **Hand-rolled "+1 hour" offsets.** They go stale the day a zone's rules change, and they hide the conversion. Names and `ofInstant`, always.
3. **Trusting dedupe to stop double runs.** Dedupe stops double queueing; only the slot claim stops double running. Both layers, on purpose.
4. **Trusting `@Scheduled` to arbitrate.** N workers' ticks all fire; that is fine. The moment the scheduler is asked to guarantee once-only, seven copies guarantee seven attempts. Wake with the scheduler, arbitrate in Postgres.
5. **Letting a displaced worker finish.** `finish`/`release` check the holder name; without that check, a slow worker marks another's run done under it.
6. **Reading "today" from the clock inside the processor.** The day travels in the job payload, so a Friday catch-up run still reports Monday.
7. **Unbounded catch-up.** Thirty missed summaries at once bury the reader. `KEEP_DAYS` caps catch-up; older days are a human decision.

## Check your understanding
<!-- bite: 44b44310-d1e4-471b-b501-94ffe7c877a6 -->

Try each one before you open the answer.

1. <!-- q: open id="8ec8e80c" -->
   Workers are down Tuesday 05:00 to Friday 10:00 Lagos, and the last finished daily-summary slot is Sunday's. The schedule is 06:00 with catch-up `every`, keep 7 days. What runs when a worker comes back Friday, in what order, and which days' summaries exist afterwards?

   <details><summary>Answer</summary>

   Last due day on Friday 10:00 is Thursday ((now − 6 h) gives Friday 04:00, date Friday, minus one day). Unfinished due days are Monday, Tuesday, Wednesday and Thursday, so the startup plan enqueues four jobs oldest-first, each with its own day in the payload, each claimed through its slot. Friday morning sees all four summaries, none doubled, and Friday's own slot is not due until Saturday.

   </details>

2. <!-- q: mcq id="4df1412a" -->
   Worker A claims slot `2026-12-09` and is still running when worker B tries the same claim a minute later. B's claim returns…

   - [x] No row: `claim` returns false, and `OncePerSlot` reports `"skipped"`
   - [ ] A row, because insert-or-update always succeeds
   - [ ] An error, because the primary key collides
   - [ ] The row, with A displaced immediately

   <details><summary>Answer</summary>

   The conditional `DO UPDATE`'s `WHERE` excludes rows whose lease is still running, so no row returns. Displacement only happens after the lease ends — that gap is the whole point of a lease.

   </details>

3. <!-- q: exact id="9a8bd2b8" answer="7" -->
   Every worker is down for 10 days. `KEEP_DAYS` is 7. How many daily-summary jobs does the returning worker's first plan enqueue?

   <details><summary>Answer</summary>

   7 — the most recent seven due days. Older missed days are deliberately left for a person, so a recovering system doesn't bury the reader in stale summaries: $\min(10, 7) = 7$.

   </details>

4. <!-- q: open id="251f27af" -->
   Why does the slot computation subtract the run hour before taking the date (`lastDueDay`), instead of just using today's date?

   <details><summary>Answer</summary>

   At 05:30 Lagos the 06:00 summary for "yesterday" is not due yet, but today's date minus one day would say it is — and in the small hours the run for the day just ended must not fire early. Subtracting the run hour moves "now" to just before the schedule's daily boundary, so the arithmetic stays honest at every hour.

   </details>

5. <!-- q: mcq id="072de7c7" -->
   A worker takes over a slot after its holder's lease expired, then the original holder wakes up and calls `finish`. What happens?

   - [x] Nothing: `finish` checks the holder name, which is now the new worker's, so the stale finish matches no row
   - [ ] The slot is marked finished under the new holder
   - [ ] The new holder's lease is cancelled
   - [ ] Postgres raises a conflict error

   <details><summary>Answer</summary>

   Holder names are the ownership check: `finish` and `release` only touch rows whose `worker` still equals the caller. The displaced worker's late finish is a no-op, and the new holder finishes (or not) on its own merits.

   </details>

6. <!-- q: open id="9947d0fe" -->
   "Did Tuesday's summary run?" — answer it with the machinery of this lesson, in one breath.

   <details><summary>Answer</summary>

   Query `scheduled_runs` for `task = 'daily-summary' AND slot = '<Tuesday's Lagos date>'`: no row means never claimed, a row with `finished_at` NULL means claimed but unfinished (and whose lease and worker it carries), and a finished row is the run — which is also what `GET /admin/schedules` summarises per task.

   </details>

## Practice
<!-- bite: 17ed68ef-b55d-40b5-b316-3319087901ab -->

1. Set the planner's clock to Friday 10:00 Lagos with Monday–Thursday unfinished, and watch `plan` enqueue the four days oldest-first, exactly once across two ticks and a startup run.
2. Claim a slot as worker A, expire its lease by hand (`UPDATE scheduled_runs SET lease_until = now() - interval '1 minute'`), claim as worker B, and confirm `attempts` is 2 and A's `finish` is a no-op.

**Done when** the missed days run once each in order with their own dates in the payload, a finished slot refuses every later claim, a takeover increments attempts and ignores the old holder's finish, and `/admin/schedules` shows the last finished slot per task.

## Before moving on
<!-- bite: 80b7bb01-25d5-4ae8-af0d-d44fa93b5582 -->

Schedules now run once per Lagos day, claim their slot in Postgres whatever crashes happen, catch up by written policy, and answer for themselves afterwards. The worker can be trusted with a timetable — which the money lessons spend immediately, starting with refunds that never go out twice.

**Next:** [[backend/frameworks/spring-boot/05-what-real-products-need/044-payments-and-webhooks-4|Payments and Webhooks 4: Refunds and a Ledger That Balances]]. Double-entry movements for captures and refunds, Paystack's fees in the books, and refunds that never go out twice.

## Related
<!-- bite: c63a5a4f-cdfa-421a-aad4-2acafa40fe42 -->
- [[backend/frameworks/spring-boot/05-what-real-products-need/042-background-jobs-2|Previous: Background Jobs and Queues 2]]
- [[backend/frameworks/spring-boot/02-the-core-backend/017-transactions-and-isolation-2|Transactions and Isolation 2]] — conditional updates arbitrating at a key, again

## About this lesson
<!-- bite: af62d312-b471-4c29-a35a-aef589d66011 -->

- **Not run yet:** Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order. The Express version is [[backend/frameworks/express/05-what-real-products-need/041-background-jobs-3|Background Jobs and Queues 3: A Scheduler You Can Trust]]. Written from that lesson in Spring idiom (`java.time` named-zone conversion — `ZoneId.of("Africa/Lagos")`, `ZonedDateTime.ofInstant` over the injected `Clock` — instead of a server-local clock anywhere in slot arithmetic; `@Scheduled` demoted aloud to a wakeup, with the once-per-slot arbitration in Postgres via the conditional-upsert claim taught three times already in this subject; catch-up policies as an enum switch over `missingDays`, capped at seven days with the cap argued from counts; the startup plan as an `ApplicationRunner`; `V014__scheduled_runs`, the numbering derived aloud including part 2's empty slot), against the post-Background-Jobs-2 state (pin 43 → 44, permission set 22 → 23, final classification 14 public + 7 login + 23 permission), and not run as a whole. Every class printed here was compiled while writing against hand-written Spring stubs with the local Java 21, and the slot-claim transitions, the Lagos week (every 06:00 slot at 05:00 UTC, offsets fixed), the outage arithmetic (last due Thursday, missing Mon–Thu = 4, ten-day outage capped at 7) and the pin and migration derivations were modelled in the batch diagram script (`scripts/diagrams/spring_batch7.py`, asserted before drawing) — but no Maven resolution, no `ApplicationRunner` ordering against the scheduler, no `generate_series` binding through `NamedParameterJdbcTemplate`, no claim against a live database in Java and no HTTP answer was observed, there being no Spring jars locally and no network installs; the conditional-upsert returning semantics, date-parameter casts, and zone-database availability head this batch's live-check list. Lessons pin `postgres:17`; the `V014` claim, takeover, stale-finish and missing-days SQL were exercised verbatim on a labelled scratch `postgres:16-alpine`, including the plain duplicate insert refused 23505.
- **Level:** Intermediate → Advanced. Lesson 43, part 3 of 3 on background jobs, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers the four ways a naive daily schedule fails, Lagos time by name, `@Scheduled` as wakeup only, one run per slot claimed in `scheduled_runs` with lease takeover and holder-checked finish, catch-up policies (every/once/skip) over `missingDays` capped at seven days, schedules as code with a startup plan, and answering "did it run?" from the table. Lesson 43 complete: the jobs arc ends here, and the money arc resumes with refunds.
