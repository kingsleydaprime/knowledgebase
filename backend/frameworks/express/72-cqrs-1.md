---
id: c943dbfe-8863-4593-9bae-d84f6a82e483
---

# CQRS 1: A Board Shaped for the Kitchen

To draw one card, the kitchen screen now joins orders, dishes, payments and the delivery saga, and it does that for every open order, every time a tablet reconnects, at the busiest moment of the day. The screen wants one shape; the tables store another. What if the kitchen had a table of its own, shaped exactly like its screen?

## Before you start
<!-- bite: 4cf0a9b9-24c4-43c5-8e22-b1eafbcbc3b4 -->

You should have the delivery saga from [[backend/frameworks/express/71-sagas-2|Sagas 2]], the kitchen stream from [[backend/frameworks/express/47-real-time-1|Real-time Updates 1]], and the outbox and consumer groups from Splitting Out a Microservice 2 and 3.

The idea is taught in the core's [[backend/11-system-design/06-cqrs-1/index|CQRS 1]]; these two lessons build Mama Put's.

After this lesson you will be able to:

1. Say what CQRS is, and when a screen deserves its own read model.
2. Build a read model table for the kitchen, filled by a projector from events.
3. Apply events safely when they arrive twice or out of order, using a version per order.
4. Show the cook their own change at once, even though the read model is a moment behind.

## What CQRS is
<!-- bite: 8dd9ebba-b931-4069-8342-b383e3a20da5 -->

