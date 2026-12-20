---
id: fee09da9-cc80-445e-ba3c-af4517b98753
---

# Sampling Distributions by Hand

**A sampling distribution is the distribution of a statistic, such as the sample mean or variance, over all the samples you might have drawn; the Central Limit Theorem and the chi-square, t and F distributions describe the common ones.**

## Before you start
<!-- bite: 75e89d56-236d-49fd-96ad-899208b706d1 -->

You should have read [[mathematics/05-probability-statistics/05-inference-and-estimation/01-inference|Inference and Estimation]] and worked through [[mathematics/05-probability-statistics/04-random-variables-and-distributions/03-the-gamma-distribution|The Gamma Distribution]].

After this lesson you will be able to:

1. state the mean and standard error of a sample mean and use the CLT to find probabilities about it;
2. approximate a Poisson or binomial count by a normal, with a continuity correction;
3. say how the chi-square, t and F distributions are built and what each is used for;
4. read their tables to get a critical value, a confidence interval and a variance-ratio test.

## What a sampling distribution is
<!-- bite: 679ca65f-31ce-4203-86fd-ebced9ccd903 -->

[[mathematics/05-probability-statistics/05-inference-and-estimation/01-inference|Inference and Estimation]] explained the Central Limit Theorem and confidence intervals. If you took another sample, your mean would come out different. How different?

For a random sample $X_1, \dots, X_n$ from any population with mean $\mu$ and SD $\sigma$:

- $E(\bar X) = \mu$ and $\operatorname{SD}(\bar X) = \sigma/\sqrt n$, the **standard error** (SE).
- **Central Limit Theorem:** for large $n$ (often $n \ge 30$), $\bar X$ is approximately normal whatever the population's shape, so $Z = \dfrac{\bar X - \mu}{\sigma/\sqrt n}$ is approximately standard normal.
- The same holds for a total $\sum X_i$ (mean $n\mu$, SD $\sigma\sqrt n$), which is why a Poisson($\lambda$) count with large $\lambda$ is nearly normal with mean and variance $\lambda$.
- **Continuity correction:** a count $X \le 80$ is the area up to 80.5 under the normal curve.

## Think of it like this
<!-- bite: 536edb4c-23cf-4d79-a534-0ce7786551c9 -->

Think of tasting a pot of soup with a spoon. One spoonful may be saltier than the pot as a whole; the average of ten spoonfuls from different places is much closer to the truth. The sampling distribution describes how far those spoonful averages scatter around the pot's true taste, and the standard error is the typical size of that scatter.

Where it stops matching: soup can be stirred until every spoonful is the same, but a population cannot, so the scatter never vanishes; it only shrinks like $1/\sqrt n$.

## Worked example 1: is the claim believable?
<!-- bite: 6eb880e1-4652-4356-aa71-5c9f5caad63c -->

**Formula.** $z = \dfrac{\bar x - \mu}{\sigma/\sqrt n}$.

**What we know:** a report claims police spend on average ₦500 per checkpoint stop, with SD ₦75. A sample of 40 stops averages ₦465. **What we want:** what the CLT says, the SE, and $P(\bar X \le 465)$ if the claim is true.

**Put in the values.**

- $n = 40 \ge 30$, so $\bar X$ is approximately normal with mean 500 and SE $75/\sqrt{40} = \mathbf{11.86}$.
- $z = (465 - 500)/11.86 = -2.95$, so $P(\bar X \le 465) = \Phi(-2.95) = \mathbf{0.0016}$.
- A mean this low would happen about 2 times in 1000 if the claim were true: the claim is doubtful.

## Seeing worked example 1
<!-- bite: 8a01b8e6-1321-42c7-b534-43046db22204 -->

![The normal sampling distribution of the mean with centre 500 and SE 11.86. The observed mean 465 sits far in the left tail, where the area is only 0.0016.](../../images/geg413-samp-clt.svg)

## Worked example 2: a Poisson count by the normal
<!-- bite: 75d72bed-9af3-4783-8e50-d04d19961462 -->

**Formula.** Poisson($\lambda$) $\approx$ normal($\lambda$, $\lambda$); $P(X \le c) \approx \Phi\!\Big(\dfrac{c + 0.5 - \lambda}{\sqrt\lambda}\Big)$.

**What we know:** a shop gets 10 customers an hour on average, at random. **What we want:** $P(\text{at most 80 customers in a 10-hour day})$.

**Put in the values.**

