---
id: d90bddd0-b426-4f23-bc4a-480f72585e31
---

# Querying

**Querying in SQLite is asking the file questions in SQL and getting tables back, with the same workhorses beyond the basics as other engines: the common table expression, a named step you define and then query, and the window function, which computes across rows while keeping those rows.**

## Before you start
<!-- bite: 526c3ba5-8532-4eea-8885-2ff8b05a0885 -->

You need:

- the seeded five tables from [[databases/engines/sqlite/02-modelling-the-data|02 — Modelling the Data]]: five customers, six dishes, ten tag rows, eight orders with one cancelled, seven payments;
- the SQL basics from the theory counterpart [[databases/03-your-first-sql-1|03 — Your First SQL 1: Setting Up and Making a Table]]: `SELECT`, `WHERE`, `GROUP BY`, `JOIN`. This lesson teaches the SQLite-shaped next layer: UTC text times shifted to Lagos, named steps (CTEs), window functions, and reading JSON text and a tags table.

**After this lesson you will be able to:**
1. write the evening report: takings excluding cancelled orders, per customer including customers with none;
2. convert stored UTC text to a Lagos calendar day with an explicit one-hour shift;
3. build a CTE, which is a named temporary step inside one query, and read a query top to bottom;
4. run window functions for a running total, a rank with ties, and the gap since a customer's previous order.

**How to study it:** predict each total before running it. The shell forms below are labelled where they belong to the `sqlite3` shell, which was absent on the author's machine; every SQL answer was run through Python's `sqlite3` connection instead: open the file, `execute` the query, print the rows. Every answer here is small enough to check by hand from the eight seeded orders.

## What querying in SQLite is
<!-- bite: 10e8ee73-16c6-4261-939f-b7d5a055427d -->

SQLite questions run through a shell or a Python connection, so how do you total a Lagos day stored as UTC text, rank dishes with a tie, and keep a running takings line without a loop? The differences are in the furniture. Times are the UTC text strings [[databases/engines/sqlite/02-modelling-the-data|lesson 02]] stored, so a Lagos report shifts them by one hour explicitly instead of trusting a timezone-aware type. Tags are rows in a table you join, not array elements you contain. Nutrition and preferences are JSON text you open with `json_extract`. And the shell, where present, only dresses the rows up: `.mode column` and `.headers on` change printing, never answers.

## Think of it like this
<!-- bite: 94139032-3258-4649-8557-4763097de5d4 -->

Think of the evening report as Mama reading the day's notebook at close. First she crosses out the cancelled order. Then she totals what remains, per customer, per dish, and keeps a running line of takings as the evening goes. A window function is that running line: not one number for the whole day, but the day so far, written beside each order.

**Where the picture stops working.** Mama reads in the order pages were written, and in the timezone the shop keeps. SQL rows have no natural order, and stored times here are UTC text: without an explicit shift the day boundary is the UTC midnight nobody in Lagos works to, and without an explicit `ORDER BY` inside the window a running total accumulates in whatever order the engine happened to read. Both clauses are load-bearing, not decoration.

## Where we stopped
<!-- bite: 76f08cda-4490-4ba3-a91d-5ca4171524d7 -->

[[databases/engines/sqlite/02-modelling-the-data|Lesson 02]] ended with five seeded tables, foreign keys switched on per connection, and three kinds of refusal learned. One order, Musa Bello's, is cancelled, and Ngozi Obi has no orders at all yet. Both facts will show up in this lesson's answers on purpose: the report must exclude the cancelled money and still list the customers who spent nothing. Stored times run from 11:05 to 17:40 UTC, which is 12:05 to 18:40 in Lagos, all on 2026-12-10.

## Terms used in this lesson
<!-- bite: 24bf2d06-89f9-4efe-aed4-0989254bbd55 -->

