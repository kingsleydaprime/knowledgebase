---
id: 999d93be-05de-4ea3-9ba0-229618e54c6d
---

# Query Plans 2: EXPLAIN ANALYZE and a Plan That Went Wrong

**`EXPLAIN ANALYZE` runs the query for real and prints, beside every guess, what actually happened, so you can find the step where the planner's guess was wrong and fix the cause.**

## What EXPLAIN ANALYZE is
<!-- bite: d120373a-e317-4d8b-8021-b821cc623b41 -->

[[backend/05-database-internals/05-query-plans-1/index|Query Plans 1]] read plans the planner *intended* to run. Every row count in them was a guess. `EXPLAIN ANALYZE` runs the query, times each step, counts the rows each one really produced, and prints the guess and the truth side by side.

That's the tool for the most common database complaint a backend gets: "this endpoint was fast yesterday and slow today, and nobody changed the code". Usually the data changed, the planner's picture of the data didn't, and it chose a plan that suits the old picture.

## Before you start
<!-- bite: 7b6a724e-10f2-418d-8908-f5838001cb67 -->

You should have finished [[backend/05-database-internals/05-query-plans-1/index|Query Plans 1]]: you can read a plan from the bottom up and say what `cost` and `rows` mean.

After this lesson you will be able to:

1. Read `actual rows`, `loops` and `Buffers` on an `EXPLAIN ANALYZE` line.
2. Find the step where the guess and the truth are furthest apart.
3. Explain how out-of-date statistics lead to a bad plan, and fix it with `ANALYZE`.
4. Follow a short routine for a slow endpoint.

## Where we stopped
<!-- bite: 918e49c6-01de-4326-b3a7-4a3c791872db -->

`store/` has the orders, the menu and `plan.ts`. Mama Put's accountant has a report, `GET /reports/refunds`, which adds up the money paid on refunded orders. Last night a payment-provider problem refunded a third of all paid orders, and this morning the report is slow. Today `store/` gets `analyze.ts`, which shows each step's guess next to what happened.

## Think of it like this
<!-- bite: e863b379-8c07-48df-a143-1f10dd67b3d0 -->

Your sister plans her trip to the shop from what she remembers: "There's only one bag of rice left, I'll carry it in my hand." But since she last looked, a delivery came: there are thirty bags. She walks to the shop thirty times, one bag in her hand each trip, because her plan was right for one bag.

If she had looked again before planning, she'd have taken the wheelbarrow once.

**Where the picture stops working.** Your sister would notice by the third trip and change her plan. A database never changes plans halfway through a query: it runs the plan to the end, however badly it fits.

## Terms used in this lesson
<!-- bite: 183a0433-d5f0-4b18-9e5b-1ce9f54ba4fe -->

1. **Statistics**: These are the planner's notes about each table: how many rows, the most common values in each column and how often they appear, and how the rest are spread out. `ANALYZE` makes them from a sample of the table.
2. **Estimate** (or **guess**): This is the row count the planner expected from a step, `rows` in the plan.
3. **Actual rows**: This is how many rows the step really produced, per loop.
4. **Loops**: This is how many times the step ran. A step under a nested loop runs once for every row from the other side.
5. **Autovacuum**: This is PostgreSQL's background worker that, among other things, runs `ANALYZE` on tables that have changed a lot. It runs on its own schedule, not the moment your data changes.

## Step 1: a helper that shows guess and truth
<!-- bite: 6394cc6c-0bdc-483b-9a4a-542393ff5050 -->

In `store/`, create `payments.sql` and run it with `psql -f payments.sql`. It adds a payment for every paid order and an index on `status`:

```sql
-- A payment for every paid order, and an index on status for the reports.
CREATE INDEX orders_status_idx ON orders (status);
CREATE TABLE payments (order_id bigint PRIMARY KEY, kobo int NOT NULL);
INSERT INTO payments SELECT id, 250000 FROM orders WHERE status = 'paid';
ANALYZE payments;
ANALYZE orders;
```

Then create `store/analyze.ts`:

```ts
import pg from "pg";

export type Step = {
  node: string; on?: string;
  guess: number; actual: number; loops: number; // rows the planner expected, rows it got (per loop)
  pages: number; children: Step[];
};

// Runs the query under EXPLAIN ANALYZE and keeps, for every step, the planner's guess next to what happened.
export async function explainAnalyze(db: pg.Client, sql: string): Promise<{ top: Step; ms: number }> {
  const { rows } = await db.query(`EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) ${sql}`);
  const out = rows[0]["QUERY PLAN"][0];
  return { top: toStep(out.Plan), ms: out["Execution Time"] };
}

function toStep(n: any): Step {
  return {
    node: n["Node Type"], on: n["Index Name"] ?? n["Relation Name"],
    guess: n["Plan Rows"], actual: n["Actual Rows"], loops: n["Actual Loops"],
    pages: n["Shared Hit Blocks"] + n["Shared Read Blocks"],
    children: (n.Plans ?? []).map(toStep),
  };
}

// The step whose guess was furthest from the truth, either way. On a tie it keeps the deeper step: a bad
// guess starts at the bottom and is copied upwards, so the deepest one is where it began.
export function worstGuess(step: Step): { step: Step; off: number } {
  const off = Math.max(step.actual, 1) / Math.max(step.guess, 1);
  let worst = { step, off: Math.max(off, 1 / off) };
  for (const c of step.children) {
    const w = worstGuess(c);
    if (w.off >= worst.off) worst = w;
  }
  return worst;
}
```

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py query-plans-2/typescript` starts a throwaway PostgreSQL, replays last night, and checks this page still shows the same code.

## Step 1: what each piece does
<!-- bite: 3edeeb7a-96fa-4cc9-90c1-8cd30b3cc729 -->

1. **`EXPLAIN (ANALYZE, BUFFERS)`** runs the query. Careful: on an `INSERT`, `UPDATE` or `DELETE` it really changes data. Wrap those in `BEGIN` … `ROLLBACK`.
2. **`guess` and `actual`** are `Plan Rows` and `Actual Rows`. `actual` is per loop, so a step that ran 1,000 times producing 1 row each shows `actual 1, loops 1000`.
3. **`worstGuess`** measures how far off each guess was, as a ratio either way (10 times too many and 10 times too few both count as 10), and returns the worst.

## Step 2: replay last night
<!-- bite: ec7e130f-9dab-4feb-a19a-6e30b8c44e79 -->

The lab replays it: 33,266 paid orders become `refunded` in one `UPDATE`, and nobody runs `ANALYZE` (the lab turns autovacuum off, so it can't step in either). Then run the report through `explainAnalyze`:

```sql
SELECT sum(p.kobo) FROM orders o JOIN payments p ON p.order_id = o.id WHERE o.status = 'refunded';
```

Before running it, guess: the statistics were made when no order was refunded. How many refunded orders does the planner expect?

<details><summary>What you should see</summary>

A `Nested Loop`. Its first child, `Index Scan on orders_status_idx`, guessed **1** row and got **33,266**. Its second child, `Index Scan on payments_pkey`, ran **33,266 loops**, one index lookup per refund. The whole query touched about 100,000 pages. `worstGuess` points at the scan on `orders_status_idx`, more than 30,000 times off.

</details>

**Done when** you've found the step with the worst guess and can say how many times the inner step ran.

## How one guess broke the plan
<!-- bite: 55572d5f-3cf2-4c65-bcbd-91ca0b4d3eb1 -->

![One wrong guess at the bottom of the plan: expecting 1 refund, the planner picks a nested loop that runs 33,266 times; with fresh statistics it picks a hash join](../../images/bd-stale-plan.svg)

The statistics said no order had the status `refunded`, so the planner expected 1. For 1 refund, a nested loop is perfect: find it, look up its payment, done. That plan was the right choice *for the data it believed in*.

With 33,266 refunds, the nested loop looks up a payment 33,266 times, each lookup walking the payments index from its root. That's where the 100,000 pages went. Reading the payments table once and matching in memory would have been far cheaper, but nothing in the old statistics suggested it.

## Step 3: fix the cause, not the query
<!-- bite: 3c204ecb-b99e-4fbb-adcc-6b2a880f74ba -->

Run `ANALYZE orders;` and the same report again. Predict the plan before you look.

<details><summary>What you should see</summary>

A `Hash Join`: the refunded orders through the status index (guessed about 33,000, got 33,266), and one `Seq Scan on payments`, read once. About 970 pages instead of about 100,000. `worstGuess` is now barely off at all. Same answer: 33,266 × 250,000 kobo.

</details>

![Pages read by the refunds report: about 100,000 with stale statistics, 969 after ANALYZE](../../images/bd-stale-pages.svg)

**Done when** the plan has changed to a hash join and you can say what `ANALYZE` changed.

## Reading the time
<!-- bite: d9511c1e-4061-472f-a3fe-98939721d4fc -->

In `psql`, `EXPLAIN (ANALYZE, BUFFERS)` also prints `actual time=0.02..41.80` on each line (time to first row and to last, in milliseconds, per loop) and `Execution Time` at the bottom. In the lab, the stale plan took about 40 ms and the good one about 20 ms: only twice as slow, because the whole database fits in memory, so every one of those 100,000 page reads was a quick memory lookup.

On a real server, where the tables don't fit in memory, page reads come from disk and the gap grows with them. That's why this lesson trusts **pages** over **milliseconds**: pages say how much work was done; time says how lucky you were with the cache.

## When statistics go stale
<!-- bite: cd5ac66e-d1db-4763-95d5-94f3bac3c174 -->

Autovacuum runs `ANALYZE` on a table once enough rows have changed (by default, about 10% of the table). Between its runs, the planner works from the old picture. That's usually fine. It goes wrong when:

1. **A big change lands at once**: a bulk import, a mass update like last night's, a backfill. Run `ANALYZE` on the table as the last step of the job.
2. **A new value appears in large numbers**, like `refunded`, that the statistics have never seen.
3. **A table is new** and filled in one go: it has no statistics until the first `ANALYZE`.

Other causes of bad guesses are columns that depend on each other (`city` and `state`), and conditions the planner can't see into (a function on a column). [[databases/20-join-algorithms-and-the-optimiser-1/index|Join algorithms and the optimiser]] covers those, and `CREATE STATISTICS` for related columns.

## A routine for a slow endpoint
<!-- bite: c2092a8e-8db2-4bac-80d9-49be9b3238dc -->

1. **Find the query.** Turn on `log_min_duration_statement` (say, `500ms`) to log slow statements, or use the `pg_stat_statements` extension to list the queries that take the most total time.
2. **Run it with `EXPLAIN (ANALYZE, BUFFERS)`** with the same parameters, inside `BEGIN … ROLLBACK` if it writes.
3. **Find the worst guess**, near the bottom. Is it stale statistics (run `ANALYZE`), a missing index (a `Seq Scan` with a selective `Filter`), or something the planner can't estimate?
4. **Look for big `loops`** on a step under a nested loop.
5. **Fix the cause**, then run it again and compare pages.

## Step 4: your turn
<!-- bite: 64809a9a-33e7-4d41-98b8-c16df52787e0 -->

On your own: in the lab's database after `ANALYZE`, set the paid orders with `id` up to 15,000 to `refunded` too (10,000 of them) (`UPDATE orders SET status = 'refunded' WHERE id <= 15000 AND status = 'paid'`). Don't run `ANALYZE`. Run the report under `explainAnalyze`. Predict first: is the guess too high or too low, by about how much, and does the plan change?

<details><summary>What you should see</summary>

Too low: the statistics still say about 33,000 refunded, and there are now 43,266. That's about 1.3 times off, which is close enough that the planner keeps the hash join. A guess doesn't have to be exact, only near enough that the same plan stays the best one. It's the guesses that are thousands of times off, like the 1 against 33,266, that change plans.

</details>

**Done when** you've compared the guess with the actual count and can say why the plan didn't change.

## Check your understanding
<!-- bite: 6f24df0d-8916-45e0-88a9-725465bbef89 -->

Try each one before you open the answer.

1. <!-- q: mcq id="9b4e1d07" -->
   An `EXPLAIN ANALYZE` line reads `Index Scan using customers_pkey on customers (rows=1) (actual rows=1 loops=8000)`. What happened?

   - [ ] the index scan returned 8,000 rows at once
   - [x] the index scan ran 8,000 times, finding 1 row each time
   - [ ] the planner guessed 8,000 rows
   - [ ] the scan failed 7,999 times

   <details><summary>Answer</summary>

   It ran 8,000 times, once for every row from the other side of a nested loop, finding 1 customer each time. `actual rows` is per loop.

   </details>

2. <!-- q: mcq id="e2a07c55" -->
   A step guessed 2 rows and produced 40,000. Steps above it guessed small numbers too. Where should you look first?

   - [ ] the top step, because it has the biggest cost
   - [x] the step that guessed 2: the bad guess started there and was copied upwards
   - [ ] the step with the most `loops`
   - [ ] nowhere: guesses don't affect speed

   <details><summary>Answer</summary>

   The deepest step with the bad guess. Steps above it base their guesses on its output, so they inherit the mistake. Fix the cause there (often stale statistics or a condition the planner can't estimate).

   </details>

3. <!-- q: mcq id="41c8f6a2" -->
   A nightly job imports 2 million rows into a new `events` table and then runs reports on it straight away. The reports' plans are poor. What should the job do?

   - [ ] add `LIMIT` to every report
   - [ ] restart PostgreSQL after the import
   - [x] run `ANALYZE events` as the last step of the import
   - [ ] turn off the planner

   <details><summary>Answer</summary>

   Run `ANALYZE events`. A freshly filled table has no useful statistics until it's analysed, and autovacuum may not have reached it before the reports run.

   </details>

4. <!-- q: exact id="0c7e3b98" answer="100" -->
   With stale statistics a report read about 97,000 pages; after `ANALYZE` it read about 970. How many times fewer pages is that?

   <details><summary>Answer</summary>

   About 100 times: 97,000 ÷ 970 = 100.

   </details>

5. <!-- q: open id="5d93a1e6" -->
   On your laptop the stale plan took 40 ms and the good plan 20 ms. A teammate says, "Only twice as slow, not worth worrying about." What's missing from that argument?

   <details><summary>Answer</summary>

   On the laptop every page was already in memory, so 100,000 page reads were cheap. In production, where the tables don't fit in memory, many of those reads go to disk, and the gap grows with them. The bad plan did about 100 times the work (pages), which is the number to judge by. It also holds connections and CPU for longer under load, slowing every other request.

   </details>

## Before moving on
<!-- bite: ef9b049f-446b-4df7-a4bd-6236c767410a -->

So far every query in this section has been one statement on its own. But placing an order is several writes: take the plates from the pot, record the order, record the payment. If the third fails, the first two must not stay. That's what transactions are for, and [[backend/05-database-internals/07-transactions-1/index|Transactions 1]] starts with the most common way backends get them wrong.

## Related
<!-- bite: bc0a88a5-b6d5-4220-9e52-9129cde9838a -->

- [[databases/20-join-algorithms-and-the-optimiser-1/index|Join algorithms and the optimiser]]: cost estimation, where it fails, and `CREATE STATISTICS`.
- [[databases/35-operating-a-database-1|Operating a database]]: monitoring and the slow-query log.
- [[backend/interview/01-production-debugging|Production debugging]]: a slow endpoint as an interview question.

## About this lesson
<!-- bite: d5c03939-9563-4fac-b40b-a2ead9dd8d77 -->

- **Level:** intermediate. Part 2 of 2 on query plans, in backend section 05.
- **Checked:** the lab replays the night in a throwaway PostgreSQL 18.6 with autovacuum off and asserts the stale plan (a `Nested Loop`, a guess of 1 against 33,266 actual on `orders_status_idx`, 33,266 loops on `payments_pkey`, more than 99,000 pages, `worstGuess` pointing at the status scan more than 30,000 times off), then after `ANALYZE` a `Hash Join` under 1,500 pages with every guess within 1.2 times, and the total of 33,266 × 250,000 kobo. The "about 100,000" and "969" pages and the 40 ms and 20 ms times are from one run (the times aren't asserted). Step 4 is in the lab too: 10,000 rows updated, still a `Hash Join`, the worst guess between 1.2 and 1.5 times off. Autovacuum's "about 10%" is PostgreSQL's default `autovacuum_analyze_scale_factor` of 0.1 plus a threshold of 50 rows.
