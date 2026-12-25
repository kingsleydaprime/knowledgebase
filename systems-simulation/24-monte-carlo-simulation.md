---
id: e374d20d-5572-4e3c-823f-80c634264533
---

# Monte Carlo Simulation

**Monte Carlo simulation uses random numbers to estimate a quantity that is hard to compute directly, by sampling many times and averaging what comes back.**

## Before you start
<!-- bite: 135fbb27-5a41-4c95-8fbe-a8b2f1cd9c8e -->

You should have read [[systems-simulation/23-generating-random-variates|23 — Generating Random Variates]].

After this lesson you will be able to:

1. describe the Monte Carlo pattern and why it is called static;
2. estimate an area under a curve with random numbers;
3. run a news vendor day by hand, and explain how more replications reduce error.

## What Monte Carlo simulation is
<!-- bite: 70c62973-a80e-4fca-930d-cd77c3454a59 -->

[[systems-simulation/23-generating-random-variates|Lesson 23]] turned random numbers into variates. But can throwing random darts measure a curve? It can. The pattern is always the same:

1. Generate random inputs.
2. Compute the result for those inputs.
3. Repeat many times.
4. Average the results.

Time plays no part, so it is called a **static** simulation: there is no clock and no event list. It is the bridge between the two courses. Everything rests on good random numbers ([[systems-simulation/18-random-numbers-1|lesson 18]]–[[systems-simulation/22-testing-random-numbers-2|lesson 22]]) and the right input distributions ([[systems-simulation/29-input-analysis-1|lesson 29]]–[[systems-simulation/31-input-analysis-3|lesson 31]]). In Arena, the same idea is a CREATE, ASSIGN, RECORD, DISPOSE model with many replications.

## Think of it like this
<!-- bite: 82b2d539-31df-4c83-bd9f-6a13d6a5af7a -->

Think of estimating how many sweets fill a jar by scooping handfuls and averaging. One handful tells you almost nothing, but a hundred handfuls, weighed and averaged, pin the total down closely — and quadrupling the scoops only halves the wobble, because each new handful adds information more slowly than the last.

Monte Carlo is that scooping disciplined by random numbers: sample, compute, repeat, average. **Where the analogy stops working.** Scoops from a jar are real sweets with no model behind them, while a Monte Carlo estimate is only as good as the distributions feeding it. Perfect averaging of the wrong distribution still gives the wrong answer, precisely.

## Terms used in Monte Carlo simulation
<!-- bite: 61e3dcdd-c099-46ea-a4dd-9666e0ab11ab -->

1. **Monte Carlo simulation:** This is estimating a hard quantity by sampling random inputs many times and averaging the results.
2. **Replication:** This is one complete random sample and its computed result, one handful in the analogy above.
3. **Static simulation:** This is a simulation with no clock and no event list, where time plays no part.
4. **Sampling error:** This is the remaining wobble in an average because only finitely many replications were made.
5. **Confidence half-width:** This is how far the true average might plausibly lie either side of the estimate, reported with Arena averages.

## Worked example 1: the area under a curve
<!-- bite: 9ed15df6-741c-447b-9e9b-151a85b3e728 -->

**Formula.** Area $\approx (b - a) \times$ average of $f(x)$ over random $x$ in $[a, b]$, with each $x = a + (b - a)R$.

**Knowns:** $f(x) = \sqrt{x}$ from $1$ to $4$; true area $\frac{2}{3}(4^{1.5} - 1) = 14/3 \approx 4.67$. **Want:** the Monte Carlo pattern and its error $=?$

## Worked example 1 continued: area under a curve
<!-- bite: 1bd74b62-a671-4115-bbfd-3d86bd00b6e0 -->

To estimate the area under f(x) from a to b:

1. Draw a random number R and set x = a + (b − a)R, a random point between a and b.
2. Compute f(x).
3. Repeat, and average the f(x) values.
4. Area ≈ (b − a) × average of f(x).

Why it works: the area equals the width times the average height, and averaging random heights estimates the average height.

