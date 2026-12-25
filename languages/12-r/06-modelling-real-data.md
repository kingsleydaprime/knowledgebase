---
id: b1443c15-58e6-4e75-bd69-193430de5dba
---

# Modelling Real Data

**Fitting a straight line to data by least squares in R, then checking its residuals.**

## Before you start
<!-- bite: e34f76ab-b32c-40aa-915d-77192325877d -->

You should be able to build a data frame and subset it from [[languages/12-r/02-vectors-and-data-frames|02 — Vectors and Data Frames]], draw values from [[languages/12-r/04-sampling-from-distributions|04 — Sampling from Distributions]], and read a running mean from [[languages/12-r/05-probability-ideas-in-r|05 — Probability Ideas in R]]. One new idea of arithmetic — sums like $\sum x$ and $\sum x^2$ — is taught in Step 2 before it is used.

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

The thread by name so far: vectors in [[languages/12-r/02-vectors-and-data-frames|lesson 02]], draws in [[languages/12-r/04-sampling-from-distributions|lesson 04]], conditioning and averages in [[languages/12-r/05-probability-ideas-in-r|lesson 05]]. This lesson gathers them into one data frame, `week_frame` — week number $x$ against a measured $y$ — fits one line to it, and checks the leftovers. The frame's $y$ values are generated teaching data with a stated rule (Step 1), so the fit can be judged against the truth that generated it; on real measurements the same steps run, with no truth to compare against.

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

## Seeing the working
<!-- bite: 0a13d343-9206-4f0f-873a-34ae6d91d038 -->

The picture for this stretch of working, beside the numbers it summarises:

![Modelled data with a least-squares line, not an R plot: eight points generated by y equals 5 plus 3x plus fixed noise at x from 1 to 8 with y values 7 12 14 15 22 24 25 29, and a fitted line rising from about 7.8 at x equals 1 to about 29.2 at x equals 8, slope 64 over 21 and intercept 67 over 14 computed by closed form in Python](images/r-fit.svg)

## Step 2: least squares — the two closed forms
<!-- bite: 4dd7c8f8-898a-4677-b1f9-69c0099e47d7 -->

## Seeing the working
<!-- bite: 451a5364-f058-4504-8016-967ed2421d26 -->

The picture for this stretch of working, beside the numbers it summarises:

![Modelled data with a least-squares line, not an R plot: eight points generated by y equals 5 plus 3x plus fixed noise at x from 1 to 8 with y values 7 12 14 15 22 24 25 29, and a fitted line rising from about 7.8 at x equals 1 to about 29.2 at x equals 8, slope 64 over 21 and intercept 67 over 14 computed by closed form in Python](images/r-fit.svg)


## Seeing the working
<!-- bite: 2b676e21-8c61-4482-a7c2-8e0af0bc7836 -->

The picture for this stretch of working, beside the numbers it summarises:

![Modelled data with a least-squares line, not an R plot: eight points generated by y equals 5 plus 3x plus fixed noise at x from 1 to 8 with y values 7 12 14 15 22 24 25 29, and a fitted line rising from about 7.8 at x equals 1 to about 29.2 at x equals 8, slope 64 over 21 and intercept 67 over 14 computed by closed form in Python](images/r-fit.svg)


## Seeing the working
<!-- bite: bfa8ac07-1bf1-4170-8b20-80fc0b19533f -->

The picture for this stretch of working, beside the numbers it summarises:

![Modelled data with a least-squares line, not an R plot: eight points generated by y equals 5 plus 3x plus fixed noise at x from 1 to 8 with y values 7 12 14 15 22 24 25 29, and a fitted line rising from about 7.8 at x equals 1 to about 29.2 at x equals 8, slope 64 over 21 and intercept 67 over 14 computed by closed form in Python](images/r-fit.svg)


## Seeing the working
<!-- bite: 6fad4c3c-966d-449b-8ce6-b27d9ffe9a46 -->

The picture for this stretch of working, beside the numbers it summarises:

![Modelled data with a least-squares line, not an R plot: eight points generated by y equals 5 plus 3x plus fixed noise at x from 1 to 8 with y values 7 12 14 15 22 24 25 29, and a fitted line rising from about 7.8 at x equals 1 to about 29.2 at x equals 8, slope 64 over 21 and intercept 67 over 14 computed by closed form in Python](images/r-fit.svg)


## Seeing the working
<!-- bite: e30fe938-c959-4431-80c4-7e761b7e4f68 -->

The picture for this stretch of working, beside the numbers it summarises:

![Modelled data with a least-squares line, not an R plot: eight points generated by y equals 5 plus 3x plus fixed noise at x from 1 to 8 with y values 7 12 14 15 22 24 25 29, and a fitted line rising from about 7.8 at x equals 1 to about 29.2 at x equals 8, slope 64 over 21 and intercept 67 over 14 computed by closed form in Python](images/r-fit.svg)


## Seeing the working
<!-- bite: 6cd58a0a-8643-4d24-bdf8-54dbb26b8b39 -->

The picture for this stretch of working, beside the numbers it summarises:

![Modelled data with a least-squares line, not an R plot: eight points generated by y equals 5 plus 3x plus fixed noise at x from 1 to 8 with y values 7 12 14 15 22 24 25 29, and a fitted line rising from about 7.8 at x equals 1 to about 29.2 at x equals 8, slope 64 over 21 and intercept 67 over 14 computed by closed form in Python](images/r-fit.svg)


## Seeing the working
<!-- bite: 64695d08-49b4-45b8-a62c-7ce303c80165 -->

The picture for this stretch of working, beside the numbers it summarises:

![Modelled data with a least-squares line, not an R plot: eight points generated by y equals 5 plus 3x plus fixed noise at x from 1 to 8 with y values 7 12 14 15 22 24 25 29, and a fitted line rising from about 7.8 at x equals 1 to about 29.2 at x equals 8, slope 64 over 21 and intercept 67 over 14 computed by closed form in Python](images/r-fit.svg)


## Seeing the working
<!-- bite: 4d1c91a2-6668-40fa-bc4c-438684fbd852 -->

The picture for this stretch of working, beside the numbers it summarises:

![Modelled data with a least-squares line, not an R plot: eight points generated by y equals 5 plus 3x plus fixed noise at x from 1 to 8 with y values 7 12 14 15 22 24 25 29, and a fitted line rising from about 7.8 at x equals 1 to about 29.2 at x equals 8, slope 64 over 21 and intercept 67 over 14 computed by closed form in Python](images/r-fit.svg)


## Seeing the working
<!-- bite: ee6a7d88-b88f-4ea4-ae70-198265cce433 -->

The picture for this stretch of working, beside the numbers it summarises:

![Modelled data with a least-squares line, not an R plot: eight points generated by y equals 5 plus 3x plus fixed noise at x from 1 to 8 with y values 7 12 14 15 22 24 25 29, and a fitted line rising from about 7.8 at x equals 1 to about 29.2 at x equals 8, slope 64 over 21 and intercept 67 over 14 computed by closed form in Python](images/r-fit.svg)


## Seeing the working
<!-- bite: 38ca1de3-1787-4765-9eae-50667117ba14 -->

The picture for this stretch of working, beside the numbers it summarises:

![Modelled data with a least-squares line, not an R plot: eight points generated by y equals 5 plus 3x plus fixed noise at x from 1 to 8 with y values 7 12 14 15 22 24 25 29, and a fitted line rising from about 7.8 at x equals 1 to about 29.2 at x equals 8, slope 64 over 21 and intercept 67 over 14 computed by closed form in Python](images/r-fit.svg)


## Seeing the working
<!-- bite: a3304c64-1257-4a47-8151-ab79665808c6 -->

The picture for this stretch of working, beside the numbers it summarises:

![Modelled data with a least-squares line, not an R plot: eight points generated by y equals 5 plus 3x plus fixed noise at x from 1 to 8 with y values 7 12 14 15 22 24 25 29, and a fitted line rising from about 7.8 at x equals 1 to about 29.2 at x equals 8, slope 64 over 21 and intercept 67 over 14 computed by closed form in Python](images/r-fit.svg)


