---
id: 4dbe1edd-3998-486b-847a-c0fd6088b1f5
---

# Chebyshev's Inequality

**Chebyshev's inequality says that for any distribution with mean $\mu$ and standard deviation $\sigma$, the probability of landing $k$ or more standard deviations from the mean is at most $1/k^2$.**

## Before you start
<!-- bite: 9f55d852-cf07-45db-9b63-388308a3975d -->

You should have worked through [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions|Random Variables and Distributions]]: expectation, variance and the normal distribution.

After this lesson you will be able to:

1. state Chebyshev's inequality in both forms;
2. prove it from Markov's inequality;
3. use it to bound a probability, and to choose a sample size;
4. compare its guarantee with what a normal distribution actually gives.

## What Chebyshev's inequality is
<!-- bite: 1f86f1df-fbd9-4309-82da-374e1aa639a0 -->

What can you say about a quantity when you know only its mean and standard deviation, not its distribution? More than you might expect. Let $X$ have mean $\mu$ and finite variance $\sigma^2$. For any $k > 0$,

$P\big(|X - \mu| \ge k\sigma\big) \le \frac{1}{k^2}, \qquad\text{equivalently}\qquad P\big(|X - \mu| < k\sigma\big) \ge 1 - \frac{1}{k^2}.$

So at least 75% of any distribution lies within 2 standard deviations, and at least 88.9% within 3. It is only useful for $k > 1$ (for $k \le 1$ the bound is 1 or more, which says nothing).

## Think of it like this
<!-- bite: 6c954b1e-3de3-40a2-a5f6-974bae1a3cc9 -->

Think of a class whose average mark is 50, with a standard deviation of 10, and you know nothing else about the marks. Could half the class have scored above 70? Chebyshev says no: at most a quarter of the class can be 20 or more marks away from 50, however the marks are spread. To push more students that far out, the spread itself would have to grow.

Where it stops matching: a real class has a shape you could look at. Chebyshev is for when you cannot, so it gives the worst case, not the actual share.

## Why it is true
<!-- bite: a18610f4-8f8d-4ce4-adb0-fc9de63e0127 -->

**Markov's inequality.** If $Y \ge 0$ and $a > 0$, then $P(Y \ge a) \le E[Y]/a$, because $Y \ge a\cdot\mathbf{1}\{Y \ge a\}$ and taking expectations gives $E[Y] \ge a\,P(Y \ge a)$.

**Apply it to $Y = (X - \mu)^2$** with $a = k^2\sigma^2$:

$P\big(|X - \mu| \ge k\sigma\big) = P\big((X - \mu)^2 \ge k^2\sigma^2\big) \le \frac{E[(X - \mu)^2]}{k^2\sigma^2} = \frac{\sigma^2}{k^2\sigma^2} = \frac{1}{k^2}.$

The proof uses nothing but the mean and variance, which is why the bound holds for every distribution, and also why it is loose for any particular one.

## Worked example 1: machine output
<!-- bite: 1d2d8c9f-7a02-4ca6-9d3c-33322f965bf7 -->

**Formula.** $P(|X - \mu| < k\sigma) \ge 1 - 1/k^2$, with $k = (\text{half-width})/\sigma$.

**What we know:** a machine's hourly output has mean 50 units and standard deviation 5 units; nothing is known about its distribution.

**What we want:** a lower bound on the probability that output is between 40 and 60.

**Put in the values.** The interval is $50 \pm 10$, so $k = 10/5 = 2$ and $P(40 < X < 60) \ge 1 - \tfrac{1}{4} = \mathbf{0.75}$. Equivalently, output is outside that range at most 25% of the time.

## Worked example 2: how big a sample?
<!-- bite: 0c1c7172-9d3b-4909-8474-fd861dec6dae -->

**Formula.** The sample mean $\bar{X}_n$ has mean $\mu$ and variance $\sigma^2/n$, so $P\big(|\bar{X}_n - \mu| \ge \varepsilon\big) \le \dfrac{\sigma^2}{n\varepsilon^2}$.

**What we know:** we want the sample mean within half a standard deviation of $\mu$ ($\varepsilon = 0.5\sigma$) with probability at least 0.95.

**What we want:** the smallest $n$ that Chebyshev guarantees.

**Put in the values.** Need $\dfrac{\sigma^2}{n(0.5\sigma)^2} = \dfrac{4}{n} \le 0.05$, so $n \ge \mathbf{80}$. This is the idea behind the weak law of large numbers: as $n$ grows, the bound goes to 0.

## Worked example 3: how loose is it?
<!-- bite: b2055c8b-798e-4e6d-8b3c-a004011f6b00 -->

**Formula.** Compare $1/k^2$ with the true tail.

**What we know:** a fair die has mean 3.5 and variance $35/12$.

