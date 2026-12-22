---
id: 6a780399-86ba-4013-85f1-fd6d5a27e09c
---

# Frequency Tables by Hand

**A frequency table lists each value, or each class of values, with how many times it occurs, and the mean, median, mode and spread can all be worked straight from it.**

## Before you start
<!-- bite: 6eb1033c-a9be-4de4-9dc7-b3e9e3a68878 -->

You should have read [[mathematics/05-probability-statistics/02-dispersion-and-cumulative-frequency/01-dispersion|Dispersion and Cumulative Frequency]].

After this lesson you will be able to:

1. find the mean, median, mode and standard deviation of an ungrouped frequency table;
2. do the same for grouped data, using class midpoints and the interpolation formulas;
3. draw a histogram (with frequency density for unequal classes) and an ogive, and read quartiles off the ogive;
4. compute the moment coefficients of skewness and kurtosis, and combine the means of two groups.

## What a frequency table holds
<!-- bite: bb640e3d-e58c-4c32-89c9-72fea1e50d2d -->

[[mathematics/05-probability-statistics/01-descriptive-statistics/01-descriptive-statistics|Descriptive Statistics]] and [[mathematics/05-probability-statistics/02-dispersion-and-cumulative-frequency/01-dispersion|Dispersion]] explained what the mean, median, mode and standard deviation mean. When the data arrive already counted, as a table, how do you work them out?

A frequency table lists each value $x$ with its frequency $f$. Add these columns and every summary follows:

| Column | Gives |
| :--- | :--- |
| $f$, total $n = \sum f$ | the sample size |
| $fx$, total $\sum fx$ | the mean $\bar x = \sum fx / n$ |
| $fx^2$, total $\sum fx^2$ | the variance $\sum fx^2 / n - \bar x^2$ |
| cumulative frequency $F$ | the median and quartiles |

The **mode** is the $x$ with the largest $f$. The **median** is the value in position $(n + 1)/2$ once the data are in order; find that position in the cumulative column.

## Think of it like this
<!-- bite: c0dbeef1-2eb0-4e5c-aa4f-e012dd624243 -->

Think of a shoe seller who keeps no list of every pair sold, only a tally: size 40, eleven pairs; size 41, seventeen; size 42, nine. To find the average size sold she does not write 41 seventeen times; she multiplies 41 by 17. That product is the $fx$ column, and the whole table is worked the same way.

Where it stops matching: a grouped table records only "sizes 40 to 42", not the exact sizes, so you use each class's midpoint and the answers become estimates.

## Worked example 1: an ungrouped table
<!-- bite: 095cc1d5-3cb0-425a-a312-d34977e652db -->

**Formula.** $\bar x = \dfrac{\sum fx}{n}$, $\quad s^2 = \dfrac{\sum fx^2}{n} - \bar x^2$.

**What we know:** goals in 20 matches: $x = 0, 1, 2, 3, 4, 5$ with $f = 4, 7, 5, 2, 1, 1$. **What we want:** mean, median, mode and standard deviation.

**Put in the values.**

- $n = 20$, $\sum fx = 0 + 7 + 10 + 6 + 4 + 5 = 32$, so $\bar x = 32/20 = \mathbf{1.6}$.
- Cumulative frequencies: 4, 11, 16, 18, 19, 20. Positions 10 and 11 both fall at $x = 1$, so the **median is 1**.
- The largest frequency, 7, is at $x = 1$: **mode 1**.
- $\sum fx^2 = 0 + 7 + 20 + 18 + 16 + 25 = 86$. Population variance $= 86/20 - 1.6^2 = 1.74$, SD $= \mathbf{1.319}$. Sample variance $= (86 - 20 \times 1.6^2)/19 = 1.8316$, SD $= \mathbf{1.353}$.

## Seeing worked example 1
<!-- bite: c2c1c311-6fef-4509-a346-cf11c6ba2f11 -->

