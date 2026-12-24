---
id: e744209a-84d6-43d8-9770-6a76a621c67c
---

# Indexes and Query Plans 2: Live Tables, Unused Indexes and Search

**Changing a live table means changing its structure (adding an index, a column, a constraint) while the app keeps reading and writing it.**

## Before you start
<!-- bite: 00496430-7101-436d-92aa-fb352fb2c834 -->

You should have the seeded orders and the `orders_created_id_idx` you tried in [[backend/frameworks/spring-boot/03-designing-the-api-properly/020-indexes-and-query-plans-1|Indexes and Query Plans 1]], and Flyway applying numbered migrations from [[backend/frameworks/spring-boot/02-the-core-backend/012-data-with-postgres-1|Data with PostgreSQL 1]].

After this lesson you will be able to:

1. Add an index on a live table without blocking orders, and let Flyway do it when the app starts.
2. Count what each index costs, and find indexes nobody uses.
3. Decide whether a search needs an index, and what kind.

## What changing a live table means
<!-- bite: 39f1e66b-1118-426d-9cdc-56ef00258bc6 -->

Part 1 found the index the kitchen needs, and tried it inside a rolled-back transaction. Now it has to go on the real orders table, at lunchtime, with orders arriving every few seconds. So how do you add an index without making every new order wait? Most such changes take a lock on the table, and while a change holds a lock, every query that needs a conflicting lock waits in line behind it. On your laptop that is a pause you do not notice. On a busy table it is every customer's order hanging until the change finishes.

This is part 2 of 2. We measure both ways of building the index, add it with Flyway, count how often each index is used, and decide about search.

## Where we stopped
<!-- bite: dca4ae51-32ec-4267-9ac9-b371bbca6ff1 -->

Part 1 showed that "everything, oldest first" reads all 500,000 orders, and that `(created_at, id)` brings it down to 21. The menu's price filter has no index at all. Should it?

## Think of it like this
<!-- bite: 6c0e2a5c-adc2-4dde-b0b2-f68943bc27df -->

Mama wants a new tab in the order book, "all orders by time". The quick way: take the book away from the counter for ten minutes, rewrite it, bring it back. Fast, but nobody can write an order for ten minutes.

The careful way: leave the book on the counter. Copy the slips into the new tab one by one while waiters keep writing. Then go back over the slips written while you were copying, and add those too. It takes longer, but the counter never closes.

That is `CREATE INDEX` against `CREATE INDEX CONCURRENTLY`.

**Where the picture stops working.** If Mama's careful copy goes wrong halfway, she can see the half-written tab and tear it out. If a concurrent index build fails, Postgres leaves the half-built index in place, marked invalid. It will not be used, but it is still there, and it still has to be removed by hand.

## Terms used in this lesson
<!-- bite: 29715b03-1376-42de-853f-9b16e7d1f5ae -->

1. **Lock**: This is Postgres's way of stopping two things from changing the same table or row at once. A plain `CREATE INDEX` locks the table against writes until it finishes.
2. **`CONCURRENTLY`**: This makes `CREATE INDEX` or `DROP INDEX` work without blocking writes. It is slower, and it cannot run inside a transaction.
3. **Invalid index**: This is an index left behind by a failed concurrent build. Postgres keeps it up to date but never uses it.
4. **Trigram**: This is a group of three characters in a row. A trigram index lets Postgres search for text that appears anywhere in a value.

## Step 1: why the plain way blocks orders
<!-- bite: 48c10f1d-d3fa-47bb-884e-9b6d2fa27474 -->

A plain `CREATE INDEX orders_created_id_idx ON orders (created_at, id)` reads all 500,000 rows and builds the index. While it runs, it holds a lock that lets other queries **read** the table but not **write** it. Every `INSERT INTO orders` waits. On our seeded table the build took between 162 and 198 ms, and an order sent during it waited up to 193 ms. That's nothing. But on a table with many millions of rows it can take minutes, and every customer who taps "order" in that time sees a spinner, then an error.

`CREATE INDEX CONCURRENTLY` builds the index while writes carry on:

1. It reads the table once and builds the index from what it finds.
2. It reads again for the rows written during the first pass, and adds them.
3. It waits for any transaction that started before it to finish, then marks the index ready.

