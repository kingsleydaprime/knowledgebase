---
id: 1bae78e9-dfa3-44ee-85fa-e061336de90a
---

# Real-time Updates 1: A Stream for the Kitchen

**Real-time updates mean the server tells the client the moment something changes, instead of the client asking again and again.**

## Before you start
<!-- bite: 44044783-d33c-483a-8d5f-43e0b2555e14 -->

You should have caching and both Redis servers from [[backend/frameworks/fastapi/05-what-real-products-need/045-caching-2|Caching with Redis 2]], and the "only paid orders get cooked" rule from [[backend/frameworks/fastapi/05-what-real-products-need/037-payments-and-webhooks-2|Payments and Webhooks 2]].

After this lesson you will be able to:

1. Compare polling, long polling, server-sent events and WebSockets, and pick one.
2. Stream events from FastAPI with server-sent events (`StreamingResponse` + an async generator), with heartbeats and clean-up on disconnect.
3. Never lose an order when the screen's connection drops, with "snapshot, then changes" — changes arriving over a dedicated Postgres `LISTEN` connection.

## What real-time updates are
<!-- bite: c1db8d87-cc46-4199-915c-5e4367bb134e -->

The kitchen tablet shows new orders only when a cook taps refresh, so a paid order can sit unseen for minutes. So how does a server *tell* a screen the moment something changes, instead of waiting to be asked? **The connection stays open, and the server writes to it whenever there's news.** Every response so far ended when it was sent. This lesson's response doesn't end: the kitchen screen opens one connection in the morning, and new orders arrive on it all day.

This is part 1 of 2. Here we choose server-sent events and build the kitchen stream on one server. Part 2 logs a browser in to the stream, makes it work across many servers, and adds a stream for customers.

## Where we stopped
<!-- bite: 716b1420-2c51-4cb8-94ab-bc7faef837e3 -->

The kitchen has a tablet on the wall showing open orders. It calls `GET /v2/orders?status=pending&paid=true` when the cook taps refresh.

At 12:40, Ada pays. Her order is in the database, paid, ready to cook. And it sits there until someone wipes their hands and taps refresh. Maybe 30 seconds, maybe 3 minutes. Ada watches the clock.

The obvious fix, "refresh every 2 seconds by itself", is called polling. It works, but count it: one tablet, 30 requests a minute (60 ÷ 2), 43,200 a day (30 × 60 × 24), nearly all answering "nothing new". Five branches, a customer-facing "where's my order" screen on every phone... it adds up to most of your traffic, all saying nothing.

## Think of it like this
<!-- bite: e01b81fa-9291-457a-b7e6-19446d54ef9d -->

Bayo is waiting for his food. He can walk up to the counter every minute and ask "is it ready?". Mama says "no" fifty times and gets annoyed.

Or Mama can say "sit down, I'll shout your name". Bayo sits. The moment it's ready, Mama shouts "Bayo!".

Asking every minute is polling. "I'll shout your name" is a server-sent event: Bayo keeps listening, and Mama speaks only when there's something to say.

**Where the picture stops working.** If Bayo steps outside to take a call, he misses the shout, and Mama doesn't shout twice. Our screens will step outside too (Wi-Fi drops), so when they come back, they must be able to ask "what did I miss?".

## Terms used in real-time updates
<!-- bite: 68c8f7c4-6de5-4408-a3c8-129daca9af7a -->

1. **Polling**: This is the client asking again on a timer, "anything new?". Simple, wasteful.
2. **Long polling**: This is the client asking, and the server *holding* the request open until there's news (or a timeout), then the client asks again straight away.
3. **Server-sent events (SSE)**: This is one long HTTP response that the server keeps writing small text events into. One direction: server to client.
4. **WebSocket**: This is a two-way connection that starts as HTTP and then switches to its own protocol. Both sides can send at any time.
5. **`EventSource`**: This is the browser's built-in SSE client. It connects, reads events, and reconnects by itself if the connection drops.
6. **Heartbeat**: This is a tiny message sent every so often just to keep the connection alive, so proxies don't close it for being quiet.

## Step 1: choosing
<!-- bite: f20af84d-e9eb-44d1-9d9f-7dc45defe3f1 -->

