---
id: 992df499-b743-4bdb-88b5-72b3393051c9
---

# Visualisation 2: seaborn and the EDA Loop

Do hot days sell more jollof, or are hot days just dry days? seaborn and the EDA loop answer it.

## Before you start
<!-- bite: 7569b1ab-4ba8-4f68-86b3-5de38771d7e2 -->

You should have finished [[machine-learning/02-python-and-data-tools/07-visualisation-1/index|Visualisation 1]], so you know Figures and Axes, and bar charts, histograms and scatter plots.

After this lesson you will be able to:

1. draw a histogram, a box plot, a scatter plot and a correlation heatmap with seaborn, one line each, coloured by a group;
2. read a box plot and a correlation number, and say what a correlation can't tell you;
3. run the EDA loop on a new table, and spot a chart that misleads.

**What you'll have at the end:** `eda.py`, which saves one picture of four charts to `plots/eda.png` and prints how strongly each column moves with plates sold. The heat question gets its answer.

## Where we stopped
<!-- bite: 31687428-b72b-4e8e-9393-237a043bdfe5 -->

`charts.py` draws Mama Put's weekday bars, her trend, the spread of her days and a two-coloured scatter, each set up by hand in matplotlib. The scatter showed hot days selling more, but the hot days were also the dry days.

## What seaborn and the EDA loop are
<!-- bite: 3c92c33d-4b1d-415c-bafb-f934cad7606c -->

**seaborn** is a Python library, built on matplotlib, that draws the usual data charts in one line each. You give it the DataFrame and the column names, and it does the grouping, colouring and legend for you.

**EDA** stands for exploratory data analysis: looking at a dataset from several angles before you model it. In practice it's a loop of a few charts you draw for every new table. You saw it named in [[machine-learning/01-foundations-of-ml/04-types-of-learning-1|Types of Learning 1]] as step 5 of an ML project. This lesson draws those charts on Mama Put's data, and settles the heat question on the way.

## Think of it like this
<!-- bite: 8d747c02-7841-4d14-84b7-cab28f5771eb -->

Before Mama Put buys a new stall, she visits the street at different times. Morning and evening, weekday and weekend, sunny and rainy. Each visit shows her something the others don't. Only after a few visits does she trust what she's seen.

The EDA loop is those visits, for a dataset. Each chart is a different time of day: the shape of one column, the groups, two columns together, everything against everything. seaborn makes each visit quick.

**Where the picture stops working.** She can ask the shopkeepers *why* the street is quiet. A chart can show that two things move together, but never why. That's the most important limit in this lesson, and the heatmap below shows it.

## Terms used in this lesson
<!-- bite: edab4292-daf9-47a9-92ed-ce522e3edd33 -->

1. **seaborn**: This is a charting library built on matplotlib that works directly with DataFrames and column names.
2. **hue**: This is seaborn's word for "colour by this column", like `hue="rained"`.
3. **Box plot**: This shows a column's spread as a box from the first to the third quartile, a line at the median, and whiskers out to the usual range.
4. **Outlier**: This is a value far outside the usual range. A box plot draws each one as its own dot.
5. **Correlation**: This is a number from $-1$ to $1$ saying how closely two columns move together in a straight-line way. 0 means not at all.
6. **Heatmap**: This is a grid of coloured squares, one per pair of columns, coloured by a number like the correlation.
7. **Confounder**: This is a third thing that drives two others, making them move together even though neither causes the other.

## Step 1: install seaborn
<!-- bite: 16dcbf17-b375-4223-9bda-7f655dcf686e -->

seaborn isn't in your `.venv` yet. Add it to `requirements.txt` on its own line, then install, in `mama-put-ml` with `(.venv)` on:

```bash
pip install -r requirements.txt
```

pip skips everything already installed and fetches only seaborn.

**Done when:** `python -c "import seaborn"` prints nothing and no error.

## Step 2: four charts, one line each
<!-- bite: 6e1fb231-02a5-4404-be79-065344853208 -->

Make `eda.py`. After loading the data, make one Figure with a 2-by-2 grid of Axes, and give each seaborn chart its Axes with `ax=`:

```python
fig, axes = plt.subplots(2, 2, figsize=(12, 9))
sns.histplot(data=df, x="plates_sold", hue="rained", binwidth=10, ax=axes[0, 0])
sns.boxplot(data=df, x="weekday", y="plates_sold", order=order, ax=axes[0, 1])
sns.scatterplot(data=df, x="temp_c", y="plates_sold", hue="rained", ax=axes[1, 0])
```

