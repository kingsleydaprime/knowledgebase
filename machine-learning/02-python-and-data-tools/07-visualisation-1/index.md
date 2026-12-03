---
id: 1127611c-c297-4469-b535-5eac9c8db5cd
---

# Visualisation 1: matplotlib

You've got Mama Put's averages by weekday, by month and by rain, but a table of numbers is slow to read. So how do you turn them into pictures?

## Before you start
<!-- bite: 03410bf1-5cf0-4a2d-80f0-968376a3f2d8 -->

You should have finished [[machine-learning/02-python-and-data-tools/06-pandas-3/index|pandas 3]], so you can load the table, group it and sort it. You drew one chart already, the sales over two years, in [[machine-learning/01-foundations-of-ml/09-the-ml-toolkit/index|The ML Toolkit]].

After this lesson you will be able to:

1. say what a Figure and an Axes are, and draw on an Axes with its own methods;
2. pick the right chart for the question: a bar chart, a line, a histogram or a scatter plot;
3. put several charts in one Figure, label them, and save them to a file.

**What you'll have at the end:** `charts.py`, which saves two pictures to `plots/`: Mama Put's weekday bar chart, and three views side by side (the trend, the spread of her days, and temperature against plates).

## Where we stopped
<!-- bite: 129fc594-d095-46c9-bfa4-3f8cf3613099 -->

`pandas_prices.py` joined in the 2025 price, worked out the real takings and found her best days. Across the pandas lessons you've printed a lot of tables. In this lesson those same numbers become charts.

## What data visualisation is
<!-- bite: cef4b3bb-c4cc-41e5-be68-aec3a0575611 -->

Data visualisation is turning numbers into pictures, like bar charts, line charts and histograms, so you can see patterns at a glance. The spending chart in a bank app and the step graph in a fitness app are the same idea.

In Python, nearly every chart is drawn by **matplotlib**, either directly or by a library built on it. This lesson teaches matplotlib's way of thinking, Figures and Axes, and four kinds of chart. The next lesson adds seaborn, which draws the usual data charts in one line.

## Think of it like this
<!-- bite: 90d5e715-9d14-4517-8c5e-9582e0e72651 -->

Mama Put pins her charts on a noticeboard behind the counter. The board itself is the **Figure**: the whole space. Each chart pinned to it is an **Axes**: one drawing, with its own lines, labels and title. A board can hold one chart, or a row of three.

To change a chart, you go to that chart and write on it: a title on this one, a label on that one. You don't shout at the whole board.

**Where the picture stops working.** On a real board, "axes" would mean the two lines along the edges of a chart. In matplotlib, an Axes (with the s, even for one) means the **whole chart**. The two edge lines are called the x axis and the y axis. Yes, it's confusing. Everybody gets it wrong once.

## Terms used in matplotlib
<!-- bite: 6d421b79-03f2-4964-b4bc-0fdc1c8ff2c0 -->

1. **Figure**: This is the whole picture, the canvas that holds one or more charts.
2. **Axes**: This is one chart inside a Figure, with its own data, axes, labels and title. The plural is also axes.
3. **Bar chart**: This shows one bar per group, its height the value. It's for comparing groups.
4. **Line chart**: This joins values in order with a line. It's for change over time.
5. **Histogram**: This counts how many values fall in each range, and draws a bar per range. It shows the shape of one column.
6. **Scatter plot**: This draws one dot per row, at its x value and its y value. It shows how two columns move together.
7. **dpi**: The letters stand for dots per inch. It sets how sharp a saved picture is.

## Step 1: one Figure, one Axes
<!-- bite: 86759e1a-770d-49a2-a012-2c9c86968b90 -->

Make `charts.py` in `mama-put-ml`. Start with the weekday averages from pandas 2, in week order:

```python
df = pd.read_csv("data/mama_put_sales.csv", parse_dates=["date"])
order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
by_day = df.groupby("weekday")["plates_sold"].mean().reindex(order)
Path("plots").mkdir(exist_ok=True)

fig, ax = plt.subplots(figsize=(8, 4))               # one Figure holding one Axes
ax.bar([d[:3] for d in order], by_day)
ax.set_title("Weekends sell about 25 more plates")
ax.set_ylabel("average plates sold")
fig.savefig("plots/weekday_bars.png", dpi=150)
```

