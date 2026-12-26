---
id: df05308e-927e-472f-9ad8-b81f6aeab15a
kind: interview-bank
---
# R Interview Questions: Sampling and Probability

Sampling questions in R are answered in two directions: draw values and read their shape, or compute exact probabilities. Every draw trace below is a seeded Python model labelled modelled-not-R — R's `set.seed` stream differs — and every probability is computed exactly or by a stated closed form. Each question links back to the lesson in [[languages/12-r/index|R]] that teaches it.

## Drawing from distributions

### Bernoulli draws: one yes-no question each
<!-- q: interview id="5b4ff0a6" level="beginner" hot="2" -->

A modelled trace draws Bernoulli($0.5$) values with Python seed $41$, $16$ times. What should the trace be, and what should the R fragment `rbinom(16, 1, 0.5)` return?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Each draw is $1$ with probability $0.5$ and $0$ otherwise; the R fragment should return a length-$16$ vector of zeros and ones.
- The seeded Python trace, seed $41$, is $1, 1, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 1, 1, 1$ — modelled-not-R, since R's stream under its own seed differs.
- That trace has $7$ ones in $16$ draws, a proportion of $0.4375$ against a true $0.5$: ordinary short-run wobble.
- Counting the ones is the binomial shape: successes in $n$ independent trials.

```r
rbinom(16, 1, 0.5)
# fragment: should return 16 zeros and ones; values are R's own stream, not the Python trace
```

**Follow-up:** Why must the count of ones not be exactly $8$?

**Detail worth adding:** Nothing forces a finite sample to match its parameter. The lesson's seed-$9$ trace at $p = 0.4$ gave $9$ ones in $20$, and the same wobble explains $7$ in $16$ here — length is what buys the proportion down towards $p$.

**Revise:** [[languages/12-r/04-sampling-from-distributions-1|04 — Sampling from Distributions 1: Bernoulli, Binomial and Geometric]].

</details>

### Geometric draws: failures before the first success
<!-- q: interview id="690505c8" level="beginner" hot="2" -->

A modelled trace draws geometric values with Python seed $23$ and success probability $0.4$, $10$ times. What does a draw mean, and what are the first values?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A geometric draw counts failures before the first success, so $0$ means success at once.
- The seeded Python trace, seed $23$, is $3, 3, 0, 1, 1, 0, 4, 0, 5, 1$ — modelled-not-R.
- Small counts dominate and larger ones thin out: each extra failure multiplies the probability by $1 - 0.4 = 0.6$.
- The R fragment `rgeom(10, 0.4)` should return $10$ such counts starting from $0$.

```r
rgeom(10, 0.4)
# fragment: should return 10 failure counts from 0 up
```

**Follow-up:** Another book's geometric values all start at $1$. Who is wrong?

**Detail worth adding:** Neither — conventions differ. This subject counts failures, as R's `rgeom` does, so the first success is $0$. Trials-counting books start at $1$, and comparing across conventions shifts everything by one.

**Revise:** [[languages/12-r/04-sampling-from-distributions-1|04 — Sampling from Distributions 1: Bernoulli, Binomial and Geometric]].

</details>

### Poisson draws: counts in a fixed window
<!-- q: interview id="d4e32bad" level="beginner" hot="2" -->

A modelled trace draws Poisson counts with Python seed $35$ and mean $\lambda = 3$, $20$ times. What bin counts should you expect to read, and where should they peak?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A Poisson draw counts events in a fixed window at average rate $\lambda$, here $3$.
- The seeded Python bins for values $0$ through $8$ are $0, 2, 5, 5, 4, 2, 1, 0, 1$ — modelled-not-R.
- The bars peak at $2$ and $3$, either side of the mean $3$ naming the centre of the shape.
- One stray $8$ in $20$ draws is sampling noise, not a broken rule; the R fragment `rpois(20, 3)` should return $20$ whole-number counts.

```r
rpois(20, 3)
# fragment: should return 20 counts with mean near 3
```

**Follow-up:** What else is true of $\lambda$ for a Poisson variable besides being the mean?

**Detail worth adding:** It is also the variance. That double duty is the Poisson signature this subject teaches, and it is why the spread of the bins tracks the centre.

