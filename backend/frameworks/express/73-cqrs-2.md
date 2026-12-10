---
id: e1e250b1-1e63-4ebf-8a30-7ff55d74a8f1
---

# CQRS 2: Rebuilding the Board from History

The board projector forgot `order.cancelled`, and for a week every order cancelled for lack of a rider has stayed on the kitchen board. The bug is fixed, but the board is still wrong. And Mama now wants a new panel, plates per dish today, which needs today's history. Where does a read model's past come from, and how do you rebuild one while the kitchen is using it?

## Before you start
<!-- bite: 8eeb9751-7076-4146-a012-af30b7e03bac -->

You should have the kitchen board, its projector and the version rule from [[backend/frameworks/express/72-cqrs-1|CQRS 1]], and the outbox from [[backend/frameworks/express/61-splitting-out-a-microservice-2|Splitting Out a Microservice 2]].

After this lesson you will be able to:

1. Use the outbox as Mama Put's event history, and decide how long to keep it.
2. Repair a read model by replaying history into it while it's live.
3. Add a new read model with no gap between its history and its live events.
4. Change a read model's shape by building a new one beside it, checking it, and swapping with no downtime.

## What rebuilding a read model is
<!-- bite: 0bff3090-182e-4ba0-a3bb-d2e1055d0187 -->

**Rebuilding a read model means filling it again from the history of events, instead of from the write tables, by running the same projector over every event from a starting point. It works because a read model is only ever a result of events: same events, same projector, same board.** It's how a read model recovers from a projector bug, and how a new one gets its past.

This is part 2 of 2 on CQRS. Part 1 built the board. This part finds its history, repairs it, adds a second read model, changes the board's shape, and checks that read and write sides agree.

## Where we stopped
<!-- bite: e1f69e71-a162-4756-85bb-fe344c612b5f -->

Three jobs on Mama's list, all about the past:

1. **Repair.** Since the bug, every cancelled order is a card in `waiting-for-rider`, forever. The fixed projector handles new cancellations; the old ones are still there.
2. **Add.** "How many plates of each dish today, ordered and cooked?" That's a new read model. Started today at 15:00, it would miss everything from 10:00 to 15:00.
3. **Change.** Mama wants pickup and delivery orders in separate "to cook" columns, so the cook can see which food has a rider coming. That changes the board's columns while the tablets are reading it.

All three need history: the events, from some point in the past, in a shape the projector understands.

## Think of it like this
<!-- bite: 50c99009-f404-49e9-9191-4fd01954badf -->

Back to the kitchen whiteboard and the order book.

1. **Repair**: someone notices the whiteboard still shows three orders that were cancelled. Kemi goes through the order book for the last week and puts each line right. Writing over a line that's already right does no harm.
2. **Add**: Mama wants a tally of plates per dish. Kemi starts tallying **new** orders on a second board now, and only then goes back through the book for this morning's. If she did the morning first, anything ordered while she was reading would fall between the two.
3. **Change**: Mama wants the whiteboard redrawn with different columns. Kemi draws the new board on a second whiteboard, beside the first, while cooks keep using the old one. When it's done and checked, she swaps them.

**Where the picture stops working.** Kemi reads a book that never changes. Our history is a table being written to while we read it, so steps 2 and 3 must be careful about events that land during the replay.

## Terms used in this lesson
<!-- bite: e460a059-786e-4221-9036-4b1a0ee2d908 -->

1. **Event history**: This is every event the system has published, kept in order. For Mama Put, the outbox table.
2. **Replay**: This is running a projector over events from history, instead of from the live stream.
3. **Backfill**: This is filling a new read model with the past, before or alongside its live events.
4. **Blue-green rebuild**: This is building a new version of a read model beside the old one, then switching readers to it in one step.
5. **Drift**: This is a read model disagreeing with the write model, from a bug, a lost event or a missed step.

## Step 1: the history is already there
<!-- bite: 18e30963-8d6c-42d2-83b0-62389cecfc57 -->

Splitting Out a Microservice 2's outbox marks rows published; it never deletes them. So every event Mama Put has ever published is a row in Postgres, with its type, version, data and `occurred_at`. That's the history, and Message Brokers 2 said so when it chose to stay on Redis Streams: we don't need Kafka's retention because we already have this.

