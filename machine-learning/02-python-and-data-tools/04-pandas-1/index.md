---
id: 0288fc02-c972-4d6f-8d49-153cceb373d7
---

# pandas 1: Series, DataFrames and Selecting

pandas gives every column a name. So what is it, and how do you pick out the rows and columns you want?

## Before you start
<!-- bite: 66b78263-39cb-4031-b606-32a1d5677b8a -->

You should have finished [[machine-learning/02-python-and-data-tools/03-numpy-2/index|NumPy 2]], so you know arrays, masks and axes. You've already used pandas a little in [[machine-learning/01-foundations-of-ml/09-the-ml-toolkit/index|The ML Toolkit]]: `read_csv`, `head`, `shape` and `groupby`.

After this lesson you will be able to:

1. say what a Series and a DataFrame are, and what the index is;
2. take a first look at any table with `shape`, `dtypes` and `describe`;
3. pick columns, rows by label with `.loc`, rows by position with `.iloc`, and rows that pass a test.

**What you'll have at the end:** `pandas_look.py`, which describes Mama Put's table and picks out her rainy weekends and her biggest days.

## Where we stopped
<!-- bite: e03d6052-7bdb-4fb7-ab89-671674869d9b -->

`numpy_weeks.py` compared rainy and dry days, and folded the two years into weeks. It worked, but only because we knew which column number held what. From here on we use pandas, where columns have names and rows have labels.

## What pandas is
<!-- bite: 471c46f5-011c-4af0-93e2-6be45b3de81b -->

pandas is a Python library for working with tables of data, the kind of rows and columns you see in a spreadsheet. You use it to load a file, look at it, pick out the rows and columns you need, add new columns and add things up by group. If you've ever sorted or filtered a result sheet in Excel, pandas does the same jobs in code.

Underneath, each column is a NumPy array, so everything from the last two lessons still works: vectorised maths, masks, `.sum()`. pandas adds names on top. This lesson is about the table itself and picking from it; the next two add columns, groups and joins.

## Think of it like this
<!-- bite: 9f7f179a-5d1b-45c5-a455-e1257007ced8 -->

Mama Put's notebook is a table. Each line is one day. Across the top she has written headings: date, weekday, rained, plates. And down the left margin she has numbered the lines, 0, 1, 2…

When she says "the plates column", she runs her finger down one heading. When she says "line 5", she finds the number 5 in the margin. When she says "every rainy Saturday", she runs down the page and ticks the lines that fit.

That's pandas. The whole page is a **DataFrame**, one column is a **Series**, and the numbers in the margin are the **index**.

**Where the picture stops working.** The margin numbers in her notebook never change. In pandas, the index is a label, not a position: if you sort the rows or filter some out, each row keeps its label, so the label 5 may no longer be the sixth row. That difference is the whole reason `.loc` and `.iloc` both exist.

## Terms used in pandas
<!-- bite: eac6e7b7-5313-4029-ad40-6992268b5f22 -->

1. **DataFrame**: This is pandas' table: rows and named columns, where each column can have its own type.
2. **Series**: This is one column of a DataFrame: a NumPy array with labels on it.
3. **Index**: This is the set of row labels down the left of a DataFrame or Series. After `read_csv`, it's 0, 1, 2…
4. **dtype**: This is the type of one column, as in NumPy: `int64`, `float64`, or `object` (or `str` in pandas 3) for text.
5. **`.loc`**: This picks rows and columns by their **labels**: the index label and the column name.
6. **`.iloc`**: This picks rows and columns by their **positions**, counting from 0, like a list.
7. **Boolean selection**: This is picking rows with a True/False Series, a mask, just as in NumPy.

## Step 1: load and look
<!-- bite: 5c482fe0-e385-407e-b19b-c3e93840aad3 -->

Make `pandas_look.py` in `mama-put-ml`:

```python
import pandas as pd

df = pd.read_csv("data/mama_put_sales.csv")

print(df.shape)
print(df.dtypes)
print(df["plates_sold"].describe().round(1))
```

These three lines are the first look at any new table. `df.shape` is `(731, 7)`: 731 rows, 7 columns.

## Step 1: the column types
<!-- bite: 5807211c-8265-44ae-bb04-fab45d28b687 -->