Compare the scatter with Visualisation 1: there you split the table into dry and wet and called `scatter` twice. Here `hue="rained"` does the split, the colours and the legend. `order=order` puts the weekdays Monday to Sunday, the trap from pandas 2. The histogram with `hue="rained"` draws rainy and dry days in two colours, on top of each other.

## Reading a box plot
<!-- bite: ea7af31f-2489-4a84-a9bc-dc3be0e9d136 -->

The box plot is new. It shows each weekday's spread of days in one shape.

![Box plots of plates sold for each weekday, Monday to Sunday. Monday's box runs from 60 to 75 with a median line at 66; Tuesday's from 57 to 75, median 66; Wednesday's from 63 to 76, median 69; Thursday's 62 to 76, median 67.5; Friday's 59 to 77, median 67. Saturday's box sits much higher, 86 to 101, median 93, and Sunday's 83 to 99, median 92.5. Whiskers stretch out to the usual range, and a few dots beyond them are outliers, such as Sunday's 124, 127, 128 and 131.](../../images/dt-boxplot-weekday.svg)

Read one box: the middle line is the median, the box holds the middle half of the days (the 25% to the 75% quartile from `describe`), and the whiskers reach the furthest days that aren't unusual. Dots beyond them are **outliers**. Sunday's four dots are the record days from pandas 3. Where a bar chart showed one average per day, the box plot shows the whole spread: weekend boxes don't even overlap the weekday ones.

## Step 3: the correlation heatmap
<!-- bite: 72647e15-1906-4935-a5f4-229245fe652c -->

The fourth chart answers the heat question. Add:

```python
corr = df[["weekend", "rained", "temp_c", "payday_week", "plates_sold"]].corr()
sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", vmin=-1, vmax=1, ax=axes[1, 1])
```

`.corr()` works out the **correlation** between every pair of columns: a number from $-1$ to $1$. Close to 1, they rise together; close to $-1$, one rises as the other falls; close to 0, no straight-line link. `sns.heatmap` draws the table as coloured squares, and `annot=True` writes each number in its square.

## Seeing the correlations
<!-- bite: 9d0d3bc8-546f-446b-9b91-9311a22f0f55 -->

Here is the heatmap. Read the bottom row, plates sold against everything else.

![A 5 by 5 correlation heatmap of weekend, rained, temp_c, payday_week and plates_sold, red for positive and blue for negative. Plates sold correlates 0.66 with weekend, minus 0.40 with rained, 0.25 with temp_c and 0.50 with payday_week. Temperature and rained correlate minus 0.72, a strong blue square. Every other pair, such as weekend with rained, is close to 0.](../../images/dt-corr-heatmap.svg)

Weekend 0.66, payday 0.50, rain $-0.40$: the three parts of the hidden rule, all there. And temperature, 0.25. So does heat sell jollof?

## The heat question, answered
<!-- bite: 59f916cc-7761-4ae3-854c-c7b4a8f58ef2 -->

Look at the square for temperature against rain: $-0.72$. Rainy days are much cooler. Now open `make_data.py` from The ML Toolkit and read the hidden rule: weekend, rain, payday and growth. **Temperature isn't in it.** Heat sells no plates at all.

So why 0.25? Because rain drives both. Rain cuts sales, and rain cools the day. Hot days sell more only because hot days are dry. Rain here is a **confounder**: a third thing that makes two others move together. Remember this one: **correlation shows that two things move together, never which one causes the other, or whether either does**. Mama Put's data was made by a rule we can read, so we can check; with real data you can't, and that's exactly when a chart can fool you.

## Step 4: the whole script
<!-- bite: 3198779a-f086-47b8-9f77-78bfce43e59c -->

Here is `eda.py` in full:

```python
"""The EDA loop with seaborn: one variable, groups, a relationship and the correlations, in four charts."""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

df = pd.read_csv("data/mama_put_sales.csv")
order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
Path("plots").mkdir(exist_ok=True)

fig, axes = plt.subplots(2, 2, figsize=(12, 9))
sns.histplot(data=df, x="plates_sold", hue="rained", binwidth=10, ax=axes[0, 0])
sns.boxplot(data=df, x="weekday", y="plates_sold", order=order, ax=axes[0, 1])
sns.scatterplot(data=df, x="temp_c", y="plates_sold", hue="rained", ax=axes[1, 0])
corr = df[["weekend", "rained", "temp_c", "payday_week", "plates_sold"]].corr()
sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", vmin=-1, vmax=1, ax=axes[1, 1])
axes[0, 1].tick_params(axis="x", rotation=45)
fig.tight_layout()
fig.savefig("plots/eda.png", dpi=150)

print(corr["plates_sold"].round(2).sort_values())
print("Saved plots/eda.png")
```

