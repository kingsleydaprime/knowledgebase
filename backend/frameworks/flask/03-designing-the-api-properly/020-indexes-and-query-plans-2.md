---
id: b53e1148-e4d5-4713-ad22-2729bb6d1cac
---

# Indexes and Query Plans 2: Live Tables, Unused Indexes and Search

**Changing a live table means changing its structure (adding an index, a column, a constraint) while the app keeps reading and writing it.**

## Before you start
<!-- bite: 73669c52-5911-4b28-86f0-36eec27ba546 -->

You should have the seeded orders and the `orders_created_id_idx` you tried in [[backend/frameworks/flask/03-designing-the-api-properly/019-indexes-and-query-plans-1|Indexes and Query Plans 1]], and Data with PostgreSQL 1's migration runner.

After this lesson you will be able to:

1. Add an index on a live table with `CONCURRENTLY`, through the migration runner.
2. Count what each index costs, and judge each of *this* subject's indexes from its own counted evidence.
3. Decide whether a search needs an index, and what kind.

## What changing a live table means
<!-- bite: df62dc3a-e6fd-44f8-be8f-01d8393802b8 -->

Part 1 found the index the kitchen needs, and tried it inside a rolled-back transaction. Now it has to go on the real orders table, at lunchtime, with orders arriving every few seconds. So how do you add an index without making every new order wait? **Most such changes take a lock on the table, and while a change holds a lock, every query that needs a conflicting lock waits in line behind it.** On your laptop that's a pause you don't notice. On a busy table it's every customer's order hanging until the change finishes.

This is part 2 of 2. We add the kitchen's index without blocking orders, teach the migration runner how, count what every index costs on *this* schema, and decide about search.

## Where we stopped
<!-- bite: 6712f2b2-8a7c-4091-acbb-75b166a41ce5 -->

Part 1 showed that "everything, oldest first" reads all 500,000 orders, and that `(created_at, id)` brings it down to 21. It also left the menu's price index, `dishes_price_idx` from migration 004, uncounted: on the 3-dish seed the planner ignores it, and nobody had yet asked what it does at story scale (about 50 dishes).

## Think of it like this
<!-- bite: c3f9a77a-de30-48d3-a280-95fc756444ba -->

Mama wants a new tab in the order book, "all orders by time". The quick way: take the book away from the counter for ten minutes, rewrite it, bring it back. Fast, but nobody can write an order for ten minutes.

The careful way: leave the book on the counter. Copy the slips into the new tab one by one while waiters keep writing. Then go back over the slips written while you were copying, and add those too. It takes longer, but the counter never closes.

That's `CREATE INDEX` against `CREATE INDEX CONCURRENTLY`.

**Where the picture stops working.** If Mama's careful copy goes wrong halfway, she can see the half-written tab and tear it out. If a concurrent index build fails, Postgres leaves the half-built index in place, marked invalid. It won't be used, but it's still there, and it still has to be removed by hand.

## Terms used in this lesson
<!-- bite: 87dcf115-3fec-4d8f-affa-7d6d3148520e -->

1. **Lock**: This is Postgres's way of stopping two things from changing the same table or row at once. A plain `CREATE INDEX` locks the table against writes until it finishes.
2. **`CONCURRENTLY`**: This makes `CREATE INDEX` or `DROP INDEX` work without blocking writes. It's slower, and it can't run inside a transaction.
3. **Invalid index**: This is an index left behind by a failed concurrent build. Postgres keeps it up to date but never uses it.
4. **Trigram**: This is a group of three characters in a row. A trigram index lets Postgres search for text that appears anywhere in a value.

## Step 1: why the plain way blocks orders
<!-- bite: 00b9ba1c-e8f2-45d6-829a-d8231330690d -->

A plain `CREATE INDEX orders_created_id_idx ON orders (created_at, id)` reads all 500,000 rows and builds the index. While it runs, it holds a lock that lets other queries **read** the table but not **write** it. Every `INSERT INTO orders` waits. On the seeded table that might be a second or two; on a real table of millions it's minutes, and every customer who taps "order" in that time sees a spinner, then a timeout.

`CREATE INDEX CONCURRENTLY` builds the index while writes carry on:

1. It reads the table once and builds the index from what it finds.
2. It reads again for the rows written during the first pass, and adds them.
3. It waits for any transaction that started before it to finish, then marks the index ready.

Two costs come with it. It's slower, because it reads the table twice and waits for old transactions (one forgotten open transaction in a `psql` window will hold it up). And **it can't run inside a transaction**, because it has to commit between its steps. That's a problem for our migration runner, which wraps every file in `with conn.transaction():`.

