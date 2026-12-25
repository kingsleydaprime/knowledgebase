---
id: 3783e95b-1889-4724-86a1-0c3949fa9355
---

# Indexes and Query Plans 1: Reading Mama Put's Plans

**A query plan is the list of steps Postgres chose to answer your query.**

## Before you start
<!-- bite: 64c9e496-3279-4f5a-96e5-56b690528405 -->

You should have the kitchen's list, its cursor and migration 004 from [[backend/frameworks/drogon/03-designing-the-api-properly/021-listing-2|021 — Pagination, Filtering, Searching, Sorting and Field Selection 2]].

After this lesson you will be able to:

1. Fill a local database with half a million orders.
2. Read a plan from the bottom, and find the step that wastes the work.
3. Put an index's columns in the right order.
4. Try an index safely before you keep it.

## What a query plan is
<!-- bite: 1d42bbaa-5d8c-44bc-8cd7-f02c0af03569 -->

We added an index for the kitchen's list and said it would help. But Mama has forty orders. With forty orders, even the worst query is finished before you blink. So how do you know the index works?

You ask Postgres. For every query, it works out a few ways to get the answer, guesses what each would cost, and runs the cheapest. Put `EXPLAIN ANALYZE` in front of a query and it shows you the way it chose, and what really happened.

We'll make the orders table big enough to be interesting, look at two plans, and find a query that reads every order Mama has ever had just to show twenty.

## Think of it like this
<!-- bite: 858247bf-2e10-4a08-8ba8-4272faaf5635 -->

Ask a librarian for "the next twenty novels by Achebe". There's a card drawer sorted by author, so she opens it at A and hands you twenty cards.

Now ask for "the twenty oldest books, any author". That drawer can't help. The oldest book could be under any letter. She has to take out every card in the library and sort them by date.

A plan is the librarian telling you which of the two she's about to do.

**Where the picture stops working:** she knows her library. Postgres only **guesses** how many rows match, from notes it takes now and then. Bad notes lead to bad plans.

## Terms used in this lesson
<!-- bite: a40f5a7a-2659-4520-a828-3cb2d5f8855f -->

1. **`EXPLAIN`**: This shows the plan without running the query. `EXPLAIN ANALYZE` runs it, and adds what really happened.
2. **Seq Scan**: This is also called a sequential scan. It's reading every row in the table.
3. **Index Scan**: This is walking through an index to reach only the rows you need, already sorted.
4. **Sort**: This is a step that puts rows in order. It must receive every row before it can give out the first.
5. **Statistics**: These are Postgres's notes about a table: how many rows, and which values are common.

## Step 1: a big, busy kitchen
<!-- bite: 774d3f20-5055-4c52-9d9d-f29d5b370b74 -->

Put this in `db/seed-orders.sql`. It's for your **own laptop only**:

```sql
INSERT INTO orders (dish_id, quantity, total_naira, status, created_at)
SELECT (SELECT min(id) FROM dishes),
       1 + g % 3,
       1500 * (1 + g % 3),
       CASE WHEN g % 1000 = 0 THEN 'pending' ELSE 'ready' END,
       now() - make_interval(secs => g * 30)
  FROM generate_series(1, 500000) AS g;

ANALYZE orders;
```

Each number from $1$ to $500{,}000$ becomes one order. One in every $1000$ is pending, which makes $500$. `ANALYZE` refreshes Postgres's notes, so it knows the table has grown.

```bash
docker exec -i mama-put-db psql -U postgres -d mama_put < db/seed-orders.sql
```

The app will now say `kitchen-full` to everyone. After the next lesson, `TRUNCATE orders;` empties the table.

## Step 2: ask for the plan
<!-- bite: 73776f8f-6afc-4976-b9d7-5f152661baca -->

Open `psql` with `docker exec -it mama-put-db psql -U postgres -d mama_put`, and ask about the kitchen's first page:

```sql
SET max_parallel_workers_per_gather = 0;  -- one worker, so the plan is easy to read

EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, SUMMARY OFF, BUFFERS OFF)
SELECT * FROM orders
 WHERE status = 'pending'
 ORDER BY created_at, id LIMIT 21;
```

You should see this:

```text
Limit (actual rows=21 loops=1)
  ->  Index Scan using orders_status_created_idx on orders (actual rows=21 loops=1)
        Index Cond: (status = 'pending'::text)
```

The `OFF` options hide guesses and timings, which are different on every computer. The shape and the row counts are what we want. Newer versions print `21.00`, and may add a line.

## Step 2: read it from the bottom
<!-- bite: 314d4cc7-14b2-41f3-bb79-7b99e4a23bc1 -->

The step furthest to the right runs first, and hands its rows up:

1. **`Index Scan`**: Postgres went to the start of the "pending" part of the index. The orders there are already in time order.
2. **`rows=21`**: it read $21$ of them. Not $500$, and not $500{,}000$.
3. **`Limit`**: it had enough, so it stopped.

There's no `Sort` anywhere. The index had already done it.

That's the librarian opening the right drawer. The index from the last lesson works, and now we've seen it, not hoped it.

## Step 3: take the index away
<!-- bite: a262f77b-03d2-4df4-8ce0-bea57ab42a66 -->

What would happen without it? In Postgres, even dropping an index can be undone:

```sql
BEGIN;
DROP INDEX orders_status_created_idx;
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, SUMMARY OFF, BUFFERS OFF)
SELECT * FROM orders WHERE status = 'pending' ORDER BY created_at, id LIMIT 21;
ROLLBACK;  -- the index is back
```

```text
Limit (actual rows=21 loops=1)
  ->  Sort (actual rows=21 loops=1)
        Sort Key: created_at, id
        Sort Method: top-N heapsort
        ->  Seq Scan on orders (actual rows=500 loops=1)
              Filter: (status = 'pending'::text)
              Rows Removed by Filter: 499500
```

The answer is the same, but Postgres read every order and threw away $499{,}500$ of them. Do this only on your own laptop. While the index is gone, nobody else can touch the table.

## Seeing the two plans
<!-- bite: 70cfbc3c-f38d-4891-8adc-e2e8235106ee -->

![With the index Postgres reads 21 entries and stops, and without it Postgres reads 500000 rows, keeps 500, sorts them and takes 21](../../../images/drogon4-two-plans.svg)

## Step 4: the page our index can't help
<!-- bite: 1e54a38d-c800-4a38-abb4-f669b6e4512d -->

At the end of the day the kitchen checks everything, whatever its status. That's the same route with no `status`:

```sql
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, SUMMARY OFF, BUFFERS OFF)
SELECT * FROM orders ORDER BY created_at, id LIMIT 21;
```

```text
Limit (actual rows=21 loops=1)
  ->  Sort (actual rows=21 loops=1)
        Sort Key: created_at, id
        Sort Method: top-N heapsort
        ->  Seq Scan on orders (actual rows=500000 loops=1)
```

Half a million rows, to show twenty. And we **have** an index with `created_at` in it. Why won't Postgres use it?

Because it's sorted by `status` first. All the pending orders come together, then all the ready ones. The oldest order could be at the start of either part. It's the librarian's drawer again: sorted by author, and you asked by date.

## The rule for column order
<!-- bite: 2948b03d-394c-4f3e-8008-0c31fae25a74 -->

1. **First, the columns you compare with `=`.** `status = 'pending'` takes you to one part of the index.
2. **Then the columns you sort by, or compare with `<` and `>`.** Inside that part, they're already in order.
3. **A query that skips the first column can't use the order of the rest.**

![The index on status, created_at and id has two parts, each in time order, so any status in time order needs a different index that starts with created_at](../../../images/drogon4-column-order.svg)

So the end-of-day page needs an index of its own: `(created_at, id)`.

## Step 5: try it before you keep it
<!-- bite: 9a1e3f18-f93b-4310-9d74-ee1a48d29e22 -->

The same trick works the other way round. Create the index, look, and take it back:

```sql
BEGIN;
CREATE INDEX orders_created_idx ON orders (created_at, id);
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF, SUMMARY OFF, BUFFERS OFF)
SELECT * FROM orders ORDER BY created_at, id LIMIT 21;
ROLLBACK;
```

```text
Limit (actual rows=21 loops=1)
  ->  Index Scan using orders_created_idx on orders (actual rows=21 loops=1)
```

From $500{,}000$ rows to $21$. This one is worth keeping.

**Done when** you've seen all four plans on your own computer, and `\d orders` shows only the indexes you started with.

## From a slow route to its plan
<!-- bite: 72f95ea9-02bf-4d76-86e2-d8827b708f5c -->

When a Drogon route is slow, do these in order:

1. **Find the SQL.** It's in the store. Copy the text that `execSqlCoro` sends, with the real values.
2. **Run it with `EXPLAIN ANALYZE`** on a big table. `ANALYZE` really runs the query, so put an `UPDATE` or `DELETE` between `BEGIN` and `ROLLBACK`.
3. **Read from the bottom.** Look for a `Seq Scan` on a big table, a large `Rows Removed by Filter`, or a `Sort` of many rows.
4. **Change one thing.** Add an index, or rewrite the query.
5. **Look again.** If the plan didn't change, undo what you did.

One warning about step 1. Drogon prepares its queries, and after a few runs Postgres may keep one plan for every value. To see that plan, use `PREPARE` and `EXPLAIN EXECUTE` in `psql`.

