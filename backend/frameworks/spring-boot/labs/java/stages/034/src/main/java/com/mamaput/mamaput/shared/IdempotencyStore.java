package com.mamaput.mamaput.shared;

/** Remembers which requests we have already answered, and with what. */
public interface IdempotencyStore {

    /** After this many seconds without an answer, we believe that the work has crashed. */
    int GIVE_UP_AFTER_SECONDS = 60;

    /** What we find when a request comes with a key. There are exactly these four. */
    sealed interface Claim permits Yours, StillWorking, Finished, OtherRequest {
    }

    /** The key is new. Do the work, then call finish or release. */
    record Yours() implements Claim {
    }

    /** The same request is being worked on right now. */
    record StillWorking() implements Claim {
    }

    /** The same request was answered before. This was the answer. */
    record Finished(int status, String body, String location) implements Claim {
    }

    /** The key belongs to a different request. */
    record OtherRequest() implements Claim {
    }

    Claim claim(long userId, String key, String fingerprint);

    void finish(long userId, String key, Finished answer);

    /** Forgets the key, so that it can be used again. */
    void release(long userId, String key);
}
