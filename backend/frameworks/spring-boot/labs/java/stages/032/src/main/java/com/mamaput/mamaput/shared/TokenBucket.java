package com.mamaput.mamaput.shared;

import java.time.Clock;
import java.time.Duration;

/** Holds up to `capacity` tokens. An empty bucket is full again after one window. */
public class TokenBucket {

    public record Take(boolean allowed, int remaining, long retryAfterSeconds) {
    }

    private final int capacity;
    private final double millisPerToken;
    private final Clock clock;
    private double tokens;
    private long updatedAt;

    public TokenBucket(int capacity, Duration window, Clock clock) {
        this.capacity = capacity;
        this.millisPerToken = (double) window.toMillis() / capacity;
        this.clock = clock;
        this.tokens = capacity;
        this.updatedAt = clock.millis();
    }

    /** Takes one token, if there is one. */
    public synchronized Take take() {
        refill();
        if (tokens < 1) {
            long wait = (long) Math.ceil((1 - tokens) * millisPerToken / 1000);
            return new Take(false, 0, wait);
        }
        tokens--;
        return new Take(true, (int) tokens, 0);
    }

    /** Puts one token back. */
    public synchronized void giveBack() {
        refill();
        tokens = Math.min(capacity, tokens + 1);
    }

    public synchronized boolean isFull() {
        refill();
        return tokens >= capacity;
    }

    private void refill() {
        long now = clock.millis();
        long passed = Math.max(0, now - updatedAt);   // a computer's clock is sometimes set back a little
        tokens = Math.min(capacity, tokens + passed / millisPerToken);
        updatedAt = now;
    }
}
