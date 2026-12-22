---
id: 00a0db6e-3ac0-4178-b3c5-a59b6da4b048
---

# Indexes and Query Plans 2: Live Tables, Unused Indexes and Search

**Changing a live table means changing its structure (adding an index, a column, a constraint) while the app keeps reading and writing it.**

## Before you start
<!-- bite: bd6e9347-025c-4302-9bf4-365b4b6654cc -->

You should have the seeded orders and the `orders_created_id_idx` you tried in [[backend/frameworks/net-http/03-designing-the-api-properly/020-indexes-and-query-plans-1|Indexes and Query Plans 1]], and [[backend/frameworks/net-http/02-the-core-backend/011-data-with-postgres-1|Data with PostgreSQL 1]]'s migration runner.

After this lesson you will be able to:

1. Add and drop an index on a live table with `CONCURRENTLY`, through the migration runner.
2. Count what each index costs, and find indexes nobody uses.
3. Decide whether a search needs an index, and what kind.

## What changing a live table means
<!-- bite: 3786e947-4b10-43ee-bf5c-8d1890dad889 -->

Part 1 found the index the kitchen needs, and tried it inside a rolled-back transaction. Now it has to go on the real orders table, at lunchtime, with orders arriving every few seconds. So how do you add an index without making every new order wait? **Most such changes take a lock on the table, and while a change holds a lock, every query that needs a conflicting lock waits in line behind it.** On your laptop that's a pause you don't notice. On a busy table it's every customer's order hanging until the change finishes.

This is part 2 of 2. We add the kitchen's index without blocking orders, teach the migration runner how, remove an index that only costs, and decide about search.

## Where we stopped
<!-- bite: fcdf7605-0337-4299-8e91-e185c83281af -->

Part 1 showed that "everything, oldest first" reads all 500,000 orders, and that `(created_at, id)` brings it down to 21. It also left a question about `dishes_name_trgm_idx`, the menu's search index from [[backend/frameworks/net-http/03-designing-the-api-properly/019-listing-3|Pagination, Filtering, Searching, Sorting and Field Selection 3]]: the plan for the search didn't use it.

## Think of it like this
<!-- bite: 0d22dd0a-56b7-4ed2-acc5-c55fa2a8c129 -->

Mama wants a new tab in the order book, "all orders by time". The quick way: take the book away from the counter for ten minutes, rewrite it, bring it back. Fast, but nobody can write an order for ten minutes.

The careful way: leave the book on the counter. Copy the slips into the new tab one by one while waiters keep writing. Then go back over the slips written while you were copying, and add those too. It takes longer, but the counter never closes.

That's `CREATE INDEX` against `CREATE INDEX CONCURRENTLY`.

**Where the picture stops working.** If Mama's careful copy goes wrong halfway, she can see the half-written tab and tear it out. If a concurrent index build fails, Postgres leaves the half-built index in place, marked invalid. It won't be used, but it's still there, and it still has to be removed by hand.

## Terms used in this lesson
<!-- bite: 37213565-4ae1-4d12-abf8-72e0766bfbe6 -->

1. **Lock**: This is Postgres's way of stopping two things from changing the same table or row at once. A plain `CREATE INDEX` locks the table against writes until it finishes.
2. **`CONCURRENTLY`**: This makes `CREATE INDEX` or `DROP INDEX` work without blocking writes. It's slower, and it can't run inside a transaction.
3. **Invalid index**: This is an index left behind by a failed concurrent build. Postgres keeps it up to date but never uses it.
4. **Trigram**: This is a group of three characters in a row. A trigram index lets Postgres search for text that appears anywhere in a value.

## Step 1: why the plain way blocks orders
<!-- bite: 0f7c6ba1-4654-4463-ab73-5c073c63b4f0 -->

A plain `CREATE INDEX orders_created_id_idx ON orders (created_at, id)` reads all 500,000 rows and builds the index. While it runs, it holds a lock that lets other queries **read** the table but not **write** it. Every `INSERT INTO orders` waits. On the seeded table that might be a second or two; on a real table of millions it's minutes, and every customer who taps "order" in that time sees a spinner, then a timeout.

`CREATE INDEX CONCURRENTLY` builds the index while writes carry on:

