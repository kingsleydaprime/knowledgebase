---
id: db008cf6-6da1-4570-a0dc-0f2f0b9ed0ec
---

# pandas 3: Joining, Sorting and Speed

Mama Put's 2025 price rise lives in a second table. So how do you bring two tables together?

## Before you start
<!-- bite: 992be154-5529-41ca-8576-c2f3175dc8f0 -->

You should have finished [[machine-learning/02-python-and-data-tools/05-pandas-2/index|pandas 2]], so you can add columns, use `.dt`, and answer questions with `groupby`.

After this lesson you will be able to:

1. join two tables on a shared column with `merge`, choose the right kind of join, and check the row count;
2. stack tables with `concat`, sort by one or more columns, and use a column as the index;
3. say why looping over rows is slow, and measure it.

**What you'll have at the end:** `pandas_prices.py`, which joins the price change to the sales, works out the real takings for each year, lists the five best days, looks up Christmas Day, and times a row loop against a vectorised sum.

## Where we stopped
<!-- bite: 3d42129b-f334-4426-92a4-bfe26b8f3176 -->

`pandas_groups.py` added takings, months and busy levels, and printed averages by group. But the takings assumed ₦1,500 for every plate, and in 2025 that's wrong. The right price is in a second, tiny table.

## What joining is
<!-- bite: 4ed75329-e992-47b5-9d23-15e2c0182cd8 -->

Joining is putting two tables side by side, matching their rows on a column they share. Mama Put's sales have a year on every row; a price list has a price for each year. Match the years, and every day gets its price.

pandas calls this a **merge**. It's the same idea as a join in a database, and it's how most real data comes together: sales with prices, customers with orders, students with results. This lesson does merging first, then stacking, sorting and the index, then speed.

## Think of it like this
<!-- bite: 46ae435b-786b-44ce-9bf3-08f480969be1 -->

Mama Put has two sheets of paper. One is her sales notebook: a line for every day, with the date and the plates. The other is a small card: "2024: ₦1,500. 2025: ₦1,800."

To work out each day's takings, she goes down the notebook, reads each day's year, looks it up on the card, and writes the price next to the day. When she's done, every line has its price, and the card has been copied 731 times into the notebook.

That's a merge: for each row on the left, find the matching row on the right by a shared key, and copy its columns across.

**Where the picture stops working.** If the card had no line for 2025, she'd notice and stop. pandas doesn't stop: depending on the kind of join, it either quietly drops every 2025 day, or keeps them with an empty price. You have to choose, and check.

## Terms used in this lesson
<!-- bite: 4e67c2c3-4a2b-4796-96de-0953e5ad73c0 -->

1. **Merge**: This is also called a **join**. It puts two tables side by side, matching rows on a shared column.
2. **Key**: This is the column the rows are matched on, like `year`.
3. **Left join**: This keeps every row of the left table, and leaves NaN where the right table has no match.
4. **Inner join**: This keeps only the rows that have a match in both tables.
5. **concat**: This is short for concatenate. It stacks tables on top of each other (or side by side).
6. **Sort key**: This is the column, or columns, a table is sorted by.

## Step 1: the price table, and the merge
<!-- bite: 8ccf69a8-7b67-4c0d-8726-8bf582ad6c75 -->

Make `pandas_prices.py`. Load the sales with real dates, add the year, and make the price card as a tiny DataFrame:

```python
df = pd.read_csv("data/mama_put_sales.csv", parse_dates=["date"])
df["year"] = df["date"].dt.year

prices = pd.DataFrame({"year": [2024, 2025], "price": [1500, 1800]})   # she raised her price in 2025
df = df.merge(prices, on="year", how="left")
df["naira"] = df["plates_sold"] * df["price"]
```

`df.merge(prices, on="year", how="left")` goes down `df`, matches each row's `year` with a row in `prices`, and copies `price` across. `on="year"` names the key. `how="left"` keeps every row of `df`, the left table. Now each day has its own price, and `plates_sold * price` multiplies row by row.

## Seeing a merge
<!-- bite: 23b1c5be-ee06-44d1-be1e-1f6b63cab641 -->

Here is the merge on four of the days, two from each year.

