---
id: 190d7f70-1ea2-4255-be29-d28f9bf057b9
---

# WebSockets 2: Many Servers, Slow Phones and Missed Messages

**Backpressure is what happens when the producer can generate frames faster than the consumer can read them: the difference accumulates somewhere, and you choose where — a bounded queue with explicit drops and closes, or unbounded memory until the server dies.**

## Before you start
<!-- bite: 0bda00f8-f9be-4576-b071-1ef8847b93db -->

You should have the flask-sock chat from [[backend/frameworks/flask/05-what-real-products-need/050-websockets-1|WebSockets 1: A Chat Between Ada and Her Rider]], and Redis pub/sub from Real-time Updates 2.

After this lesson you will be able to:

1. Carry chat messages between servers on one Redis channel per chat, subscribing on first join and publishing after store.
2. Fill gaps by sequence number on reconnect and mid-conversation, from Postgres truth.
3. Bound every socket: counted pending bytes with typing-drop and 1013 close, a per-connection send bucket on the injected clock, per-user caps, and 1001 close-all at shutdown — with reconnect jitter on the client.

## What backpressure is
<!-- bite: 1c2fc003-0279-4e71-9f21-6dc2973bcc80 -->

Part 1's chat works on one server. Put two web copies behind a load balancer and Tunde's message lands where Ada isn't; let a phone stop reading and frames pile up in memory; let a deploy restart and 3,000 sockets drop at once. So how do chats cross servers, gaps get filled, and slow or flooding phones get bounded? Socket sends in a threaded model make the choice yours alone: the library returns `send()` happily while bytes wait in buffers nobody reports. This subject therefore counts its own pending bytes.

This is part 2 of 2. The chat bus, gap-fill, bounded writers, send limits, polite closing, and testing with real sockets.

## Where we stopped
<!-- bite: b4efc3bf-263b-4fb3-8ec9-b8b45f19de3d -->

Part 1 ended with Tunde's "I'm outside" reaching Ada because both sockets happened to share a process, a room, and a writer. Scale that to the deployment Mama actually runs — two or three web copies behind a balancer — and most chats never deliver: each server only knows its own sockets, exactly the Real-time Updates 2 problem, now bidirectional.

## Terms used in this lesson
<!-- bite: 54f4ef4a-4e7a-48e2-972c-c08c4747843e -->

1. **Chat channel**: This is the Redis pub/sub channel `chat:<order_id>` carrying one chat's stored messages between servers.
2. **Gap**: This is a missing sequence range at a phone (`last=9`, a `12` arrives; `10` and `11` are somewhere else). The number makes gaps detectable, and `history(after)` makes them fillable.
3. **Pending bytes**: This is our own count of frames handed to a socket's writer queue but not yet sent, incremented on enqueue and decremented by the pump after each send, under a lock. It is this subject's `bufferedAmount`.
4. **1001 / 1013**: These are the close codes with jobs: `1001` "going away" for server shutdown, `1013` "try again later" for a socket too slow to drain.

## Step 1: one channel per chat
<!-- bite: 6cf186c0-8a83-48e5-90f2-d5e5e41f1dd0 -->

`app/chat/chat_bus.py`, on sync redis-py pub/sub — the same shape as Real-time Updates 2's kitchen hub, generalised from one channel to many, with one threaded twist stated below:

```python
import json
import queue
import threading

import redis


class ChatBus:
    """Redis pub/sub, one channel per chat, one subscriber connection per server."""

    def __init__(self, client):
        self._publisher = client
        self._pubsub = client.pubsub()          # one subscribe-only connection per server
        self._listeners: dict[str, set] = {}    # channel -> this server's listeners
        self._lock = threading.Lock()
        self._commands: queue.Queue = queue.Queue()
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def start(self) -> None:
        self._thread = threading.Thread(target=self._pump, daemon=True, name="chat-bus")
        self._thread.start()

    def _pump(self) -> None:
        while not self._stop.is_set():
            while True:
                try:
                    action, channel = self._commands.get_nowait()
                except queue.Empty:
                    break
                if action == "subscribe":
                    self._pubsub.subscribe(channel)
                else:
                    self._pubsub.unsubscribe(channel)
            message = self._pubsub.get_message(ignore_subscribe_messages=True, timeout=0.1)
            if message is None:
                continue
            channel = message["channel"]        # str, because decode_responses=True
            payload = json.loads(message["data"])
            with self._lock:
                listeners = list(self._listeners.get(channel, ()))
            for listener in listeners:
                listener(payload)

    def publish(self, order_id: int, message: dict) -> None:
        try:
            self._publisher.publish(f"chat:{order_id}", json.dumps(message))
        except redis.RedisError as err:
            print(f"chat publish failed (message is stored; gap-fill will fetch it): order {order_id} {err}")

    def join(self, order_id: int, listener):
        channel = f"chat:{order_id}"
        with self._lock:
            listeners = self._listeners.setdefault(channel, set())
            if not listeners:
                self._commands.put(("subscribe", channel))   # first listener on this server
            listeners.add(listener)

        def leave() -> None:
            with self._lock:
                listeners.discard(listener)
                if not listeners:
                    self._listeners.pop(channel, None)
                    self._commands.put(("unsubscribe", channel))   # last one out unsubscribes

        return leave
```

