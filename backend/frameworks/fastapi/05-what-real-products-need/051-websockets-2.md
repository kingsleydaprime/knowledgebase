---
id: d217423d-0b75-482d-860c-abc8f89a596a
---

# WebSockets 2: Many Servers, Slow Phones and Missed Messages

**Backpressure is what happens when one side sends faster than the other can receive.**

## Before you start
<!-- bite: 52425a9e-717e-44ff-a0ae-64859335c2f5 -->

You should have the chat from [[backend/frameworks/fastapi/05-what-real-products-need/050-websockets-1|WebSockets 1]] and Redis pub/sub from [[backend/frameworks/fastapi/05-what-real-products-need/049-real-time-2|Real-time Updates 2]].

After this lesson you will be able to:

1. Deliver chat messages across any number of servers with one Redis channel per chat.
2. Make a phone that missed messages notice the gap and fill it, from Postgres.
3. Protect the server from phones that stop reading (bounded send queues, close 1013) or send too fast (token buckets), and close every socket with 1001 on a deploy.

## What backpressure is
<!-- bite: ba8cd493-27f4-437c-8164-79219752a5fa -->

Ada's phone is connected to server 1. Tunde's is connected to server 2. Tunde types "I'm outside", server 2 stores it, and sends it to everyone in the room, on server 2. Ada hears nothing. How do two servers share one conversation? **The unsent data has to wait somewhere, and for a WebSocket that's in the server's memory, in a buffer for that one connection. Handling backpressure means watching that buffer and doing something before it grows without end.** A phone in a tunnel, or one whose app is frozen, stops reading but stays connected. Everything we send it waits in our memory.

This is part 2 of 2. Part 1 built the chat on one server. Here we spread it across servers, recover from gaps, protect the server from slow and noisy phones, and close politely.

## Where we stopped
<!-- bite: 2780ce13-dd5f-4442-94e5-b14abfd3c7b3 -->

`Rooms.send` from part 1 only knows the sockets on its own server. The kitchen stream had the same problem in Real-time Updates 2, and solved it with one Redis channel, `kitchen`, that every server listens to.

The chat is different in one way: there are hundreds of chats, and each server only has sockets for a few of them. If every server heard every chat message, each would throw most of them away. So each chat gets its own channel, and a server only listens to the chats it has sockets for.

## Think of it like this
<!-- bite: 65c9f73c-d648-4ae7-8747-467a693e2324 -->

Mama's shop has two counters, one at the front and one at the back. Ada is at the front, Tunde is at the back. When Tunde says something for Ada, the back counter doesn't shout it to the whole shop. It writes it on the board for "order 42", and whoever is serving anyone in order 42 reads that board.

And the board has a number on each line. If Ada sees line 9 and then line 12, she knows she missed two, and asks for them.

**Where the picture stops working.** Mama's board keeps every line. Redis pub/sub keeps nothing: a message published while a server isn't listening is simply gone. That's why Postgres, not Redis, is where messages live, and the numbers let a phone ask Postgres for what it missed.

## Terms used in this lesson
<!-- bite: 472baecd-7449-47de-b21a-828697a1ac19 -->

1. **Channel**: This is a name in Redis pub/sub. Messages published to it go to whoever is subscribed at that moment, and are not kept.
2. **Gap**: This is when a phone receives message 12 but has only shown up to 9. Messages 10 and 11 are missing.
3. **Buffered amount**: This is how many bytes are waiting to be sent on one socket. The `ws` library reports it as `ws.bufferedAmount`; Starlette doesn't expose it, so this subject counts its own outbound queue (Step 3).
4. **Close code**: This is a number sent when a WebSocket closes, saying why. `1001` means "going away" (a server restarting), `1008` means "policy violation", and `1013` means "try again later".
5. **Jitter**: This is a random extra wait added to each retry, so thousands of phones don't all retry at the same moment.

## Step 1: one channel per chat
<!-- bite: e53dab74-aac1-48a7-b055-3e9c477bc15b -->

`app/chat/chat_bus.py`, on redis-py async pub/sub — the same shape as Real-time Updates 2's kitchen hub, generalised from one channel to many:

```python
import asyncio
import json

import redis.asyncio as redis


class ChatBus:
    def __init__(self, client: redis.Redis):
        self._publisher = client
        self._pubsub = client.pubsub()          # one subscribe-only connection per server
        self._listeners: dict[str, set] = {}    # channel -> this server's listeners
        self._task: asyncio.Task | None = None

    async def start(self) -> None:
        self._task = asyncio.create_task(self._pump())

    async def _pump(self) -> None:
        async for message in self._pubsub.listen():
            if message["type"] != "message":
                continue
            channel = message["channel"]        # str, because decode_responses=True
            payload = json.loads(message["data"])
            for listener in list(self._listeners.get(channel, ())):
                listener(payload)

    async def publish(self, order_id: int, message: dict) -> None:
        await self._publisher.publish(f"chat:{order_id}", json.dumps(message))

    async def join(self, order_id: int, listener):
        channel = f"chat:{order_id}"
        listeners = self._listeners.setdefault(channel, set())
        if not listeners:
            await self._pubsub.subscribe(channel)   # first listener on this server
        listeners.add(listener)

        async def leave() -> None:
            listeners.discard(listener)
            if not listeners:
                self._listeners.pop(channel, None)
                await self._pubsub.unsubscribe(channel)   # last one out unsubscribes

        return leave

    async def close(self) -> None:
        if self._task is not None:
            self._task.cancel()
        await self._pubsub.aclose()
```

How the bus works:

1. **Subscribe on the first, unsubscribe on the last.** A server subscribes to `chat:42` when its first socket for order 42 joins, and unsubscribes when the last one leaves. Redis only sends a server the chats it's serving.
2. **Still one subscriber connection per server.** A subscribing Redis connection can hold any number of channels. A thousand open chats are a thousand channels on one connection, not a thousand connections.
3. **Everything goes through Redis, even on the same server.** After `store`, the server doesn't call `rooms.send` itself; it publishes, and every subscribed server, its own included, passes the message to its sockets. One path means a message can't be delivered twice on the sender's server, or skipped on the other.

In `serve_chat`, `rooms.join` becomes `leave = await bus.join(order_id, writer.deliver)`, and after a successful `store`:

```python
await websocket.send_json({"type": "ack", "clientId": parsed.client_id, "seq": result["message"]["seq"]})
if result["kind"] == "stored":
    try:
        await bus.publish(order_id, {"type": "message", **result["message"]})
    except redis.RedisError as err:
        print(f"chat publish failed (message is stored; gap-fill will fetch it): order {order_id} {err}")
```

The message is published **after** it's stored. If the publish fails, the message isn't lost; it's in Postgres, and Step 2's gap check will fetch it. Real-time Updates 1 said the same about the kitchen: the live feed is a convenience on top of the truth.

## Seeing two servers share a chat
<!-- bite: 4251f2fd-3173-43a9-ad2b-c109c58a99dc -->

Tunde on server 2, Ada on server 1.