Two changes make it a proper history. `api/migrations/016e_event_history.sql`:

```sql
CREATE INDEX outbox_history_idx ON outbox (occurred_at, id);
```

for reading it in pages, and a decision, written in `DECISIONS.md`: **keep 90 days in `outbox`.** A monthly job moves older rows into `event_archive`, a table with the same columns, partitioned by month (Read Replicas and Partitioning 2 shows how). Mama Put makes about 5 events per order and a few thousand orders a week, so 90 days is a few hundred thousand rows: nothing for Postgres.

**History in an old shape.** Events from before part 1 don't carry `OrderFacts` (no version, no status, no dish name). The board can't be built from them. For the board, that doesn't matter: a card only lives for a day, so two days of history is enough, and part 1 has been running longer than that. A read model that needs older history either **upcasts** old events (a function per old version that fills in what it can, `order.paid` v1 → the current shape) or is **backfilled from the write tables** for the old part and from events after that.

## Step 2: repair in place
<!-- bite: d80961c9-f1ab-426f-b2cb-665a725454f5 -->

The board's bug only left cards that should have moved. Replaying the last week of events through the **fixed** projector, into the **same** table, while the live projector keeps running, puts them right. `api/scripts/replay-board.ts`:

```ts
export async function replay(pool: pg.Pool, project: (e: Envelope) => Promise<void>, since: string) {
  let after = { at: since, id: "00000000-0000-0000-0000-000000000000" };
  for (;;) {
    const { rows } = await pool.query(
      `SELECT id, type, version, data, occurred_at FROM outbox
        WHERE (occurred_at, id) > ($1::timestamptz, $2::uuid)
        ORDER BY occurred_at, id LIMIT 500`,
      [after.at, after.id],
    );
    if (rows.length === 0) return;
    for (const r of rows) await project(toEnvelope(r));
    const last = rows[rows.length - 1];
    after = { at: last.occurred_at.toISOString(), id: last.id };
  }
}
```

`(occurred_at, id) > (...)` is Pagination, Filtering, Searching, Sorting and Field Selection 2's cursor pagination: pages of 500 that never skip or repeat a row, however many events are written meanwhile.

Why is replaying into a live table safe? Because of part 1's rule. Every event the board has already applied is applied again with a version that isn't higher, so it changes nothing. Every `order.cancelled` the old projector skipped has a **higher** version than the stuck card, so it moves the card to `gone`. Events applied by the live projector at the same moment as the replay land in either order, and newer still wins. Nothing has to stop.

Run it with `npm run replay-board -w api -- --since 2026-12-03`, and the ghosts leave the board.

## Step 3: a new read model, with no gap
<!-- bite: 52f37fb5-e109-49e3-a445-50a84ee2abcf -->

Mama's plates-per-dish panel. First, the shape, and a trap.

The obvious table is a running total, `plates_ordered = plates_ordered + quantity` on each `order.paid`. But a running total isn't safe to repeat: replay one event twice, or let the replay and the live projector both see it, and the plates are counted twice. So the read model stores **each order's contribution**, and adds them up when asked:

```sql
CREATE TABLE kitchen_dish_orders (
  order_id      bigint  PRIMARY KEY,
  order_version integer NOT NULL,
  lagos_day     date    NOT NULL,
  dish_name     text    NOT NULL,
  quantity      integer NOT NULL,
  cooked        boolean NOT NULL,           -- ready or collected
  counted       boolean NOT NULL            -- false once cancelled
);
-- the panel:
SELECT dish_name, sum(quantity) FILTER (WHERE counted) AS ordered,
                  sum(quantity) FILTER (WHERE counted AND cooked) AS cooked
  FROM kitchen_dish_orders WHERE lagos_day = $1 GROUP BY dish_name ORDER BY ordered DESC
```

Each order's row is upserted with part 1's version rule, so it's correct however often and in whatever order its events arrive. Today's few hundred rows add up in a millisecond. **Store what each thing contributes, not a total**, and every read model can be replayed.

Then the order of starting, which is the whole trick:

1. **Start the live projector first**, in a new consumer group, `kitchen-dish-orders`, created at the end of the stream (`$`). From this moment, every event published reaches it.
2. **Then replay** today's history from the outbox.

