---
id: 966dd0b9-0ad9-4b02-8d24-0205e290ff85
---

# Indexes and Query Plans 2: Live Tables, Unused Indexes and Search

**Building an index concurrently is building it while the table stays open for writing.**

## Before you start
<!-- bite: d691614a-087a-4dc4-a975-d946ef68bbf8 -->

You should have the seeded orders table and the four plans from [[backend/frameworks/drogon/03-designing-the-api-properly/022-indexes-and-query-plans-1|022 — Indexes and Query Plans 1]], and `db/migrate.sh` from [[backend/frameworks/drogon/02-the-core-backend/013-data-with-postgres-1|013 — Data with PostgreSQL 1]].

After this lesson you will be able to:

1. Add an index to a busy table without blocking orders.
2. Teach the migration runner about files that can't run in a transaction.
3. Work out what an index costs, and remove one that isn't used.
4. Decide whether a search needs an index.

## What changing a live table means
<!-- bite: 285ff101-b4f1-4161-be68-a5bc2c4bcc9c -->

The end-of-day page needs an index on `(created_at, id)`. The obvious thing is a new migration with `CREATE INDEX`.

But while Postgres builds it, it **locks the table against writing**. Customers can read, but every new order waits. On your laptop that's a second. On a table with a hundred million rows it could be many minutes, in the middle of lunch.

Postgres has a slower, politer way, and our migration runner can't use it yet. We'll fix the runner, add the index, then ask a harder question: which of our indexes shouldn't be there at all?

## Think of it like this
<!-- bite: 4fb3cd90-fcbb-47d3-973f-e2d9852eddef -->

The shop needs new shelves. You can close for a day, put them up and reopen. It's quick, and everybody is outside.

Or you stay open. You put up one shelf at a time, step aside for customers, and at the end you walk round again to catch what people moved while you worked. It takes longer, but nobody notices.

**Where the picture stops working:** if you give up halfway, a half-finished shelf is easy to see. A half-finished index sits there quietly. Postgres keeps updating it and never uses it.

## Terms used in this lesson
<!-- bite: 5d13f7f3-3157-4b5a-9b3e-216e5a3fd41e -->

1. **`CONCURRENTLY`**: This makes Postgres build or drop an index without blocking writes.
2. **Invalid index**: This is what's left when a concurrent build fails. It costs work and helps nobody.
3. **Trigram**: This is three characters in a row. "rice" contains "ric" and "ice".
4. **GIN index**: This is an index for values made of many small pieces, such as the trigrams in a name.

## Step 1: the polite way
<!-- bite: 89c0604d-cb42-4f60-b9ba-4eeb53004c04 -->

```sql
CREATE INDEX CONCURRENTLY orders_created_idx ON orders (created_at, id);
```

![A plain build makes three new orders wait until it ends, and a concurrent build lets them through and collects them in a second pass](../../../images/drogon4-concurrently.svg)

Postgres reads the table once and builds the index. Then it reads again to add whatever arrived meanwhile. That's why it's slower.

There's one condition: **it can't run inside a transaction**, because it has to commit between its steps. And our runner puts every file in one, with `--single-transaction`. Try it, and Postgres says `CREATE INDEX CONCURRENTLY cannot run inside a transaction block`.

## Step 2: teach the runner
<!-- bite: d3241130-c92d-417f-986e-76333c0e548e -->

A file that can't run in a transaction will say so on its first line. In `db/migrate.sh`, replace the block in braces with this:

```bash
    if head -n 1 "$file" | grep -qx -- '-- migrate: no-transaction'; then
        "${PSQL[@]}" < "$file"
        "${PSQL[@]}" -c "INSERT INTO schema_migrations (name) VALUES ('$name')"
    else
        {
            cat "$file"
            printf "INSERT INTO schema_migrations (name) VALUES ('%s');\n" "$name"
        } | "${PSQL[@]}" --single-transaction
    fi
```

1. **`grep -qx`** wants the whole line to match, and prints nothing.
2. **The file runs first**, on its own. If it fails, `set -e` stops the script, so the name isn't recorded.
3. **The name is recorded afterwards**, in a second command. That's a small gap, and the next step deals with it.

Every other migration still goes through the `else`, exactly as before.

## Step 2: the migration
<!-- bite: 91e3d891-7f63-4eff-bbf0-9d064706adb4 -->

`db/migrations/005_orders_created_index.sql`:

```sql
-- migrate: no-transaction
CREATE INDEX CONCURRENTLY orders_created_idx ON orders (created_at, id);
```

Keep **one statement per file**. There's no transaction any more, so if a second statement failed, the first would stay done and the file would still count as not applied.

You might want to write `IF NOT EXISTS`, to be safe. Don't. If a broken index is already there with that name, Postgres would say "it exists", skip the work and look happy. We want it to complain.

