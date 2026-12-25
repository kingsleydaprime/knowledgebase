---
id: 9d88d5ee-dc5b-4af2-9a32-fb06be767d8c
---

# Testing Random Numbers 1: Hypothesis Tests and the Kolmogorov-Smirnov Test

**Testing random numbers means assuming a generator's numbers are good, then checking whether the data gives strong evidence against that.**

## Before you start
<!-- bite: 15479677-3f07-4a7e-bf63-cc70a9bcdfc4 -->

You should have read [[systems-simulation/20-random-numbers-3|20 — Random Numbers 3]].

After this lesson you will be able to:

1. set up the hypotheses for a uniformity test, and say what rejecting and not rejecting mean;
2. carry out the Kolmogorov-Smirnov test by hand;
3. read the test on a graph of the empirical and uniform cdfs.

## What testing random numbers means
<!-- bite: 88262fd2-d0af-4b52-9ae0-44ba85aa8a42 -->

[[systems-simulation/20-random-numbers-3|Lesson 20]] chose constants for a long period. But how do you know the numbers are not lying? A generator can look fine and still be biased.

The tests fall into two groups, one for each property from [[systems-simulation/18-random-numbers-1|lesson 18]]: **uniformity** tests and **independence** tests. This lesson sets up the method and does the first uniformity test, Kolmogorov-Smirnov. [[systems-simulation/22-testing-random-numbers-2|Lesson 22]] does chi-square for uniformity and autocorrelation for independence.

## Think of it like this
<!-- bite: 1e6ff521-8cc1-489c-8483-2483407ee2ba -->

Think of a scales inspector at a market. She does not prove every scale in the market is honest; she puts a known weight on one scale and checks whether the reading is close enough that an honest scale would plausibly give it. Amusingly off readings raise the alarm, and she knows an honest scale will occasionally look a little off by chance.

Testing random numbers is that inspection. You assume the generator is uniform, then ask whether its numbers stray from uniform further than honest numbers plausibly would. **Where the analogy stops working.** A failed scale is simply fixed or seized, while a generator that fails once in twenty tests at the $5\%$ level may be perfectly honest — the test's own false‑alarm rate. [[systems-simulation/22-testing-random-numbers-2|Lesson 22]] closes with exactly that trap.

## Terms used in testing random numbers
<!-- bite: 5abfd83a-18c5-417a-8d45-1455b18986fe -->

1. **Null hypothesis $H_0$:** This is the assumption being tested, here that the numbers are uniform on $[0, 1]$.
2. **Alternative $H_1$:** This is the opposite claim, here that the numbers are not uniform.
3. **Test statistic:** This is a number computed from the sample that measures the evidence against $H_0$, such as $D$ in the KS test.
4. **Critical value:** This is the threshold the statistic is compared with at your chosen significance level.

## Terms used in testing random numbers: errors
<!-- bite: 7fe90631-8048-4211-8615-330dabe596bd -->

5. **Significance level $\alpha$:** This is the false‑alarm rate you accept, often $0.05$, the probability of rejecting a good generator by luck.
6. **Type I error:** This is rejecting $H_0$ when it is true, which $\alpha$ controls.
7. **Empirical cdf:** This is the fraction of the sample at or below each value, the staircase the KS test compares with the line $F(x) = x$.

## The hypothesis set-up
<!-- bite: 1e55288e-9cf1-47f6-b925-eca0a7d60060 -->

Every test follows the same steps:

1. State a **null hypothesis H0** and an **alternative H1**.
2. Compute a test statistic from the numbers.
3. Compare it with a **critical value** for your chosen **significance level α**, often 0.05.

For uniformity: **H0: R ~ U[0, 1]** (the numbers are uniform), **H1: they are not**.

What the answer means:

1. **Reject H0:** there is strong evidence the numbers aren't uniform.
2. **Fail to reject H0:** no evidence of non-uniformity was found. This does *not* prove the numbers are perfect; it only means this test didn't catch a problem.

α is the probability of rejecting a good generator by bad luck, called a **Type I error**. At α = 0.05 it happens 5% of the time.

## The Kolmogorov-Smirnov test
<!-- bite: 7789d917-67ec-4081-bb6e-60daa7a857e5 -->

The **Kolmogorov-Smirnov (KS) test** compares the **empirical cdf** of the numbers (the fraction of them at or below each value) with the uniform cdf, which is the straight line F(x) = x. If the numbers are uniform, the staircase hugs the line. It works for small samples and uses the numbers without grouping them.

