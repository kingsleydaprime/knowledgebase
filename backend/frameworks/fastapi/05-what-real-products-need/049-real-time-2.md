---
id: 6f34c68c-5f5d-4814-8e03-fd1250036415
---

# Real-time Updates 2: Logins, Many Servers and Customers

**Publish/subscribe is a way of sending messages where the sender publishes to a named channel and every subscriber to that channel gets a copy, without the sender knowing who's listening.**

## Before you start
<!-- bite: 602ad89a-507b-4076-974c-5e905780794d -->

You should have the kitchen stream from [[backend/frameworks/fastapi/05-what-real-products-need/048-real-time-1|Real-time Updates 1]].

After this lesson you will be able to:

1. Log a browser in to a stream when `EventSource` can't send an `Authorization` header.
2. Make it work with several servers, using redis-py pub/sub behind part 1's hub shape.
3. Stream an order's progress to the customer who placed it, and test streams for leaks.

## What pub/sub is
<!-- bite: 9f78ff8a-c6b3-469d-bbe2-57681e648db4 -->

The kitchen stream works on one server. But the browser can't send our login header, and with two servers the payment can land on one while the screen listens on the other. So how do events reach every screen, safely? Redis has it built in.

This is part 2 of 2. We add one-use stream tickets, move the events onto Redis pub/sub, add a customer stream, and test it all.

## Where we stopped
<!-- bite: 709e59b7-f16e-49a1-8d73-2287e5ba5b90 -->

Part 1 streams orders to the kitchen with a Postgres `LISTEN` hub. On one database that hub actually hears across processes — but it ties the feed's life to that database: restart or split the database and the feed dies with it, and every server must be `LISTEN`ing on the same one. And the browser still can't log in to the stream the way every other route expects. Both problems want a shared bus and a ticket.

## Terms used in this lesson
<!-- bite: 5de57561-9dd0-4af3-9d6a-fa147bdb32cd -->

1. **Publish/subscribe (pub/sub)**: This is a messaging style where publishers send messages to a named channel, and every subscriber to that channel receives them. Redis has it built in.
2. **Fan-out**: This is one event being sent to many listeners.

## Step 1: logging in a browser stream
<!-- bite: 6b86b5b6-0641-4f37-a1c5-ce69a578b80e -->

Here's a snag. Every route uses `Authorization: Bearer <token>`. The browser's `EventSource` **can't send custom headers**. Its only option is `new EventSource(url)`.

Three ways out:

1. **Put the access token in the URL**: `?token=eyJ...`. Don't. URLs end up in server logs, proxy logs and browser history, and the token is a 15-minute key to the account.
2. **Use a fetch-based SSE client** in the browser, which can send headers. It works, and some teams prefer it. You lose `EventSource`'s built-in reconnection unless the library rebuilds it.
3. **A short-lived, one-use stream ticket.** The screen asks for a ticket with its normal token, then opens the stream with the ticket.

We'll do 3, because it keeps `EventSource` and keeps tokens out of URLs. Tickets live in the limits Redis from Caching with Redis 2 (`REDIS_URL`, the `noeviction` store — a ticket evicted early is a screen that can't connect, and shared eviction pressure is exactly what that store refuses):

```python
# POST /kitchen/stream-tickets  (normal Bearer auth behind kitchen:watch)
@kitchen_router.post("/kitchen/stream-tickets", status_code=201)
async def create_ticket(staff: AuthUser = Depends(require_permission("kitchen:watch"))):
    ticket = secrets.token_urlsafe(24)
    await limits_client.set(f"ticket:{ticket}", json.dumps({"kind": "kitchen"}), ex=30)
    return {"data": {"ticket": ticket, "expires_in_seconds": 30}}
```

and the dependency that redeems one — replacing part 1's header dependency on the stream route, with the permission staying where it belongs (at issuance):

```python
async def require_stream_ticket(request: Request) -> dict:
    ticket = request.query_params.get("ticket", "")
    stored = await limits_client.getdel(f"ticket:{ticket}") if ticket else None
    if stored is None:
        raise AppError("unauthenticated", "bad-stream-ticket", "Ask for a new stream ticket.")
    return json.loads(stored)
```

`getdel` reads and deletes in one command, so two requests can't both use it. The ticket is still in a URL, so it might be logged, but look at what it's worth to anyone who finds it: it worked for 30 seconds, and only once.