![A merge on the key year. On the left, four sales rows, each with its year: 2024-01-01 with 61 plates, 2024-12-25 with 83, 2025-01-01 with 65 and 2025-12-28 with 131. In the middle, the prices table: 2024 at 1,500 naira and 2025 at 1,800. Lines match each sales row's year to the price row. On the right, the merged rows, each now carrying its price: the 2024 rows get 1,500 and the 2025 rows get 1,800.](../../images/dt-merge.svg)

## Choosing the join, and checking
<!-- bite: 35648789-c4a1-449e-8cf1-b89e1c5191a7 -->

What if the price card only had 2024? Then the 365 days of 2025 have no match, and the kind of join decides what happens to them:

1. **Left join** (`how="left"`): all 731 rows stay, and the 2025 rows get `price` = NaN. Their takings become NaN too.
2. **Inner join** (`how="inner"`): only rows with a match stay. The whole of 2025 disappears, and you're left with 366 rows.

Neither raises an error. That's why the habit is: **check the row count before and after every merge**. If `len(df)` was 731 before and isn't after, something didn't match. With a left join, `df["price"].isna().sum()` tells you how many rows found nothing.

## Seeing left and inner joins
<!-- bite: 4f1a6abc-7e36-40f9-bbed-a6430ed56074 -->

The same two tables, joined both ways, when the card is missing 2025.

![Two results of joining 731 sales days to a price card with only the 2024 line. Left join: 731 rows, the 366 rows of 2024 with price 1,500 and the 365 rows of 2025 with price NaN, shown greyed. Inner join: only the 366 rows of 2024 remain, and the 2025 rows are gone. A note says: neither one raises an error, so check the row count.](../../images/dt-join-types.svg)

## Step 2: the real takings
<!-- bite: e5fd94e0-052d-4430-8b10-53cf7460de15 -->

With the right price on every day, add up each year. Add:

```python
print(df.groupby("year")[["plates_sold", "naira"]].sum())
print("two years:", df["naira"].sum(), "naira")
```

```text
      plates_sold     naira
year
2024        26143  39214500
2025        28777  51798600
two years: 91013100 naira
```

At ₦1,500 for every plate, The ML Toolkit worked out ₦82,380,000. The real figure is **₦91,013,100**: about ₦8.6 million more, all from the 2025 price rise ($28{,}777 \times 300 = 8{,}633{,}100$).

## Stacking tables with concat
<!-- bite: 966f89ac-8883-4943-99de-6aa84e1202e1 -->

A merge puts tables side by side. Sometimes you need to put them on top of each other instead: next month's days added under this year's. That's `pd.concat`. Try it in your notebook:

```python
new_days = pd.DataFrame({"date": pd.to_datetime(["2026-01-01", "2026-01-02"]),
                         "plates_sold": [70, 64]})
more = pd.concat([df, new_days], ignore_index=True)
len(more)                     # 733
```

The rows are stacked in order: 731 + 2 = 733. Columns are matched by name, and any column one table doesn't have is filled with NaN (the new days have no `rained`, so it's NaN for them). `ignore_index=True` numbers the result 0 to 732 again, instead of keeping two 0s and two 1s.

## Step 3: sorting
<!-- bite: 46e95cb4-8a69-45de-b2e2-5e3a3c5b499e -->

Which were Mama Put's five best days ever? Add:

```python
best = df.sort_values(["plates_sold", "date"], ascending=[False, True]).head(5)
print(best[["date", "weekday", "rained", "payday_week", "plates_sold"]])
```

`sort_values` sorts by a column. Here it's two: most plates first (`False` means not ascending), and when two days tie, the earlier date first. Without the second key, two days on 121 plates could come out either way round.

```text
          date weekday  rained  payday_week  plates_sold
727 2025-12-28  Sunday       0            1          131
608 2025-08-31  Sunday       0            1          128
300 2024-10-27  Sunday       0            1          127
454 2025-03-30  Sunday       0            1          124
118 2024-04-28  Sunday       0            1          121
```

All five are dry Sundays in payday week: every part of the hidden rule pointing up at once.

## Step 4: a column as the index
<!-- bite: 8b741138-3cb3-4ffa-acc6-b463c8f57e40 -->

Labels 727, 608, 300 don't mean much. For a table of days, the date is a better label. Add:

```python
by_date = df.set_index("date")
print("Christmas Day 2024:", by_date.loc["2024-12-25", "plates_sold"], "plates")
```

`set_index("date")` makes the `date` column the index. Now `.loc` finds a row by its date: Christmas Day 2024 sold **83** plates, a dry Wednesday. A date index also lets you take whole stretches, like `by_date.loc["2025-08"]` for all of August 2025. `reset_index()` turns the index back into an ordinary column; reach for it when a table behaves oddly after a groupby or merge, because a stray index is often why.

## Step 5: why loops over rows are slow
<!-- bite: 06395db9-2c07-4f41-8c86-c3be1681c51d -->

