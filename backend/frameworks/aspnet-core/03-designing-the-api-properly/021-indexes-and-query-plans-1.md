---
id: bd43538a-baa0-4f48-9615-93a228cd9093
---

# Indexes and Query Plans 1: Reading Mama Put's Plans

**A query plan is Postgres's step-by-step recipe for answering one query: which table to read, whether to use an index, how to sort, when to stop.**

## Before you start
<!-- bite: 0d4a2fd1-02a8-46ff-b519-2abb9440ca3a -->

You should have the kitchen's cursor pages and migration $004$'s indexes from [[backend/frameworks/aspnet-core/03-designing-the-api-properly/020-listing-2|020 — Pagination, Filtering, Searching, Sorting and Field Selection 2]], with the pin at $16$, $26$ files and $4$ migrations — and Postgres running in Docker from Data with PostgreSQL $1$.

After this lesson you will be able to:

1. Fill a local database with half a million orders to test against.
2. Ask Postgres for a query's plan with `EXPLAIN (ANALYZE, BUFFERS)`, and read it from the bottom up.
3. Tell a plan that uses an index from one that reads and discards, and try an index safely before keeping it.

## What a query plan is
<!-- bite: b5e937e0-5b41-42be-a146-b4fb2514555a -->

Listing $2$ added indexes and said they keep the kitchen fast at $500{,}000$ orders. But Mama Put has $45$ orders, so nobody has seen one work. How do you know a query uses an index, and what does Postgres do when there is not a matching one? Postgres works out several possible plans, guesses the cost of each from statistics about your data, and runs the cheapest. `EXPLAIN` shows the plan it chose; `EXPLAIN ANALYZE` runs it and shows what really happened.

This is part $1$ of $2$. Here we seed a big kitchen, read the plans for the kitchen's pages, and find where the rows actually go. Part $2$ fixes things on a live table, counts what every index earns, and decides about search.

## Think of it like this
<!-- bite: 4b0d58df-559f-4bcd-9021-1ab5e3ce633f -->

Mama's order book has a tab for each status: pending and ready. Inside each tab, the slips are in time order. When the cook asks for "the next $20$ pending orders", the new waiter opens the pending tab and reads off the first $20$. Done.

Now the cook asks for "the next $20$ orders, any status, oldest first". The tabs do not help as tabs — but the slips in the book itself are already in the order they arrived, front to back, so the waiter can simply start at the front of the book and read forward. Hold that thought: it is why this subject's any-status page behaves differently from the siblings', and step $4$ shows both.

The query plan is the waiter telling you, before he starts, which of those he is about to do — open a tab, walk the book from the front filtering as he goes, or lay every slip on the table and sort.

**Where the picture stops working.** The waiter knows the book. Postgres only guesses how many slips are behind each tab, from statistics it collects now and then. When the guess is far off, it can pick the wrong way. That is why `EXPLAIN ANALYZE` shows the guess and the truth side by side.

## Where we stopped
<!-- bite: 1c317925-6af7-456d-8e2f-19719f2f0849 -->

Listing $2$ gave the kitchen cursor pages — `WHERE (@status IS NULL OR status = @status) AND (@afterId IS NULL OR id > @afterId) ORDER BY id ASC LIMIT @limitPlusOne` — and migration $004$'s `orders_status_id_idx (status, id)` to match, plus `dishes_price_idx (price_naira, id)` for the menu's price sort. Both were added on shape, at $45$-order size, where every plan is fast. This lesson looks at each one with half a million orders underneath.

## Terms used in this lesson
<!-- bite: 7d07c46a-7005-4845-aa3e-33ffd9f90b89 -->

