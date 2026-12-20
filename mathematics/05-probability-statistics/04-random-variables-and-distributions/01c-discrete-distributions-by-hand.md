---
id: 8611c524-492f-4e7a-89fb-8e003156c00a
---

# Discrete Distributions by Hand

**The Bernoulli, binomial, geometric and Poisson distributions model counts: one trial, the successes in $n$ trials, the trials until the first success, and the events in a fixed interval.**

## Before you start
<!-- bite: 874f74d8-e853-4ff0-aa4d-94d39a9dc519 -->

You should have worked through [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01b-moment-generating-functions|Moment-Generating Functions]].

After this lesson you will be able to:

1. recognise a Bernoulli, binomial, geometric or Poisson situation from its description;
2. show that each pmf sums to 1;
3. compute exact, "at least" and "at most" probabilities, means and variances;
4. use the Poisson approximation to the binomial, and find the largest batch that meets a defect limit.

## What the four distributions count
<!-- bite: e53bc8cb-f408-4dfd-8c6f-7c2b2e0e6842 -->

[[mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions|Random Variables and Distributions]] said which mechanism produces each distribution. How do you turn a word problem into one of them and get a number out?

| Name | Situation | $P(X = x)$ | Mean | Variance |
| :--- | :--- | :--- | :--- | :--- |
| Bernoulli | one trial, success $p$ | $p^x q^{1-x}$, $x = 0, 1$ | $p$ | $pq$ |
| Binomial | successes in $n$ independent trials | $\binom{n}{x}p^xq^{n-x}$, $x = 0..n$ | $np$ | $npq$ |
| Geometric | trial of the first success | $q^{x-1}p$, $x = 1, 2, \dots$ | $1/p$ | $q/p^2$ |
| Poisson | events at a constant rate $\lambda$ per interval | $e^{-\lambda}\lambda^x/x!$, $x = 0, 1, \dots$ | $\lambda$ | $\lambda$ |

Here $q = 1 - p$. **Why each sums to 1:** binomial, $\sum\binom{n}{x}p^xq^{n-x} = (p + q)^n = 1$; geometric, $p\sum q^{x-1} = p/(1 - q) = 1$; Poisson, $e^{-\lambda}\sum\lambda^x/x! = e^{-\lambda}e^{\lambda} = 1$.

**Complements save work.** $P(X \ge 1) = 1 - P(0)$, and $P(X \ge 2) = 1 - P(0) - P(1)$.

## Think of it like this
<!-- bite: b341472b-c8bc-471f-8f65-bdeb0c47c101 -->

Think of a footballer taking penalties, scoring each with the same chance. One kick, scored or not: Bernoulli. Ten kicks, how many go in: binomial. Kicking until the first goal, how many kicks it takes: geometric. Goals scattered rarely and at random through a whole season: Poisson.

Where it stops matching: a real player tires or gains confidence, so the chance changes from kick to kick; all four models assume it stays fixed.

## Worked example 1: a binomial batch
<!-- bite: 740e0b6f-9c23-4d79-ad76-4f3f534501e6 -->

**Formula.** $P(X = x) = \binom{n}{x}p^xq^{n-x}$.

**What we know:** 90% of parts pass inspection, independently; a batch has 8 parts. **What we want:** $P(\text{all pass})$, $P(\text{at least 7 pass})$, the mean and the variance.

**Put in the values.**

- $P(8) = 0.9^8 = \mathbf{0.4305}$.
- $P(7) = 8(0.1)(0.9)^7 = 0.3826$, so $P(X \ge 7) = \mathbf{0.8131}$.
- Mean $8(0.9) = \mathbf{7.2}$; variance $8(0.9)(0.1) = \mathbf{0.72}$.

## Worked example 2: geometric, waiting for a success
<!-- bite: a4314fff-f305-4d85-843a-3e3ca08c5f85 -->

**Formula.** $P(X = x) = q^{x-1}p$, $\;P(X \le x) = 1 - q^x$.

**What we know:** each test of a prototype succeeds with $p = 0.2$, independently; $X$ is the test of the first success. **What we want:** $P(X = 3)$, $P(X \le 3)$, mean and variance.

