---
id: ee2457dc-c0c8-4d27-83c2-aff349711012
---

# Sampling from Distributions 2: Poisson, Gaussian, Gamma and Worked Examples

**Three more distributions, three more shapes: counts in a fixed window, measurements around a mean, and waits that can never go below zero.**

## Before you start
<!-- bite: 7ead5f58-f8b4-484c-9999-8b6a7bdff7b4 -->

You should have read [[languages/12-r/04-sampling-from-distributions-1|04 — Sampling from Distributions 1: Bernoulli, Binomial and Geometric]], which covered Bernoulli and binomial draws, then geometric failures-before-success draws. This lesson carries straight on from it.

## Step 3: Poisson — counts in a fixed window
<!-- bite: a023f766-1b22-4229-a459-256d3ae9eddc -->

A **Poisson** draw counts events in a fixed window — arrivals per hour, faults per batch — when events arrive independently — one event does not change the chance of the next — at an average rate. One parameter rules it: $\lambda$, the mean count in the window. Poisson has one special property: its **variance** (how spread out the counts are) equals that same mean. The R fragment `rpois(n, lambda)` should return $n$ whole-number counts.

Modelled trace, Python `random.Random(13)`, $\lambda = 2.5$, $30$ draws, counted into bins:

| Value $k$ | $0$ | $1$ | $2$ | $3$ | $4$ | $5$ | $6$ | $7$ |
|---|---|---|---|---|---|---|---|---|
| Draws in $30$ | $2$ | $7$ | $8$ | $7$ | $3$ | $2$ | $0$ | $1$ |

The bars peak near $\lambda = 2.5$ and thin out either side, with one stray $7$ and an empty $6$ — just the wobble small samples always have, not a broken rule. The picture below draws exactly these counts.

**Done when** you can look at the table and say which value a $\lambda = 2.5$ Poisson favours most, and why one $7$ in $30$ draws surprises nobody.

## Seeing the sampled counts
<!-- bite: 703719a4-4e98-45dc-bcf1-bbc5afb2cdfe -->

The $30$ modelled Poisson draws as bars, expected counts from the exact probabilities dashed red — modelled data, not an R `hist()` plot:

![Histogram of modelled Poisson counts, not an R hist plot: thirty seeded Python draws from a Poisson distribution with mean 2.5 fall as 2 at value 0, 7 at 1, 8 at 2, 7 at 3, 3 at 4, 2 at 5, none at 6 and 1 at 7, with dashed markers at the expected counts 30 times each exact probability](images/r-sampling.svg)

## Step 4: Gaussian — measurements around a mean
<!-- bite: 7d2a294d-370a-4d3e-b9cc-0cf0570acfce -->

A **Gaussian** (normal) draw is a measurement-like real number centred at $\mu$ with spread $\sigma$, the standard deviation. The R fragment `rnorm(n, mean, sd)` should return $n$ reals, roughly $2/3$ of them within one $\sigma$ of $\mu$ and almost all within three.

Modelled trace, Python `random.Random(14)`, $\mu = 10$, $\sigma = 2$, $10$ draws rounded to $2$ decimal places:

$$12.44,\ 11.94,\ 7.26,\ 6.12,\ 9.80,\ 11.52,\ 9.71,\ 7.08,\ 9.01,\ 12.87$$

Seven of the ten lie between $8$ and $12$ (one $\sigma$ either side of $10$) — the model's own small-sample version of the two-thirds rule, computed, not quoted.

**Done when** you can say which parameter `rnorm(n, 10, 2)` sets to $2$ (the standard deviation, not the variance) and roughly how many of $90$ draws should fall within one $\sigma$ of the mean ($60$).

## Step 5: gamma — positive, waiting-time shapes
<!-- bite: 74c98c84-5b9f-47ec-adc0-4c9b60547e6e -->

A **gamma** draw is a positive real: waiting times, amounts that cannot go negative. Two parameters shape it: $k$, the shape, and $\theta$, the scale. The mean is $k\theta$, and larger $k$ makes the distribution more symmetric, piling up away from $0$. The R fragment `rgamma(n, shape, scale)` should return $n$ positive reals (a third fragment spelling, `rate`, exists and means $1/\theta$ — the parameterisation trap lives in Pitfalls).

