---
id: 7fb31ea9-d972-4d61-848f-804ccaecc8a7
---

# Real-time Updates 2: Logins, Many Servers and Customers

**Pub/sub is a middlebox that copies each published message to every subscriber, keeping nothing.**

## Before you start
<!-- bite: 2c89957c-03f7-4cca-9b7d-c1129ac19165 -->

You should have the kitchen SSE stream from [[backend/frameworks/flask/05-what-real-products-need/048-real-time-1|Real-time Updates 1: A Stream for the Kitchen]], and the limits Redis from Caching with Redis 2.

After this lesson you will be able to:

1. Give browsers a one-use, 30-second stream ticket redeemed with GETDEL — tokens never in URLs.
2. Fan events across servers with one Redis pub/sub subscription per process, publishing after commit.
3. Stream one customer's order status behind a ticket whose ownership was checked at issuance.

## What pub/sub is
<!-- bite: b495c74c-592d-44bc-b003-2ae681dac46b -->

Part 1's stream needs an `Authorization` header — which a browser's `EventSource` cannot send — and only hears its own server's news. So how does a screen log in to a stream, how do two servers share one feed, and how does Ada watch her own order? Publishers don't know who listens; subscribers don't know who published. That decoupling is exactly what many servers need — and its forgetfulness (nothing is stored) is why the snapshot from part 1 remains the truth underneath.

This is part 2 of 2. Tickets, the Redis hub swap, limits, and the customer stream.

## Where we stopped
<!-- bite: fef9cfd2-cbaa-4b85-84b6-4e9f6037d85a -->

Part 1 left two holes. The stream route checks the normal `Authorization` header, which `EventSource` physically cannot send (it only opens a URL). And the LISTEN hub only knows its own process's transactions: with two servers, the tablet connected to A never hears about the payment settled on B.

## Terms used in this lesson
<!-- bite: 6740e70c-d48f-4308-8e90-6d6d25aaa6f0 -->

1. **Stream ticket**: This is a random, short-lived, one-use credential for opening one stream. It is fetched with the real token, then spent at connect time.
2. **GETDEL**: This is Redis's read-and-delete in one command. Two connect attempts with the same ticket cannot both succeed, because the second read finds nothing.
3. **Publish-after-commit**: This is announcing a change only once its transaction has committed, because Redis has no commit hook to tie a publish to. The snapshot covers anything the gap loses.

## Step 1: logging in a browser stream
<!-- bite: f6b65daf-a1c4-430c-a839-952624a89cec -->

Here's a snag. Every route uses `Authorization: Bearer <token>`. The browser's `EventSource` **can't send custom headers**. Its only option is `new EventSource(url)`.

Three ways out:

1. **Put the access token in the URL**: `?token=eyJ...`. Don't. URLs end up in server logs, proxy logs and browser history, and the token is a 15-minute key to the account.
2. **Use a fetch-based SSE client** in the browser, which can send headers. It works, and some teams prefer it. You lose `EventSource`'s built-in reconnection unless the library rebuilds it.
3. **A short-lived, one-use stream ticket.** The screen asks for a ticket with its normal token, then opens the stream with the ticket.

We'll do 3, because it keeps `EventSource` and keeps tokens out of URLs. Tickets live in the limits Redis from Caching with Redis 2 (`REDIS_URL`, the `noeviction` store — a ticket evicted early is a screen that can't connect, and shared eviction pressure is exactly what that store refuses). The store is two commands behind a tiny protocol, `app/shared/tickets.py`:

```python
class RedisTicketStore:
    """One-use tickets in the limits Redis: SET with EX, redeemed with GETDEL."""

    def __init__(self, client):
        self._client = client

    def set(self, key: str, payload: dict, ttl_seconds: int = 30) -> None:
        self._client.set(key, json.dumps(payload), ex=ttl_seconds)

    def redeem(self, key: str) -> dict | None:
        raw = self._client.getdel(key)
        return json.loads(raw) if raw is not None else None
```

