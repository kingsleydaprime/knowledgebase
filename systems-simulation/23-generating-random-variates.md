---
id: 30cb4298-87d1-4642-95d3-9c129c070e28
---

# Generating Random Variates

**A random variate is a value from the distribution you actually want, made by transforming a uniform random number R between 0 and 1.**

## Before you start
<!-- bite: b01fce26-b645-437d-b229-aa1e11507b52 -->

You should have read [[systems-simulation/22-testing-random-numbers-2|22 — Testing Random Numbers 2]].

After this lesson you will be able to:

1. explain the inverse-transform method and why it works;
2. generate an exponential variate from a random number;
3. generate a value from a discrete table using its cumulative probabilities.

## What a random variate is
<!-- bite: e28b8339-7c45-4cda-b31b-3b1ac18733af -->

[[systems-simulation/18-random-numbers-1|Lesson 18]] to [[systems-simulation/22-testing-random-numbers-2|lesson 22]] made and tested uniform numbers between 0 and 1. But a simulation needs exponential gaps between arrivals, normal service times, demand from a table. How does a number between 0 and 1 become a service time? That step is **random-variate generation**.

This lesson shows the main method, **inverse transform**, for a continuous distribution and for a discrete table. Packages like Arena do it for you, but knowing how it works lets you check them and answer the hand-calculation questions.

## Think of it like this
<!-- bite: b9245658-e635-4eaa-8b7b-b50880a84ebb -->

Think of a raffle wheel whose winning sectors are sized by the prizes: a huge sector for the common small prize, a sliver for the jackpot. Spin it and the pointer is far more likely to land in the huge sector, in exact proportion to its size. The wheel is fair, and still the prizes come out mostly small.

Inverse transform is that wheel drawn on $[0, 1]$. Each value of $R$ lands in a band, and the band's width is exactly the probability of the value it maps to. **Where the analogy stops working.** A raffle wheel gives finitely many prizes, while a continuous distribution has infinitely many values — the bands shrink to points, and $X = F^{-1}(R)$ does the same job continuously.

## Terms used in generating random variates
<!-- bite: c93bb53d-0d55-4997-bc44-c55a886f5b88 -->

1. **Random variate:** This is a value drawn from the distribution you actually want, made by transforming a uniform $R$.
2. **cdf $F(x)$:** This is the probability the value is at most $x$, climbing from $0$ to $1$ over the distribution.
3. **Inverse transform:** This is finding the $x$ with $F(x) = R$, written $X = F^{-1}(R)$.
4. **Cumulative probability:** This is the running total of a discrete table's probabilities, which sets each value's $R$ range.
5. **EXPO(mean):** This is Arena's exponential function, taking the mean $1/\lambda$, not the rate.

## The inverse-transform idea
<!-- bite: eaa972db-f81e-4a96-8b9b-7d78284fbe02 -->

Every distribution has a **cdf**, F(x): the probability the value is x or less. It climbs from 0 to 1. A uniform R also lives between 0 and 1.

So: draw R, then find the x where F(x) = R. In symbols, $X = F^{-1}(R)$. Values of x where F rises steeply (where the distribution is likely) catch a wide band of R, so they come out often. Values where F is flat catch a thin band, so they come out rarely. The result has exactly the distribution F.

## Worked example 1: an exponential gap from R = 0.6
<!-- bite: 5dc8890b-16c9-4b32-a1bf-11959480b3d9 -->

**Formula.** For exponential with rate $\lambda$, $F(x) = 1 - e^{-\lambda x}$, inverted as $X = -(1/\lambda)\ln(1-R)$.

**Knowns:** mean gap $2$ minutes, so $1/\lambda = 2$; $R = 0.6$. **Want:** $X = ?$

## Worked example 1 continued: the exponential distribution
<!-- bite: 720a37b2-98f0-4916-bcc6-797cd5e546c5 -->

The exponential distribution with rate λ (mean 1/λ) has cdf $F(x) = 1 - e^{-\lambda x}$. Setting $1 - e^{-\lambda X} = R$ and solving for X:

