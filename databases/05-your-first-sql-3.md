---
id: 673b7a26-e345-4ae6-a38d-b43b670d9fdb
---

# Your First SQL 3: Joins and Changing Data

**A join answers a question from two tables at once by matching their rows; INSERT, UPDATE and DELETE change what is stored.**

## Before you start
<!-- bite: 7938da36-8a38-4d3d-a150-022f13fa965a -->

You should have read [[databases/04-your-first-sql-2|04 — Your First SQL 2: Asking Questions, Counting and Grouping]], which covered asking questions with `SELECT`, `WHERE`, `ORDER BY` and `LIMIT`, then counting, adding up and grouping. This lesson carries straight on from it.

## What joins and data changes are
<!-- bite: 065391c3-454d-4dc5-af0b-76a58c4081be -->

Your First SQL 2 asked questions of one table at a time. How do you answer a question that needs two tables, and change data without wrecking it?

## 1. Combining two tables: `JOIN`
<!-- bite: 87da2036-d0d8-43f5-8625-aab2597b7402 -->

The result above says "customer 1", but you want names, and names live in the other table. **A `JOIN` lines up rows from two tables that belong together.** You say how they match with `ON`:

```sql
SELECT customers.name, orders.item, orders.amount
FROM orders
JOIN customers ON orders.customer_id = customers.id;
```

## Reading a join
<!-- bite: cc93dda6-befe-4121-89f3-e1f827d5d972 -->

Read it as: "for every order, find the customer whose `id` equals the order's `customer_id`, and put them side by side." When two tables both have a column called `id`, you write `table.column` so the database knows which you mean.

```text
+--------------+------------------+--------+
| name         | item             | amount |
+--------------+------------------+--------+
| Ada Okafor   | Rice (50kg)      | 85000  |
| Ada Okafor   | Groundnut oil    | 12000  |
| Tunde Bakare | Rice (50kg)      | 85000  |
| Chioma Eze   | Indomie (carton) | 9500   |
| Chioma Eze   | Rice (50kg)      | 85000  |
| Chioma Eze   | Sugar            | 4500   |
| Musa Bello   | Groundnut oil    | 12000  |
| Ada Okafor   | Sugar            | 4500   |
+--------------+------------------+--------+
```

## Looking for who is missing from the join
<!-- bite: 1128d7ac-6ced-41d6-9d6c-1a0840fe5835 -->

**Look for who's missing.** Ngozi Obi is a customer, but she isn't in the result. A plain `JOIN` only keeps rows that found a match, and she has no orders. Section 8 shows how to keep her.

## 2. Changing and deleting rows
<!-- bite: 7ab1402b-4c8b-4dc0-a309-9f19e6c6753c -->

**`UPDATE` changes rows that already exist.** Tunde moves to Abuja:

```sql
UPDATE customers SET city = 'Abuja' WHERE id = 2;
```

**`DELETE` removes rows.** Order 8 was a mistake:

```sql
DELETE FROM orders WHERE id = 8;
```

**The `WHERE` is doing all the safety work here.** Without it, `UPDATE customers SET city = 'Abuja';` moves *every* customer to Abuja, and `DELETE FROM orders;` deletes every order. The database won't ask "are you sure?". Before any `UPDATE` or `DELETE`, run a `SELECT` with the same `WHERE` and check it picks exactly the rows you mean.

## Worked example 4: who is the best customer?
<!-- bite: 2b2ad5af-a958-4d95-9c6d-b9ae3c06b149 -->

**Formula.** Join to bring names beside orders, group by customer, add up each group, sort by that total and limit to the top row.

**Knowns:** the 5 customers and 8 orders from the shop database, in standard SQL run on SQLite.

**Want:** the highest-spending customer and their total $= ?$

Build the query one step at a time, running it after each step.

**Step 1: what's each customer's total?** Join orders to customers so you have names, then group by customer:

```sql
SELECT customers.name, SUM(orders.amount) AS total
FROM orders
JOIN customers ON orders.customer_id = customers.id
GROUP BY customers.id;
```

We group by `customers.id`, not by `name`, because two different customers could share a name.

## Worked example 4 continued: who is the best customer?
<!-- bite: 4c555d72-9a1a-45f9-a46d-e4e45f74a3ec -->

**Step 2: biggest first.** Add `ORDER BY total DESC`:

```text
+--------------+--------+
| name         | total  |
+--------------+--------+
| Ada Okafor   | 101500 |
| Chioma Eze   | 99000  |
| Tunde Bakare | 85000  |
| Musa Bello   | 12000  |
+--------------+--------+
```

## Worked example 4 finished: the top customer
<!-- bite: da683639-930c-4921-b51f-0037c7d5fb6c -->

**Step 3: just the top one.** Add `LIMIT 1`:

```sql
SELECT customers.name, SUM(orders.amount) AS total
FROM orders
JOIN customers ON orders.customer_id = customers.id
GROUP BY customers.id
ORDER BY total DESC
LIMIT 1;
```

```text
+------------+--------+
| name       | total  |
+------------+--------+
| Ada Okafor | 101500 |
+------------+--------+
```

## Seeing the best customer
<!-- bite: abf5fa48-f000-44ef-9f73-eebc3981fd60 -->

![Customers ranked by total spending: Ada Okafor first with 101,500, then Chioma Eze with 99,000, Tunde Bakare with 85,000 and Musa Bello with 12,000.](images/db2-01-best-customer.svg)

That's the shape of most real queries: **join** to get everything you need side by side, **filter** the rows, **group** and add up, **sort**, and **limit**. The clauses always go in this order:

```text
SELECT … FROM … JOIN … ON … WHERE … GROUP BY … HAVING … ORDER BY … LIMIT …;
```

## Common pitfalls
<!-- bite: 5ff0a313-9588-4363-8096-cdd5d8328b51 -->

1. **`UPDATE` or `DELETE` without `WHERE`.** It changes every row. Always `SELECT` with the same `WHERE` first.
2. **Double quotes around text.** Write `'Lagos'`, not `"Lagos"`. In standard SQL, double quotes mean a column name, so `WHERE city = "Lagos"` can fail or quietly compare against a column instead.
3. **Clauses in the wrong order.** `WHERE` must come before `GROUP BY`, and `ORDER BY` near the end. The order isn't optional.
4. **Using `WHERE` to filter a total.** `WHERE SUM(amount) > 50000` is an error, because `WHERE` runs before the totals exist. Use `HAVING`.
5. **Forgetting the `ON` in a join.** Without it you get every customer paired with every order: 5 × 8 = 40 rows of nonsense.
6. **Checking for an empty value with `=`.** An empty value is called `NULL`, and `city = NULL` is never true, not even for an empty city. Write `city IS NULL`.
7. **Expecting a plain `JOIN` to keep unmatched rows.** It drops them, as Ngozi showed.

## Limits: where hand-written SQL bends
<!-- bite: 7d3ec8fc-83fa-4036-aa07-ad491f98da93 -->

- **The grammar is strict.** A real assistant forgives a sloppy question; SQL either errors or, worse, quietly answers a different question.
- **Order is not promised without `ORDER BY`.** A query with no sort may return rows in any order, whatever order you saw last time.
- **`UPDATE` and `DELETE` need their `WHERE`.** Without it, the change applies to every row, and the database will not ask if you meant that.
- **Aggregates hide the rows.** `COUNT` and `SUM` give one number per group, so check the group totals against the whole-table total when a number looks wrong.

## Check your understanding
<!-- bite: 17ca259a-69b0-446d-9176-6e8d6235e207 -->

Each question carries its own small table, so you can answer on paper or rebuild it in `sqlite3`. Try each one before opening the answer.

1. <!-- q: open id="4c5723a4" -->
   Why is `UPDATE customers SET city = 'Abuja';` dangerous?

   <details><summary>Answer</summary>

   It has no `WHERE`, so it changes every row: every customer now lives in Abuja. The database doesn't warn you. Run a `SELECT` with your intended `WHERE` first, then put the same `WHERE` on the `UPDATE`.

   </details>

2. <!-- q: mcq id="08837785" -->
   The `customers` table has Ada (id 1), Musa (id 2) and Ngozi (id 3). The `orders` table has rows for customer_id 1 and 2 only. Which query still lists Ngozi?

   - [ ] `SELECT name, item FROM customers JOIN orders ON orders.customer_id = customers.id;`
   - [x] `SELECT name, item FROM customers LEFT JOIN orders ON orders.customer_id = customers.id;`
   - [ ] Both
   - [ ] Neither

   <details><summary>Answer</summary>

   The `LEFT JOIN`. A plain `JOIN` keeps only rows that found a match in both tables, and Ngozi has no orders. A `LEFT JOIN` keeps every row from the first table, filling `item` with `NULL` where there's no match.

   </details>

## Check your understanding: worked problems
<!-- bite: dbf43984-fa01-49a1-bc6d-ae0985b3d568 -->

Work each one out on paper first, then open the answer. Fresh tables, same methods as the worked examples.

1. <!-- q: exact id="e0c62806" answer="4" -->
   The `cust` table has customers with ids 1, 2, 3 and 4. The `ord` table has rows with `customer_id` values 1, 2 and 3 only. How many rows does `SELECT cust.name, ord.id FROM cust LEFT JOIN ord ON ord.customer_id = cust.id;` return?

   <details><summary>Answer</summary>

   4 — one row per customer. Customers 1 to 3 match an order, and customer 4 matches none but is kept by the `LEFT JOIN` with a null order id, where a plain `JOIN` would return only 3 rows.

   </details>

