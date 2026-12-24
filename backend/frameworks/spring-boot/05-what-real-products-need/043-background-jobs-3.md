---
id: d12ce6c4-1015-4151-9e10-104626a456ec
---

# Background Jobs and Queues 3: A Scheduler You Can Trust

**A timetable you can trust gives every run the name of its day, so that anybody can see which days are missing.**

## Before you start
<!-- bite: 41881986-e787-4ea9-a3f2-ff1ae796d2e7 -->

You should have the planner from [[backend/frameworks/spring-boot/05-what-real-products-need/042-background-jobs-2|Background Jobs 2]].

After this lesson you will be able to:

1. Plan a job for each day, at a time in Lagos, whatever the server's own clock says.
2. Catch up on the days when no worker was running.
3. Decide for each timetable how much catching up makes sense.
4. Answer the question "did it run on Tuesday?"

## What a trustworthy schedule is
<!-- bite: 7ac92edd-4d97-481c-a725-0581629bd1db -->

Mama wants an email every morning at six: how many orders were paid yesterday, and how much money came in.

Spring can start a method at six. It's one line: `@Scheduled(cron = "0 0 6 * * *")`. But that's an alarm clock. If the worker is off at six, the alarm rings in an empty room. Nobody hears it, and it doesn't ring again. With three workers it rings three times.

We turn it around. We don't ask "is it six o'clock now?" We ask "which days should have a summary by now, and don't?"

## Where we stopped
<!-- bite: 527e9e1c-21c5-4536-9b12-78b676318784 -->

The planner writes down one job per hour, and the name of the hour keeps it to one. If the workers miss an hour, that hour is gone. For the payment check that didn't matter.

## Think of it like this
<!-- bite: 733c2864-61e0-4622-bbbb-6a54da9c6ba0 -->

In the kitchen hangs a calendar. Each evening somebody counts the money and crosses out the day.

Then everybody is ill for three days. On Friday the first one comes back, and doesn't have to ask anybody. A look at the calendar is enough: three days without a cross. So she counts those three, the oldest first, and crosses them out.

The table `jobs` is our calendar. The day is the name of the job.

**Where the picture stops working.** In a kitchen, two people see each other. Two workers don't, and both may start with Monday. But that problem is solved already: the same kind and the same day can only be written down once.

## Terms used in this lesson
<!-- bite: a9562792-42d3-41c3-ab53-479443b216db -->

1. **UTC**: The time that computers use among themselves. Lagos is one hour ahead of it, all year.
2. **Time zone name**: `Africa/Lagos`. Java knows the rules that belong to it.
3. **Due**: Its time has come.
4. **Catching up**: Doing now what should have been done before.

## Step 1: which day is it?
<!-- bite: f011e3e8-5dc3-40c4-9e6f-f9b9c67c2951 -->

At half past midnight in Lagos, it's still 23:30 of the day before in UTC. Servers usually run on UTC. So a program that asks for "today" gets the wrong day for one hour every night. That's rare enough that you find it after a month, and then the sums are wrong.

So we always say which place we mean: `now.atZone(ZoneId.of("Africa/Lagos"))`.

Why the name, and not simply "plus one hour"? For Lagos both work. But in London, the clocks change twice a year. With the name, Java takes care of that.

## Step 2: how much should we catch up?
<!-- bite: afc50bff-1a6f-49eb-8fa9-79f6d5b06f60 -->

`jobs/CatchUp.java`:

```java
package com.mamaput.mamaput.jobs;

/** What to do about the days when no worker was running. */
public enum CatchUp {
    /** Each day is its own piece of work: do them all, up to a week back. */
    EVERY,
    /** One run cleans up behind all of them: do only the last one. */
    LATEST
}
```

We have one of each kind. A summary belongs to its day, so Mama wants every one of them. But deleting old jobs is like taking out the rubbish. If you missed three days, you go once.

And there's a limit of a week. If the shop was closed for two months, nobody wants 60 emails on the first morning.

## Step 3: the timetable
<!-- bite: 365cc2f3-12ec-48ac-9603-ec9db1f353ae -->

Two new kinds, in `JobKind`:

```java
    CHECK_PAYMENTS("check-payments", 1, 3),
    DAILY_SUMMARY("daily-summary", 1, 10),
    CLEAN_UP("clean-up", 1, 3);
```

`jobs/Schedule.java`:

