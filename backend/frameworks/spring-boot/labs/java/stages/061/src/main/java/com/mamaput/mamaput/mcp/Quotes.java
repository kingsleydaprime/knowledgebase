package com.mamaput.mamaput.mcp;

import java.time.Duration;
import java.util.Optional;

/** Keeps quotes for a short time. Each belongs to one person, and nobody else can find it. */
public interface Quotes {

    Duration GOOD_FOR = Duration.ofMinutes(5);

    void keep(long userId, Quote quote);

    Optional<Quote> find(long userId, String quoteId);

    void forget(long userId, String quoteId);
}