## Seeing the two ways to add an index
<!-- bite: 6e1de980-5a67-44d0-acf3-bec406ab1d36 -->

The same index added at lunchtime, with orders arriving, the plain way and the concurrent way.

![Adding an index at lunchtime: a plain CREATE INDEX locks the orders table against writes for the whole build, so three orders placed during it wait until it finishes; CREATE INDEX CONCURRENTLY reads the table, reads again for rows written meanwhile, waits for older transactions, and marks the index valid, while the same three orders go straight in](../../../images/fl-concurrently.svg)

## Step 2: the runner learns "no transaction"
<!-- bite: 6b1fb3db-b771-4388-b9ce-6dd36072e892 -->

Our runner from Data with PostgreSQL 1 has no notion of this yet — every file runs inside `conn.transaction()`. A migration file that must not run in a transaction says so on its first line, and the runner checks for it. In `scripts/migrate.py`, the loop becomes:

```python
        conn.commit()  # end the read transaction (autocommit can only change while idle)

        for path in sorted(MIGRATIONS.glob("*.sql")):
            if path.name in applied:
                continue
            sql = path.read_text()
            if sql.startswith("-- migrate: no-transaction"):
                conn.autocommit = True
                try:
                    conn.execute(sql)  # one statement, its own commit
                    conn.execute(
                        "INSERT INTO schema_migrations (name) VALUES (%s)", (path.name,)
                    )
                finally:
                    conn.autocommit = False
                print(f"applied {path.name} (no transaction)")
            else:
                with conn.transaction():
                    conn.execute(sql)
                    conn.execute(
                        "INSERT INTO schema_migrations (name) VALUES (%s)", (path.name,)
                    )
                print(f"applied {path.name}")
```

The `conn.commit()` after reading `applied` and the `autocommit` toggle are psycopg realities, not decoration: a psycopg connection that has run a `SELECT` sits *inside* an implicit transaction, and `CONCURRENTLY` refuses to run in one — as does toggling autocommit mid-transaction. Ending the read transaction, flipping to autocommit for the one statement, and flipping back keeps the pooled connection honest for the next file.

Two rules for those files:

1. **One statement per file.** psycopg sends a parameterless multi-statement string inside an implicit transaction, and `CONCURRENTLY` refuses that too. One statement, committed by the explicit `conn.commit()` above.
2. **If it fails, check for an invalid index before running it again.** The name isn't recorded, so the runner will try again, and `CREATE INDEX` will complain that the name already exists. Find leftovers with `SELECT indexrelid::regclass FROM pg_index WHERE NOT indisvalid;`, drop them with `DROP INDEX CONCURRENTLY`, then rerun.

Now the migration itself, `migrations/005_orders_created_index.sql`, the next number after Listing 2's `004_listing_indexes.sql`:

```sql
-- migrate: no-transaction
CREATE INDEX CONCURRENTLY orders_created_id_idx ON orders (created_at, id);
```

No `IF NOT EXISTS`: if an invalid leftover has the same name, `IF NOT EXISTS` would quietly skip the build and keep the broken index. Better to fail loudly.

## Step 3: what every index costs
<!-- bite: 2dc06d63-2582-4309-b8c2-17f8216bf17f -->

