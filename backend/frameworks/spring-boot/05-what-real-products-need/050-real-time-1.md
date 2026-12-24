---
id: 48ee05e0-576d-4cf4-86ed-94203b715927
---

# Real-time Updates 1: A Stream for the Kitchen

**Real-time updates mean the server tells the client the moment something changes, instead of the client asking again and again.**

## Before you start
<!-- bite: ecf31095-3dae-416e-ae9f-f778d5392a53 -->

You should have the short links and their many-servers story from [[backend/frameworks/spring-boot/05-what-real-products-need/049-short-links-2|Short Links 2]], the two Redis servers from [[backend/frameworks/spring-boot/05-what-real-products-need/046-caching-1|Caching with Redis 1]] and [[backend/frameworks/spring-boot/05-what-real-products-need/047-caching-2|Caching with Redis 2]], and the "only paid orders get cooked" rule from [[backend/frameworks/spring-boot/05-what-real-products-need/039-payments-and-webhooks-2|Payments and Webhooks 2]].

After this lesson you will be able to:

1. Compare polling, long polling, server-sent events and WebSockets, and pick one for a screen that only listens.
2. Stream kitchen events with Spring MVC's `SseEmitter`, with heartbeats and clean-up on every close.
3. Never lose an order when a connection drops, with "snapshot, then changes" — subscribe first, buffer, then flush.

## What real-time updates are
<!-- bite: 4970acc9-70b3-4f46-a372-d639c64d4b7a -->

The kitchen tablet shows new orders only when a cook taps refresh, so a paid order can sit unseen for minutes. So how does a server *tell* a screen the moment something changes, instead of waiting to be asked? The connection stays open, and the server writes to it whenever there's news. Every response so far ended when it was sent. This lesson's response doesn't end: the kitchen screen opens one connection in the morning, and new orders arrive on it all day.

This is part 1 of 2. Here we choose server-sent events and build the kitchen stream on one server, tested with a token-carrying `curl`. Part 2 logs a browser in to the stream with one-use tickets, makes it work across many servers over Redis pub/sub, and adds a stream for customers.

## Where we stopped
<!-- bite: e8162f5b-9910-4a2d-ba2e-b9c194fcca47 -->

The kitchen has a tablet on the wall showing open orders. Yesterday's lesson ended by naming the itch: the cooks still have to *refresh*. At 12:40 Ada pays. Her order is in the database, paid, ready to cook — and it sits there until someone wipes their hands and taps refresh. Maybe 30 seconds, maybe 3 minutes. Ada watches the clock.

The obvious fix, "refresh every 2 seconds by itself", is called polling. It works, but count it in Worked example 1: five branches polling all day make more requests saying "nothing new" than Mama Put makes orders in weeks.

## Think of it like this
<!-- bite: d5330872-9b5d-4228-ab32-165ee9744ff6 -->

Bayo is waiting for his food. He can walk up to the counter every minute and ask "is it ready?". Mama says "no" fifty times and gets annoyed.

Or Mama can say "sit down, I'll shout your number". Bayo sits. The moment it's ready, Mama shouts "Number 42!".

Asking every minute is polling. "I'll shout your number" is a server-sent event: Bayo keeps listening, and Mama speaks only when there's something to say.

**Where the picture stops working.** If Bayo steps outside to take a call, he misses the shout, and Mama doesn't shout twice. Our screens will step outside too (Wi-Fi drops), so when they come back they must be able to ask "what did I miss?" — that is the snapshot in Step 4.

## Terms used in real-time updates
<!-- bite: c11ec5ac-e176-4edc-bb05-9989c74f7367 -->

1. **Polling**: This is the client asking again on a timer, "anything new?". Simple, wasteful.
2. **Long polling**: This is the client asking, and the server *holding* the request open until there's news (or a timeout), then the client asks again straight away.
3. **Server-sent events (SSE)**: This is one long HTTP response that the server keeps writing small text events into. One direction: server to client. The browser's built-in reader for it is called `EventSource`.
4. **WebSocket**: This is a two-way connection that starts as HTTP and then switches to its own protocol. Both sides can send at any time. WebSockets get the next two lessons; today the kitchen only listens.
5. **Heartbeat**: This is a tiny message sent every so often just to keep the connection alive, so proxies don't close it for being quiet.
6. **Snapshot**: This is the full truth at connect time — every open, paid order right now — sent before any live change, so a reconnecting screen never depends on having heard what it missed.

## Step 1: choosing, and the Spring spelling
<!-- bite: 5efdbad8-fa10-46c8-87e9-6ee1303362b7 -->

| | Direction | Works through ordinary HTTP | Reconnects by itself | Good for |
|---|---|---|---|---|
| Polling | client asks | yes | too wasteful to matter | rare checks ("every 5 minutes") |
| Long polling | client asks, server waits | yes | you write it | old systems |
| **SSE** | server → client | **yes** | **yes** (`EventSource`) | feeds, dashboards, notifications, "your order is ready" |
| WebSocket | both ways | needs an upgrade | you write it | chat, games, collaborative editing |