![Bar chart of goals per match: frequencies 4, 7, 5, 2, 1, 1 for 0 to 5 goals. The median and the mode are both at 1 and the mean at 1.6, pulled right by the few high-scoring matches.](../../images/geg413-freq-goals.svg)

## Grouped data
<!-- bite: af0f9fc8-eb44-4417-8f39-36152473f36e -->

When the data come in classes, use each class's **midpoint** as its $x$; the mean and SD then follow exactly as before. The median and mode are **interpolated** inside their class:

- Median: $L + \dfrac{n/2 - F_{\text{before}}}{f_m}\,h$, where $L$ is the lower boundary of the median class, $F_{\text{before}}$ the cumulative frequency below it, $f_m$ its frequency and $h$ its width. Quartiles use $n/4$ and $3n/4$ in the same way.
- Mode: $L + \dfrac{d_1}{d_1 + d_2}\,h$, where $d_1$ and $d_2$ are how much the modal class's frequency exceeds the classes before and after it.

An **ogive** plots cumulative frequency against the **upper** class boundary; reading across from $n/2$ and down gives the median.

## Worked example 2: a grouped table
<!-- bite: 520605e4-9646-4203-8613-8e4c6d5b70c6 -->

**Formula.** The midpoint mean and the interpolation formulas above.

**What we know:** lifetimes of 50 bulbs, in hundreds of hours: 0–10: 5, 10–20: 12, 20–30: 18, 30–40: 10, 40–50: 5. **What we want:** mean, median, mode, SD and quartiles.

**Put in the values.**

- Midpoints 5, 15, 25, 35, 45: $\sum fx = 1230$, so $\bar x = \mathbf{24.6}$.
- Cumulative: 5, 17, 35, 45, 50. $n/2 = 25$ lies in 20–30: median $= 20 + \frac{25 - 17}{18}(10) = \mathbf{24.44}$.
- Modal class 20–30 with $d_1 = 18 - 12 = 6$, $d_2 = 18 - 10 = 8$: mode $= 20 + \frac{6}{14}(10) = \mathbf{24.29}$.
- $\sum fx^2 = 36\,450$: variance $= 729 - 24.6^2 = 123.84$, SD $= \mathbf{11.13}$.
- $Q_1$: $n/4 = 12.5$ in 10–20: $10 + \frac{12.5 - 5}{12}(10) = \mathbf{16.25}$. $Q_3$: $37.5$ in 30–40: $30 + \frac{37.5 - 35}{10}(10) = \mathbf{32.5}$.

## Seeing worked example 2
<!-- bite: aea7e229-674b-4c4c-abc7-5a2997855f5d -->

![Left, the histogram of the 50 lifetimes with the mean at 24.6. Right, the ogive through (0, 0), (10, 5), (20, 17), (30, 35), (40, 45), (50, 50), with dashed lines across from 12.5, 25 and 37.5 and down to Q1 = 16.25, the median 24.44 and Q3 = 32.5.](../../images/geg413-freq-ogive.svg)

## Worked example 3: unequal class widths
<!-- bite: 7810ef4b-2ee0-478d-9398-f034717c599b -->

**Formula.** Frequency density $= \dfrac{f}{\text{class width}}$; the bar's **area** is its frequency.

**What we know:** waiting times (minutes): 0–2: 8, 2–5: 15, 5–10: 20, 10–20: 7. **What we want:** the bar heights for a fair histogram.

**Put in the values:** $8/2 = \mathbf{4}$, $15/3 = \mathbf{5}$, $20/5 = \mathbf{4}$, $7/10 = \mathbf{0.7}$. Drawn with plain frequencies, the 10–20 class would look ten times too big, because it is ten times wider than one minute.

## Seeing worked example 3
<!-- bite: 95717972-dd0a-4b50-be15-6a1ecd70fa05 -->