```java
package com.mamaput.mamaput.jobs;

import java.time.Instant;
import java.time.LocalDate;
import java.time.LocalTime;
import java.time.ZoneId;
import java.time.ZonedDateTime;
import java.util.List;

/** A job for each day. It runs the morning after, at this time in Lagos. since is the first day that counts. */
public record Schedule(JobKind kind, LocalTime at, CatchUp catchUp, LocalDate since) {

    static final ZoneId LAGOS = ZoneId.of("Africa/Lagos");
    static final int MOST_DAYS = 7;

    static final List<Schedule> ALL = List.of(
            new Schedule(JobKind.DAILY_SUMMARY, LocalTime.of(6, 0), CatchUp.EVERY, LocalDate.of(2026, 12, 1)),
            new Schedule(JobKind.CLEAN_UP, LocalTime.of(3, 0), CatchUp.LATEST, LocalDate.of(2026, 12, 1)));

    /** The last day whose job should have run by now. That's yesterday, or the day before if it's still too early. */
    LocalDate lastDue(Instant now) {
        ZonedDateTime inLagos = now.atZone(LAGOS);
        LocalDate today = inLagos.toLocalDate();
        return inLagos.toLocalTime().isBefore(at) ? today.minusDays(2) : today.minusDays(1);
    }

    /** All days that should have a job by now, the oldest first. */
    List<LocalDate> dueDays(Instant now) {
        LocalDate last = lastDue(now);
        LocalDate first = catchUp == CatchUp.EVERY ? last.minusDays(MOST_DAYS - 1) : last;
        if (first.isBefore(since)) {
            first = since;
        }
        return first.isAfter(last) ? List.of() : first.datesUntil(last.plusDays(1)).toList();
    }
}
```

Go through `lastDue` with real times. On 10 December at 05:59, it's before six, so the summary for the 9th isn't due yet. The last one that's due is for the 8th. One minute later, it's the 9th.

`since` is the first day that counts. Without it, a brand new shop would start by sending seven summaries of days when it didn't exist. Put your own start date there.

## Step 3: the planner writes the days down
<!-- bite: 5439cafa-6993-4d80-8f35-6043fe31a23f -->

`jobs/Planner.java`:

```java
package com.mamaput.mamaput.jobs;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.time.temporal.ChronoUnit;
import org.springframework.context.annotation.Profile;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

/** Writes down the jobs that nobody asks for, because the clock does. */
@Component
@Profile("worker")
public class Planner {

    private final JobsStore store;
    private final Clock clock;

    public Planner(JobsStore store, Clock clock) {
        this.store = store;
        this.clock = clock;
    }

    /** Every minute, in every worker, and once right after the start. Most of the time there's nothing new. */
    @Scheduled(fixedRate = 60_000)
    public void plan() {
        Instant now = clock.instant();
        store.add(JobKind.CHECK_PAYMENTS, now.truncatedTo(ChronoUnit.HOURS).toString(), Duration.ZERO);
        for (Schedule schedule : Schedule.ALL) {
            schedule.dueDays(now).forEach(day -> store.add(schedule.kind(), day.toString(), Duration.ZERO));
        }
    }
}
```

It writes down *all* due days, every minute. Nearly always they're all there already, and nothing happens. If one is missing, it appears. The planner doesn't have to know that something went wrong.

It also runs right after the start. So a worker that comes back after three days starts to catch up at once.

## Seeing the workers share a day
<!-- bite: 74e0cf40-d69d-4436-9dff-51104e8ac5c4 -->

![Two workers plan at the same moment, and both write down daily-summary for 9 December. The database keeps one. Worker A takes it and dies. Its lease runs out after a minute, and worker B takes the same job as its second try and finishes it.](../../../images/sb7-slot-claim.svg)

## Seeing the catching up
<!-- bite: 15891ab5-1a0e-46ef-af6e-fdf8af104b24 -->

![The workers were off from Tuesday early until Friday at 10:00. The last summary that was sent is for Sunday. On Friday the summaries for Monday, Tuesday, Wednesday and Thursday are due, and each is sent once. The clean-up runs only once, for Thursday.](../../../images/sb7-catchup.svg)

## Step 4: the summary
<!-- bite: 20abdd3a-b120-4c27-be19-6122f961ac28 -->

`V015__daily_summaries.sql`:

```sql
CREATE TABLE daily_summaries (
  day         date        PRIMARY KEY,
  paid_orders integer     NOT NULL,
  total_naira bigint      NOT NULL,
  sent_at     timestamptz
);
```

Adding up a day, in `OrdersRepository` and `PgOrdersRepository`:

```java
    /** Orders paid on this day in Lagos. */
    DayTotal totalOn(LocalDate day);
```

```java
    @Override
    public DayTotal totalOn(LocalDate day) {
        return jdbc.queryForObject("""
                SELECT count(*) AS orders, coalesce(sum(total_naira), 0) AS total FROM orders
                WHERE paid_at >= CAST(:day AS timestamp) AT TIME ZONE 'Africa/Lagos'
                  AND paid_at < CAST(:next AS timestamp) AT TIME ZONE 'Africa/Lagos'""",
                Map.of("day", day, "next", day.plusDays(1)),
                (rs, rowNum) -> new DayTotal(rs.getInt("orders"), rs.getLong("total")));
    }
```

