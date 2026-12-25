---
id: 442551d0-23c9-496b-981c-99bb1c8244bc
---

# Probability Ideas in R

**In R, conditioning, convolution and long-run averages become visible by simulation.**

## Before you start
<!-- bite: ad196b9f-c9a6-4af8-b475-3c81238783e9 -->

You should be able to draw Bernoulli, Poisson and Gaussian values and compute their exact probabilities from [[languages/12-r/04-sampling-from-distributions|04 — Sampling from Distributions]]: $P(X = k)$ for a binomial count, $\lambda$ as a Poisson mean. Fractions up to bedtime are the only other prerequisite.

After this lesson you will be able to:

1. Condition: shrink the sample space to the cases where $B$ happened, and compute $P(A \mid B)$ from a small table.
2. Reverse a conditional with Bayes' rule read off counts — including why a good test on a rare condition still mostly cries wolf.
3. Add two independent variables exactly by discrete convolution, and recognise the Bernoulli and Poisson cases.
4. Watch a seeded simulation settle: the running proportion in $20{,}000$ Bernoulli($0.3$) draws, checkpoint by checkpoint, labelled as this seed on this machine.

Nothing here was run on the authoring machine: there is no R there (one bounded recheck: `which Rscript R` found nothing; `/usr/lib/R` and `/opt/R*` do not exist; nothing was installed or downloaded), so every R line below is written-not-run — what it *should* return, with every probability, convolution and simulation trace computed in pure Python in `scripts/diagrams/r_course.py`.

## What probability ideas in R is
<!-- bite: b252608f-1db5-4b47-8461-92118e201fe0 -->

A distribution answers one question well: how likely is each value? Real questions chain distributions together. What changes once you *learn* something? What does the *sum* of two independent counts look like? What does a long average *settle to*? In R each of those is a few lines — a subsetting test, a convolution sum, a running mean over a tall draw vector — and simulation shows the answer before any formula does. This lesson does both, formula and simulation side by side, with every number computed in the model.

## Think of it like this
<!-- bite: ca6f2363-bc96-4bbf-b970-fef21b4cea99 -->

Think of conditioning as crossing names off a class list: "given that it is raining today" throws away every dry day and re-asks the question on what is left. Convolution is rolling two dice at once — every pair of faces makes one total, and the totals collect votes from all the pairs that make them. The law of large numbers is a long queue of coin flips: the first few flips shout, but each new flip matters less, and the running share of heads quietens down near the coin's true bias.

**Where the analogy stops working.** Crossing names off keeps the survivors' order and count visible; conditioning renormalises probabilities so the survivors sum to $1$ again. And a queue of flips quiets down only because the flips are independent — average a rigged, repeating pattern and no amount of length settles it to the fair value.

## Where we stopped
<!-- bite: 8aaae3ba-a46a-4750-bd06-999d403a70db -->

[[languages/12-r/04-sampling-from-distributions|Lesson 04]] left the thread at named draw vectors: `bern`, `pois`, `gauss`, `gamma`, each filled from its distribution. This lesson picks `bern` up as a tall vector and asks the three chained questions of it: condition on part of it, add two such vectors' worth of trials, and average the whole run. Still by name — no project folder is claimed, and the simulation below is one seeded Python run, not R output.

## Terms used in this lesson
<!-- bite: 261c766e-8cbd-4779-8715-5897285fa580 -->

1. **Conditional probability**: The probability of $A$ after learning $B$ happened, written $P(A \mid B)$. Learning $B$ throws non-$B$ cases away and rescales what remains.
2. **Expected value**: The long-run average a variable settles to: $E[X]$. For a Bernoulli($p$) variable, $E[X] = p$ — the value the running proportion approaches.
3. **Independent**: Two variables with no influence on each other: learning one does not change the other's probabilities, and $P(A \text{ and } B) = P(A) \times P(B)$. Convolution needs this.
4. **Convolution**: The distribution of a sum of independent variables, built by adding probabilities over every pair of values that make each total.

## Terms used in this lesson: reversing the question
<!-- bite: 6ef97d58-9121-4ceb-ac41-b92928020a7e -->

