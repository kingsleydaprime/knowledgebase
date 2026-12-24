---
id: 168905f7-13a2-4ccf-9229-11648a4f1280
---

# WebSockets 2: Many Servers, Slow Phones and Missed Messages

**Backpressure is what happens when one side sends faster than the other can receive.**

## Before you start
<!-- bite: 7d7094c3-2d75-4758-9851-65de12b2375b -->

You should have the chat from [[backend/frameworks/spring-boot/05-what-real-products-need/052-websockets-1|WebSockets 1]] and Redis pub/sub from [[backend/frameworks/spring-boot/05-what-real-products-need/051-real-time-2|Real-time Updates 2]].

After this lesson you will be able to:

1. Deliver chat messages across any number of servers with one Redis channel per chat, subscribed on first join and unsubscribed on last leave.
2. Make a phone that missed messages notice the gap by sequence number and fill it from Postgres.
3. Protect the server from phones that stop reading or send too fast, and close every socket politely on a deploy.

## What backpressure is
<!-- bite: 51f989cc-4f4c-43c7-b233-31e0ab6f8f8f -->

Ada's phone is connected to server 1. Tunde's is connected to server 2. Tunde types "I'm outside", server 2 stores it, and sends it to everyone in the room — on server 2. Ada hears nothing. How do two servers share one conversation? The unsent data has to wait somewhere, and for a WebSocket that's in the server's memory, in a buffer for that one connection. Handling backpressure means watching that buffer and doing something before it grows without end. A phone in a tunnel, or one whose app is frozen, stops reading but stays connected. Everything we send it waits in our memory.

This is part 2 of 2. Part 1 built the chat on one server. Here we spread it across servers, recover from gaps, protect the server from slow and noisy phones, and close politely.

## Where we stopped
<!-- bite: bbbb2997-baa1-4c3d-85e0-6f54d4c9f63d -->

`ChatRooms.send` from Part 1 only knows the sockets on its own server. The kitchen stream had the same problem in Real-time Updates 2, and solved it with one Redis channel, `kitchen`, that every server listens to.

The chat is different in one way: there are hundreds of chats, and each server only has sockets for a few of them. If every server heard every chat message, each would throw most of them away. So each chat gets its own channel, and a server only listens to the chats it has sockets for.

## Think of it like this
<!-- bite: ba6867f9-b5a8-4a26-9eaa-7c44262ca827 -->

Mama's shop has two counters, one at the front and one at the back. Ada is at the front, Tunde is at the back. When Tunde says something for Ada, the back counter doesn't shout it to the whole shop. It writes it on the board for "order 42", and whoever is serving anyone in order 42 reads that board.

And the board has a number on each line. If Ada sees line 9 and then line 12, she knows she missed two, and asks for them.

**Where the picture stops working.** Mama's board keeps every line. Redis pub/sub keeps nothing: a message published while a server isn't listening is simply gone. That's why Postgres, not Redis, is where messages live, and the numbers let a phone ask Postgres for what it missed.

## Terms used in this lesson
<!-- bite: 91969cd7-1a7e-4bf2-a44d-b7fa9f8dd565 -->

1. **Channel**: This is a name in Redis pub/sub. Messages published to it go to whoever is subscribed at that moment, and are not kept. Here one channel per chat: `chat:42`.
2. **Gap**: This is when a phone receives message 12 but has only shown up to 9. Messages 10 and 11 are missing.
3. **Buffered amount**: This is how many bytes are waiting to be sent on one socket, inside the server's per-connection buffer.
4. **Close code**: This is a number sent when a WebSocket closes, saying why. `1001` means "going away" (a server restarting), `1008` means "policy violation", and `1013` means "try again later".
5. **Jitter**: This is a random extra wait added to each retry, so thousands of phones don't all retry at the same moment.

## Step 1: one channel per chat — the bus replaces the rooms
<!-- bite: 644c247a-ef9e-4a41-9cd4-555b1424ef1b -->

The delivery door changes; storage and protocol do not. `chat/ChatBus.java` is the same two-method shape as the kitchen door, per order instead of global:

```java
package com.mamaput.mamaput.chat;

import java.util.function.Consumer;

public interface ChatBus {

    /** Publishes one finished frame for one order. Best-effort: the message is already in Postgres. */
    void publish(long orderId, String frameJson);

    /** Subscribes this server to the order's channel on first join; the returned action leaves. */
    Runnable join(long orderId, Consumer<String> listener);
}
```

The Redis twin reuses Real-time Updates 2's container pattern — one container, one subscribing connection per server, channels added and removed as this server's rooms come and go:

```java
package com.mamaput.mamaput.chat;

import java.lang.System.Logger;
import java.lang.System.Logger.Level;
import java.nio.charset.StandardCharsets;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.Consumer;
import org.springframework.data.redis.connection.Message;
import org.springframework.data.redis.connection.MessageListener;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.data.redis.listener.ChannelTopic;
import org.springframework.data.redis.listener.RedisMessageListenerContainer;

public class RedisChatBus implements ChatBus {

    private static final Logger LOGGER = System.getLogger(RedisChatBus.class.getName());

    private final StringRedisTemplate redis;
    private final RedisMessageListenerContainer container;
    private final Map<String, Set<Consumer<String>>> listeners = new ConcurrentHashMap<>();
    private final Object lock = new Object();
    private final MessageListener listener = this::onMessage;

    public RedisChatBus(StringRedisTemplate redis) {
        this.redis = redis;
        this.container = new RedisMessageListenerContainer();
        this.container.setConnectionFactory(redis.getConnectionFactory());
        this.container.afterPropertiesSet();
    }

    @Override
    public void publish(long orderId, String frameJson) {
        try {
            redis.convertAndSend(channelOf(orderId), frameJson);
        } catch (RuntimeException ex) {
            LOGGER.log(Level.WARNING, "chat publish failed for order {0}: {1}",
                    orderId, ex.getMessage());
        }
    }

    @Override
    public Runnable join(long orderId, Consumer<String> listener) {
        String channel = channelOf(orderId);
        Set<Consumer<String>> set = listeners.computeIfAbsent(
                channel, name -> ConcurrentHashMap.newKeySet());
        synchronized (lock) {
            boolean first = set.isEmpty();
            set.add(listener);
            if (first) {
                container.addMessageListener(this.listener, ChannelTopic.of(channel));
            }
        }
        return () -> {
            synchronized (lock) {
                set.remove(listener);
                if (set.isEmpty()) {
                    listeners.remove(channel, set);
                    container.removeMessageListener(this.listener, ChannelTopic.of(channel));
                }
            }
        };
    }

    private void onMessage(Message message, byte[] pattern) {
        String channel = new String(message.getChannel(), StandardCharsets.UTF_8);
        String frameJson = new String(message.getBody(), StandardCharsets.UTF_8);
        for (Consumer<String> one : listeners.getOrDefault(channel, Set.of())) {
            try {
                one.accept(frameJson);
            } catch (RuntimeException ex) {
                LOGGER.log(Level.WARNING, "chat listener failed on {0}: {1}",
                        channel, ex.getMessage());
            }
        }
    }

    @jakarta.annotation.PreDestroy
    public void close() {
        container.destroy();
    }

    private static String channelOf(long orderId) {
        return "chat:" + orderId;
    }
}
```

And the in-memory twin — the same subscribe-on-first bookkeeping over plain sets, which is what a Redis-less single server and every test run:

```java
package com.mamaput.mamaput.chat;

import java.util.Map;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.Consumer;

public class InMemoryChatBus implements ChatBus {

    private final Map<Long, Set<Consumer<String>>> listeners = new ConcurrentHashMap<>();

    @Override
    public void publish(long orderId, String frameJson) {
        for (Consumer<String> listener : listeners.getOrDefault(orderId, Set.of())) {
            listener.accept(frameJson);
        }
    }

    @Override
    public Runnable join(long orderId, Consumer<String> listener) {
        Set<Consumer<String>> set = listeners.computeIfAbsent(
                orderId, id -> ConcurrentHashMap.newKeySet());
        set.add(listener);
        return () -> {
            set.remove(listener);
            if (set.isEmpty()) {
                listeners.remove(orderId, set);
            }
        };
    }

    public void close() {
        // Nothing to close: no connections, no threads. Present so one destroy method serves both twins.
    }
}
```

`ChatRooms` from Part 1 is deleted in this change, and `StreamConfig` gains the bus bean by the same presence switch as the kitchen events (limits Redis → `RedisChatBus`, absent → `InMemoryChatBus` with the same boot warning shape). The handler's edits are three, each shown whole:

*joining the bus instead of the room, in `afterConnectionEstablished`:*

```java
        WebSocketSession decorated = new ConcurrentWebSocketSessionDecorator(session, 10_000, 1024 * 1024);
        decoratedById.put(session.getId(), decorated);
        aliveById.put(session.getId(), true);
        Runnable leave = bus.join(orderId, frameJson -> deliver(decorated, frameJson));
        leaveById.put(session.getId(), leave);
```