Any event is either in the outbox before the replay reads that page, or published after the group was created, or both. Never neither. Events in both are applied twice, which the version rule makes harmless. Do it the other way round (replay first, then start live) and every event committed during the replay falls into the gap between them.

## Seeing the gap
<!-- bite: 7f596eeb-d6ac-4a24-a30b-2f3a42d090fb -->

The same two steps, in the two possible orders.

![Replay first, then live: the replay reads history up to 15:00:00, the live group starts at 15:00:20, and an order paid at 15:00:10 is in neither, so its plates are never counted; live first, then replay: the live group starts at 15:00:00, the replay reads history up to 15:00:20, so the order paid at 15:00:10 is in both and is applied twice, which the version rule turns into one row](../../images/ex-board-gap.svg)

## Step 4: a new shape for the board
<!-- bite: 8851c0f4-5653-4f24-a8f4-d8b51e1f38d4 -->

Splitting "to cook" into "to cook, pickup" and "to cook, delivery" changes what goes in `board_column`. Changing the live table in place would leave the tablets showing a half-migrated board for as long as the replay takes. So build the new board **beside** the old one:

1. **Create `kitchen_board_v2`** with the new columns' `CHECK`.
2. **Start its live projector**, group `kitchen-board-v2`, at `$`, with the new `COLUMN` rules. The old projector keeps filling the old board; the tablets keep reading it.
3. **Replay** two days of history into v2.
4. **Check** v2 (step 5).
5. **Swap.** The stream doesn't read either table by name. It reads a view, `kitchen_board_live`, which part 1's code now points at. One transaction moves the view:

   ```sql
   BEGIN;
   DROP VIEW kitchen_board_live;
   CREATE VIEW kitchen_board_live AS SELECT * FROM kitchen_board_v2;
   COMMIT;
   ```

   Postgres changes tables and views inside transactions, so readers see the old view or the new one, never neither. Then each tablet reconnects (a new snapshot) and draws the new columns.
6. **Stop the old projector** (`XGROUP DESTROY events:orders kitchen-board`), and drop the old table a day later, when nobody has asked for it back.

Going back, if the new board has a problem, is step 5 the other way round, as long as step 6 hasn't happened.

## Seeing a blue-green swap
<!-- bite: 54fa1161-047e-482b-821f-5d5f1be6f2ad -->

The old board serves the kitchen while the new one is built, checked and switched in.

![Blue-green rebuild of the kitchen board: the old board is filled by the kitchen-board group and read through the view kitchen_board_live; kitchen_board_v2 is created, its group starts live at the end of the stream, two days are replayed into it, and the drift check compares it with the orders table; one transaction points the view at v2 and the tablets reconnect to new columns; the old group is destroyed and the old table dropped a day later](../../images/ex-board-swap.svg)

## Step 5: does the board agree with the orders?
<!-- bite: 8a0084fb-663c-4c37-870d-370850c562f2 -->

A read model can drift from the write model in ways nobody notices: an event lost in a bug, a projector that skipped a type. So check, the way Payments 5 reconciled with Paystack every morning. `api/src/kitchen/drift.ts` runs this every 10 minutes:

```sql
SELECT o.id, o.version AS truth_version, b.order_version AS board_version,
       o.status, b.board_column
  FROM orders o
  FULL JOIN kitchen_board_live b ON b.order_id = o.id
 WHERE (o.paid_at > now() - interval '1 day' OR b.board_column <> 'gone')
   AND (b.order_id IS NULL                                     -- paid, but no card
        OR o.id IS NULL                                        -- a card for no order
        OR (b.order_version < o.version
            AND o.updated_at < now() - interval '1 minute'))   -- behind, and not just lag
```