The textbook example is $\sqrt{x}$ from 1 to 4. The true area is $\frac{2}{3}(4^{1.5} - 1) = 14/3 \approx 4.67$. Twenty replications gave about 4.39. The gap is **sampling error**: twenty random points don't pin down the average height exactly.

## Seeing worked example 1
<!-- bite: 17465ff7-ce7b-4f86-8843-0f37f90e4412 -->

Here are ten random points on that curve.

![The curve square root of x from 1 to 4, with the true area of 4.67 shaded and ten sample points marked on the curve at random x values; their average height times the width of 3 gives the Monte Carlo estimate.](images/ss-monte-carlo-area.svg)

## Worked example 2: a straight line, three darts
<!-- bite: 9411e66e-4ccb-4da5-9337-aa15e724c637 -->

**Formula.** The same area pattern: $x = a + (b-a)R$, area $\approx (b-a) \times$ average $f(x)$.

**Knowns:** $f(x) = x$ from $0$ to $3$; random numbers $0.2$, $0.6$, $0.9$. True area $= 9/2 = 4.5$. **Want:** the three‑dart estimate $=?$

## Worked example 2 continued: high by 0.6 on three points
<!-- bite: 8ec91bee-5eaf-470a-a58f-760f6fa9fbc0 -->

**Put in the values:** $x$ values are $3 \times 0.2 = 0.6$, $1.8$ and $2.7$, and since $f(x) = x$ the heights are the same numbers. Average height $= (0.6 + 1.8 + 2.7)/3 = \mathbf{1.7}$.

Estimate $= 3 \times 1.7 = \mathbf{5.1}$, against the true $4.5$. Two of the three draws landed high, and with only three replications nothing drags the average back — sampling error, not a broken method.

## Seeing worked example 2
<!-- bite: 85529877-470c-4974-8e8f-c52e18e59e81 -->

![The line f of x equals x from 0 to 3 with its true area 4.5 shaded; three sample points at x 0.6, 1.8 and 2.7 have heights averaging 1.7, times the width 3 giving an estimate of 5.1.](images/ss-22-area-line.svg)

## Check your understanding: area by Monte Carlo
<!-- bite: 5dbf5b25-b442-460f-a972-4d4b87bfc7fe -->

Try each one before you open the answer.

1. <!-- q: exact id="80f4ae0f" answer="0.5" -->
   A Monte Carlo area estimate on $[0, 2]$ draws $R = 0.25$. Using $x = a + (b-a)R$, what is $x$?

   <details><summary>Answer</summary>

   $x = 0 + 2 \times 0.25 = \mathbf{0.5}$.

   </details>

2. <!-- q: exact id="5d87708b" answer="9.9" -->
   Estimate the area under $f(x) = x^2$ on $[0, 3]$ from $R = 0.2, 0.5, 0.9$.

   <details><summary>Answer</summary>

   $x = 0.6, 1.5, 2.7$; $f = 0.36, 2.25, 7.29$; average $3.3$. Area $\approx 3 \times 3.3 = \mathbf{9.9}$ (true value 9).

   </details>

3. <!-- q: exact id="44871ffe" answer="8" -->
   Estimate the area under $f(x) = 2x$ on $[1, 3]$ from the two points $x = 1.5$ and $x = 2.5$.

   <details><summary>Answer</summary>

   $f = 3$ and $5$, average $4$. Area $\approx (3 - 1) \times 4 = \mathbf{8}$, exact here because $f$ is a straight line and the points sit symmetrically.

   </details>


## Worked example 3: the news vendor
<!-- bite: 6f57c40a-e11c-48a5-a5ec-aee542b5eae9 -->

A vendor buys newspapers in the morning and sells them through the day. Unsold papers are sold back for scrap. Order too few and you lose sales; order too many and you lose on scrap. Each day:

$$\text{profit} = \text{sales revenue} + \text{salvage} - \text{ordering cost}$$

Say papers cost ₦30, sell for ₦50 and scrap for ₦5. The vendor orders 70. Today's demand, drawn from the table of [[systems-simulation/23-generating-random-variates|lesson 23]] with a random number, is 60.