![Ada is connected to server 1 and her rider Tunde to server 2: server 2 stores Tunde's message, then publishes it on the Redis channel chat:42; each server subscribed to chat:42 when its first member of that chat joined, and passes the message to its own sockets in room 42](../../../images/fa-chat-bus.svg)

Does the load balancer need **sticky sessions**, always sending Ada to the same server? No. A WebSocket stays on the server it connected to for its whole life anyway. When it reconnects, it can land anywhere, because nothing about the chat lives in one server's memory: messages are in Postgres, and delivery is through Redis.

## Step 2: noticing a gap
<!-- bite: 88dd28bf-0496-41e5-9192-7dcd61b2f216 -->

Messages can still go missing on the way to a phone: a publish that failed, a moment when Redis restarted and a server was briefly unsubscribed, or a phone whose connection dropped and came back. Each message has a number, so the phone can tell.

The phone keeps `last`, the number of the last message it showed. When a message arrives:

1. **Number ≤ `last`**: a repeat. Ignore it.
2. **Number = `last` + 1**: show it, and add one to `last`.
3. **Number > `last` + 1**: a gap. Hold the message, and send `{ "type": "history", "after": last }`. Part 1's `history` answers with everything after `last`, and the phone shows them in order, then the one it was holding.

The same `after` is used when the phone reconnects: `wss://mamaput.example/v2/chat?ticket=...&after=9`. A rider back from a tunnel gets exactly what he missed, no more.

None of this is new server code. Part 1 already numbered messages and answered `history`. The numbers were the plan all along.

## Seeing a gap filled
<!-- bite: 697d9838-dd80-470f-85f0-6f6e241c2c34 -->

Tunde's phone, after a moment without signal.

![Tunde's phone has shown up to message 9 when message 12 arrives: 10 and 11 are missing, so it holds 12 and asks for history after 9; 10 and 11 come back from Postgres, and the phone shows 10, 11, 12 in order; a repeat of 11 later is ignored](../../../images/fa-chat-gap.svg)

## Step 3: a phone that stops reading — a bounded queue per socket
<!-- bite: acd047a6-d6a1-4641-ad39-a7e0f5a76cc2 -->

`ws.send` never waits — and neither does Starlette's `send_text`, which hands bytes to uvicorn and returns. If the phone isn't reading, the text waits in buffers, in our memory. The `ws` library at least *reports* that waiting amount (`bufferedAmount`); Starlette doesn't. So this subject counts its own: every socket gets a writer with a bounded `asyncio.Queue` and a byte counter, and the counter is the buffer gauge.

```python
import asyncio
import json


class SocketWriter:
    """One sender task per socket; deliver() never blocks the caller."""

    def __init__(self, websocket: WebSocket):
        self._websocket = websocket
        self._queue: asyncio.Queue[str] = asyncio.Queue(maxsize=512)
        self._pending_bytes = 0
        self._task = asyncio.create_task(self._pump())

    def deliver(self, message: dict) -> None:
        text = json.dumps(message)
        size = len(text.encode())
        if self._pending_bytes > 1024 * 1024:                 # 1 MiB waiting: this phone isn't reading
            asyncio.get_running_loop().create_task(self.close(1013, "too slow"))
            return
        if message.get("type") == "typing" and self._pending_bytes > 64 * 1024:
            return                                            # 64 KB waiting: drop what doesn't matter
        try:
            self._queue.put_nowait(text)
            self._pending_bytes += size
        except asyncio.QueueFull:
            asyncio.get_running_loop().create_task(self.close(1013, "too slow"))

    async def _pump(self) -> None:
        while True:
            text = await self._queue.get()
            await self._websocket.send_text(text)
            self._pending_bytes -= len(text.encode())

    async def close(self, code: int = 1001, reason: str = "") -> None:
        self._task.cancel()
        try:
            await self._websocket.close(code=code, reason=reason)
        except RuntimeError:
            pass
```

Chat messages aren't the worry; something chattier is. Ada's app shows "Tunde is typing…", which means `{"type": "typing"}` messages (the protocol gains a third variant here, relayed but never stored), several a second. Three levels, from cheap to drastic:

1. **Drop what doesn't matter.** A typing indicator from a minute ago is useless. Skip it once the queue is backing up past 64 KB.
2. **Keep what does.** Chat messages are always queued, until the hard limit.
3. **Close at the hard limit.** `1013` tells a well-behaved app "try again later". It reconnects with `after=last` and gets every stored message from Postgres, which is cheaper and safer than our memory holding them.

Closing feels harsh, but look at the alternative: one stuck phone holding a megabyte, then ten, then a hundred, until the server dies and *every* chat on it drops. Closing one slow phone protects all the others. And because messages live in Postgres, the closed phone loses nothing.

## Seeing backpressure
<!-- bite: d220ccf1-04c2-466b-bb61-41d3d0b05703 -->

One phone that stopped reading, while typing updates keep coming.

![A phone that stops reading: the server keeps sending 10 small updates a second, 200 bytes each, and they pile up in that socket's outbound queue at 10 × 200 = 2,000 bytes a second (counted by our writer, since Starlette exposes no bufferedAmount); at the 1 MiB cap, after 1,048,576 ÷ 2,000 ≈ 524 seconds (about 8.7 minutes), the server closes it with 1013 so memory can't grow without end; the phone reconnects and catches up](../../../images/fa-backpressure.svg)

## Step 4: a phone that sends too fast
<!-- bite: 31d1b9e5-638d-4eea-a9ea-87fba0f634fb -->

The other direction needs limits too, and Security 1's rate limiter doesn't run here (middleware never sees frames). Per connection, a small **token bucket** — with the injected clock Testing 1 taught, so it's testable without sleeping:

```python
import time


class TokenBucket:
    def __init__(self, size: float = 10, per_second: float = 5, now=time.monotonic):
        self._size = size
        self._per_second = per_second
        self._now = now
        self._tokens = size
        self._last = now()

    def take(self) -> bool:
        t = self._now()
        self._tokens = min(self._size, self._tokens + (t - self._last) * self._per_second)
        self._last = t
        if self._tokens < 1:
            return False
        self._tokens -= 1
        return True
```

Ten quick messages are fine (a burst of "ok" "ok" "coming"), then five a second. A message with no token gets `{"type": "error", "code": "slow-down"}`; twenty refusals in a row close the socket with `1008` (and any success resets the refusal count).

Two more counts, each a `dict` that goes up on connect and down on close:

1. **Sockets per user**: at most 5. One person rarely needs more, and a script opening thousands is refused at the upgrade (before `accept()`, so a rejected handshake — there is no honest HTTP 429 to send from inside a socket handler).
2. **Sockets per server**: a number [[backend/frameworks/fastapi/08-production/076-observability-2|Observability 2]] graphs. A line that only goes up is a leak.

## Step 5: closing politely on a deploy
<!-- bite: 1b0ba448-f821-4125-85db-ed9f8324bc71 -->

When a server stops, its sockets would otherwise just break. Close them on purpose, with `1001`, "going away", so apps know to reconnect, to another server. The registry of live writers lives in the lifespan state, beside the pool:

```python
# in the lifespan, at shutdown — before the pool closes:
for writer in list(app.state.chat_writers):
    await writer.close(code=1001, reason="server restarting")
await bus.close()
```

[[backend/frameworks/fastapi/08-production/085-production-config-and-docker-1|Production Config and Docker 1]]'s shutdown calls the same dance beside ending the SSE streams.

Now picture a server with 3,000 phones going away at once. If every app reconnects immediately, 3,000 upgrades hit the remaining servers in the same second, each with a ticket request and a history read. So the app waits before reconnecting, longer after each failure, with **jitter**:

```js
// in the app: the wait before reconnect attempt n (0, 1, 2, ...)
const wait = Math.min(30_000, 1000 * 2 ** n) * (0.5 + Math.random() / 2);
```

1, 2, 4, 8 seconds, up to 30, each scaled by a random 50–100%. The 3,000 reconnects spread over a few seconds instead of landing together.

## Step 6: testing
<!-- bite: 86281be1-e2c8-47a8-afa7-4cc8cd98315c -->

Real sockets, real Redis, two copies of the app:

1. **Refused upgrades**: with part 1's `TestClient.websocket_connect` (or a scratch `websockets` client against a live server), connecting with no ticket is refused before `accept()`; with a bad `Origin`, refused too.
2. **Two servers, one chat**: start two uvicorn copies sharing the test Redis and database (Testing 2's `_test` database rules apply). Connect Ada to one and Tunde to the other. Tunde sends; Ada receives the message with the right number. (Two copies in one process via two `TestClient`s sharing one Redis works for the bus logic, but only two real processes prove the deployment claim — the practice walk below uses real processes.)
3. **Gaps**: send three messages, connect a new socket with `after=1`, and check it receives exactly 2 and 3.
4. **Slow phone**: call `deliver` with a fake socket whose queue is already over 1 MiB of pending bytes, and check it was closed with 1013; at 100 KB pending, check a typing message was dropped and a chat message queued.
5. **The bucket**, with a fake clock: 10 messages pass at once, the 11th doesn't, and one more passes 0.2 seconds later (one token at 5 a second is 1 ÷ 5 = 0.2 s).

This lesson adds no HTTP routes, so the OpenAPI contract pin stays at **116**.

## The Python in this lesson
<!-- bite: 0a8b914e-1d24-453b-b697-f9fce9c3d859 -->

1. **`client.pubsub()` + `async for message in pubsub.listen()`**: One subscribe-only connection per server holding *many* channels; joining a chat is a `SUBSCRIBE` on that connection, not a new connection.
2. **`message["channel"]`** (with `decode_responses=True`): the dispatched channel name as `str`, which is how the pump routes a message to the right chat's listeners.
3. **`asyncio.Queue(maxsize=512)` + `put_nowait`**: The bounded buffer whose byte total we count ourselves — `deliver` fails fast (drop or close) instead of blocking the room's send loop on one slow phone.
4. **`asyncio.get_running_loop().create_task(self.close(...))`**: `deliver` is a plain function called from the pump; scheduling the close coroutine is how it requests a close without awaiting in the wrong context.
5. **A bucket whose `now` is injected**: `time.monotonic` in production, a fake in tests — the same `Clock` habit as Testing 1, at function scale.

## Your project so far
<!-- bite: e98e2714-8d0d-48dd-9128-17e39960ddb4 -->

```text
mama-put/
└── app/
    ├── factory.py                ← lifespan starts the chat bus; shutdown closes every socket with 1001
    └── chat/
        ├── chat_bus.py           ← NEW: one Redis channel per chat; subscribe on first, unsubscribe on last
        ├── chat_socket.py        ← per-user socket limit before accept(); socket count; writer per connection
        ├── writer.py             ← NEW: bounded send queue; drop typing at 64 KB, close 1013 at 1 MiB
        ├── bucket.py             ← NEW: TokenBucket, 10 tokens at 5 a second; 20 refusals close 1008
        ├── protocol.py           ← typing variant (relayed, never stored)
        └── rooms.py              ← gone; the bus and its per-socket writers do its job
```

Only the new and changed files are shown. `rooms.py` from part 1 is retired by the bus.

## Common mistakes
<!-- bite: cef19a6b-4def-4f4b-9b54-61ec0082f110 -->

1. **Delivering locally and through Redis.** The sender's server sends the message twice. Pick one path, and make it Redis.
2. **Treating Redis pub/sub as storage.** It keeps nothing. Store first, publish second, and let numbers find the gaps.
3. **Sending without counting the queue.** One stuck phone can slowly use up the server's memory — and Starlette won't tell you the amount; count it yourself.
4. **Relying on the HTTP rate limiter.** It never sees WebSocket messages. Limit per connection yourself.
5. **Reconnecting at once, with no jitter.** After a deploy, every phone arrives together.

## Check your understanding
<!-- bite: 9955bcf8-90f3-4c1d-a67c-342dc09d53f0 -->

Try each one before you open the answer.

1. <!-- q: open id="e44d2e23" -->
   Server 1 has sockets for orders 42 and 43. Server 2 has sockets for 42 and 44. Which `chat:` channels is each subscribed to? When Tunde, on server 2, sends a message in order 42, which servers receive it from Redis?

   <details><summary>Answer</summary>

   Server 1: `chat:42` and `chat:43`. Server 2: `chat:42` and `chat:44`. A message published on `chat:42` goes to both servers, and each passes it to its own sockets in order 42, including server 2's, which is how Tunde's own other devices hear it.

   </details>

2. <!-- q: mcq id="7a386616" -->
   Server 2 stores Tunde's message as number 11, then the publish to Redis fails. What happens to the message?

   - [x] It's in Postgres; Ada's phone fetches it when it notices a gap or reconnects
   - [ ] It's lost, because pub/sub keeps nothing
   - [ ] Redis keeps it until the publish works
   - [ ] Tunde's phone sends it again with a new number

   <details><summary>Answer</summary>

   It was stored before publishing, so it's safe. When message 12 reaches Ada, her phone sees the gap after 10 and asks for history; or her next reconnect with `after=10` brings it.

   </details>

3. <!-- q: open id="1fc24920" -->
   A phone has shown up to message 9. It receives 12, then 10, then 11, then 11 again. What does it show, and when?

   <details><summary>Answer</summary>

   On 12 it shows nothing yet: it holds 12 and asks for history after 9. On 10 it shows 10. On 11 it shows 11 and then the held 12. The second 11 is ≤ `last` (now 12), so it's ignored.

   </details>

4. <!-- q: open id="838b73ce" -->
   A phone stops reading while the server sends it 10 typing updates a second, 200 bytes each, and the typing limit is turned off. How long until its buffer passes 1 MiB (1,048,576 bytes)? What does the server do then?

   <details><summary>Answer</summary>

   It grows by 10 × 200 = 2,000 bytes a second, so 1,048,576 ÷ 2,000 ≈ 524 seconds, about 8.7 minutes (524 ÷ 60 ≈ 8.7). Then the writer closes the socket with `1013`, and the phone reconnects later and catches up from Postgres.

   </details>

5. <!-- q: mcq id="72225ca6" -->
   Does the load balancer need sticky sessions for the chat?

   - [x] No: a socket stays on one server anyway, and a reconnect can land anywhere because messages live in Postgres and travel through Redis
   - [ ] Yes, or messages would go to the wrong server
   - [ ] Yes, because tickets only work on the server that made them
   - [ ] No, because WebSockets don't go through load balancers

   <details><summary>Answer</summary>

   No. One connection never moves between servers. And no chat state lives in a server's memory: the ticket is in Redis, the messages are in Postgres, and delivery goes through Redis channels.

   </details>

## Practice
<!-- bite: 6d9c8802-47a9-4f5c-84e5-75453e001d5e -->

1. Replace `rooms.py` with the chat bus, and publish after storing.
2. Add the `SocketWriter`, the token bucket, the per-user socket limit and the 1001 shutdown.
3. Run two copies of the API on ports 8000 and 8001 with the same `.env`, and connect a chat client to each.

**Done when** a message sent on 8001 arrives on 8000; stopping Redis for a few seconds, sending, starting it again, then sending once more makes the other phone notice the gap and fetch the missing message; 30 messages pasted at once get `slow-down` after the 10th; and stopping one copy closes its sockets with `1001`.

## Before moving on
<!-- bite: 2ef78adc-b827-4706-a4ef-7d33fdee0308 -->

The chat now works across any number of servers, recovers from every kind of gap, and protects the server from phones that are slow, stuck or too eager.

That's the end of Part 4. Mama Put API is a full product: accounts, payments with refunds and daily reconciliation, webhooks, jobs on a clock, caching, short links, live updates and a live chat, all over one style of API, REST. But not every client wants REST. The new phone app team says: "the order screen needs the order, its dish, the dish's photo and the customer's last three orders, and that's four REST calls on a slow network". They want to ask for exactly what they need, in one request. That's GraphQL, and it starts Part 5: other ways to talk.

**Next:** [[backend/frameworks/fastapi/06-other-ways-to-talk/052-graphql-1|GraphQL 1: A Schema on the Same Services]]. The same menu and orders as a GraphQL schema, served from the same FastAPI app by the same services.

## Related
<!-- bite: afecc41e-1393-4b5a-afd4-77d08d8dcb35 -->

- [[backend/02-networking-and-protocols/14-real-time-5/index|Real-time 5: Scaling WebSockets Across Servers]] — the broken broadcast and the bus, in the core
- [[backend/02-networking-and-protocols/13-real-time-4/index|Real-time 4: Keeping Connections Alive]] — reconnecting with backoff and jitter, and catching up
- [[backend/16-build-real-systems/05-a-real-time-messaging-system/index|A Real-Time Messaging System]] — gaps and resends, built on Postgres alone
- [[backend/frameworks/fastapi/05-what-real-products-need/050-websockets-1|Previous: WebSockets 1]]

## About this lesson
<!-- bite: 08825ecc-6f8a-4e33-b7f3-9af2db81ee5e -->

- **Not run yet:** written from [[backend/frameworks/express/05-what-real-products-need/051-websockets-2|WebSockets 2]] in FastAPI/redis-py idiom, and not run. Adaptations pinned: one redis-py pubsub connection per server carries every `chat:{order_id}` channel (subscribe-on-first, unsubscribe-on-last, dispatched by channel name in one pump task), publishing after storing so a failed publish is a gap-fill, never a loss; backpressure is counted by hand — a bounded `asyncio.Queue` writer per socket with byte accounting — because Starlette exposes no `bufferedAmount`, dropping `typing` past 64 KB pending and closing `1013` past 1 MiB (the shared 524 s arithmetic is imported from the Express diagram model); sending limits are a per-connection token bucket on an injected monotonic clock, with the HTTP rate limiter honestly absent from frames; shutdown closes every registered writer with `1001` from the lifespan before the bus and pool close. No migrations and no HTTP routes: contract pin stays 116. Live-check risks: redis-py pubsub channel-name decoding (`decode_responses`), pump-task cancellation and `aclose()` at shutdown, writer-task leaks on abrupt disconnects, two-process test harness port allocation, and pre-accept refusal surfacing for the per-user socket limit.
- **Level:** Advanced. Lesson 51, part 2 of 2 on WebSockets, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers a Redis channel per chat with subscribe-on-first and unsubscribe-on-last, publishing after storing, why no sticky sessions are needed, gap detection by message number, backpressure with counted send queues, per-connection token buckets and socket limits, close codes, and reconnecting with backoff and jitter.