Modelled trace, Python `random.Random(19)`, shape $k = 2$, scale $\theta = 3$ (mean $6$), $8$ draws to $2$ decimal places:

$$9.20,\ 6.29,\ 4.67,\ 3.57,\ 3.29,\ 3.96,\ 1.77,\ 3.79$$

All positive, none near zero-piled — at shape $2$ the density starts at $0$ and rises. A shape below $1$ would pile draws against $0$ instead; same family, different shape.

**Done when** you can state the mean of a shape-$2$, scale-$3$ gamma ($6$) and say why no draw can be negative.

## Worked example 1: Bernoulli table, then a binomial probability
<!-- bite: 93d71dbb-1baa-4b43-84d1-9b305b54662a -->

The formula for the count of successes in $n$ trials:

$$P(X = k) = \binom{n}{k} p^k (1 - p)^{n - k}$$

**What we know:** $n = 10$ trials, $p = 0.4$, so $1 - p = 0.6$. **What we want:** $P(X = 4) = ?$, and first the Bernoulli table it extends.

$$\begin{aligned}
P(X = 0) &= 1 - p &&\text{put } p = 0.4 \text{ in}\\
P(X = 0) &= 1 - 0.4 &&\text{subtract}\\
P(X = 0) &= 0.6
\end{aligned}$$

$$\begin{aligned}
P(X = 1) &= p &&\text{put } p = 0.4 \text{ in}\\
P(X = 1) &= 0.4
\end{aligned}$$

$$\begin{aligned}
P(X = 4) &= \binom{10}{4} (0.4)^4 (0.6)^6 &&\text{work out the choose}\\
\binom{10}{4} &= 210 &&\text{work out 0.4 to the 4}\\
(0.4)^4 &= 0.0256 &&\text{work out 0.6 to the 6}\\
(0.6)^6 &= 0.046656 &&\text{multiply 210 by 0.0256}\\
P(X = 4) &= 210 \times 0.0256 &&\text{multiply}\\
&= 5.376 &&\text{multiply by 0.046656}\\
P(X = 4) &= 5.376 \times 0.046656 &&\text{multiply}\\
&= 0.250823
\end{aligned}$$

**Answer:** exactly $4$ successes in $10$ trials at $p = 0.4$ has probability $0.250823$ (computed exactly as the fraction $\frac{489888}{1953125}$ in the model) — the likeliest single count, yet still only a quarter of the outcomes.

## Worked example 2: geometric probabilities, each failure cheaper
<!-- bite: 6546eee8-27c4-4828-89ba-df3a4dd1ec40 -->

The formula, failures first as this lesson counts them:

$$P(X = k) = (1 - p)^k p$$

**What we know:** $p = 0.3$, so $1 - p = 0.7$. **What we want:** $P(X = 0) = ?$, $P(X = 1) = ?$, $P(X = 2) = ?$.

$$\begin{aligned}
P(X = 0) &= (0.7)^0 \times 0.3 &&\text{work out 0.7 to the 0}\\
&= 1 \times 0.3 &&\text{multiply}\\
&= 0.3 &&\text{now the second probability}\\
P(X = 1) &= (0.7)^1 \times 0.3 &&\text{work out 0.7 to the 1}\\
&= 0.7 \times 0.3 &&\text{multiply}\\
&= 0.21 &&\text{now the third probability}\\
P(X = 2) &= (0.7)^2 \times 0.3 &&\text{work out 0.7 to the 2}\\
&= 0.49 \times 0.3 &&\text{multiply}\\
&= 0.147
\end{aligned}$$

**Answer:** $0.3$, $0.21$, $0.147$ — matching the Step 2 trace's shape, where $0$, $1$ and $2$ dominate and a $5$ appears once in $15$ draws.

## Worked example 3: Poisson probabilities from λ alone
<!-- bite: a8b87e30-8849-4da4-a50f-a957cb81e5f3 -->

The formula:

$$P(X = k) = e^{-\lambda} \frac{\lambda^k}{k!}$$

**What we know:** $\lambda = 2.5$. **What we want:** $P(X = 0) = ?$ and $P(X = 2) = ?$.

$$\begin{aligned}
P(X = 0) &= e^{-2.5} \frac{(2.5)^0}{0!} &&\text{work out the powers}\\
&= e^{-2.5} \times 1 &&\text{work out } e^{-2.5}\\
&= 0.082085 \times 1 &&\text{multiply}\\
&= 0.082085
\end{aligned}$$

$$\begin{aligned}
P(X = 2) &= e^{-2.5} \frac{(2.5)^2}{2!} &&\text{work out the powers}\\
&= e^{-2.5} \times \frac{6.25}{2} &&\text{divide}\\
&= e^{-2.5} \times 3.125 &&\text{work out } e^{-2.5}\\
&= 0.082085 \times 3.125 &&\text{multiply}\\
&= 0.256516
\end{aligned}$$

**Answer:** $P(X = 0) = 0.082085$ and $P(X = 2) = 0.256516$. Across $30$ draws the expected counts are therefore $30 \times 0.082085 \approx 2.46$ zeros and $30 \times 0.256516 \approx 7.69$ twos — against the modelled trace's $2$ and $8$, the picture's red dashes.

## Worked example 4: a Gaussian range, exact
<!-- bite: 02e75058-abb8-486b-9dbb-480763f29c5c -->

Standardising first: $Z = \frac{X - \mu}{\sigma}$ turns any Gaussian question into a standard-normal one, then cumulative probabilities $\Phi$ do the rest.

**What we know:** $X$ Gaussian with $\mu = 10$, $\sigma = 2$. **What we want:** $P(8 < X < 12) = ?$

$$\begin{aligned}
z_{\text{low}} &= \frac{X - \mu}{\sigma} &&\text{put the values in}\\
&= \frac{8 - 10}{2} &&\text{subtract}\\
&= \frac{-2}{2} &&\text{divide}\\
&= -1 &&\text{now the high end}\\
z_{\text{high}} &= \frac{X - \mu}{\sigma} &&\text{put the values in}\\
&= \frac{12 - 10}{2} &&\text{subtract}\\
&= \frac{2}{2} &&\text{divide}\\
&= 1 &&\text{now the range}\\
P(8 < X < 12) &= \Phi(1) - \Phi(-1) &&\text{put the Phi values in}\\
&= 0.841345 - 0.158655 &&\text{subtract}\\
&= 0.682689
\end{aligned}$$

**Answer:** $0.682689$ — about $68\%$ of draws land within one $\sigma$ of the mean, which is what Step 4's trace showed at small scale ($7$ of $10$).

## Worked example 5: gamma density and cumulative probability at shape 2
<!-- bite: 4583063e-d5e0-42b9-b95c-f857bd0392ac -->

For whole shape $k = 2$ and scale $\theta$, the cumulative probability has a closed form built from $e^{-x/\theta}$:

$$P(X \leq x) = 1 - e^{-x/\theta}\left(1 + \frac{x}{\theta}\right)$$

**What we know:** $k = 2$, $\theta = 3$, $x = 3$. **What we want:** $P(X \leq 3) = ?$, and the density height at $3$.

$$\begin{aligned}
P(X \leq 3) &= 1 - e^{-x/\theta}\left(1 + \frac{x}{\theta}\right) &&\text{put the values in}\\
&= 1 - e^{-3/3}\left(1 + \frac{3}{3}\right) &&\text{divide in the power}\\
&= 1 - e^{-1}\left(1 + \frac{3}{3}\right) &&\text{divide in the bracket}\\
&= 1 - e^{-1}(1 + 1) &&\text{add inside the bracket}\\
&= 1 - e^{-1} \times 2 &&\text{work out the power}\\
&= 1 - 0.367879 \times 2 &&\text{multiply}\\
&= 1 - 0.735759 &&\text{subtract}\\
&= 0.264241
\end{aligned}$$

The density at $3$ — the height of the curve there, with $\Gamma(2) = 1$:

$$\begin{aligned}
f(3) &= \frac{x^{k-1} e^{-x/\theta}}{\Gamma(k) \theta^k} &&\text{put k = 2, x = 3, theta = 3 in}\\
&= \frac{3^{2-1} e^{-1}}{\Gamma(2) \times 3^2} &&\text{work out the powers}\\
&= \frac{3 e^{-1}}{9} &&\text{divide top and bottom by 3}\\
&= \frac{e^{-1}}{3} &&\text{work out the power}\\
&= \frac{0.367879}{3} &&\text{divide}\\
&= 0.122626
\end{aligned}$$

**Answer:** about $26.4\%$ of draws fall at or below $3$ — in Step 5's eight modelled draws, one ($1.77$) does, close to the $8 \times 0.264 \approx 2.1$ expected, with the rest stretching right.

## Worked example 6: the sampling script, traced
<!-- bite: c04ff8ad-393e-46e9-80e1-9afe37cef315 -->

`sample_script.R` in full, labelled written-not-run. On your machine it should return vectors of the right lengths and shapes; the exact values will be R's own stream, not the Python traces above:

```r
set.seed(9)                      # fragment in R; traces here are Python's own
bern <- rbinom(20, 1, 0.4)       # fragment: 20 zeros and ones
geom <- rgeom(15, 0.3)           # fragment: 15 failure counts from 0 up
pois <- rpois(30, 2.5)           # fragment: 30 counts, mean near 2.5
gauss <- rnorm(10, 10, 2)        # fragment: 10 reals near 10
gamma <- rgamma(8, 2, 3)         # fragment: 8 positives, mean near 6
prob4 <- dbinom(4, 10, 0.4)      # fragment: should return 0.2508...
```

Modelled counterparts, for shape-checking only: Bernoulli $9$ ones in $20$; geometric starting $3, 0, 1, 5, 1$; Poisson bins $2, 7, 8, 7, 3, 2, 0, 1$; Gaussian starting $12.44, 11.94, 7.26$; gamma starting $9.20, 6.29, 4.67$; and `dbinom` answering the same $0.250823$ Worked example 1 computed exactly — probability questions and draw questions agree on the distribution, never on the stream.

**Answer:** lengths $20, 15, 30, 10, 8$ by construction; the values belong to R's own seed, and are exact only to the Python model.

## The R in this lesson
<!-- bite: b8d7dc0c-4599-46fb-b130-104b8ea7ea11 -->

1. **Draws**: `rbinom(n, size, p)` (Bernoulli is `size = 1`; binomial counts successes), `rgeom(n, p)` (failures before first success, from $0$), `rpois(n, lambda)`, `rnorm(n, mean, sd)`, `rgamma(n, shape, scale)` — each returns a vector of length $n$.
2. **Seeds**: `set.seed(k)` restarts R's generator so a run repeats on that machine. Different programs (and R versions' generators) give different streams from the same seed number.
3. **Probability questions**: `d`-spellings (`dbinom`, `dgeom`, `dpois`, `dnorm`, `dgamma`) give probabilities for whole-valued variables and density heights for continuous ones; `p`-spellings (`pbinom`, `pgeom`, `ppois`, `pnorm`, `pgamma`) give cumulative probabilities $P(X \leq x)$.
4. **Parameters**: Bernoulli/binomial/geometric share $p$; Poisson's $\lambda$ is both mean and variance; Gaussian spread is $\sigma$ the standard deviation; gamma mean is shape $\times$ scale.

## Common pitfalls and traps
<!-- bite: 2d326c58-c01a-4ffb-8ced-20494025e86d -->

1. **Expecting R's stream from a Python trace (or any other program's).** `random.Random(9)` here and `set.seed(9)` in R are different generators. The seeded traces teach shape and proportion; only same-programme, same-seed runs repeat exactly.
2. **Geometric off by one.** This lesson counts failures ($0$ = instant success), as R's `rgeom` does. Books counting trials start at $1$; comparing values across conventions shifts everything by $1$.
3. **Confusing $\sigma$ with variance.** `rnorm(n, 10, 2)` spreads by standard deviation $2$, variance $4$. Squaring or unsquaring in the wrong place doubles the apparent spread.