- Over 10 hours the count is Poisson with $\lambda = 100$, SD 10.
- $\Phi\big((80.5 - 100)/10\big) = \Phi(-1.95) = \mathbf{0.0256}$. Without the correction, $\Phi(-2) = 0.0228$; the exact Poisson sum is 0.0226.

## Seeing worked example 2
<!-- bite: d3a3c4e0-f473-469d-9a6a-290122efe81d -->

![Poisson probabilities for a mean of 100 as bars, with the normal curve of mean 100 and SD 10 over them. The bars up to 80 are highlighted: exact 0.0226, normal approximations 0.0256 and 0.0228.](../../images/geg413-samp-poisson-normal.svg)

## Chi-square, t and F
<!-- bite: c01ebe9c-6a1a-487b-8e2f-41b0a7806562 -->

| Distribution | Built from | Used for | Table gives |
| :--- | :--- | :--- | :--- |
| $\chi^2_k$ | $Z_1^2 + \cdots + Z_k^2$ (independent standard normals); mean $k$, variance $2k$ | a variance: $(n - 1)S^2/\sigma^2 \sim \chi^2_{n-1}$; goodness of fit | $\chi^2_{\alpha}(k)$ with area $\alpha$ to its right |
| $t_k$ | $Z/\sqrt{\chi^2_k/k}$ | a mean when $\sigma$ is unknown: $\dfrac{\bar X - \mu}{S/\sqrt n} \sim t_{n-1}$ | $t_{\alpha}(k)$, one tail |
| $F_{k_1, k_2}$ | $\dfrac{\chi^2_{k_1}/k_1}{\chi^2_{k_2}/k_2}$ | ratio of two variances; ANOVA | $F_{\alpha}(k_1, k_2)$ |

All three assume normal populations. The t looks like the normal but with heavier tails, and tends to it as $k$ grows. Two-sided tests at 5% use $t_{0.025}$; one-sided use $t_{0.05}$ (for 3 df these are 3.182 and 2.353).

## Worked example 3: how large can a sample variance get?
<!-- bite: 3434f26e-790b-433c-9b8e-a5fb27b14ea3 -->

**Formula.** $\dfrac{(n - 1)S^2}{\sigma^2} \sim \chi^2_{n-1}$.

**What we know:** resistors have $\sigma^2 = 4\ \Omega^2$; a sample of $n = 10$ is measured. **What we want:** the value $S^2$ exceeds with probability only 5%.

**Put in the values:** $\chi^2_{0.05}(9) = 16.919$, so $S^2 = 16.919 \times 4/9 = \mathbf{7.52}\ \Omega^2$. A sample variance above that suggests the process has become more variable.

## Worked example 4: a t confidence interval
<!-- bite: 6e807299-3d50-4f4c-96d3-dad143f05258 -->

**Formula.** $\bar x \pm t_{0.025}(n - 1)\,\dfrac{s}{\sqrt n}$.

**What we know:** 9 strength tests give $\bar x = 12$ kN, $s = 1.5$ kN. **What we want:** a 95% confidence interval for $\mu$.

**Put in the values:** $t_{0.025}(8) = 2.306$; half-width $2.306 \times 1.5/3 = 1.153$; interval $\mathbf{(10.85,\ 13.15)}$ kN. Using 1.96 instead would make it too narrow, because $s$ is itself uncertain.

## Seeing worked examples 3 and 4
<!-- bite: 909eaaf1-645e-4469-bcc5-8e0809bba756 -->

![Left, the chi-square pdf with 9 degrees of freedom, with the 5% tail beyond 16.919 shaded. Right, the t pdf with 8 degrees of freedom against the standard normal: the middle 95% of the t lies between −2.306 and 2.306.](../../images/geg413-samp-chi-t.svg)

## Worked example 5: comparing two variances
<!-- bite: 8c77f850-0d88-4d43-a58b-9630b76aca78 -->

**Formula.** $F = s_1^2/s_2^2$ (larger on top) with $(n_1 - 1, n_2 - 1)$ degrees of freedom.

**What we know:** machine 1: $s_1^2 = 20$ from 10 parts; machine 2: $s_2^2 = 8$ from 13 parts. **What we want:** is machine 1 more variable, at 5%?

**Put in the values:** $F = 20/8 = \mathbf{2.5}$; $F_{0.05}(9, 12) = 2.80$. Since $2.5 < 2.80$, **no significant difference** (the upper-tail area is about 0.07).

## Seeing worked example 5
<!-- bite: b9b7f8ce-9268-440f-a94a-7b5defe1763e -->

