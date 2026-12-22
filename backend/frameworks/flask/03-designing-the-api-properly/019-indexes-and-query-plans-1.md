---
id: 0509ccc8-2311-48fb-8e17-8a13200c3ca7
---

# Indexes and Query Plans 1: Reading Mama Put's Plans

**A query plan is Postgres's step-by-step recipe for answering one query: which table to read, whether to use an index, how to sort, when to stop.**

## Before you start
<!-- bite: 8fdeb9fc-73e6-4655-8fd8-fc17f1a8fdf3 -->

You should have the kitchen's cursor pages and the indexes from [[backend/frameworks/flask/03-designing-the-api-properly/018-listing-2|Pagination, Filtering, Searching, Sorting and Field Selection 2]], and Postgres running in Docker from Data with PostgreSQL 1.

After this lesson you will be able to:

1. Fill a local database with half a million orders to test against.
2. Ask Postgres for a query's plan with `EXPLAIN ANALYZE`, and read it from the bottom up.
3. Tell a plan that uses an index from one that reads the whole table, and try an index safely before keeping it.

## What a query plan is
<!-- bite: 6b407632-a487-4c7c-a5ee-1cd8e822cb98 -->

Listing 2 added an index and said it keeps the kitchen fast at 500,000 orders. But Mama Put has 40 orders, so nobody has seen it work. How do you know a query uses an index, and what does Postgres do when there isn't one? **Postgres works out several possible plans, guesses the cost of each from statistics about your data, and runs the cheapest. `EXPLAIN` shows the plan it chose; `EXPLAIN ANALYZE` runs it and shows what really happened.**

This is part 1 of 2. Here we seed a big kitchen, read the plans for the kitchen's two pages, and find one that reads every order to show 20. Part 2 fixes it on a live table, counts what every index costs, and decides about search.

## Where we stopped
<!-- bite: cd4138b3-fae4-4cf0-919d-71a2619dfe1c -->

Pagination, Filtering, Searching, Sorting and Field Selection 2 gave the kitchen cursor pages, `WHERE status = 'pending' ... ORDER BY created_at, id LIMIT 21`, and the index `orders_status_created_id_idx (status, created_at, id)` to match. It also added `dishes_price_idx` for the menu's price filter. Both were added on trust — this lesson is where the trust gets audited.

## Think of it like this
<!-- bite: a18d3f5e-dd7e-44c6-8c47-40ae3353a813 -->

Mama's order book has a tab for each status: pending, ready, collected. Inside each tab, the slips are in time order. When the cook asks for "the next 20 pending orders", the new waiter opens the pending tab and reads off the first 20. Done.

Now the cook asks for "the next 20 orders, any status, oldest first". The tabs don't help: the oldest order could be under any of them. The waiter has to take every slip out of every tab, lay them all on the table in time order, and then read off 20.

The query plan is the waiter telling you, before he starts, which of those two he's about to do.

**Where the picture stops working.** The waiter knows the book. Postgres only *guesses* how many slips are behind each tab, from statistics it collects now and then. When the guess is far off, it can pick the wrong way. That's why `EXPLAIN ANALYZE` shows the guess and the truth side by side.

## Terms used in this lesson
<!-- bite: 244038a1-f67d-4739-9b37-7bb22e857470 -->

1. **Query plan**: This is the tree of steps Postgres chose to answer a query.
2. **`EXPLAIN`** and **`EXPLAIN ANALYZE`**: `EXPLAIN` prints the plan without running the query. `EXPLAIN ANALYZE` runs it and adds what actually happened: real row counts and times.
3. **Seq Scan**: This is a step that reads every row of a table, in whatever order they're stored.
4. **Index Scan**: This is a step that walks an index to find just the rows it needs, already in the index's order.
5. **Sort** and **Limit**: A Sort puts rows in order; a Limit stops after N rows. A Sort has to see all its input before it can give the first row out.
6. **Statistics**: These are Postgres's notes about each column (how many rows, the common values, how spread out they are), gathered by `ANALYZE`. The planner's guesses come from them.

## Step 1: a big kitchen to test with
<!-- bite: f9118b0e-403d-4c87-a7e9-f50256fd3987 -->

