# R

## What R is

**R is a programming language made for statistics: you load data, summarise and plot it, and draw samples from any distribution in a few lines.**

## By the end you'll be able to

- work with vectors and data frames, and summarise and plot data;
- draw samples from common distributions and compute probabilities exactly;
- tell what a simulation shows from what needs a proof;
- fit a line by least squares, check its residuals, and flag extrapolation;
- build a logwatch programme that counts, samples, fits and reports.

## Lessons

- [[languages/12-r/00-introduction|00 — Introduction to R]]: what R is for, the route through the subject, and what to have ready.
1. [[languages/12-r/01-installing-and-setting-up-r|01 — Installing and Setting Up R]]: installing R and RStudio, the version, an `r-course` project, the console and a first script.
2. [[languages/12-r/02-vectors-and-data-frames|02 — Vectors and Data Frames]]: the console, vectors counted from 1, recycling, data frames and a saved script.
3. [[languages/12-r/03-control-structures-functions-and-the-apply-family|03 — Control Structures, Functions and the Apply Family]]: if, loops, writing functions, and apply, lapply and sapply.
4. [[languages/12-r/04-sampling-from-distributions-1|04 — Sampling from Distributions 1: Bernoulli, Binomial and Geometric]]: Bernoulli and binomial draws, then geometric failures-before-success draws.
5. [[languages/12-r/05-sampling-from-distributions-2|05 — Sampling from Distributions 2: Poisson, Gaussian, Gamma and Worked Examples]]: Poisson, Gaussian and gamma draws, with worked examples and the sampling script.
6. [[languages/12-r/06-probability-ideas-in-r-1|06 — Probability Ideas in R 1: Conditioning, Bayes, Convolution and the Law of Large Numbers]]: Conditioning and Bayes from counts, convolution of independent variables, and the law of large numbers watched in a seeded run.
7. [[languages/12-r/07-probability-ideas-in-r-2|07 — Probability Ideas in R 2: Worked Examples]]: Six worked examples: rain given cloud, the medical test, two Bernoulli trials, two dice, Poisson sums, and reading the checkpoints.
8. [[languages/12-r/08-modelling-real-data-1|08 — Modelling Real Data 1: Generated Data, Least Squares and Residuals]]: Generated data with a stated rule, least squares from the four sums, residuals, and the lm spellings.
9. [[languages/12-r/09-modelling-real-data-2|09 — Modelling Real Data 2: Worked Examples: Fitting by Hand]]: Four worked examples: five points by hand, the eight-week fit, residuals and the explained share, and prediction past the data.
10. [[languages/12-r/10-capstone-1-parsing-and-aggregating-logwatch|10 — Capstone 1: Parsing and Aggregating Logwatch]]: parsing a 24-line log fixture into vectors and a frame, and aggregating by host, path and status class.
11. [[languages/12-r/11-capstone-2-simulating-the-success-rate|11 — Capstone 2: Simulating the Success Rate]]: one seeded simulation of the fixture success rate, read checkpoint by checkpoint.
12. [[languages/12-r/12-capstone-3-fitting-and-reporting-logwatch|12 — Capstone 3: Fitting and Reporting Logwatch]]: one exact least-squares fit on generated daily counts, residuals checked, extrapolation flagged, and the full programme reported.

Interview prep: [[languages/12-r/interview/index|R Interview Prep]] — 32 questions on vectors and data frames, sampling and probability, and modelling and simulation.

## About this subject

- **Level:** beginner.
- **Source:** planned from the GEG 222 (Introduction to Engineering Statistics, laboratory) outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide.
- **Checked:** no R was available, so the programmes were written but not run, and each is labelled that way. Every numeric claim was computed in Python with fixed seeds; sampling traces are labelled as Python models, because R's `set.seed` stream differs.
