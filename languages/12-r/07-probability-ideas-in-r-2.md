---
id: 442551d0-23c9-496b-981c-99bb1c8244bc
---

# Probability Ideas in R 2: Worked Examples

**Conditioned, summed, and averaged: three ways to chain distributions together, each checked by simulation.**

## Before you start
<!-- bite: ad196b9f-c9a6-4af8-b475-3c81238783e9 -->

You should have read [[languages/12-r/06-probability-ideas-in-r-1|06 — Probability Ideas in R 1: Conditioning, Bayes, Convolution and the Law of Large Numbers]], which covered Conditioning and Bayes from counts, convolution of independent variables, and the law of large numbers watched in a seeded run. This lesson carries straight on from it.

## Worked example 1: rain given cloud, by the definition
<!-- bite: 7c7bdefe-092c-4504-b592-d62c0b74a6cf -->

**What we know:** $P(\text{rain}) = \frac{3}{10}$, $P(\text{cloud} \mid \text{rain}) = \frac{4}{5}$, $P(\text{cloud} \mid \text{no rain}) = \frac{1}{5}$. **What we want:** $P(\text{rain} \mid \text{cloud}) = ?$

$$\begin{aligned}
P(\text{rain and cloud}) &= P(\text{rain}) \times P(\text{cloud} \mid \text{rain}) &&\text{put the values in}\\
&= \frac{3}{10} \times \frac{4}{5} &&\text{multiply the tops}\\
&= \frac{12}{10 \times 5} &&\text{multiply the bottoms}\\
&= \frac{12}{50} &&\text{cancel 2 top and bottom}\\
&= \frac{6}{25} &&\text{now the cloud total}\\
P(\text{no rain and cloud}) &= P(\text{no rain}) \times P(\text{cloud} \mid \text{no rain}) &&\text{put the values in}\\
&= \frac{7}{10} \times \frac{1}{5} &&\text{multiply the tops}\\
&= \frac{7 \times 1}{10 \times 5} &&\text{multiply the top}\\
&= \frac{7}{10 \times 5} &&\text{multiply the bottom}\\
&= \frac{7}{50} &&\text{now add the routes}\\
P(\text{cloud}) &= P(\text{rain and cloud}) + P(\text{no rain and cloud}) &&\text{put the values in}\\
&= \frac{6}{25} + \frac{7}{50} &&\text{put over a common denominator}\\
&= \frac{12}{50} + \frac{7}{50} &&\text{add}\\
&= \frac{19}{50} &&\text{now divide}\\
P(\text{rain} \mid \text{cloud}) &= \frac{P(\text{rain and cloud})}{P(\text{cloud})} &&\text{put the values in}\\
&= \frac{6/25}{19/50} &&\text{multiply by the flipped fraction}\\
&= \frac{6 \times 50}{25 \times 19} &&\text{multiply the tops}\\
&= \frac{300}{25 \times 19} &&\text{multiply the bottoms}\\
&= \frac{300}{475} &&\text{cancel 25 top and bottom}\\
&= \frac{12}{19} &&\text{now to a decimal}\\
&\approx 0.632
\end{aligned}$$

**Answer:** $\frac{12}{19} \approx 0.632$ — clouds raise the rain chance from $0.3$ to about $63\%$, because most cloudy days in this climate are rainy ones ($0.24$ of all days) against dry-but-cloudy ($0.14$).

## Worked example 2: the medical test, by Bayes off the same counts
<!-- bite: 3e9b4184-11da-498f-9f5e-e72b0d2da199 -->

**What we know:** prevalence $P(\text{sick}) = \frac{1}{100}$, catch rate $P(+ \mid \text{sick}) = \frac{9}{10}$, false-alarm rate $P(+ \mid \text{well}) = \frac{5}{100}$. **What we want:** $P(\text{sick} \mid +) = ?$

