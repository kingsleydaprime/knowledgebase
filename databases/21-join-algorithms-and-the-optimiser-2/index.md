---
id: c1108a1e-7442-46f2-b96e-0e5bc78cf0c4
---

# Join Algorithms and the Optimiser 2: Join Order and Cost Estimation

**Cost estimation is the planner guessing how many rows and how much work each plan will take, so it can pick a join algorithm and an order to join the tables in.**

## Before you start
<!-- bite: c1cdd2c5-57f1-4aec-9ef0-a7b360c60e27 -->

You should have read [[databases/20-join-algorithms-and-the-optimiser-1/index|20 — Join Algorithms and the Optimiser 1: The Three Join Algorithms]], which covered why join algorithms matter, and the nested loop, hash and merge joins counted side by side. This lesson carries straight on from it.

## What join order and cost estimation are
<!-- bite: 487efb4d-c4bf-4c67-b7ce-dcda1b5d9f30 -->

Join Algorithms and the Optimiser 1 counted the three join algorithms by hand. How does PostgreSQL pick one, in which order does it join tables, and why do its guesses go wrong?

## 1. What PostgreSQL actually chooses
<!-- bite: e5462933-11a0-44d7-8b86-14b06fc5fd3f -->

The lab gives PostgreSQL 50,000 customers and a million orders, and reads the plans:

1. **All orders joined to all customers:** a `Hash Join`, building a hash table of the 50,000 customers in **one batch** (2.2 MB, inside the default 4 MB `work_mem`) and probing it with the million orders.
2. **The same with `work_mem = 64kB`:** still a hash join, but in **16 batches**, with thousands of pages written to temporary files and read back.

## The small-outer plan in practice
<!-- bite: a14fc169-91bb-42cc-9cd7-ed131dd4c4f9 -->

Large-to-large questions take the hash; query 3 below is the opposite shape — one customer — and takes the indexed nested loop worked example 2 predicts.

3. **One customer's orders, with names:** a `Nested Loop`: one primary-key lookup for the customer, and an index lookup for their 20 orders. It reads a few dozen pages.
4. **`ON o.total < c.credit_limit`:** a `Nested Loop` with a join filter, and neither of the others, because the condition isn't equality.
5. **With hash joins switched off for the session (`SET enable_hashjoin = off`):** a `Merge Join` of two index-only scans, which already deliver both sides sorted by customer ID.

## 2. Join order
<!-- bite: 81e2f68f-a862-4918-a5eb-b57aa47f487f -->

**This is the genuinely hard part.** Joining $n$ tables has $O(n!)$ possible orders, and they differ enormously in cost, because **intermediate result sizes compound.**

```text
 A(1M) ⋈ B(1M) ⋈ C(10)

 (A ⋈ B) ⋈ C   →  an intermediate result of maybe 10M rows, then filtered to a few
 (A ⋈ C) ⋈ B   →  an intermediate result of maybe 10 rows, then joined
```

**Same result. Orders of magnitude apart.** The classic principle: **do the most selective operations first**, so every later step handles less data.

## How the planner searches
<!-- bite: 213117f9-7f74-4e4f-a28b-c7d34e8a9d7c -->

Dynamic programming builds best plans for every subset of tables, then combines them; past about a dozen tables it switches to heuristic search. Both strategies are about intermediate sizes, not final answers.

How the planner searches:

- **Dynamic programming**, System R's approach and still used, builds the best plans for progressively larger subsets of the tables. It's exponential, but tractable up to about 12 tables.
- **Genetic or heuristic search** above that. **PostgreSQL's GEQO is randomised**, so plans for a 15-table join can differ between identical runs, which is worth knowing before chasing a "flaky" performance problem.
- **Bushy versus left-deep.** Most planners consider only left-deep trees, where each join's right side is a base table, to shrink the search, at the cost of missing some good bushy plans.

## 3. Cost estimation, and where it fails
<!-- bite: 6f8c4a7b-0f91-44f3-9ac4-ee25292ec438 -->

**The planner compares plans by estimated cost**, and the estimate is where things go wrong:

$$\text{cost} = \text{pages read} \times \text{page cost} + \text{rows processed} \times \text{CPU cost} + \ldots$$

**PostgreSQL's knobs:** `seq_page_cost` (1.0), `random_page_cost` (4.0 by default), `cpu_tuple_cost`, `cpu_index_tuple_cost`, `effective_cache_size`.

## The SSD knob in the cost formula
<!-- bite: ade7d1ab-301e-4013-a8f1-289e93be18c2 -->

One default in the formula above deserves its own bite, because it quietly steers the planner away from indexes on modern storage.