When `EventSource` reconnects after a drop, it reuses the same URL, with the ticket that's already been used, and gets a 401. So the screen's code listens for the error, fetches a new ticket, and opens a new `EventSource`:

```js
// on the kitchen screen (browser JavaScript)
async function connect() {
  const { data } = await api.post("/v2/kitchen/stream-tickets");
  const source = new EventSource(`/v2/kitchen/orders/stream?ticket=${data.ticket}`);
  source.addEventListener("snapshot", (e) => drawAll(JSON.parse(e.data)));
  source.addEventListener("order.paid", (e) => upsertCard(JSON.parse(e.data)));
  source.addEventListener("order.status", (e) => upsertCard(JSON.parse(e.data)));
  source.onerror = () => {
    source.close();
    setTimeout(connect, 3000);
  };
}
connect();
```

## Seeing a ticket redeemed once
<!-- bite: 886b369b-7057-46ba-8855-b084389eb173 -->

The ticket's whole life, from issuance to the 401 that makes the screen fetch a new one.

![A one-use stream ticket: the kitchen screen asks POST /stream-tickets with its normal Bearer token and the kitchen:watch permission; the server stores a random ticket in the queue Redis for 30 seconds and reads it with GETDEL at connect time, so it works exactly once and a logged URL is worthless by the time anyone reads it; a reconnect fetches a fresh ticket instead of reusing a dead one](../../../images/fa-ticket-once.svg)

## Step 2: more than one server
<!-- bite: 6d1c35a6-4ae4-4fe7-8a90-65292c91cf33 -->

So far, the hub could be a simple set of queue-putters fed by one process's `LISTEN`. Then think about two servers behind a load balancer:

1. The kitchen tablet is connected to **server A**.
2. Paystack's webhook for Ada's payment lands on **server B**.
3. Server B marks the order paid and tells *its* listeners. It has none for that tablet. The tablet, on A, hears nothing.

Each server only knows its own connections. So the news must go through something they all share, and that's Redis **pub/sub**: B **publishes** "order 42 paid" to a channel; A and B both **subscribe** to that channel; each passes it on to its own screens.

The hub from part 1 keeps its shape (`subscribe` returns an unsubscribe; services publish events) and swaps its innards. `app/kitchen/kitchen_events.py`, on redis-py's async pubsub:

```python
import asyncio
import json
import redis.asyncio as redis


class RedisKitchenEvents:
    def __init__(self, client: redis.Redis):
        self._publisher = client                 # publish-capable connection
        self._listeners: set = set()
        self._pubsub = client.pubsub()           # subscribe-only connection (its own)
        self._task: asyncio.Task | None = None

    async def start(self) -> None:
        await self._pubsub.subscribe("kitchen")
        self._task = asyncio.create_task(self._pump())

    async def _pump(self) -> None:
        async for message in self._pubsub.listen():
            if message["type"] != "message":
                continue                        # subscribe confirmations and such
            event = json.loads(message["data"])
            for listener in list(self._listeners):
                listener(event)                 # Queue.put_nowait; never blocks the pump

    async def publish(self, event_type: str, data: object) -> None:
        event = {"type": event_type, "data": data, "id": f"{time.time_ns()}"}
        await self._publisher.publish("kitchen", json.dumps(event))

    def subscribe(self, listener):
        self._listeners.add(listener)
        return lambda: self._listeners.discard(listener)

    async def close(self) -> None:
        if self._task is not None:
            self._task.cancel()
        await self._pubsub.aclose()
```

The design keeps Redis connections fixed: **one** subscription per server, however many screens are watching. Each screen is just an entry in the `_listeners` set. A hundred screens don't mean a hundred Redis connections.

The subscriber (`pubsub`) needs its own connection because, once a Redis connection subscribes, it can only receive messages. Normal commands on it fail. In redis-py that's expressed by the `client.pubsub()` object holding its own connection from the pool — one per server, for its lifetime in the lifespan.

Which Redis? Pub/sub messages aren't stored, so eviction doesn't matter, but use the limits Redis anyway (`REDIS_URL`). The cache Redis is allowed to go down without harm; the kitchen feed shouldn't be.

**Publishing.** In the payments service, where `settle` returns `"paid"` (after its transaction commits — publishing inside the transaction was `pg_notify`'s trick; Redis has no commit hook, so publish *after*): `await kitchen_events.publish("order.paid", present_kitchen_order(order))`. And in the orders service after a status change, `publish("order.status", {"id": ..., "status": ...})`. `settle` also runs in the worker (Background Jobs 2's hourly check), and that's fine: the worker publishes to the same Redis channel, and every API server passes it on. Anything that can publish to Redis can reach the kitchen.