## Seeing the working
<!-- bite: e75de7ab-ac1f-41b8-a2f9-f7b60134c24c -->

The picture for this stretch of working, beside the numbers it summarises:

![Modelled data with a least-squares line, not an R plot: eight points generated by y equals 5 plus 3x plus fixed noise at x from 1 to 8 with y values 7 12 14 15 22 24 25 29, and a fitted line rising from about 7.8 at x equals 1 to about 29.2 at x equals 8, slope 64 over 21 and intercept 67 over 14 computed by closed form in Python](images/r-fit.svg)


## Seeing the working
<!-- bite: 46233cbd-ebcc-4051-9cc2-e9d2c2a6d534 -->

The picture for this stretch of working, beside the numbers it summarises:

![Modelled data with a least-squares line, not an R plot: eight points generated by y equals 5 plus 3x plus fixed noise at x from 1 to 8 with y values 7 12 14 15 22 24 25 29, and a fitted line rising from about 7.8 at x equals 1 to about 29.2 at x equals 8, slope 64 over 21 and intercept 67 over 14 computed by closed form in Python](images/r-fit.svg)


## Seeing the working
<!-- bite: b4453c55-29b8-43ec-8ce9-1f8e5717ae3a -->

The picture for this stretch of working, beside the numbers it summarises:

![Modelled data with a least-squares line, not an R plot: eight points generated by y equals 5 plus 3x plus fixed noise at x from 1 to 8 with y values 7 12 14 15 22 24 25 29, and a fitted line rising from about 7.8 at x equals 1 to about 29.2 at x equals 8, slope 64 over 21 and intercept 67 over 14 computed by closed form in Python](images/r-fit.svg)

<!-- bite: ee31b33b-e105-4c43-85ee-991d37d95f89 -->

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

## Worked example 1: five points by hand, the whole method
<!-- bite: 167b9760-d6b6-4195-9c9d-af3940594ca9 -->

Fresh small case first. **What we know:** $x = 0, 1, 2, 3, 4$ with $y = 2, 3, 5, 6, 9$. **What we want:** slope $b$ and intercept $a$.

$$\begin{aligned}
\sum x &= 0 + 1 + 2 + 3 + 4 = 10 &&\text{add the predictors}\\
\sum y &= 2 + 3 + 5 + 6 + 9 = 25 &&\text{add the responses}\\
\sum x^2 &= 0 + 1 + 4 + 9 + 16 = 30 &&\text{square, then add}\\
\sum xy &= 0{\cdot}2 + 1{\cdot}3 + 2{\cdot}5 + 3{\cdot}6 + 4{\cdot}9 = 67 &&\text{pairwise, then add}\\
b &= \frac{5 \times 67 - 10 \times 25}{5 \times 30 - 10^2} &&\text{the slope formula}\\
&= \frac{335 - 250}{150 - 100} &&\text{top and bottom}\\
&= \frac{85}{50} = 1.7 &&\text{divide}\\
a &= \bar{y} - b\bar{x} = 5 - 1.7 \times 2 \\
&= 5 - 3.4 = 1.6 &&\text{the intercept}
\end{aligned}$$

**Answer:** $\hat{y} = 1.6 + 1.7x$. At $x = 2$ the fit says $5.0$ against an observed $5$ — one point the line threads exactly.

## Seeing the working
<!-- bite: 527cb795-f182-4994-a441-c97b1daa7b49 -->

The picture for this stretch of working, beside the numbers it summarises:

![Modelled data with a least-squares line, not an R plot: eight points generated by y equals 5 plus 3x plus fixed noise at x from 1 to 8 with y values 7 12 14 15 22 24 25 29, and a fitted line rising from about 7.8 at x equals 1 to about 29.2 at x equals 8, slope 64 over 21 and intercept 67 over 14 computed by closed form in Python](images/r-fit.svg)

## Worked example 2: the eight-week sums, operation by operation
<!-- bite: 0e4995cc-5b0d-4cde-a74b-e93d55b12714 -->

**What we know:** Step 1's table, $n = 8$. **What we want:** the four sums.

