---
id: 64b3b50d-bdb1-4f88-8f4f-b16b4ebd543b
---

# Splitting Out a Microservice 2: The Outbox and the Relay

**An outbox is a table where a service writes the events it wants to publish, in the same database transaction as the change itself.**

## Before you start
<!-- bite: 362384c5-f066-493d-94bf-52db11d3a41e -->

You should have the two-service layout and `contracts/events.py` from [[backend/frameworks/flask/07-more-than-one-service/061-splitting-out-a-microservice-1|Splitting Out a Microservice 1: Where to Cut]].

After this lesson you will be able to:

1. Close the crash gap with an outbox: the event row commits in the **same transaction** as the change, on the caller's psycopg connection.
2. Relay unpublished rows to a Redis Stream at-least-once with `SKIP LOCKED` claims, marking published in the same transaction as the claim.
3. State exactly what a crash costs at each point — and why duplicates, never losses, are the failure mode left.

## What an outbox is
<!-- bite: 03161391-0dbb-4d42-8e8f-c361db5c3a5a -->

Part 1 drew the boundary. Now events must cross it — and a crash at the wrong moment can lose one forever. So how do we publish `order.paid` with the same reliability as the payment itself? **A separate loop, the relay, then publishes them.** Because the change and its event are saved together, they can never disagree.

This is part 2 of 4 in this subject's arc (the consumer side is [[backend/frameworks/flask/07-more-than-one-service/063-splitting-out-a-microservice-3|lesson 063]]'s). We see the gap a crash falls through, close it with an outbox, write the relay, and look back at the gaps from earlier lessons it closes.

## Where we stopped
<!-- bite: e8db2e88-ffe5-4002-880e-94a43143b696 -->

Part 1 split Mama Put into the API and an empty notifications service, with private databases and a shared contract for events like `order.paid`. The API now has to publish those events, and the first way anyone tries has a hole in it.

## Terms used in this lesson
<!-- bite: dbdf5afd-872f-4d07-b7d4-6baa5ec779d8 -->

1. **Outbox**: This is a table where a service writes the events it wants to publish, in the same database transaction as the change itself. A separate process then publishes them.
2. **Stream**: This is an ordered log of messages that stay there after being read. Redis Streams are one kind.
3. **Relay**: This is the small loop that reads unpublished rows from the outbox, adds them to the stream, and marks them published.
4. **At-least-once delivery**: This means every message gets delivered, but some may be delivered twice, so whoever receives them must cope with repeats.

## Step 1: the outbox
<!-- bite: 3fb5e41c-15aa-4a18-a9fd-ab931b143009 -->

Here's the problem Payments and Webhooks 3 and Background Jobs 2 kept pointing at. In `mark_succeeded`, we update Postgres, then publish to Redis:

```python
payments.mark_succeeded(reference)    # Postgres
events.publish("order.paid", {...})   # Redis (Real-time Updates 2's pattern)
```

Crash between the two lines, and the order is paid but nobody ever hears about it. Swap them, and a crash means everyone hears about a payment that never got saved. There's no transaction across Postgres and Redis.

The **outbox** fixes it by writing the event to **Postgres**, in the **same transaction** as the change. `migrations/020_outbox.sql` (the next number after `019_mcp.sql`):

```sql
CREATE TABLE outbox (
  id            uuid        PRIMARY KEY DEFAULT gen_random_uuid(),
  type          text        NOT NULL,
  version       integer     NOT NULL,
  data          jsonb       NOT NULL,
  occurred_at   timestamptz NOT NULL DEFAULT now(),
  published_at  timestamptz
);

CREATE INDEX outbox_unpublished_idx ON outbox (occurred_at) WHERE published_at IS NULL;
```

```python
# app/shared/outbox.py
import json


def add_to_outbox(conn, type_: str, version: int, data: dict) -> None:
    """Write an event row on the caller's transaction connection."""
    conn.execute(
        "INSERT INTO outbox (type, version, data) VALUES (%s, %s, %s::jsonb)",
        (type_, version, json.dumps(data)),
    )
```