Two costs come with it. It is slower, because it reads the table twice: between 246 and 327 ms on the same table. But no order waited more than 21 ms. (It also waits for old transactions, so one forgotten open transaction in a `psql` window will hold it up.) And **it cannot run inside a transaction**, because it has to commit between its steps. That matters in Step 2, because Flyway normally runs each migration inside a transaction.

## Seeing the two ways to add an index
<!-- bite: 93b4eb6e-e368-47cf-987b-c1d9e772ac46 -->

The same index added at lunchtime, with orders arriving, the plain way and the concurrent way.

![A plain CREATE INDEX locks the orders table against writes for the whole build so orders placed during it wait until it finishes, while CREATE INDEX CONCURRENTLY reads the table, reads again for the rows written meanwhile, waits for older transactions, and marks the index valid while the same orders go straight in.](../../../images/sb4-concurrently.svg)

## Step 2: adding the index with Flyway
<!-- bite: 4d73bc3f-ebd0-4b91-a1dc-be6bc1c5a6e9 -->

Flyway knows about this problem. When it finds `CONCURRENTLY` in a file, it runs that file without a transaction. So the migration is one line, alone in its own file, `src/main/resources/db/migration/V005__orders_created_index.sql`:

```sql
CREATE INDEX CONCURRENTLY orders_created_id_idx ON orders (created_at, id);
```

**But don't start the app yet.** With only this file, it hangs. The last thing in the log is this line, and nothing comes after it, not even an error:

```text
Migrating schema "public" to version "005 - orders created index" [non-transactional]
```

Here's why. While Flyway works, it holds a lock, so that two copies of the app can't run the same migrations at once. By default, it holds that lock inside an open transaction. And the concurrent build waits for every older transaction to finish (step 3 of the list above). So the build waits for Flyway, and Flyway waits for the build, forever.

One line in `application.properties` fixes it. Flyway still takes its lock, but no longer keeps a transaction open for it:

```properties
spring.flyway.postgresql.transactional-lock=false
```

Start the app now, and the log carries on:

```text
Successfully applied 5 migrations to schema "public", now at version v005
```

(It says how many files it ran. If your database already had the first four, it says 1.)

**If a concurrent build fails, clean up before you try again.** It leaves an invalid index with the same name, so a second try complains that the name exists. Find it and drop it:

```sql
SELECT indexrelid::regclass FROM pg_index WHERE NOT indisvalid;
DROP INDEX CONCURRENTLY orders_created_id_idx;
```

Don't write `IF NOT EXISTS` to get around that. It would see the broken index, skip the build, and leave you with an index that is never used.

## Step 3: what every index costs, and counting what earns
<!-- bite: e3941131-37e4-420a-bdac-7a79daa3205e -->

An index is not free. Every `INSERT INTO orders` now writes the row **and** an entry in every index on `orders`: the primary key, `orders_dish_id_idx` (V002), `orders_status_created_id_idx` (V004) and now `orders_created_id_idx` (V005). That is five writes for one order. Updates cost too: when the kitchen marks an order ready, Postgres writes a new version of the row, and the index that includes `status` gets a new entry. And every index takes disk space and memory that the table's own pages could use.

So an index has to earn its place by being used. Postgres counts every time each index is used:

```sql
SELECT relname AS table_name, indexrelname AS index_name, idx_scan AS times_used
  FROM pg_stat_user_indexes
 ORDER BY idx_scan;
```

Two warnings before you trust the numbers. First, look at a full week of normal traffic before you judge. (`pg_stat_reset()` sets every count back to 0.) Second, the counts arrive a moment later than the queries. `SELECT pg_stat_force_next_flush();` makes Postgres write them down at once. We reset the counts, asked for the pending page three times, and the status index read exactly **3**.

## Step 4: keep or drop?
<!-- bite: c4f3e7c9-271f-4882-8292-b20d5d85a6ae -->

Before dropping (or keeping) any index, three checks:

1. **Has it been counted for long enough?** A full week of normal traffic.
2. **Does it enforce a rule?** A primary key or `UNIQUE` index stops bad data even if no query ever reads it. Never drop those for being "unused".
3. **Does something quieter than your queries use it?** Foreign-key checks are queries too, issued by Postgres itself.

For Mama Put:

| Index | Decision | Why |
|---|---|---|
| `orders_status_created_id_idx` (V004) | **Keep** | Used 3 times for 3 pending pages. The kitchen needs it on every refresh. |
| `orders_created_id_idx` (V005) | **Keep** | With it, the any-status page reads 21 rows instead of 500,000 (part 1). |
| `orders_dish_id_idx` (V002) | **Keep** | A low count, but a real job. Deleting a dish makes Postgres look for orders of that dish, and one refused delete counted as 1 use. Without the index, that check reads every order. |
| `orders_pkey`, `dishes_pkey` | **Keep, always** | They stop two rows having the same id. |
| `dishes_price_idx` | **Never added** | With 3 dishes, Postgres doesn't use it even when it's there (see below). It would only slow down writes. |

Here is that price index, tried and thrown away:

```sql
BEGIN;
CREATE INDEX dishes_price_idx ON dishes (price_naira);
EXPLAIN (COSTS OFF)
SELECT id, name, price_naira FROM dishes WHERE price_naira <= 2000 ORDER BY price_naira, id;
ROLLBACK;
```

```text
Sort
  Sort Key: price_naira, id
  ->  Seq Scan on dishes
        Filter: (price_naira <= 2000)
```

The whole table fits in a page or two. Reading it is one page read; using the index means reading the index's page *and then* the table's page. The planner is right to skip it, every time. If Mama Put's menu ever grew to thousands of dishes, the same filter would start using such an index — and that's when to add it.

One order written to a table with four indexes, and the counts that justify keeping the quiet ones.

![Placing one order writes the row to the orders table and one entry to each of its four indexes (the primary key, dish_id, (status, created_at, id) and (created_at, id)), five writes in all, and the counts show the status index used 3 times and the dish_id index once, by a single refused dish delete.](../../../images/sb4-index-cost.svg)

## Step 5: does search need an index?
<!-- bite: 7a8d4f84-40e6-439f-8d5b-57eb0b88ca17 -->

The menu's search is `name ILIKE '%egusi%'`. An ordinary B-tree index cannot help a pattern that starts with `%`: the index is in alphabetical order, and "contains egusi" could be anywhere in the alphabet. On 3 dishes that does not matter, and `EXPLAIN` shows a `Seq Scan on dishes` reading one page. That is the right plan.

If Mama Put ever searched a big table (a catalogue of 100,000 products, or orders by customer name), the tool is a **trigram index**, from Postgres's `pg_trgm` extension:

```sql
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE INDEX dishes_name_trgm_idx ON dishes USING gin (name gin_trgm_ops);
```

It breaks every name into trigrams, overlapping groups of three characters. The word "egusi" in "Pounded yam and egusi" gives `"  e"`, `" eg"`, `egu`, `gus`, `usi`, `"si "` (`pg_trgm` adds two spaces before each word and one after; `SELECT show_trgm('egusi')` shows the list). A search for `%egusi%` looks up the trigrams of the pattern, `egu`, `gus` and `usi`, finds the dishes that have all three, then **rechecks** each one against the real pattern, because a name could contain all three trigrams without containing "egusi" itself.

You can see it used without growing the table, on your laptop only:

```sql
BEGIN;
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE INDEX dishes_name_trgm_idx ON dishes USING gin (name gin_trgm_ops);
SET LOCAL enable_seqscan = off;                         -- "pretend reading the table is very expensive"
EXPLAIN (COSTS OFF) SELECT id, name FROM dishes WHERE name ILIKE '%egusi%';
ROLLBACK;
```

```text
Bitmap Heap Scan on dishes
  Recheck Cond: (name ~~* '%egusi%'::text)
  ->  Bitmap Index Scan on dishes_name_trgm_idx
        Index Cond: (name ~~* '%egusi%'::text)
```

With `enable_seqscan` back on, the planner chose the Seq Scan again, even with the index there. At 3 rows, that's right. `enable_seqscan = off` does not really forbid a Seq Scan; it makes it look very expensive, so you can check an index *can* be used. It is a testing switch, never a setting for the app. For Mama Put's 3 dishes, we don't add it: an index must earn its place, and this one wouldn't. If the menu grows to thousands of dishes and a plan shows the search is slow, add it then, the way Step 2 does.

How `%egusi%` finds "Pounded yam and egusi" through trigrams.

![The pattern %egusi% gives the trigrams egu, gus and usi, which the dish name Pounded yam and egusi holds for the word egusi, so the index finds names holding all three trigrams and each candidate is rechecked against the real pattern before it is returned.](../../../images/sb4-trigram.svg)