`iterrows` walks through a DataFrame one row at a time. It looks natural, so people use it. The script ends by timing it against the vectorised way:

```python
start = time.perf_counter()
total = 0
for _, row in df.iterrows():                         # one row at a time: slow
    total += row["plates_sold"] * row["price"]
loop_s = time.perf_counter() - start
start = time.perf_counter()
total2 = (df["plates_sold"] * df["price"]).sum()     # the whole column at once
vec_s = time.perf_counter() - start
```

For every row, `iterrows` builds a whole new Series object, then Python does the maths one row at a time. The vectorised line runs on the columns' NumPy arrays in one go, as in NumPy 1. Both give the same answer, and the script checks that they do. When pandas itself is too slow, or the data is bigger than memory, people move to **Polars**, a faster DataFrame library, or to tools that spread the work over many machines.

## Step 6: the whole script
<!-- bite: 2d25e504-bc78-4e74-9f6c-7952c71d7eca -->

Here is `pandas_prices.py` in full:

```python
"""Joining, sorting and speed: Mama Put's price rise, her best days, and why looping over rows is slow."""
import time

import pandas as pd

df = pd.read_csv("data/mama_put_sales.csv", parse_dates=["date"])
df["year"] = df["date"].dt.year

prices = pd.DataFrame({"year": [2024, 2025], "price": [1500, 1800]})   # she raised her price in 2025
df = df.merge(prices, on="year", how="left")
df["naira"] = df["plates_sold"] * df["price"]
print(df.groupby("year")[["plates_sold", "naira"]].sum())
print("two years:", df["naira"].sum(), "naira")

best = df.sort_values(["plates_sold", "date"], ascending=[False, True]).head(5)
print(best[["date", "weekday", "rained", "payday_week", "plates_sold"]])

by_date = df.set_index("date")
print("Christmas Day 2024:", by_date.loc["2024-12-25", "plates_sold"], "plates")

start = time.perf_counter()
total = 0
for _, row in df.iterrows():                         # one row at a time: slow
    total += row["plates_sold"] * row["price"]
loop_s = time.perf_counter() - start
start = time.perf_counter()
total2 = (df["plates_sold"] * df["price"]).sum()     # the whole column at once
vec_s = time.perf_counter() - start
print(f"iterrows {loop_s * 1000:.0f} ms, vectorised {vec_s * 1000:.2f} ms, same answer: {total == total2}")
```

## Step 6: run it
<!-- bite: f5ec36b5-8419-4839-a75f-6724c9baa27b -->

Run `python pandas_prices.py`. It prints the year table, the two-year total, the five best days and Christmas Day exactly as shown in steps 2 to 4. The last line depends on your computer. It should look something like `iterrows 30 ms, vectorised 0.10 ms, same answer: True`: the times will differ, but the loop should be hundreds of times slower, and the answer the same.

**Done when:** your year table shows ₦39,214,500 and ₦51,798,600, the total is ₦91,013,100, the five best days are the five Sundays above, Christmas Day is 83, and the last line ends `same answer: True`.

## Your project so far
<!-- bite: 79633af7-28e3-4c2c-a01f-af0cebde82a9 -->

```text
mama-put-ml/
├── ...                  (everything from before)
├── pandas_groups.py
└── pandas_prices.py     NEW: the price merge, real takings per year, the best days, a date index, a timing
```

## Common mistakes
<!-- bite: 55f0faf9-19ca-4482-befc-0a2fed104d5d -->

1. **Not checking the row count after a merge.** An inner join that should have been a left join drops rows silently. Compare `len(df)` before and after.
2. **Duplicate keys on the right.** If the price card had two rows for 2025, every 2025 day would appear twice after the merge. Keys on the lookup side should be unique.
3. **Ties in a sort.** With one sort key, rows that tie can come out in any order. Add a second key when the order matters.
4. **Looping with `iterrows`.** Use column maths, `groupby` or `merge` instead. If you truly need a function per row, `.apply` is shorter, but it's still a loop underneath.

## Check your understanding
<!-- bite: 83ad3639-f1c2-4231-8ed3-1ae0e8696c99 -->

Try each one before you open the answer.

1. <!-- q: exact id="8f4a0d51" answer="500" -->
   `orders` has 500 rows, each with a `customer_id`. `customers` has one row per customer, and every `customer_id` in `orders` is in it. How many rows does `orders.merge(customers, on="customer_id", how="left")` have?

   <details><summary>Answer</summary>

   500. A left join keeps every row of the left table, and each finds exactly one match, so nothing is added or dropped.

   </details>