`tick_params(axis="x", rotation=45)` tilts the weekday names so they don't overlap.

## Step 4: run it
<!-- bite: 838c1e1e-2e8d-40fc-bf63-6618c62ee82a -->

Run `python eda.py`. It should print:

```text
rained        -0.40
temp_c         0.25
payday_week    0.50
weekend        0.66
plates_sold    1.00
Name: plates_sold, dtype: float64
Saved plots/eda.png
```

`plates_sold` against itself is always 1.00. Everything else matches the heatmap's bottom row.

**Done when:** `plots/eda.png` holds four charts, the box plot runs Monday to Sunday, and your printed correlations match these.

## The EDA loop, for any table
<!-- bite: 4092722c-f895-4b70-a7f9-dc8a4f23d981 -->

These four charts, plus one, are the loop you run on every new dataset:

1. **One column's shape:** `sns.histplot`. Is it lopsided? Are there odd values?
2. **One column across groups:** `sns.boxplot`. Do the groups differ, and by how much compared with their spread?
3. **Two columns together:** `sns.scatterplot`, with `hue=` for a third. Do they move together?
4. **Everything against everything:** `sns.heatmap(df.corr(numeric_only=True), annot=True)`. Which columns move with the one you want to predict, and which repeat each other?
5. **How often each category appears:** `sns.countplot(data=df, x="weekday")`. Are some groups tiny?

That set answers most "what does this data look like?" questions before you train anything. `sns.pairplot(df)` draws every pair at once, which is a quick first look for a small table.

## Honest charts
<!-- bite: 1bb1945f-ea11-486d-9b8d-fb5cf22e0184 -->

A chart can tell the truth with every number right and still mislead. The most common way is a cut-off axis.

![Two bar charts of the same numbers: dry days average 79.1 plates and rainy days 62.8. On the left, the y axis starts at 60, so the rainy bar looks about a seventh as tall as the dry one, as if rain wiped out most of her sales. On the right, the y axis starts at 0, and the rainy bar is clearly about four fifths of the dry one: rain costs about 16 plates in 79.](../../images/dt-honest-axis.svg)

Rain costs about 16 plates in 79, a fifth. The left chart makes it look like most of her business. So: **bar charts start at 0**, because a bar's length is the value. Line charts may zoom in, because they show change. And a title that says what the chart shows, like "Weekends sell about 25 more plates", leaves less room to misread it. [[data-science/05-data-visualization|Data Visualization]] covers this properly.

## Beyond these two libraries
<!-- bite: 9b76cfb3-f514-4044-8895-41105898afc3 -->

matplotlib and seaborn make pictures: files you save and look at. For charts you can hover over and zoom, in a notebook or on a web page, **Plotly** and **Altair** make interactive charts from one-liners much like seaborn's. For managers who want a dashboard they can click, the data usually moves to a business tool like Power BI or Tableau. But for exploring data and for reports, matplotlib and seaborn cover nearly everything, and every chart in this subject is drawn with them.

## Your project so far
<!-- bite: 554f5cfc-dc9b-4adf-866d-0df2b69f83da -->

```text
mama-put-ml/
├── plots/
│   ├── eda.png             NEW: histogram, box plot, scatter and heatmap
│   ├── plates_over_time.png
│   ├── three_views.png
│   └── weekday_bars.png
├── ...                     (everything from before)
├── charts.py
├── eda.py                  NEW: the EDA loop in seaborn, and the correlations
└── requirements.txt        now with seaborn
```

That's section 02 done: plain Python, NumPy, pandas and charts, all on Mama Put's two years.

## Common mistakes
<!-- bite: bba029ce-44ee-4a51-a527-cf441f31f60b -->

1. **Reading correlation as cause.** Temperature correlates 0.25 with plates and causes none of them.
2. **Correlation near 0 means "no link".** It means no *straight-line* link. A curve, like sales that peak at a middle price, can have a correlation near 0.
3. **A bar chart that doesn't start at 0.** It makes small differences look huge.
4. **Forgetting `order=` for named groups.** seaborn, like pandas, sorts text A to Z unless told otherwise.

## Check your understanding
<!-- bite: b4e8f81c-ecaf-4f8f-93de-72208b8f1c74 -->

Try each one before you open the answer.

1. <!-- q: mcq id="456a0c1d" -->
   In `sns.scatterplot(data=df, x="price", y="sales", hue="city")`, what does `hue="city"` do?

   - [x] Colours each dot by its city, with a legend
   - [ ] Draws one separate chart per city
   - [ ] Sorts the dots by city

   <details><summary>Answer</summary>

   It colours each dot by the value in `city` and adds a legend. Separate charts per group would need something like `sns.relplot(…, col="city")`.

   </details>