$$X = -\frac{1}{\lambda}\ln(1 - R)$$

With a mean gap of 2 minutes (λ = 0.5) and R = 0.6: X = −2 ln(0.4) = 2 × 0.916 = **1.83 minutes**.

## Seeing worked example 1
<!-- bite: 2a44c7a0-f9d8-441e-8a4a-8d22ad2c9b96 -->

Here is that example on the cdf itself.

![The exponential cdf with mean 2 rising from 0 towards 1; a horizontal line from R equal to 0.6 on the vertical axis meets the curve and drops to X equal to 1.83 on the horizontal axis.](images/ss-inverse-transform.svg)

Read the picture from the left: start at R = 0.6 on the vertical axis, go across to the curve, then down. Where you land is the variate.

Because 1 − R is also uniform, some books write $X = -\frac{1}{\lambda}\ln R$. Both are correct; this lesson uses ln(1 − R).

## Worked example 2: a longer mean, a bigger R
<!-- bite: 1d4ab9eb-0f98-4d05-8878-7ce17f0d24c6 -->

**Formula.** The same $X = -(1/\lambda)\ln(1-R)$, read off the cdf instead of computed.

**Knowns:** mean $5$ minutes; $R = 0.8$. **Want:** $X = ?$

## Worked example 2 continued: four fifths up the curve
<!-- bite: b32e7674-8a14-49cb-ad39-aa1ce3a115ad -->

**Put in the values:** $X = -5\ln(0.2) = 5 \times 1.609 \approx \mathbf{8.05}$ minutes.

That is far past the mean of $5$: $80\%$ of exponential gaps are shorter, and the top $20\%$ stretch far into the tail. High $R$ values buy long waits, which is why one unlucky draw can dominate a queue.

## Seeing worked example 2
<!-- bite: ee269ac2-b4d9-488d-9aa0-54629aa128c8 -->

![The exponential cdf with mean 5 rising from 0 towards 1; a horizontal line from R equal to 0.8 meets the curve and drops to X equal to 8.05 minutes, far into the tail because four fifths of the probability sits below it.](images/ss-21-expo-mean5.svg)

## Check your understanding: the exponential by inverse transform
<!-- bite: 53e7caae-2bf5-43e2-9c7a-9040e2fe3b8b -->

Try each one before you open the answer.

1. <!-- q: exact id="ad803123" answer="2.07944" sigfigs="3" -->
   Inter-arrival gaps are exponential with a mean of 3 minutes. Using $X = -(1/\lambda)\ln(1-R)$, what gap does $R = 0.5$ give, in minutes?

   <details><summary>Answer</summary>

   $1/\lambda = 3$, so $X = -3\ln(0.5) = 3 \times 0.693 \approx \mathbf{2.08}$ minutes.

   </details>

2. <!-- q: exact id="4d424843" answer="9.21034" sigfigs="3" -->
   Service times are exponential with rate $\lambda = 0.25$ per minute. What time does $R = 0.9$ give, in minutes?

   <details><summary>Answer</summary>

   $1/\lambda = 4$, so $X = -4\ln(0.1) = 4 \times 2.303 \approx \mathbf{9.21}$ minutes.

   </details>

3. <!-- q: exact id="f637a1ad" answer="1.05361" sigfigs="3" -->
   Breakdown gaps are exponential with a mean of 10 hours. What gap does $R = 0.1$ give, in hours?

   <details><summary>Answer</summary>

   $X = -10\ln(0.9) = 10 \times 0.1054 \approx \mathbf{1.05}$ hours. A small $R$ gives a short gap.

   </details>


## Worked example 3: a discrete table
<!-- bite: c834e602-c76f-48e0-b4e2-0f3be74a7453 -->

A newspaper stand's daily demand follows this table. Build the **cumulative probability** column, then give each demand a range of R.

| Demand | Probability | Cumulative | R range |
| --- | --- | --- | --- |
| 40 | 0.2 | 0.2 | 0.00 ≤ R < 0.20 |
| 50 | 0.5 | 0.7 | 0.20 ≤ R < 0.70 |
| 60 | 0.3 | 1.0 | 0.70 ≤ R < 1.00 |

