---
id: a2a474dc-c776-49ff-803d-4a27e4e4c819
---

# Hypothesis Tests and Decisions

**A hypothesis test splits the possible observations into an acceptance region and a rejection region, and chooses the split by weighing the probabilities of the two kinds of error.**

## Before you start
<!-- bite: e943325d-5b53-4867-b7eb-0613a044ce44 -->

You should have worked through [[mathematics/05-probability-statistics/05-inference-and-estimation/01b-estimation-mle-and-bayes|Estimation: Maximum Likelihood and Bayes]].

After this lesson you will be able to:

1. state a null and an alternative hypothesis, and say whether each is simple or composite;
2. compute the Type I error $\alpha$, the Type II error $\beta$ and the power for a given decision rule;
3. choose a critical value for a given $\alpha$, and explain how sample size trades the two errors;
4. apply the maximum-likelihood and MAP tests, and state the Bayes and minimax tests;
5. test a claim from a binomial or Poisson count.

## What a hypothesis test decides
<!-- bite: cc503101-b1c7-44b9-abdc-2fb556a58f15 -->

[[mathematics/05-probability-statistics/05-inference-and-estimation/01-inference|Inference and Estimation]] introduced hypothesis tests and $p$-values. Here they are treated as decisions. Before seeing the data, how do you decide which results will make you reject a claim?

A **statistical hypothesis** is a statement about the distribution of the data. $H_0$ (the null) is tested against $H_1$ (the alternative). A hypothesis is **simple** if it fixes every parameter ($p = 0.05$) and **composite** otherwise ($p < 0.05$).

## The two kinds of error
<!-- bite: 15eb5de2-6468-4174-a474-3510c462c7be -->

A test splits the possible observations into $R_0$ (accept $H_0$) and $R_1$ (the **critical region**: reject $H_0$). Four outcomes:

| | Decide $H_0$ | Decide $H_1$ |
| :--- | :--- | :--- |
| $H_0$ true | correct | **Type I error**, probability $\alpha$ (the size or significance level) |
| $H_1$ true | **Type II error**, probability $\beta$ | correct; $1 - \beta$ is the **power** |

For a fixed sample size, shrinking one error grows the other. Only more data reduces both.

## Think of it like this
<!-- bite: 6743647b-108e-43fb-b609-0e23bd08dbb9 -->

Think of a court trial. The accused is presumed innocent: that is $H_0$. Convicting an innocent person is a Type I error; freeing a guilty one is a Type II error. Demanding more proof before convicting makes the first error rarer and the second more common; only more evidence overall, a bigger sample, reduces both.

Where it stops matching: a court never learns the truth for certain, but in a designed test you can calculate both error probabilities before collecting any data.

## Worked example 1: the size of a test
<!-- bite: b1b66505-205d-41da-81fe-6e18512b80af -->

**Formula.** $\alpha = P(X \in R_1 \mid H_0)$.

**What we know:** memory chips fail with probability 0.05. A new process is tried on 200 chips; it is adopted if $X$, the number that fail, is at most 5. $H_0$: $p = 0.05$ (no change); $H_1$: $p < 0.05$ (improvement). **What we want:** $\alpha$.

**Put in the values.**

- Wrongly adopting means $X \le 5$ when $p = 0.05$: $\alpha = \sum_{k=0}^{5}\binom{200}{k}(0.05)^k(0.95)^{200-k} = \mathbf{0.0623}$.
- With the Poisson approximation ($\lambda = 10$): $\sum_{k=0}^5 e^{-10}10^k/k! = 0.0671$.
- $H_0$ is simple; $H_1$ is composite.

## Worked example 2: the Type II error
<!-- bite: df680eef-8b89-45b2-80ee-cc1d99f8734b -->

**Formula.** $\beta = P(X \in R_0 \mid H_1)$.

**What we know:** the same rule, but now suppose the new process really has $p = 0.02$. **What we want:** $\beta$.

