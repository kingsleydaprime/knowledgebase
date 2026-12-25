---
id: d44b6578-a5c2-4f6a-8de7-e768fc71b962
---

# Indexes and Query Plans 2: Live Tables, Unused Indexes and Search

**Changing a live table means changing its structure while the app keeps reading and writing it — and an index that is never used still charges every write.**

## Before you start
<!-- bite: a6a5386a-bcd2-4ac0-91ef-78179cd05ec3 -->

You should have the seeded orders and the plans from [[backend/frameworks/aspnet-core/03-designing-the-api-properly/021-indexes-and-query-plans-1|021 — Indexes and Query Plans 1]], and Data with PostgreSQL $1$'s migration runner in `Data/MigrationRunner.cs`.

After this lesson you will be able to:

1. Add and drop an index on a live table with `CONCURRENTLY`, through this subject's hand-written runner.
2. Count what each index costs, and find indexes nobody uses.
3. Decide whether a search needs an index, and what kind.

## What changing a live table means
<!-- bite: 3fb5b751-d35e-432f-8199-e1660669fd0c -->

Part $1$ proved the pending page reads $21$ rows and left the menu's price index ignored by the planner on three dishes. Now the shipped indexes have to earn their keep at lunchtime, with orders arriving every few seconds. So how do you change a live table's indexes without making every new order wait — and how do you decide which indexes deserve to exist at all? Most structural changes take a lock on the table, and while a change holds a lock, every query that needs a conflicting lock waits in line behind it. On your laptop that is a pause you do not notice. On a busy table it is every customer's order hanging until the change finishes.

This is part $2$ of $2$. We measure the plain build against the concurrent build, teach this subject's runner to ship one, count every index's earnings, drop the one that earns nothing, and decide about search.

## Think of it like this
<!-- bite: 4ec9c47d-62d6-43fa-99e3-dae3195948ce -->

Mama wants a new tab in the order book, "all orders by time". The quick way: take the book away from the counter for ten minutes, rewrite it, bring it back. Fast, but nobody can write an order for ten minutes.

The careful way: leave the book on the counter. Copy the slips into the new tab one by one while waiters keep writing. Then go back over the slips written while you were copying, and add those too. It takes longer, but the counter never closes.

That is `CREATE INDEX` against `CREATE INDEX CONCURRENTLY`.

**Where the picture stops working.** If Mama's careful copy goes wrong halfway, she can see the half-written tab and tear it out. If a concurrent index build fails, Postgres leaves the half-built index in place, marked invalid. It will not be used, but it is still there, and it still has to be removed by hand.

## Where we stopped
<!-- bite: b637d006-7cb6-46bc-badf-8dd5a281da3a -->

Part $1$ showed the pending page reading $21$ entries with migration $004$'s `orders_status_id_idx`, discarding $20979$ without it, and the any-status page needing no new index because the order key is the primary key. It also left `dishes_price_idx` standing in migration $004$ while the planner seq-scanned the $3$-dish menu around it — shipped on shape, unjudged by count. And every index in $004$ shipped plain, inside the runner's transaction, at development-table size. This lesson settles all three leftovers with numbers.

## Terms used in this lesson
<!-- bite: 351e0c1e-ad9e-4254-8597-59d095390cb9 -->

1. **Lock**: This is Postgres's way of stopping two things from changing the same table or row at once. A plain `CREATE INDEX` locks the table against writes until it finishes.
2. **`CONCURRENTLY`**: This makes `CREATE INDEX` or `DROP INDEX` work without blocking writes. It is slower, and it cannot run inside a transaction.
3. **Invalid index**: This is an index left behind by a failed concurrent build. Postgres keeps it up to date but never uses it.
4. **Trigram**: This is a group of three characters in a row. A trigram index lets Postgres search for text that appears anywhere in a value.

## Step 1: why the plain way blocks orders
<!-- bite: f788cd93-2f42-44c0-a84d-d128ad41001d -->