## Common pitfalls and traps: parameter traps
<!-- bite: 21509d92-262f-4bf3-9a49-d18a917c18e4 -->

4. **Gamma's rate trap.** `rgamma` takes `scale`; a `rate` spelling exists meaning $1/\text{scale}$. Mixing them silently inverts the spread — shape $2$, rate $3$ is a different distribution from shape $2$, scale $3$.
5. **Reading a density as a probability.** $f(3) = 0.122626$ for the gamma above is a height, not a chance; $P(X = 3)$ is $0$ exactly, and $P(X \leq 3) = 0.264241$ is the probability question.
6. **Judging a distribution by $20$ draws.** Nine successes in $20$ at $p = 0.4$ (Step 1) is ordinary wobble. Short samples wobble; that wobble is [[languages/12-r/06-probability-ideas-in-r-1|lesson 06]]'s subject.

## Check your understanding
<!-- bite: 74ddbf8a-e3a4-4eae-a8be-44b2b4999acd -->

Try each one before you open the answer.

1. <!-- q: mcq id="9509a1c3" -->
   A Bernoulli draw with $p = 0.4$ is taken. What are its possible values, and with what probability is it $1$?

   - [x] $0$ or $1$; probability $0.4$
   - [ ] Any number from $0$ to $10$; probability $0.4$ for $1$
   - [ ] $0$ or $1$; probability $0.6$

   <details><summary>Answer</summary>

   $0$ (failure, probability $0.6$) or $1$ (success, probability $p = 0.4$). Counting successes over many trials is the binomial step.

   </details>

2. <!-- q: exact id="eed18984" answer="0.147" sigfigs="3" -->
   Geometric with $p = 0.3$, failures counted: what is $P(X = 2)$?

   <details><summary>Answer</summary>

   $0.147$ — two failures then a success: $0.7 \times 0.7 \times 0.3 = 0.147$.

   </details>

3. <!-- q: gap id="e664e4da" answers="failures" -->
   A geometric draw counts the ___ before the first success, so $0$ means success on the first trial.

   <details><summary>Answer</summary>

   Failures. That is R's `rgeom` convention this lesson uses; trials-counting books start at $1$.

   </details>

4. <!-- q: mcq id="35c7869e" -->
   Poisson with $\lambda = 2.5$: which value is most probable?

   - [ ] $0$, with probability $0.082085$
   - [x] $2$, with probability $0.256516$
   - [ ] $5$, with probability $0.066801$

   <details><summary>Answer</summary>

   $2$ at $0.256516$. For comparison, the $0$ value:

   $$\begin{aligned}
   P(X = 0) &= e^{-2.5} &&\text{work out } e^{-2.5}\\
   &= 0.082085
   \end{aligned}$$

   — the smallest of the three options.

   </details>

5. <!-- q: open id="14d1ae20" -->
   Why would running `set.seed(9)` in R not reproduce Step 1's Bernoulli trace, even with the same seed number $9$?

   <details><summary>Answer</summary>

   Model answer: a seed only restarts whatever generator the program owns. The trace came from Python's `random.Random(9)`; R's generator is a different algorithm with a different stream, so same seed, different draws. Reproducibility holds within one program.

   </details>

6. <!-- q: exact id="6cb11042" answer="0.683" sigfigs="3" -->
   $Z$ standard normal: what is $P(-1 < Z < 1)$?

   <details><summary>Answer</summary>

   $0.683$ — we want $P(-1 < Z < 1) = ?$, the within-one-standard-deviation share:

   $$\begin{aligned}
   P(-1 < Z < 1) &= \Phi(1) - \Phi(-1) &&\text{put the Phi values in}\\
   &= 0.841345 - 0.158655 &&\text{subtract}\\
   &= 0.682689
   \end{aligned}$$

   </details>

## Check your understanding: worked problems
<!-- bite: 30248133-4217-47b1-8dd5-0cebfd8b8f66 -->

