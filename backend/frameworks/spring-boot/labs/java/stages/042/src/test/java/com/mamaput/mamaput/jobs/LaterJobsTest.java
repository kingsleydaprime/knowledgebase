package com.mamaput.mamaput.jobs;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.mamaput.mamaput.shared.FakeClock;
import java.time.Duration;
import java.util.List;
import org.junit.jupiter.api.Test;

class LaterJobsTest {

    private final FakeClock clock = new FakeClock();   // it starts at 12:00
    private final InMemoryJobsStore store = new InMemoryJobsStore(clock);

    @Test
    void aJobForLaterWaitsForItsTime() {
        store.add(JobKind.ASK_FOR_REVIEW, "42", Duration.ofHours(1));
        clock.forward(Duration.ofMinutes(59));
        assertTrue(store.claim(JobKind.ASK_FOR_REVIEW, 1).isEmpty());
        clock.forward(Duration.ofMinutes(1));
        assertEquals("42", store.claim(JobKind.ASK_FOR_REVIEW, 1).get(0).about());
    }

    @Test
    void threePlannersMakeOneJobAnHour() {
        List<Planner> planners = List.of(new Planner(store, clock), new Planner(store, clock), new Planner(store, clock));
        for (int minute = 0; minute < 120; minute++) {
            planners.forEach(Planner::plan);
            clock.forward(Duration.ofMinutes(1));
        }
        assertEquals(List.of("2026-01-01T12:00:00Z", "2026-01-01T13:00:00Z"),
                store.claim(JobKind.CHECK_PAYMENTS, 100).stream().map(Job::about).toList());
    }

    @Test
    void theCountsSayHowLateWeAre() {
        store.add(JobKind.SEND_RECEIPT, "1", Duration.ZERO);
        store.add(JobKind.SEND_RECEIPT, "2", Duration.ofHours(9));
        clock.forward(Duration.ofMinutes(5));
        assertEquals(List.of(new QueueCount("send-receipt", "waiting", 2, 300)), store.counts());
    }
}
