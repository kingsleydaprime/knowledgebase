---
id: 5109e250-7c4f-443c-a738-b22988ed33f1
---

# Indexes and Query Plans 1: Reading Mama Put's Plans

**A query plan is Postgres's step-by-step recipe for answering one query: which table to read, whether to use an index, how to sort, when to stop.**

## Before you start
<!-- bite: c01ed254-0b55-40fd-b4d1-c498ce350298 -->

You should have the kitchen's cursor pages and the `(status, id)` index from [[backend/frameworks/axum/03-designing-the-api-properly/022-listing-4|Pagination, Filtering, Searching, Sorting and Field Selection 3]], and Postgres running in Docker from [[backend/frameworks/axum/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1]].

After this lesson you will be able to:

1. Fill a local database with half a million orders to test against.
2. Ask Postgres for a query's plan with `EXPLAIN ANALYZE`, and read it from the bottom up.
3. Tell a plan that uses an index from one that reads the whole table, and try an index safely before keeping it.

## What a query plan is
<!-- bite: c6e82552-2305-40b6-b282-09ea51bf08b3 -->

[[backend/frameworks/axum/03-designing-the-api-properly/022-listing-4|Listing 2]] added an index and said it keeps the kitchen fast at 500,000 orders. But Mama Put has 40 orders, so nobody has seen it work. How do you know a query uses an index, and what does Postgres do when there isn't one? **Postgres works out several possible plans, guesses the cost of each from statistics about your data, and runs the cheapest. `EXPLAIN` shows the plan it chose; `EXPLAIN ANALYZE` runs it and shows what really happened.**

This is part 1 of 2. Here we seed a big kitchen, read the plans for the kitchen's page, and find a question no index answers. Part 2 fixes it on a live table, removes an index nobody uses, and decides about search.

## Where we stopped
<!-- bite: 201805fe-bcfa-407e-886e-22eb51b92a48 -->

