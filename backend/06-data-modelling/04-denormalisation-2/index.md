---
id: de131859-bea3-4545-ae97-79448439d7c1
---

# Denormalisation 2: A Report Worked Out Once, Read Many Times

**A materialized view is a query whose answer is stored as a table and worked out again only when you refresh it.**

## What a materialized view is
<!-- bite: 6d321c83-0ade-4253-ad89-ecfeaed29561 -->

Mama Put's daily sales report shows every day of the year: how many orders, and what they took. It's one `GROUP BY` over the orders table, so every time the owner opens it, the database reads every order there has ever been.

The numbers for last Tuesday don't change. Working them out again on every visit is wasted work. A **materialized view** runs the report's query once and keeps the answer, 348 small rows, as a table. Opening the report reads those rows. The catch is in the name of the command that brings it up to date, `REFRESH`: between refreshes the stored answer is behind the orders. This lesson measures the saving, sees the view fall behind, and finds the refresh that doesn't lock the report while it runs.

## Before you start
<!-- bite: fd1e9322-a246-499c-a826-c15adf9b5494 -->

You should have finished [[backend/06-data-modelling/03-denormalisation-1/index|Denormalisation 1]]: you've copied a fact on purpose and kept it right with a trigger.

After this lesson you will be able to:

1. Create a materialized view and show what it saves, in pages read.
2. Explain why a materialized view is stale until refreshed, and see it happen.
3. Refresh without locking readers out, and say what that needs.
4. Choose between a trigger-kept copy and a refreshed view for a given page.

## Where we stopped
<!-- bite: 42e0979b-41bb-445a-baf4-1f4e5ec32a3a -->

`store/model/` has customers with copied counts kept right by a trigger. That worked because each order changes one small number. The daily report is different: it's a summary of the whole table, and keeping it right on every insert would mean a trigger that rewrites part of the report each time. A copy refreshed every few minutes is simpler.

## Think of it like this
<!-- bite: 86293cbf-29cb-4768-a5b4-767b498c1bcd -->

At the end of each day, Mama Put writes the day's total on a board by the counter: "Monday: 287 plates". When someone asks how last month went, she reads the board instead of adding up a month of receipts.

The board is only as new as the last time she wrote on it. An order at 4 pm today isn't on the board until she updates it tonight. That's fine for "how did last month go?", and wrong for "how many plates have we sold so far today?".

**Where the picture stops working.** Mama Put rewrites one line. A plain `REFRESH` rewrites the whole board, and nobody can read it while she does. That's what the `CONCURRENTLY` option fixes.

## Terms used with materialized views
<!-- bite: 8e4ccf62-a8b3-43b7-b672-cdd46843c537 -->

1. **View**: This is a saved query you can select from like a table. A plain view runs its query every time it's read.
2. **Materialized view**: This is a view whose result is stored on disk. Reading it reads the stored rows; the query only runs at refresh.
3. **Refresh**: This is running the view's query again and replacing the stored rows with the new answer.
4. **Stale**: This describes a copy that's behind its source. A materialized view is stale from the first change after its last refresh.
5. **Read model**: This is any copy of data shaped for one screen or report, kept separately from the tables the writes go to.

## Step 1: the report, from the orders
<!-- bite: e5e8bea3-17aa-4d22-9017-2ef2e39e323d -->

