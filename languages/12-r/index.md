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
    - [[languages/12-r/01a-vectors-and-data-frames|01a — Vectors and Data Frames]]: the console, vectors counted from 1, recycling, data frames and a saved script.
    - [[languages/12-r/01b-control-structures-functions-and-the-apply-family|01b — Control Structures, Functions and the Apply Family]]: if, loops, writing functions, and apply, lapply and sapply. *Coming soon.*
2. [[languages/12-r/02-sampling-from-distributions|02 — Sampling from Distributions]]: drawing samples from Bernoulli, geometric, Poisson, Gaussian and gamma distributions.
3. [[languages/12-r/03-probability-ideas-in-r|03 — Probability Ideas in R]]: seeing conditioning, convolutions and the law of large numbers by simulation.
4. [[languages/12-r/04-modelling-real-data|04 — Modelling Real Data]]: fitting a model to real data and checking the fit with plots.
5. [[languages/12-r/05-capstone-1-parsing-and-aggregating-logwatch|05 — Capstone 1: Parsing and Aggregating Logwatch]]: parsing a 24-line log fixture into vectors and a frame, and aggregating by host, path and status class.
6. [[languages/12-r/06-capstone-2-simulating-the-success-rate|06 — Capstone 2: Simulating the Success Rate]]: one seeded simulation of the fixture success rate, read checkpoint by checkpoint.
7. [[languages/12-r/07-capstone-3-fitting-and-reporting-logwatch|07 — Capstone 3: Fitting and Reporting Logwatch]]: one exact least-squares fit on generated daily counts, residuals checked, extrapolation flagged, and the full programme reported.

Interview prep: [[languages/12-r/interview/index|R Interview Prep]] — 32 questions on vectors and data frames, sampling and probability, and modelling and simulation.

## About this subject

- **Level:** beginner.
- **Source:** planned from the GEG 222 (Introduction to Engineering Statistics, laboratory) outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide.
- **Checked:** no R was available, so the programmes were written but not run, and each is labelled that way. Every numeric claim was computed in Python with fixed seeds; sampling traces are labelled as Python models, because R's `set.seed` stream differs.
