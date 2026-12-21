---
id: f8f820dd-1a48-49f2-83bd-93e9e2133001
---

# Partitioning 2: Dropping a Month, and the Rules That Come With It

**With one partition a month, throwing a month away is dropping one table, but partitioning brings rules about keys and missing months.**

## What dropping a partition is
<!-- bite: a2c0b4cd-c9e1-4a7c-a0f6-d7c099fb1944 -->

How do you delete a whole month of orders in one step? Drop its partition: one table goes, with no row-by-row delete and nothing left to clean up. The price is a set of rules, about primary keys and about months that don't have a partition yet.

## Why retention is partitioning's best trick
<!-- bite: 6960322b-da17-4e50-9964-0153601c9187 -->

Mama Put keeps a year of orders. Every month, the oldest month has to go, for privacy and to keep the database a sensible size. On an ordinary table that's `DELETE FROM orders WHERE created_at < …`: nearly 9,000 rows found, marked dead one by one and logged, and their space not given back until a vacuum.

With [[backend/06-data-modelling/05-partitioning-1/index|Partitioning 1]]'s monthly partitions, January is one table. Taking it out of `orders` and dropping it writes almost nothing and hands the space straight back. This lesson measures that. Then it meets three rules partitioning brings: the primary key has to include the partition key, a lookup by id alone reads every month, and a row in the default partition can stop you creating a month.

## Before you start
<!-- bite: b6009c00-8f57-4150-9752-0837d35c4ca2 -->

You should have finished [[backend/06-data-modelling/05-partitioning-1/index|Partitioning 1]]: you've built `orders` with a partition a month and read pruning from `scanned`.

After this lesson you will be able to:

1. Remove a month of data by detaching and dropping a partition, and say why it beats `DELETE`.
2. Explain why a partitioned table's primary key must include the partition key, and what that allows.
3. Find a row by id efficiently in a partitioned table.
4. Create partitions ahead of time, and avoid the default-partition trap.

## Where we stopped
<!-- bite: cc2cb2c3-713e-41e7-b430-f4cdf3b08f15 -->

`store/model/` has `orders` partitioned by month, `fill.sql` with 100,000 orders, and `partitions.ts` to list what a query read. That table had no primary key. Today it gets one, and that's where the first rule appears.

## Think of it like this
<!-- bite: e56ba592-1e76-4c0b-ab76-ee88dac4a0d7 -->

Mama Put's receipts are in 12 monthly boxes. At the start of February next year, last January's receipts have to go. With one big box, she'd go through every receipt pulling out January's. With monthly boxes, she picks up the January box and throws it away. One move.

Then she numbers her receipts. With monthly boxes, she numbers each box from 1, so there's a receipt 42 in January and another receipt 42 in May. To find "receipt 42", she now needs to know the month too.

**Where the picture stops working.** Mama Put can tell at a glance which box to buy for next month. The database won't make a partition by itself: if nobody creates next month's partition before it starts, orders have nowhere to go.

## Terms used in this lesson
<!-- bite: 009bee63-9999-43a7-bc2e-54888a83d808 -->

1. **Retention**: This is keeping data only as long as you need to, and removing it after.
2. **Detach**: This is `ALTER TABLE … DETACH PARTITION`: the partition stops being part of the partitioned table and becomes an ordinary table.
3. **Dead row**: This is a row a `DELETE` has marked as gone. It still takes space on its page until `VACUUM` reclaims it.
4. **WAL** (write-ahead log): This is the log of every change the database makes, written before the change itself. More WAL means more disk writing and more for replicas to copy.
5. **Composite primary key**: This is a primary key made of more than one column, here `(id, created_at)`.

## Step 1: the table with a primary key
<!-- bite: b55fb845-737d-448a-a22b-42fcfea1cbbe -->

Try the obvious design first, a primary key on `id` alone:

```sql
CREATE TABLE bad (id bigint PRIMARY KEY, created_at timestamptz NOT NULL) PARTITION BY RANGE (created_at);
```

<details><summary>What you should see</summary>

`ERROR 0A000: unique constraint on partitioned table must include all partitioning columns`. Each partition has its own index. PostgreSQL can only promise "unique" if the key tells it which partition to check, and that means the key must include `created_at`.

</details>

So, in `store/model/`, rewrite `partitioned.sql` with the key it allows:

```sql
-- Lesson 05's table, now with a primary key. It has to include created_at, the partition key.
CREATE TABLE orders (
  id         bigint NOT NULL,
  phone      text   NOT NULL,
  status     text   NOT NULL,
  total_kobo bigint NOT NULL,
  created_at timestamptz NOT NULL,
  PRIMARY KEY (id, created_at)
) PARTITION BY RANGE (created_at);
```

