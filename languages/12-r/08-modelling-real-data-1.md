---
id: b1443c15-58e6-4e75-bd69-193430de5dba
---

# Modelling Real Data 1: Generated Data, Least Squares and Residuals

**Fitting a straight line to data by least squares in R, then checking its residuals.**

## Before you start
<!-- bite: e34f76ab-b32c-40aa-915d-77192325877d -->

You should be able to build a data frame and subset it from [[languages/12-r/02-vectors-and-data-frames|02 — Vectors and Data Frames]], draw values from [[languages/12-r/04-sampling-from-distributions-1|04 — Sampling from Distributions 1: Bernoulli, Binomial and Geometric]], and read a running mean from [[languages/12-r/06-probability-ideas-in-r-1|06 — Probability Ideas in R 1: Conditioning, Bayes, Convolution and the Law of Large Numbers]]. One new idea of arithmetic — sums like $\sum x$ and $\sum x^2$ — is taught in Step 2 before it is used.

After this lesson you will be able to:

1. State a model's generating rule for teaching data, and say what changes when the same steps run on real measurements.
2. Compute a least-squares line by the closed form on a small table, one operation per line.
3. Read a fit critically: fitted values, residuals, their sum, and the share of variation explained.
4. Name the `lm()` spellings as fragments, and say why a machine run of them should return the modelled coefficients to rounding.

Nothing here was run on the authoring machine: there is no R there (one bounded recheck: `which Rscript R` found nothing; `/usr/lib/R` and `/opt/R*` do not exist; nothing was installed or downloaded), so every R line below is written-not-run — what `lm()` *should* return, with the fit itself computed by closed-form least squares in pure Python in `scripts/diagrams/r_course.py`.

## What modelling real data is
<!-- bite: 3451737a-c49e-4936-9cd4-1038dbaa8043 -->

A model is a rule with adjustable numbers: $y = a + bx$ says "the response grows by $b$ per unit of $x$, starting from $a$". Fitting chooses the numbers that make the rule hug the data closest, under one stated closeness measure. Checking the fit then asks whether "closest" was close enough, and whether what is left over — the residuals — still carries pattern the rule missed. Everything in this lesson is that loop on one straight line, kept small enough to compute by hand.

## Think of it like this
<!-- bite: 4722e418-072e-41d6-a419-0f81dfaa29d1 -->

Think of threading a ruler through a scatter of pins on a board. Slide and tilt the ruler until the pins sit as close to its edge as possible, counting closeness by squared distances so big misses hurt disproportionately. Then step back: are the pins left mostly on one side at one end? That leftover pattern is the ruler telling you the board's shape is not straight.

**Where the analogy stops working.** A physical ruler minimises the distance you can see; least squares minimises vertical squared gaps only — the response direction — which is a modelling choice, not a geometric necessity. And pins do not come with a truth to recover; the teaching data below does, and that is exactly why it comes first.

## Where we stopped
<!-- bite: afd31c74-56ba-4ffd-a7ef-a89995b9240f -->

The thread by name so far: vectors in [[languages/12-r/02-vectors-and-data-frames|lesson 02]], draws in [[languages/12-r/04-sampling-from-distributions-1|lesson 04]], conditioning and averages in [[languages/12-r/06-probability-ideas-in-r-1|lesson 06]]. This lesson gathers them into one data frame, `week_frame` — week number $x$ against a measured $y$ — fits one line to it, and checks the leftovers. The frame's $y$ values are generated teaching data with a stated rule (Step 1), so the fit can be judged against the truth that generated it; on real measurements the same steps run, with no truth to compare against.

## Terms used in this lesson
<!-- bite: aba78b25-c1ce-449a-a666-3b3dd60b5e55 -->

1. **Model**: A rule with adjustable numbers, here $\hat{y} = a + bx$: response $\hat{y}$ from predictor $x$, numbers $a$ (intercept) and $b$ (slope) to be chosen by the fit.
2. **Fitted value**: The model's prediction at an observed $x$. At week $4$ the fitted value is what the line says, whether or not the data agree.
3. **Residual**: Observed minus fitted, $e = y - \hat{y}$. Positive means the point sits above the line; negative, below. Residuals are the leftovers the fit is judged by.
4. **Least squares**: The fitting rule: choose $a$ and $b$ minimising the sum of squared residuals, $\sum e^2$. Squaring punishes big misses and makes the closed form below possible.

## Terms used in this lesson: reading the fit
<!-- bite: da275d99-c9aa-44bb-9c5f-092b1066e359 -->

5. **Slope**: $b$, the response change per one-unit rise in $x$. Units ride along: response-units per predictor-unit.
6. **Intercept**: $a$, the fitted response at $x = 0$. Meaningful when $x = 0$ is a real case; otherwise it is just where the line crosses the axis.
7. **Generating rule**: The stated truth used to make teaching data, here $y = 5 + 3x + \text{noise}$ with the noise listed by hand. A fit that recovers it approximately has behaved; one that cannot has a bug or a misunderstanding.
8. **Extrapolation**: Predicting outside the observed $x$ range. The line happily computes there; the data never promised it still applies.

