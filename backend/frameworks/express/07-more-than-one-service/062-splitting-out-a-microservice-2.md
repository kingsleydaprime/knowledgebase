---
id: ed3e9331-e9fa-4a8d-b7cd-3430dfa0e4ef
---

# Splitting Out a Microservice 2: The Outbox and the Relay

**An outbox is a table where a service writes the events it wants to publish, in the same database transaction as the change itself.**

## Before you start
<!-- bite: 41394b56-506d-4f1e-b95a-66333bb03b6d -->

You should have the monorepo, the private databases and `contracts/events.ts` from [[backend/frameworks/express/07-more-than-one-service/061-splitting-out-a-microservice-1|Splitting Out a Microservice 1]], and `markSucceeded` from [[backend/frameworks/express/05-what-real-products-need/037-payments-and-webhooks-2|Payments and Webhooks 2]].

After this lesson you will be able to:

1. Explain why saving a change and then publishing its event can lose the event, or announce one that never happened.
2. Write events into an outbox table in the same transaction as the change.
3. Build a relay that publishes them to a Redis Stream at least once, safely even with two workers.

## What an outbox is
<!-- bite: cbbd65ad-4454-47c0-8029-dcd6573f7c56 -->

Part 1 gave our events a shape. Now the API has to send them. But it saves a payment in Postgres and announces it in Redis, and no transaction covers both. So how do we make sure a change and its event never disagree? **A separate loop, the relay, then publishes them.** Because the change and its event are saved together, they can never disagree.

This is part 2 of 4. We see the gap a crash falls through, close it with an outbox, write the relay, and look back at the gaps from earlier lessons it closes. Part 3 builds the service that reads the events.

## Where we stopped
<!-- bite: 6fb56e0e-b3dc-4f29-bb04-8d22ac45da55 -->

Part 1 split Mama Put into the API and an empty notifications service, with private databases and a shared contract for events like `order.paid`. The API now has to publish those events, and the first way anyone tries has a hole in it.

## Terms used in this lesson
<!-- bite: afea8abb-90fa-45a2-9bab-e9a05c12f7dd -->

1. **Outbox**: This is a table where a service writes the events it wants to publish, in the same database transaction as the change itself. A separate process then publishes them.
2. **Stream**: This is an ordered log of messages that stay there after being read. Redis Streams are one kind.
3. **Relay**: This is the small loop that reads unpublished rows from the outbox, adds them to the stream, and marks them published.
4. **At-least-once delivery**: This means every message gets delivered, but some may be delivered twice, so whoever receives them must cope with repeats.

## Step 1: the outbox
<!-- bite: 8310496c-cf1a-4a23-a48d-a4535b4c873c -->

Here's the problem Payments and Webhooks 2 and Background Jobs and Queues 2 kept pointing at. In `markSucceeded`, we update Postgres, then publish to Redis:

```ts
await payments.markSucceeded(reference);    // Postgres
await events.publish("order.paid", {...});  // Redis
```

Crash between the two lines, and the order is paid but nobody ever hears about it. Swap them, and a crash means everyone hears about a payment that never got saved. There's no transaction across Postgres and Redis.

The **outbox** fixes it by writing the event to **Postgres**, in the **same transaction** as the change:

`api/migrations/022_outbox.sql`:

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

`api/src/events/outbox.ts`:

```ts
import type pg from "pg";

export async function addToOutbox(tx: pg.PoolClient, type: string, version: number, data: object) {
  await tx.query("INSERT INTO outbox (type, version, data) VALUES ($1, $2, $3)", [type, version, JSON.stringify(data)]);
}
```

and in `markSucceeded`, inside the transaction it already had:

```ts
return inTransaction(pool, async (tx) => {
  const updated = await tx.query(/* the conditional UPDATE from Payments and Webhooks 2 */);
  if (updated.rowCount === 0) return "already-settled" as const;

  const order = await tx.query(/* UPDATE orders SET paid_at = now() ... RETURNING * */);
  if (order.rowCount === 0) return "order-was-already-paid" as const;

  const row = order.rows[0];
  await addToOutbox(tx, "order.paid", 1, {
    orderId: row.id,
    customerId: row.customer_id,
    dishId: row.dish_id,
    quantity: row.quantity,
    totalKobo: row.total_kobo,
    paidAt: row.paid_at.toISOString(),
  });
  return "paid" as const;
});
```

Now "the order is paid" and "there's an `order.paid` event to send" are committed together, or not at all. Postgres guarantees it. The same goes in `updateStatus` for `order.ready` and `order.collected`, and in `place` for `order.placed`.

## Step 2: the relay
<!-- bite: 7d4f0de0-e999-4f01-9249-615132c1ad8c -->

Something must move events from the outbox to the stream. That's the **relay**, a small loop in the API's worker:

```ts
// api/src/events/relay.ts
export function createOutboxRelay(deps: { pool: pg.Pool; redis: Redis; log: Log }) {
  async function runOnce() {
    return inTransaction(deps.pool, async (tx) => {
      const { rows } = await tx.query(
        `SELECT id, type, version, data, occurred_at FROM outbox
          WHERE published_at IS NULL
          ORDER BY occurred_at
          LIMIT 100
          FOR UPDATE SKIP LOCKED`,
      );
      for (const row of rows) {
        const envelope = {
          id: row.id, type: row.type, version: row.version,
          occurredAt: row.occurred_at.toISOString(), source: "api", data: row.data,
        };
        await deps.redis.xadd("events:orders", "MAXLEN", "~", "100000", "*", "event", JSON.stringify(envelope));
        await tx.query("UPDATE outbox SET published_at = now() WHERE id = $1", [row.id]);
      }
      return rows.length;
    });
  }

  return {
    start(everyMs = 500) {
      let stopped = false;
      (async function loop() {
        while (!stopped) {
          const sent = await runOnce().catch((err) => { deps.log("outbox relay failed", { error: err.message }); return 0; });
          if (sent === 0) await new Promise((r) => setTimeout(r, everyMs));
        }
      })();
      return () => { stopped = true; };
    },
    runOnce,
  };
}
```

`FOR UPDATE SKIP LOCKED` is Payments and Webhooks 3's trick again: run the relay in two workers, and they take different rows. When there's a backlog, it loops without waiting; when it's empty, it rests 500 ms.

`XADD events:orders MAXLEN ~ 100000 * event <json>` appends to the stream called `events:orders`. `*` lets Redis choose the message id (a timestamp and a counter). `MAXLEN ~ 100000` keeps roughly the last 100,000 events, so the stream doesn't grow forever; `~` lets Redis trim efficiently instead of exactly. Use the **queue** Redis (Background Jobs and Queues 1): `noeviction` and `appendonly`, because events must not vanish.

Can the relay publish an event twice? Yes: if it crashes after `XADD` but before the transaction commits, the row is still unpublished, and it's sent again next time. That's at-least-once delivery, the same deal as Paystack's webhooks and BullMQ's jobs. Which is why every event has an `id`, and every consumer skips ids it has already handled.

## Seeing a crash in the relay
<!-- bite: d5276934-3714-4647-833c-3106563b91a3 -->

What the outbox guarantees, and the one crash that makes an event arrive twice.

![The payment, the order and the outbox row commit in one transaction; the relay takes unpublished rows with FOR UPDATE SKIP LOCKED, adds each to events:orders with XADD, and marks it published; a crash after XADD but before the commit leaves the row unpublished, so the next run adds it again with the same event id, and the consumer skips the second copy, so the customer gets one receipt](../../../images/ex-outbox.svg)

## Step 3: what this replaces
<!-- bite: 35474b80-61a7-4197-9884-3f47eddc034d -->

Look back at the honest gaps from earlier lessons:

1. **Payments and Webhooks 3**: "the status change and the `enqueue` are two separate queries". Now the API's worker has its own consumer of `order.ready` that creates the partner webhook delivery. The event can't be lost, because it was committed with the status change.
2. **Background Jobs and Queues 2**: the sweeper for receipts. The receipt job is gone from the API entirely; notifications sends receipts from `order.paid`.
3. **Real-time Updates 2**: the kitchen feed can be fed from the same stream, so it hears about every paid order even when a direct publish would have failed.

One reliable source of "what happened", many readers.

## The TypeScript in this lesson
<!-- bite: 487cc488-66fe-457a-8e3a-88059b42347e -->

1. **`(async function loop() { ... })()`**: An async function started immediately and not awaited, so `start` returns at once while the loop runs on.
2. **`await new Promise((r) => setTimeout(r, everyMs))`**: A promise that resolves after a delay: the usual way to "sleep" in async code.

## Your project so far
<!-- bite: 1687c095-c96b-4100-beb3-f8813b85e1a5 -->

```text
mama-put/
└── api/
    ├── migrations/   001 … 021
    │   └── 022_outbox.sql                ← NEW
    └── src/
        ├── events/
        │   ├── outbox.ts                 ← NEW: addToOutbox(tx, ...)
        │   └── relay.ts                  ← NEW: outbox → events:orders, SKIP LOCKED
        ├── payments/ · orders/           ← write their events into the outbox, in the same transaction
        └── worker.ts                     ← also runs the relay
```

Only the new and changed files are shown. Receipts still come from the API's own worker until part 3.

## Common mistakes
<!-- bite: 043b8232-db20-4673-8586-182ad518b0ba -->

1. **Publishing straight after committing.** A crash in between loses the event for good. Use the outbox.
2. **Publishing before committing.** Everyone hears about something that then didn't happen.
3. **Assuming each event arrives once.** The relay and the stream both deliver at least once. Skip ids you've handled.

## Check your understanding
<!-- bite: d2644e19-2e13-46e3-82a3-bc634cd57932 -->

Try each one before you open the answer.