1. Sales: 60 papers × ₦50 = ₦3,000.
2. Salvage: 10 unsold × ₦5 = ₦50.
3. Cost: 70 × ₦30 = ₦2,100.
4. Profit: 3,000 + 50 − 2,100 = **₦950**.

Repeat for hundreds of random days and average to get the expected daily profit for an order of 70. Do it again for 50, 60 and 80, and the best order size shows itself.

## Seeing worked example 3
<!-- bite: 19ece363-658e-49f8-ab54-4ea8f1364bf6 -->

![One news vendor day with order 70 and demand 60 at prices 50 selling, 5 scrap and 30 cost: sales revenue 3000 plus salvage 50 minus ordering cost 2100 leaves a profit of 950 naira.](images/ss-22-news-vendor.svg)

## Worked example 4: the same vendor, overstocked
<!-- bite: a7784add-458a-4350-92ac-db2d708180d3 -->

**Formula.** $\text{profit} = \min(\text{order}, \text{demand}) \times 50 + \max(\text{order} - \text{demand}, 0) \times 5 - \text{order} \times 30$.

**Knowns:** order $80$, today's demand $45$, prices as in worked example 3. **Want:** today's profit $=?$

## Worked example 4 continued: 35 unsold papers eat the day
<!-- bite: a9a89c46-798e-4ceb-87d1-913ad12dcfac -->

**Put in the values:** sales $45 \times 50 = 2250$; salvage $35 \times 5 = 175$; cost $80 \times 30 = 2400$.

Profit $= 2250 + 175 - 2400 = \mathbf{25}$ naira. Ordering $10$ more than worked example 3 and selling $15$ fewer turned $950$ into $25$: the order‑size search over hundreds of random days is exactly how the best quantity shows itself.

## Seeing worked example 4
<!-- bite: 3a0f6182-6477-4e0b-9d0b-d112bcbbe8ff -->

![One overstocked news vendor day with order 80 and demand 45 at prices 50 selling, 5 scrap and 30 cost: sales revenue 2250 plus salvage 175 minus ordering cost 2400 leaves a profit of only 25 naira.](images/ss-22-news-vendor-over.svg)

## Check your understanding: the news vendor
<!-- bite: 1d7e2a56-f982-438e-b2f5-6eedd44288d7 -->

Try each one before you open the answer.

1. <!-- q: exact id="a2ee0af5" answer="1400" -->
   Papers cost ₦30, sell for ₦50 and scrap for ₦5. The vendor orders 70 and demand is 80. What is the day's profit, in naira?

   <details><summary>Answer</summary>

   Only 70 can be sold: revenue $70 \times 50 = 3500$, salvage $0$, cost $70 \times 30 = 2100$. Profit $= \mathbf{1400}$.

   </details>

2. <!-- q: exact id="00fa8f65" answer="500" -->
   Papers cost ₦30, sell for ₦50 and scrap for ₦5. The vendor orders 70 and demand is 50. What is the profit, in naira?

   <details><summary>Answer</summary>

   Revenue $50 \times 50 = 2500$, salvage $20 \times 5 = 100$, cost $2100$. Profit $= \mathbf{500}$.

   </details>

3. <!-- q: exact id="29d89061" answer="1640" -->
   Papers cost ₦20, sell for ₦40 and scrap for ₦4. The vendor orders 100 and demand is 90. What is the profit, in naira?

   <details><summary>Answer</summary>

   Revenue $90 \times 40 = 3600$, salvage $10 \times 4 = 40$, cost $100 \times 20 = 2000$. Profit $= \mathbf{1640}$.

   </details>


## More replications, less error
<!-- bite: 8d2fba5b-0018-4922-b977-dd2391f56cd5 -->

Each replication is one random sample, so the average wobbles. The error shrinks with the square root of the number of replications: **four times as many replications halve the error**. That is why Arena reports a 95% confidence half-width with every average ([[systems-simulation/36-output-analysis|lesson 36]]): it tells you how much the average might still wobble.

## Common pitfalls
<!-- bite: fc29e83d-11ba-4109-8eb2-0c4a73e00112 -->