**CQRS (command query responsibility segregation) means using one model to change data and a different model to read it. Commands (place an order, mark it ready) go to the tables built to keep the rules. Queries (what's on the kitchen board?) read from tables built for one screen, kept up to date from the changes.** The two sides hold the same facts in different shapes, and the read side is a moment behind the write side.

This is part 1 of 2 on CQRS. This part builds the kitchen's read model and keeps it right. Part 2 rebuilds it from the event history when it's wrong, or when its shape has to change.

## Where we stopped
<!-- bite: 634f5223-a3f4-49ea-97e9-fec2cf0d4dd0 -->

Real-time Updates 1's kitchen stream starts every connection with a snapshot. It began as one simple query: paid, open orders. Count what it needs now:

1. The order: id, quantity, status, fulfilment, when it was paid.
2. The dish's name, from `dishes`.
3. Whether it's paid, from `payments`.
4. For delivery orders, the saga's state, and the rider's name and ETA, from `delivery_sagas` and the saga log.
5. Which **column** the card goes in, worked out from all of that: waiting for a rider, to cook, ready.

So the snapshot is a five-way join with a `CASE` deciding the column, run for every tablet on every reconnect, against the same tables that taking orders and settling payments are writing to at lunchtime. And every change to the screen means touching a query that the order and payment code also lean on.

The kitchen doesn't want orders. It wants a **board**: one row per card, already in its column.

## Think of it like this
<!-- bite: 4416718d-0919-444e-8972-5ede0122f5d0 -->

Mama keeps the **order book** at the counter: every order, every payment, crossed out and corrected, the record that settles arguments.

In the kitchen there's a **whiteboard**: one line per plate to cook, in three columns. Nobody cooks from the order book. Kemi, who takes orders, also walks to the kitchen and updates the whiteboard whenever something changes.

The whiteboard is always a few seconds behind the book. Nobody minds. And if the whiteboard is ever wiped by accident, Kemi can rewrite it from the book.

**Where the picture stops working.** Kemi updates the whiteboard in the order things happened. Our events can arrive twice, and out of order, so the board has to know which news is newer. That's this lesson's version number.

## Terms used in this lesson
<!-- bite: 26c11092-5f87-4144-ae47-bdbe82f87f34 -->

1. **Write model**: This is the tables that commands change and that keep the rules: `orders`, `payments`, `delivery_sagas`.
2. **Read model**: This is a table shaped for one screen or one question, filled from the write model's changes. Also called a **projection**.
3. **Projector**: This is the consumer that reads events and updates a read model.
4. **Lag**: This is how far the read model is behind the write model, in seconds.
5. **Version**: This is a number on each order that goes up by one with every change. An event carries the version the order had after that change.

## Step 1: the board's table
<!-- bite: 434dd80a-688e-4031-bfd8-d282d160ce6b -->

The read model is a table in the API's own database. CQRS doesn't need a separate database; it needs a separate **shape**, written by one thing only. `api/migrations/016d_kitchen_board.sql`:

```sql
CREATE TABLE kitchen_board (
  order_id          bigint      PRIMARY KEY,
  order_version     integer     NOT NULL,
  board_column      text        NOT NULL CHECK (board_column IN ('waiting-for-rider', 'to-cook', 'ready', 'gone')),
  dish_name         text        NOT NULL,
  quantity          integer     NOT NULL,
  fulfilment        text        NOT NULL,
  paid_at           timestamptz NOT NULL,
  rider_name        text,
  rider_eta_minutes integer,
  updated_at        timestamptz NOT NULL DEFAULT now()
);
CREATE INDEX kitchen_board_open_idx ON kitchen_board (board_column, paid_at) WHERE board_column <> 'gone';
```

No foreign keys, no joins: everything a card shows is in its row. The snapshot becomes:

```sql
SELECT * FROM kitchen_board WHERE board_column <> 'gone' ORDER BY paid_at
```

One partial index, and the rows come out already sorted. It doesn't touch `orders`, `payments` or `delivery_sagas` at all, so a lunchtime full of tablets reconnecting doesn't compete with customers placing orders.

## Seeing the two sides
<!-- bite: ee01468c-50da-4e17-92fd-1e6ea84f3ca6 -->

Commands on one side, the board on the other, and events in between.

![The write side: POST /v2/orders, Paystack's webhook, the cook's ready button and the delivery saga change orders, payments and delivery_sagas, and write events to the outbox in the same transaction; the relay puts them on events:orders; on the read side, the kitchen-board projector applies them to kitchen_board and announces each change; the kitchen tablets read only kitchen_board, with one indexed query and no joins](../../images/ex-cqrs-sides.svg)

## Step 2: events that carry the order's facts
<!-- bite: 080f5acd-c3e7-4104-979b-23efd9a47886 -->

The projector has only events to go on. So every event about an order must carry what the board needs, and the order's **version**.

The version is new: `016d` also adds `ALTER TABLE orders ADD COLUMN version integer NOT NULL DEFAULT 1, ADD COLUMN updated_at timestamptz NOT NULL DEFAULT now()`, and every statement that changes an order now says `version = version + 1, updated_at = now()` and `RETURNING version`. Every event about the order is written in the same transaction (the outbox rule from Splitting Out a Microservice 2) and carries the version from that `RETURNING`.

In `contracts/events.ts`, the order events share one part, added to each as optional fields (adding fields is a safe change, Splitting Out a Microservice 1):

```ts
export const OrderFacts = z.object({
  orderVersion: z.number().int(),
  status: z.enum(["awaiting-rider", "pending", "ready", "collected", "cancelled"]),
  fulfilment: z.enum(["pickup", "delivery"]),
  dishName: z.string(),               // the name as ordered: a fact of this order
  quantity: z.number().int(),
  paidAt: z.iso.datetime(),
});
```

`order.paid`, `order.ready`, `order.collected` and `order.cancelled` include these. `delivery.booked` does too, plus `riderName` (the rider's first name only) and `etaMinutes`. To get the version right, Sagas 1's `start-cooking` command now writes `delivery.booked` itself, in the same transaction as its `UPDATE orders ... RETURNING version`, instead of a separate `publish` command.

Isn't `dishName` a copy of data from elsewhere, which Splitting Out a Microservice 1 warned about? Not quite. The dish's name **today** lives in `dishes` and can change. The name **as ordered** is a fact of this order, and doesn't. If Mama renames "Jollof" to "Party Jollof" at 12:30, an order placed at 12:20 is still the Jollof that was ordered.

## Step 3: the projector
<!-- bite: d0c1ee94-a10c-4ba7-b203-4f816c5be4c2 -->

`api/src/kitchen/board.projector.ts` is a consumer in its own group, `kitchen-board`, on `events:orders`:

```ts
const COLUMN: Record<OrderStatus, BoardColumn> = {
  "awaiting-rider": "waiting-for-rider", pending: "to-cook", ready: "ready", collected: "gone", cancelled: "gone",
};

export function createBoardProjector(deps: { pool: pg.Pool; announce: (orderId: string) => Promise<void> }) {
  return async function project(event: Envelope) {
    const facts = factsOf(event);                       // null for events the board doesn't use
    if (!facts) return;
    const rider = event.type === "delivery.booked" ? DeliveryBookedV1.parse(event.data) : null;

    await deps.pool.query(UPSERT, [
      facts.orderId, facts.orderVersion, COLUMN[facts.status], facts.dishName, facts.quantity,
      facts.fulfilment, facts.paidAt, rider?.riderName ?? null, rider?.etaMinutes ?? null,
    ]);
    await deps.announce(facts.orderId);                 // Real-time Updates 2's pub/sub: "this card changed"
  };
}
```

Every event, whatever its type, does the same thing: **upsert the whole card**. That's only possible because every event carries the order's facts. There's no "on `order.ready`, change the column" code that would need the card to exist already.

## Step 3: newer news wins
<!-- bite: 0a44bf98-e138-4be2-9ec8-5b5d3f29920e -->

The `UPSERT` is where the safety is:

```sql
INSERT INTO kitchen_board AS b
  (order_id, order_version, board_column, dish_name, quantity, fulfilment, paid_at, rider_name, rider_eta_minutes)
VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
ON CONFLICT (order_id) DO UPDATE SET
  board_column  = CASE WHEN EXCLUDED.order_version > b.order_version THEN EXCLUDED.board_column ELSE b.board_column END,
  quantity      = CASE WHEN EXCLUDED.order_version > b.order_version THEN EXCLUDED.quantity     ELSE b.quantity     END,
  order_version = GREATEST(b.order_version, EXCLUDED.order_version),
  rider_name        = COALESCE(b.rider_name, EXCLUDED.rider_name),
  rider_eta_minutes = COALESCE(b.rider_eta_minutes, EXCLUDED.rider_eta_minutes),
  updated_at    = now()
```

Two rules, for two kinds of field:

1. **Fields that change** (the column, the quantity) are taken only from an event with a **higher version** than the card has. An older event arriving late can't move a card backwards.
2. **Fields that are only ever set once** (the rider) are kept from whichever event brought them, in any order: `COALESCE` keeps the first non-empty value.

So an event arriving **twice** changes nothing the second time (same version, not higher). An event arriving **late** changes nothing it shouldn't. The projector doesn't need the events in order, and doesn't need Splitting Out a Microservice 3's "skip ids already handled" table, because applying any event any number of times, in any order, ends with the same card.

## Seeing events out of order
<!-- bite: 15de5e06-b7ad-4ffe-8038-12b5b8c10a00 -->

Order 42's events, arriving in the wrong order, against a naive "last one wins" board.

![Order 42's events: paid at version 2, booked at version 3 with rider Tunde, ready at version 4; they arrive as paid, ready, booked; a last-one-wins board ends on to-cook, showing cooked food as still to cook; with the version rule, ready at version 4 sets the column, booked at version 3 is too old to change the column but still fills in Tunde, and the card ends in ready with rider Tunde at version 4; a repeat of ready changes nothing](../../images/ex-board-versions.svg)

## Step 4: the stream reads the board
<!-- bite: f977a4c0-fdb6-479b-9888-6f73a01064b7 -->

Real-time Updates 1's kitchen stream changes in two places:

1. **The snapshot** is the one-line `SELECT` from step 1.
2. **The live changes** come from the projector's `announce`, not from raw events. After each upsert, the projector publishes the order id on the Redis channel `kitchen:board`; the stream reads that card from `kitchen_board` and sends it. So the tablets only ever see cards in the board's shape, never events they'd have to interpret.

The screen code gets simpler too: "replace card 42 with this" is the only message it handles, which is exactly what Real-time Updates 2's practice asked it to do with duplicates.

## Step 5: a moment behind, and the cook's own tap
<!-- bite: 6861f739-9785-4611-b18c-ce141a7b3dec -->

From the cook's tap to the board takes about a second: the transaction commits, the relay picks the outbox row up within 500 ms, the projector reads it from the stream, upserts, and announces. For the board, a second is nothing.

But the cook who taps "ready" on card 42 expects card 42 to move **now**, not a second later, and certainly not to jump back if an older announcement arrives in between. So:

1. `POST /v2/orders/42/ready` answers with the new version: `{ "data": { "id": "42", "status": "ready", "version": 4 } }`.
2. The tablet moves the card to "ready" at once, and remembers version 4 for card 42.
3. Any announcement for card 42 with a lower version is ignored by the tablet; version 4 or higher replaces the card.

The same version number does the same job on the screen as in the table: newer news wins. Everyone else's tablets see the change about a second later, which is fine; they didn't tap anything.

Watch the lag, too. The projector records the newest `occurredAt` it has applied; Observability 2 graphs `now − that` as `kitchen_board_lag_seconds`. If the board is 30 seconds behind at lunch, the projector is struggling, or stuck.

## Step 6: what the write side pays, and when not to bother
<!-- bite: 132693ec-cf25-46f2-9fa8-be792295ea1e -->

CQRS isn't free:

1. **Two shapes to keep in step.** Every new thing the board shows needs a field on the events and a line in the projector.
2. **A moment of lag**, which every screen that reads the board has to live with.
3. **One more consumer to watch**, and a read model that can drift if the projector has a bug (part 2's problem).

So most of Mama Put **doesn't** use it. The menu page reads `dishes` directly; order history reads `orders` with the indexes from Indexes and Query Plans 1 and 2. Give a screen its own read model when:

1. Its shape is very different from the tables (the board's columns are worked out from five tables).
2. It's read far more than the data changes (tablets reconnect all day; an order changes a few times).
3. Its reads hurt the writes, at the moment both are busiest.

The kitchen board is all three. Most screens are none.

## The TypeScript in this lesson
<!-- bite: 40476fb9-ec27-4e3c-afea-1b7ba72a9ae8 -->

1. **`Record<OrderStatus, BoardColumn>`**: an object with exactly one entry for every status. Add a status to `OrderStatus` and forget it here, and TypeScript says so.
2. **`rider?.riderName ?? null`**: `?.` gives `undefined` when `rider` is `null`; `??` turns that into `null`, which is what Postgres wants for "no value".
3. **`z.enum([...])`**: a zod schema that accepts only the listed strings, and gives TypeScript the same union.

## Your project so far
<!-- bite: f649613c-b158-4b6d-ad22-571bafd25991 -->

```text
mama-put/
├── contracts/events.ts                   ← OrderFacts in every order event; DeliveryBookedV1 with rider and ETA
└── api/
    ├── migrations/
    │   └── 016d_kitchen_board.sql        ← NEW: kitchen_board, orders.version and updated_at
    └── src/
        ├── orders/                       ← every change bumps version; answers carry it
        ├── delivery/commands.ts          ← start-cooking writes delivery.booked with the version
        ├── kitchen/
        │   ├── board.projector.ts        ← NEW: upsert the whole card; newer versions win
        │   └── kitchen.routes.ts         ← the snapshot and live changes come from kitchen_board
        └── worker.ts                     ← runs the kitchen-board consumer group
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 9d88b5e4-38d4-45ee-b983-080bffd5a8de -->

1. **A read model for every screen.** Most screens are fine reading the tables. Pay for CQRS only where the shape, the read load and the write load all call for it.
2. **Events too thin to build from.** If the projector has to query the write tables to fill a card, it's not a read model, it's a cache of a join. Put the facts on the events.
3. **Last one wins.** Events arrive late and twice. Without a version, an old event moves a card backwards.
4. **Writing to the read model from anywhere else.** One writer, the projector, or the two sides drift apart.
5. **Pretending there's no lag.** Show the person who made the change their change at once, and let everyone else catch up.

## Check your understanding
<!-- bite: 3260c826-cd0b-4fa3-b8f5-1fc53265110d -->

Try each one before you open the answer.

1. <!-- q: mcq id="ed67f8c7" -->
   Card 42 is at version 3, column `to-cook`. The event `order.ready` with version 5 arrives, and then `order.ready` with version 4 (an older change, delivered late). What is the card at the end?

   - [x] Column `ready`, version 5
   - [ ] Column `ready`, version 4
   - [ ] Column `to-cook`, version 3
   - [ ] Column `to-cook`, version 5

   <details><summary>Answer</summary>

   Column `ready`, version 5. Version 5 is higher than 3, so it sets the column and the version. Version 4 is lower than 5, so it changes nothing.

   </details>

2. <!-- q: mcq id="a687fd2e" -->
   Order 7's events arrive in this order: `order.paid` (version 2, column waiting-for-rider), `order.ready` (version 4), `delivery.booked` (version 3, column to-cook, rider Musa). What does the card show?

   - [x] Column `ready`, rider Musa, version 4
   - [ ] Column `to-cook`, rider Musa, version 3
   - [ ] Column `ready`, no rider, version 4
   - [ ] Column `to-cook`, no rider, version 4

   <details><summary>Answer</summary>

   Column `ready`, rider Musa, version 4. `delivery.booked` at version 3 is older than the card's version 4, so it can't change the column back, but the rider is a set-once field, kept by `COALESCE` from whichever event brings it.

   </details>

3. <!-- q: open id="9d5d2789" -->
   Why is it safe for the board projector to skip Splitting Out a Microservice 3's "skip event ids already handled" check?

   <details><summary>Answer</summary>

   Because applying any event again changes nothing: its version isn't higher than the card's, so changing fields stay, and set-once fields are already set. Any number of repeats, in any order, give the same card. The receipt handler needed the check because sending an email twice can't be undone; an upsert can be repeated.

   </details>

4. <!-- q: open id="55e30e8a" -->
   The cook taps "ready" on card 42 and the API answers version 6. A moment later, the tablet gets an announcement for card 42 at version 5. What should the tablet do, and why?

   <details><summary>Answer</summary>

   Ignore it. The tablet already shows version 6, the cook's own change, and version 5 is older news from before the tap. Replacing the card would make it jump back to "to cook" until the version 6 announcement arrives a moment later.

   </details>

5. <!-- q: mcq id="ed9fc41f" -->
   Which screen is the best fit for its own read model?

   - [x] A board read all day by several tablets, built from five tables, at the busiest time for writes
   - [ ] The menu page, read from one table
   - [ ] A staff page that lists users once a week
   - [ ] The order a customer just placed, shown right after placing it

   <details><summary>Answer</summary>

   The kitchen board: its shape is far from the tables, it's read far more than the data changes, and its reads compete with writes at lunch. The menu and the weekly list are simple reads, and the just-placed order needs to be exactly current, which a read model a second behind isn't.

   </details>

## Practice
<!-- bite: c35815d9-ac5d-46f3-abc4-2f5f82e7854d -->

1. Add `016d`, make every change to an order bump `version`, and put `OrderFacts` on every order event.
2. Move `delivery.booked` into `start-cooking`'s transaction, with the rider's first name and ETA.
3. Write the projector, the upsert, and Real-time Updates 1's stream reading from `kitchen_board`.
4. Make `POST /v2/orders/:id/ready` answer with the version, and the tablet ignore older announcements for that card.
5. Measure it: with Indexes and Query Plans 1's 500,000-order seed and 30 open orders, compare `EXPLAIN ANALYZE` of the old five-table snapshot with the board's one-line `SELECT`.

**Done when** every open order has exactly one card in the right column; replaying the same 100 events twice, and then shuffled, leaves the board unchanged; a tapped card moves at once and never jumps back; and the two `EXPLAIN ANALYZE` outputs are saved in the project's notes with their times.

## Before moving on
<!-- bite: 8ff84a34-950d-4694-9601-a87d60534bb6 -->

The kitchen has a board of its own: one row per card, one query, no joins, written by one projector that doesn't care whether events come twice or late. The write side keeps the rules; the read side keeps the kitchen fast.

But a read model is only as good as the projector that filled it. Suppose its first version had a small bug: `factsOf` listed `order.paid`, `order.ready`, `order.collected` and `delivery.booked`, and forgot `order.cancelled`. Every order cancelled for lack of a rider since then is still on the board, as a card nobody will ever cook. Fixing the code fixes new events. What about the board as it is now? And next month, when Mama wants a "plates per dish today" count on the board, where does today's history for it come from?

**Next:** [[backend/frameworks/express/73-cqrs-2|CQRS 2: Rebuilding the Board from History]]. Replay from the outbox, a new board built beside the old one, and a swap nobody sees.

## Related
<!-- bite: 74b76f20-2da0-4f3e-90e4-892e378353ee -->

- [[backend/11-system-design/06-cqrs-1/index|CQRS 1]]: a table shaped for one screen, from the start
- [[backend/frameworks/express/47-real-time-1|Real-time Updates 1]]: the kitchen stream this board now feeds
- [[backend/frameworks/express/71-sagas-2|Previous: Sagas 2]]

## About this lesson
<!-- bite: 85f677db-9c51-450b-a1b5-b12bed93596f -->

**Level:** Advanced. Lesson 72, part 1 of 2 on CQRS, in [[backend/frameworks/express/index|Express]]. Covers the write model and a read model for one screen, the `kitchen_board` table with one partial index, a version on every order carried by every event, events carrying the order's facts so any one can build a whole card, a projector that upserts with "higher version wins" for changing fields and `COALESCE` for set-once fields, the kitchen stream reading only the board, showing the cook's own change at once with the version, lag, and when not to use CQRS. Added on 2026-12-10 as one of the missing Mama Put steps. Written against `pg` 8, ioredis 5 and PostgreSQL 17; not run yet (see the subject's live-run list).
