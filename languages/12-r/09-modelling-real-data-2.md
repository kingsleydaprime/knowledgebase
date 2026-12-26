---
id: 96e509e0-f182-400e-8a7d-38f9552a4603
---

# Modelling Real Data 2: Worked Examples: Fitting by Hand

**A straight line through generated points, fitted four ways by hand — sums, coefficients, residuals, and where prediction stops.**

## Before you start
<!-- bite: cec1682a-0def-41d0-b403-2699eaf3c2c6 -->

You should have read [[languages/12-r/08-modelling-real-data-1|08 — Modelling Real Data 1: Generated Data, Least Squares and Residuals]], which covered Generated data with a stated rule, least squares from the four sums, residuals, and the lm spellings. This lesson carries straight on from it.

## Worked example 1: five points by hand, the whole method
<!-- bite: 167b9760-d6b6-4195-9c9d-af3940594ca9 -->

Fresh small case first. **What we know:** $x = 0, 1, 2, 3, 4$ with $y = 2, 3, 5, 6, 9$. **What we want:** slope $b = ?$ and intercept $a = ?$.

$$\begin{aligned}
\sum x &= 0 + 1 + 2 + 3 + 4 = 10 &&\text{add the predictors}\\
\sum y &= 2 + 3 + 5 + 6 + 9 = 25 &&\text{add the responses}\\
\sum x^2 &= 0 + 1 + 4 + 9 + 16 = 30 &&\text{square, then add}\\
\sum xy &= 0{\cdot}2 + 1{\cdot}3 + 2{\cdot}5 + 3{\cdot}6 + 4{\cdot}9 = 67 &&\text{pairwise, then add}\\
b &= \frac{5 \times 67 - 10 \times 25}{5 \times 30 - 10^2} &&\text{work out ten squared}\\
&= \frac{5 \times 67 - 10 \times 25}{5 \times 30 - 100} &&\text{multiply the bottom first product}\\
&= \frac{5 \times 67 - 10 \times 25}{150 - 100} &&\text{multiply the top first product}\\
&= \frac{335 - 10 \times 25}{150 - 100} &&\text{multiply the top second product}\\
&= \frac{335 - 250}{150 - 100} &&\text{subtract the top}\\
&= \frac{85}{150 - 100} &&\text{subtract the bottom}\\
&= \frac{85}{50} &&\text{divide}\\
&= 1.7 &&\text{now the intercept}\\
a &= \bar{y} - b\bar{x} &&\text{put the means in}\\
&= 5 - 1.7 \times 2 &&\text{multiply}\\
&= 5 - 3.4 &&\text{subtract}\\
&= 1.6
\end{aligned}$$

**Answer:** $\hat{y} = 1.6 + 1.7x$. At $x = 2$ the fit says $5.0$ against an observed $5$ — one point the line threads exactly.

## Worked example 2: the eight-week sums, operation by operation
<!-- bite: 0e4995cc-5b0d-4cde-a74b-e93d55b12714 -->

**What we know:** Step 1's table, $n = 8$. **What we want:** the four sums: $\sum x = ?$, $\sum y = ?$, $\sum x^2 = ?$ and $\sum xy = ?$.

$$\begin{aligned}
\sum x &= 1 + 2 + 3 + 4 + 5 + 6 + 7 + 8 = 36 &&\text{add the predictors}\\
\sum y &= 7 + 12 + 14 + 15 + 22 + 24 + 25 + 29 = 148 &&\text{add the responses}\\
\sum x^2 &= 1 + 4 + 9 + 16 + 25 + 36 + 49 + 64 = 204 &&\text{square, then add}\\
\sum xy &= 7 + 24 + 42 + 60 + 110 + 144 + 175 + 232 = 794
\end{aligned}$$

The cross-products term by term: $1{\cdot}7$, $2{\cdot}12$, $3{\cdot}14$, $4{\cdot}15$, $5{\cdot}22$, $6{\cdot}24$, $7{\cdot}25$, $8{\cdot}29$ — each row's contribution visible before adding. **Answer:** $\sum x = 36$, $\sum y = 148$, $\sum x^2 = 204$, $\sum xy = 794$.

## Worked example 2: the coefficients from those sums
<!-- bite: b23f7f7f-d6a2-49c3-90ac-daacb264d0b6 -->

**What we want:** $b = ?$ and $a = ?$ from the four sums.

