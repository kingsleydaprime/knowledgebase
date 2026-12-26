---
id: 82b00b79-b4d3-469c-b12d-ce8a71b5e1d8
---

# Capstone 3: Fitting and Reporting Logwatch

**Logwatch fits one exact least-squares line to six generated daily counts, checks its residuals, flags its extrapolation, and reports the whole programme.**

## Before you start
<!-- bite: d0de37af-d81d-4706-8e65-a0c227ce2c7c -->

You should be able to state the fixture counts from [[languages/12-r/10-capstone-1-parsing-and-aggregating-logwatch|10 — Capstone 1: Parsing and Aggregating Logwatch]], read a seeded run from [[languages/12-r/11-capstone-2-simulating-the-success-rate|11 — Capstone 2: Simulating the Success Rate]], and compute a least-squares slope from [[languages/12-r/08-modelling-real-data-1|08 — Modelling Real Data 1: Generated Data, Least Squares and Residuals]].

After this lesson you will be able to:

1. State the generating rule for six daily counts and rebuild the counts from it.
2. Compute slope, intercept, fitted values and residuals exactly, with fractions.
3. Verify the fit: residuals summing to zero and the explained share $R^2$.
4. Flag extrapolation, name the `lm()` fragments, and assemble the final logwatch report.

Nothing here was run on the authoring machine: there is no R there (one bounded recheck: `which Rscript R` found nothing; `/usr/lib/R` and `/opt/R*` do not exist; nothing was installed or downloaded), so every R line below is written-not-run. The fit is computed by closed-form least squares in pure Python in `scripts/diagrams/r_course.py`, and the plot is drawn from computed data labelled modelled-not-R-plot.

## What fitting and reporting logwatch is
<!-- bite: 2ec56400-3b3b-4d27-ab2b-178c9335ed54 -->

Counts describe six days; a trend describes change across them. Fitting asks for the straight rule that hugs the daily counts closest under squared residuals, then reporting puts every capstone piece in one place — fixture counts, simulated settling, fitted line, residuals, and the extrapolation flag — each claim carrying exactly the strength its method earned.

## Think of it like this
<!-- bite: 27e49cf5-a5d6-4b2c-9f03-dcbb6be6f859 -->

Think of threading a ruler through six pins on a board, one pin per day, higher pins for busier days. Slide and tilt until the squared gaps to the ruler are as small as possible. Then step back: do the pins stray mostly to one side at one end? That leftover pattern is the board telling you the trend is not straight, whatever the headline number says.

**Where the analogy stops working.** The ruler minimises vertical gaps in the count direction only, which is a modelling choice. And the six pins here were generated from a stated rule, so the fit can be judged against truth; real daily counts arrive with no rule attached and no answer key.

## Where we stopped
<!-- bite: 4e494b64-75af-4401-8d2d-f5b996e583bc -->

Capstone 1 counted the fixture and found a success rate of $\frac{3}{4}$. Capstone 2 simulated that rate and watched it settle near $0.75$. Behind both sits [[languages/12-r/08-modelling-real-data-1|lesson 08]]'s fitted frame. This lesson adds the last piece — six generated daily counts, one exact fit, one honest report putting all three capstone pieces together. The R lines are still fragments; assembling them is the Practice, at the end.

## Terms used in this lesson
<!-- bite: 017c0a43-27d8-4881-a3b3-b6d09c5b8a6e -->

1. **Daily count**: Requests on one day, here generated teaching counts for days $1$ to $6$.
2. **Generating rule**: The stated truth behind the teaching counts: $y = 8 + 3x + \text{noise}$, noise listed by hand.
3. **Fitted value**: The line's prediction at an observed day, $\hat{y} = a + bx$.

## Terms used in this lesson: reading and reporting the fit
<!-- bite: 0102f76d-d74f-47fe-a3a3-ced549a9938b -->

4. **Residual**: Observed minus fitted, $e = y - \hat{y}$, per day. Positive sits above the line.
5. **Explained share**: $R^2$, the share of the counts' variation the line accounts for, computed from squared residuals against total spread.
6. **Report**: The assembled statement of fixture, simulation, fit and limits, with each number at its earned strength and extrapolation flagged.

## Step 1: six daily counts from a stated rule
<!-- bite: 699ffc48-e990-4261-83ac-d4eb4b11f7a5 -->

