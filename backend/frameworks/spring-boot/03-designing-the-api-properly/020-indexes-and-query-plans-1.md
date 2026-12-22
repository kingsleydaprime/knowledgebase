---
id: 0026d7eb-113b-49d0-86cf-f47b1da64bb7
---

# Indexes and Query Plans 1: Reading Mama Put's Plans

**A query plan is Postgres's step-by-step recipe for answering one query: which table to read, whether to use an index, how to sort, when to stop.**

## Before you start
<!-- bite: 8566bcd7-f055-4f2e-88be-7164bce784bc -->

You should have the kitchen's cursor pages and the index from [[backend/frameworks/spring-boot/03-designing-the-api-properly/019-listing-2|Pagination, Filtering, Searching, Sorting and Field Selection 2]], and Postgres running in Docker from [[backend/frameworks/spring-boot/02-the-core-backend/012-data-with-postgres-1|Data with PostgreSQL 1]].

After this lesson you will be able to:

1. Fill a local database with half a million orders to test against.
2. Ask Postgres for a query's plan with `EXPLAIN (ANALYZE, BUFFERS)`, and read it from the bottom up.
3. Tell a plan that uses an index from one that reads the whole table, and try an index safely before keeping it.

## What a query plan is
<!-- bite: e5ca1d1e-e21d-4909-8a51-e9b7cbd3bac3 -->

Pagination, Filtering, Searching, Sorting and Field Selection 2 added an index and said it keeps the kitchen fast at 500,000 orders. But Mama Put has 40 orders, so nobody has seen it work. How do you know a query uses an index, and what does Postgres do when there is not one? Postgres works out several possible plans, guesses the cost of each from statistics about your data, and runs the cheapest. `EXPLAIN` shows the plan it chose; `EXPLAIN ANALYZE` runs it and shows what really happened.

This is part 1 of 2. Here we seed a big kitchen, read the plans for the kitchen's two pages, and find one that reads every order to show 20. Part 2 fixes it on a live table, counts what every index costs, and decides about search.

## Where we stopped
<!-- bite: b4d3924c-be2d-4e0b-bae4-791916381552 -->

Pagination, Filtering, Searching, Sorting and Field Selection 2 gave the kitchen cursor pages, `WHERE status = :status AND (created_at, id) > (:afterT, :afterId) ORDER BY created_at ASC, id ASC LIMIT :limitPlusOne`, and Flyway `V003`'s index `orders_status_created_id_idx (status, created_at, id)` to match. Both were added on trust — the development database holds a handful of orders, where every plan is fast.

## Think of it like this
<!-- bite: 4bce1d9e-b964-4cdb-bc4a-484a9cf9e27b -->

Mama's order book has a tab for each status: pending, ready, collected. Inside each tab, the slips are in time order. When the cook asks for "the next 20 pending orders", the new waiter opens the pending tab and reads off the first 20. Done.

Now the cook asks for "the next 20 orders, any status, oldest first". The tabs do not help: the oldest order could be under any of them. The waiter has to take every slip out of every tab, lay them all on the table in time order, and then read off 20.

The query plan is the waiter telling you, before he starts, which of those two he is about to do.

**Where the picture stops working.** The waiter knows the book. Postgres only *guesses* how many slips are behind each tab, from statistics it collects now and then. When the guess is far off, it can pick the wrong way. That is why `EXPLAIN ANALYZE` shows the guess and the truth side by side.

## Terms used in this lesson
<!-- bite: e6525011-0756-407e-ae04-a04664d818d5 -->

1. **Query plan**: This is the tree of steps Postgres chose to answer a query.
2. **`EXPLAIN`** and **`EXPLAIN ANALYZE`**: `EXPLAIN` prints the plan without running the query. `EXPLAIN ANALYZE` runs it and adds what actually happened: real row counts and times.
3. **Buffers**: These are the table and index pages the plan actually touched, split into `shared hit` (already in memory) and `shared read` (fetched from disk). On a warm local database most reads are hits; the *count* is the signal, not the split.
4. **Seq Scan**: This is a step that reads every row of a table, in whatever order they are stored.
5. **Index Scan**: This is a step that walks an index to find just the rows it needs, already in the index's order.
6. **Sort** and **Limit**: A Sort puts rows in order; a Limit stops after N rows. A Sort has to see all its input before it can give the first row out.
7. **Statistics**: These are Postgres's notes about each column (how many rows, the common values, how spread out they are), gathered by `ANALYZE`. The planner's guesses come from them.