**Revise:** [[languages/12-r/04-sampling-from-distributions-1|04 — Sampling from Distributions 1: Bernoulli, Binomial and Geometric]].

</details>

### Gaussian and gamma draws: centred measurements and positive waits
<!-- q: interview id="b15305bd" level="intermediate" hot="1" -->

Two modelled traces: Gaussian draws with Python seed $33$, mean $20$ and standard deviation $5$, eight values; and gamma draws with Python seed $34$, shape $3$ and scale $2$, six values. What shapes should the R fragments return?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The Gaussian trace, seed $33$, is $13.61, 16.98, 21.65, 16.32, 13.91, 11.42, 22.70, 18.26$ — modelled-not-R, rounded to $2$ places as computed.
- Five of those eight lie within one standard deviation of $20$, between $15$ and $25$, the small-sample version of the two-thirds rule.
- The gamma trace, seed $34$, is $6.32, 12.74, 4.16, 6.13, 3.88, 10.47$ — modelled-not-R, every value positive, with claimed mean shape times scale, $3 \times 2 = 6$.
- The R fragments `rnorm(8, 20, 5)` and `rgamma(6, 3, 2)` should return reals of those shapes: centred scatter, and positive waiting-time-like values.

```r
rnorm(8, 20, 5)    # fragment: 8 reals centred at 20, spread 5
rgamma(6, 3, 2)    # fragment: 6 positive reals, mean near 6
```

**Follow-up:** In `rnorm(8, 20, 5)`, is $5$ the variance?

**Detail worth adding:** No — it is the standard deviation. The variance is $25$. Swapping them doubles or halves the apparent spread, the Gaussian parameter trap [[languages/12-r/04-sampling-from-distributions-1|lesson 04]] names.

**Revise:** [[languages/12-r/04-sampling-from-distributions-1|04 — Sampling from Distributions 1: Bernoulli, Binomial and Geometric]].

</details>

## Exact probabilities

### Binomial probability, fraction-exact
<!-- q: interview id="3800c259" level="intermediate" hot="2" -->

Ten trials are not involved here: with $n = 12$ trials and $p = \frac{1}{3}$, what is the exact probability of exactly $5$ successes?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The formula is $P(X = k) = \binom{n}{k} p^k (1 - p)^{n - k}$ with $n = 12$, $k = 5$ and $p = \frac{1}{3}$.
- $\binom{12}{5} = 792$ chooses which trials succeed.
- Computed with exact fractions, the value is $\frac{11264}{59049} \approx 0.190757$.
- The R fragment `dbinom(5, 12, 1/3)` should return that value to rounding, because it evaluates the same formula.

```r
dbinom(5, 12, 1/3)
# fragment: should return about 0.190757
```

**Follow-up:** Why is the likeliest single count still under $0.2$?

**Detail worth adding:** The probability mass spreads over all thirteen possible counts, $0$ through $12$. The peak count holding under a fifth of the mass is normal for $12$ trials — [[languages/12-r/04-sampling-from-distributions-1|lesson 04]]'s $10$-trial case peaked at about a quarter.

**Revise:** [[languages/12-r/04-sampling-from-distributions-1|04 — Sampling from Distributions 1: Bernoulli, Binomial and Geometric]].

</details>

### Poisson probability from the mean alone
<!-- q: interview id="a9639eaf" level="intermediate" hot="1" -->

Poisson with $\lambda = 4$: what is $P(X = 3)$, computed, and which R spelling asks for it?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- The formula is $P(X = k) = e^{-\lambda} \frac{\lambda^k}{k!}$.
- Substituting $\lambda = 4$ and $k = 3$: $e^{-4} \times \frac{64}{6}$.
- Computed, that is $0.195367$ to six places.
- The R fragment `dpois(3, 4)` should return the same value to rounding; it is a probability question, not a draw.

```r
dpois(3, 4)
# fragment: should return about 0.195367
```

**Follow-up:** How is that different from asking `rpois` for draws?

**Detail worth adding:** `dpois` evaluates the stated rule's table at one value; `rpois` samples from it and wobbles. Exact where a closed form exists, simulation where it does not — the habit [[languages/12-r/04-sampling-from-distributions-1|lesson 04]] closes with.

