---
id: d5c158a6-a0a4-4b5f-99b0-2f4db50d4b3b
---

# Testing Random Numbers 2: Chi-Square and Autocorrelation

**The chi-square test checks uniformity when you have many numbers, and the autocorrelation test checks independence: whether numbers a fixed distance apart move together.**

## Before you start
<!-- bite: f6b69e31-4b8c-43f9-b501-5b2315afcb5d -->

You should have read [[systems-simulation/21-testing-random-numbers-1|21 — Testing Random Numbers 1]].

After this lesson you will be able to:

1. carry out the chi-square test for uniformity;
2. set up the autocorrelation test and decide from its Z statistic;
3. explain why one failed test doesn't prove a generator is bad.

## What the chi-square and autocorrelation tests are
<!-- bite: 661d489a-df38-4c69-bee5-e89c064d96f2 -->

[[systems-simulation/21-testing-random-numbers-1|Lesson 21]] tested uniformity with Kolmogorov-Smirnov, which suits small samples. But what if you have many numbers, and do they predict each other? This lesson finishes the toolkit with **chi-square** and **autocorrelation**. The same hypothesis set-up from [[systems-simulation/21-testing-random-numbers-1|lesson 21]] applies to both.

## Think of it like this
<!-- bite: 8cc0a497-d6b7-489b-965c-91aa8c58fc13 -->

Think of checking a bag of sweets by colour. Tip them out, count each colour, and compare with what a fair mixture would give: a handful extra of one colour means nothing, a bag with twice as many reds as anything else means the mixture is rigged. Chi-square is that counting, with the counting rules written down.

Autocorrelation is the other half of the inspection: not the colours in the bag, but their order in the packet. If reds keep following reds, the packing machine is grouping them. **Where the analogy stops working.** Sweets in a bag have no order, and numbers do — a stream can have perfect colour counts and still march in a deadly pattern, which is why the second test exists.

## Terms used in chi-square and autocorrelation
<!-- bite: c9f0b1e1-bceb-4fa0-bf49-b90787df2439 -->

1. **Observed count $O_i$:** This is how many numbers actually fall in class $i$ when $[0, 1]$ is split into $n$ equal classes.
2. **Expected count $E_i$:** This is $N/n$, the count per class if the numbers were uniform.
3. **Degrees of freedom:** This is $n - 1$ for the chi-square table, because the counts must add to $N$.
4. **Lag $m$:** This is the fixed distance apart at which numbers are compared in the autocorrelation test.

## Terms used in chi-square and autocorrelation: the decision
<!-- bite: df67221e-5334-4da5-b431-7c8f1abdaf64 -->

5. **Autocorrelation $\hat{\rho}$:** This is the estimated correlation between numbers $m$ apart, near $0$ when they are independent.
6. **$Z_0$:** This is $\hat{\rho}$ divided by its standard deviation, compared against $\pm z(\alpha/2)$, which is $\pm1.96$ at $\alpha = 0.05$.

## The chi-square test
<!-- bite: af118a74-4682-4c82-80df-306aaa9fa488 -->

Split $[0, 1]$ into $n$ equal classes and count how many numbers fall in each. Call the observed count in class $i$ **$O_i$**. If the numbers are uniform, each class expects **$E_i = N/n$**.

$$\chi_0^2 = \sum_{i=1}^{n} \frac{(O_i - E_i)^2}{E_i}, \qquad E_i = \frac{N}{n}$$

Compare $\chi_0^2$ with the chi-square table value for **n − 1 degrees of freedom** at your α. If $\chi_0^2$ is larger, reject uniformity.

It needs a large sample: each $E_i$ should be at least 5.

**Example:** 100 numbers in 10 classes gave $\chi_0^2$ = 3.4. The critical value for 9 degrees of freedom at α = 0.05 is 16.9. Since 3.4 < 16.9, uniformity is not rejected.

## Seeing the chi-square test
<!-- bite: 8e9dbd84-46c2-4dcf-8de0-36850f827368 -->

![The chi-square uniformity test: the interval 0 to 1 split into n equal classes, each expecting Ei equals N over n numbers, with observed counts Oi compared against that expectation class by class.](images/ss-20-chi-test.svg)

## Worked example 1: a chi-square worked out
<!-- bite: 470c2baa-6482-490b-9ad0-8828e3b09dd0 -->