If the publish fails, the order is still paid; the kitchen just doesn't hear about it until its next snapshot. That's why the snapshot matters: the live feed is a convenience on top of the truth, never the truth itself. (For extra safety, the screen can reconnect every few minutes on purpose, which gets a fresh snapshot.)

`present_kitchen_order` sends what the kitchen needs (order id, dish, quantity, when it was paid, the customer's first name for calling out) and nothing else. No phone numbers on a tablet hanging on a wall that anyone in the shop can read.

## Seeing pub/sub
<!-- bite: a84fd764-92f9-44d9-9d4e-c8e7fd0258c9 -->

The trace from the first quiz question, as a picture.

![Two servers, one feed: Paystack's webhook reaches server B, whose settle publishes order.paid on the Redis channel kitchen; Redis sends it to each server's single subscription; server A loops over its set of listeners and the kitchen tablet connected to A gets the event](../../../images/fa-pubsub.svg)

## Seeing why the snapshot still matters
<!-- bite: e0a5ef62-f680-451d-8226-81412e24223d -->

Pub/sub keeps nothing, so the snapshot is still the truth on every (re)connect.

![Why the snapshot matters even with pub/sub: a tablet that reconnects at event 120 was not subscribed while events 1 to 119 were published, and Redis pub/sub kept nothing, so the stream starts from Postgres truth (the snapshot) and only then follows the live channel, instead of trusting a backlog that was never recorded](../../../images/fa-hub-lag.svg)

## Step 3: limits and the rest of the app
<!-- bite: a208d9a1-57b9-4b4f-9e6a-6acb7613f7f8 -->

A stream holds a connection open for hours. A few things to check:

1. **Timeouts.** Nothing in this app's stack kills a slow *response* (Security 2 put request-arrival timeouts on the server); a proxy in front may have its own response timeout; the heartbeat keeps most of them happy, and Production Config lessons set the proxy up properly.
2. **Compression.** If you ever add compression middleware, it buffers output to compress it, and events get held back. Skip it for `text/event-stream`, or let the proxy compress.
3. **Rate limits.** Opening a stream is one request, but the ticket route should be rate-limited like login, so nobody can make thousands of tickets. It rides Security 1's limiter (now Redis-backed) like the login route.
4. **Connection count.** Each open stream is a socket. Count them (a number on the hub that goes up on subscribe and down on unsubscribe) so Observability 2 can graph it, and so a leak shows up as a line that only goes up.
5. **Shutting down.** When the server stops, the lifespan sets the hub's stop, cancels the pump task, and ends every open stream (cancelling the generators) so screens reconnect to a healthy server, instead of waiting for a timeout.

## Step 4: a stream for customers too
<!-- bite: 658f67b9-b983-4489-886f-7795aefbfa00 -->

Ada would like to see "Your order is being cooked... Ready!" on her phone. Same building blocks:

1. `GET /orders/{order_id}/stream`, with a ticket that also records the order id. The ticket route is `POST /orders/{order_id}/stream-tickets` behind `require_user`, and it calls `orders_service.get(actor, order_id)` first — so the 404-hiding ownership rule from Authorization 2 decides who may even ask, and the ticket payload is `{"kind": "order", "order_id": 42}`.
2. A snapshot first (the order's current status), then `order.status` events **for that order only**: the generator checks `event["data"]["id"] == order_id` before yielding.
3. Close the stream from the server when the order is `collected` (the generator returns after yielding that event). There's nothing more to say.

Filtering by order id on each server is fine at Mama Put's size. A very large system would use a channel per order (`order:42`) instead, so servers only receive what their listeners care about.

Three routes across three mounts (kitchen ticket, order ticket, customer stream) take the contract pin 101 → **110** on regeneration.

## Step 5: testing
<!-- bite: 65f01f41-78fc-480f-9320-0461fb99061b -->

1. **The format** is a pure function: test that `sse("order.paid", {...}, "1")` returns exactly `id: 1\nevent: order.paid\ndata: {...}\n\n`.
2. **`RedisKitchenEvents`** gets an in-memory version for tests (a set of listeners, no Redis), with the same `publish`/`subscribe` — Testing 1's fake-first habit.
3. **The route**: Testing 1's transport can stream (`client.stream(...)` with `ASGITransport`): open the kitchen stream with a ticket, read the first chunk, check it holds the snapshot. Then publish an event through the in-memory hub and check it arrives. Then close the response and check the hub's listener count went back to zero, which is the leak test.
4. **Tickets**: a ticket works once; the second use is 401 `bad-stream-ticket`; a ticket older than 30 seconds is 401 (fake the clock, or set the TTL to 1 in the test).

## The Python in this lesson
<!-- bite: c0b187ce-bcb8-4086-853d-0b9c03e4aef3 -->

1. **`secrets.token_urlsafe(24)`**: A cryptographically random ticket (~192 bits from 24 bytes). Randomness is the whole credential here, so it comes from `secrets`, never `random`.
2. **`await client.getdel(key)`**: redis-py's spelling of `GETDEL` — get-and-delete in one server-side step, so two simultaneous connects can't both redeem one ticket.
3. **`async for message in pubsub.listen()`**: The async iterator over incoming pub/sub messages; subscribe confirmations arrive as messages with `type != "message"` and are skipped.
4. **`asyncio.create_task(self._pump())`**: The pump runs as a lifespan-owned task beside the app, exactly like Background Jobs 1's flush loop — started in `start()`, cancelled in `close()`.
5. **`client.pubsub()`**: A dedicated subscribe-only connection from the pool, separate from the publishing client by construction.

## Your project so far
<!-- bite: fe12b256-6933-4184-b6c0-7f3279fcad43 -->

```text
mama-put/
├── openapi.json                  ← regenerated: 110 operations (tickets + customer stream x3)
└── app/
    ├── factory.py                ← lifespan starts the Redis hub pump; shutdown closes streams first
    ├── kitchen/
    │   ├── kitchen_events.py     ← NEW: RedisKitchenEvents (one subscription per server, pump task)
    │   ├── tickets.py            ← NEW: require_stream_ticket (GETDEL, 30 s, one use)
    │   └── routes.py             ← POST /kitchen/stream-tickets, customer stream route
    ├── orders/
    │   ├── service.py            ← publish() calls after settle/status commits
    │   └── routes.py             ← POST /orders/{id}/stream-tickets, GET /orders/{id}/stream
    └── payments/
        └── service.py            ← settle publishes order.paid (worker publishes too)
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: b073b64a-ab31-40d6-b853-08dbbcbe11f2 -->

1. **Access tokens in the URL.** They end up in logs. Use a short, one-use ticket.
2. **In-memory events with more than one server.** The event happens on one server and the screen is on another. Go through Redis.
3. **One Redis subscription per screen.** Subscribe once per server and fan out in memory.
4. **Publishing before the commit.** Redis has no commit hook; publish after the transaction, and let the snapshot cover the gap.
5. **Sending more than the screen needs.** A wall tablet is a public place.

## Check your understanding
<!-- bite: db6d95e8-115c-4e92-9996-23767a606c1b -->

Try each one before you open the answer.

1. <!-- q: open id="e476c09e" -->
   The tablet is on server A; the payment webhook arrives at server B. Trace how the order reaches the tablet.

   <details><summary>Answer</summary>

   B's `settle` returns `"paid"` and publishes `order.paid` to the `kitchen` channel in Redis. Redis sends it to every subscriber, including A's one subscription. A's pump loop calls its listeners, and the tablet's queue gets the event into its open stream.

   </details>

2. <!-- q: mcq id="0b273086" -->
   Why can't the stream route use `require_user`, like every other route?

   - [x] EventSource can't send an Authorization header
   - [ ] Streams don't need a login
   - [ ] require_user is too slow for streams
   - [ ] The kitchen has no user account

   <details><summary>Answer</summary>

   `require_user` reads the `Authorization` header, and `EventSource` can't send one. The screen trades its normal token for a one-use, 30-second ticket.

   </details>

3. <!-- q: mcq id="20ac3440" -->
   Why put a short ticket in the stream URL instead of the access token itself?

   - [x] URLs end up in logs; a one-use 30-second ticket is useless by then
   - [ ] Tokens are too long for URLs
   - [ ] Tickets are faster to check
   - [ ] The token would expire mid-stream

   <details><summary>Answer</summary>

   URLs end up in logs, browser history and proxies. A ticket that works once, for 30 seconds, is useless by the time anyone reads it there.

   </details>

4. <!-- q: exact id="6756d34f" answer="1" accept="one" -->
   A server has 40 kitchen and customer screens connected. With "subscribe once per server and fan out in memory", how many Redis subscriptions does that server hold for the kitchen channel?

   <details><summary>Answer</summary>

   1. Each screen is just a listener in the server's set.

   </details>

5. <!-- q: open id="597a2338" -->
   Why does the ticket dependency use `getdel` to read a ticket?

   <details><summary>Answer</summary>

   It gets and deletes the ticket in one command, so only one request can ever use it. A separate get then delete would let two requests in between.

   </details>

## Practice
<!-- bite: 0e940062-e35e-4aa2-9cea-2705f6551506 -->

1. Write the customer stream, `GET /orders/{id}/stream`, with tickets that record the order id, the ownership check at issuance, filtering, and closing when the order is collected.
2. Count open streams, and show the number on the admin queues route from Background Jobs 2.
3. On shutdown, end every open stream before the server stops, so screens reconnect elsewhere.
4. Write the tests from step 5, including the leak test.
5. Close the gap [[backend/frameworks/fastapi/05-what-real-products-need/047-short-links-2|Short Links 2]] left open: when staff disable a link, publish its code on a `links` channel, and have every server delete it from its local cache at once instead of within 30 seconds.

**Done when** a test payment makes a card appear on the kitchen screen within a second without anyone refreshing, it still works with two servers on different ports (screen on one, webhook sent to the other), turning the Wi-Fi off and on shows every order paid in between, a used ticket gets 401, and the open-streams count goes back to zero after closing every tab.

## Before moving on
<!-- bite: 960db9ac-ebf9-4f09-8f08-17b697255d8a -->

The kitchen now hears about every paid order the moment it happens, across any number of servers, and never misses one, because each connection starts from the truth.

Mama now has riders of her own, and customers want to talk to them: "the gate is on the left", "I'm outside". A stream only talks one way. A conversation needs both directions on one connection.

**Next:** [[backend/frameworks/fastapi/05-what-real-products-need/050-websockets-1|WebSockets 1: A Chat Between Ada and Her Rider]]. Logging in before the upgrade, a checked message protocol, and messages stored once, in order.

## Related
<!-- bite: ee971f36-5718-47be-9df0-782f409eb952 -->

- [[backend/frameworks/fastapi/05-what-real-products-need/048-real-time-1|Previous: Real-time Updates 1]]
- [[backend/frameworks/fastapi/05-what-real-products-need/044-caching-1|Caching with Redis 1]] — the other Redis, and why the feed doesn't use it
- [[backend/frameworks/fastapi/04-who-can-do-what/028-authorization-1|Authorization 1]] — `kitchen:watch` in the policy table
- [[backend/frameworks/fastapi/07-more-than-one-service/062-splitting-out-a-microservice-2|Splitting Out a Microservice 2]] — Redis Streams, which keep events instead of forgetting them

## About this lesson
<!-- bite: 7547afc4-3f92-4bd1-908b-9070fe8f5a9a -->

- **Not run yet:** written from [[backend/frameworks/express/05-what-real-products-need/049-real-time-2|Real-time Updates 2]] in FastAPI/redis-py idiom, and not run. Adaptations pinned: tickets are `secrets.token_urlsafe(24)` values in the limits Redis (`REDIS_URL`), redeemed with redis-py `getdel` by a dependency, issued only after the `kitchen:watch` permission (kitchen) or the ownership-hiding `orders.get` check (customer) has passed; cross-server fan-out is redis-py's async `pubsub` behind part 1's hub shape — one subscription per process, a pump task owned by the lifespan, publishing after commit since Redis has no transaction hook (the snapshot covers publish failures, as before). The three new routes ×3 mounts take the contract pin 101 → 110. `LISTEN`/`NOTIFY` would have crossed processes on one database; the feed moves to the shared bus so it survives that database being restarted or split, at the honest cost of publishing after commit instead of inside the transaction. Live-check risks: redis-py `pubsub.listen()` message shapes and `aclose()` semantics in the installed version, pump-task cancellation at shutdown, `getdel` availability, and streaming reads through the `ASGITransport` test transport.
- **Level:** Advanced. Lesson 49, part 2 of 2 on real-time updates, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers one-use stream tickets with `getdel`, redis-py pub/sub with one subscription per server and fan-out in memory, limits on long-lived connections, a customer stream, and testing streams for leaks.