A plan on 40 orders tells you nothing: every plan is fast. To see what the kitchen will do in a year, give your **local** database a year of orders. `scripts/seed-orders.sql`:

```sql
-- Local testing only: never run this against a real database.
WITH d AS (SELECT array_agg(id ORDER BY id) AS ids FROM dishes)
INSERT INTO orders (dish_id, quantity, total_naira, status, created_at)
SELECT d.ids[1 + g % array_length(d.ids, 1)],
       1 + g % 3,
       1500 * (1 + g % 3),
       CASE g % 1000 WHEN 0 THEN 'pending' WHEN 1 THEN 'ready' ELSE 'collected' END,
       now() - make_interval(secs => g * 30)
  FROM d, generate_series(1, 500000) AS g;

ANALYZE orders;
```

Run it with:

```bash
docker exec -i mama-put-db psql -U postgres mama_put < scripts/seed-orders.sql
```

Reading it:

1. **`generate_series(1, 500000)`** makes the numbers 1 to 500,000, one row each, and each becomes an order.
2. **`g % 1000`** picks the status: 1 in every 1,000 is pending, 1 is ready, the rest are collected. So exactly **500** orders are pending, **500** ready and **499,000** collected — like a real kitchen, where almost everything is long finished.
3. **`g * 30` seconds ago** spreads the orders over about 174 days, one every 30 seconds.
4. **`ANALYZE orders`** refreshes the statistics, so the planner knows the table now has 500,000 rows. Without it, the planner could still be guessing from when there were 40.

500 pending orders is far over the 30-plate kitchen limit from Transactions and Isolation 2, so while the seed is in, the app will answer every new order with `kitchen-full`. That's fine: this database is for reading plans. When you've finished both parts of this lesson, `TRUNCATE orders;` empties it again (your local test orders go too).

## Step 2: the kitchen's plan
<!-- bite: 2a52f687-986c-4f6a-98ac-ea7271a79fb4 -->

Open `psql` (`docker exec -it mama-put-db psql -U postgres mama_put`) and ask for the plan of the kitchen's first page:

```sql
SET max_parallel_workers_per_gather = 0;   -- one worker, so the plans stay simple to read

EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, SUMMARY OFF)
SELECT * FROM orders
 WHERE status = 'pending'
 ORDER BY created_at, id
 LIMIT 21;
```

`COSTS OFF, TIMING OFF, SUMMARY OFF` hide the guesses and the timings, which differ on every machine, and keep the shape and the real row counts. You should see:

```text
Limit (actual rows=21 loops=1)
  ->  Index Scan using orders_status_created_id_idx on orders (actual rows=21 loops=1)
        Index Cond: (status = 'pending'::text)
```

**Read a plan from the bottom up**, because the innermost step runs first and hands its rows to the one above:

1. **`Index Scan using orders_status_created_id_idx`**: Postgres walks the index to the start of the `pending` entries. They're already in `created_at, id` order inside the index, so no sorting is needed.
2. **`actual rows=21`**: it read 21 index entries and 21 rows. Not 500, not 500,000.
3. **`Limit`**: takes those 21 and stops.

That's the waiter opening the pending tab. Pagination, Filtering, Searching, Sorting and Field Selection 2's index works — on this subject's own index, with this subject's own cursor query shape (status filter, pair cursor, limit+1).

Now drop the `COSTS OFF` and `TIMING OFF` and run it again. Each line gains two brackets: `(cost=0.42..12.30 rows=21 width=…)` is the planner's guess, `(actual time=0.02..0.05 rows=21 loops=1)` is what happened. Your numbers will differ. When the guessed `rows` and the actual `rows` are far apart, the statistics are wrong, and that's the first thing to fix.

## Step 3: trying a plan without the index
<!-- bite: 24d861ea-4a9c-49fc-b400-df5797bd97bc -->

What would the kitchen do without the index? You can find out without breaking anything, because in Postgres, even dropping an index happens inside a transaction:

```sql
BEGIN;
DROP INDEX orders_status_created_id_idx;
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, SUMMARY OFF)
SELECT * FROM orders WHERE status = 'pending' ORDER BY created_at, id LIMIT 21;
ROLLBACK;                                   -- the index is back, as if nothing happened
```