`AT TIME ZONE` turns "midnight in Lagos" into the exact moment. And it says "before the next midnight", not "until 23:59:59". Otherwise you'd lose an order in the last second.

The twin in memory:

```java
    @Override
    public synchronized DayTotal totalOn(LocalDate day) {
        List<Order> paid = orders.stream().filter(order -> order.paidAt() != null && order.paidAt()
                .atZoneSameInstant(ZoneId.of("Africa/Lagos")).toLocalDate().equals(day)).toList();
        return new DayTotal(paid.size(), paid.stream().mapToLong(Order::totalNaira).sum());
    }
```

The rest goes into `orders`, too:

```java
package com.mamaput.mamaput.orders;

public record DayTotal(int paidOrders, long totalNaira) {
}
```

```java
package com.mamaput.mamaput.orders;

import java.time.LocalDate;

public record DailySummary(LocalDate day, int paidOrders, long totalNaira, boolean sent) {
}
```

```java
package com.mamaput.mamaput.orders;

import java.time.LocalDate;

public interface DailySummaries {

    /** Keeps the numbers of this day. If they're kept already, the old ones stay and come back. */
    DailySummary keep(LocalDate day, DayTotal total);

    void markSent(LocalDate day);
}
```

```java
package com.mamaput.mamaput.orders;

import java.time.LocalDate;
import java.util.Map;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.namedparam.NamedParameterJdbcTemplate;
import org.springframework.stereotype.Repository;

@Repository
@Profile("postgres")
public class PgDailySummaries implements DailySummaries {

    private final NamedParameterJdbcTemplate jdbc;

    public PgDailySummaries(NamedParameterJdbcTemplate jdbc) {
        this.jdbc = jdbc;
    }

    @Override
    public DailySummary keep(LocalDate day, DayTotal total) {
        jdbc.update("INSERT INTO daily_summaries (day, paid_orders, total_naira) "
                        + "VALUES (:day, :paidOrders, :totalNaira) ON CONFLICT (day) DO NOTHING",
                Map.of("day", day, "paidOrders", total.paidOrders(), "totalNaira", total.totalNaira()));
        return jdbc.queryForObject(
                "SELECT paid_orders, total_naira, sent_at IS NOT NULL AS sent FROM daily_summaries WHERE day = :day",
                Map.of("day", day),
                (rs, rowNum) -> new DailySummary(day, rs.getInt("paid_orders"), rs.getLong("total_naira"),
                        rs.getBoolean("sent")));
    }

    @Override
    public void markSent(LocalDate day) {
        jdbc.update("UPDATE daily_summaries SET sent_at = now() WHERE day = :day", Map.of("day", day));
    }
}
```

```java
package com.mamaput.mamaput.orders;

import java.time.LocalDate;
import java.util.HashMap;
import java.util.Map;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;

@Repository
@Profile("!postgres")
public class InMemoryDailySummaries implements DailySummaries {

    private final Map<LocalDate, DailySummary> days = new HashMap<>();

    @Override
    public synchronized DailySummary keep(LocalDate day, DayTotal total) {
        return days.computeIfAbsent(day, same -> new DailySummary(day, total.paidOrders(), total.totalNaira(), false));
    }

    @Override
    public synchronized void markSent(LocalDate day) {
        days.computeIfPresent(day, (same, old) -> new DailySummary(day, old.paidOrders(), old.totalNaira(), true));
    }
}
```

`orders/DailySummaryJob.java`:

```java
package com.mamaput.mamaput.orders;

import com.mamaput.mamaput.jobs.JobHandler;
import com.mamaput.mamaput.jobs.JobKind;
import com.mamaput.mamaput.shared.Mailer;
import java.time.LocalDate;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;

@Component
public class DailySummaryJob implements JobHandler {

    private final OrdersRepository orders;
    private final DailySummaries summaries;
    private final Mailer mailer;
    private final String mamasEmail;

    public DailySummaryJob(OrdersRepository orders, DailySummaries summaries, Mailer mailer,
                           @Value("${mama.put.summary-email}") String mamasEmail) {
        this.orders = orders;
        this.summaries = summaries;
        this.mailer = mailer;
        this.mamasEmail = mamasEmail;
    }

    @Override
    public JobKind kind() {
        return JobKind.DAILY_SUMMARY;
    }

    /** The day comes from the job, and never from the clock. */
    @Override
    public void run(String about) {
        LocalDate day = LocalDate.parse(about);
        DailySummary summary = summaries.keep(day, orders.totalOn(day));
        if (summary.sent()) {
            return;
        }
        mailer.send(mamasEmail, "Mama Put on " + day,
                "Paid orders: %d. Money: ₦%,d".formatted(summary.paidOrders(), summary.totalNaira()));
        summaries.markSent(day);
    }
}
```

