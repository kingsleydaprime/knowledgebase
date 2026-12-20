---
id: 3c1ccc67-cae7-4880-9ae4-c5c961558fd1
---

# Control Charts 1: Variables

**Variables control charts watch a measured quality characteristic with two charts together: the $\bar x$ chart for the centre of the process and the R (or s) chart for its spread.**

## Before you start
<!-- bite: cfc69ff9-a17c-4129-93d1-a5d60496d8c9 -->

You should have read [[statistical-quality-control/03-statistical-process-control|03 — Statistical Process Control]] (the Shewhart model, Phase I) and [[statistical-quality-control/03a-patterns-and-run-tests|03a — Patterns and Run Tests]].

After this lesson you will be able to:

1. compute and read $\bar x$ and R charts, and explain why the R chart is read first;
2. derive the factor $A_2$ and use the $\bar x$ chart with known $\sigma$;
3. compute individuals (I) and moving range (MR) charts, and know when to use them;
4. revise trial limits in Phase I.

## What the x-bar and R charts are
<!-- bite: a2c15c94-0a47-4ab5-8e7b-c0bcdc6690df -->

When the quality characteristic is a measurement (a weight, a diameter, a time), what does a chart need to watch? Two things: where the process is centred, and how much it spreads.

Take $m$ samples (subgroups) of $n$ items. For each, find the mean $\bar x$ and the range $R$ (largest minus smallest). Then $\bar{\bar x}$ is the mean of the means and $\bar R$ the mean of the ranges.

| Chart | Centre line | Upper limit | Lower limit |
|---|---|---|---|
| $\bar x$ | $\bar{\bar x}$ | $\bar{\bar x} + A_2\bar R$ | $\bar{\bar x} - A_2\bar R$ |
| R | $\bar R$ | $D_4\bar R$ | $D_3\bar R$ |

## Think of it like this
<!-- bite: 6a9c2bd9-b3d8-4c18-8279-d25546cedfa8 -->

Think of a shooter at a target. Two things can go wrong: the shots can move away from the bullseye together (the centre shifts), or they can scatter wider around it (the spread grows). A coach watches both. The $\bar x$ chart watches where the group of shots lands; the R chart watches how wide the group is.

Where it stops matching: a coach sees every shot, but the charts see only a sample of a few parts at a time.

## The chart factors
<!-- bite: 345856be-c610-4318-99ca-3e12d24cfb78 -->

| $n$ | $A_2$ | $d_2$ | $D_3$ | $D_4$ |
|---|---|---|---|---|
| 2 | 1.880 | 1.128 | 0 | 3.267 |
| 4 | 0.729 | 2.059 | 0 | 2.282 |
| 5 | 0.577 | 2.326 | 0 | 2.114 |
| 6 | 0.483 | 2.534 | 0 | 2.004 |

**Read the R chart first.** The $\bar x$ limits are built from $\bar R$, so if the spread is out of control, the $\bar x$ limits mean nothing.

## Where A2 comes from
<!-- bite: 68512336-a6c9-45d9-b608-0fc2a1e88375 -->

The range estimates $\sigma$: $\hat\sigma = \bar R/d_2$. The $\bar x$ limits are $\bar{\bar x} \pm 3\hat\sigma/\sqrt n = \bar{\bar x} \pm \dfrac{3}{d_2\sqrt n}\bar R$, which is $\bar{\bar x} \pm A_2\bar R$ with $A_2 = 3/(d_2\sqrt n)$. For $n = 4$: $A_2 = 3/(2.059 \times 2) = 0.729$, matching the table. Similarly $D_4 = 1 + 3d_3/d_2$ and $D_3 = \max(0, 1 - 3d_3/d_2)$, where $d_3$ is the standard deviation of the relative range; for $n \le 6$, $D_3 = 0$. The same factors put $\bar x$ and R limits on the chart in worked example 1, pictured below it.

