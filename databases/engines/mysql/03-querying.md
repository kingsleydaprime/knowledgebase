---
id: 03e3f2df-dbb0-411e-a44a-5ab3af0c6869
---

# Querying

**Querying in MySQL is asking the server questions in SQL and getting tables back, with the same two workhorses beyond the basics as the PostgreSQL subject: the common table expression, a named step inside one query, and the window function, which computes across rows while keeping those rows.**

## Before you start
<!-- bite: 6defe4fb-20a1-4070-8f6b-a2cb6b8f1933 -->

You need:

- the seeded four tables from [[databases/engines/mysql/02-modelling-the-data|02 — Modelling the Data]]: five customers, six dishes, eight orders with one cancelled, seven payments;
- the SQL basics from the theory counterpart [[databases/03-your-first-sql-1|03 — Your First SQL 1: Setting Up and Making a Table]]: `SELECT`, `WHERE`, `GROUP BY`, `JOIN`. This lesson teaches the MySQL-shaped next layer: named subqueries, window functions, MySQL string and date functions, and the dialect places where a familiar-looking query silently means something else.

**After this lesson you will be able to:**
1. write the evening report: takings excluding cancelled orders, per customer including customers with none;
2. build a named subquery step and window functions for a running total and a rank with ties;
3. total a day honestly with wall-clock `DATETIME` values instead of a timezone-aware type;
4. name the MySQL dialect traps — loose grouping, null-eating concatenation, implicit conversion and case-insensitive comparison — before they name themselves in your results.

**How to study it:** predict each total before running it. Every answer here is small enough to check by hand from the eight seeded orders, and asserted as a model in the diagram script; your live server is the confirmation.

## What querying in MySQL is
<!-- bite: 959c5959-0d6a-4f2d-b762-31a3b1c83002 -->

MySQL answers the evening report with the same SQL shape as PostgreSQL but different traps underneath, so where do takings, per-customer totals and dish ranks change meaning in MySQL's dialect? The databases subject teaches why you say what you want and let the engine choose how; this lesson is the MySQL dialect for saying it: backtick-quoted identifiers, `LIMIT` paging in the same spelling as PostgreSQL, `IF` and `IFNULL` among the control-flow functions, `GROUP_CONCAT` for gathering a group into one string, and date arithmetic spelled with `INTERVAL`.

## Think of it like this
<!-- bite: 0bd93c41-d2a1-40f7-805b-49a548b14cca -->

Think of the evening report as Mama reading the day's notebook at close. First she crosses out the cancelled order. Then she totals what remains, per customer and per dish, and keeps a running line of takings as the evening goes. A window function is that running line: not one number for the whole day, but the day so far, written beside each order.

**Where the picture stops working.** Mama reads in the order pages were written. SQL rows have no natural order: without an explicit `ORDER BY` inside the window, a running total accumulates in whatever order the server happened to read. The window's ordering clause is not decoration.

## Where we stopped
<!-- bite: e7a937bf-e495-4398-ad07-a323cfeeda04 -->

[[databases/engines/mysql/02-modelling-the-data|Lesson 02]] ended with four seeded tables and three kinds of modelled refusal learned. One order, Musa Bello's, is cancelled, and Ngozi Obi has no orders at all yet. Both facts will show up in this lesson's answers on purpose: the report must exclude the cancelled money and still list the customers who spent nothing. These orders carry plain `DATETIME` wall-clock times, so the report's day boundary is a stated convention rather than a conversion the server performs silently.

## Terms used in this lesson
<!-- bite: c029f438-892b-4685-8d3f-028196b0ec67 -->

1. **CTE**: This stands for common table expression. It is a named subquery defined with `WITH name AS (...)` and then queried like a table inside the same statement. It turns a nested query into readable steps.
2. **Window function**: This is a function that computes over a window, a set of rows related to the current row, and returns one value per row without collapsing the rows. A running sum uses `SUM(x) OVER (...)`.
3. **Aggregate**: This is a function that collapses many rows into one value, such as `SUM` with `GROUP BY`. A windowed `SUM` keeps the rows; a grouped `SUM` replaces them with one row per group.
4. **Collation**: This is the comparison rule for text. The lesson's utf8mb4 collation is case-insensitive, so two spellings differing only in case compare equal, a behaviour the PostgreSQL subject does not share by default. Case-insensitivity is a collation fact here, not a MySQL law of nature.
5. **SQL mode**: This is a server setting, read with `SELECT @@SESSION.sql_mode`, that switches strict and loose behaviours. The lesson assumes the strict 8-line defaults, including the mode that refuses loose grouping.