**Revise:** [[languages/12-r/04-sampling-from-distributions-1|04 — Sampling from Distributions 1: Bernoulli, Binomial and Geometric]].

</details>

### A Gaussian range through the cumulative probability
<!-- q: interview id="6f05f447" level="intermediate" hot="1" -->

For a standard normal variable $Z$, what is $P(0 < Z < 1.5)$, and how is it computed here?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A range probability is a difference of cumulative probabilities: $\Phi(1.5) - \Phi(0)$.
- $\Phi(0) = 0.5$ by symmetry of the standard normal at its mean.
- $\Phi(1.5) \approx 0.933193$, computed via the error function and labelled computed, never quoted as observed R output.
- The difference is $0.433193$: about $43\%$ of draws land between the mean and $1.5$ standard deviations above it.

```r
pnorm(1.5) - pnorm(0)
# fragment: should return about 0.433193
```

**Follow-up:** Standardise first — what would that step look like for a Gaussian with mean $20$ and standard deviation $5$?

**Detail worth adding:** $Z = \frac{X - \mu}{\sigma}$ turns the endpoints into standard units first, then the same $\Phi$ difference applies. [[languages/12-r/04-sampling-from-distributions-1|Lesson 04]] works exactly that turn for the $\mu = 10$, $\sigma = 2$ case.

**Revise:** [[languages/12-r/04-sampling-from-distributions-1|04 — Sampling from Distributions 1: Bernoulli, Binomial and Geometric]].

</details>

## Conditioning and sums

### Conditioning on counts, with fresh numbers
<!-- q: interview id="027674b1" level="intermediate" hot="2" -->

Suppose $P(\text{rain}) = \frac{1}{4}$, clouds follow rain with probability $\frac{2}{3}$, and clouds without rain with probability $\frac{1}{6}$. What is $P(\text{rain} \mid \text{cloud})$?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Conditioning shrinks the world to cloudy days: joint probability divided by the probability of cloud.
- The joint is $\frac{1}{4} \times \frac{2}{3} = \frac{1}{6}$.
- Every route to cloud adds the dry route:

$$\begin{aligned}
P(\text{no rain and cloud}) &= P(\text{no rain}) \times P(\text{cloud} \mid \text{no rain}) &&\text{put the values in}\\
&= \frac{3}{4} \times \frac{1}{6} &&\text{multiply the tops}\\
&= \frac{3}{4 \times 6} &&\text{multiply the bottoms}\\
&= \frac{3}{24} &&\text{cancel 3 top and bottom}\\
&= \frac{1}{8} &&\text{now add the routes}\\
P(\text{cloud}) &= P(\text{rain and cloud}) + P(\text{no rain and cloud}) &&\text{put the values in}\\
&= \frac{1}{6} + \frac{1}{8} &&\text{put over a common denominator}\\
&= \frac{4}{24} + \frac{3}{24} &&\text{add}\\
&= \frac{7}{24}
\end{aligned}$$
- The ratio is $\frac{1/6}{7/24} = \frac{4}{7} \approx 0.571429$, computed with exact fractions.

**Follow-up:** Why is the answer bigger than the joint probability $\frac{1}{6}$?

**Detail worth adding:** The joint answers "rainy and cloudy among all days". Conditioning re-asks the question inside the cloudy world only and rescales so that world sums to $1$ — dividing by $\frac{7}{24}$ is that rescale.

**Revise:** [[languages/12-r/06-probability-ideas-in-r-1|06 — Probability Ideas in R 1: Conditioning, Bayes, Convolution and the Law of Large Numbers]].

</details>

### Bayes on a $10{,}000$-person table
<!-- q: interview id="cdd3fade" level="intermediate" hot="2" -->

In $10{,}000$ people, $2\%$ have a condition. A test catches $80\%$ of cases and false-alarms $4\%$ of people without it. Of those who test positive, what fraction truly have the condition?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- Count people, not rates: $200$ have the condition and $80\%$ of them test positive, giving $160$ true positives.
- The other $9{,}800$ people contribute $4\%$ false alarms: $392$ false positives.
- All positives total $160 + 392 = 552$.
- The fraction truly sick among positives is $\frac{160}{552} = \frac{20}{69} \approx 0.289855$, computed exactly from those counts.