The last condition is the careful part. A board a second behind is normal (part 1's lag). A card more than a minute behind its order is drift. The check doesn't fix anything; it reports, the same choice Payments 5 made. A count of drifted cards goes to Observability 2's metrics, with an alert above zero, and the fix is a replay.

The same query is step 4's check before a swap: zero rows, or don't swap.

## Step 6: when replay isn't the answer
<!-- bite: 5c1ecd24-b598-4b6b-b488-24ddd9df80b5 -->

Rebuilding from events is powerful, and it's tempting to make everything work that way. Three limits:

1. **Replays are only as good as the events.** If an event left out a fact, no replay can find it. The board needed `OrderFacts` on every event for this reason. Design events with their read models in mind.
2. **Side effects must never replay.** Notifications' receipt handler is a consumer too, but it sends messages. Never point a replay script at it; a replay is for consumers that only write their own tables.
3. **Some read models are cheaper rebuilt from the tables.** A read model that's "the current menu, shaped for the app" can be rebuilt with one `INSERT ... SELECT` from `dishes`. Use events when the read model is about **what happened** (the board, the counts); use the tables when it's about **what is**.

## The TypeScript in this lesson
<!-- bite: ac432d92-77de-4f48-b1bc-c71e47ef9f71 -->

1. **`for (;;) { ... }`**: a loop with no condition at all; the `return` inside, when a page comes back empty, is the only way out.
2. **`rows[rows.length - 1]`**: the last item of an array, whose `occurred_at` and `id` become the next page's cursor.
3. **`` `(occurred_at, id) > ($1::timestamptz, $2::uuid)` ``**: a template literal holding SQL; the values still go in as `$1` and `$2`, never pasted into the text.

## Your project so far
<!-- bite: 02f82fa8-4e34-43e3-9e96-4a8eafbc5740 -->

```text
mama-put/
├── DECISIONS.md                          ← outbox keeps 90 days, then event_archive
└── api/
    ├── migrations/
    │   ├── 016e_event_history.sql        ← NEW: history index, event_archive
    │   ├── 016f_kitchen_dish_orders.sql  ← NEW: one row per order's contribution
    │   └── 016g_kitchen_board_v2.sql     ← NEW: split to-cook columns; the kitchen_board_live view
    ├── scripts/
    │   └── replay-board.ts               ← NEW: replay(pool, project, since), cursor pages of 500
    └── src/
        └── kitchen/
            ├── board.projector.ts        ← order.cancelled handled; v2 column rules
            ├── dish-orders.projector.ts  ← NEW: the plates-per-dish read model
            ├── drift.ts                  ← NEW: board against orders, every 10 minutes
            └── kitchen.routes.ts         ← reads kitchen_board_live; GET /v2/kitchen/dishes-today
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 7a318277-e8de-476d-9b9d-363f6fdc1825 -->

1. **Replaying before starting live.** Everything committed during the replay falls into the gap. Start live first.
2. **Running totals in a read model.** `+ quantity` counts twice on any repeat. Store each thing's contribution and add up when reading.
3. **Rebuilding the live table in place for a shape change.** The screen shows a half-built board. Build beside, check, swap.
4. **Deleting the outbox's history.** Then there's nothing to replay. Decide how long to keep it, and archive the rest.
5. **Replaying into something with side effects.** Customers get last week's receipts again.
6. **No drift check.** A read model can be wrong for weeks before a cook notices.

## Check your understanding
<!-- bite: f936e40c-23a2-45e4-8c03-d703db151387 -->

Try each one before you open the answer.

1. <!-- q: mcq id="d7596080" -->
   Card 9 is stuck in `waiting-for-rider` at version 3. The replay applies `order.paid` (version 2), then `order.cancelled` (version 4) for order 9. What is the card at the end?

   - [x] `gone`, version 4
   - [ ] `waiting-for-rider`, version 3
   - [ ] `waiting-for-rider`, version 2
   - [ ] Two cards for order 9

   <details><summary>Answer</summary>

   `gone`, version 4. The `order.paid` at version 2 is older than the card's 3, so it changes nothing; the `order.cancelled` at version 4 is newer, so it moves the card. The primary key means there's only ever one card per order.

   </details>

2. <!-- q: mcq id="9209d466" -->
   A new read model's live group is created at 15:00:20, and the replay of history is run first, reading everything committed up to 15:00:00. An order is paid at 15:00:10. Where does it end up?

   - [x] Nowhere: it's in neither the replay nor the live group
   - [ ] In both, applied twice
   - [ ] In the replay only
   - [ ] In the live group only

   <details><summary>Answer</summary>

   Nowhere. The replay read up to 15:00:00, and the live group only sees events published after 15:00:20. Starting the live group first, then replaying, closes the gap: the order would be in both, and the version rule makes that one row.

   </details>

3. <!-- q: open id="162bca51" -->
   A developer writes the plates-per-dish read model as `UPDATE dish_counts SET plates = plates + $2 WHERE dish = $1` on every `order.paid`. Why does that break when rebuilt the lesson's way, and what does the lesson store instead?

   <details><summary>Answer</summary>

   Starting live first and then replaying means some events are applied twice, and any repeated event adds its plates again, so the totals come out too high. The lesson stores one row per order (its dish, quantity, whether it's cooked or cancelled), upserted with the version rule, and adds them up with `sum(...)` when the panel is read.

   </details>

4. <!-- q: open id="d2c1dff4" -->
   Why does the drift check only report an order whose card is behind if the order was last changed more than a minute ago?

   <details><summary>Answer</summary>

   Because the board is always a moment behind the orders: an order changed a second ago will often have a card one version behind, and that's normal lag, not drift. Only a card still behind well after the change means an event was lost or skipped.

   </details>

5. <!-- q: mcq id="e489b896" -->
   Why is the swap to `kitchen_board_v2` done with `DROP VIEW` and `CREATE VIEW` inside one transaction?

   - [x] Postgres changes views inside transactions, so readers see the old board or the new one, never no board
   - [ ] Views are faster than tables
   - [ ] So the old table is deleted at the same time
   - [ ] So the projectors stop during the swap

   <details><summary>Answer</summary>

   Postgres DDL is transactional: until the `COMMIT`, everyone sees the old view, and after it, the new one. There's no moment where `kitchen_board_live` doesn't exist. The old table stays until step 6, so the swap can be undone.

   </details>

## Practice
<!-- bite: 2f44fe06-fdba-492e-8bcd-97718c36f430 -->

1. Add `016e`, and the monthly job that moves outbox rows older than 90 days into `event_archive`.
2. Write `replay`, break the projector on purpose (drop `order.cancelled` from `factsOf`), cancel three delivery orders, fix it, and replay.
3. Build `kitchen_dish_orders`, its projector and the panel route, starting live first and then replaying today.
4. Do the blue-green change to split "to cook", with the view, the drift check before the swap, and the old group destroyed after.

**Done when** the three ghost cards leave the board after the replay without stopping the live projector; the dish panel's totals for today equal a `SUM` over `orders` paid today and not cancelled, even after running the replay twice; the tablets show the split columns after the swap with no error in between; and the drift check reports zero rows.

## Before moving on
<!-- bite: 2526a9fa-bc94-4b8f-b1bf-b19ba574d83c -->

Mama Put's read models now have a past: a 90-day history in the outbox, replays that repair a board while the kitchen uses it, new read models that start with no gap, shape changes built beside the old and swapped in one step, and a check that reads and writes still agree.

Look back over Part 6, though. A webhook, an outbox row, a relay, a stream, a saga's commands, a call to Okada Riders, a projector, notifications and its providers, all spread across services and loops. Most "Done when" lines have said "watch the logs" or "check the table". Right now those logs are `console.log` lines in several terminals. When Bayo phones at 12:45 to say he paid and nothing happened, how would you even find out where it stopped?

**Next:** [[backend/frameworks/express/74-observability-1|Observability 1: Logs You Can Search]]. Structured logs in every service, with one id that follows a request across all of them.

## Related
<!-- bite: 0cc5f1ab-a637-426c-b5e9-232922c96002 -->

- [[backend/11-system-design/07-cqrs-2/index|CQRS 2]]: rebuilding read models, from the start
- [[backend/frameworks/express/42-payments-and-webhooks-5|Payments and Webhooks 5]]: the morning reconciliation the drift check copies
- [[backend/frameworks/express/72-cqrs-1|Previous: CQRS 1]]

## About this lesson
<!-- bite: 8f7c4611-cda0-47e5-8ff0-7b5010e1ccc5 -->

**Level:** Advanced. Lesson 73, part 2 of 2 on CQRS, in [[backend/frameworks/express/index|Express]]. Covers the outbox as a 90-day event history with an archive, events in an old shape (upcasting or backfilling), replaying into a live read model with cursor pages, why the version rule makes that safe, storing contributions instead of running totals, starting live before replaying so there's no gap, a blue-green rebuild swapped with a view in one transaction, a drift check against the orders table, and when not to rebuild from events. Added on 2026-12-10 as one of the missing Mama Put steps. Written against `pg` 8, ioredis 5 and PostgreSQL 17; not run yet (see the subject's live-run list).
