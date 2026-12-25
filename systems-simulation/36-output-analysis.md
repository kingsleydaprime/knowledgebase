---
id: cafa38db-1d7f-4164-8cfd-177ede563bf9
---

# Output Analysis

**Output analysis is the statistical reading of a simulation's results, which separates what the system does from the luck of one run.**

## Before you start
<!-- bite: b8fe9498-a916-4195-a0cc-5b30c815bdd2 -->

You should have read [[systems-simulation/35-verification-and-validation-3|35 — Verification and Validation 3]] and [[systems-simulation/24-monte-carlo-simulation|24 — Monte Carlo Simulation]].

After this lesson you will be able to:

1. explain why one run proves nothing and what a replication is;
2. compute a confidence interval for a performance measure from replications;
3. tell a terminating simulation from a steady-state one, and use hypothesis tests to compare designs.

## What output analysis is
<!-- bite: 5ed31239-d78d-4e39-8a45-9eabf5f76dd7 -->

[[systems-simulation/35-verification-and-validation-3|Lesson 35]] said a model is only valid over a range. But once you trust it and run it, one run gave a long queue: was that luck? [[systems-simulation/02-when-to-simulate|Lesson 02]] named the problem: random inputs give random outputs, so a long queue in one run might be the system or just bad luck.

This lesson covers four techniques (descriptive statistics, confidence intervals, hypothesis tests and optimisation), plus how long and how many runs to do.

## Think of it like this
<!-- bite: 96780c6e-7000-43fb-8740-7498d40d1edb -->

Think of judging a baker by one loaf. A single loaf might be a fluke of a hot oven or a distracted morning's kneading, and no honest judge declares the bakery good or bad from it. Bake twenty loaves, weigh them, and the average with its spread tells you what the bakery reliably produces.

Replications are those twenty loaves: independent runs whose average, with a confidence interval around it, is the honest answer about the model. **Where the analogy stops working.** Loaves from one bakery share the same oven and baker, while replications deliberately draw fresh randomness each time — and the interval shrinks only with the square root of their count, so certainty gets expensive fast.

## Terms used in output analysis
<!-- bite: 905b4c6d-559c-4665-aa90-01c7b5acf514 -->

1. **Replication:** This is one independent run of the model with its own random numbers, giving one value of each measure.
2. **Central tendency:** This is where the replication values centre, measured by the mean, median or mode.
3. **Dispersion:** This is how much the values spread run to run, measured by range, variance or standard deviation.
4. **Confidence interval:** This is a range containing the true long‑run value with a stated confidence, such as $95\%$.

## Terms used in output analysis: intervals and run length
<!-- bite: e4709ac3-e819-4b74-bada-76b1e1fde51d -->

5. **Half-width:** This is the $\pm$ part after the mean in a confidence interval, the number Arena reports beside each average.
6. **Warm-up period:** This is the opening stretch of a steady‑state run thrown away so the artificial empty start does not bias averages.
7. **Terminating simulation:** This is a run with a natural end, such as a bank day from opening to closing, starting empty like the real system.
8. **Steady-state simulation:** This is a long run measuring non‑stop long‑run behaviour, such as a factory that never closes.

## Replications
<!-- bite: aff6f114-fc78-4db4-938c-2302c43a366b -->

A **replication** is one independent run of the model, with its own random numbers. Each replication gives one value of each performance measure, such as one average wait. Across replications those values form a **random sample**, and ordinary statistics works on it.

Ten to thirty replications is a typical minimum. More replications give a narrower confidence interval.

## Worked example 1: five replications described
<!-- bite: 71e3b7ed-6af8-44a4-a2f5-d03d33f7de5a -->

**Formula.** Mean $\bar{x} = \sum x_i/n$; sample variance $s^2 = \sum(x_i - \bar{x})^2/(n-1)$ with $n - 1$ in the denominator for a sample.

**Knowns:** five replication waits $5$, $7$, $6$, $8$, $6$ minutes. **Want:** mean, median, range and sample $s = ?$

## Worked example 1 continued: descriptive statistics
<!-- bite: c84fab10-18b5-40dc-a9ba-34982a540d4c -->