2. <!-- q: exact id="9a5b1e62" answer="300" -->
   `sales` has 400 rows: 300 from shops in a `shops` table, and 100 from shops missing from it. How many rows does `sales.merge(shops, on="shop_id", how="inner")` have?

   <details><summary>Answer</summary>

   300. An inner join keeps only rows with a match, so the 100 rows from unknown shops are dropped, without any error.

   </details>

3. <!-- q: exact id="ab6c2f73" answer="550" -->
   `jan` has 310 rows and `feb` has 240 rows, with the same columns. How many rows does `pd.concat([jan, feb])` have?

   <details><summary>Answer</summary>

   550. `concat` stacks the tables: $310 + 240 = 550$.

   </details>

4. <!-- q: mcq id="bc7d3084" -->
   A price table has two rows for the year 2025 (a mistake). You left-join 365 days of 2025 sales to it on `year`. What happens?

   - [ ] pandas raises an error about duplicate keys
   - [x] Every 2025 day matches twice, so you get 730 rows
   - [ ] pandas uses the first matching row only

   <details><summary>Answer</summary>

   Every day matches both price rows, so each appears twice: 730 rows, and any total over them is doubled. That's why the keys on the lookup table must be unique, and why you check the row count.

   </details>

5. <!-- q: mcq id="cd8e4195" -->
   Which line finds the 3 shops with the highest sales, breaking ties by name A to Z?

   - [x] `df.sort_values(["sales", "name"], ascending=[False, True]).head(3)`
   - [ ] `df.sort_values("sales").head(3)`
   - [ ] `df.sort_values(["name", "sales"], ascending=[True, False]).head(3)`

   <details><summary>Answer</summary>

   The first. Sales come first, highest first; name only decides between ties. The second gives the lowest sales, and the third sorts by name first.

   </details>

6. <!-- q: open id="de9f52a6" -->
   Why is `for _, row in df.iterrows(): total += row["a"] * row["b"]` so much slower than `(df["a"] * df["b"]).sum()`?

   <details><summary>Answer</summary>

   `iterrows` builds a new Series object for every row, and Python does each multiplication and addition one row at a time. The vectorised line works on the two columns' NumPy arrays in one go, with the loop running in compiled code. Same answer, far less work per row.

   </details>

## Before moving on
<!-- bite: 2087b61d-d80a-4a57-876b-b4ce8483ae52 -->

`merge` joins two tables on a shared key: a left join keeps every left row (with NaN where nothing matched), an inner join keeps only matches, and neither complains, so check the row count. `concat` stacks tables. `sort_values` sorts by one or more keys. `set_index` makes a column the row labels, and `reset_index` undoes it. Row loops like `iterrows` are slow; vectorise.

**Next:** [[machine-learning/02-python-and-data-tools/07-visualisation-1/index|Visualisation 1: matplotlib]]. You've now got the numbers: averages by weekday, by month, by rain. But a table of numbers is slow to read. Next you draw them.

## Related
<!-- bite: 36b7a6e7-d9cd-4a43-b2e3-76ca1df1cf3a -->

- [[data-analysis/02-sql-for-analysis|SQL for Analysis]]: merge is SQL's `JOIN`, with the same left and inner kinds
- [[machine-learning/02-python-and-data-tools/02-numpy-1/index|NumPy 1]]: the same loop-against-vectorised timing, on arrays
- [[machine-learning/13-mlops/02-experiment-tracking-and-pipelines|Experiment Tracking and Pipelines]]: when the data outgrows one machine

## About this lesson
<!-- bite: 2998869c-bb66-4a84-87bf-a058660f0698 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".

**Level:** Beginner to intermediate. Part 3 of 3 on pandas, lesson 6 of section 02. **Covers:** `merge` and its key, left and inner joins, checking row counts, duplicate keys, `concat`, sorting by several keys, `set_index` and `reset_index`, and why `iterrows` is slow. Written on 2026-12-03 from the last part of an older pandas note, on Mama Put's 2025 price rise. **Checked:** the year totals, the two-year ₦91,013,100, the five best days and Christmas Day's 83 plates are asserted by `scripts/diagrams/ml_data_tools.py`; the timing is measured on your machine. **Lab:** `pandas_prices.py` is in `labs/python/` beside this lesson ([on GitHub](https://github.com/kingsleydaprime/knowledgebase/tree/main/machine-learning/02-python-and-data-tools/06-pandas-3/labs/python)); `python3 labs/run.py pandas-3` makes the data, runs it, and checks this page still shows the same code.