## Step 1: the data — generated with a stated rule, on purpose
<!-- bite: cb0ea884-b120-4314-889c-6fcc84616781 -->

Teaching data first, real data second — the sequence matters, because generated data comes with an answer key. The rule for this lesson's eight weeks:

$$y = 5 + 3x + \text{noise}, \qquad x = 1, \ldots, 8, \qquad \text{noise} = -1, 1, 0, -2, 2, 1, -1, 0$$

| Week $x$ | $1$ | $2$ | $3$ | $4$ | $5$ | $6$ | $7$ | $8$ |
|---|---|---|---|---|---|---|---|---|
| Noise | $-1$ | $1$ | $0$ | $-2$ | $2$ | $1$ | $-1$ | $0$ |
| Observed $y$ | $7$ | $12$ | $14$ | $15$ | $22$ | $24$ | $25$ | $29$ |

Each $y$ is one addition: at $x = 4$, $5 + 3 \times 4 - 2 = 15$. The data are deterministic — no drawing, no seed — so every reader's fit must land on the same coefficients. On real measurements the noise column is unknown and irrelevant; the frame, the sums and the checks below are unchanged.

**Done when** you can rebuild the $y$ row from the rule and say what the fit should roughly recover (slope near $3$, intercept near $5$) before computing anything.

## Step 2: least squares — the two closed forms
<!-- bite: 4dd7c8f8-898a-4677-b1f9-69c0099e47d7 -->

For one predictor, least squares has a closed form in four sums. The slope:

$$b = \frac{n \sum xy - (\sum x)(\sum y)}{n \sum x^2 - (\sum x)^2}$$

and, with the means $\bar{x} = \frac{\sum x}{n}$ and $\bar{y} = \frac{\sum y}{n}$, the intercept:

$$a = \bar{y} - b\bar{x}$$

**What we want:** $a$ and $b$ for `week_frame`, then fitted values $\hat{y} = a + bx$ and residuals $e = y - \hat{y}$ per row. Worked example 2 computes the sums and coefficients; Worked example 3 reads the residuals.

**Done when** you can name the four sums ($\sum x$, $\sum y$, $\sum x^2$, $\sum xy$) and say which fitted quantity each formula produces.

## Step 3: the fit, computed from the sums
<!-- bite: 0691121b-a212-4937-80d7-71fa4374a1f8 -->

From Step 1's table, the model's closed form gives (Worked example 2 shows every operation):

| Quantity | Value |
|---|---|
| Slope $b$ | $\frac{64}{21} \approx 3.0476$ |
| Intercept $a$ | $\frac{67}{14} \approx 4.7857$ |
| Fitted at $x = 1$ | $\frac{47}{6} \approx 7.833$ |
| Fitted at $x = 8$ | $\frac{175}{6} \approx 29.167$ |

Against the generating truth ($3$ and $5$): the noise pulled the slope up by about $0.048$ and the intercept down by about $0.214$. Neither is a miscalculation — least squares minimises squared residuals on the data it is given, noise included, and the model's exact-fraction arithmetic in the script asserts these values so the lesson cannot drift from them.

**Done when** you can state both coefficients and say, in words, how far each sits from its generating-rule value.

## Seeing data and line together
<!-- bite: e00a7dfc-5cea-4eea-9809-0f2a0a4160d1 -->

The eight generated points with the closed-form fitted line — modelled data, not an R plot:

![Modelled data with a least-squares line, not an R plot: eight points generated by y equals 5 plus 3x plus fixed noise at x from 1 to 8 with y values 7 12 14 15 22 24 25 29, and a fitted line rising from about 7.8 at x equals 1 to about 29.2 at x equals 8, slope 64 over 21 and intercept 67 over 14 computed by closed form in Python](images/r-fit.svg)

## Step 4: residuals — the fit's own report card
<!-- bite: 284a2a37-b853-43a3-89bc-1a823ddaa91b -->

Per row, residual $=$ observed $-$ fitted. The model computes all eight exactly; the extremes tell the story:

| Week $x$ | Observed $y$ | Fitted $\hat{y}$ | Residual $e$ |
|---|---|---|---|
| $1$ | $7$ | $7.833$ | $-0.833$ |
| $4$ | $15$ | $16.976$ | $-1.976$ |
| $5$ | $22$ | $20.024$ | $+1.976$ |
| $8$ | $29$ | $29.167$ | $-0.167$ |

(Exact fractions: $-\frac{5}{6}$, $-\frac{83}{42}$, $+\frac{83}{42}$, $-\frac{1}{6}$; the full eight are asserted in the script.) Three checks, all computed in Worked example 3: residuals sum to $0$ (least squares guarantees it when an intercept is fitted); signs alternate without a long run, so no obvious curve is being missed; and the share of variation explained, $R^2 = 1 - \frac{\sum e^2}{\sum (y - \bar{y})^2} = \frac{4096}{4221} \approx 0.970$, says the line accounts for about $97\%$ of $y$'s spread.

**Done when** you can compute the week-$4$ residual ($15 - 16.976 \approx -1.976$) and say why a run of same-sign residuals would worry you more than one big one.

