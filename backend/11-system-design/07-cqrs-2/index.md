---
id: f6dab7c8-b8c8-4cff-9883-6132798a0efc
---

# CQRS 2: Read Models Built Later From Events

**A read model can be built after the write instead of inside it: the write records an event, and a projector reads the events and updates the read model a moment later, so the write never waits for it or fails because of it, at the price of a screen that's briefly behind.**

## What changes when the read model is updated later
<!-- bite: 8c0508ad-4307-4f66-b8b6-1cdbd47308cd -->

In [[backend/11-system-design/06-cqrs-1/index|CQRS 1]], `placeOrder` updated `dish_sales` in its own transaction. Exact, but every read model slowed every order, and a bug in one stopped them.

This time the write does one extra thing only: it adds a row to `order_events` saying "order placed: 2 jollof, ₦3,000", in the same transaction as the order. A separate **projector** runs every 200 ms, reads the events it hasn't seen, and adds them to `dish_sales`. The write side no longer knows the read model exists.

The read model is now **eventually consistent**: right, a moment after each write. This lesson measures that moment, breaks the projector without stopping orders, reads a customer's own write, finds an event the projector can lose for ever, and rebuilds the read model from nothing.

## Before you start
<!-- bite: 38cead07-a816-47d1-ace2-4c092cbf4b42 -->

You should have finished [[backend/11-system-design/06-cqrs-1/index|CQRS 1]], and know transaction IDs and isolation from [[backend/05-database-internals/09-isolation-levels-1/index|Isolation Levels 1]].

After this lesson you will be able to:

1. Record events in the write transaction and project them later.
2. Measure the lag, and read your own write despite it.
3. Explain why a projector that follows event IDs can skip events, and fix it.
4. Rebuild a read model from its events.

## Where we stopped
<!-- bite: b10751c7-d32d-4809-af91-a193038b2e39 -->

`sales.ts` updated the read model inside `placeOrder`. Today we add `events.sql`, which adds `order_events` and a `projector` table holding the projector's position, and `projector.ts`, with `placeOrder` writing an event, `project`, `waitFor` and `rebuild`.

## Think of it like this
<!-- bite: 4eb79f86-ce65-4d66-b88c-ae6343e61da5 -->

The waiter no longer touches the board on the wall. He writes each order in the book as before and adds a line to a second book: "2 jollof, ₦3,000". Every few minutes, a girl with a pencil reads the new lines of the second book, adds them to the board, and puts her bookmark after the last line she read.

If her pencil breaks, orders still get taken; the board just stops moving until she gets a new one, then she catches up from her bookmark. If the board gets smudged, she rubs it out and adds up the whole second book again.

**Where the picture stops working.** In the kitchen, lines are written in the book in order. In a database, a transaction can take line 41, then wait, while line 42 is written and finished. If the girl reads 42 and puts her bookmark after it, she never goes back for 41.

## Terms used in this lesson
<!-- bite: 8861b7e0-b68d-4bdb-bdf8-8a18dfe5d0b3 -->

1. **Event**: This is a record of something that happened, written in the past tense, such as `order_placed`, with the facts the readers need.
2. **Projector**: This is the process that reads events and updates a read model from them.
3. **Position**: This is where the projector has got to, saved so a restart carries on from there.
4. **Eventually consistent**: A read model is eventually consistent when it can be behind the writes for a while but catches up once writes stop.
5. **Lag**: This is the time between a write and the read model showing it.
6. **Snapshot xmin**: This is the ID of the oldest transaction still running. Every transaction older than it has finished, one way or the other.

## Step 1: events beside the orders
<!-- bite: 5a905457-e474-4e93-9090-4113f14cb11c -->

Create `events.sql`:

```sql
-- The write side, as in CQRS 1, plus a table of events: one row for each order, written in the same
-- transaction, saying what happened in terms the read side can use without looking anything up.
CREATE TABLE dishes (id int PRIMARY KEY, name text NOT NULL UNIQUE, price_kobo int NOT NULL);
CREATE TABLE orders (id bigserial PRIMARY KEY, phone text NOT NULL, placed_at timestamptz NOT NULL DEFAULT now());
CREATE TABLE order_items (order_id bigint NOT NULL REFERENCES orders, dish_id int NOT NULL REFERENCES dishes,
                          portions int NOT NULL CHECK (portions > 0));
CREATE TABLE order_events (
  id   bigserial PRIMARY KEY,
  tx   xid8 NOT NULL DEFAULT pg_current_xact_id(),   -- the transaction that wrote it
  type text NOT NULL,
  data jsonb NOT NULL
);

-- The read side, now updated later by a projector, which remembers how far it has got.
CREATE TABLE dish_sales (day date NOT NULL, dish text NOT NULL, portions int NOT NULL, takings_kobo bigint NOT NULL,
                         PRIMARY KEY (day, dish));
CREATE TABLE projector (name text PRIMARY KEY, last_id bigint NOT NULL, below_tx xid8 NOT NULL);
INSERT INTO projector VALUES ('dish_sales', 0, '0');

INSERT INTO dishes VALUES (1, 'jollof', 1500), (2, 'egusi', 2000), (3, 'suya', 2500), (4, 'moi moi', 800),
                          (5, 'dodo', 600), (6, 'zobo', 500);
```

Two columns of `order_events` matter later. `id` is the order events were inserted in. `tx` is the transaction that wrote each one, filled by PostgreSQL. The projector's position holds a place in each: `last_id` and `below_tx`.

**Done when** `events.sql` exists.

## Step 2: the projector
<!-- bite: 90f1098c-a722-49fe-ab29-fbae4226f4e7 -->

Create `projector.ts`:

```ts
import type pg from "pg";

export type Item = { dishId: number; portions: number };

// The command side writes the order, its items and an "order placed" event, in one transaction. The event
// carries each dish's name and the price charged, so the read side never has to look them up later.
// Returns the transaction id, so a caller can wait until the read side has caught up with it.
export async function writeOrder(c: pg.PoolClient, phone: string, items: Item[]) {
  const { rows: [o] } = await c.query("INSERT INTO orders (phone) VALUES ($1) RETURNING id, placed_at::date AS day", [phone]);
  const lines = [];
  for (const it of items) {
    await c.query("INSERT INTO order_items VALUES ($1, $2, $3)", [o.id, it.dishId, it.portions]);
    const { rows: [d] } = await c.query("SELECT name, price_kobo FROM dishes WHERE id = $1", [it.dishId]);
    lines.push({ dish: d.name, portions: it.portions, takings_kobo: it.portions * d.price_kobo });
  }
  const { rows: [e] } = await c.query(
    "INSERT INTO order_events (type, data) VALUES ('order_placed', $1) RETURNING tx",
    [{ order: o.id, day: o.day, lines }]);
  return e.tx as string;
}

export async function placeOrder(db: pg.Pool, phone: string, items: Item[]) {
  const c = await db.connect();
  try {
    await c.query("BEGIN");
    const tx = await writeOrder(c, phone, items);
    await c.query("COMMIT");
    return tx;
  } catch (e) {
    await c.query("ROLLBACK");
    throw e;
  } finally {
    c.release();
  }
}

// The projector: read the events it hasn't seen, add them to dish_sales, and move its position, all in one
// transaction, so a crash halfway repeats nothing and skips nothing. Returns how many events it applied.
//   safe: false  follows event ids: "everything after id 41". An event whose transaction commits late, after a
//                higher id was already projected, is skipped for ever.
//   safe: true   follows transactions: "every event from a transaction older than the oldest still running".
//                Those can't change any more, so nothing committed late is missed.
export async function project(db: pg.Pool, o: { safe: boolean; fail?: boolean }) {
  const c = await db.connect();
  try {
    await c.query("BEGIN");
    const { rows: [pos] } = await c.query("SELECT last_id, below_tx FROM projector WHERE name = 'dish_sales' FOR UPDATE");
    let events;
    if (o.safe) {
      const { rows: [{ xmin }] } = await c.query("SELECT pg_snapshot_xmin(pg_current_snapshot()) AS xmin");
      ({ rows: events } = await c.query(
        "SELECT id, data FROM order_events WHERE tx >= $1::xid8 AND tx < $2::xid8 ORDER BY tx, id", [pos.below_tx, xmin]));
      await c.query("UPDATE projector SET below_tx = $1::xid8 WHERE name = 'dish_sales'", [xmin]);
    } else {
      ({ rows: events } = await c.query("SELECT id, data FROM order_events WHERE id > $1 ORDER BY id", [pos.last_id]));
      if (events.length > 0) {
        await c.query("UPDATE projector SET last_id = $1 WHERE name = 'dish_sales'", [events.at(-1).id]);
      }
    }
    if (o.fail && events.length > 0) throw new Error("bug in the projector");
    for (const e of events) {
      for (const l of e.data.lines) {
        await c.query(`
          INSERT INTO dish_sales VALUES ($1, $2, $3, $4)
          ON CONFLICT (day, dish) DO UPDATE SET portions = dish_sales.portions + EXCLUDED.portions,
                                                takings_kobo = dish_sales.takings_kobo + EXCLUDED.takings_kobo`,
          [e.data.day, l.dish, l.portions, l.takings_kobo]);
      }
    }
    await c.query("COMMIT");
    return events.length;
  } catch (e) {
    await c.query("ROLLBACK");
    throw e;
  } finally {
    c.release();
  }
}

// Wait until the read side includes the transaction `tx`: the way to read your own write from a read model.
export async function waitFor(db: pg.Pool, tx: string, timeoutMs: number) {
  const end = Date.now() + timeoutMs;
  while (Date.now() < end) {
    const { rows } = await db.query("SELECT below_tx > $1::xid8 AS done FROM projector WHERE name = 'dish_sales'", [tx]);
    if (rows[0].done) return true;
    await new Promise((z) => setTimeout(z, 20));
  }
  return false;
}

// Rebuild the read model from nothing: empty it, move the position back to the start, and project every event.
export async function rebuild(db: pg.Pool) {
  await db.query("TRUNCATE dish_sales; UPDATE projector SET last_id = 0, below_tx = '0' WHERE name = 'dish_sales'");
  while ((await project(db, { safe: true })) > 0);
}
```

