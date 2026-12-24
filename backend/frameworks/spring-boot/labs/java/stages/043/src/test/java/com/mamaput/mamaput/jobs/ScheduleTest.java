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