## Seeing the residuals alone
<!-- bite: 7523a79c-1573-4b8a-9cca-b149c91ed3d6 -->

The eight residuals as stems — modelled from the computed fit, not an R diagnostic plot:

![Residuals from the modelled least-squares fit, not an R plot: eight stems at x equals 1 to 8, the largest below the line at x equals 4 with residual minus 83 over 42, the largest above at x equals 5, signs alternating across the weeks with no long run](images/r-residuals.svg)

## Step 5: the `lm()` spellings — fragments over the same arithmetic
<!-- bite: 9172f19c-0230-46c5-b3ba-fb8718aefc81 -->

In R the fitting is spelled `lm` (linear model). These fragments, written-not-run, should reproduce Step 3's coefficients on this data, because `lm` minimises the same squared residuals by the same closed form:

```r
week_frame <- data.frame(x = 1:8, y = c(7, 12, 14, 15, 22, 24, 25, 29))
model <- lm(y ~ x, data = week_frame)   # fragment: should fit slope 64/21, intercept 67/14
summary(model)                          # fragment: should report the fit and its checks
plot(y ~ x, data = week_frame)          # fragment: the scatter (here drawn from computed data)
abline(model)                           # fragment: should draw the fitted line
```

The `y ~ x` formula reads "response $y$ from predictor $x$". `summary` interrogates the fit; `plot` plus `abline` draw points and line — the two pictures above, drawn here from Python-computed values because the machine has no R to draw them with.

**Done when** you can match each fragment to its job (fit, interrogate, scatter, line) and say why its coefficients should match Step 3 to rounding.

## Step 5: reading a fitted line out loud
<!-- bite: f0dc700b-f01d-4c91-a81f-d058f1b28c52 -->

The fitted line, $\hat{y} = 4.7857 + 3.0476x$, read as a sentence: "each extra week adds about $3.05$ to $y$, starting from about $4.79$ at week $0$." Against the generating rule's sentence ("$3$ per week from $5$"), the fit is close on both numbers, and the residuals' alternating signs say the straight shape suited this data. Two cautions ride along: week $0$ never happened (the intercept is the line's crossing, borrowed meaning), and week $10$ is extrapolation — $\hat{y} = \frac{1481}{42} \approx 35.262$ by the formula, with no data vouching for weeks $9$–$10$.

**Done when** you can read the line in one sentence, name the two cautions, and compute the week-$10$ prediction from the fractions.

## Before moving on
<!-- bite: 239f8123-f209-4f8b-b4c2-bdc29b7132ba -->

**Next:** [[languages/12-r/09-modelling-real-data-2|09 — Modelling Real Data 2: Worked Examples: Fitting by Hand]] — the method is stated. Now it is worked in full, from five points by hand to the week-10 prediction and why that prediction is only a formula talking.

## Related
<!-- bite: d7e4d738-4573-4a67-8e61-1e7c7dda7e05 -->

- [[languages/12-r/06-probability-ideas-in-r-1|06 — Probability Ideas in R 1: Conditioning, Bayes, Convolution and the Law of Large Numbers]] — the simulation scepticism this fit-checking reuses
- [[languages/12-r/02-vectors-and-data-frames|02 — Vectors and Data Frames]] — the data frames `lm` fits here
- [[languages/projects|Projects]] — the languages project shelf, where a future R capstone would live

## About this lesson
<!-- bite: 293a53fb-90a6-402d-af80-b6634d6114c4 -->

- **Not run yet:** no R and no Rscript exist on the authoring machine (one bounded recheck: `which Rscript R` found nothing; `/usr/lib/R` and `/opt/R*` do not exist; nothing was installed or downloaded), so `week_frame`, `model <- lm(y ~ x, ...)` and every plot call above are fragments — what they should return or draw, never recorded R behaviour. The numbers are computed in pure Python in `scripts/diagrams/r_course.py` by closed-form least squares on generated teaching data ($y = 5 + 3x + \text{noise}$, noise $-1, 1, 0, -2, 2, 1, -1, 0$): slope $\frac{64}{21}$, intercept $\frac{67}{14}$, fitted $\frac{47}{6}$ to $\frac{175}{6}$, residuals summing to $0$ with extremes $\mp\frac{83}{42}$, $\sum e^2 = \frac{250}{21}$, $R^2 = \frac{4096}{4221} \approx 0.970$, week-$10$ fitted $\frac{1481}{42}$ — asserted there before drawing, and both pictures are labelled modelled-not-R-plot in title, alt text and caption. The data is generated with a stated rule, not real measurements; the identical steps run on real data, where the residuals are the only check available. A LIVE-style queue entry for this subject puts the first real R run of [[languages/12-r/01-installing-and-setting-up-r|lesson 01]]–[[languages/12-r/08-modelling-real-data-1|lesson 08]] first among its risks: install R, record `Rscript --version`, run everything, then grow the capstone this conversion ends without.
- **Level:** Beginner. Part 1 of 2 on Modelling Real Data, in [[languages/12-r/index|R]]: generated data with a stated rule, least squares from the four sums, residuals, and the `lm()` spellings.
- **Sources:** planned from the GEG 222 outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide.