50 numbers, 5 classes, so $E_i = 10$. The observed counts are 8, 12, 10, 7 and 13.

| Class | $O_i$ | $O_i - E_i$ | $(O_i - E_i)^2/E_i$ |
| --- | --- | --- | --- |
| 0.0–0.2 | 8 | −2 | 0.4 |
| 0.2–0.4 | 12 | 2 | 0.4 |
| 0.4–0.6 | 10 | 0 | 0.0 |
| 0.6–0.8 | 7 | −3 | 0.9 |
| 0.8–1.0 | 13 | 3 | 0.9 |

$\chi_0^2$ = 2.6. With 4 degrees of freedom the critical value at α = 0.05 is 9.49, so uniformity is not rejected.

## Seeing worked example 1
<!-- bite: 840f815a-a525-4a4f-8f23-c639f0ea9774 -->

![Observed counts 8, 12, 10, 7 and 13 in five classes against an expected 10 per class drawn dashed: the squared deviations sum to a chi-square statistic of 2.6, well under the critical value 9.49.](images/ss-20-chi-bars.svg)

## Worked example 2: counts that fail chi-square
<!-- bite: 2f8c0a9b-c1af-41e7-a64b-21486bf73edb -->

**Formula.** $\chi_0^2 = \sum (O_i - E_i)^2/E_i$ with $E_i = N/n$, compared with $n - 1$ degrees of freedom.

**Knowns:** $N = 60$ numbers in $n = 6$ classes, observed counts $20$, $14$, $10$, $8$, $5$, $3$; critical value $11.07$ for $5$ degrees of freedom at $\alpha = 0.05$. **Want:** $\chi_0^2$ and the decision $=?$

## Worked example 2 continued: the low classes starve
<!-- bite: 44759bce-9bcc-47e4-91d9-4af2b2a9061d -->

**Put in the values:** $E_i = 60/6 = 10$ per class. Squared deviations: $(20-10)^2 = 100$, $16$, $0$, $4$, $25$, $49$, adding to $194$. So $\chi_0^2 = 194/10 = \mathbf{19.4}$.

**Decision:** $19.4 > 11.07$, so **reject uniformity**. The generator favours low numbers: the first class alone took a third of all outputs.

## Seeing worked example 2
<!-- bite: 63ef68c2-3312-4a16-ad03-e5717ab10f67 -->

![Observed counts 20, 14, 10, 8, 5 and 3 in six classes against an expected 10 per class drawn dashed: the squared deviations sum to a chi-square statistic of 19.4, over the critical value 11.07, so uniformity is rejected.](images/ss-20-chi-reject.svg)

## Check your understanding: chi-square
<!-- bite: df4b94c4-81ec-4ae5-aff0-61662583a909 -->

Try each one before you open the answer.

1. <!-- q: exact id="8be65e14" answer="10" -->
   A chi-square test uses $N = 50$ numbers in $n = 5$ equal classes. What is the expected count $E_i$ in each class?

   <details><summary>Answer</summary>

   Formula: $E_i = N/n = 50/5 = \mathbf{10}$.

   </details>

2. <!-- q: exact id="3442ea3a" answer="4" -->
   Five classes, each expecting $E = 10$, observe $8, 12, 10, 14, 6$. What is $\chi_0^2$?

   <details><summary>Answer</summary>

   Formula: $\sum (O - E)^2/E = (4 + 4 + 0 + 16 + 16)/10 = \mathbf{4.0}$.

   </details>

3. <!-- q: mcq id="b26ffac8" -->
   A chi-square test with 5 classes gives $\chi_0^2 = 4.0$. The critical value at $\alpha = 0.05$ with 4 degrees of freedom is $9.49$. What do you conclude?

   - [ ] Reject H0
   - [x] Do not reject H0: no evidence against uniformity
   - [ ] Reject H0, because 4 classes are wrong
   - [ ] The numbers are independent

   <details><summary>Answer</summary>

   $4.0 < 9.49$: **do not reject H0**. Chi-square says nothing about independence.

   </details>


## Worked example 3: the autocorrelation test
<!-- bite: 1084a8f3-3621-4faf-a760-75a51662efa7 -->

This checks whether numbers a fixed distance apart, the **lag** $m$, are correlated. Start at the $i$-th number and take every $m$-th number after it: $R_i, R_{i+m}, R_{i+2m}, \dots$

