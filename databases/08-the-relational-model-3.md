---
id: 69cd32ad-86f4-46d0-9eaa-f0af0d8fff96
---

# The Relational Model 3: Declarative Queries, NULL and Keys

**A declarative query says what result you want, not how to find it; NULL is SQL's marker for an unknown or missing value; a key is a set of columns that picks out exactly one row.**

## Before you start
<!-- bite: 3ae7b363-b9b9-4665-9694-1a3bd334a168 -->

You should have read [[databases/07-the-relational-model-2|07 — The Relational Model 2: Relational Algebra and Its Equivalences]], which covered relational algebra, a join defined literally, and the equivalences the optimiser uses to rewrite queries. This lesson carries straight on from it.

## What declarative queries, NULL and keys are
<!-- bite: 5d14d7e3-3b23-4f66-9e04-7decd7ad9da4 -->

The Relational Model 2 rewrote queries with algebra. What do you gain by saying only *what* you want, and what does an unknown value, NULL, do to your answers?

## Declarative, and what it costs
<!-- bite: 4cf86af4-b453-437f-90a3-3b3ece2a7665 -->

**You write:**

```sql
SELECT c.name, SUM(o.total)
FROM customers c JOIN orders o ON o.customer_id = c.id
WHERE o.created_at > '2026-01-01'
GROUP BY c.name;
```

**You did not say:** which table to read first, whether to use an index, which join algorithm, whether to sort or hash for the grouping, or whether to parallelise. **The planner decides all of it.**

## What declarative querying gains
<!-- bite: b51c48ed-cbcd-46e6-aa1b-18b2f53df684 -->

Three gains follow from letting the planner choose. They are short because they are the reason the model won.

**What you gain:** the plan adapts to data size, indexes, and statistics — automatically, and it changes as your data grows.

## What declarative querying costs
<!-- bite: 3be4c002-3ac7-44a0-a090-2f8ac4f55175 -->

The losses are just as real, and they are the practical content of [[databases/17-the-query-pipeline-1|lesson 17]]–[[databases/22-join-algorithms-and-the-optimiser-3/index|lesson 22]]: you cannot force the plan directly, plans change as data grows, and debugging means reading plans.

**What you lose, and it's real:**

**You can't force it directly.** When the planner is wrong, you're reduced to indirect influence — hints (where supported), rewriting the query, adjusting statistics targets, or adding an index. **This is genuinely frustrating** and it's the main practical complaint against declarative querying.

**Performance is unpredictable across data changes.** A query fast at 10,000 rows can pick a different plan at 10 million and become pathological. **The query didn't change; the plan did.**

**You must read plans to debug.** `EXPLAIN` is not optional — it's the only window into what actually happened. → [[databases/20-join-algorithms-and-the-optimiser-1/index|Reading EXPLAIN]]

## NULL
<!-- bite: 1899aef6-22e9-4780-b7a9-fb295661b48e -->

**The relational model's most criticised addition**, and Codd himself argued about it for decades.

**NULL means "unknown", and it produces three-valued logic:**

| | Result |
|---|---|
| `NULL = NULL` | **NULL**, not true |
| `NULL <> NULL` | **NULL** |
| `NULL AND false` | **false** |
| `NULL AND true` | NULL |
| `NULL OR true` | **true** |

## Where three-valued logic bites
<!-- bite: b4adadb4-2a0d-4012-9a04-9f6aa5f79919 -->

The table above is the logic. The four consequences below are where it costs somebody an afternoon, including the silent `NOT IN` bug.

**The consequences that bite:**

**`WHERE x = NULL` never matches.** Use `IS NULL`.

**`NOT IN` with a NULL in the subquery returns nothing.** `x NOT IN (1, 2, NULL)` evaluates to NULL for every `x`, because `x <> NULL` is unknown. **This is a classic silent bug** — the query runs, returns zero rows, and looks like a data problem. **Use `NOT EXISTS`**, which handles it correctly.

