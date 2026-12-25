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
        long fiveMinutes = now.getEpochSecond() / 300 * 300;
        store.add(JobKind.CANCEL_UNPAID, Instant.ofEpochSecond(fiveMinutes).toString(), Duration.ZERO);
        for (Schedule schedule : Schedule.ALL) {
            schedule.dueDays(now).forEach(day -> store.add(schedule.kind(), day.toString(), Duration.ZERO));
        }
    }
}