A plain `CREATE INDEX ... ON orders (...)` reads all $500{,}000$ seeded rows and builds. While it runs, it holds a lock that lets other queries **read** the table but not **write** it. Every `INSERT INTO orders` waits. On the seeded scratch table that build was measured at about **$409$ ms** (labelled scratch run, `postgres:16-alpine`); on a real table of millions it is minutes, and every customer who taps "order" in that time sees a spinner, then a timeout.

`CREATE INDEX CONCURRENTLY` builds an index while writes carry on:

1. It reads the table once and builds an index from what it finds.
2. It reads again for the rows written during the first pass, and adds them.
3. It waits for any transaction that started before it to finish, then marks it ready.

Two costs come with it. It is slower — about **$430$ ms** concurrent against $409$ ms plain on the same scratch table, and three inserts issued during a $616$ ms concurrent build completed in about $200$ ms of round-trip without waiting — because it reads twice and waits for old transactions (one forgotten open transaction in a `psql` window will hold it up). And **it cannot run inside a transaction**, because it commits between its steps. That cost is step $3$'s to answer: `MigrationRunner` wraps every file in one, and ours is ours to teach.

**Done when** the lock sentence can be said — plain builds let reads through and hold writes for the whole build — with both scratch timings named as one machine's numbers, not promises.

## Step 2: count what every index earns
<!-- bite: 9e09c375-de8c-4223-a61c-0cf2492c0664 -->

An index is not free. Every `INSERT INTO orders` writes the row **and** an entry per index: primary key plus `orders_status_id_idx` — three writes per order (worked example $1$). Marking an order ready writes a new row version and a new entry in the `status` index. Every index also spends disk and memory the table's pages could use.

So an index has to earn its place by being used. Postgres counts every time each index is used:

```sql
SELECT relname AS table_name, indexrelname AS index_name, idx_scan AS times_used
  FROM pg_stat_user_indexes
 ORDER BY relname, idx_scan;
```

Two cautions before trusting the numbers. First, the counters restart when statistics are reset (`pg_stat_reset()`), and each server keeps its own — look over at least a full week of normal traffic before judging a live table. Second, the counts flush a moment later than the queries that earned them: freshly run pages may still read $0$ until the statistics flush (`SELECT pg_stat_force_next_flush();` forces it on PostgreSQL $16$ and $17$). The ritual, as run on scratch while writing: `pg_stat_reset()`, three pending first-pages (`EXPLAIN ANALYZE` runs them, so each earns its scan), one price-filter run, `pg_stat_force_next_flush()`, then the query above. It read:

```text
 table_name |      index_name      | times_used
------------+----------------------+------------
 dishes     | dishes_pkey          |          0
 dishes     | dishes_price_idx     |          0
 orders     | orders_pkey          |          0
 orders     | orders_status_id_idx |          3
```

The status index earned exactly **$3$ scans for $3$ pages** — the ritual works when you let it land. The price index earned **$0$**, matching part $1$'s plan: the planner seq-scans the $3$-row `dishes` table rather than paying an index page plus a table page. The primary keys also read $0$ in this short ritual — and stay regardless, because they enforce uniqueness even when no query reads them (next step's second check).

**Done when** the query above runs on your seeded database and each index's count can be matched to the pages you actually ran — $3$ for three pending pages, after a flush you deliberately forced.

## Step 3: the verdicts, and a runner that can ship concurrently
<!-- bite: 55ef7978-c188-4afe-98a7-5ef4e87b2cd3 -->

Before dropping (or keeping) any index, three checks:

1. **Has it been counted for long enough?** A full week of normal traffic on a live table, after a flush you have waited for — scratch rituals prove the counting works, not the verdict.
2. **Does it enforce a rule?** A primary key or `UNIQUE` index stops bad data even if no query ever reads it. Never drop those for being "unused" — this is why both pkeys above survive their $0$.
3. **Will the table grow into it?** Mama's menu will not reach thousands of dishes at any visible horizon. If it did, part $1$'s planner would start choosing the price index — and you would ship it then, plainly, by the same counting.

Applied to this subject's schema:

| Index | Verdict | Evidence |
|---|---|---|
| `orders_status_id_idx` (004) | **Keep** | $3$ scans for $3$ pending pages on scratch after reset and flush; the kitchen reads it every refresh. |
| `orders_pkey`, `dishes_pkey` | **Keep, always** | They enforce uniqueness; check $2$. |
| `dishes_price_idx` (004) | **Drop** | $0$ scans by the same ritual; the planner seq-scans $3$ dishes even with it standing (part $1$). Pure write cost on every dish insert. |

## Step 3: shipping the drop through the runner
<!-- bite: ee8e66f3-23ec-4ce0-9b7f-0b5fc438057c -->

Now the shipping decision, decided aloud for this subject. The sibling Spring subject ships its indexes plain through Flyway, which wraps every migration in a transaction and offers its runner no per-file opt-out on the pinned line. This subject's runner is hand-written (Data with PostgreSQL $1$), so it can learn the marker the Express runner carries — and so ours does, deliberately: a file whose first line is `-- migrate: no-transaction` runs outside `BEGIN ... COMMIT`, one statement only, because a multi-statement send would hide its own transaction from Postgres and `CONCURRENTLY` would refuse it anyway. In `Data/MigrationRunner.cs`, the apply loop grows a branch:

```csharp
var sql = await File.ReadAllTextAsync(file);
var noTransaction = sql.StartsWith("-- migrate: no-transaction");
if (noTransaction)
{
    await using var standalone = new NpgsqlCommand(sql, connection);
    await standalone.ExecuteNonQueryAsync();
    await using (var record = new NpgsqlCommand(
        "INSERT INTO schema_migrations (name) VALUES (@name)", connection))
    {
        record.Parameters.AddWithValue("name", name);
        await record.ExecuteNonQueryAsync();
    }
}
else
{
    await using var tx = await connection.BeginTransactionAsync();
    await using (var apply = new NpgsqlCommand(sql, connection, tx))
    {
        await apply.ExecuteNonQueryAsync();
    }
    // ...record-in-tx and CommitAsync, exactly as printed in lesson 012...
}
Console.WriteLine($"applied {name}{(noTransaction ? " (no transaction)" : "")}");
```

The drop itself is migration $005$ — the next number derived ($4 + 1 = 5$), one statement, marked:

```sql
-- migrate: no-transaction
DROP INDEX CONCURRENTLY dishes_price_idx;
```

`DROP INDEX CONCURRENTLY` waits for queries using it to finish instead of locking the table. On a $3$-row table a plain `DROP` would be instant too, but shipping every live-table change the careful way means nobody stops to think which tables are big. Two rules guard the marker, stated once: **one statement per marked file**, and **a failed concurrent build leaves an invalid index behind** — find leftovers with `SELECT indexrelid::regclass FROM pg_index WHERE NOT indisvalid;`, drop them with `DROP INDEX CONCURRENTLY`, then rerun. And no `IF NOT EXISTS` on builds you care about: if an invalid leftover has the same name, `IF NOT EXISTS` would quietly skip the build and keep the broken index. Better to fail loudly. (While writing, migration $005$ exactly as printed was applied verbatim on the labelled scratch PostgreSQL in autocommit — `DROP INDEX` answered, `\d dishes` showed only the primary key, and the invalid-index query returned $0$ rows.)

**Done when** `dotnet run -- --migrate` applies $005$ printing `(no transaction)`, `\d dishes` shows no price index and no invalid index anywhere, and the $3$-to-$0$ ritual counts can be recited with their flush named.

## Seeing what an index costs
<!-- bite: 6ef33bfd-d8ae-4239-9348-38183c0449ec -->

One order written to a table with two indexes, and the counts that justify keeping the used one and dropping the idle one.

![Placing one order writes the row to the orders table and one entry to each of its two indexes, the primary key and (status, id): three writes in all, while the counting ritual on scratch read 3 scans for the status index and 0 for the price index, which migration 005 drops](../../../images/aspnet4-index-cost.svg)

## Step 4: does search need an index?
<!-- bite: fe504378-b6b5-474d-9b24-87fd4aab807e -->