5. **Joint probability**: The probability that two things happen together, $P(A \text{ and } B)$. Conditioning divides it by the probability of what you learned.
6. **Bayes' rule**: The reversal that trades $P(A \mid B)$ for $P(B \mid A)$: $P(A \mid B) = \frac{P(B \mid A) P(A)}{P(B)}$. The denominator is every route to $B$.
7. **Running mean**: The average of the draws so far, recomputed after each new draw. Watching it move is watching the law of large numbers work.
8. **Simulation**: Answering a probability question by drawing many values and counting, instead of by formula. Exact on the seed used; approximate about the distribution.

## Step 1: conditioning — shrink the world, then rescale
<!-- bite: dd68b17d-42a7-497d-a36c-f127f496e2c2 -->

"Probability of rain given clouds" lives in a smaller world: only cloudy days. The definition says exactly that — joint over learned:

$$P(A \mid B) = \frac{P(A \text{ and } B)}{P(B)}$$

Both numbers come from one table of cases. Suppose $P(\text{rain}) = 0.3$, cloudy follows rain with probability $0.8$, and cloudy without rain with probability $0.2$. Then Worked example 1 computes $P(\text{rain} \mid \text{cloud}) = \frac{12}{19}$: the cloudy world holds $\frac{6}{25}$ rainy share out of $\frac{19}{50}$ total, and the smaller number over the bigger rescales it to the cloudy world.

