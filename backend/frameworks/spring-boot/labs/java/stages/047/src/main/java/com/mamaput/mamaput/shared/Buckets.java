package com.mamaput.mamaput.shared;

import java.time.Duration;

/** One bucket for each key, such as an address or an email. An empty one is full again after one window. */
public interface Buckets {

    /** Takes one token, if there is one. */
    TokenBucket.Take take(String key, int capacity, Duration window);

    /** Puts one token back. */
    void giveBack(String key, int capacity, Duration window);

    /** A full bucket is the same as a new one, so we can forget it. */
    int forgetFull();
}