1. **Query plan**: This is the tree of steps Postgres chose to answer a query.
2. **`EXPLAIN`** and **`EXPLAIN ANALYZE`**: `EXPLAIN` prints the plan without running the query. `EXPLAIN ANALYZE` runs it and adds what actually happened: real row counts and times.
3. **Buffers**: These are the table and index pages the plan actually touched, split into `shared hit` (already in memory) and `shared read` (fetched from disk). On a warm local database most reads are hits; the count is the signal, not the split.
4. **Seq Scan**: This is a step that reads every row of a table, in whatever order they are stored.
5. **Index Scan**: This is a step that walks an index to find just the rows it needs, already in its order.
6. **Sort** and **Limit**: A Sort puts rows in order; a Limit stops after $N$ rows. A Sort has to see all its input before it can give the first row out.
7. **Statistics**: These are Postgres's notes about each column (how many rows, the common values, how spread out they are), gathered by `ANALYZE`. The planner's guesses come from them.

## Step 1: a big kitchen to test with
<!-- bite: 57e71705-4ef3-496a-aedd-8f71665d0e10 -->

A plan on $45$ orders tells you nothing: every plan is fast. To see what the kitchen will do in a year, give your **local** database a year of orders. `scripts/seed-orders.sql` at the project root — a new file this lesson, and a test script, never a migration:

```sql
-- Local testing only: never run this against a real database.
WITH d AS (SELECT array_agg(id ORDER BY id) AS ids FROM dishes)
INSERT INTO orders (dish_id, quantity, total_naira, status, created_at)
SELECT d.ids[1 + g % array_length(d.ids, 1)],
       1 + g % 3,
       1500 * (1 + g % 3),
       CASE g % 1000 WHEN 0 THEN 'pending' ELSE 'ready' END,
       now() - make_interval(secs => g * 30)
  FROM d, generate_series(1, 500000) AS g;

ANALYZE orders;
```

Run it with:

```bash
docker exec -i mama-put-db psql -U postgres -d mama_put < scripts/seed-orders.sql
```

## Step 1: reading the seed script
<!-- bite: ea9666ae-b1ac-49f5-9c9a-19f68034eb41 -->

Reading it:

1. **`generate_series(1, 500000)`** makes the numbers $1$ to $500{,}000$, one row each, and each becomes an order.
2. **`g % 1000`** picks the status: $1$ in $1000$ pending, the rest ready — this subject's pair from migration $002$ stores no third word, so the siblings' long-finished majority is `ready` here. Exactly **$500$** pending, like a real kitchen.
3. **`g * 30` seconds ago** spreads the orders over about $174$ days, one every $30$ seconds.
4. **`ANALYZE orders`** refreshes statistics to the $500{,}000$-row reality. Without it the planner still guesses from $45$ rows.

$500$ pending orders is far over the $30$-plate kitchen limit from Transactions and Isolation $2$, so while the seed is in, the app will answer every new order with `kitchen-full`. That is fine: this database is for reading plans. When you have finished both parts of this lesson, `TRUNCATE orders;` empties it again (your local test orders go too). (While writing, this seed was run verbatim on the labelled scratch PostgreSQL — verification image `postgres:16-alpine`, in a scratch container removed afterwards — and counted $500{,}000$ orders with $500$ pending and $499{,}500$ ready, as derived below.)

**Done when** `SELECT count(*) FROM orders` answers $500{,}000$ and the pending count answers $500$ — derived, not hoped: $500{,}000 / 1000 = 500$.

## Step 2: the kitchen's plan
<!-- bite: 98ca9a9c-18ad-4523-86dc-4d22ecb3124a -->

Open `psql` (`docker exec -it mama-put-db psql -U postgres -d mama_put`) and ask for the plan of the kitchen's first page — the same statement `ListOldestFirstAsync` sends with the bookmark left empty:

```sql
SET max_parallel_workers_per_gather = 0;   -- one worker, so the plans stay simple to read

EXPLAIN (ANALYZE, BUFFERS, COSTS OFF, TIMING OFF, SUMMARY OFF)
SELECT id, dish_id AS DishId, quantity AS Quantity, total_naira AS TotalNaira, status AS Status
 FROM orders WHERE status = 'pending' ORDER BY id LIMIT 21;
```

`COSTS OFF, TIMING OFF, SUMMARY OFF` hide the guesses and the timings, which differ on every machine, and keep the shape, the real row counts, and the buffer counts. The plan below is trimmed from the labelled scratch run (`postgres:16-alpine`, $500{,}000$ seeded orders): row counts are the claim; your buffer count will be your machine's own. You should see:

```text
Limit (actual rows=21 loops=1)
  Buffers: shared hit=24
  ->  Index Scan using orders_status_id_idx on orders (actual rows=21 loops=1)
        Index Cond: (status = 'pending'::text)
        Buffers: shared hit=24
```

**Read a plan from the bottom up**, because the innermost step runs first and hands its rows to the one above:

1. **`Index Scan using orders_status_id_idx`**: Postgres walks that index to the start of the `pending` entries. They are already in `id` order inside it, so no sorting is needed.
2. **`actual rows=21`**: it read $21$ index entries and $21$ rows. Not $500$, not $500{,}000$.
3. **`Limit`**: takes those $21$ and stops.

That is the waiter opening the pending tab. Listing $2$'s index works. The second page takes the same plan with the bookmark in its condition — on scratch, after the $21$st pending order (id $21000$, since pending sits every $1000$th row), the condition read `(status = 'pending'::text) AND (id > 21000)` and the scan still delivered $21$ rows, at $27$ buffer hits on that machine.

Now drop the `COSTS OFF` framing and run it again. Each line gains two brackets: `(cost=… rows=21 …)` is the planner's guess, `(actual time=… rows=21 loops=1)` is what happened. Your numbers will differ. When the guessed `rows` and the actual `rows` are far apart, the statistics are wrong, and that is the first thing to fix.

**Done when** you can point at `actual rows=21` on the `Index Scan` line and say why no `Sort` appears above it.

## Step 3: without its status index — and a table read whole
<!-- bite: 008e3cd0-1b6c-406a-a108-d128be809d42 -->

What would the kitchen do without `orders_status_id_idx`? You can find out without breaking anything, because in Postgres even dropping an index happens inside a transaction:

```sql
BEGIN;
DROP INDEX orders_status_id_idx;
EXPLAIN (ANALYZE, BUFFERS, COSTS OFF, TIMING OFF, SUMMARY OFF)
SELECT id, dish_id, quantity, total_naira, status FROM orders
 WHERE status = 'pending' ORDER BY id LIMIT 21;
ROLLBACK;                                   -- it is back, as if nothing happened
```

```text
Limit (actual rows=21 loops=1)
  Buffers: shared hit=235
  ->  Index Scan using orders_pkey on orders (actual rows=21 loops=1)
        Filter: (status = 'pending'::text)
        Rows Removed by Filter: 20979
        Buffers: shared hit=235
```