The rule, with its noise written out:

$$y = 8 + 3x + \text{noise}, \qquad \text{noise} = 1, -2, 1, 0, -1, 2 \text{ for } x = 1, \ldots, 6$$

| Day $x$ | $1$ | $2$ | $3$ | $4$ | $5$ | $6$ |
|---|---|---|---|---|---|---|
| Noise | $1$ | $-2$ | $1$ | $0$ | $-1$ | $2$ |
| Count $y$ | $12$ | $12$ | $18$ | $20$ | $22$ | $28$ |

Each count is one addition: day $3$ gives $8 + 9 + 1 = 18$. Deterministic, no seed — every reader's fit must land on the same coefficients, which is what makes the Practice checkable.

**Done when** you can rebuild the count row from the rule and predict, before computing, that the fitted slope should sit near $3$ and the intercept near $8$.

## Seeing the daily counts and their line
<!-- bite: 4ce07c79-29d4-416d-910d-5153f9580ce2 -->

The six generated counts with the closed-form fitted line, and its dashed extension beyond the data — modelled data, not an R plot:

![Modelled logwatch daily counts with a least-squares line, not an R plot: six generated days with counts 12 12 18 20 22 28, fitted line slope 16 over 5 and intercept 112 over 15 rising from about 10.7 at day 1 to about 26.7 at day 6, with a dashed extension to an open circle at day 9 marked as extrapolation](images/r-logwatch-fit.svg)

## Step 2: the closed forms, then the sums
<!-- bite: f339ef47-db70-4438-ba74-4821bfff59f1 -->

For one predictor, least squares is two closed forms in the sums $\sum x$, $\sum y$, $\sum x^2$ and $\sum xy$. The slope:

$$b = \frac{n \sum xy - (\sum x)(\sum y)}{n \sum x^2 - (\sum x)^2}$$

The intercept then follows from the means, $a = \bar{y} - b\bar{x}$, with $\bar{x} = \frac{\sum x}{n}$ and $\bar{y} = \frac{\sum y}{n}$. Worked build 1 computes the four sums for the daily counts, operation by operation.

**Done when** you can name the four sums and say which coefficient each formula produces.

## Step 3: the fit, against its generating truth
<!-- bite: fcb01def-ef11-43f2-ad07-311ef114d1b1 -->

The closed form on Step 1's counts gives slope $b = \frac{16}{5}$ — that is $3.2$ as a decimal — and intercept $a = \frac{112}{15}$, about $7.467$ as a decimal. Against the generating truth — slope $3$, intercept $8$ — the noise nudged the slope up by $0.2$ and the intercept down by about $0.533$. Neither is a miscalculation: least squares minimises squared residuals on the data given, noise included, and the model asserts these fractions exactly.

Fitted values span $\hat{y}_1 = \frac{32}{3} \approx 10.667$ at day $1$ to $\hat{y}_6 = \frac{80}{3} \approx 26.667$ at day $6$.

**Done when** you can state both coefficients and how far each sits from its generating-rule value.

## Worked build 1: the four sums, operation by operation
<!-- bite: 96dbe5a3-cd5b-4dfc-ac5e-fc87822f9981 -->

**What we know:** $n = 6$, counts as in Step 1. **What we want:** $\sum x = ?$, $\sum y = ?$, $\sum x^2 = ?$ and $\sum xy = ?$.

$$\begin{aligned}
\sum x &= 1 + 2 + 3 + 4 + 5 + 6 = 21 &&\text{add the days}\\
\sum y &= 12 + 12 + 18 + 20 + 22 + 28 = 112 &&\text{add the counts}\\
\sum x^2 &= 1 + 4 + 9 + 16 + 25 + 36 = 91 &&\text{square each day, then add}\\
\sum xy &= 12 + 24 + 54 + 80 + 110 + 168 = 448
\end{aligned}$$

The cross-products in the last line, term by term: $1 \times 12$, $2 \times 12$, $3 \times 18$, $4 \times 20$, $5 \times 22$, $6 \times 28$ — each day paired with its count before adding.

## Worked build 1 continued: slope and intercept
<!-- bite: 0c9478e6-f4c8-4a9d-9e6f-2c35d6f24616 -->

The slope and intercept from those four sums, one operation per line. We want $b = ?$ and $a = ?$:

$$\begin{aligned}
b &= \frac{n \sum xy - (\sum x)(\sum y)}{n \sum x^2 - (\sum x)^2} &&\text{put the sums in}\\
&= \frac{6 \times 448 - 21 \times 112}{6 \times 91 - 21^2} &&\text{work out 21 squared}\\
&= \frac{6 \times 448 - 21 \times 112}{6 \times 91 - 441} &&\text{multiply the bottom first product}\\
&= \frac{6 \times 448 - 21 \times 112}{546 - 441} &&\text{multiply the top first product}\\
&= \frac{2688 - 21 \times 112}{546 - 441} &&\text{multiply the top second product}\\
&= \frac{2688 - 2352}{546 - 441} &&\text{subtract the top}\\
&= \frac{336}{546 - 441} &&\text{subtract the bottom}\\
&= \frac{336}{105} &&\text{cancel 21 top and bottom}\\
&= \frac{16}{5} &&\text{now the means}\\
\bar{x} &= \frac{\sum x}{n} &&\text{put the sums in}\\
&= \frac{21}{6} &&\text{cancel 3 top and bottom}\\
&= \frac{7}{2} &&\text{now the other mean}\\
\bar{y} &= \frac{\sum y}{n} &&\text{put the sums in}\\
&= \frac{112}{6} &&\text{cancel 2 top and bottom}\\
&= \frac{56}{3} &&\text{now the intercept}\\
a &= \bar{y} - b\bar{x} &&\text{put the values in}\\
&= \frac{56}{3} - \frac{16}{5} \times \frac{7}{2} &&\text{multiply the top}\\
&= \frac{56}{3} - \frac{112}{5 \times 2} &&\text{multiply the bottom}\\
&= \frac{56}{3} - \frac{112}{10} &&\text{cancel 2 in the second fraction}\\
&= \frac{56}{3} - \frac{56}{5} &&\text{put over a common denominator}\\
&= \frac{280}{15} - \frac{168}{15} &&\text{subtract}\\
&= \frac{112}{15} &&\text{now to a decimal}\\
&\approx 7.467
\end{aligned}$$

**Answer:** slope $\frac{16}{5}$, intercept $\frac{112}{15}$ — Step 3's table, with no step hidden. A machine's `lm()` on the same frame should return these to rounding.

## Worked build 2: residuals, their sum, and the explained share
<!-- bite: 526c29bb-a6ee-47b1-85de-c479be242955 -->

Residual per day, observed minus fitted, exactly as the model computes them: day $1$ residual $\frac{4}{3} \approx 1.333$, day $2$ residual $-\frac{28}{15} \approx -1.867$, day $3$ residual $\frac{14}{15} \approx 0.933$, day $4$ residual $-\frac{4}{15} \approx -0.267$, day $5$ residual $-\frac{22}{15} \approx -1.467$, day $6$ residual $\frac{4}{3} \approx 1.333$.

Their sum is $0$, exactly, as least squares guarantees with an intercept fitted. Squared residuals sum to $\sum e^2 = \frac{152}{15}$, and total spread — the squared distance of every count from the mean count — is $\sum (y - \bar{y})^2 = \frac{568}{3}$. So the explained share is $R^2 = 1 - \frac{\sum e^2}{\text{total spread}}$. We want $R^2 = ?$:

$$\begin{aligned}
R^2 &= 1 - \frac{\sum e^2}{\sum (y - \bar{y})^2} &&\text{put the sums in}\\
&= 1 - \frac{152/15}{568/3} &&\text{multiply by the flipped fraction}\\
&= 1 - \frac{152 \times 3}{15 \times 568} &&\text{multiply the tops}\\
&= 1 - \frac{456}{15 \times 568} &&\text{multiply the bottoms}\\
&= 1 - \frac{456}{8520} &&\text{cancel 24 top and bottom}\\
&= 1 - \frac{19}{355} &&\text{write 1 over 355}\\
&= \frac{355}{355} - \frac{19}{355} &&\text{subtract}\\
&= \frac{336}{355} &&\text{now to a decimal}\\
&\approx 0.946
\end{aligned}$$

Signs run positive, negative, positive, negative, negative, positive — no long same-sign block, so no obvious curve is being missed in six points.

**Done when** you can compute the day-$2$ residual ($12 - \frac{208}{15} = -\frac{28}{15}$) and state why residual sum zero is a check, not a coincidence.

