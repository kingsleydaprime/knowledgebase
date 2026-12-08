---
id: 9baa1dac-26e9-404c-8cd3-d4203dd2b764
---

# Figures, Tables and Presenting Data

Presenting data is choosing how your results meet the reader's eye: which ones become figures, which become tables, and how to draw them so they show the truth at a glance.

## Before you start
<!-- bite: 3e312859-3757-4bbf-b7cf-0193d06ab127 -->

Read [[research/09-scientific-writing-craft|Scientific Writing Craft]] first, and have a complete, revised `paper.md`. You also need `data.csv` and the output of `analyse.py` from [[research/06-analyzing-and-interpreting-results|Analysing and Interpreting Results]], and Python 3 with `uv` (or `pip install matplotlib`).

After this lesson you will be able to:

1. decide which results become figures, which become tables, and which stay as a sentence;
2. draw a figure a skimmer understands in ten seconds, with a caption that stands on its own;
3. spot the ways charts mislead, and keep your own honest;
4. make figures everyone can read: in greyscale, for colour-blind readers, and at any size;
5. draw your paper's figures from your data with a script, so they can be redrawn in seconds.

## What presenting data is
<!-- bite: 19b1e8ee-3986-4d65-8862-66c2011da9af -->

Your results already exist as numbers in `results.md`. Presenting them is deciding what form each one takes on the page. Some belong in a **figure**: a chart, so the reader sees a pattern at once. Some belong in a **table**, so the reader can look up an exact value. Some are just a number in a sentence.

The choice matters more than it seems, because many readers look at the figures before they read a word. A good figure can carry your whole result. A bad one hides it, and a dishonest one misleads, even when every number in it is correct.

## Where we stopped
<!-- bite: 0aa53129-16bf-4c4a-90fb-1592e51b3373 -->

`paper.md` is a complete, revised draft: title, abstract, all six sections, acknowledgements and references. Its Results section has the numbers in a rough table and in sentences. No figures yet. In this lesson your results become two figures and one clean table, drawn by a script from `data.csv`.

## Think of it like this
<!-- bite: ce8e7288-3506-491a-ac6e-76a36ae5cce1 -->

Think of a football match. The **highlights** show you in two minutes who played better and how the goals came. The **match statistics sheet** gives you the exact numbers: 54% possession, 11 shots, 3 on target. You watch the highlights to understand the game, and check the sheet when you need a number.

A figure is the highlights; a table is the sheet. Your paper usually needs both, for different readers.

**Where the analogy stops working.** A highlights reel is allowed to leave out the boring bits and the other side's chances. A figure isn't. It has to show the whole result fairly, including the parts that don't flatter you.

## Readers look at figures first
<!-- bite: 135705ae-bf60-4e2a-9b5a-313c197b6d69 -->

Watch how people read papers (you did it yourself in [[research/02-reading-papers|Reading Papers]]): title, abstract, then a flick through the **figures**, and only then, maybe, the text. So:

1. **Your key result should be a figure** a skimmer understands in about ten seconds.
2. **Each figure makes one point.** If you can't say its point in one sentence, it's two figures, or none.
3. **Figure and text agree.** The text says what the figure shows ("app B called rain right on 79% of days, Figure 1"), and the figure shows what the text says.

For the weather study, the key result is that one app beat the simple guesses and the others barely did. That's Figure 1.

## Figure, table or sentence?
<!-- bite: fd5abf00-8d68-4db3-8c31-612905b26db7 -->

Ask what the reader needs from each result:

1. **A pattern, a comparison or a trend** → a **figure**. "App B beats the guesses; app C loses to them" is seen in one glance at bars.
2. **Exact values, or many values to look up** → a **table**. A reader who wants to redo your test needs 22 of 28, not a bar.
3. **One or two numbers** → a **sentence**. "We scored 28 days" needs no chart.

Don't make the reader do the trend-spotting a chart would do for them, and don't draw a chart of three numbers that a sentence holds better. Many papers give the same result twice on purpose: a figure for the pattern, a table for the exact numbers.

## The anatomy of a good figure
<!-- bite: 05c790c3-c368-4475-82e2-7d93b50a1897 -->