![A histogram with unequal classes. The bars have heights 4, 5, 4 and 0.7 over the classes 0–2, 2–5, 5–10 and 10–20 minutes, so each bar's area equals its frequency.](../../images/geg413-freq-density.svg)

## Skewness and kurtosis by moments
<!-- bite: 631c0b76-da7c-4230-9c66-42f9c58477cc -->

The $k$-th **moment about the mean** is $m_k = \dfrac{1}{n}\sum (x - \bar x)^k$ (with $f$ in front of each term for a table). Then:

- **Coefficient of skewness** $g_1 = m_3 / m_2^{3/2}$: 0 for a symmetric set, positive for a long right tail, negative for a long left tail.
- **Coefficient of kurtosis** $b_2 = m_4 / m_2^2$: 3 for a normal curve. Above 3 (**leptokurtic**) means a sharper peak and heavier tails; below 3 (**platykurtic**) means flatter.
- **Pearson's coefficient** $(\bar x - \text{mode})/s$ is a quicker skewness measure.

For a right-skewed set, mean > median > mode: the long tail drags the mean furthest.

## Worked example 4: moment coefficients
<!-- bite: 4421b36e-8d31-43d7-9615-13573ff0f4fb -->

**Formula.** $g_1 = m_3/m_2^{3/2}$, $\quad b_2 = m_4/m_2^2$.

**What we know:** the data 2, 3, 3, 3, 4, 4, 5, 8. **What we want:** skewness and kurtosis.

**Put in the values.** $\bar x = 32/8 = 4$; deviations $-2, -1, -1, -1, 0, 0, 1, 4$.

- $m_2 = (4 + 1 + 1 + 1 + 0 + 0 + 1 + 16)/8 = 3$
- $m_3 = (-8 - 1 - 1 - 1 + 0 + 0 + 1 + 64)/8 = 6.75$
- $m_4 = (16 + 1 + 1 + 1 + 0 + 0 + 1 + 256)/8 = 34.5$

$g_1 = 6.75/3^{1.5} = \mathbf{1.299}$ (right-skewed); $b_2 = 34.5/9 = \mathbf{3.833}$ (leptokurtic). Pearson's: mode 3, $(4 - 3)/\sqrt 3 = 0.577$, also positive.

## Seeing worked example 4
<!-- bite: c9f624d4-d8c3-4115-b501-d91ea382b891 -->

![A dot plot of 2, 3, 3, 3, 4, 4, 5, 8. The mode is 3, the median 3.5 and the mean 4; the lone 8 drags the mean right, which is what a skewness of 1.299 measures.](../../images/geg413-freq-skew.svg)

## Worked example 5: combining two groups
<!-- bite: 9ccf81cd-45c4-4910-9a18-b0790495e912 -->

**Formula.** $\bar x = \dfrac{n_1\bar x_1 + n_2\bar x_2}{n_1 + n_2}$: weight each mean by its group's size.

**What we know:** 40 workers average 12 units; 60 workers average 15 units. **What we want:** the overall mean.

**Put in the values:** $\dfrac{40(12) + 60(15)}{100} = \dfrac{480 + 900}{100} = \mathbf{13.8}$ units, not the plain average 13.5. The bigger group pulls the answer towards its own mean.

## Your turn: a full frequency table
<!-- bite: 4cfa394c-c39c-4394-b6c1-59b36735b1c6 -->

For $x = 0, 1, \dots, 8$ with frequencies 3, 6, 3, 2, 4, 1, 0, 0, 1, find the mean, mode, median and standard deviation.

<details><summary>Check</summary>

$n = 20$, $\sum fx = 47$, so $\bar x = 2.35$. Mode 1. Cumulative 3, 9, 12, …: positions 10 and 11 are both 2, so the median is 2. $\sum fx^2 = 189$: population SD $= \sqrt{189/20 - 2.35^2} = 1.98$; sample SD $= 2.03$.

</details>

## Common pitfalls
<!-- bite: 96da370c-00bb-4970-b949-acea302edf15 -->

1. **Averaging the $x$ values** instead of weighting them by $f$.
2. **Taking the largest $x$, not the largest $f$,** as the mode.
3. **Plotting an ogive at class midpoints.** Cumulative frequency belongs at the upper boundary.
4. **Using frequency as bar height** when classes are unequal.
5. **Not saying** whether the SD divides by $n$ or $n - 1$.

## Check your understanding
<!-- bite: 3a1a7eda-cc09-460d-8c5f-f75e0704790b -->

Try each one before you open the answer.

1. <!-- q: exact id="d77b8347-38ea-47b7-b58f-c2f52b83236d" answer="1.48" sigfigs="3" -->
   A survey of 25 households counts the children in each: 5 households have 0, 8 have 1, 7 have 2 and 5 have 3. What is the mean number of children per household?

   <details><summary>Answer</summary>

   $\sum fx = 0 + 8 + 14 + 15 = 37$, so the mean is $37/25 = 1.48$.

   </details>

2. <!-- q: mcq id="f3c53dee-347a-4742-8327-dfa311a16331" -->
   On an ogive, cumulative frequency is plotted against:

   - [ ] the class midpoint
   - [x] the upper class boundary
   - [ ] the lower class boundary
   - [ ] the class frequency

   <details><summary>Answer</summary>

   The cumulative frequency counts everything up to the end of the class, so it belongs at the upper boundary.

   </details>

3. <!-- q: exact id="09eab9d5-7e62-4a88-8f65-9731fa3641fc" answer="24.29" sigfigs="4" -->
   The lifetimes of 60 bulbs, in hundreds of hours, fall in classes 0–10, 10–20, 20–30, 30–40 and 40–50 with frequencies 6, 15, 21, 12 and 6. What is the median lifetime?

   <details><summary>Answer</summary>

   $n/2 = 30$; the cumulative frequency reaches 21 by 20, so the median class is 20–30: $20 + \frac{30 - 21}{21}(10) = 24.29$.

   </details>

4. <!-- q: mcq id="79bdefab-62bb-4573-9cee-6502ea7723e7" -->
   A data set has a moment coefficient of skewness of $-0.8$. Which is most likely?

   - [ ] mean > median > mode
   - [x] mean < median < mode
   - [ ] mean = median = mode
   - [ ] the kurtosis is below 3

   <details><summary>Answer</summary>

   Negative skewness means a long left tail, which pulls the mean below the median and mode.

   </details>

5. <!-- q: open id="780ac9cd-53f8-44a2-a188-f3eac15532f1" -->
   Why must a histogram with unequal class widths use frequency density?

   <details><summary>Answer</summary>

   The eye reads a bar's area. Dividing by the width makes each area equal its frequency, so a wide class is not made to look bigger than it is.

   </details>

## Before moving on
<!-- bite: 1f5ea6d6-700d-4425-afa9-d7bdac1e30c6 -->

You can summarise a frequency table by hand, draw its histogram and ogive, and measure its shape. **Next:** [[mathematics/05-probability-statistics/03-probability/01-probability|Probability]] — from describing data you have to reasoning about data you have not seen yet.

## Related
<!-- bite: 175d987c-198d-4e5a-90be-1bb44f33219e -->

- [[mathematics/05-probability-statistics/01-descriptive-statistics/01-descriptive-statistics|Descriptive Statistics]]: what each average hides
- [[mathematics/05-probability-statistics/geg-413-question-bank|GEG 413 question bank]]: the frequency-table questions from the past papers
- [[mathematics/05-probability-statistics/index|Probability and Statistics map]]

## About this lesson
<!-- bite: c7df0538-d57c-4772-b2b4-e3f8126c8349 -->

**Level:** Beginner. **Covers:** ungrouped and grouped frequency tables, interpolated median, mode and quartiles, histograms with frequency density, ogives, moment coefficients of skewness and kurtosis, and the combined mean. **Sources:** the GEG 413 lecture notes on frequency analysis and location, skewness and kurtosis, and the course's past papers.