In `store/model/`, load 100,000 orders, one every 5 minutes from 1 January 2026, each with a total. (The lab's `orders.sql` is the same idea as Indexes 1, with a `total_kobo` column.) Then create `report.ts`:

```ts
import pg from "pg";

type Db = pg.Pool | pg.PoolClient;

// The report, worked out from every order, every time someone opens it.
export const FROM_ORDERS = `
  SELECT (created_at AT TIME ZONE 'Africa/Lagos')::date::text AS day, count(*) AS orders, sum(total_kobo) AS takings_kobo
  FROM orders GROUP BY 1 ORDER BY 1`;

// The same report, read from the stored copy.
export const FROM_VIEW = "SELECT day::text AS day, orders, takings_kobo FROM daily_sales ORDER BY day";

// Work the copy out again. Plain REFRESH locks readers out while it runs;
// CONCURRENTLY lets them keep reading the old copy, but needs a unique index on the view.
export async function refresh(db: Db, concurrently = false) {
  await db.query(`REFRESH MATERIALIZED VIEW ${concurrently ? "CONCURRENTLY " : ""}daily_sales`);
}

export async function pagesRead(db: Db, sql: string): Promise<number> {
  const { rows } = await db.query(`EXPLAIN (ANALYZE, BUFFERS, TIMING OFF, FORMAT JSON) ${sql}`);
  const top = rows[0]["QUERY PLAN"][0].Plan;
  return top["Shared Hit Blocks"] + top["Shared Read Blocks"];
}
```

## Step 1: what the report does
<!-- bite: c909d680-858b-4de1-a07c-4c4ad4e277ca -->

`FROM_ORDERS` is the report: orders grouped by their day in Lagos time, counted and summed. `::text` makes the day come back as `'2026-01-01'`, not a JavaScript date.

## Step 1: what it reads
<!-- bite: d7ba920e-5815-42a8-b5fe-57a9022045ff -->

Print `await pagesRead(pool, FROM_ORDERS)` and the first and last rows. Then ask how big the table is: `SELECT pg_relation_size('orders') / 8192;`.

<details><summary>What you should see</summary>

834 pages, the whole table. 348 days: the first, 1 January, has 287 orders taking 71,750,000 kobo (₦717,500), and the last, 14 December, has 65 so far. Every visit reads every order to produce 348 rows.

</details>

**Done when** you've seen 834 pages and 348 rows.

## Step 2: store the report
<!-- bite: 155e5f53-aa61-4ceb-8d9a-b07cea214b7f -->

Create `daily.sql`:

```sql
-- The daily sales report, worked out once and stored as a table you can read.
CREATE MATERIALIZED VIEW daily_sales AS
SELECT (created_at AT TIME ZONE 'Africa/Lagos')::date AS day,
       count(*)        AS orders,
       sum(total_kobo) AS takings_kobo
FROM orders
GROUP BY 1;
CREATE UNIQUE INDEX daily_sales_day ON daily_sales (day);
ANALYZE daily_sales;
```

## Step 2: what the view reads
<!-- bite: 86fd3d7b-9b1e-4b32-b736-13d92ea5a274 -->

`CREATE MATERIALIZED VIEW … AS` runs the query now and stores its 348 rows. The unique index is needed in Step 5. `ANALYZE` gives the planner the view's row count; without it, the first reads of a new view can be planned badly. Run it, then print `await pagesRead(pool, FROM_VIEW)` and compare the rows with `FROM_ORDERS`.

<details><summary>What you should see</summary>

4 pages, the whole view, and exactly the same 348 rows as the report from the orders.

</details>

![Pages read by the daily sales report: 834 from the orders, 4 from the materialized view](../../images/bm-report-pages.svg)

**Done when** both queries return the same rows and the view reads 4 pages.

## Step 3: the view falls behind
<!-- bite: 19f2a5c5-bb54-42c7-8124-fb956ef38081 -->

Place one more order, on 14 December, then read the report from the view and from the orders:

```sql
INSERT INTO orders VALUES (100001, '08000000001', 500000, '2026-12-14 10:00+01');
```

Predict first: what does the view say about 14 December?

<details><summary>What you should see</summary>

The view still says 65 orders; the orders say 66. Then `await refresh(pool)` and read again: 66, and the two match.

</details>

## Stale, drawn
<!-- bite: 3c30d591-bc13-47df-8d8c-1c7a65da51dc -->

![A materialized view is a copy made at refresh time: an order placed after it isn't there until the next refresh](../../images/bm-view-stale.svg)

The view doesn't drift the way Denormalisation 1's copy did. It can't be wrong in a way that lasts, because every refresh rebuilds it from the source. It's just old: as old as the last refresh.

**Done when** you've seen 65, then 66 after the refresh.

## Step 4: a refresh locks the report
<!-- bite: aa3f53b5-bd5c-4347-ab32-e126e67a414d -->

A refresh runs the whole query again: here that's the 834 pages, and on a big table, minutes. What happens to someone opening the report meanwhile? The lab holds a refresh open in a transaction on one connection, and reads the report on another:

```ts
await a.query("BEGIN");
await refresh(a);                 // the refresh has run, but isn't committed
const read = b.query(FROM_VIEW);  // the report page
```

<details><summary>What you should see</summary>

The read waits; `pg_stat_activity` shows it waiting on a lock. It returns its 348 rows only after `a` commits. A plain refresh takes an exclusive lock on the view, so nobody can read it until the new rows are in.

</details>

![Plain REFRESH locks readers out until it commits; REFRESH CONCURRENTLY lets them read the old copy meanwhile](../../images/bm-refresh-locks.svg)

**Done when** you've seen the read wait, and can say what it was waiting for.

## Step 5: refreshing concurrently
<!-- bite: 0cc2b763-67c5-4a6e-8594-931e0181a3bd -->

`refresh(a, true)` runs `REFRESH MATERIALIZED VIEW CONCURRENTLY`. It builds the new answer to one side, compares it with the old one row by row, and changes only the rows that differ. Readers keep reading the old copy until it's done. Run Step 4 again with `true`.

<details><summary>What you should see</summary>

The read returns 348 rows at once, while the refresh is still uncommitted.

</details>

To compare row by row, PostgreSQL has to know which old row matches which new one. That's what the unique index on `day` is for. Drop it (`DROP INDEX daily_sales_day`) and try again: `ERROR 55000: cannot refresh materialized view "public.daily_sales" concurrently`, with the hint to create a unique index.

**Done when** the concurrent refresh doesn't block the read, and you've seen the error without the index.

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py denormalisation-2/typescript` starts a throwaway PostgreSQL, runs the checks, and checks this page still shows the same code.

## How stale is too stale?
<!-- bite: 2c5ca7d3-e908-4349-a3ae-9193efb3557d -->

A refresh runs on a schedule: a cron job, or a background worker, every 5 minutes or every night. The right interval is a product question, not a database one. Ask whoever reads the page:

1. **"How did last month go?"** Hours old is fine. Refresh nightly.
2. **"How are we doing today?"** Minutes old may be fine. Refresh every 5 minutes, and show "updated 3 minutes ago" on the page, so nobody mistakes it for live.
3. **"How many portions of jollof are left?"** Seconds matter. Don't use a refreshed copy: read the source, or keep the number right on every write, as in Denormalisation 1.

A refresh costs the whole query each time. If it reads the whole table every 5 minutes, it's doing the expensive report 288 times a day whether anyone looks or not, which is only a win if the report is opened more often than that.

## Which copy for which job
<!-- bite: c54f2f8e-4d28-455e-bdff-22891d31971b -->

| | kept right on every write (Denormalisation 1) | refreshed on a schedule (this lesson) |
|---|---|---|
| how new | always current | as old as the last refresh |
| cost on each write | extra work in every transaction | none |
| cost to keep it right | the trigger, plus drift checks | the refresh query, every interval |
| suits | a small number per row: a count, a total | a summary of many rows: a report, a leaderboard |

Both are read models: copies shaped for one screen, with the normalised tables still the source of truth. Section 11 builds on the idea with CQRS, where every read goes to models like these.

## Step 6: your turn
<!-- bite: e9307a8e-4e59-4a7d-879a-6c0d09a484b7 -->

On your own, without the lab: Mama Put wants a "top 10 customers this year by spend" panel on the admin home page, opened about 2,000 times a day, and she's happy for it to be an hour old. Write the materialized view, the unique index it needs for a concurrent refresh, and the one query the panel runs. Then say how often a refresh should run, and why a trigger-kept copy would be the wrong tool here.

<details><summary>What you should see</summary>

`CREATE MATERIALIZED VIEW top_customers AS SELECT phone, sum(total_kobo) AS spent_kobo FROM orders WHERE created_at >= '2026-01-01 00:00+01' GROUP BY phone ORDER BY spent_kobo DESC LIMIT 10;`, then `CREATE UNIQUE INDEX ON top_customers (phone);`, and the panel runs `SELECT * FROM top_customers ORDER BY spent_kobo DESC`. Refresh hourly, concurrently: 24 full scans a day instead of 2,000. A trigger would have to work out, on every order, whether the top 10 had changed, which needs most of the same query anyway.

</details>

**Done when** your view returns 10 rows and refreshes concurrently.

## Check your understanding
<!-- bite: 06f88860-0562-446b-acbd-4a33006c6528 -->

Try each one before you open the answer.

1. <!-- q: mcq id="a1d7e350" -->
   A materialized view of monthly sales was refreshed at midnight. At 2 pm, 40 orders have been placed today. What does the view say about today?

   - [ ] all 40 orders: views always show the latest data
   - [x] nothing about the 40 orders until the next refresh
   - [ ] an error, because it's out of date
   - [ ] half of them

   <details><summary>Answer</summary>

   The view holds the answer as of its last refresh, midnight. Orders since then aren't in it until it's refreshed again.

   </details>

2. <!-- q: exact id="4b8f21ca" answer="288" -->
   A materialized view is refreshed every 5 minutes, all day. How many times a day does its query run?

   <details><summary>Answer</summary>

   288: 24 hours × 12 refreshes an hour.

   </details>

3. <!-- q: mcq id="e7c03d95" -->
   `REFRESH MATERIALIZED VIEW CONCURRENTLY league_table` fails with error 55000. What's missing?

   - [ ] the view has no rows
   - [ ] the refresh must run outside a transaction
   - [x] a unique index on the view, so new rows can be matched to old ones
   - [ ] `ANALYZE` on the view

   <details><summary>Answer</summary>

   A unique index with no `WHERE` clause. A concurrent refresh compares the new answer with the old one row by row, and needs a unique key to match them.

   </details>

4. <!-- q: mcq id="35f9ab62" -->
   Which page suits a materialized view refreshed every 10 minutes?

   - [ ] the checkout's "items left in stock"
   - [x] a dashboard of sales by region this quarter
   - [ ] a user's own list of orders right after they place one
   - [ ] a bank balance

   <details><summary>Answer</summary>

   The quarterly dashboard: it's a summary of many rows, and 10 minutes old makes no difference to it. The others must be current, or a user acts on a wrong number.

   </details>

5. <!-- q: open id="9e2d6b1f" -->
   A reporting page reads a materialized view, and users complain that it freezes for 40 seconds every hour, on the hour. Explain the likely cause and the fix, including anything the fix needs.

   <details><summary>Answer</summary>

   An hourly plain `REFRESH MATERIALIZED VIEW` takes an exclusive lock on the view for as long as the query runs, about 40 seconds, so every read waits. Switch to `REFRESH MATERIALIZED VIEW CONCURRENTLY`, which lets readers keep reading the old rows. It needs a unique index on the view (no `WHERE` clause). The refresh does a little more work, since it compares old and new rows, but nobody waits.

   </details>

## Before moving on
<!-- bite: a0614fb9-3117-4603-a839-1f8ade1d609b -->

Copies make reads cheap, but every one of them still starts from one orders table, and that table keeps growing. A year of orders is 834 pages here. Ten years at ten times the trade is far bigger, and most queries only want this month. In [[backend/06-data-modelling/05-partitioning-1/index|Partitioning 1]] we split the orders table into one table a month, so a query about March reads only March.

## Related
<!-- bite: d4737989-7296-449c-b359-d141ec17303c -->

- [[backend/06-data-modelling/03-denormalisation-1/index|Denormalisation 1]]: the copy kept right on every write.
- [[backend/05-database-internals/13-migrations-on-a-live-table/index|Migrations on a Live Table]]: the lock queue, which a plain refresh joins.
- [[databases/17-the-query-pipeline-1|The query pipeline]]: what the database does with the query inside a view.

## About this lesson
<!-- bite: c617a5e7-5b10-4720-8182-13868c8dedad -->

- **Level:** intermediate. Part 2 of 2 on denormalisation, backend section 06.
- **Checked:** the lab loads 100,000 orders into a throwaway PostgreSQL 18.6 and asserts: the report from the orders reads all 834 pages and returns 348 days (1 January: 287 orders, 71,750,000 kobo; 14 December: 65 orders); the view reads all 4 of its pages and returns the same rows; after one more order the view says 65 until a refresh, then 66 and matches the orders; a reader waits on a lock while a plain refresh is uncommitted and gets 348 rows after the commit; with `CONCURRENTLY` the reader is answered at once; without the unique index the concurrent refresh fails with `55000`. `scripts/diagrams/backend_model.py` checks the day counts. The lab's `orders.sql` isn't shown on this page; Step 6 is the learner's own and isn't in the lab.
