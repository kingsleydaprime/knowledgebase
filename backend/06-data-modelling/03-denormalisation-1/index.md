---
id: 89a75425-fe68-49b0-9d5d-d14afe722678
---

# Denormalisation 1: Copying a Fact on Purpose

**Denormalisation is storing a copy of a fact you could work out, such as a customer's order count, so a busy page reads it instead of counting.**

## What denormalisation is
<!-- bite: 3bd95156-30e3-400e-a69d-701b01d857eb -->

The normalised design from [[backend/06-data-modelling/02-normalisation-2/index|Normalisation 2]] stores each fact once. "How many orders has Ada placed?" isn't stored anywhere. It's worked out by counting her rows in `orders`, every time someone asks.

That's right until the question is asked thousands of times an hour. Mama Put's customers page shows 20 customers at a time, each with their order count and total spent, and every visit counts again. **Denormalisation** stores the answer: an `order_count` and a `spent_kobo` on each customer's row. The page reads 20 rows and is done. The price is that the copy can go wrong, and keeping it right is the whole job. This lesson measures the saving, breaks the copy, and then makes the database keep it right.

## Before you start
<!-- bite: 78f31665-fdf1-41ad-9b17-dd0f96ed17e9 -->

You should have finished [[backend/06-data-modelling/02-normalisation-2/index|Normalisation 2]]: you can say what decides each column, and `store/model/` has a PostgreSQL connection.

After this lesson you will be able to:

1. Measure what a page costs worked out from the source rows, against reading a stored copy.
2. Add a copied value to a table and fill it from the source.
3. Find drift, where a copy no longer matches the rows it came from.
4. Keep a copy right with a trigger, and say what the trigger costs.

## Where we stopped
<!-- bite: b8e25b49-774d-4811-bc25-8cc15456c55f -->

`store/model/` now holds well-shaped tables: customers, orders, and each fact in one place. Today Mama Put's customers page becomes the problem. It's the most-opened screen in the admin, and it counts every customer's orders on every visit.

## Think of it like this
<!-- bite: b7eb89c5-6aa0-4bfa-8dca-3c96342a4723 -->

Mama Put keeps a tally on each regular customer's card: a stroke for every order. When someone asks "how often does Ada come?", she reads the card instead of going through a year of receipts.

The tally is only useful if every order adds a stroke. One day her nephew handles a refund and tears up the receipt, but forgets to rub out a stroke. Now the card says 25 and the receipts say 24, and nobody knows which to believe.

So Mama Put makes a rule: the person who files a receipt must mark the card in the same moment, no exceptions. The receipts are still the truth; the card is a copy that's kept up to date.

**Where the picture stops working.** On paper, two people can mark the same card at once. In a database, they can't. The second waits for the first to finish, and on a busy customer that wait is the cost we measure at the end.

## Terms used in denormalisation
<!-- bite: ace5a9c7-b153-41aa-9ea2-5aebde020751 -->

1. **Denormalisation**: This is storing a copy of a fact that could be worked out from other rows, so reads are cheaper.
2. **Derived value**: This is a value worked out from other data, such as a count or a total. `order_count` is derived from `orders`.
3. **Source of truth**: This is the data the copy is worked out from. Here it's `orders`. If the two disagree, the source wins.
4. **Drift**: This is a copy that no longer matches its source, because some change to the source didn't update the copy.
5. **Trigger**: This is a function the database runs on its own when a row is inserted, updated or deleted, in the same transaction as the change.
6. **Hot row**: This is one row that many requests need to change at once. Each change locks it, so they queue.

## Step 1: a year of orders
<!-- bite: b3c2025b-8ce1-4c6c-ae1d-0c85fb96e8e2 -->

In `store/model/`, create `shop.sql`: 2,000 customers and 50,000 orders, 25 each, spread through the year so one customer's orders are far apart.