## The Java in this lesson
<!-- bite: 20d2d0c4-9d19-466f-a1c0-09cbec8e4f96 -->

No new Java this time either: only a migration and one setting.

1. **`spring.flyway.…` in `application.properties`**: Spring Boot passes these settings to Flyway. `postgresql.transactional-lock` is one that only matters on Postgres.

## Your project so far
<!-- bite: 207df9ff-98cb-422c-aee1-31263d671ce0 -->

```text
mama-put/
├── src/main/resources/db/migration/
│   └── V005__orders_created_index.sql   ← NEW: CREATE INDEX CONCURRENTLY (created_at, id)
├── src/main/resources/
│   └── application.properties           ← + spring.flyway.postgresql.transactional-lock=false
└── scripts/
    └── seed-orders.sql                  (from Indexes and Query Plans 1)
```

Only the new and changed files are shown. There's no price index and no trigram index: neither would be used.

## Common pitfalls
<!-- bite: 0c8dd99d-0866-47d7-8c2e-36e0362ba3cc -->

1. **A plain `CREATE INDEX` on a busy table.** Every write waits for the whole build. Use `CONCURRENTLY`.
2. **`CONCURRENTLY` in Flyway without `transactional-lock=false`.** The app hangs at startup, with no error. And keep it alone in its file: Postgres refuses it inside a transaction.
3. **Rerunning a failed concurrent build without looking.** It leaves an invalid index behind. Find it in `pg_index`, drop it, then rerun.
4. **Adding indexes "just in case".** Each one slows every write and takes memory. Add one when a plan shows it's needed.
5. **Dropping a "0 uses" index after one quiet afternoon**, or trusting counts before they flush, or dropping a primary key, unique or foreign-key-serving index because your own queries never read it. Count for a week; keep the ones that enforce rules.
6. **Expecting a B-tree index to help `LIKE '%...%'`.** It cannot. A trigram index can, when the table is big enough to need one.

## Check your understanding
<!-- bite: 64606e22-7f3d-4dcf-aa01-144651a3157c -->

Try each one before you open the answer.

1. <!-- q: open id="cca4728d979f" -->
   Why does a plain `CREATE INDEX` on `orders` at lunchtime make customers' orders hang?

   <details><summary>Answer</summary>

   It holds a lock that lets queries read the table but not write it, for the whole build. Every `INSERT INTO orders` waits until the index is finished That was under 200 ms on our seeded table, but it can be minutes on a very large one.

   </details>

2. <!-- q: mcq id="13223c4a3467" -->
   `V005` uses `CREATE INDEX CONCURRENTLY`, and the app hangs at startup with no error. Why?

   - [x] The build waits for older transactions to finish, and Flyway is holding one open for its own lock
   - [ ] Flyway can't run files that contain `CONCURRENTLY`
   - [ ] The table is too big for the index
   - [ ] The index name is already taken

   <details><summary>Answer</summary>

   Each waits for the other. `spring.flyway.postgresql.transactional-lock=false` lets Flyway hold its lock without an open transaction, and the build can finish. A name that is already taken would give an error at once.

   </details>

3. <!-- q: open id="5ea1ca42d1f0" -->
   A concurrent index build fails halfway. What does it leave behind, and what do you do before trying again?

   <details><summary>Answer</summary>

   An invalid index with that name, kept up to date but never used. Find it with `SELECT indexrelid::regclass FROM pg_index WHERE NOT indisvalid;`, drop it with `DROP INDEX CONCURRENTLY`, then run the build again.

   </details>

4. <!-- q: gap id="b5ec0ae813c6" answers="5|five" -->
   `orders` has four indexes: the primary key, `dish_id`, `(status, created_at, id)` and `(created_at, id)`. Inserting one order makes ___ writes: the row, plus one entry per index.

   <details><summary>Answer</summary>

   5: the row itself and one entry in each of the four indexes.

   </details>

5. <!-- q: mcq id="b9af7059285e" -->
   `orders_dish_id_idx` shows very few scans in a week of counting. Why keep it anyway?

   - [x] Foreign-key checks use it — one refused dish delete used it once, and without it those checks read every order
   - [ ] Indexes on foreign keys are mandatory in Postgres
   - [ ] The planner will refuse queries without it
   - [ ] It is the primary key under another name

   <details><summary>Answer</summary>

   Low counts from *your* queries are not the whole story: Postgres itself reads `orders` by `dish_id` when a dish delete must prove no order references it. One refused delete added 1 to its count.

   </details>

