---
id: d6b7b46c-332b-485c-b222-de8f09a83908
---

# The Query Pipeline 2: Planning and Executing

**Planning is the database choosing how to run a query; executing is running that plan, passing rows from one step to the next.**

## Before you start
<!-- bite: 2ab733ee-51c0-47a2-b25e-c44f4ad16041 -->

You should have read [[databases/17-the-query-pipeline-1|17 — The Query Pipeline 1: Parse, Bind and Rewrite]], which covered the stages a query goes through, and the first three: parsing, binding and rewriting. This lesson carries straight on from it.

## What planning and executing are
<!-- bite: e61d2169-a2c8-4b50-833c-821649544fa4 -->

The Query Pipeline 1 turned SQL text into a checked, rewritten query. How does the database choose a plan, and how does it run one?

## Plan
<!-- bite: f9684e6c-11f8-48f9-8560-0294f6e6427a -->

**The expensive and interesting stage**, covered fully in the next note. In outline:

**Enumerate** candidate physical plans — which access method per table, which join algorithm, which join order.

**Estimate** the cost of each, using statistics about the data.

**Choose** the cheapest.

**The search space is enormous.** $n$ tables have $O(n!)$ join orders before you multiply by algorithm choices. **Postgres switches from exhaustive dynamic-programming search to a genetic algorithm above 12 tables** (`geqo_threshold`) — which means **plans for very large joins are non-deterministic and can vary between runs.**

## Plan caching: skip parse and plan
<!-- bite: 4e2e9cdf-c682-4a93-8de3-1cf1c031f685 -->

Prepared statements reuse a plan instead of rebuilding it, which is a gift for tiny repeated queries and a trap when one parameter value deserves a different plan from another.

**Plan caching** — prepared statements skip parse and plan on repeated execution. **The trade is that a cached generic plan may be worse than a fresh one for a particular parameter value.** Postgres tries five custom plans before deciding whether to switch to a generic one; `plan_cache_mode` forces it either way.

> **Parameter sniffing** is the corresponding SQL Server problem: the plan is built for the first parameter value seen and reused for all others. **A plan optimised for `status = 'rare'` is catastrophic for `status = 'common'`.** Real, well-known, and the reason `OPTION (RECOMPILE)` exists.

## Execute
<!-- bite: 1134308b-666a-4ed9-bdf2-90f3e97542ab -->

**The plan is a tree of operators**, each producing rows for its parent.

![A plan tree with an aggregate operator at the top, a hash join below it, and two scans at the leaves: a sequential scan of orders and an index scan of customers.](images/db-06-plan-tree.svg)

## Execution models: pull, batch, compile
<!-- bite: ea0e3818-910f-4961-92f0-44cba9e3b918 -->

The tree above is the shape; how rows move through it is the next choice. Three models dominate, from the classic one-row pull to whole-pipeline compilation.

**Three execution models:**

**Volcano / iterator model** — each operator implements `next()`, pulling one row from its children. **Simple, composable, and the classic design.** Its cost is one virtual call per row per operator, which dominates at analytical scale.

**Vectorised** — `next()` returns a *batch* (typically 1,000+ values), amortising the call overhead and enabling SIMD. **What every modern analytical engine uses** — DuckDB, ClickHouse, Snowflake. → [[computer-architecture/03-instruction-sets|SIMD]]

**Compiled** — generate machine code for the whole plan via LLVM, eliminating interpretation entirely. **Postgres JITs expression evaluation for expensive queries**; HyPer and Umbra compile whole pipelines. → [[compilers/12-jit-compilation|JIT Compilation]]

## Pipelined or blocking: when the first row can leave
<!-- bite: 2fc36831-b42b-4a1f-a682-2d98edb80053 -->

A streaming operator emits rows as they arrive; a blocking one must swallow everything first. That single property decides what `LIMIT` can save you.

**Pipelining vs blocking** is the distinction that matters for latency:

**Pipelined operators** stream — filters, projections, nested loop joins. **The first row can be returned immediately.**

**Blocking operators** must consume all input first — sorts, hash-join builds, aggregations without an index.

> **This is what `LIMIT` interacts with.** `SELECT ... LIMIT 10` over a pipelined plan stops after 10 rows. Over a plan with a sort, **the entire input must be sorted first.** It's why adding `ORDER BY` to a `LIMIT` query can change its cost by orders of magnitude — and why a "top N" query wants an index that provides the order.

## When memory runs out, sorts spill
<!-- bite: 9e5c30c4-b41d-48f2-a7e0-8a3f0f72868a -->

Operators that build — sorts, hash tables, groupings — live inside a per-operation memory budget. Exceeding it writes to disk, and the plan says so in plain words.

**Memory limits** — `work_mem` in Postgres. **Exceed it and sorts and hashes spill to disk**, which is dramatically slower. `EXPLAIN ANALYZE` shows `Sort Method: external merge Disk: 40MB`, and that line is often the whole answer to "why is this slow".

## Worked example 4: rows through an operator tree
<!-- bite: 9c9a0518-2636-4598-b855-4cb24466e582 -->

**Formula.** Read the tree bottom-up: each operator's output count is the next operator's input count.