$$\begin{aligned}
b &= \frac{n \sum xy - (\sum x)(\sum y)}{n \sum x^2 - (\sum x)^2} &&\text{put the sums in}\\
&= \frac{8 \times 794 - 36 \times 148}{8 \times 204 - 36^2} &&\text{work out 36 squared}\\
&= \frac{8 \times 794 - 36 \times 148}{8 \times 204 - 1296} &&\text{multiply the bottom first product}\\
&= \frac{8 \times 794 - 36 \times 148}{1632 - 1296} &&\text{multiply the top first product}\\
&= \frac{6352 - 36 \times 148}{1632 - 1296} &&\text{multiply the top second product}\\
&= \frac{6352 - 5328}{1632 - 1296} &&\text{subtract the top}\\
&= \frac{1024}{1632 - 1296} &&\text{subtract the bottom}\\
&= \frac{1024}{336} &&\text{cancel 16 top and bottom}\\
&= \frac{64}{21} &&\text{now the means}\\
\bar{x} &= \frac{\sum x}{n} &&\text{put the sums in}\\
&= \frac{36}{8} &&\text{divide}\\
&= 4.5 &&\text{now the other mean}\\
\bar{y} &= \frac{\sum y}{n} &&\text{put the sums in}\\
&= \frac{148}{8} &&\text{divide}\\
&= 18.5 &&\text{now the intercept}\\
a &= \bar{y} - b\bar{x} &&\text{put the values in}\\
&= 18.5 - \frac{64}{21} \times 4.5 &&\text{multiply the fraction by 4.5}\\
&= 18.5 - \frac{288}{21} &&\text{cancel 3 top and bottom}\\
&= 18.5 - \frac{96}{7} &&\text{write 18.5 over 14}\\
&= \frac{259}{14} - \frac{96}{7} &&\text{put the second term over 14}\\
&= \frac{259}{14} - \frac{192}{14} &&\text{subtract}\\
&= \frac{67}{14} &&\text{now to decimals}\\
&\approx 4.7857
\end{aligned}$$

**Answer:** slope $\frac{64}{21}$, intercept $\frac{67}{14}$ — Step 3's table, now with no step hidden. A machine's `lm()` on the same frame should return these to rounding (Step 5).

## Worked example 3: residuals and the explained share
<!-- bite: 900ceba1-04be-447a-8b77-3c4da2c98607 -->

**What we know:** fitted values from $\hat{y} = \frac{67}{14} + \frac{64}{21}x$ at $x = 1$ to $8$. **What we want:** $e_4 = ?$, $\sum e = ?$ and $R^2 = ?$.

$$\begin{aligned}
\hat{y}_x &= \frac{67}{14} + \frac{64}{21} x &&\text{put x = 4 in}\\
\hat{y}_4 &= \frac{67}{14} + \frac{64}{21} \times 4 &&\text{multiply the fraction by 4}\\
&= \frac{67}{14} + \frac{256}{21} &&\text{put the first term over 42}\\
&= \frac{201}{42} + \frac{256}{21} &&\text{put the second term over 42}\\
&= \frac{201}{42} + \frac{512}{42} &&\text{add}\\
&= \frac{713}{42} &&\text{now to a decimal}\\
&\approx 16.976 &&\text{now the residual}\\
e_4 &= 15 - 16.976 &&\text{subtract}\\
&\approx -1.976 &&\text{now the checks}\\
\sum e &= 0 &&\text{all eight residuals added exactly}\\
\sum e^2 &= \frac{250}{21} &&\text{now the total spread}\\
&\approx 11.905 &&\text{now the explained share}\\
R^2 &= 1 - \frac{\sum e^2}{\sum (y - \bar{y})^2} &&\text{put the values in}\\
&= 1 - \frac{250/21}{402} &&\text{multiply by the flipped fraction}\\
&= 1 - \frac{250}{21 \times 402} &&\text{multiply the bottom}\\
&= 1 - \frac{250}{8442} &&\text{cancel 2 top and bottom}\\
&= 1 - \frac{125}{4221} &&\text{write 1 over 4221}\\
&= \frac{4221}{4221} - \frac{125}{4221} &&\text{subtract}\\
&= \frac{4096}{4221} &&\text{now to a decimal}\\
&\approx 0.970
\end{aligned}$$

The residual at week $4$ is exactly $-\frac{83}{42}$; the decimal above is its rounded form.

**Answer:** the line explains about $97.0\%$ of the variation, residuals sum to zero, and the largest miss is under $2$ units either way — consistent with generating noise of size up to $2$.

## Worked example 4: predicting, and where prediction stops
<!-- bite: ad505c76-850e-4fb8-90ec-c830e096050b -->

**What we know:** $\hat{y} = \frac{67}{14} + \frac{64}{21}x$; observed $x$ ran $1$ to $8$. **What we want:** $\hat{y}_{10} = ?$, with its status.

$$\begin{aligned}
\hat{y}_x &= \frac{67}{14} + \frac{64}{21} x &&\text{put x = 10 in}\\
\hat{y}_{10} &= \frac{67}{14} + \frac{64}{21} \times 10 &&\text{multiply the fraction by 10}\\
&= \frac{67}{14} + \frac{640}{21} &&\text{put the first term over 42}\\
&= \frac{201}{42} + \frac{640}{21} &&\text{put the second term over 42}\\
&= \frac{201}{42} + \frac{1280}{42} &&\text{add}\\
&= \frac{1481}{42} &&\text{now to a decimal}\\
&\approx 35.262
\end{aligned}$$