The threaded twist, stated because redis-py forces it: `join`/`leave` are called from handler threads, but subscribing on the pubsub connection while the pump thread is blocked in `get_message` is not safe. So subscribe/unsubscribe requests travel through a **command queue** the pump drains between polls — the pump thread is the only thread that ever touches the subscription, and handler threads only enqueue intentions. The kitchen hub from Real-time Updates 2 never needed this (channels fixed at startup); per-chat channels do.

How the bus works:

1. **Subscribe on the first, unsubscribe on the last.** A server subscribes to `chat:42` when its first socket for order 42 joins, and unsubscribes when the last one leaves. Redis only sends a server the chats it's serving.
2. **Still one subscriber connection per server.** A subscribing Redis connection can hold any number of channels. A thousand open chats are a thousand channels on one connection, not a thousand connections.
3. **Everything goes through Redis, even on the same server.** After `store`, the server doesn't call `rooms.send` itself; it publishes, and every subscribed server, its own included, passes the message to its sockets. One path means a message can't be delivered twice on the sender's server, or skipped on the other. (The part-1 `Rooms` stays as the per-process registry of *writers* per order for counting and close-all; delivery is the bus's job now.)

In `serve_chat`, `rooms.join` becomes `leave = bus.join(order_id, writer.deliver)`, and after a successful `store`:

```python
writer.deliver({"type": "ack", "clientId": parsed.client_id, "seq": result["message"]["seq"]})
if result["kind"] == "stored":
    # Published AFTER storing: a failed publish is covered by gap-fill.
    bus.publish(order_id, {"type": "message", **result["message"]})
```

The message is published **after** it's stored. If the publish fails, the message isn't lost; it's in Postgres, and Step 2's gap check will fetch it. Real-time Updates 1 said the same about the kitchen: the live feed is a convenience on top of the truth.

## Seeing two servers share a chat
<!-- bite: 8802bff0-6183-432a-abca-b65fdf326725 -->

Tunde on server 2, Ada on server 1.

![Ada is connected to server 1 and her rider Tunde to server 2: server 2 stores Tunde's message in Postgres first, then publishes it on the Redis channel chat:42; each server subscribed to chat:42 when its first member of that chat joined (subscribe commands queued to the pump thread) and passes the message to its own socket writers; the sender's own server receives it back through its subscription too](../../../images/fl-chat-bus.svg)

Does the load balancer need **sticky sessions**, always sending Ada to the same server? No. A WebSocket stays on the server it connected to for its whole life anyway. When it reconnects, it can land anywhere, because nothing about the chat lives in one server's memory: messages are in Postgres, and delivery is through Redis. (Verified in scratch with two bus instances on one Redis standing in for two processes — only two real processes prove the deployment claim, and the practice walk below uses them.)

## Step 2: noticing a gap
<!-- bite: b2767415-9e2a-44e7-874a-e70df9713951 -->

Messages can still go missing on the way to a phone: a publish that failed, a moment when Redis restarted and a server was briefly unsubscribed, or a phone whose connection dropped and came back. Each message has a number, so the phone can tell.

The phone keeps `last`, the number of the last message it showed. When a message arrives:

1. **Number ≤ `last`**: a repeat. Ignore it.
2. **Number = `last` + 1**: show it, and add one to `last`.
3. **Number > `last` + 1**: a gap. Hold the message, and send `{ "type": "history", "after": last }`. Part 1's `history` answers with everything after `last`, and the phone shows them in order, then the one it was holding.