```python
# POST /kitchen/stream-tickets  (normal Bearer auth behind kitchen:watch)
@kitchen_bp.post("/kitchen/stream-tickets")
@require_permission("kitchen:watch")
def create_ticket():
    ticket = secrets.token_urlsafe(24)
    tickets.set(f"ticket:{ticket}", {"kind": "kitchen"}, ttl_seconds=30)
    return ok({"ticket": ticket, "expires_in_seconds": 30}, status=201)
```

and the stream route redeems instead of checking a header — replacing part 1's permission check on the route (the permission stays where it belongs, at issuance):

```python
@kitchen_bp.get("/kitchen/orders/stream")
def kitchen_stream():
    ticket = request.args.get("ticket", "")
    claims = tickets.redeem(f"ticket:{ticket}") if ticket else None
    if claims is None or claims.get("kind") != "kitchen":
        raise AppError("unauthenticated", "bad-stream-ticket", "Ask for a new stream ticket.")
    ...
```

`getdel` reads and deletes in one command (verified in scratch: first redeem returns the payload, second returns `None`), so two requests can't both use it. The ticket is still in a URL, so it might be logged, but look at what it's worth to anyone who finds it: it worked for 30 seconds, and only once.

When `EventSource` reconnects after a drop, it reuses the same URL, with the ticket that's already been used, and gets a 401. So the screen's code listens for the error, fetches a new ticket, and opens a new `EventSource`:

```js
// on the kitchen screen (browser JavaScript)
async function connect() {
  const { data } = await api.post("/kitchen/stream-tickets");
  const source = new EventSource(`/kitchen/orders/stream?ticket=${data.ticket}`);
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
<!-- bite: dc3a7829-e314-4ee2-bb61-c353537c5dfa -->

The ticket's whole life, from issuance to the 401 that makes the screen fetch a new one.

![A one-use stream ticket: the kitchen screen asks POST /kitchen/stream-tickets with its normal Bearer token and the kitchen:watch permission; the server stores a random ticket in the limits Redis for 30 seconds and redeems it with GETDEL at connect time, so it works exactly once and a logged URL is worthless by the time anyone reads it; a reconnect fetches a fresh ticket instead of reusing a dead one](../../../images/fl-ticket-once.svg)

## Step 2: more than one server
<!-- bite: 3e776a63-be8e-4408-8cff-3b495ffffcef -->

So far, the hub could be a simple set of queue-putters fed by one process's `LISTEN`. Then think about two servers behind a load balancer:

1. The kitchen tablet is connected to **server A**.
2. Paystack's webhook for Ada's payment lands on **server B**.
3. Server B marks the order paid and tells *its* listeners. It has none for that tablet. The tablet, on A, hears nothing.

Each server only knows its own connections. So the news must go through something they all share, and that's Redis **pub/sub**: B **publishes** "order 42 paid" to a channel; A and B both **subscribe** to that channel; each passes it on to its own screens.

The hub from part 1 keeps its shape (`subscribe` returns an unsubscribe; services publish events) and swaps its innards. `app/kitchen/events.py`, on redis-py's sync pub/sub with a pump thread in the factory (the Payments and Webhooks 3 daemon-thread precedent, started only in the real-services path):

```python
import json
import threading
import time

import redis


class RedisKitchenEvents:
    """One Redis subscription per process; publish AFTER the change commits."""

    def __init__(self, client):
        self._publisher = client
        self._pubsub = client.pubsub()          # subscribe-only connection (its own)
        self._listeners: set = set()
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def start(self) -> None:
        self._pubsub.subscribe("kitchen")
        self._thread = threading.Thread(target=self._pump, daemon=True, name="kitchen-pubsub")
        self._thread.start()

    def _pump(self) -> None:
        while not self._stop.is_set():
            message = self._pubsub.get_message(ignore_subscribe_messages=True, timeout=0.5)
            if message is None:
                continue
            event = json.loads(message["data"])
            with self._lock:
                listeners = list(self._listeners)
            for listener in listeners:
                listener(event)                 # queue.put; never blocks the pump

    def publish(self, event_type: str, data) -> None:
        event = {"type": event_type, "data": data, "id": f"{time.time_ns()}"}
        try:
            self._publisher.publish("kitchen", json.dumps(event))
        except redis.RedisError as err:
            print(f"kitchen publish failed (change is committed; snapshot covers it): {err}")

    def subscribe(self, listener):
        with self._lock:
            self._listeners.add(listener)
        return lambda: self._discard(listener)
