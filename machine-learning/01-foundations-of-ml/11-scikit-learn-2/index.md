---
id: 2493958d-7f73-40f1-a109-c84dedbb5651
---

# scikit-learn 2: Swapping Models, Scaling and Pipelines

**Swapping, scaling and pipelines are what scikit-learn's shared recipe makes easy: trying another model is a one-line change, data is prepared by steps with `fit` and `transform`, and those steps join a model in one pipeline.**

## Before you start
<!-- bite: 5a7730b4-b449-4a04-b904-228e9e7b34f8 -->

You need `first_model.py` working from [[machine-learning/01-foundations-of-ml/10-scikit-learn-1/index|scikit-learn 1]], and to understand what `fit` and `predict` do.

After this lesson you will be able to:

- test a model fairly on days it has never seen, and score it with the mean absolute error, by hand and in code;
- swap one model for another by changing one line, and compare them against a simple baseline;
- explain what `transform` does, work out a scaler by hand, and join a scaler and a model into a pipeline.

## What swapping, scaling and pipelines are
<!-- bite: 5e794c8f-6d32-4d3f-bbcc-0e1fc79200cc -->

Your first model works. But how good is it really, and is it the best model for the job? This lesson answers both. [[machine-learning/01-foundations-of-ml/10-scikit-learn-1/index|Lesson 10]] showed the recipe: make a model, `fit`, `predict`. This lesson shows why that recipe is so powerful. Three ideas, one after the other:

1. **A fair test**: score a model on days it has never seen, with one easy number.
2. **Swapping**: because every model has `fit` and `predict`, trying a different model is a one-line change.
3. **`transform`**: some steps don't predict anything, they **prepare** the data. They have `fit` and `transform`, and they join with models into **pipelines**.

## Think of it like this
<!-- bite: 71715747-b068-4212-9405-4d982d9f9b72 -->

Back to the apprentice. To know if Chidi is any good, Mama Put doesn't quiz him on days from his notebook: he's read those! She covers the last page, and asks him about those days. Then she can compare him with another apprentice, Bisi, on the same covered page. Whoever is fewer plates off wins.

And before either of them cooks, someone has to wash the rice. Washing isn't cooking, but cooking needs it, and it always comes first. That's `transform`: a preparation step that runs before the model, every time.

**Where the picture stops working.** Chidi and Bisi may learn in very different ways inside their heads, and we'd have to train each one differently. scikit-learn models also learn in very different ways inside, but from the outside you train every one with exactly the same `fit` line.

## Where we stopped
<!-- bite: 60273cdf-c914-4b28-b9e7-b02ed4b107c9 -->

`first_model.py` trains a linear regression on all 731 days and finds the hidden rule: $+25.3$ weekend, $-15.6$ rain, $+21.0$ payday. But we never checked how good its predictions are, and we only tried one kind of model. This lesson does both, and ends with a pipeline that prepares the data and predicts in one go.

## A fair test: train on 2024, test on 2025
<!-- bite: 8c4876f4-bfbf-46ba-a644-e5cc196cfa67 -->

Remember from [[machine-learning/01-foundations-of-ml/02-what-is-a-model|What Is a Model]]: a model is judged on days it has never seen, not the days it learned from. So to test fairly, split the data into two parts:

1. **Training set**: the days the model learns from. Here, all of **2024** (366 days).
2. **Test set**: the days kept hidden, used only to score it. Here, all of **2025** (365 days).

We split by **date**, not at random, because that's how the model will be used: it learns from the past and predicts the future. It must never peek at the future while learning.

In code, a True/False column picks the rows:

```python
train = df["date"] < "2025-01-01"          # True for every 2024 day, False for 2025
X_train, X_test = X[train], X[~train]      # ~ means "not": the 2025 days
y_train, y_test = y[train], y[~train]
```

The dates are text like `"2024-03-15"`, and text in this year-month-day form sorts the same way dates do, so `<` works.