The menu's search is `name ILIKE '%egusi%'`. An ordinary B-tree index cannot help a pattern that starts with `%`: its entries are in alphabetical order, and "contains egusi" could be anywhere in the alphabet. On $3$ dishes that does not matter, and `EXPLAIN` shows a `Seq Scan on dishes` reading one page. That is the right plan.

If Mama Put ever searched a big table (a catalogue of $100{,}000$ products, or orders by customer name), the tool is a **trigram index**, from Postgres's `pg_trgm` extension:

```sql
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE INDEX dishes_name_trgm_idx ON dishes USING gin (name gin_trgm_ops);
```

It breaks every name into trigrams, overlapping groups of three characters. The word "egusi" in "Pounded yam and egusi" gives `"  e"`, `" eg"`, `egu`, `gus`, `usi`, `"si "` (`pg_trgm` adds two spaces before each word and one after, and `SELECT show_trgm('egusi')` prints exactly that set once the extension stands). A search for `%egusi%` looks up the trigrams of the pattern, `egu`, `gus` and `usi`, finds the dishes that have all three, then **rechecks** each one against the real pattern, because a name could contain all three trigrams without containing "egusi" itself.

## Step 4: trying the trigram index
<!-- bite: 1c0a9405-5533-46b9-afeb-fcdcc249df7a -->

You can see it used without growing the table, on your laptop only (this trial was run on scratch while writing, and the plans below are what it printed):

```sql
BEGIN;
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE INDEX dishes_name_trgm_idx ON dishes USING gin (name gin_trgm_ops);
EXPLAIN (COSTS OFF) SELECT id, name FROM dishes WHERE name ILIKE '%egusi%';
SET LOCAL enable_seqscan = off;                         -- "pretend reading the table is very expensive"
EXPLAIN (COSTS OFF) SELECT id, name FROM dishes WHERE name ILIKE '%egusi%';
ROLLBACK;
```

```text
Seq Scan on dishes
  Filter: (name ~~* '%egusi%'::text)
```
with the seq scan priced out:
```text
Bitmap Heap Scan on dishes
  Recheck Cond: (name ~~* '%egusi%'::text)
  ->  Bitmap Index Scan on dishes_name_trgm_idx
        Index Cond: (name ~~* '%egusi%'::text)
```

`enable_seqscan = off` does not really forbid a Seq Scan; it makes it look very expensive, so you can check an index can be used. It is a testing switch, never a setting for the app. For Mama Put's $3$ dishes, we do not ship the trigram index: the counting rule says an index must earn its place, and this one would not — with the planner choosing the Seq Scan even while the trigram index stands, as the first plan above shows. **The trigger to revisit:** the menu grows to thousands of dishes, or search latency shows up measured in a plan — then ship it, through step $3$'s marker when the table is live-sized, plainly while it is not.

**Done when** both plans can be produced on your machine, the recheck line can be pointed at, and the not-shipped verdict can be said with its revisit trigger.

## Worked example 1: what one order costs, counted
<!-- bite: 5e163227-d1c2-44a8-b1ba-51f47968a8e1 -->

Formula first, then values, one operation per line:

$$\begin{aligned}
\text{writes per order} &= 1 + \text{indexes on orders} &&\text{the row plus one entry per index} \\
\text{indexes on orders} &= 2 &&\text{orders\_pkey and orders\_status\_id\_idx} \\
\text{writes per order} &= 1 + 2 = \mathbf{3} &&\text{three writes where a bare table pays one} \\
\text{indexes on dishes before 005} &= 2 &&\text{dishes\_pkey and dishes\_price\_idx} \\
\text{writes per dish before} &= 1 + 2 = 3 &&\text{the idle index charging full price} \\
\text{writes per dish after 005} &= 1 + 1 = \mathbf{2} &&\text{the row and its primary key alone} \\
\text{status index scans, ritual} &= \mathbf{3} &&\text{three pending pages, reset then flushed} \\
\text{price index scans, ritual} &= \mathbf{0} &&\text{the verdict migration 005 spends}
\end{aligned}$$

The diagram script asserts this arithmetic — $3$ writes per order, $3$ counted scans, $0$ for the dropped index, and the trigram set for "egusi" — before drawing.