**Put in the values.**

- $P(X = 3) = 0.8^2(0.2) = \mathbf{0.128}$ (two failures, then a success).
- $P(X \le 3) = 1 - 0.8^3 = \mathbf{0.488}$ (not three failures in a row).
- Mean $1/0.2 = \mathbf{5}$ tests; variance $0.8/0.04 = \mathbf{20}$.

## Seeing worked examples 1 and 2
<!-- bite: e268531f-7cc6-4d60-b9f0-94ffd06a6759 -->

![Left, the binomial pmf for n = 8 and p = 0.9, with the bars at 7 and 8 highlighted, adding to 0.8131. Right, the geometric pmf for p = 0.2, each bar 0.8 times the one before, with the first three adding to 0.488.](../../images/geg413-disc-binom-geom.svg)

## Worked example 3: Poisson counts
<!-- bite: 1784c269-343e-4916-b816-d0bda3b75967 -->

**Formula.** $P(X = x) = e^{-\lambda}\lambda^x/x!$.

**What we know:** a help desk gets on average 4 calls an hour, at random. **What we want:** $P(\text{no calls})$, $P(\text{at most 2})$, $P(\text{more than 2})$.

**Put in the values.**

- $P(0) = e^{-4} = \mathbf{0.0183}$.
- $P(X \le 2) = e^{-4}(1 + 4 + \tfrac{16}{2}) = 13e^{-4} = \mathbf{0.2381}$.
- $P(X > 2) = 1 - 0.2381 = \mathbf{0.7619}$.

## Seeing worked example 3
<!-- bite: 9c2347ff-232b-4dea-891a-eff3766c873c -->

![The Poisson pmf with mean 4: bars at 0, 1 and 2 highlighted (total 0.2381), the rest making up 0.7619. The tallest bars are at 3 and 4.](../../images/geg413-disc-poisson.svg)

## The Poisson approximation to the binomial
<!-- bite: 5049fd14-679c-4c26-b48e-b6ea95798599 -->

When $n$ is large and $p$ small, binomial $(n, p) \approx$ Poisson with $\lambda = np$. A common rule of thumb: $n \ge 20$ and $p \le 0.05$. It saves computing huge binomial coefficients, and it is why rare-defect and rare-error counts are modelled as Poisson.

## Worked example 4: binomial against Poisson
<!-- bite: 38143ab6-37f9-4b70-9832-9f4dd8f3ae2b -->

**Formula.** $\binom{n}{x}p^xq^{n-x} \approx e^{-np}(np)^x/x!$.

**What we know:** 500 chips, each defective with probability 0.004. **What we want:** $P(\text{exactly 3 defective})$ both ways.

**Put in the values.**

- Binomial: $\binom{500}{3}(0.004)^3(0.996)^{497} = \mathbf{0.18081}$.
- Poisson, $\lambda = 500(0.004) = 2$: $e^{-2}\,2^3/3! = \mathbf{0.18045}$. They agree to three decimal places.

## Worked example 5: how many items per box?
<!-- bite: 4963f4ab-47ef-4e97-8746-0bfe47433344 -->

**Formula.** $P(X \ge 2) = 1 - q^n - npq^{n-1}$; increase $n$ until it passes the limit.

**What we know:** a machine makes 0.5% defectives at random. **What we want:** the largest box size $n$ with $P(\text{two or more defective}) \le 0.1$.

**Put in the values:** at $n = 106$, $1 - 0.995^{106} - 106(0.005)(0.995)^{105} = \mathbf{0.0991}$; at $n = 107$ it is 0.1006, over the limit. So **106 items**; the expected number of defectives is then $106(0.005) = 0.53$.

## Seeing worked examples 4 and 5
<!-- bite: 607cd318-b2f2-4831-9b76-1e3c226bea7e -->

![Left, binomial (500, 0.004) bars beside Poisson (2) bars, nearly identical. Right, P(two or more defective) rising with box size n; it crosses the 0.1 limit just after n = 106.](../../images/geg413-disc-approx-box.svg)

## Your turn: defective robot arms
<!-- bite: 663e7426-f74b-4852-b687-b3eedfc2fc8c -->