## Step 2: creating months from code
<!-- bite: 03bb8f40-34a0-4bc3-84ef-0328ec95eb37 -->

The partitions now come from a small module the scheduled jobs can call. Create `months.ts`:

```ts
import pg from "pg";

type Db = pg.Pool | pg.PoolClient;

// "2026-03" → the partition's name and its range, in Lagos time.
function month(m: string) {
  const [y, mo] = m.split("-").map(Number);
  const next = mo === 12 ? `${y + 1}-01` : `${y}-${String(mo + 1).padStart(2, "0")}`;
  return { name: `orders_${m.replace("-", "_")}`, from: `${m}-01 00:00+01`, to: `${next}-01 00:00+01` };
}

// Make a month's partition. Run it from a scheduled job well before the month starts.
export async function createMonth(db: Db, m: string) {
  const { name, from, to } = month(m);
  await db.query(`CREATE TABLE IF NOT EXISTS ${pg.escapeIdentifier(name)} PARTITION OF orders
                  FOR VALUES FROM (${pg.escapeLiteral(from)}) TO (${pg.escapeLiteral(to)})`);
}

// Throw a whole month away: take it out of orders, then drop the table. No row-by-row delete.
export async function dropMonth(db: Db, m: string) {
  const name = pg.escapeIdentifier(month(m).name);
  await db.query(`ALTER TABLE orders DETACH PARTITION ${name}`);
  await db.query(`DROP TABLE ${name}`);
}
```

## Step 2: twelve months, filled
<!-- bite: 1e21d382-9bc7-43e5-81eb-0c50bdbf6aaf -->

Create the 12 months of 2026 with `createMonth(pool, "2026-01")` to `createMonth(pool, "2026-12")`, run `fill.sql` from Partitioning 1, then `VACUUM ANALYZE orders`. As before, keep an ordinary copy to compare: `CREATE TABLE orders_flat AS SELECT * FROM orders; ALTER TABLE orders_flat ADD PRIMARY KEY (id);`.

## Step 2: what each piece does
<!-- bite: de7d626b-8109-4ebe-943a-784c17fd3e92 -->

1. **`month("2026-03")`** turns a month into the partition's name, `orders_2026_03`, and its range in Lagos time. December's next month is January of the next year.
2. **`createMonth`** makes the partition. `IF NOT EXISTS` means a job that runs every day can call it safely; only the first call does anything.
3. **`dropMonth`** detaches the partition, then drops it. Detaching first means the drop happens on a table no query uses any more.
4. **`pg.escapeIdentifier` and `pg.escapeLiteral`** quote the name and the dates, because DDL (`CREATE`, `ALTER`) can't take `$1` parameters.

## Step 3: throwing January away, two ways
<!-- bite: 9dad67e3-987e-4c0a-8667-4a3e464c6f62 -->

The lab measures the WAL each way writes, from `pg_current_wal_insert_lsn()` before and after, as in [[backend/05-database-internals/02-indexes-2/index|Indexes 2]]. First the ordinary table:

```sql
DELETE FROM orders_flat WHERE created_at < '2026-02-01 00:00+01';
SELECT pg_relation_size('orders_flat') / 8192;
```

Then the partitioned one: `await dropMonth(pool, "2026-01")`. Predict first: which writes more, and by roughly how much?

<details><summary>What you should see</summary>

The `DELETE` removes 8,927 orders and writes about 502,000 bytes of WAL, and the table is still 960 pages: the dead rows keep their space until a vacuum. Dropping the partition writes about 12,000 bytes, and January's pages are gone at once. `orders` now has 91,073 orders.

</details>

## Dropping against deleting
<!-- bite: b1adbe26-28cd-4c83-9784-22b4c3e0f038 -->

