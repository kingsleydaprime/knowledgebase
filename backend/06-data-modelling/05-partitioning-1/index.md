---
id: 144a5cb7-4a3f-4b45-9550-24caae2e70a9
---

# Partitioning 1: One Table a Month

**Partitioning is storing one big table as several smaller ones, split by a column such as the month, so a query about March reads only March.**

## What partitioning is
<!-- bite: 5dbdf9f7-68d0-4c23-823c-efe4055fca76 -->

Mama Put's orders table holds every order ever placed. Most questions are about a short stretch of time: this week's refunds, March's takings, today's pending orders. Yet a query without a good index has to read the whole table, years of it, to answer.

**Partitioning** splits the table by a column you choose, the **partition key**. Here that's `created_at`, one partition a month. Your code still queries `orders`, but underneath there are 12 real tables. When a query says "March", the planner works out that only one of them can hold matching rows, and skips the other 11. That skipping is called **partition pruning**, and this lesson measures it, then finds the queries where it can't happen.

## Before you start
<!-- bite: 63520649-8418-4b70-9234-bb7633ea018d -->

You should have finished [[backend/06-data-modelling/04-denormalisation-2/index|Denormalisation 2]], and be able to read pages from a plan as in [[backend/05-database-internals/05-query-plans-1/index|Query Plans 1]].

After this lesson you will be able to:

1. Create a table partitioned by range, with one partition a month.
2. Show from `EXPLAIN` which partitions a query reads.
3. Write queries that let the planner prune, and spot the ones that stop it.
4. Handle a row that belongs to no partition.

## Where we stopped
<!-- bite: 506b17f8-1cb2-4310-9518-0d9f0a7ba784 -->

`store/model/` has well-shaped tables and copies for the busy pages. All of it still sits on one orders table that grows every day. Today we rebuild `orders` as a partitioned table, with the same 100,000 orders as section 05, and compare it with the ordinary table, row for row.

## Think of it like this
<!-- bite: f8169775-1f0a-4d85-83cd-247fd46ee796 -->

Mama Put kept all her receipts in one big box. To find March's refunds, she tipped out the whole box: January to December.

So she buys 12 smaller boxes and writes a month on each. Every new receipt goes into its month's box. Now "March's refunds" means opening one box. She still talks about "my receipts"; the boxes are just how she keeps them.

**Where the picture stops working.** If someone asks "every receipt for Ada", Mama Put has to open all 12 boxes, because Ada ate in every month. The boxes only help when the question says which month. The same is true of the database.

## Terms used in partitioning
<!-- bite: 7694635e-33bc-4971-b712-445b278b5376 -->

1. **Partitioned table**: This is the table your code queries. It holds no rows itself; it routes them to its partitions.
2. **Partition**: This is one of the real tables underneath, holding the rows for one range of the partition key, such as March 2026.
3. **Partition key**: This is the column that decides which partition a row goes to. Here, `created_at`.
4. **Range partitioning**: This is splitting by ranges of the key: from 1 March up to, but not including, 1 April. Postgres also offers list (by named values) and hash partitioning.
5. **Partition pruning**: This is the planner leaving out the partitions that can't hold any matching row.
6. **Default partition**: This is a partition that catches every row no other partition accepts.

## Step 1: a partitioned orders table
<!-- bite: d3f05c22-5d7e-4ef0-989c-8ceae09c3cee -->

In `store/model/`, create `partitioned.sql`:

```sql
-- One logical table, split by month into 12 real tables. Rows go to the right one by created_at.
CREATE TABLE orders (
  id         bigint NOT NULL,
  phone      text   NOT NULL,
  status     text   NOT NULL,
  total_kobo bigint NOT NULL,
  created_at timestamptz NOT NULL
) PARTITION BY RANGE (created_at);

DO $$
DECLARE m timestamptz;
BEGIN
  FOR m IN SELECT generate_series(timestamptz '2026-01-01 00:00+01', '2026-12-01 00:00+01', interval '1 month') LOOP
    EXECUTE format('CREATE TABLE %I PARTITION OF orders FOR VALUES FROM (%L) TO (%L)',
                   'orders_' || to_char(m AT TIME ZONE 'Africa/Lagos', 'YYYY_MM'), m, m + interval '1 month');
  END LOOP;
END $$;
```

## Step 1: what each piece does
<!-- bite: 7875b85c-9f9b-4b3a-be67-7dfc0886c4b9 -->

