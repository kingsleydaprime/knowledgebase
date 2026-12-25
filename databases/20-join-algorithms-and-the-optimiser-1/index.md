---
id: 9aaf8cbe-0000-4c74-93bc-bf02531cbfd7
---

# Join Algorithms and the Optimiser 1: The Three Join Algorithms

**A join algorithm is the method a database uses to combine rows from two tables that belong together, such as matching each order to the customer who placed it.**

## Before you start
<!-- bite: 5c4f0e37-e5e3-4922-b00c-1b8712dd4407 -->

You can already:

- Read an index scan, an index-only scan, a bitmap scan and a sequential scan in `EXPLAIN (ANALYZE, BUFFERS)`, and say what each costs → [[databases/12-b-trees-and-indexes-1/index|B-trees and indexes]].
- Write a SQL join and say what it returns.
- Explain a hash table's lookup and why it's about constant time → [[dsa/02-data-structures/03-hash-maps|hash maps]].
- Run Python with `uv`, and have PostgreSQL 16 or later installed locally; the lab creates and deletes its own database, as in the previous lesson.

After this lesson you will be able to:

1. Trace a nested loop, an index nested loop, a hash join and a merge join, and say which suits which sizes and conditions.
2. Read `EXPLAIN ANALYZE` and find the lowest node whose estimated rows differ badly from its actual rows.
3. Name the classic estimation failures (correlated columns, stale statistics, skew, functions) and the fix for each.
4. Take a slow query from a real project, diagnose it, fix it, and record the plan before and after.

**Study route:** sections 1–3 are the algorithms. Stop at the predictions in sections 2, 5 and 7 and try them before reading on. Section 9 is the lab. The practice task is this week's "by Sunday" task.

## What a join algorithm is
<!-- bite: 87dbd5ac-1765-4fe7-b395-ce7d7e6c2880 -->

[[databases/17-the-query-pipeline-1|Lesson 17]] stopped at the planner's desk — so which join methods can it choose from, and what does it count before choosing? The optimiser is the part of the database that decides which method to use for the join, and in what order. A shopping app that shows your orders with your name and address on each one is running joins.

The three standard algorithms, and the planner that picks between them from estimates, are this lesson's subject. The lab in section 9 runs every claim here against a real PostgreSQL; the worked examples below count steps by hand first, on fresh small numbers, so the lab's bigger numbers have something to land on.

## Think of it like this
<!-- bite: 7f6a5d16-1799-445b-b78e-c5ab39321369 -->

At home time, 300 children have to be matched with the grown-ups collecting them. One way: each child walks along the whole line of grown-ups looking for theirs. Another: the grown-ups stand in a list sorted by surname, so each child looks them up quickly. A third: everyone splits into 26 groups by the first letter of their surname, and matching happens inside each small group. A fourth: children and grown-ups both line up alphabetically and walk forward together. All four work; which is fastest depends on how many people there are and whether anyone is already in order. The teacher has to pick one before the doors open.

## Where the analogy stops working
<!-- bite: 054d72a6-9ff5-459f-8dc6-ac66c691a5df -->

The teacher can count the children before the doors open. The planner cannot: it works from statistics gathered earlier, and a wrong count picks the wrong method with complete confidence. The rest of this lesson is about that gap.

**Where the analogy stops working.** The teacher can count the children. A database planner has to *guess* how many rows each step will produce before running anything, from statistics gathered earlier. When the guess is wrong by a thousand times, it picks the method that was right for the guess, and that's how a query that took 10 ms one day takes an hour the next.

## 1. Why this exists
<!-- bite: c28ec8ec-256e-4efb-b6f3-5f4d6d18c007 -->

The shop's order page joins one customer's orders to the customer: 20 rows. The monthly report joins all million orders to all 50,000 customers. Both are written `JOIN customers c ON c.id = o.customer_id`, and they need opposite strategies: the order page should look up one customer through the primary key, and the report should build a hash table of customers once. The database picks the strategy itself, from estimates. When the estimate is right you never think about it. When it's wrong, the report can run as a million index lookups, or the order page can read the whole table. Reading the plan, and knowing why it was chosen, is how you find out which happened.