```sql
CREATE TABLE customers (
  phone text PRIMARY KEY,
  name  text NOT NULL
);
CREATE TABLE orders (
  id         bigint PRIMARY KEY,
  phone      text   NOT NULL REFERENCES customers,
  total_kobo bigint NOT NULL,
  created_at timestamptz NOT NULL
);
CREATE INDEX orders_phone_idx ON orders (phone);
INSERT INTO customers
SELECT '080' || lpad(c::text, 8, '0'), 'Customer ' || c FROM generate_series(0, 1999) AS c;
-- 50,000 orders, 25 a customer, spread through the year: customer 42's orders are 2,000 rows apart.
INSERT INTO orders
SELECT i, '080' || lpad((i % 2000)::text, 8, '0'), 100000 + (i % 7) * 50000,
       timestamptz '2026-01-01 00:00Z' + i * interval '10 minutes'
FROM generate_series(1, 50000) AS i;
VACUUM ANALYZE customers, orders;
```

Load it with `psql -f shop.sql`. Ada is still 08000000042, and her orders are 42, 2042, 4042 and so on.

## Step 2: the customers page, counted
<!-- bite: e678b44b-1125-4e3c-a8c1-64cd5ee30d2b -->

Create `counts.ts`. It holds the page's query two ways, a page counter from [[backend/05-database-internals/01-indexes-1/index|Indexes 1]], and a drift check we'll need in Step 5:

```ts
import pg from "pg";

type Db = pg.Pool | pg.PoolClient;

// The customers page: 20 customers, each with how many orders they've placed and what they've spent.
// Worked out from the orders every time:
export const PAGE_JOINED = `
  SELECT c.phone, c.name, count(o.id) AS order_count, sum(o.total_kobo) AS spent_kobo
  FROM (SELECT * FROM customers ORDER BY phone LIMIT 20) c
  JOIN orders o USING (phone)
  GROUP BY c.phone, c.name ORDER BY c.phone`;

// Read from the copies on the customer's own row:
export const PAGE_STORED = `
  SELECT phone, name, order_count, spent_kobo FROM customers ORDER BY phone LIMIT 20`;

// 8 KB pages a query touches, read from EXPLAIN (ANALYZE, BUFFERS) as in Indexes 1.
export async function pagesRead(db: Db, sql: string): Promise<number> {
  const { rows } = await db.query(`EXPLAIN (ANALYZE, BUFFERS, TIMING OFF, FORMAT JSON) ${sql}`);
  const top = rows[0]["QUERY PLAN"][0].Plan;
  return top["Shared Hit Blocks"] + top["Shared Read Blocks"];
}

// Customers whose copies no longer match their orders. Run it on a schedule: it should always be empty.
export async function drifted(db: Db) {
  const { rows } = await db.query(`
    SELECT c.phone, c.order_count AS stored, count(o.id)::int AS real
    FROM customers c LEFT JOIN orders o USING (phone)
    GROUP BY c.phone, c.order_count, c.spent_kobo
    HAVING c.order_count <> count(o.id) OR c.spent_kobo <> coalesce(sum(o.total_kobo), 0)
    ORDER BY c.phone`);
  return rows as { phone: string; stored: number; real: number }[];
}
```

## Step 2: what each piece does
<!-- bite: e861c527-8e0d-453b-a568-d5347f87998e -->

1. **`PAGE_JOINED`** takes the first 20 customers, joins each to all their orders, and counts and sums them. It's the normalised way.
2. **`PAGE_STORED`** reads the same 20 customers' copied columns. Nothing is counted.
3. **`pagesRead`** runs a query under `EXPLAIN (ANALYZE, BUFFERS)` and adds up the pages it touched.
4. **`drifted`** counts each customer's orders the slow way and keeps the customers whose copies disagree. A healthy database returns `[]`.

## Step 3: what counting costs
<!-- bite: 6d6159d9-6577-4298-a447-046326f707fe -->

Write `look.ts` that prints `await pagesRead(pool, PAGE_JOINED)` and the first row of the page. Predict first: 20 customers with 25 orders each is 500 orders. How many pages?

<details><summary>What you should see</summary>

`420` pages, and Customer 0 with `order_count: '25'` and `spent_kobo: '6400000'`. The 500 orders are spread through the year, so nearly every one is on a different page of `orders`, plus the index pages to find them.

</details>

That's for one visit to one page of customers. The number grows with how many orders each customer has, so the page gets slower every month the business does well.

**Done when** you've seen 420 pages and can say why it's close to 500.

## Step 4: store the copies
<!-- bite: cd973ac2-f2fc-4486-a6bc-e4143ab85632 -->

Create `denormalise.sql`. It adds the two columns and fills them once from the orders:

```sql
-- Two copied facts: how many orders a customer has placed, and what they've spent in all.
ALTER TABLE customers ADD COLUMN order_count int NOT NULL DEFAULT 0,
                      ADD COLUMN spent_kobo bigint NOT NULL DEFAULT 0;
UPDATE customers c SET order_count = s.n, spent_kobo = s.spent
FROM (SELECT phone, count(*) AS n, sum(total_kobo) AS spent FROM orders GROUP BY phone) s
WHERE s.phone = c.phone;
VACUUM ANALYZE customers;
```

## Step 4: reading the copies
<!-- bite: 4fe4113f-8f2f-49e1-b4a3-49b5813cac98 -->

Run it, then print `await pagesRead(pool, PAGE_STORED)` and the first row of `PAGE_STORED`.

<details><summary>What you should see</summary>

`22` pages, and the same Customer 0: 25 orders, 6,400,000 kobo. All 20 rows match the counted page exactly.

</details>

![Pages read to show 20 customers with their order count and total spent: 420 counted from orders, 22 read from the copies](../../images/bm-customers-page.svg)

**Done when** both versions of the page give the same 20 rows, and the stored one reads 22 pages.

## Step 5: the copy drifts
<!-- bite: 1ba52b74-cff8-46e0-a407-b8ba036bb636 -->

`drifted(pool)` returns `[]`: every copy matches. Now the refunds screen, written months before the copies existed, deletes Ada's order 2042:

```sql
DELETE FROM orders WHERE id = 2042;
```

Run `drifted(pool)` again. Predict what it returns.

<details><summary>What you should see</summary>

`[{ phone: '08000000042', stored: 25, real: 24 }]`. Ada's card says 25, her orders say 24. Nothing errored; the page just shows a wrong number, and keeps showing it.

</details>

## Drift, drawn
<!-- bite: 85ec038c-be2c-4875-90ca-f0c90355c943 -->

