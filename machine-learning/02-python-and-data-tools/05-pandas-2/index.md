---
id: fca5af43-0e29-4d4a-9789-25b78bdd893e
---

# pandas 2: New Columns and groupby

How do you make new columns, and answer one question for every group of days at once?

## Before you start
<!-- bite: b5979111-bd20-4286-ae67-8bf81cc219ab -->

You should have finished [[machine-learning/02-python-and-data-tools/04-pandas-1/index|pandas 1]], so you can load a table, look at it, and pick rows and columns with `.loc`.

After this lesson you will be able to:

1. add a column worked out from other columns, take parts out of a date, and sort numbers into named bands;
2. count values with `value_counts`, and spot missing values with `isna`;
3. answer "what's the average for each group?" with `groupby`, and put the groups in the order you want.

**What you'll have at the end:** `pandas_groups.py`, which adds takings, months and busy levels to Mama Put's table, and prints her averages by rain, by weekday and by month.

## Where we stopped
<!-- bite: c1329d22-f6b5-474c-882d-515d9e2adc45 -->

`pandas_look.py` describes the table, picks rows by label and position, and finds the rainy weekends and the biggest days. Every answer came from the seven columns already in the file. Now we add our own.

## What new columns and groupby are
<!-- bite: 277a5706-6191-4ff7-aa4f-c43252d89303 -->

A **new column** is one you work out from the columns you have: takings from plates, the month from the date. In pandas you write it once, for the whole column, with vectorised maths, just like NumPy.

**groupby** answers one question for every group at once: "what's the average for each weekday?", "how many rainy days in each month?". It's the most useful single tool in pandas, and most of what people call "analysis" is a groupby.

This lesson does new columns first, then counting and missing values, then groupby.

## Think of it like this
<!-- bite: 5e31becb-0645-43eb-9872-e9560cc848b7 -->

At the end of the month Mama Put wants to know: do Saturdays really sell more than Mondays? She takes her notebook pages and sorts them into seven piles, one per weekday. Then she adds up each pile and divides by the number of pages in it. Finally she writes the seven averages on one small card.

Sort into piles, work out each pile, write the results together. pandas calls that **split, apply, combine**, and `groupby` does all three in one line.

**Where the picture stops working.** She'd put the piles in Monday-to-Sunday order without thinking. pandas sorts the groups by their names, so the days come out A to Z: Friday, Monday, Saturday… You have to tell it the order you want.

## Terms used in this lesson
<!-- bite: ff239cdb-52ec-4645-b86d-ade30a0f3943 -->

1. **Derived column**: This is a new column worked out from other columns, like takings from plates.
2. **`.dt`**: This is pandas' set of date tools for a column of dates, like `.dt.month` and `.dt.year`.
3. **Bin**: This is a range of values given one name, like "busy" for 90 plates or more. `pd.cut` puts numbers into bins.
4. **value_counts**: This counts how many times each value appears in a column.
5. **NaN**: The letters stand for "not a number". It is how pandas marks a missing value.
6. **groupby**: This splits the rows into groups by a column's values, works out something for each group, and combines the answers.
7. **Aggregation**: This is turning many values into one, like a sum, a mean or a count. `.agg` does several at once.

## Step 1: a new column from old ones
<!-- bite: 2ac25b13-58f8-46ce-a70a-826ccca473e9 -->

Make `pandas_groups.py`. This time tell `read_csv` that the date column holds dates:

```python
df = pd.read_csv("data/mama_put_sales.csv", parse_dates=["date"])

df["naira"] = df["plates_sold"] * 1500                       # a new column, vectorised
df["month"] = df["date"].dt.month                            # the month number, taken from the date
```

`df["naira"] = …` makes a column that wasn't there. The right side is vectorised, as in NumPy: every day's plates times 1,500, in one go. Because `date` is now a real date, `.dt.month` can take the month number out of each one: 1 for January, up to 12. `.dt.year`, `.dt.day` and `.dt.day_name()` work the same way.

## Step 2: numbers into bands
<!-- bite: f9e49abb-0e2e-4ac3-86f8-8b5ff1279b23 -->

Mama Put doesn't think "63 plates". She thinks "a normal day". Add:

```python
df["level"] = pd.cut(df["plates_sold"], bins=[0, 59, 89, 200], labels=["quiet", "normal", "busy"])
print(df[["date", "plates_sold", "naira", "month", "level"]].head(3))
print(df["level"].value_counts())
```