The same `after` is used when the phone reconnects: `wss://mamaput.example/chat?ticket=...&after=9`. A rider back from a tunnel gets exactly what he missed, no more.

None of this is new server code. Part 1 already numbered messages and answered `history`. The numbers were the plan all along.

## Seeing a gap filled
<!-- bite: 535e2461-3811-431a-930f-7beb4129032f -->

Tunde's phone, after a moment without signal.

![Tunde's phone has shown up to message 9 when message 12 arrives: 10 and 11 are missing, so it holds 12 and asks for history after 9; 10 and 11 come back from Postgres, and the phone shows 10, 11, 12 in order; a repeat of 11 later is ignored](../../../images/fl-chat-gap.svg)

## Step 3: a phone that stops reading — a bounded queue per socket
<!-- bite: ff3c2a7f-d5c0-4e55-960b-ec45e91a6ef7 -->

`ws.send` never waits — and neither does simple-websocket's: it hands bytes to the socket and returns. If the phone isn't reading, the text waits in buffers, in our memory. The browser's `bufferedAmount` has no server-side twin here; flask-sock exposes nothing to ask. So this subject counts its own: every socket gets a writer with a bounded `queue.Queue` and a pending-byte counter under a lock, and the counter is the buffer gauge (`app/chat/rooms.py`, grown from part 1's locked sender):

```python
import json
import queue
import threading


class SocketWriter:
    """One pump thread per socket; deliver() never blocks the caller."""

    def __init__(self, ws, maxsize: int = 512):
        self._ws = ws
        self._queue: queue.Queue = queue.Queue(maxsize=maxsize)
        self._pending_bytes = 0
        self._lock = threading.Lock()
        self._closed = False
        self._close_code = None
        self._pump_thread = threading.Thread(target=self._pump, daemon=True, name="socket-writer")
        self._pump_thread.start()

    def deliver(self, message: dict) -> None:
        text = json.dumps(message)
        size = len(text.encode())
        with self._lock:
            if self._closed:
                return
            if self._pending_bytes > 1024 * 1024:                 # 1 MiB waiting: this phone isn't reading
                self._closed = True
                self._close_code = 1013
                close_now = True
            elif message.get("type") == "typing" and self._pending_bytes > 64 * 1024:
                return                                            # 64 KB waiting: drop what doesn't matter
            else:
                close_now = False
                try:
                    self._queue.put_nowait(text)
                    self._pending_bytes += size
                except queue.Full:
                    self._closed = True
                    self._close_code = 1013
                    close_now = True
        if close_now:
            self.close(code=1013, reason="too slow")

    def _pump(self) -> None:
        while True:
            try:
                text = self._queue.get(timeout=0.5)
            except queue.Empty:
                with self._lock:
                    if self._closed:
                        return
                continue
            try:
                self._ws.send(text)
            except Exception:
                with self._lock:
                    self._closed = True
                return
            with self._lock:
                self._pending_bytes -= len(text.encode())

    def close(self, code: int = 1000, reason: str = "") -> None:
        with self._lock:
            if self._closed and self._close_code is not None:
                code = self._close_code
            self._closed = True
        try:
            self._ws.close(code, reason)
        except Exception:
            pass
```

Thread-safety of the counting, stated plainly because deliveries now arrive from three directions (handler thread, heartbeat thread, bus pump thread): `_pending_bytes` is only mutated under `self._lock` — incremented under the lock at enqueue, decremented under the lock by the pump after each successful send — and the closed/close-code state rides the same lock. `deliver()` decides drop/queue/close inside the lock and performs the actual `ws.close` outside it, so no thread holds the lock across a socket call. (Verified in scratch with a blocked fake socket: past 1 MiB pending the writer closed `1013`; at ~120 KB pending a typing frame was dropped while a chat frame queued.)

Chat messages aren't the worry; something chattier is. Ada's app shows "Tunde is typing…", which means `{"type": "typing"}` messages (the protocol gains a third variant here, relayed but never stored), several a second. Three levels, from cheap to drastic:

1. **Drop what doesn't matter.** A typing indicator from a minute ago is useless. Skip it once the queue is backing up past 64 KB.
2. **Keep what does.** Chat messages are always queued, until the hard limit.
3. **Close at the hard limit.** `1013` tells a well-behaved app "try again later". It reconnects with `after=last` and gets every stored message from Postgres, which is cheaper and safer than our memory holding them.