`df.dtypes` gives each column's type:

```text
date            object
weekday         object
weekend          int64
rained           int64
temp_c         float64
payday_week      int64
plates_sold      int64
dtype: object
```

`object` means text (pandas 3 shows `str` instead). Notice `date` is text too: pandas doesn't guess dates unless you ask. You'll ask in the next lesson.

## Step 1: what describe tells you
<!-- bite: dc47ae7a-232c-44f0-9c41-732d4ba2a5f7 -->

`describe()` gives a summary of one column in eight numbers:

```text
count    731.0
mean      75.1
std       17.5
min       37.0
25%       63.0
50%       74.0
75%       88.0
max      131.0
Name: plates_sold, dtype: float64
```

`count` is how many values aren't missing. `mean` and `std` are the average and the spread. `25%`, `50%` and `75%` are the **quartiles**: a quarter of days sold 63 or fewer, half sold 74 or fewer, three quarters 88 or fewer. The `50%` line is the median.

The spread here is 17.5, but NumPy gave 17.44 in the last lesson. Same data, so why? pandas divides by $n - 1$ (the sample spread), and NumPy by $n$. With 731 days the difference is tiny, but now you know where it comes from.

## Seeing a DataFrame
<!-- bite: 9b211657-058c-4655-bdd9-218110a186de -->

Here are the parts of Mama Put's table, named.