1. **CTE**: This stands for common table expression. It is a named subquery defined with `WITH name AS (...)` and then queried like a table inside the same statement. It turns a nested query into readable steps.
2. **Window function**: This is a function that computes over a window, a set of rows related to the current row, and returns one value per row without collapsing the rows. `SUM(x) OVER (...)` is the running form.
3. **Aggregate**: This is a function that collapses many rows into one value, such as `SUM` with `GROUP BY`. A windowed `SUM` keeps the rows; a grouped `SUM` replaces them with one row per group.
4. **Partition**: This is the window's grouping: rows are split into piles named by the `PARTITION BY` clause, and the window computes separately in each pile. With no partition, the whole result is one pile.
5. **Frame**: This is which rows inside the partition the current row's window includes. The default frame for an ordered window runs from the partition start to the current row, which is what makes a running total.
6. **Shift**: This is the explicit correction applied to stored UTC text for reporting, written `datetime(created_at, '+1 hour')` for Lagos. There is no session timezone to set; the shift lives in the query, where a reader can audit it.

## 1. Set the clock honestly first
<!-- bite: db52dada-f83d-45bd-9e14-67b3041ab7e2 -->

Stored times are text like `2026-12-10T11:05:00Z`. SQLite's date functions parse that format directly:

```sql
SELECT date(datetime(created_at, '+1 hour')) FROM orders;
```

The modifier `'+1 hour'` shifts the UTC moment to Lagos wall time before `date(...)` takes the calendar day. An evening report that groups by the stored day but reads the total as a Lagos day silently moves any late order across midnight: a probe at 23:30 UTC on scratch landed on 2026-12-11 Lagos after the shift. Gaps between two stored times come from `julianday`, which reads a time as a day count: multiply a difference by 1440 to get minutes. Ada's gaps on scratch were 15 minutes to her second order and 380 minutes (6 hours 20) to her third, computed in section 3's window query.

In the shell (labelled, not run here) `.mode column` prints aligned columns; through Python you print rows yourself. Either way the shift is in the SQL.

## 2. The evening report, step by step
<!-- bite: efd74dbe-44cf-4208-bd6a-28321da57660 -->

Takings exclude the cancelled order. On the seeded data that is 7 of 8 orders totalling 21900, against 23400 including the cancellation. Per status, scratch answered: cancelled 1 order and 1500, collected 3 and 6800, pending 2 and 8500, ready 2 and 6600. The payments table agrees from the money side: paid 5 payments totalling 13400 and pending 2 totalling 8500, which sum back to the same 21900.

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

## 3. CTEs, windows, tags and JSON text
<!-- bite: ef5a86f2-dc7f-44f0-8274-9fb78ba3e386 -->

A CTE names an intermediate step. This one first takes the Lagos day and fulfilment per order, then totals:

```sql
WITH day AS (
  SELECT date(datetime(created_at, '+1 hour')) AS day,
         fulfilment, total_naira, status
  FROM orders
)
SELECT day, fulfilment, COUNT(*) AS n, SUM(total_naira) AS total
FROM day
WHERE status <> 'cancelled'
GROUP BY day, fulfilment
ORDER BY day, fulfilment;
```

Scratch answered two rows for 2026-12-10: delivery 4 orders and 15100, pickup 3 orders and 6800. The CTE is not faster or slower by magic; it is the same query with the steps named.

A window keeps every row and adds a column computed beside it:

```sql
SELECT id, total_naira,
       SUM(total_naira) OVER (ORDER BY created_at, id) AS running_total
FROM orders
WHERE status <> 'cancelled'
ORDER BY created_at, id;
```

`RANK()` ranks with ties sharing a rank and the next rank skipping: on scratch, dish takings ranked Jollof rice 7500 at rank 1, Suya platter 6000 at rank 2, Fried rice and Moi moi tied at 3600 sharing rank 3, and Beans and plantain 1200 at rank 5. `LAG()` reads the previous row inside the partition; with times stored as text, the gap arithmetic is `julianday` differences times 1440, rounded to whole minutes.

Tags and nutrition answer without any array or containment operator, because [[databases/engines/sqlite/02-modelling-the-data|lesson 02]] modelled them as a table and as JSON text:

```sql
SELECT d.name FROM dishes d
JOIN dish_tags t ON t.dish_id = d.id
WHERE t.tag = 'rice' ORDER BY d.id;

SELECT name, json_extract(nutrition, '$.protein_g') AS protein_g
FROM dishes
WHERE json_extract(nutrition, '$.kcal') > 600 ORDER BY id;

SELECT name FROM customers
WHERE json_extract(preferences, '$.spice') = 'hot' ORDER BY id;
```

Scratch answered: rice-tagged Jollof rice and Fried rice (2 of 6); kcal over 600 keeping 3 dishes (protein 18, 22, 31); hot preferences Ada Okafor and Ngozi Obi (2 of 5). `json_extract` returns numbers for numeric JSON values, so the kcal comparison is arithmetic, no cast to remember. Distinct vegan-or-rice dishes numbered 4, needing `COUNT(DISTINCT dish_id)`.

## Worked example 1: evening takings without the cancellation
<!-- bite: 630efd3f-94a6-43c9-af2a-d29cf11b5c9b -->

**Formula.** Filter first, then aggregate: takings $= \sum \text{total\_naira}$ over orders where $\text{status} \neq \text{'cancelled'}$.

**Knowns:** eight orders totalling 23400, of which order 6 is cancelled at 1500. The other seven totals are 3000, 2000, 4500, 3600, 1200, 4000 and 3600.

**Want:** the filtered sum $= ?$

## Worked example 1 continued: evening takings without the cancellation
<!-- bite: 0fb85b55-a3dc-4a7e-bd8d-2ec33a3d76cb -->

**Put in the values**, one addition at a time:

- $3000 + 2000 = 5000$
- $5000 + 4500 = 9500$
- $9500 + 3600 = 13100$
- $13100 + 1200 = 14300$
- $14300 + 4000 = 18300$
- $18300 + 3600 = \mathbf{21900}$

Seven orders remain, and the scratch query `SELECT COUNT(*), SUM(total_naira) FROM orders WHERE status <> 'cancelled'` answered 7 and 21900. Cross-check by the other road: $23400 - 1500 = 21900$. Two roads, one number.

![Evening takings after removing the one cancelled order: 7 orders totalling 21900 naira.](images/sq-03-evening-total.svg)

## Worked example 2: per customer, including the zeros
<!-- bite: 29855014-f07a-49ac-85c5-7533885fd68c -->

**Formula.** Left join customers to live orders, group by customer, count real order ids, sum with a zero fallback: $\text{total}_c = \sum$ of customer $c$'s non-cancelled order totals.

**Knowns:** live orders by customer: Ada (1) orders 1, 2 and 8; Tunde (2) order 3; Chioma (3) orders 4, 5 and 7; Musa (4) only the cancelled order 6; Ngozi (5) none.

**Want:** orders and total per customer, biggest first $= ?$

## Worked example 2 continued: per customer, including the zeros
<!-- bite: c6be9b65-5e1d-47c5-8bd8-0a3674c78b9f -->

**Put in the values:**

- Chioma: $3600 + 1200 = 4800$, then $4800 + 4000 = \mathbf{8800}$ over 3 orders.
- Ada: $3000 + 2000 = 5000$, then $5000 + 3600 = \mathbf{8600}$ over 3 orders.
- Tunde: $\mathbf{4500}$ over 1 order.
- Musa: his only order is cancelled, excluded in the join, so **0** orders and **0**.
- Ngozi: no orders at all, so **0** and **0**.

The scratch query returned exactly that order: Chioma Eze 8800, Ada Okafor 8600, Tunde Bakare 4500, Musa Bello 0, Ngozi Obi 0. The five totals add back to $8800 + 8600 + 4500 = 21900$, matching worked example 1. A plain inner join would have hidden Musa and Ngozi entirely.

![Takings per customer with cancelled orders excluded: Chioma leads, and two customers correctly show zero.](images/sq-03-per-customer.svg)

