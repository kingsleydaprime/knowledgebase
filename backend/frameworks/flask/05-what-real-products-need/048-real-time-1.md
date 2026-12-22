---
id: 5deb804c-da15-47b5-a3c8-d931f790e293
---

# Real-time Updates 1: A Stream for the Kitchen

**Real-time updates are the server telling the client something changed, instead of the client asking repeatedly.**

## Before you start
<!-- bite: c7c8d5ad-b81e-4d74-96c9-fe04438c7d60 -->

You should have short links from [[backend/frameworks/flask/05-what-real-products-need/047-short-links-2|Short Links 2: Hot Links, Click Counts and Many Servers]], and `settle` committing payments in transactions (Payments and Webhooks 1, Background Jobs 1).

After this lesson you will be able to:

1. Choose between polling, SSE and WebSockets by direction of flow — and why SSE fits a one-way feed.
2. Stream events from a Flask response generator fed by Postgres LISTEN/NOTIFY on a dedicated connection, publishing inside the paying transaction.
3. Subscribe before snapshotting, heartbeat every 25 seconds, and clean up in `finally` when the screen goes away — knowing exactly which threads this blocks.

## What real-time updates are
<!-- bite: b7fa49ec-bf0b-4dfd-b8cd-073bf1bfd50a -->

Mama's kitchen screen should show a new paid order the second it lands, without anyone tapping refresh. So how do we push changes to a browser over plain HTTP — and what does it cost in this subject's threaded server? The spectrum runs from "ask often" (polling) to "the server holds the line open and speaks when it has news" (streaming). The right point on it is decided by one question: does the client ever need to talk back on the same connection?