## Worked example 1: how much work was wasted?
<!-- bite: b90bb9d1-ef3e-4e0a-87a7-dd323bed88fe -->

**What we know.** A `Seq Scan` on $80{,}000$ customers shows `rows=200`.

**Unknown.** `Rows Removed by Filter`, and the share that was useful $= ?$

$$
\begin{aligned}
\text{removed} &= 80000 - 200 = \mathbf{79800} \\
\text{useful} &= 200 \div 80000 = 0.0025 = \mathbf{0.25\%}
\end{aligned}
$$

![A scan reads 80000 rows, throws away 79800 and keeps 200, which is a quarter of one percent](../../../images/drogon4-wasted.svg)

**In words.** Postgres read $400$ rows for each one it kept. An index on that filter would go straight to the $200$.

## Worked example 2: which index fits?
<!-- bite: 8d4e3ba9-a958-4fe7-9a73-5b8ca7b3013a -->

The query is `WHERE dish_id = 3 AND created_at > '2026-12-01' ORDER BY created_at`.

| Index | What Postgres can do with it |
|---|---|
| `(created_at, dish_id)` | read every order since that date, for all dishes |
| `(dish_id)` | find dish $3$, then sort its orders |
| `(dish_id, created_at)` | go to dish $3$, start at the date, read in order |

![For one dish since a date, the index on dish_id then created_at reads one run in order, and the other two read too much or need a sort](../../../images/drogon4-which-index.svg)

**In words.** `dish_id` is compared with `=`, so it goes first. `created_at` is a range and the sort, so it goes second. The third index is the one.

## Worked example 3: the seed, checked
<!-- bite: d4859d53-972d-44fb-8cd7-235f5b71292f -->

**What we know.** There are $500{,}000$ orders. One in $1000$ is pending, and they're $30$ seconds apart.

**Unknown.** The pending orders, and the days they cover $= ?$

$$
\begin{aligned}
\text{pending} &= 500000 \div 1000 = \mathbf{500} \\
\text{seconds} &= 500000 \times 30 = 15000000 \\
\text{days} &= 15000000 \div 86400 \approx \mathbf{174}
\end{aligned}
$$

![500000 orders at 30 seconds apart cover about 174 days, and one in 1000 is pending, which is 500](../../../images/drogon4-seed.svg)

**In words.** That's nearly six months of orders, made in a few seconds.

## Common mistakes
<!-- bite: 9d73a17a-8c0f-49c5-b71a-2ef59d896bf4 -->

1. **Testing with a small table.** Postgres reads all forty rows because that **is** fastest. It isn't ignoring your index.
2. **Forgetting `ANALYZE` after loading data.** The plan is then made for a table that no longer exists.
3. **Adding an index for every column.** Two single-column indexes don't do the work of one with both columns in the right order.
4. **Running `EXPLAIN ANALYZE DELETE` to have a look.** It deletes. Use `BEGIN` and `ROLLBACK`.
5. **Reading the plan from the top.** The waste is nearly always at the bottom.

## Check your understanding
<!-- bite: 5c84a6da-9050-4edf-831d-bd3e2bfa5553 -->

Try each one before you open the answer.

1. <!-- q: mcq id="ce5b09f1" -->
   A plan shows `Seq Scan on users (actual rows=3)` and `Rows Removed by Filter: 249997`. What does it tell you?

   - [ ] The table has $3$ rows
   - [x] Postgres read $250{,}000$ rows to keep $3$
   - [ ] $249{,}997$ rows were deleted
   - [ ] An index was used

   <details><summary>Answer</summary>

   A sequential scan reads everything. It kept $3$ and threw the rest away, so an index on the filter would help a lot.

   </details>

2. <!-- q: mcq id="73d1a8c6" -->
   A query runs `WHERE city = 'Ibadan' ORDER BY joined_at LIMIT 10`. Which index serves it best?

   - [ ] `(joined_at, city)`
   - [x] `(city, joined_at)`
   - [ ] `(city)`
   - [ ] `(joined_at)`

   <details><summary>Answer</summary>

   The `=` column goes first and the sort column second. Postgres goes to Ibadan and reads the first ten, already in order.

   </details>

3. <!-- q: mcq id="08f4e2bd" -->
   Your index isn't used in `EXPLAIN`, and the table has $30$ rows. What's the most likely reason?

   - [ ] The index is broken
   - [ ] Drogon turned it off
   - [x] Reading $30$ rows is cheaper than using an index
   - [ ] Indexes work only in production

   <details><summary>Answer</summary>

   All thirty rows probably fit in one page. Test with a realistic number of rows.

   </details>