And who gets it:

```properties
mama.put.summary-email=${SUMMARY_EMAIL:mama@example.com}
```

Two rules make this job safe.

**The day comes from the job.** If the handler asked the clock for "yesterday", then on Friday all the missed jobs would send Thursday's summary. Four times the same email, and three days missing.

**The numbers are kept before they're sent.** Say the email fails, and the second try comes ten minutes later. It sends the numbers that were kept, not new ones. So Mama never gets two different answers for the same day. And later you can look up what we told her.

It's still "at least once". If the worker dies between sending and `markSent`, Mama gets the same summary twice. That's annoying, but it isn't wrong.

## Step 5: taking out the rubbish
<!-- bite: 85f7a9f3-1668-4005-90e6-1a9f9b54925b -->

The table `jobs` grows with every order. `jobs/CleanUpJob.java`:

```java
package com.mamaput.mamaput.jobs;

import java.time.Duration;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;

@Component
public class CleanUpJob implements JobHandler {

    private static final Logger LOG = LoggerFactory.getLogger(CleanUpJob.class);

    private final JobsStore store;

    public CleanUpJob(JobsStore store) {
        this.store = store;
    }

    @Override
    public JobKind kind() {
        return JobKind.CLEAN_UP;
    }

    @Override
    public void run(String day) {
        LOG.info("forgot {} old jobs", store.forgetDone(Duration.ofDays(30)));
    }
}
```

`JobsStore` needs two more methods:

```java
    /** The highest about that is done, so for a daily job the last day. Null if there's none. */
    String lastDone(JobKind kind);

    /** Deletes jobs that were done longer ago than this. Failed ones stay: somebody must look. */
    int forgetDone(Duration age);
```

In `PgJobsStore`:

```java
    @Override
    public String lastDone(JobKind kind) {
        return jdbc.queryForObject("SELECT max(about) FROM jobs WHERE kind = :kind AND status = 'done'",
                Map.of("kind", kind.wire()), String.class);
    }

    @Override
    public int forgetDone(Duration age) {
        return jdbc.update("DELETE FROM jobs WHERE status = 'done' "
                + "AND finished_at < now() - make_interval(secs => :age)", Map.of("age", age.toSeconds()));
    }
```

`max` finds the latest day, because days written like `2026-12-23` sort correctly as text.

**Careful with the 30 days.** The planner looks 7 days back. If we deleted jobs after 5 days, the planner would find day 6 missing and plan it again, every single day. For the summary, `sent_at` would stop the email. The next daily job may have nothing like that. So the calendar must reach back further than the planner looks.

The twin in memory needs both methods. There's one trap: the old version used the place in the list as the id. Now rows disappear, so it has to count the ids itself. Here's the whole file, `jobs/InMemoryJobsStore.java`:

```java
package com.mamaput.mamaput.jobs;

import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import java.util.stream.Collectors;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Repository;

@Repository
@Profile("!postgres")
public class InMemoryJobsStore implements JobsStore {

    private static class Row {
        Job job;
        String status = "waiting";
        Instant runAt;
    }

    private final List<Row> rows = new ArrayList<>();
    private final Clock clock;
    private long nextId = 1;

    public InMemoryJobsStore(Clock clock) {
        this.clock = clock;
    }

    @Override
    public synchronized boolean add(JobKind kind, String about, Duration delay) {
        if (rows.stream().anyMatch(row -> row.job.kind() == kind && row.job.about().equals(about))) {
            return false;
        }
        Row row = new Row();
        row.job = new Job(nextId++, kind, about, 0);
        row.runAt = clock.instant().plus(delay);
        rows.add(row);
        return true;
    }

    @Override
    public synchronized List<Job> claim(JobKind kind, int most) {
        List<Job> claimed = new ArrayList<>();
        for (Row row : rows) {
            boolean open = row.status.equals("waiting") || row.status.equals("running");
            if (claimed.size() < most && open && row.job.kind() == kind && !row.runAt.isAfter(clock.instant())) {
                row.job = new Job(row.job.id(), kind, row.job.about(), row.job.attempts() + 1);
                row.status = "running";
                row.runAt = clock.instant().plus(LEASE);
                claimed.add(row.job);
            }
        }
        return claimed;
    }

    @Override
    public void done(Job job) {
        change(job, "done", Duration.ZERO);
    }

    @Override
    public void failed(Job job, String error, Duration pause) {
        change(job, pause == null ? "failed" : "waiting", pause == null ? Duration.ZERO : pause);
    }

    @Override
    public void extend(Job job) {
        change(job, "running", LEASE);
    }

    private synchronized void change(Job job, String status, Duration untilRun) {
        for (Row row : rows) {
            if (row.job.equals(job) && row.status.equals("running")) {   // equal only with the same attempts
                row.status = status;
                row.runAt = clock.instant().plus(untilRun);
            }
        }
    }

    @Override
    public synchronized List<QueueCount> counts() {
        Map<String, List<Row>> groups = rows.stream()
                .collect(Collectors.groupingBy(row -> row.job.kind().wire() + " " + row.status, TreeMap::new, Collectors.toList()));
        return groups.values().stream().map(group -> {
            Row first = group.get(0);
            long late = !first.status.equals("waiting") ? 0 : group.stream()
                    .mapToLong(row -> Duration.between(row.runAt, clock.instant()).toSeconds()).max().orElse(0);
            return new QueueCount(first.job.kind().wire(), first.status, group.size(), Math.max(0, late));
        }).toList();
    }

    @Override
    public synchronized String lastDone(JobKind kind) {
        return rows.stream().filter(row -> row.job.kind() == kind && row.status.equals("done"))
                .map(row -> row.job.about()).max(Comparator.naturalOrder()).orElse(null);
    }

    @Override
    public synchronized int forgetDone(Duration age) {
        int before = rows.size();
        rows.removeIf(row -> row.status.equals("done") && row.runAt.isBefore(clock.instant().minus(age)));
        return before - rows.size();
    }

    /** For tests: waiting, running, done or failed. */
    synchronized String statusOf(long id) {
        return rows.stream().filter(row -> row.job.id() == id).findFirst().orElseThrow().status;
    }
}
```

## Step 6: did it run?
<!-- bite: ebfee5c3-43e8-45c9-8fb9-721b3f4abdac -->

`jobs/ScheduleStatus.java`:

```java
package com.mamaput.mamaput.jobs;

/** Days are written like 2026-12-23. behind means: lastDone should be lastDue by now, and it isn't. */
public record ScheduleStatus(String kind, String lastDue, String lastDone, boolean behind) {
}
```

And a second route in `QueuesController`, which now also gets the `Clock`:

```java
    @Operation(summary = "Did the daily jobs run?")
    @GetMapping("/admin/schedules")
    @RequiresPermission(Action.JOBS_READ)
    public Envelope<List<ScheduleStatus>> schedules() {
        return new Envelope<>(Schedule.ALL.stream().map(schedule -> {
            String lastDue = schedule.lastDue(clock.instant()).toString();
            String lastDone = store.lastDone(schedule.kind());
            return new ScheduleStatus(schedule.kind().wire(), lastDue, lastDone, !lastDue.equals(lastDone));
        }).toList(), null);
    }
```

This runs in the app, not in the worker. So it still answers when all workers are dead, and that's exactly when you need it.

It only looks at the *last* day. A day in the middle that was given up shows up in `/admin/queues` as `failed`.

## Step 7: the tests
<!-- bite: 7da49bad-6d9a-43fb-8e16-20102d407851 -->

`jobs/ScheduleTest.java`:

```java
package com.mamaput.mamaput.jobs;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.mamaput.mamaput.shared.FakeClock;
import java.time.Duration;
import java.time.Instant;
import java.time.LocalDate;
import java.time.LocalTime;
import java.util.ArrayList;
import java.util.List;
import org.junit.jupiter.api.Test;

class ScheduleTest {

    private static final LocalDate LONG_AGO = LocalDate.of(2020, 1, 1);

    private static Schedule atSix(CatchUp catchUp, LocalDate since) {
        return new Schedule(JobKind.DAILY_SUMMARY, LocalTime.of(6, 0), catchUp, since);
    }

    private static List<String> days(Schedule schedule, String now) {
        return schedule.dueDays(Instant.parse(now)).stream().map(LocalDate::toString).toList();
    }

    @Test
    void sixOClockMeansSixInLagos() {
        Schedule schedule = atSix(CatchUp.LATEST, LONG_AGO);
        assertEquals(List.of("2026-12-08"), days(schedule, "2026-12-10T04:59:59Z"));   // 05:59:59 in Lagos
        assertEquals(List.of("2026-12-09"), days(schedule, "2026-12-10T05:00:00Z"));   // 06:00
        assertEquals(List.of("2026-12-09"), days(schedule, "2026-12-10T23:30:00Z"));   // half past midnight, on the 11th
    }

    @Test
    void everyDayIsCaughtUpButAWeekAtMost() {
        String friday = "2026-12-11T09:00:00Z";
        assertEquals(List.of("2026-12-04", "2026-12-05", "2026-12-06", "2026-12-07", "2026-12-08", "2026-12-09",
                "2026-12-10"), days(atSix(CatchUp.EVERY, LONG_AGO), friday));
        assertEquals(List.of("2026-12-10"), days(atSix(CatchUp.LATEST, LONG_AGO), friday));
    }

    @Test
    void nothingIsPlannedForDaysBeforeTheStart() {
        LocalDate tenth = LocalDate.of(2026, 12, 10);
        assertEquals(List.of("2026-12-10"), days(atSix(CatchUp.EVERY, tenth), "2026-12-11T09:00:00Z"));
        assertEquals(List.of(), days(atSix(CatchUp.EVERY, tenth), "2026-12-10T09:00:00Z"));
    }

    @Test
    void afterThreeDaysOffEachMissedDayRunsOnce() {
        FakeClock clock = new FakeClock();   // 1 January 2026
        InMemoryJobsStore store = new InMemoryJobsStore(clock);
        clock.forward(Duration.ofDays(344).minusHours(3));   // Friday 11 December, 10:00 in Lagos
        for (String day : List.of("2026-12-04", "2026-12-05", "2026-12-06")) {
            store.add(JobKind.DAILY_SUMMARY, day, Duration.ZERO);
        }
        store.claim(JobKind.DAILY_SUMMARY, 3).forEach(store::done);

        List<String> ran = new ArrayList<>();
        for (int minute = 0; minute < 10; minute++) {
            new Planner(store, clock).plan();
            store.claim(JobKind.DAILY_SUMMARY, 1).forEach(job -> {
                ran.add(job.about());
                store.done(job);
            });
            clock.forward(Duration.ofMinutes(1));
        }
        assertEquals(List.of("2026-12-07", "2026-12-08", "2026-12-09", "2026-12-10"), ran);
        assertEquals("2026-12-10", store.lastDone(JobKind.DAILY_SUMMARY));
    }

    @Test
    void onlyOldJobsThatAreDoneAreForgotten() {
        FakeClock clock = new FakeClock();
        InMemoryJobsStore store = new InMemoryJobsStore(clock);
        store.add(JobKind.SEND_RECEIPT, "1", Duration.ZERO);
        store.add(JobKind.SEND_RECEIPT, "2", Duration.ZERO);
        List<Job> jobs = store.claim(JobKind.SEND_RECEIPT, 2);
        store.done(jobs.get(0));
        store.failed(jobs.get(1), "no mail", null);
        clock.forward(Duration.ofDays(29));
        assertEquals(0, store.forgetDone(Duration.ofDays(30)));
        clock.forward(Duration.ofDays(2));
        assertEquals(1, store.forgetDone(Duration.ofDays(30)));
        assertEquals("failed", store.statusOf(2));
    }
}
```

`orders/DailySummaryJobTest.java` puts orders one second before and after midnight. It uses a day in 2001, so it can't meet the orders of other tests:

```java
package com.mamaput.mamaput.orders;

import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.anyString;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.doThrow;
import static org.mockito.Mockito.times;
import static org.mockito.Mockito.verify;
import static org.junit.jupiter.api.Assertions.assertThrows;

import com.mamaput.mamaput.shared.Mailer;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.context.bean.override.mockito.MockitoBean;

/** 9 March 2001 in Lagos runs from 23:00 on the 8th to 23:00 on the 9th in UTC. */
@SpringBootTest
@ActiveProfiles("postgres")
class DailySummaryJobTest {

    @Autowired
    DailySummaryJob job;

    @Autowired
    JdbcTemplate jdbc;

    @MockitoBean
    Mailer mailer;

    long dishId;

    @BeforeEach
    void ordersAroundMidnight() {
        dishId = jdbc.queryForObject("INSERT INTO dishes (name, price_naira) "
                + "VALUES ('Summary test rice', 1000) RETURNING id", Long.class);
        paidAt("2001-03-08T22:59:59Z", 1);       // still the 8th
        paidAt("2001-03-08T23:00:00Z", 1000);
        paidAt("2001-03-09T22:59:59Z", 2000);
        paidAt("2001-03-09T23:00:00Z", 1);       // the 10th already
        paidAt(null, 1);                         // never paid
    }

    private void paidAt(String time, int naira) {
        jdbc.update("INSERT INTO orders (dish_id, quantity, total_naira, paid_at) VALUES (?, 1, ?, ?::timestamptz)",
                dishId, naira, time);
    }

    @AfterEach
    void cleanUp() {
        jdbc.update("DELETE FROM orders WHERE dish_id = ?", dishId);
        jdbc.update("DELETE FROM dishes WHERE id = ?", dishId);
        jdbc.update("DELETE FROM daily_summaries WHERE day = '2001-03-09'");
    }

    @Test
    void addsUpOneDayInLagosAndSendsItOnce() {
        job.run("2001-03-09");
        job.run("2001-03-09");
        verify(mailer, times(1)).send(anyString(), eq("Mama Put on 2001-03-09"), eq("Paid orders: 2. Money: ₦3,000"));
    }

    @Test
    void aSecondTryTellsTheSameNumbers() {
        doThrow(new IllegalStateException("mail is down")).doNothing().when(mailer).send(any(), any(), any());
        assertThrows(IllegalStateException.class, () -> job.run("2001-03-09"));
        paidAt("2001-03-09T12:00:00Z", 5000);   // somebody changes the past
        job.run("2001-03-09");
        verify(mailer, times(2)).send(anyString(), anyString(), eq("Paid orders: 2. Money: ₦3,000"));
    }
}
```