**What we want:** the bound on $P(|X - 3.5| \ge 2.5)$ and the true value.

**Put in the values.** Here $\varepsilon = 2.5$: the bound is $\sigma^2/\varepsilon^2 = (35/12)/6.25 = \mathbf{0.4667}$. The true value is $P(X = 1 \text{ or } 6) = \mathbf{1/3}$. The bound holds, with room to spare.

## Seeing the guarantee against the normal
<!-- bite: d3d22fe6-211d-4069-9432-f90e730b9eb6 -->

![The guaranteed probability within k standard deviations, 1 minus 1 over k squared, rising from 0 at k = 1 to about 0.94 at k = 4, below the normal curve 2 Phi(k) minus 1. At k = 2 the bound gives 0.75 while the normal gives 0.9545.](../../images/ssg411-chebyshev.svg)

If you do know the distribution is normal, use the normal table: within 2 standard deviations is 95.45%, not merely "at least 75%". Chebyshev is for when you do not know.

## Your turn: a component's resistance
<!-- bite: 89d8488f-399c-4c14-9891-cc4f857a1ac2 -->

A resistor's resistance has mean 100 ohms and standard deviation 8 ohms. Give lower bounds on the probability that it lies between 84 and 116 ohms, and between 76 and 124 ohms.

<details><summary>Check</summary>

$84$ to $116$ is $\pm 16 = \pm 2\sigma$: at least $1 - 1/4 = 0.75$. $76$ to $124$ is $\pm 24 = \pm 3\sigma$: at least $1 - 1/9 = 0.8889$.

</details>

## Common pitfalls
<!-- bite: 5d3dc10a-b414-4bcd-a227-be2e51a0e514 -->

1. **Treating the bound as the probability.** Chebyshev gives "at least" or "at most", not an exact value.
2. **Forgetting to convert to $k$.** Divide the distance from the mean by $\sigma$, not by $\sigma^2$.
3. **Using it for $k \le 1$.** The bound is then 1 or more, which tells you nothing.
4. **Using it when the distribution is known.** It is valid but wasteful; the exact distribution gives a sharper answer.

## Check your understanding
<!-- bite: 182f3578-a09e-4b8e-95cd-92f9c7b24f4b -->

1. <!-- q: exact id="0770f4a9-d721-42cd-9cc2-525946553d4b" answer="0.75" sigfigs="2" -->
   What minimum fraction of any distribution lies within 2 standard deviations of its mean?

   <details><summary>Answer</summary>

   $1 - 1/2^2 = 0.75$.

   </details>

2. <!-- q: exact id="ccf6e4d0-168b-4a91-ba97-9c1e0f543a8b" answer="0.1111" sigfigs="3" -->
   What is the largest possible probability of being 3 or more standard deviations from the mean?

   <details><summary>Answer</summary>

   $1/3^2 = 1/9 = 0.1111$.

   </details>

3. <!-- q: mcq id="b25b0d82-c7cb-4dc0-bf7a-9a6d5f12cc90" -->
   What does Chebyshev's inequality need to know about $X$?

   - [ ] its full distribution
   - [x] only its mean and variance
   - [ ] that it is normal
   - [ ] its median and range

   <details><summary>Answer</summary>

   Only the mean and a finite variance; that is its whole point.

   </details>

4. <!-- q: open id="7f097a0f-33d6-4450-aec0-00ef71d3c471" -->
   Explain why Chebyshev's bound at $k = 2$ (75%) is so much lower than the normal's 95%.

   <details><summary>Answer</summary>

   The bound must hold for every distribution with that mean and variance, including ones that put as much probability as possible just beyond $2\sigma$. The normal is one particular, thin-tailed distribution, so it has far less probability out there than the worst case.

   </details>

## Before moving on
<!-- bite: 13879f76-2fa4-4649-9bf8-8ba92d2b11de -->

You can state, prove and use Chebyshev's inequality. **Next:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/07-the-multinomial-distribution|The Multinomial Distribution]].

## Related
<!-- bite: dff49806-e878-41da-884a-9ab24727e960 -->

- [[mathematics/05-probability-statistics/05-inference-and-estimation/01-inference|Inference and Estimation]]: the Central Limit Theorem, which gives sharper answers for sample means
- [[mathematics/05-probability-statistics/06-stochastic-processes/ssg-411-question-bank|SSG 411 question bank]]: the Chebyshev question from the 2025/26 paper
- [[mathematics/05-probability-statistics/index|Probability and Statistics map]]

## About this lesson
<!-- bite: f7472688-822b-46fe-b274-8137266e2fc8 -->

**Level:** Intermediate. **Covers:** Chebyshev's inequality in both forms, Markov's inequality and the proof, bounding probabilities, sample size, comparison with the normal. **Sources:** the SSG 411 2025/26 paper and its answer notes.