The steps:

1. Sort the N numbers from smallest to largest: R(1) ≤ R(2) ≤ ... ≤ R(N).
2. Compute $D^+ = \max_i \left(\dfrac{i}{N} - R_{(i)}\right)$, how far the staircase rises above the line.
3. Compute $D^- = \max_i \left(R_{(i)} - \dfrac{i-1}{N}\right)$, how far the line rises above the staircase.
4. Take D = max(D⁺, D⁻).
5. Look up the critical value D_α for N and α. If D > D_α, reject H0; otherwise don't reject.

## Worked example 1: five numbers through the KS test
<!-- bite: 708bea30-c496-404b-a7ff-8a213665e012 -->

**Formula.** Sort the numbers $R_{(1)} \le \cdots \le R_{(N)}$, then $D^+ = \max_i(i/N - R_{(i)})$, $D^- = \max_i(R_{(i)} - (i-1)/N)$ and $D = \max(D^+, D^-)$, compared with the critical value at your $\alpha$.

**Knowns:** five numbers $0.44$, $0.81$, $0.14$, $0.05$, $0.93$ at $\alpha = 0.05$ (critical value $0.565$ for $N = 5$). **Want:** $D^+$, $D^-$ and the decision $=?$

## Worked example 1 continued: the five-number table
<!-- bite: 94936da9-1288-42a5-a1f1-ea32d0580f45 -->

Five numbers: 0.44, 0.81, 0.14, 0.05, 0.93. Use α = 0.05.

| i | R(i) | i/N | i/N − R(i) | R(i) − (i−1)/N |
| --- | --- | --- | --- | --- |
| 1 | 0.05 | 0.20 | 0.15 | 0.05 |
| 2 | 0.14 | 0.40 | 0.26 | −0.06 |
| 3 | 0.44 | 0.60 | 0.16 | 0.04 |
| 4 | 0.81 | 0.80 | −0.01 | 0.21 |
| 5 | 0.93 | 1.00 | 0.07 | 0.13 |

D⁺ = 0.26 and D⁻ = 0.21, so D = 0.26. The critical value for N = 5 and α = 0.05 is 0.565. Since 0.26 < 0.565, **do not reject**: no evidence these numbers aren't uniform.

## Seeing worked example 1
<!-- bite: f947d6f1-faa1-484e-a299-e8c42a601b50 -->

The test statistic is the biggest vertical gap between the staircase and the line.

![The empirical cdf of the five numbers 0.05, 0.14, 0.44, 0.81 and 0.93 drawn as a staircase against the straight uniform cdf; the largest gap, D plus of 0.26, sits just after 0.14, where the staircase is at 0.4 and the line at 0.14.](images/ss-ks-test.svg)

The biggest gap is at 0.14: two of the five numbers (40%) are at or below 0.14, while a uniform sample would have only 14% there. A gap of 0.26 sounds big, but with only five numbers, gaps that size happen by chance, which is why the critical value is as large as 0.565.

## Check your understanding: D+ and D−
<!-- bite: f49e9f87-e8e7-4062-89e4-d2c0b278cf8f -->

Try each one before you open the answer.

1. <!-- q: exact id="b8fbb548" answer="0.2" -->
   Four random numbers: $0.30$, $0.10$, $0.70$, $0.95$. In the Kolmogorov-Smirnov test, what is $D^+$?

   <details><summary>Answer</summary>

   Sorted: $0.10, 0.30, 0.70, 0.95$. The gaps $i/N - R_{(i)}$ are $0.15, 0.20, 0.05, 0.05$, so $D^+ = \mathbf{0.20}$.

   </details>

2. <!-- q: exact id="4403c7cc" answer="0.15" -->
   Four random numbers: $0.05$, $0.40$, $0.55$, $0.90$. What is $D^-$?

   <details><summary>Answer</summary>

   The gaps $R_{(i)} - (i-1)/N$ are $0.05 - 0 = 0.05$, $0.40 - 0.25 = 0.15$, $0.55 - 0.50 = 0.05$, $0.90 - 0.75 = 0.15$, so $D^- = \mathbf{0.15}$.

   </details>