## Terms used in this lesson
<!-- bite: 5b3cda33-edcb-47f7-82c4-e8e2d85baa8c -->

1. **Join**: This is combining rows from two tables where a condition matches, such as an order's `customer_id` equalling a customer's `id`.
2. **Outer side and inner side**: In a join plan, these are the two inputs. The outer side is read once, and the inner side is searched for each outer row. They're unrelated to SQL's `OUTER JOIN`.
3. **Nested loop join**: This is a join that, for each outer row, searches the inner side for matches, either by reading it all or through an index.
4. **Hash join**: This is a join that builds a hash table from one side (the **build** side) and looks up each row of the other side (the **probe** side) in it.
5. **Merge join**: This is a join that walks two inputs already sorted by the join key in step, like merging two sorted lists.
6. **Equi-join**: This is a join whose condition is equality, such as `a.x = b.y`. Hash and merge joins in PostgreSQL need one.

## More terms used in this lesson
<!-- bite: eb6fb5ea-62fd-4795-ba15-2cd857c8e449 -->

Four more terms the planning sections use:

7. **Cardinality**: This is the number of rows a step of a plan produces. The planner's estimate of it is shown as `rows=` in `EXPLAIN`.
8. **Statistics**: These are summaries of each column that `ANALYZE` collects: the number of distinct values, the most common values and how often they occur, and a histogram of the rest.
9. **Selectivity**: This is the share of rows a condition keeps, from 0 to 1.
10. **`work_mem`**: This is PostgreSQL's memory limit for one sort or hash operation. A hash table bigger than it **spills**: it's split into batches written to temporary files.
11. **Keyset pagination**: This is fetching the next page with `WHERE id > last_seen ORDER BY id LIMIT 20`, rather than `OFFSET`, so the database starts reading at the right place.

## 2. The three join algorithms
<!-- bite: 51150f22-c9eb-4cf5-af92-726b48492e6b -->

**Every relational database has these three.** Knowing which one you're looking at explains most of a plan's behaviour.

### Nested loop

```text
for each row r in OUTER:
    for each matching row s in INNER:
        emit (r, s)
```

**Cost:** $O(N \times M)$ naively, **but $O(N \times \log M)$ if the inner side has an index** on the join key, because the inner "scan" becomes a lookup.

**Good when:** the outer side is **small** and the inner side has an index. **It's the most common plan in transactional work**: fetch one order, look up its customer.

**Catastrophic when:** the outer side is large and the inner side has no index. **A million-row outer against a million-row inner is $10^{12}$ comparisons.**

## The catastrophic nested loop
<!-- bite: f5e1740f-a925-40d5-aea7-66ac3806b87b -->

A nested loop over a big outer input is the single most common cause of a query that suddenly takes hours: the plan was reasonable for the estimate and disastrous for the reality.

> **A nested loop over a big outer input is the single most common cause of a query that "suddenly" takes hours.** The planner chose it believing the outer side would return 5 rows; it returned 500,000. **The plan was reasonable for the estimate and disastrous for the reality.**

## Hash join: build once, probe many times
<!-- bite: fd1d517a-730c-4b7f-abfa-171b9786fb9e -->

The second algorithm reverses the work: pay to build a hash table on one side, then answer every row of the other side by lookup. Equality only, and memory becomes the constraint.

### Hash join

```text
BUILD:  read the smaller side, hash it into a table on the join key
PROBE:  scan the larger side, look up each row in the hash table
```

**Cost:** $O(N + M)$, **the best asymptotics of the three.** **Good when** both sides are large and it's an **equality** join. **It can't do** inequality joins (`ON a.x < b.y`), because a hash table only answers equality.

**It needs memory** for the build side. **If that doesn't fit in `work_mem`, it spills to disk**, partitioning both inputs by hash and joining one partition at a time. That's **much slower**, and visible in `EXPLAIN ANALYZE` as `Batches: 16` instead of `Batches: 1`, with temporary-file reads and writes. **The build side should be the smaller one**, and choosing wrong is a common result of a bad estimate.

## Merge join: walk both sides in step
<!-- bite: d9b159c0-d72b-491e-bee9-d41e138c6055 -->