Summarise the sample with measures of **central tendency** (mean, median, mode) and **dispersion** (range, standard deviation, variance). The mean says what typically happens; the spread says how much it varies from run to run.

## Seeing worked example 1
<!-- bite: c4cf7c74-7656-43f7-93d2-98a378c57159 -->

![Descriptive statistics for five replication waits 5, 7, 6, 8 and 6 minutes: mean 6.4 minutes, median 6 minutes, range 5 to 8 minutes, sample standard deviation 1.14 minutes from a sample variance of 1.3.](images/ss-34-descriptive.svg)

## Check your understanding: descriptive statistics
<!-- bite: b9cca66d-1d06-408e-bbb2-bd9377d0ddc7 -->

Try each one before you open the answer.

1. <!-- q: exact id="426432be" answer="6" -->
   Four replications give average waits of 4, 6, 5 and 9 minutes. What is the mean, in minutes?

   <details><summary>Answer</summary>

   $\bar x = (4 + 6 + 5 + 9)/4 = \mathbf{6}$ minutes.

   </details>

2. <!-- q: exact id="921b0b96" answer="4.66667" sigfigs="3" -->
   Four replications give waits of 4, 6, 5 and 9 minutes (mean 6). What is the sample variance $s^2$?

   <details><summary>Answer</summary>

   Deviations $-2, 0, -1, 3$; squares sum to $14$; $s^2 = 14/(4-1) \approx \mathbf{4.67}$.

   </details>

3. <!-- q: exact id="ca50d1ef" answer="6" -->
   Five replications give 3, 8, 5, 6 and 10 minutes. What is the median, in minutes?

   <details><summary>Answer</summary>

   Sorted: $3, 5, 6, 8, 10$. The middle value is $\mathbf{6}$ minutes.

   </details>


## Worked example 2: a confidence interval from ten replications
<!-- bite: feb56c21-bb4a-4df3-ad3c-4f93319ca5ab -->

**Formula.** $\bar{x} \pm t_{n-1,\,0.025}\, s/\sqrt{n}$ for a $95\%$ interval from $n$ replications, using $t$ (not $z$) for small $n$.

**Knowns:** $n = 10$, $\bar{x} = 6.2$ minutes, $s = 1.5$, $t_{9} = 2.262$. **Want:** the half-width and interval $=?$

## Worked example 2 continued: confidence intervals
<!-- bite: 44bb78e1-0a26-4e9f-a35b-911a7d789cb7 -->

A **confidence interval** is a range that contains the true long-run value with a stated confidence, such as 95%. For n replications with mean $\bar{x}$ and standard deviation s:

$$\bar{x} \pm t_{n-1,\,0.025}\,\frac{s}{\sqrt{n}}$$

The part after ± is the **half-width**, which is what Arena reports beside each average.

**Example:** 10 replications of a bank model give a mean wait of 6.2 minutes with s = 1.5. The t value for 9 degrees of freedom at 95% is 2.262. Half-width = 2.262 × 1.5 ÷ √10 = 1.07. So the true mean wait is between about 5.13 and 7.27 minutes, with 95% confidence.

## Seeing worked example 2
<!-- bite: 816a12db-5dd4-4499-8a5e-a86af2efefcb -->

![A 95 percent confidence interval for a bank mean wait: 10 replications average 6.2 minutes with standard deviation 1.5, half-width 1.07 minutes, so the true mean wait lies between 5.13 and 7.27 minutes with 95 percent confidence.](images/ss-34-ci-interval.svg)

## Worked example 3: a fresh interval from twenty-five replications
<!-- bite: 45eab1e1-3744-4ec5-9967-123bc3a4bad6 -->

**Formula.** The same $\bar{x} \pm t_{n-1,\,0.025}\, s/\sqrt{n}$.

**Knowns:** $n = 25$, $\bar{x} = 8.0$ minutes, $s = 2.5$, $t_{24} = 2.064$ at $95\%$. **Want:** half-width and interval $=?$

## Worked example 3 continued: narrower, as more runs buy
<!-- bite: d2e36792-283a-48a9-b8cd-e8ef21af2f94 -->