1. <!-- q: open id="bc3d8161" -->
   The API commits a payment and crashes before the relay runs. Is the `order.paid` event lost?

   <details><summary>Answer</summary>

   No. The event was written to the outbox in the same transaction as the payment, so it's in Postgres. When the worker starts again, the relay finds it unpublished and publishes it.

   </details>

2. <!-- q: open id="f87beadf" -->
   The relay publishes an event and crashes before marking it published. What happens, and why is it safe?

   <details><summary>Answer</summary>

   The row is still unpublished, so the next run publishes it again: the stream gets two copies of the same event, with the same `id`. Consumers check `sent_notifications` by event id and skip the second, so the customer gets one receipt.

   </details>

3. <!-- q: mcq id="31d65911" -->
   `markSucceeded` commits the payment to Postgres, then publishes `order.paid` to Redis on the next line. What's wrong with that?

   - [x] A crash between the two lines loses the event for good
   - [ ] Redis is too slow to publish from a request
   - [ ] Postgres can't commit while Redis is connected
   - [ ] Events must be published before the change

   <details><summary>Answer</summary>

   There's no transaction across Postgres and Redis. A crash between the two lines leaves the order paid and nobody ever told. The outbox puts the event in the same Postgres transaction instead.

   </details>

4. <!-- q: mcq id="d5292215" -->
   The relay runs in two workers at once. What stops them both publishing the same outbox rows?

   - [x] `FOR UPDATE SKIP LOCKED`
   - [ ] `MAXLEN ~ 100000`
   - [ ] The `*` message id
   - [ ] `ORDER BY occurred_at`

   <details><summary>Answer</summary>

   `FOR UPDATE SKIP LOCKED`: each worker locks the rows it takes, and the other skips locked rows, so they take different ones (Payments and Webhooks 3's trick again).

   </details>

5. <!-- q: gap id="63988431" answers="100000|100,000|100 000" -->
   `XADD events:orders MAXLEN ~ 100000 * event <json>` keeps roughly the last ___ events in the stream.

   <details><summary>Answer</summary>

   100,000. The `~` lets Redis trim roughly, which is faster than exactly.

   </details>

6. <!-- q: open id="66670193" -->
   The relay finds the outbox empty. What does it do next, and why doesn't it just loop again straight away?

   <details><summary>Answer</summary>

   It waits 500 ms before trying again, so it doesn't hammer Postgres with empty queries. When there's a backlog it loops without waiting, so events don't queue up.

   </details>

## Practice
<!-- bite: 806e63b6-5c9b-4fcd-9188-bb2c01b13577 -->

1. Add the `022_outbox.sql` migration and `addToOutbox`, and write `order.paid` from `markSucceeded` inside its transaction.
2. Add `addToOutbox` to `updateStatus` (`order.ready`, `order.collected`) and `place` (`order.placed`), each inside its transaction.
3. Start the relay in the worker, and watch events arrive with `redis-cli XRANGE events:orders - +`.

**Done when** paying for an order leaves exactly one `order.paid` row in `outbox` and it shows up in `events:orders` within a second, and killing the worker in the middle of relaying, then starting it again, still gets every event into the stream (one may be there twice, with the same `id`).

## Before moving on
<!-- bite: 38b6be05-1f01-48d5-833a-3afe75edd976 -->

The API now says what happened, reliably: every change and its event are committed together, and the relay gets each event into `events:orders` at least once.

But nobody is listening yet. And whoever listens must cope with the same event twice, with a copy of itself that crashes halfway, and with events it has never heard of.

**Next:** [[backend/frameworks/express/07-more-than-one-service/063-splitting-out-a-microservice-3|Splitting Out a Microservice 3: Consumers and the Notifications Service]]. Consumer groups, acks and claiming stuck messages, then the notifications service itself.

## Related
<!-- bite: 74835312-4393-4b98-a2ca-7bd511f651fe -->

- [[backend/frameworks/express/05-what-real-products-need/037-payments-and-webhooks-2|Payments and Webhooks 2]]: `markSucceeded`, which now writes the outbox row
- [[backend/frameworks/express/05-what-real-products-need/040-background-jobs-2|Background Jobs and Queues 2]]: the gap between Postgres and Redis, the first time
- [[backend/frameworks/express/07-more-than-one-service/061-splitting-out-a-microservice-1|Previous: Splitting Out a Microservice 1]]

## About this lesson
<!-- bite: 14d16073-3b5a-4dcb-8853-d645db699218 -->

**Level:** Advanced. Lesson 62, part 2 of 4 on splitting out a microservice, in [[backend/frameworks/express/index|Express]]. Covers why save-then-publish loses events, the outbox pattern written in the same transaction as the change, a relay with `FOR UPDATE SKIP LOCKED` and `XADD` with trimming, at-least-once delivery and event ids, and the gaps from the payments, jobs and real-time lessons it closes. Split from the single "Splitting Out a Microservice" lesson on 2026-12-10.