Here is the weather study's Figure 2, with the parts that make it work pointed out:

![The anatomy of a good results figure, using the average error in each app's forecast high: app A 1.2, app B 0.7 and app C 2.0 degrees Celsius. Labels point to five parts: the axis says what is measured and in what unit; the values sit on the bars, so no legend is needed; one colour means one thing; the axis starts at zero; and the caption underneath says what to see, so the figure stands on its own](images/rs-figure-anatomy.svg)

1. **The axis says what and in what unit**: "error in forecast high (°C)", not "value".
2. **Labels on the data**, not in a legend the eye has to travel to.
3. **One colour, one meaning**: colour is information, not decoration.
4. **The axis starts at zero** when bar length is the message.
5. **A caption that says what to see.**

## Captions that stand alone
<!-- bite: 92258624-c7a3-4847-8bfa-ba42a8872e0f -->

A reader flicking through should understand a figure from the figure and its caption alone. Compare two captions for the same chart:

1. **Weak:** "Figure 1. Hit rates."
2. **Strong:** "Figure 1. App B called rain right on 22 of 28 days (79%), clearly above the best simple guess (dashed line, 61%); app C did worse than always saying rain. Yaba, June 2026."

The strong caption says **what was measured**, **what to notice**, and **where and when**. It's longer, and that's fine: the caption is where a skimmer learns your result. Tables get captions too, conventionally *above* the table, while figure captions go *below* the figure.

## How charts lie
<!-- bite: d9768874-52b4-43e7-af8d-3b9ecc811102 -->

A chart can mislead with every number correct. The commonest trick is the **truncated axis**:

![The same three hit rates drawn twice. Left, honest: the axis starts at 0, and app A 64 percent, app B 79 percent and app C 54 percent look like what they are, app B about one and a half times app C. Right, misleading: the axis starts at 50 percent, so app B's bar is about seven times as tall as app C's, although the numbers have not changed](images/rs-truncated-axis.svg)

App B's hit rate is about 1.5 times app C's. Start the axis at 50% and B's bar becomes about 7 times as tall. Nothing is false, and the reader still leaves with the wrong picture. For a **bar chart**, the bar's length *is* the value, so the axis starts at zero. (A **line or dot chart** of changes over time may zoom in, if the axis is clearly labelled.)

## More ways charts mislead
<!-- bite: be716cf3-dc6c-406b-9824-27281f29e335 -->

1. **Cherry-picked range**: showing the two weeks where your app looked best, not all four.
2. **Two different y-axes** on one chart, which can make any two lines look related.
3. **3D bars and pie slices**, where depth and angle distort the sizes.
4. **Area for a one-number value**: a coin twice as wide has four times the area.
5. **Hiding the spread**: an average with no sign of how much the days varied. Figure 2 in your lab shows every day as a dot for exactly this reason.

Misleading a reader on purpose is a [[research/07-research-ethics-and-integrity|research integrity]] problem, not a style choice. Doing it by accident is still your responsibility.

## Comparing fairly
<!-- bite: 184c1fd4-3d77-447b-9eb8-b797de5adb6d -->

When figures are meant to be compared, make comparing easy:

1. **Same axis and scale** across panels that show the same measure. Two charts with different scales invite a wrong comparison.
2. **Same colour for the same thing** throughout the paper. If app B is blue in Figure 1, it's blue everywhere.
3. **The baseline on the chart.** Figure 1 draws the best simple guess as a dashed line, so every app is judged against it without the reader doing sums.
4. **Show how many.** Put $n$ (here, 28 days) on the axis label or in the caption.

## Readable by everyone
<!-- bite: 775f20e6-396d-4cb4-8de3-8f7439a7019c -->

1. **Colour-blind safe.** About 1 in 12 men can't tell red from green. Use a palette made for it (blue and orange work well), and never make red against green the only difference.
2. **Survives greyscale.** Many people print papers in black and white. If two lines differ only by colour, add a different marker or dash.
3. **Vector, not blurry.** Save figures as **SVG or PDF** (vector: sharp at any size), not small PNGs that blur when printed.
4. **Fonts big enough** to read at the size the figure is printed, usually a single column, about 8 cm wide.

## Tools
<!-- bite: 633e576a-a716-47b6-b475-4f1dd6d4d74e -->

You don't need anything fancy. Common choices:

1. **matplotlib** (Python), used in this lesson's lab; **seaborn** on top of it for statistical charts.
2. **ggplot2** (R), popular in statistics and biology.
3. **PGFPlots/TikZ**, inside LaTeX, so figures share the paper's fonts.
4. **A spreadsheet** is fine for a first look, but a script is better for the paper: when a number changes, you rerun it instead of redrawing by hand.

The rule that matters more than the tool: **every figure in the paper comes from a script and your data file**, so anyone (including you, next month) can redraw it.

## Step 1: one figure per claim
<!-- bite: 78c7446a-99b1-4d3e-b1d7-d15fbf14b1d6 -->

Open `results.md` and list the claims your Results section makes. For each, write whether it becomes a figure, a table or a sentence, and why. For the sample study:

1. "App B beat both simple guesses at rain; app A barely did; app C lost" → **Figure 1** (a comparison).
2. "App B's daily high was closest" → **Figure 2** (a comparison, with the spread of days).
3. The exact counts and errors for all five → **Table 1** (values to look up).
4. "28 days scored" → a sentence.

**Done when** each claim in `results.md` has a form and a reason next to it.

## Step 2: draw the figures from the data
<!-- bite: 645792bc-8493-4825-bfc0-e86b639f6ef2 -->

Save this as `figures.py` in your study folder:

```python
"""Draw the weather paper's two figures.   python3 figures.py data.csv"""
import csv
import os
import sys

import matplotlib
matplotlib.use('Agg')            # draw to files, no window
import matplotlib.pyplot as plt

RAIN_CHANCE = 50   # the app "said rain" at this % or more (from plan.md)
RAIN_MM = 1.0      # "it rained" at this many mm or more (from plan.md)

rows = [r for r in csv.DictReader(open(sys.argv[1])) if all(r[c].strip() for c in
        ('date', 'app', 'rain_chance', 'forecast_high', 'rain_mm', 'actual_high'))]
apps = sorted({r['app'] for r in rows})
rained = {r['date']: float(r['rain_mm']) >= RAIN_MM for r in rows}
said = {(r['app'], r['date']): float(r['rain_chance']) >= RAIN_CHANCE for r in rows}
error = {(r['app'], r['date']): abs(float(r['forecast_high']) - float(r['actual_high'])) for r in rows}

# The same days as analyse.py: every app has a reading, and yesterday's rain is known.
dates = sorted(rained)
days = [d for prev, d in zip(dates, dates[1:]) if all((a, d) in said for a in apps)]
yesterday = dict(zip(dates[1:], dates))

hit = {f'app {a}': 100 * sum(said[a, d] == rained[d] for d in days) / len(days) for a in apps}
always = 100 * sum(rained[d] for d in days) / len(days)
like_today = 100 * sum(rained[yesterday[d]] == rained[d] for d in days) / len(days)
best_guess = max(always, like_today)

os.makedirs('figures', exist_ok=True)
plt.rcParams.update({'font.size': 11, 'axes.spines.top': False, 'axes.spines.right': False})

# Figure 1: rain hit rate, each app against the best simple guess. The axis starts at 0.
fig, ax = plt.subplots(figsize=(5, 3.2))
names = list(hit)
bars = ax.bar(names, [hit[n] for n in names], color='#2563eb')
ax.bar_label(bars, labels=[f'{hit[n]:.0f}%' for n in names], padding=3)
ax.axhline(best_guess, color='#f59e0b', linestyle='--', linewidth=1.5)
ax.text(len(names) - 0.5, best_guess + 2, f'best simple guess, {best_guess:.0f}%', ha='right', color='#b45309')
ax.set_ylim(0, 100)
ax.set_ylabel(f'days rain called right (%, n = {len(days)})')
fig.tight_layout()
fig.savefig('figures/fig1-hit-rate.svg')
fig.savefig('figures/fig1-hit-rate.pdf')

# Figure 2: the daily-high error, one dot per day, with each app's average marked.
fig, ax = plt.subplots(figsize=(5, 3.2))
for i, a in enumerate(apps):
    errs = sorted(error[a, d] for d in days)
    ax.scatter([i + (k % 5 - 2) * 0.05 for k in range(len(errs))], errs, s=12, color='#9ca3af')
    avg = sum(errs) / len(errs)
    ax.plot([i - 0.25, i + 0.25], [avg, avg], color='#2563eb', linewidth=2.5)
    ax.text(i + 0.3, avg, f'{avg:.1f} °C', va='center', color='#2563eb')
ax.set_xticks(range(len(apps)), [f'app {a}' for a in apps])
ax.set_ylim(0, None)
ax.set_ylabel('error in forecast high (°C)')
fig.tight_layout()
fig.savefig('figures/fig2-temp-error.svg')
fig.savefig('figures/fig2-temp-error.pdf')

print(f'{len(days)} days. Hit rates: ' + ', '.join(f'{n} {hit[n]:.0f}%' for n in names) +
      f'. Best simple guess {best_guess:.0f}%.')
print('Saved figures/fig1-hit-rate.svg and .pdf, figures/fig2-temp-error.svg and .pdf')
```

## Step 2: reading the script
<!-- bite: ec3a9dba-bf15-4acc-aa22-53908835b528 -->

The top half is `analyse.py` again: the same thresholds from `plan.md`, the same scored days. That's on purpose: the figures must show exactly the numbers the Results section quotes.

Figure 1 draws one bar per app, writes each value on its bar, fixes the axis at 0–100 and draws the best simple guess as a dashed line. Figure 2 draws every day's error as a grey dot and each app's average as a blue line, so the reader sees the spread as well as the average. Each figure is saved twice: SVG for the web and PDF for the paper.

## Step 3: run it
<!-- bite: a7ac4e9e-cc2f-4842-ba55-d48801e4d74e -->

```bash
uv run --with matplotlib python figures.py data.csv
```

(or `python3 figures.py data.csv` if you installed matplotlib with pip). With the sample data from lesson 06, it should print:

```text
28 days. Hit rates: app A 64%, app B 79%, app C 54%. Best simple guess 61%.
Saved figures/fig1-hit-rate.svg and .pdf, figures/fig2-temp-error.svg and .pdf
```

Your numbers come from your own `data.csv`, so they'll differ. Open both SVGs and look at them.

**Done when** `figures/` holds both figures, and the percentages match what `analyse.py` printed for your data.

## Step 4: captions, the table, and into the paper
<!-- bite: 4a42437f-6c08-481d-bf73-22422a87545e -->

In **4. Results** of `paper.md`, put each figure where the text first mentions it, with a caption that stands alone:

```markdown
![Figure 1. App B called rain right on 22 of 28 days (79%), clearly above
the best simple guess (dashed, 61%); app C did worse than always saying
rain. Yaba, June 2026.](figures/fig1-hit-rate.svg)
```

**Done when** both figures sit in Results with their captions.

## Step 4: Table 1
<!-- bite: d6cfffe2-ae2c-4241-b2c3-f7ccb29da987 -->

Replace the rough results table with a clean **Table 1**, caption above it ("Table 1. Each forecaster's score over 28 days, Yaba, June 2026."):

| Forecaster | Rain right (of 28) | Hit rate | Average error in high |
|---|---|---|---|
| always "rain" | 16 | 57% | n/a |
| "like today" | 17 | 61% | n/a |
| app A | 18 | 64% | 1.2 °C |
| app B | 22 | 79% | 0.7 °C |
| app C | 15 | 54% | 2.0 °C |

**Done when** every figure and table is mentioned in the text before it appears ("Figure 1 shows…").

## Step 5: the honesty check
<!-- bite: 6ef141ab-67af-4a5f-83f9-006e0e1db986 -->

Go through each figure and tick each item:

1. Bar axes start at zero.
2. Figures comparing the same measure use the same scale.
3. All the days are shown, not a flattering subset.
4. $n$ is in the axis label or the caption.
5. The same app has the same colour in every figure.
6. Print a page in greyscale (or view it with your screen in greyscale): every difference is still visible.
7. Ask someone to read only the figure and its caption, then say the result back to you.

**Done when** all seven are ticked, and your test reader said your result back correctly.

## Your project so far
<!-- bite: 0f356cb2-aa2a-49fa-ae59-49a9b22cef9c -->

```text
my-study/
├── journal.md
├── reading-log.md
├── lit-review.md
├── plan.md
├── data-raw.csv
├── corrections.md
├── data.csv
├── analyse.py
├── figures.py        ← NEW: draws both figures from data.csv
├── figures/          ← NEW: fig1-hit-rate and fig2-temp-error, as SVG and PDF
├── results.md
├── credits.md
└── paper.md          ← Results now has Figure 1, Figure 2 and Table 1, each with a caption
```

**Done when** both figures are drawn by `figures.py`, both sit in `paper.md` with captions that stand alone, Table 1 has the exact numbers, and the honesty check is all ticked.

## Terms used in this lesson
<!-- bite: caa79438-2667-4b53-915f-5caad1dc1107 -->

1. A **figure** is a chart, diagram or picture in a paper, numbered and captioned.
2. A **caption** is the text attached to a figure or table that says what it shows; a good one stands on its own.
3. A **truncated axis** is an axis that doesn't start at zero; on a bar chart it exaggerates differences.
4. **Chartjunk** is decoration that carries no information: 3D effects, heavy gridlines, background pictures.
5. A **vector** format (SVG, PDF) stores a figure as shapes, so it stays sharp at any size; a **raster** format (PNG, JPG) stores pixels.
6. A **colour-blind-safe palette** is a set of colours people with common colour blindness can still tell apart.

## Common pitfalls and traps
<!-- bite: 4538196f-7c61-435b-a870-a013a7b84d92 -->

1. **A figure with no point.** If you can't say what it shows in one sentence, cut it.
2. **"Figure 1. Results."** A caption that says nothing.
3. **Cutting the axis** to make a small difference look big.
4. **A different colour for the same thing** in two figures.
5. **Figures drawn by hand** in a spreadsheet, which go out of date the moment a number is corrected.
6. **A table of 40 numbers** where the reader needs one comparison.

## Check your understanding
<!-- bite: bc0fd010-a7b1-4302-8fac-e27341870f3d -->

Try each one before you open the answer.

1. <!-- q: mcq id="7c2e91a4" -->
   A study compared the moisture left in maize after three drying methods: 14%, 12% and 11%. A draft bar chart starts its axis at 10%. What's wrong?

   - [ ] Nothing: zooming in shows the differences better
   - [x] Bar length is the value, so starting at 10% makes 14% look four times 11%, when it's about 1.3 times
   - [ ] The chart should be a pie chart
   - [ ] It should use three different colours

   <details><summary>Answer</summary>

   With the axis at 10%, the bars are 4, 2 and 1 units tall, so 14% looks four times 11%. The real ratio is $14 / 11 \approx 1.3$. Start bar axes at zero, or use a dot chart with a clearly labelled axis.

   </details>

2. <!-- q: mcq id="e81b0f35" -->
   Which result is best shown as a figure?

   - [ ] The number of farms in a study (20)
   - [x] How the yield of four seed types changed over five seasons
   - [ ] The exact yield of each of 20 farms, for readers who want to redo the test
   - [ ] The date the study started

   <details><summary>Answer</summary>

   A trend across seasons and seed types is a pattern, so it's a figure. One number is a sentence; 20 exact values to look up are a table.

   </details>

3. <!-- q: mcq id="40d6c3ab" -->
   Which caption stands on its own?

   - [ ] "Figure 3. Comparison."
   - [ ] "Figure 3. See Section 4."
   - [x] "Figure 3. The solar dryer took cassava below 13% moisture in 6 hours, against 14 hours in open air (5 batches each, Ogbomoso, March)."
   - [ ] "Figure 3. Dryer results are interesting."

   <details><summary>Answer</summary>

   The third says what was measured, what to notice, how many, and where and when. A skimmer gets the result from it without reading the paper.

   </details>

4. <!-- q: mcq id="b95f2d07" -->
   Two lines on a chart, one for each of two pumps, differ only in colour: red and green. What's the problem?

   - [ ] Red and green are too bright
   - [x] Colour-blind readers, and anyone printing in greyscale, can't tell the lines apart
   - [ ] Lines should always be black
   - [ ] Charts can't have two lines

   <details><summary>Answer</summary>

   About 1 in 12 men can't tell red from green, and greyscale printing loses colour altogether. Use a colour-blind-safe pair (blue and orange) and also a different marker or dash.

   </details>

5. <!-- q: gap id="1f7a93cd" answers="7.25" -->
   Two hit rates are 79% and 54%. On a bar chart whose axis starts at 50%, the taller bar is ___ times the height of the shorter one. (Give the exact value.)

   <details><summary>Answer</summary>

   $(79 - 50) / (54 - 50) = 29 / 4 = 7.25$. With the axis from zero it's $79 / 54 \approx 1.46$: the same numbers, a very different impression.

   </details>

6. <!-- q: open id="c3e8d61f" -->
   Why should the figures in a paper be drawn by a script from the data file, rather than in a spreadsheet by hand?

   <details><summary>Answer</summary>

   When a number changes (a corrected reading, a new day), you rerun the script and every figure is right again; a hand-drawn chart silently goes out of date. A script also records exactly how each figure was made, so anyone can redraw and check it, which is part of reproducibility.

   </details>

## Before moving on
<!-- bite: c5463a83-12dc-4b58-bb95-e2b42abe9c2e -->

You're done when you can choose figure, table or sentence for a result; draw a figure with a labelled axis, data labels and a caption that stands alone; spot a truncated axis and the other ways charts mislead; and make figures readable in greyscale and by colour-blind readers. Your paper's figures are drawn by `figures.py` and pass the honesty check.

Recap: readers look at figures first, so your key result is a figure. One point per figure. Tables hold exact numbers; sentences hold one or two. Start bar axes at zero, show all the data and its spread, keep scales and colours consistent, and draw everything from a script.

**Next:** [[research/11-paper-types-and-writing-styles|Paper Types and Writing Styles]]. Your paper now has its words and its pictures. Next you decide what kind of paper it is, and where it's going, so its length, tone and shape match what that place expects.

## Related
<!-- bite: eb0bee4a-ccdd-4256-835c-8c37f2f9d23d -->

- [[research/06-analyzing-and-interpreting-results|Analysing and Interpreting Results]]: where the numbers in these figures come from.
- [[research/07-research-ethics-and-integrity|Research Ethics and Integrity]]: why a misleading figure is an integrity problem.
- [[research/09-scientific-writing-craft|Scientific Writing Craft]]: the words around the figures.
- [[machine-learning/02-python-and-data-tools/07-visualisation-1/index|Visualisation 1]]: matplotlib in more depth.

## About this lesson
<!-- bite: 6255f4f5-4b30-49ea-98b4-0572dd4e0a65 -->

- **Not run yet:** the lab hasn't been run, so the outputs and numbers here are what it should print, not what it printed. Listed in labs/README.md, "Labs not run yet".

**Level:** intermediate. Lesson 10 of the research subject, part B (writing it up). It covers figures first, choosing figure, table or sentence, the anatomy of a figure, captions, truncated axes and other misleading charts, fair comparison, accessibility and tools. It moves the running study forward: `figures.py` draws two figures from `data.csv`, and `paper.md` gets Figure 1, Figure 2 and Table 1.

**Lab:** `figures.py` is in `research/labs/weather-figures/`; `python3 labs/run.py weather-figures` runs it on lesson 06's sample data and checks it prints this page's numbers and saves both figures. **Sources:** Edward Tufte's *The Visual Display of Quantitative Information* (chartjunk, data-ink); Rougier, Droettboom and Bourne, "Ten Simple Rules for Better Figures" (PLOS Computational Biology, 2014). Written to the course standard on 2026-12-08; the pictures come from `scripts/diagrams/research.py`, which asserts their numbers against the sample study.
