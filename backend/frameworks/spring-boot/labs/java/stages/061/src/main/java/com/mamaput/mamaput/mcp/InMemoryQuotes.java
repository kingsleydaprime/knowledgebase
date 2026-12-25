package com.mamaput.mamaput.mcp;

import java.time.Clock;
import java.time.Instant;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;
import org.springframework.context.annotation.Profile;
import org.springframework.stereotype.Component;

@Component
@Profile("!postgres")
public class InMemoryQuotes implements Quotes {

    private record Kept(long userId, Quote quote, Instant end) {
    }

    private final Map<String, Kept> quotes = new ConcurrentHashMap<>();
    private final Clock clock;

    public InMemoryQuotes(Clock clock) {
        this.clock = clock;
    }

    @Override
    public void keep(long userId, Quote quote) {
        Instant now = clock.instant();
        quotes.values().removeIf(kept -> !now.isBefore(kept.end()));
        quotes.put(quote.id(), new Kept(userId, quote, now.plus(GOOD_FOR)));
    }

    @Override
    public Optional<Quote> find(long userId, String quoteId) {
        return Optional.ofNullable(quotes.get(quoteId))
                .filter(kept -> kept.userId() == userId && clock.instant().isBefore(kept.end()))
                .map(Kept::quote);
    }

    @Override
    public void forget(long userId, String quoteId) {
        quotes.values().removeIf(kept -> kept.userId() == userId && kept.quote().id().equals(quoteId));
    }
}
