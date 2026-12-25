---
id: 642e6f4d-1d61-4a63-a100-ddb6c25cae59
---

# Querying

**Querying in PostgreSQL is asking the server questions in SQL and getting tables back, with two workhorses beyond the basics: the common table expression, a named step you define and then query, and the window function, which computes across rows while keeping those rows.**

## Before you start
<!-- bite: ba6877f0-82d8-4c83-80af-b9787bf716e3 -->

You need:

- the seeded four tables from [[databases/engines/postgresql/02-modelling-the-data|02 — Modelling the Data]]: five customers, six dishes, eight orders with one cancelled, seven payments;
- the SQL basics from the theory counterpart [[databases/03-your-first-sql-1|03 — Your First SQL 1: Setting Up and Making a Table]]: `SELECT`, `WHERE`, `GROUP BY`, `JOIN`. This lesson teaches the PostgreSQL-shaped next layer: named subqueries (CTEs), window functions, and timestamptz handling.

**After this lesson you will be able to:**
1. write the evening report: takings excluding cancelled orders, per customer including customers with none;
2. build a CTE, which is a named temporary step inside one query, and read a query top to bottom;
3. run window functions for a running total, a rank with ties, and the gap since a customer's previous order;
4. set the display timezone honestly, so `timestamptz` values read as Lagos evenings instead of server-clock mornings.

**How to study it:** predict each total before running it. Every answer here is small enough to check by hand from the eight seeded orders.

## What querying in PostgreSQL is
<!-- bite: a85bdce7-82b6-44ff-a6fb-6d3a161b3a57 -->

PostgreSQL answers evening questions with CTEs and window functions, so how do you total a day, rank dishes, and keep a running takings line without a loop? The databases subject teaches why you say what you want and let the engine choose how; this lesson is the PostgreSQL dialect for saying it: `WITH` blocks for steps, `OVER` clauses for windows, and `AT TIME ZONE` for honest local times.

## Think of it like this
<!-- bite: 8ffc5e15-7fb6-4cee-a40e-87eb55071bfb -->

Think of the evening report as Mama reading the day's notebook at close. First she crosses out the cancelled order. Then she totals what remains, per customer, per dish, and keeps a running line of takings as the evening goes. A window function is that running line: not one number for the whole day, but the day so far, written beside each order.

**Where the picture stops working.** Mama reads in the order pages were written. SQL rows have no natural order: without an explicit `ORDER BY` inside the window, a running total accumulates in whatever order the server happened to read. The window's ordering clause is not decoration.

## Where we stopped
<!-- bite: 2ed231b7-22c5-4e9e-b75c-1c78d3a64038 -->

[[databases/engines/postgresql/02-modelling-the-data|Lesson 02]] ended with four seeded tables and three kinds of refusal learned. One order, Musa Bello's, is cancelled, and Ngozi Obi has no orders at all yet. Both facts will show up in this lesson's answers on purpose: the report must exclude the cancelled money and still list the customers who spent nothing.

## Terms used in this lesson
<!-- bite: dfbcaa69-2b84-4a98-8e37-eeff86575eea -->

1. **CTE**: This stands for common table expression. It is a named subquery defined with `WITH name AS (...)` and then queried like a table inside the same statement. It turns a nested query into readable steps.
2. **Window function**: This is a function that computes over a window, a set of rows related to the current row, and returns one value per row without collapsing the rows. `SUM(x) OVER (...)` is the running form.
3. **Aggregate**: This is a function that collapses many rows into one value, such as `SUM` with `GROUP BY`. A windowed `SUM` keeps the rows; a grouped `SUM` replaces them with one row per group.
4. **Partition**: This is the window's grouping: rows are split into piles named by the `PARTITION BY` clause, and the window restarts in each pile. With no partition, the whole result is one pile.
5. **Frame**: This is which rows inside the partition the current row's window includes. The default frame for an ordered window runs from the partition start to the current row, which is what makes a running total.

## 1. Set the clock honestly first
<!-- bite: 2a4fbaca-8d11-4311-92ed-2f83d16bedc9 -->

`created_at` is `timestamptz`, so the server stores the true moment and displays it in the session's timezone. The scratch container's session timezone was UTC, which printed the seeded 12:05 Lagos order as 11:05. Set yours before querying:

```sql
SET TIME ZONE 'Africa/Lagos';
```