[[backend/frameworks/axum/03-designing-the-api-properly/022-listing-4|Pagination, Filtering, Searching, Sorting and Field Selection 3]] gave the kitchen cursor pages: `WHERE ($1 IS NULL OR status = $1) AND id > $2 ORDER BY id`, with the first page asking for `id > 0` and 21 rows (20, plus one to know there's a next page). [[backend/frameworks/axum/03-designing-the-api-properly/019-listing-1|Listing 1]]'s migration `0003_listing_indexes` added `orders_status_id_idx (status, id)` to match, and a trigram index for menu search. Both were added on trust.

## Think of it like this
<!-- bite: d81aaa14-8dbb-448d-a815-41c9944b68b9 -->

Mama's order book has a tab for each status: pending, ready, collected. Inside each tab, the slips are in id order, and ids only go up, so that is time order too. When the cook asks for "the next 20 pending orders", the new waiter opens the pending tab and reads off the first 20. Done.

Now the cook asks for "the next 20 orders, any status, in the order they were placed tonight". The tabs don't help: the oldest order could be under any of them. The waiter has to take every slip out of every tab, lay them all on the table in time order, and then read off 20.

The query plan is the waiter telling you, before he starts, which of those two he's about to do.

**Where the picture stops working.** The waiter knows the book. Postgres only *guesses* how many slips are behind each tab, from statistics it collects now and then. When the guess is far off, it can pick the wrong way. That's why `EXPLAIN ANALYZE` shows the guess and the truth side by side.

## Terms used in this lesson
<!-- bite: eb2e2253-5619-4456-8cd5-dcf985f4956f -->

1. **Query plan**: This is also known as an **execution plan**. It's the tree of steps Postgres chose to answer a query.
2. **`EXPLAIN`** and **`EXPLAIN ANALYZE`**: `EXPLAIN` prints the plan without running the query. `EXPLAIN ANALYZE` runs it and adds what actually happened: real row counts and times. (The second `ANALYZE` is not the `ANALYZE` command below, though they share the name *analyse* — one inspects a query, the other inspects a table.)
3. **Seq Scan**: This is a step that reads every row of a table, in whatever order they're stored.
4. **Index Scan**: This is a step that walks an index to find just the rows it needs, already in the index's order.
5. **Sort** and **Limit**: A Sort puts rows in order; a Limit stops after N rows. A Sort has to see all its input before it can give the first row out.
6. **Statistics**: These are Postgres's notes about each column (how many rows, the common values, how spread out they are), gathered by running the `ANALYZE` command on a table. The planner's guesses come from them.

## Step 1: a big kitchen to test with
<!-- bite: 7b7230ff-6e97-4ed6-a957-5bc539b244c6 -->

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
2. **`g % 1000`** picks the status: 1 in every 1,000 is pending, 1 is ready, the rest are collected. So exactly **500** orders are pending, like a real kitchen, where almost everything is long finished.
3. **`g * 30` seconds ago** spreads the orders over about 174 days, one every 30 seconds.
4. **`ANALYZE orders`** refreshes the statistics, so the planner knows the table now has 500,000 rows. Without it, the planner could still be guessing from when there were 40.

500 pending orders is far over the 30-plate kitchen limit from [[backend/frameworks/axum/02-the-core-backend/017-transactions-and-isolation-3|Transactions and Isolation 3]], so while the seed is in, the app will answer every new order with `kitchen-full`. That's fine: this database is for reading plans. When you've finished both parts of this lesson, `TRUNCATE orders;` empties it again (your local test orders go too).

## Step 2: the kitchen's plan
<!-- bite: 98f7477d-009f-4466-a76a-2ed596225e5e -->

Open `psql` (`docker exec -it mama-put-db psql -U postgres mama_put`) and ask for the plan of the kitchen's first page — its query with the values filled in, `status = 'pending'` and the bookmark at the start, `id > 0`:

```sql
SET max_parallel_workers_per_gather = 0;   -- one worker, so the plans stay simple to read

EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, SUMMARY OFF)
SELECT * FROM orders
 WHERE status = 'pending' AND id > 0
 ORDER BY id
 LIMIT 21;
```

`COSTS OFF, TIMING OFF, SUMMARY OFF` hide the guesses and the timings, which differ on every machine, and keep the shape and the real row counts. You should see:

```text
Limit (actual rows=21 loops=1)
  ->  Index Scan using orders_status_id_idx on orders (actual rows=21 loops=1)
        Index Cond: ((status = 'pending') AND (id > 0))
```

**Read a plan from the bottom up**, because the innermost step runs first and hands its rows to the one above:

1. **`Index Scan using orders_status_id_idx`**: Postgres walks the index to the start of the `pending` entries. They're already in `id` order inside the index, so no sorting is needed.
2. **`actual rows=21`**: it read 21 index entries and 21 rows. Not 500, not 500,000.
3. **`Limit`**: takes those 21 and stops.

That's the waiter opening the pending tab. [[backend/frameworks/axum/03-designing-the-api-properly/019-listing-1|Listing 1]]'s index works.

Now drop the `COSTS OFF` and `TIMING OFF` and run it again. Each line gains two brackets: `(cost=0.42..12.30 rows=21 width=…)` is the planner's guess, `(actual time=0.02..0.05 rows=21 loops=1)` is what happened. Your numbers will differ. When the guessed `rows` and the actual `rows` are far apart, the statistics are wrong, and that's the first thing to fix.

## Step 3: trying a plan without the index
<!-- bite: aefa295e-4fa7-419b-a73d-454ba33c57b0 -->

What would the kitchen do without the index? You can find out without breaking anything, because in Postgres, even dropping an index happens inside a transaction:

```sql
BEGIN;
DROP INDEX orders_status_id_idx;
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, SUMMARY OFF)
SELECT * FROM orders WHERE status = 'pending' AND id > 0 ORDER BY id LIMIT 21;
ROLLBACK;                                   -- the index is back, as if nothing happened
```

```text
Limit (actual rows=21 loops=1)
  ->  Sort (actual rows=21 loops=1)
        Sort Key: id
        Sort Method: top-N heapsort
        ->  Seq Scan on orders (actual rows=500 loops=1)
              Filter: ((status = 'pending') AND (id > 0))
              Rows Removed by Filter: 499500
```

From the bottom:

1. **`Seq Scan on orders`** read every one of the 500,000 rows, kept the 500 pending ones, and threw away **499,500** (`Rows Removed by Filter`).
2. **`Sort`** had to receive all 500 before it could know which was smallest. (`top-N heapsort` means it only kept the best 21 as it went, which is cheaper than sorting all 500, but it still had to see them all.)
3. **`Limit`** took 21.

Same answer, but every lunch-time refresh of the kitchen screen reads the whole table. Use this `BEGIN ... ROLLBACK` trick only on your own laptop: dropping an index locks the table, and on a real database every order would wait while you looked.

## Seeing the kitchen's two plans
<!-- bite: bfe1cfa7-1a25-4e7e-b6c0-550eb36accdb -->

The kitchen's first page with [[backend/frameworks/axum/03-designing-the-api-properly/019-listing-1|Listing 1]]'s index, and without it.

![The kitchen's first page over 500,000 orders: with orders_status_id_idx, an Index Scan reads 21 entries from the start of the pending section and the Limit takes them, no sort needed; without it, a Seq Scan reads all 500,000 rows, throws away 499,500, a Sort waits for all 500 pending orders, and the Limit takes 21](../../../images/ax-kitchen-plan.svg)

## Step 4: the question no index answers
<!-- bite: 8d2f23ea-553f-42f9-8c1e-5c7ed68d2de5 -->

At the end of the day Mama asks a different question, in `psql`, not through the app: "show me today's orders in the order they were placed, oldest first". There's no route for it, but it's the same shape as the kitchen's page with the status left off, ordered by the clock instead of the id:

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

Every row, every time. Why can't any index we have help? An index is sorted by its **first** column, then by the second *within* each value of the first. `(status, id)` holds three sections — all `collected` in id order, all `pending` in id order, all `ready` in id order. The oldest order overall could be in any of the three sections. And the primary key index is on `(id)`: id order is not `created_at` order as far as the planner knows (it keeps no note that the two rise together), so it can't stream rows in time order either.

That's the rule for column order:

1. **Columns you filter with `=` go first.** `status = 'pending'` jumps to one section.
2. **Then the columns you sort or range over.** Inside that section, `id` is already in order.
3. **A query that skips the first column usually can't use that index for order — check the others you have first.** The `(id)` primary key answers "any status, by id" without a new index. It just isn't ordered by `created_at`.

So "in time order" needs its own index, starting with `created_at`. Try it the safe way first:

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
<!-- bite: d463b96b-84f9-4bc6-925b-1c5fe0cebf1f -->

Where the kitchen's two questions land in each index.

![The index (status, id) holds three sections, collected, pending and ready, each in id order: "pending, oldest first" reads 21 entries from the start of one section, but "any status, by the clock" fits no section and not the (id) primary key either, so Postgres reads all 500,000 rows and sorts; an index on (created_at, id) is one list in time order, so it reads 21](../../../images/ax-index-order.svg)

## Step 5: a routine for a slow endpoint
<!-- bite: d31dfacd-49e1-4bde-a963-c2327f11ae51 -->

When a Mama Put route gets slow, the same five steps find out why:

1. **Find the query.** The route's code shows the SQL; Observability 3 will show which queries are slow in production. Get its real parameters, too: `status = 'pending'` and "by the clock" gave very different plans.
2. **`EXPLAIN ANALYZE` it** on a database with realistic data, like the seeded one. For an `INSERT`, `UPDATE` or `DELETE`, wrap it in `BEGIN ... ROLLBACK`, because `ANALYZE` really runs it.
3. **Read it from the bottom.** Look for a `Seq Scan` on a big table, a large `Rows Removed by Filter`, a `Sort` over many rows, and guessed rows far from actual rows.
4. **Fix the cause.** An index whose columns match the query, fresh statistics (`ANALYZE`), or a query rewritten to use an index that exists.
5. **Read the plan again**, and only then keep the change.

## The Rust in this lesson
<!-- bite: 11ce8119-d422-4718-9301-e1b6e7af983e -->

No new Rust this time. Everything here happens in `psql`, before a single line of the app changes, which is how index work should start.

1. **`docker exec -i ... psql ... < file.sql`**: `-i` keeps the input open, so the `<` can feed the SQL file into `psql` inside the container.
2. **`EXPLAIN (ANALYZE, COSTS OFF, ...)`**: The options in brackets are a list; each one can be on or off. `ANALYZE` alone means `ANALYZE ON`.

## Your project so far
<!-- bite: 7961bf66-ce8f-45b6-b6ce-fcd61b5d3849 -->

```text
mama-put/
└── scripts/
    └── seed-orders.sql           ← NEW: 500,000 local test orders (500 pending), then ANALYZE
```

Only the new file is shown. Nothing in the app has changed yet: this lesson only looked.

## Common mistakes
<!-- bite: 494d4ce9-3bba-4cab-a323-797193bab90a -->

1. **Reading plans on tiny data.** At 40 rows every plan is fast. Seed realistic numbers first.
2. **Forgetting `ANALYZE` after loading data.** The planner keeps guessing from the old statistics.
3. **Reading a plan from the top.** The top line is the last step. Start at the bottom.
4. **Running `EXPLAIN ANALYZE` on a write without `BEGIN ... ROLLBACK`.** It really runs. The rows really change.
5. **Putting the sort column before the filter column in an index.** `(id, status)` can't jump to one status. Equality columns first.
6. **Trying `DROP INDEX` or `CREATE INDEX` in a transaction on a real database.** It locks the table while you look. Only on your laptop.
7. **Adding an index a query could have got from one you already have.** The primary key is an index on `(id)`; "any status, by id" needed nothing new. Check what exists first.

## Check your understanding
<!-- bite: 48f54429-1d84-447f-881a-e6670b724eb4 -->

Try each one before you open the answer.

1. <!-- q: open id="2166be1c" -->
   Why did the seed script end with `ANALYZE orders`?

   <details><summary>Answer</summary>

   So Postgres refreshes its statistics and knows the table now holds 500,000 rows, 500 of them pending. The planner picks plans from those statistics; without fresh ones it could still be planning for 40 rows.

   </details>

2. <!-- q: mcq id="c17155a0" -->
   A plan's bottom line is `Seq Scan on orders (actual rows=500 loops=1)` with `Rows Removed by Filter: 499500`. What happened?

   - [x] Postgres read all 500,000 rows and kept 500
   - [ ] Postgres read 500 rows from an index
   - [ ] The query returned 499,500 rows
   - [ ] Postgres skipped 499,500 rows using statistics

   <details><summary>Answer</summary>

   A Seq Scan reads every row. 500 matched the filter and went on to the next step; 499,500 were read and thrown away.

   </details>

3. <!-- q: mcq id="abc3f6f6" -->
   The index is `(status, id)`. Which query can it answer by reading only about 21 entries?

   - [x] `WHERE status = 'pending' AND id > 0 ORDER BY id LIMIT 21`
   - [ ] `ORDER BY created_at, id LIMIT 21`
   - [ ] `WHERE created_at > now() - interval '1 hour' ORDER BY id LIMIT 21`
   - [ ] `ORDER BY status, created_at LIMIT 21`

   <details><summary>Answer</summary>

   The first: `status =` jumps to one section of the index, and inside it the entries are already in `id` order. The others don't match the index's order — `created_at` isn't in it at all, and a section of `(status, id)` is ordered by `id`, not by the clock.

   </details>

4. <!-- q: open id="27eadd32" -->
   Why does a plan with `Sort` under `Limit` have to read every matching row, even though it only returns 21?

   <details><summary>Answer</summary>

   A Sort can't know which rows come first until it has seen them all: the very last row it reads might be the oldest. Only an index that already holds the rows in order lets Postgres stop after 21.

   </details>

5. <!-- q: gap id="e6f0a893" answers="bottom|the bottom" -->
   You read a query plan from the ___ up, because the innermost step runs first and passes its rows to the step above.

   <details><summary>Answer</summary>

   From the bottom up.

   </details>

6. <!-- q: open id="ff11be73" -->
   How can you see a plan with a new index, on your own laptop, without keeping the index?

   <details><summary>Answer</summary>

   Wrap it in a transaction: `BEGIN; CREATE INDEX ...; EXPLAIN ANALYZE ...; ROLLBACK;`. In Postgres, creating an index is transactional, so the rollback removes it. (It locks the table while it runs, so only do this locally.)

   </details>

## Practice
<!-- bite: dc2b2601-20bf-4533-9d7d-8aa480ef1a66 -->

1. Seed the orders, then read the plan of the kitchen's first page, and of its second page using a cursor from the first (`AND id > 20`-style, after the first page's last id).
2. Try the plan without `orders_status_id_idx` inside `BEGIN ... ROLLBACK`.
3. Read the plan for the any-status page (`ORDER BY id LIMIT 21`, no `status`). Which index does it use, and why does it not need a new one?
4. Read the plan for the menu's search, `SELECT * FROM dishes WHERE name ILIKE '%egusi%'`. Which index could it use, and does it? Write down why you think it does or doesn't.

**Done when** you can show three plans, the pending page with its index, the pending page without it, and the by-the-clock question with the new index, and point to the line in each that decides how many rows were read.

## Before moving on
<!-- bite: d53c58e9-2371-4858-b4c8-6c85c80534a3 -->

Mama Put's kitchen queries are no longer fast on trust: the pending page reads 21 rows of 500,000, and "by the clock" needs a `(created_at, id)` index, tried and shown to work.

But that index only existed inside a rolled-back transaction. Creating it on the real table locks it, and a lunch-time order can't wait while Postgres reads half a million rows. And [[backend/frameworks/axum/03-designing-the-api-properly/019-listing-1|Listing 1]]'s trigram index, added for search on trust, looked suspiciously unused on a 50-dish menu.

**Next:** [[backend/frameworks/axum/03-designing-the-api-properly/024-indexes-and-query-plans-2|Indexes and Query Plans 2: Live Tables, Unused Indexes and Search]]. Adding an index without stopping orders, removing one nobody uses, and when search needs one.

## Related
<!-- bite: 29bea5f6-7116-4594-a021-5215893bdd68 -->

- [[backend/05-database-internals/05-query-plans-1/index|Query Plans 1]]: plan nodes and costs, in any framework
- [[backend/05-database-internals/02-indexes-2/index|Indexes 2]]: the kitchen query three ways, and the rule for column order
- [[backend/frameworks/axum/03-designing-the-api-properly/022-listing-4|Previous: Pagination, Filtering, Searching, Sorting and Field Selection 3]]

## About this lesson
<!-- bite: ceed8dde-1da9-4afe-9229-074957a7049b -->

- **Not run yet:** written on 2026-12-12 from the Express version, in Rust's shape (Axum's kitchen sorts by `id`, its index is `(status, id)`, and the primary key already answers "any status, by id"), without running the code.
- **Level:** Intermediate → Advanced. Lesson 23, part 1 of 2 on indexes and query plans, in [[backend/frameworks/axum/index|Axum]]. Written against PostgreSQL 18. Covers seeding 500,000 local orders, `ANALYZE` and statistics, `EXPLAIN ANALYZE` with costs and timings off, reading plans from the bottom up, Seq Scan, Index Scan, Sort and Limit, trying an index inside `BEGIN ... ROLLBACK`, the rule for column order, and a routine for a slow endpoint.
- **Written:** planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10; this is part 1 of 2.