`plt.subplots()` makes a Figure and an Axes and gives you both. Everything after that is done **on** `ax`: `ax.bar` draws the bars, `ax.set_title` and `ax.set_ylabel` label it. `[d[:3] for d in order]` is a comprehension that shortens each name to three letters for the labels. `fig.savefig` saves the whole Figure; `dpi=150` makes it sharp enough to print.

## Seeing the bar chart
<!-- bite: 807b90fb-e7e4-4415-bcce-2eaec1311f90 -->

Your `plots/weekday_bars.png` should look like this one, drawn from the same numbers.

![A bar chart titled Weekends sell about 25 more plates. Seven bars, Mon to Sun, with heights 66.8, 66.8, 69.2, 68.6, 68.0, 94.1 and 92.5 average plates sold. The five weekday bars sit together in the high 60s and the Sat and Sun bars stand about 25 plates taller. The y axis starts at 0.](../../images/dt-chart-weekday-bars.svg)

Notice the title. It doesn't say "Plates by weekday"; it says what the chart shows. A reader who reads only the title still gets the point.

## Figures and Axes, named
<!-- bite: 3e000425-490e-4df4-add9-584a6710f7de -->

In The ML Toolkit you wrote `plt.plot(…)` and `plt.legend()`, with no `fig` or `ax`. That's matplotlib's short way: `plt` draws on "the current Axes", whichever one that is. It's fine for one quick chart. As soon as a Figure has more than one chart, you need to say which one you mean, so this subject uses `fig, ax` from now on.

![The parts of a matplotlib picture. The outer box is the Figure, the whole canvas, made by plt.subplots. Inside it is one Axes, the chart itself, with a title at the top (ax.set_title), the y axis on the left with its label (ax.set_ylabel), the x axis along the bottom with its label (ax.set_xlabel), the plotted data in the middle (ax.bar, ax.plot, ax.hist or ax.scatter), and a legend in a corner (ax.legend). fig.savefig saves the whole Figure.](../../images/dt-figure-axes.svg)

## Step 2: three charts in one Figure
<!-- bite: 38950b27-6b09-4319-af89-3b0118a8604f -->

Now a Figure with three Axes in a row. Add:

```python
fig, axes = plt.subplots(1, 3, figsize=(15, 4))      # one Figure, three Axes side by side
axes[0].plot(df["date"], df["plates_sold"].rolling(7).mean())
axes[0].set_title("7-day average over two years")
axes[1].hist(df["plates_sold"], bins=range(30, 150, 10))
axes[1].set_title("How many days sold each amount")
```

`plt.subplots(1, 3)` means 1 row of 3 charts, and `axes` is now an array of three Axes. `axes[0]` is the first, and you draw on each one separately. The first is the line chart from The ML Toolkit, now on its own Axes. The second is a **histogram**: `bins=range(30, 150, 10)` makes bars for 30–39 plates, 40–49, and so on up to 130–139.

## Seeing the histogram
<!-- bite: dfd2beab-3b8d-49b9-951e-b75437195d16 -->

The histogram answers "what does a typical day look like?" by counting the days in each range.