## Practice: answer the shop owner's questions
<!-- bite: 50a9a593-6a6e-4320-ba2b-e8b2e2b90689 -->

Rebuild a fresh `shop.db`, then write one query for each question.

1. Which customers are **not** in Lagos?
2. Which orders were placed in November 2026 or later?
3. How many times was each item ordered, most popular first? If two items tie, list them alphabetically.
4. How much has each **city** spent in total, biggest first?
5. Which customers (by name) have spent more than ₦50,000?

**Done when:** every query runs without an error and matches the expected results below. Then change one thing in the data, such as adding an order for Ngozi with an `INSERT`, and predict how each answer changes before you rerun it.

<details><summary>Expected results</summary>

1. `SELECT name, city FROM customers WHERE city != 'Lagos';` gives Tunde Bakare (Ibadan), Musa Bello (Kano) and Ngozi Obi (Enugu).
2. `SELECT item, amount, ordered_on FROM orders WHERE ordered_on >= '2026-11-01';` gives Sugar (2026-11-01), Groundnut oil (2026-11-02) and Sugar (2026-11-05).
3. `SELECT item, COUNT(*) AS times_ordered FROM orders GROUP BY item ORDER BY times_ordered DESC, item;` gives Rice (50kg) 3, Groundnut oil 2, Sugar 2, Indomie (carton) 1. The `, item` is the tie-breaker: without it, SQL doesn't promise which of two equal rows comes first.
4. `SELECT customers.city, SUM(orders.amount) AS total FROM orders JOIN customers ON orders.customer_id = customers.id GROUP BY customers.city ORDER BY total DESC;` gives Lagos 200500, Ibadan 85000, Kano 12000. Enugu is missing for the same reason Ngozi was.
5. `SELECT customers.name, SUM(orders.amount) AS total FROM orders JOIN customers ON orders.customer_id = customers.id GROUP BY customers.id HAVING SUM(orders.amount) > 50000;` gives Ada Okafor 101500, Tunde Bakare 85000 and Chioma Eze 99000.

</details>

## 3. Going further
<!-- bite: ae5a7982-6556-439c-829f-d76948e283dd -->

- **Keeping unmatched rows: `LEFT JOIN`.** It keeps every row from the first table, filling the missing side with empty values. Counting orders per customer, Ngozi included:

  ```sql
  SELECT customers.name, COUNT(orders.id) AS orders
  FROM customers
  LEFT JOIN orders ON orders.customer_id = customers.id
  GROUP BY customers.id;
  ```

  Ngozi now appears with `0`. `COUNT(orders.id)` counts only rows where an order exists, which is why her count is 0 rather than 1.
- **Other databases.** PostgreSQL and MySQL use the same SQL for everything in this lesson. They differ in setup (they run as a server you connect to) and in more advanced features.
- **More SQL:** subqueries, window functions and the rest are in the [[databases/sql-reference|SQL reference]].

## Before moving on
<!-- bite: 37f6f22a-a640-46d8-9934-93949d0503a9 -->

You're ready for the next note when you can, without looking:
- create a table and insert rows into it;
- write a query that joins two tables, filters, groups, sorts and limits;
- explain why an `UPDATE` without `WHERE` is dangerous, and what to do first.

**Recap:** a database holds tables of rows and columns. `SELECT … FROM` asks, `WHERE` filters rows, `ORDER BY` sorts, `LIMIT` trims, `COUNT` and `SUM` total things up, `GROUP BY` totals per group, `HAVING` filters groups, and `JOIN … ON` lines up related rows from two tables. `INSERT`, `UPDATE` and `DELETE` change data, and the last two always need a `WHERE`.

**Next:** [[databases/06-the-relational-model-1|The Relational Model]]. You've written tables and queries; it explains the idea behind them: why data sits in tables, and why you say *what* you want and let the database work out *how*.

## Related
<!-- bite: 3a9d3317-d7b7-4860-82ef-f07760198eaa -->

- Previous: [[databases/04-your-first-sql-2|04 — Your First SQL 2: Asking Questions, Counting and Grouping]] — asking questions with `SELECT`, `WHERE`, `ORDER BY` and `LIMIT`, then counting, adding up and grouping.
- [[databases/sql-reference|SQL reference]]: every part of SQL, for looking things up.
- [[databases/database-design-reference|Database design reference]]: deciding what tables and columns to make.
- [[backend/05-database-internals/index|Backend: data and persistence]]: using a database from an app's code.

## About this lesson
<!-- bite: fcbe9edc-b591-4d42-a652-01a3c0fdeaab -->

**Level:** Beginner. **Covers:** Combining two tables with `JOIN`, changing and deleting rows safely, and answering the shop owner's questions.
