---
id: 3492847f-9e2a-4665-9eed-45e45cd00339
---

# CQRS 1: A Table Shaped for One Screen

**CQRS (command query responsibility segregation) means the code and tables that change data are kept apart from the code and tables that read it, so each can have the shape its job needs; the simplest form keeps a read table up to date in the same transaction as the write.**

## What CQRS is
<!-- bite: 72811774-ca9e-4eb0-819a-0045b448d572 -->

Mama Put's tables are shaped for placing orders: `orders`, `order_items`, `dishes`, each fact in one place, as [[backend/06-data-modelling/01-normalisation-1/index|Normalisation 1]] taught. That's right for writing. It's wrong for the screen in the kitchen that shows today's sales by dish, because answering it means joining and adding up every item sold today. At 9 a.m. that's fast. By evening it reads hundreds of thousands of rows, every time the screen refreshes.

**CQRS** splits the two jobs. **Commands** change data ("place this order"). **Queries** read it ("today's sales"). Each side gets its own model. The query side can have a **read model**: a table shaped exactly like the screen, here one row per dish per day, already added up. The command side keeps it up to date.

This lesson builds that read model, keeps it up to date in the same transaction as each order, and measures what it costs and what it buys.

## Before you start
<!-- bite: 914153aa-8df5-4a0f-9e27-7583973047dd -->

You should have finished [[backend/11-system-design/05-service-discovery/index|Service Discovery]], and know transactions from [[backend/05-database-internals/07-transactions-1/index|Transactions 1]] and denormalisation from [[backend/06-data-modelling/03-denormalisation-1/index|Denormalisation 1]].

After this lesson you will be able to:

1. Say what commands, queries and a read model are.
2. Build a read model and fill it once from existing data.
3. Keep it exact by updating it in the same transaction as the write.
4. Say what that costs the write side, and when it's the wrong choice.

## Where we stopped
<!-- bite: b8dd959c-def3-4261-98f7-5ea0351fb3ab -->

The first five lessons spread copies of one server. Today we change what's inside it. We add `sales.sql`, the order tables plus a `dish_sales` read model, and `sales.ts` with the screen's query both ways, `placeOrder` with and without the read model, and a backfill. The lab fills PostgreSQL with 100,000 orders placed today.

## Think of it like this
<!-- bite: 8c851423-0aed-4041-b753-812a0ac6aa28 -->

Every order is written in the order book, one line per plate. At closing, Mama Put wants to know how many plates of jollof she sold today. She goes through the whole book, line by line. In the evening, when the kitchen screen asks every minute, someone is always going through the book.

So she puts a board on the wall: jollof, egusi, suya, a running total for each. Every time a waiter writes an order in the book, he also adds it to the board, before he walks away. Reading the board takes a second.

**Where the picture stops working.** The waiter now does two jobs for every order. If he can't reach the board, Mama Put has told him not to write the order at all, so a broken board stops orders. CQRS 2 changes that rule.

## Terms used in this lesson
<!-- bite: f2e65cd5-a8d8-4199-8f5c-22b7508e1fd1 -->

1. **Command**: This is a request to change data, such as placing an order. It returns little more than "done".
2. **Query**: This is a request to read data. It changes nothing.
3. **Read model**: This is data shaped for one kind of query, worked out from the write side's data. Here, `dish_sales`.
4. **Projection**: This is the code that turns writes into read model rows. Here, the `INSERT … ON CONFLICT` in `placeOrder`.
5. **Backfill**: This is filling a new read model once from the data that's already there.

## Step 1: two shapes for the same facts
<!-- bite: 31a32f65-f7e2-40d0-bbb2-c5ea286cd716 -->

Create `sales.sql`:

```sql
-- The write side: shaped for placing orders correctly, one fact in one place.
CREATE TABLE dishes (
  id         int PRIMARY KEY,
  name       text NOT NULL UNIQUE,
  price_kobo int NOT NULL
);
CREATE TABLE orders (
  id        bigserial PRIMARY KEY,
  phone     text NOT NULL,
  placed_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE order_items (
  order_id bigint NOT NULL REFERENCES orders,
  dish_id  int NOT NULL REFERENCES dishes,
  portions int NOT NULL CHECK (portions > 0)
);
CREATE INDEX ON order_items (order_id);
CREATE INDEX ON orders (placed_at);

-- The read side: one row per dish per day, shaped exactly like the sales screen. Nothing here is new
-- information; all of it can be worked out from the tables above.
CREATE TABLE dish_sales (
  day          date NOT NULL,
  dish         text NOT NULL,
  portions     int NOT NULL,
  takings_kobo bigint NOT NULL,
  PRIMARY KEY (day, dish)
);

INSERT INTO dishes VALUES (1, 'jollof', 1500), (2, 'egusi', 2000), (3, 'suya', 2500), (4, 'moi moi', 800),
                          (5, 'dodo', 600), (6, 'zobo', 500);
```

`dish_sales` adds no new information. Delete it and you lose nothing that can't be worked out again from the other three tables. That's what makes it a read model and not a second source of truth.

**Done when** `sales.sql` exists.

## Step 2: reading, writing and filling
<!-- bite: fde733a9-6d1b-49b1-b15a-a1e5d183756c -->

Create `sales.ts`:

```ts
import type pg from "pg";

export type Item = { dishId: number; portions: number };
export type Row = { dish: string; portions: number; takings_kobo: number };

// The query side, read from the write tables: today's sales by dish, worked out from every item sold today.
// It's correct, and it reads more rows with every order placed.
export async function salesFromOrders(db: pg.Pool): Promise<Row[]> {
  const { rows } = await db.query(`
    SELECT d.name AS dish, sum(i.portions)::int AS portions, sum(i.portions * d.price_kobo)::int AS takings_kobo
      FROM orders o JOIN order_items i ON i.order_id = o.id JOIN dishes d ON d.id = i.dish_id
     WHERE o.placed_at >= current_date
     GROUP BY d.name ORDER BY takings_kobo DESC, dish`);
  return rows;
}

// The same screen read from its own table: at most one row per dish, already added up.
export async function salesFromReadModel(db: pg.Pool): Promise<Row[]> {
  const { rows } = await db.query(`
    SELECT dish, portions, takings_kobo::int AS takings_kobo FROM dish_sales
     WHERE day = current_date ORDER BY takings_kobo DESC, dish`);
  return rows;
}

// The command side: place an order. With `readModel`, the same transaction also adds the order to dish_sales,
// so the two can never disagree: both are saved, or neither is.
export async function placeOrder(db: pg.Pool, phone: string, items: Item[], o: { readModel: boolean; failReadModel?: boolean }) {
  const c = await db.connect();
  try {
    await c.query("BEGIN");
    const { rows } = await c.query("INSERT INTO orders (phone) VALUES ($1) RETURNING id", [phone]);
    for (const it of items) {
      await c.query("INSERT INTO order_items VALUES ($1, $2, $3)", [rows[0].id, it.dishId, it.portions]);
    }
    if (o.readModel) {
      if (o.failReadModel) throw new Error("bug in the read model update");
      for (const it of items) {
        await c.query(`
          INSERT INTO dish_sales SELECT current_date, name, $2, $2 * price_kobo FROM dishes WHERE id = $1
          ON CONFLICT (day, dish) DO UPDATE SET portions = dish_sales.portions + EXCLUDED.portions,
                                                takings_kobo = dish_sales.takings_kobo + EXCLUDED.takings_kobo`,
          [it.dishId, it.portions]);
      }
    }
    await c.query("COMMIT");
    return rows[0].id as number;
  } catch (e) {
    await c.query("ROLLBACK");
    throw e;
  } finally {
    c.release();
  }
}

// Fill the read model once from what's already there: needed the day a read model is added to a live system.
export async function backfill(db: pg.Pool) {
  await db.query(`
    INSERT INTO dish_sales
    SELECT o.placed_at::date, d.name, sum(i.portions), sum(i.portions * d.price_kobo)
      FROM orders o JOIN order_items i ON i.order_id = o.id JOIN dishes d ON d.id = i.dish_id
     GROUP BY 1, 2
    ON CONFLICT (day, dish) DO NOTHING`);
}
```

1. **`salesFromOrders`** is the screen's query on the write tables: a join of three tables, grouped by dish.
2. **`salesFromReadModel`** is the same screen read from its own table: at most 6 rows.
3. **`placeOrder`** with `readModel` adds each item to its dish's row in the same transaction. `ON CONFLICT … DO UPDATE` creates the day's row the first time and adds to it after.
4. **`backfill`** fills the read model from the orders already there. Without it, a read model added at noon would show only the afternoon.