Closing feels harsh, but look at the alternative: one stuck phone holding a megabyte, then ten, then a hundred, until the server dies and *every* chat on it drops. Closing one slow phone protects all the others. And because messages live in Postgres, the closed phone loses nothing.

## Seeing backpressure
<!-- bite: 9171761b-e235-468d-9ac8-bee18a357e32 -->

One phone that stopped reading, while typing updates keep coming.

![A phone that stops reading in the threaded model: the server keeps sending 10 small updates a second, 200 bytes each, and they pile up in that socket writer's queue at 10 x 200 = 2,000 bytes a second (counted by our writer under a lock, since the library exposes no bufferedAmount); typing frames are dropped past 64 KiB pending; at the 1 MiB cap, after 1,048,576 / 2,000 = about 524 seconds, the server closes it with 1013 so memory cannot grow without end; the phone reconnects with after=last and catches up from Postgres](../../../images/fl-backpressure.svg)

## Step 4: a phone that sends too fast
<!-- bite: 3cd58ac7-9459-4fc4-b6fc-14566e69e159 -->

The other direction needs limits too, and Security 1's rate limiter doesn't run here (middleware never sees frames). Per connection, a small **token bucket** — batch 5's own `TokenBucket` from `app/shared/rate_limits.py`, with its injected `now` parameter, so it's testable without sleeping:

```python
# in serve_chat, per connection:
bucket = TokenBucket(capacity=10, refill_per_second=5)
...
allowed, _remaining, _retry = bucket.take()
if not allowed:
    refusals += 1
    writer.deliver({"type": "error", "code": "slow-down",
                    "message": "You're sending too fast. Wait a moment."})
    if refusals >= 20:
        writer.close(code=1008, reason="too fast")
        return
    continue
refusals = 0
```

Ten quick messages are fine (a burst of "ok" "ok" "coming"), then five a second. A message with no token gets `{"type": "error", "code": "slow-down"}`; twenty refusals in a row close the socket with `1008` (and any success resets the refusal count). The bucket guards `send` frames; `typing` frames are relayed without storing and ride the same handler loop — a typing flood still costs a publish each, so the bucket check sits *above* the type dispatch in the real handler, covering both senders of noise. (One `TokenBucket` instance per connection: its internal lock makes `take()` safe from the handler thread alone — no cross-thread sharing to reason about.)

Two more counts, each a locked dict/set that goes up on connect and down on close (`SocketRegistry` in `rooms.py`):

1. **Sockets per user**: at most 5. One person rarely needs more, and a script opening thousands is refused at handler entry (before history, so a rejected socket — there is no honest HTTP 429 to send from inside a socket handler).
2. **Sockets per server**: a number [[backend/frameworks/flask/08-production/076-observability-2|Observability 2]] graphs. A line that only goes up is a leak.

## Step 5: closing politely on a deploy
<!-- bite: 1d4d858e-481a-4ded-98dc-876db1e5b857 -->

When a server stops, its sockets would otherwise just break. Close them on purpose, with `1001`, "going away", so apps know to reconnect, to another server. The registry of live writers lives in the factory, and the close-all is registered with `atexit` beside the pool and provider closes:

```python
# in create_app's real-services path:
atexit.register(lambda: registry.close_all(code=1001))
```

Now the honest threaded caveat, stated rather than smoothed over: `atexit` runs as the interpreter exits, *after* gunicorn has stopped accepting and (in a graceful stop) drained HTTP handlers — but socket handler threads are the server's request threads, and their `finally` blocks may never run if the process is killed mid-sleep in `receive()`. What `close_all` guarantees is best-effort: every registered writer gets a `close(1001)` attempt from the exiting thread before the process dies. What it does *not* guarantee is that any client reads it, or that handler threads unwind cleanly. That is acceptable precisely because nothing depends on it: messages are in Postgres, tickets are re-issued per connect, and the client's reconnect-with-jitter below is the real recovery. A server that is SIGKILLed skips even the attempt, and the system still works — the heartbeat from part 1 reaps the corpses on the *receiving* side of every other socket. [[backend/frameworks/flask/08-production/085-production-config-and-docker-1|Production Config and Docker 1]]'s shutdown calls the same dance beside ending the SSE streams.

Now picture a server with 3,000 phones going away at once. If every app reconnects immediately, 3,000 upgrades hit the remaining servers in the same second, each with a ticket request and a history read. So the app waits before reconnecting, longer after each failure, with **jitter**:

```js
// in the app: the wait before reconnect attempt n (0, 1, 2, ...)
const wait = Math.min(30_000, 1000 * 2 ** n) * (0.5 + Math.random() / 2);
```

1, 2, 4, 8 seconds, up to 30, each scaled by a random 50–100%. The 3,000 reconnects spread over a few seconds instead of landing together.

## Step 6: testing
<!-- bite: 7b8f2ee3-cc25-4ac5-92b4-63d0b1f2cfe9 -->

Real sockets, real Redis, two copies of the app:

1. **Refused sockets**: with a scratch `websockets` client against a live threaded server, connecting with no ticket is refused before any message; with a bad `Origin`, refused too. Assert closure-before-message, never a specific HTTP status (part 1's verified lesson).
2. **Two servers, one chat**: start two app copies (two processes, or two `make_server` instances in two threads sharing the test Redis and database) — Testing 2's `_test` database rules apply. Connect Ada to one and Tunde to the other. Tunde sends; Ada receives the message with the right number. (Two buses in one process prove the bus logic; only two real processes prove the deployment claim — the practice walk below uses real processes, and scratch verified the in-process two-bus version with a live socket pair.)
3. **Gaps**: send three messages, connect a new socket with `after=1`, and check it receives exactly 2 and 3.
4. **Slow phone**: call `deliver` with a fake socket whose pump is blocked and pending bytes already over 1 MiB, and check it was closed with 1013; at 100 KB pending, check a typing message was dropped and a chat message queued. (Scratch-verified exactly this way.)
5. **The bucket**, with an injected fake clock (`take(now=...)`): 10 messages pass at once, the 11th doesn't, and one more passes 0.2 seconds later (one token at 5 a second is 1 ÷ 5 = 0.2 s).

This lesson adds no HTTP routes, so the OpenAPI contract pin stays at **56**.

## The Python in this lesson
<!-- bite: 0e5ab116-3098-46bb-a0e1-e7bb325ae0c0 -->

1. **Command queue into the pump thread**: Subscribing from handler threads while `get_message` blocks is unsafe in redis-py, so `join`/`leave` enqueue `("subscribe", channel)` intentions and only the pump thread touches the pubsub connection. Thread ownership of a connection, stated as a rule.
2. **`queue.Queue(maxsize=512)` + hand-counted pending bytes**: The bounded buffer and its gauge in one. `put_nowait` + `Queue.Full → close 1013` makes overflow a policy decision instead of a memory accident; the byte counter (locked, mutated only under the lock) is what `bufferedAmount` would have told us for free.
3. **Publish after store, swallow publish errors**: The bus's `publish` catches `RedisError` and logs. The message is already in Postgres; gap-fill is the recovery, so a Redis hiccup degrades to history-fetching, never to loss.
4. **`TokenBucket(capacity=10, refill_per_second=5)` per connection**: Batch 5's bucket reused verbatim — injected `now`, internal lock, tuple return — now guarding frames instead of HTTP requests. Same arithmetic (burst 10, then 5/s, one token per 0.2s), same tests.
5. **`atexit` close-all, best-effort**: Registered beside the pool/provider closes. It *attempts* a 1001 for every registered writer during interpreter exit; it cannot guarantee delivery, handler unwinding, or anything under SIGKILL — and the design (Postgres truth, reconnect jitter, heartbeat reaping) is built to need no more than the attempt.

## Your project so far
<!-- bite: 2a2ea5b8-d7c3-479d-9feb-85f19437565d -->

```text
mama-put/
└── app/
    ├── main.py                   ← ChatBus pump + registry close-all (atexit, best-effort) in real path
    └── chat/
        ├── chat_bus.py           ← NEW: ChatBus (subscribe-on-first via command queue) + in-memory fake
        ├── rooms.py              ← SocketWriter grown: bounded queue, counted pending bytes, 1013/typing drops
        ├── socket.py             ← bus.publish after store; bucket above dispatch; typing relay
        └── routes.py             ← join via bus; registry caps enforced at handler entry
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: b272ea66-9c65-4f4e-a6b0-82d30c1c3d54 -->

1. **Subscribing from handler threads.** redis-py's pubsub connection is owned by the pump thread; concurrent subscribe-while-reading corrupts or deadlocks. Queue the intention; let the owner act.
2. **Publishing before storing.** A publish failure then loses the message outright. Store first (gap-fill's whole premise), publish second, swallow-and-log publish errors.
3. **Trusting the library's send buffer.** `ws.send` returning means "copied", not "delivered". Unread phones grow memory silently until the process dies — count pending bytes yourself and close at 1 MiB.
4. **Dropping chat frames like typing frames.** Only typing is droppable, and only past 64 KB pending. Chat messages queue to the hard cap, then the socket closes and gap-fill recovers them from Postgres.
5. **Bucketing only `send`.** A typing flood is still a flood. The bucket check sits above the frame-type dispatch.
6. **Expecting `atexit` close-all to be a guarantee.** It is a best-effort 1001 attempt during interpreter exit. Clients must reconnect with jitter anyway; design so nothing depends on receiving it.
7. **Sticky sessions to dodge the bus.** Reconnects land anywhere by design; per-process memory holding chat state is the bug the bus exists to remove.

## Check your understanding
<!-- bite: 3401b316-6af6-410a-8587-86958aeec3d1 -->

Try each one before you open the answer.

1. <!-- q: open id="b0855bf2" -->
   Ada is on server 1, Tunde on server 2. Tunde sends a message. Trace it end to end, naming where it is durable before anyone sees it.

   <details><summary>Answer</summary>

   Tunde's handler stores it in Postgres under the chat-row lock (seq assigned, committed), acks Tunde, then publishes on `chat:<order>`. Both servers' bus pumps receive it; server 1's pump fans out to Ada's writer queue, whose pump sends it. Durable point: the Postgres commit, before the publish — every later step is delivery, and any failure after it is covered by gap-fill from that row.

   </details>

2. <!-- q: exact id="8357db85" answer="524" -->
   A phone stops reading while the server sends 10 updates a second of 200 bytes each (2,000 bytes/second pending). The writer closes at 1 MiB pending. After about how many seconds does it close?

   <details><summary>Answer</summary>

   About 524 seconds: 1,048,576 ÷ 2,000 ≈ 524.3 — roughly 8.7 minutes of unread frames before the 1013 close, during which memory grew by exactly the counted megabyte and no more.

   </details>

3. <!-- q: mcq id="c1d7a845" -->
   The phone shows up to seq 9. Seq 12 arrives. What does the phone do, and what does the server code do about it?

   - [x] The phone holds 12 and sends `{"type": "history", "after": 9}`; the server answers 10 and 11 from Postgres, and the phone shows 10, 11, 12 in order
   - [ ] The phone shows 12 immediately and discards the gap
   - [ ] The server notices and resends 10 and 11 unasked
   - [ ] The connection is closed and restarted

   <details><summary>Answer</summary>

   Sequence numbers make the gap visible to the *phone*, which asks by number; `history(after)` is part 1's existing query doing double duty as the gap-filler. No new server machinery — the numbers were the plan all along.

   </details>

4. <!-- q: open id="3fb215a6" -->
   Why can't handler threads call `pubsub.subscribe()` directly when a chat's first member joins?

   <details><summary>Answer</summary>

   The pubsub connection is being read by the pump thread's blocking `get_message`; redis-py's pubsub object is not safe to mutate (subscribe/unsubscribe) from another thread mid-read. So `join` enqueues a command and the pump — the connection's sole owner — executes it between polls. Thread ownership of shared connections is the rule.

   </details>

5. <!-- q: mcq id="6b79f469" -->
   At ~120 KB pending, a `typing` frame and then a chat frame are delivered to a slow phone's writer. What happens to each?

   - [x] The typing frame is dropped (past the 64 KB mark, typing is worthless stale), the chat frame is queued (chat is kept to the 1 MiB hard cap)
   - [ ] Both are dropped
   - [ ] Both are queued, and the socket closes at once
   - [ ] The typing frame closes the socket with 1013

   <details><summary>Answer</summary>

   Two thresholds, two policies: typing indicators are disposable past 64 KB of backlog, chat messages are not disposable at all — they queue until the 1 MiB cap closes the socket and gap-fill recovers them from Postgres. Verified in scratch with a blocked fake socket at ~120 KB pending.

   </details>

6. <!-- q: open id="4d81a404" -->
   A deploy SIGTERMs a server holding 3,000 sockets. What does the close-all actually guarantee, and what carries the system the rest of the way?

   <details><summary>Answer</summary>

   The `atexit` close-all attempts a `1001` close frame for every registered writer during interpreter exit — best-effort only: it cannot guarantee a client reads it, handler threads unwind, or anything under SIGKILL. The rest is carried by design: messages already live in Postgres, clients reconnect with jittered backoff (1s doubling to 30s, scaled 50–100%) and gap-fill by `after=last`, and part 1's heartbeat reaps any socket the close missed.

   </details>

## Practice
<!-- bite: 72ba3141-58e8-4549-bd33-4a8e4515225a -->

1. Two processes, one Redis (two `flask run` copies on different ports sharing the test database, or two `make_server` instances): Ada on one, Tunde on the other; confirm delivery both ways, then kill one server mid-chat and confirm the other party's socket is reaped by heartbeat and reconnects gap-filled.
2. Point a fake socket at `SocketWriter` with a blocked pump: fill past 1 MiB and confirm `1013`; refill to ~100 KB and confirm typing drops while chat queues (Step 6's test, as a script).

**Done when** a message crosses two servers exactly once per storage, a gap at seq 12 fills 10 and 11 from `history`, a blocked phone is closed 1013 at the megabyte while typing drops at 64 KB, the send bucket refuses the 11th burst message (and a token returns 0.2s later on the fake clock), and a shutdown attempts 1001 on every writer while reconnect jitter carries the clients.

## Before moving on
<!-- bite: 746999d5-d502-44a1-90f1-28726238ed87 -->

Chat now crosses servers, heals its own gaps, bounds its slowest phone, throttles its fastest, and closes politely — with every guarantee's limit stated next to the guarantee. The real-time arc (streams one way, sockets both ways) is complete.

After the versioned JSON REST API comes the other way to talk to the same services: a schema instead of three versions. That's GraphQL.

**Next:** [[backend/frameworks/flask/06-other-ways-to-talk/052-graphql-1|GraphQL 1: A Schema on the Same Services]]. The schema over the same services, a GraphQL server in the Flask app, and resolvers that respect the same guards.

## Related
<!-- bite: cfe9300f-3150-481e-ae64-9c19ef026da2 -->

- [[backend/frameworks/flask/05-what-real-products-need/050-websockets-1|Previous: WebSockets 1]]
- [[backend/frameworks/flask/05-what-real-products-need/049-real-time-2|Real-time Updates 2]] — the pub/sub hub shape this bus generalises

## About this lesson
<!-- bite: ed8ab254-f06a-4014-91d7-6b29f97d0a89 -->

- **Not run yet:** written from [[backend/frameworks/express/05-what-real-products-need/051-websockets-2|WebSockets 2]] in Flask idiom (sync redis-py `ChatBus` with one subscriber connection per process and subscribe/unsubscribe commands queued to the pump thread — the thread-ownership rule redis-py imposes; publish-after-store with Redis errors swallowed into gap-fill; `SocketWriter` as a bounded `queue.Queue` with lock-counted pending bytes verified in scratch (1013 past 1 MiB, typing dropped past 64 KB while chat queues); batch 5's `TokenBucket` reused per connection on its injected clock; `atexit` close-all taught as best-effort in the threaded model, with reconnect jitter and heartbeat reaping carrying the rest), and not run as a whole. Verified in scratch while writing: a live socket pair acking, broadcasting, resending with the same seq, gap-filling by history, relaying typing, surviving a bad frame, and closing 1009 on oversized input; two bus instances on one Redis delivering cross-"server"; shared Redis counts and GETDEL tickets. Scratch ran on locally-present `postgres:16-alpine` + `redis:7-alpine`; lessons pin `postgres:17` / `redis:7` (official runs queued in LIVE-RUNS). No routes added; contract pin stays 56. This lesson's Next points at GraphQL 1, untouched.
- **Level:** Advanced. Lesson 51, part 2 of 2 on WebSockets, in [[backend/frameworks/flask/index|Flask]]. Covers one Redis channel per chat with subscribe-on-first-via-command-queue, publish-after-store, gap-fill by sequence on reconnect and mid-stream, bounded per-socket writer queues with hand-counted pending bytes (typing drop at 64 KB, 1013 at 1 MiB ≈ 524s at promo rates), per-connection send buckets and per-user caps, and best-effort 1001 close-all with jittered client reconnect.
