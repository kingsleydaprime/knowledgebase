---
id: 9f4827cf-51a1-42a5-aa6d-e5286a781b79
---

# NumPy 1: Arrays and Vectorisation

In the last lesson, Python worked through the week's 7 numbers one at a time. That won't do for two years of days. So what does NumPy do differently?

## Before you start
<!-- bite: 6d8bed63-1853-4956-a8d5-bff5c4cde4b4 -->

You should have finished [[machine-learning/02-python-and-data-tools/01-python-for-data/index|Python for Data]], so you can read lists, slices and comprehensions. NumPy is already in your `.venv` from [[machine-learning/01-foundations-of-ml/08-setting-up-your-workspace/index|Setting Up Your Workspace]].

After this lesson you will be able to:

1. load a column of numbers into a NumPy array, and read its shape, type and number of dimensions;
2. do maths on every item at once, with no loop, and count items that pass a test;
3. say why an array is faster than a list, and measure the difference yourself.

**What you'll have at the end:** `numpy_basics.py`, which loads all 731 days of plates and works out totals, takings and busy days without a single loop, then times itself against plain Python.

## Where we stopped
<!-- bite: 292da2e2-cfb7-4569-be82-bf94a4d96321 -->

`first_week.py` reports Mama Put's first week with plain Python lists. Every calculation went through the week one number at a time. Now we take the whole `plates_sold` column, all 731 days, and do the same jobs the NumPy way.

## What NumPy is
<!-- bite: bc4343b0-1130-4f9f-812a-728bbcd47ff8 -->

NumPy is a Python library for storing long lists and grids of numbers, and doing maths on all of them at once. You met it briefly in [[machine-learning/01-foundations-of-ml/09-the-ml-toolkit/index|The ML Toolkit]], where one `*` multiplied 731 days by ₦1,500.

Almost every data tool in Python sits on NumPy: pandas keeps its columns in NumPy arrays, scikit-learn turns your table into one before it learns, and a photo on your phone is a grid of numbers just like it. This lesson shows what an array is, and why it's so much faster than a list.

## Think of it like this
<!-- bite: 415d2d7e-5c96-4b50-9e05-1bab5b4c8edd -->

A Python list is like a sack. You can put anything in it: a yam, a phone, a bag of rice. To price everything in the sack, you take out each item, look at what it is, and write a price on it, one by one.

A NumPy array is like a crate of identical bottles in fixed slots. Every slot holds the same kind of thing, in the same size, side by side. Because of that, a machine can stamp every bottle in one pass, without checking what each one is.

**Where the picture stops working.** A crate has a fixed number of slots and only takes bottles. That part is true of arrays too: they hold one type and don't grow. But the "machine" isn't magic. It's a fast loop written in C, hidden inside NumPy, still going item by item, just millions of times faster than Python.

## Terms used in NumPy
<!-- bite: 975dc788-bcad-4b42-9007-8b361ff3dc9b -->

1. **Array**: This is also called an **ndarray** (n-dimensional array). It is NumPy's grid of numbers, all of one type.
2. **Element**: This is one value inside an array.
3. **Shape**: This is the size of the array along each direction, written as a tuple. 731 days in a row is shape `(731,)`.
4. **dtype**: This is short for data type. It is the type every element shares, such as `int64` (whole numbers) or `float64` (decimals).
5. **ndim**: This is the number of dimensions: 1 for a row of numbers, 2 for a table.
6. **Vectorised**: This describes an operation that works on the whole array at once, instead of in a Python loop.
7. **Element-wise**: This describes an operation done to each element separately, matching up positions: the first with the first, the second with the second.

## Step 1: load the plates
<!-- bite: fab0572f-77fe-4d7b-afde-336adc3904f6 -->

Make `numpy_basics.py` in `mama-put-ml`, and start it like this:

```python
import numpy as np

plates = np.loadtxt("data/mama_put_sales.csv", delimiter=",", skiprows=1, usecols=6, dtype=int)

print("shape:", plates.shape, "| dtype:", plates.dtype, "| ndim:", plates.ndim)
print("first week:", plates[:7])
```

