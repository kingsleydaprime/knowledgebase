package com.mamaput.mamaput.shared;

import java.time.Clock;
import java.time.Duration;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Component;

/** Buckets in the memory of this one program. */
@Component
@Profile("!postgres")
public class TokenBuckets implements Buckets {

    private static final long TIDY_EVERY_MILLIS = 60_000;

    private final Map<String, TokenBucket> buckets = new ConcurrentHashMap<>();
    private final Clock clock;
    private volatile long tidiedAt;

    public TokenBuckets() {
        this(Clock.systemUTC());
    }

    TokenBuckets(Clock clock) {
        this.clock = clock;
        this.tidiedAt = clock.millis();
    }

    @Override
    public TokenBucket.Take take(String key, int capacity, Duration window) {
        return of(key, capacity, window).take();
    }

    @Override
    public void giveBack(String key, int capacity, Duration window) {
        of(key, capacity, window).giveBack();
    }

    private TokenBucket of(String key, int capacity, Duration window) {
        long now = clock.millis();
        if (now - tidiedAt >= TIDY_EVERY_MILLIS) {
            tidiedAt = now;
            forgetFull();
        }
        return buckets.computeIfAbsent(key, k -> new TokenBucket(capacity, window, clock));
    }

    @Override
    public int forgetFull() {
        int before = buckets.size();
        buckets.values().removeIf(TokenBucket::isFull);
        return before - buckets.size();
    }

    int size() {
        return buckets.size();
    }
}