Draw R = 0.83: it falls in 0.70 to 1.00, so demand is 60. Draw R = 0.15: demand is 40. This is inverse transform for a discrete table: find the first cumulative probability above R.

## Seeing worked example 3
<!-- bite: be194d53-ecc5-4f9a-843f-fefd56f5a781 -->

![The newspaper demand bands on the interval 0 to 1: demand 40 takes width 0.2, demand 50 takes width 0.5 and demand 60 takes width 0.3; R 0.15 lands in the 40 band and R 0.83 lands in the 60 band.](images/ss-21-discrete-bands.svg)

## Worked example 4: a second discrete table, four values
<!-- bite: 8cdbd631-6252-4252-a54d-b939eac9c1a4 -->

**Formula.** Build cumulative probabilities, then take the first cumulative value strictly above $R$.

**Knowns:** values $10$, $20$, $30$, $40$ with probabilities $0.1$, $0.3$, $0.4$, $0.2$. **Want:** the demands for $R = 0.05$ and $R = 0.65$ $=?$

## Worked example 4 continued: two draws, two bands
<!-- bite: 76a9f73b-ebbf-47d5-886a-dd75d7f0d8d6 -->

**Put in the values:** cumulative probabilities are $0.1$, $0.4$, $0.8$, $1.0$, giving $R$ ranges $[0, 0.1)$, $[0.1, 0.4)$, $[0.4, 0.8)$, $[0.8, 1.0)$.

$R = 0.05$ falls in the first range: demand $\mathbf{10}$. $R = 0.65$ falls in the third: demand $\mathbf{30}$.

## Seeing worked example 4
<!-- bite: 52817466-4e24-41f3-b1c1-42e3f9b0b74f -->

![A second demand table as bands on 0 to 1: values 10, 20, 30 and 40 take widths 0.1, 0.3, 0.4 and 0.2; R 0.05 lands in the 10 band and R 0.65 lands in the 30 band.](images/ss-21-discrete-bands-2.svg)

## Check your understanding: discrete tables
<!-- bite: 6e5e808e-a060-449e-a517-c7d27a74112e -->

Try each one before you open the answer.

1. <!-- q: exact id="4b459caf" answer="20" -->
   Demand is 10 (probability 0.3), 20 (0.45) or 30 (0.25). Using ranges $0 \le R < 0.30$, then up to $0.75$, then up to $1$, what demand does $R = 0.62$ give?

   <details><summary>Answer</summary>

   Cumulative: $0.30, 0.75, 1.00$. $0.30 \le 0.62 < 0.75$, so demand is $\mathbf{20}$.

   </details>

2. <!-- q: exact id="74ea321e" answer="30" -->
   Demand is 10 (probability 0.3), 20 (0.45) or 30 (0.25). What demand does $R = 0.80$ give?

   <details><summary>Answer</summary>

   Cumulative: $0.30, 0.75, 1.00$. $0.75 \le 0.80 < 1.00$, so demand is $\mathbf{30}$.

   </details>

3. <!-- q: exact id="b81e957b" answer="2" -->
   A die-like table: 1 (probability 0.1), 2 (0.6), 3 (0.3), with ranges $0 \le R < 0.10$, $0.10 \le R < 0.70$, $0.70 \le R < 1$. What value does $R = 0.10$ give?

   <details><summary>Answer</summary>

   $0.10$ sits at the start of the second range, $0.10 \le R < 0.70$, so the value is $\mathbf{2}$.

   </details>


## In Arena
<!-- bite: 8e27ea1c-d26f-459c-a95c-5d08839c4912 -->

Arena does the transform for you with built-in functions:

1. **EXPO(mean):** exponential with that mean, such as EXPO(5).
2. **UNIF(min, max):** uniform between two values.
3. **NORM(mean, sd):** normal.
4. **TRIA(min, mode, max):** triangular.
5. **DISC(cumulative probability, value, ...):** an empirical table like the newspaper one, written DISC(0.2, 40, 0.7, 50, 1.0, 60).