`pd.cut` puts each number into a band. The edges `0, 59, 89, 200` make three bands: above 0 up to 59 is quiet, above 59 up to 89 is normal, above 89 up to 200 is busy. The first three rows come out like this:

```text
        date  plates_sold  naira  month   level
0 2024-01-01           61  91500      1  normal
1 2024-01-02           51  76500      1   quiet
2 2024-01-03           63  94500      1  normal
```

## Seeing the bands
<!-- bite: 1392db05-e16b-4a78-932f-c5b31b4be4ab -->

`value_counts()` counts each band: **435** normal days, **161** busy and **135** quiet.

![A number line of plates sold from 30 to 135, cut into three bands. Up to 59 is quiet, with 135 days. From 60 to 89 is normal, with 435 days. From 90 up is busy, with 161 days. The cut points 59 and 89 are marked, and each band shows its count.](../../images/dt-cut-levels.svg)

Each band counts the values on its right edge: 59 is quiet, 60 is normal. `value_counts()` lists the biggest count first, and `value_counts(normalize=True)` gives shares instead: normal is about 60% of days.

## Missing values
<!-- bite: 17b0590f-1f95-4f4f-b7d7-006af0205a33 -->

Real tables have holes: a day Mama Put forgot to write down. pandas marks a missing value as **NaN**. Our generated table has none, so make a tiny one in your notebook to see how it works:

```python
days = pd.DataFrame({"plates_sold": [61, None, 63], "rained": [0, 0, None]})
days.isna().sum()                                       # plates_sold 1, rained 1
days["plates_sold"].fillna(days["plates_sold"].median())  # the gap becomes 62
days.dropna()                                           # keeps only row 0, the full one
```

`isna()` gives True where a value is missing, and `.sum()` counts them per column: always check this first on a new table. `fillna` fills the gaps, here with the median of the values that are there, $(61 + 63) \div 2 = 62$. `dropna` throws away any row with a gap. Which to choose is a real decision, and [[machine-learning/03-working-with-data/01-missing-data-and-cleaning|Missing Data and Cleaning]] makes it properly. Our script just checks: it ends with `print("missing values:", df.isna().sum().sum())`, which prints 0.

## Step 3: groupby
<!-- bite: 71bd977d-1e39-4973-bac2-75e64a3770d6 -->

Now the big one. Add:

```python
print(df.groupby("rained")["plates_sold"].mean().round(1))
```

Read it left to right: split `df` into groups by `rained`, take the `plates_sold` column in each group, and find its mean. It prints:

```text
rained
0    79.1
1    62.8
Name: plates_sold, dtype: float64
```

The same two numbers the mask gave in NumPy 2, in one line, with the groups labelled. And it works for any column with any number of groups.

## Seeing split, apply, combine
<!-- bite: 840839d9-e391-4ece-b25d-929163406806 -->

Here is a groupby on `weekend`, drawn in its three stages.