## 1. The clock, honestly, and the evening report
<!-- bite: c65a231f-0362-4d27-b9de-7ed9bde96474 -->

The seeded `created_at` values are wall-clock `DATETIME` values written in the lesson's stated convention. There is no session timezone doing quiet conversion underneath them, so a report that means Lagos time must say so in its own boundary: a Lagos calendar day in this teaching data is the `DATETIME` range from midnight to the next midnight, written as a half-open range so the end instant belongs to the next day only.

Takings exclude the cancelled order. On the seeded data that is 7 of 8 orders totalling 21900, against 23400 including the cancellation. Per customer, the question "including customers with no live orders" forces a `LEFT JOIN`, with the cancellation filter placed in the join condition, not in `WHERE`:

```sql
SELECT c.name,
       COUNT(o.id) AS orders,
       COALESCE(SUM(o.total_naira), 0) AS total
FROM customers c
LEFT JOIN orders o
  ON o.customer_id = c.id AND o.status <> 'cancelled'
GROUP BY c.id, c.name
ORDER BY total DESC, c.name;
```

`COUNT(o.id)` counts only real orders, so a customer with none gets 0 instead of the 1 that `COUNT(*)` would produce over the null-filled row. `COALESCE` turns the empty sum into 0 for printing. Both tricks are standard SQL and mean the same in MySQL; the dialect traps are in the next sections, not here.

## 2. Named steps and windows
<!-- bite: 92ef0776-8f95-423b-bddd-08fd6bd6ad41 -->

A `WITH` block names the live orders once, then the report reads top to bottom:

```sql
WITH live AS (
  SELECT * FROM orders WHERE status <> 'cancelled'
)
SELECT SUM(total_naira) AS takings FROM live;
```

Window functions then keep one row per order while accumulating: a running total ordered by order id, and a rank of dishes by live takings with ties sharing a rank. Both exist in MySQL 8, and both are modelled below from the seed. The MySQL-specific gathering function belongs in this section too, because the evening report wants it: `GROUP_CONCAT` folds a group's values into one ordered string, and its separator and row order are stated in the query rather than left to chance:

```sql
SELECT c.name,
       GROUP_CONCAT(o.dish_id ORDER BY o.id SEPARATOR ',') AS dish_ids
FROM customers c
JOIN orders o ON o.customer_id = c.id
GROUP BY c.id, c.name;
```

The concatenation ceiling is a session setting worth knowing before a long list silently truncates; the reference sets it per session with `SET SESSION group_concat_max_len`. Nulls inside the gathered column are skipped by the function, which is convenient until it hides a missing value you wanted to see.

## 3. MySQL dialect: where the same-looking query changes
<!-- bite: 367bf0c3-53d9-4bc0-9c1a-c31284e75067 -->

Start with the spellings. Identifiers take backticks, not the double quotes PostgreSQL uses; a double-quoted string is a string in MySQL unless the `ANSI_QUOTES` mode is switched on, in which case it becomes an identifier — a mode-dependent meaning no other part of this subject shares, and a reason the lesson always single-quotes its strings. `CONCAT` returns null when any argument is null, where `CONCAT_WS` skips nulls behind its separator; the PostgreSQL subject's plain concatenation operator also yields null, but its `CONCAT` function treats null as empty, so a ported query can change from a value to a null without changing a character. Word length splits in two: `CHAR_LENGTH` counts characters and `LENGTH` counts bytes, which differ exactly when a name carries multibyte utf8mb4 text.

Grouping then carries the sharpest trap. Without the strict grouping mode, MySQL historically allowed selecting a column that is neither grouped nor aggregated, returning an arbitrary row's value per group. The 8-line default strict mode refuses that shape with an error, which is the PostgreSQL-like behaviour; legacy servers and legacy settings remove the refusal, and the arbitrary value returns. The portable fix is to group by the column, aggregate it, or say `ANY_VALUE(col)` in full knowledge that the choice is unspecified.

