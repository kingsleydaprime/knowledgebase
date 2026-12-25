---
id: d308c902-143c-4d80-a2d9-75f49cb18299
---

# Splitting Out a Microservice 2: The Outbox and the Relay

**An outbox is a table where we write down what we want to tell others, in the same transaction as the change itself.**

## Before you start
<!-- bite: 10250d44-fd64-56ff-861f-6081156b8cef -->

You should have the two programs and the contract from [[backend/frameworks/spring-boot/07-more-than-one-service/063-splitting-out-a-microservice-1|Splitting Out a Microservice 1]]. You also need the second Redis from [[backend/frameworks/spring-boot/05-what-real-products-need/047-caching-2|Caching 2]], the one that never throws anything away.

After this lesson you will be able to:

1. Say why "save, and then send" loses events.
2. Save a change and its event together.
3. Build a relay that sends each event at least once, and in the right order.

## What an outbox is
<!-- bite: 19105454-25ee-560b-b5b4-48397dc193e9 -->

Bayo pays. Our app writes it into PostgreSQL. Then it wants to say `order.paid` into Redis, where notifications will listen. And exactly in between, the power goes out.

Bayo has paid, but nobody will ever hear of it. No receipt. And no error in any log, because nothing went wrong. The line that sends just never ran.

PostgreSQL and Redis can't share a transaction. So we don't send anything at that moment. We write the event into a table in PostgreSQL, together with the payment. That's the **outbox**. A second program takes it from there and sends it.

## Think of it like this
<!-- bite: 6f7078ea-2541-5f62-8d75-1d8abfaee4b6 -->

Mama writes in her book: "Order 42, paid." On the same page, she sticks a note: "Tell the boy that 42 is paid."

Page and note belong together. If the page burns, the note burns, too. If the page is there, the note is there.

Every minute, a girl goes through the book. She takes the notes to the boy, one after the other, and then she makes a cross on each. If she faints on the way, there's no cross. So she goes once more.

**Where the picture stops working.** The boy sees that he has heard this before. A program only sees that if each note has a number. That's the `id` in our event.

## Terms used in this lesson
<!-- bite: 621a3671-3c31-5bbf-a106-cfb69541ef2e -->

1. **Outbox**: The table with events that must still go out.
2. **Relay**: The loop that takes events out of the outbox and sends them.
3. **Stream**: A list in Redis that keeps its messages, also after somebody has read them.
4. **At least once**: Every event arrives. Some may arrive twice.

## Step 1: two ways that go wrong
<!-- bite: f980b4a8-bf55-5ebb-a91b-215c1617fd23 -->

