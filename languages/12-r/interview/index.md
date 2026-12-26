---
id: 956e36e1-560a-43bf-a7de-746ae5f59b45
kind: reference
---

# R — Interview Prep

Question bank from the [[languages/12-r/index|R course]], written from GEG 222 laboratory statistics in R: vectors and data frames first, then sampling and probability, then modelling and simulation.

Format: the question, what a **strong answer covers**, a follow-up, and the **detail worth adding** that separates memorised from understood.

## Files
1. [[languages/12-r/interview/01-vectors-and-data-frames|01 — Vectors and Data Frames]] — recycling silent and warning shapes, counting from $1$, ranges, frame columns, rows and cells, row subsetting by test, vectorised traces, type coercion, and categories without inventing factors
2. [[languages/12-r/interview/02-sampling-and-probability|02 — Sampling and Probability]] — Bernoulli, geometric, Poisson, Gaussian and gamma draw shapes with seeded modelled traces, fraction-exact binomial and closed-form Poisson values, a Gaussian range, conditioning, Bayes on counts, exact convolution, and Poisson means adding
3. [[languages/12-r/interview/03-modelling-and-simulation-honesty|03 — Modelling and Simulation Honesty]] — reading seeded checkpoints, simulation versus proof, when simulation misleads, least squares by hand with residuals summing to zero, the `lm()` fragment, extrapolation flags, modelled-plot honesty, and generating rules as answer keys

The capstone these questions probe is [[languages/12-r/10-capstone-1-parsing-and-aggregating-logwatch|10 — Capstone 1: Parsing and Aggregating Logwatch]], continued in [[languages/12-r/11-capstone-2-simulating-the-success-rate|11 — Capstone 2: Simulating the Success Rate]] and [[languages/12-r/12-capstone-3-fitting-and-reporting-logwatch|12 — Capstone 3: Fitting and Reporting Logwatch]].

## The three answers that matter most

If you prepare nothing else:

1. **"Recycling that owes a warning"** (01) — trace $c(7, 8, 9, 10) + c(100, 200, 300)$ position by position and say why a warning should ride along. It is the whole vector model in one question.
2. **"Bayes on a $10{,}000$-person table"** (02) — count $160$ true positives against $392$ false alarms and land at $\frac{20}{69}$. It separates people who recite rates from people who can condition.
3. **"Law of large numbers checkpoints, this seed this machine"** (03) — read $0.4$, $0.63$, $0.587$, $0.6016$ held against the expected value $0.6$, and say which part is theorem and which part is seed. It is the habit this subject is built on.

## Where the rest lives

| Topic you are chasing | Go deeper |
|---|---|
| Probability basics, taught from scratch | [[mathematics/05-probability-statistics/03-probability/01-probability|Probability]] |
| Random variables and distributions, including gamma | [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions|Distributions]] |
| Bayes' theorem as machine learning uses it | [[machine-learning/04-probability-and-statistics/03-bayes-theorem|Conditional Probability and Bayes' Theorem]] |
| Distributions in the machine-learning section | [[machine-learning/04-probability-and-statistics/01-distributions|Probability Distributions]] |
| Describing data and inferring beyond it | [[data-science/02-descriptive-statistics|Descriptive Statistics]] and [[data-science/03-inferential-statistics|Inferential Statistics]] |
| The same interview discipline in another language | [[languages/06-python/interview/01-the-python-round|Python Interview Questions: The Language Round]] and [[languages/01-java/interview/index|Java — Interview Prep]] |

## About this bank

- **Source:** planned from the GEG 222 outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide.
- **Checked:** no R was available, so every R spelling is a fragment that should return the stated values, every seeded trace is a Python model labelled that way, and every probability and fit is computed exactly in `scripts/diagrams/r_course.py`.

## Related
- [[languages/12-r/index|R course]]
- [[languages/12-r/12-capstone-3-fitting-and-reporting-logwatch|12 — Capstone 3: Fitting and Reporting Logwatch]] — the independent build these answers feed
- [[languages/projects|Projects]] — the languages project shelf