## Seeing the counts so far
<!-- bite: 5dd9f437-7c55-4c1e-ae9a-3921a567f1ed -->

The pin's road across the batch, arriving at its end: reshaped menu read, one new kitchen read, then plans and a drop that declare nothing.

![The operation pin across batch 4: listing rewrites the menu read in place so the pin holds at 15, the kitchen list route is one new read taking it to 16, and reading plans and dropping an index declare no operations](../../../images/aspnet4-pin-counts.svg)

## Worked example 2: the pin held, migrations reach five
<!-- bite: 54b72452-6b79-476a-baea-12069b141973 -->

A drop and a runner branch declare no routes. Counted aloud:

$$\begin{aligned}
\text{files} &= 27 + 1 &&\text{migration 005 joins; MigrationRunner.cs grows in place} \\
\text{files} &= \mathbf{28} &&\text{twenty-eight counted, test project excluded} \\
\text{migrations} &= 4 + 1 &&\text{005 derived: next number after 004} \\
\text{migrations} &= \mathbf{5} &&\text{001, 002, 003, 004, 005} \\
\text{pin} &= 16 + 0 = \mathbf{16} &&\text{reads 8, writes 8; no route declared or retired}
\end{aligned}$$

## The C# in this lesson
<!-- bite: 78314836-0fe7-44d2-89ee-df773a4d3156 -->

1. **`sql.StartsWith("-- migrate: no-transaction")`**: The file's first line is the contract. The marker must stand at position $0$ — a comment or blank line ahead of it makes the file transactional again, silently, until Postgres refuses the concurrent statement.
2. **One statement in a marked file**: Sent on its own with no transaction and no parameters, the text is exactly one concurrent statement. A second statement smuggled into the same send would re-wrap it in a hidden transaction — the rule step $3$ states, enforced by file discipline here.
3. **`pg_stat_force_next_flush()`**: Forces the statistics counters to flush so a just-run query's index scans become visible to `pg_stat_user_indexes` immediately (PostgreSQL $16$ and $17$). Without it, a fresh ritual can read $0$ and lie politely.
4. **`CREATE INDEX CONCURRENTLY` under `docker exec psql -c`**: `-c` sends one command in autocommit — outside any transaction — which is exactly what a hand-run concurrent build requires, the escape hatch step $1$ measured.

## Common pitfalls and traps
<!-- bite: d4cfe462-59f4-4820-8659-8ff5140ea6ff -->

1. **A plain `CREATE INDEX` on a busy table nobody measured.** Every write waits for the whole build. Measure the build on a sized copy; use `CONCURRENTLY` when it stops being sub-second.
2. **`CONCURRENTLY` inside a transaction**, or in a marked file carrying a second statement. Postgres refuses both. One statement, no `BEGIN`.
3. **Rerunning a failed concurrent build without looking.** It leaves an invalid index behind. Find it in `pg_index`, drop it, then rerun.
4. **Adding indexes "just in case".** Each one slows every write and takes memory. Add one when a plan shows it is needed — the price index shipped on shape and dropped on count is this subject's receipt.
5. **Dropping a "$0$ uses" index after one quiet afternoon**, or trusting counts before they flush, or dropping a primary key because your own queries never read it. Count for a week; keep the ones that enforce rules.
6. **Expecting a B-tree index to help `LIKE '%...%'`.** It cannot. A trigram index can, when the table is big enough to need one.

## Check your understanding
<!-- bite: 0cbcd8cb-5ade-423f-a2b9-88db3f5fdcbc -->

Try each one before you open the answer.

1. <!-- q: open id="c55f9d3c" -->
   Why does a plain `CREATE INDEX` on `orders` at lunchtime make customers' orders hang?

   <details><summary>Answer</summary>

   It holds a lock that lets queries read the table but not write it, for the whole build. Every `INSERT INTO orders` waits until it is finished — measured at about $409$ ms on the seeded scratch table, minutes on a truly large one.

   </details>