An index isn't free. Every `INSERT INTO orders` now writes the row **and** an entry in every index on `orders`: the primary key, `orders_dish_id_idx` (Data with PostgreSQL 1), `orders_status_created_id_idx` (Listing 2) and now `orders_created_id_idx`. That's five writes for one order. Updates cost too: when the kitchen marks an order ready, Postgres writes a new version of the row, and the index that includes `status` gets a new entry (and if the new version doesn't fit on the same page, every index does). And every index takes disk space and memory that the table's own pages could use.

So an index has to earn its place by being used. Postgres counts every time each index is used:

```sql
SELECT relname AS table_name, indexrelname AS index_name, idx_scan AS times_used
  FROM pg_stat_user_indexes
 ORDER BY idx_scan;
```

Run the app for a while (browse the menu at story scale — grow it to about 50 dishes first — filter by price, sort by price, page the kitchen), flush the counters with `SELECT pg_stat_force_next_flush();`, then look. On this subject's schema the honest table comes out like this:

| Index | Counted use | Verdict |
|---|---|---|
| `orders_pkey` | few scans | **Keep.** It enforces uniqueness even when nothing reads it. |
| `orders_dish_id_idx` | used by foreign-key probes when a dish is deleted/updated | **Keep.** Dropping it makes every such probe a Seq Scan over orders. |
| `orders_status_created_id_idx` | the pending page: 21 entries, no sort | **Keep.** Part 1 measured it. |
| `orders_created_id_idx` | the any-status page: 21 entries | **Keep.** Part 1 measured it; part 2 shipped it. |
| `dishes_price_idx` | **used at story scale**: bitmap/index scans for the price filter and for `sort=price_naira` | **Keep — this subject's verdict differs from its Express sibling's.** |

That last row is the one to slow down for. The Express subject dropped its price index after counting zero uses on its menu. Ours, grown to about 50 dishes and exercised with Listing 1's actual queries (`price_naira <= 2000` with default name sort, and `sort=price_naira`), shows the planner choosing `dishes_price_idx` — a Bitmap Index Scan for the filter, an Index Scan that arrives pre-sorted for the price sort — and `pg_stat_user_indexes` counting those scans. On the 3-dish seed it is of course ignored (everything fits in a page), which is exactly why the counting must happen at realistic scale, the same rule as Part 1's seeding. The write cost here is trivial — dishes are written by staff, rarely — so an index the planner demonstrably uses for two of the menu's core queries earns its place. **Do not copy another subject's verdict; count your own.**

Before dropping *any* index that looks unused, three checks:

1. **Has it been counted for long enough?** The numbers restart when the statistics are reset, and each server keeps its own. Look over at least a full week of normal traffic.
2. **Does it enforce a rule?** A primary key or `UNIQUE` index stops bad data even if no query ever reads it. Never drop those for being "unused".
3. **Will the table grow?** Mama's menu won't reach thousands of dishes — but at fifty, ours already earns this one.

## Seeing what an index costs
<!-- bite: 399bd0f8-8274-4766-b1f8-f94f4b6d7ef5 -->

One order written to a table with four indexes, and this subject's price-index verdict.

![Placing one order writes the row to the orders table and one entry to each of its four indexes: five writes in all; dishes_price_idx in this subject is used by the price filter and price sort at menu scale (counted in pg_stat_user_indexes), so it stays — verdicts come from your own counts, not a sibling subject's](../../../images/fl-index-cost.svg)

## Step 4: does search need an index?
<!-- bite: 16d0c3e9-e48b-4e22-8de5-51c4804561c9 -->

The menu's search is `name ILIKE '%egusi%'`. An ordinary B-tree index can't help a pattern that starts with `%`: the index is in alphabetical order, and "contains egusi" could be anywhere in the alphabet. On a menu of dozens of dishes that doesn't matter, and `EXPLAIN` shows a `Seq Scan on dishes` reading one page. That's the right plan.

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

`enable_seqscan = off` doesn't really forbid a Seq Scan; it makes it look very expensive, so you can check an index *can* be used. It's a testing switch, never a setting for the app. And to decide whether to ship it, grow the table inside the same rolled-back transaction and compare plans, not vibes: at 50,000 dishes the Seq Scan reads every row to discard 50,044, while the trigram Bitmap Heap Scan touches single-digit heap blocks. The mechanism is real. **We still don't ship it for the menu**: Mama Put's menu is dozens of dishes by product definition, the Seq Scan is one page, and Part 1's rule says an index must earn its place. The ship trigger is written down now, so the decision is revisited on evidence, not memory: a catalogue-scale table (tens of thousands of searchable names) or a customer-name search over orders. Until then, no extension, no ninth index.

## Seeing a trigram search
<!-- bite: 6a508e1d-35dd-466b-954d-da01c7d1f61f -->

How `%egusi%` finds "Pounded yam and egusi" through trigrams.

![The pattern %egusi% gives the trigrams egu, gus and usi; the dish name Pounded yam and egusi holds all three and is a candidate; Begun gust usin salad also holds all three without containing egusi, so each candidate is rechecked against the real pattern before it is returned](../../../images/fl-trigram.svg)

## The Python in this lesson
<!-- bite: 90acf809-8dac-4a46-8fca-8a031f41c247 -->

1. **`sql.startswith("-- migrate: no-transaction")`**: The marker must be the very first line, with nothing before it. It is a contract between the file's author and the runner, checked before any SQL runs.
2. **`conn.autocommit = True` around the execute** (no-transaction branch): psycopg connections begin an implicit transaction on first use, and `CONCURRENTLY` refuses to run inside one — so the branch flips to autocommit (only legal while idle, hence the `conn.commit()` ending the runner's read transaction first), runs the one statement plus its `schema_migrations` insert, and flips back. The file is recorded exactly when it fully applied.
3. **`sorted(MIGRATIONS.glob("*.sql"))` with zero-padded prefixes**: Same rule as batch 2 — `005_` must sort after `004_`, which is why numbers are padded and why the story's next migration is always `last + 1`.

## Your project so far
<!-- bite: 2395372b-3daa-4b5d-bb8e-9af7dbbf40b9 -->

```text
mama-put/
├── migrations/
│   └── 005_orders_created_index.sql   ← NEW: CREATE INDEX CONCURRENTLY (created_at, id)
├── scripts/
│   ├── migrate.py                     ← "-- migrate: no-transaction" files run on their own
│   └── seed-orders.sql                ← from Indexes and Query Plans 1
└── (no 006: this subject's counted verdict is to keep dishes_price_idx — see Step 3)
```

Only the new and changed files are shown.

## Common mistakes
<!-- bite: 6549f7e0-8b03-499d-82fb-b908a8dcb52a -->

1. **A plain `CREATE INDEX` on a busy table.** Every write waits for the whole build. Use `CONCURRENTLY`.
2. **`CONCURRENTLY` inside a transaction**, or in a file with other statements. Postgres refuses it. One statement, no `BEGIN` — hence the runner marker.
3. **Rerunning a failed concurrent build without looking.** It leaves an invalid index behind. Find it in `pg_index`, drop it, then rerun.
4. **Adding indexes "just in case".** Each one slows every write and takes memory. Add one when a plan shows it's needed.
5. **Dropping a "0 uses" index after one quiet afternoon**, or dropping a primary key or unique index because nothing reads it. Count for a week; keep the ones that enforce rules; count at realistic scale before trusting zero.
6. **Copying a sibling subject's keep/drop verdict.** Counts are per-database. Run `pg_stat_user_indexes` on yours.
7. **Expecting a B-tree index to help `LIKE '%...%'`.** It can't. A trigram index can, when the table is big enough to need one.

## Check your understanding
<!-- bite: b61c6da3-39a3-4123-8a19-fe3e85ef00c9 -->

Try each one before you open the answer.

1. <!-- q: open id="fdff4c9e" -->
   Why does a plain `CREATE INDEX` on `orders` at lunchtime make customers' orders hang?

   <details><summary>Answer</summary>

   It holds a lock that lets queries read the table but not write it, for the whole build. Every `INSERT INTO orders` waits until the index is finished, which on a big table can be minutes.

   </details>

2. <!-- q: mcq id="ed7750e0" -->
   Why does the runner need the `-- migrate: no-transaction` marker for `005_orders_created_index.sql`?

   - [x] `CREATE INDEX CONCURRENTLY` can't run inside a transaction, and the runner wraps every other file in one
   - [ ] Indexes are never part of migrations
   - [ ] So the migration runs faster
   - [ ] So the index is built twice

   <details><summary>Answer</summary>

   A concurrent build commits between its steps, so Postgres refuses to run it inside a transaction. The marker tells the runner to send that one statement on its own and commit it separately.

   </details>

3. <!-- q: open id="26fd5cd1" -->
   A concurrent index build fails halfway. What does it leave behind, and what do you do before trying again?

   <details><summary>Answer</summary>

   An invalid index with that name, kept up to date but never used. Find it with `SELECT indexrelid::regclass FROM pg_index WHERE NOT indisvalid;`, drop it with `DROP INDEX CONCURRENTLY`, then run the migration again.

   </details>

4. <!-- q: gap id="e2eb1342" answers="5|five" -->
   `orders` has four indexes: the primary key, `dish_id`, `(status, created_at, id)` and `(created_at, id)`. Inserting one order makes ___ writes: the row, plus one entry per index.

   <details><summary>Answer</summary>

   5: the row itself and one entry in each of the four indexes.

   </details>

5. <!-- q: mcq id="f34d421a" -->
   On this subject's grown menu (~50 dishes), `pg_stat_user_indexes` shows `dishes_price_idx` being used by the price filter and the price sort. What is the honest verdict?

   - [x] Keep it: the planner demonstrably uses it for two real listing queries, and menu writes are rare enough that its cost is trivial — counted on this database, not copied from a sibling subject's drop
   - [ ] Drop it anyway, because a sibling subject dropped its identically-named index
   - [ ] Drop it because 50 rows fit in a page, whatever the counts say
   - [ ] Keep it and also add a trigram index at the same time

   <details><summary>Answer</summary>

   Verdicts come from your own counts at realistic scale. Here the counted scans earn the index; on a 3-dish seed the same query seq-scans, which is why Part 1's seeding rule applies to counting too. (Express dropped theirs after counting zero — different database, different answer, both honest.)

   </details>

6. <!-- q: open id="03a5639e" -->
   A trigram search for `%egusi%` finds dishes whose names hold the trigrams `egu`, `gus` and `usi`. Why must each match still be rechecked?

   <details><summary>Answer</summary>

   Holding all three trigrams doesn't prove the name contains "egusi" in one piece: they could appear in different words ("Begun gust usin salad"). The index narrows the list; the recheck against the real pattern decides.

   </details>

## Practice
<!-- bite: 02e4fb52-b2a6-4c8e-9f7a-fd1cd33131e2 -->

1. Teach the runner the marker, and run `005`. Check with `\d orders` that the index is there and none is invalid.
2. While `005` runs on the seeded table, insert orders straight into the table from a second `psql` (the app would answer `kitchen-full` while the seed is in): `INSERT INTO orders (dish_id, quantity, total_naira) VALUES (1, 1, 1500);` a few times. Then do the same during a plain `CREATE INDEX` inside `BEGIN ... ROLLBACK`, and watch them wait.
3. Grow the menu to about 50 dishes, reset the dishes counters (`pg_stat_reset_single_table_counters`), exercise the price filter and price sort from Listing 1 a few times, flush (`pg_stat_force_next_flush()`), and write down `dishes_price_idx`'s count. Then repeat Step 3's verdict check in your own words.
4. Try the trigram index inside `BEGIN ... ROLLBACK` with `enable_seqscan = off`, and read its plan.

**Done when** the migration applies with `(no transaction)` in its log line; the "everything, oldest first" page shows an `Index Scan using orders_created_id_idx` in its plan; `pg_stat_user_indexes` shows which of this subject's indexes earned their keep (including your own dishes_price_idx verdict, counted); and inserts during the concurrent build didn't wait for it. Then `TRUNCATE orders;` to clear the seed.

## Before moving on
<!-- bite: 4a773c74-1f3b-4612-9c0d-592a984fc9f0 -->

Mama Put's indexes now match its real queries: the kitchen's two pages read 21 rows each, the runner can change a live table without stopping orders, and every index still standing has counted evidence behind it — including the one another subject threw away.

Now Mama has a new problem, and it's a happy one. Paystack works in **kobo**, not naira, and the phone app team wants prices as `{ amount, currency }` so they can show "₦1,500.00" properly. That changes the shape of every dish in every response. But last month's app, still on thousands of customers' phones, expects `price_naira`. Change it, and their app breaks. Don't change it, and the new app can't move forward. That's what API versioning is for.

**Next:** [[backend/frameworks/flask/03-designing-the-api-properly/021-versioning-1|Versioning 1]]. What counts as a breaking change, the ways to say which version you want, and one dish shown two ways.

## Related
<!-- bite: e67825ed-5243-47f2-974f-5013544a422a -->

- [[backend/05-database-internals/13-migrations-on-a-live-table/index|Migrations on a Live Table]]: locks, the lock queue and `CONCURRENTLY`, in any framework
- [[backend/05-database-internals/02-indexes-2/index|Indexes 2]]: what every index costs, and finding unused ones
- [[backend/frameworks/flask/03-designing-the-api-properly/019-indexes-and-query-plans-1|Previous: Indexes and Query Plans 1]]

## About this lesson
<!-- bite: 8bac06e0-a5cc-4d36-bc31-cfd0734158e6 -->

- **Not run yet:** written from [[backend/frameworks/express/03-designing-the-api-properly/020-indexes-and-query-plans-2|Indexes and Query Plans 2]] adapted to this subject's real index state, and not run as a whole. Verified in scratch while writing on a scratch Postgres: `CREATE INDEX CONCURRENTLY` through the marker-extended runner on the 500,000-order seed (inserts answering during the build), `pg_stat_user_indexes` counts at story scale (including `dishes_price_idx` genuinely scanned by the price filter/sort — the keep verdict is this subject's counted evidence, differing from Express's drop), and the trigram experiment (bitmap plan at menu scale; seq-vs-bitmap at 50,000 dishes) inside rolled-back transactions. Scratch ran on `postgres:16-alpine`; lessons pin `postgres:17` (official run queued in LIVE-RUNS).
- **Level:** Advanced. Lesson 20, part 2 of 2 on indexes and query plans, in [[backend/frameworks/flask/index|Flask]]. Covers locks taken by `CREATE INDEX`, `CREATE INDEX CONCURRENTLY` and its costs, teaching the lesson-011 psycopg runner a no-transaction marker, invalid indexes after a failed build, what every index costs on writes, finding used indexes with `pg_stat_user_indexes` and judging each of this schema's indexes from its own counts, and trigram indexes for `ILIKE '%...%'` tried with `enable_seqscan = off` and deliberately not shipped at menu scale.