1. <!-- q: exact id="75967216" answer="0.251" sigfigs="3" -->
   Binomial: $10$ trials, $p = 0.4$. What is the probability of exactly $4$ successes?

   <details><summary>Answer</summary>

   $0.251$ — we want $P(X = 4) = ?$:

   $$\begin{aligned}
   P(X = 4) &= \binom{10}{4} (0.4)^4 (0.6)^6 &&\text{work out the choose}\\
   \binom{10}{4} &= 210 &&\text{work out 0.4 to the 4}\\
   (0.4)^4 &= 0.0256 &&\text{work out 0.6 to the 6}\\
   (0.6)^6 &= 0.046656 &&\text{multiply 210 by 0.0256}\\
   P(X = 4) &= 210 \times 0.0256 &&\text{multiply}\\
   &= 5.376 &&\text{multiply by 0.046656}\\
   P(X = 4) &= 5.376 \times 0.046656 &&\text{multiply}\\
   &= 0.250823
   \end{aligned}$$

   </details>

2. <!-- q: exact id="8624640f" answer="0.224" sigfigs="3" -->
   Poisson with $\lambda = 3$: what is $P(X = 2)$?

   <details><summary>Answer</summary>

   $0.224$ — we want $P(X = 2) = ?$:

   $$\begin{aligned}
   P(X = 2) &= e^{-3} \frac{3^2}{2!} &&\text{work out the powers}\\
   &= e^{-3} \times \frac{9}{2} &&\text{divide}\\
   &= e^{-3} \times 4.5 &&\text{work out the power}\\
   &= 0.049787 \times 4.5 &&\text{multiply}\\
   &= 0.224042
   \end{aligned}$$

   </details>

3. <!-- q: exact id="712d112f" answer="0.264" sigfigs="3" -->
   Gamma, shape $2$, scale $3$: what is $P(X \leq 3)$?

   <details><summary>Answer</summary>

   $0.264$ — we want $P(X \leq 3) = ?$:

   $$\begin{aligned}
   P(X \leq 3) &= 1 - e^{-x/\theta}\left(1 + \frac{x}{\theta}\right) &&\text{put the values in}\\
   &= 1 - e^{-3/3}\left(1 + \frac{3}{3}\right) &&\text{divide in the power}\\
   &= 1 - e^{-1}\left(1 + \frac{3}{3}\right) &&\text{divide in the bracket}\\
   &= 1 - e^{-1}(1 + 1) &&\text{add inside the bracket}\\
   &= 1 - e^{-1} \times 2 &&\text{work out the power}\\
   &= 1 - 0.367879 \times 2 &&\text{multiply}\\
   &= 1 - 0.735759 &&\text{subtract}\\
   &= 0.264241
   \end{aligned}$$

   </details>

4. <!-- q: exact id="129c5493" answer="0.975" sigfigs="3" -->
   $Z$ standard normal: what is $P(Z < 1.96)$?

   <details><summary>Answer</summary>

   $0.975$ — $\Phi(1.96) = 0.975002$, the familiar $97.5\%$ point.

   </details>

## Practice — independent task
<!-- bite: b4748fe0-f0d6-4f41-ab95-e1b972ae4fe1 -->

1. On paper, reproduce the five modelled traces' headline checks: Bernoulli $9$ ones in $20$ (seed $9$), geometric first five $3, 0, 1, 5, 1$ (seed $12$), Poisson bins $2, 7, 8, 7, 3, 2, 0, 1$ (seed $13$), Gaussian $7$ of $10$ within $8$–$12$ (seed $14$), gamma all positive with mean $6$ claimed (seed $19$). With a machine to hand: run `sample_script.R` from Worked example 6, checking lengths and shapes only — never the values against the Python traces.
2. Then change one parameter at a time and re-predict the shape: $\lambda = 2.5 \to 5$ (Poisson peak moves right), $\sigma = 2 \to 4$ (Gaussian spreads, two-thirds rule now within $10 \pm 4$), gamma scale $3 \to 1$ (mean $6 \to 2$, draws hug $0$).

