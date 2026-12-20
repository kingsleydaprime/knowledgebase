---
id: 560a0ddc-682f-49dc-a6fe-cb8470eb6b7d
---

# The Multinomial Distribution

**The multinomial distribution gives the probability of each set of counts when $n$ independent trials each fall into one of $k$ categories with fixed probabilities.**

## Before you start
<!-- bite: 94b9ab60-9931-4a68-8e30-37d1f0b6d4ff -->

You should have worked through [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01c-discrete-distributions-by-hand|Discrete Distributions by Hand]] and know $\binom{n}{x}$ from [[mathematics/02-discrete-math/06-combinatorics-and-counting|combinatorics]].

After this lesson you will be able to:

1. recognise a multinomial situation and write its pmf;
2. compute the probability of a given set of counts;
3. state the mean and variance of each count and the covariance between two counts;
4. explain why each single count is binomial.

## What the multinomial distribution is
<!-- bite: c36bfb3c-9bed-41f4-b80d-b009e19eb647 -->

The binomial counts successes when each trial has two outcomes. What if each trial has more than two, such as grade A, B or C, or red, amber or green?

Each of $n$ independent trials lands in one of $k$ categories with probabilities $p_1, \dots, p_k$ (adding to 1). Let $X_i$ be the number in category $i$, so $X_1 + \cdots + X_k = n$. Then

$P(X_1 = x_1, \dots, X_k = x_k) = \dfrac{n!}{x_1!\,x_2!\cdots x_k!}\;p_1^{x_1}p_2^{x_2}\cdots p_k^{x_k}$.

**Why:** any one ordering with those counts has probability $p_1^{x_1}\cdots p_k^{x_k}$, and the **multinomial coefficient** $n!/(x_1!\cdots x_k!)$ counts the orderings. With $k = 2$ it is the binomial.

## Think of it like this
<!-- bite: 02f74238-fb2d-4ec8-b1cc-733b19b86a77 -->

Think of sorting oranges at a market stall into big, medium and small baskets. Each orange goes into exactly one basket, independently of the others, with the same chances every time. After 20 oranges the three basket counts always add to 20, and the multinomial gives the chance of any particular split.

Where it stops matching: a trader sorting by eye may drift as the day goes on; the model assumes the chances stay fixed.

## Worked example 1: one of each face
<!-- bite: 7eecceac-47f9-415a-8dcc-4e0317aea1ba -->

**Formula.** As above with $k = 6$, $p_i = 1/6$.

**What we know:** a fair die is rolled 6 times. **What we want:** $P(\text{each face appears exactly once})$.

**Put in the values:** $\dfrac{6!}{1!\cdots1!}\Big(\dfrac16\Big)^6 = \dfrac{720}{46\,656} = \mathbf{0.015432}$. Under 2%, even though "one of each" is the most even result possible.

## Worked example 2: traffic lights
<!-- bite: 7ff3e9ce-e359-4d34-af08-745e9875889e -->

**Formula.** As above with $k = 3$.

**What we know:** a car meets red with probability 0.5, amber 0.1, green 0.4, independently. **What we want:** for 5 cars, $P(\text{2 red, 1 amber, 2 green})$.

**Put in the values:** $\dfrac{5!}{2!\,1!\,2!}(0.5)^2(0.1)(0.4)^2 = 30 \times 0.004 = \mathbf{0.12}$.

## Seeing worked examples 1 and 2
<!-- bite: 492a7541-338c-40cc-a08a-6e14bc84c21a -->

![A table: six dice with one of each face have 720 orderings, each of probability (1/6)⁶, giving 0.015432; five cars with 2 red, 1 amber, 2 green have 30 orderings, each of probability 0.004, giving 0.12.](../../images/geg413-multi-orderings.svg)

## Means, variances and covariances
<!-- bite: 66773bf7-7e5f-4385-a279-3a1fad769e70 -->

Each $X_i$ on its own counts "category $i$ or not" over $n$ trials, so it is **binomial** $(n, p_i)$:

- $E(X_i) = np_i$, $\quad \operatorname{Var}(X_i) = np_i(1 - p_i)$.
- $\operatorname{Cov}(X_i, X_j) = -np_ip_j$ for $i \ne j$: negative, because the counts share a fixed total; more in one category leaves fewer for the others.
- Correlation $\rho_{ij} = -\sqrt{\dfrac{p_ip_j}{(1 - p_i)(1 - p_j)}}$.

## Worked example 3: graded components
<!-- bite: bb51c829-bead-4883-98f0-d597f2e1ce73 -->

**Formula.** The pmf, and the moment formulas above.

**What we know:** components are grade A, B or C with probabilities 0.7, 0.2, 0.1. A sample of 10 is taken. **What we want:** $P(7\text{ A}, 2\text{ B}, 1\text{ C})$; the mean and variance of each count; $\operatorname{Cov}(A, B)$ and $\rho$.

**Put in the values.**