$$\begin{aligned}
P(\text{sick and } +) &= P(\text{sick}) \times P(+ \mid \text{sick}) &&\text{put the values in}\\
&= \frac{1}{100} \times \frac{9}{10} &&\text{multiply the tops}\\
&= \frac{9}{100 \times 10} &&\text{multiply the bottoms}\\
&= \frac{9}{1000} &&\text{now the false positives}\\
P(+ \text{ and well}) &= P(\text{well}) \times P(+ \mid \text{well}) &&\text{put the values in}\\
&= \frac{99}{100} \times \frac{5}{100} &&\text{multiply the tops}\\
&= \frac{495}{100 \times 100} &&\text{multiply the bottoms}\\
&= \frac{495}{10000} &&\text{cancel 5 top and bottom}\\
&= \frac{99}{2000} &&\text{now every route to positive}\\
P(+) &= P(\text{sick and } +) + P(+ \text{ and well}) &&\text{put the values in}\\
&= \frac{9}{1000} + \frac{99}{2000} &&\text{put over a common denominator}\\
&= \frac{18}{2000} + \frac{99}{2000} &&\text{add}\\
&= \frac{117}{2000} &&\text{now divide}\\
P(\text{sick} \mid +) &= \frac{P(\text{sick and } +)}{P(+)} &&\text{put the values in}\\
&= \frac{9/1000}{117/2000} &&\text{multiply by the flipped fraction}\\
&= \frac{9 \times 2000}{1000 \times 117} &&\text{multiply the tops}\\
&= \frac{18000}{1000 \times 117} &&\text{multiply the bottoms}\\
&= \frac{18000}{117000} &&\text{cancel 9000 top and bottom}\\
&= \frac{2}{13} &&\text{now to a decimal}\\
&\approx 0.154
\end{aligned}$$

**Answer:** $\frac{2}{13} \approx 0.154$ — Step 2's $90$ of $585$ positives, in fractions. Rarity, not test quality, is doing the work: raise prevalence and the same test answers very differently.

## Worked example 3: two Bernoulli trials convolve to a binomial
<!-- bite: 8a172448-298a-46d1-96f5-dc39c09053db -->

**What we know:** $X, Y$ independent Bernoulli with $p = 0.4$; tables $P(0) = 0.6$, $P(1) = 0.4$ each. **What we want:** $P(X + Y = 0) = ?$, $P(X + Y = 1) = ?$ and $P(X + Y = 2) = ?$.

$$\begin{aligned}
P(X + Y = 0) &= P(X{=}0)P(Y{=}0) &&\text{put the values in}\\
&= 0.6 \times 0.6 &&\text{multiply}\\
&= 0.36 &&\text{now total one}\\
P(X + Y = 1) &= P(X{=}0)P(Y{=}1) + P(X{=}1)P(Y{=}0) &&\text{put the values in}\\
&= 0.6 \times 0.4 + 0.4 \times 0.6 &&\text{multiply the first pair}\\
&= 0.24 + 0.4 \times 0.6 &&\text{multiply the second pair}\\
&= 0.24 + 0.24 &&\text{add}\\
&= 0.48 &&\text{now total two}\\
P(X + Y = 2) &= P(X{=}1)P(Y{=}1) &&\text{put the values in}\\
&= 0.4 \times 0.4 &&\text{multiply}\\
&= 0.16
\end{aligned}$$

**Answer:** $0.36, 0.48, 0.16$ — exactly the binomial($2$, $0.4$) table $\frac{9}{25}, \frac{12}{25}, \frac{4}{25}$, and they sum to $1$. One total in the middle collects two pairs; the ends collect one each.

## Worked example 4: two dice, the convolution with no shortcut
<!-- bite: 00234b06-fea7-411d-a0a2-5c8f7532783f -->

**What we know:** each die shows $1$–$6$ with probability $\frac{1}{6}$, independently. **What we want:** $P(\text{sum} = 7) = ?$ and the shape over sums $2$–$12$.

$$\begin{aligned}
P(\text{sum} = 7) &= \sum_{k} P(X{=}k)P(Y{=}7{-}k) &&\text{put the values in}\\
&= \frac{1}{36} + \frac{1}{36} + \frac{1}{36} + \frac{1}{36} + \frac{1}{36} + \frac{1}{36} &&\text{add}\\
&= \frac{6}{36} &&\text{cancel 6 top and bottom}\\
&= \frac{1}{6}
\end{aligned}$$

The six pairs behind that sum are $(1,6)$, $(2,5)$, $(3,4)$, $(4,3)$, $(5,2)$ and $(6,1)$ — each pair has probability $\frac{1}{36}$.

Counting pairs per total gives numerators $1, 2, 3, 4, 5, 6, 5, 4, 3, 2, 1$ over $36$ for sums $2$ to $12$ (convolution computed exactly in the model).

**Answer:** $P(7) = \frac{1}{6} \approx 0.167$, the peak; $P(2) = \frac{1}{36} \approx 0.0278$, the floor. Convolution shape is pair-counting shape.

## Worked example 5: Poisson adds its means
<!-- bite: e4a3c633-97bf-46c3-a577-96c720d4d9cc -->

**What we know:** $X$ Poisson($2$), $Y$ Poisson($3$), independent. **What we want:** $P(X + Y = 5) = ?$, worked two ways.

