---
id: 90b79cb3-6747-4bd9-a50f-f4addb2b04d4
---

# Indexes and Query Plans 2: Live Tables, Unused Indexes and Search

**Changing a live table means changing its structure (adding an index, a column, a constraint) while the app keeps reading and writing it.**

## Before you start
<!-- bite: a75769a1-7bcb-49a4-9731-efb72a2587e8 -->

You should have the seeded orders and the `orders_created_id_idx` you tried in [[backend/frameworks/axum/03-designing-the-api-properly/023-indexes-and-query-plans-1|Indexes and Query Plans 1]], and [[backend/frameworks/axum/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1]]'s migrations, run with `sqlx migrate run`.

After this lesson you will be able to:

1. Add and drop an index on a live table with `CONCURRENTLY`, through sqlx migrations.
2. Count what each index costs, and find indexes nobody uses.
3. Decide whether a search needs an index, and what kind.

## What changing a live table means
<!-- bite: 2b5472c9-a500-480a-83fb-69828fe302af -->

Part 1 found the index the kitchen needs, and tried it inside a rolled-back transaction. Now it has to go on the real orders table, at lunchtime, with orders arriving every few seconds. So how do you add an index without making every new order wait? **Most such changes take a lock on the table, and while a change holds a lock, every query that needs a conflicting lock waits in line behind it.** On your laptop that's a pause you don't notice. On a busy table it's every customer's order hanging until the change finishes.

This is part 2 of 2. We add the kitchen's index without blocking orders, remove an index that only costs, and decide about search.

## Where we stopped
<!-- bite: 33704d69-7afb-4302-8480-70009b9208bd -->

Part 1 showed that "by the clock" reads all 500,000 orders, and that `(created_at, id)` brings it down to 21. It also left a question about `dishes_name_trgm_idx`, the menu search index [[backend/frameworks/axum/03-designing-the-api-properly/019-listing-1|Listing 1]] added on trust: the plan for a search didn't use it.

## Think of it like this
<!-- bite: f8370224-959c-4d35-98e9-84633f920dc0 -->

Mama wants a new tab in the order book, "all orders by time". The quick way: take the book away from the counter for ten minutes, rewrite it, bring it back. Fast, but nobody can write an order for ten minutes.

The careful way: leave the book on the counter. Copy the slips into the new tab one by one while waiters keep writing. Then go back over the slips written while you were copying, and add those too. It takes longer, but the counter never closes.

That's `CREATE INDEX` against `CREATE INDEX CONCURRENTLY`.

**Where the picture stops working.** If Mama's careful copy goes wrong halfway, she can see the half-written tab and tear it out. If a concurrent index build fails, Postgres leaves the half-built index in place, marked invalid. It won't be used, but it's still there, and it still has to be removed by hand.

## Terms used in this lesson
<!-- bite: 6abc566e-c879-48ca-919e-e11caee110ac -->

1. **Lock**: This is Postgres's way of stopping two things from changing the same table or row at once. A plain `CREATE INDEX` locks the table against writes until it finishes.
2. **`CONCURRENTLY`**: This makes `CREATE INDEX` or `DROP INDEX` work without blocking writes. It's slower, and it can't run inside a transaction.
3. **Invalid index**: This is an index left behind by a failed concurrent build. Postgres keeps it up to date but never uses it.
4. **Trigram**: This is a group of three characters in a row. A trigram index lets Postgres search for text that appears anywhere in a value.

## Step 1: why the plain way blocks orders
<!-- bite: 911c2a0e-bf4d-4e53-986a-d579f74648a3 -->

A plain `CREATE INDEX orders_created_id_idx ON orders (created_at, id)` reads all 500,000 rows and builds the index. While it runs, it holds a lock that lets other queries **read** the table but not **write** it. Every `INSERT INTO orders` waits. On the seeded table that might be a second or two; on a real table of millions it's minutes, and every customer who taps "order" in that time sees a spinner, then a timeout.

`CREATE INDEX CONCURRENTLY` builds the index while writes carry on:

1. It reads the table once and builds the index from what it finds.
2. It reads again for the rows written during the first pass, and adds them.
3. It waits for any transaction that started before it to finish, then marks the index ready.