3. <!-- q: exact id="c7d1c4ce" answer="0.19" -->
   Five random numbers: $0.12$, $0.33$, $0.48$, $0.61$, $0.97$. What is $D = \max(D^+, D^-)$?

   <details><summary>Answer</summary>

   $i/N - R_{(i)}$: $0.08, 0.07, 0.12, 0.19, 0.03$, so $D^+ = 0.19$. $R_{(i)} - (i-1)/N$: $0.12, 0.13, 0.08, 0.01, 0.17$, so $D^- = 0.17$. $D = \mathbf{0.19}$.

   </details>


## Worked example 2: five numbers clustered high, rejected
<!-- bite: c91b7daa-85d0-4860-ba58-1f002448f2f0 -->

**Formula.** The same $D^+$ and $D^-$ on the sorted numbers.

**Knowns:** $0.62$, $0.71$, $0.78$, $0.85$, $0.91$ at $\alpha = 0.05$ (critical value $0.565$). **Want:** $D$ and the decision $=?$

## Worked example 2 continued: the staircase hugs the bottom
<!-- bite: d4fb12d1-6670-4951-bf15-52af8949d4c1 -->

**Put in the values.** Sorted, the gaps $i/N - R_{(i)}$ are $-0.42$, $-0.31$, $-0.18$, $-0.05$, $0.09$, so $D^+ = \mathbf{0.09}$.

The gaps $R_{(i)} - (i-1)/N$ are $0.62$, $0.51$, $0.38$, $0.25$, $0.11$, so $D^- = \mathbf{0.62}$ and $D = 0.62$.

**Decision:** $0.62 > 0.565$, so **reject $H_0$**: every number landed in the top two‑fifths of $[0, 1]$, which uniform numbers would not do.

## Seeing worked example 2
<!-- bite: ebdff1c3-aa74-44bc-9694-63b7dd4fe437 -->

![The empirical cdf of five numbers clustered high at 0.62, 0.71, 0.78, 0.85 and 0.91 against the straight uniform cdf; the largest gap D minus of 0.62 at 0.62 exceeds the critical value 0.565 for five numbers, so uniformity is rejected.](images/ss-19-ks-reject.svg)

## Worked example 3: four numbers evenly spread, not rejected
<!-- bite: 2295d5ee-53d1-4f8e-8680-73726a52a0f9 -->

**Formula.** The same $D^+$ and $D^-$, read against the $N = 4$ critical value $0.624$ at $\alpha = 0.05$.

**Knowns:** $0.15$, $0.35$, $0.55$, $0.75$. **Want:** $D$ and the decision $=?$

## Worked example 3 continued: gaps inside the limits
<!-- bite: 1ab930d0-6aaa-4b7d-aa31-0ba2552ee09f -->

**Put in the values:** the $i/N - R_{(i)}$ gaps are $0.10$, $0.15$, $0.20$, $0.25$, so $D^+ = \mathbf{0.25}$; the $R_{(i)} - (i-1)/N$ gaps are $0.15$, $0.10$, $0.05$, $0$, so $D^- = 0.15$. Hence $D = 0.25 < 0.624$: **do not reject**. Note that this does not prove uniformity; it records no evidence against it in four numbers.

## Seeing worked example 3
<!-- bite: f6e490ec-5997-485d-87c0-f3a7687fdabf -->

![The empirical cdf of the four evenly spread numbers 0.15, 0.35, 0.55 and 0.75 against the straight uniform cdf; the largest gap D plus of 0.25 at 0.75 is well under the critical value 0.624 for four numbers, so uniformity is not rejected.](images/ss-19-ks-pass.svg)

## Check your understanding: the decision
<!-- bite: fa41a923-37fd-48e7-91da-216092806d86 -->

Try each one before you open the answer.

1. <!-- q: mcq id="6bf6466f" -->
   Five numbers give $D = 0.70$. The critical value for $N = 5$ at $\alpha = 0.05$ is $0.565$. What do you conclude?

   - [x] Reject H0: the numbers are not uniform
   - [ ] Do not reject H0
   - [ ] The numbers are proven uniform
   - [ ] Use a bigger critical value

   <details><summary>Answer</summary>

   $0.70 > 0.565$, so the gap is too big for chance: **reject H0**.

   </details>