## Scoring: mean absolute error, by hand
<!-- bite: f1c1c819-f3d4-49d8-969b-147393ae985f -->

Mama Put needs one number to compare models with. The easiest is the **mean absolute error** (MAE): **on an average day, how many plates off was the prediction?**

1. For each day, find the miss: the difference between what she sold and what the model predicted.
2. Ignore the sign: being 6 too high is as bad as being 6 too low. That's what **absolute** means.
3. Average the misses.

Three test days:

| day | sold | predicted | miss |
|---|---|---|---|
| Mon | 60 | 66 | 6 |
| Tue | 70 | 67 | 3 |
| Wed | 58 | 67 | 9 |

$\text{MAE} = (6 + 3 + 9) \div 3 = 6$ plates. A smaller MAE is better, and 0 would be perfect. In code it's one line: `mean_absolute_error(y_test, predictions)`.

## The score to beat: a baseline
<!-- bite: e0cb50e7-6801-48dc-8103-6c1cac520b12 -->

Before praising a model, ask: **is it better than doing something silly?** The silliest useful guess is "every day, cook the average", which needs no ML at all. scikit-learn has a model that does exactly that, `DummyRegressor`. Its `fit` just computes the average of `y_train` (71.4 plates for 2024), and its `predict` gives that number for every day.

A model that can't beat the baseline has learned nothing useful. This is called a **baseline**: the simple score every real model must beat. Always have one.

## Step 1: swap models with one line
<!-- bite: ddc3b5c9-c219-47fb-a976-f8a1d34ae06b -->

Make `compare_models.py` in `mama-put-ml`. It trains three models on 2024 and scores each on 2025:

```python
"""Try three models on the same data, and see which one is the fewest plates off on days it has never seen."""
import pandas as pd
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error
from sklearn.tree import DecisionTreeRegressor

df = pd.read_csv("data/mama_put_sales.csv")
X = df[["weekend", "rained", "payday_week"]]
y = df["plates_sold"]

# Learn from 2024, test on 2025: days the models have never seen.
train = df["date"] < "2025-01-01"
X_train, X_test = X[train], X[~train]
y_train, y_test = y[train], y[~train]

models = {
    "always the average": DummyRegressor(),           # ignores the inputs: the score to beat
    "linear regression": LinearRegression(),
    "decision tree": DecisionTreeRegressor(max_depth=3),
}
for name, model in models.items():
    model.fit(X_train, y_train)                       # the same two lines for every model
    predictions = model.predict(X_test)
    off_by = mean_absolute_error(y_test, predictions)
    print(f"{name:>18}: {off_by:.1f} plates off on an average day")
```

## Step 1: why one loop works for every model
<!-- bite: 06e3d72b-31ac-44e6-8fe9-8272be88ae4d -->

Look at the loop. The three models learn in completely different ways: one averages, one draws a straight-line rule, one builds a tree of yes/no questions ([[machine-learning/06-classical-ml/09-decision-trees-1|Decision Trees 1]]). But the loop body is **the same two lines for all three**. That's what "learn one, know them all" means. `max_depth=3` is a setting you choose when you make the model (lesson [[machine-learning/05-model-evaluation/08-validation-and-tuning-1|Validation and Tuning 1]] explains how to choose it well).

## Step 1: run it and read the scores
<!-- bite: 64da9735-c39a-4d61-bd65-5aed3d81c79a -->

Before you run it: which do you think will be best, and by how much will the two real models beat the baseline?

```bash
python compare_models.py
```

```text
always the average: 13.8 plates off on an average day
 linear regression: 8.0 plates off on an average day
     decision tree: 8.0 plates off on an average day
```

## Step 1: reading the scores
<!-- bite: aadbf99c-a206-4d9a-9f63-65916ffe0943 -->

Read it like Mama Put would:

1. **Cooking the average every day** misses by about 14 plates.
2. **Both real models** miss by about 8. That's about 6 plates a day saved, nearly 2,000 plates over a year.
3. **They tie.** The hidden rule is just numbers added together, which is exactly the shape a linear model draws, and a tree with three yes/no questions can copy it too. On messier data they'd differ.

