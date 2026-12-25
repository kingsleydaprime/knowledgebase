---
id: 64deb962-3a03-4159-a8ce-e24a0479d4c4
---

# Indexes and Query Plans 2: Live Tables, Unused Indexes and Search

**Changing a live table means changing its structure (adding an index, a column, a constraint) while the app keeps reading and writing it.**

## Before you start
<!-- bite: 266d0ffd-82a3-43cd-b35c-cf38a327df88 -->

You should have the seeded orders and the `orders_created_id_idx` you tried in [[backend/frameworks/fastapi/03-designing-the-api-properly/019-indexes-and-query-plans-1|Indexes and Query Plans 1]], and Data with PostgreSQL 1's migration runner (`scripts/migrate.py`).

After this lesson you will be able to:

1. Add an index on a live table with `CONCURRENTLY`, through the migration runner — a runner our subject does not teach this flag to yet, so you will add it.
2. Count what each index costs, and check which indexes are actually used.
3. Decide whether a search needs an index, and what kind.

## What changing a live table means
<!-- bite: 73f8c05e-e4d3-4583-9d4a-95550f335eae -->

Part 1 found the index the kitchen needs, and tried it inside a rolled-back transaction. Now it has to go on the real orders table, at lunchtime, with orders arriving every few seconds. So how do you add an index without making every new order wait? **Most such changes take a lock on the table, and while a change holds a lock, every query that needs a conflicting lock waits in line behind it.** On your laptop that's a pause you don't notice. On a busy table it's every customer's order hanging until the change finishes.

This is part 2 of 2. We add the kitchen's index without blocking orders, teach the migration runner how, count what indexes cost, and decide about search.

## Where we stopped
<!-- bite: 14835faa-b671-4b80-a87c-3a5fd75bcaf7 -->

Part 1 showed that "everything, oldest first" reads all 500,000 orders, and that `(created_at, id)` brings it down to 21. It also left the menu's price filter reading the whole (tiny) dishes table, with no index to blame or praise: this subject's migration `004` never created a `dishes_price_idx`, so there is no unused price index to remove this time — part 2's cost-counting will show what that situation looks like from the other side.

## Think of it like this
<!-- bite: c3fec2d2-dfad-42f4-8565-0f5d06c59c04 -->

Mama wants a new tab in the order book, "all orders by time". The quick way: take the book away from the counter for ten minutes, rewrite it, bring it back. Fast, but nobody can write an order for ten minutes.

The careful way: leave the book on the counter. Copy the slips into the new tab one by one while waiters keep writing. Then go back over the slips written while you were copying, and add those too. It takes longer, but the counter never closes.

That's `CREATE INDEX` against `CREATE INDEX CONCURRENTLY`.

**Where the picture stops working.** If Mama's careful copy goes wrong halfway, she can see the half-written tab and tear it out. If a concurrent index build fails, Postgres leaves the half-built index in place, marked invalid. It won't be used, but it's still there, and it still has to be removed by hand.

## Terms used in this lesson
<!-- bite: a49a5b98-184a-4cc3-bd90-dda7d20ce6e3 -->

1. **Lock**: This is Postgres's way of stopping two things from changing the same table or row at once. A plain `CREATE INDEX` locks the table against writes until it finishes.
2. **`CONCURRENTLY`**: This makes `CREATE INDEX` or `DROP INDEX` work without blocking writes. It's slower, and it can't run inside a transaction.
3. **Invalid index**: This is an index left behind by a failed concurrent build. Postgres keeps it up to date but never uses it.
4. **Trigram**: This is a group of three characters in a row. A trigram index lets Postgres search for text that appears anywhere in a value.

## Step 1: why the plain way blocks orders
<!-- bite: 450f3b0f-b585-478b-939c-6965a79fcb57 -->

A plain `CREATE INDEX orders_created_id_idx ON orders (created_at, id)` reads all 500,000 rows and builds the index. While it runs, it holds a lock that lets other queries **read** the table but not **write** it. Every `INSERT INTO orders` waits. On the seeded table that might be a second or two; on a real table of millions it's minutes, and every customer who taps "order" in that time sees a spinner, then a timeout.

`CREATE INDEX CONCURRENTLY` builds the index while writes carry on:

1. It reads the table once and builds the index from what it finds.
2. It reads again for the rows written during the first pass, and adds them.
3. It waits for any transaction that started before it to finish, then marks the index ready.

Two costs come with it. It's slower, because it reads the table twice and waits for old transactions (one forgotten open transaction in a `psql` window will hold it up). And **it can't run inside a transaction**, because it has to commit between its steps. That's a problem for our migration runner, which wraps every file in a transaction.

