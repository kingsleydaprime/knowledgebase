package com.mamaput.mamaput.jobs;

import java.time.Clock;
import java.time.Duration;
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

    /** Every minute, in every worker. The job is named after the hour, so each hour has one. */
    @Scheduled(fixedRate = 60_000)
    public void plan() {
        String hour = clock.instant().truncatedTo(ChronoUnit.HOURS).toString();   // 2026-12-24T10:00:00Z
        store.add(JobKind.CHECK_PAYMENTS, hour, Duration.ZERO);
    }
}
