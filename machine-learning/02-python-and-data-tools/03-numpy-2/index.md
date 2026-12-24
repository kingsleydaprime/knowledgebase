---
id: 17719b04-b039-435d-8710-1f502ee7fe50
---

# NumPy 2: Masks, Axes and Broadcasting

**Masks, axes and broadcasting are the three NumPy ideas you'll use most after vectorising: picking items by a condition, working along rows or columns, and doing maths between arrays of different shapes.**

## Before you start
<!-- bite: d5a516cc-c2fd-495b-9319-568333ebbe97 -->

You should have finished [[machine-learning/02-python-and-data-tools/02-numpy-1/index|NumPy 1]], so you can load a column into an array, do vectorised maths on it, and count with a True/False array.

After this lesson you will be able to:

1. pick out the elements that pass a test with a mask, and combine tests with `&`, `|` and `~`;
2. turn one long array into a table with `reshape`, and add up along rows or columns with `axis`;
3. say when broadcasting lets two arrays of different shapes work together, and spot the view-versus-copy trap.

**What you'll have at the end:** `numpy_weeks.py`, which compares rainy and dry days, folds the two years into 104 weeks, finds the usual Monday to Sunday, and finds the busiest week.

## What masks, axes and broadcasting are
<!-- bite: 749fc66e-05d7-4653-91a9-c54fe8341455 -->

Mama Put's 731 days are now one long array. But her questions are about rainy days, and about Mondays against Saturdays. How do you ask those of an array?

A **mask** is a True/False array used to pick elements: "only the rainy days". An **axis** is a direction in a table of numbers, so you can add up "down each column" or "across each row". **Broadcasting** is NumPy's rule for doing maths between arrays of different shapes, like a whole table minus one row.

Each one is shown below on Mama Put's data, in that order.

## Think of it like this
<!-- bite: e2433725-5cdb-4726-9490-146f83c5cbc2 -->

Mama Put's notebook has a page for every week: seven columns, Monday to Sunday, and one row per week.

To answer "how does a usual Saturday go?", she runs her finger **down** the Saturday column. To answer "how was week 12?", she runs it **across** row 12. Those are the two axes.

And to see "how much better than usual was each day?", she writes the usual Monday-to-Sunday numbers on a strip of paper, and slides the strip down the page, taking it away from every week in turn. That strip, reused for every row, is broadcasting.

**Where the picture stops working.** She slides the strip by hand, one week at a time. NumPy never copies the strip 104 times. It just reads the same 7 numbers again for each row, which is why broadcasting is fast and uses almost no extra memory.

## Where we stopped
<!-- bite: 93ed177b-6823-4480-a990-f4b6211f14c3 -->

`numpy_basics.py` loads all 731 days of plates and works out totals, takings and busy days with no loops. All of it treated the days as one long row. Now we add the `rained` column, and give the array a second dimension: weeks.

## Terms used in this lesson
<!-- bite: 3f93ae7e-2996-4d38-a95e-b2948c681728 -->

1. **Mask**: This is a True/False array of the same shape as your data, used to pick out the elements where it's True.
2. **Boolean**: This is the type of a True/False value.
3. **reshape**: This gives the same numbers a new shape, like 728 numbers as 104 rows of 7.
4. **Axis**: This is a direction in an array. In a 2-D array, axis 0 runs down the rows and axis 1 runs across the columns.
5. **Broadcasting**: This is NumPy's rule for maths between arrays of different shapes: a dimension of size 1, or a missing one, is reused to match the other array.
6. **View**: This is a new array that looks at the same memory as another one. Changing a view changes the original.
7. **Copy**: This is a new array with its own memory. Changing it leaves the original alone.

## Step 1: rainy against dry, with a mask
<!-- bite: c4e230b5-9a36-465c-84ec-2a099b3042d9 -->

Make `numpy_weeks.py`. This time load two columns, `rained` (column 3) and `plates_sold` (column 6):

```python
cols = np.loadtxt("data/mama_put_sales.csv", delimiter=",", skiprows=1, usecols=(3, 6), dtype=int)
rained, plates = cols[:, 0], cols[:, 1]       # column 3 of the file is rained, column 6 is plates_sold
```

