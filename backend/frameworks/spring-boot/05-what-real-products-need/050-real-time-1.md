---
id: 48ee05e0-576d-4cf4-86ed-94203b715927
---

# Real-time Updates 1: A Stream for the Kitchen

**With real-time updates, the server speaks first: it tells the screen as soon as something changes.**

## Before you start
<!-- bite: ecf31095-3dae-416e-ae9f-f778d5392a53 -->

You should have the paid orders from [[backend/frameworks/spring-boot/05-what-real-products-need/039-payments-and-webhooks-2|Payments and Webhooks 2]], and you should know what "after the commit" means from [[backend/frameworks/spring-boot/05-what-real-products-need/047-caching-2|Caching with Redis 2]].

After this lesson you will be able to:

1. Choose between asking again and again, a stream, and a WebSocket.
2. Send news to an open screen with Spring's `SseEmitter`.
3. Make sure that no order gets lost when the Wi-Fi drops.

## What real-time updates are
<!-- bite: 4970acc9-70b3-4f46-a372-d639c64d4b7a -->

Until now, the phone asks and our app answers. Then the connection has done its job. If something happens a second later, the phone doesn't know, because nobody asked.

In the kitchen that's a problem. At 12:40 Ada pays. Her order is in the database, but the cook sees it only when somebody presses "reload". That can take three minutes, and Ada is hungry.

So we need an answer that doesn't end. The screen asks once in the morning, and our app keeps on writing into the same answer all day.

## Think of it like this
<!-- bite: d5330872-9b5d-4228-ab32-165ee9744ff6 -->

Bayo waits for his food. He can walk to the counter every minute and ask: "Is it ready?" Mama says "no" twenty times, and both of them get tired.

Or Mama says: "Sit down, I'll shout your number." Now Bayo only listens. When his food is ready, she shouts "42!"

**Where the picture stops working.** If Bayo goes outside to make a call, he misses the shout. Our screens "go outside", too, when the Wi-Fi drops. So whoever comes back first gets the full list of what's open now.

## Terms used in this lesson
<!-- bite: c11ec5ac-e176-4edc-bb05-9989c74f7367 -->

1. **Polling**: Asking again and again, for example every 2 seconds.
2. **Server-sent events (SSE)**: An answer that stays open, and into which the server writes small messages. They only go one way, from the server to the screen.
3. **WebSocket**: A connection on which both sides can talk at any time. We need it in the next lessons, when customers write to their rider.
4. **Ping**: A tiny message that says nothing except "I'm still here".
5. **Virtual thread**: A very light thread. Java can have many thousands of them. While one waits, it needs no real thread of the computer.

## Step 1: choose
<!-- bite: 5efdbad8-fa10-46c8-87e9-6ee1303362b7 -->

| | Who can speak | When the connection drops | Good for |
|---|---|---|---|
| Polling | only the screen asks | it just asks again | things that change slowly |
| **SSE** | only the server | the browser comes back by itself | news, "your order is ready" |
| WebSocket | both | you have to build that | chat, games |

The kitchen screen only has to listen. When the cook presses "ready", that's the normal `PATCH` request that we've had for a long time. So SSE is enough. And it's normal HTTP, so our login, our permissions and our limits all work as before.

## Worked example 1: what asking costs
<!-- bite: 287b7d0c-8c89-4dde-bdfa-d472d767a3fe -->

Mama has 5 kitchens with one screen each, and 240 paid orders a day. What if each screen asks every 2 seconds?

| Question | Working | Answer |
|---|---|---|
| Requests of one screen in a minute | 60 ÷ 2 | 30 |
| Requests of one screen in a day | 30 × 60 × 24 | 43,200 |
| Requests of all five | 43,200 × 5 | **216,000** |

216,000 requests for 240 orders. Out of every 900, one brings something new. And the news is still up to 2 seconds late.