The convolution route sums six pairs $P(X{=}k)P(Y{=}5{-}k)$ for $k = 0$ to $5$; the model computes the sum exactly from the two Poisson tables. The shortcut route: a Poisson($2$) plus Poisson($3$) is Poisson($5$), so $P(\text{sum} = 5) = e^{-5} \frac{5^5}{5!}$.

$$\begin{aligned}
P(X + Y = 5) &= e^{-5} \frac{5^5}{5!} &&\text{work out the power}\\
&= 0.006738 \times \frac{3125}{120} &&\text{work out the fraction}\\
&= 0.006738 \times 26.041667 &&\text{multiply}\\
&= 0.175467
\end{aligned}$$

**Answer:** $0.175467$ by both routes — the model asserts the six-pair convolution sum equals the direct Poisson($5$) value to $10^{-12}$. Means add; that is the Poisson convolution gift.

## Worked example 6: reading the checkpoints like a scientist
<!-- bite: 445a6f92-3f84-4f7b-93f3-29de358640b7 -->

**What we know:** Step 4's table, seed $99$, where $0.3$ is the true $p$. **What we want:** each distance $d = ?$ from $0.3$, and whether it shrinks.

$$\begin{aligned}
|0.4 - 0.3| &= 0.1 &&\text{at 10 draws}\\
|0.34 - 0.3| &= 0.04 &&\text{at 100 draws}\\
|0.323 - 0.3| &= 0.023 &&\text{at 1000 draws}\\
|0.3028 - 0.3| &= 0.0028
\end{aligned}$$

Ten times the draws ($10 \to 100$) cut the distance from $0.1$ to $0.04$; two hundred times ($100 \to 20{,}000$) cut it to $0.0028$. The wobble dies, roughly like $1/\sqrt{n}$, and every checkpoint sits on the heading-towards-$0.3$ side of the story while its exact size is this seed's property.

**Answer:** distances $0.1$, $0.04$, $0.023$, $0.0028$ — shrinking, never zero at finite $n$, exactly as the law of large numbers promises.

## The R in this lesson
<!-- bite: 533a06bb-6608-4550-bc5f-78142448e205 -->

1. **Conditioning**: subset a draw vector by a test and summarise the survivors only — the fragment shape `x[x > 0]` from [[languages/12-r/02-vectors-and-data-frames|lesson 02]], now read as "given that".
2. **Adding independent draws**: `x + y` on two independently drawn vectors pairs draw $i$ with draw $i$; summarising the result traces the convolution shape by simulation, while exact convolution (the sum over pairs) is hand arithmetic the model checks.
3. **Running means**: a cumulative sum divided by `1:length(x)` gives the running mean of a vector in one fragment-shaped line; `set.seed(k)` before the draws makes a given machine repeat its own trace.
4. **Exact probabilities carried over**: `dbinom`/`dpois`/`pnorm` fragments from [[languages/12-r/04-sampling-from-distributions-1|lesson 04]] supply the pair probabilities convolution adds up.

## Common pitfalls and traps
<!-- bite: 7b782da1-e981-484a-93f9-27b33bc26f62 -->

1. **Swapping the conditional.** $P(+ \mid \text{sick}) = 0.9$ is not $P(\text{sick} \mid +) = 0.154$. The reversal divides by every route to $+$; the false-alarm route dominates when the condition is rare.
2. **Forgetting the rescale.** $P(\text{rain and cloud}) = 0.24$ answers the joint question. Conditioning needs the division by $P(\text{cloud}) = 0.38$ to land at $0.632$.
3. **Convolving dependent variables as if independent.** The pair multiplication needs independence; dice glued together do not convolve like dice rolled separately.
4. **Quoting one seed's path as the theorem.** Seed $99$'s $0.4$ open is this run's property. The theorem promises settling towards $E[X]$, never the route, and never equality at any finite $n$.
5. **Averaging without independence or a finite mean.** Cloned repeats and infinite-mean variables break the settle-down the picture shows; the running mean then wanders forever.
6. **Trusting short runs.** At $n = 10$ the running proportion was $0.4$ against a true $0.3$ — ten draws is a shout, not a verdict. Checkpoint size is part of every claim.

## Check your understanding
<!-- bite: 23733780-83d4-4e8d-88cd-858cbbadaf38 -->

Try each one before you open the answer.

1. <!-- q: mcq id="083c317e" -->
   What is $P(A \mid B)$, in words?

   - [x] The probability of $A$ in the world where $B$ happened: $P(A \text{ and } B) / P(B)$
   - [ ] The probability of $A$ and $B$ together, unchanged
   - [ ] The probability of $B$ given $A$, read backwards for free

   <details><summary>Answer</summary>

   The first. Conditioning throws $B$-false cases away ($P(B)$ in the denominator) and rescales; it is not the joint, and the backward reading needs Bayes.

   </details>