The **s chart** uses sample standard deviations instead of ranges: limits $B_3\bar s$ and $B_4\bar s$, with $\bar{\bar x} \pm A_3\bar s$ for the means. It is better than R for samples larger than about 10.

## Worked example 1: bag weights
<!-- bite: c68f52f1-7569-43e8-b236-06e5223b32ed -->

**Formula.** $\bar x$: $\bar{\bar x} \pm A_2\bar R$. R: $D_3\bar R$ to $D_4\bar R$. For $n = 4$, $A_2 = 0.729$, $D_3 = 0$, $D_4 = 2.282$.

**What we know:** eight samples of four bag weights (g):

| # | Weights | $\bar x$ | $R$ | # | Weights | $\bar x$ | $R$ |
|---|---|---|---|---|---|---|---|
| 1 | 498, 502, 500, 500 | 500.00 | 4 | 5 | 497, 501, 499, 500 | 499.25 | 4 |
| 2 | 499, 504, 501, 501 | 501.25 | 5 | 6 | 498, 503, 500, 501 | 500.50 | 5 |
| 3 | 498, 501, 499, 500 | 499.50 | 3 | 7 | 500, 503, 500, 501 | 501.00 | 3 |
| 4 | 497, 503, 501, 502 | 500.75 | 6 | 8 | 496, 502, 500, 501 | 499.75 | 6 |

**What we want:** both charts' limits, and whether the process is in control.

**Put in the values:** $\bar{\bar x} = 4002/8 = \mathbf{500.25}$ g and $\bar R = 36/8 = \mathbf{4.5}$ g. R chart: UCL $= 2.282 \times 4.5 = \mathbf{10.27}$, LCL $= 0$. All ranges (3 to 6) are inside. $\bar x$ chart: $500.25 \pm 0.729 \times 4.5 = 500.25 \pm 3.28$, so UCL $= \mathbf{503.53}$ and LCL $= \mathbf{496.97}$. All means are inside, with no pattern: **in control**.

## Seeing worked example 1
<!-- bite: 510305e5-a352-43f4-92a9-f2395ef0b08b -->

![Worked example 1: an x-bar chart (top) with centre 500.25 g and limits 496.97 and 503.53 g, and an R chart (bottom) with centre 4.5 g and upper limit 10.27 g. All eight means and ranges are inside their limits.](images/sqc-04-xbar-r.svg)

## Worked example 2: known sigma
<!-- bite: caed5ff0-754c-4b58-b478-9d8656f22477 -->

**Formula.** When $\mu$ and $\sigma$ are known from long experience: $\mu \pm 3\sigma/\sqrt n$.

**What we know:** rods have target $\mu = 12.00$ mm and known $\sigma = 0.06$ mm; samples of $n = 4$ give means 12.02, 11.97, 12.05, 12.10, 11.99. **What we want:** the limits, and whether the process is in control.

**Put in the values:** $\sigma/\sqrt n = 0.06/2 = 0.03$. UCL $= 12.00 + 0.09 = \mathbf{12.09}$, LCL $= \mathbf{11.91}$. Sample 4, at 12.10, is **above** the UCL: out of control. Look for what changed at sample 4.

## Seeing worked example 2
<!-- bite: 268112be-1247-46d8-915d-b28ccd244c94 -->

![Worked example 2: an x-bar chart with centre 12.00 mm and limits 11.91 and 12.09 mm. Sample 4, at 12.10 mm, is above the upper limit.](images/sqc-04-known-sigma.svg)

## Individuals and moving range charts
<!-- bite: 992ce737-d3df-4963-a472-9dd02dada2fa -->

When only **one reading per period** makes sense (daily sales, accounts receivable, a slow chemical batch, a destructive or costly test), plot the individual values. The spread comes from the **moving range** $MR_i = |x_i - x_{i-1}|$, a range of two, so $d_2 = 1.128$:

| Chart | Centre line | Upper limit | Lower limit |
|---|---|---|---|
| I | $\bar x$ | $\bar x + 3\,\overline{MR}/1.128 = \bar x + 2.66\,\overline{MR}$ | $\bar x - 2.66\,\overline{MR}$ |
| MR | $\overline{MR}$ | $3.267\,\overline{MR}$ | 0 |

