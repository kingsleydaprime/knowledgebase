---
id: 21efb445-ce52-4705-b21c-84b065762857
---

# Python for Data

Every program in section 01 was Python, but we never stopped to look at the language itself. So what does Python look like when it's working with data?

## Before you start
<!-- bite: cd09aa90-4ba7-4d1b-a1e3-aa4cb33b630b -->

You should have finished [[machine-learning/01-foundations-of-ml/11-scikit-learn-2/index|scikit-learn 2]], so your `mama-put-ml` folder has its data, its `.venv` and the scripts from section 01. You don't need to know any Python beyond what you typed there. If you've never programmed at all, [[programming-fundamentals/05-variables-and-types|Variables and Types]] and the two lessons after it are a short warm-up.

After this lesson you will be able to:

1. pick out one item, or a run of items, from a list, and say why the first item is number 0;
2. turn a loop into a one-line comprehension, and use `zip`, `enumerate`, unpacking and f-strings;
3. say what `/`, `//` and `%` each give you, and why a type hint doesn't stop a wrong value.

**What you'll have at the end:** `first_week.py`, which reports Mama Put's first week of sales using nothing but plain Python.

## Where we stopped
<!-- bite: 783ff724-1529-44d7-91fa-62ccd783fc27 -->

In section 01 you made two years of Mama Put's sales, trained your first models on them, and compared them fairly on 2025. You typed every line, but most of it was copied: `df[["weekend", "rained"]]`, `{name:>12}`, `for name, model in models.items()`. This section slows down and teaches the tools those lines use, starting with Python itself.

## What Python for data is
<!-- bite: e811954d-2e67-4975-b7a0-0d959a09451f -->

Python for data is the way people use the Python language to load, clean, study and chart data. Remember from [[machine-learning/01-foundations-of-ml/09-the-ml-toolkit/index|The ML Toolkit]] that Python is the glue: the heavy work happens in fast libraries underneath, and your Python just tells them what to do.

So you don't need all of Python. You need a handful of habits that show up in almost every data script: lists and slices, comprehensions, dictionaries, unpacking and f-strings. This lesson teaches each one on Mama Put's first week.

## Think of it like this
<!-- bite: d21a33a7-967d-4160-99f8-e8609158e64c -->

Mama Put lines up seven coolers of jollof on her counter, one for each day of the week. She numbers them from the left, but she starts counting at **0**: cooler 0 is Monday's, cooler 6 is Sunday's. To say "the weekend coolers", she says "from cooler 5, up to cooler 7": she stops *before* 7, because there is no cooler 7.

A Python list is that row of coolers. Each item has a number, starting from 0, and you can pick one cooler or a run of them.

**Where the picture stops working.** Real coolers stay where you put them. A Python list can grow, shrink and be rearranged in one line, and the numbers shift when it does.

## Terms used in Python for data
<!-- bite: d6e87880-ea14-432a-b19b-6ccbcf86315f -->

1. **List**: This is an ordered collection of values in square brackets, like `[61, 51, 63]`. You can change it after you make it.
2. **Index**: This is an item's position in a list. The first item is at index 0.
3. **Slice**: This is a run of items taken from a list, written `list[start:stop]`. It includes `start` and stops just before `stop`.
4. **Comprehension**: This is a one-line way to build a new list from an old one, like `[p * 1500 for p in week]`.
5. **Dictionary**: This is also called a **dict**. It is a collection of pairs, each a key and its value, like `{"Sat": 93}`.
6. **Tuple**: This is like a list in round brackets, `(51, 93)`, which can't be changed after it's made.
7. **f-string**: This is a string with `f` in front, where anything in `{ }` is worked out and put into the text.
8. **Type hint**: This is a note in a function's first line saying what type a value should be, like `plates: int`. Python doesn't check it.

## Step 1: the week as a list
<!-- bite: 2a722458-71ac-4d8f-b2af-848625a6dc3e -->