```

The design keeps Redis connections fixed: **one** subscription per server, however many screens are watching. Each screen is just an entry in the `_listeners` set. A hundred screens don't mean a hundred Redis connections.

The subscriber (`pubsub`) needs its own connection because, once a Redis connection subscribes, it can only receive messages. Normal commands on it fail. In redis-py that's expressed by the `client.pubsub()` object holding its own connection from the pool — one per server, for its lifetime in the factory, pumped by a thread doing `get_message(timeout=0.5)` (the timeout is what lets `close()` stop the loop politely; a blocking `listen()` would need the connection closed from under it).

Which Redis? Pub/sub messages aren't stored, so eviction doesn't matter, but use the limits Redis anyway (`REDIS_URL`). The cache Redis is allowed to go down without harm; the kitchen feed shouldn't be.

**Publishing.** In the payments service, where `settle` returns `"paid"` (after its transaction commits — publishing inside the transaction was `pg_notify`'s trick; Redis has no commit hook, so publish *after*): `events.publish("order.paid", kitchen_order_data)`. And in the orders service after a status change, `publish("order.status", {"id": ..., "status": ...})`. `settle` also runs in the worker (Background Jobs 2's hourly check), and that's fine: the worker publishes to the same Redis channel (its composition root starts the same publisher), and every API server passes it on. Anything that can publish to Redis can reach the kitchen. The part-1 `PgListenHub` retires from the wiring at this point — its `publish_in_tx` calls come out of the repositories, and the route code is untouched because the hub *shape* is what the route ever knew.

If the publish fails, the order is still paid; the kitchen just doesn't hear about it until its next snapshot. That's why the snapshot matters: the live feed is a convenience on top of the truth, never the truth itself. (For extra safety, the screen can reconnect every few minutes on purpose, which gets a fresh snapshot.)

`present_kitchen_order` sends what the kitchen needs (order id, dish, quantity, when it was paid, the customer's name for calling out) and nothing else. No phone numbers on a tablet hanging on a wall that anyone in the shop can read.

## Seeing pub/sub
<!-- bite: 4916a1ac-fd7f-4a4f-a0a0-38c225da84c8 -->

The trace from the first quiz question, as a picture.

![Two servers, one feed: Paystack's webhook reaches server B, whose settle publishes order.paid on the Redis channel kitchen after commit; Redis sends it to each server's single subscription (one pump thread per process); server A loops over its set of listener queues and the kitchen tablet connected to A gets the event](../../../images/fl-pubsub.svg)

## Step 3: limits and the rest of the app
<!-- bite: 477cbbb8-4b7c-447c-8f0c-1cfd0cb5c2d4 -->

A stream holds a connection open for hours. A few things to check:

1. **Timeouts.** Nothing in this app's stack kills a slow *response* (Security 2 put request-arrival timeouts on the server); a proxy in front may have its own response timeout; the heartbeat keeps most of them happy, and Production Config lessons set the proxy up properly.
2. **Compression.** If you ever add compression middleware, it buffers output to compress it, and events get held back. Skip it for `text/event-stream`, or let the proxy compress.
3. **Rate limits.** Opening a stream is one request, but the ticket route should be rate-limited like login, so nobody can make thousands of tickets. It rides the general limiter (now Redis-backed from Caching 2) like every other route — no special casing needed.
4. **Connection count.** Each open stream is a socket and a thread. Count them (the hub's listener set length is right there) so Observability 2 can graph it, and so a leak shows up as a line that only goes up.
5. **Shutting down.** When the server stops, the pump threads are daemons and die with the process; the clients' `EventSource` reconnects to a healthy server and re-snapshots. There is no polite per-stream close to guarantee in the threaded model — the snapshot is the polite mechanism.

## Step 4: a stream for customers too
<!-- bite: 16084d71-29df-4c7f-a96f-25db6d4abf39 -->

Ada would like to see "Your order is being cooked... Ready!" on her phone. Same building blocks:

1. `GET /orders/{order_id}/stream`, with a ticket that also records the order id. The ticket route is `POST /orders/{order_id}/stream-tickets` behind `login_required`, and it calls `orders_service.get(actor, order_id)` first — so the 404-hiding ownership rule from Authorization 2 decides who may even ask, and the ticket payload is `{"kind": "order", "order_id": 42}`. The stream route then checks the ticket's kind and order match before yielding anything.
2. A snapshot first (the order's current state), then `order.status` events **for that order only**: the generator compares each event's id before yielding. (Kitchen-wide events like `order.paid` for *other* orders are filtered out the same way.)
3. Close the stream from the server when the order is `collected` (the generator returns right after yielding that event). There's nothing more to say.

Filtering by order id per stream is fine at Mama Put's size. A very large system would use a channel per order (`order:42`) instead, so servers only receive what their listeners care about — WebSockets 2's chat bus does exactly that split.

Three routes in this subject's one-mount pattern (kitchen ticket, order ticket, customer stream; the kitchen stream route itself was counted in part 1) take the contract pin 51 → **54** on regeneration.

## Step 5: testing
<!-- bite: d3f7ed6e-af7e-48c7-9f27-17dfe80437c6 -->

1. **Ticket once**: issue a ticket, open the stream (200, first chunks `retry:` + `snapshot`), close it, open again with the same ticket — 401 `bad-stream-ticket`. No ticket at all: 401. Customer asking for a kitchen ticket: 403.
2. **Ownership**: Bayo asks for Ada's order ticket — 404 `order-not-found`, same as asking for the order itself. Ada's own stream yields her status changes and filters out another order's events (publish both, read one).
3. **Two hubs, one Redis**: two `RedisKitchenEvents` instances on the test Redis (or two app copies): subscribe a queue on hub A, publish on hub B, assert delivery — the cross-server claim in miniature, in-process.
4. **Disconnect cleanup**: open a stream, close the response, assert the hub's listener count returns to its original value (the part-1 test, now through Redis).
5. **The snapshot still matters**: subscribe *after* publishing, then open a stream — the missed event is absent from the feed and present in the snapshot. That asymmetry is the design, tested on purpose.

## The Python in this lesson
<!-- bite: 78d4c8b4-d620-4443-8773-b613d1e23ce2 -->

1. **`client.getdel(key)`**: Redis's atomic read-and-delete. Redeeming a ticket is one command, so two simultaneous connects with one ticket cannot both win — the race a GET-then-DEL pair would leave open.
2. **`client.pubsub()` + `get_message(timeout=0.5)`**: redis-py's subscription object owns a dedicated connection; the timeout turns the blocking read into a poll loop the stop event can end. The pump thread is the only reader, ever.
3. **`publish` after commit**: Redis has no transaction hook, so the payments service publishes when `settle` returns `"paid"` — the transaction already committed. A failed publish is logged and swallowed: the snapshot, not the feed, is the truth.
4. **`secrets.token_urlsafe(24)`**: 192 bits of randomness per ticket. Guessing one in its 30-second life is not a plan; logging one is worthless by the same token's expiry.
5. **Daemon pump threads started in the factory**: The 038 precedent again — per-process loops live and die with the composition root that started them, never at import, never in tests (which inject the in-memory hub).

## Your project so far
<!-- bite: f5194707-b360-4099-9652-a5287bcb8d0d -->

```text
mama-put/
├── openapi.json                  ← regenerated: 54 operations (ticket routes + customer stream)
├── worker.py                     ← its settle publishes order.paid through the same Redis hub
└── app/
    ├── main.py                   ← RedisKitchenEvents pump started in the real-services path; listen hub retired
    ├── kitchen/
    │   ├── events.py             ← NEW: RedisKitchenEvents (one subscription, pump thread) + in-memory fake
    │   ├── sse.py                ← stream_events gains the order filter + collected close
    │   └── routes.py             ← stream route redeems tickets; POST /kitchen/stream-tickets
    ├── orders/
    │   ├── routes.py             ← POST /orders/<id>/stream-tickets; GET /orders/<id>/stream
    │   └── service.py            ← publishes order.status after commit; kitchen_order_data for events
    ├── payments/
    │   ├── service.py            ← publishes order.paid after settle commits
    │   └── pg_repository.py      ← pg_notify calls retired (Redis publish replaces them)
    └── shared/
        └── tickets.py            ← NEW: RedisTicketStore (SET EX / GETDEL) + in-memory fake
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 5a89a10e-818d-43d0-a4cf-552c2fa2c40d -->