**Knowns:** the query `SELECT city, count(*) FROM orders JOIN customers ... WHERE total > 100 GROUP BY city` on the 8 shop orders: 6 customers, 8 orders, totals as above; Lagos holds customers 1, 3 and 5, Enugu holds customer 6.

**Want:** rows out of each operator $= ?$

## Worked example 4 continued: rows through an operator tree
<!-- bite: 07c4e376-f095-48ea-85c9-b9c46245f9e5 -->

**Put in the values:** the scan emits **8** orders; the filter `total > 100` keeps **4** (150, 220, 310, 130); the join to customers matches all 4, so **4** rows rise; grouping by city collapses them into **2 groups** — Lagos with 3 of the orders and Enugu with 1. Every number above the filter was halved by it, which is pushdown seen as a row-count waterfall.

![A table of rows out of each operator for totals over 100 grouped by city: the scan emits 8 orders, the filter keeps 4, the join keeps 4, and grouping by city produces 2 groups.](images/db-06-operator-trace.svg)

## Worked example 5: LIMIT 2, with and without an ordered index
<!-- bite: 66c6bd1c-8fca-49f5-9b05-eac0c3c79f70 -->

**Formula.** A blocking sort reads all input before emitting; an index that already provides the order reads only what `LIMIT` asks for.

**Knowns:** `SELECT id, total FROM orders ORDER BY total DESC LIMIT 2` over the 8 shop orders, twice: no index on total, then with an index on total descending.

**Want:** rows read in each plan, and the top 2 $= ?$

## Worked example 5 continued: LIMIT 2, with and without an ordered index
<!-- bite: 9fbf4451-acd5-461c-880b-b24f790f16e5 -->

**Put in the values:** without the index the sort is blocking, so all **8 rows** are read and sorted before the first row can leave; the top 2 are order 106 (310) and order 103 (220). With the index the scan walks in descending total order and stops after **2 rows**. Same query, same answer, a quarter of the reading — and at 50 million rows that ratio is the difference between a plan and a timeout.

![A bar chart comparing rows read for ORDER BY total DESC LIMIT 2: sorting all 8 rows reads 8, while an index providing the order reads only 2 rows.](images/db-06-sort-limit.svg)

## Check your understanding
<!-- bite: 197b0c78-9909-4674-b758-93e51b5464a2 -->

Try each one before you open the answer.

1. <!-- q: exact id="afb8d1e1" answer="12" -->
   Above how many tables in a join does Postgres, by default, switch from exhaustive search to its genetic algorithm (`geqo_threshold`)?

   <details><summary>Answer</summary>

   12. Above that, plans for very large joins are no longer exhaustive and can differ between runs.

   </details>

2. <!-- q: mcq id="4634ad96" -->
   `SELECT * FROM orders ORDER BY total DESC LIMIT 10;` is slow on a 50-million-row table with no index on `total`. Why does `LIMIT 10` not help?

   - [ ] `LIMIT` is applied before `ORDER BY`
   - [x] Sorting is a blocking operator, so every row must be read and sorted before the first 10 come out
   - [ ] `LIMIT` only works with `WHERE`
   - [ ] The database ignores `LIMIT` on big tables

   <details><summary>Answer</summary>

   A sort has to see all its input before it can emit anything. An index on `total` would provide the order, so the plan could stream and stop after 10 rows.

   </details>

## Check your understanding: worked problems
<!-- bite: 57b3ea1c-8428-4f98-9c69-4db4cff0d1af -->

Work each one on paper first, then open the answer. Fresh cases, same stages.

1. <!-- q: exact id="cf02d461" answer="10" -->
   A scan emits 1,000 rows. A pushed-down filter keeps 200, the join matches all 200, and grouping by city finds all 10 cities present. How many rows does the grouping emit?

   <details><summary>Answer</summary>

   10 — one row per group. Follow the counts up the tree: 1,000 into the filter, 200 out of it and out of the join, **10** groups out of the aggregate, as in worked example 4.

   </details>

## Before moving on
<!-- bite: 2b78f15b-0863-4d5e-acbf-b617a8531d34 -->

You can follow row counts up an operator tree and say when a sort spills. **Next:** [[databases/19-the-query-pipeline-3|19 — The Query Pipeline 3: Reading a Plan]], which reads real plans with `EXPLAIN ANALYZE` and finds where the time goes.

## Related
<!-- bite: 2d668f10-7191-4bd0-8c02-725e598770b5 -->

- Previous: [[databases/17-the-query-pipeline-1|17 — The Query Pipeline 1: Parse, Bind and Rewrite]] — the stages a query goes through, and the first three: parsing, binding and rewriting.

- [[databases/20-join-algorithms-and-the-optimiser-1/index|Join Algorithms and the Optimiser]] — the planning stage in depth
- [[compilers/index|Compilers]] — the same pipeline, for languages
- [[databases/sql-reference|SQL Reference]] — §26, query optimisation from the query-writing side
- [[databases/index|Databases map]]

## About this lesson
<!-- bite: 0cc08715-d28d-446d-8927-32f7ccb75ea6 -->

**Level:** Intermediate → Advanced. **Covers:** Choosing a plan, caching it, and running it: pull, batch and compiled execution, and when sorts spill.