Make a new file, `first_week.py`, in `mama-put-ml`. Start it with Mama Put's first week, the first seven rows of `data/mama_put_sales.csv`:

```python
days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
week = [61, 51, 63, 52, 53, 93, 86]          # plates sold, 1 to 7 January 2024

print("first day:", week[0], "| last day:", week[-1])
```

`week[0]` is the first item, 61. A negative index counts from the end: `week[-1]` is the last item, 86, and `week[-2]` is the one before it.

## Seeing the indexes
<!-- bite: 24d4fc01-f24e-498c-9f58-fe4d463ea407 -->

Every item has two numbers: its index from the front, and its negative index from the back.

![Mama Put's first week as seven boxes in a row: Mon 61, Tue 51, Wed 63, Thu 52, Fri 53, Sat 93 and Sun 86. Above them the indexes 0 to 6; below them the negative indexes minus 7 to minus 1. The Sat and Sun boxes are outlined in orange and labelled week[5:7], the slice that starts at 5 and stops before 7.](../../images/dt-list-slicing.svg)

## Slicing: a run of days
<!-- bite: 4882000c-b2e3-4ff7-b6b1-32d26794d749 -->

Add this line under the first `print`:

```python
print("weekend:", week[5:7])
```

`week[5:7]` starts at index 5 and stops **before** index 7, so you get `[93, 86]`: Saturday and Sunday. That "stop before" rule means `week[0:3]` is exactly 3 items, and `week[3:7]` carries on from where it ended, with no day counted twice.

You can leave a number out. `week[:3]` starts from the beginning, `week[5:]` goes to the end, and `week[-2:]` is "the last two". A third number is a step: `week[::2]` takes every second day, and `week[::-1]` gives the whole week backwards.

Before reading on: what is `week[1:4]`? (It's `[51, 63, 52]`: indexes 1, 2 and 3.)

## Step 2: comprehensions
<!-- bite: 2a66d6c5-6528-4a0d-bbe3-7e6944e6e944 -->

Mama Put charges ₦1,500 a plate. To get each day's takings, you could write a loop:

```python
naira = []
for p in week:
    naira.append(p * 1500)
```

Python has a shorter way that says the same thing, and data code uses it everywhere. Add these lines to your script:

```python
naira = [p * 1500 for p in week]             # every day's takings, in one line
busy = [p for p in week if p >= 70]          # keep only the busy days
```

Read the first one as "`p * 1500`, for each `p` in `week`". That's a **comprehension**. Add `if` at the end and it keeps only the items that pass: `busy` is `[93, 86]`.

## Seeing a comprehension
<!-- bite: 80d157b7-56f9-4b5b-88a9-174cf388392b -->

Here is what each comprehension does to the week, item by item.

![Two comprehensions on the week 61, 51, 63, 52, 53, 93, 86. The first, p times 1500 for p in week, turns every day into naira: 91,500, 76,500, 94,500, 78,000, 79,500, 139,500 and 129,000. The second, p for p in week if p is at least 70, keeps only 93 and 86 and drops the five days under 70.](../../images/dt-comprehension.svg)

A dictionary has its own comprehension, with a key and a value: `{d: p for d, p in zip(days, week)}`. The next step uses it.

## Step 3: dictionaries and zip
<!-- bite: 89631f96-7651-41e6-b768-ab0ab767cfe5 -->

A list remembers order, but you have to know the index. "How many plates on Saturday?" is easier with names. Add:

```python
by_day = {d: p for d, p in zip(days, week)}  # a dictionary: day name -> plates
print("Saturday sold", by_day["Sat"])
```

`zip(days, week)` walks down both lists together, giving pairs: `("Mon", 61)`, `("Tue", 51)`, and so on. The comprehension turns each pair into a key and its value. Now `by_day["Sat"]` is 93.

## Step 4: unpacking and f-strings
<!-- bite: 12498c7c-9619-4f14-8ca3-60a97996a55e -->

Python lets you give several names at once, which is called **unpacking**:

```python
lowest, highest = min(week), max(week)
print(f"total {sum(week)}, average {sum(week) / len(week):.1f}, from {lowest} to {highest}")
```

The right side makes two values, and the left side names them, in order. You've already used this without noticing: `for name, model in models.items()` in scikit-learn 2 unpacked each pair.

The `f` in front of the string makes it an **f-string**: everything in `{ }` is worked out and put into the text. `:.1f` after a value means "one decimal place", so the average, $459 \div 7 = 65.571…$, prints as `65.6`.

## Step 5: plates into pots
<!-- bite: ccd8b789-6cb0-4595-8d7b-39d1820636eb -->

One pot cooks 12 plates. How many pots does Monday's 61 plates need? Python has three kinds of division, and each gives a different answer:

1. `61 / 12` is `5.083…`: ordinary division, always a decimal.
2. `61 // 12` is `5`: **floor division**, the whole number of full pots.
3. `61 % 12` is `1`: the **remainder**, the plates left over.

So 5 full pots, with 1 plate left over, and that plate still needs a pot: 6 pots. The script's last loop works this out for every day:

```python
for i, (d, p) in enumerate(zip(days, week)):
    pots = p // 12 + (1 if p % 12 else 0)    # a pot holds 12 plates; a part-full pot still needs cooking
    print(f"{i}  {d}  {p:>3} plates  {pots} pots")
```

`enumerate` gives each item's index as well, so `i` counts 0, 1, 2… `(1 if p % 12 else 0)` adds a pot only when the remainder isn't 0. And `{p:>3}` lines the numbers up on the right, 3 characters wide.

## Seeing the pots
<!-- bite: fa6edca8-816e-4e8d-bf18-1f9f414c00bf -->

Here is Monday worked as a picture: 61 plates, 12 to a pot.

![61 plates split into pots of 12: five full pots of 12 make 60, labelled 61 // 12 = 5, and one more pot holds the 1 plate left over, labelled 61 % 12 = 1. Six pots in all. Underneath, 61 / 12 = 5.083 is the plain division, which doesn't tell you the number of pots directly.](../../images/dt-pots.svg)

## Step 6: the whole script
<!-- bite: 66e74956-4e27-4aee-a6ec-8511f6355715 -->

Here is `first_week.py` in full. Check yours against it:

```python
"""Mama Put's first week, with nothing but plain Python: lists, slices, comprehensions, zip and f-strings."""
days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
week = [61, 51, 63, 52, 53, 93, 86]          # plates sold, 1 to 7 January 2024

print("first day:", week[0], "| last day:", week[-1])
print("weekend:", week[5:7])

naira = [p * 1500 for p in week]             # every day's takings, in one line
busy = [p for p in week if p >= 70]          # keep only the busy days
print("takings:", naira)
print("busy days:", busy)

by_day = {d: p for d, p in zip(days, week)}  # a dictionary: day name -> plates
print("Saturday sold", by_day["Sat"])

lowest, highest = min(week), max(week)
print(f"total {sum(week)}, average {sum(week) / len(week):.1f}, from {lowest} to {highest}")

for i, (d, p) in enumerate(zip(days, week)):
    pots = p // 12 + (1 if p % 12 else 0)    # a pot holds 12 plates; a part-full pot still needs cooking
    print(f"{i}  {d}  {p:>3} plates  {pots} pots")
```

## Step 6: run it
<!-- bite: f462f96d-bd85-4e4b-a592-9cc5fa12a8fa -->

Run it from `mama-put-ml`, with `(.venv)` on. It uses nothing outside Python itself:

```bash
python first_week.py
```

It should print:

```text
first day: 61 | last day: 86
weekend: [93, 86]
takings: [91500, 76500, 94500, 78000, 79500, 139500, 129000]
busy days: [93, 86]
Saturday sold 93
total 459, average 65.6, from 51 to 93
0  Mon   61 plates  6 pots
1  Tue   51 plates  5 pots
2  Wed   63 plates  6 pots
3  Thu   52 plates  5 pots
4  Fri   53 plates  5 pots
5  Sat   93 plates  8 pots
6  Sun   86 plates  8 pots
```

**Done when:** your output matches these lines exactly.

## Small surprises from other languages
<!-- bite: 80f689ca-777c-4587-a652-2cf6e608c9e6 -->

If you've used another language, these will catch you at least once:

1. **Counting starts at 0**, and `range(7)` gives 0 to 6, not 1 to 7.
2. **Empty things count as false.** `if busy:` is true when the list has anything in it, and false when it's empty. You'll see `if not df.empty:` in pandas code for the same reason.
3. **Type hints aren't checked.** `def naira(plates: int) -> int:` says `plates` should be a whole number, but `naira(2.5)` runs anyway and gives `3750.0`. Hints help you and your editor read the code; Python ignores them while running it.
4. **No compile step.** A typo in a line deep inside your script is only found when Python reaches that line. That's one reason data people run code in small pieces and look at the result.

## The workflow: look, change, look
<!-- bite: 497477aa-57d0-4871-aafe-007cbe267507 -->

That last point is the habit that matters most. Data work isn't "write a long program, run it once". It's a tight loop: load a little, **look** at it, change it, look again. You did exactly that in [[machine-learning/01-foundations-of-ml/09-the-ml-toolkit/index|The ML Toolkit]] with `df.head()` and `df.shape`, and the notebook from [[machine-learning/01-foundations-of-ml/08-setting-up-your-workspace/index|Setting Up Your Workspace]] exists for this loop. When something works, it moves into a script like `first_week.py`.

But notice what we did with the takings: a list of 7 numbers, and Python touched each one in turn. Fine for a week. Mama Put has 731 days, and real datasets have millions of rows. Plain Python lists are too slow for that, and that is why NumPy exists.

## Your project so far
<!-- bite: 1bf58ff8-fec8-4a15-abb1-cfb20fcba32b -->

```text
mama-put-ml/
├── .venv/
├── data/
│   └── mama_put_sales.csv
├── notebooks/
│   └── explore.ipynb
├── plots/
│   └── plates_over_time.png
├── check_setup.py
├── compare_models.py
├── explore.py
├── first_model.py
├── first_week.py        NEW: lists, slices, comprehensions, a dict, f-strings and pots
├── make_data.py
├── requirements.txt
└── scaled_knn.py
```

## Common mistakes
<!-- bite: 9c53e90a-daa0-4e16-9a2a-63c4a9402004 -->

1. **Off by one at the end of a slice.** `week[5:6]` is only Saturday. The stop number is never included.
2. **`/` when you meant `//`.** `61 / 12` is `5.083…`, not a number of pots.
3. **A comprehension that's too clever.** If it needs two `for`s and an `if` to read, write the loop instead. Short and clear beats short.
4. **Changing a list while you loop over it.** Removing items from `week` inside `for p in week:` skips items. Build a new list with a comprehension instead.

## Check your understanding
<!-- bite: 53bcd53d-34e6-46e6-a228-b319276762c1 -->

Try each one before you open the answer.

1. <!-- q: exact id="5a1c0e92" answer="[1800, 2000]" accept="1800, 2000|1800,2000" -->
   `prices = [1500, 1800, 2000, 2500]`. What is `prices[1:3]`?

   <details><summary>Answer</summary>

   `[1800, 2000]`. The slice starts at index 1 (1800, the second item) and stops before index 3, so it takes indexes 1 and 2.

   </details>

2. <!-- q: mcq id="b7e3d4a1" -->
   `cups = [12, 30, 18, 25]`. What is `cups[-1]`?

   - [ ] 12
   - [ ] 18
   - [x] 25
   - [ ] An error, because indexes can't be negative

   <details><summary>Answer</summary>

   25. A negative index counts from the end, and $-1$ is the last item.

   </details>

3. <!-- q: exact id="c2f81b37" answer="[55, 72, 90]" accept="55, 72, 90|55,72,90" -->
   `sales = [40, 55, 72, 38, 90]`. What is `[s for s in sales if s > 50]`?

   <details><summary>Answer</summary>

   `[55, 72, 90]`. The comprehension keeps each item that passes `s > 50`, in the same order. 40 and 38 are dropped.

   </details>

4. <!-- q: exact id="d94e6a05" answer="5" accept="five" -->
   A suya seller packs 8 sticks to a pack. Today she has 37 sticks. How many packs does she need if a part-full pack still counts as a pack? (In Python: `37 // 8`, plus 1 if `37 % 8` isn't 0.)

   <details><summary>Answer</summary>

   5. `37 // 8` is 4 full packs, and `37 % 8` is 5 sticks left over, which need one more pack.

   </details>

5. <!-- q: gap id="e1a7f3c8" answers="zip;enumerate" -->
   Fill in the gaps. To walk down two lists side by side, giving pairs, you use ___. To get each item's index as well as the item, you use ___.

   <details><summary>Answer</summary>

   `zip`, then `enumerate`. `zip(days, week)` gives `("Mon", 61)` and so on; `enumerate(week)` gives `(0, 61)`, `(1, 51)` and so on.

   </details>

6. <!-- q: mcq id="f6b2c9d4" -->
   `def naira(plates: int) -> int: return plates * 1500`. What happens when you call `naira(2.5)`?

   - [ ] Python stops with a type error, because 2.5 isn't an `int`
   - [x] It runs and returns `3750.0`
   - [ ] It rounds 2.5 to 2 and returns `3000`

   <details><summary>Answer</summary>

   It runs and returns `3750.0`. Type hints are notes for people and editors; Python doesn't check them when the code runs.

   </details>

## Before moving on
<!-- bite: 093f73f3-f2e7-4d2f-99d2-46f1ea8719a3 -->

Lists count from 0, and a slice `[start:stop]` stops before `stop`. Comprehensions build a new list in one line, with an optional `if` to filter. `zip` pairs lists up, `enumerate` adds the index, unpacking names several values at once, and f-strings put values into text. `/` divides, `//` gives the whole part and `%` the remainder. Type hints aren't checked.

**Next:** [[machine-learning/02-python-and-data-tools/02-numpy-1/index|NumPy 1: Arrays and Vectorisation]]. Plain lists handle a week. For two years, and for the millions of rows real data has, you need arrays that do the maths on everything at once.

## Related
<!-- bite: 7b976390-b0d9-4523-95b7-34be5a4aecc3 -->

- [[languages/06-python/index|Python]]: the whole language, beyond what data code needs
- [[machine-learning/01-foundations-of-ml/08-setting-up-your-workspace/index|Setting Up Your Workspace]]: notebooks, scripts and the `.venv`
- [[data-science/04-exploratory-data-analysis|Exploratory Data Analysis]]: the look, change, look loop, done as a method

## About this lesson
<!-- bite: 346ca65e-9602-44e4-acc6-af49bfbdfadb -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".

**Level:** Beginner. Lesson 1 of section 02. **Covers:** lists, indexes and negative indexes, slicing, list and dictionary comprehensions, `zip`, `enumerate`, unpacking, f-strings, `/`, `//` and `%`, truthiness, type hints, and the look–change–look workflow. Rewritten on 2026-12-03 from an older note (which also covered the environment, now in Setting Up Your Workspace) to the course standard, on Mama Put's first week. **Checked:** the week's numbers (459, 65.6, the takings and the pots) are asserted by `scripts/diagrams/ml_data_tools.py`. **Lab:** `first_week.py` is in `labs/python/` beside this lesson ([on GitHub](https://github.com/kingsleydaprime/knowledgebase/tree/main/machine-learning/02-python-and-data-tools/01-python-for-data/labs/python)); `python3 labs/run.py python-for-data` runs it and checks this page still shows the same code.