## Step 1: a big kitchen to test with
<!-- bite: 1b63e729-775f-4f04-bd29-1be58ad7f839 -->

A plan on 40 orders tells you nothing: every plan is fast. To see what the kitchen will do in a year, give your **local** database a year of orders. `scripts/seed-orders.sql` at the project root (beside `seed.sql` from Data with PostgreSQL 1):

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
docker exec -i mama-put-db psql -U postgres -d mama_put < scripts/seed-orders.sql
```

Reading it:

1. **`generate_series(1, 500000)`** makes the numbers 1 to 500,000, one row each, and each becomes an order.
2. **`g % 1000`** picks the status: 1 in every 1,000 is pending, 1 is ready, the rest are collected. So exactly **500** orders are pending and 500 ready, like a real kitchen, where almost everything is long finished.
3. **`g * 30` seconds ago** spreads the orders over about 174 days, one every 30 seconds.
4. **`ANALYZE orders`** refreshes the statistics, so the planner knows the table now has 500,000 rows. Without it, the planner could still be guessing from when there were 40.

500 pending orders is far over the 30-plate kitchen limit from [[backend/frameworks/spring-boot/02-the-core-backend/017-transactions-and-isolation-2|Transactions and Isolation 2]], so while the seed is in, the app will answer every new order with `kitchen-full`. That is fine: this database is for reading plans. When you have finished both parts of this lesson, `TRUNCATE orders;` empties it again (your local test orders go too).

## Step 2: the kitchen's plan
<!-- bite: 5b55eef4-b307-4372-955f-76dfe6251a9a -->

Open `psql` (`docker exec -it mama-put-db psql -U postgres -d mama_put`) and ask for the plan of the kitchen's first page — the same statement `PgOrdersRepository.listOldestFirst` sends, with the bookmark binds left at their first-page values (no cursor yet):

```sql
SET max_parallel_workers_per_gather = 0;   -- one worker, so the plans stay simple to read

EXPLAIN (ANALYZE, BUFFERS)
SELECT id, dish_id, quantity, total_naira, status, created_at FROM orders
 WHERE status = 'pending'
 ORDER BY created_at, id
 LIMIT 21;
```

`ANALYZE` runs the query and reports the truth beside the plan; `BUFFERS` adds how many pages each step touched. If the cost guesses and timings clutter your reading, `EXPLAIN (ANALYZE, BUFFERS, COSTS OFF, TIMING OFF, SUMMARY OFF)` hides them and keeps the shape and the real row counts — that is the form this lesson quotes from here on. You should see (shape and row counts; buffer counts from the author's machine):

```text
Limit (actual rows=21 loops=1)
  Buffers: shared hit=24
  ->  Index Scan using orders_status_created_id_idx on orders (actual rows=21 loops=1)
        Index Cond: (status = 'pending'::text)
        Buffers: shared hit=24
```

**Read a plan from the bottom up**, because the innermost step runs first and hands its rows to the one above:

1. **`Index Scan using orders_status_created_id_idx`**: Postgres walks the index to the start of the `pending` entries. They are already in `created_at, id` order inside the index, so no sorting is needed.
2. **`actual rows=21`**: it read 21 index entries and 21 rows. Not 500, not 500,000.
3. **`Limit`**: takes those 21 and stops.

That is the waiter opening the pending tab. Pagination, Filtering, Searching, Sorting and Field Selection 2's index works. (The second page, with the bookmark binds filled from page 1's last order, takes the same plan with an extra `Index Cond` on the pair — the Practice has you read it.)

Now drop the `COSTS OFF` and `TIMING OFF` and run it again. Each line gains two brackets: `(cost=0.42..12.30 rows=21 width=…)` is the planner's guess, `(actual time=0.02..0.05 rows=21 loops=1)` is what happened. Your numbers will differ. When the guessed `rows` and the actual `rows` are far apart, the statistics are wrong, and that is the first thing to fix.

## Step 3: trying a plan without the index
<!-- bite: ed5c7307-e34d-481c-847c-1e856b0f01dc -->

What would the kitchen do without the index? You can find out without breaking anything, because in Postgres, even dropping an index happens inside a transaction:

```sql
BEGIN;
DROP INDEX orders_status_created_id_idx;
EXPLAIN (ANALYZE, BUFFERS, COSTS OFF, TIMING OFF, SUMMARY OFF)
SELECT id, dish_id, quantity, total_naira, status, created_at FROM orders
 WHERE status = 'pending' ORDER BY created_at, id LIMIT 21;