## Worked build 3: predicting day 9, flagged
<!-- bite: 925c56ac-df27-4bbc-a4cf-4bbf57ab87f2 -->

**What we know:** $\hat{y} = \frac{112}{15} + \frac{16}{5}x$; observed days ran $1$ to $6$. **What we want:** $\hat{y}$ at day $9$, with its status.

Day $9$ fitted, one operation at a time:

$$\begin{aligned}
\hat{y}_x &= \frac{112}{15} + \frac{16}{5} x &&\text{put x = 9 in}\\
\hat{y}_9 &= \frac{112}{15} + \frac{16}{5} \times 9 &&\text{multiply the fraction by 9}\\
&= \frac{112}{15} + \frac{144}{5} &&\text{put over a common denominator}\\
&= \frac{112}{15} + \frac{432}{15} &&\text{add}\\
&= \frac{544}{15} &&\text{now to a decimal}\\
&\approx 36.267
\end{aligned}$$

Day $7$ would be $\frac{448}{15}$, about $29.867$ — already extrapolation.

**Answer:** $36.267$ by the formula, flagged extrapolation: days $7$ to $9$ have no counts behind them, the generating rule was stated only for days $1$ to $6$, and the picture draws the extension dashed with an open circle for exactly this reason.

## The R in this lesson
<!-- bite: 8f15b874-2baa-49a8-a1f1-260fb5122e0d -->

1. **Frame**: `day_frame <- data.frame(x = 1:6, y = c(12, 12, 18, 20, 22, 28))` — fragment from [[languages/12-r/02-vectors-and-data-frames|lesson 02]]'s shapes.
2. **Fit**: `model <- lm(y ~ x, data = day_frame)` — fragment; should return intercept $\frac{112}{15}$ and slope $\frac{16}{5}$ on this data.
3. **Interrogate**: `summary(model)` — fragment; the place fitted values, residuals and explained share are reported in a real session.
4. **Draw**: `plot(y ~ x, data = day_frame)` with `abline(model)` — fragments; the picture above is drawn from computed values and labelled modelled-not-R-plot.

## Common pitfalls and traps: fitting
<!-- bite: 1477e31a-b59c-4200-ac9e-38a0677ac4c9 -->

1. **Believing the headline share.** $R^2 \approx 0.946$ looks decisive, but six points and a high share can still hide pattern. The residual list is the check, not the headline.
2. **Extrapolating silently.** Day $9$'s $36.267$ is arithmetic, not evidence. Outside days $1$ to $6$ the line is a hope drawn dashed.
3. **Reading the intercept as a measurement.** $a = \frac{112}{15}$ is the fit at day $0$; day $0$ was never observed.
4. **Expecting exact machine digits.** A real `lm()` should match slope $3.2$ and intercept $\frac{112}{15}$ to rounding, not necessarily to the last printed digit.

## Common pitfalls and traps: reporting
<!-- bite: f4ae7407-80f9-40d8-9e01-09fc12d21f69 -->

5. **Reporting modelled numbers as R output.** Every R spelling here is a fragment. The report says "should return", because no R ran on the authoring machine.
6. **Letting the simulation upgrade the fixture.** The settling near $0.75$ assumes the fixture rate and independence. The report keeps assumptions beside the numbers they bought.
7. **Dropping the flags in summary.** A report that keeps $R^2$ but loses the day-$9$ extrapolation flag has kept the flattering number and discarded the honest one.

## Check your understanding
<!-- bite: 59b2b116-bdab-4239-a6a7-84ca517c9542 -->

Try each one before you open the answer.

1. <!-- q: mcq id="4a86597d" -->
   Least squares chooses the line that minimises what?

   - [x] The sum of squared residuals $\sum e^2$
   - [ ] The number of days above the line
   - [ ] The distance from day $1$ to the line

   <details><summary>Answer</summary>

   $\sum e^2$. Squaring is what makes the closed form Worked build 1 uses possible.

   </details>

2. <!-- q: exact id="563d4002" answer="3.2" -->
   On the six daily counts $12, 12, 18, 20, 22, 28$ for days $1$ to $6$, what is the least-squares slope?

   <details><summary>Answer</summary>

   $3.2$ — $\frac{336}{105} = \frac{16}{5}$, from sums $\sum x = 21$, $\sum y = 112$, $\sum x^2 = 91$, $\sum xy = 448$.

   </details>

