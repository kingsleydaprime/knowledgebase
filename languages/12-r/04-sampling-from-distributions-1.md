---
id: 0888246d-e0ec-47d8-a915-e9f9cc776f03
---

# Sampling from Distributions 1: Bernoulli, Binomial and Geometric

**Sampling in R means asking a distribution for values: `rbinom` counts successes and `rgeom` counts failures before the first success, each returning a vector of draws.**

## Before you start
<!-- bite: 03ab505a-7ecc-4d5b-a55b-9bd3df649d05 -->

You should be able to build and index a vector from [[languages/12-r/02-vectors-and-data-frames|02 — Vectors and Data Frames]]: `c(12, 18, 15, 9)`, `scores[3]`, and recycling. Comfort with a probability as a number between $0$ and $1$ is enough for the rest.

After this lesson you will be able to:

1. Say what one Bernoulli draw and one geometric draw mean, in plain words.
2. Name the R spellings — `rbinom` and `rgeom`, as fragments — and say what vector each should return.
3. Compute two exact probabilities by hand: a binomial count and a geometric value.
4. Read a seeded trace honestly: these draws come from a Python model with a fixed seed, so they teach the shape of sampling, not R's own stream.

Nothing here was run on the authoring machine: there is no R there (one bounded recheck: `which Rscript R` found nothing; `/usr/lib/R` and `/opt/R*` do not exist; nothing was installed or downloaded), so every R call below is written-not-run — what it *should* return, with the numbers computed in pure Python in `scripts/diagrams/r_course.py`.

## What sampling from distributions is
<!-- bite: 9998159f-6fa3-4a56-af1d-c0b8060734fa -->

Where would a statistician get a thousand plausible classes of students without waiting for them? From a distribution: a rule that says how likely each value is. Sampling asks that rule for values, one draw at a time, and collects them into a vector — the same kind of vector `scores` was in [[languages/12-r/02-vectors-and-data-frames|lesson 02]], except now R fills it. The distribution also answers questions directly: instead of drawing, you can ask for the exact probability of a value. This lesson teaches both directions, draw and probability, for five distributions.

## Think of it like this
<!-- bite: d2928209-0dae-47fc-9531-05e3852c6aa7 -->

Think of each distribution as a loaded bag of tickets. Bernoulli is a bag with two ticket kinds, success and failure, in a stated mix. Geometric is "draw until the first success, and count the failures before it". Poisson is "count how many arrivals land in one fixed window". Gaussian is a target-centred scatter of measurements. Gamma is a waiting-time bag, always positive and right-skewed.

**Where the analogy stops working.** A real bag holds a fixed number of tickets, so draws deplete it. These bags are rules, not stocks: every draw is independent of the last, and the rule — not the remaining tickets — fixes the odds.

## Where we stopped
<!-- bite: 73d9b9a2-b7df-42c8-ad8a-e092e542a11d -->

[[languages/12-r/01-installing-and-setting-up-r|Lesson 01]] made the `r-course` project with `hello.R`, and [[languages/12-r/02-vectors-and-data-frames|lesson 02]] added `first_script.R`, where `scores` was typed by hand and `class_frame` held three students. This lesson adds its sampling lines to the same project, under one name, `draws`. The next sampling lesson fills it again with three more distributions.

## Terms used in this lesson
<!-- bite: 3b932b02-05c6-4bc2-8152-a7739a082476 -->

1. **Random variable**: A quantity whose value is settled by a draw, not chosen in advance. Writing $X$ for "number of successes in $20$ tries" names the quantity before any draw happens.
2. **Sample**: The vector of values collected by drawing repeatedly. A sample of $20$ Bernoulli draws is $20$ zeros and ones, in draw order.
3. **Distribution**: The rule assigning a probability to each possible value. Bernoulli's rule is two numbers; Poisson's is a whole table computed from one parameter.
4. **Parameter**: A number that fixes which version of a distribution you mean: $p$ for Bernoulli (success probability), $\lambda$ for Poisson (the mean count), $\mu$ and $\sigma$ for Gaussian (mean and standard deviation — the usual distance a draw lands from the mean).

## Terms used in this lesson: probabilities and densities
<!-- bite: fffa7bd9-a635-43f9-9b8f-e5c056498963 -->

5. **Probability mass function**: For a variable taking whole values, the probability of each value: $P(X = 2)$. Bernoulli, binomial-counts, geometric and Poisson all have one.
6. **Cumulative probability**: The probability of being at most $x$: $P(X \leq x)$, every value up to $x$ added together. Gaussian and gamma questions usually ask this.
7. **Density**: For a variable taking any real value, the height of its curve at a point. A density is not a probability — a single point has probability $0$ — but areas under the curve are.
8. **Seed**: The starting value given to the random number generator so a run can be repeated exactly. Same seed, same stream of draws — in whichever program is doing the drawing.