ROLLBACK;                                   -- the index is back, as if nothing happened
```

```text
Limit (actual rows=21 loops=1)
  Buffers: shared hit=4679
  ->  Sort (actual rows=21 loops=1)
        Sort Key: created_at, id
        Sort Method: top-N heapsort  Memory: 28kB
        Buffers: shared hit=4679
        ->  Seq Scan on orders (actual rows=500 loops=1)
              Filter: (status = 'pending'::text)
              Rows Removed by Filter: 499500
              Buffers: shared hit=4673
```

From the bottom:

1. **`Seq Scan on orders`** read every one of the 500,000 rows, kept the 500 pending ones, and threw away **499,500** (`Rows Removed by Filter`).
2. **`Sort`** had to receive all 500 before it could know which was oldest. (`top-N heapsort` means it only kept the best 21 as it went, which is cheaper than sorting all 500, but it still had to see them all.)
3. **`Limit`** took 21.

Same answer, but every lunch-time refresh of the kitchen screen reads the whole table — on the author's scratch run, 4,679 buffer hits against the indexed plan's 24. Use this `BEGIN ... ROLLBACK` trick only on your own laptop: dropping an index locks the table, and on a real database every order would wait while you looked.

## Seeing the kitchen's two plans
<!-- bite: 2fca5562-ed50-4891-9b41-44b457b0594b -->

The kitchen's first page with Listing 2's index, and without it.

![The kitchen pending page over 500,000 orders: with the index an Index Scan reads 21 entries from the start of the pending section and no sort is needed, while without it a Seq Scan reads all 500,000 rows, throws away 499,500, and a Sort waits for all 500 pending ones before the Limit takes 21.](../../../images/sb4-kitchen-plan.svg)

## Step 4: the page the index cannot help
<!-- bite: 4c08b2c4-2337-45be-821e-07d2bc56f0ae -->

The kitchen screen has a second view: "everything, oldest first", for the end-of-day check. That is the same route with no `status`, so the query is:

```sql
EXPLAIN (ANALYZE, BUFFERS, COSTS OFF, TIMING OFF, SUMMARY OFF)
SELECT id, dish_id, quantity, total_naira, status, created_at FROM orders
 ORDER BY created_at, id LIMIT 21;
```

```text
Limit (actual rows=21 loops=1)
  ->  Sort (actual rows=21 loops=1)
        Sort Key: created_at, id
        ->  Seq Scan on orders (actual rows=500000 loops=1)
```

Every row, every time. Why cannot `(status, created_at, id)` help? An index is sorted by its **first** column, then by the second *within* each value of the first. The entries go: all `collected` in time order, then all `pending` in time order, then all `ready` in time order. The oldest order overall could be in any of the three sections. To read "oldest first, any status", Postgres would have to merge three lists, and for this plan it chose to read the table and sort instead.

That is the rule for column order:

1. **Columns you filter with `=` go first.** `status = 'pending'` jumps to one section.
2. **Then the columns you sort or range over.** Inside that section, `created_at, id` are already in order.
3. **A query that skips the first column usually cannot use the index for order.**

So "everything, oldest first" needs its own index, starting with `created_at`. Try it the safe way first:

```sql
BEGIN;
CREATE INDEX orders_created_id_idx ON orders (created_at, id);
EXPLAIN (ANALYZE, BUFFERS, COSTS OFF, TIMING OFF, SUMMARY OFF)
SELECT id, dish_id, quantity, total_naira, status, created_at FROM orders
 ORDER BY created_at, id LIMIT 21;
ROLLBACK;
```

```text
Limit (actual rows=21 loops=1)
  ->  Index Scan using orders_created_id_idx on orders (actual rows=21 loops=1)