**Answer:** $35.262$ by the formula — and it is extrapolation: weeks $9$ and $10$ have no data, the generating rule was only stated for $1$ to $8$, and on real data nothing vouches that the straight shape extends. Interpolation inside $1$–$8$ is the line's home ground.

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

   $2.3$ — the sums are $\sum x = 15$, $\sum y = 36$, $\sum x^2 = 55$, $\sum xy = 131$, and we want $b = ?$:

   $$\begin{aligned}
   b &= \frac{n \sum xy - (\sum x)(\sum y)}{n \sum x^2 - (\sum x)^2} &&\text{put the sums in}\\
   &= \frac{5 \times 131 - 15 \times 36}{5 \times 55 - 15^2} &&\text{work out 15 squared}\\
   &= \frac{5 \times 131 - 15 \times 36}{5 \times 55 - 225} &&\text{multiply the bottom first product}\\
   &= \frac{5 \times 131 - 15 \times 36}{275 - 225} &&\text{multiply the top first product}\\
   &= \frac{655 - 15 \times 36}{275 - 225} &&\text{multiply the top second product}\\
   &= \frac{655 - 540}{275 - 225} &&\text{subtract the top}\\
   &= \frac{115}{275 - 225} &&\text{subtract the bottom}\\
   &= \frac{115}{50} &&\text{cancel 5 top and bottom}\\
   &= \frac{23}{10} &&\text{now to a decimal}\\
   &= 2.3
   \end{aligned}$$

   </details>

2. <!-- q: exact id="c7088014" answer="0.3" -->
   Same data: $x = 1, 2, 3, 4, 5$ with $y = 3, 4, 8, 9, 12$. What is the intercept $a$?

   <details><summary>Answer</summary>

   $0.3$ — with $\bar{y} = 7.2$ and $\bar{x} = 3$ from question 1's sums, we want $a = ?$:

   $$\begin{aligned}
   a &= \bar{y} - b\bar{x} &&\text{put the values in}\\
   &= 7.2 - 2.3 \times 3 &&\text{multiply}\\
   &= 7.2 - 6.9 &&\text{subtract}\\
   &= 0.3
   \end{aligned}$$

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
<!-- bite: 088bfd27-7f04-4a71-b148-b9009cd2020e -->

The generating rule was stated, the line fitted by closed form (slope $\frac{64}{21}$, intercept $\frac{67}{14}$ against truth $3$ and $5$), residuals summed to zero with explained share $0.970$, predictions computed and their extrapolation flagged, and `lm()` named as fragments over the same arithmetic. Data in, line out, leftovers interrogated — the modelling loop is in hand; the data here was generated teaching data, and the identical steps run on real measurements.

**Next:** [[languages/projects|Projects]] — the languages project shelf, where this subject's bigger build belongs. No R capstone and no R interview bank exist yet, so there is no next R lesson to hand off to: the honest end of this conversion is four lessons, modelled-not-run, awaiting their first LIVE run.

## Related
<!-- bite: 2ece9cef-e88a-4d1f-b239-1047c06b2127 -->
- Previous: [[languages/12-r/08-modelling-real-data-1|08 — Modelling Real Data 1: Generated Data, Least Squares and Residuals]] — Generated data with a stated rule, least squares from the four sums, residuals, and the lm spellings.

- [[languages/12-r/06-probability-ideas-in-r-1|06 — Probability Ideas in R 1: Conditioning, Bayes, Convolution and the Law of Large Numbers]] — the simulation scepticism this fit-checking reuses
- [[languages/12-r/02-vectors-and-data-frames|02 — Vectors and Data Frames]] — the data frames `lm` fits here
- [[languages/projects|Projects]] — the languages project shelf, where a future R capstone would live

## About this lesson
<!-- bite: a27b0510-0130-4b8d-b224-740af212512a -->

- **Not run yet:** no R and no Rscript exist on the authoring machine (one bounded recheck: `which Rscript R` found nothing; `/usr/lib/R` and `/opt/R*` do not exist; nothing was installed or downloaded), so `week_frame`, `model <- lm(y ~ x, ...)` and every plot call above are fragments — what they should return or draw, never recorded R behaviour. The numbers are computed in pure Python in `scripts/diagrams/r_course.py` by closed-form least squares on generated teaching data ($y = 5 + 3x + \text{noise}$, noise $-1, 1, 0, -2, 2, 1, -1, 0$): slope $\frac{64}{21}$, intercept $\frac{67}{14}$, fitted $\frac{47}{6}$ to $\frac{175}{6}$, residuals summing to $0$ with extremes $\mp\frac{83}{42}$, $\sum e^2 = \frac{250}{21}$, $R^2 = \frac{4096}{4221} \approx 0.970$, week-$10$ fitted $\frac{1481}{42}$ — asserted there before drawing, and both pictures are labelled modelled-not-R-plot in title, alt text and caption. The data is generated with a stated rule, not real measurements; the identical steps run on real data, where the residuals are the only check available. A LIVE-style queue entry for this subject puts the first real R run of [[languages/12-r/01-installing-and-setting-up-r|lesson 01]]–[[languages/12-r/08-modelling-real-data-1|lesson 08]] first among its risks: install R, record `Rscript --version`, run everything, then grow the capstone this conversion ends without.
- **Level:** Beginner. Part 2 of 2 on Modelling Real Data, in [[languages/12-r/index|R]]: four worked examples — five points by hand, the eight-week fit, residuals and the explained share, and prediction past the data.
- **Sources:** planned from the GEG 222 outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide.
