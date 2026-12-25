---
id: 66740cff-e709-4c67-8651-936adcec4781
---

# Continuous Distributions by Hand

**The uniform, exponential and normal distributions model measured quantities: a value equally likely anywhere in a range, a waiting time with no memory, and a measurement scattered symmetrically about its mean.**

## Before you start
<!-- bite: 00c27a9a-0d23-4f15-9880-7d9ba465ec59 -->

You should have worked through [[mathematics/05-probability-statistics/04-random-variables-and-distributions/04-discrete-distributions-by-hand|Discrete Distributions by Hand]], and [[mathematics/05-probability-statistics/04-random-variables-and-distributions/02-random-variables-by-hand|Random Variables by Hand]] for integrating a pdf.

After this lesson you will be able to:

1. compute probabilities, means and variances for the uniform and exponential distributions;
2. use the memoryless property of the exponential;
3. standardise a normal variable, read $\Phi$ from a table, and find a percentile;
4. show the normal pdf integrates to 1;
5. combine one component's survival probability into "all of $n$" and "at least one" answers.

## What the three distributions describe
<!-- bite: 2e3c53cb-730f-4457-a0df-673f93e371f5 -->

[[mathematics/05-probability-statistics/04-random-variables-and-distributions/04-discrete-distributions-by-hand|Lesson 04]] handled counts. What about quantities measured on a scale, such as a waiting time or a lifetime, where any value in a range can occur?

| Name | pdf | cdf or tail | Mean | Variance |
| :--- | :--- | :--- | :--- | :--- |
| Uniform $(a, b)$ | $\dfrac{1}{b - a}$ on $[a, b]$ | $F(x) = \dfrac{x - a}{b - a}$ | $\dfrac{a + b}{2}$ | $\dfrac{(b - a)^2}{12}$ |
| Exponential $(\lambda)$ | $\lambda e^{-\lambda x}$, $x \ge 0$ | $P(X > x) = e^{-\lambda x}$ | $1/\lambda$ | $1/\lambda^2$ |
| Normal $(\mu, \sigma^2)$ | $\dfrac{1}{\sigma\sqrt{2\pi}}e^{-(x-\mu)^2/2\sigma^2}$ | $\Phi\!\big(\tfrac{x - \mu}{\sigma}\big)$ | $\mu$ | $\sigma^2$ |

**Memoryless:** for the exponential, $P(X > s + t \mid X > s) = e^{-\lambda t} = P(X > t)$. A component that has survived so far is as good as new; that is the right model for random (not wear-out) failures.

**Standardising:** $Z = (X - \mu)/\sigma$ is normal with mean 0 and SD 1. Use $\Phi(-z) = 1 - \Phi(z)$, and remember $\Phi(1.645) = 0.95$ and $\Phi(1.96) = 0.975$.

## Think of it like this
<!-- bite: a522a6bb-d181-41c8-a9d7-eb6b85c85096 -->

Think of waiting at a bus stop. If buses come exactly every 20 minutes and you arrive at a random moment, any wait from 0 to 20 minutes is equally likely: uniform. If buses come completely at random, the time you have already waited tells you nothing about how much longer you will wait: exponential. The heights of the people in the queue cluster around an average, with very tall and very short equally rare: normal.

Where it stops matching: real buses are neither perfectly regular nor perfectly random; each model is an idealisation to check against data.

## Worked example 1: uniform waiting time
<!-- bite: 1b50110a-f2ef-4b91-8050-6db321c0c8ac -->

**Formula.** $P(c < X < d) = \dfrac{d - c}{b - a}$.

**What we know:** buses come every 15 minutes, and you arrive at a random time, so your wait is uniform on $[0, 15]$. **What we want:** $P(5 < X < 10)$, mean and variance.

**Put in the values:** $P = 5/15 = \mathbf{\tfrac13}$; mean $= \mathbf{7.5}$ min; variance $= 15^2/12 = \mathbf{18.75}$.

## Worked example 2: exponential lifetime
<!-- bite: 16934342-4541-4718-8cb2-75d85d96d144 -->

**Formula.** $P(X > x) = e^{-x/\theta}$ with mean $\theta = 1/\lambda$; median $= \theta\ln 2$.