(trimmed from the same scratch run; buffers are that machine's.)

Read it from the bottom — and notice the divergence, stated plainly: the siblings got a `Seq Scan` plus a `Sort` here, because their order key was `(created_at, id)`, which no standing index supplied. This subject orders by `id`, and the primary key already holds rows in id order, so Postgres walks `orders_pkey` from the front, filtering `status` as it goes, and stops at $21$ matches. The cost hides in the removed rows: pending is $1$ in $1000$, the first $21$ pending orders span ids up to $21000$, so $21000 - 21 = 20979$ entries were read and thrown away — $235$ buffer hits against $24$ with the status index, on the scratch machine. Make pending rarer and this plan reads further for the same $21$; the status index's cost does not move. Same answer, a tenth of the reading — that gap is what $004$ bought.

## Step 3: a table read whole
<!-- bite: f6694ce3-e66a-43cb-a188-8ae24d4ae752 -->

For the shape this subject's planner truly has no index for, ask a counting question no standing index answers — how many $3$-plate orders exist:

```sql
EXPLAIN (ANALYZE, BUFFERS, COSTS OFF, TIMING OFF, SUMMARY OFF)
SELECT count(*) FROM orders WHERE quantity = 3;
```

```text
Aggregate (actual rows=1 loops=1)
  Buffers: shared hit=4167
  ->  Seq Scan on orders (actual rows=166667 loops=1)
        Filter: (quantity = 3)
        Rows Removed by Filter: 333333
        Buffers: shared hit=4167
```

A `Seq Scan` reads every row: $166{,}667$ of $500{,}000$ matched (a third of the seed is $3$-plate), $333{,}333$ were read and thrown away, $4167$ buffer hits on scratch. No route asks this question — it is here because reading a genuine table-whole plan in this subject's own tables matters, and because "no index answers this" is a verdict a plan can deliver, not a feeling. (Use the `BEGIN ... ROLLBACK` trick above only on your own laptop: dropping an index locks the table, and on a real database every order would wait while you looked.)

**Done when** the two plans can be told apart by their `Rows Removed by Filter` lines — $20979$ discarded on the ordered walk, $333333$ on the table read — and the $24$-against-$235$ buffer gap can be said in one sentence.

## Seeing the kitchen's plans
<!-- bite: 67cc5091-b4d4-4d3a-8242-018339e195c3 -->

The kitchen's first page with Listing $2$'s index, without it, and a filter no index answers — rows from the scratch run quoted in steps $2$ and $3$.

![The kitchen pending page over 500000 scratch orders: with the status index an Index Scan reads 21 entries from the pending section at 24 buffer hits, without it the primary key scan filters and removes 20979 rows at 235 buffer hits to deliver the same 21, and a quantity filter with no matching index seq-scans all 500000 rows keeping 166667](../../../images/aspnet4-query-plan.svg)

## Step 4: which pages indexes help, and which they do not
<!-- bite: 2045ff71-2dcf-4849-8739-d7b1520242f0 -->

The kitchen screen has a second view: "everything, oldest first", for the end-of-day check. That is the same route with no `status`, so the query is `ORDER BY id LIMIT 21` — and here the picture from the Think bite pays off. On scratch:

```text
Limit (actual rows=21 loops=1)
  Buffers: shared hit=4
  ->  Index Scan using orders_pkey on orders (actual rows=21 loops=1)
        Buffers: shared hit=4
```

$21$ rows, $4$ buffer hits, no new index needed — because the book itself is in id order. The siblings needed to ship a `(created_at, id)` index for this page in their indexes arc; this subject orders by the identity key itself, so the primary key already is that index. Stated as the divergence it is: **our any-status page was never broken, because our order key is the primary key.**

That is not a licence to stop thinking about column order. The rule, on this subject's own indexes:

1. **Columns you filter with `=` go first.** `status = 'pending'` jumps to one section of `(status, id)`.
2. **Then the columns you sort or range over.** Inside that section, `id` is already in order — and the cursor's `id > @afterId` range lands inside it.
3. **A query that skips the first column usually cannot use that index for order.** `(status, id)` cannot order an any-status walk; the primary key can, because its only column is the order key.

And the menu's price page, foreshadowing part $2$'s verdict. With `dishes_price_idx (price_naira, id)` standing from migration $004$, the price filter on scratch still plans:

```text
Sort (actual rows=2 loops=1)
  Sort Key: price_naira, id
  ->  Seq Scan on dishes (actual rows=2 loops=1)
        Filter: (price_naira <= 2000)
        Rows Removed by Filter: 1
```

The whole $3$-row table fits in a page or two. Reading it is one page read; using an index would mean reading that index's page and then the table's page. The planner is right to skip it — and part $2$ settles, by counting, whether an index the planner never chooses deserves to exist at all.

**Done when** the three pages — pending with its index, pending without, any-status — can each be shown with the line that decides how many rows were read, and the price plan's `Seq Scan` can be explained without calling the planner wrong.

## Step 5: a routine for a slow endpoint
<!-- bite: fda7439e-b798-41a5-bfbc-b5020b84a8c4 -->

When a Mama Put route gets slow, the same five steps find out why:

1. **Find the query.** The route's repository code shows the SQL; Observability $3$ will show which queries are slow in production. Get its real parameters, too: `status = 'pending'` and "any status" gave very different plans on identical tables.
2. **`EXPLAIN ANALYZE` it** on a database with realistic data, like the seeded one. For an `INSERT`, `UPDATE` or `DELETE`, wrap it in `BEGIN ... ROLLBACK`, because `ANALYZE` really runs it.
3. **Read it from the bottom.** Look for a `Seq Scan` on a big table, a large `Rows Removed by Filter`, a `Sort` over many rows, and guessed rows far from actual rows.
4. **Fix the cause.** An index whose columns match the query, fresh statistics (`ANALYZE`), or a query rewritten to use an index that exists.
5. **Read the plan again**, and only then keep the change. Part $2$ adds usage counts per index, so keep-or-drop verdicts come from counting, not taste.

**Done when** the five steps can be recited against a route of your choosing, with its real SQL named in step $1$.

## Worked example 1: the seed and the discarded rows, counted
<!-- bite: 3b7fb140-66fb-4210-a330-5d5940209f0c -->

Formula first, then values, one operation per line — every number below from the scratch run's actuals:

$$\begin{aligned}
\text{pending} &= 500000 \div 1000 &&\text{every 1000th generated order} \\
\text{pending} &= \mathbf{500} &&\text{the seed's pending count, as step 1 derived} \\
\text{ready} &= 500000 - 500 = \mathbf{499500} &&\text{the rest of the pair} \\
\text{21st pending id} &= 21 \times 1000 = \mathbf{21000} &&\text{pending sits at ids 1000, 2000, and so on} \\
\text{removed by PK filter} &= 21000 - 21 = \mathbf{20979} &&\text{read and discarded without the status index} \\
\text{buffer gap, scratch} &= 235 - 24 = \mathbf{211} &&\text{extra page hits for the same 21 rows} \\
\text{quantity-3 rows} &= 500000 \div 3 \approx \mathbf{166667} &&\text{rounded: the seq scan's kept rows} \\
\text{removed by seq scan} &= 500000 - 166667 = \mathbf{333333} &&\text{read and discarded, table whole}
\end{aligned}$$

The diagram script asserts the row arithmetic — $499500$, $20979$, $166667$, $333333$ — before drawing; the buffer numbers are quoted from the labelled scratch run and will differ on your machine, which is precisely why they are labelled.

## Seeing the counts so far
<!-- bite: 9c8df28f-267a-4bbb-b0db-3b6a10c7134f -->

The pin's road across the batch, arriving at this lesson: $16$ held, because looking at plans declares no operation.

![The operation pin across batch 4: listing rewrites the menu read in place so the pin holds at 15, the kitchen list route is one new read taking it to 16, and reading plans and dropping an index declare no operations](../../../images/aspnet4-pin-counts.svg)

## Worked example 2: the pin held, files grow by one script
<!-- bite: 76aa787a-5e7e-4637-9fa7-bac1d62078fc -->

This lesson only looked. Counted aloud:

$$\begin{aligned}
\text{files} &= 26 + 1 &&\text{scripts/seed-orders.sql joins} \\
\text{files} &= \mathbf{27} &&\text{a test script counts as a project file, not a migration} \\
\text{migrations} &= \mathbf{4} &&\text{unchanged: looking changes no schema} \\
\text{pin} &= 16 + 0 = \mathbf{16} &&\text{reads 8, writes 8; 200 thirteen times, 201 twice, 204 once}
\end{aligned}$$

## The C# in this lesson
<!-- bite: 81883f9d-cb2d-4996-b1ee-a6ae3ecffb56 -->

No new C# this time. Everything here happens in `psql`, before a single line of the app changes, which is how index work should start.

1. **`docker exec -i ... psql ... < file.sql`**: `-i` keeps the input open, so the `<` can feed the SQL file into `psql` inside the container.
2. **`EXPLAIN (ANALYZE, BUFFERS, COSTS OFF, ...)`**: The options in brackets are a list; each one can be on or off. `ANALYZE` alone means `ANALYZE ON`.
3. **`SET max_parallel_workers_per_gather = 0`**: One worker, so plans stay single-threaded and readable. A production plan may gather workers in parallel — the shape to fix is the same either way.

## Common pitfalls and traps
<!-- bite: 7d396e03-b5d8-4338-aa80-e005a7deb20a -->

1. **Reading plans on tiny data.** At $45$ rows every plan is fast. Seed realistic numbers first.
2. **Forgetting `ANALYZE` after loading data.** The planner keeps guessing from the old statistics.
3. **Reading a plan from the top.** The top line is the last step. Start at the bottom.
4. **Running `EXPLAIN ANALYZE` on a write without `BEGIN ... ROLLBACK`.** It really runs. The rows really change.
5. **Putting the sort column before the filter column in an index.** `(id, status)` cannot jump to one status. Equality columns first.
6. **Trying `DROP INDEX` or `CREATE INDEX` in a transaction on a real database.** It locks the table while you look. Only on your laptop.
7. **Calling the planner wrong for skipping an index on three rows.** A one-page table read beats an index page plus a table page. Count first — part $2$'s ritual exists for exactly this verdict.

## Check your understanding
<!-- bite: 0f112bbf-8217-455b-9b39-4d828ce2b5e4 -->

Try each one before you open the answer.

1. <!-- q: open id="5f4fcfb4" -->
   Why did the seed script end with `ANALYZE orders`?

   <details><summary>Answer</summary>

   So Postgres refreshes its statistics and knows the table now holds $500{,}000$ rows, $500$ of them pending. The planner picks plans from those statistics; without fresh ones it could still be planning for $45$ rows.

   </details>

2. <!-- q: mcq id="5850afb6" -->
   A plan's bottom line is `Seq Scan on orders (actual rows=166667 loops=1)` with `Rows Removed by Filter: 333333`. What happened?

   - [x] Postgres read all $500{,}000$ rows and kept $166{,}667$
   - [ ] Postgres read $166{,}667$ rows from an index
   - [ ] The query returned $333{,}333$ rows
   - [ ] Postgres skipped $333{,}333$ rows using statistics

   <details><summary>Answer</summary>

   A Seq Scan reads every row. $166{,}667$ matched the filter and went on to the next step; $333{,}333$ were read and thrown away.

   </details>

3. <!-- q: mcq id="236b7f50" -->
   An index is `(status, id)`. Which query can it answer by reading only about $21$ entries?

   - [x] `WHERE status = 'pending' ORDER BY id LIMIT 21`
   - [ ] `ORDER BY id LIMIT 21` with no status at all — via this index
   - [ ] `WHERE id > 21000 ORDER BY status LIMIT 21`
   - [ ] `ORDER BY quantity, id LIMIT 21`

   <details><summary>Answer</summary>

   The first: `status =` jumps to one section of that index, and inside it the entries are already in `id` order, cursor range included. The any-status walk is answered by the primary key instead — a different index doing that job (step $4$).

   </details>

4. <!-- q: open id="5ec811d6" -->
   Without `orders_status_id_idx`, why did the pending page remove $20979$ rows instead of reading the whole table?

   <details><summary>Answer</summary>

   The order key is `id`, and the primary key already holds rows in id order, so the planner walked `orders_pkey` from the front filtering `status`, stopping at $21$ matches. Pending is $1$ in $1000$, so the first $21$ matches span ids to $21000$: $21000 - 21 = 20979$ entries read and discarded. The siblings, ordering by `(created_at, id)`, had no such standing order and fell to a table read plus sort.

   </details>

5. <!-- q: gap id="cd948fdb" answers="bottom|the bottom" -->
   You read a query plan from the ___ up, because the innermost step runs first and passes its rows to the step above.

   <details><summary>Answer</summary>

   From the bottom up.

   </details>

6. <!-- q: open id="34cba80f" -->
   How can you see a plan with a new index, on your own laptop, without keeping it?

   <details><summary>Answer</summary>

   Wrap it in a transaction: `BEGIN; CREATE INDEX ...; EXPLAIN ANALYZE ...; ROLLBACK;`. In Postgres, creating an index is transactional, so the rollback removes it. (It locks the table while it runs, so only do this locally.)

   </details>

## Check your understanding: worked problems
<!-- bite: c30295ce-a6bf-41f3-afc6-755766d06cc3 -->

1. <!-- q: exact id="7d79a75d" answer="250" -->
   A seed generates $250{,}000$ orders with the same rule — every $1000$th pending. How many pending orders stand in the table?

   <details><summary>Answer</summary>

   $250$. One operation per line: $\text{pending} = 250000 \div 1000$; $250000 / 1000 = 250$.

   </details>

2. <!-- q: exact id="3c04e9e5" answer="20979" -->
   Pending sits every $1000$th row. A primary-key-filtered walk must deliver $21$ pending orders and stops at the $21$st. How many rows does it remove by filter?

   <details><summary>Answer</summary>

   $20979$. One operation per line: the $21$st pending order holds id $21 \times 1000 = 21000$; removed $= 21000 - 21 = \mathbf{20979}$ — every row before it that the filter read and discarded.

   </details>

3. <!-- q: exact id="54e74dd4" answer="27" accept="twenty-seven" -->
   Files stand at $26$, migrations at $4$, pin at $16$. This lesson adds `scripts/seed-orders.sql` and changes nothing else. State all three counts.

   <details><summary>Answer</summary>

   Files $26 + 1 = 27$; migrations stay $4$; pin $16 + 0 = 16$ — reads $8$, writes $8$. A seed script is a project file, not a migration, and looking at plans declares no operation.

   </details>

4. <!-- q: open id="4373c8cf" -->
   A scratch plan reads `Index Scan using orders_status_id_idx (actual rows=21)` over $500{,}000$ orders, $24$ buffer hits. A colleague says buffers prove the query is fast everywhere. What is wrong with arguing from buffers alone?

   <details><summary>Answer</summary>

   Buffer counts are machine- and cache-dependent: warm hits on this laptop are not cold reads on a busy server, and $24$ measures this run's page touches, nothing about lock waiting or a differently-shaped table. The durable claim is the row count — $21$ entries read of $500{,}000$, no sort — which is why the lessons quote buffers only as labelled scratch numbers beside the rows.

   </details>

## Practice — independent task
<!-- bite: 10a53049-68de-4c0c-a0c5-367fd472f97b -->

1. Seed the orders, then read the plan of the kitchen's first page, and of its second page using a cursor from the first (`AND id > ...` filled from page $1$'s last order).
2. Try the plan without `orders_status_id_idx` inside `BEGIN ... ROLLBACK`, and write down its `Rows Removed by Filter`.
3. Read the plan for `GET /orders` with no status, and say which index answered it and why no new index was needed.
4. Read the plan for the menu's price filter, `SELECT ... FROM dishes WHERE price_naira <= 2000 ORDER BY price_naira, id`. Does it use `dishes_price_idx`? Write down why you think it does or does not.

**Done when** you can show three plans — the pending page with its index, the pending page without it, and the any-status page — and point to the line in each that decides how many rows were read.

## Your project so far
<!-- bite: 192c04d6-2f69-4acf-a672-6afff5dd8bbf -->

```text
mama-put-api/
└── (changed files only this lesson; the full tree stands in 019)
    └── scripts/
        └── seed-orders.sql           ← NEW: 500,000 local test orders (500 pending), then ANALYZE
```

Only the new file is shown. Nothing in the app has changed yet: this lesson only looked. Files $26 + 1 = 27$, migrations $4$, pin $16$ held.

## Tradeoffs, limits and extensions
<!-- bite: 861afc13-fb72-4196-ba59-0c9623e18999 -->

The id-ordered design buys the any-status page for nothing — no second index to ship, count or pay for on writes — at the price step $2$ of Listing $2$ named: orderings this subject cannot yet express (time windows on dishes, a created-at walk on orders) wait until a record models the column. Named limits: every buffer count and timing quoted here is one scratch machine's (`postgres:16-alpine`, warm cache), labelled wherever it appears, with row counts as the durable claims; the planner's cost guesses are statistics-bound and can be wrong after bulk loads until `ANALYZE` runs; and the seeded database breaks the kitchen limit by construction, so plan-reading and order-placing never share it.

## Before moving on
<!-- bite: d2224a83-1923-472b-af66-eb18e141bb8c -->

Mama Put's kitchen queries are no longer fast on trust: the pending page reads $21$ rows of $500{,}000$, the ordered walk without its status index discards $20979$ to deliver the same $21$, and the any-status page needs no new index because the order key is the primary key. But migration $004$'s indexes were shipped plain through the runner at development size — and nobody has counted what each one earns, or what shipping one on a live lunchtime table would cost.

**Next:** [[backend/frameworks/aspnet-core/03-designing-the-api-properly/022-indexes-and-query-plans-2|022 — Indexes and Query Plans 2: Live Tables, Unused Indexes and Search]]. Adding and dropping indexes without stopping orders, counting what earns its keep, and when search needs an index.

## Related
<!-- bite: 578ece56-a9f7-493c-9ab7-5e30eb0c51ce -->

- [[backend/05-database-internals/05-query-plans-1/index|Query Plans 1]]: plan nodes and costs, in any framework
- [[backend/05-database-internals/02-indexes-2/index|Indexes 2]]: the kitchen query three ways, and the rule for column order
- [[backend/frameworks/spring-boot/03-designing-the-api-properly/020-indexes-and-query-plans-1|The same lesson in Spring Boot]] — where the any-status page does need a shipped index, and why
- [[backend/frameworks/aspnet-core/03-designing-the-api-properly/020-listing-2|020 — Listing 2]] — the cursor pages and migration $004$ these plans judge

## About this lesson
<!-- bite: 83865b70-ccfb-4ccd-b11c-fdd48292df4f -->

- **Not run yet (app code):** no .NET SDK exists on the authoring machine, so nothing in the app runs here at all — the seed file, the `psql` sessions, and the plan readings are modelled in `scripts/diagrams/aspnet_batch4.py` (pending $500$ of $500{,}000$; PK-filter removals $20979$; quantity filter keeping $166667$; pin held at $16$; files $26 + 1 = 27$; migrations $4$) — asserted there before drawing, not observed framework behaviour. LIVE entry $170$ queues the plans on the subject's pinned database image among its first checks.
- **Scratch-verified (SQL):** the seed exactly as printed was run on the labelled scratch PostgreSQL (verification image `postgres:16-alpine`; the lesson pins no tag) in a scratch container removed afterwards, seeded with `generate_series` to $500{,}000$ orders ($500$ pending, $499{,}500$ ready). Quoted trimmed from that run's real `EXPLAIN (ANALYZE, BUFFERS, COSTS OFF, TIMING OFF, SUMMARY OFF)` output: the pending page `Index Scan using orders_status_id_idx`, $21$ rows, $24$ buffer hits ($27$ on the cursor's second page at `id > 21000`); without its status index inside `BEGIN ... ROLLBACK`, `Index Scan using orders_pkey` with `Rows Removed by Filter: 20979`, $235$ buffer hits; the any-status page `Index Scan using orders_pkey`, $21$ rows, $4$ hits; the price page `Seq Scan on dishes` with a `Sort` above it despite `dishes_price_idx` standing; and an index-less quantity count as a `Seq Scan on orders`, $166667$ kept of $500000$, $333333$ removed, $4167$ hits. Row counts are the claims; buffers and timings are that machine's, labelled in the lesson.
- **Level:** Intermediate to Advanced. Lesson $021$ of [[backend/frameworks/aspnet-core/index|ASP.NET Core]]: part $1$ of $2$ on indexes and query plans — seeding $500{,}000$ local orders, `ANALYZE` and statistics, `EXPLAIN (ANALYZE, BUFFERS)` read from the bottom up, the pending page with and without its index, the any-status divergence the id key creates, and a routine for a slow endpoint.
- **Sources:** this stub's topic list ($500{,}000$ test orders, `EXPLAIN ANALYZE` read from the bottom, the rule for column order), the subject list line for $021$, the Express and Spring Boot Indexes $1$ lessons read for this batch, and lessons $018$–$020$ here for the kitchen limit, cursor and migration $004$ extended — with divergences pinned in the open: status pair `pending`/`ready` in the seed where the siblings seed a third word their tables store, an ordered primary-key walk (not a table read plus sort) when the status index is dropped, because the order key is `id` itself, and no `(created_at, id)` shipment owed for the any-status page.