**Done when** `bash db/migrate.sh` prints `applied 005_orders_created_index.sql`, a second run applies nothing, and the end-of-day plan from [[backend/frameworks/drogon/03-designing-the-api-properly/022-indexes-and-query-plans-1|lesson 022]] shows an `Index Scan`.

## Step 2: when the build fails
<!-- bite: d331fe7e-f237-4c57-9eab-2087c807a880 -->

A concurrent build can stop halfway: you pressed Ctrl+C, or the disk filled up. There's no transaction to undo it, so a broken index stays behind. Look for one like this:

```sql
SELECT indexrelid::regclass AS broken FROM pg_index WHERE NOT indisvalid;
```

If a name comes back, remove it and run the migration again:

```sql
DROP INDEX CONCURRENTLY orders_created_idx;
```

And that small gap? If the script dies after the build but before the name is recorded, the next run says the index already exists. The query above comes back empty, so the index is good. Add the name to `schema_migrations` yourself and carry on.

## Step 3: what an index costs
<!-- bite: f0f1b945-bfcc-4138-845d-86e8a9cdf6aa -->

Reading gets faster. Writing gets slower, because each new order must also be written into **every** index on the table.

![One new order is written to the table and to each of its four indexes, which is five writes](../../../images/drogon4-index-cost.svg)

The `orders` table now has four: the primary key, `orders_dish_id_idx`, `orders_status_created_idx` and `orders_created_idx`. So one order is $1 + 4 = 5$ writes.

An update can be just as bad. `status` is in an index, so marking an order ready writes a new version of the row and a new entry in all four. So each index has to earn its place.

## Step 3: ask which ones are used
<!-- bite: 79c0d919-f242-4a1c-9b58-9c8899064ba5 -->

Postgres counts every time it uses an index:

```sql
SELECT relname AS table_name, indexrelname AS index_name, idx_scan AS times_used
  FROM pg_stat_user_indexes
 ORDER BY idx_scan;
```

Use the app for a while. Search the menu for "rice", open the kitchen's list, place an order. Then look again.

`dishes_name_trgm_idx`, the one we added for searching, will still say $0$. Nothing is broken. The menu has $47$ dishes, and they all fit in one page of the table. Reading one page is faster than opening an index to find out which page to read.

On a table this small, that index only costs.

## Step 3: remove it carefully
<!-- bite: 716b9c6b-28c9-4fc5-a03b-477e0162070f -->

An index with a $0$ beside it isn't always useless. Ask three things first:

1. **Have we counted long enough?** Something may use it only at the end of the month.
2. **Does it protect a rule?** A primary key or a `UNIQUE` index stops bad data, even if no query ever reads it.
3. **Will the table grow?** Mama won't have ten thousand dishes.

Ours passes all three. So here's `db/migrations/006_drop_dishes_name_index.sql`:

```sql
-- migrate: no-transaction
DROP INDEX CONCURRENTLY dishes_name_trgm_idx;
```

We leave the `pg_trgm` extension alone. It costs nothing when no index uses it.

**Done when** `006` is applied, and searching for "rice" still gives the same dishes. An index changes how fast you get the answer, never what the answer is.

## Step 4: how a trigram index would work
<!-- bite: 97021521-f891-4447-a2ab-321b0dd534ba -->

If the menu did have $100{,}000$ dishes, `name ILIKE '%rice%'` would be slow. A normal index can't help, because it's sorted from the first letter, and "rice" can be anywhere in the name.

A trigram index cuts every name into pieces of three characters, and remembers which names have each piece. To search for "rice", Postgres looks up "ric" and "ice", and keeps the names that have **both**.