Dates answer in MySQL spelling. `NOW()` stamps the statement's time, `DATE_ADD(dt, INTERVAL 7 DAY)` and the equivalent subtraction move a value, `DATEDIFF` counts whole days between two dates, and there is no date-truncation function of the PostgreSQL kind: truncating to a month is a format-then-reparse workaround, `DATE_FORMAT(created_at, '%Y-%m-01')`, used carefully because it hands back text. Control flow is `IF(cond, a, b)` beside standard `CASE`, `IFNULL` beside `COALESCE`, and `NULLIF` for turning a dangerous zero divisor into a null result.

Writes extend the dialect too. The upsert is `INSERT ... ON DUPLICATE KEY UPDATE`, where the newer spelling names the would-be row with an alias — `INSERT INTO t (...) VALUES (...) AS incoming ON DUPLICATE KEY UPDATE col = col + incoming.col` — and the older `VALUES(col)` function form is deprecated from the 8.0.20 line and belongs in old code you are replacing, not code you are writing. Single-table `UPDATE` and `DELETE` accept `ORDER BY` and `LIMIT`, which makes batched cleanup possible: delete the oldest thousand rows, repeat, and let other work breathe between batches. Multi-table `UPDATE` and `DELETE` exist as MySQL extensions. Bulk import through `LOAD DATA INFILE` exists as well, with the file-visibility and permission details queued for the live run.

## Worked example 1: evening takings without the cancellation
<!-- bite: 06ee0e00-6ebf-46ba-8a83-75b1e18dd6f0 -->

**Formula.** Live takings sum the orders whose status is not cancelled: keep rows where the status differs from cancelled, then add their totals.

**Knowns:** eight seeded orders totalling 23400 together. Order 6 is Musa Bello's cancelled order of 1500; the other seven are live.

**Want:** the live takings, and the difference from the all-orders total $= ?$

## Worked example 1 continued: evening takings without the cancellation
<!-- bite: 059e87d9-69ad-4712-9383-295efb22e073 -->

**Put in the values:**

- All eight orders: $\mathbf{23400}$.
- Cancelled order 6: $\mathbf{1500}$.
- Live takings: $23400 - 1500 = \mathbf{21900}$ over $\mathbf{7}$ orders.

The model in the diagram script filters the same seeded list and asserts both totals, so the subtraction is dataset arithmetic rather than a server claim. On your live server the section 1 query is the check: if it answers 23400, the cancellation filter is missing or placed where it filters after the join instead of inside it.

![Evening takings after removing the one cancelled order: 23400 down to 21900 over 7 live orders.](images/my-03-evening-total.svg)

## Worked example 2: per customer, including the zeros
<!-- bite: 1c8e496d-6304-4a74-b45d-4958e2de7881 -->

**Formula.** Left-join customers to live orders, group by customer, count only real order ids and coalesce the empty sum to zero. One output row per customer, takings included or not.

**Knowns:** customer 3 Chioma Eze has live orders of 3600, 1200 and 4000. Customer 1 Ada Okafor has 3000, 2000 and 3600. Customer 2 Tunde Bakare has one order of 4500. Customer 4 Musa Bello's only order is cancelled. Customer 5 Ngozi Obi has no orders.

**Want:** each customer's live total, in descending order $= ?$

## Worked example 2 continued: per customer, including the zeros
<!-- bite: 3f06af9b-216c-4df3-823a-b027a8457f77 -->

**Put in the values:**

- Chioma Eze: $3600 + 1200 + 4000 = \mathbf{8800}$, over 3 orders.
- Ada Okafor: $3000 + 2000 + 3600 = \mathbf{8600}$, over 3 orders.
- Tunde Bakare: $\mathbf{4500}$, over 1 order.
- Musa Bello: $\mathbf{0}$, because his one order is cancelled and the filter sits in the join condition.
- Ngozi Obi: $\mathbf{0}$, with no orders at all.

