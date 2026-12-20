---
id: 41166afb-e2fd-4afe-97b8-cc66a05609aa
---

# Random Variables by Hand

**A random variable gives a number to each outcome of an experiment; its pmf or pdf says how probability is spread over those numbers, and its cdf adds that probability up.**

## Before you start
<!-- bite: 0d4523a6-607f-4dba-8f52-e1952eadf159 -->

You should have read [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions|Random Variables and Distributions]] and be able to integrate polynomials.

After this lesson you will be able to:

1. check a pmf or pdf is valid and find an unknown constant $k$;
2. compute $P(a < X < b)$ and build the cdf $F(x)$, piece by piece if needed;
3. compute $E(X)$, $E(X^2)$, $\operatorname{Var}(X)$ and higher moments about the origin and the mean;
4. find the mode, median and any percentile of a pdf.

## What the pmf, pdf and cdf are
<!-- bite: ba6197a6-aa20-4eb4-8e01-53aad6c5e5dd -->

[[mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions|Random Variables and Distributions]] introduced random variables and the common distributions. Given a formula for one, how do you get probabilities, means and medians out of it? Start with the three functions that describe it.

A **random variable** $X$ assigns a number to each outcome.

- **Discrete:** a **pmf** $p(x) = P(X = x)$ with $p(x) \ge 0$ and $\sum p(x) = 1$.
- **Continuous:** a **pdf** $f(x) \ge 0$ with $\int f(x)\,dx = 1$; probabilities are areas, $P(a < X < b) = \int_a^b f(x)\,dx$, and $P(X = a) = 0$.
- **cdf:** $F(x) = P(X \le x)$, which rises from 0 to 1. For a pdf, $F(x) = \int_{-\infty}^{x} f(t)\,dt$ and $f = F'$; for a pmf, $F$ is a staircase that jumps by $p(x)$ at each value.

## Think of it like this
<!-- bite: 2a2c61c0-71b9-47d8-b0f4-b51ab90b8781 -->

Think of sand spread along a ruler. The pdf is how thick the sand lies at each mark, and the probability of an interval is the sand between two marks: an area. The cdf at $x$ is all the sand to the left of $x$, so it climbs from 0 to 1. A pmf is the same sand piled in heaps at separate marks.

Where it stops matching: a pile of real sand can be any size, but probability sand always totals exactly 1. That rule is how you find an unknown constant $k$.

## Expectation and moments
<!-- bite: 76f6b356-9e67-4b13-8c18-c0d92e1df1a3 -->

- $E(X) = \sum x\,p(x)$ or $\int x f(x)\,dx$: the balance point.
- $E(g(X)) = \sum g(x)p(x)$ or $\int g(x) f(x)\,dx$.
- **Moments about the origin** $\mu'_k = E(X^k)$; **about the mean** $\mu_k = E[(X - \mu)^k]$.
- $\operatorname{Var}(X) = \mu_2 = E(X^2) - [E(X)]^2$. Useful too: $E(X^2) = E[X(X - 1)] + E(X)$.
- $E[(X - c)^2] = \operatorname{Var}(X) + (\mu - c)^2$, so the mean square about $c$ is **smallest at $c = \mu$**, where it equals the variance.

