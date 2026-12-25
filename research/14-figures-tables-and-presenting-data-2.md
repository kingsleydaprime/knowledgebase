---
id: be90a532-d6a1-492a-8207-767531a5897a
---

# Figures, Tables and Presenting Data 2: Readable Figures, Drawn from Data

**A figure that nobody can read can't help your argument.**

## Before you start
<!-- bite: d7f1365f-67f9-491b-b770-d225e6b3b43d -->

Read [[research/13-figures-tables-and-presenting-data-1|Figures, Tables and Presenting Data 1: Choosing a Form and Drawing It Honestly]] first, and have its claim list: each result in `results.md` marked figure, table or sentence, with a reason. You also need `data.csv` and the output of `analyse.py` from [[research/08-analyzing-and-interpreting-results-1|Analysing and Interpreting Results 1]], and Python 3 with `uv` (or `pip install matplotlib`).

After this lesson you will be able to:

1. make figures everyone can read: in greyscale, for colour-blind readers, and at any size;
2. choose a tool by the one rule that matters: every figure comes from a script and your data file;
3. draw your paper's figures from your data with a script, run it, and put the figures and Table 1 into the paper with captions;
4. run the honesty check on every figure before it goes in.

## What drawing figures from data is
<!-- bite: c50f13fe-bcfe-4b6f-87ae-0e25c906ce90 -->

Part 1 chose honest forms. A figure drawn by hand in a spreadsheet still goes out of date the moment a number changes, and nobody can tell exactly how it was made. **Drawing figures from data is making every figure with a script from your data file**, so when a number changes you rerun the script and every figure is right again. That is this part's job: the readable-by-everyone rules, the tools, and the script that draws the weather paper's two figures.

## Where we stopped
<!-- bite: ce94f95a-8481-4082-badc-e35162148f55 -->

Part 1 ended with a claim list in `results.md`: Figure 1 a comparison, Figure 2 a comparison with the spread of days, Table 1 the exact values, and "28 days scored" a sentence. No figures are drawn yet. Now those choices become two figures and one clean table, drawn by a script from `data.csv`.

## Readable by everyone
<!-- bite: 775f20e6-396d-4cb4-8de3-8f7439a7019c -->

1. **Colour-blind safe.** About 1 in 12 men can't tell red from green. Use a palette made for it (blue and orange work well), and never make red against green the only difference.
2. **Survives greyscale.** Many people print papers in black and white. If two lines differ only by colour, add a different marker or dash.
3. **Vector, not blurry.** Save figures as **SVG or PDF** (vector: sharp at any size), not small PNGs that blur when printed.
4. **Fonts big enough** to read at the size the figure is printed, usually a single column, about 8 cm wide.

![Two lines drawn two ways. Left, bad: red and green lines differ only by colour, and the greyscale copies underneath are the same grey. Right, good: a blue line with circle markers and an orange dashed line with triangle markers stay tell-apart in greyscale as dark and light grey, and blue against orange is colour-blind safe](images/rs-readable-figures.svg)

## Tools
<!-- bite: 633e576a-a716-47b6-b475-4f1dd6d4d74e -->

You don't need anything fancy. Common choices:

1. **matplotlib** (Python), used in this lesson's lab; **seaborn** on top of it for statistical charts.
2. **ggplot2** (R), popular in statistics and biology.
3. **PGFPlots/TikZ**, inside LaTeX, so figures share the paper's fonts.
4. **A spreadsheet** is fine for a first look, but a script is better for the paper: when a number changes, you rerun it instead of redrawing by hand.

The rule that matters more than the tool: **every figure in the paper comes from a script and your data file**, so anyone (including you, next month) can redraw it.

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
ax.bar_label(bars, labels=[f'{hit[n]:.0f}%' for n in names], label_type='center', color='white')   # inside the bar
ax.axhline(best_guess, color='#f59e0b', linestyle='--', linewidth=1.5)
ax.set_xlim(-0.5, len(names) - 0.5)
ax.text(len(names) - 0.45, best_guess, f'best simple\nguess, {best_guess:.0f}%', va='center', color='#b45309')   # beside the chart
ax.set_ylim(0, 100)
ax.set_ylabel(f'days rain called right (%, n = {len(days)})')
fig.tight_layout()
fig.savefig('figures/fig1-hit-rate.svg')
fig.savefig('figures/fig1-hit-rate.pdf')

# Figure 2: the daily-high error, one dot per day, with each app's average marked.
fig, ax = plt.subplots(figsize=(5, 3.2))
for i, a in enumerate(apps):
    errs = sorted(error[a, d] for d in days)
    # Days with the same error sit side by side, so no dot hides another.
    x = [i + (k - errs.index(e) - (errs.count(e) - 1) / 2) * 0.035 for k, e in enumerate(errs)]
    ax.scatter(x, errs, s=8, color='#9ca3af', clip_on=False)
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

Figure 1 draws one bar per app, writes each value inside its bar, fixes the axis at 0–100 and draws the best simple guess as a dashed line, with its label beside the chart so it covers nothing. Figure 2 draws every day's error as a grey dot and each app's average as a blue line, so the reader sees the spread as well as the average. Each figure is saved twice: SVG for the web and PDF for the paper.