1. **`PARTITION BY RANGE (created_at)`** makes `orders` a partitioned table: no rows of its own, routed by `created_at`.
2. **The `DO $$ … $$` block** is a small PL/pgSQL program that runs once. It loops over the first day of each month of 2026.
3. **`CREATE TABLE … PARTITION OF orders FOR VALUES FROM (…) TO (…)`** makes one partition. `FROM` includes its value and `TO` doesn't, so midnight on 1 April belongs to April, never to both.
4. **`format('%I', …)` and `%L`** build the statement safely: `%I` quotes a name, `%L` a value.

The months start at midnight Lagos time (`+01`), so a late-night order on 31 March lands in March.

## Step 2: fill it, and see where rows went
<!-- bite: 7d540d63-aa78-465e-bc13-babb463e6323 -->

Create `fill.sql` and run it after `partitioned.sql`:

```sql
-- The same 100,000 orders as section 05, one every 5 minutes; one in 50 refunded.
INSERT INTO orders
SELECT i, '080' || lpad((i % 20000)::text, 8, '0'),
       CASE WHEN i % 50 = 0 THEN 'refunded' ELSE 'paid' END,
       100000 + (i % 7) * 50000,
       timestamptz '2026-01-01 00:00+01' + i * interval '5 minutes'
FROM generate_series(1, 100000) AS i;
```

Nothing in the `INSERT` names a partition. Ask where each row went:

```sql
SELECT tableoid::regclass AS partition, count(*) FROM orders GROUP BY 1 ORDER BY 1;
```

<details><summary>What you should see</summary>

12 partitions, `orders_2026_01` to `orders_2026_12`. March has 8,928 orders (31 days × 288 a day), February 8,064 (28 × 288), and December 3,809, because the orders stop on 14 December. `tableoid` is the real table each row lives in.

</details>

**Done when** you've seen 12 partitions adding up to 100,000 orders.

## Step 3: a helper that lists what was read
<!-- bite: 969be9df-218f-42f4-8285-20f4cc352554 -->

Create `partitions.ts`. It runs a query under `EXPLAIN ANALYZE` and walks the whole plan, collecting every table a step read:

```ts
import pg from "pg";

type Db = pg.Pool | pg.PoolClient;

// Which tables a query really read, and how many pages, from EXPLAIN ANALYZE.
// On a partitioned table, the partitions the planner couldn't rule out are the ones listed.
export async function scanned(db: Db, sql: string, params: unknown[] = []) {
  const { rows } = await db.query(`EXPLAIN (ANALYZE, BUFFERS, TIMING OFF, FORMAT JSON) ${sql}`, params);
  const top = rows[0]["QUERY PLAN"][0].Plan;
  const tables: string[] = [];
  const walk = (node: any) => {
    if (node["Relation Name"]) tables.push(node["Relation Name"]);
    for (const child of node.Plans ?? []) walk(child);
  };
  walk(top);
  return { tables: tables.sort(), pages: top["Shared Hit Blocks"] + top["Shared Read Blocks"] };
}
```

## Step 3: how it finds them
<!-- bite: 3f9bf051-b1e9-4c37-a2e5-2a484aea39b0 -->

A plan is a tree (Query Plans 1), and on a partitioned table there's one scan step per partition the planner kept. `walk` visits every step and records its `Relation Name`.

## Step 4: March's refunds, two ways
<!-- bite: 90f4e516-7274-40ef-8dfe-5c10b1d94e19 -->

For comparison, copy the same rows into an ordinary table: `CREATE TABLE orders_flat AS SELECT * FROM orders; VACUUM ANALYZE orders, orders_flat;`. Then count March's refunds in each with `scanned`:

```sql
SELECT count(*) FROM orders
WHERE status = 'refunded' AND created_at >= '2026-03-01 00:00+01' AND created_at < '2026-04-01 00:00+01'
```

Predict first: how many pages from each table?

<details><summary>What you should see</summary>

`orders_flat`: `{ tables: ['orders_flat'], pages: 960 }`, the whole table. `orders`: `{ tables: ['orders_2026_03'], pages: 84 }`, March alone. Both count 179 refunds.

</details>

## Step 4: 960 pages against 84
<!-- bite: cb2db4a5-eecf-4c4f-99d3-20dde09f11d9 -->