now the same order reads 12:05, and `(created_at AT TIME ZONE 'Africa/Lagos')::date` is the Lagos calendar day. An evening report written in UTC but read as Lagos time silently moves the late orders across midnight. Timezone is not a cosmetic setting in reports.

## 2. The evening report, step by step
<!-- bite: 3c91b8cc-d7bc-486a-8f41-19cb1e85babb -->

Takings exclude the cancelled order. On the seeded data that is 7 of 8 orders totalling 21900, against 23400 including the cancellation. Per status, scratch answered: cancelled 1 order and 1500, collected 3 and 6800, pending 2 and 8500, ready 2 and 6600.

Per customer, the question "including customers with no live orders" forces a `LEFT JOIN`, with the cancellation filter placed in the join condition, not in `WHERE`:

```sql
SELECT c.name, COUNT(o.id) AS orders, COALESCE(SUM(o.total_naira), 0) AS total
FROM customers c
LEFT JOIN orders o
  ON o.customer_id = c.id AND o.status <> 'cancelled'
GROUP BY c.id, c.name
ORDER BY total DESC, c.name;
```

`COUNT(o.id)` counts only real orders, so a customer with none gets 0 instead of the 1 that `COUNT(*)` would produce over the null-filled row. `COALESCE` turns the empty sum into 0 for printing.

## 3. CTEs: name the step, then use it
<!-- bite: 28de9e29-87a4-4590-89d1-a7008fdf9698 -->

A CTE names an intermediate step. This one first takes the Lagos day and fulfilment per order, then totals:

```sql
WITH day AS (
  SELECT (created_at AT TIME ZONE 'Africa/Lagos')::date AS day,
         fulfilment, total_naira, status
  FROM orders
)
SELECT day, fulfilment, COUNT(*) AS n, SUM(total_naira) AS total
FROM day
WHERE status <> 'cancelled'
GROUP BY day, fulfilment
ORDER BY day, fulfilment;
```

Scratch answered two rows for 2026-12-10: delivery 4 orders and 15100, pickup 3 orders and 6800. The CTE is not faster or slower by magic; it is the same query with the steps named, which is why the backend canon reaches for it in reports.

## 4. Windows: running totals, ranks, gaps
<!-- bite: 8ec265f6-c479-4275-b34a-d9640d517ce9 -->

A window keeps every row and adds a column computed beside it:

```sql
SELECT id, total_naira,
       SUM(total_naira) OVER (ORDER BY created_at, id) AS running_total
FROM orders
WHERE status <> 'cancelled'
ORDER BY created_at, id;
```

`RANK()` ranks with ties sharing a rank and the next rank skipping. `LAG()` reads the previous row inside the partition, which answers "how long since this customer's last order". A named window with `WINDOW w AS (...)` avoids writing the same partition twice.

## Worked example 1: evening takings without the cancellation
<!-- bite: 473044a0-7c5a-4f40-9532-c016ad62f633 -->

**Formula.** Filter first, then aggregate: takings $= \sum \text{total\_naira}$ over orders where $\text{status} \neq 'cancelled'$.

**Knowns:** eight orders totalling 23400, of which order 6 is cancelled at 1500. The other seven totals are 3000, 2000, 4500, 3600, 1200, 4000 and 3600.

**Want:** the filtered sum $= ?$

## Worked example 1 continued: evening takings without the cancellation
<!-- bite: 8f6fc364-cf8d-48f0-abea-5782501af0e7 -->

**Put in the values**, one addition at a time:

- $3000 + 2000 = 5000$
- $5000 + 4500 = 9500$
- $9500 + 3600 = 13100$
- $13100 + 1200 = 14300$
- $14300 + 4000 = 18300$
- $18300 + 3600 = \mathbf{21900}$

Seven orders remain, and the scratch query `SELECT COUNT(*), SUM(total_naira) FROM orders WHERE status <> 'cancelled'` answered 7 and 21900. Cross-check by the other road: $23400 - 1500 = 21900$. Two roads, one number.

![Evening takings after removing the one cancelled order: 7 orders totalling 21900 naira.](images/pg-03-evening-total.svg)

## Worked example 2: per customer, including the zeros
<!-- bite: 4f9236f9-dc99-429e-ac5e-6cbde9e78b15 -->

**Formula.** Left join customers to live orders, group by customer, count real order ids, sum with a zero fallback: $\text{total}_c = \sum$ of customer $c$'s non-cancelled order totals.