![Five kitchen screens on one day with 240 paid orders. If they ask every 2 seconds, that's 216,000 requests, and nearly all are answered with "nothing new". With a stream, they ask 5 times in the morning, and each order is told to all five as it comes.](../../../images/sb9-polling.svg)

## Step 2: what a stream looks like
<!-- bite: 0f93580a-bac0-463a-8474-f41f15a7828f -->

It's plain text. This is what our finished route sends:

```text
HTTP/1.1 200
Content-Type: text/event-stream

event:all-orders
retry:3000
data: [{"id":41,"dish":"Egusi","quantity":1,"status":"pending","paidAt":"…"}]

event:order
data: {"id":42,"dish":"Jollof rice","quantity":2,"status":"pending","paidAt":"…"}

event:ping
data: still here

```

1. **An empty line** ends each message.
2. **`event`** is its name, and **`data`** is what it says.
3. **`retry`** tells the browser how long to wait before it comes back: 3,000 milliseconds.
**Why do we need pings?** Between our app and the kitchen there are other computers. Many of them cut a connection when nothing has moved on it for about a minute. On a quiet afternoon, that would happen all the time. So we say something every 25 seconds.

There's a second reason. If a screen loses its power, nobody tells us. We only notice when we try to write to it. And the screen notices that *we* are gone when the pings stop.

## Step 3: say that something changed
<!-- bite: fda70ad3-4443-4de8-91cf-4e8099aae064 -->

Orders and the kitchen screen shouldn't know much about each other. So `OrdersService` only says: "Order 42 is different now." Whoever wants to know more can ask. `orders/OrderChanged.java`:

```java
package com.mamaput.mamaput.orders;

/** "Something is different about this order." Whoever wants to know more asks for the order. */
public record OrderChanged(long orderId) {
}
```

Spring brings such a message to everybody who wants to hear it. `OrdersService` gets one more constructor parameter, an `ApplicationEventPublisher` called `news`, and uses it in two places:

```java
    /** Not for a route: only a payment that we checked may call this. */
    public boolean markPaid(long orderId, int paidNaira) {
        boolean paid = ordersRepository.markPaid(orderId, paidNaira);
        if (paid) {
            news.publishEvent(new OrderChanged(orderId));
        }
        return paid;
    }
```

```java
            Order changed = ordersRepository.updateStatus(orderId, status).orElseThrow();
            news.publishEvent(new OrderChanged(orderId));   // it's told after the commit
            return changed;
```

**Be careful: both run inside a transaction.** What if we tell the cook at once, and then the transaction is rolled back? The cook prepares food that nobody has paid for. You'll see in Step 5 how Spring waits for the commit.

## Step 4: one screen
<!-- bite: 366119f6-120f-4dd4-865e-0d6d4a4dab5f -->

Each open screen gets three things: a queue for its news, a thread that writes, and a way to end. `kitchen/Screen.java`:

```java
package com.mamaput.mamaput.kitchen;

import java.io.IOException;
import java.time.Duration;
import java.util.concurrent.ArrayBlockingQueue;
import java.util.concurrent.BlockingQueue;
import java.util.concurrent.TimeUnit;
import java.util.function.LongFunction;
import java.util.function.Supplier;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.MediaType;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;

/** One open screen. It has its own thread, so a slow screen makes nobody else wait. */
class Screen {

    private static final Logger LOG = LoggerFactory.getLogger(Screen.class);
    private static final long EVERYTHING = 0;   // no order has this number

    private final BlockingQueue<Long> news = new ArrayBlockingQueue<>(100);
    private final SseEmitter emitter;
    private final Duration ping;
    private final Supplier<Object> allOrders;
    private final LongFunction<Object> oneOrder;
    private volatile boolean open = true;

    Screen(SseEmitter emitter, Duration ping, Supplier<Object> allOrders, LongFunction<Object> oneOrder) {
        this.emitter = emitter;
        this.ping = ping;
        this.allOrders = allOrders;
        this.oneOrder = oneOrder;
        startOver();
    }

    /** Never waits. If this screen is far behind, it gets the whole list again instead. */
    synchronized void tell(long orderId) {
        if (!news.offer(orderId)) {
            startOver();
        }
    }

    synchronized void startOver() {
        news.clear();
        news.add(EVERYTHING);
    }

    void close() {
        open = false;
        startOver();   // wakes the thread up, so that it can stop
    }

    /** Runs as long as the screen is there. */
    void run() {
        try {
            while (true) {
                Long orderId = news.poll(ping.toMillis(), TimeUnit.MILLISECONDS);
                if (!open) {
                    emitter.complete();
                    return;
                }
                emitter.send(messageAbout(orderId));
            }
        } catch (IOException ex) {
            LOG.debug("a screen is gone: {}", ex.getMessage());   // Tomcat cleans up the connection
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
        } catch (RuntimeException ex) {
            LOG.warn("this screen has to come back", ex);
            emitter.complete();
        }
    }

    private SseEmitter.SseEventBuilder messageAbout(Long orderId) {
        if (orderId == null) {
            return SseEmitter.event().name("ping").data("still here");   // nothing new
        }
        if (orderId == EVERYTHING) {
            return SseEmitter.event().name("all-orders").reconnectTime(3000)
                    .data(allOrders.get(), MediaType.APPLICATION_JSON);
        }
        return SseEmitter.event().name("order").data(oneOrder.apply(orderId), MediaType.APPLICATION_JSON);
    }
}
```

1. **Why a queue?** Paystack tells us about Ada's payment, and that request changes the order. Should it also wait until five screens have got the news? One of them may have terrible Wi-Fi. No: it puts a number into five queues and goes on.
2. **The queue only holds order numbers.** The thread looks the order up when it's that order's turn, so the screen always gets the newest truth. It doesn't matter if it gets the same order twice.
3. **What if the queue is full?** Then this screen is 100 messages behind. We throw them all away and send the whole list once. Nothing is lost.
4. **`poll` waits for 25 seconds.** If nothing came, it's time for a ping. We don't need a timer.

## Step 5: all screens
<!-- bite: e5d5b42a-ed2e-45b6-b672-f00ef99aed8a -->

`kitchen/Screens.java`:

```java
package com.mamaput.mamaput.kitchen;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.menu.MenuService;
import com.mamaput.mamaput.orders.Order;
import com.mamaput.mamaput.orders.OrderChanged;
import com.mamaput.mamaput.orders.OrdersService;
import java.time.Duration;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.event.ContextClosedEvent;
import org.springframework.context.event.EventListener;
import org.springframework.stereotype.Component;
import org.springframework.transaction.event.TransactionalEventListener;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;

/** All screens that are connected to this copy of the app. */
@Component
public class Screens {

    private final Set<Screen> screens = ConcurrentHashMap.newKeySet();
    private final OrdersService orders;
    private final MenuService menu;
    private final Duration ping;
    private final Duration life;
    private final int most;

    public Screens(OrdersService orders, MenuService menu,
                          @Value("${mama.put.screen-ping}") Duration ping,
                          @Value("${mama.put.screen-life}") Duration life,
                          @Value("${mama.put.most-screens}") int most) {
        this.orders = orders;
        this.menu = menu;
        this.ping = ping;
        this.life = life;
        this.most = most;
    }

    public SseEmitter open(AuthUser actor) {
        if (screens.size() >= most) {
            throw new TooManyScreensException();   // each one costs memory, and that's not endless
        }
        SseEmitter emitter = new SseEmitter(life.toMillis());
        Screen screen = new Screen(emitter, ping,
                () -> orders.toCook(actor).stream().map(this::view).toList(),
                orderId -> view(orders.get(actor, orderId)));
        emitter.onTimeout(emitter::complete);
        emitter.onCompletion(screen::close);
        screens.add(screen);   // first we listen, and only then the thread looks into the database
        Thread.startVirtualThread(() -> {
            try {
                screen.run();
            } finally {
                screens.remove(screen);
            }
        });
        return emitter;
    }

    /** Runs after the commit. If the transaction is rolled back, it doesn't run at all. */
    @TransactionalEventListener(fallbackExecution = true)
    public void orderChanged(OrderChanged change) {
        screens.forEach(screen -> screen.tell(change.orderId()));
    }

    /** The app wants to stop, and Tomcat waits for open requests. These would never end. */
    @EventListener(ContextClosedEvent.class)
    public void closeAll() {
        screens.forEach(Screen::close);
    }

    public int count() {
        return screens.size();
    }

    private KitchenOrder view(Order order) {
        return new KitchenOrder(order.id(), menu.show(order.dishId()).name(), order.quantity(),
                order.status(), order.paidAt());
    }
}
```

Four things here are easy to get wrong:

1. **First listen, then look.** The screen is in the set before its thread reads the list. The other way round, an order that's paid between the two would be in neither, and nobody would cook it.
2. **`@TransactionalEventListener`** runs after the commit. After a rollback it doesn't run at all. (`fallbackExecution = true` means: if there's no transaction, run at once.)
3. **An hour is enough.** We checked the login when the connection was opened. If somebody stops working for Mama, their screen mustn't go on for days. After an hour we end the stream. The browser comes back by itself, and the login is checked again.
4. **`closeAll`.** When you stop the app, Tomcat waits until all requests are finished, for 30 seconds at most. A stream never finishes. So we end them ourselves.

