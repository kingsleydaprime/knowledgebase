---
id: 05ae479f-82ee-42d4-8c2c-8fe83c184f68
---

# Missing Data & Cleaning

Cleaning is fixing messy data before a model learns from it.

## Before you start
<!-- bite: f37328b4-3daa-4bc3-912f-00b97ef18569 -->

You should be able to load a table into pandas ([[machine-learning/02-python-and-data-tools/04-pandas-1/index|pandas 1]]) and know the mean, the median and the quartiles ([[mathematics/05-probability-statistics/01-descriptive-statistics/01-descriptive-statistics|Descriptive Statistics]] and [[mathematics/05-probability-statistics/02-dispersion-and-cumulative-frequency/01-dispersion|Dispersion]]).

After this lesson you will be able to:

- count missing values and choose between dropping and filling them;
- fill a gap with the mean or the median, and say which is safer;
- flag outliers with the 1.5 × IQR rule;
- take cleaning statistics from the training set only.

## What data cleaning is
<!-- bite: bd6ff2ba-afa7-433a-bbd7-db1ec0178589 -->

Real datasets are messy — missing values, duplicate rows, inconsistent formatting, outright errors. A model trained on dirty data learns the mess along with (or instead of) the real pattern, so cleaning is usually the least glamorous, highest-leverage step in the whole pipeline — before any [[machine-learning/07-linear-algebra-calculus-and-optimisation/03-optimization|training]] happens at all.

Next: why missing values break things, then the ways to handle them.

## Why missing data breaks things by default
<!-- bite: 81f9504d-d20e-42fc-9251-fea6a1fee63d -->

Most ML code assumes every feature has a value for every row — a matrix with a gap in it isn't a valid input to the [[04-matrix-multiplication|matrix multiplications]] that a model runs on. Missing values have to be explicitly handled before training, not just ignored and hoped away.

## Strategies for handling missing values
<!-- bite: 31264723-6cac-45fb-ab68-a52a60491044 -->

```python
import pandas as pd
df = pd.DataFrame({"age": [25, None, 31, 40], "income": [50000, 60000, None, 80000]})

df.isna().sum()          # count missing values per column — always check this first
df.dropna()               # drop any row with a missing value — simplest, loses data
df["age"].fillna(df["age"].mean())     # fill with the column mean — simple, works for numeric data
df["age"].fillna(df["age"].median())   # median — more robust to outliers than mean
df["age"].fillna(method="ffill")       # forward-fill — carries the last known value forward, common for time series
```

## Choosing a strategy for missing values
<!-- bite: a32293b7-7970-4db2-8470-6ebed5f749fe -->

Each way of handling missing values has a cost. Here is when to use which.

- **Drop rows/columns** — simplest, but wastes data, and can bias the dataset if missingness isn't random (e.g. if higher earners are more likely to skip the income question, dropping those rows skews the remaining data).
- **Impute with mean/median** — fast and reasonable for numeric data missing at random; median is more robust when the column has outliers.
- **Impute with a model** — predict the missing value from the other features using a separate small model; more accurate, more complex, usually only worth it when missingness is substantial and important.
- **Add a "was this missing" indicator column** — sometimes the fact that a value was missing is itself informative (a skipped survey question can correlate with the answer), and a plain imputed value throws that signal away.

## Worked example 1: mean or median for a missing income
<!-- bite: f4940fc2-b1f0-48ba-bc8d-b0ba3538c83c -->

Five people gave their income, in thousands: 40, 45, 50, 55 and 410. A sixth left it blank.

**The mean:** $\frac{40 + 45 + 50 + 55 + 410}{5} = \frac{600}{5} = 120$.

**The median:** the middle of 40, 45, 50, 55, 410 when sorted, which is 50.

Filling the blank with 120 says the sixth person earns more than four of the five people we know about, only because of the one income of 410. The median, 50, sits among the typical incomes. When a column has outliers, fill with the median.

## Seeing example 1
<!-- bite: bd10d045-6432-4a11-87a6-34f7e21edc54 -->

The single income of 410 drags the mean far to the right of the crowd.

![Incomes 40, 45, 50, 55 and 410 on a number line. The median, 50, sits in the cluster; the mean, 120, sits in empty space to its right.](../images/dc-ex1-mean-median.svg)

## Worked example 2: drop the rows or drop the column?
<!-- bite: f8827f8d-7793-4aee-b8af-27aff6a2d186 -->

A table of six people has an age and a phone number. Age is missing in row 2. Phone is missing in rows 1, 3, 4 and 5.

**`df.dropna()`** drops every row with any missing value: rows 1, 2, 3, 4 and 5. Only row 6 is left: 1 row of 6.

**`df.drop(columns="phone").dropna()`** first drops the mostly-empty phone column. Now only row 2 is missing a value (its age), so 5 rows of 6 are left.