2. <!-- q: mcq id="7b5508dc" -->
   Why does `MigrationRunner` need the `-- migrate: no-transaction` marker for `005_drop_dishes_price_index.sql`?

   - [x] `DROP INDEX CONCURRENTLY` cannot run inside a transaction, and the runner wraps every other file in one
   - [ ] Indexes are never part of migrations
   - [ ] So the drop runs faster
   - [ ] So it is dropped twice

   <details><summary>Answer</summary>

   A concurrent drop waits and commits between its steps, so Postgres refuses to run it inside `BEGIN ... COMMIT`. The marker tells this subject's hand-written runner to send that one statement on its own — the branch step $3$ prints.

   </details>

3. <!-- q: open id="a4069a9c" -->
   A concurrent index build fails halfway. What does it leave behind, and what do you do before trying again?

   <details><summary>Answer</summary>

   An invalid index with that name, kept up to date but never used. Find it with `SELECT indexrelid::regclass FROM pg_index WHERE NOT indisvalid;`, drop it with `DROP INDEX CONCURRENTLY`, then run the build again.

   </details>

4. <!-- q: gap id="01017a74" answers="3|three" -->
   `orders` carries two indexes: the primary key and `(status, id)`. Inserting one order makes ___ writes: the row, plus one entry per index.

   <details><summary>Answer</summary>

   $3$: the row itself and one entry in each of the two indexes — worked example $1$'s count.

   </details>

5. <!-- q: mcq id="002e9eb9" -->
   `dishes_price_idx` reads $0$ scans in a flushed ritual, on a $3$-row table. Why does the planner skip it?

   - [x] The whole table fits in a page or two, so reading it is cheaper than reading that index and then the table
   - [ ] Price indexes only work on `numeric` columns
   - [ ] It is invalid
   - [ ] The planner never uses indexes for `<=`

   <details><summary>Answer</summary>

   For a table this small, one read of the table beats a read of that index plus a read of the table. On a big table the same filter would use it — which is why the drop names its revisit trigger instead of pretending permanence.

   </details>

6. <!-- q: open id="4d1c690d" -->
   A trigram search for `%egusi%` finds dishes whose names hold the trigrams `egu`, `gus` and `usi`. Why must each match still be rechecked?

   <details><summary>Answer</summary>

   Holding all three trigrams does not prove the name contains "egusi" in one piece: they could appear in different words. That index narrows the list; the recheck against the real pattern decides — the `Recheck Cond` line in step $4$'s plan.

   </details>

## Check your understanding: worked problems
<!-- bite: 5764d347-539c-4448-bfb3-82b680ce44ae -->

1. <!-- q: exact id="5b74a13c" answer="3" accept="three" -->
   `orders` carries indexes on `(id)` and `(status, id)`. A staff update marks one order ready and Postgres writes a new row version whose `status` changed. The row write plus one new entry in the status index: what is the minimum write count for that marking, counting the table row itself?

   <details><summary>Answer</summary>

   $\mathbf{3}$ writes at minimum: the new row version, its entry in the primary key index, and its changed entry in `(status, id)`. One operation per line of reasoning: row $1$; indexes $2$; total $1 + 2 = 3$ — the same arithmetic as an insert, with the status index paying for the changed column.

   </details>

2. <!-- q: exact id="49153f65" answer="28" accept="twenty-eight" -->
   Files stand at $27$, migrations at $4$, pin at $16$. This lesson adds one migration file and grows `MigrationRunner.cs` in place. State all three counts.

   <details><summary>Answer</summary>

   Files $27 + 1 = 28$; migrations $4 + 1 = 5$; pin $16 + 0 = 16$. Growing an existing file moves no count; a drop declares no route.

   </details>

3. <!-- q: exact id="fdb02352" answer="0" accept="zero" -->
   After `pg_stat_reset()` and a flush, a ritual runs only the menu's price filter ten times against a $3$-dish table with `dishes_price_idx` standing. What does `pg_stat_user_indexes` read for that index?

   <details><summary>Answer</summary>

   $\mathbf{0}$. The planner seq-scans the one-page table on every run — repeatedly choosing not to use an index earns it exactly as many scans as never choosing it, however many times the question is asked. Ten runs of the wrong plan still count zero.

   </details>

