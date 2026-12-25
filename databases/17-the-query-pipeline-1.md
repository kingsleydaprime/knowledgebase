---
id: f8f41c1e-6c06-4929-8fbb-b0e391bee79d
---

# The Query Pipeline 1: Parse, Bind and Rewrite

**The query pipeline is the set of steps a database goes through between receiving your SQL and giving back the answer.**

## Before you start
<!-- bite: ab12f1da-f5b1-41f5-8634-1cb8b7d9de35 -->

You can already:

- write a SELECT with a filter, a join, grouping and a limit → [[databases/03-your-first-sql-1|Your First SQL Queries]];
- say what selectivity and predicate pushdown mean → [[databases/06-the-relational-model-1|The Relational Model]].

After this lesson you will be able to:

1. name the five stages a query passes through, and say which stage each kind of error dies at;
2. trace a query's rows through parse, bind, rewrite, plan and execute, counting rows at each operator;
3. spot a cast or a fold that quietly changes a plan;
4. read the first lines of an explained plan and find the operator eating the time.

## What the query pipeline is
<!-- bite: 38338d9e-5f34-4d3e-9f41-72fc454f19dc -->

[[databases/15-lsm-trees-1|Lesson 15]] stored the data two ways — so what happens to your SQL text in the moment before it touches any of those pages? The database reads the text, checks it, works out a plan for getting the data and then runs that plan. Knowing these steps helps you understand why the same question can be fast one way and slow another.