3. <!-- q: gap id="cdeb3299" answers="extrapolation" -->
   Predicting at a day outside the observed range is called ___.

   <details><summary>Answer</summary>

   Extrapolation. Day $9$'s $36.267$ carries that flag: arithmetic beyond the data's evidence.

   </details>

4. <!-- q: mcq id="d5b15bad" -->
   The day-$9$ fitted value $\frac{544}{15}$ is best described as…

   - [ ] A measurement, one step past day $6$
   - [x] Extrapolation: computed by the formula, vouched by no data
   - [ ] A residual, since it exceeds day $6$

   <details><summary>Answer</summary>

   Extrapolation. Observed days ran $1$ to $6$; the line computes beyond them without evidence.

   </details>

5. <!-- q: open id="ced43058" -->
   Why check that residuals sum to zero, and read their signs, before reporting $R^2 \approx 0.946$?

   <details><summary>Answer</summary>

   Model answer: summing to zero is least squares' own guarantee with an intercept fitted, so a non-zero sum exposes an arithmetic slip. The signs expose shape: long same-sign runs mean the straight line missed systematic pattern, which a headline share alone would hide.

   </details>

6. <!-- q: exact id="fa7b7776" answer="36.267" sigfigs="3" -->
   With $\hat{y} = \frac{112}{15} + \frac{16}{5}x$, what is the fitted value at day $9$?

   <details><summary>Answer</summary>

   $36.267$ — $\frac{544}{15}$. It is also extrapolation, days observed being $1$ to $6$ only.

   </details>

## Check your understanding: worked problems
<!-- bite: b948e5f5-1448-4cd6-bc1a-24e49055613a -->

1. <!-- q: exact id="06fb6fb8" answer="3" -->
   Sums from a fresh fit: $n = 5$, $\sum x = 15$, $\sum y = 40$, $\sum x^2 = 55$, $\sum xy = 150$. What is the slope $b$?

   <details><summary>Answer</summary>

   $3$ — we want $b = ?$:

   $$\begin{aligned}
   b &= \frac{n \sum xy - (\sum x)(\sum y)}{n \sum x^2 - (\sum x)^2} &&\text{put the sums in}\\
   &= \frac{5 \times 150 - 15 \times 40}{5 \times 55 - 15^2} &&\text{work out 15 squared}\\
   &= \frac{5 \times 150 - 15 \times 40}{5 \times 55 - 225} &&\text{multiply the bottom first product}\\
   &= \frac{5 \times 150 - 15 \times 40}{275 - 225} &&\text{multiply the top first product}\\
   &= \frac{750 - 15 \times 40}{275 - 225} &&\text{multiply the top second product}\\
   &= \frac{750 - 600}{275 - 225} &&\text{subtract the top}\\
   &= \frac{150}{275 - 225} &&\text{subtract the bottom}\\
   &= \frac{150}{50} &&\text{divide}\\
   &= 3
   \end{aligned}$$

   </details>

2. <!-- q: exact id="7be45c1e" answer="-1" -->
   Same sums: $n = 5$, $\sum x = 15$, $\sum y = 40$, slope $b = 3$. What is the intercept $a$?

   <details><summary>Answer</summary>

   $-1$ — with $\bar{y} = 8$ and $\bar{x} = 3$ from the sums $40/5$ and $15/5$, we want $a = ?$:

   $$\begin{aligned}
   a &= \bar{y} - b\bar{x} &&\text{put the values in}\\
   &= 8 - 3 \times 3 &&\text{multiply}\\
   &= 8 - 9 &&\text{subtract}\\
   &= -1
   \end{aligned}$$

   </details>

3. <!-- q: exact id="952cc004" answer="20.266667" sigfigs="3" -->
   Line $\hat{y} = \frac{112}{15} + \frac{16}{5}x$: what is the fitted value at $x = 4$?

   <details><summary>Answer</summary>

   $20.267$ — $\frac{304}{15}$. Against day $4$'s observed count $20$ in the lesson data, that gives the next question's residual.

   </details>

4. <!-- q: exact id="237989d3" answer="-0.266667" sigfigs="3" -->
   Day $4$: observed count $20$, fitted value $\frac{304}{15}$. What is the residual?

   <details><summary>Answer</summary>

   $-0.267$ — $20 - \frac{304}{15} = -\frac{4}{15} \approx -0.267$.

   </details>