## Step 5: the small files
<!-- bite: 805bd174-4b15-43d0-9125-b1104b4f47a3 -->

`kitchen/KitchenOrder.java`:

```java
package com.mamaput.mamaput.kitchen;

import java.time.OffsetDateTime;

/** What the screen on the wall shows. Everybody in the shop can read it, so there's no name and no price. */
public record KitchenOrder(long id, String dish, int quantity, String status, OffsetDateTime paidAt) {
}
```

`kitchen/TooManyScreensException.java`:

```java
package com.mamaput.mamaput.kitchen;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class TooManyScreensException extends ApiException {

    public TooManyScreensException() {
        super(ErrorKind.BUSY, "too-many-screens", "Too many screens are connected right now. Try again in a minute.");
    }
}
```

The list for the screen, in `orders/OrdersService.java`:

```java
    public List<Order> toCook(AuthUser actor) {
        if (!policy.can(actor, Action.ORDER_LIST_ALL)) {
            throw new NotAllowedException();
        }
        return ordersRepository.toCook();
    }
```

In `orders/OrdersRepository.java`:

```java
    /** Paid and not ready yet. Who paid first comes first. */
    List<Order> toCook();
```

In `orders/PgOrdersRepository.java`:

```java
    @Override
    public List<Order> toCook() {
        return jdbc.query(
                "SELECT " + COLUMNS + " FROM orders WHERE status = 'pending' AND paid_at IS NOT NULL "
                        + "ORDER BY paid_at, id",
                Map.of(),
                (rs, rowNum) -> toOrder(rs));
    }
```

