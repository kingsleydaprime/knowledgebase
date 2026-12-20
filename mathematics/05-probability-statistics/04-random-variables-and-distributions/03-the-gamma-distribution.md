---
id: 3ae0fcbf-1e64-4fd2-a048-944bb5b1e8eb
---

# The Gamma Distribution

**The gamma distribution models the waiting time until the $\alpha$-th random event, and more generally any positive, right-skewed quantity; it is built on the gamma function, which extends the factorial to non-whole numbers.**

## Before you start
<!-- bite: 120a7b76-1e75-40e7-b399-82a174df09f1 -->

You should have worked through [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01d-continuous-distributions-by-hand|Continuous Distributions by Hand]] (the exponential) and [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01b-moment-generating-functions|Moment-Generating Functions]].

After this lesson you will be able to:

1. evaluate $\Gamma(\alpha)$ with the recursion and $\Gamma(\tfrac12) = \sqrt\pi$;
2. write the gamma pdf and its mean, variance and mgf;
3. find waiting-time probabilities for the $\alpha$-th event using the Poisson link;
4. recognise the exponential and chi-square distributions as special gammas.

## What the gamma function is
<!-- bite: dfd07cae-cd0f-4ef5-9f71-1c8620e4c880 -->

The exponential distribution is the waiting time for one random event. What is the waiting time for the third? Its formula needs a factorial that works for any positive number, not only whole ones.

$\Gamma(\alpha) = \int_0^\infty x^{\alpha - 1}e^{-x}\,dx$ for $\alpha > 0$.

- Integrating by parts gives $\Gamma(\alpha) = (\alpha - 1)\,\Gamma(\alpha - 1)$, and $\Gamma(1) = 1$.
- So for whole numbers, $\Gamma(n) = (n - 1)!$.
- $\Gamma(\tfrac12) = \sqrt\pi$ (substitute $x = z^2/2$ and use the normal integral).

## Worked example 1: evaluating the gamma function
<!-- bite: 6d8a6a93-fbc8-4731-a3ca-bec78f4b9d97 -->

**Formula.** $\Gamma(\alpha) = (\alpha - 1)\Gamma(\alpha - 1)$.

**What we know:** the recursion, $\Gamma(1) = 1$ and $\Gamma(\tfrac12) = \sqrt\pi$. **What we want:** $\Gamma(5)$ and $\Gamma(3.5)$.

**Put in the values.**

- $\Gamma(5) = 4! = \mathbf{24}$.
- $\Gamma(3.5) = 2.5 \times 1.5 \times 0.5 \times \Gamma(\tfrac12) = 1.875\sqrt\pi = \mathbf{3.323}$.

## Seeing worked example 1
<!-- bite: 95d68a97-2dc6-44cf-8838-92ec874b42db -->

![The curve Γ(α) for α from 0.25 to 5, passing through the factorials 0! = 1, 1! = 1, 2! = 2, 3! = 6 and 4! = 24 at α = 1 to 5, and through Γ(½) = √π and Γ(3.5) = 3.323 between them.](../../images/geg413-gamma-function.svg)

## Think of it like this
<!-- bite: 6b997da1-092b-4fad-989e-5352b297717f -->

Think of waiting at a motor park for a bus to fill. Passengers arrive at random. The exponential is the wait for the first passenger; the gamma is the wait until the fourteenth. Waiting for more arrivals makes the wait longer and more spread out, but still skewed: now and then the park is very slow.

Where it stops matching: the gamma also allows a non-whole $\alpha$, such as 2.5, which no count of passengers can be. Then it is simply a flexible shape for skewed positive data such as rainfall.

## The gamma distribution
<!-- bite: e368fb49-f946-4bc2-9508-d7c49d73cc30 -->

$X \sim \text{Gamma}(\alpha, \lambda)$ (shape $\alpha$, rate $\lambda$) has