**Follow-up:** The test looks good on both rates. Why is the answer still under a third?

**Detail worth adding:** Base rates. The well crowd is forty-nine times the sick crowd, so its small error rate out-produces the sick crowd's high catch rate. [[languages/12-r/06-probability-ideas-in-r-1|Lesson 05]]'s $1\%$ case lands at $\frac{2}{13}$ for the same reason, harder.

**Revise:** [[languages/12-r/06-probability-ideas-in-r-1|06 — Probability Ideas in R 1: Conditioning, Bayes, Convolution and the Law of Large Numbers]].

</details>

### Convolution: Bernoullis and dice, computed exactly
<!-- q: interview id="002d9e23" level="intermediate" hot="1" -->

Two independent Bernoulli($\frac{1}{4}$) trials are added, and separately two fair dice are added. What are $P(\text{sum} = 1)$ for the Bernoullis and $P(\text{sum} = 8)$ for the dice?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- A sum collects votes from every pair making it: $P(X + Y = s) = \sum_k P(X = k) \times P(Y = s - k)$, with independence licensing the multiplication.
- Bernoulli table first: $P(0) = \frac{3}{4}$ and $P(1) = \frac{1}{4}$ each.
- Total $1$ collects two pairs, giving $\frac{3}{4} \times \frac{1}{4} + \frac{1}{4} \times \frac{3}{4} = \frac{3}{8}$; the full convolution is $\frac{9}{16}, \frac{3}{8}, \frac{1}{16}$.
- Dice total $8$ collects five of the $36$ pairs — $(2,6), (3,5), (4,4), (5,3), (6,2)$ — so $P(\text{sum} = 8) = \frac{5}{36}$, computed exactly in both cases.

**Follow-up:** Why does the middle Bernoulli total collect two pairs while the ends collect one?

**Detail worth adding:** Pair counting is the whole shape: totals near the middle have more ways to be made. The dice numerators $1, 2, 3, 4, 5, 6, 5, 4, 3, 2, 1$ over $36$ are that same counting with no shortcut.

**Revise:** [[languages/12-r/06-probability-ideas-in-r-1|06 — Probability Ideas in R 1: Conditioning, Bayes, Convolution and the Law of Large Numbers]].

</details>

### Poisson adds its means
<!-- q: interview id="611fd09f" level="advanced" hot="1" -->

$X$ is Poisson($1$) and $Y$ is Poisson($4$), independent. What is $P(X + Y = 2)$, by convolution and by shortcut?

<details><summary>Strong answer</summary>

**Strong answer covers:**

- By convolution, sum the three pairs $P(X = k) \times P(Y = 2 - k)$ for $k = 0, 1, 2$.
- The model computes that sum from the two Poisson tables: $0.084224$ to six places.
- By shortcut, Poisson($1$) plus Poisson($4$) is Poisson($5$), so $P(\text{sum} = 2) = e^{-5} \times \frac{25}{2}$.
- Both routes agree to $10^{-12}$ in the model: means add, and that is the Poisson convolution gift.

**Follow-up:** Does the shortcut need the variables independent?

**Detail worth adding:** Yes. Multiplying pair probabilities is exactly where independence is used. [[languages/12-r/06-probability-ideas-in-r-1|Lesson 05]] states the same condition for dice: glued-together variables do not convolve like separately rolled ones.

**Revise:** [[languages/12-r/06-probability-ideas-in-r-1|06 — Probability Ideas in R 1: Conditioning, Bayes, Convolution and the Law of Large Numbers]].

</details>

## Related
<!-- bite: 689bb95a-275d-4d53-9227-e3da0fb54c8b -->
- [[languages/12-r/04-sampling-from-distributions-1|04 — Sampling from Distributions 1: Bernoulli, Binomial and Geometric]] — the five distributions drawn and computed
- [[languages/12-r/06-probability-ideas-in-r-1|06 — Probability Ideas in R 1: Conditioning, Bayes, Convolution and the Law of Large Numbers]] — conditioning, convolution and settling averages
- [[languages/12-r/index|R]] — all four lessons and the capstone

*Source: [reference] — modelled-not-run, Dec 2026; every value asserted in `scripts/diagrams/r_course.py`, seeded traces labelled modelled-not-R.*