2. <!-- q: mcq id="92d7a948" -->
   Four numbers give $D = 0.40$. The critical value for $N = 4$ at $\alpha = 0.05$ is $0.624$. What do you conclude?

   - [ ] Reject H0
   - [x] Do not reject H0: no evidence they aren't uniform
   - [ ] The numbers are proven uniform
   - [ ] The test needs more classes

   <details><summary>Answer</summary>

   $0.40 < 0.624$: **do not reject H0**. That is not proof of uniformity, only no evidence against it.

   </details>

3. <!-- q: exact id="9e7ee767" answer="0.8" -->
   Four numbers: $0.80$, $0.85$, $0.90$, $0.95$. What is $D$? (Then compare it with the $N = 4$ critical value $0.624$.)

   <details><summary>Answer</summary>

   $D^-$ gaps $R_{(i)} - (i-1)/N$: $0.80, 0.60, 0.40, 0.20$, and every $D^+$ gap is negative, so $D = \mathbf{0.80} > 0.624$: reject. The numbers hug the top.

   </details>


## Common pitfalls
<!-- bite: 439816d1-c448-4b0b-8de5-70b1bbee89f3 -->

1. **Forgetting to sort.** The formulas use the ordered numbers.
2. **Using i/N in both formulas.** D⁻ uses (i − 1)/N.
3. **Saying "the numbers are proven uniform".** Not rejecting is not proof.
4. **Reading the critical value for the wrong N.** It shrinks as N grows.
5. **Comparing only D+.** A sample clustered high fails through $D^-$ (worked example 2), so both gaps must be computed before the decision.
6. **Treating a pass as a certificate for the whole generator.** KS checks uniformity of this sample only; independence and other samples are separate questions.

KS is best for small samples. Next lesson does chi-square, the uniformity test for large samples, and then tests independence.

## Limits: no evidence is not evidence of perfection
<!-- bite: 889ae40b-697e-4c28-be28-ae387b632e7d -->

- **Failing to reject is the weak outcome.** Small samples pass almost anything, as worked example 3's generous critical value shows; the test only catches problems big enough to see.
- **Uniformity is half the job.** A perfectly uniform staircase can still come from numbers that predict each other; independence needs [[systems-simulation/22-testing-random-numbers-2|lesson 22]]'s tests.
- **One test, one property, one sample.** Lighting on any of the three axes — wrong sample size, wrong property, wrong read of the verdict — makes the same statistic say nothing.

## Check your understanding
<!-- bite: 6235199e-8693-465c-9a41-11ef37c0fce5 -->

Try each one before you open the answer.

1. <!-- q: exact id="68605724" answer="0.36" -->
   Four random numbers: 0.39, 0.08, 0.82, 0.31. In the Kolmogorov-Smirnov test, what is D⁺?

   <details><summary>Answer</summary>

   0.36. Sorted: 0.08, 0.31, 0.39, 0.82, with i/N = 0.25, 0.5, 0.75, 1. The gaps i/N − R(i) are 0.17, 0.19, 0.36 and 0.18, and the largest is 0.36.

   </details>

2. <!-- q: exact id="05ef2414" answer="0.08" -->
   Same four numbers: 0.39, 0.08, 0.82, 0.31. What is D⁻?

   <details><summary>Answer</summary>

   0.08. The gaps R(i) − (i − 1)/N are 0.08 − 0 = 0.08, 0.31 − 0.25 = 0.06, 0.39 − 0.5 = −0.11 and 0.82 − 0.75 = 0.07. The largest is 0.08.

   </details>

3. <!-- q: mcq id="d598cdd2" -->
   For the four numbers 0.39, 0.08, 0.82 and 0.31, D = 0.36. The critical value for N = 4 and α = 0.05 is 0.624. What do you conclude?

   - [ ] Reject H0: the numbers are not uniform
   - [x] Do not reject H0: no evidence they aren't uniform
   - [ ] The numbers are proven uniform
   - [ ] The test can't be used with four numbers

   <details><summary>Answer</summary>

   Do not reject, since 0.36 < 0.624. That isn't proof of uniformity, only no evidence against it.

   </details>

4. <!-- q: open id="8708d015" -->
   A generator passes a uniformity test at α = 0.05. A classmate says "so the numbers are definitely uniform". What is wrong with that?

   <details><summary>Answer</summary>

   Failing to reject H0 only means this test found no evidence of non-uniformity. A small sample, or a problem this test isn't sensitive to, could hide a real flaw. It also says nothing about independence, which needs its own tests.

   </details>