`np.loadtxt` reads a text file of numbers. `delimiter=","` says the columns are split by commas, `skiprows=1` skips the header line, `usecols=6` takes only column 6 (counting from 0, that's `plates_sold`), and `dtype=int` says they're whole numbers.

It prints `shape: (731,) | dtype: int64 | ndim: 1`: one row of 731 whole numbers. And slicing works just like a list: `plates[:7]` is `[61 51 63 52 53 93 86]`, the week from the last lesson. Notice NumPy prints arrays with spaces, not commas.

## Seeing a list and an array
<!-- bite: 5dc50118-08b8-40f3-92b0-365f8d1b8567 -->

Why does it matter that every element shares one dtype? Look at how each one is stored.

![On the left, a Python list of the first four days: four slots, each holding an arrow to a separate box somewhere else in memory, and each box holds a type label (int) as well as its number, 61, 51, 63 and 52. On the right, a NumPy array of the same days: one solid block of memory with 61, 51, 63 and 52 packed side by side, and a single label for the whole block, dtype int64, 8 bytes each.](../../images/dt-list-vs-array.svg)

A list stores arrows to objects scattered around memory, and every object carries its own type. An array is one block of raw numbers, packed side by side, with one dtype for the lot. NumPy can run straight down that block without checking anything. That's the crate.

## Making arrays by hand
<!-- bite: 9d3a278c-daa5-4908-ab5f-24f0a2d42496 -->

You can also make arrays yourself. Try these in your notebook:

```python
np.array([61, 51, 63])      # from a list: array([61, 51, 63])
np.zeros(3)                 # array([0., 0., 0.])
np.arange(0, 10, 2)         # like range: array([0, 2, 4, 6, 8])
np.linspace(0, 1, 5)        # 5 evenly spaced: array([0.  , 0.25, 0.5 , 0.75, 1.  ])
```

Because an array holds one type, NumPy has to choose. `np.array([61, 51.5])` becomes `array([61. , 51.5])`: the 61 is turned into a decimal so both fit. Mix numbers and text, `np.array([61, "Mon"])`, and everything becomes text, so maths on it fails. Remember this one: **one array, one type**.

## Step 2: maths on every day at once
<!-- bite: d0b54d8b-655f-4fc7-b3a0-4cf12c410495 -->

In the last lesson, the takings needed a comprehension that went through the list. Add these lines to your script:

```python
print("total:", plates.sum(), "| average:", plates.mean().round(1), "| from", plates.min(), "to", plates.max())

naira = plates * 1500                        # every day times 1,500, with no loop
print("takings, first week:", naira[:7].tolist())
print("takings, two years:", naira.sum(), "naira")
```

`plates * 1500` multiplies **every** element by 1,500 and gives back a new array of 731 takings. There's no `for` anywhere. That's **vectorised** maths. `.sum()`, `.mean()`, `.min()` and `.max()` work on the whole array too. `.tolist()` turns an array back into a plain list, just so it prints with commas.

## Seeing vectorised maths
<!-- bite: d06935c8-2e4a-44dc-bb33-72b69607f725 -->

Here is what one `*` does to the first week, compared with the loop from last lesson.

![The first week, 61, 51, 63, 52, 53, 93 and 86, as a row of seven boxes. A single arrow labelled times 1500, all at once, turns the whole row into 91,500, 76,500, 94,500, 78,000, 79,500, 139,500 and 129,000. Underneath, the plain Python loop is drawn as seven separate small arrows, one per day, labelled one at a time.](../../images/dt-vectorised.svg)

Two arrays of the same shape work element-wise too: `a + b` adds the first to the first, the second to the second, and so on. You'll use that in the next lesson.

## Step 3: count the busy days
<!-- bite: c17983bf-7ba6-4c44-bdfb-9c649b8572eb -->

Comparisons are vectorised as well. Add one more line:

```python
print("days of 100 plates or more:", (plates >= 100).sum())
```

`plates >= 100` doesn't give one True or False. It gives an array of 731 of them, one per day. And when you add up True and False, True counts as 1 and False as 0, so `.sum()` counts the days that passed: **61** days of 100 plates or more, in two years.

Before reading on: how would you count the days under 50? (`(plates < 50).sum()`.)

## Step 4: time it
<!-- bite: 73b11b9c-33f4-4e4f-8511-8d2821878db5 -->

"NumPy is faster" is a claim, so measure it. The last part of the script makes a much bigger array, the two years repeated 1,000 times, and times the same job both ways:

```python
big = np.tile(plates, 1000)                  # the two years repeated 1,000 times: 731,000 days
start = time.perf_counter()
slow = [p * 1500 for p in big.tolist()]      # plain Python: one number at a time
loop_s = time.perf_counter() - start
start = time.perf_counter()
fast = big * 1500                            # NumPy: the whole array in one go
numpy_s = time.perf_counter() - start
```

`time.perf_counter()` reads a precise clock, so the difference between two readings is how long the code between them took. Put `import time` at the top of the script, next to `import numpy as np`.

Why the gap? The list version runs Python's loop, which checks each item's type and makes a new Python object for every answer. The NumPy version runs one C loop down one block of same-type numbers. Same job, far less work per number.

## Step 5: the whole script
<!-- bite: 2870de5c-67e2-4089-9af0-93744be9931a -->

Here is `numpy_basics.py` in full:

```python
"""Mama Put's plates as a NumPy array: its shape and type, and maths on every day at once."""
import time

import numpy as np

plates = np.loadtxt("data/mama_put_sales.csv", delimiter=",", skiprows=1, usecols=6, dtype=int)

print("shape:", plates.shape, "| dtype:", plates.dtype, "| ndim:", plates.ndim)
print("first week:", plates[:7])
print("total:", plates.sum(), "| average:", plates.mean().round(1), "| from", plates.min(), "to", plates.max())

naira = plates * 1500                        # every day times 1,500, with no loop
print("takings, first week:", naira[:7].tolist())
print("takings, two years:", naira.sum(), "naira")
print("days of 100 plates or more:", (plates >= 100).sum())

big = np.tile(plates, 1000)                  # the two years repeated 1,000 times: 731,000 days
start = time.perf_counter()
slow = [p * 1500 for p in big.tolist()]      # plain Python: one number at a time
loop_s = time.perf_counter() - start
start = time.perf_counter()
fast = big * 1500                            # NumPy: the whole array in one go
numpy_s = time.perf_counter() - start
print(f"731,000 days: list {loop_s * 1000:.0f} ms, NumPy {numpy_s * 1000:.1f} ms, about {loop_s / numpy_s:.0f} times faster")
```

## Step 5: run it
<!-- bite: fca11bd6-8b5e-4dc1-9ed7-7530ce1c09cf -->

Run `python numpy_basics.py` in `mama-put-ml`. The first six lines should be exactly these:

```text
shape: (731,) | dtype: int64 | ndim: 1
first week: [61 51 63 52 53 93 86]
total: 54920 | average: 75.1 | from 37 to 131
takings, first week: [91500, 76500, 94500, 78000, 79500, 139500, 129000]
takings, two years: 82380000 naira
days of 100 plates or more: 61
```

The last line depends on your computer, so yours will differ. It should look something like `731,000 days: list 40 ms, NumPy 1.0 ms, about 40 times faster`. Whatever your numbers, the NumPy time should be many times smaller.

**Done when:** your first six lines match, and your timing line shows NumPy well ahead. Note down your own "times faster": that's a measured result, on your machine.

## Your project so far
<!-- bite: 74d1f88e-a49c-4bce-b4b6-70b32863e22e -->

```text
mama-put-ml/
├── data/
│   └── mama_put_sales.csv
├── ...                  (everything from before)
├── first_week.py
└── numpy_basics.py      NEW: 731 days as an array, totals, takings, busy days, and a timing
```

## Common mistakes
<!-- bite: 7c15bb0f-cf35-41f1-a8e0-1436276a0806 -->

1. **Writing a `for` loop over an array.** It works, but it throws away the speed. If you're looping over a NumPy array, there's almost always a vectorised way.
2. **Mixing types by accident.** One text value in a column of numbers turns the whole array into text.
3. **Expecting commas.** `print(plates[:7])` shows `[61 51 63 …]`. It's still an array; use `.tolist()` if you want a list.
4. **Counting with `len` instead of `sum`.** `len(plates >= 100)` is 731, the number of answers. `.sum()` counts the Trues.

## Check your understanding
<!-- bite: 44b1c6cf-ee99-4638-b8e1-57c57aa6cd8b -->

Try each one before you open the answer.

1. <!-- q: exact id="0d4c7a19" answer="[1000, 2400, 600]" accept="1000, 2400, 600|1000 2400 600|[1000 2400 600]" -->
   `cups = np.array([5, 12, 3])`. Each cup of zobo costs ₦200. What does `cups * 200` give?

   <details><summary>Answer</summary>

   `[1000 2400 600]`. The multiplication is vectorised: each element is multiplied by 200.

   </details>

2. <!-- q: exact id="1e9b6f2d" answer="(365,)" accept="365|(365, )" -->
   A file has one year of daily temperatures, 365 numbers, loaded into a 1-D array `t`. What is `t.shape`?

   <details><summary>Answer</summary>

   `(365,)`. A 1-D array's shape is a tuple with one number in it, and the comma shows it's a tuple.

   </details>

3. <!-- q: exact id="2a7d3e81" answer="3" accept="three" -->
   `orders = np.array([4, 12, 9, 15, 2, 11])`. What is `(orders > 10).sum()`?

   <details><summary>Answer</summary>

   3. `orders > 10` gives `[False, True, False, True, False, True]`, and summing counts each True as 1.

   </details>

4. <!-- q: mcq id="3b5f9c04" -->
   What dtype does `np.array([7, 2.5, 3])` have?

   - [ ] `int64`, because most of the numbers are whole
   - [x] `float64`, because one decimal makes them all decimals
   - [ ] Each element keeps its own type

   <details><summary>Answer</summary>

   `float64`. An array holds one type, so NumPy picks one that fits every value: 7 becomes 7.0.

   </details>

5. <!-- q: mcq id="4c8a2d77" -->
   Why is `big * 1500` on a NumPy array much faster than `[p * 1500 for p in big_list]`?

   - [x] NumPy runs one C loop over a block of same-type numbers; Python checks each item and makes a new object for each answer
   - [ ] NumPy uses the GPU automatically
   - [ ] NumPy skips some of the numbers

   <details><summary>Answer</summary>

   The first. Both still go through every number, but NumPy's loop is compiled C over raw numbers of one type. No GPU is involved, and nothing is skipped.

   </details>

6. <!-- q: open id="5d1e8b36" -->
   In your own words, what does "vectorised" mean, and why does an array need all its elements to be one type for it to work?

   <details><summary>Answer</summary>

   A vectorised operation works on the whole array at once, written as one expression like `plates * 1500`, with the looping done inside NumPy's fast compiled code. It needs one type because the fast loop treats the array as one block of identical-sized numbers: it doesn't stop to check what each element is, which is only safe if they're all the same kind.

   </details>

## Before moving on
<!-- bite: 24918100-4d6c-43b0-ab0c-9b5949ebeb54 -->

A NumPy array is one block of numbers of one dtype, with a shape like `(731,)`. Maths and comparisons on it are vectorised: one expression handles every element, in compiled C, with no Python loop. Summing a True/False array counts the Trues. On your own machine you measured how much faster that is.

**Next:** [[machine-learning/02-python-and-data-tools/03-numpy-2/index|NumPy 2: Masks, Axes and Broadcasting]]. So far the array is one long row. Next you pick out the rainy days with a mask, fold the two years into 104 weeks, and ask questions of each weekday.

## Related
<!-- bite: ae558ba4-724f-45eb-b885-6ff0875e0aca -->

- [[languages/06-python/14-performance-and-the-runtime|Performance and the Runtime]]: why plain Python loops are slow
- [[machine-learning/07-linear-algebra-calculus-and-optimisation/01-linear-algebra/index|Linear Algebra]]: the vectors and matrices that arrays hold
- [[machine-learning/02-python-and-data-tools/01-python-for-data/index|Python for Data]]: the list version of the same jobs

## About this lesson
<!-- bite: bd06ac79-e308-4ac6-9d99-cd50f6e0a097 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".

**Level:** Beginner. Part 1 of 2 on NumPy, lesson 2 of section 02. **Covers:** arrays, shape, dtype and ndim, making arrays, one type per array, vectorised maths and comparisons, counting with a True/False array, and measuring the speed against a list. Rewritten on 2026-12-03 from an older NumPy note, split into two parts, on Mama Put's data. **Checked:** the totals, takings and the count of 61 busy days are asserted by `scripts/diagrams/ml_data_tools.py`; the timing is measured on your machine, so no number is promised. **Lab:** `numpy_basics.py` is in `labs/python/` beside this lesson ([on GitHub](https://github.com/kingsleydaprime/knowledgebase/tree/main/machine-learning/02-python-and-data-tools/02-numpy-1/labs/python)); `python3 labs/run.py numpy-1` makes the data, runs it, and checks this page still shows the same code.