6. <!-- q: open id="f5e466592e85" -->
   A trigram search for `%egusi%` finds dishes whose names hold the trigrams `egu`, `gus` and `usi`. Why must each match still be rechecked?

   <details><summary>Answer</summary>

   Holding all three trigrams does not prove the name contains "egusi" in one piece: they could appear in different words. The index narrows the list; the recheck against the real pattern decides.

   </details>

## Practice
<!-- bite: 169d216e-0502-41c5-9a40-7ba177df8add -->

1. Restart the app on the seeded database, so that Flyway runs `V005`. Check with `\d orders` that the index is there and none is invalid.
2. While a concurrent build runs on the seeded table (`CREATE INDEX CONCURRENTLY` on a throwaway index name, dropped afterwards), insert orders straight into the table from a second `psql` (the app would answer `kitchen-full` while the seed is in): `INSERT INTO orders (dish_id, quantity, total_naira) VALUES (1, 1, 1500);` a few times. Then do the same during a plain `CREATE INDEX` inside `BEGIN ... ROLLBACK`, and watch them wait.
3. Reset the statistics (`pg_stat_reset()`), browse the menu and kitchen pages for a while, flush (`pg_stat_force_next_flush()`), and look at `pg_stat_user_indexes`. Write down which indexes were used.
4. Try the trigram index inside `BEGIN ... ROLLBACK` with `enable_seqscan = off`, then with it back on, and read both plans.

**Done when** `V005` has run at startup; the "everything, oldest first" page shows an `Index Scan using orders_created_id_idx` in its plan; inserts during the concurrent build did not wait for it; and no price or trigram index exists on the development database. Then `TRUNCATE orders;` to clear the seed.

## Before moving on
<!-- bite: a7772af9-daf1-4fb8-9f65-1cafc36c26a7 -->

Mama Put's indexes now match its real queries: the kitchen's two pages read 21 rows each, there's no index that only costs, and a new index can go onto a busy table without stopping a single order.

Now Mama has a new problem, and it is a happy one. Paystack works in **kobo**, not naira, and the phone app team wants prices as `{ amount, currency }` so they can show "₦1,500.00" properly. That changes the shape of every dish in every response. But last month's app, still on thousands of customers' phones, expects `priceNaira`. Change it, and their app breaks. Do not change it, and the new app cannot move forward. That is what API versioning is for.

**Next:** [[backend/frameworks/spring-boot/03-designing-the-api-properly/022-versioning-1|Versioning 1]]. What counts as a breaking change, the ways to say which version you want, and one service shown two ways.

## Related
<!-- bite: ec6efd35-1385-4126-9d6c-e4c708bcee41 -->

- [[backend/05-database-internals/13-migrations-on-a-live-table/index|Migrations on a Live Table]]: locks, the lock queue and `CONCURRENTLY`, in any framework
- [[backend/05-database-internals/02-indexes-2/index|Indexes 2]]: what every index costs, and finding unused ones
- [[backend/frameworks/spring-boot/03-designing-the-api-properly/020-indexes-and-query-plans-1|Previous: Indexes and Query Plans 1]]

## About this lesson
<!-- bite: 7320d3d7-8fbc-4a2b-aaa9-3f3a7d4ec9e8 -->

- **Run:** 2026-12-24, on Spring Boot 4.2.1, Java 21.0.13 and PostgreSQL 18.6. Each build was timed three times on the 500,000-row table while orders kept arriving. With Flyway's normal settings the app hung in `V005` until it was stopped after 25 seconds; with `transactional-lock=false` it started in under 6 seconds and the index was valid. The use counts and all three plans are copied from the run. Not run: a concurrent build that fails halfway, and the `docker` commands, because this PostgreSQL was installed directly.
- **Level:** Advanced. Lesson 21, part 2 of 2 on indexes and query plans, in [[backend/frameworks/spring-boot/index|Spring Boot]]. Covers locks taken by `CREATE INDEX`, plain against concurrent builds measured, the Flyway shipping decision, what every index costs on writes, finding and judging unused indexes with `pg_stat_user_indexes`, and trigram indexes for `ILIKE '%...%'` tried with `enable_seqscan` priced out.