**Knowns:** live orders by customer: Ada (1) orders 1, 2 and 8; Tunde (2) order 3; Chioma (3) orders 4, 5 and 7; Musa (4) only the cancelled order 6; Ngozi (5) none.

**Want:** orders and total per customer, biggest first $= ?$

## Worked example 2 continued: per customer, including the zeros
<!-- bite: 1e7a4528-ea88-4e9c-b3e3-8d02188dc23d -->

**Put in the values:**

- Chioma: $3600 + 1200 = 4800$, then $4800 + 4000 = \mathbf{8800}$ over 3 orders.
- Ada: $3000 + 2000 = 5000$, then $5000 + 3600 = \mathbf{8600}$ over 3 orders.
- Tunde: $\mathbf{4500}$ over 1 order.
- Musa: his only order is cancelled, excluded in the join, so **0** orders and **0**.
- Ngozi: no orders at all, so **0** and **0**.

The scratch query returned exactly that order: Chioma Eze 8800, Ada Okafor 8600, Tunde Bakare 4500, Musa Bello 0, Ngozi Obi 0. The five totals add back to $8800 + 8600 + 4500 = 21900$, matching worked example 1. A plain inner join would have hidden Musa and Ngozi entirely.

![Takings per customer with cancelled orders excluded: Chioma leads, and two customers correctly show zero.](images/pg-03-per-customer.svg)

## Worked example 3: the running takings line
<!-- bite: 954874be-8d0e-4f3d-a2b2-260fcefccc42 -->

**Formula.** A windowed sum over rows ordered by time: $\text{running}_k = \sum_{i \le k} \text{total}_i$, where the sum runs from the first live order to the current row.

**Knowns:** live orders in time order with totals 3000, 2000, 4500, 3600, 1200, 4000, 3600.

**Want:** the running value beside orders 1, 3, 5 and 8 $= ?$

## Worked example 3 continued: the running takings line
<!-- bite: 17574c9d-2408-44f2-b8b6-4956dd9afcf4 -->

**Put in the values**, building the line beside each row:

- Beside order 1: $3000$.
- Beside order 2: $3000 + 2000 = 5000$.
- Beside order 3: $5000 + 4500 = 9500$.
- Beside order 4: $9500 + 3600 = 13100$.
- Beside order 5: $13100 + 1200 = 14300$.
- Beside order 7: $14300 + 4000 = 18300$.
- Beside order 8: $18300 + 3600 = \mathbf{21900}$.

Scratch printed the same seven running values, ending where the plain aggregate ended. That agreement is a feature: the last window value must equal the whole-table sum over the same filter, and when it does not, one of the two queries filtered differently.

![The running total of takings through the evening, from 3000 at the first order to 21900 at the last.](images/pg-03-running-total.svg)

## Worked example 4: ranking dishes, with a tie
<!-- bite: 38711bfa-969f-4128-8f64-7978e06d0102 -->

**Formula.** Group takings per dish, then rank: $\text{rank} = 1 +$ the number of dishes with strictly greater takings. `RANK()` computes exactly this.

**Knowns:** live takings per dish: Jollof rice 7500, Suya platter 6000, Fried rice 3600, Moi moi 3600, Beans and plantain 1200.

**Want:** each dish's rank $= ?$

## Worked example 4 continued: ranking dishes, with a tie
<!-- bite: d711e38c-db82-4f1e-a62e-fc331bebabd3 -->

**Put in the values:**

- Jollof rice: $0$ dishes greater, so rank $1 + 0 = \mathbf{1}$.
- Suya platter: $1$ greater, so rank $1 + 1 = \mathbf{2}$.
- Fried rice: $2$ greater, so rank $1 + 2 = \mathbf{3}$.
- Moi moi: $2$ greater, so rank $1 + 2 = \mathbf{3}$.
- Beans and plantain: $4$ greater, so rank $1 + 4 = \mathbf{5}$.

Scratch answered ranks 1, 2, 3, 3, 5 with `LAG` beside them showing the previous takings each time. Rank 4 does not exist: the tie at rank 3 consumes it. `DENSE_RANK()` would have answered 1, 2, 3, 3, 4 instead; choosing between them is choosing whether the skipped number carries information, and here the skip correctly says two dishes shared third place.

![Takings per dish showing the tie at 3600: two dishes share rank 3, and the next rank is 5.](images/pg-03-dish-ranks.svg)

