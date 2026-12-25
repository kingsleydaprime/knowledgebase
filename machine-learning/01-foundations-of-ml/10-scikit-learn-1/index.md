---
id: f9f1fbd2-7868-4f26-b596-a8545b6ad2a5
---

# scikit-learn 1: Your First Model

**scikit-learn (you import it as `sklearn`) is a free Python library with almost every classic machine learning model in it: linear regression, decision trees, k-nearest neighbours, clustering and many more.**

## Before you start
<!-- bite: 75ac4a15-8c8b-4d03-9ec8-10b60904622f -->

You need the Mama Put project from [[machine-learning/01-foundations-of-ml/09-the-ml-toolkit/index|The ML Toolkit]]: `data/mama_put_sales.csv` made, and the DataFrame questions from that lesson working. You should know what features and a label are, from [[machine-learning/01-foundations-of-ml/04-types-of-learning-1|Types of Learning 1]].

After this lesson you will be able to:

- explain in plain words what `fit` and `predict` do, and work out by hand what `fit` learns on a tiny example;
- build `X` and `y` from a DataFrame and train a scikit-learn model on them;
- read the numbers a model learned, and use them to predict a new day by hand and by code.

## What scikit-learn is
<!-- bite: e57171fe-18aa-4c4e-83c8-2e263eb81d64 -->

So far you've made Mama Put's model by hand. Now the computer does it, and the library you'll hear named for that everywhere is scikit-learn. But what is it? You don't write the maths of each model yourself. You pick a model, give it your data, and it learns.

Its big gift is that **every model is used the same way**. Learn how to use one, and you can use them all. That's what this lesson and the next are about.

## Think of it like this
<!-- bite: d65b3bab-2c0c-49a5-bc5a-c98025262cf1 -->

Mama Put takes on an apprentice, Chidi. On his first day she doesn't explain any rules. She hands him her notebook: "Here's every day for two years, and what I sold. Study it." That's **fit**: learning from past examples with their answers.

The next evening she asks: "Tomorrow is Saturday and the radio says rain. How many plates?" Chidi looks at what he learned and says "about 77". That's **predict**: using what was learned to answer a new question.

**Where the picture stops working.** Chidi might remember a special day ("the wedding in March!"). A scikit-learn model only keeps the few numbers its method allows. A linear regression keeps one number per feature, and nothing else about any single day.

## Where we stopped
<!-- bite: 0d2c6f6a-1bfa-4e6f-a0c1-7204d737014e -->

The project has two years of sales in `data/mama_put_sales.csv`, and `explore.py` showed the hidden rule's parts in a chart: payday up, weekends up, rain down, slow growth. By grouping, we found that rain costs about 16 plates. In this lesson a model finds **all** the parts of the rule at once, and predicts a day it has never seen.

## Terms used in scikit-learn
<!-- bite: 0b2ac7d4-1335-493c-82ee-a47251d64280 -->

These words show up in every scikit-learn program. Each comes with what it looks like in code.

1. **Class**: This is a blueprint for making something in Python. `LinearRegression` is a class. Its name starts with a capital letter.
2. **Object**: This is also called an **instance**. It is one thing made from a class, and it can hold its own data. `model = LinearRegression()` makes an object called `model`. The brackets `()` are what make it.
3. **Method**: This is an action an object can do, written with a dot and brackets: `model.fit(...)`.
4. **Attribute**: This is a value stored inside an object, written with a dot and no brackets: `model.coef_`.
5. **Estimator**: This is scikit-learn's word for any object that learns from data, that is, anything with a `fit` method. Every model is an estimator.

## Terms used in scikit-learn: X, y and the learned numbers
<!-- bite: 6c2c3f12-0a6f-439c-aab3-65bd8b184a8f -->

The last four terms are about the data you give a model, and what it learns.

6. **X**: This is the table of inputs, one row per sample and one column per feature. It's a capital letter because it's a whole table (in maths, capitals are used for tables of numbers, called matrices).
7. **y**: This is the column of answers, the label for each row of X. It's small because it's a single column (in maths, a vector).
8. **Coefficient**: This is the number a linear model multiplies a feature by. "Rain: $-15$" means the coefficient of rain is $-15$.
9. **Intercept**: This is the starting number a linear model begins from, before any feature is added in.