1. **Tokens in URLs.** The access token in a stream URL lands in logs and history with 15 minutes of life. A ticket is worthless in 30 seconds and after one use — that's the entire point.
2. **GET then DEL as two calls.** The gap between them is two successful redeems. `GETDEL` is one command; use it.
3. **A Redis subscription per screen.** One subscribe-only connection per *process*, fanned out to queues in memory. A hundred screens are a hundred set entries, not a hundred connections.
4. **Publishing inside the transaction.** Redis will happily publish a payment that then rolls back. Commit first, publish second, snapshot covers the seam.
5. **Trusting the feed over the snapshot.** Pub/sub keeps nothing. A listener that subscribed late missed everything before it — which is why every (re)connect starts from Postgres truth.
6. **Checking ownership at stream time instead of ticket time.** The ticket route can answer the proper 404; the stream route should only redeem and compare ids.

## Check your understanding
<!-- bite: d66d2a87-5599-4698-8df5-8b06cf9e2acd -->

Try each one before you open the answer.

1. <!-- q: mcq id="64cb1110" -->
   The kitchen screen's connection drops. `EventSource` auto-reconnects to the same URL, ticket included. What does it get, and what should the screen code do instead?

   - [x] 401 `bad-stream-ticket`: the ticket was redeemed (GETDEL) on first connect, so the screen must fetch a fresh ticket and open a new `EventSource`
   - [ ] The stream resumes where it left off
   - [ ] A fresh snapshot on the same connection
   - [ ] 200 again, because tickets last the connection's life

   <details><summary>Answer</summary>

   One-use means the reconnect's ticket is already spent. The screen's `onerror` handler closes the source, asks for a new ticket with its normal Bearer token, and reconnects — the snapshot on the new stream makes it whole.

   </details>