1. **H0:** the autocorrelation is 0. **H1:** it isn't.
2. **M** is the largest whole number with i + (M + 1)m ≤ N.
3. The estimate is $\hat\rho = \dfrac{1}{M+1}\sum_{k=0}^{M} R_{i+km}R_{i+(k+1)m} - 0.25$, and its standard deviation is $\sigma = \dfrac{\sqrt{13M+7}}{12(M+1)}$.
4. The statistic is $Z_0 = \hat\rho / \sigma$.
5. **Do not reject** if Z0 lies between −z(α/2) and +z(α/2). For α = 0.05 that is ±1.96.

If the estimate is positive, high numbers tend to be followed by high ones. If negative, high ones tend to be followed by low ones.

**Example:** N = 30, i = 3, m = 5. Then 3 + (M + 1) × 5 ≤ 30 gives M + 1 ≤ 5.4, so M = 4. The test gave Z0 = −1.516, inside ±1.96, so there is no evidence of autocorrelation.

## Seeing worked example 3
<!-- bite: 171dee07-719d-4f9c-9f18-6e05fe4bb107 -->

![The autocorrelation lag pattern for N 30, start i 3 and lag m 5: the numbers at positions 3, 8, 13, 18, 23 and 28 are the subsequence whose neighbouring products the test averages.](images/ss-20-autocorr-lag.svg)

## Worked example 4: a fresh lag, a rejecting Z
<!-- bite: 29213952-2e52-4ca7-aa7d-d063168f951e -->

**Formula.** $M$ is the largest whole number with $i + (M+1)m \le N$; then $\sigma = \sqrt{13M+7}/(12(M+1))$ and $Z_0 = \hat{\rho}/\sigma$, compared with $\pm1.96$.

**Knowns:** $N = 100$, $i = 5$, $m = 10$, and the computed estimate $\hat{\rho} = 0.25$. **Want:** $M$, $\sigma$, $Z_0$ and the decision $=?$

## Worked example 4 continued: high numbers follow high numbers
<!-- bite: 95f46e86-4c3d-4e34-868e-633e4d3be75d -->

**Put in the values:** $5 + (M+1) \times 10 \le 100$ gives $M + 1 \le 9.5$, so $M = \mathbf{8}$.

$\sigma = \sqrt{13 \times 8 + 7}/(12 \times 9) = \sqrt{111}/108 \approx \mathbf{0.0976}$. Then $Z_0 = 0.25/0.0976 \approx \mathbf{2.56}$.

**Decision:** $2.56 > 1.96$, so **reject independence at this lag**: high numbers tend to be followed, ten places later, by high ones.

## Seeing worked example 4
<!-- bite: b2112ca4-17bb-4417-85c5-b7f01043c07c -->

![The autocorrelation decision line at alpha 0.05: do not reject between Z minus 1.96 and plus 1.96; the worked example at minus 1.516 sits inside and passes, while a fresh case at plus 2.56 sits outside and is rejected.](images/ss-20-autocorr-z.svg)

## Check your understanding: autocorrelation
<!-- bite: ebe779ce-870d-4784-ae58-742c505554b9 -->

Try each one before you open the answer.

1. <!-- q: exact id="16ba376b" answer="8" -->
   An autocorrelation test has $N = 50$, start $i = 2$ and lag $m = 5$. What is $M$, the largest whole number with $i + (M+1)m \le N$?

   <details><summary>Answer</summary>

   $2 + 5(M+1) \le 50$ gives $M + 1 \le 9.6$, so $M + 1 = 9$ and $M = \mathbf{8}$.

   </details>

2. <!-- q: exact id="4a900ee1" answer="0.12802" sigfigs="3" -->
   An autocorrelation test has $M = 4$. What is $\sigma = \sqrt{13M+7}/(12(M+1))$?

   <details><summary>Answer</summary>

   $\sigma = \sqrt{59}/60 \approx 7.681/60 \approx \mathbf{0.128}$.

   </details>

3. <!-- q: exact id="085ce962" answer="-2.5" -->
   An autocorrelation test gives $\hat\rho = -0.30$ and $\sigma = 0.12$. What is $Z_0$?

   <details><summary>Answer</summary>

   Formula: $Z_0 = \hat\rho/\sigma = -0.30/0.12 = \mathbf{-2.5}$, outside $\pm 1.96$, so reject independence.

   </details>


## Runs tests
<!-- bite: 24e5242e-e406-4e3b-a2ae-a6123c5475ae -->