**Done when** each prediction matches what the rules say — lengths $20, 15, 30, 10, 8$; the Poisson $P(X = 2)$ recomputes to $0.256516$; and your R run's `dbinom` line answers $0.2508$ to rounding.

## Tradeoffs, limits and extensions
<!-- bite: 6c8bf2ad-e003-4a6a-88b3-724a5a1ca960 -->

Drawing answers "what does this distribution look like?" and exact probabilities answer "how likely is this value?" — simulation is flexible (any rule you can code) and approximate (finite draws wobble), exact formulas are precise and only exist for friendly cases. The working habit is to use both: exact where closed forms exist (the five in this subject's two sampling lessons), simulation where they do not ([[languages/12-r/06-probability-ideas-in-r-1|lesson 06]]'s convolutions checked against draws). Seeded traces sit in between: exact as records of one model run, neither R's stream nor the distribution itself.

## Before moving on
<!-- bite: d3058310-8542-45c5-a88f-5f4d14db5256 -->

Five distributions drawn and computed: Bernoulli/binomial successes, geometric failures, Poisson counts with mean $\lambda$, Gaussian measurements within $\sigma$ of $\mu$ two-thirds of the time, gamma positives with mean $k\theta$ — each with its R spelling as a fragment and its Python-modelled trace labelled as such.

**Next:** [[languages/12-r/06-probability-ideas-in-r-1|06 — Probability Ideas in R 1: Conditioning, Bayes, Convolution and the Law of Large Numbers]] — because single draws are only half the story: conditioning on what you learn, adding independent variables together, and watching sample averages settle are the ideas simulation makes visible.

## Related
<!-- bite: 8f14b3ad-0a29-44d0-84b7-b7824c2adede -->
- Previous: [[languages/12-r/04-sampling-from-distributions-1|04 — Sampling from Distributions 1: Bernoulli, Binomial and Geometric]] — Bernoulli and binomial draws, then geometric failures-before-success draws.

- [[languages/12-r/02-vectors-and-data-frames|02 — Vectors and Data Frames]] — the vectors these draws fill
- [[languages/12-r/06-probability-ideas-in-r-1|06 — Probability Ideas in R 1: Conditioning, Bayes, Convolution and the Law of Large Numbers]] — conditioning, convolutions and the settle-down of averages
- [[languages/index|Languages]] — the other language subjects, R among them

## About this lesson
<!-- bite: 4afac8c9-8903-4079-8689-0caba9fdc466 -->

- **Not run yet:** no R and no Rscript exist on the authoring machine (one bounded recheck: `which Rscript R` found nothing; `/usr/lib/R` and `/opt/R*` do not exist; nothing was installed or downloaded), so `sample_script.R` and every R call above are what they should return, modelled in pure Python in `scripts/diagrams/r_course.py` — Bernoulli seed $9$: $9$ ones in $20$; geometric seed $12$: $3, 0, 1, 5, 1, \ldots$; Poisson seed $13$ bins $2, 7, 8, 7, 3, 2, 0, 1$; Gaussian seed $14$: $12.44, 11.94, 7.26, \ldots$; gamma seed $19$: $9.20, 6.29, 4.67, \ldots$; exact probabilities (binomial $0.250823$, geometric $0.147$, Poisson $0.082085$ and $0.256516$, Gaussian range $0.682689$, gamma cumulative $0.264241$) computed closed-form there, asserted before drawing, not observed R behaviour. The seeded traces are Python's `random.Random` draws — a different stream from R's under any `set.seed` — and the histogram is drawn from those modelled counts, not an R plot. A LIVE-style queue entry for this subject puts the first real R run of `sample_script.R` first among [[languages/12-r/01-installing-and-setting-up-r|lesson 01]]–[[languages/12-r/08-modelling-real-data-1|lesson 08]]'s risks: install R, record `Rscript --version`, run everything.
- **Level:** Beginner. Part 2 of 2 on Sampling from Distributions, in [[languages/12-r/index|R]]: Poisson, Gaussian and gamma draws, with worked examples and the sampling script.
- **Sources:** planned from the GEG 222 outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide.