Check the column back against example 1: $8800 + 8600 + 4500 = \mathbf{21900}$, the same live takings, now per customer. The two zeros are the point of the exercise: a plain inner join would drop both men from the report and silently keep the total while losing the customers.

![Live takings per customer in the model: the two zero rows are Musa Bello and Ngozi Obi.](images/my-03-per-customer.svg)

## Worked example 3: the running takings line
<!-- bite: 20b517f6-cdd5-49bb-9524-8ab498982bc1 -->

**Formula.** A windowed sum ordered by order id accumulates live totals up to and including the current row: each row keeps its own total plus every earlier live row's total.

**Knowns:** the seven live orders in id order carry amounts 3000, 2000, 4500, 3600, 1200, 4000 and 3600, with the cancelled order 6 skipped by the filter.

**Want:** the running total beside orders 1, 2, 3, 4, 5, 7 and 8 $= ?$

## Worked example 3 continued: the running takings line
<!-- bite: 2e0383e7-0aec-438c-9c92-b113ee7a215f -->

**Put in the values:** accumulate one live amount at a time.

- Order 1: $\mathbf{3000}$.
- Order 2: $3000 + 2000 = \mathbf{5000}$.
- Order 3: $5000 + 4500 = \mathbf{9500}$.
- Order 4: $9500 + 3600 = \mathbf{13100}$.
- Order 5: $13100 + 1200 = \mathbf{14300}$.
- Order 7: $14300 + 4000 = \mathbf{18300}$.
- Order 8: $18300 + 3600 = \mathbf{21900}$.

The last running value equals the plain live sum from example 1, which is the window function's built-in cross-check: the running line must land exactly on the flat total. The window orders by id explicitly; without that ordering clause the accumulation order beside the rows would be whatever order the server read them.

![Running live takings by order id in the model, ending at 21900 on order 8.](images/my-03-running-total.svg)

## Worked example 4: ranking dishes, with a tie
<!-- bite: 649cc2d4-f95e-45d7-a7aa-361a4e381a9e -->

**Formula.** Rank dishes by live takings descending. Equal takings share one rank, and the next distinct value skips the ranks the tie consumed.

**Knowns:** live takings by dish are Jollof rice 7500, Suya platter 6000, Fried rice 3600, Moi moi 3600 and Beans and plantain 1200. Pounded yam and egusi has no live orders in the seed.

**Want:** the rank of each dish with live orders, and the rank after the tie $= ?$

## Worked example 4 continued: ranking dishes, with a tie
<!-- bite: ad898a1a-a48c-4df1-b311-83aab43754f5 -->

**Put in the values:** sort descending, then assign positions with ties sharing.

- Jollof rice at 7500 takes rank $\mathbf{1}$.
- Suya platter at 6000 takes rank $\mathbf{2}$.
- Fried rice and Moi moi, tied at 3600, both take rank $\mathbf{3}$.
- Beans and plantain at 1200 therefore takes rank $\mathbf{5}$, because rank $\mathbf{4}$ was consumed by the second tied row.

That skip is the difference between `RANK` and a plain row numbering: the window function reports positions in the sorted list, ties included, rather than renumbering the distinct values. The model asserts the takings list and the rank list together in the diagram script.

![Live takings ranks by dish in the model: a tie at rank 3 pushes the next dish to rank 5.](images/my-03-dish-ranks.svg)

## Common pitfalls
<!-- bite: bd807c16-0675-4a19-8df1-4219e65ed3e8 -->

1. **Selecting a non-grouped, non-aggregated column.** Under a legacy setting without the strict grouping mode the server picks an arbitrary row's value per group. Group by the column, aggregate it, or refuse the shape.
2. **Concatenating a possibly-null value.** `CONCAT` with a null argument returns null for the whole string. Use `CONCAT_WS` when nulls should be skipped, or coalesce first when they should print as empty.
3. **Comparing a number column to loose text.** `WHERE id = '42abc'` can silently parse the text to 42 and match, hiding a type bug in the caller. Type the value correctly at the boundary.
4. **Using NOT IN over a nullable column.** One null returned by the subquery makes every comparison unknown and the result empty. Prefer `NOT EXISTS`, or exclude nulls in the subquery explicitly.
5. **Asking for every column with SELECT star in application code.** Adding a column changes positional readers and widens payloads. Name the columns the code uses.
6. **Wrapping an indexed column in a function in WHERE.** `WHERE YEAR(created_at) = 2026` hides the column from its index; a half-open range on the column itself keeps the index usable. [[databases/engines/mysql/04-indexes|Lesson 04]] reads the plans.