**What we know:** a fan's lifetime is exponential with mean 2000 h. **What we want:** $P(\text{lasts over 3000 h})$; the same given it has lasted 1000 h; the median.

**Put in the values.**

- $P(X > 3000) = e^{-1.5} = \mathbf{0.2231}$.
- $P(X > 3000 \mid X > 1000) = e^{-1.5}/e^{-0.5} = e^{-1} = \mathbf{0.3679}$, the same as a new fan lasting 2000 h.
- Median: $e^{-m/2000} = 0.5$, so $m = 2000\ln 2 = \mathbf{1386.3}$ h, below the mean because of the long right tail.

## Seeing worked examples 1 and 2
<!-- bite: 17a55b5f-5a1c-47b6-88d9-ecf895d9f43a -->

![Left, the uniform pdf of height 1/15 on 0 to 15, with the middle third from 5 to 10 shaded. Right, the exponential pdf with mean 2000 hours, its tail beyond 3000 shaded (0.2231) and the median at 1386 hours.](../../images/geg413-cont-unif-exp.svg)

## Worked example 3: normal probabilities and a percentile
<!-- bite: 981e653e-e0da-4b2f-bb0b-f215bc0981b4 -->

**Formula.** $P(c < X < d) = \Phi\!\big(\tfrac{d - \mu}{\sigma}\big) - \Phi\!\big(\tfrac{c - \mu}{\sigma}\big)$; $x_p = \mu + z_p\sigma$.

**What we know:** resistor values are normal with $\mu = 100\ \Omega$, $\sigma = 2\ \Omega$. **What we want:** $P(97 < X < 104)$ and the value exceeded by only 5%.

**Put in the values.**

- $z = -1.5$ and $2$: $\Phi(2) - \Phi(-1.5) = 0.97725 - 0.06681 = \mathbf{0.9104}$.
- $x_{0.95} = 100 + 1.645(2) = \mathbf{103.29}\ \Omega$.

## Seeing worked example 3
<!-- bite: 9e04923f-9bed-4331-b661-abb5006eaee8 -->

![The normal curve with mean 100 and SD 2, shaded from 97 to 104 (area 0.9104), with the 95th percentile at 103.29 marked.](../../images/geg413-cont-normal.svg)

## Why the normal pdf integrates to 1
<!-- bite: 1380b8ce-a09e-4a24-971b-50298ccf055a -->

Let $I = \int_{-\infty}^{\infty} e^{-z^2/2}\,dz$. Then $I^2 = \int\!\!\int e^{-(x^2 + y^2)/2}\,dx\,dy$. In polar coordinates ($x^2 + y^2 = r^2$, $dx\,dy = r\,dr\,d\theta$):

$I^2 = \int_0^{2\pi}\!\!\int_0^\infty e^{-r^2/2}\,r\,dr\,d\theta = 2\pi\big[-e^{-r^2/2}\big]_0^\infty = 2\pi$.

So $I = \sqrt{2\pi}$ and $\dfrac{1}{\sqrt{2\pi}}\int e^{-z^2/2}\,dz = 1$. Substituting $z = (x - \mu)/\sigma$ gives the general case.

## Worked example 4: several independent components
<!-- bite: e7d295a0-449f-47e7-8601-7cdc7ff2838f -->

**Formula.** One unit: $p = P(X > t) = \int_t^\infty f(x)\,dx$. For $n$ independent units: all survive $p^n$; at least one fails $1 - p^n$; number failing is binomial $(n, 1 - p)$.

**What we know:** a bulb's lifetime (thousand hours) has $f(x) = \tfrac38x^2$ on $[0, 2]$. A fitting holds four bulbs. **What we want:** $P(\text{a bulb lasts beyond 1500 h})$, $P(\text{all four do})$, $P(\text{at least one fails before 1500 h})$.

**Put in the values.**

- $F(x) = x^3/8$, so $p = 1 - 1.5^3/8 = 1 - 0.421875 = \mathbf{0.578125}$.
- All four: $0.578125^4 = \mathbf{0.1117}$.
- At least one fails: $1 - 0.1117 = \mathbf{0.8883}$.

## Seeing worked example 4
<!-- bite: 77eaea0a-fe01-4ff5-ac28-0dd5fef5cf28 -->