## Worked example 3: the running takings line
<!-- bite: 694abdcb-1e4b-46b4-b012-708124562c07 -->

**Formula.** A windowed sum over rows ordered by time: $\text{running}_k = \sum_{i \le k} \text{total}_i$, where the sum runs from the first live order to the current row.

**Knowns:** live orders in time order with totals 3000, 2000, 4500, 3600, 1200, 4000, 3600.

**Want:** the running value beside orders 1, 3, 5 and 8 $= ?$

## Worked example 3 continued: the running takings line
<!-- bite: 4f6ba9a1-bede-472d-af37-b6402479e22b -->

**Put in the values**, building the line beside each row:

- Beside order 1: $3000$.
- Beside order 2: $3000 + 2000 = 5000$.
- Beside order 3: $5000 + 4500 = 9500$.
- Beside order 4: $9500 + 3600 = 13100$.
- Beside order 5: $13100 + 1200 = 14300$.
- Beside order 7: $14300 + 4000 = 18300$.
- Beside order 8: $18300 + 3600 = \mathbf{21900}$.

Scratch printed the same seven running values, ending where the plain aggregate ended. That agreement is a feature: the last window value must equal the whole-table sum over the same filter, and when it does not, one of the two queries filtered differently.

![The running total of takings through the evening, from 3000 at the first order to 21900 at the last.](images/sq-03-running-total.svg)

## Worked example 4: one Lagos day, read off UTC text
<!-- bite: 6905cd25-6835-4b3e-9f70-926cbe369c96 -->

**Formula.** Shift, then take the day: $\text{lagos\_day} = \text{date}(\text{datetime}(\text{created\_at}, \text{'+1 hour'}))$, applied per order before grouping.

**Knowns:** stored times are UTC text from `2026-12-10T11:05:00Z` to `2026-12-10T17:40:00Z`. Lagos keeps UTC plus one hour all year in this subject's convention.

**Want:** how many distinct Lagos days the eight orders occupy, and where a 23:30 UTC probe lands $= ?$

## Worked example 4 continued: one Lagos day, read off UTC text
<!-- bite: fdf237b2-05f2-4599-8fdc-0f525c3b6971 -->

**Put in the values:** shifting each stored time by one hour gives Lagos times from 12:05 to 18:40 on 2026-12-10, so the distinct shifted days count is $\mathbf{1}$. The CTE in section 3 grouped on exactly that shifted day and split the live takings by fulfilment: delivery 4 orders and 15100, pickup 3 orders and 6800, adding to $15100 + 6800 = 21900$.

The probe shows the risk the shift removes: `2026-12-10T23:30:00Z` shifted by one hour reads $2026\text{-}12\text{-}11$ in Lagos. Grouped on the stored UTC day it would have been counted yesterday; grouped after the shift it counts where Mama's day actually ended. There is no session timezone setting to fall back on in this engine: the shift is written in the query, every time, where a reader can audit it.

![Stored UTC times shifted by one hour all fall on one Lagos day, with a late-night probe crossing midnight.](images/sq-03-lagos-day.svg)

## Common pitfalls
<!-- bite: e97fd274-ee52-434e-a336-eff2e4937d95 -->

1. **Filtering cancelled orders in `WHERE` after a left join.** It erases Musa and Ngozi; the filter belongs in `ON`.
2. **Forgetting `ORDER BY` inside the window.** Without it the total accumulates in unpromised read order.
3. **Counting with `COUNT(*)` over a left join.** The null-filled row counts as 1; use `COUNT(o.id)`.
4. **Reporting the stored UTC day as Lagos.** Shift by `'+1 hour'` before `date(...)`, or late orders cross midnight.
5. **Expecting `RANK()` to be sequential.** Ties share a rank and the next skips (rank 4 absent here).
6. **Counting tag matches without `DISTINCT`.** A doubly tagged dish joins twice; distinct vegan-or-rice dishes numbered 4.

## Limits: where hand-written querying bends
<!-- bite: 12675a6b-a648-4796-9850-2caffa6d5b57 -->