## The three-line recipe
<!-- bite: 0369971c-2cbd-4123-866a-2c8a2970e15a -->

Every scikit-learn model, from the simplest to the most complicated, is used in three steps:

```python
model = LinearRegression()     # 1. make an empty model (it knows nothing yet)
model.fit(X, y)                # 2. learn from the examples and their answers
model.predict(new_X)           # 3. answer for new examples
```

1. **Make it.** `LinearRegression()` makes an empty model. It's like a new apprentice: ready to learn, knows nothing yet.
2. **Fit it.** `.fit(X, y)` is training. The model looks at the inputs `X` and the answers `y`, and works out its own numbers. After this line, the model has learned something.
3. **Predict with it.** `.predict(new_X)` gives you answers for new rows, using what was learned. You give it inputs only, never answers.

Remember the two lives of a model from [[machine-learning/01-foundations-of-ml/02-what-is-a-model|What Is a Model]]? `fit` is training and `predict` is inference. But what does `fit` actually do inside? You've already seen it, so the next bite is a quick reminder.

## What fit learns: the six days again
<!-- bite: e24ad3cd-afe8-46b8-8186-63777c5914ac -->

You've met these six days twice already, in [[machine-learning/01-foundations-of-ml/02-what-is-a-model|What Is a Model]] and [[machine-learning/01-foundations-of-ml/03-models-and-algorithms|Models and Algorithms]]. Here they are once more, because they show exactly what `fit` does. One feature (did it rain?) and the answer (plates sold):

| day | rained | plates sold |
|---|---|---|
| 1 | 0 | 70 |
| 2 | 0 | 74 |
| 3 | 1 | 57 |
| 4 | 0 | 72 |
| 5 | 1 | 55 |
| 6 | 0 | 68 |

## Working out what fit learns
<!-- bite: 1ab01e23-fc80-4b4a-b3e3-a381648edb5f -->

A linear regression model learns a rule of this shape: **plates = intercept + coefficient × rained**. Fitting means finding the two numbers that make the rule fit the six days best.

With a single yes/no feature, the best numbers are easy to see:

- On dry days (rained = 0), the rule gives just the intercept. The best guess for a dry day is the average dry day: $(70 + 74 + 72 + 68) \div 4 = 71$. So the **intercept is 71**.
- On rainy days (rained = 1), the rule gives intercept + coefficient. The average rainy day is $(57 + 55) \div 2 = 56$. So $71 + \text{coefficient} = 56$, and the **coefficient is $-15$**.

That's all `fit` did: it found **71 and $-15$**. Before the next bite: what would `predict` say for a rainy day?

## Seeing what fit found
<!-- bite: 35ee30de-cf7e-4429-b158-b70572a1121b -->

Here are the six days, and the line made by the two learned numbers:

![Six days plotted: four dry days at 70, 74, 72 and 68 plates, two rainy days at 57 and 55. An orange line passes through 71 at dry (the average dry day) and 56 at rained (the average rainy day). The slope is labelled minus 15: rain takes 15 plates off.](../../images/ml-rain-fit.svg)

The line passes through the middle of each group. For a rainy day, `predict` gives $71 + (-15) \times 1 = 56$ plates.

"Best" has an exact meaning here: the line that makes the **squared** misses as small as possible. That's the **least squares** algorithm from [[machine-learning/01-foundations-of-ml/03-models-and-algorithms|Models and Algorithms]], and `LinearRegression.fit` runs it for you. You'll see why squares, and how it works with many features, in [[machine-learning/06-classical-ml/23-linear-models-1|Linear Models 1]]. For now, the important thing is: **fit turns examples into a few numbers, and predict uses those numbers**.

## Seeing fit and predict together
<!-- bite: 1af18f29-43d1-4884-9396-0d533f4af0b9 -->

Put the two steps side by side, and you can see the whole contract.

