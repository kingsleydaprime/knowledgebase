---
id: e1c4e7be-6138-498c-a63f-6097d4845b19
---

# The Relational Model 2: Relational Algebra and Its Equivalences

**Relational algebra is the small set of operations on tables, such as select, project and join, that every SQL query can be rewritten into.**

## Before you start
<!-- bite: 0045543d-d3fb-4043-a26c-1f2d1520a6e2 -->

You should have read [[databases/06-the-relational-model-1|06 — The Relational Model 1: Codd's Idea and Tables as Relations]], which covered Codd's idea, data independence, and what it means for a table to be a relation. This lesson carries straight on from it.

## What relational algebra is
<!-- bite: ebaf868f-e225-462b-b9d5-56f965a99a1d -->

The Relational Model 1 treated a table as a set of rows. What operations can you do on such sets, and when do two different queries give the same answer?

## Relational algebra
<!-- bite: 13de300f-3b22-4d0c-aafa-a759a39005a1 -->

**The operations the optimiser actually manipulates.** SQL is a surface syntax; the planner converts it into an algebraic tree and rewrites *that*. → [[databases/17-the-query-pipeline-1|The Query Pipeline]]

| Operation | Symbol | SQL |
|---|---|---|
| **Selection** — pick rows | $\sigma_{cond}(R)$ | `WHERE` |
| **Projection** — pick columns | $\pi_{cols}(R)$ | `SELECT` |
| **Union** | $R \cup S$ | `UNION` |
| **Difference** | $R - S$ | `EXCEPT` |
| **Cartesian product** | $R \times S$ | `CROSS JOIN` |
| **Rename** | $\rho$ | `AS` |

**Those six are primitive.** Everything else is derived:

$$R \bowtie_\theta S = \sigma_\theta(R \times S) \qquad\text{(join)}$$

$$R \cap S = R - (R - S) \qquad\text{(intersection)}$$

## A join, defined literally
<!-- bite: fa5c73aa-71bd-4e96-9601-e50112237625 -->

The six primitive operations above generate everything else, and the two display formulas are the definitions learners actually use: a join, and an intersection built from a difference.

> **The join definition is worth staring at.** A join is *defined* as a Cartesian product followed by a filter. **Executing it that way would be catastrophic** — a million rows joined to a million is $10^{12}$ intermediate rows.
>
> **So the optimiser's entire job is to never do what the algebra literally says.** It pushes the filter down into the product, and it picks a physical algorithm (hash, merge, nested loop) that computes the same *result* without materialising the product. **The algebra defines correctness; the physical plan defines cost.** → [[databases/20-join-algorithms-and-the-optimiser-1/index|Join Algorithms]]

**Extensions SQL adds** that aren't in the pure algebra: aggregation with grouping, outer joins (which need NULL), sorting, and window functions.

## Worked example 2: the product, then the filter
<!-- bite: e36d81a9-647c-4aca-8f65-6124f55ed527 -->

**Formula.** Pairs considered $= |R| \times |S|$; a join keeps only the pairs the condition passes.

**Knowns:** 6 customers and 8 orders from the worked examples. The join condition is `o.customer_id = c.id`.

**Want:** pairs considered, pairs kept $= ?$

## Worked example 2 continued: the product, then the filter
<!-- bite: de0ec068-1f57-4870-b622-dd61e3039849 -->

**Put in the values:** the product has $6 \times 8 = \mathbf{48}$ pairs. The filter keeps **8** — one per order, since every order's customer exists. Executing a join as 48 materialised pairs would be wasteful even here; at a million rows each side it is $10^{12}$ pairs, which is why [[databases/20-join-algorithms-and-the-optimiser-1/index|lesson 20]]'s algorithms exist. The algebra defines the answer; the plan defines the cost.

![The same customers and orders counted as a join: 48 pairs are considered in the full product and only 8 matching pairs survive the customer-id filter.](images/db-02-join-product.svg)

## Equivalences the optimiser uses
<!-- bite: 61b31d55-a0ec-4db8-a0e2-7ddbe06de3ae -->

These rewrite rules are why declarative works: the planner may rearrange your query freely, because each rule provably keeps the same answer. The first rule, predicate pushdown, is in the original text just below this heading.

### Equivalences the optimiser uses

**These rewrite rules are why declarative works:**

$$\sigma_c(R \bowtie S) \equiv \sigma_c(R) \bowtie S \quad\text{when } c \text{ only mentions } R$$

## Predicate pushdown, counted
<!-- bite: 9d3bb27b-b65b-4e09-a08b-3aeb8a046493 -->

The formula above says a filter on one side may move below the join. The picture counts what that saves on the running shop example.

**Predicate pushdown** — filter before joining. **Usually the single biggest win available**, because it shrinks the input to the expensive operation.

![A bar chart showing pairs considered falling from 48 for 6 customers joined to 8 orders first, to 24 when the 3 Lagos customers are selected before the join.](images/db-02-pushdown.svg)

## Equivalence 2: join order can change
<!-- bite: fceaa163-963a-4dcc-9e0b-9f5e1b2815e1 -->

Associativity says the join tree can be regrouped without changing the result. The same result at a wildly different cost is the the hardest search problem, taught in [[databases/20-join-algorithms-and-the-optimiser-1/index|lesson 20]].

$$(R \bowtie S) \bowtie T \equiv R \bowtie (S \bowtie T)$$

**Join reordering** — associativity and commutativity mean $n$ tables can be joined in many orders, and **the orders differ by orders of magnitude in cost.** Choosing among them is the hardest part of query planning.

## Equivalence 3: projection can move earlier
<!-- bite: 8e023c41-6d56-4207-b340-b2d0f60b82c7 -->

Dropping unused columns before the expensive steps means less data moves through the plan. The condition for safety is in the formula: the filter may only use columns that survive the projection.

$$\pi_a(\sigma_c(R)) \equiv \sigma_c(\pi_a(R)) \quad\text{when } c \text{ only uses } a$$

**Projection pushdown** — drop columns early, so less data moves.

![Selection then projection on the customers relation: the three Lagos rows survive the filter and the projection keeps only their names, which is the move this equivalence makes safe to do early.](images/db-02-selection-projection.svg)

## Worked example 3: filter first, then join
<!-- bite: 548446a2-986b-45b1-8c19-b003d50fd4db -->

**Formula.** Pairs considered after pushdown $= |R_{filtered}| \times |S|$.

**Knowns:** the same 6 customers and 8 orders. Only Lagos customers are wanted, and only 3 of the 6 customers are in Lagos.

**Want:** pairs considered without and with pushdown $= ?$

## Worked example 3 continued: filter first, then join
<!-- bite: e973c849-9dcc-4ba7-8c6e-ab66ce7209ef -->

**Put in the values:** join first considers $6 \times 8 = \mathbf{48}$ pairs, then filters. Pushing the Lagos filter down selects 3 customers first, so the join considers $3 \times 8 = \mathbf{24}$ pairs and matches the same **5** Lagos orders. Same answer, half the pairs — at real sizes the factor is the difference between a plan and a problem.

![A bar chart comparing pairs considered in a join of 6 customers and 8 orders: 48 pairs when filtering after the join, against 24 pairs when the 3 Lagos customers are filtered first.](images/db-02-pushdown.svg)

## Check your understanding
<!-- bite: f4465268-d27d-466f-883a-789dd77c940c -->

Try each one before you open the answer.

1. <!-- q: gap id="8c43f3b4" answers="pushdown|push-down|push down" -->
   Rewriting a query so a filter runs before the join instead of after it is called predicate ___. It is usually the biggest win available, because it shrinks the input to the expensive join.

   <details><summary>Answer</summary>

   Predicate pushdown. It is safe whenever the condition only mentions one side of the join.

   </details>

## Check your understanding: worked problems
<!-- bite: 8fe50d93-c047-4603-9113-1dfcce3ca05c -->

Work each one out on paper first, then open the answer. Fresh numbers, same methods as the worked examples.

1. <!-- q: exact id="a61f696f" answer="10000" accept="10,000" -->
   A join is defined as a product followed by a filter. With 250 rows on one side and 40 on the other, how many pairs does the literal definition consider before filtering?

   <details><summary>Answer</summary>

   10,000. Pairs considered $= 250 \times 40$, exactly as in worked example 2, where $6 \times 8 = 48$. The planner's job is to answer without materialising any of them.

   </details>

2. <!-- q: exact id="e32590b8" answer="120" -->
   A join considers customers against orders. There are 12 customers, 4 of them in Lagos, and 30 orders. With the Lagos filter pushed below the join, how many pairs does the join consider?

   <details><summary>Answer</summary>

   120. Pushdown selects the 4 Lagos customers first: $4 \times 30 = \mathbf{120}$ pairs, against $12 \times 30 = 360$ without it — worked example 3's method with fresh sizes.

   </details>

## Before moving on
<!-- bite: d9ec7481-0cf2-4159-a7e9-e1fa8b9d2805 -->

You can write a query as algebra and push a filter below a join. **Next:** [[databases/08-the-relational-model-3|08 — The Relational Model 3: Declarative Queries, NULL and Keys]], which weighs declarative querying and shows what NULL and keys do to your data.

## Related
<!-- bite: b3367b25-c3bf-43ea-801c-5ba00a702687 -->

- Previous: [[databases/06-the-relational-model-1|06 — The Relational Model 1: Codd's Idea and Tables as Relations]] — Codd's idea, data independence, and what it means for a table to be a relation.

- [[databases/17-the-query-pipeline-1|The Query Pipeline]] — where this algebra gets used
- [[databases/database-design-reference|Database Design Reference]] — modelling, normalisation, keys in depth
- [[mathematics/02-discrete-math/04-sets-relations-and-functions|Sets, Relations and Functions]] — the maths
- [[databases/index|Databases map]]

## About this lesson
<!-- bite: ea2bfd38-4436-4d84-9e4c-a61a49262a02 -->

**Level:** Intermediate. **Covers:** Relational algebra, a join defined literally, and the equivalences the optimiser uses to rewrite queries.