4. <!-- q: open id="5f44a8f7" -->
   A concurrent build measured $430$ ms on a $500{,}000$-row scratch table, against $409$ ms plain. A teammate argues the concurrent form is therefore pointless. Answer with the measurement's own terms.

   <details><summary>Answer</summary>

   The $21$ ms gap is the build's duration, not its cost to orders: during the plain build every insert waits out the full $409$ ms behind the lock, while during the concurrent build inserts land alongside it (three inserts completed inside a $616$ ms concurrent build on scratch). Duration is what the build pays; blocking is what customers pay — `CONCURRENTLY` spends the first to save the second, and at small sizes the plain form's fraction-of-a-second lock is the honest cheaper choice, which is why this subject measured before shipping either way.

   </details>

## Practice — independent task
<!-- bite: 1d1ddfb9-849a-44eb-ae3d-47e7e2e57e92 -->

1. Change the runner as step $3$ prints, run `--migrate`, and check with `\d dishes` and `\d orders` that the price index is gone, the status index stands, and no index is invalid.
2. While a concurrent build runs on the seeded table (a throwaway index name, dropped afterwards), insert orders straight into the table from a second `psql` (the app would answer `kitchen-full` while the seed is in): `INSERT INTO orders (dish_id, quantity, total_naira) VALUES (1, 1, 1500);` a few times. Then time a plain build the same way and watch them wait.
3. Reset the statistics (`pg_stat_reset()`), browse the menu and kitchen pages for a while, flush (`pg_stat_force_next_flush()`), and look at `pg_stat_user_indexes`. Write down which indexes were used.
4. Try the trigram index inside `BEGIN ... ROLLBACK` with `enable_seqscan` on, then off, and read both plans.

**Done when** migration $005$ applies through the runner printing `(no transaction)`; inserts during the concurrent build did not wait for it; the flushed ritual reads $3$ for the status index after three pending pages and $0$ for the price index before its drop; and no trigram index exists on the development database. Then `TRUNCATE orders;` to clear the seed.

## Your project so far
<!-- bite: 8a711758-f77a-4d80-8f59-474e18b6ca67 -->

```text
mama-put-api/
└── (changed files only this lesson; the full tree stands in 019)
    ├── migrations/
    │   └── 005_drop_dishes_price_index.sql ← NEW: DROP INDEX CONCURRENTLY, by count
    ├── scripts/
    │   └── seed-orders.sql                 (from Indexes and Query Plans 1)
    └── Data/
        └── MigrationRunner.cs              ← marked files run outside BEGIN ... COMMIT
```

Only the new and changed files are shown. No trigram index — decided against by counting, in print. Files $27 + 1 = 28$, migrations $4 + 1 = 5$, pin $16$ held.

## Tradeoffs, limits and extensions
<!-- bite: 57d0a7af-ac33-4cff-9e51-aa1c42fb9215 -->