> **`random_page_cost = 4.0` assumes spinning disks.** On SSDs random reads are nearly as cheap as sequential ones, so **the default makes the planner unduly reluctant to use indexes.** Setting it to about **1.1** on SSD-backed storage is one of the highest-value single-line tuning changes, and it's still not the default, for compatibility.

![A table breaking one cost estimate into terms: 1,149 pages at a page cost of 1.0 comes to 1,149 units, 50,000 rows at a row cost of 0.01 comes to 500 units, for a total estimate of 1,649 cost units.](../images/db-07-cost-terms.svg)

## Statistics drive the estimates
<!-- bite: ad1270ce-edd0-46e2-8ca8-af6b9003bdb5 -->

The planner never counts rows by running your query; it reads summaries collected by `ANALYZE` — distinct counts, most-common values and a histogram. Selectivity turns a condition into an expected row count.

**Statistics drive the row estimates**, collected by `ANALYZE`: the number of distinct values per column, the most common values and their frequencies, a histogram of the rest, and the correlation between physical order and value order. **Selectivity estimation** turns a condition into an expected row count: `WHERE status = 'x'` uses the most-common-values list; `WHERE created_at > '…'` uses the histogram.

## The four classic failures
<!-- bite: 1f22022b-7a79-4d69-b2dc-305bcd1d408b -->

Estimation failures have shapes. Recognising the shape is most of the diagnostic skill, and the first one is worked in full below.

**The four classic failures**, and recognising them is most of the diagnostic skill:

1. **Correlated columns.** In words: without being told otherwise, the planner assumes conditions on different columns are independent, so it multiplies their selectivities. When one column determines the other, that underestimates badly.

## Failure 1, counted: correlated columns
<!-- bite: 6c53148c-16bf-4e27-8de7-c8e6319bd19d -->

The formula below is the independence assumption in one line. The picture after it counts what the assumption costs on the addresses example.

   $$P(\text{city} = \text{London} \wedge \text{country} = \text{UK}) \overset{\text{assumed}}{=} P(\text{city}) \times P(\text{country})$$

![A bar chart comparing correlated-column estimates: the independence estimate for city and country is 2,000 rows, while the actual count is 4,000 because every London address is in the UK.](../images/db-07-estimate.svg)

## Failures 2 to 4: stale, skewed, hidden
<!-- bite: cd562417-15f9-4c83-bfa3-3464b74fdc95 -->

The remaining three classic failures follow. Each has the same shape — the planner’s picture of the data does not match the data — and a different fix.

2. **Stale statistics.** A table grows a hundredfold after its last `ANALYZE`, and the planner still thinks it's small. Autovacuum normally keeps statistics fresh, but after a bulk load, run `ANALYZE` yourself.
3. **Skewed data.** 99% of rows have `status = 'complete'`. A single average is wrong for both the common and the rare values; the most-common-values list helps, if it's long enough.
4. **Expressions and functions.** `WHERE f(x) = 5` has no statistics at all, so the planner falls back to a fixed guess (often 0.5%). An expression index carries statistics, and fixes it.

## Predict: the correlated-columns estimate
<!-- bite: 8d3cab27-7734-441f-b81f-abf9298accbb -->

Try the count before the details block reveals it. The lab checks this exact case on PostgreSQL in section 9.

**Predict before reading on.** 30,000 addresses in 10 cities, 3,000 in each. London, Manchester and Leeds are in the UK, so the UK is 30% of addresses. How many rows does PostgreSQL *estimate* for `WHERE city = 'London' AND country = 'UK'`, and how many are there?

<details>
<summary>After your prediction</summary>

It estimates **900**: 30,000 × 10% × 30%. There are **3,000**, because every London address is in the UK. A threefold underestimate is mild; with more conditions it compounds, and an underestimate is what turns a hash join into a nested loop that never finishes. **The fix:** `CREATE STATISTICS addresses_city_country (dependencies) ON city, country FROM addresses`, then `ANALYZE`. The lab checks that the estimate becomes exactly **3,000**. Extended statistics (PostgreSQL 10+) are underused, and they directly solve a real class of bad plans.

</details>

## Worked example 3: estimating London and the UK
<!-- bite: eb3886da-da12-444b-befa-632009798712 -->

**Formula.** Estimated rows under independence $= \text{rows} \times P(\text{city}) \times P(\text{country})$.

**Knowns:** 20,000 addresses. 20% are in London (4,000 rows) and 50% are in the UK (10,000 rows). Every London address is in the UK.

**Want:** estimated rows for `city = 'London' AND country = 'UK'`, and the actual count $= ?$

## Worked example 3 continued: estimating London and the UK
<!-- bite: 2e400983-e9f5-47e7-9471-e50d9d23e2be -->