![The first five rows of Mama Put's DataFrame, with columns date, weekday, weekend, rained, temp_c, payday_week and plates_sold. The column headings along the top are labelled columns. The numbers 0 to 4 down the left are labelled the index. The plates_sold column, 61, 51, 63, 52 and 53, is outlined in orange and labelled one Series: df["plates_sold"]. The whole table is labelled the DataFrame, df.](../../images/dt-dataframe-anatomy.svg)

## Step 2: picking columns
<!-- bite: 198fc421-8ef5-431f-b852-730f9badf206 -->

Add:

```python
plates = df["plates_sold"]                      # one column: a Series
print(type(plates).__name__, "of", len(plates), "values")
```

It prints `Series of 731 values`. Remember the brackets from [[machine-learning/01-foundations-of-ml/10-scikit-learn-1/index|scikit-learn 1]]: one name in single brackets gives a Series, and a list of names in double brackets gives a DataFrame. `df[["date", "plates_sold"]]` is a smaller table with just those two columns.

## Step 3: picking rows, by label and by position
<!-- bite: 26901a56-c949-4731-8392-7fbfd3f2ec26 -->

Now rows. pandas has two ways in, and they look almost the same:

```python
print(df.loc[5, "plates_sold"])                 # by label: the row labelled 5, the column named plates_sold
print(df.iloc[5, 6])                            # by position: row number 5, column number 6
print(df.loc[0:2, ["date", "plates_sold"]])     # rows labelled 0 to 2 (2 included), two columns
```

Both of the first two print **93**: Saturday 6 January. Here the label 5 is also the sixth row, because nothing has been sorted or removed yet. The third prints three rows:

```text
         date  plates_sold
0  2024-01-01           61
1  2024-01-02           51
2  2024-01-03           63
```

Look carefully: `.loc[0:2]` **includes** row 2. With labels, pandas includes the end. `.iloc[0:2]` uses positions and stops before 2, like a list. Remember this one.

## Seeing loc and iloc
<!-- bite: a474ccf2-791b-468c-8eb3-f729a3110da9 -->

The difference shows once the rows are sorted. Here are three of Mama Put's days, sorted from most plates to fewest.

![The same three-row table, sorted by plates_sold so the index labels read 2, 0, 1 from top to bottom, with plates 63, 61 and 51. On the left, df.loc[0] points to the row labelled 0, which is now in the middle, 61 plates: loc finds the label. On the right, df.iloc[0] points to the top row, labelled 2, 63 plates: iloc counts positions from the top.](../../images/dt-loc-iloc.svg)

So `.loc` follows the label wherever the row goes, and `.iloc` just counts from the top. When in doubt, use `.loc` with names: your code still means the same thing after the table is sorted or filtered.

## Step 4: rows that pass a test
<!-- bite: 06f5617e-8c75-44f5-9419-04b8e3a1854a -->

The selection you'll use most is the same mask idea as NumPy, with names. Add:

```python
rainy_weekends = df.loc[(df["rained"] == 1) & (df["weekend"] == 1)]
print(len(rainy_weekends), "rainy weekend days, averaging", rainy_weekends["plates_sold"].mean().round(1))
print(df.loc[df["plates_sold"] >= 125, ["date", "weekday", "plates_sold"]])
```

`df["rained"] == 1` is a True/False Series, one per day. `&` joins two tests, with brackets round each, just as in NumPy. Put the mask in `.loc[…]` and you get only the rows where it's True; add a list of names after a comma and you get only those columns too.

There were **49** rainy weekend days, and they averaged **82.3** plates: lower than a normal weekend, higher than a normal rainy day. And only three days ever reached 125 plates:

```text
           date weekday  plates_sold
300  2024-10-27  Sunday          127
608  2025-08-31  Sunday          128
727  2025-12-28  Sunday          131
```

All Sundays, and all at the end of the month. Notice the index on the left: 300, 608, 727. The rows kept their labels from the full table.

## Step 5: the whole script
<!-- bite: 797ef48e-26f3-4daa-911e-cf4e3602b263 -->

Here is `pandas_look.py` in full:

```python
"""A proper look at Mama Put's table with pandas: Series, DataFrames, and picking rows and columns."""
import pandas as pd

df = pd.read_csv("data/mama_put_sales.csv")

print(df.shape)
print(df.dtypes)
print(df["plates_sold"].describe().round(1))

plates = df["plates_sold"]                      # one column: a Series
print(type(plates).__name__, "of", len(plates), "values")

print(df.loc[5, "plates_sold"])                 # by label: the row labelled 5, the column named plates_sold
print(df.iloc[5, 6])                            # by position: row number 5, column number 6
print(df.loc[0:2, ["date", "plates_sold"]])     # rows labelled 0 to 2 (2 included), two columns

rainy_weekends = df.loc[(df["rained"] == 1) & (df["weekend"] == 1)]
print(len(rainy_weekends), "rainy weekend days, averaging", rainy_weekends["plates_sold"].mean().round(1))
print(df.loc[df["plates_sold"] >= 125, ["date", "weekday", "plates_sold"]])
```

Run `python pandas_look.py`. Its output is the pieces shown in steps 1 to 4, in that order.

**Done when:** you see `(731, 7)`, the describe numbers above, `93` twice, `49 rainy weekend days, averaging 82.3`, and the three Sundays.

## Your project so far
<!-- bite: 33d722fe-e451-4687-a971-17f5adb6ea7d -->

```text
mama-put-ml/
├── ...                  (everything from before)
├── numpy_weeks.py
└── pandas_look.py       NEW: shape, dtypes, describe, .loc, .iloc, rainy weekends, the biggest days
```

## Common mistakes
<!-- bite: 7b8cd449-01db-400d-abc0-7d38a0f5cee4 -->

1. **Expecting `.loc[0:2]` to stop before 2.** Labels include the end; positions (`.iloc`) don't.
2. **`and` instead of `&`.** Same as NumPy: use `&`, `|`, `~`, with brackets round each test.
3. **Changing a selection in two steps.** `df[df["rained"] == 1]["plates_sold"] = 0` may change a temporary copy and leave `df` alone, with a `SettingWithCopyWarning`. Do it in one `.loc`: `df.loc[df["rained"] == 1, "plates_sold"] = 0`.
4. **Trusting `.iloc` after sorting.** Positions change when rows move. Labels don't.

## Check your understanding
<!-- bite: 7b7fc3fc-bf2c-481d-b78f-e7777fb59616 -->

Try each one before you open the answer.

1. <!-- q: mcq id="c3e8a1f5" -->
   `df` is a table of 200 shops. What is `df["price"]`?

   - [x] A Series: one column, with the index as its labels
   - [ ] A DataFrame with one column
   - [ ] A plain Python list

   <details><summary>Answer</summary>

   A Series. Single brackets with one name give one column. `df[["price"]]`, with double brackets, would give a one-column DataFrame.

   </details>

2. <!-- q: exact id="d4f9b2a6" answer="3" accept="three" -->
   `df` has the default index 0, 1, 2, … How many rows does `df.loc[4:6]` give?

   <details><summary>Answer</summary>

   3: the rows labelled 4, 5 and 6. With labels, `.loc` includes the end.

   </details>

3. <!-- q: exact id="e5a0c3b7" answer="2" accept="two" -->
   `df` has the default index 0, 1, 2, … How many rows does `df.iloc[4:6]` give?

   <details><summary>Answer</summary>

   2: the rows at positions 4 and 5. With positions, `.iloc` stops before the end, like a list.

   </details>

4. <!-- q: exact id="f6b1d4c8" answer="88" -->
   A column's `describe()` shows `25%  40`, `50%  55` and `75%  88`. Three quarters of the values are at or below what number?

   <details><summary>Answer</summary>

   88. The `75%` line is the third quartile: three quarters of the values are at or below it.

   </details>

5. <!-- q: exact id="07c2e5d9" answer="2" accept="two" -->
   This is `df`:

   | | shop | city | sales |
   |---|---|---|---|
   | 0 | A | Lagos | 120 |
   | 1 | B | Ibadan | 80 |
   | 2 | C | Lagos | 60 |
   | 3 | D | Lagos | 150 |

   How many rows does `df.loc[(df["city"] == "Lagos") & (df["sales"] > 100)]` give?

   <details><summary>Answer</summary>

   2: shops A (120) and D (150). C is in Lagos but sold only 60, and B isn't in Lagos.

   </details>

6. <!-- q: open id="18d3f6ea" -->
   After `df = df.sort_values("sales")`, why might `df.loc[0]` and `df.iloc[0]` give different rows?

   <details><summary>Answer</summary>

   Sorting moves the rows but each keeps its index label. `df.loc[0]` finds the row whose label is 0, wherever it now sits. `df.iloc[0]` takes whichever row is now first, which is the one with the smallest sales. They're only the same row if that happens to be the row labelled 0.

   </details>

## Before moving on
<!-- bite: 19c95212-5e7f-4dfa-8c1f-55d666d1c3f9 -->

A DataFrame is a table with named columns and an index of row labels; each column is a Series. `shape`, `dtypes` and `describe()` are the first look at any table. `df["col"]` gives a Series and `df[["a", "b"]]` a smaller DataFrame. `.loc` picks by label (and includes the end), `.iloc` by position (and doesn't), and a mask inside `.loc` picks the rows that pass a test.

**Next:** [[machine-learning/02-python-and-data-tools/05-pandas-2/index|pandas 2: New Columns and groupby]]. So far we've only looked at the columns Mama Put wrote down. Next you make new ones, like takings and the month, and answer questions about whole groups of days at once.

## Related
<!-- bite: ee1942cb-a49f-446b-97ab-2ba91ddc8020 -->

- [[machine-learning/02-python-and-data-tools/03-numpy-2/index|NumPy 2]]: masks, the idea behind boolean selection
- [[data-analysis/02-sql-for-analysis|SQL for Analysis]]: the same selections written as `SELECT … WHERE`
- [[machine-learning/03-working-with-data/index|Working with Data]]: pandas on messier data

## About this lesson
<!-- bite: 0a733c40-2c2e-40b8-a4db-a322b9dfc228 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".

**Level:** Beginner. Part 1 of 3 on pandas, lesson 4 of section 02. **Covers:** Series, DataFrame and the index, a first look with `shape`, `dtypes` and `describe`, the quartiles, picking columns, `.loc` and `.iloc`, boolean selection, and the one-step `.loc` assignment. Rewritten on 2026-12-03 from the first part of an older pandas note, split into three parts, on Mama Put's table. **Checked:** the describe numbers, row 5's 93 plates, the 49 rainy weekend days averaging 82.3 and the three days of 125 or more are asserted by `scripts/diagrams/ml_data_tools.py`. **Lab:** `pandas_look.py` is in `labs/python/` beside this lesson ([on GitHub](https://github.com/kingsleydaprime/knowledgebase/tree/main/machine-learning/02-python-and-data-tools/04-pandas-1/labs/python)); `python3 labs/run.py pandas-1` makes the data, runs it, and checks this page still shows the same code.