5. <!-- q: gap id="703a9615" answers="Type I|type 1|type one" -->
   At α = 0.05, there is a 5% chance of rejecting a perfectly good generator. Rejecting a true null hypothesis is called a ___ error.

   <details><summary>Answer</summary>

   A Type I error. α is set to keep it small.

   </details>

## Check your understanding: worked problems
<!-- bite: 18e4541b-8f29-4732-a49c-0e39bfc9d764 -->

Sort first, then gaps, on each calculable one.

1. <!-- q: exact id="c09bc147" answer="0.3" -->
   Three random numbers: $0.2$, $0.45$, $0.7$. In the Kolmogorov-Smirnov test, what is $D^+$?

   <details><summary>Answer</summary>

   Sorted they already are, with $i/N = 1/3, 2/3, 1$. The gaps $i/N - R_{(i)}$ are $0.133$, $0.217$ and $0.3$, so $D^+ = \mathbf{0.3}$.

   </details>

2. <!-- q: exact id="f27c784d" answer="0.2" -->
   Same three numbers: $0.2$, $0.45$, $0.7$. What is $D^-$?

   <details><summary>Answer</summary>

   The gaps $R_{(i)} - (i-1)/N$ are $0.2 - 0 = 0.2$, $0.45 - 1/3 \approx 0.117$ and $0.7 - 2/3 \approx 0.033$, so $D^- = \mathbf{0.2}$ and $D = 0.3$.

   </details>

3. <!-- q: mcq id="4efb5a01" -->
   Four random numbers are $0.55$, $0.65$, $0.8$, $0.9$. Their KS statistic is $D = 0.55$, and the critical value for $N = 4$ at $\alpha = 0.05$ is $0.624$. What do you conclude?

   - [ ] Reject $H_0$: the numbers are not uniform
   - [x] Do not reject $H_0$: $0.55$ is under the critical value, so no evidence against uniformity in these four
   - [ ] The numbers are proven uniform for all future runs
   - [ ] The test is invalid because the numbers are clustered

   <details><summary>Answer</summary>

   Do not reject: $D^- = 0.55$ is the largest gap (from the first number, $0.55 - 0$), and $0.55 < 0.624$. Small samples pass easily, which is exactly why this is no evidence found, not proof.

   </details>

4. <!-- q: open id="b6b8269e" -->
   A generator's twenty numbers pass a KS uniformity test. A classmate concludes the generator is fully random and ready for any simulation. Name the two distinct mistakes in that conclusion.

   <details><summary>Answer</summary>

   First, failing to reject only means this sample gave no evidence against uniformity; a better-hidden flaw, or a larger sample, could still expose one. Second, the KS test says nothing about independence: numbers can spread uniformly yet predict each other, which needs the independence tests of [[systems-simulation/22-testing-random-numbers-2|lesson 22]]. Passing one uniformity test on twenty numbers certifies neither property.

   </details>

## Before moving on
<!-- bite: d70d8d2e-d1e8-476b-bfe4-b85ad2c929d8 -->

You can set up a uniformity test and carry out the Kolmogorov-Smirnov test. **Next:** [[systems-simulation/22-testing-random-numbers-2|22 — Testing Random Numbers 2]]: chi-square and autocorrelation.

## Related
<!-- bite: 1f5f7e09-5758-4b76-a0d4-d0218fedbec4 -->

- Previous: [[systems-simulation/20-random-numbers-3|20 — Random Numbers 3]] — period, combined generators and streams.
- [[systems-simulation/index|Systems simulation map]]

## About this lesson
<!-- bite: 9ed5b3e5-0ffb-4b10-9231-612f756b8da9 -->

**Level:** Intermediate. **Covers:** hypothesis tests for random numbers, Type I error, the Kolmogorov-Smirnov test by hand, and its picture.

**Where it sits:** part 1 of 2 on testing random numbers.

**Source:** the author's own SSG 517 study notes, section 4. The quiz numbers are added for this lesson; the diagram and both D values come from `scripts/diagrams/systems_simulation.py`.

Brought to standard on 2026-12-14: a question opening line, an everyday-picture bite and numbered terms lists; the original five-number KS run rebuilt as worked example 1, with a rejecting high-clustered case and a passing evenly-spread case as worked examples 2 and 3, each pictured from `scripts/diagrams/systems_simulation.py`; pitfalls extended from four to six, a limits bite, a Previous link in Related, and a worked-problems quiz taking the lesson from 5 to 9 questions.