Two costs come with it. It's slower, because it reads the table twice and waits for old transactions (one forgotten open transaction in a `psql` window will hold it up). And **it can't run inside a transaction**, because it has to commit between its steps. That's a problem for sqlx's migration runner, which wraps every file in a transaction — except one that says it mustn't.

## Seeing the two ways to add an index
<!-- bite: c2e76808-ac11-4a43-ae3f-5ccc64f2e93c -->

The same index added at lunchtime, with orders arriving, the plain way and the concurrent way.

![A plain CREATE INDEX locks the orders table against writes for the whole build, so three orders placed during it wait until it finishes; CREATE INDEX CONCURRENTLY reads the table, reads again for the rows written meanwhile, waits for older transactions, and marks the index valid, while the same three orders go straight in](../../../images/ax-concurrently.svg)

## Step 2: a migration that says "no transaction"
<!-- bite: c9489357-7697-463e-b283-e239929c7e53 -->

sqlx runs each migration inside a transaction, so a file either lands completely or not at all. A file that must not run in a transaction says so with a marker comment at the very start of the file, and sqlx runs that one statement on its own, outside any transaction:

`migrations/0004_orders_created_index.sql`, the next number after [[backend/frameworks/axum/03-designing-the-api-properly/019-listing-1|Listing 1]]'s `0003_listing_indexes`:

```sql
-- no-transaction CREATE INDEX CONCURRENTLY orders_created_id_idx ON orders (created_at, id);
```

Then the usual command applies it:

```bash
sqlx migrate run
```

```text
Applied 4/migrate orders created index (312.4ms)
```

Two rules for those files:

1. **One statement per file.** Without a transaction, the statement is sent on its own; put a second statement after it and Postgres runs the batch inside one hidden transaction, and `CONCURRENTLY` refuses that too.
2. **If it fails, check for an invalid index before running it again.** The migration isn't recorded, so sqlx will try again, and `CREATE INDEX` will complain that the name already exists. Find leftovers with `SELECT indexrelid::regclass FROM pg_index WHERE NOT indisvalid;`, drop them with `DROP INDEX CONCURRENTLY`, then rerun.

No `IF NOT EXISTS`: if an invalid leftover has the same name, `IF NOT EXISTS` would quietly skip the build and keep the broken index. Better to fail loudly.

## Step 3: what every index costs
<!-- bite: 48a7dd94-2918-4517-94e4-41262753eb3d -->

An index isn't free. Every `INSERT INTO orders` now writes the row **and** an entry in every index on `orders`: the primary key, `orders_dish_id_idx` (Data with PostgreSQL 1), `orders_status_id_idx` ([[backend/frameworks/axum/03-designing-the-api-properly/019-listing-1|Listing 1]]) and now `orders_created_id_idx`. That's five writes for one order. Updates cost too: when the kitchen marks an order ready, Postgres writes a new version of the row, and the index that includes `status` gets a new entry (and if the new version doesn't fit on the same page, every index does). And every index takes disk space and memory that the table's own pages could use.

So an index has to earn its place by being used. Postgres counts every time each index is used:

```sql
SELECT relname AS table_name, indexrelname AS index_name, idx_scan AS times_used
  FROM pg_stat_user_indexes
 ORDER BY idx_scan;
```

Run the app for a while (browse the menu, search it, page the kitchen), then look. You should find `dishes_name_trgm_idx` with `times_used = 0`. Why? The `dishes` table has about 50 rows, which fit in one or two 8 KB pages. Reading the whole table is one page read; using the index means reading the index's page *and* then the table's page. The planner is right to skip it, every time. On a table this small, the index is pure cost — and unlike the orders indexes, it's one that earned nothing.

## Step 4: removing an index safely
<!-- bite: 810f42b5-c69e-4ba1-9f6a-89794e7f2cb8 -->

Before dropping an index that looks unused, three checks:

1. **Has it been counted for long enough?** The numbers restart when the statistics are reset, and each server keeps its own. Look over at least a full week of normal traffic.
2. **Does it enforce a rule?** A primary key or `UNIQUE` index stops bad data even if no query ever reads it. Never drop those for being "unused".
3. **Will the table grow?** Mama's menu won't reach thousands of dishes. If it did, the planner would start using the index, and you'd add it back.

`dishes_name_trgm_idx` passes all three. `migrations/0005_drop_dishes_name_trgm_index.sql`:

```sql
-- no-transaction DROP INDEX CONCURRENTLY dishes_name_trgm_idx;
```

`DROP INDEX CONCURRENTLY` waits for queries using the index to finish instead of locking the table. On a 50-row table the plain `DROP` would be instant too, but writing it the careful way every time means you don't have to stop and think which tables are big. (The `pg_trgm` extension stays installed; dropping the index doesn't remove it, and it costs nothing while unused.)

