package com.mamaput.mamaput.auth;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.mamaput.mamaput.shared.FakeClock;
import com.mamaput.mamaput.shared.SafeRedis;
import java.time.Duration;
import java.util.Optional;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.ValueSource;

class StreamTicketsTest {

    private static final String KITCHEN = "/kitchen/orders/stream";

    private final SafeRedis redis = new SafeRedis(
            System.getenv().getOrDefault("TEST_LIMITS_REDIS_URL", "redis://localhost:6381"));
    private final FakeClock clock = new FakeClock();

    @AfterEach
    void cleanUp() {
        redis.destroy();
    }

    private StreamTickets tickets(String kind) {
        return kind.equals("redis") ? new RedisStreamTickets(redis) : new InMemoryStreamTickets(clock);
    }

    @ParameterizedTest
    @ValueSource(strings = {"redis", "memory"})
    void aTicketWorksOnce(String kind) {
        StreamTickets tickets = tickets(kind);
        String ticket = tickets.give(7, KITCHEN);
        assertEquals(Optional.of(7L), tickets.take(ticket, KITCHEN));
        assertEquals(Optional.empty(), tickets.take(ticket, KITCHEN));
        assertEquals(Optional.empty(), tickets.take("made-up", KITCHEN));
    }

    @ParameterizedTest
    @ValueSource(strings = {"redis", "memory"})
    void aTicketForOneOrderOpensNoOther(String kind) {
        StreamTickets tickets = tickets(kind);
        String ticket = tickets.give(7, "/orders/42/stream");
        assertEquals(Optional.empty(), tickets.take(ticket, "/orders/43/stream"));
        assertEquals(Optional.empty(), tickets.take(tickets.give(7, "/orders/42/stream"), KITCHEN));
    }

    @ParameterizedTest
    @ValueSource(strings = {"redis", "memory"})
    void twentyAtOnceAndOneGetsIn(String kind) {
        StreamTickets tickets = tickets(kind);
        String ticket = tickets.give(7, KITCHEN);
        AtomicInteger in = new AtomicInteger();
        try (var threads = Executors.newFixedThreadPool(20)) {
            for (int i = 0; i < 20; i++) {
                threads.submit(() -> tickets.take(ticket, KITCHEN).ifPresent(user -> in.incrementAndGet()));
            }
        }
        assertEquals(1, in.get());
    }

    @Test
    void afterThirtySecondsItIsWorthNothing() {
        StreamTickets memory = tickets("memory");
        String ticket = memory.give(7, KITCHEN);
        clock.forward(Duration.ofSeconds(30));
        assertEquals(Optional.empty(), memory.take(ticket, KITCHEN));

        String inRedis = tickets("redis").give(7, KITCHEN);
        long seconds = redis.commands().getExpire("ticket:" + inRedis);
        assertTrue(seconds > 25 && seconds <= 30, seconds + " seconds");
    }

    @Test
    void withoutRedisWeSaySo() {
        SafeRedis nobody = new SafeRedis("redis://localhost:1");
        try {
            assertThrows(NoTicketsException.class, () -> new RedisStreamTickets(nobody).give(7, KITCHEN));
        } finally {
            nobody.destroy();
        }
    }
}