| | Direction | Works through ordinary HTTP | Reconnects by itself | Good for |
|---|---|---|---|---|
| Polling | client asks | yes | n/a | rare checks ("every 5 minutes") |
| Long polling | client asks, server waits | yes | you write it | old systems |
| **SSE** | server → client | **yes** | **yes** (`EventSource`) | feeds, dashboards, notifications, "your order is ready" |
| WebSocket | both ways | needs an upgrade | you write it | chat, games, collaborative editing |

The kitchen screen only *listens*. When a cook taps "ready", that's a normal `PATCH` request, which we already have. So the stream is one-way: server to screen. That's exactly what SSE is for.

SSE is also just HTTP. Our middleware, auth, logging, proxies and HTTPS all work on it unchanged. A WebSocket switches away from HTTP after the first request, so middleware stops applying, and proxies need extra setup. Choose WebSockets when you really need both directions at high speed (Ada chatting with her rider, say). [[backend/frameworks/fastapi/05-what-real-products-need/050-websockets-1|WebSockets 1]] builds exactly that chat, with Starlette's WebSocket support.

## Step 2: what an SSE response looks like
<!-- bite: 36c05da0-bc69-4381-b2ec-2331ff03b928 -->

An SSE response is plain text, with a special content type, and it doesn't end:

```text
HTTP/1.1 200 OK
Content-Type: text/event-stream
Cache-Control: no-cache

retry: 3000

id: 1700000000123-0
event: order.paid
data: {"id":"42","dishId":"1","quantity":2,"paidAt":"2026-11-21T12:40:03.000Z"}

: ping

id: 1700000004311-0
event: order.status
data: {"id":"42","status":"ready"}

```

Each event is a few lines, ended by a **blank line**:

1. **`event:`** names the kind of event. The browser can listen for each name separately.
2. **`data:`** is the content. We send JSON on one line.
3. **`id:`** is the event's id. If the connection drops, `EventSource` reconnects and sends the last id it saw in a `Last-Event-ID` header.
4. A line starting with **`:`** is a comment. The browser ignores it, which makes it the perfect heartbeat.

## Step 3: changes in this subject — Postgres LISTEN/NOTIFY, honestly
<!-- bite: 02c9ee88-b389-4590-ae53-3da61ec9856b -->

On one server, where do "changes" come from? Express used an in-memory listener set and published from its services. This subject's idiom is different, and it's better in one way: the change and the notification can live in the **same transaction**. When an order is paid or its status changes, the service runs `SELECT pg_notify('orders', '<json>')` on its transaction connection. Postgres delivers the notification to every `LISTEN`ing connection **at commit** — never for a rolled-back change, never twice for one commit.

One honesty point decides the shape: **a pooled connection cannot hold a `LISTEN`.** `add_listener` ties the subscription to that one connection for as long as it listens. A connection borrowed from the pool would have to be held forever (wasting the pool slot, and breaking the moment it was returned and reused for queries). So the hub owns a **dedicated connection** of its own, opened in the lifespan beside the pool, used for nothing else:

`app/kitchen/listen_hub.py`:

```python
import asyncio
import json

import asyncpg


class PgListenHub:
    """One dedicated LISTEN connection per process; publishers notify inside their transactions."""

    def __init__(self, dsn: str):
        self._dsn = dsn
        self._conn: asyncpg.Connection | None = None
        self._listeners: set = set()

    async def start(self) -> None:
        self._conn = await asyncpg.connect(self._dsn)
        await self._conn.add_listener("orders", self._on_notify)

    def _on_notify(self, conn, channel: str, payload: str) -> None:
        event = json.loads(payload)
        for listener in self._listeners:      # listener is a Queue.put_nowait: it never blocks
            listener(event)

    def subscribe(self, listener):
        self._listeners.add(listener)
        return lambda: self._listeners.discard(listener)

    async def publish(self, conn, event: dict) -> None:
        await conn.execute("SELECT pg_notify('orders', $1)", json.dumps(event))

    async def close(self) -> None:
        if self._conn is not None:
            await self._conn.remove_listener("orders", self._on_notify)
            await self._conn.close()
```

Publishers call `await hub.publish(conn, {...})` on the connection already inside their transaction — `settle` in Background Jobs 1's transaction, and the orders service's status change — so a notification exists exactly when its change commits. Part 2 swaps this hub's innards for Redis pub/sub (many servers) behind the same `subscribe`/`publish` shape; the stream route won't care.