The kitchen screen only *listens*. When a cook taps "ready", that's the ordinary `PATCH` status route we already have. So the stream is one-way, and SSE is exactly its shape — with the Spring divergence pinned aloud: **in Spring MVC the SSE answer is an `SseEmitter` returned from a `@RestController` handler**. Three spellings offered themselves:

1. **`SseEmitter`** (this subject's choice). Boot's servlet MVC already ships it in `spring-webmvc` — no new starter, no reactive stack. The handler builds one, returns it, and Tomcat keeps the response open while we `send` events into it. Every existing layer still applies: the authentication filter stashes the user, the gate interceptor reads `@RequiresPermission`, the rate-limit filter counts the opening request, access logging brackets it. That is the whole prize, because it is exactly what polling gives up and what a WebSocket upgrade leaves behind.
2. **WebFlux `Flux<ServerSentEvent<...>>`** — named and rejected. It is also first-class Spring, and it would ask for a reactive Netty server beside our servlet Tomcat, a second programming model (publishers, subscribers, backpressure operators) for a subject that is blocking from the first lesson to this one — the same argument Payments and Webhooks 1 made when it rejected `WebClient` for `RestClient`. Nothing here needs non-blocking composition: the work is "an order changed; write one line to each screen".
3. **Raw `ResponseEntity<StreamingResponseBody>`** with hand-written event text — named and rejected. It works, and it throws away the format: event names, ids and comments would be string formatting we own forever, one unescaped newline away from a corrupt stream. `SseEmitter`'s builder (`SseEmitter.event().id(...).name(...).data(...)`) is that formatting, owned by the framework.

The honest cost of the servlet choice, stated once and carried through both real-time lessons: **one held stream holds one Tomcat thread**. Tomcat's default ceiling is 200 threads, so two hundred held streams on one server would starve ordinary requests. Five kitchen tablets are nothing; a thousand customer phones on one server would not be — Real-time Updates 2 counts that arithmetic, and the tradeoffs section names the revisit trigger.

One route note, pinned: this subject mounts orders unversioned at `/orders` (only the menu ever grew `/v1` and `/v2` mounts), so the stream is `GET /kitchen/orders/stream` under a new `kitchen` package — inventing a `/v2/orders` here would imply a versioned orders API this subject never built.

## Worked example 1: polling, counted
<!-- bite: 287b7d0c-8c89-4dde-bdfa-d472d767a3fe -->

One tablet polling every 2 seconds, all day. Five branches, one tablet each.

| Question | Working | Answer |
|---|---|---|
| Requests per tablet per minute | 60 / 2 | 30 |
| Requests per tablet per day | 30 × 60 × 24 | **43,200** |
| Requests across 5 branches | 43,200 × 5 | **216,000** |
| Paid orders across 5 branches a day | given | 240 |
| Useful share | 240 / 216,000 × 100 | **about 0.11%** |
| Heartbeats on one held stream a day | 86,400 / 25 | 3,456 |

216,000 requests to learn what 240 events would have said. Polling every 2 seconds also caps freshness at 2 seconds *plus* the request — the kitchen is always looking at the past. The stream inverts both numbers: 240 event writes, plus 3,456 one-line heartbeats per screen per day just to stay awake, and news arrives when it happens.

## Seeing polling counted
<!-- bite: 03db38ec-0b7e-4dd5-bd3b-9fa632ac24f7 -->

The same minute, counted both ways.

![Polling counted: five kitchen tablets polling every 2 seconds make 216000 requests a day and useful answers are about 0.11 percent of them, while one stream per screen sends the 240 events themselves plus 3456 heartbeats a day.](../../../images/sb9-polling.svg)

## Step 2: what an SSE response looks like
<!-- bite: 0f93580a-bac0-463a-8474-f41f15a7828f -->

An SSE response is plain text with a special content type, and it doesn't end:

```text
HTTP/1.1 200 OK
Content-Type: text/event-stream
Cache-Control: no-cache
Connection: keep-alive

retry: 3000

id: 1733400000000-9f2c41ab
event: order.paid
data: {"id":42,"dishId":1,"quantity":2,"status":"pending","paidAt":"2026-12-08T11:40:03Z"}

: ping

id: 1733400004311-71bd90e0
event: order.status
data: {"id":42,"status":"ready"}

```

Each event is a few lines ended by a **blank line**:

1. **`event:`** names the kind. The browser can listen for each name separately.
2. **`data:`** is the content, JSON on one line. Jackson's conversion inside `SseEmitter.send(...)` writes one line for records and maps, so the format stays safe without us touching it.
3. **`id:`** is the event's id. If the connection drops, `EventSource` reconnects and presents the last id it saw in a `Last-Event-ID` header. Today's design answers a reconnect with a fresh snapshot instead of replaying by id — Step 4 argues why, and Worked example 2 shows the gap it closes.
4. A line starting with **`:`** is a comment the browser ignores, which makes it the perfect heartbeat. In the builder spelling, `.comment("ping")` writes exactly that.
5. **`retry: 3000`** tells `EventSource` to wait 3 seconds before reconnecting. `SseEmitter` writes it from the `reconnectTime` builder call on the first event — printed in Step 3's connection class.

## Step 3: the stream pieces
<!-- bite: e5d5b42a-ed2e-45b6-b672-f00ef99aed8a -->

Four small types in the new `kitchen` package. The event envelope first — `id` rides along because `Last-Event-ID` costs nothing to send today and a replay log may want it tomorrow:

```java
package com.mamaput.mamaput.kitchen;

public record KitchenEvent(String id, String type, Object data) {
}
```

What a wall screen may see. Note what is *not* here, a divergence from the sibling subjects pinned aloud: no customer name. Express's presenter sent the customer's first name so cooks could shout it; a tablet on a wall is readable by anyone in the shop, and Mama Put posts order *numbers*. If a branch ever wants first names, that is one component on this record and one argument in `of` — but the default is the smaller leak:

```java
package com.mamaput.mamaput.kitchen;

import com.mamaput.mamaput.orders.Order;
import java.time.OffsetDateTime;

public record KitchenOrderView(long id, long dishId, int quantity, String status,
                               OffsetDateTime paidAt) {

    public static KitchenOrderView of(Order order) {
        return new KitchenOrderView(order.id(), order.dishId(), order.quantity(),
                order.status(), order.paidAt());
    }
}
```

```java
package com.mamaput.mamaput.orders;

public record OrderStatusView(long id, String status) {
}
```

The door every publisher knocks on, and its one-server twin. In Part 2 this door gains a Redis-backed twin behind the same two methods; nothing that publishes changes a line:

```java
package com.mamaput.mamaput.kitchen;

import java.util.function.Consumer;

public interface KitchenEvents {

    void publish(String type, Object data);

    /** Returns the unsubscribe action the caller must run when its screen goes away. */
    Runnable subscribe(Consumer<KitchenEvent> listener);
}
```

```java
package com.mamaput.mamaput.kitchen;

import java.lang.System.Logger;
import java.lang.System.Logger.Level;
import java.time.Clock;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.Consumer;
import org.springframework.stereotype.Component;

@Component
public class InMemoryKitchenEvents implements KitchenEvents {

    private static final Logger LOGGER = System.getLogger(InMemoryKitchenEvents.class.getName());

    private final Set<Consumer<KitchenEvent>> listeners = ConcurrentHashMap.newKeySet();
    private final Clock clock;

    public InMemoryKitchenEvents(Clock clock) {
        this.clock = clock;
    }

    @Override
    public void publish(String type, Object data) {
        KitchenEvent event = new KitchenEvent(
                clock.millis() + "-" + UUID.randomUUID().toString().substring(0, 8), type, data);
        for (Consumer<KitchenEvent> listener : listeners) {
            try {
                listener.accept(event);
            } catch (RuntimeException ex) {
                LOGGER.log(Level.WARNING, "kitchen listener failed for {0}: {1}",
                        event.type(), ex.getMessage());
            }
        }
    }

    @Override
    public Runnable subscribe(Consumer<KitchenEvent> listener) {
        listeners.add(listener);
        return () -> listeners.remove(listener);
    }
}
```

One listener throwing must not stop the fan-out to the other nine screens — the try/catch per listener is that rule, and it is the same shape the Redis twin keeps in Part 2.

## Step 3: one connection, wrapped
<!-- bite: 366119f6-120f-4dd4-865e-0d6d4a4dab5f -->

`SseEmitter.send` is not safe to call from two servlet threads at once, and a dead socket reports itself only by throwing on the next send. So each screen gets one connection object that serializes its own sends and owns its clean-up:

```java
package com.mamaput.mamaput.kitchen;

import java.io.IOException;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;

public class KitchenStreamConnection {

    private final SseEmitter emitter;
    private final Runnable onDone;
    private boolean closed;

    public KitchenStreamConnection(SseEmitter emitter, Runnable onDone) {
        this.emitter = emitter;
        this.onDone = onDone;
        emitter.onCompletion(this::finishQuietly);
        emitter.onTimeout(this::finishQuietly);
        emitter.onError(ex -> finishQuietly());
    }

    public synchronized boolean sendEvent(KitchenEvent event) {
        if (closed) {
            return false;
        }
        try {
            emitter.send(SseEmitter.event().id(event.id()).name(event.type()).data(event.data()));
            return true;
        } catch (IOException | IllegalStateException ex) {
            finishAfterFailure();
            return false;
        }
    }

    public synchronized boolean sendSnapshot(Object data) {
        if (closed) {
            return false;
        }
        try {
            emitter.send(SseEmitter.event().name("snapshot").reconnectTime(3000).data(data));
            return true;
        } catch (IOException | IllegalStateException ex) {
            finishAfterFailure();
            return false;
        }
    }

    public synchronized boolean ping() {
        if (closed) {
            return false;
        }
        try {
            emitter.send(SseEmitter.event().comment("ping"));
            return true;
        } catch (IOException | IllegalStateException ex) {
            finishAfterFailure();
            return false;
        }
    }

    public synchronized boolean isClosed() {
        return closed;
    }

    /** Ends the stream from our side (shutdown, customer collected): screens reconnect elsewhere. */
    public void complete() {
        synchronized (this) {
            if (closed) {
                return;
            }
            closed = true;
        }
        try {
            emitter.complete();
        } catch (RuntimeException ex) {
            // The client is already gone; completing a dead emitter is allowed to fail quietly.
        }
        onDone.run();
    }

    private void finishAfterFailure() {
        closed = true;                       // caller holds this monitor
        try {
            emitter.complete();
        } catch (RuntimeException ex) {
            // Already gone; nothing to complete.
        }
        onDone.run();
    }

    private void finishQuietly() {
        synchronized (this) {
            if (closed) {
                return;
            }
            closed = true;
        }
        onDone.run();
    }
}
```

Read the three callbacks before the sends: `onCompletion`, `onTimeout` and `onError` are how Spring tells us the client vanished. Each one runs the same `onDone` — remove the listener, drop the connection from the registry. **Every open must have a close**, and in this subject the close is not our code forgetting; it is three framework callbacks plus the failure path in every send. A forgotten one leaks a listener and a heartbeat target per dead screen, and the leak is silent until the server slows.

The heartbeat deserves its sentence: proxies and load balancers close connections quiet for about 60 seconds. A kitchen at 15:00 with no orders would be disconnected again and again. A comment line every 25 seconds keeps the connection breathing — Worked example 1 counted 3,456 of them a day per screen, which is the cheap price of staying connected.

## Step 4: snapshot, then changes — and the gap between them
<!-- bite: 805bd174-4b15-43d0-9125-b1104b4f47a3 -->

The stream service. The order of operations is the whole lesson in miniature: subscribe first (buffering into a list under a lock), read the snapshot, send the snapshot, flush the buffer, then go live. Sent snapshot-then-events in the naive order, an order paid in the instant *between* reading the snapshot and subscribing would be in neither. Subscribe-first closes that gap at the price of a possible duplicate — an order in both the snapshot and one buffered event — and duplicates are handled by the screen *upserting by order id*, never appending blindly. Handling duplicates gracefully is cheaper than preventing them perfectly, and on `EventSource` reconnect the same code path runs again, so a 20-second Wi-Fi drop loses nothing: the fresh snapshot already contains everything paid meanwhile.

The kitchen snapshot itself is a repository read added beside the existing ones — open *and paid*, oldest first, because the kitchen works the queue in order:

```java
    // in orders/OrdersRepository.java
    List<Order> openForKitchen();
```

```java
    @Override
    public List<Order> openForKitchen() {
        return jdbc.query(
                "SELECT " + COLUMNS + " FROM orders "
                        + "WHERE status = 'pending' AND paid_at IS NOT NULL "
                        + "ORDER BY created_at ASC, id ASC",
                Map.of(), ROW_MAPPER);
    }
```

(in `PgOrdersRepository`; the in-memory twin is the same filter and sort over its list. `OrdersService.openForKitchen(actor)` checks `Action.ORDER_LIST_ALL` first and throws `NotAllowedException` otherwise — gate and service agreeing, Authorization 2's defence in depth, and the controller's annotation below is checked before the service ever runs.) No migration: the orders table already carries everything the snapshot reads, and that sentence is this lesson's migration derivation — there is no table to add, so the numbering stays where Short Links 2 left it.

Now the service that ties emitter, buffer and snapshot together:

```java
package com.mamaput.mamaput.kitchen;

import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.orders.OrdersService;
import jakarta.annotation.PreDestroy;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.Consumer;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;

@Component
public class KitchenStreamService {

    private final KitchenEvents events;
    private final OrdersService orders;
    private final Set<KitchenStreamConnection> connections = ConcurrentHashMap.newKeySet();

    public KitchenStreamService(KitchenEvents events, OrdersService orders) {
        this.events = events;
        this.orders = orders;
    }

    public SseEmitter open(AuthUser actor) {
        SseEmitter emitter = new SseEmitter(0L);            // 0: no timeout, held until a side closes it
        Object lock = new Object();
        List<KitchenEvent> buffered = new ArrayList<>();
        boolean[] live = {false};
        Runnable[] unsubscribe = new Runnable[1];
        KitchenStreamConnection[] self = new KitchenStreamConnection[1];

        Consumer<KitchenEvent> listener = event -> {
            synchronized (lock) {
                if (!live[0]) {
                    buffered.add(event);                    // snapshot not sent yet: hold it
                    return;
                }
                self[0].sendEvent(event);
            }
        };

        KitchenStreamConnection connection = new KitchenStreamConnection(emitter, () -> {
            Runnable undo = unsubscribe[0];
            if (undo != null) {
                undo.run();
            }
            connections.remove(self[0]);
        });
        self[0] = connection;
        unsubscribe[0] = events.subscribe(listener);
        connections.add(connection);

        List<KitchenOrderView> snapshot = orders.openForKitchen(actor).stream()
                .map(KitchenOrderView::of).toList();
        synchronized (lock) {
            connection.sendSnapshot(snapshot);
            for (KitchenEvent event : buffered) {
                connection.sendEvent(event);
            }
            buffered.clear();
            live[0] = true;                                 // from here, events go straight out
        }
        return emitter;
    }

    /** How many screens are holding a stream right now: the leak detector's number. */
    public int openStreamCount() {
        return connections.size();
    }

    @Scheduled(fixedDelay = 25_000)
    public void heartbeat() {
        for (KitchenStreamConnection connection : connections) {
            connection.ping();                              // a dead one cleans itself up via onDone
        }
    }

    @PreDestroy
    public void closeAll() {
        for (KitchenStreamConnection connection : List.copyOf(connections)) {
            connection.complete();
        }
    }
}
```

Two details to read slowly. First, `@Scheduled(fixedDelay = 25_000)` rides the scheduler this subject switched on for the payments sender tick — no new wiring, and a test calls `heartbeat()` directly instead of waiting 25 seconds. Second, `closeAll` at `@PreDestroy`: when the process stops, every held stream is completed on purpose, so `EventSource` reconnects to a *different*, healthy server with a fresh snapshot, instead of discovering death by a 60-second proxy timeout. Background Jobs 1's polite shutdown, spent on sockets.

And the route — a new permission first, because "may watch the kitchen feed" is not any existing action's meaning. `Action` gains `KITCHEN_WATCH("kitchen:watch")`, the exhaustive switch gains its staff case in the same edit, and the policy cells grow 30 → 33 (3 roles × 11 actions). Reusing `ORDER_LIST_ALL` was named and refused: listing every order in a query and holding a live feed of paid orders are different permissions, and reusing would widen the feed silently if the list rule ever changed:

```java
    // in auth/Action.java
    KITCHEN_WATCH("kitchen:watch");
```

```java
            case MENU_WRITE, ORDER_UPDATE_STATUS, ORDER_LIST_ALL, JOBS_READ,
                    PAYMENTS_REFUND, LINKS_WRITE, KITCHEN_WATCH -> isStaff(actor);
```

```java
package com.mamaput.mamaput.kitchen;

import com.mamaput.mamaput.auth.Action;
import com.mamaput.mamaput.auth.AuthUser;
import com.mamaput.mamaput.auth.RequiresPermission;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.servlet.mvc.method.annotation.SseEmitter;

@RestController
@RequestMapping("/kitchen")
public class KitchenController {

    private final KitchenStreamService streams;

    public KitchenController(KitchenStreamService streams) {
        this.streams = streams;
    }

    @GetMapping("/orders/stream")
    @RequiresPermission(Action.KITCHEN_WATCH)
    public SseEmitter stream(AuthUser currentUser) {
        return streams.open(currentUser);
    }
}
```

Test it today the honest interim way: `curl` *can* send the `Authorization` header `EventSource` cannot, so today's check is

```bash
curl -N -H "Authorization: Bearer <staff-token>" http://localhost:8080/kitchen/orders/stream
```

in one terminal while, in another, a payment settles. The browser screen and its login problem are Part 2's first step; pretending Part 1 solved them would teach the wrong lesson.

## Step 5: publishing — where the events are born
<!-- bite: fda70ad3-4443-4de8-91cf-4e8099aae064 -->

A stream with no publishers is a screensaver. Two places already know the moment something changes, and each gains one line at exactly that moment — `OrdersService` and `PaymentsService` each gain the `KitchenEvents` door by constructor injection (hand-built test constructions grow the argument, with `InMemoryKitchenEvents` and a fixed `Clock`), and `OrdersService.changeStatus` publishes after the update, beside the webhook-delivery enqueue it already writes:

```java
        Order updated = ordersRepository.updateStatus(orderId, status)
                .orElseThrow(() -> new OrderNotFoundException(orderId));
        events.publish("order.status", new OrderStatusView(updated.id(), updated.status()));
        return updated;
```

`PaymentsService.settle` publishes where it already learns the verdict — the same branch the receipt job hangs from. It gains `OrdersRepository` appended for the one read (the `findById` door `OrdersService` itself uses; no actor-less service method is invented, because actor-first is Authorization 2's rule for *caller-facing* reads and settle is a system path that has already done its own amount checks):

```java
        String result = payments.markSucceeded(reference, feesKobo);
        if ("paid".equals(result)) {
            ordersRepository.findById(payment.orderId()).ifPresent(order ->
                    kitchenEvents.publish("order.paid", KitchenOrderView.of(order)));
        }
```

If a publish were to fail, the order is still paid and still in Postgres; the kitchen hears about it at the next snapshot. That is the design's centre of gravity: **the live feed is a convenience on top of the truth, never the truth itself** — which is also why no replay log exists. A system that kept every event could answer `Last-Event-ID` with only the missed slice, and Redis Streams do exactly that later in the course; for a kitchen holding maybe thirty open orders, a fresh snapshot is simpler and always right.

## Worked example 2: the Wi-Fi drop, with the duplicate
<!-- bite: b7567ee2-1c7a-4dd2-b3dc-0e4df49f9c66 -->

The tablet's Wi-Fi drops for 20 seconds. Snapshot at reconnect holds orders 42 and 43. Meanwhile order 43 changed status *during* the snapshot read, so the buffered flush replays an `order.status` for 43 — a duplicate the screen upserts over. And orders 45 and 46 were paid during the drop: they are not in any event the tablet heard, but they *are* in the fresh snapshot.

| Moment | What the screen holds | What the screen does |
|---|---|---|
| Before the drop | cards 40, 41, 42, 43 | — |
| During the drop | (disconnected; 45, 46 paid) | nothing — `EventSource` waits `retry: 3000` |
| Reconnect: snapshot | 42, 43, 45, 46 | throws away old cards, draws these |
| Buffered flush | `order.status` for 43 again | upserts card 43 in place, no second card |
| Live from here | 42, 43, 45, 46 + new events | goes live in order |

Nothing depended on hearing the live events. The gap between snapshot-read and subscribe never opened, because subscribe came first and buffered.

## Seeing the stream survive the drop
<!-- bite: 25fbd1eb-d02b-406c-b5a7-4627e4d91958 -->

One connection's day, including the moment the Wi-Fi drops.

![The kitchen stream: the tablet opens the stream, gets a snapshot of every open paid order then live changes, with a ping heartbeat every 25 seconds; after a 20 second Wi-Fi drop during which orders 45 and 46 were paid, the reconnect starts from a fresh snapshot containing them.](../../../images/sb9-snapshot.svg)

## Step 6: testing
<!-- bite: 09b7b4e9-6d9b-4a82-a2fa-94c561eb1318 -->

Three tests, none of them waiting 25 seconds:

1. **The connection wrapper** over a fake `SseEmitter` stand-in at the seam (the wrapper's sends are the only framework touch): a second `sendEvent` after `complete()` returns false and writes nothing; a send told to throw cleans up exactly once.
2. **Snapshot-then-changes** over `InMemoryKitchenEvents` and a fake `OrdersService` snapshot: subscribe happens before the snapshot supplier runs (the fake publishes one event *inside* its snapshot read), and the connection receives `snapshot` first, then that event — duplicate-tolerant by construction.
3. **The leak test**: open, complete the emitter (the fake fires its completion callback), and assert `openStreamCount()` is back to 0 and the in-memory listener set is empty. This is the test that would have caught the forgotten `onCompletion` wiring.

## The Java in this lesson
<!-- bite: abe5ea65-b341-4673-b53b-b2e3196676bd -->

1. **`SseEmitter(0L)`**: The constructor timeout in milliseconds; `0` means never time out. A finite timeout would make `EventSource` reconnect into a fresh snapshot anyway — the honest alternative — but it trades a held thread for a reconnect-and-resnapshot churn every interval, and at kitchen scale the held thread is the smaller cost. The timeout callback still exists in the wrapper for if that choice ever changes.
2. **`SseEmitter.event().id(...).name(...).data(...)`**: One builder owns all three SSE lines plus their blank-line ending. `data(Object)` is converted by the same Jackson converters the JSON responses use, which is why a record becomes a one-line JSON `data:` payload with no escaping code of ours.
3. **`emitter.onCompletion/onTimeout/onError`**: `ResponseBodyEmitter`'s three death notices, registered in the connection constructor so no caller can forget one. Each funnels into the single `onDone` runnable.
4. **`ConcurrentHashMap.newKeySet()` for listeners and connections**: Iterating while another request thread adds or removes must not fail or lie; the weakly consistent iterator is exactly the semantics a fan-out wants.
5. **`@Scheduled(fixedDelay = 25_000)` heartbeat**: Background Jobs' wakeup-only scheduler turned to a new small job — waking, then asking each connection to prove it is alive by writing to it.
6. **Subscribe, buffer under a lock, snapshot, flush**: The lock is held only across list operations and the flush sends; the database read happens *outside* it, so a slow snapshot never blocks live events from being buffered.

## Your project so far
<!-- bite: 9e40db3a-1080-4c8c-bad2-7dd0a2cc44d1 -->

```text
mama-put/
└── src/main/java/com/mamaput/mamaput/
    ├── kitchen/
    │   ├── KitchenEvent.java            ← NEW: id, type, data envelope
    │   ├── KitchenOrderView.java        ← NEW: what a wall screen may see (no names, no totals)
    │   ├── KitchenEvents.java           ← NEW: publish/subscribe door (Redis twin in part 2)
    │   ├── InMemoryKitchenEvents.java   ← NEW: one-server fan-out, per-listener failure isolation
    │   ├── KitchenStreamConnection.java ← NEW: synchronized sends, ping, three death callbacks
    │   ├── KitchenStreamService.java    ← NEW: subscribe-first buffer, snapshot, heartbeat, closeAll
    │   └── KitchenController.java       ← NEW: GET /kitchen/orders/stream (pin 53)
    ├── orders/
    │   ├── OrderStatusView.java         ← NEW: {id, status} payload
    │   ├── OrdersRepository.java        ← + openForKitchen()
    │   ├── PgOrdersRepository.java      ← openForKitchen: pending AND paid, oldest first
    │   ├── InMemoryOrdersRepository.java← + openForKitchen twin
    │   ├── OrdersService.java           ← openForKitchen; changeStatus publishes order.status
    ├── payments/
    │   └── PaymentsService.java         ← settle publishes order.paid; OrdersRepository appended
    └── auth/
        ├── Action.java                  ← + KITCHEN_WATCH (cells 30 → 33)
        └── Policy.java                  ← + staff case, same edit
```

Only the new and changed files are shown. The stream works on one server for now, and only a client that can send a header can open it.

## Common pitfalls
<!-- bite: 1eb6ab26-5730-4297-997a-50a12e9c2205 -->

1. **Polling when you mean "tell me".** Thousands of requests saying "nothing new", and freshness capped by the poll interval besides.
2. **No heartbeat.** Proxies close quiet connections after about a minute, and the screen silently stops getting orders at 15:00 on a quiet afternoon.
3. **A close path nobody wired.** Every disconnect leaks a listener and a heartbeat target. Register all three emitter callbacks where the connection is born.
4. **Snapshot after subscribing — or not at all.** Read-then-subscribe loses the in-between order; subscribe without a snapshot loses whatever happened while disconnected. Subscribe first, buffer, snapshot, flush.
5. **Appending instead of upserting.** The buffered flush can repeat a snapshot row on purpose; the screen replaces by id.
6. **Choosing WebSockets for a one-way feed.** An upgrade protocol, lost middleware and hand-written reconnects, bought for a direction nobody sends.

## Check your understanding
<!-- bite: a324233c-4331-45a5-8915-ffcfa032c424 -->

Try each one before you open the answer.

1. <!-- q: open id="c2ced689" -->
   Why SSE instead of WebSockets for the kitchen screen?

   <details><summary>Answer</summary>

   The screen only listens; actions are the ordinary status `PATCH`. SSE is plain HTTP through `SseEmitter`, so the authentication filter, gate, rate limiter and logging all still run, and `EventSource` reconnects by itself. WebSockets would add an upgrade protocol and hand-written reconnects for a two-way channel this screen never uses.

   </details>

2. <!-- q: exact id="008a461d" answer="43200" -->
   One tablet polls every 2 seconds, all day (86,400 seconds). How many requests is that in 24 hours?

   <details><summary>Answer</summary>

   86,400 / 2 = **43,200**, nearly all answering "nothing new" — and 5 branches multiply it to 216,000.

   </details>

3. <!-- q: open id="e5519be2" -->
   The Wi-Fi drops for a minute and three orders are paid. How does the kitchen find out about them?

   <details><summary>Answer</summary>

   When it reconnects, the stream starts with a fresh snapshot of every open, paid order from Postgres, and the three are in it. Nothing depends on having heard live events while away.

   </details>

4. <!-- q: mcq id="a6589077" -->
   Why does the stream write a `: ping` comment every 25 seconds?

   - [x] So proxies don't close the quiet connection
   - [ ] To tell the screen the time
   - [ ] To ask the browser if it's still there
   - [ ] To refresh the snapshot

   <details><summary>Answer</summary>

   A line starting with `:` is a comment the browser ignores. It keeps the connection busy, so proxies and load balancers (often closing quiet connections near 60 seconds) don't drop it as idle.

   </details>

5. <!-- q: open id="b35dc131" -->
   What would happen, over a week, if the connection forgot its completion callback?

   <details><summary>Answer</summary>

   Every disconnected screen would leave its listener subscribed and its connection in the registry. Heartbeats would keep writing to dead sockets, `openStreamCount()` would only ever climb, and the server would slow under the accumulated corpses.

   </details>

6. <!-- q: mcq id="6be557d8" -->
   An order is paid during the snapshot read itself. With subscribe-first buffering, what does the screen receive?

   - [x] The snapshot, then the buffered `order.paid` event for it — upserted, not duplicated
   - [ ] Nothing; the event raced the snapshot and is lost
   - [ ] The event first, then a snapshot missing the order
   - [ ] Two cards for the order

   <details><summary>Answer</summary>

   It was buffered before live mode began, so it is flushed after the snapshot. If the read also caught it, the screen upserts by id — the duplicate is the designed price of closing the gap.

   </details>

## Check your understanding: worked problems
<!-- bite: 66786596-40f6-4ebc-a0de-9ebd4309c9e4 -->

Work each one before you open the answer. Fresh numbers; the method is the lesson's.

1. <!-- q: exact id="49d60720" answer="86400" -->
   8 branches each poll every 3 seconds for a full day (86,400 seconds). How many polling requests a day in total?

   <details><summary>Answer</summary>

   Per branch: 86,400 / 3 = 28,800. Across 8 branches: 28,800 × 8 = **86,400** requests — as many as there are seconds in the day, nearly all empty.

   </details>

2. <!-- q: exact id="29a3785e" answer="2880" -->
   A stream's heartbeat fires every 30 seconds, and the connection is held for a full day. How many heartbeats is that?

   <details><summary>Answer</summary>

   86,400 / 30 = **2,880** comment lines — the stream's daily upkeep, against the tablet's zero if it had polled instead.

   </details>

3. <!-- q: open id="d62c949a" -->
   A proxy closes connections idle for 60 seconds. The heartbeat is accidentally set to every 90 seconds. What does the kitchen screen experience, and what is the fix in one number?

   <details><summary>Answer</summary>

   The proxy closes the stream every 60 seconds; the screen reconnects (after `retry: 3000`), resnapshots, gets orders, and is closed again — a reconnect loop that still delivers, but churns snapshots and can miss the pattern entirely in logs. The heartbeat must be **under 60 seconds** — 25, as built, leaves margin on both sides.

   </details>

4. <!-- q: exact id="b0709cab" answer="53" -->
   The pin stood at 52 operations (15 public + 7 login + 30 permission). This lesson adds one permission-gated operation, the kitchen stream. What is the new operations pin, and what are the three classification counts?

   <details><summary>Answer</summary>

   52 + 1 = **53**, and replacing the permission count: 15 public + 7 login + 31 permission = 53. The contract test's `countOperations` moves 52 → 53 in the same change, and `RouteAuditTest`'s permission set gains `GET /kitchen/orders/stream`.

   </details>

## Practice
<!-- bite: d2d83763-7d79-4a99-b36e-415c5c9bf6b4 -->

1. Add the `kitchen` package, `openForKitchen` (both twins), the publishers in `settle` and `changeStatus`, and the tests from Step 6.
2. Open the stream with `curl -N` (with a staff Bearer token) in one terminal and pay for an order in another.
3. In a third terminal, watch `openStreamCount()` via a temporary log line or test: open three `curl` streams, kill them one by one, and confirm the count returns to zero.

**Done when** the paid order appears in the `curl` output within a second of settling, `: ping` lines arrive every 25 seconds, killing a `curl` brings the open-stream count back down, and cutting the terminal's network for 20 seconds while two orders are paid still shows both on reconnect.

## Tradeoffs and limits
<!-- bite: 7e3231ac-5e8a-4e3d-b195-45d449358906 -->

- **One held stream, one Tomcat thread.** The servlet price of staying servlet. Fine for kitchen tablets and hundreds of customer screens; the revisit trigger is approaching Tomcat's 200-thread default on any one server, at which point the honest options are raising the pool (bounded, deliberately), moving just the stream endpoints to async dispatch, or WebFlux for the stream package only.
- **No replay log.** Reconnect means a fresh snapshot, not the missed slice. Right at kitchen scale (tens of open orders); a feed with thousands of open items would want stored events and `Last-Event-ID` replay, which is Redis Streams territory later in the course.
- **The feed is best-effort by design.** A failed publish loses the live event and nothing else; the next snapshot carries the truth. Anything that must not be lost travels in Postgres first — the event is downstream of the commit, never instead of it.
- **`SseEmitter(0L)` never times out.** A wedged screen holds its thread until a send, a callback or shutdown frees it. Bounded by the small number of kitchen screens; Part 2 counts the customer-stream version of this.

## Before moving on
<!-- bite: 1bf84ca5-9378-442c-874f-b85d1b450a61 -->

The kitchen hears about every paid order the moment it happens, the connection stays alive, and a reconnect never loses an order — on one server, with a header-carrying client.

But three things are missing: **a browser's `EventSource` can't send our `Authorization` header**, the events only reach screens on the same server the payment landed on, and customers have no stream of their own.

**Next:** [[backend/frameworks/spring-boot/05-what-real-products-need/051-real-time-2|Real-time Updates 2]]. One-use stream tickets through the gate, Redis pub/sub across servers, and an "is my food ready?" stream for Ada.

## Related
<!-- bite: 4a18ad23-3fea-4b84-92bb-f39ccff475b4 -->

- [[backend/02-networking-and-protocols/index|Networking and Protocols]]: long-lived connections, SSE and WebSockets in any framework
- [[backend/frameworks/spring-boot/05-what-real-products-need/049-short-links-2|Previous: Short Links 2]]

## About this lesson
<!-- bite: 3cac60da-d4c6-47e4-8564-57f80170a151 -->

- **Not run yet:** Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order. The Express version is [[backend/frameworks/express/05-what-real-products-need/048-real-time-1|Real-time Updates 1: A Stream for the Kitchen]]. Written from that lesson in Spring idiom (MVC `SseEmitter` returned from a `@RestController` handler instead of hand-written `res.write`, argued aloud against WebFlux `Flux` and a hand-rolled `StreamingResponseBody`; synchronized per-connection sends with the emitter's three death callbacks as the clean-up, where Express hangs `req.on("close")`; the `@Scheduled` heartbeat riding this subject's existing scheduler; projected `KitchenOrderView` with no customer name where the sibling presenter sent a first name), against the post-Short-Links-2 state (pin 52 → 53 = 15 public + 7 login + 31 permission, `KITCHEN_WATCH` forcing its policy case, cells 30 → 33; no migration derived — the snapshot reads existing orders columns; the batch's only migration is V019 in WebSockets 1), and not run as a whole. Every class printed here was compiled while writing against hand-written Spring stubs with the local Java 21, and the polling counts (216,000 a day across 5 branches, 0.11% useful), heartbeat count (3,456 a day) and snapshot recovery were modelled in the batch diagram script (`scripts/diagrams/spring_batch9.py`, asserted before drawing) — but no Maven resolution, no `SseEmitter` send over a real socket, no Tomcat thread behaviour and no HTTP answer was observed, there being no Spring jars locally and no network installs; `SseEmitter.event()` builder behaviour (comment and `reconnectTime` spellings, `data(Object)` Jackson conversion), emitter send thread-safety under concurrent calls and callback timing head this batch's live-check list (LIVE 166). Lessons pin `postgres:17`; the snapshot query's shape reads existing tables and needed no scratch migration.
- **Level:** Advanced. Lesson 50, part 1 of 2 on real-time updates, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers polling, long polling, SSE and WebSockets compared, the `SseEmitter` stream with heartbeats and callback clean-up, and "snapshot, then changes" with subscribe-first buffering.