When one column is mostly empty and you can do without it, dropping the column loses far less than dropping the rows. Filling row 2's age, as in example 1, would keep all 6.

## Seeing example 2
<!-- bite: 3306d5a5-7e20-4ef6-b38b-77225ae430d4 -->

The red cells are the gaps. Most of them sit in one column.

![Six rows; age is missing in row 2 and phone in rows 1, 3, 4 and 5. dropna() keeps 1 row; dropping the phone column first keeps 5.](../images/dc-ex2-dropna.svg)

## Worked example 3: fill the test set with training statistics
<!-- bite: cbca6c0a-07bf-4425-a0ec-f9d5ce407fd7 -->

The training set has ages 22, 28, 30 and 40. The test set has ages 50, a blank and 60.

**Step 1: compute the fill value on the training set.** $\frac{22 + 28 + 30 + 40}{4} = \frac{120}{4} = 30$.

**Step 2: apply it unchanged to the test set.** The blank becomes 30.

The test set's own mean, $\frac{50 + 60}{2} = 55$, is the wrong fill value. It uses the test data to prepare the test data, so information about the test set leaks into the evaluation. The same rule holds for a median, a category list or any other cleaning statistic.

## Seeing example 3
<!-- bite: e117f2fb-026f-4d6d-9618-483dc168324f -->

The fill value travels one way only: from the training set to the test set.

![Training ages 22, 28, 30, 40 have mean 30, and the blank test age is filled with 30, not with 55, the mean of the test ages 50 and 60.](../images/dc-ex3-train-stats.svg)

## Duplicates and inconsistent formatting
<!-- bite: 93fe3b17-8a2c-49bc-bed9-5a1a34a44bee -->

```python
df.duplicated().sum()        # count exact duplicate rows
df.drop_duplicates()

df["country"].unique()       # eyeball inconsistent categories: "USA", "U.S.A.", "usa" all meaning the same thing
df["country"] = df["country"].str.strip().str.lower()   # basic normalization
```

Duplicate rows silently give some data points more influence than others during training (the model effectively sees them more than once); inconsistent category spellings silently fragment what should be one category into several, diluting the signal for all of them.

## Outliers
<!-- bite: f92256fa-1491-4fbd-b8f4-21247f1faf92 -->

An outlier is a value far outside the normal range for a feature — sometimes a genuine rare event, sometimes a data entry error (an age of 200, a negative price). Deciding which it is matters: a genuine outlier might be exactly the case the model needs to learn about; an entry error should be fixed or removed. Visualizing a feature's distribution (a histogram, a box plot) before training is the fastest way to catch entry errors early, rather than discovering them as unexplained bad predictions later.

A common way to flag them is the **1.5 × IQR rule** ([[mathematics/05-probability-statistics/02-dispersion-and-cumulative-frequency/01-dispersion|Dispersion]]). Find the quartiles $Q_1$ and $Q_3$ and their gap, $\text{IQR} = Q_3 - Q_1$. Any value below $Q_1 - 1.5 \times \text{IQR}$ or above $Q_3 + 1.5 \times \text{IQR}$ is worth a closer look.

## Worked example 4: flagging an outlier with the IQR rule
<!-- bite: 67815be9-005d-4bbf-97ec-efe100988469 -->

Ages from a sign-up form: 20, 22, 24, 26, 28, 30, 32, 200. Here each quartile is the median of one half.

**Step 1: quartiles.** Lower half 20, 22, 24, 26: $Q_1 = \frac{22 + 24}{2} = 23$. Upper half 28, 30, 32, 200: $Q_3 = \frac{30 + 32}{2} = 31$.

**Step 2: IQR.** $\text{IQR} = 31 - 23 = 8$, and $1.5 \times 8 = 12$.

**Step 3: fences.** Lower fence $23 - 12 = 11$; upper fence $31 + 12 = 43$.

Only 200 lies outside 11 to 43. Nobody signing up is 200 years old, so it is an entry error: fix it if you can find the right value, or set it to missing and handle it like any other gap. The rule only flags values to look at; it doesn't prove they are wrong.

## Seeing example 4
<!-- bite: 459e0a7c-fc94-48d9-8f34-e7be669ddc32 -->

The green band runs from fence to fence. One age sits far outside it.

![Ages 20 to 32 cluster inside the band from 11 to 43, with Q1 = 23 and Q3 = 31. The age 200 sits far outside and is flagged.](../images/dc-ex4-iqr.svg)

## Gotchas
<!-- bite: 6bd34db8-a55b-4585-86b0-3f62a9324f13 -->

- **Never clean the test/validation set using statistics computed on the test set itself** — imputing a missing value in the test set using the test set's own mean, for instance, leaks information about the test set into evaluation. Always compute cleaning statistics (mean, median, category lists) on the training set only, then apply them unchanged to validation/test data (see [[03-train-val-test-splits|train-val-test-splits]]).
- Dropping rows with missing data can silently bias a dataset if the missingness isn't random — always check whether missing values correlate with other features before defaulting to dropping them.
- "The model performs badly" is very often actually "the data going in is messier than assumed" — checking data quality is usually a faster diagnostic step than immediately suspecting the model or training setup.

