---
id: f336902b-9784-4df3-bf86-92af43b91e61
---

# The Relational Model 1: Codd's Idea and Tables as Relations

**The relational model is the idea that a database should store data as tables of rows and columns, and that you should ask for what you want without saying how to find it.**

## Before you start
<!-- bite: 112f3088-d0e9-4f9a-84fd-fe45cb8b0f93 -->

You can already:

- create a table, fill it with rows and ask it questions in SQL → [[databases/03-your-first-sql-1|Your First SQL Queries]];
- write a `WHERE` filter, a `JOIN` and an `AVG`, and say roughly what each returns.

After this lesson you will be able to:

1. say what a relation is in set terms, and where SQL departs from the maths (bags, not sets);
2. rewrite a tiny query by hand with selection, projection and a join, and count the rows at each step;
3. explain NULL's three-valued logic and the `NOT IN` trap, with a count;
4. say what declarative querying buys you, and what reading a plan costs you.

## What the relational model is
<!-- bite: f6ef3e8c-09c6-42ab-8b09-915a5c1c533f -->

[[databases/03-your-first-sql-1|Lesson 03]] to [[databases/05-your-first-sql-3|lesson 05]] wrote SQL against tables without asking where the tables came from. So why tables at all? The relational model came from Edgar Codd in 1970 and almost every database you use today is built on it. Your bank, your school's records and most apps on your phone keep their data in tables like this.

![The customers table as a relation: six rows (tuples) named Ada, Bola, Chidi, Dara, Efe and Femi across three columns (attributes) id, name and city, with the three Lagos rows highlighted.](images/db-02-relation-table.svg)

## Think of it like this
<!-- bite: 23924bc9-f343-4e67-9326-f0a7718f1bc7 -->

Think of a school register that anyone in the office can query in plain sentences: "show me every Lagos pupil" gets the Lagos rows, whoever is asking and however the register is filed in the cabinet. Nobody tells the office clerk which drawer to open first; the clerk picks the fastest route and is free to reorganise the cabinet next term without retraining every teacher. The register's rows are the data, the sentences are the queries, and the cabinet being reorganisable is the whole trick.

**Where the analogy stops working.** A clerk cannot also be a thousand times faster next year because the building changed, and a real optimiser can: add an index or a faster machine and the same sentence gets answered quicker, with the sentence itself untouched. That freedom is data independence, the idea Codd proposed.

## Terms used in this lesson
<!-- bite: 513ccce0-ce75-4066-97cc-cdd8f45fa71e -->

1. **Relation**: This is also known as a **table** in SQL. It is a set of rows sharing the same columns, such as a customers table where every row has an id, a name and a city.
2. **Tuple**: This is also called a **row**. It is one entry in a relation, such as the row for customer 3, Chidi of Lagos.
3. **Attribute**: This is also called a **column**. It is one named slot in a row, such as city, and "Lagos" is one value held in it.
4. **Domain**: This is the data type a column draws its values from, such as text for city or numbers for an id. A domain says what kind of value is allowed, not which values occur.

## More terms used in this lesson
<!-- bite: 47667a97-ecb8-4b3d-a6a5-5c433e91d929 -->

5. **Key**: This is a column (or set of columns) whose values identify one row. A primary key must be present and different on every row.
6. **NULL**: This means the value is unknown or missing, which is not the same as zero or an empty string. Comparisons with it return unknown, not true or false.
7. **Declarative**: This describes saying what result you want without saying the steps. In SQL you write the question; the planner chooses the steps.

## Codd's insight
<!-- bite: ee3dd9d6-f6be-4e50-85ce-f982b4ac178a -->

**1970.** Databases at the time were hierarchical or network models — records linked by explicit pointers, and **queries were written as navigation instructions**: follow this pointer, then that one.

**The problem: your query code encoded the physical layout.** Reorganise the storage and every program broke.

**Codd's proposal** — *A Relational Model of Data for Large Shared Data Banks* — was **data independence**:

> **Describe the data as mathematical relations. Say *what* you want, not *how* to get it. Let the system decide the access path.**

## Data independence: improve the database, not the query
<!-- bite: c04703e3-6b68-4093-b31d-0bc59e4c2899 -->

The quote above is the proposal in one breath. The paragraph that follows is why it matters fifty years on: every optimisation you will meet in [[databases/12-b-trees-and-indexes-1/index|lesson 12]]–[[databases/22-join-algorithms-and-the-optimiser-3/index|lesson 22]] spends this freedom.

**That separation is why databases can improve without your code changing.** Add an index, upgrade the optimiser, reorganise the storage — the query is unchanged, and it gets faster. **Every optimisation in notes 04–07 is only possible because the query didn't specify a plan.**