**Aggregates skip NULLs.** `AVG(col)` averages the non-null values, so it differs from `SUM(col)/COUNT(*)`. `COUNT(col)` counts non-nulls; `COUNT(*)` counts rows.

**`UNIQUE` allows multiple NULLs** in most databases, since two unknowns aren't known to be equal.

## The practical advice on NULL
<!-- bite: 3b312c99-b1ee-4796-8f75-e338e9bda37a -->

Make nullability a deliberate decision per column. The worked example next counts what "unknown" does to the averages people quote from a table.

> **The practical advice: use `NOT NULL` aggressively.** Every nullable column is a branch your code must handle and a chance for three-valued logic to surprise you. **Make nullability a deliberate decision, not the default** — and note that this is exactly the argument [[languages/03-rust/07-option-and-result|Rust's `Option`]] makes at the type level.

**Full treatment in [[databases/sql-reference|sql-reference]] §18.**

## Worked example 4: averages that skip the unknown
<!-- bite: 77427d07-c1db-4646-8a76-98d5775d95e5 -->

**Formula.** An aggregate over a column uses its non-NULL values only; `COUNT(*)` counts rows.

**Knowns:** a scores column holding 70, NULL, 90 and 40 — four rows, three known values.

**Want:** `AVG(score)`, `COUNT(score)`, `COUNT(*)` $= ?$

## Worked example 4 continued: averages that skip the unknown
<!-- bite: ec6a15c2-743c-4372-acc7-728d1a68fafa -->

**Put in the values:** $\text{SUM} = 70 + 90 + 40 = 200$ over **3** known values, so $\text{AVG} = 200/3 = \mathbf{66.67}$. `COUNT(score)` is **3**, `COUNT(*)` is **4**, and `SUM(score)/COUNT(*)` is $200/4 = \mathbf{50}$ — a different number answering a different question. SQL is standard here; SQLite and Postgres agree on these aggregates.

![A table of aggregate results for scores 70, NULL, 90 and 40: the average is 66.67 from the three known values, the count of score is 3, the row count is 4, and the sum divided by the row count is 50.](images/db-02-null-aggregates.svg)

## Keys and integrity
<!-- bite: 5c9d79b0-7559-425e-8c29-11f2e70fb079 -->

**The constraints that make a relation more than a spreadsheet.**

**Primary key** — uniquely identifies a row. **Every table should have one**, and it determines physical clustering in some engines. → [[databases/12-b-trees-and-indexes-1/index|Clustered Indexes]]

**Natural vs surrogate keys** — a real-world identifier (email, ISBN) versus a generated one (auto-increment, UUID).

**Surrogate is usually right.** Natural keys change — people change email addresses, countries change codes — and a changing primary key means cascading updates everywhere it's referenced.

**Foreign key** — references another table's key. **Referential integrity**: the database refuses to create an orphan.

## Referential integrity, and skipping it
<!-- bite: 2b89cd0c-3aac-4918-b94b-515141bec201 -->

A foreign key makes the database refuse orphans. The blockquote that follows is the honest case for skipping them at scale, and the counter-case that usually wins.

> **Foreign keys are increasingly skipped at scale, and that's a real trade rather than laziness.** They cost a lookup on every write, they complicate sharding (the referenced row may be on another node), and they interfere with bulk loading and some migration patterns.
>
> **But the alternative is enforcing integrity in application code**, which means every writer must get it right forever, including the migration script someone runs at 2am. **Keep them unless you have a specific, measured reason not to.**

**Other constraints:** `UNIQUE`, `CHECK`, `NOT NULL`, `DEFAULT`, and exclusion constraints in Postgres.

**Normalisation** — the process of eliminating redundancy so that each fact is stored once. **Fully covered in [[databases/database-design-reference|database-design-reference]] §7–8**, including when to denormalise deliberately.

## What survived
<!-- bite: 8c95edec-7eea-4c12-8940-4405bfae7881 -->

You can already write `SELECT` and `JOIN` from [[databases/03-your-first-sql-1|03 — Your First SQL 1: Setting Up and Making a Table]] — but what do those statements assume a table really is? Worth asking why.

**The mathematical foundation is genuine.** Because queries are algebra, they can be rewritten with provable equivalence. **No other data model has an optimiser story this strong** — you cannot automatically rewrite a hand-written traversal.

**Data independence held up.** SQL from 1990 runs today, faster, on storage engines that didn't exist then.

**Declarative scales with the system, not the programmer.** Every improvement to the planner benefits queries nobody revisits.

**It absorbed its competitors.** JSON columns, arrays, full-text, geospatial, graph-ish recursive CTEs — all now in Postgres. **The model was general enough to extend.**

## The genuine limits
<!-- bite: b2a4f3d6-e4aa-432d-96c8-1b7eda1b4699 -->

Three limits are real and still open. The first is the one NewSQL systems attack, and it is a limit of the model at multi-machine scale rather than of the idea itself.

**The genuine limits** are horizontal scaling of writes (partitioning breaks joins and cross-shard transactions), object-relational impedance mismatch, and hierarchical data being awkward. **The first is real and is what NewSQL systems attack.** → [[architecture/04-distributed-systems/13-partitioning|Partitioning]]

---

## Common pitfalls
<!-- bite: 7057103d-6ba4-46af-8901-c381f40b611b -->

1. **Assuming query results arrive sorted.** Without `ORDER BY` there is no guaranteed order; a plan change can reorder output nobody sorted.
2. **Writing `WHERE x = NULL`.** It never matches, because the comparison is unknown. Write `IS NULL`.

## Common pitfalls continued: NULL and keys
<!-- bite: af947b4e-d504-41ec-9e87-ba8e2ffa3518 -->

3. **`NOT IN` over a list containing NULL.** It silently returns nothing; use `NOT EXISTS`, which counts correctly (worked problems below).
4. **Averaging with `SUM(col)/COUNT(*)` by habit.** That mixes NULL-skipping sums with all-row counts; use `AVG(col)` or divide by `COUNT(col)`.
5. **Using a natural key that changes, such as email, as the primary key.** Every referencing table must cascade the change; keep email `UNIQUE` and use a surrogate id.
6. **Reading the join definition as an execution plan.** The product-and-filter is the definition of correctness, never the method; the planner owes you an algorithm, not the product.

## Limits: where the model bends
<!-- bite: c9f76466-d786-4169-93c5-e873eabffc8a -->

- **SQL tables are bags, not sets.** Duplicates and unordered output are deliberate departures, paid for in `DISTINCT` and `ORDER BY` discipline.
- **NULL spreads through logic.** Every nullable column is a branch in every query and every line of application code that reads it.
- **Declarative means indirect control.** Hints, rewrites and statistics are influence, not instructions, and a wrong guess is fixed indirectly.
- **Joins assume one machine's worth of data.** Partitioning across machines breaks the cheap join, which is the model's real scaling limit.

## Check your understanding
<!-- bite: 6b4d459d-168a-40d2-8d65-716737cae14e -->

Try each one before you open the answer.

1. <!-- q: mcq id="c464f0e3" -->
   The `scores` table has a `score` column holding 70, NULL and 90 in three rows. What does `SELECT AVG(score) FROM scores;` return?

   - [ ] 53.33
   - [x] 80
   - [ ] NULL
   - [ ] An error

   <details><summary>Answer</summary>

   80. Aggregates skip NULLs, so it averages 70 and 90. `SUM(score) / COUNT(*)` would give 160 / 3 ≈ 53.33, because `COUNT(*)` counts every row.

   </details>

2. <!-- q: exact id="22f360cb" answer="0" -->
   The `users` table has ids 1 to 5. The `banned` table has two rows, with `user_id` values 2 and NULL. How many rows does this return?

   ```sql
   SELECT * FROM users WHERE id NOT IN (SELECT user_id FROM banned);
   ```

   <details><summary>Answer</summary>

   0. For every user, `id <> NULL` is unknown, so the whole `NOT IN` is unknown and no row passes. The query runs and silently returns nothing. `NOT EXISTS` gives the expected 4 rows.

   </details>

3. <!-- q: exact id="5e7c53e1" answer="IS NULL" accept="is null" -->
   `WHERE phone = NULL` never matches any row, even rows with no phone. What do you write instead of `= NULL`?

   <details><summary>Answer</summary>

   `IS NULL`. `NULL = NULL` is itself NULL (unknown), not true, so `=` never matches.

   </details>

4. <!-- q: open id="40d776c2" -->
   A `users` table uses email address as its primary key, and five other tables reference it. Why is a surrogate key, such as a generated id, usually the better choice?

   <details><summary>Answer</summary>

   Natural keys change: people change their email. A changed primary key has to be updated in every table that references it. A generated id never changes, so references stay valid, and email can still be enforced as `UNIQUE`.

   </details>

## Check your understanding: worked problems
<!-- bite: e68ee91d-55d8-4a69-896b-c4f8c73da97d -->

Work each one out on paper first, then open the answer. Fresh numbers, same methods as the worked examples.

1. <!-- q: exact id="3f8816c2" answer="80" -->
   A `score` column holds 80, NULL, 60 and 100. What does `SELECT AVG(score)` return?

   <details><summary>Answer</summary>

   80. The aggregate skips the NULL: $(80 + 60 + 100)/3 = 240/3 = \mathbf{80}$. Dividing by `COUNT(*)` instead would give 60, because it counts the unknown row as if it were a zero.

   </details>

2. <!-- q: exact id="78965ce4" answer="0" -->
   The `users` table has ids 1 to 8. The `banned` table has user_id values 5 and NULL. How many rows does `SELECT * FROM users WHERE id NOT IN (SELECT user_id FROM banned)` return?

   <details><summary>Answer</summary>

   0. For every user, comparison with the NULL is unknown, so the whole `NOT IN` is unknown and no row passes. `NOT EXISTS` returns the expected 7 rows — everyone except user 5.

   </details>

## Before moving on
<!-- bite: df95e332-beff-46d0-8755-06b0946e41de -->

You can turn a table into algebra by hand, count a product before filtering it, push a filter below a join, and say exactly what NULL does to comparisons and averages.

For the shapes tables replace — document, wide-column, key-value and graph — read [[databases/40-nosql-models-1|NoSQL Models]], placed after this lesson in reading order.

**Next:** [[databases/09-storage-and-page-layout-1|Storage and Page Layout]]. A table is an idea; next you see what it really is on disk, rows packed into fixed-size pages, because every later trick (indexes, joins, crash safety) works on those pages.

## Related
<!-- bite: 8d5fdc62-70be-4561-8ed3-82caa42ae4ef -->

- Previous: [[databases/07-the-relational-model-2|07 — The Relational Model 2: Relational Algebra and Its Equivalences]] — relational algebra, a join defined literally, and the equivalences the optimiser uses to rewrite queries.

- [[databases/17-the-query-pipeline-1|The Query Pipeline]] — where this algebra gets used
- [[databases/database-design-reference|Database Design Reference]] — modelling, normalisation, keys in depth
- [[mathematics/02-discrete-math/04-sets-relations-and-functions|Sets, Relations and Functions]] — the maths
- [[databases/index|Databases map]]

## About this lesson
<!-- bite: 6a9b6d88-6488-4ffa-a628-d4e10cbed14d -->

**Level:** Intermediate. **Covers:** What declarative querying gains and costs, how NULL behaves, keys and integrity, and what survived.