(The decorator's buffer ceiling rises from Part 1's 256 KiB to 1 MiB in this same edit, and the reason is Step 3: the deliver policy's close threshold is 1 MiB, and the decorator must not trip its own overflow just below the policy's line — one ceiling, owned by `deliver`, with the decorator as backstop at the same height. Part 1's 256 KiB was the sizing before the policy existed.)

*publishing after storing, in `handleTextMessage` (the local room send is gone — everything goes through the bus, even on the same server, so there is exactly one delivery path and a message cannot arrive twice or be skipped on the sender's side):*

```java
        sendFrame(decorated, new ServerMessage.Ack("ack", send.clientId(), stored.seq()));
        if (result instanceof ChatRepository.StoreResult.Stored) {
            bus.publish(orderId, frameJson(ServerMessage.Message.of(stored)));
        }
```

*leaving on every close path, in `cleanup`:*

```java
    private void cleanup(WebSocketSession session) {
        WebSocketSession decorated = decoratedById.remove(session.getId());
        aliveById.remove(session.getId());
        Runnable leave = leaveById.remove(session.getId());
        if (leave != null) {
            leave.run();
        }
        if (decorated != null) {
            sockets.release((Long) session.getAttributes().get("userId"));
        }
    }
```

(The `leaveById` and `sockets` fields join the handler's constructor in this change; the heartbeat sweep now iterates `decoratedById.values()` — the handler's own registry — instead of a rooms class that no longer exists.)

Read the ordering rule once more, because everything in Step 2 hangs on it: **store first, publish second**. A failed publish loses the live copy only; the message is in Postgres, numbered, and the gap logic fetches it. (No sticky sessions are needed, answering the load-balancer question from Part 1's family: a socket lives on one server for its whole life anyway, and on reconnect it may land anywhere — messages in Postgres, delivery through Redis, tickets in the limits Redis. Nothing chat-shaped lives in one server's memory except the sockets themselves.)

## Worked example 1: two servers, one chat, counted
<!-- bite: 2c531e34-8511-480c-ae51-4db1da2f3c04 -->

Server 1 holds sockets for orders 42 and 43. Server 2 holds sockets for 42 and 44. Tunde, on server 2, stores message 11 in order 42 and publishes it.

| Server | Subscribed channels | Receives seq 11? |
|---|---|---|
| Server 1 | `chat:42`, `chat:43` | yes — Ada's socket is in its 42 set |
| Server 2 | `chat:42`, `chat:44` | yes — its own listeners (Tunde's other devices, and the sender's server through the one path) |

`chat:43` traffic never reaches server 2 and `chat:44` never reaches server 1: the fleet's subscription count grows with *open chats*, not with messages, and each server hears only the conversations it is serving.

## Seeing two servers share a chat
<!-- bite: 4ed03b7b-31b9-4961-b28c-a11a07770f15 -->

Tunde on server 2, Ada on server 1.

![Two servers one chat: server 2 stores the message in Postgres then publishes it on the Redis channel for order 42; server 1 subscribed to that channel when its first order 42 socket joined and passes the message to its sockets, and the last socket leaving unsubscribes.](../../../images/sb9-chat-bus.svg)

## Step 2: noticing a gap — sequence numbers were the plan all along
<!-- bite: bddcaef8-f732-45f7-ad21-c750764b072b -->

Messages can still go missing on the way to a phone: a publish that failed, a moment when Redis restarted and a server was briefly unsubscribed, or a phone whose connection dropped and came back. Each message carries its seq, so the phone can tell — this client-side rule is a sketch in JavaScript (the phone is not this subject's code to ship, but the contract is):

```js
// on the phone: last = highest seq shown. For every incoming "message" frame:
if (frame.seq <= last) { /* a repeat: ignore it */ }
else if (frame.seq === last + 1) { show(frame); last = frame.seq; }
else { hold(frame); send({ type: "history", after: last }); }
```

On reconnect the same number rides the URL (`/chat?ticket=...&after=9`), which Part 1's handler already honours with a history page from Postgres. None of this is new server code beyond Part 1 — the numbers were the plan all along; this lesson just spends them.

## Worked example 2: the gap, filled in order
<!-- bite: f79e8a26-96c4-4d83-bffe-9804c647e923 -->

The phone has shown up to 9. It receives 12, then (from its own `history` answer, and the held frame resolving) 10, then 11, then 11 again.

| Arrival | `last` before | Decision | Shown after |
|---|---|---|---|
| 12 | 9 | 12 > 10: **hold**, ask `history after=9` | 9 |
| 10 | 9 | 10 = 9 + 1: show | 10 |
| 11 | 10 | 11 = 10 + 1: show, then show held 12 | 12 |
| 11 (repeat) | 12 | 11 ≤ 12: ignore | 12 |

## Seeing a gap filled
<!-- bite: 6aeddabb-35f4-4c2a-aec0-c64d1e87c2a2 -->

Tunde's phone, after a moment without signal.

![A gap filled: the phone has shown up to message 9 when message 12 arrives, so it holds 12 and asks for history after 9; 10 and 11 come back from Postgres and are shown in order followed by the held 12, and a repeat of 11 later is ignored.](../../../images/sb9-gap-fill.svg)

## Step 3: a phone that stops reading — deliver decides, in three levels
<!-- bite: f343610c-8d18-4d23-9238-3fa2c2553f4a -->

`sendMessage` never waits for the far end. If the phone isn't reading, frames join that socket's buffer in our memory. Chat messages are small, but a server with 2,000 sockets, a few of them stuck, runs out of memory slowly enough that nobody notices until it falls over.

Chat messages aren't the worry; something chattier is. Ada's app shows "Tunde is typing…", which means typing frames, several a second, relayed but never stored. The protocol gains the kind — a `Typing` record joins `ClientMessage`'s permits and the `parse` switch gains its case, a `Typing` frame joins `ServerMessage`'s permits — in the two small edits below:

```java
    record Typing(String type) implements ClientMessage {
    }
```

(in `ClientMessage`, its `parse` switch gaining `case "typing" -> objectMapper.treeToValue(node, Typing.class);` beside the existing cases — the sealed permits list and the switch are one edit, or neither compiles against the other's intent; and in `ServerMessage`:)

```java
    record Typing(String type, long senderId) implements ServerMessage {
    }
```

The handler relays it through the bus without touching the repository, and **every** send — direct or bus-delivered — goes through one function whose decision is a pure, testable function of the buffered bytes:

```java
package com.mamaput.mamaput.chat;

public final class Deliver {

    public enum Action {
        SEND, DROP, CLOSE
    }

    /** Typing updates are dropped past this many buffered bytes: stale typing is worthless. */
    public static final int DROP_TYPING_AT = 64 * 1024;

    /** Past this many buffered bytes the phone is not reading: close, it will catch up from Postgres. */
    public static final int CLOSE_AT = 1024 * 1024;

    private Deliver() {
    }

    public static Action decide(int bufferedBytes, boolean typing) {
        if (bufferedBytes > CLOSE_AT) {
            return Action.CLOSE;
        }
        if (typing && bufferedBytes > DROP_TYPING_AT) {
            return Action.DROP;
        }
        return Action.SEND;
    }
}
```

and its one caller in the handler (the frame's `type` is read to classify typing, since bus frames arrive as finished text):

```java
    private void deliver(WebSocketSession decorated, String frameJson) {
        boolean typing = isTyping(frameJson);
        int buffered = ((ConcurrentWebSocketSessionDecorator) decorated).getBufferSize();
        switch (Deliver.decide(buffered, typing)) {
            case DROP -> {
                // Stale typing for a phone that is already behind: simply not sent.
            }
            case CLOSE -> closeQuietly(decorated, CloseStatus.SERVER_OVERLOAD);
            case SEND -> {
                try {
                    decorated.sendMessage(new TextMessage(frameJson));
                } catch (SessionLimitExceededException ex) {
                    // The decorator's own ceiling tripped first: same verdict, same close.
                    closeQuietly(decorated, CloseStatus.SERVER_OVERLOAD);
                } catch (Exception ex) {
                    LOGGER.log(Level.WARNING, "chat deliver failed: {0}", ex.getMessage());
                }
            }
        }
    }
```

(`isTyping` parses the frame's `type` field with the injected `ObjectMapper`, defaulting to "not typing" on any parse failure — a misread frame must never be *more* droppable than it is; the failure direction is to send. `closeQuietly` gains the status parameter Part 1's version lacked. And `SessionLimitExceededException` (`org.springframework.web.socket.handler.SessionLimitExceededException`, joining the handler's imports) is the decorator's buffer-overflow signal: the policy and the backstop can race to the same 1 MiB line, and either winner closes with 1013.)

Three levels, cheapest first:

1. **Drop what doesn't matter.** A typing indicator from a minute ago is useless. Skip it once the buffer backs up past 64 KiB.
2. **Keep what does.** Stored chat messages are always sent (the frame type distinguishes them), until the hard limit.
3. **Close at the hard limit.** `1013` ("try again later") tells a well-behaved app to reconnect; it returns with `after=last` and catches up from Postgres — cheaper and safer than our memory holding its backlog. Closing feels harsh until you price the alternative: one stuck phone holding a megabyte, then ten, then a hundred, until the server dies and *every* chat on it drops. Closing one slow phone protects all the others, and because messages live in Postgres, the closed phone loses nothing.

## Worked example 3: one stuck phone, counted to the byte
<!-- bite: 1795e0b1-dff3-46aa-ab89-900d5f6e9c2d -->

A phone stops reading while the server relays typing updates at 10 a second, 200 bytes each, and (for the counting exercise) the drop rule is off.

| Question | Working | Answer |
|---|---|---|
| Buffer growth | 10 × 200 bytes/s | **2,000 bytes/s** |
| Typing dropped from | 65,536 / 2,000 | **≈ 33 s** (32.768 s) |
| Socket closed at | 1,048,576 / 2,000 | **≈ 524 s** (524.288 s, about 8.7 minutes) → `1013` |

With the drop rule *on* (the real configuration), typing stops at ~33 s and only real messages — a few hundred bytes per actual chat message — continue toward the ceiling, which a merely-slow phone may never reach. The close exists for the phone that has stopped reading entirely.

## Seeing backpressure
<!-- bite: 27e768d6-6bd2-43d2-8fa8-35e22388fdcc -->

One phone that stopped reading, while typing updates keep coming.

![Backpressure on one stuck phone: typing updates grow its buffer by 2000 bytes a second; typing is dropped once 65536 bytes wait, at about 33 seconds; with the drop off the socket is closed with 1013 at 1048576 bytes after about 524 seconds, and the phone catches up from Postgres on reconnect.](../../../images/sb9-slow-phone.svg)

## Step 4: a phone that sends too fast — Security 1's bucket, per connection
<!-- bite: 64526ae3-8875-4032-ad9a-5a60362c1328 -->

The other direction needs limits too, and the HTTP rate-limit filter never sees frames. Per connection, the right scope is the connection itself — one socket lives on one server, so a shared Redis bucket would buy nothing; this is the one place the *in-memory* bucket is the correct store, argued aloud against Caching 2's shared one. And the bucket class is reused, not rewritten: Security 1's `TokenBucket(capacity, windowSeconds, clock)` with capacity 10 over a 2-second window is exactly "10 burst, 5 a second" (10 tokens per 2 seconds refills 5 per second), the injected `Clock` making it testable without sleeping:

```java
    // in ChatHandler.handleTextMessage, after a frame parses, before it is processed:
        TokenBucket bucket = buckets.computeIfAbsent(session.getId(),
                id -> new TokenBucket(10, 2, clock));
        if (!bucket.take().allowed()) {
            int refusals = refusalCounts.computeIfAbsent(session.getId(), id -> new AtomicInteger())
                    .incrementAndGet();
            if (refusals >= 20) {
                decorated.close(CloseStatus.POLICY_VIOLATION);
            } else {
                sendFrame(decorated, new ServerMessage.ErrorFrame(
                        "error", "slow-down", "You are sending too fast. Slow down a little."));
            }
            return;
        }
        refusalCounts.remove(session.getId());            // a delivered message resets the streak
```

(`buckets` and `refusalCounts` are handler fields, entries removed in `cleanup` beside the liveness entry; `Clock` joins the constructor. Twenty *consecutive* refusals close with `1008`: a burst of paste gets a `slow-down` to recover from, a flood gets ended.) This is Caching 2's continuous refill winning its own argument in a new place: the sibling subjects' fixed-window chat buckets would let 10 messages through at a window's end and 10 more at the next window's start — 20 inside two seconds. Continuous refill admits a smooth 10-burst then 5-a-second, forever, with no window edge to surf.

Two more counts guard the front door. Sockets per user, reserved at handshake and released at close (the registry is a tiny component both the interceptor and the handler hold):

```java
package com.mamaput.mamaput.chat;

import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.atomic.AtomicInteger;
import org.springframework.stereotype.Component;

@Component
public class ChatSockets {

    private static final int PER_USER_LIMIT = 5;

    private final ConcurrentHashMap<Long, AtomicInteger> byUser = new ConcurrentHashMap<>();
    private final AtomicInteger total = new AtomicInteger();

    /** Reserves one of this user's socket slots. False means the limit is already held. */
    public synchronized boolean reserve(long userId) {
        AtomicInteger held = byUser.computeIfAbsent(userId, id -> new AtomicInteger());
        if (held.get() >= PER_USER_LIMIT) {
            return false;
        }
        held.incrementAndGet();
        total.incrementAndGet();
        return true;
    }

    public synchronized void release(long userId) {
        AtomicInteger held = byUser.get(userId);
        if (held == null) {
            return;
        }
        if (held.decrementAndGet() == 0) {
            byUser.remove(userId, held);
        }
        total.decrementAndGet();
    }

    /** Every open chat socket on this server: the line that must never only go up. */
    public int total() {
        return total.get();
    }
}
```

The interceptor's gain, after the ticket checks pass and before it returns `true`:

```java
        if (!sockets.reserve(userId)) {
            response.setStatusCode(HttpStatus.TOO_MANY_REQUESTS);
            return false;
        }
```

One person rarely needs five live sockets (phone, tablet, two browser tabs, spare); a script opening thousands is refused at the upgrade with `429`, and `total()` is the number observability graphs. The reservation's leak path is named honestly: it is released in the handler's `cleanup`, which runs from `afterConnectionClosed` — a handshake that succeeds but whose client vanishes before establishment still ends in that callback in the container model, and if a container ever skipped it, the count would stick at the limit for that user; the release-on-close discipline plus the heartbeat sweep (which closes the socket and so triggers the callback) is the belt and braces, stated rather than assumed.

## Step 5: closing politely on a deploy — 1001, then jittered returns
<!-- bite: 71ad5b1b-7011-4ce6-b694-6c91b11bee22 -->

When a server stops, its sockets would otherwise just break. Close them on purpose, with `1001` ("going away"), so apps know to reconnect — to another server:

```java
    @PreDestroy
    public void closeAll() {
        for (WebSocketSession decorated : decoratedById.values()) {
            closeQuietly(decorated, CloseStatus.GOING_AWAY);
        }
    }
```

(in `ChatHandler`; bean destruction at context close runs it, beside the kitchen streams' `closeAll` from Real-time Updates 1 — the two polite-shutdown halves of one deploy.)

Now picture 3,000 phones going away at once. If every app reconnects immediately, 3,000 ticket requests and upgrades hit the remaining servers in the same second. So the app waits before reconnecting, doubling after each failure, with **jitter** (client sketch, the contract this server assumes):

```js
// in the app: the wait before reconnect attempt n (0, 1, 2, ...)
const wait = Math.min(30_000, 1000 * 2 ** n) * (0.5 + Math.random() / 2);
```

Attempt 0 waits 500–1,000 ms, attempt 1 waits 1–2 s, attempt 2 waits 2–4 s, capped at 15–30 s by attempt 5. The 3,000 reconnects spread across the 500 ms window (about 600 phones per 100 ms slice) instead of landing as one spike — Worked problems count it. Jitter is the reconnect twin of the heartbeat: both exist because thousands of clients doing the same reasonable thing at the same instant is a denial-of-service attack on yourself.

No new route and no migration are derived in this lesson, argued in one breath each: the bus, buckets and registries are connection state, not API surface, so the pin stays where WebSockets 1 left it (**58**); and messages already live in Postgres from V019 — Redis channels are ephemeral by design, so there is no table that could hold them honestly.

## Step 6: testing
<!-- bite: 98f0b699-e67d-45bb-8202-e2783d92079c -->

1. **Deliver's decision**, pure: `decide(70_000, true)` is `DROP`, `decide(70_000, false)` is `SEND`, `decide(1_100_000, false)` is `CLOSE`, `decide(1_100_000, true)` is still `CLOSE` (close outranks drop).
2. **The bucket**, with a fake clock: 10 pass at once, the 11th refused, one more passes 200 ms later; 20 consecutive refusals close the socket.
3. **The bus twins**: the in-memory bus delivers per-order only and unsubscribes on last leave; the Redis twin's subscribe-on-first is exercised against the scratch Redis in the live list, its fan-out logic by the same fake-seam test as the kitchen bus.
4. **Two servers, one chat** (the integration shape): two handler instances over one `InMemoryChatBus` standing in for Redis, Ada on one, Tunde on the other; Tunde's stored message reaches Ada with the right seq — the test that would have caught the local-only send.
5. **Shutdown**: `closeAll()` over fake sessions records `1001` closes for all, and `ChatSockets.total()` returns to 0 after cleanups.

## The Java in this lesson
<!-- bite: bce409a6-899c-4ab6-8144-650104a00101 -->

1. **`container.addMessageListener` / `removeMessageListener` at runtime**: The kitchen container subscribed once at construction; the chat container's channel set is *data*, driven by joins and leaves. The listener instance is a field (`this.listener`) because removal matches by identity — a fresh lambda per call would subscribe forever and remove nothing.
2. **`ConcurrentHashMap.newKeySet()` listener sets with a synchronized join/leave**: The first-in/last-out transitions must be atomic against parallel joins, or two racing first-joins subscribe twice and one unsubscribe strands a channel. The lock guards bookkeeping only; message delivery itself is lock-free.
3. **`Deliver.decide(bufferedBytes, typing)` as a pure static**: The policy is arithmetic over two inputs, so it is tested as arithmetic — the same seam discipline as the backoff function in Payments and Webhooks 3.
4. **`TokenBucket(10, 2, clock)` reused**: Continuous refill, injected clock, synchronized take — Security 1's class carries the chat limit with no new code, and the window spelling (capacity 10 per 2 s) is the refill rate stated as the class's own vocabulary.
5. **`CloseStatus.SERVER_OVERLOAD` (1013) and `GOING_AWAY` (1001)**: Named constants for the two polite closes; the client branches on the code, so the *choice* of code is protocol, not decoration.
6. **`@PreDestroy closeAll()` on the handler bean**: Context close destroys beans while the process is still alive to send frames — which is the entire point: a socket closed by an OS teardown sends nothing, and a `1001` close frame is the one polite message a deploying server can still deliver.

## Your project so far
<!-- bite: c2208a11-dbd2-4201-838e-9deb3ff3a5c9 -->

```text
mama-put/
└── src/main/java/com/mamaput/mamaput/
    ├── kitchen/
    │   └── StreamConfig.java           ← + chatBus bean (same presence switch)
    └── chat/
        ├── ChatBus.java                ← NEW: publish/join door per order
        ├── RedisChatBus.java           ← NEW: container channels, subscribe-first/unsub-last
        ├── InMemoryChatBus.java        ← NEW: plain-set twin (tests, Redis-less runs)
        ├── ChatRooms.java              ← DELETED (the bus does its job)
        ├── Deliver.java                ← NEW: SEND/DROP/CLOSE over buffered bytes
        ├── ChatSockets.java            ← NEW: 5-per-user reservations, server total
        ├── ChatHandshakeInterceptor.java ← + reserve or 429, after the ticket checks
        ├── ChatHandler.java            ← bus join/publish, deliver(), bucket, typing, closeAll
        ├── ClientMessage.java          ← + Typing record (relayed, never stored)
        └── ServerMessage.java          ← + Typing frame (sender id, no body)
```

Only the new and changed files are shown.

## Common pitfalls
<!-- bite: 6ecd3a19-dfc8-4a62-8465-60f82795082f -->

1. **Delivering locally and through Redis.** The sender's server sends the message twice. Pick one path — store, then publish; every server, the sender's included, delivers from the bus.
2. **Treating Redis pub/sub as storage.** It keeps nothing. Store first, publish second, and let sequence numbers find the gaps from Postgres.
3. **Sending without looking at the buffer.** One stuck phone can slowly use up the server's memory. `deliver` decides on every frame; typing drops, chat closes at the ceiling.
4. **Relying on the HTTP rate limiter.** It never sees frames. The per-connection bucket is the limit that exists where the messages are.
5. **Unsubscribing eagerly or never.** Subscribe on first join and unsubscribe on last leave: eagerly strands a live chat, never leaks a subscription (and its deliveries) per departed order forever.
6. **Reconnect storms on deploy.** A thousand phones retrying at the same instant is a self-inflicted outage. Close with `1001`, and require jittered backoff on the client.

## Check your understanding
<!-- bite: ae1566d7-9d48-4488-8556-761e105d1100 -->

Try each one before you open the answer.

1. <!-- q: open id="bf7c979c" -->
   Server 1 has sockets for orders 42 and 43. Server 2 has sockets for 42 and 44. Which `chat:` channels is each subscribed to? When Tunde, on server 2, sends in order 42, which servers receive it from Redis?

   <details><summary>Answer</summary>

   Server 1: `chat:42` and `chat:43`. Server 2: `chat:42` and `chat:44`. A publish on `chat:42` reaches both servers, each passing it to its own order-42 sockets — including server 2's, which is how Tunde's own other devices hear it.

   </details>

2. <!-- q: mcq id="21093b28" -->
   Server 2 stores Tunde's message as number 11, then the publish to Redis fails. What happens to the message?

   - [x] It's in Postgres; Ada's phone fetches it when it notices a gap or reconnects
   - [ ] It's lost, because pub/sub keeps nothing
   - [ ] Redis keeps it until the publish works
   - [ ] Tunde's phone sends it again with a new number

   <details><summary>Answer</summary>

   It was stored before publishing, so it is safe. When message 12 reaches Ada, her phone sees the gap after 10 and asks for history; her next reconnect with `after=10` also brings it. Pub/sub forgetting is designed-for, not fatal.

   </details>

3. <!-- q: open id="85f54820" -->
   A phone has shown up to message 9. It receives 12, then 10, then 11, then 11 again. What does it show, and when?

   <details><summary>Answer</summary>

   On 12 it shows nothing yet: holds 12, asks for history after 9. On 10 it shows 10. On 11 it shows 11, then the held 12. The second 11 is ≤ last (12), so ignored.

   </details>

4. <!-- q: open id="8cfa69e4" -->
   A phone stops reading while the server sends it 10 typing updates a second at 200 bytes each. How long until its buffer passes 1 MiB (1,048,576 bytes), and what does the server do then — with this lesson's drop rule on?

   <details><summary>Answer</summary>

   Growth is 2,000 bytes/s, so 1,048,576 / 2,000 ≈ 524 s *if typing kept flowing*. With the drop rule on, typing stops being sent at 65,536 bytes (≈ 33 s); only real chat messages continue. If those also pile past 1 MiB, `deliver` closes the socket with 1013 and the phone catches up from Postgres on reconnect.

   </details>

5. <!-- q: mcq id="718f1b06" -->
   Does the load balancer need sticky sessions for the chat?

   - [x] No: a socket stays on one server anyway, and a reconnect can land anywhere because messages live in Postgres and travel through Redis
   - [ ] Yes, or messages would go to the wrong server
   - [ ] Yes, because tickets only work on the server that minted them
   - [ ] No, because WebSockets don't go through load balancers

   <details><summary>Answer</summary>

   No. One connection never moves between servers. No chat state lives in a server's memory: tickets in Redis, messages in Postgres, delivery through per-chat channels.

   </details>

6. <!-- q: open id="48986bcf" -->
   Why does the app add jitter to its reconnect wait, instead of waiting exactly 1, 2, 4, 8 seconds?

   <details><summary>Answer</summary>

   When a server restarts, all its phones disconnect at the same moment. With fixed waits they would all reconnect at the same moments too, in waves. Random scaling (50–100% of each step) spreads the same retries across a window.

   </details>

## Check your understanding: worked problems
<!-- bite: 9b969fe3-c0ce-4121-82e8-9a154da31dc6 -->

Work each one before you open the answer. Fresh numbers; the method is the lesson's.

1. <!-- q: exact id="903cd7fd" answer="350" -->
   A stuck phone's buffer grows at 20 typing updates a second, 150 bytes each, with the drop rule off. After how many whole seconds does it first reach 1 MiB (1,048,576 bytes)?

   <details><summary>Answer</summary>

   Growth: 20 × 150 = 3,000 bytes/s. 1,048,576 / 3,000 = 349.5..., so at whole seconds it first reaches the ceiling at **350 s**, where `deliver` closes it with 1013.

   </details>

2. <!-- q: exact id="adbcc5fd" answer="200" -->
   The chat bucket holds 10 tokens and refills 5 a second. A client sends 11 frames at t = 0; the 11th is refused. How many milliseconds until one token is available again?

   <details><summary>Answer</summary>

   Refill rate 5/s means one token every 1/5 s = **200 ms**. At t = 200 ms the bucket holds exactly 1.0 and the next frame passes.

   </details>

3. <!-- q: open id="83ef527e" -->
   A phone's `last` is 20. It receives 23, then 21, then 22, then 22 again (a bus redelivery). Walk its decisions and its final shown sequence.

   <details><summary>Answer</summary>

   23 > 21: hold 23, ask `history after=20`. 21 = 20 + 1: show 21. 22 = 21 + 1: show 22, then show the held 23. Second 22 ≤ 23: ignore. Final shown: **21, 22, 23**, each once, in order.

   </details>

4. <!-- q: exact id="77670364" answer="2000" -->
   4,000 phones reconnect after a deploy with attempt-0 wait uniform between 500 and 1,000 ms. How many reconnects fall in the first 250 ms of that window, in expectation?

   <details><summary>Answer</summary>

   The window is 500 ms wide; its first 250 ms is half of it. 4,000 × 250/500 = **2,000** — spread, instead of all 4,000 arriving at the same instant a fixed 1-second wait would cause.

   </details>

## Practice
<!-- bite: fa7fb8eb-30e3-4a48-a364-30517b71b826 -->

1. Replace the room fan-out with the bus (both twins), publish-after-store, and the `Deliver` policy with typing relayed but never stored.
2. Add the per-connection bucket, the socket registry with its `429`, and `closeAll`.
3. Run two copies of the app (different ports, same `.env`, limits Redis running) and put Ada on one, Tunde on the other; paste 30 messages at once from one client.

**Done when** a message sent to the copy on port B appears on port A; stopping Redis for a few seconds mid-conversation then sending again produces a visible gap that fills from Postgres; the paste gets `slow-down` after the 10th frame and a flood closes with `1008`; and stopping one copy closes its sockets with `1001` while the other copy's chat is untouched.

## Tradeoffs and limits
<!-- bite: 0b5d3623-ce03-4846-9154-1408ef6aa99f -->

- **Per-chat channels scale subscriptions with open chats.** A server serving 10,000 distinct open orders holds 10,000 channel subscriptions on its one container connection. Redis handles that comfortably; the pattern's ceiling is pattern-matching and presence fan-out at fleet scale, named here so the shape's limit is known before it is found.
- **Typing is trusted to be droppable.** `deliver` classifies by frame type; a future "important ephemeral" frame kind must opt out of dropping explicitly, which is why the type check is centralised instead of per-call-site.
- **The bucket is per-connection, not per-user.** Two sockets from one phone each get 10 bursts; the per-user socket cap (5) bounds the multiplier. Per-user message limits would need the shared store — deliberately not bought for a limit this shape satisfies.
- **`getBufferSize` is the policy's eyes.** The whole drop/close ladder reads the decorator's buffered-bytes figure; if a container's accounting lagged reality, the thresholds would lag with it — the decorator's own overflow exception is the backstop, and both are on the live-check list.

## Before moving on
<!-- bite: 681e5e4e-66ca-4734-ba96-e9b532b2bc4d -->

The chat now works across any number of servers, recovers from every kind of gap, and protects the server from phones that are slow, stuck or too eager.

That's the end of the real-time arc. Mama Put API is a full product over one style of API, REST — plus its streams and sockets. But not every client wants REST. The new phone app team says: "the order screen needs the order, its dish, the dish's photo and the customer's last three orders, and that's four REST calls on a slow network". They want to ask for exactly what they need, in one request. That's GraphQL, and it starts the next part: other ways to talk.

**Next:** [[backend/frameworks/spring-boot/06-other-ways-to-talk/054-graphql-1|GraphQL 1]]. The same menu and orders as a GraphQL schema, served from the same app by the same services.

## Related
<!-- bite: 815b954c-44c0-4903-9d2b-3a98fb7bdfb9 -->

- [[backend/02-networking-and-protocols/14-real-time-5/index|Real-time 5: Scaling WebSockets Across Servers]]: the broken broadcast and the bus, in the core
- [[backend/02-networking-and-protocols/13-real-time-4/index|Real-time 4: Keeping Connections Alive]]: reconnecting with backoff and jitter, and catching up
- [[backend/frameworks/spring-boot/05-what-real-products-need/052-websockets-1|Previous: WebSockets 1]]

## About this lesson
<!-- bite: 786a130d-92d5-47e7-8f69-850997b1e021 -->

- **Not run yet:** Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order. The Express version is [[backend/frameworks/express/05-what-real-products-need/051-websockets-2|WebSockets 2: Many Servers, Slow Phones and Missed Messages]]. Written from that lesson in Spring idiom (per-chat channels on a `RedisMessageListenerContainer` with runtime add/remove and a field-held listener identity, where Express hand-managed subscribe-on-first over two ioredis connections; backpressure as a pure `Deliver.decide` over the `ConcurrentWebSocketSessionDecorator`'s buffered bytes with its overflow exception as backstop, replacing `ws.bufferedAmount` reads; the per-connection limit reusing Security 1's continuous `TokenBucket` class instead of the siblings' fixed-window bucket, and staying in-memory because a socket's scope is one server; polite shutdown as `@PreDestroy` closing with `CloseStatus.GOING_AWAY`), against the post-WebSockets-1 state (pin stays 58 = 15 public + 10 login + 33 permission — no new route; no migration — channels are ephemeral and messages already live in V019's tables), and not run as a whole. Every class printed here was compiled while writing against hand-written Spring stubs with the local Java 21, and the bus subscription sets, gap walk (9 → 10, 11, held 12), buffer arithmetic (2,000 bytes/s; drop at ≈33 s, close at ≈524 s), bucket timing (11th refused, token at +200 ms) and reconnect spread (600 of 3,000 phones per 100 ms) were modelled in the batch diagram script (`scripts/diagrams/spring_batch9.py`, asserted before drawing) with the pure `Deliver` and bucket logic exercised in the scratch harness — but no Maven resolution, no Redis round trip, no two-server socket exchange and no HTTP answer was observed, there being no Spring jars locally and no network installs; `ConcurrentWebSocketSessionDecorator.getBufferSize()` existence/meaning, container runtime listener add/remove, `SessionLimitExceededException` trigger point, and `@PreDestroy` ordering against connector stop head this batch's live-check list (LIVE 166). Lessons pin `postgres:17` and `redis:7`; the subscribe/publish shapes were exercised on a labelled scratch `redis:7-alpine` where noted in the live list.
- **Level:** Advanced. Lesson 53, part 2 of 2 on WebSockets, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers a Redis channel per chat with subscribe-on-first and unsubscribe-on-last, publishing after storing, why no sticky sessions are needed, gap detection by message number, backpressure with buffered-bytes policies, per-connection token buckets and socket limits, close codes, and reconnecting with backoff and jitter.