Note that EXPO takes the **mean**, not the rate λ.

## Common pitfalls
<!-- bite: 6d5d7cbf-9fc8-4dc8-a209-2c0e817221e0 -->

1. **Using the rate where the mean is wanted.** EXPO(5) means a mean of 5, so λ = 0.2.
2. **Using probabilities instead of cumulative ones.** The ranges come from the cumulative column.
3. **Forgetting the minus sign.** ln(1 − R) is negative, and −(1/λ) makes X positive.
4. **Feeding R where 1 − R belongs.** Both are uniform, so the distribution survives, but your hand answers will not match an $\ln R$ version draw by draw; use the form stated in the question.
5. **Reading a discrete band as its probability.** $R = 0.65$ in worked example 4 gives $30$, the value whose band contains it — not $0.65$ of anything.
6. **Trusting a huge X from R near 1.** As $R \to 1$, $\ln(1-R)$ plunges, so one extreme draw can manufacture an absurd gap; check whether the real distribution's tail deserves it.

With uniform numbers turned into any distribution, we can now simulate. The simplest kind of simulation has no clock at all: next lesson is Monte Carlo.

## Limits: the transform is exact, the input is still R
<!-- bite: 81287c71-0f7b-4df4-9ee1-7ffd72ff192b -->

- **Garbage R, garbage variate.** Inverse transform cannot repair biased or correlated uniform numbers; it faithfully transforms whatever stream [[systems-simulation/18-random-numbers-1|lesson 18]]–[[systems-simulation/22-testing-random-numbers-2|lesson 22]] approved.
- **The tail is only as real as the distribution.** Worked example 2's $8.05$ minutes is correct for a true exponential, and fiction if real gaps are bounded.
- **Arena hides the arithmetic.** EXPO, NORM and DISC do this transform internally, so hand checks like this lesson's are how you catch a mean entered where a rate belonged.

## Check your understanding
<!-- bite: 6c0630c4-f8e0-4354-a5cf-480b9ea34a4f -->

Try each one before you open the answer.

1. <!-- q: exact id="d8c115c4" answer="1.150728" sigfigs="2" -->
   Inter-arrival times are exponential with a mean of 4 minutes. Using X = −(1/λ) ln(1 − R), what gap does R = 0.25 give, in minutes?

   <details><summary>Answer</summary>

   About 1.15 minutes. The mean is 4, so 1/λ = 4, and X = −4 ln(0.75) = 4 × 0.2877.

   </details>

2. <!-- q: exact id="1f3a8629" answer="2.079442" sigfigs="2" -->
   Service times are exponential with a mean of 3 minutes. Using X = −(1/λ) ln(1 − R), what service time does R = 0.5 give, in minutes?

   <details><summary>Answer</summary>

   About 2.08 minutes: X = −3 ln(0.5) = 3 × 0.693. R = 0.5 gives the median, which for an exponential is below the mean.

   </details>

3. <!-- q: exact id="3a127627" answer="50" -->
   Daily demand is 40 with probability 0.2, 50 with probability 0.5 and 60 with probability 0.3. Using cumulative probabilities in that order, what demand does R = 0.55 give?

   <details><summary>Answer</summary>

   50. The cumulative probabilities are 0.2, 0.7 and 1.0. R = 0.55 is at least 0.2 but below 0.7, so it falls in the band for 50.

   </details>

4. <!-- q: mcq id="06cc7a52" -->
   In Arena, a process time is written EXPO(6). What is its rate λ?

   - [ ] 6 per minute
   - [x] 1/6 per minute
   - [ ] 36 per minute
   - [ ] 0.6 per minute

   <details><summary>Answer</summary>

   1/6 per minute. EXPO takes the mean, which is 1/λ.

   </details>

5. <!-- q: open id="8cc6c896" -->
   Explain in words why the inverse-transform method gives values with the right distribution.

   <details><summary>Answer</summary>

   R is equally likely anywhere in [0, 1]. Mapping R back through the cdf sends each band of R to the values of x where the cdf rises over that band. Where the distribution is likely, the cdf is steep, so a wide band of R lands there and those values come out often; where it is unlikely, the cdf is flat and few R land there.

   </details>