![The search rice gives the pieces ric and ice: Ice cream has only one, Ofada rice has both and is kept, and Eric's ice cream has both but fails the final check](../../../images/drogon4-trigram.svg)

Then it checks each one against the real text. "Eric's ice cream" has both pieces, but in different places, so it's thrown out.

## Step 4: when the search is too short
<!-- bite: 5d2f04cc-3288-4507-95a2-24bf769e7fd7 -->

What about a search for "ri"? It has only two characters, so there's no piece of three to look up. The index can't help, and Postgres reads the whole table.

That's true however big the table is. So if you ever do need the index, also ask for at least three characters:

```cpp
if (!query.search.empty() && query.search.size() < 3)
    reader.fail("q", "q must be at least 3 characters");
```

Don't add it now. With $47$ dishes, a short search is fine.

Here's the whole decision in one line: **small table, no index; big table, trigram index and a minimum length.**

## Worked example 1: writes in a day
<!-- bite: 175fa4e5-aa76-4c1c-a498-7b2c288eec94 -->

**What we know.** Mama takes $2000$ orders a day. `orders` has $4$ indexes. Someone wants to add $2$ more.

**Unknown.** The extra writes each day $= ?$

$$
\begin{aligned}
\text{now} &= 2000 \times (1 + 4) = 10000 \\
\text{then} &= 2000 \times (1 + 6) = 14000 \\
\text{extra} &= 14000 - 10000 = \mathbf{4000}
\end{aligned}
$$

![2000 orders a day cost 10000 writes with 4 indexes and 14000 with 6](../../../images/drogon4-writes-day.svg)

**In words.** The orders didn't change, but there's $40\%$ more writing. That's worth paying only if something reads those indexes.

## Worked example 2: how long are orders blocked?
<!-- bite: f290dfee-125e-4da8-96fd-9fa857269049 -->

**What we know.** A plain build reads $500{,}000$ rows a second, and the table has $30$ million. Orders arrive every $4$ seconds.

**Unknown.** The orders that must wait $= ?$

$$
\begin{aligned}
\text{build time} &= 30000000 \div 500000 = 60\ \text{seconds} \\
\text{waiting} &= 60 \div 4 = \mathbf{15}
\end{aligned}
$$

![A build of 60 seconds with an order every 4 seconds leaves 15 orders waiting, and a concurrent build leaves none](../../../images/drogon4-blocked.svg)

**In words.** Fifteen customers stare at a spinner for up to a minute. With `CONCURRENTLY` the build takes perhaps twice as long, and nobody waits.

## Worked example 3: counting the pieces
<!-- bite: 082ea147-75b0-49ed-896e-ecd92bc8c9f5 -->

**What we know.** A word of $n$ characters has $n - 2$ pieces of three in a row.

**Unknown.** The pieces in "beans", "rice" and "ri" $= ?$

$$
\begin{aligned}
\text{beans} &= 5 - 2 = \mathbf{3} \\
\text{rice} &= 4 - 2 = \mathbf{2} \\
\text{ri} &= 2 - 2 = \mathbf{0}
\end{aligned}
$$

![Beans gives bea, ean and ans, rice gives ric and ice, and ri gives none](../../../images/drogon4-pieces.svg)

**In words.** More pieces make a sharper search, because a name must have all of them. With none, there's nothing to look up. (`pg_trgm` also stores pieces with spaces for the start and end of each word. They don't help a search for the middle of a word.)

## Common mistakes
<!-- bite: a19afea3-6a51-40e6-a6f1-6b16d6d46df5 -->

1. **A plain `CREATE INDEX` on a busy table.** Every write waits until it's done.
2. **Two statements in a no-transaction file.** One can succeed while the other fails, and nothing undoes it.
3. **Adding `IF NOT EXISTS` to a concurrent build.** It hides a broken index.
4. **Dropping a `UNIQUE` index because nothing reads it.** Its job is to refuse duplicates.
5. **Leaving a transaction open in another window.** A concurrent build waits for it, perhaps all night.

## Check your understanding
<!-- bite: 0d5a888a-915c-4597-ac90-b5eb75a96366 -->

Try each one before you open the answer.

1. <!-- q: mcq id="60a9d4f2" -->
   Why can't a migration runner that wraps every file in a transaction run `CREATE INDEX CONCURRENTLY`?

   - [ ] Transactions can't contain `CREATE`
   - [x] The build has to commit between its own steps
   - [ ] The index would be too big for a transaction
   - [ ] Only the app may create indexes

   <details><summary>Answer</summary>

   Plain `CREATE INDEX` works well in a transaction. The concurrent one needs several, so Postgres refuses to start inside yours.

   </details>

2. <!-- q: mcq id="bd3e7815" -->
   A concurrent build on a school's `students` table failed halfway last night. What's true this morning?

   - [ ] Nothing is left behind
   - [ ] The index works, but slowly
   - [x] A broken index is still there, and it must be dropped before trying again
   - [ ] The table is locked

   <details><summary>Answer</summary>

   There was no transaction to undo it. Find it with `NOT indisvalid` in `pg_index`, drop it, then build again.

   </details>

3. <!-- q: mcq id="37c0f6ab" -->
   Which index is it wrong to drop, even though `idx_scan` is $0$ for a year?

   - [x] A `UNIQUE` index on `email`
   - [ ] An index on `nickname`
   - [ ] A trigram index on a table with $20$ rows
   - [ ] A second index on the same column

   <details><summary>Answer</summary>

   It stops two accounts from using one email. That work isn't counted as a scan.

   </details>

4. <!-- q: gap id="9f12b5e8" answers="writes" -->
   A plain `CREATE INDEX` lets other queries read the table, but it blocks ___ until it finishes.

   <details><summary>Answer</summary>

   Writes. Every `INSERT`, `UPDATE` and `DELETE` on that table waits.

   </details>