![What fit and predict do: X (rained: 0, 0, 1, 0, 1, 0) and y (plates: 70, 74, 57, 72, 55, 68) go into model.fit(X, y), which learns the numbers; the model now holds 71 and minus 15, meaning plates = 71 minus 15 times rained. A new X, rained = 1 for tomorrow, goes into model.predict, which uses those numbers and answers 56 plates.](../../images/ml-fit-predict.svg)

Notice two things. `fit` gets **X and y** (it needs the answers to learn). `predict` gets **X only** (it makes the answers). If you remember that, you'll never mix them up.

## Step 1: build X and y from the data
<!-- bite: c158880f-90a4-44cd-b260-95b8cdd247bc -->

Now the real data. Make a new file, `first_model.py`, in `mama-put-ml`. It starts by loading the data and picking out X and y:

```python
import pandas as pd

df = pd.read_csv("data/mama_put_sales.csv")
X = df[["weekend", "rained", "payday_week"]]
y = df["plates_sold"]
```

Look closely at the brackets, because this is where most beginners trip:

- `df[["weekend", "rained", "payday_week"]]` has **double** brackets. The inner brackets are a Python list of column names; the outer ones pick those columns. The result is a **table** (a DataFrame) with 731 rows and 3 columns. That's X.
- `df["plates_sold"]` has **single** brackets, so it's one column (a pandas Series) with 731 values. That's y.

X must always be a table, even with only one feature. `df[["rained"]]` (double) works; `df["rained"]` (single) fails with `Expected 2D array, got 1D array instead`. Remember this one.

## Step 2: the whole script
<!-- bite: 793e2b35-72b2-46c4-b69b-70619e8d327d -->

Here's the complete `first_model.py`. Copy it in full:

```python
"""Train Mama Put's first model: how many plates of jollof will she sell?"""
import pandas as pd
from sklearn.linear_model import LinearRegression

df = pd.read_csv("data/mama_put_sales.csv")

X = df[["weekend", "rained", "payday_week"]]   # the inputs: one row per day, one column per feature
y = df["plates_sold"]                          # the answers: what she really sold that day

model = LinearRegression()                     # 1. make an empty model
model.fit(X, y)                                # 2. learn from the past days

print("starting number:", round(model.intercept_, 1))
for name, number in zip(X.columns, model.coef_):
    print(f"{name:>12}: {number:+.1f} plates")

tomorrow = pd.DataFrame({"weekend": [1], "rained": [1], "payday_week": [0]})   # a rainy Saturday
print("rainy Saturday:", round(model.predict(tomorrow)[0]), "plates")           # 3. ask about a new day
```

## Step 2: reading the script
<!-- bite: ae4b43bc-2bc4-4f11-a5d6-df511b753d34 -->

`from sklearn.linear_model import LinearRegression` brings in the class. The three numbered lines are the recipe. The `for` loop pairs each column name with its coefficient. `{number:+.1f}` prints the number with a plus or minus sign and one decimal place. `tomorrow` is a one-row table with the **same column names** as X, because `predict` needs the same kind of input `fit` saw.

## Step 3: run it and read what it learned
<!-- bite: 5121972c-b40e-400d-87e6-3d1491eaf1f7 -->

Run it from the terminal, in `mama-put-ml` with `(.venv)` on:

```bash
python first_model.py
```

You should see:

```text
starting number: 67.2
     weekend: +25.3 plates
      rained: -15.6 plates
 payday_week: +21.0 plates
rainy Saturday: 77 plates
```

## Step 3: did it find the rule?
<!-- bite: 6d3f9ddf-1a86-4213-b329-aa9dddfc7376 -->

Now compare it with the hidden rule in `make_data.py`: $+25$ at weekends, $-15$ for rain, $+20$ in payday week. **The model found the rule!** Nobody told it; it worked it out from 731 days. It's not exact ($25.3$ rather than 25) because of the luck added to each day, but it's much closer than the grouping in [[machine-learning/01-foundations-of-ml/09-the-ml-toolkit/index|lesson 09]], which said rain costs 16. Grouping mixed rain up with other things: by chance, the rainy days in this data include slightly fewer weekends and paydays than the dry days, so rainy days look a little worse than rain alone makes them. The model looks at all three features together, so it can separate them.