**Put in the values:** half-width $= 2.064 \times 2.5/\sqrt{25} = 2.064 \times 0.5 = \mathbf{1.032}$ minutes. Interval: $8.0 \pm 1.032$, i.e. about $\mathbf{6.97}$ to $\mathbf{9.03}$ minutes — tighter than worked example 2's $\pm1.07$ from only $10$ runs, exactly the $1/\sqrt{n}$ reward for more replications.

## Seeing worked example 3
<!-- bite: b2f1f215-d913-4624-897e-6119fa390c43 -->

![A fresh 95 percent confidence interval: 25 replications average 8.0 minutes with standard deviation 2.5 and t value 2.064, half-width 1.032 minutes, so the true mean lies between 6.97 and 9.03 minutes.](images/ss-34-ci-fresh.svg)

## Check your understanding: confidence intervals
<!-- bite: e47254f8-caa2-481d-9bca-b9aebc65db15 -->

Try each one before you open the answer.

1. <!-- q: exact id="e214d864" answer="2.131" sigfigs="3" -->
   Sixteen replications give $s = 4$ minutes, and $t_{15} = 2.131$. What is the half-width of the 95% interval, in minutes?

   <details><summary>Answer</summary>

   Formula: half-width $= t\,s/\sqrt{n} = 2.131 \times 4/4 = \mathbf{2.131}$ minutes.

   </details>

2. <!-- q: exact id="a1f765f2" answer="14.306" sigfigs="3" -->
   Nine replications give $\bar x = 12$ minutes and $s = 3$, with $t_8 = 2.306$. What is the upper end of the 95% interval, in minutes?

   <details><summary>Answer</summary>

   Half-width $= 2.306 \times 3/3 = 2.306$. Upper end $= 12 + 2.306 \approx \mathbf{14.3}$ minutes.

   </details>

3. <!-- q: exact id="86ea0b94" answer="2.03" sigfigs="3" -->
   Thirty-six replications give $s = 6$ minutes, with $t_{35} = 2.030$. What is the half-width, in minutes?

   <details><summary>Answer</summary>

   Half-width $= 2.030 \times 6/6 = \mathbf{2.03}$ minutes. More runs, narrower interval.

   </details>


## Hypothesis testing and optimisation
<!-- bite: 2ab0064d-d8d3-44ff-8d53-795f466ad809 -->

1. **Hypothesis testing:** test a claim about a parameter with the output data, at a significance level such as 0.05 or 0.01. For example: "a second teller cuts the average wait". Compare the two designs' replications with a t-test, ideally using **common random numbers** (the same streams, [[systems-simulation/20-random-numbers-3|lesson 20]]) so the difference comes from the design.
2. **Optimisation:** find the values of the decision variables that maximise or minimise an objective (profit, cost, throughput) within constraints (capacity, budget, quality). Arena's OptQuest does this ([[systems-simulation/40-arena-4|lesson 40]]).

## How long to run
<!-- bite: afede51f-ebf1-47f6-a1fc-e99db02daf3a -->

1. **Terminating simulation:** the system has a natural end, such as a bank that closes at 4 pm. Run each replication for the real opening hours, starting empty, as the real bank does.
2. **Steady-state simulation:** you want long-run behaviour, such as a factory that runs non-stop. Use a very long run (the textbook pharmacy used 10,000 hours) and a **warm-up period**: throw away the early results, so the artificial empty start doesn't bias the averages.

## The challenges
<!-- bite: ce042956-a634-4056-be09-4835e6d4f37a -->

There are four challenges for verifying, validating and analysing: data availability and quality; model complexity and scalability; model uncertainty and variability; and communicating the results. That last one matters most: managers want one number, and the honest answer is a range.

## Worked example 4: buying a narrower interval, and warming up
<!-- bite: 6113ec06-9fac-463e-9896-67510a1fbc68 -->

**Formula.** Half-width shrinks like $1/\sqrt{n}$ at fixed spread, so halving it needs four times the replications.

**Knowns:** worked example 2's $\pm1.07$ from $n = 10$; a second case is a non‑stop factory modelled from empty.