and in `mark_succeeded`, inside the transaction it already had (Payments and Webhooks 4's version, ledger post and all):

```python
with conn.transaction():
    with conn.cursor(row_factory=dict_row) as cur:
        cur.execute(
            "UPDATE payments SET status = 'succeeded', settled_at = now(), fees_kobo = %s "
            "WHERE reference = %s AND status = 'started' "
            "RETURNING id, order_id, amount_kobo",
            (fees_kobo or 0, reference),
        )
        row = cur.fetchone()
    if row is None:
        return {"kind": "already-settled"}
    # ... post the capture ...
    cur = conn.execute(
        "UPDATE orders SET paid_at = now() WHERE id = %s AND paid_at IS NULL",
        (row["order_id"],),
    )
    if cur.rowcount == 1:
        with conn.cursor(row_factory=dict_row) as ocur:
            ocur.execute(
                "SELECT customer_id, dish_id, quantity, total_naira, paid_at "
                "FROM orders WHERE id = %s", (row["order_id"],))
            orow = ocur.fetchone()
        add_to_outbox(conn, "order.paid", 1, {
            "order_id": row["order_id"],
            "customer_id": orow["customer_id"],
            "dish_id": orow["dish_id"],
            "quantity": orow["quantity"],
            "total_kobo": row["amount_kobo"],
            "paid_at": orow["paid_at"].isoformat() if orow["paid_at"] else None,
        })
        # ... receipt job enqueue (Background Jobs 1) on this same connection ...
        return {"kind": "paid", "payment_id": row["id"]}
```

Now "the order is paid" and "there's an `order.paid` event to send" are committed together, or not at all. Postgres guarantees it. The same goes in `update_status` for `order.ready` and `order.collected` (its update becomes a transaction: flip status, write the event), and in `place_taking_portions` for `order.placed` (inside the serializable work function, on its connection). Note this is the receipt-job trick from Background Jobs 1 generalised: there, a *job* row joined the payment transaction; here, an *event* row joins every change that other services must hear about. (Verified in scratch: place → `order.placed` row; settle → `order.paid` row; ready → `order.ready` row, all committed with their changes.)

## Step 2: the relay
<!-- bite: a52c90b9-f74c-405f-b3dc-203d65e95275 -->

Something must move events from the outbox to the stream. That's the **relay**, a small loop in the API's worker (`worker.py`), Background Jobs 1's loop shape with our own claim query:

```python
# app/jobs/relay.py
import json
import threading

import redis

STREAM = "events:orders"


def run_relay_once(pool, redis_client) -> int:
    """Claim a batch under SKIP LOCKED, XADD each, mark published — one transaction."""
    with pool.connection() as conn:
        with conn.transaction():
            rows = conn.execute(
                "SELECT id, type, version, data, occurred_at FROM outbox "
                "WHERE published_at IS NULL ORDER BY occurred_at "
                "LIMIT 100 FOR UPDATE SKIP LOCKED"
            ).fetchall()
            for row_id, type_, version, data, occurred_at in rows:
                envelope = {
                    "id": str(row_id), "type": type_, "version": version,
                    "occurredAt": occurred_at.isoformat()
                    if isinstance(occurred_at, datetime) else str(occurred_at),
                    "source": "api", "data": data,
                }
                redis_client.xadd(
                    STREAM, {"event": json.dumps(envelope)},
                    maxlen=100_000, approximate=True,
                )
                conn.execute(
                    "UPDATE outbox SET published_at = now() WHERE id = %s", (row_id,))
            return len(rows)


def run_relay(pool, redis_client, stop: threading.Event) -> int:
    total = 0
    while not stop.is_set():
        try:
            sent = run_relay_once(pool, redis_client)
        except redis.RedisError as err:
            print(f"relay publish failed, will retry: {err}")
            sent = 0
        total += sent
        if sent == 0:
            stop.wait(0.5)
    return total
```

`FOR UPDATE SKIP LOCKED` is Payments and Webhooks 3's trick again: run the relay in two workers, and they take different rows. When there's a backlog, it loops without waiting; when it's empty, it rests 500 ms (`stop.wait(0.5)` — the interruptible sleep from the flush loop). The relay runs as a daemon thread in `worker.py` beside the job loop and the planner thread, stopped by the same event; a Redis outage logs and retries next tick (the rows sit in Postgres meanwhile — verified: three events relayed, second run found nothing new).

`XADD events:orders MAXLEN ~ 100000 * event <json>` appends to the stream called `events:orders`. `*` lets Redis choose the message id (a timestamp and a counter). `MAXLEN ~ 100000` keeps roughly the last 100,000 events, so the stream doesn't grow forever; `~` lets Redis trim efficiently instead of exactly. Use the **limits Redis** (`REDIS_URL`, `noeviction`): events must not vanish to make room, which is exactly the store Caching with Redis 2 set up for things that can't be evicted.

## Seeing a crash in the relay
<!-- bite: c65b5f51-7e5c-4236-854c-a7fdea8576ec -->

The one crash the relay can still have — and why it's the safe direction.

![The outbox and relay: the payment, the capture and the outbox row commit together; the relay claims unpublished rows FOR UPDATE SKIP LOCKED, XADDs the envelope to events:orders, then marks published_at in the same transaction; a crash after XADD but before the commit leaves the row unpublished, so the next run adds it again with the same envelope id (at-least-once); the consumer dedupes by that id; a crash can never lose an event whose change committed, only duplicate its delivery](../../../images/fl-outbox-relay.svg)

## Step 3: what this replaces
<!-- bite: 788aad6a-6f94-4123-bf58-5a66c38f9023 -->

Look back at the gaps this pattern already closed in miniature:

1. **Background Jobs 1's receipt job** was an outbox of one: a job row in the payment transaction, because "paid" and "receipt queued" must not disagree. The outbox is that idea with a publisher attached.
2. **Payments and Webhooks 3's honest gap** — status change and webhook enqueue as two writes — is exactly what an outbox row in `update_status`'s transaction removes for cross-service events (the delivery wakeup stays a job; the *event* is now transactional).
3. **Real-time Updates 2's publish-after-commit** remains the right shape for *in-process fan-out* (the kitchen hears it from Redis pub/sub immediately), while the outbox is the right shape for *durable cross-service delivery* (notifications must hear it eventually, exactly once per event id, even through restarts). Both publish from the same commit points; one is a bell, the other is a registered letter.

Next batch builds the reader: a consumer group on `events:orders` that dedupes by envelope id, tracks its place, and sends the texts and emails the notifications service owns.

## The Python in this lesson
<!-- bite: 2e6e632a-04af-45ea-ab07-55db6275ae25 -->

1. **`add_to_outbox(conn, ...)` on the caller's connection**: The same rule as ledger `post(conn, …)` (Payments and Webhooks 4) and the receipt enqueue: a helper that must commit *with* the change takes the connection, never the pool. Borrowed-connection writes are transaction writes.
2. **`FOR UPDATE SKIP LOCKED` + claim-then-mark in one transaction**: The claim locks the batch; XADD and the `published_at` update commit or roll back together. A crash after XADD but before commit republishes next run — same envelope id, duplicate in the stream, consumer dedupes. At-least-once is the *result* of this shape, not a hope.
3. **`maxlen=100_000, approximate=True` on XADD**: redis-py's spelling of `MAXLEN ~ 100000` — approximate trimming keeps Redis efficient at the cost of occasionally keeping a little more than the cap. Bounded history, not unbounded growth.
4. **`stop.wait(0.5)` idle rest**: The interruptible sleep again (click flush, sender, planner): an empty relay wakes instantly at shutdown, a busy one never sleeps.
5. **Envelope `id` is the outbox row's UUID**: Generated once, at write time, in Postgres; carried through every republication unchanged. It is the dedupe key the consumer in 063 uses — identity assigned at commit, not at publish.

## Your project so far
<!-- bite: de938622-6900-488f-99e4-ad482eab02f5 -->

```text
mama-put/
├── migrations/
│   └── 020_outbox.sql            ← NEW: outbox (partial index on unpublished)
├── worker.py                     ← relay daemon thread beside job loop + planner, same stop event
└── app/
    ├── shared/outbox.py          ← NEW: add_to_outbox(conn, ...)
    ├── jobs/relay.py             ← NEW: run_relay_once (SKIP LOCKED claim, XADD, mark) + run_relay loop
    ├── payments/pg_repository.py ← mark_succeeded writes order.paid in its transaction
    └── orders/pg_repository.py   ← place writes order.placed; update_status tx writes ready/collected
```

Only the new and changed files are shown. No new HTTP routes; the pin stays at **56**.

## Common mistakes
<!-- bite: f05bd114-65b4-4e56-ae7b-5fb5cd2047d0 -->

1. **Publishing from the service after commit.** The two-line crash gap (Postgres yes, Redis never) is the exact failure the outbox exists to delete. Event row in the transaction, or it didn't happen reliably.
2. **A new connection for the outbox write.** Borrowed from the pool mid-transaction, the event commits separately from the change — the gap returns wearing a helper's clothes. `conn` parameter, always.
3. **Marking published before XADD.** Invert the relay's order and a crash loses events instead of duplicating them. Claim, publish, mark — in that order, in one transaction.
4. **Expecting exactly-once.** The relay can duplicate (crash after XADD); it cannot lose. Consumers dedupe by envelope id — designed for, not surprised by, the second copy.
5. **Putting the relay in the web process by default.** It works there (like the flush thread), but the worker is its natural home: it already runs loops against the same pool, and a busy relay must not compete with request threads. (Either placement is defensible; the state — the outbox table — is shared, which is the point.)
6. **Trimming the stream to nothing.** `MAXLEN` bounds history deliberately (100k events); removing the stream on a whim deletes the past 063's consumer groups rely on for lagging readers.

## Check your understanding
<!-- bite: c5ccfb69-f97f-49bf-afea-400cf7eb0ec1 -->

Try each one before you open the answer.

1. <!-- q: open id="7018462e" -->
   The process dies after `mark_succeeded` commits but before anything publishes. A minute later, what is true, and what will the notifications service eventually see?

   <details><summary>Answer</summary>

   The `order.paid` outbox row committed *with* the payment — that was the transaction's whole point — sitting unpublished. When a relay next runs, it claims the row, XADDs the envelope, and marks it published; notifications receives `order.paid` late, once (by envelope id), with no gap in delivery despite the dead process in between.

   </details>

2. <!-- q: mcq id="67a527f1" -->
   The relay XADDs an event, then crashes before marking it published. Next run, what is in the stream?

   - [x] The same envelope (same event id) a second time — at-least-once delivery; the consumer dedupes by id
   - [ ] Nothing; the XADD rolled back with the transaction
   - [ ] The event once, because Redis and Postgres commit together
   - [ ] A corrupt partial entry

   <details><summary>Answer</summary>

   Redis commits its XADD immediately; Postgres rolls back the mark. The row is still unpublished, so the next claim republishes it — identical envelope id, duplicate stream entry (verified in scratch by hand-republishing). Duplicates are the designed failure mode; consumers skip ids they've handled.

   </details>

3. <!-- q: exact id="00731ab5" answer="100000" accept="100,000" -->
   The relay appends with `MAXLEN ~` trimming. Roughly how many events does the stream keep?

   <details><summary>Answer</summary>

   About 100,000 — the approximate cap. Exactness isn't the point; bounded growth is: old events age out of the stream while unpublished outbox rows (the durable truth) are never trimmed by Redis at all.

   </details>

4. <!-- q: open id="3be747aa" -->
   Why is `add_to_outbox` given the caller's connection instead of the pool, and what breaks if it borrows its own?

   <details><summary>Answer</summary>

   The connection *is* the transaction: writing on it makes the event commit or roll back atomically with the change. Borrowing a pooled connection commits the event on its own schedule — a crash between the two commits recreates the exact gap (change yes, event no; or event yes, change no) the outbox exists to eliminate. Same rule as ledger `post(conn, …)` and the receipt-job enqueue.

   </details>

5. <!-- q: mcq id="396f28f8" -->
   Two relay loops run in two workers. A batch of 100 unpublished rows exists. What happens?

   - [x] Each claims a disjoint subset (`FOR UPDATE SKIP LOCKED`): one relay's locked rows are skipped by the other, both publish, all 100 land once per claim
   - [ ] Both publish all 100, duplicating everything
   - [ ] One blocks waiting for the other's transaction
   - [ ] Postgres serialises them into one 200-row run

   <details><summary>Answer</summary>

   The claim query locks only the rows it returns; the second relay's `SKIP LOCKED` scan passes over locked rows to the next unpublished ones. Concurrency without duplication — the same claim shape as webhook deliveries and job claiming throughout the subject.

   </details>

## Practice
<!-- bite: cc0453b8-20e3-439a-99ad-f5accab0269c -->

1. Place and pay an order, stop the relay (don't start the worker), and inspect `outbox` — both event rows sit unpublished. Start the relay thread and watch `published_at` fill and `XRANGE events:orders` grow.
2. Simulate the crash: XADD one envelope by hand without marking its row, run the relay, and confirm the stream holds that envelope id twice while the row ends published — then note which id the consumer in 063 must dedupe on.

**Done when** place/pay/ready each commit their event row atomically (kill the process mid-settle in a scratch copy and find either both rows or neither), the relay drains the outbox to the stream exactly once per row under two concurrent relays, a simulated crash duplicates rather than loses, and XRANGE shows envelopes whose ids match the outbox rows they came from.

## Before moving on
<!-- bite: 06f3c852-59b3-4bae-b4f1-209283ced7f7 -->

Events now cross the boundary without a crash-shaped hole: written with the change, relayed at-least-once into a durable stream, dedupe-ready by envelope id. The API can ring the bell and trust the letter.

What remains is the reader: a consumer that takes each event once (by id), sends the text or email, and keeps its own place — and gets stuck messages unstuck. That's Splitting Out 3 (063).

**Next:** [[backend/frameworks/flask/07-more-than-one-service/063-splitting-out-a-microservice-3|Splitting Out a Microservice 3: Consumers and the Notifications Service]] (063). Redis Streams consumer groups, acks and stuck messages, and the notifications service itself.

## Related
<!-- bite: 45e85e96-6cf9-44e7-a810-8ff521d46894 -->

- [[backend/frameworks/flask/07-more-than-one-service/061-splitting-out-a-microservice-1|Previous: Splitting Out 1]]
- [[backend/frameworks/flask/05-what-real-products-need/039-background-jobs-1|Background Jobs 1]] — the receipt job this pattern generalises

## About this lesson
<!-- bite: 1dc214e1-75f7-44e0-8acb-6ccdfbf393d4 -->

- **Not run yet:** written from [[backend/frameworks/express/07-more-than-one-service/062-splitting-out-a-microservice-2|Splitting Out 2]] in Flask idiom (outbox rows written on the caller's psycopg transaction connection via `add_to_outbox(conn, …)` — the ledger-`post` rule; relay as a daemon thread in `worker.py` beside the job loop, claiming `FOR UPDATE SKIP LOCKED` batches and XADD-ing envelopes with the outbox UUID as their id, marking published in the same transaction), and not run as a whole. Verified in scratch while writing against real Postgres + Redis: place/settle/ready each commit their event row with the change, the relay drains once (second run finds nothing), a hand-simulated crash-after-XADD republishes the same envelope id (at-least-once, duplicate present), and the canceller's portions restore. Scratch ran on locally-present `postgres:16-alpine` + `redis:7-alpine`; lessons pin `postgres:17` / `redis:7` (official runs queued in LIVE-RUNS). Migration added: `020_outbox.sql`. No HTTP routes added; pin stays 56. The consumer side is 063 (batch 10) — this one's Next points at it.
- **Level:** Advanced. Part 2 of 4 in this subject's splitting arc (part 3 is 063), in [[backend/frameworks/flask/index|Flask]]. Covers the two-write crash gap, the outbox table and same-transaction event writes on the caller's connection (placed/paid/ready/collected), the SKIP LOCKED relay into a bounded Redis Stream publishing at-least-once with envelope-id identity, and why duplicates — never losses — are the remaining failure mode.