The starting number, 67.2, is the 60 from the rule plus the average growth over the two years. And the rainy Saturday: $67.2 + 25.3 - 15.6 = 76.9$, which rounds to **77**.

**Done when:** your output matches these five lines.

## Why some names end in an underscore
<!-- bite: 387c34e9-3d78-46c4-9a46-4b9f862cfa66 -->

Look at `model.intercept_` and `model.coef_`. The `_` at the end isn't a typo. In scikit-learn, **an attribute ending in `_` is something the model learned during `fit`**. Before `fit`, it doesn't exist.

Try this in your notebook to see it:

```python
from sklearn.linear_model import LinearRegression

empty = LinearRegression()
empty.coef_
```

You get `AttributeError: 'LinearRegression' object has no attribute 'coef_'`. And `empty.predict(X)` gives `NotFittedError: This LinearRegression instance is not fitted yet`. A model can't answer anything until it has learned. That's the contract: **fit first, then predict**.

## Common mistakes
<!-- bite: 286513c4-9f39-4184-b4ab-0d21a4d8ae34 -->

These four cause most of the errors you'll meet in your first week.

1. **Single brackets for X.** `df["rained"]` is a column, not a table. Use `df[["rained"]]`. The error says `Expected 2D array, got 1D array instead`.
2. **Predicting before fitting.** `NotFittedError`. Call `fit` first.
3. **Different columns at predict time.** If X had `weekend, rained, payday_week`, the new rows need the same names in the same order. scikit-learn warns or fails if they don't match.
4. **Testing on the days it learned from.** Our script predicted a new day, but we never checked how good the model is on days it **hasn't** seen. A model can look perfect on its own training data and fail on tomorrow. [[machine-learning/01-foundations-of-ml/11-scikit-learn-2/index|Lesson 11]] fixes this.

## Practice: predict by hand, then check
<!-- bite: d44c491f-15db-4137-bbcb-03f370028972 -->

The model learned: start at **67.2**, weekend **+25.3**, rain **−15.6**, payday week **+21.0**. Without running anything, work out the prediction for each day, rounded to a whole plate:

1. A dry Tuesday in payday week.
2. A rainy Wednesday, not payday week.
3. A dry Sunday in payday week.

Then add three rows to `tomorrow` in your script (one per day) and check your answers with `model.predict`. Hint: a DataFrame with three rows is `pd.DataFrame({"weekend": [0, 0, 1], "rained": [0, 1, 0], "payday_week": [1, 0, 1]})`, and `model.predict` then returns three numbers.

**Done when:** your three hand answers match the script's.

<details><summary>Answers</summary>

1. $67.2 + 21.0 = 88.2$, so **88**.
2. $67.2 - 15.6 = 51.6$, so **52**.
3. $67.2 + 25.3 + 21.0 = 113.5$, so **114** (the unrounded numbers come to just over 113.5).

</details>

