---
id: faba09f7-bdd4-4e80-b94d-4a0770879120
---

# Indexes and Query Plans 2: Live Tables, Unused Indexes and Search

**Changing a live table means changing its structure (adding an index, a column, a constraint) while the app keeps reading and writing it.**

## Before you start
<!-- bite: 410ae862-e35a-46bd-9163-077a367c7e3c -->

You should have the seeded orders and the `orders_created_id_idx` you tried in [[backend/frameworks/express/03-designing-the-api-properly/019-indexes-and-query-plans-1|Indexes and Query Plans 1]], and Data with PostgreSQL 1's migration runner.

After this lesson you will be able to:

1. Add and drop an index on a live table with `CONCURRENTLY`, through the migration runner.
2. Count what each index costs, and find indexes nobody uses.
3. Decide whether a search needs an index, and what kind.

## What changing a live table means
<!-- bite: 6cf67380-c017-4e21-96c6-c3e4c511f639 -->

Part 1 found the index the kitchen needs, and tried it inside a rolled-back transaction. Now it has to go on the real orders table, at lunchtime, with orders arriving every few seconds. So how do you add an index without making every new order wait? **Most such changes take a lock on the table, and while a change holds a lock, every query that needs a conflicting lock waits in line behind it.** On your laptop that's a pause you don't notice. On a busy table it's every customer's order hanging until the change finishes.

This is part 2 of 2. We add the kitchen's index without blocking orders, teach the migration runner how, remove an index that only costs, and decide about search.

## Where we stopped
<!-- bite: f71ac04a-f838-44b0-995f-2afd9dc9ff38 -->

Part 1 showed that "everything, oldest first" reads all 500,000 orders, and that `(created_at, id)` brings it down to 21. It also left a question about `dishes_price_idx`, the menu's price index: the plan for the price filter didn't use it.

## Think of it like this
<!-- bite: e0a2084e-8362-4362-b6d0-637ba8dd0761 -->

Mama wants a new tab in the order book, "all orders by time". The quick way: take the book away from the counter for ten minutes, rewrite it, bring it back. Fast, but nobody can write an order for ten minutes.

The careful way: leave the book on the counter. Copy the slips into the new tab one by one while waiters keep writing. Then go back over the slips written while you were copying, and add those too. It takes longer, but the counter never closes.

That's `CREATE INDEX` against `CREATE INDEX CONCURRENTLY`.

**Where the picture stops working.** If Mama's careful copy goes wrong halfway, she can see the half-written tab and tear it out. If a concurrent index build fails, Postgres leaves the half-built index in place, marked invalid. It won't be used, but it's still there, and it still has to be removed by hand.

## Terms used in this lesson
<!-- bite: a7722fd7-3780-4d91-8f4d-864fec659225 -->

1. **Lock**: This is Postgres's way of stopping two things from changing the same table or row at once. A plain `CREATE INDEX` locks the table against writes until it finishes.
2. **`CONCURRENTLY`**: This makes `CREATE INDEX` or `DROP INDEX` work without blocking writes. It's slower, and it can't run inside a transaction.
3. **Invalid index**: This is an index left behind by a failed concurrent build. Postgres keeps it up to date but never uses it.
4. **Trigram**: This is a group of three characters in a row. A trigram index lets Postgres search for text that appears anywhere in a value.

## Step 1: why the plain way blocks orders
<!-- bite: 953594fa-a77f-47bf-a328-0727ecacbffd -->

A plain `CREATE INDEX orders_created_id_idx ON orders (created_at, id)` reads all 500,000 rows and builds the index. While it runs, it holds a lock that lets other queries **read** the table but not **write** it. Every `INSERT INTO orders` waits. On the seeded table that might be a second or two; on a real table of millions it's minutes, and every customer who taps "order" in that time sees a spinner, then a timeout.

`CREATE INDEX CONCURRENTLY` builds the index while writes carry on:

1. It reads the table once and builds the index from what it finds.
2. It reads again for the rows written during the first pass, and adds them.
3. It waits for any transaction that started before it to finish, then marks the index ready.