## Seeing what an index costs
<!-- bite: a4e0ed90-ed24-4b61-bf43-dd59d880a420 -->

One order written to a table with four indexes, and the one index the planner never uses.

![Placing one order writes the row to the orders table and one entry to each of its four indexes, the primary key, dish_id, (status, id) and (created_at, id): five writes; on the 50-dish menu, dishes_name_trgm_idx has been used 0 times, because reading the menu table beats reading the index and then the table](../../../images/ax-index-cost.svg)

## Step 5: does search need an index?
<!-- bite: e010f4fe-1990-4fe3-a2ca-38f8e59ca70c -->

The menu's search is `name ILIKE '%egusi%'`. An ordinary B-tree index can't help a pattern that starts with `%`: the index is in alphabetical order, and "contains egusi" could be anywhere in the alphabet. On 50 dishes that doesn't matter, and `EXPLAIN` shows a `Seq Scan on dishes` reading one page. That's the right plan — and it's the plan we have now that the trigram index is dropped.

If Mama Put ever searched a big table (a catalogue of 100,000 products, or orders by customer name), the tool is a **trigram index**:

```sql
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE INDEX CONCURRENTLY dishes_name_trgm_idx ON dishes USING gin (name gin_trgm_ops);
```

(`USING gin` is the index type that stores sets of trigrams well; the trigram index [[backend/frameworks/axum/03-designing-the-api-properly/019-listing-1|Listing 1]] created used it too.)

It breaks every name into trigrams, overlapping groups of three characters. The word "egusi" in "Pounded yam and egusi" gives `"  e"`, `" eg"`, `"egu"`, `"gus"`, `"usi"`, `"si "` (`pg_trgm` adds two spaces before each word and one after). A search for `%egusi%` looks up the trigrams of the pattern, `egu`, `gus` and `usi`, finds the dishes that have all three, then **rechecks** each one against the real pattern, because a name could contain all three trigrams without containing "egusi" itself.

You can see it used without growing the table, on your laptop only (this recreates, inside a rolled-back transaction, the index step 4 just dropped for real):

```sql
BEGIN;
CREATE INDEX dishes_name_trgm_idx ON dishes USING gin (name gin_trgm_ops);
SET LOCAL enable_seqscan = off;                         -- "pretend reading the table is very expensive"
EXPLAIN (COSTS OFF) SELECT * FROM dishes WHERE name ILIKE '%egusi%';
ROLLBACK;
```

```text
Bitmap Heap Scan on dishes
  Recheck Cond: (name ~~* '%egusi%'::text)
  ->  Bitmap Index Scan on dishes_name_trgm_idx
        Index Cond: (name ~~* '%egusi%'::text)
```

`enable_seqscan = off` doesn't really forbid a Seq Scan; it makes it look very expensive, so you can check an index *can* be used. It's a testing switch, never a setting for the app. For Mama Put's 50 dishes, we don't keep the trigram index: part 1's rule says an index must earn its place, and this one wouldn't. When the menu is big enough that a Seq Scan hurts, adding it back is one `-- no-transaction` migration.

## Seeing a trigram search
<!-- bite: 928fca6b-a29c-43cb-8456-ed1a58d3fd4a -->

How `%egusi%` finds "Pounded yam and egusi" through trigrams.

![The pattern %egusi% gives the trigrams egu, gus and usi; the dish name "Pounded yam and egusi" gives, for the word egusi, the trigrams " e", "eg", egu, gus, usi and "si "; the index finds the names holding all three of the pattern's trigrams, and each candidate is rechecked against the real pattern before it's returned](../../../images/ax-trigram.svg)

## The Rust in this lesson
<!-- bite: 04a4f4e0-bc8f-44d0-a25d-46ac9b1b57aa -->

