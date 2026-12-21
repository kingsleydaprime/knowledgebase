---
id: 03052b53-63c9-4c3b-ad2a-e2bc69d2a930
---

# Your First SQL 2: Asking Questions, Counting and Grouping

**Querying is asking a table for the rows you want with SELECT and WHERE; grouping is totalling those rows with GROUP BY and functions like COUNT and SUM.**

## Before you start
<!-- bite: d6ed2bf7-b1c5-4caa-9644-7226a6c61266 -->

You should have read [[databases/03-your-first-sql-1|03 — Your First SQL 1: Setting Up and Making a Table]], which covered setting up a database, making the shop's tables and filling them with `INSERT`. This lesson carries straight on from it.

## What querying and grouping are
<!-- bite: a9c71bcd-548e-44e5-9b51-ec0330169eae -->

Your First SQL 1 built the shop's tables and filled them. How do you ask those tables questions, and total up what they hold?

## 1. Asking questions: `SELECT`
<!-- bite: 40719f92-7a92-46ad-a77e-d6cd63106d04 -->

Every question starts with `SELECT` (which columns you want) and `FROM` (which table).

```sql
SELECT * FROM customers;
```

The `*` means "every column".

```text
+----+--------------+--------+
| id | name         | city   |
+----+--------------+--------+
| 1  | Ada Okafor   | Lagos  |
| 2  | Tunde Bakare | Ibadan |
| 3  | Chioma Eze   | Lagos  |
| 4  | Musa Bello   | Kano   |
| 5  | Ngozi Obi    | Enugu  |
+----+--------------+--------+
```

## Choosing columns
<!-- bite: fcb4506a-aac0-4fb0-9e38-0b84af4eb128 -->

To get only some columns, name them:

```sql
SELECT name, city FROM customers;
```

## Picking rows: WHERE
<!-- bite: 47b1e79d-05b1-42c1-bee3-c65450fa4004 -->

`WHERE` keeps only the rows that match a condition.

```sql
SELECT name, city FROM customers WHERE city = 'Lagos';
```

```text
+------------+-------+
| name       | city  |
+------------+-------+
| Ada Okafor | Lagos |
| Chioma Eze | Lagos |
+------------+-------+
```

In SQL a single `=` *compares*; there's no `==`. The other comparisons are `!=` (not equal), `<`, `>`, `<=` and `>=`. Combine conditions with `AND` and `OR`:

```sql
SELECT item, amount FROM orders WHERE amount > 10000 AND ordered_on >= '2026-10-10';
```

Dates written as `'YYYY-MM-DD'` sort correctly as text, which is why `>=` works on them.

## Sorting and limiting: ORDER BY and LIMIT
<!-- bite: 7199fea8-b362-4760-82da-12e1114df8bc -->

**Predict first:** which orders cost more than ₦10,000, most expensive first?

```sql
SELECT item, amount FROM orders WHERE amount > 10000 ORDER BY amount DESC;
```

```text
+---------------+--------+
| item          | amount |
+---------------+--------+
| Rice (50kg)   | 85000  |
| Rice (50kg)   | 85000  |
| Rice (50kg)   | 85000  |
| Groundnut oil | 12000  |
| Groundnut oil | 12000  |
+---------------+--------+
```

## Descending order and the limit
<!-- bite: 5c8b642f-a293-4b58-86f6-d64e089d4d94 -->

`ORDER BY amount` sorts smallest first; `DESC` (descending) flips it. `LIMIT` keeps only the first few rows of the result, so here are the three most recent orders:

```sql
SELECT item, ordered_on FROM orders ORDER BY ordered_on DESC LIMIT 3;
```

```text
+---------------+------------+
| item          | ordered_on |
+---------------+------------+
| Sugar         | 2026-11-05 |
| Groundnut oil | 2026-11-02 |
| Sugar         | 2026-11-01 |
+---------------+------------+
```

## Worked example 1: Lagos customers, names only
<!-- bite: 8f203b21-97ac-468c-b2df-48480e76371d -->

**Formula.** Selection keeps rows matching a condition; projection then keeps the named columns.

**Knowns:** the 5 customers pictured in "What SQL is" (Ada Okafor of Lagos, Tunde Bakare of Ibadan, Chioma Eze of Lagos, Musa Bello of Kano and Ngozi Obi of Enugu). This is standard SQL, run here against a tiny SQLite dataset; every engine gives the same result for these statements.

**Want:** `SELECT name, city FROM customers WHERE city = 'Lagos'` $= ?$

## Worked example 1 continued: Lagos customers, names only
<!-- bite: ba3ed6df-82e3-4d6c-9aa6-556f6bbdc983 -->

**Put in the values:** the filter keeps **2 of the 5** customers, because only Ada Okafor and Chioma Eze have city `'Lagos'`. The projection keeps their names and cities. Before you run a query like this, that count is worth predicting: 5 rows in, 2 rows out.