## Seeing the two ways to add an index
<!-- bite: bf4e8241-58e4-42b0-8022-77725367b359 -->

The same index added at lunchtime, with orders arriving, the plain way and the concurrent way.

![A plain CREATE INDEX locks the orders table against writes for the whole build, so orders placed during it wait until it finishes; CREATE INDEX CONCURRENTLY reads the table, reads again for the rows written during the first pass, waits for older transactions, and marks the index valid, while the same orders go straight in](../../../images/fa-concurrently.svg)

## Step 2: teach the runner about files that must not transact
<!-- bite: cded7d1a-dcd8-4ac6-84a1-748cb98b8eaf -->

Our runner from Data with PostgreSQL 1 wraps every migration file in `async with conn.transaction():`. A file that must not run in a transaction says so on its first line, and the runner gains the check. In `scripts/migrate.py`, the per-file loop becomes:

```python
for path in sorted(MIGRATIONS.glob("*.sql")):
    if path.name in applied:
        continue
    sql = path.read_text()
    no_transaction = sql.lstrip().startswith("-- migrate: no-transaction")
    if no_transaction:
        # One statement, sent on its own: CREATE INDEX CONCURRENTLY commits between its steps.
        await conn.execute(sql)
        await conn.execute(
            "INSERT INTO schema_migrations (name) VALUES ($1)", path.name
        )
        print(f"applied {path.name} (no transaction)")
    else:
        async with conn.transaction():
            await conn.execute(sql)
            await conn.execute(
                "INSERT INTO schema_migrations (name) VALUES ($1)", path.name
            )
        print(f"applied {path.name}")
```

Read it against the original runner in Data with PostgreSQL 1: same files, same recording, one new branch. The marker is checked on the stripped first text — our convention is that it is the file's **first line**, with nothing before it, so `sql.lstrip().startswith(...)` and a plain first-line check agree on every file we'll ever write; pick the first-line habit and keep files honest.

Two rules for those files, and they are rules, not suggestions:

1. **One statement per file.** asyncpg sends a parameterless multi-statement string as one simple query, which Postgres runs inside one hidden transaction — and `CONCURRENTLY` refuses that too. A comment line plus the single `CREATE INDEX CONCURRENTLY` is the whole file.
2. **If it fails, check for an invalid index before running it again.** The name isn't recorded, so the runner will try again, and `CREATE INDEX` will complain that the name already exists. Find leftovers with `SELECT indexrelid::regclass FROM pg_index WHERE NOT indisvalid;`, drop them with `DROP INDEX CONCURRENTLY`, then rerun.

Note what the `no_transaction` branch gives up, on purpose: the statement and its recording are no longer atomic together. If the recording insert somehow failed after a successful build, the runner would retry and hit the name-exists error — loud, not silent, which is the right failure direction for schema changes.

Now the migration itself. This subject's sequence so far is `001` dishes, `002` orders, `003` your description practice, `004` the Listing index — so this one is **`005`**:

`migrations/005_orders_created_index.sql`:

```sql
-- migrate: no-transaction
CREATE INDEX CONCURRENTLY orders_created_id_idx ON orders (created_at, id);
```

No `IF NOT EXISTS`: if an invalid leftover has the same name, `IF NOT EXISTS` would quietly skip the build and keep the broken index. Better to fail loudly.

```bash
uv run python scripts/migrate.py
# applied 005_orders_created_index.sql (no transaction)
```

## Step 3: what every index costs
<!-- bite: d8635a05-1356-417c-b22d-877e273b7094 -->

