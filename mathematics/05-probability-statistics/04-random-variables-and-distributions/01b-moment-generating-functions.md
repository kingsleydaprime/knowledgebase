---
id: 48042b19-c03d-464e-b92e-a731c508dba9
---

# Moment-Generating Functions

**The moment-generating function of $X$ is $M(t) = E(e^{tX})$, one function whose derivatives at $t = 0$ give every moment of $X$.**

## Before you start
<!-- bite: 0f20551f-7fdd-4ca2-a856-8a50d73b0edc -->

You should have worked through [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01a-random-variables-by-hand|Random Variables by Hand]] and be able to differentiate exponentials.

After this lesson you will be able to:

1. write down the mgf of a pmf or pdf;
2. get $E(X)$, $E(X^2)$ and the variance from $M'(0)$ and $M''(0)$;
3. derive the mgfs of the binomial, Poisson, geometric, exponential and normal distributions;
4. recognise a distribution from its mgf, and find the distribution of a sum of independent variables.

## What the mgf is
<!-- bite: 775e242a-5c6f-4f60-a056-d3e74c6d607a -->

Finding $E(X)$, $E(X^2)$ and $E(X^3)$ one integral at a time is slow. Can one calculation give them all?

$M_X(t) = E(e^{tX})$, that is $\sum e^{tx}p(x)$ or $\int e^{tx}f(x)\,dx$, for $t$ near 0.

Expanding $e^{tX} = 1 + tX + \tfrac{t^2X^2}{2!} + \cdots$ gives $M(t) = 1 + E(X)t + E(X^2)\tfrac{t^2}{2!} + \cdots$, so:

- $M(0) = 1$ always (a quick check);
- $M'(0) = E(X)$, $M''(0) = E(X^2)$, and in general $M^{(n)}(0) = E(X^n)$;
- $\operatorname{Var}(X) = M''(0) - [M'(0)]^2$.

## Think of it like this
<!-- bite: 0df7758a-27a8-4dde-896d-feacf43e41b4 -->

Think of a zipped folder on a computer: one small file holding many documents, each of which comes out when you unzip it. The mgf is the zip for a distribution's moments. Differentiating once at $t = 0$ unzips the mean; twice unzips $E(X^2)$; and so on.

Where it stops matching: any folder can be zipped, but not every distribution has an mgf; for some, $E(e^{tX})$ is infinite for every $t > 0$.

## Three properties that make it useful
<!-- bite: 662de446-54e5-4c68-ab98-a4f825e0b4ba -->

1. **Uniqueness.** Two distributions with the same mgf (near $t = 0$) are the same distribution. So recognising an mgf identifies the distribution.
2. **Sums.** If $X$ and $Y$ are independent, $M_{X+Y}(t) = M_X(t)\,M_Y(t)$.
3. **Linear change.** $M_{aX+b}(t) = e^{bt}M_X(at)$.

| Distribution | mgf $M(t)$ | Mean | Variance |
| :--- | :--- | :--- | :--- |
| Binomial $(n, p)$, $q = 1 - p$ | $(pe^t + q)^n$ | $np$ | $npq$ |
| Poisson $(\lambda)$ | $e^{\lambda(e^t - 1)}$ | $\lambda$ | $\lambda$ |
| Geometric $(p)$, $x = 1, 2, \dots$ | $\dfrac{pe^t}{1 - qe^t}$ | $1/p$ | $q/p^2$ |
| Exponential $(\lambda)$ | $\dfrac{\lambda}{\lambda - t}$, $t < \lambda$ | $1/\lambda$ | $1/\lambda^2$ |
| Normal $(\mu, \sigma^2)$ | $e^{\mu t + \sigma^2t^2/2}$ | $\mu$ | $\sigma^2$ |

## Worked example 1: moments from a pmf
<!-- bite: 0aa35023-d8df-4113-94c0-93eb61902ca8 -->

**Formula.** $M(t) = \sum e^{tx}p(x)$; $E(X) = M'(0)$, $E(X^2) = M''(0)$.

**What we know:** $X = 0, 1, 2$ with $p = 0.2, 0.5, 0.3$. **What we want:** the mgf, mean and variance.

**Put in the values.**

- $M(t) = 0.2 + 0.5e^t + 0.3e^{2t}$; $M(0) = 1$ ✓.
- $M'(t) = 0.5e^t + 0.6e^{2t}$, so $E(X) = M'(0) = \mathbf{1.1}$.
- $M''(t) = 0.5e^t + 1.2e^{2t}$, so $E(X^2) = 1.7$ and $\operatorname{Var}(X) = 1.7 - 1.21 = \mathbf{0.49}$.

## Seeing worked example 1
<!-- bite: c505f4de-6c20-4f67-9219-86e0dfecaca9 -->

![The curve M(t) = 0.2 + 0.5eᵗ + 0.3e²ᵗ through (0, 1), with its tangent at t = 0 of slope 1.1, which is E(X).](../../images/geg413-mgf-tangent.svg)

## Worked example 2: the binomial mgf
<!-- bite: b4380c8a-ec24-4f46-95bb-52cc43c31b68 -->

**Formula.** $M(t) = \sum_{x=0}^{n} e^{tx}\binom{n}{x}p^xq^{n-x}$.

**What we know:** $X \sim$ binomial $(n, p)$. **What we want:** its mgf, mean and variance; then identify $M(t) = (0.3e^t + 0.7)^8$.

**Put in the values.**

- $M(t) = \sum \binom{n}{x}(pe^t)^x q^{n-x} = (pe^t + q)^n$ by the binomial theorem.
- $M'(t) = npe^t(pe^t + q)^{n-1}$, so $E(X) = np$. Differentiating again, $M''(0) = np + n(n - 1)p^2$, so $\operatorname{Var}(X) = np + n(n-1)p^2 - n^2p^2 = np(1 - p)$.
- $(0.3e^t + 0.7)^8$ is binomial with $n = 8$, $p = 0.3$: mean $\mathbf{2.4}$, variance $8(0.3)(0.7) = \mathbf{1.68}$.

## Worked example 3: Poisson, and a sum of Poissons
<!-- bite: 5f83a723-bb9d-46fb-9ce1-325beb094ad5 -->

**Formula.** $M(t) = \sum e^{tx}\dfrac{e^{-\lambda}\lambda^x}{x!}$; for independent sums, multiply.

**What we know:** $X \sim$ Poisson(2) and $Y \sim$ Poisson(3), independent. **What we want:** the Poisson mgf and its mean and variance; the distribution of $X + Y$.

**Put in the values.**

- $M(t) = e^{-\lambda}\sum \dfrac{(\lambda e^t)^x}{x!} = e^{-\lambda}e^{\lambda e^t} = e^{\lambda(e^t - 1)}$.
- $M'(t) = \lambda e^tM(t)$, so $E(X) = \lambda$; $M''(0) = \lambda + \lambda^2$, so $\operatorname{Var}(X) = \lambda$.
- $M_{X+Y}(t) = e^{2(e^t-1)}e^{3(e^t-1)} = e^{5(e^t-1)}$: $X + Y \sim$ **Poisson(5)**.

## Seeing worked examples 2 and 3
<!-- bite: 5c30051c-d5d4-4fd6-9c22-23c6f1c90314 -->

![Left, the binomial pmf for n = 8 and p = 0.3, peaking at 2 with mean 2.4. Right, the normal curve with mean 3 and variance 16 identified in worked example 4.](../../images/geg413-mgf-identify.svg)

![Bars for Poisson(2), Poisson(3) and Poisson(5). The Poisson(5) bars are exactly what you get by adding independent Poisson(2) and Poisson(3) counts.](../../images/geg413-mgf-poisson-sum.svg)

## Worked example 4: continuous mgfs
<!-- bite: 34408bdb-4006-4850-8e64-2cc613ddf72b -->

**Formula.** $M(t) = \int e^{tx}f(x)\,dx$.

**What we know:** $X \sim$ exponential with $f(x) = \lambda e^{-\lambda x}$, $x > 0$; and an unknown $Y$ with $M_Y(t) = e^{3t + 8t^2}$. **What we want:** the exponential mgf and moments; the distribution of $Y$.

**Put in the values.**

- $M(t) = \lambda\int_0^\infty e^{-(\lambda - t)x}\,dx = \dfrac{\lambda}{\lambda - t}$ for $t < \lambda$.
- $M'(t) = \lambda(\lambda - t)^{-2}$ gives $E(X) = 1/\lambda$; $M''(0) = 2/\lambda^2$ gives $\operatorname{Var}(X) = 1/\lambda^2$.
- $e^{3t + 8t^2}$ matches $e^{\mu t + \sigma^2t^2/2}$ with $\mu = 3$ and $\sigma^2/2 = 8$: $Y \sim$ **normal with $\mu = 3$, $\sigma^2 = 16$**.

## Worked example 5: a fair bet
<!-- bite: ba04fa03-682c-47f9-a231-72d860def394 -->

**Formula.** $M(t) = \sum e^{tx}p(x)$; read the moments off the Taylor series.

**What we know:** $X = +1$ or $-1$ with probability $\tfrac12$ each (win or lose ₦1). **What we want:** the mgf; show the odd moments are 0 and the even moments are 1.

**Put in the values:** $M(t) = \tfrac12e^t + \tfrac12e^{-t} = \cosh t = 1 + \dfrac{t^2}{2!} + \dfrac{t^4}{4!} + \cdots$. Matching with $\sum E(X^n)\,t^n/n!$: every odd coefficient is 0, so $E(X^{2k+1}) = \mathbf 0$, and every even one is $1/(2k)!$, so $E(X^{2k}) = \mathbf 1$. (Directly: $X^2 = 1$ always.)

## Seeing worked example 5
<!-- bite: b7a991c9-aac3-4161-b803-d229441f341c -->

![The curve cosh t, symmetric about t = 0 with minimum 1, and its first two Taylor terms 1 + t²/2!. Only even powers appear.](../../images/geg413-mgf-cosh.svg)

## Your turn: the geometric distribution
<!-- bite: 631bcce9-49de-4abb-b4b6-fbc6f9ba8636 -->

$X$ is the trial on which the first success happens, with $P(X = x) = q^{x-1}p$. Derive $M(t)$ and use it to find $E(X)$ when $p = 0.25$.

<details><summary>Check</summary>

$M(t) = \sum_{x \ge 1} e^{tx}q^{x-1}p = pe^t\sum_{k \ge 0}(qe^t)^k = \dfrac{pe^t}{1 - qe^t}$ for $qe^t < 1$. $M'(0) = \dfrac{p(1 - q) + pq}{(1 - q)^2} = \dfrac{1}{p}$, so $E(X) = 4$. (The variance is $q/p^2 = 12$.)

</details>

## Common pitfalls
<!-- bite: 6729f98f-fb0a-474a-9bdd-d3651cf2263f -->

1. **Forgetting to set $t = 0$** after differentiating.
2. **Taking $M''(0)$ as the variance.** It is $E(X^2)$; subtract $[M'(0)]^2$.
3. **Multiplying mgfs of dependent variables.** The product rule needs independence.
4. **Ignoring where the mgf exists:** the exponential's needs $t < \lambda$.
5. **Mixing up the normal's $\sigma^2t^2/2$:** in $e^{3t + 8t^2}$, $\sigma^2 = 16$, not 8.

## Check your understanding
<!-- bite: 2a03c45d-0000-45e9-b807-82abc3e7ab55 -->

Try each one before you open the answer.

1. <!-- q: exact id="f1f3cbbb-9575-4141-bd00-dc0208f57c25" answer="1.5" sigfigs="2" -->
   A random variable has $M'(0) = 2$ and $M''(0) = 5.5$. What is its variance?

   <details><summary>Answer</summary>

   $M''(0) - [M'(0)]^2 = 5.5 - 4 = 1.5$.

   </details>

2. <!-- q: mcq id="b96de6f9-9e9c-4df6-afd1-3295f933b679" -->
   $M(t) = (0.5e^t + 0.5)^{10}$. Which distribution is it?

   - [x] binomial with $n = 10$, $p = 0.5$
   - [ ] Poisson with $\lambda = 5$
   - [ ] geometric with $p = 0.5$
   - [ ] normal with mean 5

   <details><summary>Answer</summary>

   It has the form $(pe^t + q)^n$.

   </details>

3. <!-- q: exact id="14be121a-2862-4391-aadb-306f4a93e647" answer="16" sigfigs="2" -->
   $M_Y(t) = e^{3t + 8t^2}$. What is $\operatorname{Var}(Y)$?

   <details><summary>Answer</summary>

   $\sigma^2/2 = 8$, so $\sigma^2 = 16$.

   </details>

4. <!-- q: mcq id="20bf36df-fb65-4e4e-a7bf-4d8366f1dc58" -->
   $X \sim$ Poisson(1.5) and $Y \sim$ Poisson(2.5) are independent. What is $X + Y$?

   - [ ] Poisson(3.75)
   - [x] Poisson(4)
   - [ ] binomial
   - [ ] not Poisson

   <details><summary>Answer</summary>

   $e^{1.5(e^t-1)}e^{2.5(e^t-1)} = e^{4(e^t-1)}$.

   </details>

5. <!-- q: open id="5f74eb98-1fb7-42b7-9c92-917807cb6091" -->
   Why is $M(0) = 1$ for every random variable?

   <details><summary>Answer</summary>

   $M(0) = E(e^{0}) = E(1) = 1$: it is the total probability.

   </details>

## Before moving on
<!-- bite: d081ab43-5543-432e-9a85-496da4f4f3f4 -->

You can build an mgf, pull moments from it, and identify distributions and sums with it. **Next:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01c-discrete-distributions-by-hand|Discrete Distributions by Hand]].

## Related
<!-- bite: 7ea9549a-163d-4926-bcd4-185bfcd5c920 -->

- [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions|Random Variables and Distributions]]: the mechanisms behind each distribution
- [[mathematics/05-probability-statistics/geg-413-question-bank|GEG 413 question bank]]: the mgf questions from the past papers
- [[mathematics/05-probability-statistics/index|Probability and Statistics map]]

## About this lesson
<!-- bite: fd36794c-5670-4e07-85fb-2b8fc2865698 -->

**Level:** Intermediate. **Covers:** the definition of the mgf, moments by differentiation, the mgfs of five standard distributions, identification by uniqueness, and sums of independent variables. **Sources:** the GEG 413 lecture notes on moments and the course's past papers.