## Limits: where hand-written querying bends
<!-- bite: 9c57a904-5c6e-458f-9f62-872e02a6a17b -->

- **Case-insensitive comparison is a collation choice, stated per table.** The lesson's collation makes differing-case spellings equal, which suits email-style lookups and surprises password-shaped comparisons. Binary collations exist for the fields that must distinguish case, and the choice belongs in the schema, [[databases/engines/mysql/02-modelling-the-data|lesson 02]].
- **The strict grouping refusal is a mode, not a law.** A server or session that drops the mode reopens the arbitrary-value trap. Check the mode when a ported query behaves strangely.
- **Window ordering is your responsibility.** An unordered window accumulates in read order. State the order that matches the business question.
- **Dialect extensions age at different speeds.** The deprecated upsert function form and legacy grouping behaviour are both things this lesson teaches you to recognise in old code, not patterns to copy into new code.

## Check your understanding
<!-- bite: 3df74015-e46a-479b-9c3d-2b1a5ad202c6 -->

Try each one before you open the answer. The dataset is the seeded eight orders: seven live, one cancelled at 1500.

1. <!-- q: exact id="6167a7c9" answer="21900" -->
   Live takings exclude the cancelled order. What is the evening total?

   <details><summary>Answer</summary>

   21900, over 7 live orders, against 23400 including the cancellation, as in worked example 1.
   </details>

2. <!-- q: mcq id="9a79cf4b" -->
   `CONCAT('Hello', NULL, 'World')` in MySQL returns what?

   - [ ] `HelloWorld`
   - [x] Null, because one argument is null
   - [ ] `Hello World`
   - [ ] An error

   <details><summary>Answer</summary>

   Null. `CONCAT_WS` is the form that skips nulls behind a separator, and coalescing the argument is the fix when an empty rendering is wanted.
   </details>

3. <!-- q: mcq id="1bd57bb8" -->
   A query selects a customer's email while grouping only by customer id, on a server without the strict grouping mode. What value comes back per group?

   - [ ] The alphabetically first email
   - [ ] An error
   - [x] An arbitrary row's email for that group
   - [ ] Null, because the column is not grouped

   <details><summary>Answer</summary>

   An arbitrary one. The strict mode exists to refuse exactly this shape; without it the server picks a row per group and different executions may pick differently.
   </details>

4. <!-- q: open id="f26af549" -->
   Why does the per-customer report put the cancelled filter in the join condition instead of in WHERE?

   <details><summary>Answer</summary>

   Model answer: in WHERE it would discard the null-filled rows of customers with no live orders, turning the left join back into an inner join and dropping Musa Bello and Ngozi Obi from the report. In the join condition it only decides which orders match.
   </details>

5. <!-- q: exact id="1dec23c7" answer="5" -->
   Fried rice and Moi moi tie at 3600 live takings. What rank does the next dish, Beans and plantain, take?

   <details><summary>Answer</summary>

   5. The tie at rank 3 consumes ranks 3 and 4, as in worked example 4.
   </details>

## Check your understanding: worked problems
<!-- bite: 1bad3b0d-b53e-453f-b547-e2fe127db415 -->

Fresh numbers, same methods as the worked examples.

1. <!-- q: exact id="a87ad348" answer="18300" -->
   In the running-total model, what running value stands beside order 7?

   <details><summary>Answer</summary>

   18300, after adding order 7's 4000 to the 14300 accumulated through order 5, skipping the cancelled order 6.
   </details>

2. <!-- q: exact id="bc15c618" answer="8800" -->
   What is Chioma Eze's live total in the per-customer model, from her orders of 3600, 1200 and 4000?

   <details><summary>Answer</summary>

   8800, the largest per-customer total, with Ada Okafor second at 8600.
   </details>