![The F pdf with 9 and 12 degrees of freedom. The observed 2.5 lies just left of the 5% critical value 2.80, whose tail is shaded.](../../images/geg413-samp-f.svg)

## Your turn: a mean of 36
<!-- bite: e68249aa-d8a4-4edd-a9d6-5d2d3a44d2d6 -->

A population has mean 50 and SD 12. Find the probability that the mean of a random sample of 36 exceeds 53.

<details><summary>Check</summary>

SE $= 12/6 = 2$; $z = (53 - 50)/2 = 1.5$; $P = 1 - \Phi(1.5) = 0.0668$.

</details>

## Common pitfalls
<!-- bite: 847b5410-328b-47ae-8d6f-f86817490b4e -->

1. **Using $\sigma$ instead of $\sigma/\sqrt n$** for a sample mean.
2. **Using $z$ when $\sigma$ is unknown and $n$ is small.** Use $t_{n-1}$.
3. **Wrong degrees of freedom:** $n - 1$ for one sample, not $n$.
4. **Reading a two-sided test from a one-sided column** (or the reverse).
5. **Putting the smaller variance on top** of $F$ and then using the upper table.

## Check your understanding
<!-- bite: b3fb67e5-b1fe-48c0-b65a-905abd5282ee -->

Try each one before you open the answer.

1. <!-- q: exact id="0c16a37b-ca40-459f-bf0e-90ade4df1ea2" answer="6.788" sigfigs="4" -->
   A population has standard deviation 48. What is the standard error of the mean of a random sample of 50?

   <details><summary>Answer</summary>

   $48/\sqrt{50} = 6.788$.

   </details>

2. <!-- q: mcq id="3e6ad838-2817-44f4-aff7-b46b8296e3d6" -->
   $(\bar X - \mu)/(S/\sqrt n)$ for a normal sample of size 9 follows:

   - [ ] the standard normal
   - [x] $t$ with 8 degrees of freedom
   - [ ] $\chi^2$ with 9 degrees of freedom
   - [ ] $F$ with (1, 8) degrees of freedom

   <details><summary>Answer</summary>

   Replacing $\sigma$ by $S$ gives $t_{n-1}$.

   </details>

3. <!-- q: exact id="7065334d-52eb-426e-b9ca-cedf40315a0d" answer="9" sigfigs="1" -->
   What is the mean of a chi-square distribution with 9 degrees of freedom?

   <details><summary>Answer</summary>

   The mean of $\chi^2_k$ is $k = 9$.

   </details>

4. <!-- q: exact id="d764f5f0-daef-4cc0-8bca-6f6f7643bf75" answer="0.0446" sigfigs="3" -->
   A Poisson count has mean 25. Use the normal approximation with continuity correction to find $P(X \le 16)$.

   <details><summary>Answer</summary>

   Mean 25, standard deviation 5: $\Phi\big((16.5 - 25)/5\big) = \Phi(-1.7) = 0.0446$.

   </details>

5. <!-- q: open id="e613e3f5-1855-4a25-8b89-a5de01dc0d20" -->
   Why is a t interval wider than a z interval for the same data?

   <details><summary>Answer</summary>

   $S$ is an estimate of $\sigma$ and varies from sample to sample; the t distribution's heavier tails allow for that extra uncertainty.

   </details>

## Before moving on
<!-- bite: 4ea09b61-1c44-4839-a1e6-235081deb536 -->

You can use the CLT and read chi-square, t and F tables. **Next:** [[mathematics/05-probability-statistics/05-inference-and-estimation/01b-estimation-mle-and-bayes|Estimation: Maximum Likelihood and Bayes]].

## Related
<!-- bite: 491e11a7-0bf7-4d54-860c-2c33065e5dec -->

- [[mathematics/05-probability-statistics/05-inference-and-estimation/01-inference|Inference and Estimation]]: what the CLT and confidence intervals promise
- [[mathematics/05-probability-statistics/geg-413-question-bank|GEG 413 question bank]]: the CLT questions from the past papers
- [[mathematics/05-probability-statistics/index|Probability and Statistics map]]

## About this lesson
<!-- bite: 68e19023-48aa-434b-9a34-acd6bb70ba0e -->

**Level:** Intermediate. **Covers:** the standard error and CLT, normal approximation with continuity correction, and the chi-square, t and F distributions with their tables. **Sources:** the GEG 413 lecture notes on sampling, sampling distributions and the central limit theorem, and the course's past papers.