The third algorithm streams: sort both inputs by the join key (or take them from indexes that already provide that order) and walk them together like merging two sorted lists.

### Merge join

```bash
sort both inputs by the join key (or use indexes that already provide that order)
walk both in lockstep, like merging two sorted lists
```

**Cost:** $O(N\log N + M\log M)$ if sorting is needed, **$O(N + M)$ if both inputs already arrive sorted.** **Good when** both sides have an index on the join key, or the output must be sorted anyway. **It streams**, so it needs little memory. In principle merge joins can handle some inequality joins, and some databases do; **PostgreSQL's merge join, like its hash join, needs an equality condition.**

## Predict: counting the three algorithms
<!-- bite: 606385b6-25a5-423b-83d8-87a6d361c9ee -->

Before the lab counts for you, predict the step counts on the running sizes in this lesson. The details block that follows is the lab answer, kept verbatim.

**Predict before reading on.** Join 10,000 orders to 1,000 customers on the customer ID. Roughly how many steps does each algorithm take: a nested loop with no index, a nested loop through an index (a sorted list searched by halving), a hash join, and a merge join on inputs already sorted?

<details>
<summary>After your prediction</summary>

The lab counts them: **10,000,000** comparisons for the plain nested loop (N × M); **99,780** steps for the indexed one (about 10,000 lookups of 10 halvings each); **11,000** operations for the hash join (build 1,000, probe 10,000); and **10,999** for the merge join (N + M). All four return the same 10,000 rows. For just one customer's 10 orders, the indexed nested loop takes **100** steps while the hash join still takes **1,010**, because it builds the whole table first. That's why a small outer side means a nested loop.

</details>

## The three algorithms, side by side
<!-- bite: dcbed3cb-37a0-42bc-ac1a-8831e500d87e -->

One table gathers the costs, conditions and best cases stated above, so the choice in section 3 can be read off it.

| | Nested loop | Hash | Merge |
|---|---|---|---|
| Complexity | $O(N \times M)$ / $O(N\log M)$ with an index | **$O(N+M)$** | $O(N\log N)$, or $O(N+M)$ if sorted |
| Needs an equality condition? | no | **yes** | yes, in PostgreSQL |
| Memory | minimal | **the build side** | minimal |
| Needs sorted input | no | no | **yes (or sorts)** |
| Best for | **small outer + indexed inner** | **large ⋈ large** | **pre-sorted inputs, or ordered output** |

## Worked example 1: four algorithms on 200 orders and 30 customers
<!-- bite: 1b25cbea-d871-4b65-91d9-1ca525a89e54 -->

**Formula.** Nested loop comparisons $= N \times M$; indexed nested loop steps $\approx N \times \log_2 M$ (counted exactly below); hash operations $= N + M$; merge steps $\approx N + M$ once sorted.

**Knowns:** 200 orders spread over 30 customers, joined on customer id. That is standard counting on a teaching model — order sizes, not any engine's internals.

**Want:** steps for each of the four methods $= ?$

## Worked example 1 continued: four algorithms on 200 orders and 30 customers
<!-- bite: 9ae5a8e5-80aa-40d6-9486-6ff60cda7b74 -->

**Put in the values:** plain nested loop $200 \times 30 = \mathbf{6{,}000}$ comparisons. Indexed nested loop: **1,000** bisection steps (200 lookups, about 5 halvings each, counted exactly). Hash join: build 30 + probe 200 $= \mathbf{230}$ operations. Merge join on sorted inputs: **229** walk steps. All four return the same matched rows; the gap between 6,000 and 229 is why the planner exists.

![A bar chart comparing steps to join 200 orders to 30 customers: nested loop 6,000 comparisons, indexed nested loop 1,000 steps, hash join 230 operations, and merge join 229 steps on sorted inputs.](../images/db-07-join-steps.svg)

## Worked example 2: three orders — the small outer side
<!-- bite: 166b7a17-7ea9-46a8-a3d1-8bb0b4e9a8d1 -->

**Formula.** Same counts as worked example 1, with the outer side shrunk to one customer's 3 orders; the inner side still holds all 30 customers.