3. <!-- q: open id="5ba10b3c" -->
   Write the MySQL date expression that truncates a `created_at` value to the first day of its month, and name its weakness.

   <details><summary>Answer</summary>

   Model answer: `DATE_FORMAT(created_at, '%Y-%m-01')`. The weakness is that it hands back text, so comparisons and arithmetic need a cast or a reparse back to a date; the lesson's half-open range on the column itself avoids the round trip.
   </details>

4. <!-- q: open id="9c930d02" -->
   A customer has a null phone display value and the report prints `CONCAT(name, ' ', phone)` as blank. What two fixes does this lesson give?

   <details><summary>Answer</summary>

   Model answer: use `CONCAT_WS(' ', name, phone)` to skip the null behind its separator, or `CONCAT(name, ' ', COALESCE(phone, 'no phone'))` to render a chosen placeholder. Either way the whole-string null goes away deliberately, not by accident.
   </details>

## Practice: the evening report
<!-- bite: dcf37c23-30c5-418a-a47c-10aff46d0704 -->

1. Write the live takings query, the per-customer left-join report, the running-total window and the dish rank window over the seeded tables.
2. Read `SELECT @@SESSION.sql_mode` and confirm the strict grouping mode is present before trusting a grouping refusal test.
3. Run the loose-grouping query from section 3 and record whether your server refuses it or answers arbitrarily.
4. Run the concat, grouping-string and month-truncation probes, comparing each answer against the modelled behaviour in sections 2 and 3.

**Done when** your four reports answer 21900, the five-customer table with two zeros, a running line ending at 21900, and ranks 1, 2, 3, 3, 5, and you can name the mode behind the grouping behaviour you observed.

## Before moving on
<!-- bite: cc73d858-578c-4f7a-8834-a7151354aa90 -->

You are ready for the next note when you can, without looking:

- write the evening report with the cancellation filter in the join condition;
- state the running total and the tie-skipping rank rule;
- name the four dialect traps: loose grouping, null concatenation, implicit conversion and collation-driven case-insensitivity.

**Recap:** MySQL querying is standard SQL plus named steps and windows, wearing MySQL spelling for identifiers, gathering, dates and upserts. The seeded report answers are modelled here from the construction; grouping strictness and collation behaviour are mode and schema facts your live server confirms in the practice.

**Previous:** [[databases/engines/mysql/02-modelling-the-data|02 — Modelling the Data]].

**Next:** [[databases/engines/mysql/04-indexes|04 — Indexes]]. Fifty thousand constructed orders, and the plan words that say how MySQL found one dish among them.

## Related
<!-- bite: 1ec68fbd-62c3-451c-914a-3673d2f937dc -->

- Theory counterpart: [[databases/03-your-first-sql-1|03 — Your First SQL 1: Setting Up and Making a Table]], and for the shared SQL surface [[databases/sql-reference|SQL reference]].
- The PostgreSQL counterpart [[databases/engines/postgresql/03-querying|03 — Querying]] runs the same report with timezone-aware timestamps; compare the day-boundary handling.
- Subject home: [[databases/engines/mysql/index|MySQL]].

## About this lesson
<!-- bite: 0937b573-ac01-42d1-b9cd-942b96b7fb01 -->

**Level:** Beginner. Part of the MySQL subject. Covers the evening report in MySQL dialect: left-join filter placement, named subqueries and window running totals and ranks, `GROUP_CONCAT`, backtick identifiers and mode-dependent double quotes, null behaviour of `CONCAT` against `CONCAT_WS`, character against byte length, strict grouping against legacy arbitrary values, `INTERVAL` date arithmetic and format-based month truncation, `IF` and `IFNULL` control flow, alias-form upserts against the deprecated function form, batched `DELETE` with `LIMIT`, and multi-table writes. Written-not-run: takings 21900, the per-customer table, the running line and the ranks 1, 2, 3, 3, 5 are asserted models from `scripts/diagrams/db_engines_mysql.py` over the shared seed, and mode-dependent behaviours are queued for the first live run. Folds sections 1, 6, 7, 8 and 9 of the former MySQL reference page, with its grouping, implicit-conversion, null-in-subquery and select-star pitfalls from section 20.