No new Rust either — but the runner is sqlx's, so its two rules are worth naming:

1. **`-- no-transaction` at the very start of the file**: sqlx checks the beginning of the migration text for the marker (with the statement following it on the same first line), and runs that file outside a transaction instead of wrapping it.
2. **One statement in such a file**: sent on its own, committed on its own. A second statement would put `CONCURRENTLY` back inside a hidden transaction.
3. **`SELECT indexrelid::regclass FROM pg_index WHERE NOT indisvalid;`**: how you find an invalid index a failed concurrent build left behind, before dropping it and rerunning.

## Your project so far
<!-- bite: 6d2831cf-2249-473c-a02f-929ebc0a1bcb -->

```text
mama-put/
├── migrations/
│   ├── 0004_orders_created_index.sql        ← NEW: -- no-transaction CREATE INDEX CONCURRENTLY (created_at, id)
│   └── 0005_drop_dishes_name_trgm_index.sql ← NEW: -- no-transaction DROP INDEX CONCURRENTLY, unused on 50 dishes
└── scripts/
    └── seed-orders.sql
```

Only the new files are shown.

## Common mistakes
<!-- bite: a4c5a460-003b-4160-8b0a-8aa717e3771d -->

1. **A plain `CREATE INDEX` on a busy table.** Every write waits for the whole build. Use `CONCURRENTLY`.
2. **`CONCURRENTLY` inside a transaction**, or in a file with other statements. Postgres refuses it. One statement, no `BEGIN` — say `-- no-transaction` and send it alone.
3. **Rerunning a failed concurrent build without looking.** It leaves an invalid index behind. Find it in `pg_index`, drop it, then rerun.
4. **Adding indexes "just in case".** Each one slows every write and takes memory. Add one when a plan shows it's needed.
5. **Dropping a "0 uses" index after one quiet afternoon**, or dropping a primary key or unique index because nothing reads it. Count for a week; keep the ones that enforce rules.
6. **Expecting a B-tree index to help `LIKE '%...%'`.** It can't. A trigram index can, when the table is big enough to need one.

## Check your understanding
<!-- bite: 88b6c71e-ae9d-4518-abe7-e1f72913f627 -->

Try each one before you open the answer.

1. <!-- q: open id="24331051" -->
   Why does a plain `CREATE INDEX` on `orders` at lunchtime make customers' orders hang?

   <details><summary>Answer</summary>

   It holds a lock that lets queries read the table but not write it, for the whole build. Every `INSERT INTO orders` waits until the index is finished, which on a big table can be minutes.

   </details>

2. <!-- q: mcq id="6bf0325d" -->
   Why does `0004_orders_created_index.sql` start with the `-- no-transaction` marker?

   - [x] `CREATE INDEX CONCURRENTLY` can't run inside a transaction, and sqlx wraps every other migration file in one
   - [ ] Indexes are never part of migrations
   - [ ] So the migration runs faster
   - [ ] So the index is built twice

   <details><summary>Answer</summary>

   A concurrent build commits between its steps, so Postgres refuses to run it inside a transaction. The marker tells sqlx to send that one statement on its own, outside the usual wrapping transaction.

   </details>

3. <!-- q: open id="f02b8751" -->
   A concurrent index build fails halfway. What does it leave behind, and what do you do before trying again?

   <details><summary>Answer</summary>

   An invalid index with that name, kept up to date but never used. Find it with `SELECT indexrelid::regclass FROM pg_index WHERE NOT indisvalid;`, drop it with `DROP INDEX CONCURRENTLY`, then run the migration again.

   </details>

4. <!-- q: gap id="d9ffb364" answers="5|five" -->
   `orders` has four indexes: the primary key, `dish_id`, `(status, id)` and `(created_at, id)`. Inserting one order makes ___ writes: the row, plus one entry per index.

   <details><summary>Answer</summary>

   5: the row itself and one entry in each of the four indexes.

   </details>

5. <!-- q: mcq id="e1d17caa" -->
   `dishes_name_trgm_idx` has been used 0 times in a week, on a 50-row table. Why does the planner skip it?

   - [x] The whole table fits in a page or two, so reading it is cheaper than reading the index and then the table
   - [ ] Trigram indexes only work on `text` columns longer than a page
   - [ ] The index is invalid
   - [ ] The planner never uses indexes for `ILIKE`

   <details><summary>Answer</summary>

   For a table this small, one read of the table beats a read of the index plus a read of the table. On a big table the same search would use the index.

   </details>