- **Windows compute over what the query already filtered.** A running total of live orders is not a running total of all orders with cancelled ones marked; say which you mean in the filter.
- **Stored text times compare as text.** Within one consistent UTC format that is correct ordering, but mixed formats or offsets would sort wrongly. The format convention is a schema agreement, not an engine guarantee.
- **`json_extract` paths are strings, not checked references.** A mistyped path returns null quietly. Nutrition facts you query constantly deserve real columns, as [[databases/engines/sqlite/04-indexes|lesson 04]]'s expression index will assume.
- **Reports are only as honest as their filters.** Every total in this lesson states its cancelled-order treatment in the query itself, where a reader can audit it.

## Check your understanding
<!-- bite: 72b2f388-c167-4b9a-b8c0-b7106c32a706 -->

Try each one before you open the answer. Use the seeded eight orders unless a question says otherwise.

1. <!-- q: exact id="20ede0d2" answer="21900" accept="21,900" -->
   What does `SELECT SUM(total_naira) FROM orders WHERE status <> 'cancelled'` return on the seeded data?

   <details><summary>Answer</summary>

   21900. Seven live orders, summed step by step in worked example 1.
   </details>

2. <!-- q: mcq id="88f368a3" -->
   A left join lists every customer, but a `WHERE o.status <> 'cancelled'` deletes Ngozi Obi again. Why, and where does the filter belong?

   - [ ] Left joins cannot be filtered; use a union
   - [x] `WHERE` runs after the join and drops her null-filled row; the condition belongs in the `ON` clause
   - [ ] `COUNT` is the problem, not `WHERE`
   - [ ] The status check from [[databases/engines/sqlite/02-modelling-the-data|lesson 02]] blocks it

   <details><summary>Answer</summary>

   `WHERE` filters joined rows, and her joined row has a null status that fails the test. In the `ON` clause the row survives with no matched order, which is the behaviour worked example 2 needed.
   </details>

3. <!-- q: open id="29a7c7d1" -->
   What does the final running-total value of a windowed sum over live orders have to equal, and why is that a useful check?

   <details><summary>Answer</summary>

   Model answer: the plain `SUM` over the same filter, 21900 here. The last window row has accumulated every row in the partition, so disagreement means the two queries filtered or ordered differently.
   </details>

4. <!-- q: exact id="047e2183" answer="5" -->
   In the dish ranking from section 3, what rank does Beans and plantain (1200) receive from `RANK()`?

   <details><summary>Answer</summary>

   5. Four dishes have strictly greater takings, and the tie at rank 3 skips rank 4.
   </details>

5. <!-- q: open id="85754a12" -->
   An order is stored at `2026-12-10T23:30:00Z`. Which Lagos day does the section 1 query assign it to, and what clause carried it there?

   <details><summary>Answer</summary>

   Model answer: 2026-12-11 in Lagos. The `datetime(created_at, '+1 hour')` shift moves the UTC moment one hour later before `date(...)` takes the day, as worked example 4 showed.
   </details>

## Check your understanding: worked problems
<!-- bite: db1c466e-47aa-4302-8180-e89978e6d5e5 -->

Fresh evenings, same methods. Write each answer as SQL where asked.

1. <!-- q: open id="c36d8835" -->
   Write the query for takings per fulfilment on the seeded Lagos day, excluding cancelled orders, using a CTE named `day`.

   <details><summary>Answer</summary>

   Model answer: `WITH day AS (SELECT date(datetime(created_at, '+1 hour')) AS day, fulfilment, total_naira, status FROM orders) SELECT day, fulfilment, COUNT(*) AS n, SUM(total_naira) AS total FROM day WHERE status <> 'cancelled' GROUP BY day, fulfilment ORDER BY fulfilment;` It returns delivery 4 and 15100, pickup 3 and 6800.
   </details>

2. <!-- q: exact id="140d924a" answer="8800" accept="8,800" -->
   A customer placed live orders of 3000, 2000 and 3800. What is their total, in the shape of worked example 2?

   <details><summary>Answer</summary>

   8800: first add $3000 + 2000 = 5000$, then $5000 + 3800 = 8800$.
   </details>