**Put in the values:** missing the improvement means $X > 5$: $\beta = 1 - \sum_{k=0}^5\binom{200}{k}(0.02)^k(0.98)^{200-k} = \mathbf{0.2133}$ (Poisson with $\lambda = 4$: 0.2149).

## Seeing worked examples 1 and 2
<!-- bite: ce688faf-097b-4ac8-a29d-857e670e1ba6 -->

![Two binomial pmfs for 200 chips with the cut-off between 5 and 6. Left, under p = 0.05 the bars at 0 to 5 are highlighted: α = 0.0623. Right, under p = 0.02 the bars from 6 up are highlighted: β = 0.2133.](../../images/geg413-test-chips.svg)

## Worked example 3: errors for a normal mean
<!-- bite: a3df0bb5-86cf-4b24-a67e-04058e0caa87 -->

**Formula.** Power function $g(\mu) = P(\bar X \ge c;\ \mu) = 1 - \Phi\!\Big(\dfrac{c - \mu}{\sigma/\sqrt n}\Big)$; $\alpha = g(\mu_0)$; $\beta(\mu_1) = 1 - g(\mu_1)$.

**What we know:** $X$ is normal with $\sigma = 10$; $n = 25$, so $\operatorname{SD}(\bar X) = 2$. $H_0$: $\mu = 50$; $H_1$: $\mu > 50$; reject if $\bar x \ge 52$. **What we want:** $\alpha$, and $\beta$ at $\mu = 53$ and $55$.

**Put in the values.**

- $\alpha = 1 - \Phi(1) = \mathbf{0.1587}$.
- $\beta(53) = \Phi(-0.5) = \mathbf{0.3085}$; $\beta(55) = \Phi(-1.5) = \mathbf{0.0668}$.

## Worked example 4: choosing the critical value
<!-- bite: c14d6b2e-6136-467d-95fc-da81935e9514 -->

**Formula.** $1 - \Phi\!\big(\tfrac{c - 50}{2}\big) = 0.05$ gives $c = 50 + 1.645(2)$.

**What we know:** the test of worked example 3. **What we want:** $c$ for $\alpha = 0.05$, then $\beta(55)$; then the same with $n = 100$.

**Put in the values.**

- $c = \mathbf{53.29}$; $\beta(55) = \Phi\big((53.29 - 55)/2\big) = \Phi(-0.855) = \mathbf{0.196}$. Lowering $\alpha$ from 0.159 to 0.05 raised $\beta$ from 0.067 to 0.196.
- With $n = 100$, $\operatorname{SD}(\bar X) = 1$: $c = 51.645$ and $\beta(55) = \Phi(-3.355) = \mathbf{0.0004}$. More data cut both errors.

## Seeing worked examples 3 and 4
<!-- bite: b062b1d6-7b96-4c8f-b0c9-63e1f6393b87 -->

![Power curves against the true mean. For n = 25 with cut-off 52 the curve is 0.159 at μ = 50; with cut-off 53.29 it is 0.05 at μ = 50 but rises more slowly. For n = 100 with cut-off 51.645 it is 0.05 at μ = 50 and almost 1 by μ = 55.](../../images/geg413-test-power.svg)

## Decision rules
<!-- bite: 45735aaa-d427-4144-9dc6-6c13b3adc0f3 -->

With the likelihood ratio $\Lambda(x) = \dfrac{f(x \mid H_1)}{f(x \mid H_0)}$, decide $H_1$ when $\Lambda(x)$ exceeds a threshold $\eta$:

| Test | Threshold $\eta$ | Use when |
| :--- | :--- | :--- |
| Maximum likelihood | 1 | no priors, no costs |
| MAP | $P(H_0)/P(H_1)$ | priors known; minimises the total error probability |
| Bayes | $\dfrac{(C_{10} - C_{00})P(H_0)}{(C_{01} - C_{11})P(H_1)}$ | priors and costs $C_{ij}$ (decide $i$ when $j$ is true) known; minimises average cost |
| Neyman–Pearson | chosen so that $\alpha$ equals a set value | priors unknown; maximises power at that $\alpha$ |
| Minimax | the Bayes test for the least favourable prior | priors unknown; minimises the worst-case cost |