6. <!-- q: open id="cd631f1d" -->
   A trigram search for `%egusi%` finds dishes whose names hold the trigrams `egu`, `gus` and `usi`. Why must each match still be rechecked?

   <details><summary>Answer</summary>

   Holding all three trigrams doesn't prove the name contains "egusi" in one piece: they could appear in different words ("begun", "gust", "usin…"). The index narrows the list; the recheck against the real pattern decides.

   </details>

## Practice
<!-- bite: 2765b7e2-cfb4-4d0b-9bf1-b296c66b3064 -->

1. Write `0004` and `0005`, run `sqlx migrate run`, and check with `\d orders` and `\d dishes` that the right indexes are there and none is invalid.
2. While `0004` runs on the seeded table, insert orders straight into the table from a second `psql` (the app would answer `kitchen-full` while the seed is in): `INSERT INTO orders (dish_id, quantity, total_naira) VALUES (1, 1, 1500);` a few times. Watch them go straight in. Then do the same during a plain `CREATE INDEX` inside `BEGIN ... ROLLBACK`, and watch them wait.
3. Look at `pg_stat_user_indexes` after browsing the menu and the kitchen pages, and write down which indexes were used.
4. Try the trigram index inside `BEGIN ... ROLLBACK` with `enable_seqscan = off`, and read its plan.

**Done when** the migrations apply; the by-the-clock question shows an `Index Scan using orders_created_id_idx` in its plan; `dishes_name_trgm_idx` is gone; and inserts during the concurrent build didn't wait for it. Then `TRUNCATE orders;` to clear the seed.

## Before moving on
<!-- bite: 3195a592-52e4-4cb3-8228-c97302d978ca -->

Mama Put's indexes now match its real queries: the kitchen's pending page and the by-the-clock question read 21 rows each, an index that only cost is gone, and sqlx can change a live table without stopping orders.

Now Mama has a new problem, and it's a happy one. Paystack works in **kobo**, not naira, and the phone app team wants prices as `{ amount, currency }` so they can show "₦1,500.00" properly. That changes the shape of every dish in every response. But last month's app, still on thousands of customers' phones, expects `priceNaira`. Change it, and their app breaks. Don't change it, and the new app can't move forward. That's what API versioning is for.

**Next:** [[backend/frameworks/axum/03-designing-the-api-properly/025-versioning-1|Versioning 1]]. What counts as a breaking change, the ways to say which version you want, and one service shown two ways.

## Related
<!-- bite: 4e2019fe-5bc4-493e-bc9e-43251d683c77 -->

- [[backend/05-database-internals/13-migrations-on-a-live-table/index|Migrations on a Live Table]]: locks, the lock queue and `CONCURRENTLY`, in any framework
- [[backend/05-database-internals/02-indexes-2/index|Indexes 2]]: what every index costs, and finding unused ones
- [[backend/frameworks/axum/03-designing-the-api-properly/023-indexes-and-query-plans-1|Previous: Indexes and Query Plans 1]]

## About this lesson
<!-- bite: 9df29598-f903-46bc-9c55-3ebcad7d0abf -->

- **Not run yet:** written on 2026-12-12 from the Express version, in Rust's shape (sqlx's `-- no-transaction` marker instead of a homemade runner, and the trigram index dropped is Axum's own from Listing 1, since Axum never had Express's price index), without running the code.
- **Level:** Advanced. Lesson 24, part 2 of 2 on indexes and query plans, in [[backend/frameworks/axum/index|Axum]]. Written against PostgreSQL 18 and sqlx 0.9. Covers locks taken by `CREATE INDEX`, `CREATE INDEX CONCURRENTLY` and its costs, a `-- no-transaction` sqlx migration (one statement per file), invalid indexes after a failed build, what every index costs on writes, finding unused indexes with `pg_stat_user_indexes` and when not to drop them, `DROP INDEX CONCURRENTLY`, and trigram indexes for `ILIKE '%...%'` tried with `enable_seqscan = off`.
- **Written:** planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10; this is part 2 of 2.