**Done when** `sales.ts` exists.

## Step 3: the same answer both ways
<!-- bite: b2cab597-d663-4a3a-94e5-b8d6f4bd6e9d -->

With 100,000 orders placed today, run `backfill`, then compare `salesFromReadModel` with `salesFromOrders`.

<details><summary>What you should see</summary>

The same 6 rows, the same numbers. A read model you can't check against the source isn't one you can trust, so keep this comparison as a test.

</details>

**Done when** both give the same rows.

## Step 4: how long each read takes
<!-- bite: 8eae5660-1876-439f-a6ab-4b312fe0aa3d -->

Time both reads, the median of 5.

<details><summary>What you should see</summary>

From the orders, about 60 to 100 ms: PostgreSQL joins about 200,000 items to their orders and dishes and adds them up. From the read model, about 0.2 ms: it reads 6 rows by their key. That's a few hundred times faster, and the gap grows with every order, because one side reads all of today's items and the other always reads 6 rows.

</details>

![Time to draw today's sales screen as orders build up through the day: from the order tables it grows with every order; from the read model it stays flat at about 0.2 ms](../../images/bs-read-time.svg)

**Done when** the read model is more than 10 times faster.

## Step 5: what the write side pays
<!-- bite: 59c98ba7-461c-492f-859f-5994fb8f3b0a -->

Place 500 orders without the read model, then 500 with it, and time each order. Compare the two screens afterwards.

<details><summary>What you should see</summary>

Each order a little slower with the read model, perhaps 0.6 ms instead of 0.4: one more statement per item. The two screens still match exactly. Because both are in one transaction, there's no moment, and no crash, in which an order is in `orders` but not in `dish_sales`.

</details>

![One transaction: the order, its items and the dish_sales rows are written together, so they're all saved or none is](../../images/bs-same-tx.svg)

There's a cost that doesn't show with one writer. Every jollof order updates the same `dish_sales` row, and holds its row lock until the transaction commits. With many writers at once, jollof orders wait for each other on that one row: the hot row from [[backend/05-database-internals/08-transactions-2/index|Transactions 2]].

**Done when** you've seen both the extra time per order and the screens still matching.

## Step 6: when the read model breaks
<!-- bite: fffb9274-1c4b-42c2-9fe9-051afe570b2e -->

Place an order with `failReadModel`, which throws inside the projection, and count the orders before and after.

<details><summary>What you should see</summary>

The same count. The whole transaction rolled back, so the customer's order wasn't placed because of a bug in a sales screen. That's the trade of updating in the same transaction: the read model can never be wrong, and it can stop the write side.

</details>

So the same-transaction form is right when the read model is small, lives in the same database, and is as important as the write: a stock count, a balance, a seat map. It's the wrong form for a dashboard, a search index or anything in another database, which shouldn't be able to stop an order. [[backend/11-system-design/07-cqrs-2/index|CQRS 2]] updates those later instead.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py cqrs-1/typescript` starts a throwaway PostgreSQL, runs the checks, and checks this page still shows the same code.

**Done when** you've seen a failed projection stop an order.

## Step 7: your turn
<!-- bite: 6348b740-8534-4e99-8d38-0ff1adbfa01a -->

On your own, without the lab: add a second read model, `customer_totals (phone, orders, spent_kobo)`, for a "top customers" screen. Write its table, its line in `placeOrder`, its backfill, and the test that checks it against the order tables.

<details><summary>What you should see</summary>

`CREATE TABLE customer_totals (phone text PRIMARY KEY, orders int NOT NULL, spent_kobo bigint NOT NULL);`, then in the transaction one `INSERT … ON CONFLICT (phone) DO UPDATE SET orders = customer_totals.orders + 1, spent_kobo = customer_totals.spent_kobo + EXCLUDED.spent_kobo` with the order's total, and a backfill grouped by `phone`. The check compares it with `SELECT phone, count(DISTINCT o.id), sum(i.portions * d.price_kobo) … GROUP BY phone`. Notice each new read model adds work to every order. That's the moment to ask whether this one should be updated later.

</details>

**Done when** your read model matches its query.

## Check your understanding
<!-- bite: bdc44b96-7d4a-49f1-9bc7-3e7eec883eeb -->

Try each one before you open the answer.

1. <!-- q: mcq id="7a171321" -->
   Which of these is a query, in CQRS's sense?

   - [ ] cancel order 512
   - [ ] add egusi to the menu
   - [x] how many portions of suya were sold today
   - [ ] mark order 512 as delivered

   <details><summary>Answer</summary>

   A query only reads. The others change data, so they're commands.

   </details>

2. <!-- q: exact id="80c0df23" answer="7" -->
   A read model has one row per dish per day, and the menu has 7 dishes. How many rows does the sales screen read for one day, whether 100 or 100,000 orders were placed?

   <details><summary>Answer</summary>

   At most 7, one per dish. The read side's cost doesn't grow with the number of orders, which is the point of shaping it like the screen.

   </details>

3. <!-- q: mcq id="440055bb" -->
   A read model is updated in the same transaction as each order. The server crashes just after the order's `INSERT`, before `COMMIT`. What's in the database afterwards?

   - [ ] the order, but not the read model update
   - [ ] the read model update, but not the order
   - [x] neither
   - [ ] both

   <details><summary>Answer</summary>

   Nothing in an uncommitted transaction is kept. That's the guarantee that keeps the two exact.

   </details>

4. <!-- q: mcq id="47bfe983" -->
   Mama Put wants a search box over dishes and reviews, kept in Elasticsearch. Should the search index be updated in the same transaction as each review?

   - [ ] yes, so it's always exact
   - [x] no: it's in another system, a transaction can't cover both, and a search outage shouldn't stop reviews being saved
   - [ ] yes, PostgreSQL can commit to Elasticsearch
   - [ ] it doesn't matter

   <details><summary>Answer</summary>

   One database transaction can't include a write to another system, and even if it could, a read model that blocks writes is the wrong trade for search. Update it after the commit, from an outbox or events, as CQRS 2 does.

   </details>

5. <!-- q: open id="1c4d6ec7" -->
   A teammate says: "CQRS means two databases and an event bus. For our size that's overkill." Reply, using this lesson's read model.

   <details><summary>Answer</summary>

   CQRS is the idea of separating the shape you write in from the shape you read in, and it can be as small as one extra table in the same database, updated in the same transaction, as `dish_sales` is. That costs one statement per item and buys a screen that reads 6 rows instead of 200,000, with no extra infrastructure and no lag. Two databases and events are one way to do CQRS, worth it when the read side needs a different store (search, analytics) or mustn't slow or stop the writes. They're right that the big version is overkill for most screens; the small version often isn't.

   </details>

## Before moving on
<!-- bite: 42e3fdec-71c2-4aae-bdb0-2a1f8a81115c -->

Keeping the read model in the same transaction made it exact, but tied it to the write: every projection slows every order, and a broken one stops them. [[backend/11-system-design/07-cqrs-2/index|CQRS 2]] records each change as an event and builds the read model from the events afterwards, which frees the write side and brings a new problem: for a moment, the screen is behind.

## Related
<!-- bite: 10332990-825b-49b3-af7e-7137e5257d19 -->

- [[backend/11-system-design/07-cqrs-2/index|CQRS 2]]: read models built later from events.
- [[backend/06-data-modelling/03-denormalisation-1/index|Denormalisation 1]]: copying data to make reads cheap, and keeping the copy right.
- [[architecture/03-architectural-patterns/03-data-and-integration-patterns|Data and Integration Patterns]]: CQRS as a pattern.

## About this lesson
<!-- bite: 3d0b41d5-0585-4e16-b94c-2e007edbf6ef -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".
- **Level:** intermediate. Part 1 of 2 on CQRS, backend section 11.
- **Checked (once run):** the lab runs against a throwaway PostgreSQL with `pg` 8.23.1, filled with 100,000 orders placed today and their items (1 to 3 each, about 200,000), and asserts: after a backfill, the read model's screen equals the query on the order tables; the read model's median time is under a tenth of the query's; 500 orders placed with the read model take longer each than 500 without, and the two screens still match; an order whose projection throws isn't saved. The "60 to 100 ms", "0.2 ms" and "0.6 against 0.4 ms" are worked out, not measured. Step 7 is the learner's own and isn't in the lab.