One new route makes 44, in `RouteAuditTest` and `OpenApiContractTest`. In `PermissionsTableTest`:

```text
            GET    /admin/schedules            | 401    | 403      | in    | in
```

## Trying it
<!-- bite: fa7fe28d-1cd4-47cc-933d-61fdabb12b64 -->

We put four orders into the database, with these times in Lagos:

| Paid at | Naira |
|---|---|
| 21 December, 12:00:00 | 3,000 |
| 21 December, 23:59:59 | 1,500 |
| 22 December, 00:00:00 | 4,500 |
| never | 1,500 |

On 24 December we started a worker. It wrote seven emails at once, for the 17th to the 23rd. These two are the interesting ones:

```text
EMAIL to mama@example.com | Mama Put on 2026-12-21 | Paid orders: 2. Money: ₦4,500
EMAIL to mama@example.com | Mama Put on 2026-12-22 | Paid orders: 1. Money: ₦4,500
```

Then we played a break of three days. We stopped the worker and deleted everything about the last three days. `/admin/schedules` said:

```json
{"kind":"daily-summary","lastDue":"2026-12-23","lastDone":"2026-12-20","behind":true}
```

Now we started *two* workers at the same moment. The second one had its clock set to New York. Worker one sent the summaries for the 21st and the 23rd, and worker two the one for the 22nd. The numbers were the same as before, and no day came twice. After that:

```json
{"kind":"daily-summary","lastDue":"2026-12-23","lastDone":"2026-12-23","behind":false}
```

The clean-up ran once. It deleted a finished job that was 31 days old, and left a failed one of the same age alone.

## The Java in this lesson
<!-- bite: 9e8af151-b1d4-45fa-894d-5b2350b11ea7 -->

1. **`LocalDate`** and **`LocalTime`**: A day without a time, and a time without a day.
2. **`Instant`**: One exact moment, the same all over the world.
3. **`atZone(...)`**: What the clocks in one place show at that moment.
4. **`datesUntil(...)`**: All days from one to another. The last one isn't included, so we say `plusDays(1)`.
5. **`"%,d".formatted(4500)`**: Writes `4,500`.

## Your project so far
<!-- bite: 16ce04b4-5e38-4e98-8850-9f7456cf6f03 -->

```text
mama-put/src/
├── main/
│   ├── java/com/mamaput/mamaput/
│   │   ├── jobs/
│   │   │   ├── Schedule.java · CatchUp.java · ScheduleStatus.java   ← NEW
│   │   │   ├── CleanUpJob.java               ← NEW
│   │   │   ├── Planner.java                  ← + the due days
│   │   │   └── QueuesController.java         ← + /admin/schedules
│   │   └── orders/
│   │       ├── DailySummaryJob.java · DailySummary.java · DayTotal.java   ← NEW
│   │       └── DailySummaries.java · Pg… · InMemory…   ← NEW
│   └── resources/db/migration/V015__daily_summaries.sql   ← NEW
└── test/java/com/mamaput/mamaput/
    ├── jobs/ScheduleTest.java                ← NEW
    └── orders/DailySummaryJobTest.java       ← NEW
```

## Common pitfalls
<!-- bite: b3cdc56c-e13f-417e-b89a-1c79b7e37112 -->

1. **Only an alarm clock.** Miss the moment, and the run is gone without a trace.
2. **"Today" without a place.** Your laptop is in Lagos and the server isn't, so it works for you and nowhere else.
3. **Asking the clock inside the handler.** A late job then does the wrong day.
4. **Catching up without a limit.** After a long break, everybody drowns in old emails.
5. **Deleting the calendar too early.** Then old days look as if they were never done.
6. **A report that runs inside the worker.** When the worker is dead, so is the report.