Why still 8 plates off and not 0? Partly the daily luck (`random.gauss(0, 6)` in `make_data.py`), which no model can predict. And partly the slow growth: the models learned from 2024 and 2025 is busier. Section 03 deals with that.

**Done when:** your three scores match these.

## What transform is
<!-- bite: 0ff0fe26-f2ce-4dc8-adbb-6bf1700e0d80 -->

Models have `fit` and `predict`. scikit-learn has a second kind of object, called a **transformer**, which doesn't predict anything. It **changes the data** to prepare it for a model. Transformers have `fit` and `transform`:

1. **`fit(X)`** learns what it needs from the training data. (No `y`: preparing data doesn't need the answers.)
2. **`transform(X)`** uses what was learned to change X, and gives back the changed X.

The most common one is `StandardScaler`. To see why we need it, look at what goes wrong without it.

## Why scaling matters: a problem with distance
<!-- bite: 7d485d08-37eb-429b-b13b-b87e901c5895 -->

Remember **k-nearest neighbours** (KNN) from [[machine-learning/01-foundations-of-ml/03-models-and-algorithms|Models and Algorithms]]: to predict a new day, find the past days most **like** it, and average what they sold. ([[machine-learning/06-classical-ml/02-k-nearest-neighbours-1|K-Nearest Neighbours 1]] teaches it properly.) "Like" means close, measured as a distance between rows.

Now add temperature as a feature. A new day: rained, 31°C. Two past days:

1. **Day A**: rained, 27°C. Same weather type, 4 degrees cooler.
2. **Day B**: dry, 31°C. Opposite weather, same temperature.

Distance to A: the rain columns match, temperature differs by 4, so the distance is $4$. Distance to B: rain differs by 1, temperature matches, so the distance is $1$.

KNN thinks **B is the closer day**, though rain matters far more to Mama Put than 4 degrees. Why? Because temperature is measured in big numbers (25 to 35) and rain in small ones (0 or 1). Bigger numbers win distances, whatever they mean. **Scaling** puts every feature on the same footing.

## The scaler by hand
<!-- bite: a145602f-5f52-49bb-9819-9610e9226420 -->

`StandardScaler` rewrites each feature as **how many spreads it is from that feature's average**. Take three temperatures: 28, 30, 32.

**fit** learns two numbers from them:

- the mean: $(28 + 30 + 32) \div 3 = 30$;
- the spread, called the **standard deviation**: the typical distance from the mean. Here the distances are $-2$, $0$, $2$; square them ($4, 0, 4$), average them ($8 \div 3 \approx 2.667$), and take the square root: about $1.633$.

**transform** then works out (value − mean) ÷ spread for each one:

- $28$: $(28 - 30) \div 1.633 = -1.225$
- $30$: $(30 - 30) \div 1.633 = 0$
- $32$: $(32 - 30) \div 1.633 = 1.225$

## Seeing the scaler
<!-- bite: e493248f-2113-4814-ac0b-b2e1bfe8fcc2 -->

Here are the same three temperatures before and after.

![StandardScaler: before, the temperatures 28, 30 and 32 °C on a line from 26 to 34; fit learns the mean, 30, and the spread, 1.633; after transform they sit at minus 1.225, 0 and 1.225 on a line from minus 2 to 2.](../../images/ml-scaler.svg)

After scaling, every feature has mean 0 and spread 1, whether it started in degrees, naira or 0/1. Now a difference of 1 means the same amount in every column, and distance is fair again.

## The rule: fit on training data only
<!-- bite: 172c1ce5-09ba-4500-bac8-6ee94250c0db -->

Here's the mistake to avoid. The scaler must learn its mean and spread from the **training** data only, then use those same numbers on the test data.

Why? The test set is the future. If the scaler learned from it, information about the future would leak into the preparation, and your test score would look better than it really is. This is called **data leakage**, and it's one of the most common mistakes in ML. [[machine-learning/03-working-with-data/03-train-val-test-splits|Train, validation and test splits]] comes back to it.

So the pattern is:

```python
scaler = StandardScaler()
scaler.fit(X_train)                       # learn mean and spread from the past only
X_train_scaled = scaler.transform(X_train)
X_test_scaled = scaler.transform(X_test)  # the same numbers, used on the future
```

That's four lines to get right every time. A pipeline does it for you.

## Pipelines: preparation and model as one
<!-- bite: 2acbafd8-7e8f-4290-a8ff-d73914623f60 -->

A **pipeline** joins steps into one object. Every step but the last is a transformer; the last one is a model.

![A pipeline: raw X (weekend, rained, payday_week, temp_c) goes into StandardScaler (fit and transform), which passes scaled X to KNeighborsRegressor (fit and predict), which gives the predicted plates.](../../images/ml-pipeline.svg)

## What a pipeline does when you call it
<!-- bite: f2c24d31-b6ec-4b68-9ba2-0211aaeb3ea9 -->

The pipeline itself has `fit` and `predict`, like any model:

1. **`pipeline.fit(X_train, y_train)`**: the scaler fits on the training inputs and transforms them, then the model fits on the scaled data.
2. **`pipeline.predict(X_test)`**: the scaler transforms the test inputs with the numbers it learned from training, then the model predicts.

You can't forget a step, and you can't accidentally fit the scaler on test data. And because a pipeline **is** a model from the outside, it fits in the `models` loop from step 1 like any other.

## Step 2: a pipeline on Mama Put's data
<!-- bite: 7a38d5f6-e66e-473c-bce0-8f1596936c53 -->

Make `scaled_knn.py`. It adds temperature as a fourth feature and compares KNN without and with scaling:

```python
"""Add temperature, and see why KNN needs the features scaled first."""
import pandas as pd
from sklearn.neighbors import KNeighborsRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error

df = pd.read_csv("data/mama_put_sales.csv")
X = df[["weekend", "rained", "payday_week", "temp_c"]]
y = df["plates_sold"]
train = df["date"] < "2025-01-01"
X_train, X_test, y_train, y_test = X[train], X[~train], y[train], y[~train]

raw = KNeighborsRegressor(n_neighbors=10)
scaled = make_pipeline(StandardScaler(), KNeighborsRegressor(n_neighbors=10))

for name, model in {"KNN, raw": raw, "KNN, scaled": scaled}.items():
    model.fit(X_train, y_train)
    off_by = mean_absolute_error(y_test, model.predict(X_test))
    print(f"{name:>12}: {off_by:.1f} plates off on an average day")

scaler = scaled.named_steps["standardscaler"]
print("temp_c mean the scaler learned:", round(scaler.mean_[3], 1))
```

## Step 2: reading the pipeline code
<!-- bite: 08d14060-9356-4a00-b23a-5568563d8f6d -->

`make_pipeline(StandardScaler(), KNeighborsRegressor(n_neighbors=10))` builds the pipeline: scaler first, then KNN with 10 neighbours. `named_steps` lets you look inside it afterwards; `mean_` (learned, so it ends in `_`) holds the mean of each column.

## Step 2: run it and read the result
<!-- bite: a24ebdd4-20bd-4c6f-9707-4869c7610f3c -->

Before you run it: which KNN do you expect to be fewer plates off?

```bash
python scaled_knn.py
```

Expect roughly this (KNN breaks ties between equally close days in its own way, so the last digit of yours may differ):

```text
    KNN, raw: 9.7 plates off on an average day
 KNN, scaled: 8.3 plates off on an average day
temp_c mean the scaler learned: 30.1
```

Without scaling, KNN mostly matched days by temperature, which only matters through rain. With scaling, weekend, rain and payday count as much as they should, and it's about 1.5 plates better. The scaler's mean, 30.1°C, is the average temperature of **2024** only: it never saw 2025.

**Done when:** scaled KNN is clearly fewer plates off than raw KNN, and the scaler's mean is 30.1.

## Learn one, know them all
<!-- bite: b52fc6b5-1217-4775-938f-44f6e613f3e6 -->

Now the sentence from the start of this lesson makes sense. scikit-learn has one contract that every piece follows:

1. **Models** have `fit(X, y)` and `predict(X)`.
2. **Transformers** have `fit(X)` and `transform(X)`.
3. **Pipelines** join them, and behave like a model.

Everything bigger in scikit-learn is built on that contract. **Cross-validation** (testing on several different splits, not just one) calls `fit` and `predict` for you many times. **Grid search** (trying many settings, like `max_depth=2, 3, 4…`, to find the best) does the same. They work with any model or pipeline, because they only ever call `fit` and `predict`. You'll use both in [[machine-learning/05-model-evaluation/09-validation-and-tuning-2|Validation and Tuning 2]].

## Practice: add a fourth model
<!-- bite: 096e1060-96cf-4aaf-b4ff-792c275b4201 -->

Add k-nearest neighbours to `compare_models.py`, as a pipeline with a scaler, using the same three features. You need one new import line and one new line in the `models` dictionary; the loop doesn't change at all.

**Done when:** the script prints four lines, and the new one beats "always the average".

<details><summary>Hint</summary>

The imports are `from sklearn.neighbors import KNeighborsRegressor`, `from sklearn.pipeline import make_pipeline` and `from sklearn.preprocessing import StandardScaler`. The new dictionary line has the shape `"scaled KNN": make_pipeline(StandardScaler(), KNeighborsRegressor(n_neighbors=10)),`. With only yes/no features, KNN finds many days at exactly the same distance, so expect a score close to the other two models rather than better.

</details>

## Your project so far
<!-- bite: 7e9ddc6d-ca54-4f56-9a8b-1f506524ab7b -->

```text
mama-put-ml/
├── .venv/
├── data/
│   └── mama_put_sales.csv
├── notebooks/
│   └── explore.ipynb
├── plots/
│   └── plates_over_time.png
├── .gitignore
├── check_setup.py
├── compare_models.py   NEW: train on 2024, test on 2025, baseline vs linear regression vs tree (MAE 13.8, 8.0, 8.0)
├── explore.py
├── first_model.py
├── make_data.py
├── requirements.txt
└── scaled_knn.py       NEW: temperature added; KNN raw vs scaled in a pipeline (about 9.7 vs 8.3)
```

That's section 01 done. You have a workspace, a dataset, a first model that found the hidden rule, and a fair way to compare models.

## Check your understanding
<!-- bite: 09715d3c-0135-4f84-a12b-aa33a1a965d6 -->

Try each one before you open the answer.

1. <!-- q: exact id="e7aabb11" answer="5" accept="five" -->
   A shop predicted 40, 50 and 45 customers on three days, and really had 44, 47 and 37. What is the mean absolute error?

   <details><summary>Answer</summary>

   5. The misses are $|44 - 40| = 4$, $|47 - 50| = 3$ and $|37 - 45| = 8$. Their average is $(4 + 3 + 8) \div 3 = 5$.

   </details>

2. <!-- q: mcq id="40bdbcec" -->
   A new model scores an MAE of 11.9 plates on the test set, and `DummyRegressor` (always predict the average) scores 12.0. What should you conclude?

   - [ ] The model is excellent: it beat the baseline
   - [x] The model has learned almost nothing useful
   - [ ] The baseline is broken

   <details><summary>Answer</summary>

   It has learned almost nothing. It's only 0.1 plates a day better than guessing the average, which needs no ML at all.

   </details>

3. <!-- q: exact id="d0ae9546" answer="1.5" accept="1.50" -->
   A `StandardScaler` learned a mean of 50 and a spread (standard deviation) of 4. What does `transform` turn the value 56 into?

   <details><summary>Answer</summary>

   1.5: $(56 - 50) \div 4 = 1.5$. The value is one and a half spreads above the mean.

   </details>

4. <!-- q: mcq id="c48ca73a" -->
   Why must a scaler be fitted on the training data only, not on all the data?

   - [ ] Because fitting on more data is slower
   - [x] Because learning the mean and spread from the test set leaks information about the future into training, making the test score look better than it really is
   - [ ] Because `transform` only works on training data

   <details><summary>Answer</summary>

   Data leakage. The test set stands for the future, which the model can't see when it's used for real. Anything learned from it, even a mean, makes the test unfair.

   </details>

5. <!-- q: mcq id="257cba9c" -->
   KNN compares houses by size in square metres (50 to 400) and number of bathrooms (1 to 4), without scaling. Which feature mostly decides which houses count as "nearest"?

   - [x] Size, because its numbers are much bigger
   - [ ] Bathrooms, because they matter more to buyers
   - [ ] Both equally

   <details><summary>Answer</summary>

   Size. Differences of hundreds of square metres swamp differences of one or two bathrooms in the distance, whatever they mean to a buyer. Scaling fixes that.

   </details>

6. <!-- q: open id="975c2256" -->
   You have a pipeline of a scaler and a model. What happens, step by step, when you call `pipeline.fit(X_train, y_train)` and then `pipeline.predict(X_test)`?

   <details><summary>Answer</summary>

   `fit`: the scaler fits on the training inputs (learns each column's mean and spread) and transforms it; then the model fits on the scaled training inputs and their answers. `predict`: the scaler transforms the test inputs using the mean and spread it learned from training; then the model predicts from the scaled test inputs.

   </details>

## Before moving on
<!-- bite: 59965729-8369-4a3a-8b6a-0160c1a12be1 -->

Test a model on data it has never seen (for time data, train on the past and test on the future), score it with the mean absolute error, and always compare it with a baseline. Swapping models is one line because they all share `fit` and `predict`. Transformers have `fit` and `transform`; a scaler puts features on the same footing, and must be fitted on training data only. A pipeline joins them, so it can't be done in the wrong order.

**Next:** [[machine-learning/02-python-and-data-tools/01-python-for-data/index|Python for Data]]. In section 01 every line of code was given to you. Section 02 opens up the tools you've been using (Python, NumPy, pandas and charts), so you can write your own.

## Related
<!-- bite: 498b07a6-94b7-4c85-be4d-82cf94955820 -->

- [[machine-learning/05-model-evaluation/05-evaluation-metrics-5|Evaluation Metrics 5]]: MAE and the other ways to score a regression
- [[machine-learning/03-working-with-data/02-feature-engineering-and-scaling|Feature Engineering and Scaling]]: scaling methods, and when each fits
- [[machine-learning/06-classical-ml/02-k-nearest-neighbours-1|K-Nearest Neighbours 1]]: how KNN predicts

## About this lesson
<!-- bite: fc5b55ec-e07c-45a6-971b-8e9b2d6341d9 -->

**Level:** Beginner. Part 2 of 2 on scikit-learn. **Covers:** a time-based train/test split, the mean absolute error by hand, baselines, swapping models in a loop, transformers, why distance needs scaling, `StandardScaler` worked by hand, data leakage, pipelines, and how cross-validation and grid search build on the same contract. **Position:** lesson 11 of section 01, step 4 of the Mama Put project. **Lab:** `compare_models.py` and `scaled_knn.py` are in `labs/python/` beside this lesson ([on GitHub](https://github.com/kingsleydaprime/knowledgebase/tree/main/machine-learning/01-foundations-of-ml/11-scikit-learn-2/labs/python)); `python3 labs/run.py scikit-learn-2` runs them and checks this page still shows the same code. The scaler and distance examples are checked by `scripts/diagrams/ml_foundations.py`. The MAE scores were computed from the generated data in plain Python (least squares, the tree's eight group averages, and the 2024 average); the KNN scores came from a plain-Python KNN, so ties may move the last digit. The run with scikit-learn itself is still to do.