An index isn't free. Every `INSERT INTO orders` now writes the row **and** an entry in every index on `orders`: the primary key, `orders_dish_id_idx` (Data with PostgreSQL 1), `orders_status_created_id_idx` (Pagination, Filtering, Searching, Sorting and Field Selection 2) and now `orders_created_id_idx`. That's five writes for one order. Updates cost too: when the kitchen marks an order ready, Postgres writes a new version of the row, and the index that includes `status` gets a new entry (and if the new version doesn't fit on the same page, every index does). And every index takes disk space and memory that the table's own pages could use.

So an index has to earn its place by being used. Postgres counts every time each index is used:

```sql
SELECT relname AS table_name, indexrelname AS index_name, idx_scan AS times_used
  FROM pg_stat_user_indexes
 ORDER BY idx_scan;
```

Run the app for a while (browse the menu, page the kitchen, filter by price), then look. Two lessons in one output:

1. **`orders_created_id_idx` and `orders_status_created_id_idx` should show uses** once the kitchen pages have run — the plans from part 1 were not hypothetical.
2. **There is no `dishes_price_idx` row at all.** This subject never created one (check `004` again: only the orders index). The menu's price filter Seq Scans ~50 dishes, and it is *right* to: the whole table fits in a page or two, so reading it beats reading an index page and then the table page. Naming the absence matters more than mourning it — an index nobody needs is pure write cost, and the cheapest such index is the one you never add.

Before dropping any index that looks unused, three checks (the discipline matters even when the verdict is "keep"):

1. **Has it been counted for long enough?** The numbers restart when the statistics are reset, and each server keeps its own. Look over at least a full week of normal traffic.
2. **Does it enforce a rule?** A primary key or `UNIQUE` index stops bad data even if no query ever reads it. Never drop those for being "unused". (The `orders_dish_id_idx` also quietly serves foreign-key checks on delete — enforcement work, not query work.)
3. **Will the table grow?** Mama's menu won't reach thousands of dishes. If it did, the planner would start using a price index, and you'd add it back then — when a plan shows it's needed.

All four orders indexes pass those checks today, so this lesson drops nothing. If your statistics someday show a dead index over a week's traffic, the removal is the same careful shape, taught here so you recognise it:

```sql
-- migrate: no-transaction
DROP INDEX CONCURRENTLY <index_name>;
```

`DROP INDEX CONCURRENTLY` waits for queries using the index to finish instead of locking the table. On a 50-row table the plain `DROP` would be instant too, but writing it the careful way every time means you don't have to stop and think which tables are big.

## Seeing what an index costs
<!-- bite: 6b612698-910c-4fa5-a150-d06e83ecafce -->

One order written to a table with four indexes.

![Placing one order writes the row to the orders table and one entry to each of its four indexes, the primary key, dish_id, (status, created_at, id) and (created_at, id): five writes for every order, which is what every index costs on the write path](../../../images/fa-index-cost.svg)

## Step 4: does search need an index?
<!-- bite: 37e0179f-a463-4357-ac81-41b636050c91 -->

The menu's search is `name ILIKE '%egusi%'`. An ordinary B-tree index can't help a pattern that starts with `%`: the index is in alphabetical order, and "contains egusi" could be anywhere in the alphabet. On 50 dishes that doesn't matter, and `EXPLAIN` shows a `Seq Scan on dishes` reading one page. That's the right plan.

If Mama Put ever searched a big table (a catalogue of 100,000 products, or orders by customer name), the tool is a **trigram index**, from Postgres's `pg_trgm` extension:

```sql
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE INDEX CONCURRENTLY dishes_name_trgm_idx ON dishes USING gin (name gin_trgm_ops);
```

It breaks every name into trigrams, overlapping groups of three characters. The word "egusi" in "Pounded yam and egusi" gives `"  e"`, `" eg"`, `"egu"`, `"gus"`, `"usi"`, `"si "` (`pg_trgm` pads two spaces before each word and one after, so word edges become trigrams too). A search for `%egusi%` looks up the trigrams of the pattern, `egu`, `gus` and `usi`, finds the dishes that have all three, then **rechecks** each one against the real pattern, because a name could contain all three trigrams without containing "egusi" itself — "Begun gust usin salad" does exactly that.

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

`enable_seqscan = off` doesn't really forbid a Seq Scan; it makes it look very expensive, so you can check an index *can* be used. It's a testing switch, never a setting for the app. For Mama Put's 50 dishes, we don't ship the trigram index: part 1's rule says an index must earn its place, and this one wouldn't. (If you came from Express: same verdict, arrived by the same road — there, the trigram question sat next to an actual unused price index to drop; here the absence is the lesson.)

## Seeing a trigram search
<!-- bite: d973b34a-cdb3-4aa1-a0e0-62ddb4d65a34 -->

How `%egusi%` finds "Pounded yam and egusi" through trigrams.

![The pattern %egusi% gives the trigrams egu, gus and usi; the dish name "Pounded yam and egusi" holds all three and is a candidate; "Begun gust usin salad" also holds all three trigrams without containing egusi, so each candidate is rechecked against the real pattern before it is returned](../../../images/fa-trigram.svg)

## The Python in this lesson
<!-- bite: 071d4133-6cef-4cb7-b6f2-df9a73847600 -->

1. **`sql.lstrip().startswith("-- migrate: no-transaction")`**: `lstrip` removes leading whitespace; `startswith` checks the beginning of the remaining text. The marker must be at the very top of the file, which our files guarantee by construction.
2. **The branch before the transaction**: `no_transaction` files skip `async with conn.transaction():` entirely and send their one statement bare — the marker's whole job is choosing that branch in the runner we already had.
3. **`print(f"applied {path.name} (no transaction)")`**: An f-string with a conditional suffix written out as two branches (the print differs per branch, so the lesson spells both). The log line is how you confirm at a glance which files ran bare.
4. **`escape` nothing**: The no-transaction SQL is our own file content, never request data — the placeholder discipline from [[backend/frameworks/fastapi/02-the-core-backend/012-data-with-postgres-2|lesson 012]] applies to values from clients, and migration files are code, reviewed like code.

## Your project so far
<!-- bite: f4ff547a-d8bf-4aa3-b5d8-c5690c811b3d -->

```text
mama-put/
├── migrations/
│   └── 005_orders_created_index.sql   ← NEW: CREATE INDEX CONCURRENTLY (created_at, id),
│                                        run outside a transaction by the marker rule
├── scripts/
│   ├── migrate.py                 ← the loop now honours "-- migrate: no-transaction"
│   │                                 first-line files: one statement, sent bare, then recorded
│   └── seed-orders.sql            ← from Indexes and Query Plans 1
└── app/                           ← unchanged: this lesson is database-side only
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 96f5dbc5-2a75-4356-ba3a-168c4c138fea -->

1. **A plain `CREATE INDEX` on a busy table.** Every write waits for the whole build. Use `CONCURRENTLY`.
2. **`CONCURRENTLY` inside a transaction**, or in a file with other statements. Postgres refuses it. One statement, no `BEGIN`.
3. **Rerunning a failed concurrent build without looking.** It leaves an invalid index behind. Find it in `pg_index`, drop it, then rerun.
4. **Adding indexes "just in case".** Each one slows every write and takes memory. Add one when a plan shows it's needed.
5. **Dropping a "0 uses" index after one quiet afternoon**, or dropping a primary key or unique index because nothing reads it. Count for a week; keep the ones that enforce rules.
6. **Expecting a B-tree index to help `LIKE '%...%'`.** It can't. A trigram index can, when the table is big enough to need one.

## Check your understanding
<!-- bite: d452681f-c3fe-49df-bb8c-5a6efad70ce5 -->

Try each one before you open the answer.

1. <!-- q: open id="78546b64" -->
   Why does a plain `CREATE INDEX` on `orders` at lunchtime make customers' orders hang?

   <details><summary>Answer</summary>

   It holds a lock that lets queries read the table but not write it, for the whole build. Every `INSERT INTO orders` waits until the index is finished, which on a big table can be minutes.

   </details>

2. <!-- q: mcq id="27873eff" -->
   Why does the runner need the `-- migrate: no-transaction` marker for `005_orders_created_index.sql`?

   - [x] `CREATE INDEX CONCURRENTLY` can't run inside a transaction, and the runner wraps every other file in one
   - [ ] Indexes are never part of migrations
   - [ ] So the migration runs faster
   - [ ] So the index is built twice

   <details><summary>Answer</summary>

   A concurrent build commits between its steps, so Postgres refuses to run it inside `BEGIN ... COMMIT`. The marker tells the runner to send that one statement on its own — it is a new branch we teach the runner in this lesson, not something it always had.

   </details>

3. <!-- q: open id="7d46f5ce" -->
   A concurrent index build fails halfway. What does it leave behind, and what do you do before trying again?

   <details><summary>Answer</summary>

   An invalid index with that name, kept up to date but never used. Find it with `SELECT indexrelid::regclass FROM pg_index WHERE NOT indisvalid;`, drop it with `DROP INDEX CONCURRENTLY`, then run the migration again.

   </details>

4. <!-- q: gap id="e30e9129" answers="5|five" -->
   `orders` has four indexes: the primary key, `dish_id`, `(status, created_at, id)` and `(created_at, id)`. Inserting one order makes ___ writes: the row, plus one entry per index.

   <details><summary>Answer</summary>

   5: the row itself and one entry in each of the four indexes.

   </details>

5. <!-- q: mcq id="c3ea4b40" -->
   The menu price filter Seq Scans ~50 dishes and no `dishes_price_idx` exists in this subject. Which verdict is right?

   - [x] The Seq Scan is the right plan: the whole table fits in a page or two, so reading it beats reading an index and then the table — and no index was ever added to be dropped
   - [ ] The missing index is a bug; add `dishes_price_idx` immediately
   - [ ] The index exists but is invalid
   - [ ] The planner never uses indexes for `<=`

   <details><summary>Answer</summary>

   For a table this small, one read of the table beats a read of the index plus a read of the table. On a big table the same filter would use an index — which is when you'd add one, guided by a plan.

   </details>

6. <!-- q: open id="c23b2314" -->
   A trigram search for `%egusi%` finds dishes whose names hold the trigrams `egu`, `gus` and `usi`. Why must each match still be rechecked?

   <details><summary>Answer</summary>

   Holding all three trigrams doesn't prove the name contains "egusi" in one piece: they could appear in different words ("Begun gust usin…"). The index narrows the list; the recheck against the real pattern decides.

   </details>

## Practice
<!-- bite: fae39082-962f-4c36-b008-2e84803878d8 -->

1. Teach the runner the marker branch, then run `005`. Check with `\d orders` that the index is there and none is invalid.
2. While `005` runs on the seeded table, insert orders straight into the table from a second `psql` (the app would answer `kitchen-full` while the seed is in): `INSERT INTO orders (dish_id, quantity, total_naira) VALUES (1, 1, 1500);` a few times. Then do the same during a plain `CREATE INDEX` inside `BEGIN ... ROLLBACK`, and watch them wait.
3. Look at `pg_stat_user_indexes` after browsing the menu and the kitchen pages, and write down which indexes were used — including confirming there is no price index on dishes.
4. Try the trigram index inside `BEGIN ... ROLLBACK` with `enable_seqscan = off`, and read its plan.

**Done when** the migration applies with `(no transaction)` in its log line; the "everything, oldest first" page shows an `Index Scan using orders_created_id_idx` in its plan; inserts during the concurrent build didn't wait for it; and the statistics table shows the orders indexes earning their keep. Then `TRUNCATE orders;` to clear the seed.

## Before moving on
<!-- bite: e2e81767-98f8-4348-a655-a16a71935081 -->

Mama Put's indexes now match its real queries: the kitchen's two pages read 21 rows each, the runner can change a live table without stopping orders, and the index we *didn't* add (no price index, no trigram index) is understood as deliberately as the ones we did.

Now Mama has a new problem, and it's a happy one. Paystack works in **kobo**, not naira, and the phone app team wants prices as `{ amount, currency }` so they can show "₦1,500.00" properly. That changes the shape of every dish in every response. But last month's app, still on thousands of customers' phones, expects `price_naira`. Change it, and their app breaks. Don't change it, and the new app can't move forward. That's what API versioning is for.

**Next:** [[backend/frameworks/fastapi/03-designing-the-api-properly/021-versioning-1|Versioning 1]]. What counts as a breaking change, the ways to say which version you want, and one service shown two ways.

## Related
<!-- bite: 9ce93b6d-d1ec-436a-8225-32f35f7da6c7 -->

- [[backend/05-database-internals/13-migrations-on-a-live-table/index|Migrations on a Live Table]] — locks, the lock queue and `CONCURRENTLY`, in any framework
- [[backend/05-database-internals/02-indexes-2/index|Indexes 2]] — what every index costs, and finding unused ones
- [[backend/frameworks/fastapi/03-designing-the-api-properly/019-indexes-and-query-plans-1|Previous: Indexes and Query Plans 1]]

## About this lesson
<!-- bite: 7be161d0-48bf-4937-a245-f453200c0e09 -->

- **Not run yet:** written from [[backend/frameworks/express/03-designing-the-api-properly/020-indexes-and-query-plans-2|Indexes and Query Plans 2]] adapted to this subject's runner and index state, and not run. The runner-flag step is taught here (the lesson-011 runner gained the `-- migrate: no-transaction` branch in this lesson; it did not always have it), with one statement per flagged file. Migration added this lesson: **`005_orders_created_index.sql`** (next in this subject's sequence after `004_listing_indexes.sql`); no drop migration, because this subject never created the `dishes_price_idx` Express dropped — the absence is taught explicitly instead. Live-check risks: asyncpg sending the single-statement no-transaction file as written, invalid-index leftovers behaving as described, and `pg_stat_user_indexes` counts after a realistic browsing session.
- **Level:** Advanced. Part 2 of 2 on indexes and query plans, in [[backend/frameworks/fastapi/index|FastAPI]]. Covers locks taken by `CREATE INDEX`, `CREATE INDEX CONCURRENTLY` and its costs, extending the lesson-011 migration runner with a no-transaction marker, invalid indexes after a failed build, what every index costs on writes, finding used indexes with `pg_stat_user_indexes`, and trigram indexes for `ILIKE '%...%'` tried with `enable_seqscan = off`.