**Runs tests** are another way to check independence. A run is a stretch of numbers that keep going up, or keep going down, or stay on one side of the mean. Too few or too many runs suggests a pattern. The textbook names runs up and down, and runs above and below the mean; the course focuses on the three tests above.

## Passing isn't everything
<!-- bite: 24f7305c-0706-4a29-b5f3-e5c59263e8b3 -->

Test a generator many times and it will fail an occasional test purely by chance: at α = 0.05, about 5 tests in 100. So **one failure isn't proof of a bad generator.** Repeat the test with fresh numbers, or add other tests. A generator that fails again and again, or fails far more than 5% of the time, is the one to worry about.

## Common pitfalls
<!-- bite: ecdbd4c7-6708-4045-994c-cd1258cdbcbf -->

1. **Using n degrees of freedom.** Chi-square uses n − 1.
2. **Running chi-square on tiny samples.** Every $E_i$ should be at least 5; for small N, use KS.
3. **Getting M wrong.** It is the largest whole number with i + (M + 1)m ≤ N.
4. **Treating one failure as the verdict.** Repeat before blaming the generator.
5. **Grouping chi-square classes after seeing the counts.** The classes are fixed equal slices of $[0, 1]$ before counting; choosing them to flatter the data rigs the test.
6. **Testing only lag 1.** Dependence can hide at a specific lag (worked example 4 uses lag $10$), so the lag in the question is part of the test, not a detail.

The numbers are made and tested. But a simulation needs exponential gaps and normal service times, not just numbers between 0 and 1. Next lesson turns uniform numbers into any distribution you need.

## Limits: each test sees one property, at one resolution
<!-- bite: 58d54604-cdd1-45be-92d1-a70d03ceeafc -->

- **Chi-square needs room to work.** With $E_i$ below about $5$ the table comparison itself breaks down; small samples belong to the KS test of [[systems-simulation/21-testing-random-numbers-1|lesson 21]].
- **Autocorrelation checks one lag at a time.** Passing lag $10$ says nothing about lag $3$, and testing many lags manufactures false alarms at rate $\alpha$ each.
- **A single failure is expected behaviour.** At $\alpha = 0.05$ a perfect generator fails about one test in twenty — worked example 4's reject would need a repeat on fresh numbers before condemning anything.

## Check your understanding
<!-- bite: bbc9d2f5-e90f-4550-b2eb-d313b07d02dc -->

Try each one before you open the answer.

1. <!-- q: exact id="f5f862ce" answer="2.6" -->
   50 random numbers are split into 5 equal classes, with observed counts 8, 12, 10, 7 and 13. What is the chi-square statistic?

   <details><summary>Answer</summary>

   2.6. Each class expects 50/5 = 10. The terms (O − E)²/E are 0.4, 0.4, 0, 0.9 and 0.9.

   </details>

2. <!-- q: exact id="ed5cd304" answer="4" -->
   60 random numbers are split into 6 equal classes, with observed counts 12, 7, 9, 11, 14 and 7. What is the chi-square statistic?

   <details><summary>Answer</summary>

   4.0. Each class expects 60/6 = 10. The squared differences (O − E)² are 4, 9, 1, 1, 16 and 9, which add to 40, and 40/10 = 4.0. With 5 degrees of freedom the critical value at α = 0.05 is 11.07, so uniformity is not rejected.

   </details>

3. <!-- q: exact id="4cde4be1" answer="5" -->
   In an autocorrelation test with N = 40 numbers, starting at i = 2 with lag m = 6, what is M?

   <details><summary>Answer</summary>

   5. You need the largest whole M with 2 + (M + 1) × 6 ≤ 40, so (M + 1) ≤ 6.33, giving M + 1 = 6 and M = 5.

   </details>

4. <!-- q: mcq id="d4d0fe30" -->
   An autocorrelation test at α = 0.05 gives Z0 = 2.31. What do you conclude?

   - [ ] Do not reject: the numbers are independent
   - [x] Reject H0: there is evidence of autocorrelation, with high numbers tending to follow high ones
   - [ ] Reject H0: the numbers aren't uniform
   - [ ] The test is invalid

   <details><summary>Answer</summary>

   Reject, because 2.31 is outside ±1.96. The positive sign means high numbers tend to be followed by high ones. Autocorrelation is about independence, not uniformity.

   </details>

