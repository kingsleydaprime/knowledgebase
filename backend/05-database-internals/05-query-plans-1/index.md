---
id: 544f9838-2f89-4c6c-90a6-d9891b49e483
---

# Query Plans 1: Reading EXPLAIN, Step by Step

**A query plan is the database's recipe for answering your SQL: a tree of steps, each with a guessed cost and a guessed row count, and `EXPLAIN` prints it before anything runs.**

## What a query plan is
<!-- bite: a6d2b8a8-7916-4148-a09f-789e01ff5111 -->

SQL says *what* you want: "plates and takings per dish on 1 December". It doesn't say *how* to get it. Read every order, or use an index? Look up each dish's price per order, or load the menu once? The database's **planner** works out several ways, guesses what each will cost, and picks the cheapest. That chosen way is the **query plan**.

The index lessons used the first step of a plan and its page count. This lesson reads the whole thing: how the steps fit together, what the numbers on each line mean, and where they come from.

## Before you start
<!-- bite: d2aeefad-a30a-4ee5-ac4a-d089c0a4357f -->

You should have finished [[backend/05-database-internals/04-btrees-and-lsm-trees-2/index|B-Trees and LSM Trees 2]]. `store/` has the 100,000 orders from `seed.sql` and `explain.ts`.

After this lesson you will be able to:

1. Read a plan from the bottom up and say what each step does.
2. Say what `cost`, `rows` and `width` mean on a plan line.
3. Work out a sequential scan's cost by hand.
4. Explain why adding an index can change the whole shape of a plan.

## Where we stopped
<!-- bite: 51e71427-82dd-43e8-b7e9-fa1b3f1b4a47 -->

`store/` can print the steps of a plan. Mama Put now wants an end-of-day report: for each dish, how many plates and how much money. That needs the menu's prices, so today `store/` gets a `menu` table, and a `plan.ts` that prints a plan as a tree with its numbers.

## Think of it like this
<!-- bite: 57554d9d-a6aa-4451-88bd-6090fc4b701a -->

You ask your big sister to bring you the five newest unpaid receipts. She thinks first: "I could go through the whole box, pick out the unpaid ones, sort them by time and take five. That's a lot of work. Or I could use the notebook that lists unpaid receipts by time and just read off the last five." She guesses how long each way takes and does the quicker one.

The plan is what she decided to do. `EXPLAIN` is asking her, "How would you do it?" before she starts.

**Where the picture stops working.** Your sister can look in the box to check how many unpaid receipts there are. The planner can't look: counting would be as slow as doing the work. It guesses from statistics it collected earlier, and sometimes those are out of date. That's [[backend/05-database-internals/06-query-plans-2/index|Query Plans 2]].

## Terms used in query plans
<!-- bite: 72c27137-911a-441d-b625-40850477c670 -->

1. **Planner** (or **optimiser**): This is the part of the database that turns SQL into a plan, by comparing the guessed costs of different ways.
2. **Node**: This is one step of a plan, such as `Seq Scan`, `Sort` or `Hash Join`. Each node takes rows from the nodes under it.
3. **Cost**: This is the planner's guess at how much work a step takes, in made-up units where reading one page in order costs 1. It's not milliseconds.
4. **Startup cost** and **total cost**: These are the work before the first row comes out, and the work to produce every row. `EXPLAIN` prints them as `cost=startup..total`.
5. **Rows**: This is how many rows the planner guesses a step will produce. It's a guess, made from statistics.
6. **Width**: This is the guessed average size of one output row, in bytes.

## Step 1: a menu and a plan printer
<!-- bite: 3a7a2375-8c3a-4ea4-80d1-7b99f4f9f12f -->

In `store/`, create `menu.sql` and run it with `psql -f menu.sql`:

```sql
-- The menu: 5 dishes and their prices in kobo.
CREATE TABLE menu (dish text PRIMARY KEY, price_kobo int NOT NULL);
INSERT INTO menu VALUES ('jollof', 250000), ('egusi', 300000), ('suya', 200000), ('moi moi', 120000), ('fried rice', 270000);
ANALYZE menu;
```

