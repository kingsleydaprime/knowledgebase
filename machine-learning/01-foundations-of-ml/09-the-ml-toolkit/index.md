---
id: 6d77e3c4-ad04-4fb5-918d-b783a6fd81b9
---

# The ML Toolkit

**The ML toolkit is the set of software tools machine learning engineers use every day: Python, a few core libraries such as NumPy, pandas, scikit-learn and PyTorch, and a tidy working setup.**

## Before you start
<!-- bite: 052ffd83-48d7-46b1-861a-f6c1e78863df -->

You need the workspace from [[machine-learning/01-foundations-of-ml/08-setting-up-your-workspace/index|Setting Up Your Workspace]]: the `mama-put-ml` folder, its `.venv` activated, and `check_setup.py` printing "All good." You don't need to know Python yet: every line of code is given in full, and [[machine-learning/02-python-and-data-tools/01-python-for-data/index|section 02]] explains these tools properly once you've seen them work. If you've never programmed at all, [[programming-fundamentals/05-variables-and-types|Variables and Types]] and the two lessons after it are a short warm-up.

After this lesson you will be able to:

- say what NumPy, pandas, Matplotlib, scikit-learn and PyTorch are each for;
- make Mama Put's dataset, load it into a pandas table, and answer simple questions about it;
- draw a chart of the data and say what it shows.

## What the ML toolkit is
<!-- bite: 2a5201d6-3e81-40eb-b973-18c959ba0b16 -->

In ML you'll hear the same few names everywhere: NumPy, pandas, scikit-learn, PyTorch. Together they're called the ML toolkit. But what is each one for? You do not need to know them all deeply at the start. Knowing what each one is for saves a lot of confusion later.

But notice that every one of them is a Python library. Why Python? That comes right after the everyday picture.

## Think of it like this
<!-- bite: 6c995143-2e01-485e-a115-e5f458c74a1a -->

Mama Put doesn't cook with one tool. She has a knife for cutting, a pot for boiling, a sieve for washing rice, and a big spoon for serving. Each tool does one job well, and she uses them together.

The ML toolkit is the same: **pandas** holds the table, **NumPy** does the sums, **Matplotlib** draws the pictures, **scikit-learn** makes the models. You pick up whichever one the job needs.

**Where the picture stops working.** Kitchen tools don't know about each other. These libraries do: they're built on top of one another, so the table from pandas goes straight into scikit-learn with no copying.

## Where we stopped
<!-- bite: 17c6c824-787d-4f2d-91d1-2e6a5c2df359 -->

Your `mama-put-ml` folder has a working `.venv`, six installed packages, a `check_setup.py` that prints "All good.", and an empty notebook. In this lesson the project gets its **data**: two years of Mama Put's daily sales. Then you'll look at it with each tool in the kit.

## Why Python
<!-- bite: 3c55e906-2ee3-464b-98c2-fff1f832e349 -->

