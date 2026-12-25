# Probability and Statistics

## What probability and statistics are

**Probability and statistics are the mathematics of describing data you have and reasoning about data you do not.**

Each topic appears once: [[ss1-ss3-course-outline|SS1–SS3]] statistics and probability first, then [[uni-math-course-outline|university]] probability and mathematical statistics.

> **The one idea:** every summary is a compression, and compression loses information. A mean hides a bimodal split; a $p$-value hides an effect size; a $95\%$ confidence interval hides that the $95\%$ describes the *procedure* rather than the interval. This course teaches the tools and, in the same breath, exactly what each one throws away.

## Lessons

Strictly sequential. Inference needs distributions, which need probability, which needs the descriptive vocabulary.

1. [[01-descriptive-statistics/01-descriptive-statistics|01 — Descriptive Statistics]] — mean, median, mode, grouped data, and **Anscombe's quartet**: four datasets agreeing on every statistic and looking nothing alike
2. [[02-dispersion-and-cumulative-frequency/01-dispersion|02 — Dispersion and Cumulative Frequency]] — range, IQR, variance, ogives, outliers, and **why the variance formula divides by $n-1$**, demonstrated rather than asserted
3. [[02-dispersion-and-cumulative-frequency/02-frequency-tables-by-hand|03 — Frequency Tables by Hand]] — grouped data, interpolated median and quartiles, skewness and kurtosis
4. [[03-probability/01-probability|04 — Probability]] — sample spaces, the rules, conditional probability, Bayes, and why a **99%-accurate test is wrong 91% of the time it fires**
5. [[03-probability/02-probability-by-hand|05 — Probability by Hand]] — counting, events as subsets, Bayes, switching networks
6. [[04-random-variables-and-distributions/01-distributions|06 — Random Variables and Distributions]] — expectation, variance, and the five distributions worth knowing, each tied to the mechanism that produces it
7. [[04-random-variables-and-distributions/02-random-variables-by-hand|07 — Random Variables by Hand]] — pdf, cdf, moments and percentiles worked on paper
8. [[04-random-variables-and-distributions/03-moment-generating-functions|08 — Moment-Generating Functions]] — one function whose derivatives give every moment
9. [[04-random-variables-and-distributions/04-discrete-distributions-by-hand|09 — Discrete Distributions by Hand]] — Bernoulli, binomial, geometric and Poisson counts
10. [[04-random-variables-and-distributions/05-continuous-distributions-by-hand|10 — Continuous Distributions by Hand]] — uniform, exponential and normal measurements, and combining components
11. [[04-random-variables-and-distributions/06-chebyshevs-inequality|11 — Chebyshev's Inequality]] — how much probability lies near the mean, for any distribution
12. [[04-random-variables-and-distributions/07-the-multinomial-distribution|12 — The Multinomial Distribution]] — counts across more than two outcomes
13. [[04-random-variables-and-distributions/08-the-gamma-distribution|13 — The Gamma Distribution]] — waiting times for several events, and the gamma function
14. [[04-random-variables-and-distributions/09-covariance-and-correlation|14 — Covariance and Correlation]] — joint, marginal and conditional distributions, and how two random variables move together
15. [[04-random-variables-and-distributions/10-functions-of-random-variables|15 — Functions of Random Variables]] — the cdf method, Jacobians, products and polar coordinates
16. [[04-random-variables-and-distributions/11-the-theory-of-errors|16 — The Theory of Errors 1: Combining Errors]] — systematic and random errors, and the error in a sum, a product and a power
17. [[04-random-variables-and-distributions/12-the-theory-of-errors-2|17 — The Theory of Errors 2: The Normal Law of Errors]] — the bell curve, standard deviation, standard error, and combining random errors
18. [[05-inference-and-estimation/01-inference|18 — Inference and Estimation]] — the Central Limit Theorem, standard error, confidence intervals, hypothesis tests, and what a $p$-value is not
19. [[05-inference-and-estimation/02-sampling-distributions-by-hand|19 — Sampling Distributions by Hand]] — the CLT, chi-square, t and F worked with numbers
20. [[05-inference-and-estimation/03-estimation-mle-and-bayes|20 — Estimation: Maximum Likelihood and Bayes]] — two ways of turning a sample into a guess at a parameter
21. [[05-inference-and-estimation/04-hypothesis-tests-and-decisions|21 — Hypothesis Tests and Decisions]] — acceptance and rejection regions, and weighing the two kinds of error
22. [[05-inference-and-estimation/05-regression-analysis|22 — Regression Analysis]] — fitting a line by least squares and testing it
23. [[05-inference-and-estimation/06-analysis-of-variance|23 — Analysis of Variance]] — testing whether several group means differ, with the F-test (ANOVA)
24. [[06-stochastic-processes/01-markov-chains|24 — Stochastic Processes]] — Markov chains, random walks, queues, and **why the last 10% of capacity is unusable**
25. [[06-stochastic-processes/02-stochastic-processes-and-the-bernoulli-process|25 — Stochastic Processes and the Bernoulli Process]] — families of random variables over time, and the simplest one
26. [[06-stochastic-processes/03-markov-chains-n-step-by-hand|26 — Markov Chains: n-Step Probabilities by Hand]] — where a chain is after n steps, worked with matrices
27. [[06-stochastic-processes/04-steady-state-and-regular-chains|27 — The Steady State and Regular Chains]] — the distribution one more step leaves unchanged
28. [[06-stochastic-processes/05-absorbing-chains|28 — Absorbing Markov Chains]] — states a chain can enter but never leave, and how long it takes to get there
29. [[06-stochastic-processes/06-continuous-time-stochastic-processes|29 — Continuous-Time Stochastic Processes]] — the Poisson process: counts in intervals, exponential gaps, gamma waiting times and Poisson moments
30. [[06-stochastic-processes/07-memoryless-superposition-and-thinning|30 — Memoryless Times, Superposition and Thinning]] — splitting and merging streams, racing clocks, and the ferry waiting-time problem
31. [[06-stochastic-processes/08-renewal-processes|31 — Renewal Processes]] — coming soon — events that restart a clock, and the renewal equation
32. [[06-stochastic-processes/09-replacement-models|32 — Replacement Models]] — coming soon — when to replace equipment that wears out or fails

**Practice:** [[geg-413-question-bank|GEG 413 question bank]] — four past papers with worked answers, each linked to its lesson. Six timed mock exams, four of them those real papers, are on the course page, [[old-unilag-systems-engineering/400l/geg-413-engineering-statistics|GEG 413 Engineering Statistics]].
**Practice:** [[06-stochastic-processes/ssg-411-question-bank|SSG 411 question bank]] — four past papers on Markov chains and the Poisson process, with worked answers, each linked to its lesson.

## Where the two curricula meet

| Lesson | Secondary source | University source |
| :--- | :--- | :--- |
| Descriptive statistics | SS1 T3 — frequency tables, charts, mean/median/mode | assumed |
| Dispersion, cumulative frequency | SS2 T3 — ogives, range, variance, standard deviation | assumed |
| Probability | SS2 T3 basic; SS3 T2 mutually exclusive, independent, tree diagrams | Y3S2 probability spaces |
| Distributions | — | Y3S2 — random variables, Normal, Binomial, Poisson |
| Inference | — | Y3S2 — central limit theorem, parameter estimation |
| Stochastic processes | — | Y4S2 — Markov chains, Poisson processes |

## What the labs show


- **Anscombe's quartet** — seven statistics agreeing across four datasets to within $0.006$, and text scatter plots showing a line, a parabola, an outlier and a vertical stack.
- **The $n-1$ correction** — 200,000 samples of size 5: dividing by $n$ lands at exactly $80\%$ of the true variance, which is $\frac{n-1}{n}$.
- **The base rate fallacy** — counted out over 100,000 people: 99 true positives against 999 false ones.
- **Monty Hall with a control** — a *knowing* host gives $\tfrac13$ / $\tfrac23$; a host opening at random gives no advantage at all, isolating knowledge as the mechanism.
- **Poisson as a binomial limit** — the gap shrinking by a factor of ten for every tenfold increase in $n$.
- **Confidence interval coverage** — 10,000 intervals per sample size, showing $z$-intervals cover only $87.7\%$ at $n=5$ and still fall marginally short at $n=100$.
- **$p$-values under a true null** — uniform to the decile, with $5.6\%$ falling below $0.05$.
- **M/M/1 queueing** — a $10\%$ traffic rise multiplying the queue eleven-fold.

## How to study this

1. **Attempt the prediction before reading on.** Every lesson stops once and asks you to commit. The answers sit at the end of *Check your understanding*, never beside the question.
2. **Trust the count over the formula.** Bayes is easier as a table of 100,000 people than as an equation, and the lessons do it that way first.
3. **Simulate to check, derive to claim.** Every simulation here carries $1/\sqrt{N}$ error; it confirms arithmetic, it does not establish results.
4. **Watch what each tool discards.** That is the thread through all six lessons, and the reason the labs are built the way they are.

## About this subject

- **Level:** beginner to advanced. Lessons 1–2 are for beginners; functions of random variables, inference and Markov chains are the hardest.
- **Sources:** the SS1–SS3 NERDC outline, the university maths course outline, and the GEG 413 and SSG 411 past papers in the question banks.
- **Checked:** every lab was run, and its expected output was copied from that run.

## Related

- [[mathematics/index|mathematics/]] — the parent course and the full topic map
- [[02-discrete-math/06-combinatorics-and-counting|Combinatorics]] — the counting probability is built on
- [[04-linear-algebra/06-eigenvalues/01-eigenvalues-and-eigenvectors|Eigenvalues]] — the steady state of a Markov chain, algebraically
- [[machine-learning/index|machine-learning/]] — where distributions, inference and the CLT are used daily