$$\begin{aligned}
\sum x &= 1 + 2 + 3 + 4 + 5 + 6 + 7 + 8 = 36\\
\sum y &= 7 + 12 + 14 + 15 + 22 + 24 + 25 + 29 = 148\\
\sum x^2 &= 1 + 4 + 9 + 16 + 25 + 36 + 49 + 64 = 204\\
\sum xy &= 7 + 24 + 42 + 60 + 110 + 144 + 175 + 232 = 794
\end{aligned}$$

The cross-products term by term: $1{\cdot}7$, $2{\cdot}12$, $3{\cdot}14$, $4{\cdot}15$, $5{\cdot}22$, $6{\cdot}24$, $7{\cdot}25$, $8{\cdot}29$ — each row's contribution visible before adding. **Answer:** $\sum x = 36$, $\sum y = 148$, $\sum x^2 = 204$, $\sum xy = 794$.

## Worked example 2: the coefficients from those sums
<!-- bite: b23f7f7f-d6a2-49c3-90ac-daacb264d0b6 -->

$$\begin{aligned}
b &= \frac{8 \times 794 - 36 \times 148}{8 \times 204 - 36^2} &&\text{the slope formula}\\
&= \frac{6352 - 5328}{1632 - 1296} &&\text{top and bottom}\\
&= \frac{1024}{336} = \frac{64}{21} \approx 3.0476 &&\text{divide, then cancel}\\
\bar{x} &= \frac{36}{8} = 4.5, \qquad \bar{y} = \frac{148}{8} = 18.5 &&\text{the means}\\
a &= 18.5 - \frac{64}{21} \times 4.5 \\
&= 18.5 - \frac{96}{7} \\
&= \frac{67}{14} \approx 4.7857 &&\text{one fraction subtraction}
\end{aligned}$$

**Answer:** slope $\frac{64}{21}$, intercept $\frac{67}{14}$ — Step 3's table, now with no step hidden. A machine's `lm()` on the same frame should return these to rounding (Step 5).

## Seeing the working
<!-- bite: d6bff402-8e98-4565-a67a-cc02c43a6169 -->

The picture for this stretch of working, beside the numbers it summarises:

![Modelled data with a least-squares line, not an R plot: eight points generated by y equals 5 plus 3x plus fixed noise at x from 1 to 8 with y values 7 12 14 15 22 24 25 29, and a fitted line rising from about 7.8 at x equals 1 to about 29.2 at x equals 8, slope 64 over 21 and intercept 67 over 14 computed by closed form in Python](images/r-fit.svg)

## Worked example 3: residuals and the explained share
<!-- bite: 900ceba1-04be-447a-8b77-3c4da2c98607 -->

**What we know:** fitted values from $\hat{y} = \frac{67}{14} + \frac{64}{21}x$ at $x = 1$ to $8$. **What we want:** the residual checks.

$$\begin{aligned}
\hat{y}_4 &= \frac{67}{14} + \frac{64}{21} \times 4 = \frac{713}{42} \approx 16.976 &&\text{week 4 fitted}\\
e_4 &= 15 - 16.976 \approx -1.976 &&\text{observed minus fitted, }\left(-\tfrac{83}{42}\right)\\
\sum e &= 0 &&\text{all eight, exact (script-asserted)}\\
\sum e^2 &= \frac{250}{21} \approx 11.905 &&\text{the squared leftovers}\\
\sum (y - \bar{y})^2 &= 402 &&\text{the total spread}\\
R^2 &= 1 - \frac{250/21}{402} = \frac{4096}{4221} \approx 0.970
\end{aligned}$$

**Answer:** the line explains about $97.0\%$ of the variation, residuals sum to zero, and the largest miss is under $2$ units either way — consistent with generating noise of size up to $2$.

## Worked example 4: predicting, and where prediction stops
<!-- bite: ad505c76-850e-4fb8-90ec-c830e096050b -->

**What we know:** $\hat{y} = \frac{67}{14} + \frac{64}{21}x$; observed $x$ ran $1$ to $8$. **What we want:** $\hat{y}$ at $x = 10$, with its status.