![Two ways that go wrong. First save and then send: a crash in between, and nobody hears of the payment. First send and then save: a crash in between, and everybody hears of a payment that doesn't exist.](../../../images/sb11-the-gap.svg)

Turn it around as you like, one side always loses.

**And if we send inside the transaction?** Then Redis hears it before the commit. If the commit fails, we've told a lie. It's the second way again.

You've seen the solution before. Since [[backend/frameworks/spring-boot/05-what-real-products-need/041-background-jobs-1|Background Jobs 1]], we write the job `send-receipt` into the table `jobs`, in the transaction of the payment. That's an outbox, too! But only for our own worker. Another program can't look into our database, so for it, the event must leave the house.

## Step 2: the outbox
<!-- bite: 6117b6e6-cad6-5291-bdba-11efe3d685ca -->

![The outbox. The payment and its event are saved in one transaction. The relay takes the event from there and puts it into the stream in Redis. After that it writes down that the event is gone.](../../../images/sb11-outbox.svg)

`db/migration/V023__outbox.sql`:

```sql
-- What we want to tell other programs. The relay takes it from here to the stream.
CREATE TABLE outbox (
  number       bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  event        text NOT NULL,
  said_at      timestamptz NOT NULL DEFAULT now(),
  passed_on_at timestamptz
);
CREATE INDEX outbox_waiting ON outbox (number) WHERE passed_on_at IS NULL;
CREATE INDEX outbox_old ON outbox (passed_on_at);
```

`events/Outbox.java`:

```java
package com.mamaput.mamaput.events;

import java.time.Duration;

/** Here we say what happened. It gets out of the house later, but it can't get lost. */
public interface Outbox {

    /** Only inside a transaction: the change and its event are saved together, or neither of them. */
    void say(EventData data);

    /** Deletes events that were passed on longer ago than this. */
    int forgetPassedOn(Duration age);
}
```

`events/PgOutbox.java`:

```java
package com.mamaput.mamaput.events;

import java.time.Clock;
import java.time.Duration;
import java.util.List;
import java.util.UUID;
import org.springframework.context.annotation.Profile;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;
import org.springframework.transaction.annotation.Propagation;
import org.springframework.transaction.annotation.Transactional;
import tools.jackson.databind.json.JsonMapper;

@Repository
@Profile("postgres")
public class PgOutbox implements Outbox {

    record Waiting(long number, String event) { }

    private static final long ONE_RELAY = 23;   // any number will do, if nobody else locks it

    private final JdbcTemplate jdbc;
    private final JsonMapper json;
    private final Clock clock;

    public PgOutbox(JdbcTemplate jdbc, JsonMapper json, Clock clock) {
        this.jdbc = jdbc;
        this.json = json;
        this.clock = clock;
    }

    @Override
    @Transactional(propagation = Propagation.MANDATORY)   // without a transaction around it, this is an error
    public void say(EventData data) {
        Event event = new Event(UUID.randomUUID(), data.type(), data.version(), clock.instant(), data);
        jdbc.update("INSERT INTO outbox (event) VALUES (?)", json.writeValueAsString(event));
    }

    /** True for one relay at a time, until its transaction ends. Two at once would mix up the order. */
    boolean itsMyTurn() {
        return jdbc.queryForObject("SELECT pg_try_advisory_xact_lock(?)", Boolean.class, ONE_RELAY);
    }

    List<Waiting> waiting(int most) {
        return jdbc.query("SELECT number, event FROM outbox WHERE passed_on_at IS NULL ORDER BY number LIMIT ?",
                (rs, rowNum) -> new Waiting(rs.getLong("number"), rs.getString("event")), most);
    }

    void passedOn(List<Waiting> events) {
        jdbc.batchUpdate("UPDATE outbox SET passed_on_at = now() WHERE number = ?",
                events.stream().map(event -> new Object[] {event.number()}).toList());
    }

    @Override
    public int forgetPassedOn(Duration age) {
        return jdbc.update("DELETE FROM outbox WHERE passed_on_at < now() - ? * interval '1 second'", age.toSeconds());
    }
}
```

1. **`Propagation.MANDATORY`**: You call `say` without a transaction? Then you get an error at once, in the first test. Otherwise it would work, and only lose an event once a year.
2. **We write the finished text**, with its `id`. If the relay sends it twice, both are exactly the same.
3. **`WHERE passed_on_at IS NULL`** in the index: it holds only what's waiting. So it stays small, even after a million events.

Without PostgreSQL there's no worker either, so `InMemoryOutbox` does nothing.

## Step 3: say it
<!-- bite: 78323a8f-79cc-5471-8057-c840fbef0d47 -->

Who says that an order is paid? `OrdersService`, because orders belong to it. In `markPaid`:

```java
    /** Not for a route: only a payment that we checked may call this. */
    public boolean markPaid(long orderId, int paidNaira) {
        return transactions.inTransaction(() -> {
            if (!ordersRepository.markPaid(orderId, paidNaira)) {
                return false;
            }
            Order order = ordersRepository.findById(orderId).orElseThrow();
            outbox.say(new OrderPaid(orderId, order.customerId(), order.dishId(), order.quantity(), paidNaira));
            news.publishEvent(new OrderChanged(orderId));
            return true;
        });
    }
```

This runs inside the transaction of the payment. `inTransaction` joins one that's already there. So the payment, the order and the event are saved together.

In `changeStatus`, two more lines:

```java
            if ("ready".equals(status)) {
                partnerWebhooks.orderReady(orderId, order.quantity());
                outbox.say(new OrderReady(orderId, order.customerId()));
            }
            if ("collected".equals(status)) {
                jobs.add(JobKind.ASK_FOR_REVIEW, String.valueOf(orderId), Duration.ofHours(1));
                outbox.say(new OrderCollected(orderId, order.customerId()));
            }
```

`Outbox outbox` is the new last value in the constructor. In `OrdersServiceTest` and `OrderOwnershipTest`, it's one more `null`.

**Bayo taps twice, or the cook does.** `markPaid` says false the second time, and `changeStatus` returns early. So nothing is said twice.

## Step 4: the relay
<!-- bite: 483c3c21-3ca3-5b1c-8a43-e694e9db5b21 -->

`events/Relay.java`:

```java
package com.mamaput.mamaput.events;

import com.mamaput.mamaput.events.PgOutbox.Waiting;
import com.mamaput.mamaput.shared.SafeRedis;
import com.mamaput.mamaput.shared.Transactions;
import java.util.List;
import java.util.Map;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.context.annotation.Profile;
import org.springframework.dao.DataAccessException;
import org.springframework.data.redis.connection.RedisStreamCommands.XAddOptions;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

/** Carries events from the outbox to the stream, in the order in which we said them. */
@Component
@Profile("worker")
public class Relay {

    public static final String STREAM = "orders";

    private static final Logger LOG = LoggerFactory.getLogger(Relay.class);
    private static final int AT_ONCE = 100;
    private static final XAddOptions KEEP = XAddOptions.maxlen(100_000).approximateTrimming(true);

    private final PgOutbox outbox;
    private final SafeRedis redis;
    private final Transactions transactions;

    public Relay(PgOutbox outbox, SafeRedis redis, Transactions transactions) {
        this.outbox = outbox;
        this.redis = redis;
        this.transactions = transactions;
    }

    @Scheduled(fixedDelayString = "${mama.put.relay-pause}")
    public void passOn() {
        try {
            while (passOnSome() == AT_ONCE) { }   // many are waiting, so no pause now
        } catch (DataAccessException ex) {
            LOG.warn("events are waiting: {}. We try again soon.", ex.getClass().getSimpleName());
        }
    }

    /** If anything breaks in here, the events stay in the outbox. Some may then go out twice, with the same id. */
    int passOnSome() {
        return transactions.inTransaction(() -> {
            if (!outbox.itsMyTurn()) {
                return 0;   // another worker is at it
            }
            List<Waiting> events = outbox.waiting(AT_ONCE);
            for (Waiting waiting : events) {
                redis.commands().opsForStream().add(STREAM, Map.of("event", waiting.event()), KEEP);
            }
            outbox.passedOn(events);
            return events.size();
        });
    }
}
```

And in `application.properties`:

```properties
mama.put.relay-pause=${RELAY_PAUSE:500ms}
```

It only runs in the worker, twice a second.

1. **`add`** puts the event at the end of the stream `orders`. The command in Redis is `XADD`. The stream keeps about the last 100,000 events, so it can't grow for ever.
2. **Which Redis?** `SafeRedis`. The other one, for the cache, may throw things away.
3. **First send, then mark.** If the relay dies in between, the event is sent again. The other way round, it would be lost. So: at least once.
4. **Redis is down?** `add` throws, the transaction ends without a change, and all events keep waiting.

## Step 4: why only one relay at a time
<!-- bite: b17a6cec-5c5f-559a-af97-03fa1f743145 -->

Two workers run, so there are two relays. For our jobs, that was good: each took other rows, with `SKIP LOCKED`. Why not here?

Because of the order. Relay 1 takes events 1 to 100, relay 2 takes 101 to 200, and relay 2 is faster. Then notifications hears "your food was collected" before "your food is ready".

So `pg_try_advisory_xact_lock(23)` lets only one in. It's a lock with a number, and not on any row. Who doesn't get it goes home, and looks again half a second later. If the first worker dies, PostgreSQL opens the lock by itself.

One relay is enough: on our laptop, it carried 20,000 events in two to three seconds. We'll never sell that much rice.

Old events go, too. `CleanUpJob` gets the outbox and one more line:

```java
        LOG.info("forgot {} old events", outbox.forgetPassedOn(Duration.ofDays(30)));
```

## Step 5: the tests
<!-- bite: a589abf9-5c71-56cd-a0d8-75dae13ec37f -->

`events/OutboxTest.java` needs PostgreSQL and the Redis on port 6381:

```java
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
        redis.commands().delete(Relay.STREAM);
        relay = new Relay(outbox, redis, transactions);
        bayo = testUsers.add(Role.CUSTOMER);
        cook = testUsers.add(Role.STAFF);
        dishId = jdbc.queryForObject("INSERT INTO dishes (name, price_naira, portions_left) "
                + "VALUES ('Outbox test rice', 1000, 10) RETURNING id", Long.class);
    }

    @AfterEach
    void cleanUp() {
        jdbc.update("DELETE FROM outbox");
        redis.commands().delete(Relay.STREAM);
        redis.destroy();
        jdbc.update("DELETE FROM jobs WHERE about IN (SELECT id::text FROM orders WHERE dish_id = ?)", dishId);
        jdbc.update("DELETE FROM orders WHERE dish_id = ?", dishId);
        jdbc.update("DELETE FROM dishes WHERE id = ?", dishId);
        jdbc.update("DELETE FROM users WHERE email LIKE '%@test.example'");
    }

    private List<JsonNode> inTheStream() {
        return redis.commands().<String, String>opsForStream().range(Relay.STREAM, Range.unbounded()).stream()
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
            outbox.say(new OrderReady(orderId, 7L));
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
            outbox.say(new OrderReady(1, 7L));
            throw new IllegalStateException("the change didn't work");
        }));
        assertEquals(0, waiting());
    }

    @Test
    void withoutATransactionItIsAnError() {
        assertThrows(IllegalTransactionStateException.class, () -> outbox.say(new OrderReady(1, 7L)));
        assertEquals(0, waiting());
    }

    @Test
    void withoutRedisTheEventsWait() {
        say(1);
        SafeRedis nobody = new SafeRedis("redis://localhost:1");
        Relay blocked = new Relay(outbox, nobody, transactions);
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
```

1. **`twiceIsPossibleButTheIdIsTheSame`** plays the crash. It lets the relay send, and then takes its transaction away.
2. **`whileOneRelayWorksTheOtherDoesNothing`** holds the lock itself. So it doesn't depend on luck, as `twoRelaysKeepTheOrder` does.

## Trying it: pull the plug
<!-- bite: 7f5d89b3-21c5-52fc-9ed0-376e3f915b9b -->

Start PostgreSQL, the Redis on 6381, the app and the worker, as in [[backend/frameworks/spring-boot/05-what-real-products-need/041-background-jobs-1|Background Jobs 1]]. Pay for an order, and look into the stream:

```bash
redis-cli -p 6381 xrange orders - +
```

You see a number that Redis gave, the word `event`, and our text with `order.paid`.

Then we did something mean. We put 20,000 events into the outbox, and killed the worker in the middle with `kill -9`. That's like pulling the plug:

```text
killed, waiting: 16600
```

We started a new worker. It went on by itself, until nothing was waiting. In four rounds, we had said 80,000 events. In the stream there were 80,008. **None was lost, and 8 came twice**, because the worker died before it could mark them. That's "at least once", for real. Your number will be another one.

Last, we switched Redis off and said three more events. The worker wrote this, about every second:

```text
events are waiting: QueryTimeoutException. We try again soon.
```

Half a second after Redis was back, all three were gone.

## Your project so far
<!-- bite: ab00a0b3-eec4-56d3-bdd5-6e8f2af783eb -->

```text
mama-put/
└── src/
    ├── main/java/com/mamaput/mamaput/
    │   ├── events/
    │   │   ├── Outbox.java                       ← NEW
    │   │   ├── PgOutbox.java, InMemoryOutbox.java ← NEW
    │   │   └── Relay.java                        ← NEW: runs in the worker
    │   ├── jobs/CleanUpJob.java                  ← forgets old events
    │   └── orders/OrdersService.java             ← says paid, ready and collected
    ├── main/resources/
    │   ├── application.properties                ← relay-pause
    │   └── db/migration/V023__outbox.sql         ← NEW
    └── test/java/com/mamaput/mamaput/events/
        └── OutboxTest.java                       ← NEW
```

`contracts/` and `notifications/` stay as they are. The receipts still come from our own worker.

## Common pitfalls
<!-- bite: 99a2f71f-8427-511d-8d9d-cd48fc897899 -->

1. **Sending right after the commit.** It works a million times, and then the power goes out.
2. **Sending inside the transaction.** The others hear of something that may never happen.
3. **First mark, then send.** That's "at most once": a crash loses the event.
4. **Several relays with `SKIP LOCKED`.** Fast, but the events overtake each other.
5. **Making a new `id` for each try.** Then nobody can see that it's the same event.
6. **Believing that every event comes once.** The reader must cope with two.

## Check your understanding
<!-- bite: 3a07b2ff-16e8-595e-a949-e7c21ec8e874 -->

Try each one before you open the answer.

1. <!-- q: open id="7280127a" -->
   Bayo has paid, and the app dies one moment after the commit. Is `order.paid` lost?

   <details><summary>Answer</summary>

   No. It was saved together with the payment. When a worker runs again, the relay finds it.

   </details>

2. <!-- q: mcq id="b0373160" -->
   The relay has put an event into the stream, and dies before it can mark it. What happens next?

   - [ ] The event is lost
   - [ ] Redis deletes it
   - [x] It's in the stream twice, with the same `id`
   - [ ] It's in the stream twice, with two ids

   <details><summary>Answer</summary>

   It isn't marked, so it's sent again. It's the same text, with the same `id`.

   </details>

3. <!-- q: mcq id="3795b5f2" -->
   Somebody calls `outbox.say(…)` where no transaction is open. What does `MANDATORY` do?

   - [ ] It opens a new transaction
   - [x] It throws an error
   - [ ] It waits for a transaction
   - [ ] It sends the event at once

   <details><summary>Answer</summary>

   It doesn't open one for you. It complains, so you notice it while you're still writing the code.

   </details>

4. <!-- q: open id="4bf1b63a" -->
   Why not two relays at the same time, when two are faster?

   <details><summary>Answer</summary>

   They'd send in a mixed order. Then "collected" could come before "ready".

   </details>

5. <!-- q: open id="acbd24e9" -->
   Redis is away for an hour. What happens to the orders, and what happens to the events?

   <details><summary>Answer</summary>

   The orders go on as always. The events wait in the outbox. When Redis is back, the relay sends all of them, the oldest first.

   </details>

6. <!-- q: mcq id="96a72d1b" -->
   Why does the event go into the outbox as finished text, and not as single columns?

   - [x] So that every try sends exactly the same
   - [ ] PostgreSQL is faster with text
   - [ ] Redis can't read columns
   - [ ] It takes less room

   <details><summary>Answer</summary>

   The relay doesn't have to build anything, and a second try is exactly the same.

   </details>

7. <!-- q: exact id="55ae8e71" answer="3" -->
   The outbox has 250 events waiting. The relay takes 100 at once. How often does `passOnSome` run before it takes a pause?

   <details><summary>Answer</summary>

   100, 100 and 50. The third time brings fewer than 100, so the loop ends.

   </details>

8. <!-- q: open id="ff19334e" -->
   Our table `jobs` is an outbox, too. Then why do we need a second table?

   <details><summary>Answer</summary>

   Only our own worker can read `jobs`. An event is for other programs, and they mustn't look into our database.

   </details>

## Practice
<!-- bite: 1fbbf9cb-a62d-5ed7-9343-af2ad296d654 -->

1. In `PgOutbox`, change `MANDATORY` to `REQUIRES_NEW`, and run `OutboxTest`. Which test fails, and what would go wrong in real life?
2. Say `order.cancelled` in `cancelUnpaid`. Write the contract first.
3. Add a line to `GET /admin/queues` that shows how many events are waiting, and how old the oldest one is.
4. Notifications was broken for a week, and the stream has forgotten the oldest events. How do you send them again from the outbox? How long do you have for that?

**Done when** each paid order has exactly one `order.paid` in the outbox, it's in the stream a second later, and a worker that is killed in the middle loses nothing.

## Before moving on
<!-- bite: 421a0d88-0146-54dc-a78e-7985586c68a1 -->

Now the app says what happens, and nothing gets lost.

But nobody listens yet! And whoever listens has three problems. The same event may come twice. The listener may die with a message in its hand. And one day an event comes that it has never heard of.

**Next:** [[backend/frameworks/spring-boot/07-more-than-one-service/065-splitting-out-a-microservice-3|Splitting Out a Microservice 3]]. Notifications reads the stream, asks for Bayo's address, and sends the receipt.

## Related
<!-- bite: b6ba7513-f0ea-5fa8-b1ef-754093305b40 -->

- [[backend/frameworks/spring-boot/07-more-than-one-service/063-splitting-out-a-microservice-1|Previous: Splitting Out a Microservice 1]]
- [[backend/frameworks/spring-boot/05-what-real-products-need/041-background-jobs-1|Background Jobs 1]]: the table `jobs`, our first outbox
- [[backend/frameworks/spring-boot/05-what-real-products-need/051-real-time-2|Real Time 2]]: Redis pub/sub, which forgets everything that nobody hears

## About this lesson
<!-- bite: 05326e8a-2f85-4ba0-a038-aa2694c115a6 -->

- **Run:** 2026-12-25, on Spring Boot 4.2.1, Java 21.0.13, PostgreSQL 18.6 and Valkey. All tests and the checks against the running programs pass. We broke 10 rules on purpose, and each one was noticed. With one of them (never marking an event), the relay runs in a circle for ever, so the test class never ends; run alone, `anOrderTellsItsStory` fails at once. We killed the real worker in the middle of 20,000 events, twice. Not tried: two workers for a long time, and a stream that's full.
- **Level:** Advanced. Lesson 64, part 2 of 4 on splitting out a microservice, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers the outbox, a relay with an advisory lock, Redis Streams, and delivery at least once and in order.