![Split, apply, combine for df.groupby("weekend")["plates_sold"].mean(). Split: the 731 days are sorted into two piles, 523 weekdays with weekend 0 and 208 weekend days with weekend 1. Apply: the mean of each pile's plates, 67.9 and 93.3. Combine: a small table with the two groups as its index, 0 against 67.9 and 1 against 93.3.](../../images/dt-groupby.svg)

## Step 4: the weekday order trap
<!-- bite: cff3391d-a0b5-4e7c-9681-c465f205aa40 -->

Try it by weekday. Add this line:

```python
print(df.groupby("weekday")["plates_sold"].mean().round(1))  # careful: the days come out A to Z
```

```text
weekday
Friday       68.0
Monday       66.8
Saturday     94.1
Sunday       92.5
Thursday     68.6
Tuesday      66.8
Wednesday    69.2
Name: plates_sold, dtype: float64
```

The numbers are right but the order is alphabetical, which is useless for reading a week.

## Step 4: putting the days in order
<!-- bite: a859533d-c6ee-47e4-b138-f4c17d7ccd90 -->

Put the groups in your own order with `reindex`. Add:

```python
order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
print(df.groupby("weekday")["plates_sold"].mean().reindex(order).round(1))
```

Now it reads Monday 66.8 to Sunday 92.5. These are a touch different from NumPy 2's weekday averages (Monday 66.6 there) because NumPy used 104 whole weeks, 728 days, and pandas uses all 731.

## Step 5: several answers per group
<!-- bite: 2d79b523-5686-477d-91b7-2cd51adb51e2 -->

For a month-by-month table with two columns, use `.agg` and name each answer:

```python
by_month = df.groupby("month").agg(plates=("plates_sold", "mean"), rainy_days=("rained", "sum"))
print(by_month.round(1))
```

`plates=("plates_sold", "mean")` means "a column called `plates`, holding the mean of `plates_sold`". Summing `rained` (0s and 1s) counts the rainy days, the same trick as NumPy 1. Before you run it: which months do you expect to be lowest?

## Step 5: reading the months
<!-- bite: 1d9cc275-8c1f-4f8d-a0d0-644e8bcd5419 -->

It prints both years together, month by month:

```text
       plates  rainy_days
month
1        74.3           6
2        75.4           3
3        77.5           2
4        69.6          26
5        70.5          26
6        71.4          28
7        72.7          26
8        80.5           2
9        75.2          24
10       72.1          29
11       81.2           1
12       81.1           4
```

Look at the two columns together. The months with 24 to 29 rainy days, April to July and September to October, are exactly the months with the fewest plates. August is the dry break in the rainy season, and its plates jump straight back up. November and December are dry *and* late in the two years, when the business has grown.

## Step 6: the whole script
<!-- bite: 71619122-f2d3-4999-8559-84e892c7f4d1 -->

Here is `pandas_groups.py` in full:

```python
"""New columns and groupby on Mama Put's table: takings, months, busy levels, and averages by group."""
import pandas as pd

df = pd.read_csv("data/mama_put_sales.csv", parse_dates=["date"])

df["naira"] = df["plates_sold"] * 1500                       # a new column, vectorised
df["month"] = df["date"].dt.month                            # the month number, taken from the date
df["level"] = pd.cut(df["plates_sold"], bins=[0, 59, 89, 200], labels=["quiet", "normal", "busy"])
print(df[["date", "plates_sold", "naira", "month", "level"]].head(3))
print(df["level"].value_counts())

print(df.groupby("rained")["plates_sold"].mean().round(1))
print(df.groupby("weekday")["plates_sold"].mean().round(1))  # careful: the days come out A to Z

order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
print(df.groupby("weekday")["plates_sold"].mean().reindex(order).round(1))

by_month = df.groupby("month").agg(plates=("plates_sold", "mean"), rainy_days=("rained", "sum"))
print(by_month.round(1))
print("missing values:", df.isna().sum().sum())
```

Run `python pandas_groups.py`. Its output is the pieces shown in steps 2 to 5, then `missing values: 0`.

**Done when:** your counts are 435, 161 and 135, rain gives 79.1 against 62.8, Saturday is 94.1, and your month table matches the one above.

## Your project so far
<!-- bite: 69a4263e-1bb0-4c75-85cc-2c34e6317ddc -->

```text
mama-put-ml/
├── ...                  (everything from before)
├── pandas_look.py
└── pandas_groups.py     NEW: takings, month and level columns; counts; averages by rain, weekday and month
```

## Common mistakes
<!-- bite: 26e12b7c-3431-468a-a33e-21fb5fa20447 -->

1. **A loop to make a column.** `df["naira"] = df["plates_sold"] * 1500` does every row. A `for` loop over rows does the same job far slower.
2. **`.dt` on text.** `df["date"].dt.month` fails if `date` is still text. Use `parse_dates=["date"]` when you load, or `pd.to_datetime(df["date"])`.
3. **Trusting the group order.** groupby sorts by the group names. For weekdays and months-as-names, `reindex` to the order you mean.
4. **Forgetting missing values.** Means and sums skip NaN quietly. Check `df.isna().sum()` before trusting any average.

## Check your understanding
<!-- bite: 75cc2598-bc54-4541-acea-5b2f133e60ef -->

Try each one before you open the answer.

1. <!-- q: exact id="29e4a7fb" answer="[2400, 1200, 3000]" accept="2400, 1200, 3000|2400 1200 3000" -->
   A table has `cups = [8, 4, 10]` and `price = [300, 300, 300]`. What values does `df["cups"] * df["price"]` give?

   <details><summary>Answer</summary>

   2400, 1200 and 3000. The multiplication is vectorised: each row's cups times its price.

   </details>

2. <!-- q: mcq id="3af5b80c" -->
   `pd.cut(scores, bins=[0, 49, 69, 100], labels=["fail", "pass", "credit"])`. Which label does a score of 69 get?

   - [ ] fail
   - [x] pass
   - [ ] credit

   <details><summary>Answer</summary>

   pass. Each band includes its right edge: (49, 69] is pass, so 69 is in it. 70 would be credit.

   </details>

3. <!-- q: exact id="4b06c91d" answer="30" -->
   This is `df`:

   | shop | city | sales |
   |---|---|---|
   | A | Lagos | 20 |
   | B | Abuja | 50 |
   | C | Lagos | 40 |
   | D | Abuja | 10 |

   What is `df.groupby("city")["sales"].mean()` for Lagos?

   <details><summary>Answer</summary>

   30. The Lagos group is A and C, with sales 20 and 40: $(20 + 40) \div 2 = 30$. Abuja is $(50 + 10) \div 2 = 30$ too, by chance.

   </details>

4. <!-- q: exact id="5c17da2e" answer="2" accept="two" -->
   `df["temp"]` holds `[30, NaN, 28, NaN, 31]`. What is `df["temp"].isna().sum()`?

   <details><summary>Answer</summary>

   2. `isna()` gives True for the two missing values, and summing counts the Trues.

   </details>

5. <!-- q: mcq id="6d28eb3f" -->
   `df.groupby("weekday")["sales"].mean()` lists the days as Friday, Monday, Saturday, Sunday, … Why, and what fixes it?

   - [x] groupby sorts the groups by name; `.reindex(["Monday", "Tuesday", …])` puts them in week order
   - [ ] The data is in the wrong order; sort the table by date first
   - [ ] groupby lists groups in the order they first appear; nothing can change it

   <details><summary>Answer</summary>

   The first. The group labels are text, so they're sorted A to Z. Sorting the table first doesn't help; reindexing the result does.

   </details>

6. <!-- q: open id="7e39fc40" -->
   Describe what `df.groupby("month")["rained"].sum()` does, step by step, and what its answer means for Mama Put.

   <details><summary>Answer</summary>

   It splits the days into 12 groups, one per month; takes the `rained` column (1 for a rainy day, 0 for a dry one) in each group; adds it up; and combines the 12 sums into one Series labelled by month. Because rainy days are 1s, each sum is the number of rainy days in that month, across both years.

   </details>

## Before moving on
<!-- bite: 84057305-5d67-4ddd-93ca-54fe5ef8982f -->

A new column is one vectorised line: `df["naira"] = df["plates_sold"] * 1500`. `.dt` takes parts out of dates, `pd.cut` sorts numbers into named bands, and `value_counts` counts them. Missing values are NaN; check them with `isna().sum()`. `groupby` splits the rows into groups, applies something to each, and combines the answers; `.agg` gives several answers per group, and `reindex` fixes the order.

**Next:** [[machine-learning/02-python-and-data-tools/06-pandas-3/index|pandas 3: Joining, Sorting and Speed]]. Every number so far came from one table. Next, Mama Put raises her price in 2025, and that price lives in a second table you have to join to the first.

## Related
<!-- bite: e4cd914b-92ad-44e2-8193-2157283a22d9 -->

- [[data-analysis/02-sql-for-analysis|SQL for Analysis]]: groupby is SQL's `GROUP BY`
- [[machine-learning/03-working-with-data/01-missing-data-and-cleaning|Missing Data and Cleaning]]: what to do about the gaps
- [[machine-learning/03-working-with-data/02-feature-engineering-and-scaling|Feature Engineering and Scaling]]: new columns made for a model

## About this lesson
<!-- bite: f5ad9781-c0e9-462a-b01b-7852fc438cf5 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".

**Level:** Beginner. Part 2 of 3 on pandas, lesson 5 of section 02. **Covers:** derived columns, `.dt`, `pd.cut` and bins, `value_counts`, missing values with `isna`, `fillna` and `dropna`, `groupby` as split–apply–combine, the group order and `reindex`, and named aggregations with `.agg`. Written on 2026-12-03 from the middle of an older pandas note, on Mama Put's table. **Checked:** the band counts, the rain and weekday averages and the month table are asserted by `scripts/diagrams/ml_data_tools.py`. **Lab:** `pandas_groups.py` is in `labs/python/` beside this lesson ([on GitHub](https://github.com/kingsleydaprime/knowledgebase/tree/main/machine-learning/02-python-and-data-tools/05-pandas-2/labs/python)); `python3 labs/run.py pandas-2` makes the data, runs it, and checks this page still shows the same code.
