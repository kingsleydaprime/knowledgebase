package com.mamaput.mamaput.auth;

import java.time.Duration;
import java.util.Optional;

/** A ticket opens one stream, once, and only for a short time. That's why it may be in an address. */
public interface StreamTickets {

    Duration GOOD_FOR = Duration.ofSeconds(30);

    String give(long userId, String path);

    /** Whose ticket this is. Empty if we don't know it, or if it's for another path. Either way it's used up now. */
    Optional<Long> take(String ticket, String path);
}