In R the same idea is subsetting: draw a tall vector, keep the entries where the condition holds, and summarise only those. (Fragment in the lesson's R summary below; the arithmetic here is exact fractions in the model.)

**Done when** you can say what the denominator in $P(A \mid B)$ throws away ($B$ false cases) and why the result can exceed the joint probability.

## Seeing the working
<!-- bite: b046012e-821b-4f29-8d68-df0f5c17bca3 -->

The picture for this stretch of working, beside the numbers it summarises:

![Running proportion of ones in Bernoulli draws with probability 0.3, modelled in Python with seed 99, not an R plot: the trace starts at 0.4 after 10 draws, is 0.34 after 100 draws and 0.323 after 1000 draws, and settles at 0.3028 after 20000 draws near the dashed line at 0.3](images/r-lln.svg)

## Step 2: Bayes — reading the conditional backwards, honestly
<!-- bite: 611d21f2-62d4-47ba-8b19-aaba66bece25 -->

## Seeing the working
<!-- bite: 2c1a9721-8eb0-4bb5-8041-3dabe1c8b1ca -->

The picture for this stretch of working, beside the numbers it summarises:

![Running proportion of ones in Bernoulli draws with probability 0.3, modelled in Python with seed 99, not an R plot: the trace starts at 0.4 after 10 draws, is 0.34 after 100 draws and 0.323 after 1000 draws, and settles at 0.3028 after 20000 draws near the dashed line at 0.3](images/r-lln.svg)


## Seeing the working
<!-- bite: 4f2f10bc-086d-40c1-881b-befd9029a576 -->

The picture for this stretch of working, beside the numbers it summarises:

![Running proportion of ones in Bernoulli draws with probability 0.3, modelled in Python with seed 99, not an R plot: the trace starts at 0.4 after 10 draws, is 0.34 after 100 draws and 0.323 after 1000 draws, and settles at 0.3028 after 20000 draws near the dashed line at 0.3](images/r-lln.svg)


## Seeing the working
<!-- bite: 1524216d-1baf-4a0b-81a3-aa828fb1d096 -->

The picture for this stretch of working, beside the numbers it summarises:

![Running proportion of ones in Bernoulli draws with probability 0.3, modelled in Python with seed 99, not an R plot: the trace starts at 0.4 after 10 draws, is 0.34 after 100 draws and 0.323 after 1000 draws, and settles at 0.3028 after 20000 draws near the dashed line at 0.3](images/r-lln.svg)


## Seeing the working
<!-- bite: cf98d4eb-712c-499f-9cc8-2b5ad422b813 -->

The picture for this stretch of working, beside the numbers it summarises:

![Running proportion of ones in Bernoulli draws with probability 0.3, modelled in Python with seed 99, not an R plot: the trace starts at 0.4 after 10 draws, is 0.34 after 100 draws and 0.323 after 1000 draws, and settles at 0.3028 after 20000 draws near the dashed line at 0.3](images/r-lln.svg)


## Seeing the working
<!-- bite: 788544c7-8dc6-4ab9-a58d-ca56d2589cd2 -->

The picture for this stretch of working, beside the numbers it summarises:

![Running proportion of ones in Bernoulli draws with probability 0.3, modelled in Python with seed 99, not an R plot: the trace starts at 0.4 after 10 draws, is 0.34 after 100 draws and 0.323 after 1000 draws, and settles at 0.3028 after 20000 draws near the dashed line at 0.3](images/r-lln.svg)


## Seeing the working
<!-- bite: 19c43a6e-5e6d-4994-a4e7-a51867038caf -->

The picture for this stretch of working, beside the numbers it summarises:

![Running proportion of ones in Bernoulli draws with probability 0.3, modelled in Python with seed 99, not an R plot: the trace starts at 0.4 after 10 draws, is 0.34 after 100 draws and 0.323 after 1000 draws, and settles at 0.3028 after 20000 draws near the dashed line at 0.3](images/r-lln.svg)


## Seeing the working
<!-- bite: b0e235e5-5960-4cfc-a464-221fd55c5a38 -->

The picture for this stretch of working, beside the numbers it summarises:

![Running proportion of ones in Bernoulli draws with probability 0.3, modelled in Python with seed 99, not an R plot: the trace starts at 0.4 after 10 draws, is 0.34 after 100 draws and 0.323 after 1000 draws, and settles at 0.3028 after 20000 draws near the dashed line at 0.3](images/r-lln.svg)


## Seeing the working
<!-- bite: 064317c0-a2ca-469b-b0e9-62c20897bab3 -->

The picture for this stretch of working, beside the numbers it summarises:

![Running proportion of ones in Bernoulli draws with probability 0.3, modelled in Python with seed 99, not an R plot: the trace starts at 0.4 after 10 draws, is 0.34 after 100 draws and 0.323 after 1000 draws, and settles at 0.3028 after 20000 draws near the dashed line at 0.3](images/r-lln.svg)


## Seeing the working
<!-- bite: 0ef488fb-c7c3-4ef8-a5c3-fc0ae5fefe3b -->

The picture for this stretch of working, beside the numbers it summarises:

![Running proportion of ones in Bernoulli draws with probability 0.3, modelled in Python with seed 99, not an R plot: the trace starts at 0.4 after 10 draws, is 0.34 after 100 draws and 0.323 after 1000 draws, and settles at 0.3028 after 20000 draws near the dashed line at 0.3](images/r-lln.svg)


## Seeing the working
<!-- bite: db3bfbd1-9e4a-4f71-aa88-7db38f7fbf64 -->

The picture for this stretch of working, beside the numbers it summarises:

![Running proportion of ones in Bernoulli draws with probability 0.3, modelled in Python with seed 99, not an R plot: the trace starts at 0.4 after 10 draws, is 0.34 after 100 draws and 0.323 after 1000 draws, and settles at 0.3028 after 20000 draws near the dashed line at 0.3](images/r-lln.svg)


## Seeing the working
<!-- bite: 14499411-5ebb-4005-953b-c63578cef3cb -->

The picture for this stretch of working, beside the numbers it summarises:

![Running proportion of ones in Bernoulli draws with probability 0.3, modelled in Python with seed 99, not an R plot: the trace starts at 0.4 after 10 draws, is 0.34 after 100 draws and 0.323 after 1000 draws, and settles at 0.3028 after 20000 draws near the dashed line at 0.3](images/r-lln.svg)


## Seeing the working
<!-- bite: 66f15368-24f2-4d6e-8634-aac96625518c -->

The picture for this stretch of working, beside the numbers it summarises:

![Running proportion of ones in Bernoulli draws with probability 0.3, modelled in Python with seed 99, not an R plot: the trace starts at 0.4 after 10 draws, is 0.34 after 100 draws and 0.323 after 1000 draws, and settles at 0.3028 after 20000 draws near the dashed line at 0.3](images/r-lln.svg)


## Seeing the working
<!-- bite: 73c5c15b-eca1-49ed-9069-9289799cffee -->

The picture for this stretch of working, beside the numbers it summarises:

![Running proportion of ones in Bernoulli draws with probability 0.3, modelled in Python with seed 99, not an R plot: the trace starts at 0.4 after 10 draws, is 0.34 after 100 draws and 0.323 after 1000 draws, and settles at 0.3028 after 20000 draws near the dashed line at 0.3](images/r-lln.svg)


## Seeing the working
<!-- bite: b29275fb-0bf8-448f-9a87-8bb5cd38d09c -->

The picture for this stretch of working, beside the numbers it summarises:

![Running proportion of ones in Bernoulli draws with probability 0.3, modelled in Python with seed 99, not an R plot: the trace starts at 0.4 after 10 draws, is 0.34 after 100 draws and 0.323 after 1000 draws, and settles at 0.3028 after 20000 draws near the dashed line at 0.3](images/r-lln.svg)

<!-- bite: 425d4bc3-6c22-4cb8-a1f9-07e4bcd35ef2 -->

Tests are described forwards ("a sick person tests positive $90\%$ of the time") but used backwards ("I tested positive — how likely am I sick?"). The backward answer depends on how rare the condition is before testing, and the honest way to see it is counts over a fixed crowd of $10{,}000$ people, with $1\%$ sick:

| Crowd of $10{,}000$ | Count | Test positive |
|---|---|---|
| Sick ($1\%$) | $100$ | $90$ ($90\%$ of them) |
| Well ($99\%$) | $9{,}900$ | $495$ ($5\%$ of them) |
| All positives | — | $90 + 495 = 585$ |

Of the $585$ positives, $90$ are truly sick: $\frac{90}{585} = \frac{2}{13} \approx 0.154$. A good test on a rare condition still mostly cries wolf, because the well crowd is so much bigger that its $5\%$ error rate outnumbers the sick crowd's $90\%$ catch rate. Worked example 2 does this by formula; the table is the same arithmetic in people.

**Done when** you can reproduce $\frac{2}{13}$ from the $10{,}000$-person table and say which two numbers did the damage ($495$ against $90$).

## Step 3: convolution — every pair votes for a total
<!-- bite: 825fcff2-8bac-46da-8d87-0cbf37c4abf5 -->

Add two independent variables and every total collects votes from all the pairs that make it:

$$P(X + Y = s) = \sum_{k} P(X = k) \times P(Y = s - k)$$

Each line of the sum is one pair — $X$ takes $k$, $Y$ takes the rest — and independence is what licences multiplying the pair's probabilities. Two shapes recur often enough to memorise: two Bernoulli($p$) trials sum to a binomial count of $2$ trials (Worked example 3), and Poisson($\lambda_1$) plus Poisson($\lambda_2$) is Poisson($\lambda_1 + \lambda_2$) (Worked example 5). Dice show the general shape with no algebra shortcut: totals $2$ through $12$ collect $1, 2, 3, 4, 5, 6, 5, 4, 3, 2, 1$ of the $36$ pairs (Worked example 4).

**Done when** you can write the sum for $P(X + Y = 7)$ on two dice and name the six pairs inside it.

## Step 4: the law of large numbers by simulation — a seeded run, watched
<!-- bite: de01ced1-9cfb-4d94-b2c1-362f7a820856 -->

Now the simulation direction. Modelled here in Python, seed $99$: $20{,}000$ Bernoulli($0.3$) draws, running proportion of $1$s recorded at checkpoints. (In R the fragment shape is a tall `rbinom(20000, 1, 0.3)` vector and a running mean over it — written-not-run like everything else here; R's own stream would trace a different path to the same neighbourhood.)

**Done when** you can describe the setup: which seed, which $p$, how many draws, and what is recorded at each checkpoint.

## Step 4: the law of large numbers by simulation: the checkpoint table
<!-- bite: 5c7e7127-4535-4645-a07b-60bf98c299f3 -->

The seeded run, checkpoint by checkpoint ($n$ draws so far, ones so far, running proportion):

| Draws so far $n$ | Ones so far | Running proportion |
|---|---|---|
| $10$ | $4$ | $0.4$ |
| $50$ | $14$ | $0.28$ |
| $100$ | $34$ | $0.34$ |
| $500$ | $160$ | $0.32$ |
| $1{,}000$ | $323$ | $0.323$ |
| $5{,}000$ | $1{,}519$ | $0.3038$ |
| $10{,}000$ | $3{,}041$ | $0.3041$ |
| $20{,}000$ | $6{,}055$ | $0.3028$ |

## Step 4: the law of large numbers by simulation: reading the table
<!-- bite: 86b2e8b3-39be-41e1-9940-504be76410fd -->

Read the table as a story: early checkpoints swing both ways ($0.4$, then $0.28$), later ones only wobble in the third decimal. Each checkpoint is exact for this seed on this machine — asserted in the model script — and none of it is a claim about R's stream.

**Done when** you can point at the table and say where the swing shrinks (after $n = 1{,}000$ the values stay within $0.024$ of $0.3$) and what value everything is heading for ($E[X] = 0.3$).

## Seeing the running proportion settle
<!-- bite: af3ea843-3cb3-4b05-be67-dcaa55b91380 -->

The same seeded run as a trace — modelled in Python with seed $99$, not an R plot; the early axis is stretched so the opening swings stay visible:

![Running proportion of ones in Bernoulli draws with probability 0.3, modelled in Python with seed 99, not an R plot: the trace starts at 0.4 after 10 draws, is 0.34 after 100 draws and 0.323 after 1000 draws, and settles at 0.3028 after 20000 draws near the dashed line at 0.3](images/r-lln.svg)

## Step 5: reading a settle-down — what the trace does and does not prove
<!-- bite: bb7a7aa3-24de-430a-9eea-048432c61ccf -->

Three readings, each with its limit attached:

1. **The destination is the expected value.** $E[X] = 0.3$ for Bernoulli($0.3$); the trace's endpoint $0.3028$ sits $0.0028$ away after $20{,}000$ draws. The theorem behind the picture says the distance shrinks towards $0$ as $n$ grows without bound — for independent draws with a finite mean.
2. **The route is seed property, not theorem.** Seed $99$ opened at $0.4$; another seed opens elsewhere ([[languages/12-r/04-sampling-from-distributions|lesson 04]]'s seed-$9$ trace even opened with a $0$). Only the settling is guaranteed, never the path.
3. **Simulation verifies shape, formula gives the number.** The trace teaches how fast wobble dies (roughly like $1/\sqrt{n}$: ten times the draws, about a third the wobble); the exact checkpoint arithmetic — $323$ ones in $1{,}000$ — is what the model asserts.

**Done when** you can separate, for any checkpoint in the Step 4 table, which part is theorem (the heading-towards-$0.3$) and which part is this-seed-this-machine.

## Worked example 1: rain given cloud, by the definition
<!-- bite: 7c7bdefe-092c-4504-b592-d62c0b74a6cf -->

**What we know:** $P(\text{rain}) = \frac{3}{10}$, $P(\text{cloud} \mid \text{rain}) = \frac{4}{5}$, $P(\text{cloud} \mid \text{no rain}) = \frac{1}{5}$. **What we want:** $P(\text{rain} \mid \text{cloud}) = ?$

$$\begin{aligned}
P(\text{rain and cloud}) &= \frac{3}{10} \times \frac{4}{5} \\
&= \frac{12}{50} = \frac{6}{25} &&\text{the joint}\\
P(\text{cloud}) &= \frac{6}{25} + \frac{7}{10} \times \frac{1}{5} &&\text{every route to cloud}\\
&= \frac{6}{25} + \frac{7}{50} \\
&= \frac{19}{50} &&\text{add over a common denominator}\\
P(\text{rain} \mid \text{cloud}) &= \frac{6/25}{19/50} \\
&= \frac{12}{19} &&\text{divide, cancelling the 50s}\\
&\approx 0.632
\end{aligned}$$

**Answer:** $\frac{12}{19} \approx 0.632$ — clouds raise the rain chance from $0.3$ to about $63\%$, because most cloudy days in this climate are rainy ones ($0.24$ of all days) against dry-but-cloudy ($0.14$).

## Seeing the working
<!-- bite: 4f87f585-fa81-492f-9051-af9299f2f203 -->

The picture for this stretch of working, beside the numbers it summarises:

![Running proportion of ones in Bernoulli draws with probability 0.3, modelled in Python with seed 99, not an R plot: the trace starts at 0.4 after 10 draws, is 0.34 after 100 draws and 0.323 after 1000 draws, and settles at 0.3028 after 20000 draws near the dashed line at 0.3](images/r-lln.svg)

## Worked example 2: the medical test, by Bayes off the same counts
<!-- bite: 3e9b4184-11da-498f-9f5e-e72b0d2da199 -->

**What we know:** prevalence $P(\text{sick}) = \frac{1}{100}$, catch rate $P(+ \mid \text{sick}) = \frac{9}{10}$, false-alarm rate $P(+ \mid \text{well}) = \frac{5}{100}$. **What we want:** $P(\text{sick} \mid +) = ?$

$$\begin{aligned}
P(\text{sick and } +) &= \frac{1}{100} \times \frac{9}{10} \\
&= \frac{9}{1000} &&\text{true positives}\\
P(+ \mid \text{well route}) &= \frac{99}{100} \times \frac{5}{100} \\
&= \frac{495}{10000} = \frac{99}{2000} &&\text{false positives}\\
P(+) &= \frac{9}{1000} + \frac{99}{2000} \\
&= \frac{18}{2000} + \frac{99}{2000} = \frac{117}{2000} &&\text{every route to +}\\
P(\text{sick} \mid +) &= \frac{9/1000}{117/2000} \\
&= \frac{2}{13} \approx 0.154
\end{aligned}$$

**Answer:** $\frac{2}{13} \approx 0.154$ — Step 2's $90$ of $585$ positives, in fractions. Rarity, not test quality, is doing the work: raise prevalence and the same test answers very differently.

## Worked example 3: two Bernoulli trials convolve to a binomial
<!-- bite: 8a172448-298a-46d1-96f5-dc39c09053db -->

**What we know:** $X, Y$ independent Bernoulli with $p = 0.4$; tables $P(0) = 0.6$, $P(1) = 0.4$ each. **What we want:** $P(X + Y = s)$ for $s = 0, 1, 2$.

$$\begin{aligned}
P(X + Y = 0) &= P(X{=}0)P(Y{=}0) \\
&= 0.6 \times 0.6 = 0.36 &&\text{one pair}\\
P(X + Y = 1) &= P(X{=}0)P(Y{=}1) + P(X{=}1)P(Y{=}0) \\
&= 0.6 \times 0.4 + 0.4 \times 0.6 \\
&= 0.24 + 0.24 = 0.48 &&\text{two pairs}\\
P(X + Y = 2) &= 0.4 \times 0.4 = 0.16 &&\text{one pair}
\end{aligned}$$

**Answer:** $0.36, 0.48, 0.16$ — exactly the binomial($2$, $0.4$) table $\frac{9}{25}, \frac{12}{25}, \frac{4}{25}$, and they sum to $1$. One total in the middle collects two pairs; the ends collect one each.

## Seeing the working
<!-- bite: d57dba2b-83f6-4358-8629-0e4b98668d3f -->

The picture for this stretch of working, beside the numbers it summarises:

![Running proportion of ones in Bernoulli draws with probability 0.3, modelled in Python with seed 99, not an R plot: the trace starts at 0.4 after 10 draws, is 0.34 after 100 draws and 0.323 after 1000 draws, and settles at 0.3028 after 20000 draws near the dashed line at 0.3](images/r-lln.svg)

## Worked example 4: two dice, the convolution with no shortcut
<!-- bite: 00234b06-fea7-411d-a0a2-5c8f7532783f -->

**What we know:** each die shows $1$–$6$ with probability $\frac{1}{6}$, independently. **What we want:** $P(\text{sum} = 7)$ and the shape over sums $2$–$12$.

$$\begin{aligned}
P(\text{sum} = 7) &= \sum_{k} P(X{=}k)P(Y{=}7{-}k) \\
&= \frac{1}{36} + \frac{1}{36} + \frac{1}{36} + \frac{1}{36} + \frac{1}{36} + \frac{1}{36} \\
&= \frac{6}{36} = \frac{1}{6} &&\text{six pairs: } (1,6), (2,5), (3,4), (4,3), (5,2), (6,1)
\end{aligned}$$

Counting pairs per total gives numerators $1, 2, 3, 4, 5, 6, 5, 4, 3, 2, 1$ over $36$ for sums $2$ to $12$ (convolution computed exactly in the model).

**Answer:** $P(7) = \frac{1}{6} \approx 0.167$, the peak; $P(2) = \frac{1}{36} \approx 0.0278$, the floor. Convolution shape is pair-counting shape.

## Worked example 5: Poisson adds its means
<!-- bite: e4a3c633-97bf-46c3-a577-96c720d4d9cc -->

**What we know:** $X$ Poisson($2$), $Y$ Poisson($3$), independent. **What we want:** $P(X + Y = 5)$, two ways.

The convolution route sums six pairs $P(X{=}k)P(Y{=}5{-}k)$ for $k = 0$ to $5$; the model computes the sum exactly from the two Poisson tables. The shortcut route: a Poisson($2$) plus Poisson($3$) is Poisson($5$), so $P(\text{sum} = 5) = e^{-5} \frac{5^5}{5!}$.

$$\begin{aligned}
P(X + Y = 5) &= e^{-5} \frac{5^5}{5!} &&\text{Poisson(5) directly}\\
&= 0.006738 \times \frac{3125}{120} \\
&= 0.006738 \times 26.041667 \\
&= 0.175467 &&\text{(computed both ways in the model)}
\end{aligned}$$

**Answer:** $0.175467$ by both routes — the model asserts the six-pair convolution sum equals the direct Poisson($5$) value to $10^{-12}$. Means add; that is the Poisson convolution gift.

## Seeing the working
<!-- bite: 28bed29e-e6b3-4844-98d7-08c495da9d81 -->

The picture for this stretch of working, beside the numbers it summarises:

![Running proportion of ones in Bernoulli draws with probability 0.3, modelled in Python with seed 99, not an R plot: the trace starts at 0.4 after 10 draws, is 0.34 after 100 draws and 0.323 after 1000 draws, and settles at 0.3028 after 20000 draws near the dashed line at 0.3](images/r-lln.svg)

## Worked example 6: reading the checkpoints like a scientist
<!-- bite: 445a6f92-3f84-4f7b-93f3-29de358640b7 -->

**What we know:** Step 4's table, seed $99$. **What we want:** the distance from $0.3$ at each checkpoint, and whether it shrinks.

$$\begin{aligned}
|0.4 - 0.3| &= 0.1 &&n = 10\\
|0.34 - 0.3| &= 0.04 &&n = 100\\
|0.323 - 0.3| &= 0.023 &&n = 1{,}000\\
|0.3028 - 0.3| &= 0.0028 &&n = 20{,}000
\end{aligned}$$

Ten times the draws ($10 \to 100$) cut the distance from $0.1$ to $0.04$; two hundred times ($100 \to 20{,}000$) cut it to $0.0028$. The wobble dies, roughly like $1/\sqrt{n}$, and every checkpoint sits on the heading-towards-$0.3$ side of the story while its exact size is this seed's property.

**Answer:** distances $0.1$, $0.04$, $0.023$, $0.0028$ — shrinking, never zero at finite $n$, exactly as the law of large numbers promises.

## The R in this lesson
<!-- bite: 533a06bb-6608-4550-bc5f-78142448e205 -->

1. **Conditioning**: subset a draw vector by a test and summarise the survivors only — the fragment shape `x[x > 0]` from [[languages/12-r/02-vectors-and-data-frames|lesson 02]], now read as "given that".
2. **Adding independent draws**: `x + y` on two independently drawn vectors pairs draw $i$ with draw $i$; summarising the result traces the convolution shape by simulation, while exact convolution (the sum over pairs) is hand arithmetic the model checks.
3. **Running means**: a cumulative sum divided by `1:length(x)` gives the running mean of a vector in one fragment-shaped line; `set.seed(k)` before the draws makes a given machine repeat its own trace.
4. **Exact probabilities carried over**: `dbinom`/`dpois`/`pnorm` fragments from [[languages/12-r/04-sampling-from-distributions|lesson 04]] supply the pair probabilities convolution adds up.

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

1. Recompute Worked examples 1–5 on paper with one number changed each time: rain prevalence $0.3 \to 0.5$ (the conditional rises), test prevalence $1\% \to 10\%$ (positives become mostly true), Bernoulli $p = 0.4 \to 0.5$ (convolution table becomes $0.25, 0.5, 0.25$), Poisson means $2 + 3 \to 1 + 1$ (sum is Poisson($2$), $P(2) = e^{-2} \cdot 2 = 0.270671$). With a machine to hand, run a tall simulation of the changed Bernoulli case and check its running proportion's endpoint neighbourhood, not its path.
2. For the seed-$99$ table: mark which checkpoints lie above $0.3$ and which below, and confirm none equals it.

**Done when** each recomputation lands on the stated value ($0.270671$ included, computed the same way), and the above/below split of the eight checkpoints matches the Step 4 table: seven above $0.3$ ($0.4$, $0.34$, $0.32$, $0.323$, $0.3038$, $0.3041$, $0.3028$) and one below ($0.28$ at $n = 50$).

## Tradeoffs, limits and extensions
<!-- bite: 246dbb25-0041-4b3e-855d-6605c5c25a2d -->

Exact conditioning and convolution give numbers to as many digits as you keep, for the cases algebra can reach; simulation reaches any rule you can code and repays exactness with wobble that only length buys down. The professional habit, used throughout this lesson, is both at once: formula for the value, simulation for the shape and the sanity check. The limits stay honest in both directions — convolution tables grow with the variables, and a simulation checkpoint is one seed's property until a theorem or a second seed backs it.

## Before moving on
<!-- bite: 2a2ccfa4-bf48-406c-8afb-074bf384a911 -->

Conditioning shrinks the world and rescales ($\frac{12}{19}$ for rain given cloud), Bayes reverses through base rates ($\frac{2}{13}$ for the rare-condition test), independent sums convolve pair by pair (dice peaking at $\frac{1}{6}$, Poissons adding their means), and $20{,}000$ seeded draws settle from $0.4$ to $0.3028$ towards the expected value $0.3$.

**Next:** [[languages/12-r/06-modelling-real-data|06 — Modelling Real Data]] — because settled averages and known distributions are rehearsals: now a line gets fitted to actual data, and the fit gets checked the same sceptical way.

## Related
<!-- bite: f40c0ec9-8f0a-4810-8ad5-c648b890b7a9 -->

- [[languages/12-r/04-sampling-from-distributions|04 — Sampling from Distributions]] — the draws this lesson conditions, adds and averages
- [[languages/12-r/06-modelling-real-data|06 — Modelling Real Data]] — fitting and checking, the scepticism applied to real data
- [[languages/index|Languages]] — the other language subjects, R among them

## About this lesson
<!-- bite: ce37e4bd-d6aa-4d21-8a3f-39b15d30c941 -->

- **Not run yet:** no R and no Rscript exist on the authoring machine (one bounded recheck: `which Rscript R` found nothing; `/usr/lib/R` and `/opt/R*` do not exist; nothing was installed or downloaded), so every R fragment above is what it should return, modelled in pure Python in `scripts/diagrams/r_course.py` — conditioning $\frac{12}{19} \approx 0.632$, Bayes $\frac{2}{13} \approx 0.154$ from the $10{,}000$-person counts, Bernoulli convolution $\frac{9}{25}, \frac{12}{25}, \frac{4}{25}$, dice numerators $1, 2, 3, 4, 5, 6, 5, 4, 3, 2, 1$ over $36$, Poisson convolution $P(5) = 0.175467$ matching Poisson($5$) — exact fractions and closed forms asserted there before drawing, not observed R behaviour. The law-of-large-numbers trace is one seeded Python run (`random.Random(99)`, Bernoulli $0.3$): $0.4$ at $n = 10$, $0.34$ at $n = 100$, $0.323$ at $n = 1{,}000$, $0.3028$ at $n = 20{,}000$ — labelled this-seed-this-machine wherever it appears, and the picture drawn from it is a modelled trace, not an R plot. A LIVE-style queue entry for this subject puts the first real R run of this lesson's fragments first among [[languages/12-r/01-installing-and-setting-up-r|lesson 01]]–[[languages/12-r/06-modelling-real-data|lesson 06]]'s risks: install R, record `Rscript --version`, run everything.
- **Level:** Beginner. Part of [[languages/12-r/index|R]]: conditioning, convolutions and the law of large numbers by simulation.
- **Sources:** planned from the GEG 222 outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide.