![Drift: one code path keeps the copy, another forgets, and Ada's count says 25 when she has 24 orders](../../images/bm-drift.svg)

This is the real cost of a copy. Every piece of code that changes `orders` (placing, refunding, an admin fix, a one-off script) now has to remember `customers` too. One that forgets causes drift, and drift is silent.

`drifted` is how you find it. Run it on a schedule (it's a slow query, so at a quiet hour) and alert if it isn't empty. Because the source of truth is still there, the fix is always the same: recount from `orders`, as `denormalise.sql` did.

**Done when** `drifted` has found Ada, and you can say which code path caused it.

## Step 6: let the database keep the copy
<!-- bite: 354ac400-beaf-4fa7-b122-87156f6935bc -->

Rather than trusting every code path to remember, make the database do it. Create `trigger.sql`:

```sql
-- The database keeps the copies right: every insert or delete on orders changes the customer's row too,
-- in the same transaction, whichever code path did it.
CREATE FUNCTION keep_customer_totals() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
  IF TG_OP = 'INSERT' THEN
    UPDATE customers SET order_count = order_count + 1, spent_kobo = spent_kobo + NEW.total_kobo
    WHERE phone = NEW.phone;
  ELSE
    UPDATE customers SET order_count = order_count - 1, spent_kobo = spent_kobo - OLD.total_kobo
    WHERE phone = OLD.phone;
  END IF;
  RETURN NULL;
END $$;
CREATE TRIGGER orders_keep_totals AFTER INSERT OR DELETE ON orders
FOR EACH ROW EXECUTE FUNCTION keep_customer_totals();
```

Start again from `shop.sql` and `denormalise.sql`, then run `trigger.sql` (with `psql -f`, which handles the `$$ … $$` body).

## Step 6: what each piece does
<!-- bite: 89ffc251-ac86-4c41-8640-3db085c726cc -->

1. **`CREATE FUNCTION … RETURNS trigger`** is a small function in PL/pgSQL, PostgreSQL's own language. `NEW` is the row being inserted, `OLD` the row being deleted.
2. **`TG_OP`** says which change fired it: `'INSERT'` or `'DELETE'`.
3. **`AFTER INSERT OR DELETE … FOR EACH ROW`** runs the function once for every row changed, after the change.
4. **`RETURN NULL`** is what an `AFTER` trigger returns; the value is ignored.

The update runs inside the same transaction as the insert or delete. If either fails, both are undone, so the copy can't be half-updated.

## Step 6: the same refund, with the trigger
<!-- bite: e432b157-bda6-48a9-8095-a1d89fa2d795 -->

Delete order 2042 again, insert 1,000 new orders with one `INSERT … SELECT`, and run `drifted(pool)`.

<details><summary>What you should see</summary>

`[]`. The refund took 1 off Ada's count, and one of the 1,000 new orders was hers, so she's back at 25. Every customer's copies match their orders, though none of that code mentioned `customers`.

</details>

![A trigger keeps the copy right: every insert or delete on orders updates the customer's row in the same transaction](../../images/bm-trigger.svg)

**Done when** `drifted` is empty after a delete and 1,000 inserts.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py denormalisation-1/typescript` starts a throwaway PostgreSQL, runs the checks, and checks this page still shows the same code.

## What the copy costs: every write does more
<!-- bite: c088bbe3-0acc-455e-8bc8-75938ed64476 -->

Reads got cheaper because writes got dearer. Each new order now also updates a customer row. The lab measures the WAL (the database's log of changes) written by 1,000 inserts, with the trigger and with it turned off:

![WAL written by 1,000 inserts: about 294,000 bytes with no copies, about 536,000 with the trigger, about 1.8 times](../../images/bm-trigger-wal.svg)

About 1.8 times the writing. For Mama Put, reading the customers page thousands of times an hour against a few hundred new orders, that's a good trade. For a table that's written far more than it's read, it wouldn't be.

## What the copy costs: the hot row
<!-- bite: 6520bd5c-1f2b-4640-8a3f-4ae8a285cbec -->

The second cost only shows when two requests touch the same customer. Request A inserts an order for Ada and hasn't committed. Its trigger has locked Ada's customer row. Request B inserts another order for Ada:

![The hot row: two orders for Ada at once both need to change her customer row, so the second waits for the first](../../images/bm-hot-row.svg)

B waits until A commits; the lab sees it waiting on a lock in `pg_stat_activity`. Without the copies, both inserts go straight through, because they only touch their own new rows. For one customer that's harmless. For one row everyone updates, such as a single "total orders today" counter, every order in the shop would queue behind the one before.

## When a copy is worth it
<!-- bite: 965f9422-cb18-4f93-8679-bb60d245d861 -->

Copy a fact when all four of these hold:

1. **It's read far more than it changes**, like a count shown on every page view, against an order placed now and then.
2. **The source of truth stays.** The orders are still there, so the copy can always be rebuilt.
3. **One place keeps it right**: a trigger, or a single function every write goes through, never "remember to update it".
4. **You check for drift**, with a query like `drifted`, on a schedule.

If you can't keep all four, use the join, and an index to make it cheaper, as in [[backend/05-database-internals/02-indexes-2/index|Indexes 2]].

## Step 7: your turn
<!-- bite: 6494ac4a-e321-4b44-a218-51cbd5246bfd -->

On your own, without the lab: the admin can correct an order's total with `UPDATE orders SET total_kobo = … WHERE id = …`. The trigger only handles `INSERT` and `DELETE`. Predict what `drifted` shows after a correction. Then extend the trigger to handle `UPDATE OF total_kobo`, and check that `drifted` is empty after one.

<details><summary>What you should see</summary>

Before the fix, the corrected customer drifts: `order_count` still matches, but `spent_kobo` doesn't, so `drifted` lists them. The fix adds `OR UPDATE OF total_kobo` to the trigger and a branch: `IF TG_OP = 'UPDATE' THEN UPDATE customers SET spent_kobo = spent_kobo - OLD.total_kobo + NEW.total_kobo WHERE phone = NEW.phone;`. If an order's `phone` can also change, that branch has to move the count between two customers.

</details>

**Done when** a correction leaves `drifted` empty.

## Check your understanding
<!-- bite: 1a365c72-c881-46d3-93ba-7f015bbd638d -->

Try each one before you open the answer.

1. <!-- q: mcq id="5a0c9e71" -->
   A `posts` table stores `comment_count`, kept up to date by the code that adds comments. A moderator script deletes 300 spam comments straight from the `comments` table. What happens?

   - [ ] the counts update themselves
   - [x] the affected posts' counts are now too high: drift
   - [ ] the delete fails because of the copy
   - [ ] the counts go to zero

   <details><summary>Answer</summary>

   Drift. The copy is only kept right by the code that adds comments; the script took another path and didn't change it. A trigger on `comments`, or recounting afterwards, would fix it.

   </details>

2. <!-- q: exact id="d93e1b0f" answer="800" -->
   A page shows 20 products. With a stored `review_count` on each product's row, it reads about 4 pages. Without the copy, it reads every review of those 20 products: 40 each, every review on a different page. About how many review pages does the version without the copy read?

   <details><summary>Answer</summary>

   800: 20 products × 40 reviews, one page each. That's about 200 times the 4 pages of the copied version.

   </details>

3. <!-- q: mcq id="2f7b8a46" -->
   Why does a trigger keep a copy more reliably than updating it in the API code?

   - [ ] triggers are faster than API code
   - [x] it runs for every change to the table, whichever code made it, inside the same transaction
   - [ ] it stops anyone deleting rows
   - [ ] it removes the need for the source of truth

   <details><summary>Answer</summary>

   The database runs it on every insert or delete, from any code path, including scripts and admin tools, and in the same transaction, so the change and the copy commit together or not at all.

   </details>

4. <!-- q: mcq id="81c4d0e9" -->
   A shop keeps one row, `stats.orders_today`, that every new order adds 1 to through a trigger. At lunchtime, 50 orders a second arrive. What goes wrong?

   - [ ] the count is wrong
   - [ ] nothing: triggers are free
   - [x] every order waits for the one before to commit, because they all lock the same row
   - [ ] the trigger runs twice

   <details><summary>Answer</summary>

   It's a hot row: each insert's trigger locks the one stats row until its transaction commits, so all 50 queue behind each other. Counting `orders` when the number is needed, or keeping one counter row per minute and adding them up, avoids the queue.

   </details>

5. <!-- q: open id="c6e2f817" -->
   Your team wants to add `total_spent` to the `customers` table so the account page loads faster. Give the four conditions you'd want to hold before agreeing, and what you'd add alongside the column.

   <details><summary>Answer</summary>

   It should be read far more than it changes (an account page is viewed more than orders are placed). The source of truth, `orders`, stays, so it can be rebuilt. One place keeps it right, ideally a trigger on `orders` covering insert, delete and total changes. And a scheduled drift check compares it with the orders and alerts if they disagree. Alongside the column: the backfill query, the trigger, and the drift check.

   </details>

## Before moving on
<!-- bite: 66188231-4eea-4de4-9074-a5e435c52049 -->

A stored count is a copy of one small fact per row, kept right on every write. Some copies are bigger: the daily sales report sums every order by day, and opening it reads the whole table. Updating it on every insert would be a lot of trigger. In [[backend/06-data-modelling/04-denormalisation-2/index|Denormalisation 2]] we store the whole report as a **materialized view**, refresh it on a schedule, and decide how out of date a report is allowed to be.

## Related
<!-- bite: b51688eb-af49-4f22-a5ed-0543c8c9a9ea -->

- [[backend/05-database-internals/08-transactions-2/index|Transactions 2]]: row locks and two requests changing one row, the cause of the hot row.
- [[backend/05-database-internals/02-indexes-2/index|Indexes 2]]: making the join cheaper instead of copying.
- [[databases/database-design-reference|Database design reference]]: when to denormalise, in the design guide.

## About this lesson
<!-- bite: 9b39c059-f5cf-41a4-a768-97abd26f8e20 -->

- **Level:** intermediate. Part 1 of 2 on denormalisation, backend section 06.
- **Checked:** the lab runs every step on a throwaway PostgreSQL 18.6 and asserts: the joined page reads 420 pages and the stored page 22, with the same 20 rows (Customer 0: 25 orders, 6,400,000 kobo); deleting order 2042 without the trigger makes `drifted` return Ada with 25 stored and 24 real; with the trigger, the same delete and 1,000 inserts leave `drifted` empty and Ada at 25; 1,000 inserts write between 1.6 and 2.0 times the WAL with the trigger (one run: 536,264 against 293,856 bytes, the numbers in the picture), and with it off all 1,000 customers drift; a second insert for Ada waits on a lock while the first is uncommitted, and Ada ends at 27; without the copies the second insert doesn't wait. `scripts/diagrams/backend_model.py` checks the totals and the ratio. Question 2 is worked out, not measured. Step 7 is the learner's own and isn't in the lab.