$f(x) = \dfrac{\lambda^\alpha}{\Gamma(\alpha)}\,x^{\alpha - 1}e^{-\lambda x}$ for $x > 0$,

with mean $\alpha/\lambda$, variance $\alpha/\lambda^2$ and mgf $\big(\tfrac{\lambda}{\lambda - t}\big)^\alpha$.

- $\alpha = 1$ is the **exponential**.
- With whole $\alpha$ it is the **Erlang** distribution: the sum of $\alpha$ independent exponential($\lambda$) times, because the mgf is the exponential's raised to the power $\alpha$.
- **Poisson link.** The $\alpha$-th event comes after $t$ exactly when fewer than $\alpha$ events happen in $[0, t]$, so $P(T_\alpha > t) = \sum_{k=0}^{\alpha - 1} e^{-\lambda t}\dfrac{(\lambda t)^k}{k!}$. No integration needed.

## Worked example 2: waiting for the third request
<!-- bite: 10ae6926-e78f-4fa3-9937-ca0891490208 -->

**Formula.** $P(T_\alpha > t) = \sum_{k<\alpha} e^{-\lambda t}(\lambda t)^k/k!$; mean $\alpha/\lambda$, variance $\alpha/\lambda^2$.

**What we know:** requests reach a server at random at 2 per minute. **What we want:** the mean and variance of the time to the 3rd request, and the probability it takes more than 2 minutes.

**Put in the values.**

- $T_3 \sim \text{Gamma}(3, 2)$: mean $3/2 = \mathbf{1.5}$ min, variance $3/4 = \mathbf{0.75}$.
- In 2 minutes the count is Poisson with mean 4. $P(T_3 > 2) = P(\text{at most 2 requests}) = e^{-4}(1 + 4 + 8) = \mathbf{0.2381}$.

## Seeing worked example 2
<!-- bite: 43821a24-4246-4e2d-89c7-8b3dd0402e6c -->

![Gamma pdfs with rate 2 for α = 1, 2 and 3: the exponential falls from 2, the α = 2 curve peaks at 0.5 minutes, the α = 3 curve at 1 minute. The tail of the α = 3 curve beyond 2 minutes is shaded, area 0.2381.](../../images/geg413-gamma-waiting.svg)

## Worked example 3: a rainfall model
<!-- bite: 8ab5d918-344e-4378-b678-40223da3f4a2 -->

**Formula.** As above.

**What we know:** monthly rainfall (cm) is modelled as Gamma($\alpha = 2$, $\lambda = 0.5$). **What we want:** its mean and variance, and $P(\text{rainfall} \le 2\text{ cm})$.

**Put in the values.**

- Mean $2/0.5 = \mathbf{4}$ cm; variance $2/0.25 = \mathbf{8}$.
- With $\lambda t = 1$: $P(X \le 2) = 1 - e^{-1}(1 + 1) = \mathbf{0.2642}$.

## Worked example 4: chi-square is a gamma
<!-- bite: 4eaff97a-fa05-458e-a708-f7f870c296a4 -->

**Formula.** $\chi^2_k$ (chi-square with $k$ degrees of freedom) is $\text{Gamma}(k/2, \tfrac12)$.

**What we know:** $\chi^2_4 = \text{Gamma}(2, \tfrac12)$. **What we want:** check that its upper 5% point is 9.488, the value in the tables.

**Put in the values:** $P(\chi^2_4 > 9.488) = e^{-4.744}(1 + 4.744) = 5.744 \times 0.008706 = \mathbf{0.0500}$ ✓. The chi-square tables are gamma tail areas.

## Seeing worked examples 3 and 4
<!-- bite: 7541ec24-1da7-418c-9b7c-1ebd5ff11518 -->

![Left, the Gamma(2, 0.5) rainfall pdf with the area up to 2 cm shaded (0.2642). Right, the chi-square pdf with 4 degrees of freedom, the same curve, with the tail beyond 9.488 shaded (0.05).](../../images/geg413-gamma-rain-chi.svg)