![The Lagos filter result: two rows, Ada Okafor and Chioma Eze, each with city Lagos.](images/db2-01-lagos-filter.svg)

## 2. Counting and adding up
<!-- bite: 3a289f13-90db-414f-8514-61639967b0ec -->

Some questions want one number rather than a list of rows. These are **aggregate functions**: they squash many rows into one value.

```sql
SELECT COUNT(*) FROM orders;      -- how many orders?   → 8
SELECT SUM(amount) FROM orders;   -- total takings?     → 297500
```

The others you'll use most are `AVG` (average), `MIN` (smallest) and `MAX` (largest). Anything after `--` on a line is a comment, which the database ignores.

## Worked example 2: counting and adding the whole table
<!-- bite: c2553ed9-a599-4d6f-bc43-71b1b240f8a8 -->

**Formula.** An aggregate squashes many rows into one value: `COUNT(*)` counts rows, `SUM(amount)` adds the amounts.

**Knowns:** the 8 shop orders, with amounts 85000, 12000, 85000, 9500, 85000, 4500, 12000 and 4500.

**Want:** `SELECT COUNT(*), SUM(amount) FROM orders` $= ?$

## Worked example 2 continued: counting and adding the whole table
<!-- bite: e618d5f2-d6bf-4ca5-a81f-d1ceab4cc964 -->

**Put in the values:** there are **8** orders, so `COUNT(*)` is $\mathbf{8}$. The amounts add up: $85000 + 12000 + 85000 + 9500 + 85000 + 4500 + 12000 + 4500 = \mathbf{297500}$. Two aggregates, two different questions: how many rows, and how much money.

![Whole-table aggregates over the eight orders: a count of 8 orders and a sum of 297,500.](images/db2-01-whole-totals.svg)

## One answer per group: `GROUP BY`
<!-- bite: 76f9aeda-d1b1-431f-9ca5-5b93b407bd86 -->

"How much did *each* customer spend?" needs one total per customer. `GROUP BY` puts the rows into piles, one pile per value, and runs the aggregate on each pile:

```sql
SELECT customer_id, COUNT(*) AS orders, SUM(amount) AS total
FROM orders
GROUP BY customer_id;
```

```text
+-------------+--------+--------+
| customer_id | orders | total  |
+-------------+--------+--------+
| 1           | 3      | 101500 |
| 2           | 1      | 85000  |
| 3           | 3      | 99000  |
| 4           | 1      | 12000  |
+-------------+--------+--------+
```

`AS` gives a result column a name. A query can run across several lines; it ends at the semicolon.

## Worked example 3: one total per customer
<!-- bite: f421d1e2-10ea-4392-b140-fa623b77c61b -->

**Formula.** `GROUP BY` piles the rows by a column value, then runs the aggregate on each pile separately.

**Knowns:** the same 8 orders. Customer 1 placed orders 1, 2 and 8; customer 2 placed order 3; customer 3 placed orders 4, 5 and 6; customer 4 placed order 7; customer 5 placed none.

**Want:** orders and total per `customer_id` $= ?$

## Worked example 3 continued: one total per customer
<!-- bite: 5caf5817-1781-4872-9ac9-e5ea7424f9e4 -->

**Put in the values:** customer 1 totals $85000 + 12000 + 4500 = \mathbf{101500}$ over **3** orders; customer 2 totals $\mathbf{85000}$ over **1** order; customer 3 totals $9500 + 85000 + 4500 = \mathbf{99000}$ over **3** orders; customer 4 totals $\mathbf{12000}$ over **1** order. The four totals add back up to 297500, and Ngozi Obi (customer 5) has no group at all, because she has no orders. A plain `JOIN` section below shows the same thing from the customers side.

![Totals grouped by customer: customer 1 has 3 orders totalling 101,500, customer 2 has 1 totalling 85,000, customer 3 has 3 totalling 99,000, and customer 4 has 1 totalling 12,000.](images/db2-01-group-totals.svg)

## Filtering groups with `HAVING`
<!-- bite: 98a26761-8337-4cca-860e-79d8acf9b20f -->

**Filtering groups: `HAVING`.** `WHERE` filters rows *before* they're grouped. To filter the groups themselves, for example "customers who spent over ₦50,000", use `HAVING`, which runs *after* grouping:

```sql
SELECT customer_id, SUM(amount) AS total
FROM orders
GROUP BY customer_id
HAVING SUM(amount) > 50000;
```

That returns customers 1, 2 and 3.

## Check your understanding
<!-- bite: 2fdd9cae-a0b9-465e-98e1-0d048c754036 -->

Each question carries its own small table, so you can answer on paper or rebuild it in `sqlite3`. Try each one before opening the answer.