## Common pitfalls
<!-- bite: ff6a138c-bff1-47a2-8651-8bfa3b66a803 -->

1. **Filtering cancelled orders in `WHERE` after a left join.** It turns the left join back into an inner join and erases Musa and Ngozi. The filter belongs in the `ON` clause for this question.
2. **Forgetting `ORDER BY` inside the window.** A running total without its ordering accumulates in read order, which SQL does not promise.
3. **Counting with `COUNT(*)` over a left join.** The null-filled row for an orderless customer counts as 1. `COUNT(o.id)` counts only real orders.
4. **Reporting in the server's timezone.** The scratch server displayed Lagos noon as 11:05 UTC. Set the session zone and use `AT TIME ZONE` for the report day.
5. **Expecting `RANK()` to be sequential.** Ties share a rank and the next rank skips. If you need 1, 2, 3, 4, 5 with an arbitrary tiebreak, add the tiebreak to the window order and use `ROW_NUMBER()`.
6. **Writing the steps as nested subqueries with no names.** PostgreSQL will run it, but the next reader will not. A `WITH` step costs nothing and names the intent.

## Limits: where hand-written querying bends
<!-- bite: 2476260b-f6e6-4992-892e-fb1dac9b59d3 -->

- **Windows compute over what the query already filtered.** A running total of live orders is not a running total of all orders with cancelled ones marked; say which you mean in the filter.
- **A CTE is a step, not a materialised table by default.** PostgreSQL 12 and later may inline a CTE, so do not rely on a CTE being computed once for side effects; a CTE here is pure reading.
- **Order without a complete tiebreak is still partial.** `ORDER BY created_at` alone leaves equal timestamps unordered; the lesson adds `id` as the tiebreak.
- **Reports are only as honest as their filters.** Every total in this lesson states its cancelled-order treatment in the query itself, where a reader can audit it.

## Check your understanding
<!-- bite: 3bcd108f-1726-4479-af15-a4b3b2339a54 -->

Try each one before you open the answer. Use the seeded eight orders unless a question says otherwise.

1. <!-- q: exact id="f6af46db" answer="21900" accept="21,900" -->
   What does `SELECT SUM(total_naira) FROM orders WHERE status <> 'cancelled'` return on the seeded data?

   <details><summary>Answer</summary>

   21900. Seven live orders, summed step by step in worked example 1.
   </details>

2. <!-- q: mcq id="e7942332" -->
   A left join lists every customer, but a `WHERE o.status <> 'cancelled'` deletes Ngozi Obi again. Why, and where does the filter belong?

   - [ ] Left joins cannot be filtered; use a union
   - [x] `WHERE` runs after the join and drops her null-filled row; the condition belongs in the `ON` clause
   - [ ] `COUNT` is the problem, not `WHERE`
   - [ ] The status check from [[databases/engines/postgresql/02-modelling-the-data|lesson 02]] blocks it

   <details><summary>Answer</summary>

   `WHERE` filters joined rows, and her joined row has a null status that fails the test. In the `ON` clause the row survives with no matched order, which is the behaviour worked example 2 needed.
   </details>

3. <!-- q: open id="2fe7b7e5" -->
   What does the final running-total value of a windowed sum over live orders have to equal, and why is that a useful check?

   <details><summary>Answer</summary>

   Model answer: the plain `SUM` over the same filter, 21900 here. The last window row has accumulated every row in the partition, so disagreement means the two queries filtered or ordered differently.
   </details>

4. <!-- q: exact id="2e1a1990" answer="5" -->
   In the dish ranking from worked example 4, what rank does Beans and plantain (1200) receive from `RANK()`?

   <details><summary>Answer</summary>

   5. Four dishes have strictly greater takings, and the tie at rank 3 skips rank 4.
   </details>

5. <!-- q: open id="ad9fa080" -->
   Why does the running-total window order by `created_at, id` instead of `created_at` alone?

   <details><summary>Answer</summary>

   Model answer: equal timestamps need a deterministic tiebreak. `id` makes the accumulation order the same on every run, so the running line is reproducible.
   </details>

## Check your understanding: worked problems
<!-- bite: c982f558-49bf-4c20-a899-4a6a3c551c1c -->

Fresh evenings, same methods. Write each answer as SQL where asked.