1. It reads the table once and builds the index from what it finds.
2. It reads again for the rows written during the first pass, and adds them.
3. It waits for any transaction that started before it to finish, then marks the index ready.

Two costs come with it. It's slower, because it reads the table twice and waits for old transactions (one forgotten open transaction in a `psql` window will hold it up). And **it can't run inside a transaction**, because it has to commit between its steps. That's a problem for our migration runner, which wraps every file in a transaction with `pgx.BeginFunc`.

## Seeing the two ways to add an index
<!-- bite: d7d5f5c3-4132-4685-8315-029cba167c4c -->

The same index added at lunchtime, with orders arriving, the plain way and the concurrent way.

![A plain CREATE INDEX locks the orders table against writes for the whole build, so three orders placed during it wait until it finishes; CREATE INDEX CONCURRENTLY reads the table, reads again for the rows written meanwhile, waits for older transactions, and marks the index valid, while the same three orders go straight in](../../../images/nh-concurrently.svg)

## Step 2: the runner learns "no transaction"
<!-- bite: 96a13ddf-b060-4b7c-b280-a85e1df75c6b -->

A migration file that must not run in a transaction says so on its first line, and the runner checks for it. In `internal/db/migrate.go`, the part of the loop that runs each file becomes:

```go
		sql, err := fs.ReadFile(files, name)
		if err != nil {
			return err
		}

		if strings.HasPrefix(string(sql), "-- migrate: no-transaction") {
			// CONCURRENTLY commits between its steps, so no BEGIN...COMMIT here:
			// run the one statement on the connection, and record it the same way.
			if _, err := conn.Exec(ctx, string(sql)); err != nil {
				return fmt.Errorf("migration %s: %w", name, err)
			}
			if _, err := conn.Exec(ctx, "INSERT INTO schema_migrations (name) VALUES ($1)", name); err != nil {
				return fmt.Errorf("record migration %s: %w", name, err)
			}
			fmt.Println("applied", name, "(no transaction)")
			continue
		}

		err = pgx.BeginFunc(ctx, conn, func(tx pgx.Tx) error {
			// ... exactly as before: tx.Exec the SQL, then record the name
		})
```

`strings` is already imported in that file — it's what checks the `.sql` suffix. Two rules for those files:

1. **One statement per file.** Postgres runs a multi-statement string with no parameters as one implicit transaction, and `CONCURRENTLY` refuses that too.
2. **If it fails, check for an invalid index before running it again.** The name isn't recorded, so the runner will try again, and `CREATE INDEX` will complain that the name already exists. Find leftovers with `SELECT indexrelid::regclass FROM pg_index WHERE NOT indisvalid;`, drop them with `DROP INDEX CONCURRENTLY`, then rerun.

Now the migration itself, `migrations/005_orders_created_index.sql`, the next number after Pagination, Filtering, Searching, Sorting and Field Selection 3's `004_list_indexes.sql`:

```sql
-- migrate: no-transaction
CREATE INDEX CONCURRENTLY orders_created_id_idx ON orders (created_at, id);
```

No `IF NOT EXISTS`: if an invalid leftover has the same name, `IF NOT EXISTS` would quietly skip the build and keep the broken index. Better to fail loudly.

## Step 3: what every index costs
<!-- bite: ab68736b-6d0d-4671-8a76-63b3cf4048c4 -->