![WAL written to throw away January's 8,927 orders: about 502,000 bytes with DELETE, about 12,000 by detaching and dropping the partition](../../images/bm-drop-vs-delete.svg)

## Why the drop is so cheap
<!-- bite: 88d8cb5e-e3e4-4ea7-bb61-38acd1b957e2 -->

About 40 times less writing, no dead rows, and no vacuum to wait for. A `DELETE` does work for every row: find it, mark it dead, log it, and update every index. A drop removes one table's files and a few catalog rows, however many orders were in it.

This is often the reason to partition at all. A table that loses a month every month is a table that wants a partition a month.

**Done when** you have both WAL numbers and the 960 pages.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py partitioning-2/typescript` starts a throwaway PostgreSQL, runs the checks, and checks this page still shows the same code.

## Step 4: finding one order by id
<!-- bite: 0dae13e4-99e0-403c-a376-9cd357286484 -->

`GET /orders/42000` runs `SELECT * FROM orders WHERE id = 42000`. Use `scanned` from Partitioning 1 (copy `partitions.ts` across). Predict the number of partitions.

<details><summary>What you should see</summary>

11 partitions (January is gone) and 26 pages. Each partition has its own index on `(id, created_at)`, and with no date, the planner has to look in every one. Add the date, `AND created_at = '2026-05-26 20:00+01'`, and it reads one partition, 3 pages.

</details>

![Pages read to find order 42,000 in 11 monthly partitions: 26 by id alone, 3 by id and created_at](../../images/bm-lookup-by-id.svg)

**Done when** you've seen 26 pages and 3.

## Ids that carry their month
<!-- bite: c5ec9bc0-9d1f-45de-a6b7-f949adc45e29 -->

26 pages is still fast, but it grows with every month you keep, and each extra partition is one more index to search. Three ways out:

1. **Put the date in the URL or the request.** An API that already knows the order's date passes it, and the query prunes.
2. **Use an id that contains its time.** A UUIDv7 from [[backend/05-database-internals/03-btrees-and-lsm-trees-1/index|B-Trees and LSM Trees 1]] starts with a timestamp, so the API can work out `created_at`'s month from the id itself. Partition by the id's range, or recover the date and add it to the query.
3. **Keep a small lookup table** of `id → created_at`, unpartitioned, indexed on `id`. One extra lookup, then a pruned query.

## Step 5: the same id twice
<!-- bite: 9140dd28-be14-499f-afd2-0d9952981f90 -->

The key is `(id, created_at)`. That makes a row unique by both together, and nothing else. Insert a second order with id 42000, in November:

```sql
INSERT INTO orders VALUES (42000, '08000000001', 'paid', 100000, '2026-11-02 12:00+01');
SELECT count(*) FROM orders WHERE id = 42000;
```

<details><summary>What you should see</summary>

It succeeds, and the count is 2. Two different orders, both "order 42000". The database can't stop it: each partition only checks its own rows.

</details>

The guard has to come from how ids are made. An identity column or sequence (`GENERATED ALWAYS AS IDENTITY`) on the partitioned table hands out each number once across all partitions, and UUIDs don't repeat. What you mustn't do is let callers choose ids, or copy ids in from somewhere else, and trust the key to catch a repeat.

**Done when** you've seen the count of 2 and can say what would have stopped it.

## Step 6: the default-partition trap
<!-- bite: f871049a-a7a6-4cc0-8da9-39535b39bdf6 -->

Partitioning 1 added a default partition to catch stray rows. Add it, and suppose no job created January 2027 in time, so its first order goes into the default:

```sql
CREATE TABLE orders_default PARTITION OF orders DEFAULT;
INSERT INTO orders VALUES (200001, '08000000001', 'paid', 100000, '2027-01-05 12:00+01');
```

Now the job runs late: `await createMonth(pool, "2027-01")`.

<details><summary>What you should see</summary>

`ERROR 23514: updated partition constraint for default partition "orders_default" would be violated by some row`. January 2027's partition would own a row that's sitting in the default, so PostgreSQL refuses. `createMonth(pool, "2027-02")` works: nothing for February is in the default.

</details>

## The trap, drawn
<!-- bite: e5d20eea-ce61-41f4-a7fb-c8fcd9fa46c9 -->

![The default partition trap: once a row for January 2027 is in the default partition, January 2027's partition can't be created](../../images/bm-default-trap.svg)

The way out is to detach the default, create the month, move its rows across with `INSERT … SELECT` and `DELETE`, and attach the default again, all while orders keep arriving. Much easier never to need it: **create partitions months ahead**, from a daily job that calls `createMonth` for the next three months, and alert if the default partition ever has a row in it. Tools such as `pg_partman` do this job for you.

**Done when** you've seen the error, and February succeeding.

## Step 7: your turn
<!-- bite: ae68f409-1c41-4b33-b7cd-f255d27ef977 -->

On your own, without the lab: write `keepMonths(db, today, keep)`, the daily retention job. It should create the next 3 months' partitions with `createMonth` and drop every partition older than `keep` months with `dropMonth`. Run it with `today = "2026-12-14"` and `keep = 6`, then list the partitions that remain.

<details><summary>What you should see</summary>

Partitions from June 2026 (or July, depending on whether you count the current month) to March 2027. Run it a second time: nothing changes, because `createMonth` uses `IF NOT EXISTS` and the old months are already gone. A job that's safe to run twice is the kind to put on a schedule.

</details>

**Done when** running the job twice leaves the same partitions.

## Check your understanding
<!-- bite: cc268fff-3fdc-457e-8fc2-1ced0eef8a12 -->

Try each one before you open the answer.

1. <!-- q: mcq id="1e9c47b2" -->
   A `logs` table is partitioned by day on `logged_at`. Which primary key will PostgreSQL accept?

   - [ ] `(id)`
   - [x] `(id, logged_at)`
   - [ ] `(logged_at)` only, never `id`
   - [ ] none: partitioned tables can't have primary keys

   <details><summary>Answer</summary>

   `(id, logged_at)`. A unique constraint on a partitioned table must include every partitioning column, so each partition can check uniqueness on its own. `(logged_at)` alone would be accepted too, but two logs in the same instant would then clash.

   </details>

2. <!-- q: mcq id="7b4d2e08" -->
   Why does dropping a month's partition write far less WAL than deleting the same rows?

   - [ ] dropped data isn't really removed
   - [x] a drop removes one table's files; a delete marks, logs and un-indexes every row
   - [ ] deletes are logged twice
   - [ ] the drop happens in memory only

   <details><summary>Answer</summary>

   A `DELETE` does work for every row: marking it dead, logging the change and updating each index entry. Dropping a partition removes its files and a few catalog rows, whatever it held.

   </details>

3. <!-- q: exact id="c03f8a61" answer="24" -->
   A table is partitioned by month and keeps two years. A query looks one row up by `id` alone, with no date. How many partitions does it search?

   <details><summary>Answer</summary>

   24: with no date, the planner can't rule any month out, so it searches each partition's index.

   </details>

4. <!-- q: mcq id="5f60b1d3" -->
   A daily job creates next month's partition. It failed for a week, and orders for the new month went into the default partition. What happens when the job finally runs?

   - [ ] it creates the partition and moves the rows across
   - [x] it fails, because rows in the default belong to the new partition's range
   - [ ] it succeeds and the rows stay in the default for ever
   - [ ] the default partition is dropped

   <details><summary>Answer</summary>

   It fails with `23514`: creating the partition would leave rows in the default that now belong elsewhere. The rows have to be moved by hand first. Creating partitions months ahead, and alerting on any row in the default, avoids it.

   </details>

5. <!-- q: open id="e8a52c94" -->
   A team must delete users' activity older than 90 days, every night, from a 2-billion-row table. Their `DELETE` takes hours, the table never shrinks, and replicas fall behind each night. Propose a design, and say what it changes for their queries and primary key.

   <details><summary>Answer</summary>

   Partition the table by day (or week) on the activity's timestamp. The nightly job detaches and drops the partitions older than 90 days, and creates partitions a few days ahead. Each drop writes almost no WAL, so replicas keep up, and the space is freed at once. Queries that filter on the timestamp read only the partitions they need; lookups by id alone search every partition, so add the date where they can. The primary key has to become `(id, timestamp)`, so ids must be unique by construction (an identity column or UUIDs).

   </details>

## Before moving on
<!-- bite: f8a72a09-287a-45cd-b9ed-4796e99861d6 -->

Partitioning splits a table into pieces, but every piece is still on one server, sharing one CPU, one disk and one set of connections. When the reads alone are too many for one server, the next step is a second server holding a copy. In [[backend/06-data-modelling/07-read-replicas-1/index|Read Replicas 1]] we start a replica of Mama Put's database, send reads to it, and meet the problem every replica has: it's always a little behind.

## Related
<!-- bite: 005d84de-bf9a-4126-81e1-643fd93428d0 -->

- [[backend/06-data-modelling/05-partitioning-1/index|Partitioning 1]]: partitions and pruning.
- [[backend/05-database-internals/13-migrations-on-a-live-table/index|Migrations on a Live Table]]: moving data on a table that's in use, as the default-partition fix needs.
- [[backend/05-database-internals/03-btrees-and-lsm-trees-1/index|B-Trees and LSM Trees 1]]: UUIDv7, an id that carries its time.

## About this lesson
<!-- bite: 63be91a2-9726-4168-8d2d-ca2a3aff437c -->

- **Level:** intermediate. Part 2 of 2 on partitioning, backend section 06.
- **Checked:** the lab runs every step on a throwaway PostgreSQL 18.6 and asserts: a primary key on `id` alone fails with `0A000`; `DELETE` removes 8,927 January orders, writes between 450,000 and 560,000 bytes of WAL and leaves `orders_flat` at 960 pages; `dropMonth` writes under 20,000 bytes and leaves 91,073 orders; `id = 42000` reads 11 partitions and 26 pages, and with its date one partition and 3 pages; a second order 42000 in November is accepted, giving a count of 2; with a January 2027 row in the default partition, `createMonth("2027-01")` fails with `23514` and February succeeds. The WAL numbers in the picture are one run's (502,088 and 12,344 bytes). `scripts/diagrams/backend_model.py` checks them against the lab's ranges. That an identity column on the partitioned table numbers rows once across all partitions, and what `pg_partman` does, are from their documentation, not run here. Step 7 is the learner's own and isn't in the lab.