1. <!-- q: exact id="25a7dc68" answer="Chidi Eze" -->
   The `students` table:

   | id | name | state |
   |---|---|---|
   | 1 | Amaka Nwosu | Enugu |
   | 2 | Chidi Eze | Lagos |
   | 3 | Fatima Sani | Kaduna |
   | 4 | Bola Ade | Oyo |

   What does `SELECT name FROM students WHERE state = 'Lagos';` return?

   <details><summary>Answer</summary>

   One row: `Chidi Eze`. He's the only student whose state is exactly `Lagos`.

   </details>

2. <!-- q: exact id="f9c6a38f" answer="7500" accept="7,500" -->
   The `sales` table:

   | id | item | amount |
   |---|---|---|
   | 1 | Bread | 1500 |
   | 2 | Eggs | 3200 |
   | 3 | Bread | 1500 |
   | 4 | Milk | 2100 |
   | 5 | Bread | 4500 |

   What does `SELECT SUM(amount) FROM sales WHERE item = 'Bread';` return?

   <details><summary>Answer</summary>

   7500. `WHERE` keeps the three bread rows, then `SUM` adds them: 1500 + 1500 + 4500.

   </details>

3. <!-- q: mcq id="15093702" -->
   You want "customers whose orders add up to more than ₦50,000". Where does the condition `SUM(amount) > 50000` go?

   - [ ] In `WHERE`, before `GROUP BY customer_id`
   - [x] In `HAVING`, after `GROUP BY customer_id`
   - [ ] In `ORDER BY`
   - [ ] In the `SELECT` list

   <details><summary>Answer</summary>

   `HAVING`. `WHERE` filters single rows before they're grouped, so it can't see totals. `HAVING` filters whole groups after `GROUP BY` has made them. "Orders over ₦10,000" would be a `WHERE`.

   </details>

## Check your understanding: worked problems
<!-- bite: a982f0d4-50ee-4868-986a-4474e55d9c5c -->

Work each one out on paper first, then open the answer. Fresh tables, same methods as the worked examples.

1. <!-- q: exact id="a500772a" answer="3" -->
   The `students` table has 6 rows: Amaka Nwosu (Enugu), Chidi Eze (Lagos), Fatima Sani (Kaduna), Bola Ade (Lagos), Sani Musa (Oyo) and Ego Obi (Lagos). How many rows does `SELECT name FROM students WHERE state = 'Lagos';` return?

   <details><summary>Answer</summary>

   3. The filter keeps Chidi Eze, Bola Ade and Ego Obi — worked example 1's method, with 3 of 6 rows passing instead of 2 of 5.

   </details>

2. <!-- q: exact id="7a9c3bd9" answer="8000" accept="8,000" -->
   The `sales` table has 5 rows: Bread 2000, Eggs 3000, Bread 2500, Milk 1000 and Bread 3500. What does `SELECT SUM(amount) FROM sales WHERE item = 'Bread';` return?

   <details><summary>Answer</summary>

   8000. Filter first, then add: $2000 + 2500 + 3500 = \mathbf{8000}$, as in worked example 2.

   </details>

3. <!-- q: exact id="d4111804" answer="2" -->
   The `spends` table has 5 rows: customer 1 spends 40000 and 25000, customer 2 spends 30000, and customer 3 spends 20000 and 35000. How many customers spent more than 50000 in total, using `GROUP BY customer_id HAVING SUM(amount) > 50000`?

   <details><summary>Answer</summary>

   2. Customer 1 totals $40000 + 25000 = 65000$ and customer 3 totals $20000 + 35000 = 55000$, so both pass the `HAVING` filter; customer 2 totals 30000 and does not. `HAVING` filters the groups, as in worked example 3's totals.

   </details>

## Before moving on
<!-- bite: 7e9fd6c9-954b-4377-a728-acf22fddde22 -->

You can pick, sort, count and group rows from one table. **Next:** [[databases/05-your-first-sql-3|05 — Your First SQL 3: Joins and Changing Data]], which lines two tables up with `JOIN` and changes rows safely.

## Related
<!-- bite: 1cbbb46d-4b98-47e9-85e6-1bd72cd4d5c7 -->

- Previous: [[databases/03-your-first-sql-1|03 — Your First SQL 1: Setting Up and Making a Table]] — setting up a database, making the shop's tables and filling them with `INSERT`.
- [[databases/sql-reference|SQL reference]]: every part of SQL, for looking things up.
- [[databases/database-design-reference|Database design reference]]: deciding what tables and columns to make.
- [[backend/05-database-internals/index|Backend: data and persistence]]: using a database from an app's code.

## About this lesson
<!-- bite: 522e01c2-65e7-4156-a4e4-19ed317a0b10 -->

**Level:** Beginner. **Covers:** Asking questions with `SELECT`, `WHERE`, `ORDER BY` and `LIMIT`, then counting, adding up and grouping.