4. <!-- q: gap id="e16a7d93" answers="ROLLBACK" -->
   To try `EXPLAIN ANALYZE` on an `UPDATE` without keeping the change, start with `BEGIN` and finish with `___`.

   <details><summary>Answer</summary>

   `ROLLBACK`. `ANALYZE` really runs the statement, and `ROLLBACK` undoes it.

   </details>

5. <!-- q: open id="5ca3f084" -->
   A phone book is sorted by surname, then first name. Use it to explain why an index on `(surname, first_name)` can't help you find everyone called "Ngozi".

   <details><summary>Answer</summary>

   The Ngozis are spread through every surname, a few under A, a few under B. The book is in first-name order only **inside** one surname. Without a surname, you have to read every page. An index has the same problem when the query skips its first column.

   </details>

## Check your understanding: worked problems
<!-- bite: 077446b1-5429-481a-9f7e-e0e777a787df -->

1. <!-- q: exact id="b80d6e17" answer="119400" -->
   A `Seq Scan` reads a table of $120{,}000$ rows and keeps $600$. What number does `Rows Removed by Filter` show?

   <details><summary>Answer</summary>

   $120000 - 600 = \mathbf{119400}$.

   </details>

2. <!-- q: exact id="42f7c9ae" answer="800" -->
   A seed file makes $200{,}000$ rows, and marks a row "open" when `g % 250 = 0`. How many are open?

   <details><summary>Answer</summary>

   One in every $250$: $200000 \div 250 = \mathbf{800}$.

   </details>

3. <!-- q: exact id="df9135b0" answer="50" -->
   A plan reads $1000$ rows without an index and $20$ with it. How many times fewer rows is that?

   <details><summary>Answer</summary>

   $1000 \div 20 = \mathbf{50}$ times fewer.

   </details>

4. <!-- q: exact id="2be6480c" answer="10" -->
   A seed puts orders $60$ seconds apart. It makes $14{,}400$ of them. How many days do they cover? (A day has $86{,}400$ seconds.)

   <details><summary>Answer</summary>

   $14400 \times 60 = 864000$ seconds, and $864000 \div 86400 = \mathbf{10}$.

   </details>

## Practice
<!-- bite: e48e71aa-c107-46d9-a430-a2066d78478d -->

1. **Page 2.** Get the plan for the kitchen's **second** page, with a real `(created_at, id)` in the `WHERE`. Is it still $21$ rows?
2. **Compare.** Get the plan for the same place with `OFFSET 400`. How many rows does the scan read?
3. **Read your own store.** Take the summary's three queries from [[backend/frameworks/drogon/02-the-core-backend/018-transactions-and-isolation-1|lesson 018]]. Predict each plan, then check.

**Done when** the cursor page still reads $21$ rows, the offset page reads $421$, and you can say which summary query reads the most.

## Your project so far
<!-- bite: 8aff2b4b-a64a-4823-91c0-ceb763019c86 -->

```text
mama-put-api/
└── db/
    ├── migrations/              ← still 001 to 004
    └── seed-orders.sql          ← NEW: 500,000 orders, for your laptop only
```

Nothing in the C++ changed. This lesson only looked.

## Before moving on
<!-- bite: a3d4d344-6c6e-4f9f-a755-923aa122b8ba -->

We found an index worth keeping. On your laptop, building it takes about a second. On a real table, at lunchtime, it would stop every new order until it finished. How do you add it without closing the shop?

**Next:** [[backend/frameworks/drogon/03-designing-the-api-properly/023-indexes-and-query-plans-2|023 — Indexes and Query Plans 2: Live Tables, Unused Indexes and Search]].

## Related
<!-- bite: 71605418-d4d2-41d2-9aaf-c76f334d4506 -->

- [[backend/frameworks/net-http/03-designing-the-api-properly/020-indexes-and-query-plans-1|The same step in Go]] — the same plans, with a third status
- [[backend/frameworks/aspnet-core/03-designing-the-api-properly/021-indexes-and-query-plans-1|The same step in ASP.NET Core]]
- [[backend/frameworks/drogon/03-designing-the-api-properly/021-listing-2|021 — Pagination, Filtering, Searching, Sorting and Field Selection 2]] — the queries we looked at here

## About this lesson
<!-- bite: 8f5c411a-804e-4973-b73f-0e0ba706af55 -->

- **Not run yet:** written on 2026-12-22. The plans are the shapes these queries should give, with row counts worked out from the seed, not copied from a terminal. Still to check: all four plans on the seeded table, and that the cursor page reads 21 rows through Drogon's prepared statement too. The numbers are asserted in `scripts/diagrams/drogon_batch4.py`.
- **Level:** Intermediate. Part of [[backend/frameworks/drogon/index|Drogon]]. Covers 500,000 test orders, `EXPLAIN ANALYZE` read from the bottom, and the rule for column order.