## Step 3: run it
<!-- bite: a7ac4e9e-cc2f-4842-ba55-d48801e4d74e -->

```bash
uv run --with matplotlib python figures.py data.csv
```

(or `python3 figures.py data.csv` if you installed matplotlib with pip). With the sample data from [[research/08-analyzing-and-interpreting-results-1|lesson 08]], it should print:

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
<!-- bite: d9b97a62-0ca5-4cfc-9b81-f06220e23de2 -->

1. A **vector** format (SVG, PDF) stores a figure as shapes, so it stays sharp at any size; a **raster** format (PNG, JPG) stores pixels.

2. A **colour-blind-safe palette** is a set of colours people with common colour blindness can still tell apart.

## Common pitfalls and traps
<!-- bite: b015a51e-a4e6-4040-a36b-cdb181ab9534 -->

1. **A different colour for the same thing** in two figures.

2. **Figures drawn by hand** in a spreadsheet, which go out of date the moment a number is corrected.

3. **A blurry saved image.** A small raster picture (PNG, JPG) blurs when printed at column width. Save the vector SVG or PDF the script redraws, not a small pixel image.

## Check your understanding
<!-- bite: cb3b9e27-6956-46ea-b895-ab8dd845cb37 -->

Try each one before you open the answer.

1. <!-- q: mcq id="b95f2d07" -->
   Two lines on a chart, one for each of two pumps, differ only in colour: red and green. What's the problem?

   - [ ] Red and green are too bright
   - [x] Colour-blind readers, and anyone printing in greyscale, can't tell the lines apart
   - [ ] Lines should always be black
   - [ ] Charts can't have two lines

   <details><summary>Answer</summary>

   About 1 in 12 men can't tell red from green, and greyscale printing loses colour altogether. Use a colour-blind-safe pair (blue and orange) and also a different marker or dash.

   </details>

2. <!-- q: open id="c3e8d61f" -->
   Why should the figures in a paper be drawn by a script from the data file, rather than in a spreadsheet by hand?

   <details><summary>Answer</summary>

   When a number changes (a corrected reading, a new day), you rerun the script and every figure is right again; a hand-drawn chart silently goes out of date. A script also records exactly how each figure was made, so anyone can redraw and check it, which is part of reproducibility.

   </details>

3. <!-- q: mcq id="bec213d4" -->
   Table 1's caption goes where in the paper?
   - [ ] Below the table, like a figure caption
   - [x] Above the table
   - [ ] Tables do not need captions if the text mentions them
   - [ ] At the end of the paper, with the references

   <details><summary>Answer</summary>

   Above the table: table captions conventionally go above, while figure captions go below the figure. The caption still says what to see and where and when.

   </details>

## Before moving on
<!-- bite: c7a7e99f-36cf-4412-909a-08538c80f722 -->

You're done when you can make figures readable in greyscale and by colour-blind readers; draw your paper's figures from your data with `figures.py`; put Figure 1, Figure 2 and Table 1 into `paper.md` with captions that stand alone; and pass the honesty check on every figure.

Recap: colour is never the only difference, and vector stays sharp at any size. Every figure comes from a script and `data.csv`, so a correction is a rerun, not a redrawing. Show all the days and the spread, and let a test reader say your result back from the figure and caption alone.

**Next:** [[research/15-paper-types-and-writing-styles|Paper Types and Writing Styles]]. Your paper now has its words and its pictures. Next you decide what kind of paper it is, and where it's going, so its length, tone and shape match what that place expects.

## Related
<!-- bite: f7f0e9a2-098b-4354-a9d5-e46cd46bd90e -->

- [[research/13-figures-tables-and-presenting-data-1|Figures, Tables and Presenting Data 1: Choosing a Form and Drawing It Honestly]]: choosing the form, and drawing a figure honestly.
- [[research/15-paper-types-and-writing-styles|Paper Types and Writing Styles]]: what kind of paper this is.
- [[research/10-research-ethics-and-integrity|Research Ethics and Integrity]]: why a misleading figure is an integrity problem.
- [[machine-learning/02-python-and-data-tools/07-visualisation-1/index|Visualisation 1]]: matplotlib in more depth.

## About this lesson
<!-- bite: be0acbb9-6046-45d2-9524-d127470f5bb0 -->

**Level:** intermediate. Part of the research subject, part B (writing it up). Part 2 of 2 on figures, tables and presenting data. It covers readability for everyone, tools, drawing the figures from the data with `figures.py`, running it, captions and Table 1 into the paper, and the honesty check. It moves the running study forward: `paper.md` gets Figure 1, Figure 2 and Table 1, and both figures are redrawn by the script whenever a number changes.

**Lab:** `figures.py` is in `research/labs/weather-figures/`; `python3 labs/run.py research/weather-figures` runs it on [[research/08-analyzing-and-interpreting-results-1|lesson 08]]'s sample data and checks it prints this page's numbers and saves both figures. **Sources:** Edward Tufte's *The Visual Display of Quantitative Information* (chartjunk, data-ink); Rougier, Droettboom and Bourne, "Ten Simple Rules for Better Figures" (PLOS Computational Biology, 2014). Written to the course standard on 2026-12-08; the readable-figures picture comes from `scripts/diagrams/research.py`, which asserts what it draws.