2. <!-- q: open id="fc5d48ed" -->
   Ada's payment settles on server B; her phone watches server A. Trace the event's path and name every hop that could lose it — and why the loss is acceptable.

   <details><summary>Answer</summary>

   B's settle commits, then publishes `order.paid` to the `kitchen` Redis channel; Redis delivers to each subscribed server's one pubsub connection; A's pump thread fans it to Ada's queue; her generator yields it. Loss points: publish failure on B (logged, swallowed), Redis restart dropping a subscription briefly, or Ada subscribing after the publish. All acceptable because the event is a convenience over Postgres truth: her next snapshot (any reconnect) contains the paid order regardless.

   </details>

3. <!-- q: exact id="ff25371d" answer="30" -->
   A stream ticket lives how many seconds before it expires unused?

   <details><summary>Answer</summary>

   30 seconds (`SET … EX 30` at issuance, redeemed by GETDEL). Long enough for a screen to connect, short enough that a logged ticket is dead before anyone reads the log.

   </details>

4. <!-- q: mcq id="5cfbb210" -->
   Bayo POSTs `/orders/42/stream-tickets` for Ada's order. What does he learn?

   - [x] 404 `order-not-found` — identical to asking for the order itself; existence of other customers' orders is never revealed, at ticket time or stream time
   - [ ] 403 `not-allowed`
   - [ ] A ticket that only works for order 42's status, which is harmless
   - [ ] 401, because tickets need staff

   <details><summary>Answer</summary>

   Issuance calls `orders_service.get(actor, order_id)`, whose ownership rule hides other customers' orders as 404. The stream route then only redeems and id-matches — the decision happened where a proper 404 could be answered.

   </details>

5. <!-- q: open id="473ed3d6" -->
   Why does the customer stream *close itself* after `collected`, rather than idling on heartbeats?

   <details><summary>Answer</summary>

   Collected is terminal for an order: no further status events exist. Holding the stream open would hold a worker thread and a hub listener for nothing, and the phone already has its final state — the generator yields the collected event, then returns, and `EventSource`'s reconnect logic is the screen's business decision, not an accident.

   </details>

