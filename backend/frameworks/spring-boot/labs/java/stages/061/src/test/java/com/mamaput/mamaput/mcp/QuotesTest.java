package com.mamaput.mamaput.mcp;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.mamaput.mamaput.shared.FakeClock;
import com.mamaput.mamaput.shared.SafeRedis;
import java.time.Duration;
import java.util.Optional;
import java.util.UUID;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;
import tools.jackson.databind.json.JsonMapper;

class QuotesTest {

    private final SafeRedis redis = new SafeRedis(
            System.getenv().getOrDefault("TEST_LIMITS_REDIS_URL", "redis://localhost:6381"));
    private final FakeClock clock = new FakeClock();
    private final Quote quote = new Quote(UUID.randomUUID().toString(), 1, "Jollof rice", 2, 3_000);

    @AfterEach
    void cleanUp() {
        redis.destroy();
    }

    private Quotes quotes(String kind) {
        return kind.equals("redis") ? new RedisQuotes(redis, new JsonMapper()) : new InMemoryQuotes(clock);
    }

    @ParameterizedTest
    @ValueSource(strings = {"redis", "memory"})
    void onlyItsPersonFindsAQuote(String kind) {
        Quotes quotes = quotes(kind);
        quotes.keep(7, quote);
        assertEquals(Optional.of(quote), quotes.find(7, quote.id()));
        assertEquals(Optional.empty(), quotes.find(8, quote.id()));
        quotes.forget(8, quote.id());
        assertEquals(Optional.of(quote), quotes.find(7, quote.id()));
        quotes.forget(7, quote.id());
        assertEquals(Optional.empty(), quotes.find(7, quote.id()));
    }

    @Test
    void afterFiveMinutesItIsGone() {
        Quotes memory = quotes("memory");
        memory.keep(7, quote);
        clock.forward(Duration.ofMinutes(5));
        assertEquals(Optional.empty(), memory.find(7, quote.id()));

        quotes("redis").keep(7, quote);
        long seconds = redis.commands().getExpire("quote:7:" + quote.id());
        assertTrue(seconds > 290 && seconds <= 300, "seconds: " + seconds);
    }
}