```

21 rows instead of 500,000. That is the index to keep. Adding it to the real table, safely, while orders keep arriving, is part 2's first job — and part 2 settles *how* it ships through Flyway, which is not the way the sibling subjects' hand-written runners ship theirs.

## Seeing why the first column matters
<!-- bite: bd63aaf2-d35e-4866-8aef-b94f68a4d1e4 -->

Where the kitchen's two queries land in each index.

![The (status, created_at, id) index holds three sections (collected, pending, ready), each in time order, so the pending page reads 21 entries from one section while the any-status page would need the oldest of all three sections merged and instead reads all 500,000 rows and sorts, whereas a (created_at, id) index is one time-ordered list.](../../../images/sb4-index-sections.svg)

## Step 5: a routine for a slow endpoint
<!-- bite: 886d94cc-ff4d-46d5-8473-82a63d9ca2d1 -->

When a Mama Put route gets slow, the same five steps find out why:

1. **Find the query.** The route's `Pg*Repository` code shows the SQL with its named binds; Observability 3 will show which queries are slow in production. Get its real parameters, too: `status = 'pending'` and "any status" gave very different plans.
2. **`EXPLAIN ANALYZE` it** on a database with realistic data, like the seeded one. For an `INSERT`, `UPDATE` or `DELETE`, wrap it in `BEGIN ... ROLLBACK`, because `ANALYZE` really runs it.
3. **Read it from the bottom.** Look for a `Seq Scan` on a big table, a large `Rows Removed by Filter`, a `Sort` over many rows, and guessed rows far from actual rows.
4. **Fix the cause.** An index whose columns match the query, fresh statistics (`ANALYZE`), or a query rewritten to use an index that exists.
5. **Read the plan again**, and only then keep the change. Part 2 adds one more instrument to this routine: `pg_stat_user_indexes`, which counts how often each index is actually used, so keep-or-drop verdicts come from counting rather than taste.

## The Java in this lesson
<!-- bite: 41fa62d1-c5d0-483d-911d-8ce0012ad884 -->

No new Java this time. Everything here happens in `psql`, before a single line of the app changes, which is how index work should start.

1. **`docker exec -i ... psql ... < file.sql`**: `-i` keeps the input open, so the `<` can feed the SQL file into `psql` inside the container.
2. **`EXPLAIN (ANALYZE, BUFFERS)`**: The options in brackets are a list; each one can be on or off. `ANALYZE` alone means `ANALYZE ON`.

## Your project so far
<!-- bite: 0db27178-39de-4dc5-ad5f-467e39c3bc7c -->

```text
mama-put/
└── scripts/
    └── seed-orders.sql           ← NEW: 500,000 local test orders (500 pending), then ANALYZE