**Put in the values:** $n = 40$ gives $1.07/\sqrt{4} \approx \mathbf{0.54}$ minutes (the pictured bars run $10, 20, 40, 80$); $n = 80$ gives about $0.38$. For the factory, discard a warm‑up period before averaging, or the artificial empty start flatters every queue measure — while the bank that truly opens empty is terminating and keeps its first hour.

## Seeing worked example 4
<!-- bite: 7fbe34f7-b2ba-471a-a403-47f62b33283b -->

![Confidence half-width against replication count at fixed spread: from 10 replications the half-width is 1.07 minutes, halving only when replications quadruple to 40, because width shrinks with one over the square root of n.](images/ss-34-replications.svg)

## Common pitfalls
<!-- bite: 22338854-5f9f-49a1-a4dc-f97f6f18dbd3 -->

1. **Trusting one run.** Report a mean and a confidence interval from several replications.
2. **No warm-up in a steady-state model.** The empty start makes averages look too good.
3. **Using z instead of t for few replications.** With 10 runs, use t with 9 degrees of freedom.
4. **Comparing designs with different random numbers.** Use common random numbers.
5. **Using z for ten replications.** Small samples need $t$ with $n - 1$ degrees of freedom (worked example 2), or the interval is falsely narrow.
6. **Quoting the mean without its half-width.** $6.2$ minutes alone hides the $5.13$–$7.27$ honesty range; managers wanting one number still get the range.

That completes the method. The last part shows it in the tool the exam uses: Arena, starting with its building blocks.

## Limits: statistics discipline runs, they do not create them
<!-- bite: 90c52d15-77e1-45bb-ac57-8c16ed2c37f5 -->

- **Intervals assume replications are truly independent.** Correlated runs (shared streams across replications) make $s/\sqrt{n}$ understate the real uncertainty.
- **Warm-up length is a judgement.** Too short biases steady‑state averages; too long wastes compute — worked example 4's factory needs a sensitivity check on the choice.
- **A narrow interval around a wrong model is precisely wrong.** Output analysis quantifies sampling error only; validation ([[systems-simulation/33-verification-and-validation-1|lesson 33]]–[[systems-simulation/35-verification-and-validation-3|lesson 35]]) owns model error.

## Check your understanding
<!-- bite: e597b9cd-9e29-4e72-8f80-56c3ab3d419a -->

Try each one before you open the answer.

1. <!-- q: exact id="c07dbd85" answer="1.0655" sigfigs="2" -->
   16 replications give a mean time in system of 12.4 minutes, with standard deviation 2.0. The t value for 15 degrees of freedom at 95% is 2.131. What is the 95% half-width, in minutes?

   <details><summary>Answer</summary>

   About 1.07: 2.131 × 2.0 ÷ √16 = 2.131 × 0.5. So the true mean is roughly 11.3 to 13.5 minutes.

   </details>

2. <!-- q: exact id="44f54861" answer="4" -->
   A confidence interval from 10 replications is too wide. About how many times as many replications are needed to halve its half-width?

   <details><summary>Answer</summary>

   About 4 times: the half-width shrinks with 1/√n, so halving it needs four times the replications (roughly 40 runs).

   </details>

3. <!-- q: mcq id="3ad23708" -->
   A model of a factory that runs 24 hours a day starts each run with every machine idle and every buffer empty. What should you do?

   - [ ] Nothing; the start doesn't matter
   - [x] Use a warm-up period and discard the early results before computing averages
   - [ ] Stop each run after one hour
   - [ ] Use only one long replication with no statistics

   <details><summary>Answer</summary>

   Use a warm-up period. The empty start isn't typical of a non-stop factory, and would make averages like queue length look too good.

   </details>

4. <!-- q: mcq id="7e2cd17a" -->
   A bank opens at 8 am and closes at 4 pm, starting each day empty. What kind of simulation is this?

   - [x] Terminating: run each replication for the 8 hours of opening
   - [ ] Steady-state: run for 10,000 hours
   - [ ] Monte Carlo with no clock
   - [ ] Continuous

   <details><summary>Answer</summary>

   Terminating. The system has a natural start and end, so each replication covers one real day.

   </details>