An index isn't free. Every `INSERT INTO orders` now writes the row **and** an entry in every index on `orders`: the primary key, `orders_dish_id_idx` (Data with PostgreSQL 1), `orders_status_created_idx` (Pagination, Filtering, Searching, Sorting and Field Selection 3) and now `orders_created_id_idx`. That's five writes for one order. Updates cost too: when the kitchen marks an order ready, Postgres writes a new version of the row, and the index that includes `status` gets a new entry (and if the new version doesn't fit on the same page, every index does). And every index takes disk space and memory that the table's own pages could use.

So an index has to earn its place by being used. Postgres counts every time each index is used:

```sql
SELECT relname AS table_name, indexrelname AS index_name, idx_scan AS times_used
  FROM pg_stat_user_indexes
 ORDER BY idx_scan;
```

Run the app for a while (browse the menu, search for "egusi", sort by price), then look. You should find `dishes_name_trgm_idx` with `times_used = 0`. Why? The `dishes` table has about 50 rows, which fit in one or two 8 KB pages. Reading the whole table is one page read; using the trigram index means a bitmap scan over the index and then the table. The planner is right to skip it, every time. On a table this small, the index is pure cost.

## Step 3: removing an index safely
<!-- bite: c7b2957f-1aa5-4dc1-b995-ea85ea4bbef4 -->

Before dropping an index that looks unused, three checks:

1. **Has it been counted for long enough?** The numbers restart when the statistics are reset, and each server keeps its own. Look over at least a full week of normal traffic.
2. **Does it enforce a rule?** A primary key or `UNIQUE` index stops bad data even if no query ever reads it. Never drop those for being "unused".
3. **Will the table grow?** Mama's menu won't reach thousands of dishes. If it did, the planner would start using the index, and you'd add it back.

`dishes_name_trgm_idx` passes all three. `migrations/006_drop_dishes_name_trgm_idx.sql`:

```sql
-- migrate: no-transaction
DROP INDEX CONCURRENTLY dishes_name_trgm_idx;
```

`DROP INDEX CONCURRENTLY` waits for queries using the index to finish instead of locking the table. On a 50-row table the plain `DROP` would be instant too, but writing it the careful way every time means you don't have to stop and think which tables are big.

## Seeing what an index costs
<!-- bite: af928fa0-4445-499e-81be-4d980dd3530d -->

One order written to a table with four indexes, and the one index the planner never uses.

![Placing one order writes the row to the orders table and one entry to each of its four indexes, the primary key, dish_id, (status, created_at, id) and (created_at, id): five writes; on the 50-dish menu, dishes_name_trgm_idx has been used 0 times, because reading the table's one page beats the index scan and then the table](../../../images/nh-index-cost.svg)

## Step 4: does search need an index?
<!-- bite: 409a1b0b-066f-41f8-8fe7-3ea03fb06324 -->

The menu's search is `name ILIKE '%egusi%'`. An ordinary B-tree index can't help a pattern that starts with `%`: the index is in alphabetical order, and "contains egusi" could be anywhere in the alphabet. On 50 dishes that doesn't matter, and `EXPLAIN` shows a `Seq Scan on dishes` reading one page. That's the right plan — it's why the trigram index just went.

If Mama Put ever searched a big table (a catalogue of 100,000 products, or orders by customer name), the tool is a **trigram index**, from Postgres's `pg_trgm` extension — the one Pagination, Filtering, Searching, Sorting and Field Selection 3 added in `004`, and step 3 just removed:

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

`enable_seqscan = off` doesn't really forbid a Seq Scan; it makes it look very expensive, so you can check an index *can* be used. It's a testing switch, never a setting for the app. For Mama Put's 50 dishes, we don't re-add the trigram index: part 1's rule says an index must earn its place, and this one wouldn't. The day the catalogue stops being 50 dishes, `005`'s pattern adds it back concurrently, in a minute.

## Seeing a trigram search
<!-- bite: efc4c829-96e1-4e70-b1d1-3402c36a44ab -->

How `%egusi%` finds "Pounded yam and egusi" through trigrams.

![The pattern %egusi% gives the trigrams egu, gus and usi; the dish name "Pounded yam and egusi" gives, for the word egusi, the trigrams " e", "eg", egu, gus, usi and "si "; the index finds the names holding all three of the pattern's trigrams, and each candidate is rechecked against the real pattern before it's returned](../../../images/nh-trigram-search.svg)

## The Go in this lesson
<!-- bite: fafd4b6f-f559-4905-aaf3-6a1f101dc518 -->

1. **`strings.HasPrefix(string(sql), "-- migrate: no-transaction")`**: `HasPrefix` checks the beginning of a text. The marker must be the very first line, with nothing before it — `sql` arrives as bytes, so `string(sql)` turns it into a text first.
2. **`conn.Exec` instead of `tx.Exec`**: The same `Exec`, on the borrowed connection instead of inside `pgx.BeginFunc`'s transaction. That difference — no `BEGIN`, no `COMMIT` around it — is the whole lesson in one line.
3. **`continue`**: Skip the rest of this loop pass — the transactional path below — and go on to the next file.
4. **`fmt.Println("applied", name, "(no transaction)")`**: `Println` adds a space between its arguments and a newline, so the log line says which way each file ran.

## Your project so far
<!-- bite: c1b12b82-67dc-4e57-8e77-105b45ba8f0e -->

```text
mama-put/
├── internal/db/
│   └── migrate.go                    ← "-- migrate: no-transaction" files run on their own
├── migrations/
│   ├── 005_orders_created_index.sql       ← NEW: CREATE INDEX CONCURRENTLY (created_at, id)
│   └── 006_drop_dishes_name_trgm_idx.sql  ← NEW: DROP INDEX CONCURRENTLY, unused on 50 dishes
└── scripts/
    └── seed-orders.sql
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 85df8bd1-2496-426b-8dd2-3d17ec9b0fb8 -->

1. **A plain `CREATE INDEX` on a busy table.** Every write waits for the whole build. Use `CONCURRENTLY`.
2. **`CONCURRENTLY` inside a transaction**, or in a file with other statements. Postgres refuses it. One statement, no `BEGIN`.
3. **Rerunning a failed concurrent build without looking.** It leaves an invalid index behind. Find it in `pg_index`, drop it, then rerun.
4. **Adding indexes "just in case".** Each one slows every write and takes memory. Add one when a plan shows it's needed.
5. **Dropping a "0 uses" index after one quiet afternoon**, or dropping a primary key or unique index because nothing reads it. Count for a week; keep the ones that enforce rules.
6. **Expecting a B-tree index to help `LIKE '%...%'`.** It can't. A trigram index can, when the table is big enough to need one.

## Check your understanding
<!-- bite: 2871e6a6-ebd3-43eb-b5ae-68c6cd1119b9 -->

Try each one before you open the answer.

1. <!-- q: open id="e49cd90e-217f-4beb-9054-97a1d455de39" -->
   Why does a plain `CREATE INDEX` on `orders` at lunchtime make customers' orders hang?

   <details><summary>Answer</summary>

   It holds a lock that lets queries read the table but not write it, for the whole build. Every `INSERT INTO orders` waits until the index is finished, which on a big table can be minutes.

   </details>

2. <!-- q: mcq id="ff5b8d68-0d33-459b-a583-3232a215e3a9" -->
   Why does the runner need the `-- migrate: no-transaction` marker for `005_orders_created_index.sql`?

   - [x] `CREATE INDEX CONCURRENTLY` can't run inside a transaction, and the runner wraps every other file in one
   - [ ] Indexes are never part of migrations
   - [ ] So the migration runs faster
   - [ ] So the index is built twice

   <details><summary>Answer</summary>

   A concurrent build commits between its steps, so Postgres refuses to run it inside `BEGIN ... COMMIT`. The marker tells the runner to send that one statement on its own, on the connection instead of in `pgx.BeginFunc`.

   </details>

3. <!-- q: open id="a7769de5-33f1-4b55-a76e-c33add39f0d0" -->
   A concurrent index build fails halfway. What does it leave behind, and what do you do before trying again?

   <details><summary>Answer</summary>

   An invalid index with that name, kept up to date but never used. Find it with `SELECT indexrelid::regclass FROM pg_index WHERE NOT indisvalid;`, drop it with `DROP INDEX CONCURRENTLY`, then run the migration again.

   </details>

4. <!-- q: gap id="c43a786a-5d66-4a21-8f5b-e97f1ae34551" answers="5|five" -->
   `orders` has four indexes: the primary key, `dish_id`, `(status, created_at, id)` and `(created_at, id)`. Inserting one order makes ___ writes: the row, plus one entry per index.

   <details><summary>Answer</summary>

   5: the row itself and one entry in each of the four indexes.

   </details>

5. <!-- q: mcq id="1d1c2f45-c53f-4b45-bd63-1f6d7b02e6b0" -->
   `dishes_name_trgm_idx` has been used 0 times in a week, on a 50-row table. Why does the planner skip it?

   - [x] The whole table fits in a page or two, so reading it is cheaper than a bitmap scan of the index and then the table
   - [ ] Trigram indexes only work on columns of at least 100 characters
   - [ ] The index is invalid
   - [ ] The planner never uses indexes for `ILIKE`

   <details><summary>Answer</summary>

   For a table this small, one read of the table beats a read of the index plus a read of the table. On a big table the same search would use the trigram index.

   </details>

6. <!-- q: open id="203f7b10-31f4-4890-b4ab-9e4a2fd515a8" -->
   A trigram search for `%egusi%` finds dishes whose names hold the trigrams `egu`, `gus` and `usi`. Why must each match still be rechecked?

   <details><summary>Answer</summary>

   Holding all three trigrams doesn't prove the name contains "egusi" in one piece: they could appear in different words ("begun", "gust", "usin…"). The index narrows the list; the recheck against the real pattern decides.

   </details>

## Practice
<!-- bite: 04a68bba-1ecb-4984-b517-83fa6213c639 -->

1. Change the runner, and run `005` and `006` with `make migrate`. Check with `\d orders` and `\d dishes` that the right indexes are there and none is invalid.
2. While `005` runs on the seeded table, insert orders straight into the table from a second `psql` (the app would answer `kitchen-full` while the seed is in): `INSERT INTO orders (dish_id, quantity, total_naira) VALUES (1, 1, 1500);` a few times. Then do the same during a plain `CREATE INDEX` inside `BEGIN ... ROLLBACK`, and watch them wait.
3. Look at `pg_stat_user_indexes` after browsing the menu and the kitchen pages, and write down which indexes were used.
4. Try the trigram index inside `BEGIN ... ROLLBACK` with `enable_seqscan = off`, and read its plan.

**Done when** the migrations apply with `(no transaction)` in their log lines; the "everything, oldest first" page shows an `Index Scan using orders_created_id_idx` in its plan; `dishes_name_trgm_idx` is gone; and inserts during the concurrent build didn't wait for it. Then `TRUNCATE orders;` to clear the seed.

## Before moving on
<!-- bite: 7c235e2d-6aa6-4a83-8907-62d342651492 -->

Mama Put's indexes now match its real queries: the kitchen's two pages read 21 rows each, an index that only cost is gone, and the runner can change a live table without stopping orders.

Now Mama has a new problem, and it's a happy one. Paystack works in **kobo**, not naira, and the phone app team wants prices as `{ amount, currency }` so they can show "₦1,500.00" properly. That changes the shape of every dish in every response. But last month's app, still on thousands of customers' phones, expects `priceNaira`. Change it, and their app breaks. Don't change it, and the new app can't move forward. That's what API versioning is for.

**Next:** [[backend/frameworks/net-http/03-designing-the-api-properly/022-versioning-1|Versioning 1: Breaking Changes and Presenters]]. What counts as a breaking change, the ways to say which version you want, and one service shown two ways.

## Related
<!-- bite: 046fdbfb-3d37-46c2-845c-d7d62703a573 -->

- [[backend/05-database-internals/13-migrations-on-a-live-table/index|Migrations on a Live Table]]: locks, the lock queue and `CONCURRENTLY`, in any framework
- [[backend/05-database-internals/02-indexes-2/index|Indexes 2]]: what every index costs, and finding unused ones
- [[backend/frameworks/net-http/03-designing-the-api-properly/020-indexes-and-query-plans-1|Previous: Indexes and Query Plans 1]]
- [[backend/frameworks/express/03-designing-the-api-properly/020-indexes-and-query-plans-2|The same lesson in Express]]

## About this lesson
<!-- bite: 8684b877-cfbf-4fd5-aac0-383fe7e1f233 -->
<!-- bite: 42add7d4-481e-44de-921f-8d3fdb02678b -->

- **Not run yet:** written on 2026-12-11 from the Express version, in Go terms, without running it (see the subject's live-run list). The plans shown are the expected ones.
- **Level:** Advanced. Lesson 21, part 2 of 2 on indexes and query plans, in [[backend/frameworks/net-http/index|net/http]]. Covers locks taken by `CREATE INDEX`, `CREATE INDEX CONCURRENTLY` and its costs, a migration runner that runs marked files outside a transaction, invalid indexes after a failed build, what every index costs on writes, finding unused indexes with `pg_stat_user_indexes` and when not to drop them, `DROP INDEX CONCURRENTLY`, and trigram indexes for `ILIKE '%...%'` tried with `enable_seqscan = off`. Written against Go 1.24 or later and PostgreSQL 17.
- **History:** planned from the [[backend/frameworks/express/index|Express]] lesson list on 2026-12-10; written on 2026-12-11.