This is part 1 of 2. Here the kitchen screen only listens: SSE over LISTEN/NOTIFY on one server. Part 2 adds one-use tickets (browsers can't send auth headers on streams), Redis pub/sub across servers, and a customer stream.

## Where we stopped
<!-- bite: 53ccf855-0853-4d9c-a64b-f51d1c937eaa -->

Orders get paid and marked ready through ordinary requests, and the kitchen screen learns about it on its next manual refresh — or when Mama shouts. The data is all in Postgres and changing in transactions; what's missing is the announcement.

## Think of it like this
<!-- bite: 468ea741-4a4c-4a32-91b2-906f769b61a0 -->

Polling is phoning the kitchen every minute to ask "any new orders?" — mostly ringing for nothing. A stream is a bell on the pass: silent while nothing happens, rung the moment a plate lands. The cook doesn't stop cooking to answer the phone; the bell does the interrupting, briefly, exactly when it matters.

**Where the picture stops working.** A bell is heard by everyone in earshot at once, free. A stream is a person standing at the pass holding a tray: one gunicorn worker thread is occupied for the whole life of one kitchen screen's connection. That cost — a thread per stream, for hours — is the honest price list of this lesson, and Step 3 states it plainly.

## Terms used in real-time updates
<!-- bite: c4d423c4-9ab9-47f7-a4cc-81f31ce73798 -->

1. **SSE (Server-Sent Events)**: This is a plain HTTP response that never ends, carrying text events. The browser's `EventSource` consumes it and reconnects automatically on drops.
2. **LISTEN/NOTIFY**: This is Postgres's pub/sub: connections `LISTEN` to a channel, and `pg_notify` inside a transaction reaches every listener exactly when that transaction commits.
3. **Snapshot**: This is the full current state sent first on a stream (every open paid order), after which only changes follow. It is what makes a reconnected screen whole again.
4. **Heartbeat**: This is a periodic comment line (`: ping`) that carries no data but keeps proxies and load balancers from closing a quiet stream.

## Step 1: choosing
<!-- bite: cbba020f-8c33-4acb-bf10-cbdced073a8b -->

| | Direction | Works through ordinary HTTP | Reconnects by itself | Good for |
|---|---|---|---|---|
| Polling | client asks | yes | n/a | rare checks ("every 5 minutes") |
| Long polling | client asks, server waits | yes | you write it | old systems |
| **SSE** | server → client | **yes** | **yes** (`EventSource`) | feeds, dashboards, notifications, "your order is ready" |
| WebSocket | both ways | needs an upgrade | you write it | chat, games, collaborative editing |

The kitchen screen only *listens*. When a cook taps "ready", that's a normal `PATCH` request, which we already have. So the stream is one-way: server to screen. That's exactly what SSE is for.

SSE is also just HTTP. Our middleware, auth, logging, proxies and HTTPS all work on it unchanged. A WebSocket switches away from HTTP after the first request, so middleware stops applying, and proxies need extra setup. Choose WebSockets when you really need both directions at high speed (Ada chatting with her rider, say). [[backend/frameworks/flask/05-what-real-products-need/050-websockets-1|WebSockets 1]] builds exactly that chat, with flask-sock.

## Step 2: what an SSE response looks like
<!-- bite: 1eb6960d-c6e9-42fa-b349-353a47b085b0 -->

An SSE response is plain text, with a special content type, and it doesn't end:

```text
HTTP/1.1 200 OK
Content-Type: text/event-stream
Cache-Control: no-cache, no-transform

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
<!-- bite: 68da97f2-a1be-4a05-888c-75b874aaed2d -->

On one server, where do "changes" come from? The Express sibling used an in-memory listener set and published from its services. This subject's idiom is different, and it's better in one way: the change and the notification can live in the **same transaction**. When an order is paid or its status changes, the code runs `SELECT pg_notify('orders', '<json>')` on its transaction connection. Postgres delivers the notification to every `LISTEN`ing connection **at commit** — never for a rolled-back change, never twice for one commit. (Verified in scratch: a notify inside a transaction that then raised delivered nothing; the committed one arrived.)

Two thread honesties decide the shape, and neither exists in an async subject:

1. **A pooled connection cannot hold a `LISTEN`.** `LISTEN` ties the subscription to that one connection for as long as it listens (and only takes effect once you commit it — scratch-verified). A connection borrowed from the pool would have to be held forever (wasting the pool slot, and breaking the moment it was returned and reused for queries). So the hub owns a **dedicated connection** of its own, opened by the composition root beside the pool, used for nothing else.
2. **Reading notifications blocks.** psycopg's `conn.notifies()` waits for the next notification. That blocking read must live on its own thread — the hub's pump thread — never on a request thread. The pump turns each notification into `queue.put` calls on every subscribed stream's queue; `put` never blocks, so one slow screen can't stall the pump.

`app/kitchen/listen_hub.py`:

```python
import json
import threading

import psycopg


class PgListenHub:
    """One dedicated LISTEN connection per process; publishers notify inside their transactions."""

    def __init__(self, dsn: str):
        self._dsn = dsn
        self._conn = None
        self._listeners: set = set()
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._thread: threading.Thread | None = None

    def start(self) -> None:
        self._conn = psycopg.connect(self._dsn)
        self._conn.execute("LISTEN orders")
        self._conn.commit()          # LISTEN takes effect at commit
        self._thread = threading.Thread(target=self._pump, daemon=True, name="pg-listen")
        self._thread.start()

    def _pump(self) -> None:
        try:
            for note in self._conn.notifies():
                if self._stop.is_set():
                    break
                event = json.loads(note.payload)
                with self._lock:
                    listeners = list(self._listeners)
                for listener in listeners:
                    listener(event)          # listener is queue.put: it never blocks
        except Exception as err:               # connection closed at shutdown
            if not self._stop.is_set():
                print(f"listen hub stopped unexpectedly: {err!r}")

    def subscribe(self, listener):
        with self._lock:
            self._listeners.add(listener)
        return lambda: self._discard(listener)

    def publish_in_tx(self, conn, event: dict) -> None:
        conn.execute("SELECT pg_notify('orders', %s)", (json.dumps(event),))
```

Publishers call `hub.publish_in_tx(conn, {...})` on the connection already inside their transaction — `mark_succeeded` in the payments repository when an order flips to paid, and the orders repository's status update before its commit — so a notification exists exactly when its change commits. Part 2 swaps this hub's innards for Redis pub/sub (many servers) behind the same `subscribe` shape; the stream route won't care.

And the cost, stated plainly because this subject's server model makes it real: **each open stream holds one gunicorn worker thread for the connection's whole life** (the generator yields from that thread; a non-threaded dev server — `app.run()` without threads — can hold exactly one screen and serve nothing else while it does). One kitchen screen is one thread: fine. A hundred screens is a hundred threads, which is why production deployments of this shape either run many workers/threads or move the streaming tier to gevent/eventlet. We teach the mechanism with its price tag attached; the kitchen has one screen.

## Step 3 (continued): the stream route
<!-- bite: d8db4af3-93dc-4e24-adac-1fb5c9effac0 -->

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

The route, in `app/kitchen/routes.py`, mounted **once** in `create_app` (this subject's payments precedent: feature blueprints after the versioned menu mount once, unversioned — one more operation, contract pin 50 → **51**). For this lesson it sits behind the `kitchen:watch` permission with the normal header check (new policy action, staff only — Authorization 1's gap test covers the `PERMISSIONS` entry); part 2 replaces the header check with one-use tickets so a browser's `EventSource` can log in:

```python
@kitchen_bp.get("/kitchen/orders/stream")
@require_permission("kitchen:watch")
def kitchen_stream():
    events: queue.Queue = queue.Queue()

    def generate():
        yield "retry: 3000\n\n"                       # if we disconnect, reconnect after 3 s
        unsubscribe = hub.subscribe(events.put)       # subscribe FIRST (step 4's gap)
        try:
            snapshot = orders_service.open_for_kitchen()
            yield sse("snapshot", [present_kitchen_order(o) for o in snapshot])
            while True:
                try:
                    event = events.get(timeout=25)
                except queue.Empty:
                    yield ": ping\n\n"                # heartbeat comment: proxies stay happy
                    continue
                yield sse(event["type"], event["data"], event.get("id"))
        finally:
            unsubscribe()                             # runs on disconnect, generator close, or error

    return Response(
        generate(),
        content_type="text/event-stream",
        headers={"Cache-Control": "no-cache, no-transform", "X-Accel-Buffering": "no"},
    )
```

Read the moving parts:

1. **`Response(generator, content_type="text/event-stream")`** is Flask's SSE spelling: each `yield` is a chunk written to the still-open response, from the request's worker thread. Nothing is collected first; the response simply never ends until the generator does. (If the generator needed `request` or `g` after the view returned, it would wrap with `stream_with_context`; ours captures its queue, hub and snapshot function up front and needs no context — the honest reason is that everything it touches was bound before the first yield.)
2. **The heartbeat every 25 seconds** matters more than it looks. Proxies and load balancers close connections that have been quiet for a while (often 60 seconds). A quiet kitchen at 3 p.m. would be disconnected again and again. A comment line every 25 seconds keeps it awake.
3. **Disconnect clean-up lives in `finally`, with generator semantics stated honestly.** When the tablet goes away — tab closed, Wi-Fi dropped, plug pulled — Werkzeug stops iterating the response on the next failed write, and the generator is closed (`GeneratorExit` at the suspended `yield`): the `finally` unsubscribes the queue. Forget it, and every disconnected screen leaves a queue in the hub's listener set forever, still being fed events nobody reads; a few days of that, and the server runs out of memory. One caveat the async sibling doesn't have: a generator blocked in `events.get(timeout=25)` notices a dead client only when it next yields and the write fails (within one heartbeat), which is exactly why the timeout is 25 seconds and not an hour. **Every open must have a close**, and in generator-shaped code the `finally` is where the close lives.
4. **`X-Accel-Buffering: no`** tells nginx-style proxies not to hold events back. Without it, a proxy may buffer your stream and deliver it in batches, minutes late.

## Seeing the kitchen stream
<!-- bite: 1329639c-12e0-4b5a-9d4c-4646dac3a73e -->

One connection's day, including the moment the Wi-Fi drops.

![The kitchen stream: the tablet opens the stream route; the generator (holding one worker thread) first yields a snapshot of every open paid order from Postgres, then each order.paid and order.status event as pg_notify delivers them at commit over the dedicated LISTEN connection, with a : ping heartbeat every 25 seconds; if the Wi-Fi drops the generator is closed at its next yield and its subscription released, and EventSource reconnects after the retry interval starting again from a snapshot](../../../images/fl-sse-stream.svg)

## Step 4: never miss an order
<!-- bite: 9e9b05ec-a869-4f11-93f3-a960f266afad -->

There is a race hiding in "snapshot, then changes": an order paid *between* the snapshot query and the subscription would appear in neither. The route above closes it by subscribing **before** snapshotting: any change after the subscribe lands in the queue, and anything already committed is in the snapshot. A change can therefore appear in both (in the snapshot, and again as a queued event) — harmless, because the screen upserts by order id. The reverse order (snapshot, then subscribe) loses the in-between change forever. Subscribe first, always; duplicates are cheap, gaps are not.

`open_for_kitchen` is the snapshot query: paid orders still `pending` or `ready`, oldest first, with dish and customer names joined:

```sql
SELECT o.id, o.dish_id, o.quantity, o.total_naira, o.status,
       o.paid_at, d.name AS dish_name, u.name AS customer_name
  FROM orders o
  JOIN dishes d ON d.id = o.dish_id
  JOIN users u ON u.id = o.customer_id
 WHERE o.paid_at IS NOT NULL AND o.status IN ('pending', 'ready')
 ORDER BY o.paid_at, o.id
```

`present_kitchen_order` sends what the kitchen needs (order id, dish, quantity, when it was paid, the customer's name for calling out) and nothing else — no phone numbers on a tablet hanging on a wall that anyone in the shop can read.

## The Python in this lesson
<!-- bite: 0fc1de9d-2253-45bc-ba13-c282c9ef3c7a -->

1. **`Response(generator, content_type="text/event-stream")`**: Flask's streaming response. Each yield flushes a chunk from the worker thread; the generator's lifetime *is* the connection's lifetime, which is why the thread-blocking cost is intrinsic, not incidental.
2. **`conn.notifies()` on a dedicated thread**: psycopg's blocking notification iterator. It belongs on the hub's pump thread precisely because it blocks — request threads must never wait on it.
3. **`LISTEN` + `commit()`**: The subscription only takes effect at commit (verified in scratch: without the commit, nothing arrives). One line, easy to forget, silent when forgotten.
4. **`queue.Queue` per stream**: The hand-off between the pump thread (producer) and the generator thread (consumer). `put` never blocks the pump; `get(timeout=25)` doubles as the heartbeat timer in the generator.
5. **`finally: unsubscribe()`**: Generator-close semantics do the cleanup — Werkzeug closes the iterator on disconnect, `GeneratorExit` unwinds to the `finally`. The 25-second `get` timeout bounds how long a dead client's thread lingers.

## Your project so far
<!-- bite: 643ab9ba-a872-4d9d-a91e-0a992c93d371 -->

```text
mama-put/
├── openapi.json                  ← regenerated: 51 operations (kitchen stream route, one mount)
└── app/
    ├── main.py                   ← listen hub started in the real-services path beside the pool
    ├── auth/policy.py            ← gains "kitchen:watch" (staff+admin; gap test covers it)
    ├── kitchen/
    │   ├── listen_hub.py         ← NEW: PgListenHub — dedicated LISTEN conn + pump thread
    │   ├── sse.py                ← NEW: sse() formatter, present_kitchen_order, stream generator
    │   └── routes.py             ← NEW: GET /kitchen/orders/stream behind kitchen:watch
    ├── orders/
    │   ├── pg_repository.py      ← kitchen_open() snapshot query; pg_notify in update_status tx
    │   └── service.py            ← open_for_kitchen()
    └── payments/pg_repository.py ← pg_notify inside mark_succeeded's transaction
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: ea08e637-f40d-4443-ab3d-39fef8a4996f -->

1. **LISTEN on a pooled connection.** It either never subscribes (no commit) or squats a pool slot forever (no return). Dedicated connection, dedicated pump thread.
2. **Snapshot before subscribing.** The gap between the two is where orders vanish. Subscribe first; duplicates from the overlap are upserted away.
3. **No heartbeat.** Quiet streams get closed by proxies at ~60s of silence. `: ping` every 25 seconds, timed by the queue `get` itself.
4. **Forgetting the `finally`.** Every disconnected screen leaves a fed-forever queue in the hub. Unsubscribe in `finally`; count listeners in testing.
5. **Blocking a request thread on notifications.** `notifies()` blocks by design — it lives on the hub thread, and request threads only ever touch queues.
6. **Forgetting the thread price.** One stream = one gunicorn thread for hours. Fine for one kitchen screen; a fleet of screens needs worker/thread counts planned, or a different tier (gevent/eventlet) — stated, not discovered in production.
7. **Buffering proxies.** Without `X-Accel-Buffering: no` and `no-transform`, events arrive in clumps, minutes late, looking exactly like a bug in your code.

## Check your understanding
<!-- bite: 0cafbcc4-190a-467a-8a87-bdabc3dabc35 -->

Try each one before you open the answer.

1. <!-- q: open id="2e41838c" -->
   An order is paid at the exact moment a kitchen tablet connects. Walk through the subscribe/snapshot order and show the order cannot be missed.

   <details><summary>Answer</summary>

   The generator subscribes first, then reads the snapshot. If the payment committed before the snapshot query, it's in the snapshot (paid, `pending`). If it commits after, its `pg_notify` lands in the already-registered queue and is yielded right after the snapshot. If it commits mid-query, it's in one or both — never neither — and the screen upserts by id, so a duplicate is invisible.

   </details>

2. <!-- q: mcq id="479a62c0" -->
   Why can't the hub just borrow a pooled connection and `LISTEN` on it?

   - [x] A LISTEN ties the subscription to that one connection for life: borrowing it back for queries would break the subscription, and holding it forever burns a pool slot — so the hub owns a dedicated connection with its own pump thread
   - [ ] Postgres forbids LISTEN on pooled connections specifically
   - [ ] The pool would run out of threads
   - [ ] `LISTEN` requires the connection to be idle, and pool connections are busy

   <details><summary>Answer</summary>

   The subscription's lifetime is the connection's lifetime. A dedicated connection (plus the commit that activates LISTEN, verified in scratch) with a blocking pump thread is the whole design; the pool stays for request work.

   </details>

3. <!-- q: exact id="53828b3b" answer="60" -->
   Proxies close connections quiet for about 60 seconds. Our heartbeat fires when the queue `get` times out. How many seconds apart must the pings be, at most, to stay safely under that — and what value does the lesson use?

   <details><summary>Answer</summary>

   Under 60, with margin for jitter and slow paths — the lesson pings every 25 seconds (`events.get(timeout=25)`), less than half the proxy idle limit, so one slow iteration never crosses it.

   </details>

4. <!-- q: open id="9be68a2c" -->
   The tablet's Wi-Fi drops at 15:00. Trace what happens on the server, including the thread and the queue.

   <details><summary>Answer</summary>

   The generator is blocked in `events.get(timeout=25)`. Within 25 seconds it wakes (timeout ping or a real event), yields, and the write to the dead socket fails / the iterator is closed by Werkzeug: `GeneratorExit` unwinds to `finally`, which unsubscribes the queue, and the worker thread returns to the pool. No queue is left in the hub being fed forever.

   </details>

5. <!-- q: mcq id="0cab3273" -->
   What does one permanently-open kitchen stream cost this server, in the threaded model?

   - [x] One gunicorn worker thread, held for the life of the connection — fine for one screen, a capacity line item for a hundred
   - [ ] Nothing; streaming generators are free
   - [ ] One whole worker process, permanently
   - [ ] One Postgres connection from the pool per event

   <details><summary>Answer</summary>

   The generator runs on the request's thread; while it yields-and-waits, that thread serves nothing else. Size workers/threads for screens-plus-requests, or move streams to a gevent/eventlet tier. The dev server likewise must be threaded or it holds exactly one screen.

   </details>

6. <!-- q: open id="d7964de8" -->
   Why is `pg_notify` called *inside* the settle transaction rather than after it, from the service?

   <details><summary>Answer</summary>

   Inside the transaction, Postgres delivers the notification exactly at commit — the paid order and its announcement are atomic, so the kitchen can never be told about a payment that rolled back, nor miss one that committed. After-commit publishing (part 2's Redis) trades that atomicity for cross-server reach and leans on the snapshot to cover the gap.

   </details>

## Practice
<!-- bite: dbd35e88-26a9-4f70-b06e-eaf808884252 -->

1. Open the stream with `curl -N` (any staff token header works this lesson), pay an order through the tunnelled webhook, and watch `order.paid` arrive; then close the tab mid-stream and confirm the listener count returns to zero (a test client walk does this deterministically).
2. Roll back a settle transaction that called `pg_notify` (raise before commit in a scratch script) and confirm the hub receives nothing — the notification is commit's, not the call's.

**Done when** the stream yields retry → snapshot → live events with a 25-second ping, a mid-stream disconnect leaves zero hub listeners, a rolled-back transaction notifies nobody, and you can state which thread each piece runs on.

## Before moving on
<!-- bite: ed97ee71-7d62-4700-94ed-fd61753db2c1 -->

One kitchen screen on one server now hears everything, exactly when it commits. Two problems remain: browsers can't send the `Authorization` header `EventSource` needs, and two servers behind a load balancer only hear their own news.

**Next:** [[backend/frameworks/flask/05-what-real-products-need/049-real-time-2|Real-time Updates 2: Logins, Many Servers and Customers]]. One-use stream tickets redeemed with GETDEL, Redis pub/sub behind the same hub shape, and a stream for Ada's own order.

## Related
<!-- bite: 49d63ec1-3397-4fca-853d-4dc09f9a8065 -->

- [[backend/frameworks/flask/02-the-core-backend/013-data-with-postgres-3|Data with PostgreSQL 3]] — transactions whose commits now also announce
- [[backend/frameworks/flask/05-what-real-products-need/047-short-links-2|Previous: Short Links 2]]

## About this lesson
<!-- bite: 26156000-d002-4dab-83fc-77739eddee48 -->

- **Not run yet:** written from [[backend/frameworks/express/05-what-real-products-need/048-real-time-1|Real-time Updates 1]] in Flask idiom (`Response(generator, content_type="text/event-stream")` on the request's worker thread — the one-thread-per-stream cost stated plainly, with the dev server required threaded; a dedicated psycopg LISTEN connection on its own pump thread, `LISTEN` needing its commit verified in scratch; subscribe-before-snapshot; generator-close `finally` cleanup bounded by the 25-second queue timeout; `publish_in_tx` pg_notify inside settle/status transactions, scratch-verified to deliver at commit and stay silent on rollback, with the subscribe→snapshot→event→unsubscribe flow walked through the real test client), and not run as a whole. Scratch ran on locally-present `postgres:16-alpine` + `redis:7-alpine`; lessons pin `postgres:17` / `redis:7` (official runs queued in LIVE-RUNS). Contract pin 50 → 51 (kitchen stream route, one mount in this subject).
- **Level:** Intermediate → Advanced. Lesson 48, part 1 of 2 on real-time updates, in [[backend/frameworks/flask/index|Flask]]. Covers choosing SSE for a one-way feed, the wire format, Postgres LISTEN/NOTIFY from a dedicated connection and pump thread with in-transaction pg_notify, a streaming-generator kitchen route with subscribe-before-snapshot, 25-second heartbeats, generator-close cleanup, and the worker-thread cost stated as a capacity fact.