2. <!-- q: exact id="fd578d83" answer="0.48" -->
   $X, Y$ independent Bernoulli($0.4$). What is $P(X + Y = 1)$?

   <details><summary>Answer</summary>

   $0.48$ — two pairs make one success: $0.6 \times 0.4 + 0.4 \times 0.6 = 0.24 + 0.24$.

   </details>

3. <!-- q: exact id="89cb3bb1" answer="0.167" sigfigs="3" -->
   Two fair dice: what is $P(\text{sum} = 7)$?

   <details><summary>Answer</summary>

   $0.167$ — six of the $36$ pairs make $7$: $\frac{6}{36} = \frac{1}{6} \approx 0.167$.

   </details>

4. <!-- q: gap id="b749b029" answers="expected value|mean" -->
   As $n$ grows, a running mean of independent draws settles towards the variable's ___.

   <details><summary>Answer</summary>

   Expected value (its mean). The law of large numbers drives the distance to $0$; no finite run lands exactly on it.

   </details>

5. <!-- q: open id="fe5d2b58" -->
   A test catches $90\%$ of sick people and false-alarms $5\%$ of well people, yet a positive result is only about $15\%$ likely to be truly sick (Worked example 2). Why?

   <details><summary>Answer</summary>

   Model answer: base rates. With $1\%$ prevalence there are $99$ well people per sick one, so the $5\%$ false alarms on the big crowd ($495$ per $10{,}000$) outnumber the $90\%$ catches on the small crowd ($90$). $P(\text{sick} \mid +)$ divides by every route to $+$, and the false route dominates.

   </details>

6. <!-- q: exact id="f6edbd98" answer="0.632" sigfigs="3" -->
   $P(\text{rain}) = 0.3$, $P(\text{cloud} \mid \text{rain}) = 0.8$, $P(\text{cloud} \mid \text{no rain}) = 0.2$. What is $P(\text{rain} \mid \text{cloud})$?

   <details><summary>Answer</summary>

   $0.632$ — joint $\frac{6}{25}$, total cloud $\frac{19}{50}$, ratio $\frac{12}{19} \approx 0.632$.

   </details>

## Check your understanding: worked problems
<!-- bite: b14a50f4-47f0-4212-967c-ccc5e3f19c32 -->

1. <!-- q: exact id="660bc2e6" answer="0.154" sigfigs="3" -->
   Prevalence $1\%$; a test catches $90\%$ of cases and false-alarms $5\%$ of non-cases. What is $P(\text{sick} \mid +)$?

   <details><summary>Answer</summary>

   $0.154$ — true positives $\frac{9}{1000}$ over all positives $\frac{117}{2000}$ gives $\frac{2}{13} \approx 0.154$.

   </details>

2. <!-- q: exact id="65614838" answer="0.175" sigfigs="3" -->
   $X$ Poisson($2$) and $Y$ Poisson($3$), independent. What is $P(X + Y = 5)$?

   <details><summary>Answer</summary>

   $0.175$ — the sum is Poisson($5$): $e^{-5} \frac{5^5}{5!} = 0.175467$. The six-pair convolution agrees.

   </details>

3. <!-- q: exact id="0de9ac4b" answer="0.323" sigfigs="3" -->
   In a seeded Bernoulli($0.3$) run, $323$ of the first $1{,}000$ draws are $1$. What is the running proportion at $n = 1{,}000$?

   <details><summary>Answer</summary>

   $0.323$ — $323 / 1000$, sitting $0.023$ from the expected value $0.3$ on this seed.

   </details>

4. <!-- q: exact id="39ba6b16" answer="0.0278" sigfigs="3" -->
   Two fair dice: what is $P(\text{sum} = 2)$?

   <details><summary>Answer</summary>

   $0.0278$ — one pair of the $36$: $\frac{1}{36} \approx 0.0278$.

   </details>

## Practice — independent task
<!-- bite: d5d8dcf9-583b-4cb9-a0eb-326057342032 -->

1. Recompute Worked examples 1–5 on paper with one number changed each time: rain prevalence $0.3 \to 0.5$ (the conditional rises), test prevalence $1\% \to 10\%$ (positives become mostly true), Bernoulli $p = 0.4 \to 0.5$ (convolution table becomes $0.25, 0.5, 0.25$), Poisson means $2 + 3 \to 1 + 1$ (sum is Poisson($2$), whose value at $2$ is $0.270671$, computed as in Worked example 5). With a machine to hand, run a tall simulation of the changed Bernoulli case and check its running proportion's endpoint neighbourhood, not its path.
2. For the seed-$99$ table: mark which checkpoints lie above $0.3$ and which below, and confirm none equals it.