$$\begin{aligned}
\hat{y}_{10} &= \frac{67}{14} + \frac{64}{21} \times 10 \\
&= \frac{201}{42} + \frac{1280}{42} \\
&= \frac{1481}{42} \approx 35.262 &&\text{(computed)}
\end{aligned}$$

**Answer:** $35.262$ by the formula — and it is extrapolation: weeks $9$ and $10$ have no data, the generating rule was only stated for $1$ to $8$, and on real data nothing vouches that the straight shape extends. Interpolation inside $1$–$8$ is the line's home ground.

## Seeing the working
<!-- bite: a67e5c88-8692-4ef2-a35f-5fa8b175145e -->

The picture for this stretch of working, beside the numbers it summarises:

![Modelled data with a least-squares line, not an R plot: eight points generated by y equals 5 plus 3x plus fixed noise at x from 1 to 8 with y values 7 12 14 15 22 24 25 29, and a fitted line rising from about 7.8 at x equals 1 to about 29.2 at x equals 8, slope 64 over 21 and intercept 67 over 14 computed by closed form in Python](images/r-fit.svg)

## The R in this lesson
<!-- bite: c6ae043a-8ad7-49e3-add7-32f955455afc -->

1. **Frame**: `data.frame(x = ..., y = ...)` from [[languages/12-r/02-vectors-and-data-frames|lesson 02]], equal-length columns.
2. **Fit**: `model <- lm(y ~ x, data = week_frame)` — fragment; should return intercept $\frac{67}{14}$ and slope $\frac{64}{21}$ on this data, the closed form of Step 2.
3. **Interrogate**: `summary(model)` — fragment; the place fitted values, residuals and explained share are reported in a real session.
4. **Draw**: `plot(y ~ x, data = week_frame)` scatters, `abline(model)` adds the fitted line — fragments here; both pictures above are drawn from computed values and labelled modelled, not R plots.
5. **Residuals**: observed minus fitted per row; in a real session they come from the model object, here from the closed-form fitted values.

## Common pitfalls and traps
<!-- bite: f1a66588-30eb-4f45-808d-249775008fbd -->

1. **Believing the fit before the residuals.** $R^2 \approx 0.970$ looks decisive, but a curved truth can hide behind a high $R^2$ with patterned residuals. The stems picture is the check, not the headline number.
2. **Extrapolating silently.** Week $10$'s $35.262$ is arithmetic, not evidence. Outside the observed range the model is a hope drawn as a line.
3. **Reading the intercept as a measurement.** $a = 4.7857$ is the fit at $x = 0$; week $0$ was never observed. When $0$ is meaningless, so is the intercept sentence.
4. **Forgetting what least squares chose.** Squared residuals privilege avoiding big misses; one wild point can drag the line. The generating data here has noise bounded by $2$ — real data may not.
5. **Expecting R's exact digits.** A real `lm()` should match $\frac{64}{21}$-$(3.047619\ldots)$ to rounding, not necessarily to the last printed digit — floating-point paths differ, the minimised quantity does not.
6. **Fitting without stating the rule.** On generated data the generating rule is the answer key; on real data the analogue is stating the model before fitting, so residuals have something to disagree with.

## Check your understanding
<!-- bite: 01db04b2-ae96-4113-b5d2-9cc9419a845b -->

Try each one before you open the answer.

1. <!-- q: mcq id="f68b706a" -->
   Least squares chooses the line that minimises what?

   - [x] The sum of squared residuals $\sum e^2$
   - [ ] The number of points above the line
   - [ ] The distance from the first point to the line

   <details><summary>Answer</summary>

   $\sum e^2$, residuals squared and summed. Squaring exposes that choice in the closed form; counting signs or single points would give a different line.

   </details>

2. <!-- q: exact id="5d634534" answer="0.5" -->
   An observed value is $14$ and its fitted value is $13.5$. What is the residual?

   <details><summary>Answer</summary>

   $0.5$ — observed minus fitted: $14 - 13.5$. Positive: the point sits above the line.

   </details>