![One query's journey in five stages: SQL text is parsed into a tree, names are bound against the catalog, the tree is rewritten, a plan is chosen, and execution pulls rows out operator by operator.](images/db-06-pipeline-stages.svg)

## Think of it like this
<!-- bite: 4305aba7-272f-4e89-ada4-bae9a787addb -->

Think of a kitchen ticket. The waiter's scribble is read aloud (parse), the chef checks that every ingredient named actually exists in the pantry and suits the dish (bind), the ticket is rewritten in kitchen shorthand (rewrite), a method is picked — grill or stew, batch or one at a time (plan) — and only then does cooking start, handing finished details back one by one. Reading the ticket tells you nothing about the cooking; watching it tells you everything.

**Where the analogy stops working.** A chef judges by eye. The planner judges by arithmetic: statistics about how many rows each step will produce decide the method before anything runs, and a wrong guess picks the wrong method with total confidence.

## Terms used in this lesson
<!-- bite: 2cd36fd8-de4e-4b6b-815f-91c8266fd9a7 -->

1. **Parse**: This is turning SQL text into a tree that shows its structure. Only the grammar is checked here; names are not yet looked up.
2. **Bind**: This is also called **analyse**. It resolves every table and column name against the catalog, checks types and permissions, and expands `*` into a real column list.
3. **Rewrite**: This is changing the query tree into an equivalent cheaper tree before planning: views expanded, constants folded, filters pushed down.
4. **Plan**: This is the chosen tree of physical operators — scans, joins, sorts — with an algorithm picked for each join. Planning is taught in depth next lesson.
5. **Operator**: This is one step of a plan that takes rows from its children and produces rows for its parent, such as a filter or a join.

## The stages
<!-- bite: 10f753d2-2619-4ce0-a1ce-fd0a513b854f -->

![SQL text passing through five stages in order: parse turns syntax into a parse tree, bind or analyse resolves names, types and permissions, rewrite expands views and simplifies, plan chooses a physical plan, and execute runs the plan operator by operator before rows come back.](images/db-06-five-stages.svg)

## A compiler you already know
<!-- bite: baffe81d-0918-4bbf-9064-6f4d2b05f0fd -->

Parse, semantic analysis, optimisation, execution: this is the pipeline of [[compilers/01-what-a-compiler-is|a language compiler]] with names changed. If you know why a compiler separates those stages, you already know why a database does.

**It's a compiler.** Parse, semantic analysis, optimisation, code generation, execution — **the same pipeline as [[compilers/01-what-a-compiler-is|a language compiler]]**, with a cost-based optimiser doing what register allocation and instruction selection do there.

## Parse
<!-- bite: 511a8031-4227-455a-b466-c11ba6299294 -->

**SQL text → parse tree.** Standard lexing and recursive-descent or LALR parsing. → [[compilers/03-parsing|Parsing]]

**Only syntax is checked here.** `SELECT * FROM no_such_table` parses fine — the table's existence isn't a syntactic question.

**Errors at this stage are the good kind**: cheap and unambiguous.

## Bind and analyse
<!-- bite: 1fd7281b-6dab-42cb-9516-094d671b12ea -->

**Resolve every name against the catalog:**

- Do these tables and columns exist?
- **Type checking** — is `WHERE age > 'abc'` valid?
- **Permissions** — may this user read this table?
- Resolve `*` into an explicit column list
- Insert **implicit casts**

> **Implicit casts are a common silent performance bug.** `WHERE varchar_col = 12345` may cast the *column* rather than the literal, and **a function applied to a column disables the index on it.** The query works, returns correct rows, and does a sequential scan. **`EXPLAIN` is how you catch it.** → [[databases/12-b-trees-and-indexes-1/index|When indexes aren't used]]

## Worked example 1: two bad queries, two different deaths
<!-- bite: f1fbec1d-9fbd-422d-91a2-aa9b09747529 -->

**Formula.** A query dies at the first stage whose question it fails: grammar at parse, names at bind.

**Knowns:** three queries against the shop orders table (8 rows, columns id, customer_id, total): `SELEC * FROM orders`; `SELECT totl FROM orders`; `SELECT total FROM orders`. Standard SQL throughout; the stage each dies at is the same in every engine, even though messages differ.

**Want:** the stage each query reaches $= ?$

## Worked example 1 continued: two bad queries, two different deaths
<!-- bite: eefb7a86-bf83-4e52-883e-bc41a1c0a8a3 -->

**Put in the values:** the first is not SQL at all and dies at **parse**. The second parses cleanly — `totl` is a perfectly good identifier shape — and dies at **bind**, where names are resolved and no column called totl exists. The third resolves every name and runs. One cheap lesson follows: the further a query gets, the more it cost to reject, and only parse errors are free.

![A table showing where three queries die: the first query fails at parse because the text is not SQL, SELECT totl fails at bind because totl is not a column, and SELECT total runs because every name resolves.](images/db-06-stage-errors.svg)

## Rewrite
<!-- bite: 1b5a3256-ea50-4aa0-af0a-79dfa831bcb9 -->

**Transformations that don't depend on cost** — always improvements:

**View expansion.** A view is substituted inline. **This is why a query over nested views can produce a surprising plan** — the planner sees the fully expanded tree, not your tidy abstraction.

**Subquery flattening.** Uncorrelated subqueries and many `IN`/`EXISTS` forms become joins, which the optimiser handles far better.

**Constant folding.** `WHERE x > 2 + 3` becomes `WHERE x > 5`.

**Predicate simplification**, and contradiction detection — `WHERE 1 = 0` can skip the scan entirely.

**Partition pruning** — with a partitioned table, drop partitions the predicate excludes.

## Predicate pushdown, the highest-value rewrite
<!-- bite: 7a64c8ed-e494-47d3-ae92-06909a07527b -->

The last rewrite listed is the one [[databases/06-the-relational-model-1|lesson 06]] proved with counts. Moving the filter next to the scan shrinks everything above it, which is why it gets its own bite here.

**Predicate pushdown** — move filters as close to the scan as possible. **The single highest-value rewrite**, because it shrinks the input to everything above it. → [[databases/06-the-relational-model-1|Relational algebra equivalences]]

## Worked example 2: folding a constant filter
<!-- bite: e941c807-9fa8-4177-bab5-9b817ceded44 -->

**Formula.** Replace a constant arithmetic expression by its value before the scan ever runs.

**Knowns:** `SELECT * FROM orders WHERE total > 100 + 20` over the 8 shop orders (totals 150, 40, 220, 90, 75, 310, 60, 130).

**Want:** the folded condition and the rows it keeps $= ?$

## Worked example 2 continued: folding a constant filter
<!-- bite: 0ab4acbc-ef81-4c7b-addd-922a91455b62 -->

**Put in the values:** $100 + 20$ folds to **120** at rewrite time, so the filter reads `total > 120`. It keeps **4 of the 8 orders** (150, 220, 310 and 130). Nothing about the answer changed — folding is a free simplification, and it is also what makes the next example's pushed-down filter a plain constant the scan can use directly.

![A table showing constant folding: the filter total greater than 100 plus 20 becomes total greater than 120 after rewriting, keeping 4 of the 8 orders.](images/db-06-fold-filter.svg)

## Worked example 3: pushing Lagos below the join
<!-- bite: 956d883f-bd2c-44d9-bb31-eec021b5dfb2 -->

**Formula.** Pairs considered after pushdown $= |R_{filtered}| \times |S|$.

**Knowns:** the 6 customers and 8 orders from [[databases/06-the-relational-model-1|lesson 06]]. The query wants orders from Lagos customers only; 3 of the 6 customers are in Lagos. Standard SQL, counted on the same tiny dataset.

**Want:** pairs considered, pushed against unpushed $= ?$

## Worked example 3 continued: pushing Lagos below the join
<!-- bite: bd9627a2-03d8-4dfc-8554-0336f262c69e -->

**Put in the values:** unpushed, the join considers $6 \times 8 = \mathbf{48}$ pairs and the Lagos filter then keeps the **5 Lagos orders** (customer 1's two, customer 3's one and customer 5's two). Pushed down, the 3 Lagos customers meet the 8 orders: $3 \times 8 = \mathbf{24}$ pairs, same 5 matches. The rewrite halves the pairs before the expensive operator starts — [[databases/06-the-relational-model-1|lesson 06]]'s count, now seen from inside the pipeline.

![A bar chart comparing pairs considered in a join of 6 customers and 8 orders: 48 pairs when the Lagos filter runs after the join, against 24 pairs when 3 Lagos customers are filtered first.](images/db-06-pushdown-pairs.svg)

## Check your understanding
<!-- bite: d3f809cd-2a55-4999-befe-6f969eac9380 -->

Try each one before you open the answer.

1. <!-- q: mcq id="c67a47b0" -->
   `SELECT * FROM no_such_table;` fails. At which stage?

   - [ ] Parse
   - [x] Bind (analyse)
   - [ ] Plan
   - [ ] Execute

   <details><summary>Answer</summary>

   Bind. The text is valid SQL, so it parses fine. Checking the table against the catalog happens when names are resolved.

   </details>

2. <!-- q: mcq id="a64a8a94" -->
   `phone` is a `varchar` column with an index, and `WHERE phone = 8031234567` (a number, no quotes) does a sequential scan. What is the likely cause?

   - [ ] The index is corrupt
   - [x] An implicit cast is applied to the column, and a function on a column stops its index being used
   - [ ] Numbers can't be compared with text
   - [ ] The table is too small for an index

   <details><summary>Answer</summary>

   The column gets cast to match the number, which hides it from the index. The query still returns the right rows, just slowly. Compare with the right type: `WHERE phone = '8031234567'`.

   </details>

## Check your understanding: worked problems
<!-- bite: f5be305f-252f-45df-8b0f-b693b2629a00 -->

Work each one on paper first, then open the answer. Fresh cases, same stages.

1. <!-- q: mcq id="1c0f1828" -->
   A query reads `WHERE age > 'abc'`, asking a number column to exceed a piece of text. The text is valid SQL. At which stage does it die?

   - [ ] Parse, because the literal is quoted
   - [x] Bind, where types are checked against the catalog
   - [ ] Execute, when the first row is compared
   - [ ] It runs and simply matches nothing

   <details><summary>Answer</summary>

   Bind. `age > 'abc'` is syntactically fine, so it parses; resolving the comparison against the column's type is type checking, which lives at bind — worked example 1's second death, with a type instead of a name.

   </details>

2. <!-- q: exact id="16d97c8c" answer="4" -->
   The orders totals are 150, 40, 220, 90, 75, 310, 60 and 130. After constant folding, `WHERE total > 50 + 70` keeps how many orders?

   <details><summary>Answer</summary>

   4. The expression folds to `total > 120` at rewrite time, keeping 150, 220, 310 and 130 — worked example 2's method, where the folded threshold happened to be the same 120.

   </details>

3. <!-- q: exact id="d2e9048e" answer="150" -->
   A join considers 12 customers against 30 orders. Only the 5 Lagos customers are wanted, and the filter is pushed below the join. How many pairs does the join now consider?

   <details><summary>Answer</summary>

   150. Pushdown selects first: $5 \times 30 = \mathbf{150}$ pairs, against $12 \times 30 = 360$ unpushed — worked example 3 with fresh sizes.

   </details>

## Before moving on
<!-- bite: b629ff2f-dbb2-4c7c-8ef6-c5403bab0668 -->

You can place a query error at its stage and fold and push filters by hand. **Next:** [[databases/18-the-query-pipeline-2|18 — The Query Pipeline 2: Planning and Executing]], which covers how the planner picks a plan and how the executor runs it.

## Related
<!-- bite: 522c881c-b6cc-48fc-b56b-080f38270fb9 -->

- Previous: [[databases/15-lsm-trees-1|15 — LSM Trees 1: Why Appends: The LSM Idea]] — the storage this pipeline eventually touches.

- [[databases/20-join-algorithms-and-the-optimiser-1/index|Join Algorithms and the Optimiser]] — the planning stage in depth
- [[compilers/index|Compilers]] — the same pipeline, for languages
- [[databases/sql-reference|SQL Reference]] — §26, query optimisation from the query-writing side
- [[databases/index|Databases map]]

## About this lesson
<!-- bite: eeb7b33b-2835-44a8-84fa-5309c1639faf -->

**Level:** Intermediate → Advanced. **Covers:** The stages a query goes through, and the first three: parsing, binding and rewriting.