**Done when** each recomputation lands on the stated value ($0.270671$ included, computed the same way), and the above/below split of the eight checkpoints matches the Step 4 table: seven above $0.3$ ($0.4$, $0.34$, $0.32$, $0.323$, $0.3038$, $0.3041$, $0.3028$) and one below ($0.28$ at $n = 50$).

## Tradeoffs, limits and extensions
<!-- bite: 246dbb25-0041-4b3e-855d-6605c5c25a2d -->

Exact conditioning and convolution give numbers to as many digits as you keep, for the cases algebra can reach; simulation reaches any rule you can code and repays exactness with wobble that only length buys down. The professional habit, used throughout this lesson, is both at once: formula for the value, simulation for the shape and the sanity check. The limits stay honest in both directions — convolution tables grow with the variables, and a simulation checkpoint is one seed's property until a theorem or a second seed backs it.

## Before moving on
<!-- bite: 2a2ccfa4-bf48-406c-8afb-074bf384a911 -->

Conditioning shrinks the world and rescales ($\frac{12}{19}$ for rain given cloud), Bayes reverses through base rates ($\frac{2}{13}$ for the rare-condition test), independent sums convolve pair by pair (dice peaking at $\frac{1}{6}$, Poissons adding their means), and $20{,}000$ seeded draws settle from $0.4$ to $0.3028$ towards the expected value $0.3$.

**Next:** [[languages/12-r/08-modelling-real-data-1|08 — Modelling Real Data 1: Generated Data, Least Squares and Residuals]] — because settled averages and known distributions are rehearsals: now a line gets fitted to actual data, and the fit gets checked the same sceptical way.

## Related
<!-- bite: f40c0ec9-8f0a-4810-8ad5-c648b890b7a9 -->
- Previous: [[languages/12-r/06-probability-ideas-in-r-1|06 — Probability Ideas in R 1: Conditioning, Bayes, Convolution and the Law of Large Numbers]] — Conditioning and Bayes from counts, convolution of independent variables, and the law of large numbers watched in a seeded run.

- [[languages/12-r/04-sampling-from-distributions-1|04 — Sampling from Distributions 1: Bernoulli, Binomial and Geometric]] — the draws this lesson conditions, adds and averages
- [[languages/12-r/08-modelling-real-data-1|08 — Modelling Real Data 1: Generated Data, Least Squares and Residuals]] — fitting and checking, the scepticism applied to real data
- [[languages/index|Languages]] — the other language subjects, R among them

## About this lesson
<!-- bite: ce37e4bd-d6aa-4d21-8a3f-39b15d30c941 -->

- **Not run yet:** no R and no Rscript exist on the authoring machine (one bounded recheck: `which Rscript R` found nothing; `/usr/lib/R` and `/opt/R*` do not exist; nothing was installed or downloaded), so every R fragment above is what it should return, modelled in pure Python in `scripts/diagrams/r_course.py` — conditioning $\frac{12}{19} \approx 0.632$, Bayes $\frac{2}{13} \approx 0.154$ from the $10{,}000$-person counts, Bernoulli convolution $\frac{9}{25}, \frac{12}{25}, \frac{4}{25}$, dice numerators $1, 2, 3, 4, 5, 6, 5, 4, 3, 2, 1$ over $36$, Poisson convolution $P(5) = 0.175467$ matching Poisson($5$) — exact fractions and closed forms asserted there before drawing, not observed R behaviour. The law-of-large-numbers trace is one seeded Python run (`random.Random(99)`, Bernoulli $0.3$): $0.4$ at $n = 10$, $0.34$ at $n = 100$, $0.323$ at $n = 1{,}000$, $0.3028$ at $n = 20{,}000$ — labelled this-seed-this-machine wherever it appears, and the picture drawn from it is a modelled trace, not an R plot. A LIVE-style queue entry for this subject puts the first real R run of this lesson's fragments first among [[languages/12-r/01-installing-and-setting-up-r|lesson 01]]–[[languages/12-r/08-modelling-real-data-1|lesson 08]]'s risks: install R, record `Rscript --version`, run everything.
- **Level:** Beginner. Part 2 of 2 on Probability Ideas in R, in [[languages/12-r/index|R]]: the six worked examples — rain given cloud, the medical test, two Bernoulli trials, two dice, Poisson sums, and reading the checkpoints.
- **Sources:** planned from the GEG 222 outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide.