And in `orders/InMemoryOrdersRepository.java`:

```java
    @Override
    public synchronized List<Order> toCook() {
        return orders.stream()
                .filter(order -> order.status().equals("pending") && order.paidAt() != null)
                .sorted(Comparator.comparing(Order::paidAt).thenComparing(Order::id))
                .toList();
    }
```

![Ada pays while the screen is just being opened. The screen is added to the set first, so her order number waits in its queue. Then the list is read and sent, and after it the order from the queue. If the Wi-Fi drops, the screen comes back and starts with the full list again.](../../../images/sb9-snapshot.svg)

## Step 6: the route
<!-- bite: b7567ee2-1c7a-4dd2-b3dc-0e4df49f9c66 -->

`kitchen/KitchenController.java`:

```java
package com.mamaput.mamaput.kitchen;

import com.mamaput.mamaput.auth.Action;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.RequiresPermission;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;

@Tag(name = "Kitchen")
@RestController
@RequestMapping("/kitchen")
public class KitchenController {

    private final Screens screens;

    public KitchenController(Screens screens) {
        this.screens = screens;
    }

    @Operation(summary = "The orders to cook, and then every change, for as long as you stay connected")
    @GetMapping(path = "/orders/stream", produces = MediaType.TEXT_EVENT_STREAM_VALUE)
    @RequiresPermission(Action.ORDER_LIST_ALL)
    public ResponseEntity<SseEmitter> stream(AuthUser currentUser) {
        return ResponseEntity.ok()
                .header("X-Accel-Buffering", "no")   // tells nginx to pass each line on at once
                .body(screens.open(currentUser));
    }
}
```

The gate checks the permission before the stream begins. So a customer gets a normal `403`.

At the end of `application.properties`:

```properties
mama.put.screen-ping=${SCREEN_PING:25s}
mama.put.screen-life=${SCREEN_LIFE:1h}
mama.put.most-screens=${MOST_SCREENS:500}
```

**Why at most 500?** We opened more and more screens on an app with 256 MB of memory. Each one needs about 120 KB. With 1,000 all was well. With 2,000 the memory was full, and then nobody could order any more. A clear "no" for one screen is much better than that.

## Step 7: the tests
<!-- bite: 09b7b4e9-6d9b-4a82-a2fa-94c561eb1318 -->

First we need a screen for tests. `kitchen/Listener.java`, next to the tests:

```java
package com.mamaput.mamaput.kitchen;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.util.concurrent.BlockingQueue;
import java.util.concurrent.LinkedBlockingQueue;
import java.util.concurrent.TimeUnit;
import java.util.stream.Stream;

/** A screen for tests: it opens a stream and collects the lines that come in. */
class Listener implements AutoCloseable {

    private final BlockingQueue<String> lines = new LinkedBlockingQueue<>();
    private final HttpClient client = HttpClient.newHttpClient();
    final HttpResponse<Stream<String>> response;

    Listener(int port, String path, String authorization) throws Exception {
        HttpRequest.Builder request = HttpRequest.newBuilder(URI.create("http://localhost:" + port + path))
                .header("Accept", "text/event-stream");
        if (authorization != null) {
            request.header("Authorization", authorization);
        }
        response = client.send(request.build(), HttpResponse.BodyHandlers.ofLines());
        Thread.startVirtualThread(() -> {
            try {
                response.body().forEach(lines::add);
            } catch (RuntimeException ex) {
                // the connection was cut
            }
            lines.add("(the end)");
        });
    }

    /** The next line that says something. "nothing" if none comes within a second. */
    String next() throws InterruptedException {
        long end = System.nanoTime() + TimeUnit.SECONDS.toNanos(1);
        while (true) {
            String line = lines.poll(end - System.nanoTime(), TimeUnit.NANOSECONDS);
            if (line == null) {
                return "nothing";
            }
            if (line.equals("event:ping")) {
                lines.take();   // and what it says
            } else if (!line.isEmpty() && !line.startsWith("retry:")) {
                return line;
            }
        }
    }

    /** The next message: its name and its data. */
    String message() throws InterruptedException {
        String first = next();
        return first.startsWith("event:") ? first.substring(6) + " " + next().substring(5).trim() : first;
    }

    @Override
    public void close() {
        client.shutdownNow();
    }
}
```

## Step 7: the tests with real connections
<!-- bite: 25fbd1eb-d02b-406c-b5a7-4627e4d91958 -->

`kitchen/KitchenStreamTest.java`:

```java
package com.mamaput.mamaput.kitchen;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.doAnswer;

import com.mamaput.mamaput.TestUsers;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.Role;
import com.mamaput.mamaput.orders.Order;
import com.mamaput.mamaput.orders.OrdersService;
import com.mamaput.mamaput.orders.PlaceOrder;
import com.mamaput.mamaput.shared.Transactions;
import java.util.UUID;
import org.junit.jupiter.api.AfterEach;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.server.LocalServerPort;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.ActiveProfiles;
import org.springframework.test.context.bean.override.mockito.MockitoSpyBean;

/** Real connections, because that's where streams go wrong. */
@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT,
        properties = {"mama.put.screen-ping=100ms",
                "mama.put.screen-life=1h", "mama.put.most-screens=3"})
@ActiveProfiles("postgres")
class KitchenStreamTest {

    @LocalServerPort
    int port;

    @MockitoSpyBean   // the real one, but we can step in
    OrdersService orders;

    @Autowired
    Screens screens;

    @Autowired
    Transactions transactions;

    @Autowired
    TestUsers testUsers;

    @Autowired
    JdbcTemplate jdbc;

    AuthUser ada;
    AuthUser cook;
    long dishId;
    Order order;

    @BeforeEach
    void adaOrders() {
        ada = testUsers.add(Role.CUSTOMER);
        cook = testUsers.add(Role.STAFF);
        dishId = jdbc.queryForObject("INSERT INTO dishes (name, price_naira, portions_left) "
                + "VALUES ('Stream test rice', 1000, 10) RETURNING id", Long.class);
        order = orders.place(ada, new PlaceOrder(dishId, 2), UUID.randomUUID().toString());
    }

    @AfterEach
    void cleanUp() {
        jdbc.update("DELETE FROM orders WHERE dish_id = ?", dishId);
        jdbc.update("DELETE FROM dishes WHERE id = ?", dishId);
        jdbc.update("DELETE FROM users WHERE email LIKE '%@test.example'");
    }

    private Listener kitchen() throws Exception {
        return new Listener(port, "/kitchen/orders/stream", testUsers.bearer(cook));
    }

    private void pay() {
        transactions.inTransaction(() -> orders.markPaid(order.id(), 2000));
    }

    private String rice(String status) {
        return "\"dish\":\"Stream test rice\",\"quantity\":2,\"status\":\"" + status + "\"";
    }

    @Test
    void aPaidOrderShowsUpByItself() throws Exception {
        try (Listener screen = kitchen()) {
            assertEquals("text/event-stream", screen.response.headers().firstValue("Content-Type").orElseThrow());
            String all = screen.message();
            assertTrue(all.startsWith("all-orders [") && !all.contains("Stream test rice"), all);
            assertEquals("nothing", screen.message());   // she hasn't paid yet

            pay();
            String paid = screen.message();
            assertTrue(paid.startsWith("order {\"id\":" + order.id()) && paid.contains(rice("pending")), paid);

            orders.changeStatus(cook, order.id(), "ready");
            assertTrue(screen.message().contains(rice("ready")));
        }
    }

    @Test
    void aPaymentThatIsRolledBackIsNeverTold() throws Exception {
        try (Listener screen = kitchen()) {
            screen.message();
            try {
                transactions.inTransaction(() -> {
                    orders.markPaid(order.id(), 2000);
                    throw new IllegalStateException("the rest went wrong");
                });
            } catch (IllegalStateException expected) {
                // that's what this test is about
            }
            assertEquals("nothing", screen.message());
        }
    }

    @Test
    void anOrderThatIsPaidWhileWeLookIsNotLost() throws Exception {
        doAnswer(call -> {
            Object list = call.callRealMethod();   // we have the list, and Ada isn't in it
            pay();                                 // and right now she pays
            return list;
        }).when(orders).toCook(any());
        try (Listener screen = kitchen()) {
            assertFalse(screen.message().contains("Stream test rice"));
            assertTrue(screen.message().contains(rice("pending")));
        }
    }

    @Test
    void whoComesBackGetsEverythingThatHappened() throws Exception {
        try (Listener screen = kitchen()) {
            screen.message();
        }
        pay();   // the Wi-Fi was gone
        try (Listener screen = kitchen()) {
            assertTrue(screen.message().contains(rice("pending")));
        }
    }

    @Test
    void thereIsRoomForThreeAndWhoLeavesMakesRoom() throws Exception {
        waitFor(0);
        try (Listener one = kitchen(); Listener two = kitchen(); Listener three = kitchen()) {
            waitFor(3);
            try (Listener oneTooMany = kitchen()) {
                assertEquals(503, oneTooMany.response.statusCode());
                assertTrue(oneTooMany.next().contains("too-many-screens"));
            }
        }
        waitFor(0);
    }

    private void waitFor(int count) throws InterruptedException {
        for (int i = 0; i < 100 && screens.count() != count; i++) {
            Thread.sleep(50);
        }
        assertEquals(count, screens.count());
    }
}
```