```text
Limit (actual rows=21 loops=1)
  ->  Sort (actual rows=21 loops=1)
        Sort Key: created_at, id
        Sort Method: top-N heapsort
        ->  Seq Scan on orders (actual rows=500 loops=1)
              Filter: (status = 'pending'::text)
              Rows Removed by Filter: 499500
```

From the bottom:

1. **`Seq Scan on orders`** read every one of the 500,000 rows, kept the 500 pending ones, and threw away **499,500** (`Rows Removed by Filter`).
2. **`Sort`** had to receive all 500 before it could know which was oldest. (`top-N heapsort` means it only kept the best 21 as it went, which is cheaper than sorting all 500, but it still had to see them all.)
3. **`Limit`** took 21.

Same answer, but every lunch-time refresh of the kitchen screen reads the whole table. Use this `BEGIN ... ROLLBACK` trick only on your own laptop: dropping an index locks the table, and on a real database every order would wait while you looked.

## Seeing the kitchen's two plans
<!-- bite: fd59d61f-7a60-412f-9d08-4157aafcdede -->

The kitchen's first page with Pagination, Filtering, Searching, Sorting and Field Selection 2's index, and without it.

![The kitchen first page over 500,000 orders: with the index, an Index Scan reads 21 entries from the start of the pending section and the Limit takes them, no sort needed; without it, a Seq Scan reads all 500,000 rows, throws away 499,500, a Sort waits for all 500 pending ones, and the Limit takes 21](../../../images/fl-kitchen-plan.svg)

## Step 4: the page the index can't help
<!-- bite: 7ac1f2fb-09c9-48a1-9bdd-007aba1297fb -->

The kitchen screen has a second view: "everything, oldest first", for the end-of-day check. That's the same route with no `status`, so the query is:

```sql
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, SUMMARY OFF)
SELECT * FROM orders ORDER BY created_at, id LIMIT 21;
```

```text
Limit (actual rows=21 loops=1)
  ->  Sort (actual rows=21 loops=1)
        Sort Key: created_at, id
        Sort Method: top-N heapsort
        ->  Seq Scan on orders (actual rows=500000 loops=1)
```

Every row, every time. Why can't `(status, created_at, id)` help? An index is sorted by its **first** column, then by the second *within* each value of the first. The entries go: all `collected` in time order, then all `pending` in time order, then all `ready` in time order. The oldest order overall could be in any of the three sections. To read "oldest first, any status", Postgres would have to merge three lists, and for this plan it chose to read the table and sort instead.

That's the rule for column order:

1. **Columns you filter with `=` go first.** `status = 'pending'` jumps to one section.
2. **Then the columns you sort or range over.** Inside that section, `created_at, id` are already in order.
3. **A query that skips the first column usually can't use the index for order.**

So "everything, oldest first" needs its own index, starting with `created_at`. Try it the safe way first:

```sql
BEGIN;
CREATE INDEX orders_created_id_idx ON orders (created_at, id);
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, SUMMARY OFF)
SELECT * FROM orders ORDER BY created_at, id LIMIT 21;
ROLLBACK;
```

```text
Limit (actual rows=21 loops=1)
  ->  Index Scan using orders_created_id_idx on orders (actual rows=21 loops=1)
```

21 rows instead of 500,000. That's the index to keep. Adding it to the real table, safely, while orders keep arriving, is part 2's first job.

## Seeing why the first column matters
<!-- bite: 1dd477b4-11bf-4bf2-b814-d55236660301 -->

Where the kitchen's two queries land in each index.

![The index (status, created_at, id) holds three sections, collected, pending and ready, each in time order: pending oldest first reads 21 entries from one section, but any status oldest first would need the oldest of all three sections, so Postgres reads all 500,000 rows and sorts; an index on (created_at, id) is one list in time order, so it reads 21](../../../images/fl-index-order.svg)

## Step 5: a routine for a slow endpoint
<!-- bite: e8d7499b-d5e9-49a2-9ccd-2600ef203e9a -->

When a Mama Put route gets slow, the same five steps find out why:

1. **Find the query.** The route's repository code shows the SQL; Observability 3 will show which queries are slow in production. Get its real parameters, too: `status = 'pending'` and "any status" gave very different plans.
2. **`EXPLAIN ANALYZE` it** on a database with realistic data, like the seeded one. For an `INSERT`, `UPDATE` or `DELETE`, wrap it in `BEGIN ... ROLLBACK`, because `ANALYZE` really runs it.
3. **Read it from the bottom.** Look for a `Seq Scan` on a big table, a large `Rows Removed by Filter`, a `Sort` over many rows, and guessed rows far from actual rows.
4. **Fix the cause.** An index whose columns match the query, fresh statistics (`ANALYZE`), or a query rewritten to use an index that exists.
5. **Read the plan again**, and only then keep the change.

## The Python in this lesson
<!-- bite: b6e82176-2795-4e2a-bb32-d3bd17353889 -->

No new Python this time. Everything here happens in `psql`, before a single line of the app changes, which is how index work should start.

1. **`docker exec -i ... psql ... < file.sql`**: `-i` keeps the input open, so the `<` can feed the SQL file into `psql` inside the container.
2. **`EXPLAIN (ANALYZE, COSTS OFF, ...)`**: The options in brackets are a list; each one can be on or off. `ANALYZE` alone means `ANALYZE ON`.

## Your project so far
<!-- bite: 06036cf7-9a8f-4de4-8809-a3321247e6e8 -->

```text
mama-put/
└── scripts/
    └── seed-orders.sql           ← NEW: 500,000 local test orders (500 pending), then ANALYZE
```

Only the new file is shown. Nothing in the app has changed yet: this lesson only looked.

## Common mistakes
<!-- bite: 8bba8c33-4d76-400e-b5ac-5cf075197851 -->

1. **Reading plans on tiny data.** At 40 rows every plan is fast. Seed realistic numbers first.
2. **Forgetting `ANALYZE` after loading data.** The planner keeps guessing from the old statistics.
3. **Reading a plan from the top.** The top line is the last step. Start at the bottom.
4. **Running `EXPLAIN ANALYZE` on a write without `BEGIN ... ROLLBACK`.** It really runs. The rows really change.
5. **Putting the sort column before the filter column in an index.** `(created_at, status)` can't jump to one status. Equality columns first.
6. **Trying `DROP INDEX` or `CREATE INDEX` in a transaction on a real database.** It locks the table while you look. Only on your laptop.

## Check your understanding
<!-- bite: 1c5a6728-6c99-4d47-8a0c-5917235fa2ce -->

Try each one before you open the answer.

1. <!-- q: open id="0b85c9fa" -->
   Why did the seed script end with `ANALYZE orders`?

   <details><summary>Answer</summary>

   So Postgres refreshes its statistics and knows the table now holds 500,000 rows, 500 of them pending. The planner picks plans from those statistics; without fresh ones it could still be planning for 40 rows.

   </details>

2. <!-- q: mcq id="63d9f4e6" -->
   A plan's bottom line is `Seq Scan on orders (actual rows=500 loops=1)` with `Rows Removed by Filter: 499500`. What happened?

   - [x] Postgres read all 500,000 rows and kept 500
   - [ ] Postgres read 500 rows from an index
   - [ ] The query returned 499,500 rows
   - [ ] Postgres skipped 499,500 rows using statistics

   <details><summary>Answer</summary>

   A Seq Scan reads every row. 500 matched the filter and went on to the next step; 499,500 were read and thrown away.

   </details>

3. <!-- q: mcq id="c01f7bd5" -->
   The index is `(status, created_at, id)`. Which query can it answer by reading only about 21 entries?

   - [x] `WHERE status = 'pending' ORDER BY created_at, id LIMIT 21`
   - [ ] `ORDER BY created_at, id LIMIT 21`
   - [ ] `WHERE created_at > now() - interval '1 hour' ORDER BY status LIMIT 21`
   - [ ] `ORDER BY id DESC LIMIT 21`

   <details><summary>Answer</summary>

   The first: `status =` jumps to one section of the index, and inside it the entries are already in `created_at, id` order. The others don't fix the first column, so the index's order doesn't match what they ask for.

   </details>