## Your turn: the fourth event
<!-- bite: 06f1e4f7-84ca-4ce2-b299-2a3865aa1264 -->

Events occur at random at rate 0.5 per hour. Let $X$ be the time to the 4th event. Find its mean, its variance and $P(X > 4)$.

<details><summary>Check</summary>

$X \sim \text{Gamma}(4, 0.5)$: mean 8 h, variance 16. With $\lambda t = 2$: $P(X > 4) = e^{-2}(1 + 2 + 2 + \tfrac43) = 0.8571$.

</details>

## Common pitfalls
<!-- bite: 7c77d841-208b-4130-ad55-8c7374163c07 -->

1. **Mixing the rate and scale forms.** Some books write $\text{Gamma}(\alpha, \beta)$ with scale $\beta = 1/\lambda$ and mean $\alpha\beta$. Check which one a formula uses.
2. **$\Gamma(n) = n!$.** It is $(n - 1)!$.
3. **Stopping the Poisson sum at $k = \alpha$.** The sum runs from 0 to $\alpha - 1$.
4. **Adding gammas with different rates.** Shapes add only when the rate $\lambda$ is the same.

## Check your understanding
<!-- bite: 7e7d4b94-b6ba-4bac-b2d0-98412169e749 -->

Try each one before you open the answer.

1. <!-- q: exact id="95bac1b7-17e2-4fee-9184-637ca5ba9322" answer="24" sigfigs="2" -->
   What is $\Gamma(5)$?

   <details><summary>Answer</summary>

   $4! = 24$.

   </details>

2. <!-- q: exact id="80819372-88f5-4424-ade4-69ad7c26ff70" answer="0.1991" sigfigs="4" -->
   Calls arrive at a switchboard as a Poisson process at 1.5 a minute. What is the probability that the second call takes more than 2 minutes to arrive?

   <details><summary>Answer</summary>

   The second call is later than 2 minutes exactly when at most one call arrives in 2 minutes. With $\lambda t = 3$: $e^{-3}(1 + 3) = 0.1991$.

   </details>

3. <!-- q: mcq id="b4e76db7-d8fe-4de9-8c1a-2321d7653996" -->
   Which distribution is Gamma(1, $\lambda$)?

   - [x] exponential with rate $\lambda$
   - [ ] Poisson with mean $\lambda$
   - [ ] normal
   - [ ] chi-square with 1 degree of freedom

   <details><summary>Answer</summary>

   With $\alpha = 1$ the pdf is $\lambda e^{-\lambda x}$.

   </details>

4. <!-- q: open id="e7b1792b-1201-45dd-9da1-c076cfadcfd7" -->
   Why is the sum of $n$ independent exponential($\lambda$) times Gamma($n$, $\lambda$)?

   <details><summary>Answer</summary>

   Each has mgf $\lambda/(\lambda - t)$; the sum of independent variables has the product, $(\lambda/(\lambda - t))^n$, which is the Gamma($n$, $\lambda$) mgf.

   </details>

## Before moving on
<!-- bite: 8684daaa-353b-45f9-a2fc-f2bba7e6ab8e -->

You can evaluate $\Gamma(\alpha)$ and work gamma waiting times by the Poisson link. **Next:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/04-covariance-and-correlation|Covariance and Correlation]].

## Related
<!-- bite: 2ed84394-8607-4fea-8b85-3606e676dd09 -->

- [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01d-continuous-distributions-by-hand|Continuous Distributions by Hand]]: the exponential, gamma's first case
- [[mathematics/05-probability-statistics/index|Probability and Statistics map]]

## About this lesson
<!-- bite: bb7e6803-fd18-49a4-8f61-dc9b637367b2 -->

**Level:** Intermediate. **Covers:** the gamma function, the gamma pdf with its moments and mgf, the Erlang and Poisson link, and chi-square as a gamma. **Sources:** the GEG 413 course outline (special distributions); examples written for this lesson.
