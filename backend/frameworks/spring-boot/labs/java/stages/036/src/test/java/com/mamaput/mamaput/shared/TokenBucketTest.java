package com.mamaput.mamaput.shared;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.time.Duration;
import org.junit.jupiter.api.Test;

class TokenBucketTest {

    private static final Duration WINDOW = Duration.ofMinutes(15);

    private final FakeClock clock = new FakeClock();
    private final TokenBucket bucket = new TokenBucket(5, WINDOW, clock);

    private void empty() {
        for (int i = 0; i < 5; i++) {
            assertTrue(bucket.take().allowed());
        }
    }

    @Test
    void theSixthMustWaitThreeMinutes() {
        empty();
        assertEquals(new TokenBucket.Take(false, 0, 180), bucket.take());
        clock.forward(Duration.ofSeconds(179));
        assertFalse(bucket.take().allowed());
        clock.forward(Duration.ofSeconds(1));
        assertTrue(bucket.take().allowed());
        assertFalse(bucket.take().allowed());
    }

    @Test
    void aTokenComesBack() {
        empty();
        bucket.giveBack();
        assertTrue(bucket.take().allowed());
        assertFalse(bucket.take().allowed());
    }

    @Test
    void neverHoldsMoreThanFive() {
        clock.forward(Duration.ofDays(1));
        empty();
        assertFalse(bucket.take().allowed());
        clock.forward(Duration.ofDays(1));
        bucket.giveBack();
        empty();
        assertFalse(bucket.take().allowed());
    }

    @Test
    void fullBucketsAreThrownAway() {
        TokenBuckets buckets = new TokenBuckets(5, WINDOW, clock);
        buckets.of("quiet").take();
        for (int i = 0; i < 5; i++) {
            buckets.of("busy").take();
        }
        clock.forward(Duration.ofMinutes(4));   // enough to refill one token, not five
        buckets.of("new");
        assertEquals(2, buckets.size());        // "quiet" is gone
        assertFalse(buckets.of("busy").isFull());
    }
}