With equal priors MAP is ML; with 0–1 costs Bayes is MAP.

## Worked example 5: a binary communication system
<!-- bite: 92b399ca-e366-4c24-b15d-c5340154888e -->

**Formula.** ML: decide $H_1$ if $\Lambda(x) > 1$. MAP: if $\Lambda(x) > P(H_0)/P(H_1)$.

**What we know:** every $T$ seconds a 0 or a 1 is sent; noise is normal with mean 0 and variance 1, so $x \sim N(0, 1)$ under $H_0$ and $N(1, 1)$ under $H_1$. The receiver observes $x = 0.6$. **What we want:** the ML decision and its error probabilities; then the MAP decision if $P(H_0) = 2/3$.

**Put in the values.**

- $\Lambda(x) = \dfrac{e^{-(x - 1)^2/2}}{e^{-x^2/2}} = e^{x - 1/2}$.
- **ML:** $\Lambda > 1 \iff x > 0.5$. Since $0.6 > 0.5$, decide **a 1 was sent**. $P_I = 1 - \Phi(0.5) = \mathbf{0.3085}$; $P_{II} = \Phi(-0.5) = \mathbf{0.3085}$.
- **MAP:** $\Lambda > 2 \iff x > 0.5 + \ln 2 = 1.193$. Since $0.6 < 1.193$, decide **a 0 was sent**. $P_I = 1 - \Phi(1.193) = \mathbf{0.1164}$; $P_{II} = \Phi(0.193) = \mathbf{0.5766}$.

## Seeing worked example 5
<!-- bite: 047c5ffa-b8de-42c6-b79c-9fbf00f7f292 -->

![The pdfs of x given a 0 was sent, N(0, 1), and given a 1 was sent, N(1, 1). The ML threshold 0.5 and MAP threshold 1.193 are dashed; the received 0.6 lies between them. The ML error areas, each 0.3085, are shaded.](../../images/geg413-test-binary.svg)

## Worked example 6: testing a claim from a count
<!-- bite: 48990806-207c-4a05-8a56-99067595afe7 -->

**Formula.** $p$-value $= P(\text{a result at least this extreme} \mid H_0)$; reject at 5% if it is below 0.05.

**What we know:** a machine is claimed to make at most $1/6$ defective chips. On the first day, 6 of 20 are defective. **What we want:** can the claim be rejected at 5%?

**Put in the values:** under $p = 1/6$, $P(X \ge 6) = 1 - \sum_{k=0}^{5}\binom{20}{k}(\tfrac16)^k(\tfrac56)^{20-k} = \mathbf{0.102} > 0.05$. The claim **cannot** be rejected: 6 or more happens about 1 day in 10 even if the claim is true.

## Your turn: a fair coin?
<!-- bite: fef15a5c-d9c7-480a-8dfc-caae4a0afe48 -->

A coin is tossed 20 times and shows 15 heads. Test $H_0$: fair, against $H_1$: biased towards heads, at 5%.

<details><summary>Check</summary>

$P(X \ge 15 \mid p = 0.5) = \sum_{k=15}^{20}\binom{20}{k}/2^{20} = 0.0207 < 0.05$: reject $H_0$; the coin appears biased towards heads.

</details>

## Common pitfalls
<!-- bite: 4be5e79a-1d6c-4224-b233-f492cf3c4cdd -->

1. **Swapping the errors.** Type I rejects a true $H_0$; Type II accepts a false one.
2. **Thinking a smaller $\alpha$ is free.** For fixed $n$ it raises $\beta$.
3. **"Accepting" $H_0$ as proof.** Not rejecting only means the data are consistent with it.
4. **Computing $P(X = 6)$ instead of $P(X \ge 6)$** for a $p$-value.
5. **Using the ML threshold when priors are unequal.**