![Left, the pdf 3x²/8 rising from 0 to 2 with the area beyond 1.5 shaded (0.578). Right, four boxes of 0.578, multiplied to 0.1117 for all four surviving; at least one fails with probability 0.8883.](../../images/geg413-cont-bulbs.svg)

## Your turn: uniform on [2, 10]
<!-- bite: 57260fb9-41b4-4744-97b2-cb2e06d1965d -->

$X$ is uniform on $[2, 10]$. Write its pdf and find $P(4 \le X \le 7)$, the mean and the variance.

<details><summary>Check</summary>

$f(x) = 1/8$ on $[2, 10]$. $P = 3/8$. Mean $= 6$. Variance $= 8^2/12 = 16/3 = 5.33$.

</details>

## Common pitfalls
<!-- bite: d7cb70b1-04c0-4f66-833c-9af36d87037e -->

1. **Using $\lambda$ for the mean** of the exponential; the mean is $1/\lambda$.
2. **Forgetting to standardise** before looking up $\Phi$.
3. **Reading $\Phi(-z)$ from a table that only has positive $z$** without using $1 - \Phi(z)$.
4. **Applying memorylessness to wear-out lifetimes.** Only the exponential has it.
5. **Adding probabilities for "all four survive"**; independent events multiply.

## Check your understanding
<!-- bite: 4e7cabd5-809b-4970-a2fc-d7a3df7dfb18 -->

Try each one before you open the answer.

1. <!-- q: exact id="01f08383-6a60-426e-a1b4-69afe34fe597" answer="0.4493" sigfigs="4" -->
   A fan's lifetime is exponential with mean 5000 hours. What is the probability that it lasts more than 4000 hours?

   <details><summary>Answer</summary>

   $P(X > 4000) = e^{-4000/5000} = e^{-0.8} = 0.4493$.

   </details>

2. <!-- q: mcq id="b6842075-b579-4bb8-b8a1-ed73fc5f9bd2" -->
   A component's lifetime is exponential. It has already run 500 h. The probability it runs another 200 h is:

   - [ ] smaller than for a new component
   - [x] the same as for a new component
   - [ ] larger than for a new component
   - [ ] impossible to say without the mean

   <details><summary>Answer</summary>

   The exponential is memoryless.

   </details>

3. <!-- q: exact id="475813c2-9c83-4f61-ad10-9bf7305e586d" answer="103.29" sigfigs="5" -->
   What is the 95th percentile of a normal distribution with mean 100 and SD 2?

   <details><summary>Answer</summary>

   $100 + 1.645(2) = 103.29$.

   </details>

4. <!-- q: exact id="9fb49960-e0b6-4aa0-a1b2-04042677197f" answer="0.271" sigfigs="3" -->
   Each of three independent pumps survives a year with probability 0.9. What is the probability that at least one fails during the year?

   <details><summary>Answer</summary>

   All three survive with probability $0.9^3 = 0.729$, so at least one fails with probability $1 - 0.729 = 0.271$.

   </details>

5. <!-- q: open id="2aa3e11b-3020-4b03-84e4-061af676fcf0" -->
   Why is the exponential median smaller than its mean?

   <details><summary>Answer</summary>

   The distribution is right-skewed: a few very long lifetimes pull the mean up, while the median only counts how many lie each side.

   </details>

## Before moving on
<!-- bite: a3d85674-5085-491a-9b7b-e9e53af12463 -->

You can work the uniform, exponential and normal distributions and combine independent components. **Next:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/06-chebyshevs-inequality|Chebyshev's Inequality]] — how much probability lies near the mean, for any distribution.

## Related
<!-- bite: ef5e7c1a-a9c5-4494-b1ba-fe6d5c87b765 -->

- [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions|Random Variables and Distributions]]: the 68–95–99.7 rule and $z$-scores
- [[mathematics/05-probability-statistics/geg-413-question-bank|GEG 413 question bank]]: the lifetime and normal questions from the past papers
- [[mathematics/05-probability-statistics/index|Probability and Statistics map]]

## About this lesson
<!-- bite: 0f6b1ca2-fb02-4931-8747-e89936188aeb -->

**Level:** Intermediate. **Covers:** the uniform, exponential and normal distributions, memorylessness, standardising and percentiles, the normal integral, and independent-component lifetime problems. **Sources:** the GEG 413 lecture notes on special distributions and the course's past papers.