**Mode:** where $f$ is largest ($f' = 0$). **Median $m$:** $F(m) = 0.5$. **$p$-th percentile:** $F(x_p) = p$.

## Worked example 1: a pmf
<!-- bite: 33388469-9342-48de-b348-1d93f1577b17 -->

**Formula.** $E(X) = \sum x p(x)$, $\operatorname{Var}(X) = E(X^2) - [E(X)]^2$.

**What we know:** $X = 0, 1, 2$ with $p = 0.3, 0.6, 0.1$. **What we want:** check it is valid; mean, variance and cdf.

**Put in the values.**

- $0.3 + 0.6 + 0.1 = 1$ ✓.
- $E(X) = 0(0.3) + 1(0.6) + 2(0.1) = \mathbf{0.8}$; $E(X^2) = 0 + 0.6 + 0.4 = 1.0$; $\operatorname{Var}(X) = 1.0 - 0.64 = \mathbf{0.36}$.
- $F(x) = 0$ for $x < 0$; 0.3 on $[0, 1)$; 0.9 on $[1, 2)$; 1 for $x \ge 2$.

## Seeing worked example 1
<!-- bite: cb325392-0bea-41fd-9a36-a4ebc4bf349f -->

![Left, the pmf as three spikes of 0.3, 0.6 and 0.1 at x = 0, 1, 2 with the mean 0.8 marked. Right, the cdf as a staircase at 0, 0.3, 0.9 and 1.](../../images/geg413-rv-pmf.svg)

## Worked example 2: finding k
<!-- bite: 93ca9b28-22ff-491a-a730-eb3e9a250692 -->

**Formula.** $\int f(x)\,dx = 1$ fixes $k$; then integrate for probabilities and moments.

**What we know:** $f(x) = kx(4 - x)$ for $0 \le x \le 4$. **What we want:** $k$, $P(1 < X < 2)$, the mean and the variance.

**Put in the values.**

- $\int_0^4 (4x - x^2)\,dx = 32 - \tfrac{64}{3} = \tfrac{32}{3}$, so $k = \mathbf{\tfrac{3}{32}}$.
- $P(1 < X < 2) = \tfrac{3}{32}\big[2x^2 - \tfrac{x^3}{3}\big]_1^2 = \tfrac{3}{32}\big(\tfrac{16}{3} - \tfrac53\big) = \mathbf{\tfrac{11}{32}} = 0.34375$.
- The pdf is symmetric about 2, so $E(X) = \mathbf{2}$.
- $E(X^2) = \tfrac{3}{32}\int_0^4 (4x^3 - x^4)\,dx = \tfrac{3}{32}(256 - 204.8) = 4.8$, so $\operatorname{Var}(X) = 4.8 - 4 = \mathbf{0.8}$.

## Seeing worked example 2
<!-- bite: 43c8a5a3-7b30-4245-82ed-8d454e60235e -->

![The parabola f(x) = 3x(4 − x)/32 from 0 to 4, peaking at 0.375 at x = 2. The area between 1 and 2 is shaded and equals 11/32; the mean sits at the line of symmetry, x = 2.](../../images/geg413-rv-k.svg)

## Worked example 3: a piecewise pdf and its cdf
<!-- bite: c5208c9b-ca13-490d-b26a-ffd5ea37b3a5 -->

**Formula.** Build $F$ one piece at a time, carrying the area so far into the next piece.

**What we know:** $f(x) = \tfrac14$ on $0 < x < 2$, $\tfrac12$ on $2 < x < 3$, 0 elsewhere. **What we want:** the cdf, the median and the mean.

**Put in the values.**

- Total area $= \tfrac14(2) + \tfrac12(1) = 1$ ✓.
- $F(x) = 0$ for $x < 0$; $F(x) = x/4$ for $0 \le x < 2$; $F(x) = \tfrac12 + \tfrac{x - 2}{2}$ for $2 \le x < 3$; $F(x) = 1$ for $x \ge 3$.
- $F(2) = 0.5$, so the **median is 2**.
- $E(X) = \int_0^2 \tfrac{x}{4}\,dx + \int_2^3 \tfrac{x}{2}\,dx = 0.5 + 1.25 = \mathbf{1.75}$.

## Seeing worked example 3
<!-- bite: 742fc91b-b0d0-468e-826b-ef91c03c53b4 -->

![Left, the pdf as two blocks: height 1/4 from 0 to 2 and height 1/2 from 2 to 3, each of area 1/2. Right, the cdf rising in a straight line to 0.5 at x = 2, then more steeply to 1 at x = 3; the median is 2.](../../images/geg413-rv-piecewise.svg)

## Worked example 4: mode, median and a percentile
<!-- bite: 5b7f4f6f-df62-4332-b335-8970ffad57b2 -->

**Formula.** Mode: $f'(x) = 0$. Median: $F(m) = 0.5$. Percentile: $F(x_p) = p$. Solve the last two by trial or by Newton's method.

**What we know:** $f(x) = 12x^2(1 - x)$ on $[0, 1]$, so $F(x) = 4x^3 - 3x^4$. **What we want:** mean, variance, mode, median and 95th percentile.

**Put in the values.**

- $E(X) = 12\int_0^1 (x^3 - x^4)\,dx = 12\big(\tfrac14 - \tfrac15\big) = \mathbf{0.6}$; $E(X^2) = 12\big(\tfrac15 - \tfrac16\big) = 0.4$; $\operatorname{Var}(X) = \mathbf{0.04}$.
- $f'(x) = 24x - 36x^2 = 0$ at $x = \mathbf{2/3}$ (the mode).
- $4m^3 - 3m^4 = 0.5$ gives $m = \mathbf{0.6143}$.
- $4x^3 - 3x^4 = 0.95$ gives $x_{0.95} = \mathbf{0.9024}$. If $X$ were a tank's daily demand as a fraction of a unit, a tank of 0.9024 would run dry on only 5% of days.

## Seeing worked example 4
<!-- bite: 414ffc38-4dc8-465a-8793-12f131b841bc -->

![The pdf 12x²(1 − x), rising from 0 to a peak at x = 2/3 and falling to 0 at 1. Dashed lines mark the mean 0.6, the median 0.614 and the mode 2/3; the shaded tail beyond 0.902 has area 0.05.](../../images/geg413-rv-percentile.svg)

## Your turn: rainfall
<!-- bite: 9fdcdf84-62b6-429a-a1b2-5f127d86830b -->

A month's rainfall $X$ (hundreds of mm) has pdf $f(x) = \tfrac13$ on $0 < x < 1$, $\tfrac23$ on $1 < x < 2$, and 0 elsewhere. Write down the cdf and find $P(X \le 1.5)$.

<details><summary>Check</summary>

$F(x) = 0$ for $x < 0$; $x/3$ for $0 \le x < 1$; $\tfrac13 + \tfrac{2(x - 1)}{3}$ for $1 \le x < 2$; 1 for $x \ge 2$. $P(X \le 1.5) = F(1.5) = \tfrac13 + \tfrac13 = \tfrac23$.

</details>

## Common pitfalls
<!-- bite: 4945140d-a1f6-4d55-afd3-2bf4da59e4d6 -->

1. **Forgetting the "0 elsewhere" pieces** of a cdf; $F$ must start at 0 and end at 1.
2. **Restarting each piece of a piecewise cdf at 0** instead of adding the area already accumulated.
3. **Treating $f(x)$ as a probability.** Only areas are probabilities; a pdf can exceed 1.
4. **Writing $\operatorname{Var}(X) = E(X^2)$**, forgetting to subtract $[E(X)]^2$.
5. **Finding the mode by $F' = 0$** instead of $f' = 0$.

## Check your understanding
<!-- bite: a042ad1a-4056-47fa-80c0-41e6de9ccce8 -->

Try each one before you open the answer.

1. <!-- q: exact id="f0cebb0c-dbaf-4b8b-8da9-8601fb89fabb" answer="0.1111" sigfigs="4" -->
   A pdf is $f(x) = kx^2$ for $0 \le x \le 3$ and 0 elsewhere. What is $k$ as a decimal?

   <details><summary>Answer</summary>

   $\int_0^3 kx^2\,dx = 9k = 1$, so $k = 1/9 = 0.1111$.

   </details>

2. <!-- q: exact id="9d02b812-5fb7-4b50-a5d9-4fdc4aeaf29a" answer="0.6" sigfigs="1" -->
   $X$ takes the values 0, 1 and 2 with probabilities 0.3, 0.4 and 0.3. What is the variance of $X$?

   <details><summary>Answer</summary>

   $E(X) = 0.4 + 0.6 = 1$ and $E(X^2) = 0.4 + 1.2 = 1.6$, so $\operatorname{Var}(X) = 1.6 - 1^2 = 0.6$.

   </details>

3. <!-- q: mcq id="c061e322-bf87-449b-996d-60698812fb9e" -->
   Which statement about a pdf is true?

   - [ ] $f(x) \le 1$ for every $x$
   - [x] $P(X = a) = 0$ for every $a$
   - [ ] $F(x)$ can decrease
   - [ ] $E(X)$ is where $f$ is largest

   <details><summary>Answer</summary>

   A single point has zero width, so zero area. A pdf can exceed 1, a cdf never decreases, and the largest $f$ is the mode.

   </details>

4. <!-- q: exact id="b52c2e2d-d34b-47e1-8551-c3c318b0299c" answer="0.6667" sigfigs="3" -->
   What is the mode of $f(x) = 12x^2(1 - x)$ on $[0, 1]$?

   <details><summary>Answer</summary>

   $f' = 24x - 36x^2 = 0$ at $x = 2/3 \approx 0.6667$.

   </details>

5. <!-- q: open id="676edb90-a0e1-4172-bfae-74f346175b6e" -->
   Show that $E[(X - c)^2]$ is smallest when $c = E(X)$.

   <details><summary>Answer</summary>

   $E[(X - c)^2] = E[(X - \mu)^2] + 2(\mu - c)E(X - \mu) + (\mu - c)^2 = \operatorname{Var}(X) + (\mu - c)^2$, since $E(X - \mu) = 0$. The last term is zero only at $c = \mu$.

   </details>

## Before moving on
<!-- bite: d37db0c5-190e-4bc4-9ced-126610305704 -->

You can find $k$, build a cdf, and compute moments, the mode, median and percentiles of a distribution. **Next:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01b-moment-generating-functions|Moment-Generating Functions]].

## Related
<!-- bite: 17d92bc4-403f-4fc4-97d1-38efef77a64a -->

- [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions|Random Variables and Distributions]]: what expectation and variance mean
- [[mathematics/05-probability-statistics/geg-413-question-bank|GEG 413 question bank]]: the pdf, cdf and moment questions from the past papers
- [[mathematics/05-probability-statistics/index|Probability and Statistics map]]

## About this lesson
<!-- bite: 3367d69a-54cb-400e-b5bf-109f593aaf85 -->

**Level:** Intermediate. **Covers:** pmf, pdf and cdf; finding a normalising constant; piecewise cdfs; expectation, variance and moments; mode, median and percentiles. **Sources:** the GEG 413 lecture notes on random variables, distribution functions and moments, and the course's past papers.