![A histogram of Mama Put's 731 days, with bars for each range of 10 plates. 30 to 39 plates: 5 days. 40s: 43. 50s: 87. 60s: 168. 70s: 152. 80s: 115. 90s: 100. 100s: 39. 110s: 12. 120s: 9. 130s: 1. The tallest bars are the 60s and 70s, and the bars thin out to the right in a long tail of busy days.](../../images/dt-chart-hist.svg)

Most days sell 60 to 89 plates: the 60s, 70s and 80s hold 435 of the 731. On the right there's a long, thin tail: the weekends in payday week. Remember the "normal" band from pandas 2, 60 to 89, with exactly 435 days? This is the same count, drawn.

## Step 3: a scatter plot, in two colours
<!-- bite: afd345d3-3069-487a-88c7-5bf785364c64 -->

The third chart asks whether hot days sell more. Add:

```python
dry, wet = df[df["rained"] == 0], df[df["rained"] == 1]
axes[2].scatter(dry["temp_c"], dry["plates_sold"], s=8, alpha=0.5, label="dry")
axes[2].scatter(wet["temp_c"], wet["plates_sold"], s=8, alpha=0.5, label="rained")
axes[2].set_xlabel("temperature (°C)")
axes[2].legend()
fig.tight_layout()
fig.savefig("plots/three_views.png", dpi=150)
```

Each `scatter` call draws one dot per day: temperature across, plates up. Calling it twice on the same Axes, once for dry days and once for rainy days, gives two colours, and `label=` names each for the legend. `s=8` sets the dot size and `alpha=0.5` makes them see-through, so piled-up dots show darker. `fig.tight_layout()` stops the three charts' labels overlapping.

## Seeing the scatter plot
<!-- bite: 023b24f4-a4ea-478e-9bbb-dd07caa15017 -->

Here is what the third chart shows.

![A scatter plot of 731 days: temperature in degrees Celsius across, from about 22 to 37, and plates sold up, from 37 to 131. The dry days, in blue, sit mostly between 28 and 35 degrees. The rainy days, in orange, sit mostly between 23 and 30 degrees and lower down, around 45 to 80 plates. The two clouds overlap in the middle.](../../images/dt-chart-scatter.svg)

Hot days do seem to sell more: the cloud leans up to the right. But look at the colours. The rainy days are the cool ones, *and* the low ones. So is it the heat that sells jollof, or is it just that hot days are dry days? This chart can't tell you. The next lesson can.

## Step 4: the whole script
<!-- bite: 31f24b61-697e-4378-9b1e-5b34f187672c -->

Here is `charts.py` in full:

```python
"""Charts of Mama Put's sales with matplotlib's Figure and Axes, saved to plots/."""
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

df = pd.read_csv("data/mama_put_sales.csv", parse_dates=["date"])
order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
by_day = df.groupby("weekday")["plates_sold"].mean().reindex(order)
Path("plots").mkdir(exist_ok=True)

fig, ax = plt.subplots(figsize=(8, 4))               # one Figure holding one Axes
ax.bar([d[:3] for d in order], by_day)
ax.set_title("Weekends sell about 25 more plates")
ax.set_ylabel("average plates sold")
fig.savefig("plots/weekday_bars.png", dpi=150)

fig, axes = plt.subplots(1, 3, figsize=(15, 4))      # one Figure, three Axes side by side
axes[0].plot(df["date"], df["plates_sold"].rolling(7).mean())
axes[0].set_title("7-day average over two years")
axes[1].hist(df["plates_sold"], bins=range(30, 150, 10))
axes[1].set_title("How many days sold each amount")
dry, wet = df[df["rained"] == 0], df[df["rained"] == 1]
axes[2].scatter(dry["temp_c"], dry["plates_sold"], s=8, alpha=0.5, label="dry")
axes[2].scatter(wet["temp_c"], wet["plates_sold"], s=8, alpha=0.5, label="rained")
axes[2].set_xlabel("temperature (°C)")
axes[2].legend()
fig.tight_layout()
fig.savefig("plots/three_views.png", dpi=150)
print("Saved plots/weekday_bars.png and plots/three_views.png")
```

Run `python charts.py`. It prints `Saved plots/weekday_bars.png and plots/three_views.png`.

**Done when:** both pictures are in `plots/`, the bar chart matches the one above, and the three views show the trend line, a histogram tallest in the 60s and 70s, and the two-coloured scatter.

## Your project so far
<!-- bite: 90948019-168f-4ab2-a4f2-195a619d3550 -->

```text
mama-put-ml/
├── plots/
│   ├── plates_over_time.png
│   ├── three_views.png      NEW: trend, histogram and scatter in one Figure
│   └── weekday_bars.png     NEW: the weekday averages
├── ...                      (everything from before)
└── charts.py                NEW: Figure and Axes, four kinds of chart, saved to files
```

## Common mistakes
<!-- bite: d8a18022-398c-4e44-8773-3b9de41a4525 -->

1. **Mixing `plt.` and `ax.` in one Figure.** `plt.title(…)` labels whichever Axes matplotlib thinks is current, which may not be the one you meant. With `fig, ax`, use `ax.set_title`.
2. **The wrong chart for the question.** A line chart joins points in order, so it only makes sense when the order means something, like time. For weekdays as groups, use bars.
3. **Bins that cut off the end.** `range(30, 140, 10)` would end at 130, so the one 131-plate day falls off the histogram. Check that the last bin edge is above the maximum.
4. **Saving after `plt.show()`.** In a script, `show()` can leave an empty Figure behind. Save first, then show.

## Check your understanding
<!-- bite: d98d1bbf-a2cd-4dad-84fd-b1f0ae5eed4f -->

Try each one before you open the answer.

1. <!-- q: mcq id="ef0a63b7" -->
   In matplotlib, what is an Axes?

   - [ ] The two lines along the bottom and left of a chart
   - [x] One whole chart inside a Figure, with its own data, labels and title
   - [ ] The whole picture you save to a file

   <details><summary>Answer</summary>

   One whole chart. The two edge lines are the x axis and y axis; the whole picture is the Figure.

   </details>

2. <!-- q: exact id="f01b74c8" answer="6" accept="six" -->
   `fig, axes = plt.subplots(2, 3)`. How many charts does the Figure hold?

   <details><summary>Answer</summary>

   6: 2 rows of 3. `axes` is then a 2-by-3 array, and `axes[1, 2]` is the bottom-right chart.

   </details>

3. <!-- q: mcq id="012c85d9" -->
   A shop wants to see whether bigger discounts go with more items sold, one dot per day. Which chart?

   - [ ] Bar chart
   - [ ] Histogram
   - [x] Scatter plot
   - [ ] Line chart

   <details><summary>Answer</summary>

   A scatter plot: one dot per day, discount across and items up, shows how the two move together.

   </details>

4. <!-- q: exact id="123d96ea" answer="3" accept="three" -->
   Ten exam scores are 42, 55, 58, 61, 63, 67, 71, 74, 88 and 93. A histogram uses bins of width 10 starting at 40 (40–49, 50–59, …). How tall is the bar for the 60–69 bin?

   <details><summary>Answer</summary>

   3: the scores 61, 63 and 67. A histogram bar's height is the number of values in its range.

   </details>

5. <!-- q: mcq id="234ea7fb" -->
   You want each weekday's average sales, Monday to Sunday. Which chart fits best?

   - [x] A bar chart, one bar per weekday
   - [ ] A line chart joining the seven averages
   - [ ] A histogram of the seven averages

   <details><summary>Answer</summary>

   A bar chart. Weekdays are groups to compare. A line suggests a smooth change between them, and a histogram would count the averages instead of showing them.

   </details>

6. <!-- q: open id="345fb80c" -->
   The scatter plot shows hotter days selling more plates. Why can't you conclude from it that heat makes Mama Put sell more?

   <details><summary>Answer</summary>

   Because on this data, the hot days are also the dry days: the rainy days are the cool ones. Rain is known to cut sales, so the hot days may sell more only because they're dry. Two things moving together on a chart doesn't show that one causes the other; something else, here rain, can drive both.

   </details>

## Before moving on
<!-- bite: 2782914c-d399-489b-8901-3d1827916c3d -->

A Figure is the whole picture; an Axes is one chart in it. `fig, ax = plt.subplots()` gives you both, and you draw and label on `ax`. Bars compare groups, a line shows change over time, a histogram shows the shape of one column, and a scatter plot shows how two columns move together. `fig.savefig` saves the result.

**Next:** [[machine-learning/02-python-and-data-tools/08-visualisation-2/index|Visualisation 2: seaborn and the EDA Loop]]. The scatter plot left a question open: is it heat, or is it rain? Next, seaborn draws the usual data charts in one line each, and a correlation chart answers it.

## Related
<!-- bite: 6b2492b5-2286-4cea-8820-ee23e8855e16 -->

- [[data-science/05-data-visualization|Data Visualization]]: which chart to choose, and how to keep it honest
- [[research/10-figures-tables-and-presenting-data|Figures, Tables and Presenting Data]]: charts for a report or paper
- [[machine-learning/01-foundations-of-ml/09-the-ml-toolkit/index|The ML Toolkit]]: the first chart of Mama Put's sales

## About this lesson
<!-- bite: 0c011d32-8ee3-436f-bb7f-01ad6c50a034 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".

**Level:** Beginner. Part 1 of 2 on visualisation, lesson 7 of section 02. **Covers:** the Figure and Axes model, `plt.subplots`, bar charts, line charts, histograms and bins, scatter plots in two colours, labels, legends, `tight_layout` and `savefig`, and choosing a chart for the question. Rewritten on 2026-12-03 from an older visualisation note, split into two parts, on Mama Put's data. **Checked:** the weekday bars, the histogram counts and the scatter plot are drawn from the data by `scripts/diagrams/ml_data_tools.py`, which asserts the lesson's numbers. **Lab:** `charts.py` is in `labs/python/` beside this lesson ([on GitHub](https://github.com/kingsleydaprime/knowledgebase/tree/main/machine-learning/02-python-and-data-tools/07-visualisation-1/labs/python)); `python3 labs/run.py visualisation-1` makes the data, runs it, and checks this page still shows the same code.