Look at `anOrderThatIsPaidWhileWeLookIsNotLost`. The test lets Ada pay at the worst moment: we have the list already, but we haven't sent it yet. You'd never hit that moment by clicking around.

## Step 7: the tests for one screen
<!-- bite: 03db38ec-0b7e-4dd5-bd3b-9fa632ac24f7 -->

`kitchen/ScreenTest.java` needs no server. It writes down what would be sent:

```java
package com.mamaput.mamaput.kitchen;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTimeoutPreemptively;

import java.io.IOException;
import java.time.Duration;
import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.stream.Collectors;
import org.junit.jupiter.api.Test;
import org.springframework.web.servlet.mvc.method.annotation.ResponseBodyEmitter.DataWithMediaType;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;

class ScreenTest {

    private final List<String> sent = new CopyOnWriteArrayList<>();
    private Screen screen;

    /** Writes down what would go to the screen, and closes it after so many messages. */
    private Screen screenThatStopsAfter(int messages, Duration ping) {
        SseEmitter emitter = new SseEmitter() {
            @Override
            public void send(SseEventBuilder event) throws IOException {
                sent.add(event.build().stream().map(DataWithMediaType::getData).map(String::valueOf)
                        .collect(Collectors.joining()).replace("\n", " ").trim());
                if (sent.size() == messages) {
                    screen.close();
                }
            }

            @Override
            public void complete() {
                sent.add("the end");
            }
        };
        screen = new Screen(emitter, ping, () -> "[all]", orderId -> "order " + orderId);
        return screen;
    }

    @Test
    void firstEverythingAndThenTheNews() {
        screenThatStopsAfter(3, Duration.ofSeconds(9));
        screen.tell(41);
        screen.tell(42);
        screen.run();
        assertEquals(List.of("event:all-orders retry:3000 data: [all]", "event:order data: order 41",
                "event:order data: order 42", "the end"), sent);
    }

    @Test
    void aScreenThatIsFarBehindGetsTheWholeListAgain() {
        screenThatStopsAfter(2, Duration.ofSeconds(9));
        for (int orderId = 1; orderId <= 100; orderId++) {   // one more than there's room for
            screen.tell(orderId);
        }
        screen.tell(101);
        screen.run();
        assertEquals(List.of("event:all-orders retry:3000 data: [all]", "event:order data: order 101", "the end"), sent);
    }

    @Test
    void aQuietScreenGetsPings() {
        screenThatStopsAfter(3, Duration.ofMillis(10));
        screen.run();
        assertEquals(List.of("event:ping data: still here", "event:ping data: still here", "the end"), sent.subList(1, 4));
    }

    @Test
    void closingDoesNotWaitForTheNextPing() {
        screenThatStopsAfter(1, Duration.ofMinutes(5));
        assertTimeoutPreemptively(Duration.ofSeconds(5), () -> screen.run());
        assertEquals("the end", sent.getLast());
    }
}
```

