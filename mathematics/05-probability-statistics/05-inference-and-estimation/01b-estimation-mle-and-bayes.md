---
id: 0e795322-7f16-4d9d-bb9f-7b1aa41017bc
---

# Estimation: Maximum Likelihood and Bayes

**An estimator is a rule that turns sample data into a guess at an unknown parameter; maximum likelihood and Bayes are two ways of building one.**

## Before you start
<!-- bite: f1fe3717-8426-4982-b7bc-90b94ff0252e -->

You should have worked through [[mathematics/05-probability-statistics/05-inference-and-estimation/01a-sampling-distributions-by-hand|Sampling Distributions by Hand]] and be able to differentiate a logarithm.

After this lesson you will be able to:

1. tell an estimator from an estimate, and check whether an estimator is unbiased and which of two is more efficient;
2. write a likelihood, take its log and solve for the maximum-likelihood estimate (MLE);
3. state the MLEs for the binomial, Poisson, exponential and normal;
4. find a posterior distribution and the Bayes estimate (its mean).

## What makes a good estimator
<!-- bite: 94e0cc44-80df-48e3-a322-fbf89e8ed349 -->

A failure rate $\lambda$ or a mean $\mu$ is unknown, and a sample gives clues. Many rules could turn the clues into a guess; how do you tell a good rule from a bad one?

An **estimator** $\hat\Theta = s(X_1, \dots, X_n)$ is a formula, so it is a random variable; an **estimate** $\hat\theta$ is its value for one sample.