Then create `plan.ts`. It asks for the plan without running the query, and prints it as an indented tree:

```ts
import pg from "pg";

export type Step = { node: string; on?: string; cost: number; rows: number; children: Step[] };

// Asks for the plan without running the query (plain EXPLAIN) and keeps, for every step: what it is,
// which table or index it reads, its estimated total cost and the rows it expects to produce.
export async function plan(db: pg.Client, sql: string, params: unknown[] = []): Promise<Step> {
  const { rows } = await db.query(`EXPLAIN (FORMAT JSON) ${sql}`, params);
  return toStep(rows[0]["QUERY PLAN"][0].Plan);
}

function toStep(n: any): Step {
  return {
    node: n["Node Type"],
    on: n["Index Name"] ?? n["Relation Name"],
    cost: n["Total Cost"],
    rows: n["Plan Rows"],
    children: (n.Plans ?? []).map(toStep),
  };
}

// The plan as indented lines, the way EXPLAIN prints it: children under their parent.
export function show(step: Step, depth = 0): string[] {
  const on = step.on ? ` on ${step.on}` : "";
  const line = `${"  ".repeat(depth)}${step.node}${on}  cost=${step.cost} rows=${step.rows}`;
  return [line, ...step.children.flatMap((c) => show(c, depth + 1))];
}
```

**Lab:** these files are in `labs/typescript/` beside this lesson. From the vault root, `python3 labs/run.py query-plans-1/typescript` starts a throwaway PostgreSQL, runs the checks, and checks this page still shows the same code.

## Reading one line
<!-- bite: 82eab5f5-7605-49d0-a9ba-38a632d53fe7 -->

In `psql`, run `EXPLAIN SELECT * FROM orders WHERE status = 'pending';` (with no index on `status`). You get:

```text
 Seq Scan on orders  (cost=0.00..2399.00 rows=217 width=61)
   Filter: (status = 'pending'::text)
```

1. **`Seq Scan on orders`** is the step: read the whole table.
2. **`Filter`** is the condition checked on every row it reads.
3. **`cost=0.00..2399.00`**: it can hand up its first row straight away (startup 0), and the whole scan costs 2,399.
4. **`rows=217`** is the guess. The real answer is 200. Your number may differ a little: the guess comes from a random sample of the table, taken by `ANALYZE`.
5. **`width=61`**: each row is about 61 bytes.

## Where 2,399 comes from
<!-- bite: ece14c5f-59e3-48e8-aba0-611fc9e0e4d8 -->

The planner's costs aren't magic. A sequential scan costs:

1. one unit for every page it reads in order: 1,149 pages × 1 = 1,149;
2. 0.01 for every row it handles: 100,000 × 0.01 = 1,000;
3. 0.0025 for every condition it checks on every row: 100,000 × 0.0025 = 250.

