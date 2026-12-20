---
id: 6ac7f8bc-d855-4a3a-85c9-0ebdb8331e42
---

# Indexes 2: Choosing Indexes for the Queries You Actually Run

**A good index matches a whole query, its filter and its sort, column by column, and every index you add makes every write a little slower.**

## What choosing an index means
<!-- bite: 038c265c-966d-4dda-ba84-ca8f38c30145 -->

[[backend/05-database-internals/01-indexes-1/index|Indexes 1]] made one index for one lookup: phone equals a number. The kitchen screen asks something harder:

```sql
SELECT id, dish, created_at FROM orders
WHERE status = 'pending'
ORDER BY created_at DESC
LIMIT 20;
```

That's a filter, a sort and a limit. Which index should it get? One on `status`? One on `created_at`? Both? This lesson measures each answer on the same 100,000 orders, then looks at two ways an index exists but can't be used, and what indexes cost on every insert.

## Before you start
<!-- bite: 7c710e4e-e562-4956-bfb3-696bd0db3169 -->

You should have finished [[backend/05-database-internals/01-indexes-1/index|Indexes 1]]: `store/` has `seed.sql`, the 100,000 orders, and `explain.ts`.

After this lesson you will be able to:

1. Pick the column order of a composite index from a query's filter and sort.
2. Say when the second column of a composite index helps on its own, and when it doesn't.
3. Spot a query that can't use an index because it wraps the column in a function, and fix it.
4. Measure what an index costs writes, and find indexes nobody uses.

## Where we stopped
<!-- bite: d5f832ff-9ae7-4f49-8b59-8d95bef1c3b2 -->

`store/` has the orders table with an index on `phone`, and `explain.ts`, which prints the first step of a plan and the pages read. Today the plans have several steps (a sort, a limit), so we first make `explain.ts` print all of them.

## Think of it like this
<!-- bite: 185fe5b5-c719-4637-b6db-dda2d2b2d064 -->

Back to the receipts notebook. The kitchen wants "the 20 newest unpaid receipts". A notebook sorted by paid-or-unpaid helps a bit: you find the unpaid pages quickly, but they're in no order inside, so you still copy all of them out and sort them by time.

Now make the notebook sorted by paid-or-unpaid first, and by time inside each. The unpaid section ends with the newest receipt. Turn to the end of it, read 20 lines backwards, done.

**Where the picture stops working.** Every new receipt has to be written into every notebook you keep, in the right place. Ten notebooks means ten entries per receipt. That's the cost we measure at the end.

## Terms used in choosing indexes
<!-- bite: 1c9a041a-76bf-4017-91d6-5e0101db5e9d -->

1. **Composite index** (or **multi-column index**): This is one index sorted by several columns: by the first, then by the second where the first is equal, and so on.
2. **Leading column**: This is the first column of a composite index, the one it's sorted by first.
3. **Skip scan**: This is a way of using a composite index without its leading column, by jumping to each value of that column in turn. PostgreSQL 18 added it.
4. **Expression index**: This is an index on the result of a function, such as `lower(email)`, instead of on the column itself.
5. **Write amplification**: This is one change from your code turning into many writes inside the database: the row, plus an entry in every index.
6. **WAL** (write-ahead log): This is the log PostgreSQL writes every change to before changing the table, so it can recover after a crash. Its size is a fair measure of how much work a write was.

## Step 1: print the whole plan
<!-- bite: f05d981e-8a78-4788-9fa2-d950a6f02c98 -->

Replace `store/explain.ts` with this version. It walks down the plan and lists every step, and counts the rows the bottom step found as well as the rows that came out:

```ts
import pg from "pg";

export type Plan = { steps: string[]; scanned: number; rows: number; pages: number };

// Runs the query under EXPLAIN ANALYZE. `steps` is the plan from the top down, with the index name where
// one is used, e.g. ["Limit", "Index Scan Backward on orders_kitchen_idx"]. `scanned` is how many rows the
// bottom step found; `rows` is how many came out of the top.
export async function explain(db: pg.Client, sql: string, params: unknown[] = []): Promise<Plan> {
  const { rows } = await db.query(`EXPLAIN (ANALYZE, BUFFERS, TIMING OFF, FORMAT JSON) ${sql}`, params);
  const top = rows[0]["QUERY PLAN"][0].Plan;
  const steps: string[] = [];
  let n = top;
  for (;;) {
    const dir = n["Scan Direction"] === "Backward" ? " Backward" : "";
    steps.push(n["Index Name"] ? `${n["Node Type"]}${dir} on ${n["Index Name"]}` : n["Node Type"]);
    if (!n.Plans) break;
    n = n.Plans[0];
  }
  return {
    steps,
    scanned: n["Actual Rows"],
    rows: top["Actual Rows"],
    pages: top["Shared Hit Blocks"] + top["Shared Read Blocks"],
  };
}
```

