---
id: b24b9239-6c0a-4870-826e-549bf3fcc8f4
---

# Splitting Out a Microservice 2: The Outbox and the Relay

**An outbox is a table where a service writes the events it wants to publish, in the same database transaction as the change itself.**

## Before you start
<!-- bite: 9ac7a994-daab-4c35-9bc5-027aeb28536f -->

You should have the monorepo, the private databases and `contracts/events.py` from [[backend/frameworks/fastapi/07-more-than-one-service/061-splitting-out-a-microservice-1|Splitting Out a Microservice 1]], and `mark_succeeded` from [[backend/frameworks/fastapi/05-what-real-products-need/037-payments-and-webhooks-2|Payments and Webhooks 2]] and Payments and Webhooks 4's ledger posting.

After this lesson you will be able to:

1. Explain why saving a change and then publishing its event can lose the event, or announce one that never happened.
2. Write events into an outbox table in the same transaction as the change.
3. Build a relay that publishes them to a Redis Stream at least once, safely even with two workers.

## What an outbox is
<!-- bite: 1ec3f385-0fd6-4d24-8251-08a525623d5d -->

Part 1 gave our events a shape. Now the API has to send them. But it saves a payment in Postgres and announces it in Redis, and no transaction covers both. So how do we make sure a change and its event never disagree? **A separate loop, the relay, then publishes them.** Because the change and its event are saved together, they can never disagree.

This is part 2 of 4. We see the gap a crash falls through, close it with an outbox, write the relay, and look back at the gaps from earlier lessons it closes. Part 3 builds the service that reads the events.

## Where we stopped
<!-- bite: fb941d44-e744-43ea-9a93-23dece6c4256 -->

Part 1 split Mama Put into the API and an empty notifications service, with private databases and a shared contract for events like `order.paid`. The API now has to publish those events, and the first way anyone tries has a hole in it.

## Terms used in this lesson
<!-- bite: 048ba2b8-baed-4b4e-b50d-618f1995fcb5 -->

1. **Outbox**: This is a table where a service writes the events it wants to publish, in the same database transaction as the change itself. A separate process then publishes them.
2. **Stream**: This is an ordered log of messages that stay there after being read. Redis Streams are one kind.
3. **Relay**: This is the small loop that reads unpublished rows from the outbox, adds them to the stream, and marks them published.
4. **At-least-once delivery**: This means every message gets delivered, but some may be delivered twice, so whoever receives them must cope with repeats.

## Step 1: the outbox
<!-- bite: 3bdb7e44-6d44-49f4-8800-4c0c6a8d2618 -->

Here's the problem Payments and Webhooks 3 and Background Jobs 2 kept pointing at. In `mark_succeeded`, we update Postgres, then publish to Redis:

```python
await payments.mark_succeeded(reference)    # Postgres
await events.publish("order.paid", {...})   # Redis
```

Crash between the two lines, and the order is paid but nobody ever hears about it. Swap them, and a crash means everyone hears about a payment that never got saved. There's no transaction across Postgres and Redis.

