package com.mamaput.mamaput.events;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import com.mamaput.mamaput.TestUsers;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.events.EventData.OrderReady;
import com.mamaput.mamaput.orders.Order;
import com.mamaput.mamaput.orders.OrdersService;
import com.mamaput.mamaput.orders.PlaceOrder;
import com.mamaput.mamaput.shared.SafeRedis;
import com.mamaput.mamaput.shared.Transactions;
import java.time.Duration;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import java.util.stream.LongStream;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.dao.DataAccessException;
import org.springframework.data.domain.Range;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.transaction.IllegalTransactionStateException;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.json.JsonMapper;

@SpringBootTest
@ActiveProfiles("postgres")
class OutboxTest {

    private final SafeRedis redis = new SafeRedis(
            System.getenv().getOrDefault("TEST_LIMITS_REDIS_URL", "redis://localhost:6381"));

    @Autowired
    PgOutbox outbox;

    @Autowired
    Transactions transactions;

    @Autowired
    OrdersService orders;

    @Autowired
    TestUsers testUsers;

    @Autowired
    JdbcTemplate jdbc;

    @Autowired
    JsonMapper json;

    Relay relay;
    AuthUser bayo;
    AuthUser cook;
    long dishId;

    @BeforeEach
    void anEmptyOutbox() {
        jdbc.update("DELETE FROM outbox");
        redis.commands().delete(RedisBus.STREAM);
        relay = new Relay(outbox, new RedisBus(redis), transactions);
        bayo = testUsers.add(Role.CUSTOMER);
        cook = testUsers.add(Role.STAFF);
        dishId = jdbc.queryForObject("INSERT INTO dishes (name, price_naira, portions_left) "
                + "VALUES ('Outbox test rice', 1000, 10) RETURNING id", Long.class);
    }

    @AfterEach
    void cleanUp() {
        jdbc.update("DELETE FROM outbox");
        redis.commands().delete(RedisBus.STREAM);
        redis.destroy();
        jdbc.update("DELETE FROM jobs WHERE about IN (SELECT id::text FROM orders WHERE dish_id = ?)", dishId);
        jdbc.update("DELETE FROM orders WHERE dish_id = ?", dishId);
        jdbc.update("DELETE FROM dishes WHERE id = ?", dishId);
        jdbc.update("DELETE FROM users WHERE email LIKE '%@test.example'");
    }

    private List<JsonNode> inTheStream() {
        return redis.commands().<String, String>opsForStream().range(RedisBus.STREAM, Range.unbounded()).stream()
                .map(message -> json.readTree(message.getValue().get("event"))).toList();
    }

    private List<Long> numbersInTheStream() {
        return inTheStream().stream().map(event -> event.at("/data/orderId").asLong()).toList();
    }

    private int waiting() {
        return jdbc.queryForObject("SELECT count(*) FROM outbox WHERE passed_on_at IS NULL", Integer.class);
    }

    private void say(long orderId) {
        transactions.inTransaction(() -> {
            outbox.say(new OrderReady(orderId, 7L, 1));
            return null;
        });
    }

    @Test
    void anOrderTellsItsStory() {
        Order order = orders.place(bayo, new PlaceOrder(dishId, 2), UUID.randomUUID().toString());
        assertEquals(false, orders.markPaid(order.id(), 1_999));   // the wrong amount: nothing happened
        assertEquals(0, waiting());
        orders.markPaid(order.id(), 2_000);
        orders.markPaid(order.id(), 2_000);   // the second time, nothing happens
        orders.changeStatus(cook, order.id(), "ready");
        orders.changeStatus(cook, order.id(), "ready");
        orders.changeStatus(cook, order.id(), "collected");
        assertEquals(3, relay.passOnSome());
        assertEquals(0, relay.passOnSome());

        List<JsonNode> events = inTheStream();
        assertEquals(List.of("order.paid", "order.ready", "order.collected"),
                events.stream().map(event -> event.get("type").asString()).toList());
        assertEquals(json.writeValueAsString(new EventData.OrderPaid(order.id(), bayo.id(), dishId, 2, 2_000)),
                events.getFirst().get("data").toString());
    }

    @Test
    void nothingHappenedMeansNothingIsSaid() {
        assertThrows(IllegalStateException.class, () -> transactions.inTransaction(() -> {
            outbox.say(new OrderReady(1, 7L, 1));
            throw new IllegalStateException("the change didn't work");
        }));
        assertEquals(0, waiting());
    }

    @Test
    void withoutATransactionItIsAnError() {
        assertThrows(IllegalTransactionStateException.class, () -> outbox.say(new OrderReady(1, 7L, 1)));
        assertEquals(0, waiting());
    }

    @Test
    void withoutRedisTheEventsWait() {
        say(1);
        SafeRedis nobody = new SafeRedis("redis://localhost:1");
        Relay blocked = new Relay(outbox, new RedisBus(nobody), transactions);
        assertThrows(DataAccessException.class, blocked::passOnSome);
        blocked.passOn();   // the clock calls this one, and it only writes to the log
        nobody.destroy();
        assertEquals(1, waiting());
        relay.passOn();
        assertEquals(List.of(1L), numbersInTheStream());
    }

    /** The relay dies after it sent the event, but before it could write that down. */
    @Test
    void twiceIsPossibleButTheIdIsTheSame() {
        say(1);
        assertThrows(IllegalStateException.class, () -> transactions.inTransaction(() -> {
            relay.passOnSome();
            throw new IllegalStateException("crash");
        }));
        relay.passOn();
        List<JsonNode> events = inTheStream();
        assertEquals(2, events.size());
        assertEquals(events.get(0).get("id"), events.get(1).get("id"));
    }

    @Test
    void twoRelaysKeepTheOrder() throws Exception {
        List<Long> numbers = LongStream.rangeClosed(1, 450).boxed().toList();
        numbers.forEach(this::say);
        try (ExecutorService pool = Executors.newFixedThreadPool(2)) {
            pool.submit(relay::passOn);
            pool.submit(relay::passOn);
            pool.shutdown();
            assertTrue(pool.awaitTermination(20, TimeUnit.SECONDS));
        }
        relay.passOn();
        assertEquals(numbers, numbersInTheStream());
    }

    @Test
    void whileOneRelayWorksTheOtherDoesNothing() throws Exception {
        say(1);
        try (ExecutorService pool = Executors.newSingleThreadExecutor()) {
            transactions.inTransaction(() -> {
                assertTrue(outbox.itsMyTurn());
                try {
                    assertEquals(0, pool.submit(relay::passOnSome).get(5, TimeUnit.SECONDS));
                } catch (Exception ex) {
                    throw new IllegalStateException(ex);
                }
                return null;
            });
        }
        assertEquals(1, relay.passOnSome());
    }

    @Test
    void oldEventsAreForgottenButWaitingOnesNever() {
        say(1);
        relay.passOn();
        say(2);
        jdbc.update("UPDATE outbox SET said_at = said_at - interval '31 days', passed_on_at = passed_on_at - interval '31 days'");
        assertEquals(1, outbox.forgetPassedOn(Duration.ofDays(30)));
        assertEquals(1, waiting());
    }
}