6. <!-- q: mcq id="06b0870c" -->
   Server A has 50 kitchen screens connected. How many Redis pub/sub connections does it hold for the kitchen channel?

   - [x] One: a single subscription whose pump thread fans events out to 50 in-memory queues
   - [ ] Fifty, one per screen
   - [ ] One per event type
   - [ ] None; screens subscribe directly

   <details><summary>Answer</summary>

   The hub's shape is one subscription per process however many listeners: subscribe once in `start()`, fan out in the pump. Screens are set entries with queues, not Redis connections — that's the scaling property the whole design exists for.

   </details>

## Practice
<!-- bite: fb6c5b3e-6c46-43d7-b130-fc79a70f6247 -->

1. Two hub instances on one Redis (Step 5's test as a script): publish on A, receive on B, then kill B's pump mid-flight and confirm the snapshot on a fresh stream still shows the paid order.
2. Open Ada's stream, advance her order pending → ready → collected through the staff routes, and read exactly those three events (plus snapshot) — no other order's event should appear even when you publish one deliberately.

**Done when** a ticket works exactly once and answers 401 on reuse, a cross-process publish reaches a subscribed queue, Bayo gets 404 at issuance, Ada's stream filters to her order and closes on `collected`, and a disconnected screen's listener count returns to zero.

## Before moving on
<!-- bite: ac899b6e-ec34-4b28-983a-9cf31b059714 -->

The kitchen hears everything from any server, Ada watches her own order, and nobody's access token ever sits in a URL. One-way is solved.

Ada and her rider still can't *talk* to each other, though — Tunde needs to say "I'm outside the gate", and Ada needs to answer. That needs both directions on one connection: WebSockets.

**Next:** [[backend/frameworks/flask/05-what-real-products-need/050-websockets-1|WebSockets 1: A Chat Between Ada and Her Rider]]. flask-sock chosen aloud, checks before serving, a typed protocol, messages numbered once, rooms, and ping/pong.

## Related
<!-- bite: 869726c5-c0ab-4b13-af54-58179db4c640 -->

- [[backend/frameworks/flask/05-what-real-products-need/048-real-time-1|Previous: Real-time Updates 1]]
- [[backend/frameworks/flask/05-what-real-products-need/044-caching-1|Caching with Redis 1]] — the second Redis this lesson's tickets and pub/sub share

## About this lesson
<!-- bite: ca681a28-8b03-4f7c-8d22-054662bf403f -->

- **Not run yet:** written from [[backend/frameworks/express/05-what-real-products-need/049-real-time-2|Real-time Updates 2]] in Flask idiom (sync redis-py tickets with `GETDEL` verified against a real Redis — first redeem returns the payload, second `None`; `RedisKitchenEvents` as one pubsub connection per process pumped by a factory-started daemon thread with `get_message(timeout=0.5)`, publishing after commit; customer stream ownership decided at issuance with the 404-hiding rule; the part-1 LISTEN hub retired behind the same subscribe shape), and not run as a whole. Verified in scratch while writing with the real test client: kitchen ticket opens a stream and reuse answers 401, customer ticket issuance hides another customer's order as 404, the customer stream filters to its order and closes on `collected`, and disconnect returns the hub listener count to zero. Scratch ran on locally-present `postgres:16-alpine` + `redis:7-alpine`; lessons pin `postgres:17` / `redis:7` (official runs queued in LIVE-RUNS). Contract pin 51 → 54 (ticket + customer-stream routes in this subject's one-mount pattern).
- **Level:** Intermediate → Advanced. Lesson 49, part 2 of 2 on real-time updates, in [[backend/frameworks/flask/index|Flask]]. Covers one-use GETDEL stream tickets for header-less `EventSource`, publishing after commit to one Redis subscription per process with a threaded pump, retiring the LISTEN hub behind the same shape, per-order customer streams with issuance-time ownership, and the snapshot as the truth beneath a forgetful feed.