`cols` has shape `(731, 2)`. `cols[:, 0]` means "every row, column 0", so `rained` is the first column and `plates` the second.

Now the mask. `rained == 1` is an array of 731 True/False values. Put it inside the brackets, and you get only the elements where it's True:

```python
print("rainy days:", rained.sum(),
      "| rainy average:", plates[rained == 1].mean().round(1),
      "| dry average:", plates[rained == 0].mean().round(1))
```

It prints `rainy days: 177 | rainy average: 62.8 | dry average: 79.1`. The same numbers pandas' `groupby` found in [[machine-learning/01-foundations-of-ml/09-the-ml-toolkit/index|The ML Toolkit]].

## Seeing a mask
<!-- bite: 6884a750-e99c-44a6-a04f-38c76ebaba0a -->

Here is the mask on the first week. Thursday and Friday were rainy.

![The first week's plates, 61, 51, 63, 52, 53, 93 and 86, with the rained column under them: 0, 0, 0, 1, 1, 0, 0. The mask rained == 1 is False, False, False, True, True, False, False. Only Thursday's 52 and Friday's 53 sit under a True, so plates[rained == 1] keeps just those two, 52 and 53.](../../images/dt-boolean-mask.svg)

To combine tests, use `&` (and), `|` (or) and `~` (not), with brackets round each test: `plates[(rained == 1) & (plates > 50)]`. Python's own `and` and `or` don't work on arrays; they expect one True or False, not 731.

## Step 2: fold the days into weeks
<!-- bite: 5e70040e-3a3c-41fe-aa0b-7334eb0a719c -->

1 January 2024 was a Monday. So the first 728 days are exactly 104 weeks, each Monday to Sunday (the last 3 days of 2025 are left over). Add:

```python
weeks = plates[:728].reshape(104, 7)          # 104 whole weeks, each Monday to Sunday
print("weeks shape:", weeks.shape)
print(weeks[:3])
```

`reshape(104, 7)` keeps the same 728 numbers in the same order, and reads them as 104 rows of 7. It prints `weeks shape: (104, 7)` and the first three weeks:

```text
[[61 51 63 52 53 93 86]
 [63 62 54 53 65 77 83]
 [63 63 65 74 58 90 80]]
```

Row 0 is the first week from the last two lessons. `weeks[0, 5]` is row 0, column 5: Saturday of week 0, 93 plates. `weeks[:, 5]` is column 5 of every row: all 104 Saturdays.

## Step 3: down the columns, across the rows
<!-- bite: 8ca6c699-2b5e-48c9-a5d7-d364472c4a15 -->

Now the two axes. Add:

```python
print("Monday to Sunday averages:", weeks.mean(axis=0).round(1).tolist())
totals = weeks.sum(axis=1)                    # one total per week
print("busiest week:", totals.argmax(), "with", totals.max(), "plates")
```

`axis=0` runs **down** the rows, so you get one answer per column: the average of each weekday. `axis=1` runs **across** the columns, so you get one answer per row: each week's total. `argmax()` gives the position of the biggest value.

Before you run it: which weekdays do you expect to stand out? It prints `[66.6, 66.4, 69.0, 68.6, 68.0, 94.1, 92.5]`, the weekend about 25 plates up, just as the hidden rule says. The busiest week is week **86**, with **712** plates: the week of 25 August 2025, a payday week.

## Seeing the two axes
<!-- bite: 905ca883-ed1e-45cf-bf11-e9ded175f519 -->

Here are the first three weeks, with each axis drawn.

![The first three weeks as a 3 by 7 grid: 61, 51, 63, 52, 53, 93, 86; then 63, 62, 54, 53, 65, 77, 83; then 63, 63, 65, 74, 58, 90, 80. A downward arrow labelled axis=0 runs down the columns and gives one value per column. A sideways arrow labelled axis=1 runs across the rows and gives one total per row: 459, 457 and 493.](../../images/dt-axis-sums.svg)

Remember this one: **the axis you name is the one that disappears**. `axis=0` squashes the 104 rows, leaving 7 numbers. `axis=1` squashes the 7 columns, leaving 104.

## Step 4: broadcasting, the strip of paper
<!-- bite: e776aaa6-64a3-4993-8dce-dd8afc3bc9e9 -->

The usual week is `weeks.mean(axis=0)`, shape `(7,)`. How did each real day compare with its usual weekday? Add:

```python
usual = weeks.mean(axis=0)                    # shape (7,): the usual Monday, Tuesday, ...
extra = weeks - usual                         # (104, 7) minus (7,): broadcasting
print("week 0 against a usual week:", extra[0].round(1).tolist())
```

A `(104, 7)` table minus a `(7,)` row shouldn't work: the shapes don't match. But NumPy lines them up from the right: both end in 7, and the row has no first dimension, so it's reused for every one of the 104 rows. That's **broadcasting**. Week 0 prints `[-5.6, -15.4, -6.0, -16.6, -15.0, -1.1, -6.5]`: every day of the first week was below usual. Thursday and Friday, the two rainy days, were about 15 to 17 plates down, and so was Tuesday, which was dry: some days are just quiet.

## Seeing broadcasting
<!-- bite: f6b2fbbb-afc2-476c-ae57-b4112ccb39f2 -->

The rule, in one sentence: **line the shapes up from the right; each pair of sizes must be equal, or one of them must be 1 (or missing)**.

![Broadcasting weeks minus usual. On the left, the weeks table, 104 rows by 7 columns. In the middle, the usual row of 7 numbers, 66.6, 66.4, 69.0, 68.6, 68.0, 94.1, 92.5, drawn once in solid lines and then as faint dashed copies down the page, showing it is reused for every row without being copied. On the right, the result, another 104 by 7 table. Under it, the shapes lined up from the right: (104, 7) and (7,) match on 7, and the missing first size is filled by reuse.](../../images/dt-broadcasting.svg)

Shapes `(104, 7)` and `(104,)` would **fail**: lined up from the right, 7 and 104 don't match. To take each week's own average away from its row, you'd need shape `(104, 1)`.

## Step 5: scaling every day at once
<!-- bite: ba4d80c4-f7c6-43c0-b1a9-cac6162bc01b -->

You've already used broadcasting without knowing it. Remember the StandardScaler from [[machine-learning/01-foundations-of-ml/11-scikit-learn-2/index|scikit-learn 2]]: (value − mean) ÷ spread. In NumPy that's one line:

```python
z = (plates - plates.mean()) / plates.std()   # every day as "how many spreads from the average"
print("first three days scaled:", z[:3].round(2).tolist(), "| spread after:", z.std().round(2))
```

`plates.mean()` is one number, so it's broadcast to all 731 days, and so is `plates.std()`. The mean is 75.13 and the spread 17.44, so Monday's 61 becomes $(61 - 75.13) \div 17.44 = -0.81$. It prints `[-0.81, -1.38, -0.7]` and a spread of `1.0`. That's exactly what StandardScaler did inside.

## Step 6: the view trap
<!-- bite: c26edea1-52c3-4a2f-a57e-f3f9e7cd55a6 -->

One more thing, and it catches everybody once. A slice of an array is a **view**: it looks at the same memory, not a copy of it. The script ends with this, on purpose:

```python
first = weeks[0]                              # a view: the same memory as weeks, not a copy
first[0] = 0
print("after changing the view, weeks[0, 0] is", weeks[0, 0])
```

It prints `after changing the view, weeks[0, 0] is 0`. Changing `first` changed `weeks` too, and even `plates`, because `weeks` is a reshaped view of `plates`. That's why the trap is put last in the script. When you need a separate array, say so: `first = weeks[0].copy()`.

Python lists behave the other way: `week[0:3]` on a list is a copy. So the habit from the last lesson doesn't carry over.

## Step 7: the whole script
<!-- bite: ae7eceb4-220d-4a49-855d-1785fd0a3663 -->

Here is `numpy_weeks.py` in full:

```python
"""Mama Put's two years as 104 weeks of 7 days: masks, axes, broadcasting and views."""
import numpy as np

cols = np.loadtxt("data/mama_put_sales.csv", delimiter=",", skiprows=1, usecols=(3, 6), dtype=int)
rained, plates = cols[:, 0], cols[:, 1]       # column 3 of the file is rained, column 6 is plates_sold

print("rainy days:", rained.sum(),
      "| rainy average:", plates[rained == 1].mean().round(1),
      "| dry average:", plates[rained == 0].mean().round(1))

weeks = plates[:728].reshape(104, 7)          # 104 whole weeks, each Monday to Sunday
print("weeks shape:", weeks.shape)
print(weeks[:3])
print("Monday to Sunday averages:", weeks.mean(axis=0).round(1).tolist())
totals = weeks.sum(axis=1)                    # one total per week
print("busiest week:", totals.argmax(), "with", totals.max(), "plates")

usual = weeks.mean(axis=0)                    # shape (7,): the usual Monday, Tuesday, ...
extra = weeks - usual                         # (104, 7) minus (7,): broadcasting
print("week 0 against a usual week:", extra[0].round(1).tolist())

z = (plates - plates.mean()) / plates.std()   # every day as "how many spreads from the average"
print("first three days scaled:", z[:3].round(2).tolist(), "| spread after:", z.std().round(2))

first = weeks[0]                              # a view: the same memory as weeks, not a copy
first[0] = 0
print("after changing the view, weeks[0, 0] is", weeks[0, 0])
```

## Step 7: run it
<!-- bite: f5d74c54-e89f-4e14-99e5-8b2dccc89d6a -->

Run `python numpy_weeks.py`. It should print:

```text
rainy days: 177 | rainy average: 62.8 | dry average: 79.1
weeks shape: (104, 7)
[[61 51 63 52 53 93 86]
 [63 62 54 53 65 77 83]
 [63 63 65 74 58 90 80]]
Monday to Sunday averages: [66.6, 66.4, 69.0, 68.6, 68.0, 94.1, 92.5]
busiest week: 86 with 712 plates
week 0 against a usual week: [-5.6, -15.4, -6.0, -16.6, -15.0, -1.1, -6.5]
first three days scaled: [-0.81, -1.38, -0.7] | spread after: 1.0
after changing the view, weeks[0, 0] is 0
```

**Done when:** your output matches these lines.

## Your project so far
<!-- bite: f3cdd1ea-63ff-4b49-a204-3c01ff0942b3 -->

```text
mama-put-ml/
├── ...                  (everything from before)
├── numpy_basics.py
└── numpy_weeks.py       NEW: masks, 104 weeks, weekday averages, broadcasting, scaling, a view
```

## Common mistakes
<!-- bite: 35d32b67-0a9d-4418-a363-3845a27f736c -->

1. **`and` instead of `&`.** `plates[(rained == 1) and (plates > 50)]` fails with "the truth value of an array is ambiguous". Use `&`, with brackets round each test.
2. **The wrong axis.** If you expected 7 answers and got 104, you named the other axis. The axis you name disappears.
3. **Shapes that don't broadcast.** `(104, 7) - (104,)` fails. Line the shapes up from the right and check each pair.
4. **Changing a slice and losing the original.** A slice is a view. Use `.copy()` when you mean a separate array.

## Check your understanding
<!-- bite: 4239a4c1-b6f7-4676-bced-39628d279733 -->

Try each one before you open the answer.

1. <!-- q: exact id="6e2b9f40" answer="[30, 45]" accept="30, 45|30 45|[30 45]" -->
   `sales = np.array([12, 30, 8, 45])` and `hot = np.array([0, 1, 0, 1])`. What is `sales[hot == 1]`?

   <details><summary>Answer</summary>

   `[30 45]`. The mask `hot == 1` is `[False, True, False, True]`, so only the second and fourth elements are kept.

   </details>

2. <!-- q: exact id="7f3a0c51" answer="[5, 7, 9]" accept="5, 7, 9|5 7 9|[5 7 9]" -->
   `m = np.array([[1, 2, 3], [4, 5, 6]])`. What is `m.sum(axis=0)`?

   <details><summary>Answer</summary>

   `[5 7 9]`. `axis=0` runs down the rows, so each column is added up: $1 + 4$, $2 + 5$, $3 + 6$. The rows disappear.

   </details>

3. <!-- q: exact id="8a4b1d62" answer="[6, 15]" accept="6, 15|6 15|[6 15]" -->
   `m = np.array([[1, 2, 3], [4, 5, 6]])`. What is `m.sum(axis=1)`?

   <details><summary>Answer</summary>

   `[ 6 15]`. `axis=1` runs across the columns, so each row is added up: $1 + 2 + 3 = 6$ and $4 + 5 + 6 = 15$.

   </details>

4. <!-- q: mcq id="9b5c2e73" -->
   Which of these subtractions works by broadcasting? Choose all that apply.

   - [x] shape `(52, 7)` minus shape `(7,)`
   - [ ] shape `(52, 7)` minus shape `(52,)`
   - [x] shape `(52, 7)` minus shape `(52, 1)`
   - [x] shape `(52, 7)` minus a single number

   <details><summary>Answer</summary>

   All but the second. Line the shapes up from the right: `(7,)` matches 7; `(52, 1)` has a 1 that is reused across the 7 columns; a single number is reused everywhere. `(52,)` lines 52 up against 7, which don't match.

   </details>

5. <!-- q: exact id="ac6d3f84" answer="(12, 30)" accept="12, 30|(12,30)|12,30" -->
   A cold room logged its temperature 360 times, in a 1-D array. You `reshape` it into 12 rows. What shape do you get?

   <details><summary>Answer</summary>

   `(12, 30)`. 360 numbers in 12 rows means $360 \div 12 = 30$ per row. You could also write `reshape(12, -1)` and let NumPy work out the 30.

   </details>

6. <!-- q: open id="bd7e4095" -->
   `a = np.array([1, 2, 3, 4])`, then `b = a[:2]`, then `b[0] = 100`. What is `a` now, and why? How would you stop it?

   <details><summary>Answer</summary>

   `a` is `[100, 2, 3, 4]`. A slice of an array is a view of the same memory, so changing `b` changes `a`. Use `b = a[:2].copy()` to get a separate array.

   </details>

## Before moving on
<!-- bite: 028c2dd1-4635-4d11-963e-70063e930905 -->

A mask (`plates[rained == 1]`) picks the elements where a test is True; combine tests with `&`, `|` and `~`. `reshape` gives the same numbers a new shape, and `axis` names the direction that gets squashed: `axis=0` gives one answer per column, `axis=1` one per row. Broadcasting reuses a smaller array when the shapes, lined up from the right, are equal or 1. A slice is a view, not a copy.

**Next:** [[machine-learning/02-python-and-data-tools/04-pandas-1/index|pandas 1: Series, DataFrames and Selecting]]. NumPy needed us to remember that column 3 is `rained` and column 6 is `plates_sold`. pandas gives every column a name, and that's where the rest of this section lives.

## Related
<!-- bite: 54d0db4b-d8fe-4ffc-a3c8-56b09b0b3455 -->

- [[machine-learning/01-foundations-of-ml/11-scikit-learn-2/index|scikit-learn 2]]: StandardScaler, the scaling you just did by hand
- [[machine-learning/08-deep-learning/04-neural-network-fundamentals-1|Neural Network Fundamentals 1]]: broadcasting applies one layer to a whole batch at once
- [[machine-learning/03-working-with-data/index|Working with Data]]: masks used for cleaning

## About this lesson
<!-- bite: e2376ade-f632-4cee-b205-59604bac9ea6 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".

**Level:** Beginner to intermediate. Part 2 of 2 on NumPy, lesson 3 of section 02. **Covers:** masks and combining them, 2-D indexing, `reshape`, `axis`, broadcasting and its rule, scaling with broadcasting, and views versus copies. Written on 2026-12-03 from the second half of an older NumPy note, on Mama Put's two years folded into weeks. **Checked:** the rainy and dry averages, the first three weeks, the weekday averages, the busiest week, week 0's differences and the scaled days are asserted by `scripts/diagrams/ml_data_tools.py`. **Lab:** `numpy_weeks.py` is in `labs/python/` beside this lesson ([on GitHub](https://github.com/kingsleydaprime/knowledgebase/tree/main/machine-learning/02-python-and-data-tools/03-numpy-2/labs/python)); `python3 labs/run.py numpy-2` makes the data, runs it, and checks this page still shows the same code.