1. **Forgetting to multiply by the width.** The area is (b − a) times the average height.
2. **Too few replications.** Twenty samples gave 4.39 for a true 4.67.
3. **Expecting error to fall in proportion.** Doubling replications only cuts error by about 30%; you need four times as many to halve it.
4. **Leaving out salvage.** In the news vendor, unsold papers still earn something.
5. **Averaging prices instead of profits.** Worked examples 3 and 4 differ by demand as well as order-up-to; each day's profit must be computed from its own demand first, then averaged.
6. **Reporting an estimate without its wobble.** An area of $5.1$ from three darts (worked example 2) needs its sampling error beside it, or the third figure looks like knowledge.

That completes randomness. The next part goes back to SSG 418's language for building discrete-event models, GPSS/H, before SSG 517 moves on to building models properly.

## Limits: averaging fixes wobble, not wrongness
<!-- bite: 6659e580-c489-4600-b1f6-88bb05b2047c -->

- **Sampling error shrinks slowly.** Halving it costs four times the replications, so precision is bought at a steeply rising price.
- **The input distributions still rule.** Monte Carlo over guessed demand probabilities returns a precise answer to a guessed problem.
- **Averages hide distributions.** The delivery promise in the quiz needs a percentile of the outcomes, not just their mean; averaging everything into one number throws that away.

## Check your understanding
<!-- bite: 65dddaeb-6116-42a2-9b55-88c3da87b8ba -->

Try each one before you open the answer.

1. <!-- q: exact id="33c80c99" answer="2.333333" sigfigs="2" accept="7/3" -->
   You estimate the area under f(x) = x² from 0 to 2 with three random numbers: 0.5, 0.25 and 0.75. Using x = a + (b − a)R, what is the Monte Carlo estimate?

   <details><summary>Answer</summary>

   About 2.33. The x values are 1, 0.5 and 1.5, giving f(x) = 1, 0.25 and 2.25. Their average is 3.5/3 ≈ 1.167, and times the width 2 gives 2.33. The true area is 8/3 ≈ 2.67; the gap is sampling error.

   </details>

2. <!-- q: exact id="a2c50e6b" answer="1200" accept="1,200|₦1,200|₦1200" -->
   A vendor buys papers at ₦30, sells them at ₦50 and scraps unsold ones for ₦5. She orders 60 and today's demand is 75. What is today's profit, in naira?

   <details><summary>Answer</summary>

   ₦1,200: she can only sell the 60 she has, so revenue is 60 × 50 = 3,000, there are no unsold papers, and the cost is 60 × 30 = 1,800. Profit = 3,000 − 1,800 = 1,200.

   </details>

3. <!-- q: exact id="f92d9bfe" answer="4" -->
   A Monte Carlo estimate from 400 replications has a 95% half-width of ±6. About how many times as many replications would you need to get it down to ±3?

   <details><summary>Answer</summary>

   4 times as many (1,600 replications). Error shrinks with the square root of the number of replications, so halving it needs four times the runs.

   </details>

4. <!-- q: mcq id="8142755e" -->
   Why is Monte Carlo called a static simulation?

   - [ ] It only uses fixed numbers
   - [x] Time plays no role: there is no clock or event list
   - [ ] It can only be run once
   - [ ] It doesn't use random numbers

   <details><summary>Answer</summary>

   Time plays no role. Each replication is a single calculation from random inputs, not a sequence of events over time.

   </details>

5. <!-- q: open id="9f2a7c37" -->
   A delivery company's journey time depends on the weather, which is sunny, rainy or stormy with known probabilities. How would Monte Carlo help it promise delivery times?

   <details><summary>Answer</summary>

   Draw a random weather condition from its probabilities, then a random journey time for that weather, and repeat thousands of times. The results form a distribution of delivery times, so the company can promise a time it meets, say, 95% of the time, rather than just an average.

   </details>

## Check your understanding: worked problems
<!-- bite: eae1ff8c-9ea6-48a5-950e-c77e4fa9ebc9 -->