A plan is a tree: each step takes rows from the step below it (its `Plans`). Our queries have one child per step, so following `Plans[0]` from the top reaches the scan at the bottom.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py indexes-2/typescript` starts a throwaway PostgreSQL, runs every check in this lesson, and checks this page still shows the same code.

## Step 2: the kitchen query three ways
<!-- bite: d9d1a37a-748f-4fe4-9a06-ea2def764770 -->

Run the kitchen query through `explain` three times. Before each run, write down the steps you expect.

1. With no index on `status` or `created_at`.
2. After `CREATE INDEX orders_status_idx ON orders (status);`
3. After `DROP INDEX orders_status_idx; CREATE INDEX orders_kitchen_idx ON orders (status, created_at);`

<details><summary>What you should see</summary>

1. `Limit, Sort, Seq Scan`: reads all 1,149 pages, keeps the 200 pending, sorts them, sends 20.
2. `Limit, Sort, Index Scan on orders_status_idx`: finds the 200 pending through the index, still sorts them, sends 20.
3. `Limit, Index Scan Backward on orders_kitchen_idx`: reads 20 index entries and stops. 4 pages, and no sort.

</details>

**Done when** you have the three plans and can say which step disappeared in the third.

## Why the status index still sorts
<!-- bite: 06dc9e47-b9e1-4a6c-9f5c-71d3e4df6cb9 -->

![The kitchen query three ways: no index reads all 100,000 orders and sorts; an index on status finds 200 and still sorts; an index on status then time reads just the newest 20](../../images/bd-kitchen-plans.svg)

The status index finds the right orders but not in the right order. Inside "pending", its entries are in no useful order, so all 200 must be read and sorted before the database knows which 20 are newest. Here that's cheap, because there are only 200. On a busy night with 5,000 pending, it reads and sorts 5,000 to send 20.

## Why (status, created_at) wins
<!-- bite: c84ae6c4-b904-47d1-a118-2ede608db702 -->

The composite index is sorted by status, then by time inside each status. All the pending orders sit together, oldest to newest:

![An index on (status, created_at) is sorted by status first, then by time inside each status](../../images/bd-composite-order.svg)

So the database jumps to the end of the pending block, reads backwards, and stops after 20. However many orders are pending, it reads 20.

## The rule for column order
<!-- bite: 4af874fe-de14-4744-ba95-1ee24eb322b6 -->

Put the columns you filter with `=` first, then the column you sort or filter by range. For the kitchen: `status` (equals 'pending'), then `created_at` (the sort).

The other way round, `(created_at, status)`, is sorted by time first, so pending and paid orders are mixed all through it. The database would walk it newest first and skip paid orders until it had 20 pending ones. That's fine when most recent orders are pending, and terrible when they're not.

## The second column on its own
<!-- bite: 3d6f5a71-ca4f-452d-87f9-dae24d9c8371 -->

What if a query has only the second column? A report wants all orders on 1 December:

```sql
SELECT id FROM orders WHERE created_at >= '2026-12-01' AND created_at < '2026-12-02';
```

The classic rule says an index on `(status, created_at)` can't help: it's sorted by status first, so 1 December's orders are in two places, one inside "paid" and one inside "pending". PostgreSQL 18 can do a **skip scan**: jump into the "paid" block at 1 December, read that day, then jump into "pending" and do the same. Two jumps, 288 orders, 21 pages.

## Skip scans need few values
<!-- bite: 2049eef0-216a-4c34-8069-65ed537f6372 -->

That only works because `status` has two values. With an index on `(phone, created_at)`, the same report would need 20,000 jumps, one per phone. PostgreSQL works that out and reads the whole table instead: `Seq Scan`, 1,149 pages.

![Querying only the second column of a composite index: cheap when the first column has 2 values (skip scan), useless when it has 20,000](../../images/bd-leftmost.svg)

So: a composite index serves its leading column, and its leading column with the next one. It serves the second column alone only if the first has very few values, and only on databases that skip-scan (PostgreSQL 17 and earlier can't). If the report matters, give it its own index on `created_at`.

## When an index is there but can't be used
<!-- bite: bfe3665d-9047-4478-a769-c905aaa56f4a -->

Customers type their email in any case: `customer42@mail.ng`, `Customer42@Mail.ng`. So the login lookup lowers both sides:

```sql
SELECT id FROM orders WHERE lower(email) = 'customer42@mail.ng';
```

With an index on `email`, this is a `Seq Scan` of all 1,149 pages. The index is sorted by what's stored, `Customer42@Mail.ng`. It has no idea where `lower(...)` of each value would sort. The database would have to work out `lower(email)` for every row to compare, which is a full scan.

## Indexing the expression
<!-- bite: d343818e-6d14-41c7-8432-bb848d2a40dd -->

![An index stores the column as it is; a query on lower(email) needs an index on lower(email)](../../images/bd-function-hides.svg)

The fix is an index on exactly what the query compares:

```sql
CREATE INDEX orders_email_lower_idx ON orders (lower(email));
```

Now the same query is a `Bitmap Index Scan` on `orders_email_lower_idx`, 5 rows. The same trap catches `WHERE date(created_at) = ...`, `WHERE phone::bigint = ...`, and `WHERE amount + 0 > ...`. Write the condition on the bare column (`created_at >= '2026-12-01' AND created_at < '2026-12-02'`), or index the expression.

## What every index costs
<!-- bite: 35211316-15db-4614-b455-afc38bcdc90f -->

An index isn't free. Every `INSERT` writes the row and an entry into every index on the table, each in its sorted place. Every `UPDATE` of an indexed column moves its entries. The lab copies the same 1,000 orders into two tables, one with only a primary key, one with four more indexes as well (on `phone`, `(status, created_at)`, `lower(email)` and `dish`), and measures the WAL each insert wrote:

![Bytes written to the WAL for the same 1,000 inserts: 186,376 with only a primary key, 502,392 with the primary key and 4 indexes](../../images/bd-wal-per-index.svg)

About 2.7 times the writing, for the same orders. On a table that's read far more than written, like the menu, that's a good trade. On a table that takes thousands of writes a second, like an event log, every index needs to earn its place.

## Finding indexes nobody uses
<!-- bite: 3024eebe-b910-4382-8edf-15d2834d6239 -->

PostgreSQL counts how often each index is used. After the app has run for a while (days, not minutes):

```sql
SELECT indexrelname, idx_scan FROM pg_stat_user_indexes WHERE relname = 'orders' ORDER BY idx_scan;
```

An index with `idx_scan = 0` after a week of real traffic is costing every write and helping no read. The lab makes an index on `dish`, runs the kitchen query and an id lookup, and `orders_dish_idx` shows 0 scans while `orders_kitchen_idx` and `orders_pkey` don't. Before dropping one, check that it isn't there for a `UNIQUE` rule, and that a monthly report doesn't need it.

## Step 3: your turn
<!-- bite: 2152da56-6fc5-4844-9f94-9d221573d8de -->

The API has `GET /customers/:phone/orders`, which lists one customer's orders newest first:

```sql
SELECT * FROM orders WHERE phone = $1 ORDER BY created_at DESC LIMIT 10;
```

On your own: design the index, create it, and check the plan with `explain` for customer 08000000042. Then add a regular with 2,000 orders and check again:

```sql
INSERT INTO orders SELECT 200000 + i, '08099999999', 'Regular@Mail.ng', 'jollof', 'paid',
       timestamptz '2026-01-01 00:00Z' + i * interval '3 hours' FROM generate_series(1, 2000) AS i;