## Worked example 3: delivery times
<!-- bite: 7f8f6b94-8285-4683-9767-501e7b70d8ca -->

**Formula.** I: $\bar x \pm 3\,\overline{MR}/1.128$. MR: UCL $= 3.267\,\overline{MR}$.

**What we know:** ten daily average delivery times (minutes): 42, 45, 40, 47, 44, 39, 43, 48, 41, 46. **What we want:** the I and MR limits.

**Put in the values:** $\bar x = 435/10 = \mathbf{43.5}$. Moving ranges: 3, 5, 7, 3, 5, 4, 5, 7, 5; $\overline{MR} = 44/9 = \mathbf{4.889}$. $\hat\sigma = 4.889/1.128 = 4.334$. I chart: $43.5 \pm 3 \times 4.334$, so UCL $= \mathbf{56.50}$ and LCL $= \mathbf{30.50}$. MR chart: UCL $= 3.267 \times 4.889 = \mathbf{15.97}$. Every point is inside: **in control**.

## Seeing worked example 3
<!-- bite: 7afc4258-bc32-4341-b926-6d92c804721f -->

![Worked example 3: an individuals chart (top) with centre 43.5 minutes and limits 30.50 and 56.50, and a moving range chart (bottom) with centre 4.89 and upper limit 15.97. All points are inside.](images/sqc-04-imr.svg)

## Worked example 4: revising trial limits
<!-- bite: 9fa91ab9-e36e-491f-8f86-bac3e8a66293 -->

**Formula.** As in example 1, $n = 5$: $A_2 = 0.577$, $D_4 = 2.114$.

**What we know:** six samples of five give means 20.1, 19.9, 20.2, 21.8, 20.0, 19.8 and ranges 1.2, 1.0, 1.5, 1.3, 0.9, 1.1. A wrong setting was found at sample 4. **What we want:** the trial limits, then revised limits.

**Put in the values:** $\bar{\bar x} = 121.8/6 = 20.30$, $\bar R = 7.0/6 = 1.167$. R UCL $= 2.114 \times 1.167 = 2.47$: all ranges inside. $\bar x$: $20.30 \pm 0.577 \times 1.167$, so **19.63 to 20.97**, and sample 4 (21.8) is out. Remove it: $\bar{\bar x} = 100.0/5 = 20.00$, $\bar R = 5.7/5 = 1.14$. Revised: $20.00 \pm 0.658$, so **19.34 to 20.66** (R UCL 2.41). The remaining five are inside; these limits go forward to Phase II.

## Seeing worked example 4
<!-- bite: 4e363e7e-216c-4887-9d23-29b6a3f37c6e -->

![Worked example 4. Top: trial x-bar limits 19.63 and 20.97 with sample 4 at 21.8 above. Bottom: after removing sample 4, revised limits 19.34 and 20.66 with the other five samples inside.](images/sqc-04-phase1.svg)

## Your turn: limits from summaries
<!-- bite: 5556ba7b-2880-484f-9b34-f31d081f5e79 -->

Twenty-five samples of $n = 5$ give $\bar{\bar x} = 80.0$ and $\bar R = 2.5$. Find the $\bar x$ and R chart limits.

<details><summary>Check</summary>

$\bar x$: $80.0 \pm 0.577 \times 2.5 = 80.0 \pm 1.44$, so **78.56 to 81.44**. R: LCL 0, UCL $= 2.114 \times 2.5 = \mathbf{5.29}$.

</details>

## Common pitfalls
<!-- bite: c962b0e5-5999-4545-9f6e-2e80bd252ac2 -->