## Check your understanding
<!-- bite: 13e7ffd5-593a-4ff7-b912-c63e69a0b74c -->

Try each one before you open the answer.

1. <!-- q: exact id="ac7843ea-a34c-4a5c-8853-c4f9145b7cc1" answer="0.0228" sigfigs="3" -->
   $H_0$: $\mu = 100$ against $H_1$: $\mu = 104$. The sample mean has standard deviation 1.5, and $H_0$ is rejected when $\bar x > 103$. What is $\alpha$?

   <details><summary>Answer</summary>

   $1 - \Phi\big((103 - 100)/1.5\big) = 1 - \Phi(2) = 0.0228$.

   </details>

2. <!-- q: mcq id="698612cc-947e-4c60-a9f9-d51acd8219ed" -->
   Which is a Type II error?

   - [ ] rejecting $H_0$ when it is true
   - [x] accepting $H_0$ when $H_1$ is true
   - [ ] rejecting $H_0$ when $H_1$ is true
   - [ ] choosing $\alpha$ too large

   <details><summary>Answer</summary>

   Type II is missing a real effect: deciding $H_0$ when $H_1$ holds.

   </details>

3. <!-- q: exact id="84878276-bed2-4b1f-9b17-220fea87438f" answer="1.599" sigfigs="4" -->
   A received signal $x$ is $N(0, 1)$ under $H_0$ and $N(1, 1)$ under $H_1$, so the likelihood ratio is $e^{x - 1/2}$. With $P(H_0) = 3/4$, the MAP rule decides $H_1$ when the ratio exceeds $P(H_0)/P(H_1)$. What is the threshold on $x$?

   <details><summary>Answer</summary>

   $e^{x - 1/2} > 3 \iff x > 0.5 + \ln 3 = 1.599$.

   </details>

4. <!-- q: mcq id="bd86b8cb-281a-485d-bb69-c782b9e40b6f" -->
   How can both $\alpha$ and $\beta$ be reduced at once?

   - [ ] move the critical value up
   - [ ] move the critical value down
   - [x] take a larger sample
   - [ ] use a one-sided test

   <details><summary>Answer</summary>

   Moving the cut-off trades one error for the other; only more data narrows both distributions.

   </details>

5. <!-- q: open id="7dab21bf-7bb1-4f32-87a7-f041388603c8" -->
   A firm sells 3.5 cars a month on average. After an advertising campaign it sells 7. Is that significant at 5%?

   <details><summary>Answer</summary>

   Under Poisson(3.5), $P(X \ge 7) = 0.065 > 0.05$: not significant at 5%. A month of 7 sales is unusual but not rare enough to credit the campaign.

   </details>

## Before moving on
<!-- bite: a83aa878-e787-405e-84ed-5e2633b97381 -->

You can set up a test, compute its errors and power, and decide by ML or MAP. **Next:** [[mathematics/05-probability-statistics/05-inference-and-estimation/02-regression-analysis|Regression Analysis]].

## Related
<!-- bite: f68a4fd0-32bb-4064-83e0-61e28de22f65 -->

- [[mathematics/05-probability-statistics/05-inference-and-estimation/01-inference|Inference and Estimation]]: $p$-values and what they are not
- [[operations-research/14-decision-analysis-and-game-theory|Decision Analysis and Game Theory]]: decisions with payoffs instead of error rates
- [[mathematics/05-probability-statistics/geg-413-question-bank|GEG 413 question bank]]: the hypothesis-test questions from the past papers
- [[mathematics/05-probability-statistics/index|Probability and Statistics map]]

## About this lesson
<!-- bite: ec05b8ca-5644-4a76-bc58-a6531fbd0ef2 -->

**Level:** Advanced. **Covers:** simple and composite hypotheses, critical regions, Type I and II errors, power, choosing a critical value, ML, MAP, Bayes, Neyman–Pearson and minimax tests, and binomial and Poisson claim tests. **Sources:** the GEG 413 handwritten notes on decision theory and the course's past papers.
