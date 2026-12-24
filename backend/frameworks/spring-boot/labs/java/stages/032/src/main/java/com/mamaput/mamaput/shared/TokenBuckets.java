package com.mamaput.mamaput.shared;

import java.time.Clock;
import java.time.Duration;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/** One bucket for each key, such as an address or an email. */
public class TokenBuckets {

    private static final long TIDY_EVERY_MILLIS = 60_000;

    private final Map<String, TokenBucket> buckets = new ConcurrentHashMap<>();
    private final int capacity;
    private final Duration window;
    private final Clock clock;
    private volatile long tidiedAt;

    public TokenBuckets(int capacity, Duration window, Clock clock) {
        this.capacity = capacity;
        this.window = window;
        this.clock = clock;
        this.tidiedAt = clock.millis();
    }

    public TokenBucket of(String key) {
        tidy();
        return buckets.computeIfAbsent(key, k -> new TokenBucket(capacity, window, clock));
    }

    /** A full bucket is the same as a new one, so we can forget it. */
    private void tidy() {
        long now = clock.millis();
        if (now - tidiedAt >= TIDY_EVERY_MILLIS) {
            tidiedAt = now;
            buckets.values().removeIf(TokenBucket::isFull);
        }
    }

    int size() {
        return buckets.size();
    }
}