## Step 1: Bernoulli and binomial — successes counted
<!-- bite: a06a4f2d-34c9-4aa6-8faf-9ca6033be5f6 -->

A **Bernoulli** draw answers one yes/no question: success with probability $p$, failure with probability $1 - p$. The R fragment is `rbinom(n, 1, p)` — $n$ draws of a single trial each — and it should return a vector of $0$s and $1$s. Count the $1$s and you have the companion shape, the **binomial**: the number of successes in $n$ independent trials, drawn in R as `rbinom(n, n, p)` in one call.

The modelled trace below is Python's, not R's: `random.Random(9)`, drawing "success" whenever the next random number (a decimal between $0$ and $1$) falls below $0.4$, $20$ times:

$$0,\ 1,\ 1,\ 0,\ 1,\ 0,\ 0,\ 1,\ 0,\ 0,\ 1,\ 1,\ 0,\ 0,\ 0,\ 1,\ 1,\ 1,\ 0,\ 0$$

Nine $1$s in $20$ draws: a sample proportion of $0.45$ against a true $p = 0.4$. Nothing went wrong — a short sample proportion is expected to sit some distance from $p$, and [[languages/12-r/06-probability-ideas-in-r-1|lesson 06]] watches that distance shrink as draws accumulate.

**Done when** you can say what `rbinom(20, 1, 0.4)` should return (a length-$20$ vector of $0$s and $1$s) and why its count of $1$s need not be exactly $8$.

## Step 2: geometric — failures before the first success
<!-- bite: 5fb25e50-1646-4b02-9cbf-6295facba6ea -->

A **geometric** draw counts the failures before the first success, each trial succeeding with probability $p$. The value $0$ means "success at once"; $3$ means three failures, then a success. In R the fragment `rgeom(n, p)` should return $n$ such counts, starting from $0$ — the counting-failures convention. (Some books count trials instead, so the first success is $1$; always check which convention a source uses before comparing values.)

Modelled trace, Python `random.Random(12)`, $p = 0.3$, $15$ draws:

$$3,\ 0,\ 1,\ 5,\ 1,\ 1,\ 1,\ 4,\ 0,\ 2,\ 2,\ 1,\ 2,\ 1,\ 0$$

Small counts dominate, a $5$ shows up once — the shape the exact probabilities in Worked example 2 predict: each extra failure multiplies the probability by $1 - p = 0.7$.

**Done when** you can say what a geometric draw of $0$ means and why large values get rarer by a factor of $0.7$ per extra failure at $p = 0.3$.

## Before moving on
<!-- bite: 56082921-4da2-4fd7-972a-ea2f7e23a22f -->

**Next:** [[languages/12-r/05-sampling-from-distributions-2|05 — Sampling from Distributions 2: Poisson, Gaussian, Gamma and Worked Examples]] — Bernoulli and geometric asked about single trials. Poisson counts events in a fixed window, Gaussian measures around a mean, and gamma waits: three more shapes, then every worked example.

## Related
<!-- bite: 4beb4813-481c-4323-9850-3fefdedcf31d -->

- [[languages/12-r/02-vectors-and-data-frames|02 — Vectors and Data Frames]] — the vectors these draws fill
- [[languages/12-r/06-probability-ideas-in-r-1|06 — Probability Ideas in R 1: Conditioning, Bayes, Convolution and the Law of Large Numbers]] — conditioning, convolutions and the settle-down of averages
- [[languages/index|Languages]] — the other language subjects, R among them

## About this lesson
<!-- bite: d13f14d5-bac1-48e3-913b-66486f11be06 -->

- **Not run yet:** no R and no Rscript exist on the authoring machine (one bounded recheck: `which Rscript R` found nothing; `/usr/lib/R` and `/opt/R*` do not exist; nothing was installed or downloaded), so every R call above is what it should return, modelled in pure Python in `scripts/diagrams/r_course.py` — Bernoulli seed $9$: $9$ ones in $20$; geometric seed $12$: $3, 0, 1, 5, 1, \ldots$; exact probabilities (binomial $0.250823$, geometric $0.147$) computed closed-form there, asserted, not observed R behaviour. The seeded traces are Python's `random.Random` draws — a different stream from R's under any `set.seed`. A LIVE-style queue entry for this subject puts the first real R run first among [[languages/12-r/01-installing-and-setting-up-r|lesson 01]]–[[languages/12-r/08-modelling-real-data-1|lesson 08]]'s risks: install R, record `Rscript --version`, run everything.
- **Level:** Beginner. Part 1 of 2 on Sampling from Distributions, in [[languages/12-r/index|R]]: Bernoulli and binomial draws, then geometric failures-before-success draws.
- **Sources:** planned from the GEG 222 outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide.