5. <!-- q: open id="c515cfab" -->
   You run 100 chi-square tests on a generator at α = 0.05 and it fails 4 of them. Is the generator bad?

   <details><summary>Answer</summary>

   Not on this evidence. At α = 0.05, a perfect generator is expected to fail about 5 tests in 100 just by chance, so 4 failures is normal. Worry if it fails far more often than α predicts, or keeps failing the same test on fresh numbers.

   </details>

## Check your understanding: worked problems
<!-- bite: 0d247e0d-b678-402a-a3d5-042c023e74f1 -->

Counts and lags first, then the statistic, on each calculable one.

1. <!-- q: exact id="817640a4" answer="0.2" -->
   $50$ random numbers are split into $5$ equal classes with observed counts $11$, $9$, $10$, $10$ and $10$. What is the chi-square statistic?

   <details><summary>Answer</summary>

   Formula: $E_i = 50/5 = 10$. Terms: $(1)^2/10 + (-1)^2/10 + 0 + 0 + 0 = \mathbf{0.2}$ — as uniform as counting gets.

   </details>

2. <!-- q: exact id="60dc72e5" answer="5" -->
   In an autocorrelation test with $N = 50$ numbers, starting at $i = 4$ with lag $m = 7$, what is $M$?

   <details><summary>Answer</summary>

   Formula: largest $M$ with $4 + (M+1) \times 7 \le 50$, so $M + 1 \le 6.57$, giving $M + 1 = 6$ and $M = \mathbf{5}$.

   </details>

3. <!-- q: exact id="be58c735" answer="0.128019" sigfigs="2" -->
   An autocorrelation test has $M = 4$. What is the standard deviation $\sigma = \sqrt{13M+7}/(12(M+1))$?

   <details><summary>Answer</summary>

   Formula: $\sigma = \sqrt{13 \times 4 + 7}/(12 \times 5) = \sqrt{59}/60 \approx \mathbf{0.13}$.

   </details>

4. <!-- q: mcq id="2344d8be" -->
   A generator is given $100$ chi-square tests at $\alpha = 0.05$ and fails $12$ of them. What is the sound conclusion?

   - [ ] Bad generator: any failure proves non-uniformity
   - [x] Suspicious: a perfect generator fails about $5$ in $100$ by chance, so $12$ is well above the expected false alarms
   - [ ] Perfect generator: $88$ passes outweigh the failures
   - [ ] The tests were unlucky and need no repeats

   <details><summary>Answer</summary>

   Suspicious. One failure in twenty is expected from a good generator, but $12$ failures in $100$ is far above the $\alpha = 0.05$ rate, so repeat on fresh numbers and investigate before trusting it.

   </details>

## Before moving on
<!-- bite: f5cdbab4-f284-48dd-88a5-d35cc29e6510 -->

You can carry out chi-square and autocorrelation tests and interpret a failure sensibly. **Next:** [[systems-simulation/23-generating-random-variates|23 — Generating Random Variates]].

## Related
<!-- bite: 40f9dec8-b4d9-4090-a407-5ec98d8e8e4b -->

- Previous: [[systems-simulation/21-testing-random-numbers-1|21 — Testing Random Numbers 1]] — the KS uniformity test and hypothesis set-up.
- [[systems-simulation/index|Systems simulation map]]

## About this lesson
<!-- bite: 77dd79e7-1cd4-45a2-b47e-2999f1c8ec85 -->

**Level:** Intermediate. **Covers:** the chi-square test, a worked example, the autocorrelation test with its formulas, runs tests, and why one failure isn't proof.

Brought to standard on 2026-12-14: a question opening line, an everyday-picture bite and numbered terms lists; the worked chi-square rebuilt as worked example 1 with a rejecting counts case as worked example 2, and the autocorrelation run plus a fresh rejecting lag as worked examples 3 and 4 — each pictured from `scripts/diagrams/systems_simulation.py`, the first Seeing bite also fixing this lesson's previously lonely chi-square equation; pitfalls extended from four to six, a limits bite, a Previous link in Related, and a worked-problems quiz taking the lesson from 5 to 9 questions.

**Where it sits:** part 2 of 2 on testing random numbers.

**Source:** the author's own SSG 517 study notes, section 4. The autocorrelation formulas are the standard textbook ones (Banks, Carson, Nelson and Nicol), added because the notes name the steps without them; the worked chi-square and quiz numbers are added for this lesson.
