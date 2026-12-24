---
id: 9baa1dac-26e9-404c-8cd3-d4203dd2b764
---

# Figures, Tables and Presenting Data 1: Choosing a Form and Drawing It Honestly

**A good chart shows the reader the truth at a glance.**

## Before you start
<!-- bite: 3e312859-3757-4bbf-b7cf-0193d06ab127 -->

Read [[research/12-scientific-writing-craft|Scientific Writing Craft]] first, and have a complete, revised `paper.md`. You also need `data.csv` and the output of `analyse.py` from [[research/08-analyzing-and-interpreting-results-1|Analysing and Interpreting Results 1]].

After this lesson you will be able to:

1. decide which results become figures, which become tables, and which stay as a sentence;
2. draw a figure a skimmer understands in ten seconds, with a caption that stands on its own;
3. spot the ways charts mislead, and compare figures fairly.

## What presenting data is
<!-- bite: 19b1e8ee-3986-4d65-8862-66c2011da9af -->

Your results already exist as numbers in `results.md`. Presenting them is deciding what form each one takes on the page. Some belong in a **figure**: a chart, so the reader sees a pattern at once. Some belong in a **table**, so the reader can look up an exact value. Some are just a number in a sentence.

The choice matters more than it seems, because many readers look at the figures before they read a word. A good figure can carry your whole result. A bad one hides it, and a dishonest one misleads, even when every number in it is correct.

## Where we stopped
<!-- bite: 0aa53129-16bf-4c4a-90fb-1592e51b3373 -->

`paper.md` is a complete, revised draft: title, abstract, all six sections, acknowledgements and references. Its Results section has the numbers in a rough table and in sentences. No figures yet. In this part you decide the form of each result and what makes a figure honest; the next part draws them.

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

Misleading a reader on purpose is a [[research/10-research-ethics-and-integrity|research integrity]] problem, not a style choice. Doing it by accident is still your responsibility.

## Comparing fairly
<!-- bite: 184c1fd4-3d77-447b-9eb8-b797de5adb6d -->

When figures are meant to be compared, make comparing easy:

1. **Same axis and scale** across panels that show the same measure. Two charts with different scales invite a wrong comparison.
2. **Same colour for the same thing** throughout the paper. If app B is blue in Figure 1, it's blue everywhere.
3. **The baseline on the chart.** Figure 1 draws the best simple guess as a dashed line, so every app is judged against it without the reader doing sums.
4. **Show how many.** Put $n$ (here, 28 days) on the axis label or in the caption.

## Step 1: one figure per claim
<!-- bite: 78c7446a-99b1-4d3e-b1d7-d15fbf14b1d6 -->

Open `results.md` and list the claims your Results section makes. For each, write whether it becomes a figure, a table or a sentence, and why. For the sample study:

1. "App B beat both simple guesses at rain; app A barely did; app C lost" → **Figure 1** (a comparison).
2. "App B's daily high was closest" → **Figure 2** (a comparison, with the spread of days).
3. The exact counts and errors for all five → **Table 1** (values to look up).
4. "28 days scored" → a sentence.

**Done when** each claim in `results.md` has a form and a reason next to it.

## Your project so far
<!-- bite: 1c0e2e51-cd58-4bf3-9fcc-09a04f31af72 -->

```text
my-study/
├── journal.md
├── reading-log.md
├── lit-review.md
├── plan.md
├── data.csv
├── analyse.py
├── results.md       ← each claim now marked: figure, table or sentence, with a reason
└── paper.md          ← unchanged yet: no figures drawn
```

**Done when** each claim in `results.md` has a form and a reason next to it, ready for the next part to draw.

## Terms used in this lesson
<!-- bite: caa79438-2667-4b53-915f-5caad1dc1107 -->

1. A **figure** is a chart, diagram or picture in a paper, numbered and captioned.

2. A **caption** is the text attached to a figure or table that says what it shows; a good one stands on its own.

3. A **truncated axis** is an axis that doesn't start at zero; on a bar chart it exaggerates differences.

4. **Chartjunk** is decoration that carries no information: 3D effects, heavy gridlines, background pictures.

## Common pitfalls and traps
<!-- bite: 4538196f-7c61-435b-a870-a013a7b84d92 -->

1. **A figure with no point.** If you can't say what it shows in one sentence, cut it.

2. **"Figure 1. Results."** A caption that says nothing.

3. **Cutting the axis** to make a small difference look big.

4. **A table of 40 numbers** where the reader needs one comparison.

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

4. <!-- q: gap id="1f7a93cd" answers="7.25" -->
   Two hit rates are 79% and 54%. On a bar chart whose axis starts at 50%, the taller bar is ___ times the height of the shorter one. (Give the exact value.)

   <details><summary>Answer</summary>

   $(79 - 50) / (54 - 50) = 29 / 4 = 7.25$. With the axis from zero it's $79 / 54 \approx 1.46$: the same numbers, a very different impression.

   </details>

## Before moving on
<!-- bite: c5463a83-12dc-4b58-bb95-e2b42abe9c2e -->

You're done when you can choose figure, table or sentence for a result; draw a figure with a labelled axis, data labels and a caption that stands alone; spot a truncated axis and the other ways charts mislead; compare figures on the same scale with the same colours; and every claim in `results.md` has a form and a reason.

Recap: readers look at figures first, so your key result is a figure. One point per figure. Tables hold exact numbers; sentences hold one or two. Start bar axes at zero, show all the data and its spread, and keep scales and colours consistent.

**Next:** [[research/14-figures-tables-and-presenting-data-2|Figures, Tables and Presenting Data 2: Readable Figures, Drawn from Data]], where the readable-by-everyone rules and the tools turn those choices into figures drawn by a script from `data.csv`, so they can be redrawn in seconds.

## Related
<!-- bite: eb0bee4a-ccdd-4256-835c-8c37f2f9d23d -->

- [[research/08-analyzing-and-interpreting-results-1|Analysing and Interpreting Results 1]]: where the numbers in these figures come from.
- [[research/12-scientific-writing-craft|Scientific Writing Craft]]: the words around the figures.

## About this lesson
<!-- bite: 6255f4f5-4b30-49ea-98b4-0572dd4e0a65 -->

**Level:** intermediate. Lesson 13 of the research subject, part B (writing it up). Part 1 of 2 on figures, tables and presenting data. It covers figures first, choosing figure, table or sentence, the anatomy of a figure, captions, truncated axes and other misleading charts, and comparing fairly. It moves the running study forward to a claim list in `results.md`: each result marked figure, table or sentence, with a reason.

**Sources:** Edward Tufte's *The Visual Display of Quantitative Information* (chartjunk, data-ink); Rougier, Droettboom and Bourne, "Ten Simple Rules for Better Figures" (PLOS Computational Biology, 2014). Written to the course standard on 2026-12-08; the pictures come from `scripts/diagrams/research.py`, which asserts their numbers against the sample study.