## Check your understanding
<!-- bite: 18e995d4-63f2-4806-842f-d83496d926c4 -->

Try each one before you open the answer.

1. <!-- q: mcq id="7d802617" -->
   The income column has a few huge values (outliers) and some missing ones. Which fill value is the safer choice?

   - [ ] The mean
   - [x] The median
   - [ ] Zero

   <details><summary>Answer</summary>

   The median. A few huge values drag the mean up, but they barely move the median. Zero would invent a fake income.

   </details>

2. <!-- q: exact id="eb67ec92" answer="2" accept="two" -->
   `df = pd.DataFrame({"age": [25, None, 31, 40], "income": [50000, 60000, None, 80000]})`. How many rows are left after `df.dropna()`?

   <details><summary>Answer</summary>

   2. Row 2 is missing an age and row 3 is missing an income, so both are dropped. Half the data is gone, which is the cost of dropping.

   </details>

3. <!-- q: mcq id="e994beb1" -->
   The country column holds "USA", "U.S.A." and "usa". What problem does this cause?

   - [ ] None, the model reads them as the same
   - [x] One real category gets split into several, which dilutes the signal
   - [ ] It creates duplicate rows

   <details><summary>Answer</summary>

   It fragments one category into several. Normalize them, for example with `.str.strip().str.lower()`, and map the spellings to one value.

   </details>

4. <!-- q: mcq id="82ea1ab8" -->
   Where should the mean used to fill missing test-set values come from?

   - [x] The training set only
   - [ ] The test set itself
   - [ ] The whole dataset, before splitting

   <details><summary>Answer</summary>

   The training set only. Using the test set's own statistics leaks information about it into evaluation, which makes the score look better than it really is.

   </details>

5. <!-- q: open id="a082189f" -->
   Higher earners are more likely to skip the income question. Why is dropping the rows with missing income a bad idea here, and what could you do instead?

   <details><summary>Answer</summary>

   The missingness isn't random, so dropping those rows removes mostly high earners and skews the data that's left. Instead, impute the value (or predict it with a small model), and add a "was missing" indicator column, because skipping the question is itself informative.

   </details>

## Check your understanding: worked problems
<!-- bite: 6079a871-bf04-4e48-81e8-b64b8407c8d9 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="fcdea313" answer="13" -->
   The known values in a column are 10, 12, 14 and 100, and one value is missing. You fill it with the median. What value goes in?

   <details><summary>Answer</summary>

   13. The median of 10, 12, 14, 100 is $\frac{12 + 14}{2} = 13$. The mean would be 34, dragged up by the 100.

   </details>

2. <!-- q: exact id="4098c6de" answer="2" accept="two" -->
   A table has 5 rows. Column A is missing a value in row 1. Column B is missing values in rows 1, 2 and 4. How many rows does `df.dropna()` keep?

   <details><summary>Answer</summary>

   2. Rows 1, 2 and 4 each have a gap somewhere, so they go. Rows 3 and 5 stay.

   </details>

3. <!-- q: exact id="5317e43e" answer="25" -->
   The values are 2, 4, 6, 8, 10, 12, 14 and 40. Taking each quartile as the median of one half, what is the upper fence of the 1.5 × IQR rule?

   <details><summary>Answer</summary>

   25. $Q_1 = \frac{4 + 6}{2} = 5$ and $Q_3 = \frac{12 + 14}{2} = 13$, so $\text{IQR} = 8$ and the upper fence is $13 + 1.5 \times 8 = 25$. The value 40 is flagged.

   </details>

## Before moving on
<!-- bite: a5ddf7a3-21e1-470c-be31-f06f877fceb8 -->

Clean data still isn't always in a shape a model can learn from easily. **Next:** [[machine-learning/03-working-with-data/02-feature-engineering-and-scaling|Feature Engineering & Scaling]], reshaping columns so the patterns are easier to find.

## Related
<!-- bite: e0d8b5c2-c66f-4c9b-b884-7532156967d9 -->
- [[02-feature-engineering-and-scaling|feature-engineering-and-scaling]]
- [[03-train-val-test-splits|train-val-test-splits]]

## About this lesson
<!-- bite: e2625a11-ed81-4daf-b01a-b518f35a4b5f -->

**Level:** Beginner. **Covers:** finding and handling missing values, duplicates, inconsistent categories and outliers, with four worked examples (mean or median fill, dropping rows or a column, filling with training statistics, and the 1.5 × IQR rule). From the roadmap.sh `machine-learning` roadmap; the worked examples and checks were added. The worked examples' numbers are asserted by `scripts/diagrams/ml_data_examples.py`.