Sample first, average second, on each calculable one.

1. <!-- q: exact id="c88d29e5" answer="2" -->
   You estimate the area under $f(x) = x$ from $0$ to $2$ with two random numbers: $0.25$ and $0.75$. Using $x = a + (b-a)R$, what is the Monte Carlo estimate?

   <details><summary>Answer</summary>

   Formula: area $\approx (b-a) \times$ average $f(x)$. The $x$ values are $0.5$ and $1.5$, heights the same, averaging $1.0$. Estimate $= 2 \times 1.0 = \mathbf{2}$ — coincidentally the true area, which two darts cannot be trusted to hit.

   </details>

2. <!-- q: exact id="c3b0d715" answer="1800" accept="1,800|₦1,800|₦1800" -->
   A vendor buys papers at ₦30, sells them at ₦50 and scraps unsold ones for ₦5. She orders $90$ and today's demand is $100$. What is today's profit, in naira?

   <details><summary>Answer</summary>

   She sells all $90$ she has: revenue $90 \times 50 = 4500$, no salvage, cost $90 \times 30 = 2700$. Profit $= 4500 - 2700 = \mathbf{1800}$ naira.

   </details>

3. <!-- q: exact id="890ed49b" answer="1600" accept="1,600" -->
   A Monte Carlo estimate from $100$ replications has a $95\%$ half-width of $\pm8$. About how many replications in total would bring it down to $\pm2$?

   <details><summary>Answer</summary>

   Formula: error shrinks with the square root of replications, so quartering the error ($8 \to 2$) needs $4^2 = 16$ times as many: $100 \times 16 = \mathbf{1600}$ replications.

   </details>

4. <!-- q: mcq id="08491117" -->
   Why does averaging thousands of Monte Carlo replications work better than one very long clever calculation on a single random day?

   - [ ] A long day is deterministic, so its answer needs no error term
   - [x] Each replication is an independent sample, so the average's sampling error shrinks as replications grow
   - [ ] Averaging removes the need for input distributions
   - [ ] One long day contains every possible demand at once

   <details><summary>Answer</summary>

   The wobble in one day is sampling error, and independent replications average it down with the square root of their count. The input distributions are still needed for every replication.

   </details>

## Before moving on
<!-- bite: 26a0e10b-f037-4811-a5ed-16225e2ea8aa -->

You can run a Monte Carlo estimate, a news vendor day, and explain how replications cut error. **Next:** [[systems-simulation/25-gpss-1|25 — GPSS/H 1]].

## Related
<!-- bite: 7d01c57b-5673-45b2-8819-ad2c13e6f890 -->

- Previous: [[systems-simulation/23-generating-random-variates|23 — Generating Random Variates]] — turning uniform numbers into the distributions sampled here.
- [[systems-simulation/index|Systems simulation map]]
- [[operations-research/22-simulation|Simulation]] in operations research: Monte Carlo used for decisions.

## About this lesson
<!-- bite: 61fbee73-ef09-45e1-bab3-bb6677b64904 -->

**Level:** Beginner to intermediate. **Covers:** the Monte Carlo pattern, area under a curve, the news vendor problem, and how replications reduce error.

**Where it sits:** lesson 24 of 49, the end of part 4 (random numbers and Monte Carlo).

**Source:** the author's own SSG 418 and SSG 517 study notes, sections G and 4. The news vendor prices and the quiz numbers are added for this lesson; the diagram comes from `scripts/diagrams/systems_simulation.py`.

Brought to standard on 2026-12-14: a question opening line, an everyday-picture bite and a numbered terms list; the square-root area rebuilt as worked example 1 with a three-dart straight-line case as worked example 2, and the news vendor day plus an overstocked day as worked examples 3 and 4 — each pictured from `scripts/diagrams/systems_simulation.py`; pitfalls extended from four to six, a limits bite, a Previous link in Related, and a worked-problems quiz taking the lesson from 5 to 9 questions. The Next hand-off to [[systems-simulation/25-gpss-1|lesson 25]] (GPSS/H 1) is verified against that untouched lesson.