ML runs on Python. Not because Python is fast (it isn't!), but because the heavy number-crunching happens in code written in **C**, a much faster language, hidden underneath libraries like NumPy and PyTorch. For deep learning, it even runs on the GPU through CUDA.

So Python is the **glue**: you write short, readable Python, and the library does the hard work in fast code you never see. The reason everyone uses Python for ML isn't the language itself, it's all the libraries built for it.

## Seeing how the tools stack up
<!-- bite: df24b9ed-458d-420d-82ba-e2c8d67d8bb9 -->

The libraries sit on top of each other. Your code is at the top; fast compiled code is at the bottom.

![The toolkit as layers: your code (make_data.py, notebooks, train.py) at the top uses scikit-learn for classic ML and PyTorch for deep learning; both stand on pandas (tables, called DataFrames), which stands on NumPy (arrays of numbers), which runs fast compiled C code (and the GPU for PyTorch). Matplotlib sits at the side and draws charts of any layer.](../../images/ml-toolkit-stack.svg)

Read it from the bottom: NumPy holds numbers, pandas puts names on the columns, scikit-learn learns from the table, and Matplotlib can draw any of it.

## The core stack
<!-- bite: a22c64c8-6cab-414c-8999-c8ad5bb74ea6 -->

Here are the libraries in one table, to come back to. Each one is used on real data in the steps below.

| Library | What it's for |
|---|---|
| **NumPy** | arrays: long lists of numbers you can do maths on all at once ([[machine-learning/07-linear-algebra-calculus-and-optimisation/01-linear-algebra/index\|linear algebra]] in code). Nearly everything else is built on it |
| **pandas** | tables: the `DataFrame`, a spreadsheet you control with code, for loading, cleaning and changing data ([[machine-learning/03-working-with-data/index\|working with data]]) |
| **Matplotlib** | charts: drawing your data so you can see what's going on. **Seaborn** is an add-on that makes common charts in fewer lines |
| **scikit-learn** | classic ML: one way of working for [[machine-learning/06-classical-ml/index\|regression, trees, clustering, PCA]] and many more, plus tools to prepare data and score models. The workhorse for everything that isn't deep learning |
| **PyTorch** | deep learning: neural networks, on the CPU or GPU ([[machine-learning/08-deep-learning/07-training-loop-in-pytorch\|training loop]]) |
| **TensorFlow / Keras** | deep learning too: Google's framework, with Keras as its easier front end. Still common in phone apps and older systems ([[machine-learning/13-mlops/04-monitoring-and-edge\|edge]]) |

## Step 1: make Mama Put's data
<!-- bite: 858a33c4-eb80-45af-a2e2-fa27dcfc4928 -->

Real projects start with someone else's messy data. To learn, we start with clean data where we **know the hidden rule**, so later you can check whether a model found it. The script below makes two years of daily sales. Each day, Mama Put sells about 60 plates, **plus 25 at weekends, minus 15 when it rains, plus 20 in the last week of the month** (payday), plus slow growth, plus a bit of luck.

## Step 1: the generator script
<!-- bite: 3f0485dd-f846-4cf8-ad27-5280ee871f1d -->

Make a file called `make_data.py` in `mama-put-ml`, and copy this into it:

```python
"""Make two years of Mama Put's daily jollof sales and save them to data/mama_put_sales.csv.

Run it from the project folder:  python make_data.py
It uses only Python's standard library, and the same seed always gives the same file.
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(42)                      # same "random" numbers every run, so everyone gets the same data
RAINY_MONTHS = {4, 5, 6, 7, 9, 10}   # Lagos rainy season, roughly

rows = []
start = date(2024, 1, 1)
for i in range(731):                 # 2024 (a leap year, 366 days) + 2025 (365 days)
    day = start + timedelta(days=i)
    weekend = 1 if day.weekday() >= 5 else 0          # Saturday or Sunday
    chance_of_rain = 0.45 if day.month in RAINY_MONTHS else 0.08
    rained = 1 if random.random() < chance_of_rain else 0
    temp_c = round(random.gauss(27 if rained else 31, 1.5), 1)
    payday_week = 1 if day.day >= 25 else 0           # salaries land at the end of the month

    # The hidden rule the models will try to discover:
    plates = (60 + 25 * weekend - 15 * rained + 20 * payday_week
              + 0.02 * i                               # the business slowly grows
              + random.gauss(0, 6))                    # every day has some luck in it
    rows.append({
        "date": day.isoformat(),
        "weekday": day.strftime("%A"),
        "weekend": weekend,
        "rained": rained,
        "temp_c": temp_c,
        "payday_week": payday_week,
        "plates_sold": max(0, round(plates)),
    })

Path("data").mkdir(exist_ok=True)
with open("data/mama_put_sales.csv", "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

print(f"Wrote {len(rows)} days to data/mama_put_sales.csv")
```

## Step 1: run it, and what the code did
<!-- bite: 325c28c9-a473-40a1-b2d1-3af4f1378283 -->

Run it from the terminal, inside `mama-put-ml` with `(.venv)` on:

```bash
python make_data.py
```

It prints `Wrote 731 days to data/mama_put_sales.csv`, and a new `data` folder appears with the file in it. A **CSV** file (comma-separated values) is a table saved as plain text: one line per row, with commas between the columns. Open it in any text editor and you'll see it.

## What the generator code does
<!-- bite: 1ce8fdfa-477e-421d-922c-e63ab2a6acd1 -->

Three lines in the script are worth understanding:

1. **`random.seed(42)`** makes the "random" numbers the same every time. Everyone who runs this gets the same file, so your numbers will match this lesson's.
2. **`random.gauss(0, 6)`** adds luck: a random number that's usually within about 6 of 0. Real sales are never exactly the rule.
3. **The `plates = …` line** is the hidden rule. In real life nobody gives you this line. That's the whole point of ML: the model has to work it out from the data.

**Done when:** `data/mama_put_sales.csv` exists and has 732 lines (731 days plus the header line).

## Or download the data
<!-- bite: 93f96b32-e8a0-4261-ad5c-6119a93829a0 -->

If the script won't run for you, download the same file, [mama_put_sales.csv](https://raw.githubusercontent.com/kingsleydaprime/knowledgebase/main/machine-learning/data/mama_put_sales.csv) (25 KB), and save it as `data/mama_put_sales.csv` inside `mama-put-ml`. Or download it from the terminal, inside `mama-put-ml`:

```bash
python -c "import urllib.request, pathlib; pathlib.Path('data').mkdir(exist_ok=True); urllib.request.urlretrieve('https://raw.githubusercontent.com/kingsleydaprime/knowledgebase/main/machine-learning/data/mama_put_sales.csv', 'data/mama_put_sales.csv')"
```

Either way you get exactly the same 731 days. Every dataset this subject uses is in the same place, [machine-learning/data](https://github.com/kingsleydaprime/knowledgebase/tree/main/machine-learning/data), so you only need the data from there; the code you write yourself, lesson by lesson.

## Step 2: load it with pandas
<!-- bite: 48025636-911f-4679-a2a7-82c438c7e680 -->

Now open `notebooks/explore.ipynb` and type each of these into its own cell, pressing Shift + Enter after each.

```python
import pandas as pd

df = pd.read_csv("../data/mama_put_sales.csv")
df.head()
```

`import pandas as pd` loads pandas and gives it the short name `pd`, which everyone uses. `pd.read_csv` reads the file into a **DataFrame**, a table with named columns. We call it `df` by habit. The path starts with `../` because the notebook is inside the `notebooks` folder, and `..` means "go up one folder". `df.head()` shows the first five rows:

```text
         date    weekday  weekend  rained  temp_c  payday_week  plates_sold
0  2024-01-01     Monday        0       0    32.2            0           61
1  2024-01-02    Tuesday        0       0    30.8            0           51
2  2024-01-03  Wednesday        0       0    32.3            0           63
3  2024-01-04   Thursday        0       1    27.3            0           52
4  2024-01-05     Friday        0       1    27.7            0           53
```

The numbers down the left (0 to 4) are the **index**: pandas' row numbers, starting from 0.

## Step 3: ask the table questions
<!-- bite: 31758961-d975-4cd4-b849-a72dee3c0814 -->

Each of these is one cell. Predict the answer before you run it.

```python
df.shape
```

`(731, 7)`: 731 rows (samples) and 7 columns. Remember [[machine-learning/01-foundations-of-ml/04-types-of-learning-1|Types of Learning 1]]: rows are samples, columns are features.

```python
print(df["plates_sold"].mean().round(1))
```

`75.1`. `df["plates_sold"]` picks out one column. `.mean()` averages it. `.round(1)` keeps one decimal place. So an average day is about 75 plates.

## Step 3: grouping by rain
<!-- bite: 2d49a24a-5948-4ad3-b7bd-3f4e1016ae2a -->

One more question, and this one splits the table in two.

```python
print(df.groupby("rained")["plates_sold"].mean().round(1))
```

```text
rained
0    79.1
1    62.8
Name: plates_sold, dtype: float64
```

`groupby("rained")` splits the table into dry days (0) and rainy days (1), then averages plates in each. Rainy days sell about 16 fewer plates. The hidden rule said 15. Close, but not exact, because of the luck in each day. Hold on to that thought: the model in [[machine-learning/01-foundations-of-ml/10-scikit-learn-1/index|lesson 10]] will do better than this.

**Done when:** your three answers match: `(731, 7)`, `75.1`, and 79.1 against 62.8.

## Step 4: sums with NumPy
<!-- bite: 85ba72c9-d6ab-47ef-a075-7ab36a17f292 -->

pandas is built on NumPy, and you can get the NumPy array behind any column. Try this cell:

```python
plates = df["plates_sold"].to_numpy()
print((plates * 1500).sum(), "naira")
```

It prints `82380000 naira`: if every plate costs ₦1,500, that's what Mama Put took in over two years.

Look at `plates * 1500`. `plates` holds 731 numbers, and one `*` multiplied **every one of them** by 1,500. No loop. That's called **vectorised** maths, and it's why NumPy is fast: the loop happens in C, underneath. In plain Python you'd write a `for` loop over 731 days. On big arrays the NumPy way is many times faster; you'll time the difference yourself in the NumPy lesson. [[machine-learning/02-python-and-data-tools/02-numpy-1/index|NumPy]] goes deeper.

## Step 5: see it with Matplotlib
<!-- bite: 9a762387-1409-4481-a597-5d8659572d6b -->

Numbers in a table are hard to see. A chart shows the whole two years at once. Make one more cell:

```python
import matplotlib.pyplot as plt

weekly = df["plates_sold"].rolling(7).mean()
plt.figure(figsize=(10, 4))
plt.plot(df["plates_sold"], ".", alpha=0.3, label="each day")
plt.plot(weekly, label="7-day average")
plt.legend()
plt.show()
```

`plt.plot` draws a line or dots. `"."` means dots; `alpha=0.3` makes them faint. `rolling(7).mean()` is the average of each day and the six before it, which smooths out the daily bumps so you can see the trend.

## Step 5: what the chart shows
<!-- bite: 0c4e27aa-1c18-4b6b-913d-a13e53ded5e1 -->

Your chart should look like this one, which is drawn from the same data:

![Mama Put's plates sold each day for two years, January 2024 to December 2025, as faint dots, with the 7-day average as an orange line. Most days sit between 50 and 100 plates. The line jumps up once a month, at the end of each month, and the whole picture climbs slowly from left to right; it sits a little lower in the rainy months](../../images/ml-sales-over-time.svg)

## Step 5: four things to look for
<!-- bite: 468ed14d-d7d5-4771-82c3-f2073b715b67 -->

Look for four things, because each is part of the hidden rule:

1. **A jump at the end of every month**: the line spikes up twelve times a year. That's payday week, the $+20$.
2. **Scattered high dots**: the busy days above 100 are mostly weekends, the $+25$. The 7-day average hides them, because every 7 days holds exactly one weekend.
3. **Lower stretches in the middle of the year**: the rainy season, when the $-15$ hits most days.
4. **A slow climb from left to right**: the business growing.

This is exploratory data analysis (EDA), step 5 of "How Machine Learning Works" in [[machine-learning/01-foundations-of-ml/04-types-of-learning-1|Types of Learning 1]]: look before you model.

## Step 6: save it as a script
<!-- bite: 5964138b-1481-4f51-84d2-e9ece4c2ae94 -->

The notebook was for exploring. Now put what worked into a script that runs the same way every time. Make `explore.py` in `mama-put-ml`:

```python
"""A first look at Mama Put's sales: pandas for the table, NumPy for the sums, Matplotlib for the chart."""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

df = pd.read_csv("data/mama_put_sales.csv", parse_dates=["date"])

print(df.shape)                                        # (rows, columns)
print(df["plates_sold"].mean().round(1))               # an average day
print(df.groupby("rained")["plates_sold"].mean().round(1))

plates = df["plates_sold"].to_numpy()                  # the column as a NumPy array
print("money made:", (plates * 1500).sum(), "naira")   # every day at once, no loop

Path("plots").mkdir(exist_ok=True)
weekly = df["plates_sold"].rolling(7).mean()           # average of each 7 days, to smooth the bumps
plt.figure(figsize=(10, 4))
plt.plot(df["date"], df["plates_sold"], ".", alpha=0.3, label="each day")
plt.plot(df["date"], weekly, label="7-day average")
plt.xlabel("date")
plt.ylabel("plates sold")
plt.legend()
plt.tight_layout()
plt.savefig("plots/plates_over_time.png")
print("Saved plots/plates_over_time.png")
```

## Step 6: what changed from the notebook
<!-- bite: d5dc2d55-86e3-4e5d-a109-5af742bb532e -->

Two things changed from the notebook. The path has no `../`, because the script runs from `mama-put-ml` itself. And `parse_dates=["date"]` tells pandas the date column holds dates, not just text, so the chart's bottom axis shows months. Run it with `python explore.py`.

**Done when:** it prints the same numbers as your notebook, ends with `Saved plots/plates_over_time.png`, and that picture looks like the chart above.

## Real Dataset from scikit-learn
<!-- bite: aa836228-59b3-4d5f-af98-d88d142eda3c -->

Now let us see these ideas on a real dataset that comes with scikit-learn.

**Wisconsin Breast Cancer dataset** (cancer for short) which records clinical measurements of breast cancer tumors. Each tumor is labeled as “benign” (for harmless tumors) or “malignant” (for cancerous tumors) and the task is to learn to predict whether a tumor is a malignant based on the measurement of the tissue.

Datasets that are included in scikit-learn are usually stored as **Bunch** objects, which contain some information about the dataset as well as the actual data.

Bunch objects behave like dictionaries, with the added benefit that you can access values using a dot (as in `bunch.key` instead of `bunch["key"]`).

## Looking inside the cancer dataset
<!-- bite: 35ff56f5-064b-4d86-a996-e2822f154076 -->

Try it in a new notebook cell. `load_breast_cancer()` comes with scikit-learn, so there's nothing to download.

```python
from sklearn.datasets import load_breast_cancer

cancer = load_breast_cancer()
print(cancer.keys())
print(cancer.data.shape)
print(cancer.target_names)
```

`cancer.keys()` lists what's inside the Bunch: `data` (the measurements), `target` (the labels, 0 or 1), `target_names`, `feature_names`, `DESCR` (a long description) and a few more. `cancer.data.shape` is `(569, 30)`: 569 tumours (samples), each with 30 measurements (features). `cancer.target_names` is `['malignant' 'benign']`: label 0 means malignant, 1 means benign.

So it's the same shape of problem as Mama Put's, just with different columns: samples, features, and a label to predict. Here the label is one of two classes, so it's binary classification. Mama Put's is a number, so it's regression.

## PyTorch vs TensorFlow, the short version
<!-- bite: 0f3b7c20-ea13-4ecc-8d09-3f5ecc90be6f -->

One row of the core stack table is still a puzzle: why are there two deep learning libraries? Both do deep learning, and these days they can do mostly the same things. **PyTorch** is what most researchers use, and more and more companies too; its code reads like ordinary Python. **TensorFlow** is still strong for putting models inside phone apps (with a tool called TFLite). For learning, PyTorch is the practical pick, and this subject uses it from section 08. Easier wrappers on top of each (PyTorch Lightning, Keras) save typing once you understand the [[machine-learning/08-deep-learning/07-training-loop-in-pytorch|plain training loop]] underneath.

## The environment, in one paragraph
<!-- bite: 46e6d963-7a50-423c-a901-e3ef8c4e6680 -->

You set this up in [[machine-learning/01-foundations-of-ml/08-setting-up-your-workspace/index|lesson 08]], so here's the recap. Real ML work starts in **Jupyter notebooks** for exploring (run a cell, see the result, see the chart) and moves into plain `.py` scripts once something works, as you just did in step 6. Each project has its own **virtual environment**, with packages installed by **pip** from `requirements.txt`. Deep learning on a GPU needs **CUDA**, at the version PyTorch expects. The [[machine-learning/13-mlops/index|MLOps]] section takes this from a notebook all the way to a pipeline that runs by itself.

## Your project so far
<!-- bite: 1bb17b67-7a26-4b20-bf51-8a61f7ac5c3c -->

```text
mama-put-ml/
├── .venv/
├── data/
│   └── mama_put_sales.csv   731 days: date, weekday, weekend, rained, temp_c, payday_week, plates_sold
├── notebooks/
│   └── explore.ipynb        the cells from steps 2 to 5
├── plots/
│   └── plates_over_time.png
├── .gitignore
├── check_setup.py
├── explore.py               the same look, as a script
├── make_data.py             makes the data (the hidden rule is in here)
└── requirements.txt
```

**Done when:** `python make_data.py` then `python explore.py` run without errors in a fresh terminal, and print `(731, 7)`, `75.1`, the rain table, and `money made: 82380000 naira`.

## Check your understanding
<!-- bite: 8ecd6874-5bd0-46d4-8035-65f08c74f06a -->

Try each one before you open the answer.

1. <!-- q: mcq id="0590118e" -->
   Which library is the workhorse for classical ML (trees, SVMs, clustering, PCA)?

   - [ ] NumPy
   - [ ] pandas
   - [x] scikit-learn
   - [ ] PyTorch

   <details><summary>Answer</summary>

   scikit-learn. NumPy is arrays, pandas is tables, and PyTorch is deep learning.

   </details>

2. <!-- q: mcq id="caa694d6" -->
   Which deep learning framework does this subject use?

   - [x] PyTorch
   - [ ] TensorFlow

   <details><summary>Answer</summary>

   PyTorch. Most researchers use it, and its code reads like ordinary Python. TensorFlow keeps strengths in phone apps and edge devices.

   </details>

3. <!-- q: mcq id="7a13082b" -->
   A scikit-learn dataset comes back as a Bunch object. How can you read its `data`?

   - [x] `bunch.data`
   - [x] `bunch["data"]`
   - [ ] Only by converting it to a DataFrame first

   <details><summary>Answer</summary>

   Both. Bunch objects behave like dictionaries, and you can also use a dot.

   </details>

4. <!-- q: open id="e50f6dd1" -->
   The Wisconsin Breast Cancer dataset labels each tumour benign or malignant. What is the learning task, and which type of supervised learning is it?

   <details><summary>Answer</summary>

   To predict whether a tumour is malignant from measurements of the tissue. It is classification, and binary classification in particular, because the output is one of two class labels.

   </details>

5. <!-- q: exact id="c290e77a" answer="(200, 5)" accept="200, 5|(200,5)|200,5" -->
   A DataFrame `df` holds 200 shops, with 5 columns for each. What does `df.shape` show?

   <details><summary>Answer</summary>

   `(200, 5)`: rows first, then columns. Each row is a sample (a shop) and each column a feature.

   </details>

6. <!-- q: mcq id="8ff3514b" -->
   `prices` is a NumPy array of 10,000 prices in naira. What does `prices * 0.075` do?

   - [ ] Gives an error, because you can't multiply a list by a number
   - [ ] Multiplies only the first price
   - [x] Multiplies every one of the 10,000 prices by 0.075, with no loop
   - [ ] Adds 0.075 to the list as a new item

   <details><summary>Answer</summary>

   It multiplies every price at once. That's vectorised maths: the loop runs inside NumPy's fast C code. (On a plain Python list, `*` with a decimal would give an error.)

   </details>

## Before moving on
<!-- bite: 64f70d28-20fd-4c2b-a4b0-3afacf8b3189 -->

NumPy does fast maths on arrays, pandas holds tables, Matplotlib draws charts, scikit-learn makes classic models and PyTorch does deep learning. You made two years of Mama Put's sales, loaded them into a DataFrame, asked it questions, and saw the hidden rule's four parts in a chart: payday, weekends, rain and growth.

**Next:** [[machine-learning/01-foundations-of-ml/10-scikit-learn-1/index|scikit-learn 1: Your First Model]]. You found "rain costs about 16 plates" by grouping. Next, a model finds every part of the rule at once, and predicts tomorrow.

## Related
<!-- bite: 750e2a01-0a1d-49f3-ab6b-eb72a4f4c99e -->
- [[machine-learning/01-foundations-of-ml/04-types-of-learning-1|Types of Learning 1]]: what these tools are for
- [[machine-learning/03-working-with-data/index|Working with Data]]: pandas and NumPy on messier data
- [[machine-learning/02-python-and-data-tools/04-pandas-1/index|pandas]]: more of what DataFrames can do
- [[machine-learning/07-linear-algebra-calculus-and-optimisation/index|Linear Algebra, Calculus and Optimisation]]: what NumPy computes

## About this lesson
<!-- bite: 7bb9845f-2877-4b8a-bebe-cc398a061ec7 -->

**Level:** Beginner. **Covers:** what each library in the ML stack is for, making the Mama Put dataset, loading and questioning it with pandas, vectorised sums with NumPy, a chart with Matplotlib, notebook versus script, and the breast cancer dataset as a Bunch. **Position:** lesson 9 of section 01, step 2 of the Mama Put project. **Source:** the "Real Dataset from scikit-learn" bite is from the SSG 535 class notes, kept word for word; the rest was written for this subject. **Lab:** `make_data.py` and `explore.py` are in `labs/python/` beside this lesson ([on GitHub](https://github.com/kingsleydaprime/knowledgebase/tree/main/machine-learning/01-foundations-of-ml/09-the-ml-toolkit/labs/python)). From the vault root, `python3 labs/run.py the-ml-toolkit` runs them and checks this page still shows the same code. The pandas and NumPy outputs above were worked out from the generated data with plain Python; the run with pandas itself is still to do.