## Check your understanding
<!-- bite: 44b44310-d1e4-471b-b501-94ffe7c877a6 -->

Try each one before you open the answer.

1. <!-- q: open id="8ec8e80c" -->
   The workers were off from Tuesday 05:00 to Friday 10:00. The last summary that was sent is Sunday's. Which summaries does Mama get on Friday?

   <details><summary>Answer</summary>

   Four: Monday, Tuesday, Wednesday and Thursday. Monday's was due on Tuesday at 06:00, just after the workers went off. Friday's is due on Saturday.

   </details>

2. <!-- q: mcq id="4df1412a" -->
   Two workers plan the summary for 9 December in the same second. What happens?

   - [x] The database keeps one job, and the second one changes nothing
   - [ ] Mama gets two emails
   - [ ] Both workers crash
   - [ ] The second one replaces the first

   <details><summary>Answer</summary>

   `UNIQUE (kind, about)` with `ON CONFLICT DO NOTHING`. The day is the name, so there can only be one.

   </details>

3. <!-- q: exact id="9a8bd2b8" answer="7" -->
   All workers are off for 10 days. How many summaries does the first one plan when it's back?

   <details><summary>Answer</summary>

   7. We never look back further than a week. If Mama wants the other three, a person can write those jobs down by hand.

   </details>

4. <!-- q: open id="251f27af" -->
   It's 05:30 in Lagos on 10 December. Which day is the last one that should have a summary, and why isn't it the 9th?

   <details><summary>Answer</summary>

   The 8th. The summary for the 9th is due at 06:00, and it's only 05:30. `lastDue` sees that the time is before six and goes back two days.

   </details>

5. <!-- q: mcq id="072de7c7" -->
   Why does `/admin/schedules` run in the app, and not in the worker?

   - [x] It should still answer when no worker is running
   - [ ] The worker has no database
   - [ ] The app is faster
   - [ ] Spring allows only one controller per program

   <details><summary>Answer</summary>

   A dead worker can't tell you that it's dead. Something else has to notice.

   </details>

6. <!-- q: open id="9947d0fe" -->
   Mama asks: "Did Tuesday's summary go out?" Where do you look?

   <details><summary>Answer</summary>

   In `jobs`, for kind `daily-summary` and Tuesday's date. No row: it was never planned. `waiting` or `failed`: it's stuck, and `last_error` says why. `done`: it went out, and `daily_summaries` shows the numbers and the time.

   </details>

## Practice
<!-- bite: 17ed68ef-b55d-40b5-b316-3319087901ab -->

1. Set `since` to three days ago, and start a worker with an empty table `jobs`. How many summaries come? Then delete one day in the middle, and wait for a minute.
2. Look at what happens there: do you get that day's email again? Why, or why not? Which table decides?
3. Add a weekly summary, every Monday at 07:00. What would be a good name for its job? What does "due" mean now?

**Done when** each day comes exactly once, a deleted day is planned again, and you can say from the tables alone what went out and when.

## Before moving on
<!-- bite: 80b7bb01-25d5-4ae8-af0d-d44fa93b5582 -->

The shop now works through the night. Jobs come at once, later, hourly or daily, and after a break the workers find out themselves what they missed.

One thing from the payments is still open. Sometimes money comes in that doesn't fit an order, and all we do is write `GIVE MONEY BACK` into the log.

**Next:** [[backend/frameworks/spring-boot/05-what-real-products-need/044-payments-and-webhooks-4|Payments and Webhooks 4: Refunds and a Ledger That Balances]]. We give it back, and keep books that a stranger could check.

## Related
<!-- bite: c63a5a4f-cdfa-421a-aad4-2acafa40fe42 -->

- [[backend/frameworks/spring-boot/05-what-real-products-need/042-background-jobs-2|Previous: Background Jobs 2]]
- [[backend/frameworks/spring-boot/05-what-real-products-need/041-background-jobs-1|Background Jobs 1]]: the lease that saves a day when a worker dies

## About this lesson
<!-- bite: af62d312-b471-4c29-a35a-aef589d66011 -->

- **Run:** 2026-12-24, on Spring Boot 4.2.1, Java 21.0.13 and PostgreSQL 18.6. All tests pass. The app and up to two workers ran as separate programs for "Trying it". The break of three days was played by deleting rows, so nobody waited for three days. No real email was sent. We broke it on purpose six times (days in UTC, no catching up, no first day, midnight in UTC, new numbers on the second try, failed jobs deleted), and the tests noticed each one.
- **Level:** Advanced. Lesson 43, part 3 of 3 on background jobs, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers days in a time zone, one job per day, catching up after a break, and a page that shows if a timetable is behind.