5. <!-- q: open id="1a69a436" -->
   A manager sees one run where the new layout cut the average wait from 9 to 7 minutes and wants to adopt it. What should you say?

   <details><summary>Answer</summary>

   One run is one random sample, so the 2-minute gap might be luck. Run several replications of both layouts with common random numbers, compute confidence intervals or a t-test on the difference, and adopt the layout only if the improvement is statistically clear.

   </details>

## Check your understanding: worked problems
<!-- bite: a4136cff-ac2c-465c-92fc-6b077fd5a288 -->

Formula first, then the values, on each calculable one.

1. <!-- q: exact id="f78af94f" answer="2.0754" sigfigs="3" -->
   $9$ replications give a mean wait of $10$ minutes with $s = 2.7$ minutes. The $t$ value for $8$ degrees of freedom at $95\%$ is $2.306$. What is the $95\%$ half-width, in minutes?

   <details><summary>Answer</summary>

   Formula: half-width $= t \cdot s/\sqrt{n} = 2.306 \times 2.7/3 \approx \mathbf{2.08}$ minutes, giving roughly $7.9$ to $12.1$ minutes.

   </details>

2. <!-- q: exact id="309abd86" answer="6.666667" sigfigs="2" accept="20/3" -->
   Three replication times in system are $4$, $6$ and $10$ minutes. What is their mean?

   <details><summary>Answer</summary>

   Formula: mean $= (4 + 6 + 10)/3 = 20/3 \approx \mathbf{6.67}$ minutes.

   </details>

3. <!-- q: exact id="26b85564" answer="80" -->
   A half-width from $20$ replications is too wide. About how many replications in total would halve it?

   <details><summary>Answer</summary>

   Formula: half-width shrinks like $1/\sqrt{n}$, so halving needs $2^2 = 4$ times the runs: $20 \times 4 = \mathbf{80}$ replications.

   </details>

4. <!-- q: mcq id="2b6220ad" -->
   A warehouse's inventory is almost never empty at midnight, yet each run starts with empty shelves. What does output analysis require before averaging?

   - [ ] Nothing; empty starts are realistic
   - [x] A warm-up period whose results are discarded, so the artificial empty start does not bias the averages
   - [ ] A terminating run ending at midnight
   - [ ] Common random numbers across replications

   <details><summary>Answer</summary>

   A warm‑up: this is steady‑state behaviour, and the empty shelf opening is an artefact. Discard the opening stretch until the stock behaves like the real warehouse, then average.

   </details>

## Before moving on
<!-- bite: ca5a2636-f563-4dcc-ab14-bf9bb3741bae -->

You can explain replications, compute a confidence interval, choose run length and compare designs fairly. **Next:** [[systems-simulation/37-arena-1|37 — Arena 1]].

## Related
<!-- bite: a7e22950-2d64-4f50-b252-d6c068399d93 -->

- Previous: [[systems-simulation/35-verification-and-validation-3|35 — Verification and Validation 3]] — error types, bounds of validity and credibility.
- [[systems-simulation/index|Systems simulation map]]

## About this lesson
<!-- bite: 85e68a88-712c-46f3-9d93-e2c9c03d7dea -->

**Level:** Intermediate. **Covers:** replications, descriptive statistics, confidence intervals and the half-width, hypothesis tests and optimisation, terminating and steady-state runs with warm-up, and the challenges.

**Where it sits:** lesson 36 of 49, the end of part 8 (verification, validation and output analysis).

**Source:** the author's own SSG 517 study notes, sections 1 and 8. The t-based confidence interval formula and both worked numbers are added for this lesson; check the formula against your lecturer's notes.

Brought to standard on 2026-12-14: a question opening line, an everyday-picture bite and numbered terms lists; four formula-first worked examples (descriptive statistics on five replications, the original ten‑replication interval, a fresh twenty‑five‑replication interval, and replication scaling with warm‑up) each pictured from `scripts/diagrams/systems_simulation.py`, the first Seeing bite fixing this lesson's previously lonely confidence‑interval equation; pitfalls extended from four to six, a limits bite, a Previous link in Related, and a worked-problems quiz taking the lesson from 5 to 9 questions.