## A table is a relation
<!-- bite: d2b406c1-9a00-41eb-969b-001af13b6023 -->

**Literally**, in the sense from [[mathematics/02-discrete-math/04-sets-relations-and-functions|set theory]]:

**A relation is a subset of the Cartesian product of its attribute domains.**

| Formal | SQL |
|---|---|
| relation | table |
| tuple | row |
| attribute | column |
| domain | data type |
| cardinality | row count |
| degree | column count |

## Where SQL departs from the maths
<!-- bite: e937d6a4-0bb5-4b6d-b60e-82e7cdc377f6 -->

A mathematical relation is a set: no duplicate rows, no order. SQL tables keep the rows but loosen both rules, and the two departures below are the ones that bite in practice.

**Two properties of the mathematical definition are worth noticing**, because SQL violates both:

**A relation is a *set*** — no duplicates, no order. **SQL tables are *bags*** — duplicates are allowed unless you declare a key, and `SELECT` returns rows in whatever order the plan produced. **This is a deliberate departure**, made for performance (deduplicating on every operation is expensive), and it's why `SELECT DISTINCT` exists and why **a query without `ORDER BY` has no guaranteed order** — a rule people learn the hard way when a plan change reorders their output.

**Attribute order shouldn't matter.** In SQL it does, for `SELECT *` and `INSERT` without a column list. **Which is the argument for never using either in application code.**

## Worked example 1: Lagos customers, names only
<!-- bite: 6b228dae-d0cb-4ed2-8a6a-aac580c5a44b -->

**Formula.** Selection keeps rows matching a condition; projection then keeps named columns.

**Knowns:** the 6-row customers relation pictured in "What the relational model is" (Ada of Lagos, Bola of Abuja, Chidi of Lagos, Dara of Ibadan, Efe of Lagos, Femi of Enugu). This is standard SQL, run here against a tiny SQLite dataset; every engine gives the same result for these statements.

**Want:** `SELECT name FROM customers WHERE city = 'Lagos'` $= ?$

## Worked example 1 continued: Lagos customers, names only
<!-- bite: a1882192-5e4e-474b-8a28-c6c096dd19d2 -->

**Put in the values:** selection $\sigma_{city = \text{Lagos}}(R)$ keeps **3 rows** (ids 1, 3 and 5). Projection $\pi_{name}$ then drops the other columns, leaving **Ada, Chidi and Efe** — ask for the names and you get names, whatever the table's physical order.

![Selection then projection on the customers relation: the three Lagos rows (Ada, Chidi and Efe) survive the filter, and the projection keeps only their names.](images/db-02-selection-projection.svg)

## Check your understanding
<!-- bite: 80a28cdd-92e2-4c72-a212-5376a1899da1 -->

Try each one before you open the answer.

1. <!-- q: mcq id="f6b64754" -->
   A query has no `ORDER BY`. Its results came back sorted by id for months, then one day come back in a different order. What happened?

   - [ ] The data was corrupted
   - [x] The plan changed, and without `ORDER BY` there was never a guaranteed order
   - [ ] Someone deleted the primary key
   - [ ] SQL sorts by id only on small tables

   <details><summary>Answer</summary>

   SQL tables are bags, not ordered lists, and rows come back in whatever order the plan produces. More data or a new index changed the plan. If order matters, say `ORDER BY`.

   </details>

## Before moving on
<!-- bite: df975967-6125-4b70-a277-7097b479615a -->

You can say why a table is a relation and where SQL departs from the maths. **Next:** [[databases/07-the-relational-model-2|07 — The Relational Model 2: Relational Algebra and Its Equivalences]], which gives the operations on relations and the rewrites the optimiser makes with them.

## Related
<!-- bite: 35992ecb-4762-4bc6-a161-5bebf5881d2c -->

- Previous: [[databases/05-your-first-sql-3|05 — Your First SQL 3: Joins and Changing Data]] — you wrote the queries; this lesson says what they assume.

- [[databases/17-the-query-pipeline-1|The Query Pipeline]] — where this algebra gets used
- [[databases/database-design-reference|Database Design Reference]] — modelling, normalisation, keys in depth
- [[mathematics/02-discrete-math/04-sets-relations-and-functions|Sets, Relations and Functions]] — the maths
- [[databases/index|Databases map]]

## About this lesson
<!-- bite: b1feb98c-fb08-4155-ba38-2386e39cc1f2 -->

**Level:** Intermediate. **Covers:** Codd's idea, data independence, and what it means for a table to be a relation.