- **Unbiased:** $E(\hat\Theta) = \theta$. The sample mean is unbiased for $\mu$. The variance with divisor $n$ is biased: $E\big[\tfrac1n\sum(X_i - \bar X)^2\big] = \tfrac{n-1}{n}\sigma^2$, which is why $s^2$ divides by $n - 1$.
- **Efficient:** of two unbiased estimators, the one with smaller variance. Any weighted mean $\sum a_iX_i$ with $\sum a_i = 1$ is unbiased, with variance $\sigma^2\sum a_i^2 \ge \sigma^2/n$; equal weights are best.
- **Consistent:** $\hat\Theta_n \to \theta$ in probability as $n$ grows. It is enough that $E(\hat\Theta_n) \to \theta$ and $\operatorname{Var}(\hat\Theta_n) \to 0$ (by Chebyshev's inequality).

## Think of it like this
<!-- bite: bb1dbc9f-f31a-4b9b-a773-8739b3b01348 -->

Think of a detective with a set of clues and a list of suspects. Maximum likelihood picks the suspect who would most probably have left exactly these clues. Bayes also weighs what the detective believed before the clues came in, such as who had a motive, and combines the two.

Where it stops matching: a detective wants one culprit, but Bayes gives a whole spread of belief over the possible values, from which you then choose one.

## Maximum likelihood
<!-- bite: ea963427-2575-425b-a772-c6f548dcf576 -->

The **likelihood** is the joint pmf or pdf of the observed data, viewed as a function of the parameter: $L(\theta) = \prod_i f(x_i; \theta)$. The **MLE** maximises it.

Recipe: take $\ln L$ (products become sums; the maximiser is unchanged), set $\dfrac{d\ln L}{d\theta} = 0$, solve, and check it is a maximum.

| Model | MLE |
| :--- | :--- |
| Binomial $(m, p)$, $m$ known, $n$ samples | $\hat p = \bar x/m$ |
| Poisson $(\lambda)$ | $\hat\lambda = \bar x$ |
| Exponential $(\lambda)$ | $\hat\lambda = n/\sum x_i = 1/\bar x$ |
| Normal $(\mu, \sigma^2)$ | $\hat\mu = \bar x$, $\;\hat\sigma^2 = \tfrac1n\sum(x_i - \bar x)^2$ |

## Worked example 1: Poisson counts
<!-- bite: 26b85987-d5e9-4078-8e70-2d1040ee4101 -->

**Formula.** $\ln L(\lambda) = \sum x_i\ln\lambda - n\lambda - \sum\ln x_i!$.

**What we know:** defects on 5 panels: 2, 0, 3, 1, 4. **What we want:** the MLE of $\lambda$; compare $\bar X$ with $(X_1 + X_2)/2$ as estimators.

**Put in the values.**

- $\dfrac{d\ln L}{d\lambda} = \dfrac{\sum x_i}{\lambda} - n = 0$ gives $\hat\lambda = \bar x = 10/5 = \mathbf 2$.
- Both $\bar X$ and $(X_1 + X_2)/2$ have mean $\lambda$ (unbiased). Their variances are $\lambda/5 = 0.4$ and $\lambda/2 = 1$ at $\lambda = 2$, so $\bar X$ is **more efficient**.

## Worked example 2: exponential lifetimes
<!-- bite: bf6463bd-fb5c-4362-80d7-1ced50ede92b -->

**Formula.** $L(\lambda) = \lambda^n e^{-\lambda\sum x_i}$, $\;\ln L = n\ln\lambda - \lambda\sum x_i$.

**What we know:** 5 pumps fail after 120, 80, 200, 150 and 50 hours. **What we want:** the MLE of the failure rate.

**Put in the values:** $\dfrac{n}{\lambda} - \sum x_i = 0$, so $\hat\lambda = 5/600 = \mathbf{0.00833}$ per hour, i.e. an estimated mean life of 120 h.

## Seeing worked examples 1 and 2
<!-- bite: a7e14ea4-5323-4879-bf5c-d90f4201cb09 -->

![Left, the exponential likelihood, scaled so its peak is 1, peaking at λ = 5/600 = 0.00833. Right, the Poisson log-likelihood for the counts 2, 0, 3, 1, 4, peaking at λ = 2, the sample mean.](../../images/geg413-est-likelihood.svg)

## Worked example 3: the normal MLEs
<!-- bite: 3625f44d-a65d-4cbe-92d9-e30f75b9751d -->

**Formula.** $\ln L = -\tfrac n2\ln(2\pi\sigma^2) - \dfrac{1}{2\sigma^2}\sum(x_i - \mu)^2$.

**What we know:** 5 measurements: 4.8, 5.1, 5.0, 4.7, 5.4. **What we want:** the MLEs of $\mu$ and $\sigma^2$.

**Put in the values.**

- $\partial\ln L/\partial\mu = \tfrac{1}{\sigma^2}\sum(x_i - \mu) = 0$ gives $\hat\mu = \bar x = \mathbf{5.0}$.
- $\partial\ln L/\partial\sigma^2 = -\tfrac{n}{2\sigma^2} + \tfrac{1}{2\sigma^4}\sum(x_i - \mu)^2 = 0$ gives $\hat\sigma^2 = \tfrac1n\sum(x_i - \bar x)^2 = 0.30/5 = \mathbf{0.06}$.
- The MLE of $\sigma^2$ is biased; the unbiased $s^2 = 0.30/4 = 0.075$.

## Seeing worked example 3
<!-- bite: 08c20d81-4b94-4311-8991-7b69fee5ae6b -->

![Five measurements as dots on a line, centred on the MLE of the mean, 5.0. Their squared deviations add to 0.30, giving the MLE 0.06 for the variance and the unbiased estimate 0.075.](../../images/geg413-est-normal.svg)

## Bayes estimation
<!-- bite: 0d296ee3-b178-4790-a337-6e2db0872a47 -->

Treat $\theta$ as random with a **prior** pdf $f(\theta)$. After data $x$:

posterior $f(\theta \mid x) = \dfrac{f(x \mid \theta)\,f(\theta)}{\int f(x \mid \theta)f(\theta)\,d\theta}$, i.e. posterior $\propto$ likelihood $\times$ prior.

The **Bayes estimate** (for squared-error loss) is the posterior mean, $\theta_B = E(\theta \mid x)$. A useful integral: $\int_0^1 p^m(1 - p)^k\,dp = \dfrac{m!\,k!}{(m + k + 1)!}$.

## Worked example 4: a success rate with a uniform prior
<!-- bite: a0da6a45-b0cc-43cf-bb78-928b0d3b275b -->

**Formula.** Posterior $\propto p^m(1 - p)^{n-m}$; $p_B = \dfrac{m + 1}{n + 2}$.

**What we know:** 3 successes in 10 Bernoulli trials; prior uniform on $(0, 1)$. **What we want:** the posterior and the Bayes estimate.

**Put in the values.**

- Posterior $\propto p^3(1 - p)^7$, normalised by $\dfrac{3!\,7!}{11!}$: a Beta(4, 8) density.
- $p_B = \dfrac{\int p^4(1 - p)^7}{\int p^3(1 - p)^7} = \dfrac{4!\,7!/12!}{3!\,7!/11!} = \dfrac{4}{12} = \mathbf{0.333}$, against the MLE $3/10 = 0.3$. The prior pulls the estimate towards $\tfrac12$.

## Worked example 5: a failure rate with an exponential prior
<!-- bite: 8d48baed-938a-4bee-8f42-05e5a315e03e -->

**Formula.** Data exponential($\lambda$); prior $f(\lambda) = \alpha e^{-\alpha\lambda}$. Posterior $\propto \lambda^ne^{-\lambda(\alpha + \sum x_i)}$, a Gamma($n + 1$, $\alpha + \sum x_i$), so $\lambda_B = \dfrac{n + 1}{\alpha + \sum x_i}$.

**What we know:** the pump data of worked example 2 ($n = 5$, $\sum x_i = 600$), with prior parameter $\alpha = 100$. **What we want:** the Bayes estimate.

**Put in the values:** $\lambda_B = 6/700 = \mathbf{0.00857}$ per hour, a little above the MLE 0.00833 because the prior favours larger rates.

## Seeing worked examples 4 and 5
<!-- bite: d45168c5-2888-42ec-a476-cccb0c3ebf87 -->

![Left, a flat prior on p and the Beta(4, 8) posterior peaking at 0.3, with the MLE 0.3 and Bayes estimate 0.333 marked. Right, an exponential prior on λ and the Gamma(6, 700) posterior, with the Bayes estimate 6/700 marked.](../../images/geg413-est-bayes.svg)

## Your turn: a Bernoulli rate both ways
<!-- bite: c099decf-2b6d-471a-8017-29166b85ebb6 -->

7 of 20 parts pass a new test. Find the MLE of the pass rate, and the Bayes estimate under a uniform prior.

<details><summary>Check</summary>

MLE $7/20 = 0.35$. Bayes $(7 + 1)/(20 + 2) = 8/22 = 0.3636$.

</details>

## Common pitfalls
<!-- bite: 57200072-4a6e-41e2-a48b-a7192250acf2 -->

1. **Differentiating $L$ instead of $\ln L$**: correct but needlessly hard.
2. **Forgetting that the MLE of $\sigma^2$ divides by $n$**, not $n - 1$.
3. **Calling the posterior mode the Bayes estimate.** For squared-error loss it is the posterior mean.
4. **Dropping the constant of proportionality** and then computing a mean from an unnormalised density.

## Check your understanding
<!-- bite: ea6706eb-68b2-455a-8fb2-ec487b91eb83 -->

Try each one before you open the answer.

1. <!-- q: exact id="63654623-e8e0-4f12-90da-a276ff19ae92" answer="2" sigfigs="1" -->
   What is the MLE of $\lambda$ for the Poisson counts 2, 0, 3, 1, 4?

   <details><summary>Answer</summary>

   $\bar x = 2$.

   </details>

2. <!-- q: mcq id="3fc9723f-cf91-49d5-8458-e4b5fb45e2e5" -->
   What is the MLE of the rate $\lambda$ of an exponential distribution?

   - [ ] $\bar x$
   - [x] $1/\bar x$
   - [ ] $n/(n - 1)\bar x$
   - [ ] $\sum x_i$

   <details><summary>Answer</summary>

   $n/\lambda - \sum x_i = 0$ gives $\hat\lambda = n/\sum x_i = 1/\bar x$.

   </details>

3. <!-- q: exact id="19e85da1-1786-458c-8aee-c599bd6582fc" answer="0.3333" sigfigs="3" -->
   3 successes in 10 trials with a uniform prior: what is the Bayes estimate of $p$?

   <details><summary>Answer</summary>

   $(3 + 1)/(10 + 2) = 1/3$.

   </details>

4. <!-- q: mcq id="258c6d1b-7530-4b1e-a8a6-d0bdc90ba63a" -->
   Two unbiased estimators have variances 0.4 and 1. Which is preferred and why?

   - [x] the first: it is more efficient
   - [ ] the second: it is more consistent
   - [ ] either: both are unbiased
   - [ ] neither: unbiased estimators are always equal

   <details><summary>Answer</summary>

   Among unbiased estimators, the smaller variance is more efficient.

   </details>

5. <!-- q: open id="1443a66f-e0ba-487a-8ead-de3250b021f6" -->
   Show that $\tfrac1n\sum(X_i - \bar X)^2$ is a biased estimator of $\sigma^2$.

   <details><summary>Answer</summary>

   $\sum(X_i - \bar X)^2 = \sum(X_i - \mu)^2 - n(\bar X - \mu)^2$, whose expectation is $n\sigma^2 - n(\sigma^2/n) = (n - 1)\sigma^2$. Dividing by $n$ gives $\tfrac{n-1}{n}\sigma^2 \ne \sigma^2$.

   </details>

## Before moving on
<!-- bite: 9102927b-8ecb-4bae-a80e-71ff6d01110c -->

You can judge estimators and derive MLEs and Bayes estimates. **Next:** [[mathematics/05-probability-statistics/05-inference-and-estimation/01c-hypothesis-tests-and-decisions|Hypothesis Tests and Decisions]].

## Related
<!-- bite: b7366a1e-e084-4ca2-8c6a-5ac9e979c638 -->

- [[mathematics/05-probability-statistics/03-probability/01a-probability-by-hand|Probability by Hand]]: Bayes' theorem for events
- [[mathematics/05-probability-statistics/geg-413-question-bank|GEG 413 question bank]]: the MLE and Bayes questions from the past papers
- [[mathematics/05-probability-statistics/index|Probability and Statistics map]]

## About this lesson
<!-- bite: 91bff7f0-2d0d-4ee4-8eb5-aa79beccbf5f -->

**Level:** Advanced. **Covers:** estimators and estimates, unbiasedness, efficiency, consistency, maximum likelihood for four models, priors, posteriors and Bayes estimates. **Sources:** the GEG 413 lecture notes on estimation theory and the course's past papers.
