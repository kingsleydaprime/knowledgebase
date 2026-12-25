---
id: e29a0669-97ca-4339-9912-264c939f8bef
---

# The Query Pipeline 3: Reading a Plan

**A query plan is the tree of steps the database chose for your query; EXPLAIN shows it, and EXPLAIN ANALYZE adds the time and rows of each step.**

## Before you start
<!-- bite: 890dd9de-b019-40a6-8b84-9954296bf07e -->

You should have read [[databases/18-the-query-pipeline-2|18 — The Query Pipeline 2: Planning and Executing]], which covered choosing a plan, caching it, and running it: pull, batch and compiled execution, and when sorts spill. This lesson carries straight on from it.

## What a query plan is
<!-- bite: c1b65651-febe-4bb4-9a56-585b3775426d -->

The Query Pipeline 2 followed rows through a running plan. How do you read the plan the database actually chose, and find where the time goes?

## Reading a plan
<!-- bite: 16e2220f-2e90-4704-ae2c-2684636cbec4 -->

```sql
EXPLAIN (ANALYZE, BUFFERS) SELECT ...;
```

**`EXPLAIN` alone shows the estimated plan. `ANALYZE` actually runs it and reports reality.** Always use `ANALYZE` when investigating — **and be careful, because it executes the statement**, including writes. Wrap it in a transaction you roll back.

## What the buffers count adds
<!-- bite: a96514dc-a8b6-4ec4-9fab-0bf028e56169 -->

Estimated rows tell you about the planner’s beliefs; buffers tell you about the machine. Hit against read separates a cheap plan slowed by disk from an expensive plan slowed by arithmetic.

**`BUFFERS` shows pages hit vs read**, which distinguishes "slow because of I/O" from "slow because of CPU".

## What to look for, in order
<!-- bite: f6f558d7-b0e0-495e-9422-1d76455412bd -->

Five signals, in the order worth checking them. The first is the one this lesson’s examples keep pointing at: estimated rows against actual rows.

**What to look for, in order:**

**Estimated vs actual rows.** `(cost=... rows=100) (actual rows=1000000)` — **a 10,000× misestimate means the whole plan above it is built on a false premise.** This is the single most useful signal in a plan, and it points at stale or insufficient statistics. → [[databases/20-join-algorithms-and-the-optimiser-1/index|Statistics]]

**Sequential scan on a large table** where you expected an index.

**Nested loop with a large outer input** — usually a misestimate.

**External merge / disk spills** — raise `work_mem` or reduce the data.

**The actual time distribution** — find the operator consuming the time, not the one at the top.

## Tools that render plans readably
<!-- bite: 8dd6bee6-1ea5-4eae-8239-0d617846b6c9 -->

Raw plan text is precise and miserable. Two renderers and one logging setting cover most of daily debugging in production.

**Tools:** `explain.depesz.com` and `explain.dalibo.com` render plans far more readably than raw text, and `auto_explain` logs plans for slow queries in production.

## Where time actually goes
<!-- bite: a14c4ae3-8829-428f-bd44-14f4d4b718aa -->

**Worth knowing so you look in the right place:**

| Stage | Typical share |
|---|---|
| Parse + bind | negligible |
| **Plan** | **can dominate for short queries** — sub-millisecond queries planned every time |
| **Execute** | dominates for anything substantial |

**For an OLTP workload of tiny queries, planning overhead is real** — which is the argument for prepared statements.

## When the database is not the bottleneck
<!-- bite: 3a7b58e7-cb2d-4212-85fb-9279cae91dea -->

Round trips, connection setup and ORM overhead frequently cost more than the query itself. N+1 is the classic case, and [[databases/35-operating-a-database-1|lesson 35]] counts it.

**And for many applications the database isn't the bottleneck at all**: network round trips, connection setup, and ORM overhead frequently exceed query time. **N+1 queries are the classic case** — 100 fast queries beat one slow query on paper and lose badly in practice, because each pays a round trip. → [[databases/35-operating-a-database-1|N+1 and ORMs]]

---

## Common pitfalls
<!-- bite: dd764e62-98ff-47e4-b6a4-7381b4f00524 -->