1. **`writeOrder`** puts the dish name and price charged into the event. If the price of jollof changes tomorrow, today's event still says what was charged.
2. **`project`** reads new events, applies them and moves its position in one transaction. A crash halfway rolls back the lot, so the next run applies the same events once.
3. **`safe`** chooses how the projector knows where it is. Step 6 is about the difference.
4. **`waitFor`** answers "has the projector passed my transaction yet?"
5. **`rebuild`** empties the read model and projects every event again.

**Done when** `projector.ts` exists.

## Step 3: the lag
<!-- bite: 7dae9038-bbcf-4f2e-b197-571070e60a8d -->

Run the projector every 200 ms. Place an order, read the screen straight away, then read it until it shows the order.

<details><summary>What you should see</summary>

0 portions straight away, then 2 after up to about 250 ms: whatever was left of the 200 ms before the next run, plus the run itself. The order was saved and the customer was answered before the read model knew about it.

</details>

![The write commits the order and its event; the projector applies the event on its next run, up to 200 ms later, and only then does the screen show it](../../images/bs-lag.svg)

**Done when** you've seen the screen catch up.

## Step 4: a broken projector
<!-- bite: dc3b1cee-9739-4404-a9b9-99a23d732f9f -->

Place 20 orders, run the projector with `fail`, then run it fixed.

<details><summary>What you should see</summary>

All 20 orders placed; the screen at 0 while the projector was broken; then all 40 portions, exactly, once it ran fixed. Its failed run rolled back its position too, so the fixed run started from the same place. A broken sales screen no longer costs a single order.

</details>

**Done when** the fixed projector caught up exactly.

## Step 5: reading your own write
<!-- bite: 0e5659f5-1e39-4d0e-a772-b35936f2cd60 -->

Place an order and read the screen at once, then call `waitFor` with the order's transaction ID and read again.