ANALYZE orders;
```

Predict both plans before you run them. Then say whether `orders_phone_idx` from Indexes 1 is still needed.

<details><summary>What you should see</summary>

`CREATE INDEX orders_phone_time_idx ON orders (phone, created_at);`. For customer 42 the plan still has a `Sort`: `Limit, Sort, Bitmap Heap Scan, Bitmap Index Scan on orders_phone_time_idx`. With only 5 orders, sorting 5 rows costs nothing, so the planner gathers them and sorts. For the regular it's `Limit, Index Scan Backward on orders_phone_time_idx`, reading 10 of 2,000 rows. The index pays off exactly where it's needed, on the customers with many orders.

`orders_phone_idx` is no longer needed: the new index has `phone` as its leading column, so it answers `WHERE phone = $1` too. Drop the old one and save every insert a write.

</details>

**Done when** the regular's orders come back with no `Sort` step, you can say why customer 42's still has one, and you've dropped the index the new one replaces.

## Check your understanding
<!-- bite: a790553a-d88d-4ab8-9e19-d1949ee9e14e -->

Try each one before you open the answer.

1. <!-- q: mcq id="a6f20c3e" -->
   A `deliveries` table is queried with `WHERE rider_id = $1 ORDER BY delivered_at DESC LIMIT 10`. Which index lets the database read just 10 entries with no sort?

   - [ ] `(delivered_at)`
   - [ ] `(delivered_at, rider_id)`
   - [x] `(rider_id, delivered_at)`
   - [ ] one index on `(rider_id)` and another on `(delivered_at)`

   <details><summary>Answer</summary>

   `(rider_id, delivered_at)`: the column filtered with `=` first, then the sort column. Each rider's deliveries sit together in time order, so the database reads the last 10 backwards. `(delivered_at, rider_id)` mixes all riders through the index.

   </details>

2. <!-- q: mcq id="3e9b7d41" -->
   A `payments` table has an index on `reference`. A query runs `WHERE upper(reference) = 'MP-1042'`. What plan should you expect?

   - [ ] an index scan on the `reference` index
   - [x] a sequential scan
   - [ ] an error, because the index doesn't match
   - [ ] a skip scan

   <details><summary>Answer</summary>

   A sequential scan. The index is sorted by `reference` as stored, not by `upper(reference)`, so it can't find the match. Either index `upper(reference)` or store references in one case and compare the bare column.

   </details>

3. <!-- q: mcq id="d17c08b5" -->
   A table has an index on `(country, signed_up_at)`, with 3 countries. On PostgreSQL 18, a query has only `WHERE signed_up_at >= '2026-11-01'`. What can the database do?

   - [ ] nothing: the leading column is missing, so the index is useless
   - [x] skip scan: jump into each of the 3 countries and read November there
   - [ ] read the index from the start, as if it were sorted by `signed_up_at`
   - [ ] refuse the query until an index on `signed_up_at` exists

   <details><summary>Answer</summary>

   A skip scan, 3 jumps. It works because the leading column has very few values. With thousands of values, PostgreSQL would read the table instead. On PostgreSQL 17 and earlier, it can't skip-scan at all.

   </details>

4. <!-- q: exact id="9c4e2a87" answer="3" -->
   A table has a primary key and 2 more indexes. One `INSERT` adds one row. How many index entries does it write?

   <details><summary>Answer</summary>

   3: one in the primary key's index and one in each of the other 2. Every index on a table gets an entry for every new row.

   </details>

5. <!-- q: open id="2b8f5e60" -->
   A teammate wants to add indexes on all 12 columns of the `orders` table "so every query is fast". What do you tell them?

   <details><summary>Answer</summary>

   Every index makes every insert write more (the lab measured 2.7 times the WAL with 4 extra indexes), takes disk and memory, and single-column indexes rarely match real queries, which filter and sort on several columns at once. Instead, list the queries the API actually runs, give each slow one an index whose columns match its filter then its sort, check with `EXPLAIN`, and drop indexes `pg_stat_user_indexes` shows are never used.

   </details>

## Before moving on
<!-- bite: d56854dc-7c2e-4b2b-bd95-bf6ffea32984 -->

The lab built all these indexes on 100,000 orders in under a second each. On a live table with 50 million orders, `CREATE INDEX` takes minutes and blocks every insert while it runs, so the kitchen can't take orders. That's why indexes on live tables are built with `CREATE INDEX CONCURRENTLY`, which the migrations lesson at the end of this section covers. Next we look underneath the index itself: B-trees aren't the only way to store data, and some databases built for heavy writing use a different shape entirely.

## Related
<!-- bite: 29d6f2ba-057c-4703-ace3-c0dfc94652b0 -->

- [[databases/12-b-trees-and-indexes-1/index|B-trees and indexes]]: index-only scans, covering indexes, and index types beyond B-tree (hash, GIN, BRIN).
- [[databases/20-join-algorithms-and-the-optimiser-1/index|Join algorithms and the optimiser]]: how the planner chooses between a scan and an index, and when its guess goes wrong.
- [[backend/03-api-engineering/05-pagination-2/index|Pagination 2]]: the `(created_at, id)` index behind cursor pages.

## About this lesson
<!-- bite: 97ed4bb1-b1ea-4d42-b3e6-4c5971a2f18c -->

- **Level:** intermediate. Part 2 of 2 on indexes, in backend section 05.
- **Checked:** the lab runs every query in this lesson on the 100,000 orders in a throwaway PostgreSQL 18.6 and asserts the plans: `Limit, Sort, Seq Scan` over 1,149 pages; `Limit, Sort, Index Scan` finding 200 on a status index; `Limit, Index Scan Backward` reading 20 rows in 4 pages on `(status, created_at)`; a skip scan for 1 December (288 orders) on that index; a `Seq Scan` behind `(phone, created_at)`; a `Seq Scan` for `lower(email)` with an index on `email` and a `Bitmap Index Scan` with an index on `lower(email)`; a `Sort` for a customer with 5 orders and an `Index Scan Backward` reading 10 rows for one with 2,000, on `(phone, created_at)`; 186,376 vs 502,392 bytes of WAL for 1,000 inserts; and 0 scans on an unused index. The 21 pages for the skip scan are from one run and not asserted. The "5,000 pending" and "50 million orders" cases are reasoning from the same plans, not measured.