Defective robot arms per shift follow a Poisson distribution with 6 expected. Find the probability of more than 2 defective arms.

<details><summary>Check</summary>

$P(X > 2) = 1 - e^{-6}(1 + 6 + 18) = 1 - 25e^{-6} = 0.938$.

</details>

## Common pitfalls
<!-- bite: 6ecd0219-a189-476b-80c1-9302ff06ca1f -->

1. **Using the binomial when trials are not independent** or $p$ changes from trial to trial.
2. **Mixing the two geometric forms.** This course counts the trial of the first success ($x = 1, 2, \dots$); some books count failures before it ($x = 0, 1, \dots$, mean $q/p$).
3. **"At least 2" as $1 - P(2)$.** It is $1 - P(0) - P(1)$.
4. **Rescaling $\lambda$ wrongly.** 4 calls an hour is $\lambda = 8$ for two hours.
5. **Using the Poisson approximation** when $p$ is not small.

## Check your understanding
<!-- bite: 77f02b78-d5f9-4775-bf5c-ced9c6aca179 -->

Try each one before you open the answer.

1. <!-- q: exact id="5a206a2f-90b9-4d8a-a0b1-70f7c0b7f539" answer="0.7765" sigfigs="4" -->
   Six components are tested; each passes independently with probability 0.85. What is $P(\text{at least 5 pass})$?

   <details><summary>Answer</summary>

   $P(6) = 0.85^6 = 0.3771$ and $P(5) = 6(0.85^5)(0.15) = 0.3993$, so the total is $0.7765$ (to 4 d.p.).

   </details>

2. <!-- q: exact id="0240778b-a024-4cd0-80b7-f8648419cd4e" answer="0.488" sigfigs="3" -->
   With $p = 0.2$ per test, what is the probability that the first success comes within 3 tests?

   <details><summary>Answer</summary>

   $1 - 0.8^3 = 0.488$.

   </details>

3. <!-- q: mcq id="1a8e0e62-ec62-4d2a-b973-24a0028a816f" -->
   For which distribution are the mean and variance equal?

   - [ ] binomial
   - [ ] geometric
   - [x] Poisson
   - [ ] Bernoulli

   <details><summary>Answer</summary>

   Poisson: both are $\lambda$.

   </details>

4. <!-- q: exact id="21b86853-a695-4ec7-b997-52e0e8fde045" answer="0.1937" sigfigs="4" -->
   10% of tools are defective. In a sample of 10, what is the binomial probability of exactly 2 defective?

   <details><summary>Answer</summary>

   $\binom{10}{2}(0.1)^2(0.9)^8 = 45(0.01)(0.4305) = 0.1937$. (The Poisson approximation with $\lambda = 1$ gives 0.1839.)

   </details>

5. <!-- q: open id="7990101c-24c3-4d0c-9ef4-d124d86982bb" -->
   Why does the Poisson approximation work well for 500 chips at $p = 0.004$?

   <details><summary>Answer</summary>

   $n$ is large and $p$ small, with $np = 2$ moderate: exactly the limit in which the binomial tends to the Poisson.

   </details>

## Before moving on
<!-- bite: 7aec2faf-702a-4c9c-a5d4-4fdb6d7ced5d -->

You can recognise and work the four discrete distributions, use the Poisson approximation, and size a batch. **Next:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01d-continuous-distributions-by-hand|Continuous Distributions by Hand]].

## Related
<!-- bite: ffda51cc-a376-4775-9b11-797ff1ca0d9d -->

- [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions|Random Variables and Distributions]]: Poisson as a limit of the binomial, demonstrated
- [[mathematics/05-probability-statistics/geg-413-question-bank|GEG 413 question bank]]: the binomial and Poisson questions from the past papers
- [[mathematics/05-probability-statistics/index|Probability and Statistics map]]

## About this lesson
<!-- bite: 80e7c77d-55f7-4047-a8ff-9d930a61aaf4 -->

**Level:** Intermediate. **Covers:** Bernoulli, binomial, geometric and Poisson distributions; sums to 1; complements; the Poisson approximation; batch sizing. **Sources:** the GEG 413 lecture notes on special distributions and the course's past papers.
