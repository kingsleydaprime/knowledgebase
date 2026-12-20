---
id: a9a99d7e-6be7-4331-b46a-0dce157faef8
---

# Patterns and Run Tests

**A process can have every point inside its control limits and still not be random; run rules and run tests catch the patterns, such as trends, runs and cycles, that point to special causes.**

## Before you start
<!-- bite: 1a5527e2-394a-4e2c-9c88-2f7ea1235d6b -->

You should have read [[statistical-quality-control/03-statistical-process-control|03 — Statistical Process Control]].

After this lesson you will be able to:

1. name the common non-random patterns and a likely cause of each;
2. apply the Western Electric run rules;
3. carry out the median (above-and-below) run test and the up-and-down run test, and judge randomness with $z$.

## What run rules are for
<!-- bite: f65739db-f605-4e75-8251-8c84f9c19d14 -->

Every point is inside the limits. Is the process then in control?

The limits test one point at a time. A random process also has a random **sequence**: about as many points above the centre line as below, no long runs, no steady trends. So "all points inside the limits" is **necessary but not sufficient** for control. So if every point on an R chart is inside its limits, you still cannot call the process random: the pattern must be checked as well, and both the $\bar x$ and R charts must be in control.

## Think of it like this
<!-- bite: 406851a0-372b-4f25-b83b-8d4672d851ae -->

Think of tossing a coin twenty times. Heads and tails each come up about ten times, but if the first ten were all heads and the last ten all tails, you would suspect the coin, or the person tossing it. The totals look fair; the order does not. Run tests check the order of the points on a chart the same way.

Where it stops matching: a coin has no reason to drift, but a machine does (a tool wears, the room warms up), which is why trends are the commonest pattern on real charts.

## The patterns
<!-- bite: c0d5ac8e-0857-41ac-9e71-2ba5415da4ee -->

1. **Trend:** a steady rise or fall, such as six points in a row increasing. Cause: tool wear, drift, operator fatigue.
2. **Sudden shift:** a jump to a new level. Cause: new material, a new operator, a changed setting.
3. **Cycles:** a repeating wave. Cause: shift changes, temperature, rotation of operators or machines.
4. **Runs:** many points in a row on one side of the centre line. Cause: a small sustained shift.
5. **Hugging (stratification):** points crowded near the centre line. Cause: mixed data from different sources in each sample, or wrongly calculated limits.
6. **Erratic fluctuation, freaks and mixtures:** points near both limits, or jumping up and down. Cause: over-adjustment, mixed materials, two processes plotted together.

## Seeing the patterns
<!-- bite: 8a2f9920-5149-429b-b297-7259f25e3032 -->

![Six small charts, each inside its limits: a trend rising across the chart; a sudden shift up halfway; a regular cycle; four points below then eight in a row above the centre line; points hugging the centre line; and points jumping between near the two limits in turn.](images/sqc-03a-patterns.svg)

## The run rules
<!-- bite: 043e32d4-e386-4de4-84c8-4efb91643424 -->

First split each side of the centre line into three bands, one standard error wide: **zone C** next to the centre line (within 1$\sigma$), **zone B** from 1$\sigma$ to 2$\sigma$, and **zone A** from 2$\sigma$ to 3$\sigma$, just inside the limit.

The **Western Electric rules** signal a special cause when any of these happens:

1. **one point** beyond 3$\sigma$ (outside the limits);
2. **two of three** consecutive points beyond 2$\sigma$ on the same side (in zone A or beyond);
3. **four of five** consecutive points beyond 1$\sigma$ on the same side (in zone B or beyond);
4. **eight points in a row** on the same side of the centre line.

Many firms add **six points in a row** steadily rising or falling (a trend). Each extra rule catches smaller shifts sooner but adds false alarms, so use only a few.

## Worked example 1: the median run test
<!-- bite: 952b32ed-795a-4d42-a6c0-3ec9f18cdfaf -->