1. **Debugging at the wrong stage.** A name error is a bind failure, not a data problem; a syntax error never reaches the tables at all.
2. **Trusting `rollback` hygiene around explained writes.** `EXPLAIN ANALYZE` on a `DELETE` really deletes; wrap it in a transaction you roll back.

## Common pitfalls continued: plans and execution
<!-- bite: 29c18d58-682c-474f-9ea9-3176066ba4e2 -->

3. **Reading only the top line of a plan.** Total time lives at the top; the cause lives at the lowest node whose estimates part from reality.
4. **Expecting `LIMIT` to save an unordered sort.** A sort is blocking: it reads everything before emitting the first row.
5. **Letting casts hide columns from indexes.** Comparing a text column to a bare number can cast the column, disabling its index while returning correct rows.
6. **Ignoring spills.** External merges and multi-batch hashes are the plan confessing it ran out of memory; the fix is memory or less data, not hope.

## Limits: the pipeline is a model, engines vary
<!-- bite: 3afb3660-3dc5-4b29-a07a-1119fb27b7fb -->

- **Stage names differ by engine.** The five stages here are the common shape; MySQL folds rewrite into optimisation, and some engines interleave stages.
- **Estimates are beliefs, not measurements.** Only an analysed plan shows actual rows; the drawn counts in worked examples are teaching traces, not your database's promises.
- **Costs are engine knobs.** Work memory, page costs and thresholds have different names and defaults per engine; [[databases/20-join-algorithms-and-the-optimiser-1/index|lesson 20]] uses PostgreSQL's, labelled as such.
- **Very wide joins leave exact search.** Past a dozen tables the planner guesses heuristically, and plans can vary between runs.

## Check your understanding
<!-- bite: b2e503ff-22a0-406d-8756-9316d42ae6af -->

Try each one before you open the answer.

1. <!-- q: open id="52e4c9bc" -->
   You run `EXPLAIN ANALYZE DELETE FROM sessions WHERE expires_at < now();` to see the plan. What happens, and how should you do it safely?

   <details><summary>Answer</summary>

   `ANALYZE` actually runs the statement, so the rows really are deleted. Wrap it in a transaction: `BEGIN; EXPLAIN ANALYZE DELETE …; ROLLBACK;`.

   </details>

2. <!-- q: open id="c9b16888" -->
   A plan node shows `rows=50` estimated and `actual rows=2000000`. Why is this the first thing to look at in a slow plan?

   <details><summary>Answer</summary>

   Every choice above that node, the join method, the join order and the memory, was made for 50 rows, so the whole plan above it rests on a false premise. A misestimate like this usually means stale or missing statistics, so run `ANALYZE` or add extended statistics.

   </details>

## Before moving on
<!-- bite: 4533d8a4-cf7c-405b-b826-4c13816dbf79 -->

You can place any query error at its stage, fold and push filters by hand on small data, and follow row counts up an operator tree.

**Next:** [[databases/20-join-algorithms-and-the-optimiser-1/index|Join Algorithms and the Optimiser]]. The planner stage is where most slow queries are decided, so the next lesson opens it up: how tables are joined and how the optimiser guesses which way is fastest.

## Related
<!-- bite: 1e74a044-68ab-41ae-9915-e88fd7f0b2ad -->

- Previous: [[databases/18-the-query-pipeline-2|18 — The Query Pipeline 2: Planning and Executing]] — choosing a plan, caching it, and running it: pull, batch and compiled execution, and when sorts spill.

- [[databases/20-join-algorithms-and-the-optimiser-1/index|Join Algorithms and the Optimiser]] — the planning stage in depth
- [[compilers/index|Compilers]] — the same pipeline, for languages
- [[databases/sql-reference|SQL Reference]] — §26, query optimisation from the query-writing side
- [[databases/index|Databases map]]

## About this lesson
<!-- bite: 4012a91e-ff32-407c-87e4-c905927673a2 -->

**Level:** Intermediate → Advanced. **Covers:** Reading a plan with `EXPLAIN ANALYZE`, what to look for first, and where the time really goes.