Two costs come with it. It's slower, because it reads the table twice and waits for old transactions (one forgotten open transaction in a `psql` window will hold it up). And **it can't run inside a transaction**, because it has to commit between its steps. That's a problem for our migration runner, which wraps every file in `BEGIN ... COMMIT`.

## Seeing the two ways to add an index
<!-- bite: db234906-8700-4254-921c-666ff4561f8e -->

The same index added at lunchtime, with orders arriving, the plain way and the concurrent way.

![A plain CREATE INDEX locks the orders table against writes for the whole build, so three orders placed during it wait until it finishes; CREATE INDEX CONCURRENTLY reads the table, reads again for the rows written meanwhile, waits for older transactions, and marks the index valid, while the same three orders go straight in](../../../images/ex-concurrently.svg)

## Step 2: the runner learns "no transaction"
<!-- bite: b0c69389-ba83-4583-8c94-37f319752506 -->

A migration file that must not run in a transaction says so on its first line, and the runner checks for it. In `src/db/migrate.ts`, the loop becomes:

```ts
for (const file of files) {
  if (applied.has(file)) continue;
  const sql = await readFile(new URL(file, folder), "utf8");
  const noTransaction = sql.startsWith("-- migrate: no-transaction");
  const client = await pool.connect();
  try {
    if (noTransaction) {
      await client.query(sql);                            // one statement, committed on its own
      await client.query("INSERT INTO schema_migrations (name) VALUES ($1)", [file]);
    } else {
      await client.query("BEGIN");
      await client.query(sql);
      await client.query("INSERT INTO schema_migrations (name) VALUES ($1)", [file]);
      await client.query("COMMIT");
    }
    console.log(`applied ${file}${noTransaction ? " (no transaction)" : ""}`);
  } catch (err) {
    if (!noTransaction) await client.query("ROLLBACK");
    throw err;
  } finally {
    client.release();
  }
}
```

Two rules for those files:

1. **One statement per file.** When `pg` sends text with several statements and no parameters, Postgres runs them all inside one hidden transaction, and `CONCURRENTLY` refuses that too.
2. **If it fails, check for an invalid index before running it again.** The name isn't recorded, so the runner will try again, and `CREATE INDEX` will complain that the name already exists. Find leftovers with `SELECT indexrelid::regclass FROM pg_index WHERE NOT indisvalid;`, drop them with `DROP INDEX CONCURRENTLY`, then rerun.

Now the migration itself, `migrations/005_orders_created_index.sql`, the next number after Pagination, Filtering, Searching, Sorting and Field Selection 2's `004_`:

```sql
-- migrate: no-transaction
CREATE INDEX CONCURRENTLY orders_created_id_idx ON orders (created_at, id);
```

No `IF NOT EXISTS`: if an invalid leftover has the same name, `IF NOT EXISTS` would quietly skip the build and keep the broken index. Better to fail loudly.

## Step 3: what every index costs
<!-- bite: fe92e331-eb28-434f-8e3e-e5e5ba00e882 -->