<details><summary>What you should see</summary>

0, then 2. A customer who places an order and is sent to "your orders" would see nothing there, think it failed, and order again. Three fixes, in order of preference: answer the command with what the customer needs ("order 512, ₦3,000") so the next screen doesn't need the read model; read the customer's own recent data from the write side; or wait, as `waitFor` does, with a short timeout.

</details>

**Done when** `waitFor` returned with the order showing.

## Step 6: the event that commits late
<!-- bite: 40a9e9ba-7f18-4625-980b-de087010e7f1 -->

Open a transaction, write an order in it, and don't commit. Meanwhile place another order, which commits. Run the projector, then commit the first transaction, then run the projector twice more. Do it with `safe: false` and then with `safe: true`.

<details><summary>What you should see</summary>

Following IDs: the screen shows 2 portions and the orders hold 4, for good. The slow transaction took event ID 1 and the fast one ID 2. The projector saw only ID 2 (ID 1 wasn't committed, so it was invisible), applied it and saved `last_id = 2`. When ID 1 committed, it was behind the bookmark.

Following transactions: 4 and 4. The projector only applies events from transactions older than the oldest one still running, the snapshot's `xmin`. The slow transaction was running, so the fast one's event, though committed, waited too. Once both had finished, the next run applied both.

</details>

![Two transactions: the slow one takes event ID 1 and commits last; a projector following IDs applies ID 2 and moves past ID 1 for ever; one following transactions waits until both have finished](../../images/bs-late-commit.svg)

This bug passes every test that writes one order at a time, and loses events only under load, in production, silently. Any reader of a table "after ID n" has it: a projector, a sync job, an export. Following `xmin` fixes it in PostgreSQL. The cost: one long transaction holds the projector back until it finishes.

**Done when** following transactions matched the orders and following IDs didn't.

## Step 7: rebuilding
<!-- bite: bd3d8688-74fc-412d-975f-06b6a431e8be -->

Place 50 orders, project them, corrupt `dish_sales` (set every portion count to 0), then call `rebuild`.

<details><summary>What you should see</summary>

The screen matches the orders again. Because the events are kept, a read model is disposable: fix a projector bug and rebuild, add a new read model next year and fill it from every event ever written, or move the read side to another store.

</details>

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py cqrs-2/typescript` starts a throwaway PostgreSQL, runs the checks, and checks this page still shows the same code.

**Done when** the rebuilt screen matched the orders.

## Step 8: your turn
<!-- bite: 0d9602a4-c724-4b6f-95eb-23c8d0b1da8d -->

On your own, without the lab: write a second projector, `hourly_sales (hour, takings_kobo)`, with its own row in `projector`. Start it after 50 orders have already been placed and show that it fills itself from the existing events with no backfill.

<details><summary>What you should see</summary>

The projector is the same shape with a different `INSERT … ON CONFLICT`, keyed by `date_trunc('hour', …)`. That needs the time in the event, so add `placed_at` to `writeOrder`'s data, or the hour, and see that old events don't have it. That's the next lesson's problem: events outlive the code that wrote them. Because the new projector starts with `below_tx = '0'`, its first run reads every event there is. In CQRS 1, a new read model needed a hand-written backfill; here, the events are the backfill.

</details>

**Done when** the new read model filled itself.

## Check your understanding
<!-- bite: cb43cab7-f0b8-47a7-b735-9c49e85f30b7 -->

Try each one before you open the answer.

1. <!-- q: mcq id="a891e974" -->
   Why is the event written in the same transaction as the order, while the read model isn't?

   - [ ] events are faster to write than read models
   - [x] so there can never be an order without its event, or an event without its order; the read model can then be built from the events whenever
   - [ ] PostgreSQL requires it
   - [ ] so the projector runs faster

   <details><summary>Answer</summary>

   If the event were written after the commit, a crash between the two would leave an order the read side never hears of. In the same transaction, both are saved or neither is, and everything else follows from the events.

   </details>

2. <!-- q: exact id="942d0401" answer="500" -->
   A projector runs every 500 ms and takes about 20 ms a run. Roughly what's the longest lag a customer could see, in milliseconds, to the nearest hundred?

   <details><summary>Answer</summary>

   A write just after a run waits almost the whole 500 ms for the next one, then about 20 ms more for that run: about 520 ms, so about 500 to the nearest hundred.

   </details>

3. <!-- q: mcq id="57e9e11f" -->
   A projector reads `WHERE id > last_id ORDER BY id`. Under load, the read model slowly drifts below the true totals, and no error is ever logged. What's the most likely cause?

   - [ ] the events table needs an index
   - [x] transactions commit in a different order from the IDs they took, so the projector moves past events that weren't visible yet
   - [ ] the projector is too slow
   - [ ] `ON CONFLICT` loses updates

   <details><summary>Answer</summary>

   A sequence hands out IDs when rows are inserted, not when they're committed. An event with a lower ID can become visible after a higher one has been projected and the bookmark moved past it. Follow transactions (`xmin`) instead, or have a single writer.

   </details>

4. <!-- q: mcq id="3c1fbc09" -->
   A customer places an order and is taken straight to "My orders", which is read from a read model. What's the best fix for "my order isn't there"?

   - [ ] make the projector run every millisecond
   - [x] have the command's answer carry what the next screen needs, or read the customer's own recent orders from the write side
   - [ ] put the read model back in the same transaction for every screen
   - [ ] tell customers to refresh

   <details><summary>Answer</summary>

   Lag can be made small but never zero. The customer's own data is the one place they notice it, so serve it from what the command already knows, or from the write side, and keep the read model for everyone else's views.

   </details>

5. <!-- q: open id="d4e12178" -->
   Six months after launch, the business asks for "sales by area of Lagos" going back to day one. Compare how much work this is with CQRS 1's same-transaction read model and with this lesson's events, and say what the event has to contain for it to work.

   <details><summary>Answer</summary>

   With CQRS 1, you'd add a table and a line to `placeOrder` for new orders, and write a backfill query over the order tables for the old ones, which works only if the area can be worked out from what the order tables kept. With events, you write a new projector with its own position starting at zero; its first run reads every event since launch and fills the table, with no separate backfill. Either way, the facts must have been recorded at the time: if `order_placed` never carried the delivery area, or the order tables never stored it, no projector can make it up. That's the argument for putting the facts readers might need into events, with care for private data, which the next lessons come back to.

   </details>

## Before moving on
<!-- bite: f5947735-6e03-4688-92b0-9a3f0ce11fe7 -->

The events here had one reader in the same database, and it read them to keep a table. The same events can tell other parts of the system what happened: the kitchen, the SMS sender, loyalty points. [[backend/11-system-design/08-event-driven-architecture-1/index|Event-Driven Architecture 1]] compares an order that calls each of those directly with one that just announces the event.

## Related
<!-- bite: d9d0fac3-f09c-48d0-ada4-7cf861a2e6d1 -->

- [[backend/11-system-design/06-cqrs-1/index|CQRS 1]]: the read model in the same transaction.
- [[backend/10-messaging-and-async/06-kafka-2/index|Kafka 2]]: positions (committed offsets) and replay in a log.
- [[architecture/03-architectural-patterns/05-transactional-outbox/index|Transactional Outbox]]: the event table as an outbox for other services.

## About this lesson
<!-- bite: 2b1e01da-5ce9-4fd1-ac64-dfabdfe41bb3 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Part 2 of 2 on CQRS, backend section 11.
- **Checked (once run):** the lab runs against a throwaway PostgreSQL with `pg` 8.23.1 and asserts: with the projector every 200 ms, an order's portions aren't on the screen straight away and are within 450 ms; 20 orders are placed while the projector fails, the screen shows 0, and after a fixed run it equals the order items; a read straight after an order shows 0, and after `waitFor` shows it; with a transaction holding a lower event ID while a higher one commits, the ID-following projector ends below the true total and the transaction-following one equals it; after corrupting the read model, `rebuild` makes it equal again. "Up to about 250 ms" is worked out, not measured. Step 8 is the learner's own and isn't in the lab.
