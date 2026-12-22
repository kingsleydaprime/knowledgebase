---
id: c42edd4b-abb8-41cf-b135-8a25b9f2f7ae
---

# Real-time Updates 2: Logins, Many Servers and Customers

**Publish/subscribe (pub/sub) is a way of sending messages where the sender publishes to a named channel and every subscriber to that channel gets a copy, without the sender knowing who's listening.**

## Before you start
<!-- bite: f97bf861-002a-4637-b670-18c8ae60f385 -->

You should have the kitchen stream from [[backend/frameworks/spring-boot/05-what-real-products-need/050-real-time-1|Real-time Updates 1]], the gate and its request-attribute user from [[backend/frameworks/spring-boot/04-who-can-do-what/029-authentication-3|Authentication 3]] and [[backend/frameworks/spring-boot/04-who-can-do-what/030-authorization-1|Authorization 1]], and both Redis servers from [[backend/frameworks/spring-boot/05-what-real-products-need/047-caching-2|Caching with Redis 2]].

After this lesson you will be able to:

1. Log a browser in to a stream when `EventSource` can't send an `Authorization` header, through a `HandlerInterceptor` the existing gate then trusts.
2. Make events cross servers with Redis pub/sub — one subscription per server, however many screens.
3. Stream an order's progress to the customer who placed it, filtered to her order only, and test streams for leaks.

## What pub/sub is
<!-- bite: 8c1055f7-1a2f-4e20-8a33-9634485410e5 -->

The kitchen stream works on one server for a client that can send a header. But the browser can't send our login header, and with two servers the payment can land on one while the screen listens on the other. So how do events reach every screen, safely? Redis has it built in, and Spring Data Redis wraps it in `RedisMessageListenerContainer` — the container being this subject's spelling of the sibling subjects' hand-managed subscribe connection.

This is part 2 of 2. We add one-use stream tickets, move the events onto Redis pub/sub, add a customer stream, and test it all.

## Where we stopped
<!-- bite: 7e24f090-56a9-426c-b6f9-8f600f862be8 -->

Part 1 streams orders to the kitchen with an in-memory set of listeners, and Part 1 was honest about its two limits: `curl` works because `curl` can send a header, and a browser's `EventSource` cannot; and `InMemoryKitchenEvents` only knows its own server's screens.

## Think of it like this
<!-- bite: a6bdad56-4616-4aa6-b2b1-4bd702506c87 -->

Mama has three waiters and one kitchen. When an order is ready, she doesn't run to each waiter's ear separately. She posts one message in the "Kitchen Orders" WhatsApp group, and every waiter's phone buzzes at once — including the phone of the waiter who just walked in.

For the tablet on the wall, the ticket is like a wristband at a party: collected at the door with your ID (the normal login), worn to get in, and worthless to anyone who picks it up off the floor afterwards — it was checked once, at the door.

**Where the picture stops working.** A WhatsApp group keeps its history; a new waiter scrolling up sees yesterday's messages. Redis pub/sub keeps nothing — a waiter who joins late sees no old posts, which is why Part 1's snapshot ("here is everything open right now") is sent to every screen the moment it connects, party wristband or not.

## Terms used in this lesson
<!-- bite: 7963fde4-5b84-424a-9d8a-423dee23dbcb -->

1. **Publish/subscribe (pub/sub)**: This is a messaging style where publishers send messages to a named channel, and every subscriber to that channel receives them. Redis keeps nothing: published while nobody listens means gone, which Part 1's snapshot already forgives.
2. **Fan-out**: This is one event being sent to many listeners — here, one channel message becoming writes onto ten held streams.
3. **Stream ticket**: This is a short-lived, one-use secret a logged-in screen trades its access token for, then presents in the stream URL. It is worthless after 30 seconds or one use, which is what makes a URL safe to carry it.
4. **GETDEL**: This is the Redis command that reads a key and deletes it in one step, so two requests can never both spend the same ticket.

## Step 1: logging in a browser stream — three ways out, one chosen
<!-- bite: b4de57ed-cc81-42b9-ba42-0e39e48ea732 -->

Every route uses `Authorization: Bearer <token>`, resolved by `AuthenticateFilter` into the `currentUser` request attribute the gate reads. The browser's `EventSource` **can't send custom headers**; its only inputs are the URL it opens. Three ways out:

1. **Put the access token in the URL** (`?token=eyJ...`). Named and refused: URLs land in server logs, proxy logs and browser history, and the token is a 15-minute key to the account, refresh rights included. A log line should never be a credential.
2. **A fetch-based SSE client** in the browser, which can send headers. It works, and some teams prefer it. You lose `EventSource`'s built-in reconnection unless the library rebuilds it — and then the reconnect-and-resnapshot dance of Part 1 is hand-written client code forever.
3. **A short-lived, one-use stream ticket** (this subject's choice, the siblings' choice). The screen asks for a ticket with its normal token — a normal, gate-checked `POST` — then opens the stream with the ticket. `EventSource` keeps its reconnection, and the thing in the URL is worthless in 30 seconds or one use.

The ticket store is a door with two twins, because the tickets must survive across servers exactly when pub/sub below does. `kitchen/StreamTickets.java`:

```java
package com.mamaput.mamaput.kitchen;

import com.mamaput.mamaput.auth.AuthUser;
import java.util.Optional;

public interface StreamTickets {

    record StoredTicket(AuthUser user, Long orderId) {
    }

    String issue(AuthUser user, Long orderId);

    Optional<StoredTicket> consume(String ticket);
}
```

The Redis twin lives on the **limits Redis** (`mama.put.limits-redis-url`, 6379, `noeviction`) — argued aloud against the cache Redis: the cache server is allowed to evict under pressure (`allkeys-lru`, Caching 1), and an evicted ticket is a screen refused for no reason anyone can see in a log; the limits server evicts nothing, which is also why pub/sub below shares it. One GETDEL consumes atomically:

```java
package com.mamaput.mamaput.kitchen;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.mamaput.mamaput.auth.AuthUser;
import java.lang.System.Logger;
import java.lang.System.Logger.Level;
import java.security.SecureRandom;
import java.time.Duration;
import java.util.Base64;
import java.util.Optional;
import org.springframework.data.redis.core.StringRedisTemplate;

public class RedisStreamTickets implements StreamTickets {

    private static final Logger LOGGER = System.getLogger(RedisStreamTickets.class.getName());
    private static final Duration TICKET_TTL = Duration.ofSeconds(30);

    private final StringRedisTemplate redis;
    private final ObjectMapper objectMapper;
    private final SecureRandom random = new SecureRandom();

    public RedisStreamTickets(StringRedisTemplate redis, ObjectMapper objectMapper) {
        this.redis = redis;
        this.objectMapper = objectMapper;
    }

    @Override
    public String issue(AuthUser user, Long orderId) {
        byte[] bytes = new byte[24];
        random.nextBytes(bytes);
        String ticket = Base64.getUrlEncoder().withoutPadding().encodeToString(bytes);
        try {
            redis.opsForValue().set("stream-ticket:" + ticket,
                    objectMapper.writeValueAsString(new StoredTicket(user, orderId)), TICKET_TTL);
        } catch (JsonProcessingException ex) {
            throw new IllegalStateException("stream ticket could not be written", ex);
        }
        return ticket;
    }

    @Override
    public Optional<StoredTicket> consume(String ticket) {
        if (ticket == null || ticket.isBlank()) {
            return Optional.empty();
        }
        String stored = redis.opsForValue().getAndDelete("stream-ticket:" + ticket);
        if (stored == null) {
            return Optional.empty();
        }
        try {
            return Optional.ofNullable(objectMapper.readValue(stored, StoredTicket.class));
        } catch (JsonProcessingException ex) {
            LOGGER.log(Level.WARNING, "stream ticket unreadable: {0}", ex.getMessage());
            return Optional.empty();
        }
    }
}
```