## Your project so far
<!-- bite: 9196b469-0855-4ea4-b944-9a1730dc1a8a -->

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
├── explore.py
├── first_model.py      NEW: X and y, LinearRegression, fit, the learned numbers, one prediction
├── make_data.py
└── requirements.txt
```

## Check your understanding
<!-- bite: 015a24e7-8a8a-4cbe-afc6-0f72414e9604 -->

Try each one before you open the answer.

1. <!-- q: gap id="3a322ea3" answers="fit;predict" -->
   Fill in the gaps. Every scikit-learn model trains with `.___()` and makes predictions with `.___()`.

   <details><summary>Answer</summary>

   `fit`, then `predict`. Because every model shares this interface, swapping algorithms is a one-line change, as [[machine-learning/01-foundations-of-ml/11-scikit-learn-2/index|lesson 11]] shows.

   </details>

2. <!-- q: mcq id="a00cb376" -->
   Which line gives `fit` what it needs?

   - [ ] `model.fit(X)`
   - [x] `model.fit(X, y)`
   - [ ] `model.fit(y)`
   - [ ] `model.predict(X, y)`

   <details><summary>Answer</summary>

   `model.fit(X, y)`. To learn, the model needs the inputs and the answers. `predict` takes inputs only.

   </details>

3. <!-- q: exact id="e4345263" answer="-20" accept="−20|-20.0" -->
   A linear model is fitted on six days with one feature, "power cut" (0 or 1). On the four days without a power cut, a frozen-drinks seller sold 50, 54, 46 and 50 drinks. On the two days with one, she sold 30 and 30. What coefficient does `fit` learn for "power cut"?

   <details><summary>Answer</summary>

   $-20$. The intercept is the average day without a power cut, $(50 + 54 + 46 + 50) \div 4 = 50$. The average power-cut day is 30, so the coefficient is $30 - 50 = -20$.

   </details>

4. <!-- q: exact id="6c06f4ef" answer="98" -->
   A model learned: start at 40, each extra degree of heat adds 3 drinks, and a holiday adds 22. Predict the drinks for a holiday at 12 degrees above normal.

   <details><summary>Answer</summary>

   98: $40 + 3 \times 12 + 22 = 98$.

   </details>

5. <!-- q: mcq id="e403e252" -->
   `X = df["temperature"]`, then `model.fit(X, y)` fails with "Expected 2D array, got 1D array instead". What's the fix?

   - [x] `X = df[["temperature"]]`
   - [ ] `y = df[["sales"]]`
   - [ ] Call `predict` before `fit`
   - [ ] Use a different model

   <details><summary>Answer</summary>

   Double brackets. X must be a table (2-D), even with one feature. `df[["temperature"]]` is a one-column table; `df["temperature"]` is a single column.

   </details>

6. <!-- q: open id="fd4392ed" -->
   What does it mean when a scikit-learn attribute ends in an underscore, like `coef_`? What happens if you read it before calling `fit`?

   <details><summary>Answer</summary>

   It's something the model learned during `fit`. Before `fit` it doesn't exist, so reading it gives an `AttributeError` (and calling `predict` gives a `NotFittedError`).

   </details>

## Before moving on
<!-- bite: b1b27264-2508-4eb6-8d6d-34573e14e5b6 -->

Every scikit-learn model is used in three steps: make it, `fit(X, y)` to learn, `predict(new_X)` to answer. Fitting turns examples into a few numbers (for linear regression, an intercept and one coefficient per feature), and learned attributes end in `_`. On Mama Put's data, the model found the hidden rule almost exactly: $+25.3$ weekend, $-15.6$ rain, $+21.0$ payday.

**Next:** [[machine-learning/01-foundations-of-ml/11-scikit-learn-2/index|scikit-learn 2: Swapping Models, Scaling and Pipelines]]. You've seen one model. Next, you test it fairly on days it hasn't seen, swap in other models with one changed line, and meet `transform`.

## Related
<!-- bite: 1720cb2c-178f-41f7-8ab8-ab90e1fc3c06 -->

- [[machine-learning/06-classical-ml/23-linear-models-1|Linear Models 1]]: what least squares is, and how fit finds the numbers
- [[machine-learning/01-foundations-of-ml/02-what-is-a-model|What Is a Model]]: parameters, training and inference
- [[machine-learning/01-foundations-of-ml/09-the-ml-toolkit/index|The ML Toolkit]]: the data this lesson uses

## About this lesson
<!-- bite: dc7a1816-a8a8-42ce-87ed-b7be731e9a00 -->

**Level:** Beginner. Part 1 of 2 on scikit-learn. **Covers:** classes, objects, methods and attributes; X and y; the make–fit–predict recipe; what fit learns, worked by hand; training on Mama Put's data and reading the coefficients; learned attributes and `NotFittedError`; common mistakes. **Position:** lesson 10 of section 01, step 3 of the Mama Put project. **Lab:** `first_model.py` is in `labs/python/` beside this lesson ([on GitHub](https://github.com/kingsleydaprime/knowledgebase/tree/main/machine-learning/01-foundations-of-ml/10-scikit-learn-1/labs/python)); `python3 labs/run.py scikit-learn-1` runs it and checks this page still shows the same code. The six-day example is checked by `scripts/diagrams/ml_foundations.py`. The printed coefficients were computed from the generated data by solving least squares in plain Python, which is what `LinearRegression` does; the run with scikit-learn itself is still to do.
