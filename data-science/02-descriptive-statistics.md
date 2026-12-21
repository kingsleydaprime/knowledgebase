---
id: 2cf61aa0-49a6-4066-8d6e-17c06e93c794
---

# Descriptive Statistics

**Descriptive statistics describe the data you have, and make no claims beyond it.**

## What descriptive statistics are
<!-- bite: a4b5594a-3e42-4139-8b79-f68aef37d665 -->

How would you sum up a class's exam scores in a line? You'd give a typical score, say how spread out the scores were, and note whether a few people pulled the average up. Those are the four things here: the typical value, the spread, the shape, and how two variables move together.

[[data-science/03-inferential-statistics|Inferential statistics]] goes one step further: it generalises from a sample to a whole population.

## Central tendency — the "typical" value
<!-- bite: 9a2cbab7-3fce-42e2-bc3e-35401bc29383 -->

| Measure | What it is | When to use |
|---|---|---|
| **Mean** | the average | symmetric data with no extreme outliers |
| **Median** | the middle value | **skewed** data or data with outliers — robust |
| **Mode** | the most frequent value | categorical data, or finding the most common case |

The single most important instinct: **the mean is not robust to outliers.** One billionaire in a room makes the *mean* income misleading while the *median* stays honest. Income, house prices, and response times are famously right-skewed — report the median. Whenever mean and median diverge a lot, the distribution is skewed, and which one you report can change the story (sometimes dishonestly).

## Dispersion — how spread out the data is
<!-- bite: 7ec34ec2-5fd3-4103-adea-78ced0b11002 -->

A "typical value" means little without knowing the spread around it. Two datasets can share a mean while one is tightly clustered and the other wildly variable.

- **Range** — max − min. Simple, but entirely determined by the two most extreme points.
- **Variance** — the average squared distance from the mean ([[machine-learning/04-probability-and-statistics/02-expectation-and-variance|expectation & variance]]). Squaring makes units awkward.
- **Standard deviation** — the square root of variance, back in the original units — the everyday measure of spread ("scores are 72 ± 8").
- **IQR (interquartile range)** — the range of the middle 50% (Q3 − Q1). Robust to outliers, and the basis of the box plot and a common outlier rule (points beyond 1.5×IQR from the quartiles).

```python
import numpy as np
np.mean(x), np.median(x), np.std(x)
np.percentile(x, [25, 50, 75])   # quartiles → IQR
```

## Distribution shape
<!-- bite: 439b1dc3-863f-4de2-b43a-e27c02565213 -->

Beyond center and spread, the *shape*:

- **Skewness** — asymmetry. **Right-skewed** (positive): a long tail to the right, mean > median (income). **Left-skewed** (negative): long left tail, mean < median. Symmetric ≈ 0.
- **Kurtosis** — "tailedness": how heavy the tails are. High kurtosis means more extreme outliers than a normal distribution — critical in finance, where fat tails mean rare catastrophic events are more likely than a normal model assumes.

Why shape matters: many methods assume roughly normal (bell-shaped) data. Strong skew or heavy tails can invalidate those assumptions, mislead the mean, and call for a transformation (e.g. log) or a robust method. Always *look* at the distribution ([[data-science/05-data-visualization|visualize]] it) before trusting a summary number — this is the heart of [[data-science/04-exploratory-data-analysis|EDA]].

## Correlation — how two variables move together
<!-- bite: 197324ae-8fe8-40cd-ad42-c864567916e9 -->

**Correlation** measures whether two variables rise and fall together, from −1 (perfect inverse) through 0 (none) to +1 (perfect positive):

- **Pearson** — measures *linear* correlation. Misses non-linear relationships and is sensitive to outliers.
- **Spearman** — rank-based; captures any *monotonic* relationship and is robust to outliers. Reach for it when the relationship is non-linear-but-consistent-direction.

```python
import scipy.stats as stats
stats.pearsonr(x, y)    # linear
stats.spearmanr(x, y)   # monotonic, robust
```

**The cardinal warning: correlation is not causation.** Two variables can correlate because one causes the other, because a third thing causes both (a *confounder*), or by pure chance (spurious correlation — ice-cream sales and drownings both rise in summer). Descriptive correlation *describes* an association; establishing *cause* requires the [[data-science/07-causal-inference-and-econometrics|causal inference]] tools, ideally a controlled [[data-science/06-experimentation-and-ab-testing|experiment]]. Confusing the two is the single most common — and most consequential — mistake in data analysis.

## The one habit
<!-- bite: a5e5a8fb-94fd-46a5-b2f5-aba4f733477a -->

Compute the summary numbers *and* plot the data. **Anscombe's quartet** — four datasets with identical mean, variance, and correlation but wildly different shapes (a line, a curve, an outlier-driven fit) — is the classic proof that summary statistics alone lie. Numbers plus a picture, always.

## Related
<!-- bite: 13db432f-e80f-4c18-82cf-a4c6dc1afa13 -->
- [[machine-learning/04-probability-and-statistics/02-expectation-and-variance|Expectation & Variance]] — the probability basis of variance
- [[data-science/03-inferential-statistics|Inferential Statistics]] — generalizing beyond the sample
- [[data-science/04-exploratory-data-analysis|Exploratory Data Analysis]] — descriptive stats as a process

## About this lesson
<!-- bite: 8bf7d202-b2de-4079-8502-002462aba107 -->

**Level:** reference. **Covers:** from the roadmap.sh `data-analyst`/`ai-data-scientist` roadmaps. Summarizing a dataset honestly — the first thing you do with any data, and the foundation [[data-science/03-inferential-statistics|inference]] builds on. Complements the probability basis in [[machine-learning/04-probability-and-statistics/index|foundations]].
