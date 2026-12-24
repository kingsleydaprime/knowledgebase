package com.mamaput.mamaput.shared;

import java.time.Duration;

/** How long to wait before the next try: 30 seconds, then twice as long each time, but never over 6 hours. */
public final class Backoff {

    private static final long FIRST = 30;
    private static final long MOST = 6 * 60 * 60;

    private Backoff() {
    }

    /** failures is 1 after the first failure. luck is a random number from 0 up to 1, and adds up to a fifth. */
    public static Duration pause(int failures, double luck) {
        long seconds = FIRST;
        for (int i = 1; i < failures && seconds < MOST; i++) {
            seconds = Math.min(seconds * 2, MOST);
        }
        return Duration.ofSeconds(seconds + (long) (seconds * 0.2 * luck));
    }
}