2. <!-- q: exact id="567b1d2e" answer="70" -->
   A box plot of a shop's daily sales has its box from 40 to 70, with a line at 52. Three quarters of days sold at most how much?

   <details><summary>Answer</summary>

   70. The box runs from the first quartile (25%) to the third (75%), so the top of the box is the 75% mark. The line, 52, is the median.

   </details>

3. <!-- q: mcq id="678c2e3f" -->
   Which correlation shows the strongest link between two columns?

   - [ ] 0.30
   - [ ] 0.55
   - [x] $-0.85$
   - [ ] 0.05

   <details><summary>Answer</summary>

   $-0.85$. Strength is how far the number is from 0, in either direction. The minus sign only says one goes down as the other goes up.

   </details>

4. <!-- q: mcq id="789d3f40" -->
   Across a city, ice cream sales and drownings correlate 0.8. What's the most likely explanation?

   - [ ] Ice cream causes drowning
   - [ ] Drowning makes people buy ice cream
   - [x] Hot weather drives both: more swimming and more ice cream

   <details><summary>Answer</summary>

   Hot weather is a confounder: it raises both. The correlation is real, but neither causes the other, just like temperature and Mama Put's plates, where rain drives both.

   </details>

5. <!-- q: mcq id="89ae4051" -->
   A bar chart compares two shops' sales, 950 and 1,000, with the y axis starting at 900. What's wrong with it?

   - [x] The 1,000 bar looks twice as tall as the 950 one, though the difference is only 5%
   - [ ] Nothing: zooming in shows the difference better
   - [ ] Bar charts should never have a y axis

   <details><summary>Answer</summary>

   From a base of 900, the bars are 50 and 100 tall, so one looks double the other. A bar's length is read as the value, so bar charts start at 0.

   </details>

6. <!-- q: open id="9abf5162" -->
   Name the charts of the EDA loop, and say which question each one answers.

   <details><summary>Answer</summary>

   A histogram answers "what shape is this one column?" A box plot answers "how does this column differ across groups?" A scatter plot answers "do these two columns move together?", with colour for a third. A correlation heatmap answers "which columns move with which, and with the one I want to predict?" A count plot answers "how often does each category appear?"

   </details>

## Before moving on
<!-- bite: 7e3f770c-1b05-49e9-bc6c-2fa44222a2a7 -->

seaborn draws data charts in one line from a DataFrame and column names, with `hue=` to colour by a group and `ax=` to place each chart. A box plot shows a group's median, middle half and outliers. A correlation, from $-1$ to $1$, shows how two columns move together, never why: temperature correlated with plates only because rain drives both. Run the EDA loop on every new table, and start bar charts at 0.

**Next:** [[machine-learning/03-working-with-data/index|Working with Data]], section 03. Mama Put's data is clean and made by a rule. Real data isn't: it has gaps, wrong values and dates that need turning into features. Section 03 uses everything from this section to get it ready for a model.

## Related
<!-- bite: f21bceef-2ae6-4c85-a985-8193e885cc49 -->

- [[data-science/04-exploratory-data-analysis|Exploratory Data Analysis]]: the EDA loop, as a full method
- [[data-science/05-data-visualization|Data Visualization]]: choosing charts, and keeping them honest
- [[machine-learning/04-probability-and-statistics/index|Probability and Statistics]]: what correlation measures, properly

## About this lesson
<!-- bite: 03289158-04d3-4a0e-a129-7e89d34a4130 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".

**Level:** Beginner to intermediate. Part 2 of 2 on visualisation, and the last lesson of section 02. **Covers:** seaborn with `data=`, `x=`, `y=`, `hue=` and `ax=`, histograms by group, box plots and outliers, scatter plots by group, correlation and the heatmap, confounders, the EDA loop, honest axes, and interactive charts. Written on 2026-12-03 from the second half of an older visualisation note, on Mama Put's data, where the temperature puzzle has a known answer. **Checked:** the box plot quartiles and outliers and the correlations are computed from the data and asserted by `scripts/diagrams/ml_data_tools.py`. **Lab:** `eda.py` is in `labs/python/` beside this lesson ([on GitHub](https://github.com/kingsleydaprime/knowledgebase/tree/main/machine-learning/02-python-and-data-tools/08-visualisation-2/labs/python)); `python3 labs/run.py visualisation-2` makes the data, runs it, and checks this page still shows the same code.