5. <!-- q: open id="c8740ade" -->
   A teammate wants an index on every column "to be safe". What would you say about a table that receives thousands of new rows an hour?

   <details><summary>Answer</summary>

   Every new row has to be written into every index, so ten indexes mean eleven writes. They also fill the memory that the data itself needs. Add an index for a query you've seen being slow, check that the plan uses it, and remove the ones nothing uses.

   </details>

## Check your understanding: worked problems
<!-- bite: 1c13b911-ef6f-4a71-b063-6a08e71fa1b2 -->

1. <!-- q: exact id="1da5c7e3" answer="4800" -->
   A table gets $800$ new rows a day and has $5$ indexes. How many writes is that a day, counting the table itself?

   <details><summary>Answer</summary>

   Each row is $1 + 5 = 6$ writes, and $800 \times 6 = \mathbf{4800}$.

   </details>

2. <!-- q: exact id="f46e09b2" answer="9" -->
   A plain index build takes $45$ seconds. A new payment arrives every $5$ seconds. How many payments have to wait?

   <details><summary>Answer</summary>

   $45 \div 5 = \mathbf{9}$.

   </details>

3. <!-- q: exact id="80b2d3c6" answer="5" -->
   How many pieces of three characters in a row are there in the word "chicken"?

   <details><summary>Answer</summary>

   It has $7$ characters, so $7 - 2 = \mathbf{5}$: chi, hic, ick, cke, ken.

   </details>

4. <!-- q: exact id="55f8e1a0" answer="3000" -->
   A table with $6$ indexes gets $1500$ new rows a day. You drop $2$ indexes that nothing uses. How many writes a day do you save?

   <details><summary>Answer</summary>

   Each dropped index saves one write for every row: $1500 \times 2 = \mathbf{3000}$.

   </details>

## Practice
<!-- bite: 406c4503-a179-418f-9deb-10d44d2de515 -->

1. **Break a build.** In `psql`, start a concurrent build of `test_idx` on `orders (quantity)` and press Ctrl+C at once. Find the broken index, and drop it.
2. **Clean up.** Run `TRUNCATE orders;`, so the kitchen is open again.
3. **Feel the lock.** Run `BEGIN; CREATE INDEX test_idx ON orders (quantity);` and don't commit. Place an order with `curl`, and watch it wait. Then type `ROLLBACK;`.

**Done when** you've found a broken index with the query above, and you've seen an order wait for an index, then get its 201.

## Your project so far
<!-- bite: 62ac9868-4268-4562-b8e1-4af8ee24bc32 -->

```text
mama-put-api/
└── db/
    ├── migrate.sh                          ← knows "-- migrate: no-transaction"
    ├── migrations/
    │   ├── 001 to 004                      ← as before
    │   ├── 005_orders_created_index.sql    ← NEW: built concurrently
    │   └── 006_drop_dishes_name_index.sql  ← NEW: an index that only cost
    └── seed-orders.sql
```

The C++ hasn't changed, and the API still has $16$ operations.

## Before moving on
<!-- bite: c4604325-79b6-4be5-92c3-9fbe1c9ea58a -->

The API is now correct and fast, and people have started building on it. A phone app reads `priceNaira`. Now the payments team wants prices in kobo. If you change that field, every phone with the old app shows an empty price. What do you do?

**Next:** [[backend/frameworks/drogon/03-designing-the-api-properly/024-versioning-1|024 — Versioning 1: Breaking Changes and Presenters]].

## Related
<!-- bite: 3000b231-26dd-49bc-97d7-3683933b3974 -->

- [[backend/frameworks/net-http/03-designing-the-api-properly/021-indexes-and-query-plans-2|The same step in Go]] — the runner is Go code there, with the same first line
- [[backend/frameworks/aspnet-core/03-designing-the-api-properly/022-indexes-and-query-plans-2|The same step in ASP.NET Core]]
- [[backend/frameworks/drogon/03-designing-the-api-properly/022-indexes-and-query-plans-1|022 — Indexes and Query Plans 1]] — how to see whether an index is used

## About this lesson
<!-- bite: b5997310-4ed1-48fc-addb-130f3dadee2c -->

- **Not run yet:** written on 2026-12-22. Still to check: `migrate.sh` applies 005 and 006 outside a transaction and 001–004 inside one, a failed build stops the script without recording its name, and `dishes_name_trgm_idx` shows no scans on a small menu. The build speed in worked example 2 is a made-up round number. The arithmetic is asserted in `scripts/diagrams/drogon_batch4.py`.
- **Level:** Intermediate. Part of [[backend/frameworks/drogon/index|Drogon]]. Covers `CREATE INDEX CONCURRENTLY` through the runner, what every index costs, and trigram search.