**Put in the values:** the independence estimate is $20{,}000 \times 0.2 \times 0.5 = \mathbf{2{,}000}$ rows. The actual count is **4,000** — the London rows, all of them, with the UK condition adding nothing. The twofold underestimate is mild; compound three or four correlated conditions and the error is the difference between a hash join and a nested loop that runs for hours. `CREATE STATISTICS` with dependencies is the fix, checked in the lab.

![A table of the London and UK estimate: London is 20 percent or 4,000 rows, the UK is 50 percent or 10,000 rows, independence estimates 2,000 rows for both conditions, and the actual count is 4,000 because every London row is in the UK.](../images/db-07-estimate-table.svg)

## Check your understanding
<!-- bite: 3da32b07-73bb-4d21-bc04-5e92b2ca7aa1 -->

Attempt these without the note, then compare your reasoning with the answers.

1. <!-- q: open id="f8cda6d7" -->
   A plan shows a nested loop whose outer side was estimated at 5 rows and returned 400,000. What went wrong, and where do you start fixing it?

   <details><summary>Answer</summary>

   The planner underestimated the outer side by 80,000 times, so it chose a nested loop that's cheap for 5 rows and ran the inner search 400,000 times. Start at the lowest node where estimated and actual rows diverge. The usual causes are missing or stale statistics (`ANALYZE`), correlated conditions (`CREATE STATISTICS`), or a function hiding the column from the statistics (an expression index).

   </details>

2. <!-- q: exact id="f377921c" answer="900" -->
   A table has 30,000 addresses. 10% are in the city of London and 30% are in the UK. Every London address is in the UK. With no extended statistics, how many rows does PostgreSQL estimate for `WHERE city = 'London' AND country = 'UK'`?

   <details><summary>Answer</summary>

   900. Without extended statistics it treats the two conditions as independent and multiplies them: 10% × 30% × 30,000. The true answer is 3,000, because the UK condition adds nothing once you know the city. `CREATE STATISTICS … (dependencies)` followed by `ANALYZE` teaches it that.

   </details>

3. <!-- q: open id="9af70319" -->
   A table had 1,000 rows at its last `ANALYZE` and now has 5 million. What kinds of bad plan might you see?

   <details><summary>Answer</summary>

   Plans built for a tiny table: nested loops or index scans where a hash join or sequential scan would be right, hash joins building on the wrong side, and estimates far too low on every node above that table. Run `ANALYZE`.

   </details>

## Check your understanding: worked problems
<!-- bite: e7e495de-39bd-4fa7-a033-67120077a9ba -->

Work each one on paper first, then open the answer. Fresh numbers, the same four methods as the worked examples.

1. <!-- q: exact id="571b9fab" answer="2000" accept="2,000" -->
   A table has 50,000 addresses; 10% are in one city and 40% are in its country, and every address in the city is in the country. With no extended statistics, how many rows does the planner estimate for both conditions together?

   <details><summary>Answer</summary>

   2,000. Independence multiplies: $50{,}000 \times 0.1 \times 0.4 = \mathbf{2{,}000}$. The actual count is 5,000 (the city's rows), which `CREATE STATISTICS ... (dependencies)` teaches the planner — worked example 3's trap at a new scale.

   </details>

## Before moving on
<!-- bite: d2fc3c6e-1f00-4be9-bcd2-df9bcf94b901 -->

You can read estimate against actual rows and name the classic estimation failures. **Next:** [[databases/22-join-algorithms-and-the-optimiser-3/index|22 — Join Algorithms and the Optimiser 3: Fixing Bad Plans, Pagination and the Lab]], which fixes bad plans, prices `OFFSET` pagination and checks the algorithms on a real PostgreSQL.

## Related
<!-- bite: 9773601a-dfa1-4709-9cc0-3bb45a30e10c -->

- Previous: [[databases/20-join-algorithms-and-the-optimiser-1/index|20 — Join Algorithms and the Optimiser 1: The Three Join Algorithms]] — why join algorithms matter, and the nested loop, hash and merge joins counted side by side.

- [[databases/17-the-query-pipeline-1|The query pipeline]]: where planning sits
- [[databases/12-b-trees-and-indexes-1/index|B-trees and indexes]]: the access methods being chosen between
- [[databases/sql-reference|SQL reference]]: §26 on writing queries the planner handles well
- [[databases/index|Databases map]]

## About this lesson
<!-- bite: 950865e2-35d7-41c9-82ea-3743dfc92fe1 -->

**Level:** Advanced. **Covers:** What PostgreSQL chooses, how it searches join orders, and how its cost estimates are made and where they fail.