## Practice — independent task
<!-- bite: 93194a21-a1b0-4e1f-b8c4-f63664f8cc1e -->

Assemble the whole logwatch-r report yourself. The spec is the three capstone lessons, in order; the filling is yours:

1. Fixture section: the $24$ parsed rows summarised by host, path, status and class, with success $\frac{18}{24} = \frac{3}{4}$ and each grouping summing to $24$.
2. Simulation section: seed $4242$, $p = 0.75$, $20000$ draws, the checkpoint table, and one paragraph separating theorem from this seed. State the independence assumption beside the numbers.
3. Fit section: the six daily counts from their generating rule, sums, coefficients, residuals summing to zero, explained share $\frac{336}{355}$, and day $9$ flagged as extrapolation.

**Done when** the report lands on every asserted number from the three lessons, carries the modelled-not-run labelling beside every R fragment, and flags day $9$ — with no claim that R produced any of it.

## Tradeoffs, limits and extensions
<!-- bite: 50d81c01-54a5-4f2b-9924-7b135f167efa -->

One predictor, six points, squared loss: the closed form's transparency is the point, and so is its smallness. The costs travel with it — squared loss chases big misses, six points cannot vouch for a curve, and extrapolation borrows trust the data never lent. Extensions beyond this capstone — dependence-aware traffic models, more predictors, longer daily series — start from a report whose numbers and flags can each be traced to a stated method.

## Before moving on
<!-- bite: e96853da-8cb8-4385-a139-699d3e5860c5 -->

Six generated counts fitted exactly: slope $\frac{16}{5}$, intercept $\frac{112}{15}$, residuals summing to zero, explained share $\frac{336}{355} \approx 0.946$, day $9$ at $\frac{544}{15}$ flagged extrapolation. Counts, simulation and fit now sit in one programme whose every number is modelled, asserted and labelled — awaiting its first real R run to turn fragments into observed behaviour.

**Next:** [[languages/12-r/interview/index|R Interview Prep]] — the question bank that probes exactly these moves, followed by [[languages/projects|Projects]], the languages project shelf where a larger R build belongs.

## Related
<!-- bite: 44529e2a-f8da-43a2-af4c-c526d8df282d -->

- [[languages/12-r/08-modelling-real-data-1|08 — Modelling Real Data 1: Generated Data, Least Squares and Residuals]] — the fitting loop this capstone completes
- [[languages/12-r/interview/index|R Interview Prep]] — defend every number in this report out loud
- [[languages/projects|Projects]] — the languages project shelf

## About this lesson
<!-- bite: 7e549a82-a720-4d5c-9dc5-498136895205 -->

- **Not run yet:** no R and no Rscript exist on the authoring machine (one bounded recheck: `which Rscript R` found nothing; `/usr/lib/R` and `/opt/R*` do not exist; nothing was installed or downloaded), so `day_frame`, `model <- lm(y ~ x, ...)` and every plot call above are fragments — what they should return or draw, never recorded R behaviour. The numbers are computed in pure Python in `scripts/diagrams/r_course.py` on generated teaching data ($y = 8 + 3x + \text{noise}$, noise $1, -2, 1, 0, -1, 2$): slope $\frac{16}{5}$, intercept $\frac{112}{15}$, fitted $\frac{32}{3}$ to $\frac{80}{3}$, residuals summing to $0$, $\sum e^2 = \frac{152}{15}$, $R^2 = \frac{336}{355} \approx 0.946$, day-$9$ fitted $\frac{544}{15}$ flagged extrapolation — asserted there before drawing, and the picture is labelled modelled-not-R-plot in title, text and caption. Extraction in this subject means the lesson fences' modelled traces re-verified by re-running the script models, exactly as stated here: no R extraction run is claimed without an interpreter. A LIVE-style queue entry puts the first real R run of [[languages/12-r/01-installing-and-setting-up-r|lesson 01]]–[[languages/12-r/12-capstone-3-fitting-and-reporting-logwatch|lesson 12]] first among its risks: install R, record `Rscript --version`, run everything, and confirm `lm()` returns these coefficients to rounding.
- **Level:** Beginner. Capstone lesson 3 of 3 in [[languages/12-r/index|R]]: fitting the daily counts and reporting the assembled programme.
- **Sources:** planned from the GEG 222 outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide.