1. **Using $\sigma/\sqrt n$ and $A_2\bar R$ together.** Use the known-$\sigma$ formula only when $\sigma$ is genuinely known.
2. **Reading the $\bar x$ chart before the R chart.**
3. **Taking $A_2$ for the wrong $n$.** $n$ is the size of each sample, not the number of samples.
4. **Leaving a negative LCL on an R or MR chart.** A range cannot be negative: use 0.
5. **Dividing the I chart's spread by $\sqrt n$.** Individuals are not means; there is no $\sqrt n$.

## Check your understanding
<!-- bite: c20872cf-3945-4013-8f41-85c4471eb80b -->

Try each one before you open the answer.

1. <!-- q: exact id="bab5b846-5da6-4bfc-901c-f39be543d7b8" answer="0.577" sigfigs="3" -->
   Using $A_2 = 3/(d_2\sqrt n)$ with $d_2 = 2.326$, find $A_2$ for $n = 5$.

   <details><summary>Answer</summary>

   $3/(2.326 \times 2.236) = 0.577$.

   </details>

2. <!-- q: mcq id="0a18d829-cfd6-46eb-becc-b63f736bb5fe" -->
   Why is the R chart read before the $\bar x$ chart?

   - [ ] It has more points
   - [x] The $\bar x$ limits are calculated from $\bar R$, so they are only valid if the spread is in control
   - [ ] The R chart has no lower limit
   - [ ] It is a convention with no reason

   <details><summary>Answer</summary>

   An out-of-control spread makes $\bar R$, and so the $\bar x$ limits, meaningless.

   </details>

3. <!-- q: exact id="b67c779e-6a72-40a5-ac79-76c9fdce0245" answer="25.6" sigfigs="3" -->
   A process has $\mu = 25$ and $\sigma = 0.4$; samples are of 4. What is the UCL of the $\bar x$ chart?

   <details><summary>Answer</summary>

   $25 + 3 \times 0.4/2 = 25.6$.

   </details>

4. <!-- q: mcq id="354f53a3-a6f7-4b68-8bd6-c41c94c9ae13" -->
   When are individuals and moving range charts the right choice?

   - [ ] When samples of 5 are cheap
   - [x] When only one reading per period is available, as with daily sales or a costly test
   - [ ] When counting defects
   - [ ] When the data are not numbers

   <details><summary>Answer</summary>

   I-MR charts suit one observation per period.

   </details>

5. <!-- q: open id="57faf757-8d71-4ae6-ada2-404bcc98ff87" -->
   Derive the $\bar x$ chart limits $\bar{\bar x} \pm A_2\bar R$ from the Shewhart model.

   <details><summary>Answer</summary>

   The Shewhart limits for a mean are $\mu \pm 3\sigma/\sqrt n$. Estimate $\mu$ by $\bar{\bar x}$ and $\sigma$ by $\bar R/d_2$, giving $\bar{\bar x} \pm 3\bar R/(d_2\sqrt n)$. Writing $A_2 = 3/(d_2\sqrt n)$ gives $\bar{\bar x} \pm A_2\bar R$.

   </details>

## Before moving on
<!-- bite: dbd859ac-4df0-47b4-9cc3-e288e0074ad5 -->

You can build and read $\bar x$–R, known-$\sigma$ and I-MR charts, and revise trial limits. **Next:** [[statistical-quality-control/05-control-charts-2|05 — Control Charts 2: Attributes]].

## Related
<!-- bite: d16d2671-4353-41b4-a593-6941bd82d1f9 -->

- [[statistical-quality-control/ssg-432-question-bank|SSG 432 question bank]]: the exam's x-bar, R and I-MR questions.
- [[statistical-quality-control/index|Statistical Quality Control]]

## About this lesson
<!-- bite: 541becb3-26b0-4f05-9ccc-5a7cb7e0fc55 -->

**Level:** Intermediate. **Covers:** $\bar x$ and R charts, the factors $A_2$, $D_3$ and $D_4$, the s chart, the known-$\sigma$ chart, individuals and moving range charts, and revising trial limits. **Sources:** the SSG 432 lecture notes on variables charts, D. C. Montgomery's *Introduction to Statistical Quality Control*, and the course's 2021/22 and 2023/24 papers.