**Knowns:** outer side 3 orders (all customer 7); inner side 30 customers with an index.

**Want:** indexed nested loop steps against hash operations $= ?$

## Worked example 2 continued: three orders — the small outer side
<!-- bite: 586c359c-719b-40dd-9e23-284c30d15a00 -->

**Put in the values:** indexed nested loop takes **15** steps (3 lookups of about 5 halvings). The hash join still builds its table first: $30 + 3 = \mathbf{33}$ operations before the last probe. The indexed lookup wins because it pays nothing up front. That is the whole reason the order page in section 1 (one customer, 20 orders) is a nested loop in PostgreSQL's plan, and section 3's third bullet shows it happening.

![A bar chart comparing joining only 3 orders: indexed nested loop takes 15 steps, while a hash join takes 33 operations because it builds the 30-customer table before probing.](../images/db-07-small-outer.svg)

## Check your understanding
<!-- bite: 1639c5ae-eb9a-4315-bb35-9f6b2f507d17 -->

Attempt these without the note, then compare your reasoning with the answers.

1. <!-- q: mcq id="30eacf4c" -->
   Which join method can PostgreSQL use for `ON a.price < b.budget`?

   - [ ] Hash join
   - [x] Nested loop
   - [ ] Either, whichever is cheaper
   - [ ] Neither; the query is rejected

   <details><summary>Answer</summary>

   Only a nested loop. A hash table finds rows with exactly equal keys, so "less than" can't be answered by hashing. A nested loop can test any condition.

   </details>

2. <!-- q: open id="b1a138bc" -->
   A hash node shows `Batches: 32`. What does that mean, and what are two ways to fix it?

   <details><summary>Answer</summary>

   The hash table didn't fit in `work_mem`, so it was split into 32 partitions written to temporary files and joined one at a time. Fixes: raise `work_mem` for that session or role, or make the build side smaller by filtering earlier, selecting fewer columns, or fixing the estimates so the planner builds on the smaller side.

   </details>

## Check your understanding: worked problems
<!-- bite: 8e095f17-67fc-4c10-bcce-afa46775ead7 -->

Work each one on paper first, then open the answer. Fresh numbers, the same four methods as the worked examples.

1. <!-- q: exact id="ff6dbac2" answer="40000" accept="40,000" -->
   A plain nested loop joins 500 orders to 80 customers. How many comparisons does it make?

   <details><summary>Answer</summary>

   40,000. Comparisons $= N \times M = 500 \times 80 = \mathbf{40{,}000}$ — worked example 1's formula before the index shortcut.

   </details>

2. <!-- q: exact id="80b69838" answer="580" -->
   The same 500 orders and 80 customers are hash joined, building on the customers. How many operations does the hash join count?

   <details><summary>Answer</summary>

   580. Build 80 + probe 500 $= \mathbf{580}$ operations — worked example 1's $N + M$ with fresh sizes.

   </details>

## Before moving on
<!-- bite: 26d05b2e-7bd8-4512-b142-139e01bb9465 -->

You can count the work of a nested loop, hash and merge join and say which fits which sizes. **Next:** [[databases/21-join-algorithms-and-the-optimiser-2/index|21 — Join Algorithms and the Optimiser 2: Join Order and Cost Estimation]], which covers how PostgreSQL chooses among them and why its estimates fail.

## Related
<!-- bite: ca1246ee-a8b0-4f12-af5c-624e3ee39b71 -->

- Previous: [[databases/19-the-query-pipeline-3|19 — The Query Pipeline 3: Reading a Plan]] — the stages that end at this lesson's planner.

- [[databases/17-the-query-pipeline-1|The query pipeline]]: where planning sits
- [[databases/12-b-trees-and-indexes-1/index|B-trees and indexes]]: the access methods being chosen between
- [[databases/sql-reference|SQL reference]]: §26 on writing queries the planner handles well
- [[databases/index|Databases map]]

## About this lesson
<!-- bite: 1a001471-6288-48fd-b729-ad573d5ebf32 -->

**Level:** Advanced. **Covers:** Why join algorithms matter, and the nested loop, hash and merge joins counted side by side.