## Step 3 (continued): the stream route
<!-- bite: 6ab9fdca-bd54-4ffe-bbcb-d39d6d894a58 -->

`app/kitchen/sse.py`, a tiny helper that knows the format — a plain function, testable in milliseconds:

```python
import json


def sse(event: str, data: object, event_id: str | None = None) -> str:
    lines = []
    if event_id is not None:
        lines.append(f"id: {event_id}")
    lines.append(f"event: {event}")
    lines.append(f"data: {json.dumps(data, separators=(',', ':'))}")
    return "\n".join(lines) + "\n\n"
```

(`json.dumps` never produces a raw newline inside its output — newlines in strings become `\n` — so the `data:` is always one line, which keeps the format safe.)

The route, in `app/kitchen/routes.py`, mounted per version like every other feature (one more operation per mount: contract pin 98 → **101**). For this lesson it sits behind the `kitchen:watch` permission with the normal header dependency (new policy action, staff only — Authorization 1's gap test covers the `RULES` entry); part 2 replaces the header check with one-use tickets so a browser's `EventSource` can log in:

```python
@kitchen_router.get("/kitchen/orders/stream")
async def kitchen_stream(staff: AuthUser = Depends(require_permission("kitchen:watch"))):
    queue: asyncio.Queue = asyncio.Queue()

    async def events():
        yield "retry: 3000\n\n"                       # if we disconnect, reconnect after 3 s
        unsubscribe = hub.subscribe(queue.put_nowait) # subscribe FIRST (step 4's gap)
        try:
            snapshot = await orders_service.open_for_kitchen()
            yield sse("snapshot", [present_kitchen_order(o) for o in snapshot])
            while True:
                try:
                    event = await asyncio.wait_for(queue.get(), timeout=25)
                except TimeoutError:
                    yield ": ping\n\n"                # heartbeat comment: proxies stay happy
                    continue
                yield sse(event["type"], event["data"], event.get("id"))
        finally:
            unsubscribe()                             # runs on disconnect, cancellation, or error

    return StreamingResponse(
        events(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache, no-transform", "X-Accel-Buffering": "no"},
    )
```

Read the moving parts:

1. **`StreamingResponse` with an async generator** is FastAPI's SSE spelling: each `yield` is a chunk written to the still-open response. Nothing is collected first; the response simply never ends until the generator does.
2. **The heartbeat every 25 seconds** matters more than it looks. Proxies and load balancers close connections that have been quiet for a while (often 60 seconds). A quiet kitchen at 3 p.m. would be disconnected again and again. A comment line every 25 seconds keeps it awake.
3. **Disconnect clean-up lives in `finally`.** When the tablet goes away — tab closed, Wi-Fi dropped, plug pulled — Starlette cancels the generator, and `finally` unsubscribes the queue. Forget it, and every disconnected screen leaves a queue in the hub's listener set forever, still being fed events nobody reads; a few days of that, and the server runs out of memory. **Every open must have a close**, and in generator-shaped code the `finally` is where the close lives.
4. **`X-Accel-Buffering: no`** tells nginx-style proxies not to hold events back. Without it, a proxy may buffer your stream and deliver it in batches, minutes late.

## Seeing the kitchen stream
<!-- bite: 6843c6b7-e893-46b6-95f7-f349f271f94d -->

One connection's day, including the moment the Wi-Fi drops.

![The kitchen stream: the tablet opens the stream route; the async generator first yields a snapshot of every open paid order from Postgres, then each order.paid and order.status event as it happens (delivered over a dedicated LISTEN connection), with a ping heartbeat every 25 seconds; if the Wi-Fi drops the generator is cancelled and its subscription released, and EventSource reconnects after the retry interval starting again from a snapshot](../../../images/fa-sse-stream.svg)

## Step 4: never miss an order
<!-- bite: b6777af5-9665-4142-b740-7b2c67c9fc23 -->

The tablet's Wi-Fi drops for 20 seconds. In that time, two orders are paid. `EventSource` reconnects. Did the kitchen miss them?

`LISTEN/NOTIFY` doesn't store messages: if you weren't listening when it was sent, it's gone. So the stream starts with a **snapshot**: the full list of open, paid orders, straight from Postgres. Then it sends changes.

On every connection, including every reconnection, the screen gets the whole truth first. It throws away what it had and draws the snapshot. The two missed orders are in it. Nothing is lost, and we didn't need to store every event in a replay log.

One small gap: an order paid in the instant *between* reading the snapshot and subscribing would be in neither. That's why the route above subscribes **before** reading the snapshot, queuing any events that land during the read: subscribe first (holding events in the queue), then read the snapshot, then send the snapshot and drain the queue. The screen may get an event for an order already in the snapshot, so it must handle "update order 42" by replacing, not adding a second card. Handling duplicates gracefully is cheaper than preventing them perfectly.

What about `Last-Event-ID`? A system that keeps every event (Redis Streams can, and we'll meet them in [[backend/frameworks/fastapi/07-more-than-one-service/062-splitting-out-a-microservice-2|Splitting Out a Microservice 2]]) can use it to send just what was missed. For a kitchen with maybe 30 open orders, a fresh snapshot is simpler and always right.

## The Python in this lesson
<!-- bite: 03669ae5-afb6-42d3-94c6-1d7de03c12ae -->

1. **`asyncpg.connect(dsn)` + `add_listener(channel, callback)`**: A dedicated connection (not from the pool) holding the subscription. The callback runs on the event loop when `pg_notify` fires, which is why it only does `put_nowait` into queues.
2. **`SELECT pg_notify('orders', $1)` inside a transaction**: Notifications deliver at commit, so subscribers can never chase a change that rolled back.
3. **`StreamingResponse(async_gen, media_type="text/event-stream")`**: Each `yield` becomes one chunk on the wire as it's produced.
4. **`asyncio.wait_for(queue.get(), timeout=25)`**: The heartbeat beat — wake every 25 seconds to emit a comment if nothing happened, so the loop never blocks forever on an idle queue.
5. **`finally: unsubscribe()` in a generator**: Runs on client disconnect (Starlette cancels the generator) exactly as on normal exhaustion — the one place clean-up can't be skipped.

## Your project so far
<!-- bite: b95502c4-645d-4600-88f0-bcab12f35b73 -->

```text
mama-put/
├── openapi.json                  ← regenerated: 101 operations (kitchen stream x3 mounts)
└── app/
    ├── factory.py                ← lifespan opens the dedicated LISTEN connection, closes it at shutdown
    ├── auth/
    │   └── policy.py             ← NEW action: kitchen:watch (staff)
    ├── kitchen/
    │   ├── sse.py                ← NEW: sse() formatter (id/event/data lines)
    │   ├── listen_hub.py         ← NEW: PgListenHub (dedicated connection, subscribe/publish)
    │   ├── presenter.py          ← NEW: present_kitchen_order (only what a wall screen should show)
    │   └── routes.py             ← NEW: GET /kitchen/orders/stream (snapshot, then changes)
    ├── orders/
    │   └── service.py            ← open_for_kitchen(); publishes order.status inside its transaction
    └── payments/
        └── service.py            ← settle publishes order.paid inside its transaction
```

Only the new and changed files are shown. The stream works on one server for now.

## Common mistakes
<!-- bite: 932e6c24-6c4e-41c3-a895-34ba6042f63e -->

1. **Polling when you mean "tell me".** Thousands of requests saying "nothing new".
2. **No heartbeat.** Proxies close quiet connections, and the screen silently stops getting orders.
3. **No clean-up on disconnect.** Every disconnect leaks a subscription. In generator code, that's a missing `finally`.
4. **Trusting the live feed alone.** `NOTIFY` forgets. Send a snapshot on every connection.
5. **Listening on a pooled connection.** It gets recycled mid-subscription. `LISTEN` gets its own connection, held by the hub.
6. **Choosing WebSockets for one-way updates.** SSE is simpler and stays inside normal HTTP.

## Check your understanding
<!-- bite: a59ddfde-888f-49c9-9f1a-344268cf56f9 -->

Try each one before you open the answer.

1. <!-- q: open id="43641db9" -->
   Why SSE instead of WebSockets for the kitchen screen?

   <details><summary>Answer</summary>

   The screen only listens; actions are ordinary `PATCH` requests. SSE is plain HTTP, so auth, logging and proxies work as they are, and `EventSource` reconnects by itself. WebSockets add a second protocol for a two-way channel we don't need.

   </details>

2. <!-- q: exact id="debf7135" answer="43200" accept="43,200" -->
   A tablet polls `GET /v2/orders` every 2 seconds, all day. How many requests is that in 24 hours?

   <details><summary>Answer</summary>

   30 a minute (60 ÷ 2) × 60 × 24 = 43,200, nearly all answering "nothing new".

   </details>

3. <!-- q: open id="5f4adcec" -->
   The Wi-Fi drops for a minute and three orders are paid. How does the kitchen find out about them?

   <details><summary>Answer</summary>

   When it reconnects, the stream starts with a snapshot of every open, paid order from Postgres, and the three are in it. Nothing depends on having heard the live events.

   </details>

4. <!-- q: mcq id="00aa100d" -->
   Why does the stream write `: ping` every 25 seconds?

   - [x] So proxies don't close the quiet connection
   - [ ] To tell the screen the time
   - [ ] To ask the browser if it's still there
   - [ ] To refresh the snapshot

   <details><summary>Answer</summary>

   A line starting with `:` is a comment the browser ignores. It keeps the connection busy, so proxies and load balancers don't close it as idle.

   </details>

5. <!-- q: open id="ab9a5f4c" -->
   What would happen, over a week, if the stream generator forgot its `finally: unsubscribe()`?

   <details><summary>Answer</summary>

   Every disconnected screen would leave its queue in the hub's listener set. Memory would climb all week as events accumulated for readers who are gone, the server would keep feeding dead queues, and eventually it would slow down or crash.

   </details>

## Practice
<!-- bite: 67c11f80-6944-4f4c-84df-c3c936cdb932 -->

1. Open the stream with `curl -N` (with a staff token) and pay for an order in another terminal.
2. Note the `finally` already subscribes before the snapshot; verify with two terminals that an order paid during a slow snapshot read still appears (screen upsert semantics handle the possible duplicate).

**Done when** the paid order appears in the `curl` output within a second, `: ping` lines arrive every 25 seconds, and stopping `curl` removes the subscription (log the hub's listener count on unsubscribe and watch it return to its starting value).

## Before moving on
<!-- bite: 84de9221-d8c2-49d2-bb2f-d2530da3bf60 -->

The kitchen hears about every paid order the moment it happens, the connection stays alive, and a reconnect never loses an order.

But three things are missing: a browser's `EventSource` can't send our `Authorization` header, the events only reach screens on the same server, and customers have no stream of their own.

**Next:** [[backend/frameworks/fastapi/05-what-real-products-need/049-real-time-2|Real-time Updates 2: Logins, Many Servers and Customers]]. One-use stream tickets, Redis pub/sub across servers, and an "is my food ready?" stream for Ada.

## Related
<!-- bite: ad6b4402-d22b-40f4-929e-0eaab5d4dd5a -->

- [[backend/02-networking-and-protocols/index|Networking and Protocols]] — long-lived connections, SSE and WebSockets in any framework
- [[backend/frameworks/fastapi/05-what-real-products-need/047-short-links-2|Previous: Short Links 2]]

## About this lesson
<!-- bite: 94f2bf26-cb7c-42f4-8f90-2fa938e81464 -->

- **Not run yet:** written from [[backend/frameworks/express/05-what-real-products-need/048-real-time-1|Real-time Updates 1]] in FastAPI/Starlette idiom, and not run. Adaptations pinned: changes ride Postgres `LISTEN`/`NOTIFY` on a **dedicated** asyncpg connection owned by the hub (a pooled connection cannot hold a `LISTEN`), published with `pg_notify` inside the paying/status-changing transaction so delivery happens at commit; the stream is a `StreamingResponse` over an async generator that subscribes before reading the snapshot, heartbeats with `: ping` comments every 25 s, and cleans up in `finally` when Starlette cancels it on disconnect. The kitchen route (×3 mounts) takes the contract pin 98 → 101, behind a new `kitchen:watch` staff action; part 2 swaps the header dependency for tickets. Live-check risks: asyncpg listener callback threading guarantees, generator cancellation actually reaching `finally` in the installed Starlette, `StreamingResponse` behaviour through this subject's middleware stack, and `pg_notify` payload size limits on the event JSON.
- **Level:** Advanced. Lesson 48, part 1 of 2 on real-time updates, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers polling, long polling, SSE and WebSockets compared, the SSE format, a stream in FastAPI with `retry`, heartbeats and `finally` clean-up, Postgres LISTEN/NOTIFY on a dedicated connection, and "snapshot, then changes".