**Formula.** Mark each point A (above the median) or B (below); count the runs $r$. For $N$ points, $E(r) = N/2 + 1$ and $\sigma_r = \sqrt{(N-1)/4}$; $z = (r - E(r))/\sigma_r$. If $|z|$ exceeds the critical value (2 here), the sequence is not random.

**What we know:** 20 sample means: 50.4, 49.1, 51.2, 50.8, 48.7, 49.5, 52.0, 50.9, 51.4, 49.8, 48.9, 49.2, 50.6, 51.8, 49.4, 50.2, 51.1, 48.8, 49.6, 50.7. Their median is 50.3. **What we want:** whether the means are random about the median.

**Put in the values:** the sequence is A B A A B B A A A B B B A A B B A B B A, which has $r = \mathbf{11}$ runs. $E(r) = 20/2 + 1 = 11$ and $\sigma_r = \sqrt{19/4} = 2.18$, so $z = (11 - 11)/2.18 = \mathbf{0}$. No evidence of non-randomness.

## Worked example 2: the up-and-down run test
<!-- bite: aa6f783b-bc51-4c63-a788-e8798c55b1c5 -->

**Formula.** Mark each step U (up) or D (down) and count the runs $r$. For $N$ points, $E(r) = (2N - 1)/3$ and $\sigma_r = \sqrt{(16N - 29)/90}$.

**What we know:** the same 20 means. **What we want:** whether the ups and downs are random.

**Put in the values:** the 19 steps are D U D D U U D U D D U U U D U U D U U, which has $r = \mathbf{12}$ runs. $E(r) = 39/3 = 13$ and $\sigma_r = \sqrt{291/90} = 1.80$, so $z = (12 - 13)/1.80 = \mathbf{-0.56}$. $|z| < 2$: random. **Too few** up-and-down runs means a trend; **too many** means oscillation (over-adjustment).

## Seeing worked examples 1 and 2
<!-- bite: 27c13a09-92b6-413a-be33-26b8fc8385a4 -->

![Worked examples 1 and 2: the twenty means plotted about the median line at 50.3, each marked A or B above it, with the U and D steps marked between them. There are 11 above-and-below runs (11 expected) and 12 up-and-down runs (13 expected).](images/sqc-03a-runs.svg)

## Worked example 3: two of three beyond two sigma
<!-- bite: 16d7f8c7-bd13-4a16-974b-3c9ea34afcbd -->

**Formula.** Rule 2: two of three consecutive points beyond 2$\sigma$ on the same side.

**What we know:** seven points, in standard errors from the centre line: 0.3, −0.5, 1.2, 2.3, 1.1, 2.4, 0.4. **What we want:** whether any run rule signals.

**Put in the values:** no point is beyond 3, so rule 1 is quiet. Points 4 (2.3) and 6 (2.4) are both above +2, and they lie in the three points 4, 5, 6. Rule 2 **signals at point 6**, though every point is inside the limits.

## Worked example 4: a run of eight
<!-- bite: 9a21c0f6-4573-43f0-ad68-c9aa2b79745d -->

**Formula.** Rule 4: eight points in a row on the same side of the centre line.

**What we know:** ten points: −0.8, −0.3, 0.2, 0.6, 0.4, 1.1, 0.3, 0.9, 0.5, 0.7. **What we want:** whether any run rule signals.

**Put in the values:** points 3 to 10 are all above zero: eight in a row. Rule 4 **signals at point 10**. None is beyond 2, so rules 1 to 3 miss it. A run like this means a small, sustained upward shift.

## Seeing worked examples 3 and 4
<!-- bite: 35f4c5f8-ba30-4fe4-84dd-4fa9189f565b -->

![Worked examples 3 and 4. Left: points 4 and 6 are beyond plus 2 sigma, so rule 2 signals at point 6. Right: points 3 to 10 all lie above the centre line, so rule 4 signals at point 10.](images/sqc-03a-rules.svg)

## Your turn: too few ups and downs
<!-- bite: f999e6da-db06-43ef-93a2-64d49b588cfb -->

Twenty points give only $r = 6$ up-and-down runs. Using $z = 2$, are they random?