Some old tests change a little:

1. `OrdersServiceTest` and `OrderOwnershipTest`: one more `null` at the end of `new OrdersService(…)`.
2. `RouteAuditTest`: `Action.ORDER_LIST_ALL` now has two routes, `Set.of("GET /orders/summary", "GET /kitchen/orders/stream")`, and there are 53 in all.
3. `OpenApiContractTest`: 53, too.
4. `PermissionsTableTest`: one more row.

```java
            GET    /kitchen/orders/stream      | 401    | 403      | in    | in
```

## Trying it
<!-- bite: fb53b6c7-f47f-47c6-8d50-16a663dfa3da -->

Start the app and `FakePaystack`. Take the token of somebody from the staff, and leave this running in one terminal (`-N` tells curl to show each line at once):

```bash
curl -N http://localhost:8080/kitchen/orders/stream -H "Authorization: Bearer $STAFF"
```

In another terminal, place an order and pay it, as in Payments and Webhooks 2. It shows up in the first one, and you didn't press anything.

Then we opened 1,000 screens at once, on one laptop:

| | With 1,000 open screens |
|---|---|
| Threads of the computer | 41 (38 before) |
| All 1,000 heard about a change after | less than a second |
| `GET /menu` for everybody else | 10 to 16 ms |
| Stopping the app with one screen open | 1 second |
| The same without `closeAll` | 33 seconds |

Look at the first row. In older Spring apps, each open request held a real thread. Here a waiting screen holds none.

## Your project so far
<!-- bite: 9e40db3a-1080-4c8c-bad2-7dd0a2cc44d1 -->

```text
mama-put/src/
├── main/java/com/mamaput/mamaput/
│   ├── kitchen/
│   │   ├── Screen.java                    ← NEW: one screen, its queue and its thread
│   │   ├── Screens.java            ← NEW: all of them
│   │   ├── KitchenController.java         ← NEW
│   │   └── KitchenOrder · TooManyScreensException      ← NEW
│   └── orders/
│       ├── OrderChanged.java              ← NEW
│       ├── OrdersService.java             ← says when something changed, toCook
│       └── OrdersRepository · PgOrdersRepository · InMemoryOrdersRepository   ← toCook
├── main/resources/application.properties  ← three settings
└── test/java/com/mamaput/mamaput/kitchen/
    └── Listener · KitchenStreamTest · ScreenTest       ← NEW
```

## Common pitfalls
<!-- bite: 1eb6ab26-5730-4297-997a-50a12e9c2205 -->

1. **Telling before the commit.** After a rollback, the cook has heard about something that never happened.
2. **Looking first and listening afterwards.** What happens in between is lost.
3. **No pings.** On a quiet afternoon the connection is cut, and dead screens are never noticed.
4. **Writing to the screens in the request that changed something.** Then one screen with bad Wi-Fi makes Paystack wait.
5. **No limit.** Every open screen costs memory.
6. **Forgetting them when the app stops.** Each new version takes half a minute longer to start.
7. **Sending a stream through a filter that keeps the whole answer in memory**, like our ETag filter for the menu. The answer never ends, so nothing would come out.

## Check your understanding
<!-- bite: a324233c-4331-45a5-8915-ffcfa032c424 -->

Try each one before you open the answer.

1. <!-- q: open id="c2ced689" -->
   Why is SSE enough for the kitchen screen? Why don't we take a WebSocket?

   <details><summary>Answer</summary>

   The screen only listens. "Ready" is a normal `PATCH` request. SSE is normal HTTP, so the login, the permissions and the limits work as before, and the browser comes back by itself.

   </details>

2. <!-- q: exact id="49d60720" answer="86400" -->
   Mama has 3 kitchens with one screen each. Each screen asks every 3 seconds, day and night. How many requests is that in a day?

   <details><summary>Answer</summary>

   A day has 86,400 seconds. One screen asks 86,400 ÷ 3 = 28,800 times, and three of them 28,800 × 3 = **86,400** times.

   </details>