## Check your understanding: worked problems
<!-- bite: 4a4e00b1-b25b-40f3-9fe7-584ae15585e6 -->

Formula first, then the values, on each calculable one.

1. <!-- q: exact id="2572b265" answer="4.158883" sigfigs="2" -->
   Service times are exponential with a mean of $6$ minutes. Using $X = -(1/\lambda)\ln(1-R)$, what service time does $R = 0.5$ give, in minutes?

   <details><summary>Answer</summary>

   Formula: $1/\lambda = 6$, so $X = -6\ln(0.5) = 6 \times 0.693 \approx \mathbf{4.16}$ minutes — the median, below the mean $6$ as exponentials dictate.

   </details>

2. <!-- q: exact id="5704853f" answer="25" -->
   A demand table gives $5$ with probability $0.25$, $15$ with probability $0.5$ and $25$ with probability $0.25$. Using cumulative probabilities in that order, what demand does $R = 0.8$ give?

   <details><summary>Answer</summary>

   Cumulative probabilities are $0.25$, $0.75$, $1.0$, so bands are $[0, 0.25)$, $[0.25, 0.75)$, $[0.75, 1.0)$. $R = 0.8$ lands in the last band: demand $\mathbf{25}$.

   </details>

3. <!-- q: exact id="074448a8" answer="0.125" accept="1/8" -->
   In Arena a process time is written EXPO(8). What is its rate $\lambda$, per minute?

   <details><summary>Answer</summary>

   Formula: EXPO takes the mean, and $\lambda = 1/\text{mean} = 1/8 = \mathbf{0.125}$ per minute.

   </details>

4. <!-- q: mcq id="57137992" -->
   A student computes an exponential variate with $X = -(1/\lambda)\ln R$ and gets positive values with the right shape. Why does this also work?

   - [ ] $\ln R$ is positive, and the minus sign cancels it
   - [x] $1 - R$ is uniform when $R$ is, so $\ln R$ and $\ln(1-R)$ generate the same distribution from different draws
   - [ ] The exponential cdf is symmetric, so both forms coincide
   - [ ] It only works when $R$ is exactly $0.5$

   <details><summary>Answer</summary>

   If $R$ is uniform on $[0, 1]$, so is $1 - R$, with the bands reversed. Both formulas therefore produce exponential variates; they just pair different $R$ values with the same $X$, so hand answers must use the form the question states.

   </details>

## Before moving on
<!-- bite: 30e5fdf7-2b82-4176-9122-00849c96e5bd -->

You can generate exponential and discrete variates by inverse transform, and read Arena's distribution functions. **Next:** [[systems-simulation/24-monte-carlo-simulation|24 — Monte Carlo Simulation]].

## Related
<!-- bite: 43786dc3-e60d-4783-b8e6-6abd2bb9d1c9 -->

- Previous: [[systems-simulation/22-testing-random-numbers-2|22 — Testing Random Numbers 2]] — chi-square, autocorrelation, and why one failure proves little.
- [[systems-simulation/index|Systems simulation map]]

## About this lesson
<!-- bite: b5dbdc5a-8f4a-47c4-8f32-5f8757c24380 -->

**Level:** Intermediate. **Covers:** random variates, the inverse-transform idea, the exponential formula, discrete tables with cumulative probabilities, and Arena's distribution functions.

**Where it sits:** in part 4 (random numbers and Monte Carlo).

**Source:** the author's own SSG 517 study notes, sections 4 and 8. The discrete table example is added for this lesson; the diagram comes from `scripts/diagrams/systems_simulation.py`.

Brought to standard on 2026-12-14: a question opening line, an everyday-picture bite and a numbered terms list; the exponential example rebuilt as worked example 1 with a mean-5 tail case as worked example 2, and the newspaper table plus a second four-value table as worked examples 3 and 4 — each pictured from `scripts/diagrams/systems_simulation.py`; pitfalls extended from three to six, a limits bite, a Previous link in Related, and a worked-problems quiz taking the lesson from 5 to 9 questions.