`getAndDelete` is GETDEL in Spring Data Redis spelling: one command, so a double-opened tab or a retried request can spend a ticket only once. The in-memory twin is the same contract over a `ConcurrentHashMap` with the injected `Clock` judging expiry on consume — it is what every test uses, and what a server runs when the limits Redis property is unset (Step 3's configuration says so out loud rather than silently).

No migration is derived here, argued in one breath: a ticket is an ephemeral 30-second secret, and the honest places for it are a TTL store or — the rejected alternative — a Postgres table needing a sweeper job to delete its corpses and a `GETDEL`-equivalent `DELETE ... RETURNING` to stay atomic. Redis already does both natively; adding a table would buy durability a 30-second secret cannot spend.

The marker annotation and its refusal, in the door's established shapes:

```java
package com.mamaput.mamaput.auth;

import java.lang.annotation.ElementType;
import java.lang.annotation.Retention;
import java.lang.annotation.RetentionPolicy;
import java.lang.annotation.Target;

@Target(ElementType.METHOD)
@Retention(RetentionPolicy.RUNTIME)
public @interface RequiresStreamTicket {
}
```

```java
package com.mamaput.mamaput.auth;

import com.mamaput.mamaput.shared.ApiException;
import com.mamaput.mamaput.shared.ErrorKind;

public class BadStreamTicketException extends ApiException {

    public BadStreamTicketException() {
        super(ErrorKind.UNAUTHENTICATED, "bad-stream-ticket", "Ask for a new stream ticket.");
    }
}
```

## Step 2: the ticket interceptor — in front of the gate, not instead of it
<!-- bite: b86aa08d-a793-41b6-be7e-f407fe8a3ea4 -->

Here is this subject's nicest divergence from the siblings, pinned: **Express needed a whole middleware replacing `requireUser` on stream routes; Spring needs one `HandlerInterceptor` registered *before* the existing gate, after which the gate cannot tell a ticket login from a header login.** The interceptor consumes the ticket and stashes the user under the same `AuthenticateFilter.CURRENT_USER` attribute the header path uses; `GateInterceptor` then applies `@RequiresPermission` / `@RequiresLogin` exactly as it does everywhere else, untouched:

```java
package com.mamaput.mamaput.auth;

import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.util.Optional;
import com.mamaput.mamaput.kitchen.StreamTickets;
import org.springframework.stereotype.Component;
import org.springframework.web.method.HandlerMethod;
import org.springframework.web.servlet.HandlerInterceptor;

@Component
public class StreamTicketInterceptor implements HandlerInterceptor {

    /** The order a customer ticket was issued for, when it carries one. */
    public static final String STREAM_ORDER_ID = "streamOrderId";

    private final StreamTickets tickets;

    public StreamTicketInterceptor(StreamTickets tickets) {
        this.tickets = tickets;
    }

    @Override
    public boolean preHandle(HttpServletRequest request,
                             HttpServletResponse response,
                             Object handler) {
        if (!(handler instanceof HandlerMethod method)) {
            return true;
        }
        if (method.getMethodAnnotation(RequiresStreamTicket.class) == null) {
            return true;                                    // ordinary route: not our business
        }
        Optional<StreamTickets.StoredTicket> stored = tickets.consume(request.getParameter("ticket"));
        if (stored.isEmpty()) {
            throw new BadStreamTicketException();           // 401 bad-stream-ticket, via the advice
        }
        request.setAttribute(AuthenticateFilter.CURRENT_USER, stored.get().user());
        if (stored.get().orderId() != null) {
            request.setAttribute(STREAM_ORDER_ID, stored.get().orderId());
        }
        return true;
    }
}
```

Registration is one line in the order that matters — ticket interceptor *before* the gate, both on the existing interceptor chain:

```java
        registry.addInterceptor(streamTicketInterceptor);
        registry.addInterceptor(gateInterceptor);
```

(The line above extends `WebConfig.addInterceptors`; the gate's own registration is unchanged, and because the ticket interceptor no-ops on unannotated handlers it is safe on the global chain.) Two consequences worth naming. First, the stream handlers keep their gate annotations — `@RequiresPermission(Action.KITCHEN_WATCH)` on the kitchen stream, `@RequiresLogin` on the customer stream — so the route audit classifies them into the *same* three sets as every other handler, with no fourth "ticket" bucket and no unclassified gap for an auditor to miss. Second, `AuthenticateFilter` runs first and finds no header on an `EventSource` request: no stash, no failure, and the gate would refuse with `login-required` if the ticket interceptor somehow ran second. Order is the mechanism; say it in the code review.

The ticket-issuing route is an ordinary gated `POST` in `KitchenController` (its constructor gains the `StreamTickets` door). This is the one new permission operation of the lesson's pair:

```java
    public record TicketView(String ticket, int expiresInSeconds) {
    }

    @PostMapping("/stream-tickets")
    @RequiresPermission(Action.KITCHEN_WATCH)
    public ResponseEntity<Envelope<TicketView>> ticket(AuthUser currentUser) {
        String ticket = tickets.issue(currentUser, null);
        return ResponseEntity.status(HttpStatus.CREATED)
                .body(new Envelope<>(new TicketView(ticket, 30), null));
    }
```

(with `import org.springframework.http.HttpStatus;`, `org.springframework.http.ResponseEntity;` and `com.mamaput.mamaput.shared.Envelope;` joining the controller's imports). Rate limiting rides along free: opening streams is one request each through `RateLimitFilter`, and ticket minting is a normal POST behind the general bucket — a script minting thousands of tickets meets the same 600-per-900-seconds wall as any other caller.

When `EventSource` reconnects after a drop it reuses the same URL — with the ticket already spent — and gets `401 bad-stream-ticket`. So the screen's code listens for the error, fetches a new ticket, and opens a new `EventSource`. That client dance is three lines of browser JavaScript and is deliberately not printed as app code here: the *contract* it must honour (new ticket per reconnect, snapshot-first redraw) is what Part 1 already established.

## Worked example 1: one ticket, one use, thirty seconds
<!-- bite: be48fb81-1a3c-4168-befa-4970bb040bdc -->

| Moment | Event | Result |
|---|---|---|
| t = 0 s | Screen POSTs `/kitchen/stream-tickets` with its Bearer token | ticket stored, TTL 30 s |
| t = 5 s | `EventSource` opens with `?ticket=...` | GETDEL spends it; stream opens |
| t = 6 s | A second tab opens with the same ticket (copied URL) | GETDEL finds nothing → `401 bad-stream-ticket` |
| t = 10 s | Screen fetches a fresh ticket after a reconnect | stored, expires t = 40 s |
| t = 41 s | A slow reconnect finally presents it | expired → `401 bad-stream-ticket` |

Read the t = 6 row twice: it is why the ticket may sit in a URL at all. A logged URL carries a secret that was single-use and is now dead — the log is harmless. A *token* in that logged URL would have been a 15-minute account key.

## Seeing a ticket spent
<!-- bite: c0cee797-617f-42c8-b27b-15cadd4fce90 -->

The ticket's whole life, which is short on purpose.

![One-use stream tickets: the screen asks with its normal Bearer token and opens the stream with a 30 second single-use ticket; GETDEL spends it atomically so a second use or a presentation 31 seconds later gets 401; after a drop the screen asks for a fresh ticket.](../../../images/sb9-ticket.svg)

## Step 3: more than one server — the container, not a raw connection
<!-- bite: 02804c3b-5dd8-44bb-a1f4-b75549640a68 -->

Now the second limit. Two servers behind a load balancer: the tablet is connected to **server A**; Paystack's webhook for Ada's payment lands on **server B**; B's `settle` publishes into B's in-memory listener set, which the tablet is not in. Each server knows only its own connections, so the news must travel through something they all share: Redis pub/sub on the `kitchen` channel.

The Spring divergence, argued aloud. Express hand-managed a publisher connection and a subscriber connection (a subscribing Redis connection can do nothing else, so ioredis needed two). Spring Data Redis offers the same raw material through `RedisMessageListenerContainer` — already on the classpath via the Redis starter Caching 1 added — which owns the subscribing connection, re-subscribes after drops, and accepts listeners at runtime. Three spellings offered themselves:

1. **`RedisMessageListenerContainer`** (this subject's choice). One container per server, one listener for the channel, fans out to our in-memory listener set. Reconnection and resubscription are the container's problem, stated in its contract, not ours.
2. **A raw Lettuce pub/sub connection** (`RedisPubSubConnection` listened to by hand) — named and rejected: it is the Express shape rebuilt in Java, including owning the "resubscribe after a drop" bookkeeping the container exists to own.
3. **A Redis Stream instead of pub/sub** — named and deferred, honestly: Streams *keep* events, so a reconnecting screen could replay from `Last-Event-ID`. Part 1 already chose snapshot-over-replay for a thirty-order kitchen; Streams earn their complexity in the microservices part of the course, where events cross service boundaries. Deferred is not dismissed — it is queued behind its trigger.

The twin behind the same `KitchenEvents` door:

```java
package com.mamaput.mamaput.kitchen;

import com.fasterxml.jackson.core.JsonProcessingException;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.lang.System.Logger;
import java.lang.System.Logger.Level;
import java.time.Clock;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.Consumer;
import org.springframework.data.redis.connection.Message;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.data.redis.listener.ChannelTopic;
import org.springframework.data.redis.listener.RedisMessageListenerContainer;

public class RedisKitchenEvents implements KitchenEvents {

    private static final Logger LOGGER = System.getLogger(RedisKitchenEvents.class.getName());
    private static final String CHANNEL = "kitchen";

    private final StringRedisTemplate redis;
    private final ObjectMapper objectMapper;
    private final Clock clock;
    private final Set<Consumer<KitchenEvent>> listeners = ConcurrentHashMap.newKeySet();
    private final RedisMessageListenerContainer container;

    public RedisKitchenEvents(StringRedisTemplate redis, ObjectMapper objectMapper, Clock clock) {
        this.redis = redis;
        this.objectMapper = objectMapper;
        this.clock = clock;
        this.container = new RedisMessageListenerContainer();
        this.container.setConnectionFactory(redis.getConnectionFactory());
        this.container.addMessageListener(this::onMessage, ChannelTopic.of(CHANNEL));
        this.container.afterPropertiesSet();
    }

    @Override
    public void publish(String type, Object data) {
        KitchenEvent event = new KitchenEvent(
                clock.millis() + "-" + UUID.randomUUID().toString().substring(0, 8), type, data);
        try {
            redis.convertAndSend(CHANNEL, objectMapper.writeValueAsString(event));
        } catch (JsonProcessingException | RuntimeException ex) {
            // Best-effort by design (Part 1): the order is in Postgres; the next snapshot carries it.
            LOGGER.log(Level.WARNING, "kitchen publish failed for {0}: {1}", type, ex.getMessage());
        }
    }

    @Override
    public Runnable subscribe(Consumer<KitchenEvent> listener) {
        listeners.add(listener);
        return () -> listeners.remove(listener);
    }

    private void onMessage(Message message, byte[] pattern) {
        KitchenEvent event;
        try {
            event = objectMapper.readValue(message.getBody(), KitchenEvent.class);
        } catch (JsonProcessingException ex) {
            LOGGER.log(Level.WARNING, "kitchen message unreadable: {0}", ex.getMessage());
            return;
        }
        for (Consumer<KitchenEvent> listener : listeners) {
            try {
                listener.accept(event);
            } catch (RuntimeException ex) {
                LOGGER.log(Level.WARNING, "kitchen listener failed for {0}: {1}",
                        event.type(), ex.getMessage());
            }
        }
    }

    @jakarta.annotation.PreDestroy
    public void close() {
        container.destroy();
    }
}
```

Read the shape, not the lines: publishing is one `convertAndSend`; receiving is the container calling `onMessage`, which is Part 1's fan-out loop verbatim. **One subscription per server, however many screens**: the container subscribes once to `kitchen`; each screen is an entry in `listeners`. A hundred screens are a hundred set entries, not a hundred Redis subscriptions — Worked example 2 counts it.

Note also what the round trip does to `data`: a `KitchenOrderView` record published on server B arrives here as a Jackson `Map`. `SseEmitter`'s `data(Object)` conversion serialises a map to the same one-line JSON, so the screen cannot tell which server published — and Step 4's customer filter below is written to accept both shapes for exactly this reason.

Which process publishes? `settle` runs in the web process (webhook, verify) *and* in the worker (the sweeper's re-check from Background Jobs 2). Both boot this same configuration — the worker is the same jar under the `worker` profile — so both publish to the same channel, and every web server passes it on. Anything that can publish can reach the kitchen.

Configuration chooses the twin, and says so in a log line when it falls back — the conditional-presence switch Caching 2 built for the bucket store, reused:

```java
package com.mamaput.mamaput.kitchen;

import com.fasterxml.jackson.databind.ObjectMapper;
import java.lang.System.Logger;
import java.lang.System.Logger.Level;
import java.time.Clock;
import org.springframework.beans.factory.annotation.Qualifier;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.beans.factory.ObjectProvider;

@Configuration
public class StreamConfig {

    private static final Logger LOGGER = System.getLogger(StreamConfig.class.getName());

    @Bean
    KitchenEvents kitchenEvents(
            ObjectProvider<@Qualifier("limitsRedisTemplate") StringRedisTemplate> limits,
            ObjectMapper objectMapper, Clock clock) {
        StringRedisTemplate template = limits.getIfAvailable();
        if (template == null) {
            LOGGER.log(Level.WARNING,
                    "limits Redis not configured: kitchen events run single-server in memory");
            return new InMemoryKitchenEvents(clock);
        }
        return new RedisKitchenEvents(template, objectMapper, clock);
    }

    @Bean
    StreamTickets streamTickets(
            ObjectProvider<@Qualifier("limitsRedisTemplate") StringRedisTemplate> limits,
            ObjectMapper objectMapper, Clock clock) {
        StringRedisTemplate template = limits.getIfAvailable();
        if (template == null) {
            return new InMemoryStreamTickets(clock);
        }
        return new RedisStreamTickets(template, objectMapper);
    }
}
```

(`InMemoryKitchenEvents` loses its `@Component` annotation in this same change — two beans of one type is the ambiguity this configuration exists to prevent — and it gains nothing else; the hand-built tests keep constructing it directly.) The fallback is a *single-server mode*, stated in the log at boot, not a failure: Part 1's behaviour, honestly labelled. A production deployment that sets `mama.put.limits-redis-url` gets the multi-server feed; one that forgets gets the warning line and a kitchen that silently only works within a server — which is why the warning is there.

## Worked example 2: ten screens, three servers, one subscription each
<!-- bite: 88c5c31e-3ebf-4c4c-af82-9b56ac41f9bb -->

Screens per server: A holds 5, B holds 3, C holds 2 — 10 screens. One `order.paid` is published by the server that settled it.

| Question | Working | Answer |
|---|---|---|
| Redis subscriptions, subscribe-per-screen (rejected) | 10 screens | 10 |
| Redis subscriptions, this design | 1 per server with screens | **3** (one per server, however many screens) |
| Copies Redis delivers for one publish | one per subscribed server | 3 |
| Stream writes for one publish | fan-out per server | **10** (5 + 3 + 2) |

The design keeps Redis connections fixed while screens grow: subscribing is a per-server cost, writing is a per-screen cost, and only the cheap-linear one scales with audience.

## Seeing pub/sub
<!-- bite: 40cd5499-5dce-45a5-8f41-a5ebf5c4e841 -->

The trace from Step 3, as a picture.

![Pub/sub across servers: the tablet on server A hears nothing until server B publishes order paid on the Redis kitchen channel; each server holds one subscription and fans the event out to its own screens, so ten screens on three servers cost three subscriptions.](../../../images/sb9-pubsub.svg)

## Step 4: limits on long-lived connections, counted
<!-- bite: b298ae2e-f80a-4c60-95d9-425cd7cc87cf -->

A stream holds a connection — and, in the servlet model, a Tomcat thread — for hours. The arithmetic from Part 1, now with customers:

1. **Threads.** 250 customers watching their own orders (next step) spread over 3 servers is 84 held threads per server against Tomcat's default 200 — comfortable. 1,000 on one server is not. The mitigation order, when that day comes: raise the pool deliberately, then async dispatch for the stream handlers, then a reactive stream package. Named now so nobody discovers it during a launch.
2. **Timeouts.** `server.requestTimeout`, where set, bounds how long a *request* may take to arrive; a bodyless GET arrives at once. What closes streams in practice is proxy idle timeouts — the 25-second heartbeat is the defence, and `SseEmitter(0L)` removes our own timeout from the fight.
3. **Compression.** Nothing in this subject compresses responses, and the rule travels: never buffer `text/event-stream` behind a compressor; if a proxy compresses, exempt the stream content type there.
4. **Counting.** `KitchenStreamService.openStreamCount()` is the number: up on open, down on close, graphed by observability. A line that only goes up is a leak with a graph attached.
5. **Shutdown.** `closeAll()` at `@PreDestroy` (Part 1) completes every emitter so screens reconnect to healthy servers with fresh snapshots, instead of waiting out proxy timeouts.

## Step 5: a stream for customers too
<!-- bite: 6a87c201-70a0-4f68-8e40-0f2238578574 -->

Ada would like to see "being cooked… ready!" on her phone. Same building blocks, one new rule: her ticket carries the order id, and she may only watch her own order. The ticket-issuing route grows a sibling in `OrdersController` — login-gated, whose service check is Authorization 2's ownership collapse: `orders.get(actor, orderId)` throws `OrderNotFoundException` for anyone else's order, so Ada probing Bayo's id learns nothing but "not found". The ticket itself is minted only after that check:

```java
    @PostMapping("/{orderId}/stream-tickets")
    @RequiresLogin
    public ResponseEntity<Envelope<KitchenController.TicketView>> orderTicket(
            AuthUser currentUser, @PathVariable long orderId) {
        orders.get(currentUser, orderId);              // 404 unless ORDER_READ allows it
        String ticket = tickets.issue(currentUser, orderId);
        return ResponseEntity.status(HttpStatus.CREATED)
                .body(new Envelope<>(new KitchenController.TicketView(ticket, 30), null));
    }
```

(`OrdersController` gains the `StreamTickets` door by constructor injection for this method; the nested `TicketView` record is reused rather than copied — one ticket shape, two minting routes.)

The customer stream handler carries both annotations — ticket first (interceptor order from Step 2), gate second — and the ticket's order must match the path's, checked before any emitter exists:

```java
    @GetMapping("/{orderId}/stream")
    @RequiresLogin
    @RequiresStreamTicket
    public SseEmitter streamMine(AuthUser currentUser, HttpServletRequest request,
                                  @PathVariable long orderId) {
        Object ticketOrder = request.getAttribute(StreamTicketInterceptor.STREAM_ORDER_ID);
        if (!(ticketOrder instanceof Long id) || id.longValue() != orderId) {
            throw new BadStreamTicketException();
        }
        return streams.openCustomer(currentUser, orderId);
    }
```

`KitchenStreamService` lifts Part 1's subscribe-first machinery into one private helper in this change — `open()` becomes three lines over it — and the customer stream is its second caller, filtering by payload id and completing itself once the order is collected (there is nothing more to say). The id extraction accepts both the in-memory record payload and the Redis round-tripped `Map` from Step 3. (`KitchenStreamService` gains `import com.mamaput.mamaput.orders.Order;` and `import com.mamaput.mamaput.orders.OrderStatusView;` for the snapshot and filter lines; Part 1's `open()` is otherwise rewritten as `openBuffered(() -> orders.openForKitchen(actor).stream().map(KitchenOrderView::of).toList(), event -> true, event -> false)` returning the handle's emitter.)

```java
    public SseEmitter openCustomer(AuthUser actor, long orderId) {
        Order order = orders.get(actor, orderId);       // 404 collapse, again, inside the service
        StreamHandle handle = openBuffered(
                () -> new OrderStatusView(order.id(), order.status()),
                event -> eventOrderId(event) == orderId,
                event -> "collected".equals(eventStatus(event)));
        if ("collected".equals(order.status())) {
            handle.connection().complete();
        }
        return handle.emitter();
    }

    private record StreamHandle(SseEmitter emitter, KitchenStreamConnection connection) {
    }

    private StreamHandle openBuffered(java.util.function.Supplier<Object> snapshotSource,
                                      java.util.function.Predicate<KitchenEvent> keep,
                                      java.util.function.Predicate<KitchenEvent> finishAfter) {
        SseEmitter emitter = new SseEmitter(0L);
        Object lock = new Object();
        List<KitchenEvent> buffered = new ArrayList<>();
        boolean[] live = {false};
        Runnable[] unsubscribe = new Runnable[1];
        KitchenStreamConnection[] self = new KitchenStreamConnection[1];

        Consumer<KitchenEvent> listener = event -> {
            synchronized (lock) {
                if (!keep.test(event)) {
                    return;
                }
                if (!live[0]) {
                    buffered.add(event);
                    return;
                }
                if (self[0].sendEvent(event) && finishAfter.test(event)) {
                    self[0].complete();
                }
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

        Object snapshot = snapshotSource.get();
        synchronized (lock) {
            connection.sendSnapshot(snapshot);
            for (KitchenEvent event : buffered) {
                if (connection.sendEvent(event) && finishAfter.test(event)) {
                    connection.complete();
                    break;
                }
            }
            buffered.clear();
            live[0] = true;
        }
        return new StreamHandle(emitter, connection);
    }

    private static long eventOrderId(KitchenEvent event) {
        if (event.data() instanceof KitchenOrderView view) {
            return view.id();
        }
        if (event.data() instanceof com.mamaput.mamaput.orders.OrderStatusView view) {
            return view.id();
        }
        if (event.data() instanceof java.util.Map<?, ?> map
                && map.get("id") instanceof Number number) {
            return number.longValue();
        }
        return -1;
    }

    private static String eventStatus(KitchenEvent event) {
        if (event.data() instanceof KitchenOrderView view) {
            return view.status();
        }
        if (event.data() instanceof com.mamaput.mamaput.orders.OrderStatusView view) {
            return view.status();
        }
        if (event.data() instanceof java.util.Map<?, ?> map
                && map.get("status") instanceof String status) {
            return status;
        }
        return null;
    }
```

Filtering by id on each server is fine at Mama Put's size; a very large system would publish per-order channels (`order:42`) so servers only receive what their listeners care about — WebSockets 2 makes exactly that move for chat, where the count is higher.

The pin moves by three operations, derived in the open by replacing each count as its route lands:

- `POST /kitchen/stream-tickets` — `@RequiresPermission(KITCHEN_WATCH)`: permission 31 → 32.
- `POST /orders/{orderId}/stream-tickets` — `@RequiresLogin`, ownership in the service: login 7 → 8.
- `GET /orders/{orderId}/stream` — `@RequiresLogin` with the ticket interceptor in front: login 8 → 9.

Part 1 ended at 53 = 15 public + 7 login + 31 permission. This lesson: 53 + 1 + 1 + 1 = **56** = 15 public + 9 login + 32 permission, policy cells unchanged at 33 (no new action: the ticket route reuses `KITCHEN_WATCH`, ownership stays in the services). The contract test moves in the same change: `assertEquals(56, countOperations(document))`, and `RouteAuditTest`'s sets gain the three mappings in their buckets — both stream routes carry `@RequiresLogin`, so they land in the login set, with a comment naming the ticket interceptor as the stream's second lock.

## Step 6: testing
<!-- bite: 67cb5a67-7e61-45a9-bbc0-c6f3f7f3d3e5 -->

1. **Tickets**: the in-memory twin with a fake clock — issue, consume works; second consume is empty; consume at +31 seconds is empty; the Redis twin's shape (GETDEL) is a live-check item, not a unit promise.
2. **The interceptor before the gate**: a handler carrying `@RequiresStreamTicket` + `@RequiresPermission(KITCHEN_WATCH)` with no header and a valid ticket reaches the handler with `currentUser` stashed; with a spent ticket it answers `401 bad-stream-ticket` and the permission branch never runs.
3. **Pub/sub fan-out**: `RedisKitchenEvents` over a fake template seam (or the in-memory twin for the fan-out loop itself): publish aggregates to every listener, one throwing listener does not starve the rest, and `openStreamCount()` returns to 0 after completion — Part 1's leak test, now across the Redis path.
4. **The customer stream**: Ada's ticket for order 42 cannot open order 43's stream (ticket-order mismatch, `401`); Bayo's ticket request for Ada's order answers `404`.

## The Java in this lesson
<!-- bite: 7effaeb5-3e5d-4e5f-84ee-06f21b7833ef -->

1. **`HandlerInterceptor` registered before the gate**: Interceptors run in registration order for `preHandle`. Stashing under the header path's own attribute name is what buys the untouched gate — the mechanism is ordering plus a shared constant, both visible in `WebConfig`.
2. **`opsForValue().getAndDelete(key)`**: GETDEL — read-and-delete in one Redis command, so the one-use property is atomic rather than a get-then-delete race two tabs could win together.
3. **`@Qualifier` + `ObjectProvider` for the optional Redis template**: The same presence switch Caching 2 used for the shared bucket — property set selects Redis, unset selects in-memory, and the choice is made in one `@Configuration` class.
4. **`RedisMessageListenerContainer.addMessageListener(listener, ChannelTopic)`**: The container owns the subscribing connection and resubscription; our listener is a two-argument lambda receiving the raw `Message`. One container holds the one channel subscription per server.
5. **`convertAndSend(...)` on `StringRedisTemplate`**: Publish is a template call beside the cache commands already used; its failure shape is `DataAccessException`, caught wide because a publish failure must degrade to "snapshot will carry it", never fail the payment that triggered it.
6. **`@PreDestroy close()` on the Redis twin**: The container's shutdown is our `close()` calling `container.destroy()` — the subscription is released with the context instead of outliving it into a half-dead process. (The annotation lives on the Redis class, not a `destroyMethod` on the bean, because the in-memory twin has no container to destroy and a named destroy method would be demanded of both.)

## Your project so far
<!-- bite: e1eb90c4-12b6-40e9-a816-09b2c742ab6d -->

```text
mama-put/
└── src/main/java/com/mamaput/mamaput/
    ├── kitchen/
    │   ├── StreamTickets.java            ← NEW: issue/consume door, StoredTicket(user, orderId)
    │   ├── RedisStreamTickets.java       ← NEW: 30 s TTL, GETDEL consume, on the limits Redis
    │   ├── InMemoryStreamTickets.java    ← NEW: clock-judged twin for tests and Redis-less runs
    │   ├── RedisKitchenEvents.java       ← NEW: one container subscription, fan-out in memory
    │   ├── StreamConfig.java             ← NEW: twin selection + boot-time fallback warning
    │   ├── InMemoryKitchenEvents.java    ← − @Component (config now chooses the twin)
    │   ├── KitchenStreamService.java     ← + openCustomer (shared openBuffered helper)
    │   └── KitchenController.java        ← + POST /stream-tickets (permission)
    ├── orders/
    │   └── OrdersController.java         ← + POST /{orderId}/stream-tickets, GET /{orderId}/stream (pin 56)
    └── auth/
        ├── RequiresStreamTicket.java     ← NEW: marker the interceptor reads
        ├── BadStreamTicketException.java ← NEW: 401 bad-stream-ticket
        └── StreamTicketInterceptor.java  ← NEW: consume, stash CURRENT_USER, before the gate
    └── shared/
        └── WebConfig.java                ← + ticket interceptor registered before gate
```

Only the new and changed files are shown.

## Common pitfalls
<!-- bite: 661bb652-85ea-42de-8109-89f33a3b76c1 -->

1. **Access tokens in the URL.** They end up in logs for 15 minutes of account access. A one-use 30-second ticket is worthless by the time anyone reads the log.
2. **Ticket check *after* the gate.** The gate sees no header user and refuses everything. The ticket interceptor stashes the user first; ordering is the mechanism.
3. **In-memory events with more than one server.** The event happens on one server and the screen is on another. Go through Redis, and let the snapshot forgive publish failures.
4. **One Redis subscription per screen.** Subscribe once per server through the container and fan out in memory; connections stay fixed as screens grow.
5. **Reusing the access token's lifetime for the ticket.** A ticket should die in seconds and on first use; "it expires with the token" is how logged URLs become keys.
6. **Sending more than the screen needs.** A wall tablet is a public place: order numbers and dishes, no names, no totals, no phone numbers.

## Check your understanding
<!-- bite: b96d16bd-3a3e-4f6f-bba9-096842ac55ee -->

Try each one before you open the answer.

1. <!-- q: open id="3de553e7" -->
   The tablet is on server A; the payment webhook arrives at server B. Trace how the order reaches the tablet.

   <details><summary>Answer</summary>

   B's `settle` returns `"paid"` and publishes `order.paid` on the Redis `kitchen` channel. Redis delivers it to every subscribed server, including A's one container subscription. A fans it out to its in-memory listeners, and the tablet's connection writes it into its held response.

   </details>

2. <!-- q: mcq id="c9541765" -->
   Why can't the stream route rely on the header alone, as every other route does?

   - [x] `EventSource` can't send an `Authorization` header
   - [ ] Streams don't need a login
   - [ ] The header is too long for a stream URL
   - [ ] The gate is too slow for long-lived connections

   <details><summary>Answer</summary>

   `AuthenticateFilter` reads the `Authorization` header, and `EventSource` has no way to send one. The screen trades its normal token for a one-use, 30-second ticket; the ticket interceptor stashes the same `currentUser` attribute, and the gate proceeds unchanged.

   </details>

3. <!-- q: exact id="a0b4c489" answer="1" -->
   A server has 40 kitchen and customer screens connected. With one container subscription per server, how many Redis subscriptions does that server hold for the `kitchen` channel?

   <details><summary>Answer</summary>

   **1**. Each screen is a listener entry in the server's set; the container's single subscription feeds them all.

   </details>

4. <!-- q: open id="54119c6c" -->
   Why does `consume` use GETDEL (`getAndDelete`) rather than a get followed by a delete?

   <details><summary>Answer</summary>

   Get-then-delete has a race: two requests with the same ticket could both read before either deletes, and both open streams. GETDEL is one atomic command — only the first caller receives the value.

   </details>

5. <!-- q: mcq id="41c83cd5" -->
   The limits Redis property is unset in a two-server deployment. What happens, and what tells you?

   - [x] Both servers fall back to in-memory events (single-server feeds) with a boot warning logged
   - [ ] The app refuses to boot
   - [ ] The cache Redis silently takes over the channel
   - [ ] Tickets are stored in Postgres instead

   <details><summary>Answer</summary>

   `StreamConfig` selects the in-memory twins and logs the fallback at warning level. Feeds then work only within each server — the failure mode is named at boot, not discovered by a missing order.

   </details>

6. <!-- q: open id="b1f7f27c" -->
   Ada's phone presents a valid ticket issued for order 42 to `GET /orders/43/stream`. What answers, and which two checks produce it?

   <details><summary>Answer</summary>

   `401 bad-stream-ticket`. The ticket interceptor consumes it and stashes order 42; the handler compares the stashed order to the path order before creating any emitter and refuses the mismatch. (Her own ticket for 43 would additionally need `orders.get`'s ownership check inside the service.)

   </details>

## Check your understanding: worked problems
<!-- bite: d294ed95-8241-4ecb-9372-98ffae0314c8 -->

Work each one before you open the answer. Fresh numbers; the method is the lesson's.

1. <!-- q: exact id="c5a4e17e" answer="6" -->
   Six servers run the app with the Redis bus configured, but only five have any screen connected this hour. How many `kitchen` channel subscriptions exist across the fleet?

   <details><summary>Answer</summary>

   **6** — one per server process, because the container subscribes at construction, screens or no screens. Five of them deliver to screens this hour; the sixth maintains its subscription and fans out to an empty listener set. Subscriptions are per-server state, never per-screen.

   </details>

2. <!-- q: exact id="0c7ee7e3" answer="30" -->
   A ticket is issued at t = 100 (seconds on the store's clock), TTL 30 seconds. At what t does it stop being spendable?

   <details><summary>Answer</summary>

   100 + 30 = **130**. A presentation at t = 131 finds nothing — expiry and GETDEL both answer the same empty.

   </details>

3. <!-- q: mcq id="ca769b8e" -->
   4 servers, screens split 7 / 0 / 3 / 10. One publish on `kitchen`. What happens?

   - [x] Redis delivers to the subscribed servers; 20 screens receive it, the 0-screen server's listeners write to nobody
   - [ ] 20 Redis subscriptions are consumed, one per screen
   - [ ] Only the publishing server's 7 screens receive it
   - [ ] Nothing until every screen reconnects

   <details><summary>Answer</summary>

   One subscription per server (the container on each), fan-out in memory: 7 + 3 + 10 = **20** writes, from 4 channel deliveries at most. Per-screen subscriptions would have cost 20 Redis subscriptions for the same outcome.

   </details>

4. <!-- q: exact id="717139a3" answer="56" -->
   The pin after Real-time Updates 1 is 53 (15 public + 7 login + 31 permission). This lesson adds the kitchen ticket route (permission), the customer ticket route (login) and the customer stream (login). What is the pin now?

   <details><summary>Answer</summary>

   53 + 1 + 1 + 1 = **56** = 15 public + 9 login + 32 permission.

   </details>

## Practice
<!-- bite: 93d6b1c2-a046-4031-a1a5-561d202f4785 -->

1. Add the ticket door (both twins), `StreamTicketInterceptor`, its registration, and `RedisKitchenEvents` with `StreamConfig`.
2. Add the customer stream with the ticket-order check and close-on-collected.
3. Run the limits Redis (`--maxmemory-policy noeviction`, port 6379) and two app copies on different ports sharing the same `.env`; connect the kitchen stream to copy A and settle a payment through copy B.

**Done when** a test payment makes the card appear on the screen connected to the other copy within a second, a used ticket gets `401 bad-stream-ticket`, Ada's stream shows her order moving pending → ready → collected and then ends, and `openStreamCount()` returns to zero after every tab closes.

## Tradeoffs and limits
<!-- bite: 3d5e3dd4-3629-4e53-a0d1-d58c40be83b3 -->

- **Pub/sub forgets.** A publish during a Redis restart is gone; the snapshot on reconnect is the forgiveness. Real-time systems that must replay missed slices need stored events (Redis Streams), deferred here by name, not by oversight.
- **The fallback mode is silent at runtime.** Unsetting the limits Redis still serves streams — per-server. The boot warning is the only alarm; a deployment checklist that greps for it is worth more than code that refuses to boot.
- **Tickets in URLs, still.** Shortened to worthlessness (30 seconds, one use), but a ticket in a *screenshot* shared within its 30 seconds is spendable by whoever opens it first — and GETDEL then refuses the real screen, which fetches a new one. Acceptable for a kitchen feed; never reuse this pattern for account-scoped secrets with longer lives.
- **Threads are the ceiling.** Counted in Step 4: held streams are held threads in the servlet model, and the 200-thread default is a real wall at customer-stream scale.

## Before moving on
<!-- bite: b63e3a58-641a-4170-a1f2-1872649b9e59 -->

The kitchen now hears about every paid order the moment it happens, across any number of servers, and never misses one, because each connection starts from the truth. Customers watch their own order move.

Mama now has riders of her own, and customers want to talk to them: "the gate is on the left", "I'm outside". A stream only talks one way. A conversation needs both directions on one connection.

**Next:** [[backend/frameworks/spring-boot/05-what-real-products-need/052-websockets-1|WebSockets 1]]. Checking who may connect before the upgrade, a typed message protocol, messages numbered once, and heartbeats that find dead phones.

## Related
<!-- bite: 77021c82-c9a7-4cc5-85fb-a387918ee5bf -->

- [[backend/frameworks/spring-boot/05-what-real-products-need/050-real-time-1|Previous: Real-time Updates 1]]
- [[backend/frameworks/spring-boot/05-what-real-products-need/046-caching-1|Caching with Redis 1]] — the other Redis, and why the feed doesn't use it
- [[backend/frameworks/spring-boot/04-who-can-do-what/030-authorization-1|Authorization 1]] — `KITCHEN_WATCH` joins the policy table

## About this lesson
<!-- bite: 61c29238-8a05-4411-9b71-946c7b17ace0 -->

- **Not run yet:** Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order. The Express version is [[backend/frameworks/express/05-what-real-products-need/049-real-time-2|Real-time Updates 2: Logins, Many Servers and Customers]]. Written from that lesson in Spring idiom (a `HandlerInterceptor` consuming the ticket and stashing the same `currentUser` attribute `AuthenticateFilter` uses, so the existing gate and its annotations apply unchanged — where Express needed a replacement middleware; `RedisMessageListenerContainer` owning the one per-server subscription instead of a hand-managed subscriber connection, argued against raw Lettuce and against Redis Streams deferred by name; `getAndDelete` GETDEL, `convertAndSend`, and the `ObjectProvider` presence switch for the optional limits Redis twin selection), against the post-Real-time-Updates-1 state (pin 53 → 56 = 15 public + 9 login + 32 permission: kitchen ticket route permission, customer ticket route and customer stream login; no migration — tickets are 30-second TTL secrets in Redis, a Postgres ticket table argued and refused), and not run as a whole. Every class printed here was compiled while writing against hand-written Spring stubs with the local Java 21, and the subscription counts (3 subscriptions for 10 screens), thread count (84 per server) and ticket lifecycle (used at t = 5 s, dead at t = 31 s) were modelled in the batch diagram script (`scripts/diagrams/spring_batch9.py`, asserted before drawing) — but no Maven resolution, no interceptor ordering against a real dispatch, no Redis round trip and no HTTP answer was observed, there being no Spring jars locally and no network installs; `getAndDelete` availability/typing on `ValueOperations`, container listener registration and destroy lifecycle, and `convertAndSend` failure shapes head this batch's live-check list (LIVE 166). Lessons pin `postgres:17` and `redis:7`.
- **Level:** Advanced. Lesson 51, part 2 of 2 on real-time updates, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers one-use tickets consumed in front of the gate, Redis pub/sub with one subscription per server, long-lived-connection limits, and the customer stream.