4. <!-- q: open id="95b7262a" -->
   Why does a plan with `Sort` under `Limit` have to read every matching row, even though it only returns 21?

   <details><summary>Answer</summary>

   A Sort can't know which rows come first until it has seen them all: the very last row it reads might be the oldest. Only an index that already holds the rows in order lets Postgres stop after 21.

   </details>

5. <!-- q: gap id="39851e01" answers="bottom|the bottom" -->
   You read a query plan from the ___ up, because the innermost step runs first and passes its rows to the step above.

   <details><summary>Answer</summary>

   From the bottom up.

   </details>

6. <!-- q: open id="e76f3766" -->
   How can you see a plan with a new index, on your own laptop, without keeping the index?

   <details><summary>Answer</summary>

   Wrap it in a transaction: `BEGIN; CREATE INDEX ...; EXPLAIN ANALYZE ...; ROLLBACK;`. In Postgres, creating an index is transactional, so the rollback removes it. (It locks the table while it runs, so only do this locally.)

   </details>

## Practice
<!-- bite: 0b9247c1-0755-4898-bd26-4883f2d7978a -->

1. Seed the orders, then read the plan of the kitchen's first page, and of its second page using a cursor from the first (`AND (created_at, id) > (...)`).
2. Try the plan without `orders_status_created_id_idx` inside `BEGIN ... ROLLBACK`.
3. Read the plan for `GET /orders` with no status, then try `orders_created_id_idx` the same safe way.
4. Read the plan for the menu's price filter, `SELECT * FROM dishes WHERE price_naira <= 2000`. Story-size the menu first (insert dishes up to ~50 rows), then decide: does the planner use `dishes_price_idx` here, and why does that differ from what you'd see on the 3-dish seed?

**Done when** you can show three plans, the pending page with its index, the pending page without it, and the any-status page with the new index, and point to the line in each that decides how many rows were read.

## Before moving on
<!-- bite: 5dbe4aee-9889-4e65-b65e-8e382878bda4 -->

Mama Put's kitchen queries are no longer fast on trust: the pending page reads 21 rows of 500,000, and the "everything" page needs a `(created_at, id)` index, tried and shown to work.

But that index only existed inside a rolled-back transaction. Creating it on the real table locks it, and a lunch-time order can't wait while Postgres reads half a million rows. And every index we've added so far has never been counted.

**Next:** [[backend/frameworks/flask/03-designing-the-api-properly/020-indexes-and-query-plans-2|Indexes and Query Plans 2: Live Tables, Unused Indexes and Search]]. Adding an index without stopping orders, counting what each index costs, and when search needs one.

## Related
<!-- bite: 72b05dc1-0014-490a-89ab-b35d1d47a07f -->

- [[backend/05-database-internals/05-query-plans-1/index|Query Plans 1]]: plan nodes and costs, in any framework
- [[backend/05-database-internals/02-indexes-2/index|Indexes 2]]: the kitchen query three ways, and the rule for column order
- [[backend/frameworks/flask/03-designing-the-api-properly/018-listing-2|Previous: Pagination, Filtering, Searching, Sorting and Field Selection 2]]

## About this lesson
<!-- bite: 40d039e0-5fec-4fac-a7d7-18b1cf02b72c -->

- **Not run yet:** written from [[backend/frameworks/express/03-designing-the-api-properly/019-indexes-and-query-plans-1|Indexes and Query Plans 1]] against this subject's real index state (migration 004's `orders_status_created_id_idx` + `dishes_price_idx`), and not run as a whole. Verified in scratch while writing on a scratch Postgres: the seeded 500,000 orders (500 pending / 499,500 removed), all three plans shown (index scan 21 rows; seq scan + sort without the index; seq scan for any-status, index scan with the rolled-back `(created_at, id)` index). Scratch ran on `postgres:16-alpine`; lessons pin `postgres:17` (official run queued in LIVE-RUNS).
- **Level:** Intermediate → Advanced. Lesson 19, part 1 of 2 on indexes and query plans, in [[backend/frameworks/flask/index|Flask]]. Covers seeding 500,000 local orders, `ANALYZE` and statistics, `EXPLAIN ANALYZE` with costs and timings off, reading plans from the bottom up, Seq Scan, Index Scan, Sort and Limit, trying an index inside `BEGIN ... ROLLBACK`, the rule for column order, and a routine for a slow endpoint.