An index isn't free. Every `INSERT INTO orders` now writes the row **and** an entry in every index on `orders`: the primary key, `orders_dish_id_idx` (Data with PostgreSQL 1), `orders_status_created_id_idx` (Pagination, Filtering, Searching, Sorting and Field Selection 2) and now `orders_created_id_idx`. That's five writes for one order. Updates cost too: when the kitchen marks an order ready, Postgres writes a new version of the row, and the index that includes `status` gets a new entry (and if the new version doesn't fit on the same page, every index does). And every index takes disk space and memory that the table's own pages could use.

So an index has to earn its place by being used. Postgres counts every time each index is used:

```sql
SELECT relname AS table_name, indexrelname AS index_name, idx_scan AS times_used
  FROM pg_stat_user_indexes
 ORDER BY idx_scan;
```

Run the app for a while (browse the menu, filter by price, sort by price), then look. You should find `dishes_price_idx` with `times_used = 0`. Why? The `dishes` table has about 50 rows, which fit in one or two 8 KB pages. Reading the whole table is one page read; using the index means reading the index's page *and* then the table's page. The planner is right to skip it, every time. On a table this small, the index is pure cost.

## Step 3: removing an index safely
<!-- bite: c653c860-2026-4202-ab68-b68cf872f8ca -->

Before dropping an index that looks unused, three checks:

1. **Has it been counted for long enough?** The numbers restart when the statistics are reset, and each server keeps its own. Look over at least a full week of normal traffic.
2. **Does it enforce a rule?** A primary key or `UNIQUE` index stops bad data even if no query ever reads it. Never drop those for being "unused".
3. **Will the table grow?** Mama's menu won't reach thousands of dishes. If it did, the planner would start using the index, and you'd add it back.

`dishes_price_idx` passes all three. `migrations/006_drop_dishes_price_index.sql`:

```sql
-- migrate: no-transaction
DROP INDEX CONCURRENTLY dishes_price_idx;
```

`DROP INDEX CONCURRENTLY` waits for queries using the index to finish instead of locking the table. On a 50-row table the plain `DROP` would be instant too, but writing it the careful way every time means you don't have to stop and think which tables are big.

## Seeing what an index costs
<!-- bite: 85987b13-1ee8-4d7f-a0f5-cb5483f2ccfb -->

One order written to a table with four indexes, and the one index the planner never uses.

![Placing one order writes the row to the orders table and one entry to each of its four indexes, the primary key, dish_id, (status, created_at, id) and (created_at, id): five writes; on the 50-dish menu, dishes_price_idx has been used 0 times, because reading the table's one page beats reading the index and then the table](../../../images/ex-index-cost.svg)

## Step 4: does search need an index?
<!-- bite: e4289fdb-9c95-47ef-a486-23946ffa9939 -->

The menu's search is `name ILIKE '%egusi%'`. An ordinary B-tree index can't help a pattern that starts with `%`: the index is in alphabetical order, and "contains egusi" could be anywhere in the alphabet. On 50 dishes that doesn't matter, and `EXPLAIN` shows a `Seq Scan on dishes` reading one page. That's the right plan.

If Mama Put ever searched a big table (a catalogue of 100,000 products, or orders by customer name), the tool is a **trigram index**, from Postgres's `pg_trgm` extension:

```sql
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE INDEX CONCURRENTLY dishes_name_trgm_idx ON dishes USING gin (name gin_trgm_ops);
```

It breaks every name into trigrams, overlapping groups of three characters. The word "egusi" in "Pounded yam and egusi" gives `"  e"`, `" eg"`, `"egu"`, `"gus"`, `"usi"`, `"si "` (`pg_trgm` adds two spaces before each word and one after). A search for `%egusi%` looks up the trigrams of the pattern, `egu`, `gus` and `usi`, finds the dishes that have all three, then **rechecks** each one against the real pattern, because a name could contain all three trigrams without containing "egusi" itself.

You can see it used without growing the table, on your laptop only:

```sql
BEGIN;
CREATE EXTENSION IF NOT EXISTS pg_trgm;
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

`enable_seqscan = off` doesn't really forbid a Seq Scan; it makes it look very expensive, so you can check an index *can* be used. It's a testing switch, never a setting for the app. For Mama Put's 50 dishes, we don't ship the trigram index: part 1's rule says an index must earn its place, and this one wouldn't.

## Seeing a trigram search
<!-- bite: ae85c666-929e-4209-a9d2-93e090d26336 -->

How `%egusi%` finds "Pounded yam and egusi" through trigrams.

![The pattern %egusi% gives the trigrams egu, gus and usi; the dish name "Pounded yam and egusi" gives, for the word egusi, the trigrams " e", "eg", egu, gus, usi and "si "; the index finds the names holding all three of the pattern's trigrams, and each candidate is rechecked against the real pattern before it's returned](../../../images/ex-trigram.svg)

## The TypeScript in this lesson
<!-- bite: b307b01b-8e03-456c-ac7f-8cfe3682f0d3 -->

1. **`sql.startsWith("-- migrate: no-transaction")`**: `startsWith` checks the beginning of a text. The marker must be the very first line, with nothing before it.
2. **`if (!noTransaction) await client.query("ROLLBACK")`**: Only roll back what we started. Sending `ROLLBACK` when there's no transaction only gives a warning, but writing it this way says what we mean.
3. **`` `applied ${file}${noTransaction ? " (no transaction)" : ""}` ``**: A conditional inside a template text: add the note only when it applies.

## Your project so far
<!-- bite: 73c61df4-71cb-4a04-b9d0-817a20ebdbcd -->

```text
mama-put-api/
├── migrations/
│   ├── 005_orders_created_index.sql       ← NEW: CREATE INDEX CONCURRENTLY (created_at, id)
│   └── 006_drop_dishes_price_index.sql    ← NEW: DROP INDEX CONCURRENTLY, unused on 50 dishes
├── scripts/
│   └── seed-orders.sql
└── src/
    └── db/
        └── migrate.ts                       ← "-- migrate: no-transaction" files run on their own
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: b93a1edf-cc6a-4256-b30e-db57c567888a -->

1. **A plain `CREATE INDEX` on a busy table.** Every write waits for the whole build. Use `CONCURRENTLY`.
2. **`CONCURRENTLY` inside a transaction**, or in a file with other statements. Postgres refuses it. One statement, no `BEGIN`.
3. **Rerunning a failed concurrent build without looking.** It leaves an invalid index behind. Find it in `pg_index`, drop it, then rerun.
4. **Adding indexes "just in case".** Each one slows every write and takes memory. Add one when a plan shows it's needed.
5. **Dropping a "0 uses" index after one quiet afternoon**, or dropping a primary key or unique index because nothing reads it. Count for a week; keep the ones that enforce rules.
6. **Expecting a B-tree index to help `LIKE '%...%'`.** It can't. A trigram index can, when the table is big enough to need one.

## Check your understanding
<!-- bite: 2973de21-6c7e-4a61-b8e2-12a963e2d981 -->

Try each one before you open the answer.

1. <!-- q: open id="e3cc545c" -->
   Why does a plain `CREATE INDEX` on `orders` at lunchtime make customers' orders hang?

   <details><summary>Answer</summary>

   It holds a lock that lets queries read the table but not write it, for the whole build. Every `INSERT INTO orders` waits until the index is finished, which on a big table can be minutes.

   </details>

2. <!-- q: mcq id="c57f1953" -->
   Why does the runner need the `-- migrate: no-transaction` marker for `005_orders_created_index.sql`?

   - [x] `CREATE INDEX CONCURRENTLY` can't run inside a transaction, and the runner wraps every other file in one
   - [ ] Indexes are never part of migrations
   - [ ] So the migration runs faster
   - [ ] So the index is built twice

   <details><summary>Answer</summary>

   A concurrent build commits between its steps, so Postgres refuses to run it inside `BEGIN ... COMMIT`. The marker tells the runner to send that one statement on its own.

   </details>

3. <!-- q: open id="9582dfbc" -->
   A concurrent index build fails halfway. What does it leave behind, and what do you do before trying again?

   <details><summary>Answer</summary>

   An invalid index with that name, kept up to date but never used. Find it with `SELECT indexrelid::regclass FROM pg_index WHERE NOT indisvalid;`, drop it with `DROP INDEX CONCURRENTLY`, then run the migration again.

   </details>

4. <!-- q: gap id="3c4c502f" answers="5|five" -->
   `orders` has four indexes: the primary key, `dish_id`, `(status, created_at, id)` and `(created_at, id)`. Inserting one order makes ___ writes: the row, plus one entry per index.

   <details><summary>Answer</summary>

   5: the row itself and one entry in each of the four indexes.

   </details>

5. <!-- q: mcq id="89901df5" -->
   `dishes_price_idx` has been used 0 times in a week, on a 50-row table. Why does the planner skip it?

   - [x] The whole table fits in a page or two, so reading it is cheaper than reading the index and then the table
   - [ ] Price indexes only work on `numeric` columns
   - [ ] The index is invalid
   - [ ] The planner never uses indexes for `<=`

   <details><summary>Answer</summary>

   For a table this small, one read of the table beats a read of the index plus a read of the table. On a big table the same filter would use the index.

   </details>

6. <!-- q: open id="9ce89021" -->
   A trigram search for `%egusi%` finds dishes whose names hold the trigrams `egu`, `gus` and `usi`. Why must each match still be rechecked?

   <details><summary>Answer</summary>

   Holding all three trigrams doesn't prove the name contains "egusi" in one piece: they could appear in different words ("begun", "gust", "usin…"). The index narrows the list; the recheck against the real pattern decides.

   </details>

## Practice
<!-- bite: c85773c4-1257-48b4-b55e-85a764fb9e06 -->

1. Change the runner, and run `005` and `006`. Check with `\d orders` and `\d dishes` that the right indexes are there and none is invalid.
2. While `005` runs on the seeded table, insert orders straight into the table from a second `psql` (the app would answer `kitchen-full` while the seed is in): `INSERT INTO orders (dish_id, quantity, total_naira) VALUES (1, 1, 1500);` a few times. Then do the same during a plain `CREATE INDEX` inside `BEGIN ... ROLLBACK`, and watch them wait.
3. Look at `pg_stat_user_indexes` after browsing the menu and the kitchen pages, and write down which indexes were used.
4. Try the trigram index inside `BEGIN ... ROLLBACK` with `enable_seqscan = off`, and read its plan.

**Done when** the migrations apply with `(no transaction)` in their log lines; the "everything, oldest first" page shows an `Index Scan using orders_created_id_idx` in its plan; `dishes_price_idx` is gone; and inserts during the concurrent build didn't wait for it. Then `TRUNCATE orders;` to clear the seed.

## Before moving on
<!-- bite: 28fe5775-6384-4273-8988-f985129c7c24 -->

Mama Put's indexes now match its real queries: the kitchen's two pages read 21 rows each, an index that only cost is gone, and the runner can change a live table without stopping orders.

Now Mama has a new problem, and it's a happy one. Paystack works in **kobo**, not naira, and the phone app team wants prices as `{ amount, currency }` so they can show "₦1,500.00" properly. That changes the shape of every dish in every response. But last month's app, still on thousands of customers' phones, expects `priceNaira`. Change it, and their app breaks. Don't change it, and the new app can't move forward. That's what API versioning is for.

**Next:** [[backend/frameworks/express/03-designing-the-api-properly/021-versioning-1|Versioning 1]]. What counts as a breaking change, the ways to say which version you want, and one service shown two ways.

## Related
<!-- bite: afa74bc0-c0f8-4d60-ab50-930f6fa38ef3 -->

- [[backend/05-database-internals/13-migrations-on-a-live-table/index|Migrations on a Live Table]]: locks, the lock queue and `CONCURRENTLY`, in any framework
- [[backend/05-database-internals/02-indexes-2/index|Indexes 2]]: what every index costs, and finding unused ones
- [[backend/frameworks/express/03-designing-the-api-properly/019-indexes-and-query-plans-1|Previous: Indexes and Query Plans 1]]

## About this lesson
<!-- bite: c1ad55c6-ce01-4a9e-a602-1a07e875df8f -->

**Level:** Advanced. Lesson 20, part 2 of 2 on indexes and query plans, in [[backend/frameworks/express/index|Express]]. Covers locks taken by `CREATE INDEX`, `CREATE INDEX CONCURRENTLY` and its costs, a migration runner that runs marked files outside a transaction, invalid indexes after a failed build, what every index costs on writes, finding unused indexes with `pg_stat_user_indexes` and when not to drop them, `DROP INDEX CONCURRENTLY`, and trigram indexes for `ILIKE '%...%'` tried with `enable_seqscan = off`. Added on 2026-12-10 as one of the missing Mama Put steps. Written against PostgreSQL 17; not run yet, so the plans shown are the expected ones (see the subject's live-run list).