<details><summary>Check</summary>

$E(r) = 13$, $\sigma_r = 1.80$, so $z = (6 - 13)/1.80 = \mathbf{-3.89}$. $|z| > 2$: not random. Too few runs means long climbs and falls: a trend.

</details>

## Common pitfalls
<!-- bite: 24647cfb-c9c0-4e96-8cba-1a745d2b01fa -->

1. **Counting points instead of runs.** A run is an unbroken string of the same letter.
2. **Using the wrong formula for the test.** Above-and-below uses $N/2 + 1$; up-and-down uses $(2N - 1)/3$.
3. **Counting up-and-down steps from $N$ points as $N$.** There are $N - 1$ steps.
4. **Ignoring patterns because no point is outside the limits.** That is the whole point of the run rules.

## Check your understanding
<!-- bite: 1cc1ad55-d0ee-4e2c-b925-fa73155b1551 -->

Try each one before you open the answer.

1. <!-- q: mcq id="cb926342-e30c-47ff-9b98-4472b0ce3644" -->
   Points steadily rise over a shift as a cutting tool wears. Which pattern is this?

   - [x] A trend
   - [ ] Hugging
   - [ ] Cycles
   - [ ] Erratic fluctuation

   <details><summary>Answer</summary>

   A steady rise is a trend.

   </details>

2. <!-- q: exact id="ab94c67a-b0d7-41b1-8b7f-d0e8ca63c07f" answer="16" sigfigs="2" -->
   What is the expected number of above-and-below runs for 30 points?

   <details><summary>Answer</summary>

   $30/2 + 1 = 16$.

   </details>

3. <!-- q: mcq id="07a4961a-8d76-4878-9c3a-47f4fca5c730" -->
   Points cluster tightly around the centre line, far from both limits. What is a likely cause?

   - [ ] Tool wear
   - [x] Each sample mixes data from different sources, or the limits were calculated wrongly
   - [ ] Over-adjustment by the operator
   - [ ] A sudden change of material

   <details><summary>Answer</summary>

   Hugging (stratification) comes from mixed subgroups or wrong limits.

   </details>

4. <!-- q: mcq id="ac4ecb03-2b29-4c36-9807-e45854d23fe3" -->
   An up-and-down run test gives $z = 2.78$. What does it mean?

   - [ ] Too few runs: a trend
   - [x] Too many runs: the points oscillate, so special causes are present
   - [ ] The process is random
   - [ ] The test cannot be used

   <details><summary>Answer</summary>

   A large positive $z$ means more alternation than chance gives: oscillation.

   </details>

5. <!-- q: open id="1ca3022c-e41a-49fd-a098-daa3d29c7937" -->
   All the points on an R chart fall within its limits. Is that enough to say the process is random? Explain.

   <details><summary>Answer</summary>

   No. It is necessary but not sufficient. Non-random patterns inside the limits (runs, trends, cycles, hugging) still show special causes; run rules or run tests must be applied, and the $\bar x$ chart must be in control too.

   </details>

## Before moving on
<!-- bite: 3feddde1-4421-4021-b96e-d07016f5af6d -->

You can name the patterns, apply the run rules, and carry out both run tests. **Next:** [[statistical-quality-control/04-control-charts-1|04 — Control Charts 1: Variables]].

## Related
<!-- bite: 92940a75-66ef-4aba-9232-c463e7ea5328 -->

- [[statistical-quality-control/ssg-432-question-bank|SSG 432 question bank]]: the 2021/22 run-test question.
- [[statistical-quality-control/index|Statistical Quality Control]]

## About this lesson
<!-- bite: 54db8c15-a71d-4b94-967b-4fc03d055629 -->

**Level:** Intermediate. **Covers:** non-random patterns, the Western Electric run rules, and the median and up-and-down run tests. **Sources:** the SSG 432 lecture notes on patterns, D. C. Montgomery's *Introduction to Statistical Quality Control*, and the course's 2021/22 paper (Question 3).