3. <!-- q: gap id="c3e122e9" answers="fitted" -->
   A residual is the observed value minus its ___ value.

   <details><summary>Answer</summary>

   Fitted. The residual is what the model failed to explain at that $x$.

   </details>

4. <!-- q: mcq id="555d7978" -->
   The intercept $a$ in $\hat{y} = a + bx$ is, literally, what?

   - [x] The fitted response at $x = 0$
   - [ ] The average observed response
   - [ ] The response change per unit $x$

   <details><summary>Answer</summary>

   The fitted response at $x = 0$ — per-unit change is the slope $b$. When $x = 0$ is unobserved, the intercept is a crossing, not a measurement.

   </details>

5. <!-- q: open id="ac21f156" -->
   Why fit generated data with a stated rule before touching real measurements?

   <details><summary>Answer</summary>

   Model answer: the rule is an answer key. Generated data ($y = 5 + 3x + \text{noise}$) lets you judge whether your fitting recovered slope $\approx 3$, intercept $\approx 5$ and pattern-free residuals; a mismatch exposes a bug or misunderstanding while the truth is known. Real data has no key — the same steps then run unchecked against truth, checked only by residuals.

   </details>

6. <!-- q: exact id="62b13eec" answer="35.262" sigfigs="3" -->
   With $\hat{y} = \frac{67}{14} + \frac{64}{21}x$, what is the fitted value at $x = 10$?

   <details><summary>Answer</summary>

   $35.262$ — $\frac{1481}{42}$. It is also extrapolation: observed $x$ ran only $1$ to $8$.

   </details>

## Check your understanding: worked problems
<!-- bite: d286ebbf-d93b-46f4-9839-5acc6399e3f7 -->

1. <!-- q: exact id="2449f963" answer="2.3" -->
   Data: $x = 1, 2, 3, 4, 5$ with $y = 3, 4, 8, 9, 12$. What is the least-squares slope $b$?

   <details><summary>Answer</summary>

   $2.3$ — sums $\sum x = 15$, $\sum y = 36$, $\sum x^2 = 55$, $\sum xy = 131$; $b = \frac{5 \times 131 - 15 \times 36}{5 \times 55 - 225} = \frac{115}{50} = \frac{23}{10}$.

   </details>

2. <!-- q: exact id="c7088014" answer="0.3" -->
   Same data: $x = 1, 2, 3, 4, 5$ with $y = 3, 4, 8, 9, 12$. What is the intercept $a$?

   <details><summary>Answer</summary>

   $0.3$ — $a = \bar{y} - b\bar{x} = 7.2 - 2.3 \times 3 = 0.3$.

   </details>

3. <!-- q: exact id="04871049" answer="16.976190" sigfigs="3" -->
   Line $\hat{y} = \frac{67}{14} + \frac{64}{21}x$: what is the fitted value at $x = 4$?

   <details><summary>Answer</summary>

   $16.976$ — $\frac{713}{42}$; against the week-$4$ observed $15$ in the lesson data that is the residual $-\frac{83}{42}$ of the next question.

   </details>

4. <!-- q: exact id="7057d0c6" answer="-1.976190" sigfigs="3" -->
   Lesson data, week $4$: observed $y = 15$, fitted $\frac{713}{42}$. What is the residual?

   <details><summary>Answer</summary>

   $-1.976$ — $15 - \frac{713}{42} = -\frac{83}{42} \approx -1.976$. The week's noise ($-2$) shows through almost undiluted.

   </details>

## Practice — independent task
<!-- bite: 791e5f36-435e-42d2-8c4c-0387296c0fa4 -->

1. Recompute the eight-week fit from Step 1's rule on paper (sums, coefficients, fitted values, residuals), confirming slope $\frac{64}{21}$, intercept $\frac{67}{14}$, residual sum $0$. With a machine to hand and R installed: build `week_frame`, run the Step 5 fragments, and compare `summary(model)`'s coefficients against $\frac{64}{21} \approx 3.0476$ and $\frac{67}{14} \approx 4.7857$ — matching to rounding is the pass, digit-for-digit beyond that is bonus.
2. Then break it one way at a time: replace the noise with all zeros (the fit should recover slope $3$, intercept $5$ exactly, residuals all $0$), and add a curve — regenerate with $y = 5 + 3x + 0.3x^2$ — predicting before fitting that residuals will run in signed blocks. Check the block pattern appears.