- $\dfrac{10!}{7!\,2!\,1!}(0.7)^7(0.2)^2(0.1) = 360 \times 0.0823543 \times 0.04 \times 0.1 = \mathbf{0.1186}$.
- Means $\mathbf{7, 2, 1}$; variances $10(0.7)(0.3) = \mathbf{2.1}$, $10(0.2)(0.8) = \mathbf{1.6}$, $10(0.1)(0.9) = \mathbf{0.9}$.
- $\operatorname{Cov}(A, B) = -10(0.7)(0.2) = \mathbf{-1.4}$; $\rho = -1.4/\sqrt{2.1 \times 1.6} = \mathbf{-0.764}$.

## Seeing worked example 3
<!-- bite: 1b410c5a-d3e6-4456-b0ca-147498cfbd4c -->

![A triangular grid of grade-A count against grade-B count, each cell shaded by its probability. The darkest cell, (7, 2), outlined in red, has probability 0.1186. The cloud slopes down to the right, showing the negative covariance −1.4.](../../images/geg413-multi-joint.svg)

## Worked example 4: one count alone
<!-- bite: 9d82f9a8-d0fb-4777-8f24-a23a7bad79a8 -->

**Formula.** $P(X_i = x) = \binom{n}{x}p_i^x(1 - p_i)^{n-x}$.

**What we know:** the sample of worked example 3. **What we want:** $P(\text{exactly 7 grade A})$, whatever the B and C split.

**Put in the values:** $\binom{10}{7}(0.7)^7(0.3)^3 = \mathbf{0.2668}$. Adding the multinomial probabilities of (7, 0, 3), (7, 1, 2), (7, 2, 1) and (7, 3, 0) gives the same number: merging B and C into "not A" is allowed.

## Your turn: blood groups
<!-- bite: 1de57774-687e-47c2-91d8-b4aadb9f53b8 -->

Blood groups O, A, B and AB occur with probabilities 0.45, 0.40, 0.10 and 0.05. Of 4 unrelated people, what is the probability that 2 are O, 1 is A and 1 is B?

<details><summary>Check</summary>

$\dfrac{4!}{2!\,1!\,1!\,0!}(0.45)^2(0.4)(0.1)(0.05)^0 = 12 \times 0.0081 = 0.0972$.

</details>

## Common pitfalls
<!-- bite: 7b747d63-d1b4-40d6-84da-aa7ef20a7d84 -->

1. **Forgetting the categories with count 0:** they still appear as $0! = 1$ and $p^0 = 1$, but the counts must add to $n$.
2. **Using probabilities that do not add to 1.**
3. **Expecting independent counts.** They are negatively correlated because the total is fixed.
4. **Dropping the coefficient** and giving only the probability of one ordering.

## Check your understanding
<!-- bite: cc8057ca-b691-4366-84bb-5c4acb7f681a -->

Try each one before you open the answer.

1. <!-- q: exact id="4ab85967-2aa3-43b5-a9d2-442118ec96c8" answer="0.096" sigfigs="2" -->
   A traffic light shows red, amber or green to an arriving car with probabilities 0.4, 0.1 and 0.5. For 4 independent arrivals, what is $P(2\text{ red}, 1\text{ amber}, 1\text{ green})$?

   <details><summary>Answer</summary>

   $\dfrac{4!}{2!\,1!\,1!} = 12$, so $12 \times 0.4^2 \times 0.1 \times 0.5 = 12 \times 0.008 = 0.096$.

   </details>

2. <!-- q: exact id="fdbf54f7-5c1b-43c0-bcba-00ba48fc58be" answer="360" sigfigs="3" -->
   How many orderings have 7 A, 2 B and 1 C among 10 components?

   <details><summary>Answer</summary>

   $10!/(7!\,2!\,1!) = 360$.

   </details>

3. <!-- q: mcq id="ec892b1e-8514-46ee-856c-e4af32f95625" -->
   In a multinomial distribution, the covariance of two different counts is:

   - [ ] always zero
   - [ ] always positive
   - [x] always negative (if both $p$'s are positive)
   - [ ] equal to the variance

   <details><summary>Answer</summary>

   $-np_ip_j < 0$: the counts compete for a fixed total.

   </details>

4. <!-- q: open id="b852534d-bcd3-427c-bd0b-fbaf592f2ad0" -->
   Why is each single count in a multinomial binomial?

   <details><summary>Answer</summary>

   Each trial either lands in that category (probability $p_i$) or does not; merging all other categories gives $n$ independent two-outcome trials.

   </details>

## Before moving on
<!-- bite: 5ad6a93a-34bd-4947-9515-3b86a2c78863 -->

You can write and use the multinomial pmf and its moments. **Next:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/03-the-gamma-distribution|The Gamma Distribution]].

## Related
<!-- bite: 467a00a0-1344-4cb8-bac0-ba2d0150b4d7 -->

- [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01c-discrete-distributions-by-hand|Discrete Distributions by Hand]]: the binomial, its two-category case
- [[mathematics/05-probability-statistics/index|Probability and Statistics map]]

## About this lesson
<!-- bite: c42e2c37-824e-4411-a3ae-4e165500a828 -->

**Level:** Intermediate. **Covers:** the multinomial pmf and coefficient, its means, variances and covariances, and its binomial marginals. **Sources:** the GEG 413 course outline (special distributions); examples written for this lesson.