3. <!-- q: open id="e5519be2" -->
   The Wi-Fi is gone for a minute, and three orders are paid. How does the kitchen find out?

   <details><summary>Answer</summary>

   The screen comes back, and the first message is the full list of paid orders. The three are in it. We don't have to remember who missed what.

   </details>

4. <!-- q: mcq id="6be557d8" -->
   Ada pays while a new screen is reading the list from the database. Her order isn't in the list. What does the screen get?

   - [x] The list, and then her order, because its number was waiting in the queue
   - [ ] Only the list, until somebody opens the screen again
   - [ ] Her order first, and then a list without it
   - [ ] An error

   <details><summary>Answer</summary>

   The screen was listening before it looked, so the number of her order was in its queue already.

   </details>

5. <!-- q: mcq id="a6589077" -->
   Which two jobs does the ping do?

   - [x] It keeps the connection open, and it shows us which screens are gone
   - [ ] It checks the login, and it sends the list again
   - [ ] It tells the time, and it wakes up the database
   - [ ] It makes the stream faster, and it empties the queue

   <details><summary>Answer</summary>

   Computers in between cut quiet connections. And we only notice that a screen is dead when we write to it.

   </details>

6. <!-- q: exact id="29a3785e" answer="2" -->
   A screen is so slow that its queue is full. Then order 7 changes, and a moment later order 8. How many messages will this screen get now?

   <details><summary>Answer</summary>

   **2**. For order 7 there's no room, so the queue is emptied, and the screen gets the whole list once. Order 8 comes after it.

   </details>

7. <!-- q: open id="b35dc131" -->
   What would happen over a week if we forgot `screens.remove(screen)`?

   <details><summary>Answer</summary>

   Every screen that ever connected would stay in the set. The memory would get fuller and fuller, and after 500 of them nobody could connect any more.

   </details>

## Practice
<!-- bite: d2d83763-7d79-4a99-b36e-415c5c9bf6b4 -->

1. Change `@TransactionalEventListener(fallbackExecution = true)` to `@EventListener`. Which test fails, and what would the cook have seen? Put it back.
2. Open three streams with `curl` and stop them one after the other. Print `screens.count()` in `orderChanged`. How long does it take until each one is gone, and why?
3. Set `SCREEN_LIFE=20s`. What does `curl` do after 20 seconds? What would a browser do?

**Done when** a paid order shows up by itself, a stream you cut starts with the full list again, and stopping the app takes about a second.

## Before moving on
<!-- bite: 1bf84ca5-9378-442c-874f-b85d1b450a61 -->

The kitchen hears about each paid order at once. But only `curl` can listen so far:

1. The browser's stream can't send our `Authorization` header.
2. If the app runs twice, the payment may reach one copy while the screen is connected to the other.
3. Ada would like to know when her food is ready, too.

**Next:** [[backend/frameworks/spring-boot/05-what-real-products-need/051-real-time-2|Real-time Updates 2]]. A real page in a real browser, and news that reaches every copy of the app.

## Related
<!-- bite: 4a18ad23-3fea-4b84-92bb-f39ccff475b4 -->

- [[backend/02-networking-and-protocols/index|Networking and Protocols]]: long connections, SSE and WebSockets in any framework
- [[backend/frameworks/spring-boot/05-what-real-products-need/049-short-links-2|Previous: Short Links 2]]

## About this lesson
<!-- bite: 3cac60da-d4c6-47e4-8564-57f80170a151 -->

- **Run:** 2026-12-25, on Spring Boot 4.2.1, Java 21.0.13 and PostgreSQL 18.6. All tests pass. The numbers in "Trying it" and the 120 KB for each screen are from one run on one laptop, with 256 MB for the app and without Redis. We broke it on purpose nine times (told before the commit, looked before it listened, never forgot a screen, a full queue drops news, closing waits for the next ping, a payment isn't told, a new status isn't told, unpaid orders are shown, no limit), and the tests noticed each one. That the app stops quickly and ends each stream after its time is checked with a running app. Not tried: nginx and other computers in between, a browser (that comes in part 2), a stream that runs for a whole day.
- **Level:** Advanced. Lesson 50, part 1 of 2 on real-time updates, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers polling and server-sent events, `SseEmitter`, a queue and a virtual thread for each screen, telling after the commit, pings, and ending streams.