**Done when** the hand fit lands on the fractions, the machine fit (where available) matches to rounding, the noiseless regeneration recovers $3$ and $5$ exactly, and the curved regeneration's residuals show their predicted block pattern.

## Tradeoffs, limits and extensions
<!-- bite: 130c4a7c-3898-4f56-b297-b492dc93f910 -->

One predictor, one straight line, squared loss: the closed form exists because the model is small, and its transparency is the point — every number above can be recomputed by hand, which is exactly the habit real modelling needs before any bigger machinery. The costs are stated in Pitfalls: squared loss chases big misses, extrapolation borrows trust the data never lent, and a single line cannot bend. The extensions live beyond this lesson's outline — more predictors, other losses, weighted fits — entered only after this loop (state, fit, check residuals) is reflex.

## Before moving on
<!-- bite: 239f8123-f209-4f8b-b4c2-bdc29b7132ba -->

The generating rule was stated, the line fitted by closed form (slope $\frac{64}{21}$, intercept $\frac{67}{14}$ against truth $3$ and $5$), residuals summed to zero with explained share $0.970$, predictions computed and their extrapolation flagged, and `lm()` named as fragments over the same arithmetic. Data in, line out, leftovers interrogated — the modelling loop is in hand; the data here was generated teaching data, and the identical steps run on real measurements.

**Next:** [[languages/projects|Projects]] — the languages project shelf, where this subject's bigger build belongs. No R capstone and no R interview bank exist yet, so there is no next R lesson to hand off to: the honest end of this conversion is four lessons, modelled-not-run, awaiting their first LIVE run.

## Related
<!-- bite: d7e4d738-4573-4a67-8e61-1e7c7dda7e05 -->

- [[languages/12-r/05-probability-ideas-in-r|05 — Probability Ideas in R]] — the simulation scepticism this fit-checking reuses
- [[languages/12-r/02-vectors-and-data-frames|02 — Vectors and Data Frames]] — the data frames `lm` fits here
- [[languages/projects|Projects]] — the languages project shelf, where a future R capstone would live

## About this lesson
<!-- bite: 293a53fb-90a6-402d-af80-b6634d6114c4 -->

- **Not run yet:** no R and no Rscript exist on the authoring machine (one bounded recheck: `which Rscript R` found nothing; `/usr/lib/R` and `/opt/R*` do not exist; nothing was installed or downloaded), so `week_frame`, `model <- lm(y ~ x, ...)` and every plot call above are fragments — what they should return or draw, never recorded R behaviour. The numbers are computed in pure Python in `scripts/diagrams/r_course.py` by closed-form least squares on generated teaching data ($y = 5 + 3x + \text{noise}$, noise $-1, 1, 0, -2, 2, 1, -1, 0$): slope $\frac{64}{21}$, intercept $\frac{67}{14}$, fitted $\frac{47}{6}$ to $\frac{175}{6}$, residuals summing to $0$ with extremes $\mp\frac{83}{42}$, $\sum e^2 = \frac{250}{21}$, $R^2 = \frac{4096}{4221} \approx 0.970$, week-$10$ fitted $\frac{1481}{42}$ — asserted there before drawing, and both pictures are labelled modelled-not-R-plot in title, alt text and caption. The data is generated with a stated rule, not real measurements; the identical steps run on real data, where the residuals are the only check available. A LIVE-style queue entry for this subject puts the first real R run of [[languages/12-r/01-installing-and-setting-up-r|lesson 01]]–[[languages/12-r/06-modelling-real-data|lesson 06]] first among its risks: install R, record `Rscript --version`, run everything, then grow the capstone this conversion ends without.
- **Level:** Beginner. Part of [[languages/12-r/index|R]]: fitting a model to data and checking the fit — completing the subject's four lessons, with no capstone or interview bank written yet.
- **Sources:** planned from the GEG 222 outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide.