The **outbox** fixes it by writing the event to **Postgres**, in the **same transaction** as the change. `api/migrations/020_outbox.sql` (the next number after `019_mcp.sql` — the API's own migration sequence continues inside `api/`):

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
async def add_to_outbox(conn, type_: str, version: int, data: dict) -> None:
    await conn.execute(
        "INSERT INTO outbox (type, version, data) VALUES ($1, $2, $3::jsonb)",
        type_, version, json.dumps(data),
    )
```

and in `mark_succeeded`, inside the transaction it already had (Payments and Webhooks 4's version, ledger post and all):

```python
async with conn.transaction():
    row = await conn.fetchrow(..., reference, fees_kobo)   # the conditional UPDATE from Payments 2/4
    if row is None:
        return {"kind": "already-settled"}
    await post(conn, reference=f"capture:{reference}", kind="capture", order_id=row["order_id"], entries=[...])
    result = await conn.execute("UPDATE orders SET paid_at = now() ... RETURNING ...")
    if result == "UPDATE 1":
        await add_to_outbox(conn, "order.paid", 1, {
            "order_id": order.id,
            "customer_id": order.customer_id,
            "dish_id": order.dish_id,
            "quantity": order.quantity,
            "total_kobo": row["amount_kobo"],
            "paid_at": paid_at_iso,
        })
        return {"kind": "paid"}
```

Now "the order is paid" and "there's an `order.paid` event to send" are committed together, or not at all. Postgres guarantees it. The same goes in `update_status` for `order.ready` and `order.collected`, and in `place` for `order.placed`. Note this is the receipt-job trick from Background Jobs 1 generalised: there, a *job* row joined the payment transaction; here, an *event* row joins every change that other services must hear about.

## Step 2: the relay
<!-- bite: b4327373-9539-40cc-ae85-d266a7a87f72 -->

Something must move events from the outbox to the stream. That's the **relay**, a small loop in the API's worker (`api/worker.py`), Background Jobs 1's loop shape with our own claim query:

```python
async def run_relay_once(pool, redis_client) -> int:
    async with pool.acquire() as conn:
        async with conn.transaction():
            rows = await conn.fetch(
                """SELECT id, type, version, data, occurred_at FROM outbox
                    WHERE published_at IS NULL
                    ORDER BY occurred_at
                    LIMIT 100
                    FOR UPDATE SKIP LOCKED"""
            )
            for row in rows:
                envelope = {
                    "id": str(row["id"]), "type": row["type"], "version": row["version"],
                    "occurredAt": row["occurred_at"].isoformat(),
                    "source": "api", "data": row["data"],
                }
                await redis_client.xadd(
                    "events:orders", {"event": json.dumps(envelope)},
                    maxlen=100_000, approximate=True,
                )
                await conn.execute("UPDATE outbox SET published_at = now() WHERE id = $1", row["id"])
            return len(rows)


async def run_relay(pool, redis_client, stop: asyncio.Event) -> None:
    while not stop.is_set():
        sent = await run_relay_once(pool, redis_client)
        if sent == 0:
            try:
                await asyncio.wait_for(stop.wait(), timeout=0.5)
            except TimeoutError:
                pass
```

`FOR UPDATE SKIP LOCKED` is Payments and Webhooks 3's trick again: run the relay in two workers, and they take different rows. When there's a backlog, it loops without waiting; when it's empty, it rests 500 ms.

`XADD events:orders MAXLEN ~ 100000 * event <json>` appends to the stream called `events:orders`. `*` lets Redis choose the message id (a timestamp and a counter). `MAXLEN ~ 100000` keeps roughly the last 100,000 events, so the stream doesn't grow forever; `~` lets Redis trim efficiently instead of exactly. Use the **limits Redis** (`REDIS_URL`, `noeviction`): events must not vanish to make room, which is exactly the store Caching with Redis 2 set up for things that can't be evicted.

Can the relay publish an event twice? Yes: if it crashes after `XADD` but before the transaction commits, the row is still unpublished, and it's sent again next time. That's at-least-once delivery, the same deal as Paystack's webhooks and our Postgres job queue. Which is why every event has an `id`, and every consumer skips ids it has already handled (part 3).

## Seeing a crash in the relay
<!-- bite: e427c933-e044-43f4-9441-1272c8e82a4a -->

What the outbox guarantees, and the one crash that makes an event arrive twice.

![The payment, the order and the outbox row commit in one transaction; the relay takes unpublished rows with FOR UPDATE SKIP LOCKED, adds each to events:orders with XADD, and marks it published in the same transaction; a crash after XADD but before the commit leaves the row unpublished, so the next run adds it again with the same event id, and the consumer skips the second copy, so the customer gets one receipt](../../../images/fa-outbox.svg)

## Step 3: what this replaces
<!-- bite: a3ae01cb-aa5b-4ef5-987b-c7d3d1a401bf -->

Look back at the honest gaps from earlier lessons:

1. **Payments and Webhooks 3**: "the status change and the `enqueue` are two separate queries". Now the API's worker has its own consumer of `order.ready` that creates the partner webhook delivery. The event can't be lost, because it was committed with the status change.
2. **Background Jobs 2**: the sweeper for receipts. The receipt job is gone from the API entirely; notifications sends receipts from `order.paid`.
3. **Real-time Updates 2**: the kitchen feed can be fed from the same stream, so it hears about every paid order even when a direct publish would have failed.

One reliable source of "what happened", many readers.

## The Python in this lesson
<!-- bite: 3f07ae3c-247c-4ea0-b912-62a67681ccf7 -->

1. **`INSERT INTO outbox ...` on the transaction `conn`**: The event row commits or rolls back with the change — the same connection-passing shape as Background Jobs 1's enqueue-in-transaction and the ledger's `post(conn, ...)`.
2. **`FOR UPDATE SKIP LOCKED` over unpublished rows**: Rival relays partition the backlog instead of double-publishing batches (the one intentional double is the crash-after-`XADD` case, deduped by event id downstream).
3. **`xadd(..., maxlen=100_000, approximate=True)`**: redis-py's spelling of `XADD ... MAXLEN ~ 100000 *`. Approximate trimming is the efficient default; exact lengths buy nothing here.
4. **`asyncio.wait_for(stop.wait(), timeout=0.5)`**: The interruptible rest from Background Jobs 1's worker loop — shutdown wakes the relay instantly instead of stranding it mid-sleep.
5. **The envelope built at relay time, not write time**: `occurred_at` is the *change's* moment (the row's insert time), carried through unchanged, so `occurredAt` means when it happened however long the relay lagged.

## Your project so far
<!-- bite: 9e159345-451a-448b-9435-2da6a99359e7 -->

```text
mama-put/
└── api/
    ├── migrations/
    │   └── 020_outbox.sql                ← NEW: outbox (partial index on unpublished)
    ├── events/
    │   ├── outbox.py                     ← NEW: add_to_outbox(conn, ...) on the caller's transaction
    │   └── relay.py                      ← NEW: outbox → events:orders stream, SKIP LOCKED batches
    ├── payments/ · orders/               ← write their events into the outbox, in the same transaction
    └── worker.py                         ← also runs the relay loop
```

Only the new and changed files are shown. Receipts still come from the API's own worker until part 3.

## Common mistakes
<!-- bite: 988d2ec8-bfc6-4842-8c28-2ea5a0964aa0 -->

1. **Publishing straight after committing.** A crash in between loses the event for good. Use the outbox.
2. **Publishing inside the transaction to Redis.** Redis doesn't roll back; a crash after `XADD` but before commit announces changes that never happened. Commit first (the outbox row *is* the commit), relay second.
3. **A relay without `SKIP LOCKED`.** Two workers publish the same batches. Claim disjoint rows.
4. **No event id, or consumers that don't dedupe.** At-least-once guarantees duplicates; the id is how consumers skip the second copy.
5. **Events in the cache Redis.** `allkeys-lru` will evict a stored event under pressure. Streams live in the `noeviction` store.

## Check your understanding
<!-- bite: 75a2090b-4c91-406b-8f83-598d9cdee12c -->

Try each one before you open the answer.

1. <!-- q: open id="9faa579a" -->
   `mark_succeeded` commits, then the process crashes before publishing `order.paid` to Redis. With the outbox, what still happens, and when?

   <details><summary>Answer</summary>

   The outbox row committed *with* the payment, so it survives. The relay (same process after restart, or another worker) finds it unpublished, `XADD`s it to `events:orders`, and marks it published. The event is late, never lost.

   </details>

2. <!-- q: mcq id="e1da6e0e" -->
   The relay `XADD`s an event, then crashes before its transaction commits. What does the next relay run do, and why is that safe?

   - [x] Publishes the same event again with the same id; consumers skip ids they've handled
   - [ ] The event is lost; the row was already marked
   - [ ] Redis rolls the stream entry back
   - [ ] The payment is rolled back too

   <details><summary>Answer</summary>

   The row is still unpublished (the mark rolled back with the transaction), so it's sent again — at-least-once. Safety comes from the event id: consumers dedupe, so the customer still gets one receipt.

   </details>

3. <!-- q: exact id="a82483a8" answer="100000" accept="100,000" -->
   The relay appends with `MAXLEN ~` trimming. Roughly how many events does the stream keep?

   <details><summary>Answer</summary>

   About 100,000 (the `~` makes it approximate: Redis trims efficiently at node boundaries rather than to the exact count).

   </details>

4. <!-- q: open id="675704cf" -->
   Why does the relay claim rows with `FOR UPDATE SKIP LOCKED` instead of plain `SELECT`?

   <details><summary>Answer</summary>

   Two relays running at once would otherwise read the same unpublished batch and publish every event twice (systematically, not just on crashes). `SKIP LOCKED` partitions the rows: each relay takes disjoint rows, the same claim shape as webhook deliveries and the job queue.

   </details>

5. <!-- q: mcq id="e46ff0bc" -->
   Which gap from earlier lessons does the outbox close for partner webhooks?

   - [x] Status change and delivery enqueue were separate queries; a crash between them lost the webhook — now `order.ready` commits with its event
   - [ ] Webhooks had no signature
   - [ ] The kitchen stream missed orders
   - [ ] Receipts had no job

   <details><summary>Answer</summary>

   Payments and Webhooks 3's honest gap: crash between the status `UPDATE` and the delivery `enqueue`. With the event committed in the same transaction as the status, the worker's consumer can always rebuild the delivery from the stream.

   </details>

## Practice
<!-- bite: 9552eac0-d1de-4ef0-a4cf-598946570098 -->

1. Add migration 020, `add_to_outbox` in `mark_succeeded` and `update_status`, and the relay in `worker.py`.
2. Crash drill: settle a payment, stop the worker before the relay runs (SIGSTOP), start it again, and watch the event appear in the stream (`XRANGE events:orders - +`).

**Done when** a settled payment's `order.paid` event reaches the stream exactly once in the normal walk; killing the relay between `XADD` and commit (slow it with a debug sleep in a scratch copy) produces the same event id twice in the stream and the row still ends published; and two relay copies partition a 250-event backlog between them (100 + 100 + 50) with no duplicates.

## Before moving on
<!-- bite: a94282f2-3e65-4e2a-b16f-c495a6ede99f -->

Changes and their events now commit together, and a small claim-based loop publishes them at least once to a stream that keeps them — the reliable source every later consumer reads from.

Next, the other half of the split: the notifications service that reads this stream, asks the API for what it lacks, and sends the messages — in its own process, on its own deploys, with its own failures.

**Next:** [[backend/frameworks/fastapi/07-more-than-one-service/063-splitting-out-a-microservice-3|Splitting Out a Microservice 3: Consumers and the Notifications Service]]. Redis Streams consumer groups, acks and stuck messages, and the notifications service itself.

## Related
<!-- bite: 56943bd6-4558-4ebc-a8e6-0421d8846b64 -->

- [[backend/frameworks/fastapi/07-more-than-one-service/061-splitting-out-a-microservice-1|Previous: Splitting Out a Microservice 1]]
- [[backend/frameworks/fastapi/05-what-real-products-need/038-payments-and-webhooks-3|Payments and Webhooks 3]] — the separate-queries gap this closes
- [[backend/frameworks/fastapi/05-what-real-products-need/039-background-jobs-1|Background Jobs and Queues 1]] — the in-transaction enqueue this generalises

## About this lesson
<!-- bite: c5f5645e-88b8-415c-a912-5f95e1d9a45a -->

- **Not run yet:** written from [[backend/frameworks/express/07-more-than-one-service/062-splitting-out-a-microservice-2|Splitting Out a Microservice 2]] in FastAPI/asyncpg/redis-py idiom, and not run. Adaptations pinned: the outbox row is written on the caller's transaction connection (the Background Jobs 1 enqueue-in-transaction and ledger `post(conn, ...)` shape), so `order.paid` commits atomically with the payment, the ledger capture and `paid_at`; the relay is a worker-loop task claiming batches with `FOR UPDATE SKIP LOCKED` (two relays partition work), publishing via redis-py `xadd(..., maxlen=100_000, approximate=True)` to the `events:orders` stream in the `noeviction` limits Redis and marking rows published in the same transaction — crash-after-`XADD` duplicates carry the envelope id for consumer dedupe, at-least-once as everywhere in this subject. Migration `020_outbox.sql` continues the API's sequence after `019_mcp.sql`. No routes added: contract pin stays 118. Live-check risks: `xadd` argument encoding (`maxlen`/`approximate`) in the installed redis-py, transaction duration while awaiting Redis inside the claim transaction, `SKIP LOCKED` partitioning under two relays, and stream trimming behaviour at 100,000 entries.
- **Level:** Intermediate → Advanced. Lesson 62, part 2 of 4 on splitting out a microservice, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers the commit-then-publish crash gap, the outbox table written in the change's transaction, a SKIP LOCKED relay publishing at-least-once to a Redis Stream with event-id dedupe, and the earlier gaps (partner webhooks, receipt sweeper, kitchen feed) this one mechanism closes.