3. <!-- q: exact id="212d50c8" answer="15100" accept="15,100" -->
   Live delivery orders on the seeded day total 3000, 4500, 3600 and 4000. What is their sum by the subtraction check against worked example 1's 21900 and pickup 6800?

   <details><summary>Answer</summary>

   15100 directly, and by subtraction $21900 - 6800 = 15100$, agreeing with the CTE result in section 3.
   </details>

4. <!-- q: open id="a43afbc4" -->
   Write the window expression that gives, for each order, the minutes since the same customer's previous order, using the stored UTC text times.

   <details><summary>Answer</summary>

   Model answer: `CAST(ROUND((julianday(created_at) - julianday(LAG(created_at) OVER (PARTITION BY customer_id ORDER BY created_at, id))) * 1440) AS INTEGER)`. On the seeded data Ada's gaps are 15 minutes to her second order and 380 to her third, as scratch printed.
   </details>

## Practice: the evening report
<!-- bite: 564459c3-298e-431e-902e-f49d1a01d9b3 -->

1. Run the per-customer report through Python and check the five totals add to 21900.
2. Run the running-total window and confirm its last value matches your plain sum.
3. Run the Lagos-day CTE and confirm delivery 15100 plus pickup 6800 equals the live total.
4. If your machine has the `sqlite3` shell, rerun the same queries there with `.mode column` and `.headers on`, and confirm only the printing changed.

**Done when** your report shows Chioma Eze 8800 first, Ngozi Obi present with 0, the running line ending at 21900, and dish ranks 1, 2, 3, 3, 5.

## Before moving on
<!-- bite: 95c6049f-397f-4406-b2e7-51e9cd256004 -->

You are ready for the next note when you can, without looking:

- write the live-orders filter in the right clause for left joins;
- shift UTC text to a Lagos day inside the query;
- name steps with a CTE and windows with `PARTITION BY` and `ORDER BY`, and read JSON text with `json_extract`.

**Recap:** filter cancelled orders where the join shape needs them, group for totals, window for running values and ranks, shift stored UTC text explicitly for the Lagos day, and read tags as joined rows and nutrition as extracted JSON. The seeded answers, 21900 total and the 1, 2, 3, 3, 5 ranks, are your regression test for every later lesson's queries.

**Previous:** [[databases/engines/sqlite/02-modelling-the-data|02 — Modelling the Data]].

**Next:** [[databases/engines/sqlite/04-indexes|04 — Indexes]]. The same questions move to a 50,000-order copy, and `EXPLAIN QUERY PLAN` shows what each question actually costs.

## Related
<!-- bite: b13a072e-be8b-49d0-8385-5c68bf3743cd -->

- Theory counterpart: [[databases/03-your-first-sql-1|03 — Your First SQL 1: Setting Up and Making a Table]], and for how the engine chooses a plan, [[databases/17-the-query-pipeline-1|17 — The Query Pipeline 1: Parse, Bind and Rewrite]].
- Lookup: [[databases/sql-reference|SQL reference]] for window functions, date functions and `json_extract` syntax.

## About this lesson
<!-- bite: 73ec283c-9d06-4bf2-a81c-c402b3c4fcde -->

**Level:** Beginner to intermediate. Part of the SQLite subject. Covers UTC text with explicit Lagos shift, left joins filtered in `ON`, CTEs, windows (`SUM() OVER`, `RANK()`, `LAG()` with `julianday` gaps), tags as joined rows, and `json_extract`. All run on scratch 3.51.2 via Python: 21900 live takings, per-customer 8800/8600/4500/0/0, running line to 21900, ranks 1, 2, 3, 3, 5, Ada gaps 15 and 380 minutes, fulfilment 15100/6800, payments 13400 + 8500. Shell display (`.mode column`) is labelled shell-only (shell absent here); SQL answers are the Python-run ones.