```

Only the new file is shown. Nothing in the app has changed yet: this lesson only looked.

## Common mistakes
<!-- bite: 50b1e9d3-0c97-4237-b16d-d9721d41781b -->

1. **Reading plans on tiny data.** At 40 rows every plan is fast. Seed realistic numbers first.
2. **Forgetting `ANALYZE` after loading data.** The planner keeps guessing from the old statistics.
3. **Reading a plan from the top.** The top line is the last step. Start at the bottom.
4. **Running `EXPLAIN ANALYZE` on a write without `BEGIN ... ROLLBACK`.** It really runs. The rows really change.
5. **Putting the sort column before the filter column in an index.** `(created_at, status)` cannot jump to one status. Equality columns first.
6. **Trying `DROP INDEX` or `CREATE INDEX` in a transaction on a real database.** It locks the table while you look. Only on your laptop.

## Check your understanding
<!-- bite: 8b576da9-8d35-48b8-b040-def4fc1fdd81 -->

Try each one before you open the answer.

1. <!-- q: open id="2f165ae6151b" -->
   Why did the seed script end with `ANALYZE orders`?

   <details><summary>Answer</summary>

   So Postgres refreshes its statistics and knows the table now holds 500,000 rows, 500 of them pending. The planner picks plans from those statistics; without fresh ones it could still be planning for 40 rows.

   </details>

2. <!-- q: mcq id="bc9be9096083" -->
   A plan's bottom line is `Seq Scan on orders (actual rows=500 loops=1)` with `Rows Removed by Filter: 499500`. What happened?

   - [x] Postgres read all 500,000 rows and kept 500
   - [ ] Postgres read 500 rows from an index
   - [ ] The query returned 499,500 rows
   - [ ] Postgres skipped 499,500 rows using statistics

   <details><summary>Answer</summary>

   A Seq Scan reads every row. 500 matched the filter and went on to the next step; 499,500 were read and thrown away.

   </details>

3. <!-- q: mcq id="026e6ac95840" -->
   The index is `(status, created_at, id)`. Which query can it answer by reading only about 21 entries?

   - [x] `WHERE status = 'pending' ORDER BY created_at, id LIMIT 21`
   - [ ] `ORDER BY created_at, id LIMIT 21`
   - [ ] `WHERE created_at > now() - interval '1 hour' ORDER BY status LIMIT 21`
   - [ ] `ORDER BY id DESC LIMIT 21`

   <details><summary>Answer</summary>

   The first: `status =` jumps to one section of the index, and inside it the entries are already in `created_at, id` order. The others do not fix the first column, so the index's order does not match what they ask for.

   </details>

4. <!-- q: open id="965eb318f9c7" -->
   Why does a plan with `Sort` under `Limit` have to read every matching row, even though it only returns 21?

   <details><summary>Answer</summary>

   A Sort cannot know which rows come first until it has seen them all: the very last row it reads might be the oldest. Only an index that already holds the rows in order lets Postgres stop after 21.

   </details>

5. <!-- q: gap id="1b0b6cb94ea9" answers="bottom|the bottom" -->
   You read a query plan from the ___ up, because the innermost step runs first and passes its rows to the step above.

   <details><summary>Answer</summary>

   From the bottom up.

   </details>

6. <!-- q: open id="4c22543ad4af" -->
   How can you see a plan with a new index, on your own laptop, without keeping the index?

   <details><summary>Answer</summary>

   Wrap it in a transaction: `BEGIN; CREATE INDEX ...; EXPLAIN ANALYZE ...; ROLLBACK;`. In Postgres, creating an index is transactional, so the rollback removes it. (It locks the table while it runs, so only do this locally.)

   </details>

## Practice
<!-- bite: 92835f32-f963-4ef1-a712-1a1c74a83dbc -->

1. Seed the orders, then read the plan of the kitchen's first page, and of its second page using a bookmark from the first (the `(created_at, id) > (:afterT, :afterId)` binds filled from page 1's last order).
2. Try the plan without `orders_status_created_id_idx` inside `BEGIN ... ROLLBACK`.
3. Read the plan for `GET /orders` with no status, then try `orders_created_id_idx` the same safe way.
4. Read the plan for the menu's price filter, `SELECT ... FROM dishes WHERE price_naira <= 2000`. Does it use an index? (It has none — `dishes_price_idx` was this subject's road not taken.) Write down why you think the planner reads the whole 3-row table.

**Done when** you can show three plans — the pending page with its index, the pending page without it, and the any-status page with the new index — and point to the line in each that decides how many rows were read.

## Before moving on
<!-- bite: 31a15eb0-9580-4190-8af9-f76fb1575aa4 -->

Mama Put's kitchen queries are no longer fast on trust: the pending page reads 21 rows of 500,000, and the "everything" page needs a `(created_at, id)` index, tried and shown to work.

But that index only existed inside a rolled-back transaction. Creating it on the real table locks it, and a lunch-time order cannot wait while Postgres reads half a million rows. And nobody has yet counted what the indexes Mama Put already ships actually earn.

**Next:** [[backend/frameworks/spring-boot/03-designing-the-api-properly/021-indexes-and-query-plans-2|Indexes and Query Plans 2: Live Tables, Unused Indexes and Search]]. Adding an index without stopping orders, removing one nobody uses, and when search needs one.

## Related
<!-- bite: 17c92073-2b2b-4de3-9fbc-45e7ea9a9cc9 -->

- [[backend/05-database-internals/05-query-plans-1/index|Query Plans 1]]: plan nodes and costs, in any framework
- [[backend/05-database-internals/02-indexes-2/index|Indexes 2]]: the kitchen query three ways, and the rule for column order
- [[backend/frameworks/spring-boot/03-designing-the-api-properly/019-listing-2|Previous: Pagination, Filtering, Searching, Sorting and Field Selection 2]]

## About this lesson
<!-- bite: de937604-c419-4024-8985-aab55f6c5830 -->

- **Not run yet:** Planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10, so every framework builds Mama Put in the same order. The Express version is [[backend/frameworks/express/03-designing-the-api-properly/019-indexes-and-query-plans-1|Indexes and Query Plans 1: Reading Mama Put's Plans]]. Written from that lesson in Spring idiom (the seeded queries are this subject's named-bind statements with their binds shown, `EXPLAIN (ANALYZE, BUFFERS)` reading added), and not run as a whole. The seed, the plans and the buffer counts quoted were exercised on the labelled scratch `postgres:16-alpine` while writing (500 pending of 500,000; the indexed pending page reading 21 rows in 24 buffer hits against the unindexed page's 4,679; the any-status page flipping from a 500,000-row scan and sort to a 21-row index scan inside `BEGIN ... ROLLBACK`) — scratch numbers are labelled wherever they appear, the lessons pin `postgres:17`, and the plans on the pinned image are on this batch's live-check list.
- **Level:** Intermediate to Advanced. Lesson 20, part 1 of 2 on indexes and query plans, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers seeding 500,000 local orders, `ANALYZE` and statistics, `EXPLAIN (ANALYZE, BUFFERS)` read from the bottom up, Seq Scan, Index Scan, Sort and Limit, trying an index inside `BEGIN ... ROLLBACK`, the rule for column order, and a routine for a slow endpoint.