![Where the 2,399 of a sequential scan's cost comes from: 1,149 for pages, 1,000 for rows, 250 for checking the filter](../../images/bd-seq-cost.svg)

1,149 + 1,000 + 250 = 2,399. Add a second condition (`created_at >= … AND created_at < …`) and it's 2,649: 250 more for the second check on every row. These weights are settings (`seq_page_cost`, `cpu_tuple_cost`, `cpu_operator_cost`), and reading a page out of order costs 4 by default (`random_page_cost`), because jumping about used to be much slower on spinning disks.

## Step 2: read a plan from the bottom up
<!-- bite: 98c92399-53a1-4219-8412-fc651abc08ec -->

Print the kitchen query's plan, with no index on `status`:

```ts
console.log(show(await plan(db,
  "SELECT id, dish, created_at FROM orders WHERE status = 'pending' ORDER BY created_at DESC LIMIT 20")).join("\n"));
```

Before running it, write down the steps you expect, top to bottom.

<details><summary>What you should see</summary>

```text
Limit  cost=2404.82 rows=20
  Sort  cost=2405.32 rows=217
    Seq Scan on orders  cost=2399 rows=217
```

</details>

**Done when** you've printed the plan and can say which step runs first.

## Bottom up
<!-- bite: c96d578c-4544-4d67-a56b-c21716a8cf18 -->

![A plan is a tree read from the bottom up: the scan feeds the sort, the sort feeds the limit](../../images/bd-plan-tree.svg)

The work starts at the bottom. The scan reads orders and hands the pending ones up; the sort puts them newest first; the limit keeps 20 and stops. A parent's cost includes everything under it.

## Startup cost: why Sort waits
<!-- bite: 34e41360-080e-4135-81e4-38e4eb07ffac -->

`EXPLAIN` in `psql` shows both numbers: the Sort line reads `cost=2404.77..2405.32`. Its startup cost is almost its whole cost, because a sort can't hand up its first row until it has seen every row: the newest might be the last one read. A Seq Scan's startup is 0, because it can pass each row up as soon as it reads it.

And the Limit's total (2,404.82) is a little *less* than the Sort's (2,405.32). The Limit stops asking after 20 rows, so it never pays for the Sort handing up the other 197. Startup costs matter most for queries with `LIMIT`: a plan that starts fast can win even if finishing it would be slow.

## Step 3: a join, before and after an index
<!-- bite: 69294a12-9781-473c-87ba-176c6d32d449 -->

Now the end-of-day report:

```sql
SELECT o.dish, count(*) AS plates, sum(m.price_kobo) AS kobo
FROM orders o JOIN menu m ON m.dish = o.dish
WHERE o.created_at >= '2026-12-01 00:00Z' AND o.created_at < '2026-12-02 00:00Z'
GROUP BY o.dish;
```

Print its plan. Then run `CREATE INDEX orders_created_idx ON orders (created_at); ANALYZE orders;` and print it again. Predict: which step will the index replace, and will anything else change?

<details><summary>What you should see</summary>

Before: `Aggregate` over a `Nested Loop`, whose children are an `Index Scan on menu_pkey` and a `Materialize` over a `Seq Scan on orders`. Total cost about 2,685.

After: `Aggregate` over a `Hash Join`, whose children are an `Index Scan on orders_created_idx` and a `Hash` over a `Seq Scan on menu`. Total cost about 21.6. The report returns 288 plates either way.

</details>

**Done when** you have both plans and can name every step that changed.

## Why the whole plan changed
<!-- bite: 4194ba2e-37bd-4313-a13a-4585c651efdb -->

![The daily report planned two ways: without an index the planner scans every order; with one it reads only the day and costs about 1% as much](../../images/bd-report-plans.svg)

The index replaced the scan, as expected. But the join changed too. Without the index, getting the day's orders is expensive (a full scan), so the planner does it once, keeps the rows (`Materialize`), and loops over the 5 dishes matching them. With the index, the day's 288 orders are cheap, so it reads them once and matches each against a small in-memory table of the menu (`Hash`).

The planner doesn't pick each step on its own. It compares whole plans. One cheaper step can make a different join method the cheapest overall. How each join method works, and when each wins, is in [[databases/20-join-algorithms-and-the-optimiser-1/index|join algorithms and the optimiser]].

## Step 4: your turn
<!-- bite: 5a00d2ab-b316-4f0b-89a5-6fd374db24cf -->

On your own: print the plan for one order by id (`WHERE id = 42`), and for one customer's orders by phone, with and without `orders_phone_idx` from Indexes 1. For each, write down the node, its total cost, and its guessed rows, and say why the costs differ so much.

<details><summary>What you should see</summary>

By id: `Index Scan on orders_pkey`, cost about 8.3, rows 1. By phone without an index: `Seq Scan`, cost 2,399, rows about 5. With the index: a `Bitmap Heap Scan` over a `Bitmap Index Scan`, cost in the low twenties, rows about 5. The scan pays for all 1,149 pages; the index lookups pay for a few random pages at 4 each, plus a little per row.

</details>

**Done when** you have the three plans and can explain each cost in a sentence.

## Check your understanding
<!-- bite: 68216a7c-78bb-42b3-9644-9cec4f776e87 -->

Try each one before you open the answer.

1. <!-- q: mcq id="6a1f3c92" -->
   A plan prints `Limit` with a `Sort` under it and a `Seq Scan on payments` under that. Which step does the database run first?

   - [ ] Limit
   - [ ] Sort
   - [x] Seq Scan on payments
   - [ ] all three at once, with no order

   <details><summary>Answer</summary>

   The Seq Scan. Plans are read from the bottom up: the scan produces rows, the sort orders them, and the limit keeps the first few.

   </details>

2. <!-- q: exact id="d93b07a4" answer="1125" accept="1,125" -->
   With PostgreSQL's default settings, a table has 500 pages and 50,000 rows. What is the total cost of a sequential scan with one condition in its filter? (Pages × 1, rows × 0.01, rows × 0.0025 per condition.)

   <details><summary>Answer</summary>

   1,125: 500 + 50,000 × 0.01 + 50,000 × 0.0025 = 500 + 500 + 125.

   </details>

3. <!-- q: mcq id="2e8c5b16" -->
   A plan line reads `Sort (cost=1310.40..1312.90 rows=1000 width=24)`. What does 1310.40 tell you?

   - [ ] the sort takes 1,310 milliseconds
   - [x] the work done before the sort can hand up its first row
   - [ ] the number of rows sorted
   - [ ] the memory the sort uses

   <details><summary>Answer</summary>

   It's the startup cost: the sort must read every input row before it knows which comes first. Costs are in planner units, not milliseconds.

   </details>

4. <!-- q: mcq id="7b40e8d1" -->
   After adding an index on `orders(created_at)`, a report's plan changes from a Nested Loop to a Hash Join, though the join condition wasn't touched. Why?

   - [ ] the index forces a hash join
   - [x] the planner compares whole plans, and reading the day's orders cheaply made a different join the cheapest overall
   - [ ] PostgreSQL always uses a hash join when an index exists
   - [ ] `ANALYZE` reset the planner

   <details><summary>Answer</summary>

   The planner costs complete plans, not one step at a time. Once the orders side became cheap, reading it once and hashing the small menu cost less than the nested loop.

   </details>

5. <!-- q: open id="f0c26a58" -->
   A teammate says, "EXPLAIN says cost=2399, so this query takes 2.4 seconds." What's wrong with that, and what would you run to find out how long it really takes?

   <details><summary>Answer</summary>

   Cost is in planner units (one page read in order = 1), not time, and it's a guess made without running the query. To measure, run `EXPLAIN ANALYZE` (or `EXPLAIN (ANALYZE, BUFFERS)`), which runs the query and reports real times, real row counts and pages next to the guesses.

   </details>

## Before moving on
<!-- bite: b0a2e1b8-06a1-44ab-bda2-6cedf91f848c -->

Every number in this lesson was a guess: `rows=217` when the truth was 200. Here the guesses were close, so the planner chose well. When they're far off, it chooses badly, and a query that was fast yesterday becomes slow today with no code change. [[backend/05-database-internals/06-query-plans-2/index|Query Plans 2]] runs plans for real with `EXPLAIN ANALYZE`, puts guesses next to the truth, and fixes a plan that went wrong.

## Related
<!-- bite: 0d97a6f2-55a5-4d3d-b02a-dd4e12aa83fd -->

- [[databases/17-the-query-pipeline-1|The query pipeline]]: parse, rewrite, plan, execute.
- [[databases/20-join-algorithms-and-the-optimiser-1/index|Join algorithms and the optimiser]]: nested loop, hash and merge joins, and how the cost model chooses.
- [[backend/05-database-internals/02-indexes-2/index|Indexes 2]]: the kitchen query's index.

## About this lesson
<!-- bite: 98529572-44d8-457f-a583-806d4fcd6955 -->

- **Level:** intermediate. Part 1 of 2 on query plans, in backend section 05.
- **Checked:** the lab asks a throwaway PostgreSQL 18.6 for each plan in this lesson and asserts the seq scan cost of 2,399 (and 2,649 with two conditions) from the formula, the kitchen plan's three steps, the report's plan shape and cost before (between 2,649 and 2,800) and after the index (under 30), and the report's 288 plates. Row guesses come from a random sample, so the lab checks them in a range (150 to 260 for the 200 pending, 250 to 330 for the day's 288); the plan lines quoted are from one run. Step 4's costs are from one run and aren't asserted.