![Pages read to count March's 179 refunds among 100,000 orders: 960 from one ordinary table, 84 partitioned by month](../../images/bm-pruning.svg)

**Done when** `scanned` shows one partition and 84 pages.

## What pruning did
<!-- bite: 7363dd74-41a5-44a0-aa02-fd0a0790362f -->

![A partitioned table: one table to query, 12 real tables underneath, one a month, and each row stored in its month](../../images/bm-partitions.svg)

The planner compared the `WHERE` clause with each partition's range. March's partition could hold rows from 1 March to 1 April, and nothing else could, so the other 11 were never opened. With years of orders, the flat table keeps growing, and the March query still reads one month.

## Why not just an index?
<!-- bite: 978306ea-74ab-41e6-8119-1cb3fcfa36c5 -->

An index on `created_at` would also make this query fast. Partitioning earns its keep on queries an index doesn't help (here, a filter on `status` inside a month), on huge tables whose index is itself big, and above all on throwing old months away, which is [[backend/06-data-modelling/06-partitioning-2/index|Partitioning 2]].

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py partitioning-1/typescript` starts a throwaway PostgreSQL, runs the checks, and checks this page still shows the same code.

## Step 5: queries that can't be pruned
<!-- bite: fbaecc9b-18e0-4a76-9157-76c805408840 -->

Try three more with `scanned`, and predict the number of partitions for each first:

1. `SELECT count(*) FROM orders WHERE created_at >= $1 AND created_at < $2` with March's two dates as parameters.
2. `SELECT count(*) FROM orders WHERE phone = '08000000042'`.
3. `SELECT count(*) FROM orders WHERE status = 'refunded' AND date_trunc('month', created_at AT TIME ZONE 'Africa/Lagos') = '2026-03-01'`.

<details><summary>What you should see</summary>

1. One, March: the planner prunes with parameters too.
2. All 12, 940 pages: the query says nothing about `created_at`, so Ada's orders could be in any month.
3. All 12. It means "March", but the planner can't see through `date_trunc`, so it can't rule any partition out. This is the same trap as a function hiding an index in [[backend/05-database-internals/02-indexes-2/index|Indexes 2]].

</details>

## Pruning, case by case
<!-- bite: ac2debd1-d514-4a9a-b6d3-1928ef7230bb -->

![Which partitions a query reads depends on whether the planner can see created_at compared with values](../../images/bm-pruning-cases.svg)

The rule: **a query prunes when it compares the partition key itself with values**: `=`, `<`, `>=`, `BETWEEN`, `IN`. Write ranges as `created_at >= start AND created_at < end`, not as a function of `created_at`.

It also tells you how to choose the key: partition by the column almost every query filters on. For orders that's time. Partitioning by `phone` would make "Ada's orders" fast and every report slow.

**Done when** you've seen 1, 12 and 12, and can rewrite query 3 so it reads one partition.

## Step 6: an order with nowhere to go
<!-- bite: 77e2a50e-87ab-4dad-8a65-a451bc8b8a05 -->

The partitions cover 2026. An order arrives dated 5 January 2027:

```sql
INSERT INTO orders VALUES (100001, '08000000001', 'paid', 100000, '2027-01-05 12:00+01');
```

<details><summary>What you should see</summary>

`ERROR 23514: no partition of relation "orders" found for row`. The order is refused. In production that's a failed checkout at midnight on New Year's Eve.

</details>

Two fixes, best used together. Create next month's partition well before it starts, from a scheduled job (Partitioning 2 writes it). And add a default partition to catch anything unexpected: `CREATE TABLE orders_default PARTITION OF orders DEFAULT;`. Run the insert again and it lands in `orders_default`. Partitioning 2 shows why you still don't want rows sitting there.

**Done when** the insert fails, then succeeds into `orders_default`.

## Step 7: your turn
<!-- bite: 8bc0d3d7-29c3-4952-b984-12024493937a -->

On your own, without the lab: write a query for "takings in the second week of June" that `scanned` shows reading only `orders_2026_06`. Then write one for "takings from 25 May to 7 June" and predict how many partitions it reads before running it.

<details><summary>What you should see</summary>

`SELECT sum(total_kobo) FROM orders WHERE created_at >= '2026-06-08 00:00+01' AND created_at < '2026-06-15 00:00+01'` reads `orders_2026_06` only. The second range crosses a month boundary, so it reads two partitions, May and June.

</details>

**Done when** both queries read the partitions you predicted.

## Check your understanding
<!-- bite: dd9e4296-3d02-47a5-93b9-6b90a499a74f -->

Try each one before you open the answer.

1. <!-- q: mcq id="6d3f0a8c" -->
   `events` is partitioned by month on `happened_at`. Which query reads only one partition?

   - [ ] `WHERE user_id = 42`
   - [x] `WHERE happened_at >= '2026-05-01' AND happened_at < '2026-06-01'`
   - [ ] `WHERE extract(month FROM happened_at) = 5`
   - [ ] `WHERE kind = 'login'`

   <details><summary>Answer</summary>

   The range on `happened_at` itself. `extract(month FROM happened_at)` hides the key in a function, so the planner can't prune, and the other two don't mention the key at all.

   </details>

2. <!-- q: exact id="b27e94d1" answer="3" -->
   A table is partitioned by month. How many partitions does a query for 20 January to 10 March of one year read?

   <details><summary>Answer</summary>

   3: January (from the 20th), all of February, and March (to the 10th).

   </details>

3. <!-- q: mcq id="0c5a8e37" -->
   A table is partitioned by month for 2026 only, with no default partition. What happens to an insert dated 2 January 2027?

   - [ ] it goes into December 2026
   - [ ] it creates a January 2027 partition
   - [x] it fails: no partition accepts the row
   - [ ] it's stored in the parent table

   <details><summary>Answer</summary>

   It fails with `23514`, "no partition of relation found for row". The parent table holds no rows itself, so a row with no partition has nowhere to go.

   </details>

4. <!-- q: mcq id="f41b6c29" -->
   An app's most common queries are "this user's messages" and "messages from the last hour". Partitioned by week on `sent_at`, which query reads every partition?

   - [x] this user's messages
   - [ ] messages from the last hour
   - [ ] both
   - [ ] neither

   <details><summary>Answer</summary>

   "This user's messages" says nothing about `sent_at`, so the user's messages could be in any week and every partition is read. The last hour reads one, or two around midnight on the week's boundary.

   </details>

5. <!-- q: open id="8a6e0d53" -->
   A team partitions their `payments` table by month. Their dashboard query is `WHERE to_char(created_at, 'YYYY-MM') = '2026-03'`, and it's no faster than before. Explain why, and rewrite the filter.

   <details><summary>Answer</summary>

   The filter wraps the partition key in `to_char`, so the planner can't compare `created_at` with each partition's range and reads all of them. Write the range on the column itself: `WHERE created_at >= '2026-03-01' AND created_at < '2026-04-01'` (with the right time zone). Then `EXPLAIN` shows one partition.

   </details>

## Before moving on
<!-- bite: c10c85fc-7d4a-41b4-a93c-24dd17f4dd71 -->

One partition a month made March's question read March. The bigger prize is at the other end of the table: Mama Put keeps a year of orders, and every month the oldest month has to go. On an ordinary table that's a `DELETE` of nearly 9,000 rows. In [[backend/06-data-modelling/06-partitioning-2/index|Partitioning 2]] we measure that against dropping a partition, and meet the rules partitioning brings: keys that must include the partition key, and the trap in the default partition.

## Related
<!-- bite: 747ce0b1-2b4f-4675-b2ee-0ca7eb0dae0c -->

- [[backend/05-database-internals/02-indexes-2/index|Indexes 2]]: functions hiding a column, the same mistake that stops pruning.
- [[backend/05-database-internals/05-query-plans-1/index|Query Plans 1]]: reading a plan as a tree.
- [[databases/32-replication-and-scaling-1|Replication and scaling]]: partitioning and sharding, as theory.

## About this lesson
<!-- bite: e67403a2-792f-4c59-9696-ad89d01fd0dd -->

- **Level:** intermediate. Part 1 of 2 on partitioning, backend section 06.
- **Checked:** the lab builds both tables in a throwaway PostgreSQL 18.6 and asserts: 12 partitions holding 100,000 orders, 8,928 in March, 8,064 in February and 3,809 in December; March's refunds read `orders_flat`'s 960 pages, or `orders_2026_03`'s 84, and count 179; parameters prune to March; a query on `phone` reads all 12 partitions, 940 pages; `date_trunc` around `created_at` reads all 12; a 2027 order fails with `23514` and, after a default partition is added, lands in `orders_default`. `scripts/diagrams/backend_model.py` recomputes the month counts and the 179 refunds. Step 7 is the learner's own and isn't in the lab.