The marker-aware hand runner was chosen over shipping every index change as a manual deploy step, because this subject's runner is its own code and the marker is three lines of honesty at the file's head — with the cost named: one statement per marked file, enforced by discipline, and an invalid leftover to clean by hand when a build fails. The price index was dropped rather than kept "for growth", with its revisit trigger (a menu in the thousands, where part $1$'s planner starts choosing it) stated in step $3$. Named limits: every timing quoted is one scratch machine's warm-cache measurement, labelled in place; the counting ritual proves the mechanism on scratch, while a live verdict still wants a week of traffic and a waited-for flush; and the trigram question is decided for $3$ dishes — the plan shapes, not the menu of today, are the durable teaching.

## Before moving on
<!-- bite: 2ce3cb58-a67a-4f92-a8db-d1a405dde3fb -->

Mama Put's indexes now match its real queries, by count rather than by hope: the kitchen's pages read $21$ rows each, an index that only charged rent is dropped through the runner without stopping orders, and search is decided for the table that exists with its trigger named. Now Mama has a new problem, and it is a happy one. Paystack works in **kobo**, not naira, and the phone app team wants prices as `{ amount, currency }` so they can show "₦$1{,}500$.00" properly. That changes the shape of every dish in every response. But last month's app, still on thousands of customers' phones, expects `priceNaira`. Change it, and their app breaks. Do not change it, and the new app cannot move forward. That is what API versioning is for.

**Next:** [[backend/frameworks/aspnet-core/03-designing-the-api-properly/023-versioning-1|023 — Versioning 1: Breaking Changes and Presenters]]. What counts as a breaking change, the ways to ask for a version, and one dish shown two ways.

## Related
<!-- bite: 98438c14-39de-4c99-8862-3699072013b1 -->

- [[backend/05-database-internals/13-migrations-on-a-live-table/index|Migrations on a Live Table]]: locks, the lock queue and `CONCURRENTLY`, in any framework
- [[backend/05-database-internals/02-indexes-2/index|Indexes 2]]: what every index costs, and finding unused ones
- [[backend/frameworks/express/03-designing-the-api-properly/020-indexes-and-query-plans-2|Indexes and Query Plans 2 in Express]] — the same runner marker, shipped there for the create this subject measures

## About this lesson
<!-- bite: 31df8997-b68c-424b-9dcc-76a7c4c19635 -->

- **Not run yet (app code):** no .NET SDK exists on the authoring machine, so the runner's marker branch, the `(no transaction)` log line, and every HTTP answer are what they should do, modelled in `scripts/diagrams/aspnet_batch4.py` (write cost $1 + 2 = 3$ per order; status index $3$ scans counted, price index $0$; dishes writes $3$ before migration $005$, $2$ after; pin held at $16$; files $27 + 1 = 28$; migrations $5$; the trigram set for "egusi") — asserted there before drawing, not observed framework behaviour. LIVE entry $170$ queues the runner's marked-file path (one statement, outside any transaction), the statistics flush on the pinned image, and the invalid-index leftover's shape among its first checks.
- **Scratch-verified (SQL):** every measurement quoted was exercised on the labelled scratch PostgreSQL (verification image `postgres:16-alpine`; the lesson pins no tag) over the $500{,}000$-row seed from part $1$, in a scratch container removed afterwards: a plain index build measured about $409$ ms and the same-shaped concurrent build about $430$ ms, with three inserts completing in about $200$ ms of round-trip during a $616$ ms concurrent build; after `pg_stat_reset()`, three pending pages and `pg_stat_force_next_flush()`, `pg_stat_user_indexes` read `orders_status_id_idx` at $3$ scans and `dishes_price_idx` at $0$; the trigram trial inside `BEGIN ... ROLLBACK` planned a `Seq Scan on dishes` with the scan allowed and a `Bitmap Heap Scan` with `Recheck Cond` once `enable_seqscan` was priced out (`show_trgm('egusi')` printing `{"  e"," eg",egu,gus,"si ",usi}`); and migration `005_drop_dishes_price_index.sql` exactly as printed was applied verbatim in autocommit, leaving only the primary key on `dishes` and $0$ invalid indexes. Timings and buffers are that scratch machine's, labelled in the lesson; the shapes and counts are the claims.
- **Level:** Advanced. Lesson $022$ of [[backend/frameworks/aspnet-core/index|ASP.NET Core]]: part $2$ of $2$ on indexes and query plans — locks taken by plain builds measured against concurrent ones, a hand-written runner that learns a no-transaction marker, what every index costs on writes, finding and judging unused indexes with `pg_stat_user_indexes`, migration $005$'s concurrent drop, and trigram indexes for `ILIKE '%...%'` tried with the sequential scan priced out.
- **Sources:** this stub's topic list (`CREATE INDEX CONCURRENTLY` through the runner, what every index costs, trigram search), the subject list line for $022$, the Express and Spring Boot Indexes $2$ lessons read for this batch, and lessons $012$–$021$ here for the runner, migrations and plans extended — with divergences pinned in the open: the marker ships through this subject's own runner where Spring's Flyway line cannot take one, the price index is added on shape in $004$ and dropped on count in $005$ where Spring never shipped it, and timings are quoted from this batch's scratch runs rather than carried across subjects.