1. <!-- q: open id="50550d60" -->
   Write the query for takings per fulfilment on the seeded day, excluding cancelled orders, using a CTE named `day`.

   <details><summary>Answer</summary>

   Model answer: `WITH day AS (SELECT fulfilment, total_naira, status FROM orders) SELECT fulfilment, COUNT(*) AS n, SUM(total_naira) AS total FROM day WHERE status <> 'cancelled' GROUP BY fulfilment ORDER BY fulfilment;` It returns delivery 4 and 15100, pickup 3 and 6800.
   </details>

2. <!-- q: exact id="13d94615" answer="8800" accept="8,800" -->
   A customer placed live orders of 3000, 2000 and 3800. What is their total, in the shape of worked example 2?

   <details><summary>Answer</summary>

   8800: first add $3000 + 2000 = 5000$, then $5000 + 3800 = 8800$.
   </details>

3. <!-- q: exact id="e02b5ae6" answer="15100" accept="15,100" -->
   Live delivery orders on the seeded day total 3000, 4500, 3600 and 4000. What is their sum by the subtraction check against worked example 1's 21900 and pickup 6800?

   <details><summary>Answer</summary>

   15100 directly, and by subtraction $21900 - 6800 = 15100$, agreeing with the CTE result in section 3.
   </details>

4. <!-- q: open id="2329ed67" -->
   Write the window expression that gives, for each order, the time since the same customer's previous order.

   <details><summary>Answer</summary>

   Model answer: `created_at - LAG(created_at) OVER (PARTITION BY customer_id ORDER BY created_at, id)`. On the seeded data Ada's gaps are 0:15 to her second order and 6:20 to her third, as scratch printed.
   </details>

## Practice: the evening report
<!-- bite: e6664e10-365a-4a1c-8cc9-594df3a97ffa -->

1. Set the timezone to Africa/Lagos and confirm order 1 displays at 12:05.
2. Write the per-customer report with the left join, and check the five totals add to 21900.
3. Write the running-total window and confirm its last value matches your plain sum.
4. Rank the dishes and explain, in one sentence, why rank 4 is absent.

**Done when** your report shows Chioma Eze 8800 first, Ngozi Obi present with 0, the running line ending at 21900, and dish ranks 1, 2, 3, 3, 5.

## Before moving on
<!-- bite: 07aab267-4981-4ef2-a121-7de81175063f -->

You are ready for the next note when you can, without looking:

- write the live-orders filter in the right clause for left joins;
- name steps with a CTE and windows with `PARTITION BY` and `ORDER BY`;
- explain a tie in `RANK()` and a timezone in a report.

**Recap:** filter cancelled orders where the join shape needs them, group for totals, window for running values and ranks, and always say which clock a report uses. The seeded answers, 21900 total and the 1, 2, 3, 3, 5 ranks, are your regression test for every later lesson's queries.

**Previous:** [[databases/engines/postgresql/02-modelling-the-data|02 — Modelling the Data]].

**Next:** [[databases/engines/postgresql/04-indexes|04 — Indexes]]. The same questions move to a 50,000-order copy, and `EXPLAIN ANALYZE` shows what each question actually costs.

## Related
<!-- bite: ac1fa703-32dc-46b8-af1c-b359b3bdc1a2 -->

- Theory counterpart: [[databases/03-your-first-sql-1|03 — Your First SQL 1: Setting Up and Making a Table]], and for how the server chooses a plan, [[databases/17-the-query-pipeline-1|17 — The Query Pipeline 1: Parse, Bind and Rewrite]].
- Lookup: [[databases/sql-reference|SQL reference]] for window functions and CTE syntax.
- Previous lesson: [[databases/engines/postgresql/02-modelling-the-data|02 — Modelling the Data]].

## About this lesson
<!-- bite: 8b2c976f-7af4-4550-9851-22f9098ab3d6 -->

**Level:** Beginner to intermediate. Part of the PostgreSQL subject. Covers session timezones and `AT TIME ZONE`, left joins with the filter in the `ON` clause, CTEs, and the window functions `SUM() OVER`, `RANK()`, `LAG()` with partitions and ordering. Every number was reproduced on scratch PostgreSQL 16.14 against the seeded dataset: 21900 live takings, per-customer totals 8800, 8600, 4500, 0, 0, the running line ending at 21900, dish ranks 1, 2, 3, 3, 5, and Ada's gaps of 15 minutes and 6 hours 20 minutes. Lesson commands pin `postgres:17`; display times in your session will read in your chosen zone.
