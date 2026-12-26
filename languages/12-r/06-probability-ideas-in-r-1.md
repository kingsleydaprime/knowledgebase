---
id: 574068e7-50de-49da-a0b3-f093674b2389
---

# Probability Ideas in R 1: Conditioning, Bayes, Convolution and the Law of Large Numbers

**In R, conditioning, convolution and long-run averages become visible by simulation.**

## Before you start
<!-- bite: f48e9ce9-6bef-41d2-9f2c-5e3edad3cc30 -->

You should be able to draw Bernoulli, Poisson and Gaussian values and compute their exact probabilities from [[languages/12-r/04-sampling-from-distributions-1|04 — Sampling from Distributions 1: Bernoulli, Binomial and Geometric]]: $P(X = k)$ for a binomial count, $\lambda$ as a Poisson mean. Fractions up to bedtime are the only other prerequisite.

After this lesson you will be able to:

1. Condition: shrink the sample space — all the cases that could happen — down to the cases where $B$ happened, and compute $P(A \mid B)$ from a small table.
2. Reverse a conditional with Bayes' rule read off counts — including why a good test on a rare condition still mostly cries wolf.
3. Add two independent variables exactly by discrete convolution, and recognise the Bernoulli and Poisson cases.
4. Watch a seeded simulation settle: the running proportion in $20{,}000$ Bernoulli($0.3$) draws, checkpoint by checkpoint, labelled as this seed on this machine.

Nothing here was run on the authoring machine: there is no R there (one bounded recheck: `which Rscript R` found nothing; `/usr/lib/R` and `/opt/R*` do not exist; nothing was installed or downloaded), so every R line below is written-not-run — what it *should* return, with every probability, convolution and simulation trace computed in pure Python in `scripts/diagrams/r_course.py`.

## What probability ideas in R is
<!-- bite: b252608f-1db5-4b47-8461-92118e201fe0 -->

A distribution answers one question well: how likely is each value? Real questions chain distributions together. What changes once you *learn* something? What does the *sum* of two independent counts look like? What does a long average *settle to*? In R each of those is a few lines — keeping only the cases that pass a test, a convolution sum, a running mean over a tall draw vector — and simulation shows the answer before any formula does. This lesson does both, formula and simulation side by side, with every number computed in the model.

## Think of it like this
<!-- bite: ca6f2363-bc96-4bbf-b970-fef21b4cea99 -->

Think of conditioning as crossing names off a class list: "given that it is raining today" throws away every dry day and re-asks the question on what is left. Convolution is rolling two dice at once — every pair of faces makes one total, and the totals collect votes from all the pairs that make them. The law of large numbers is a long queue of coin flips: the first few flips shout, but each new flip matters less, and the running share of heads quietens down near the coin's true bias.

**Where the analogy stops working.** Crossing names off keeps the survivors' order and count visible; conditioning rescales the survivors' probabilities so they sum to $1$ again. And a queue of flips quiets down only because the flips are independent — average a rigged, repeating pattern and no amount of length settles it to the fair value.

## Where we stopped
<!-- bite: 8aaae3ba-a46a-4750-bd06-999d403a70db -->

[[languages/12-r/04-sampling-from-distributions-1|Lesson 04]] left the thread at named draw vectors: `bern`, `pois`, `gauss`, `gamma`, each filled from its distribution. This lesson picks `bern` up as a tall vector and asks the three chained questions of it: condition on part of it, add two such vectors' worth of trials, and average the whole run. Still by name — no project folder is claimed, and the simulation below is one seeded Python run, not R output.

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

## Step 2: Bayes — reading the conditional backwards, honestly
<!-- bite: 611d21f2-62d4-47ba-8b19-aaba66bece25 -->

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
2. **The route is seed property, not theorem.** Seed $99$ opened at $0.4$; another seed opens elsewhere ([[languages/12-r/04-sampling-from-distributions-1|lesson 04]]'s seed-$9$ trace even opened with a $0$). Only the settling is guaranteed, never the path.
3. **Simulation verifies shape, formula gives the number.** The trace teaches how fast wobble dies (roughly like $1/\sqrt{n}$: ten times the draws, about a third the wobble); the exact checkpoint arithmetic — $323$ ones in $1{,}000$ — is what the model asserts.

**Done when** you can separate, for any checkpoint in the Step 4 table, which part is theorem (the heading-towards-$0.3$) and which part is this-seed-this-machine.

## Before moving on
<!-- bite: 21a22928-c1d7-4693-9b0f-ee14b3c06907 -->

**Next:** [[languages/12-r/07-probability-ideas-in-r-2|07 — Probability Ideas in R 2: Worked Examples]] — the ideas are in place. Now every one of them worked in full, from the rain table to the checkpoint distances.

## Related
<!-- bite: 0d428335-191b-41a6-864c-a780ea74d816 -->

- [[languages/12-r/04-sampling-from-distributions-1|04 — Sampling from Distributions 1: Bernoulli, Binomial and Geometric]] — the draws this lesson conditions, adds and averages
- [[languages/12-r/08-modelling-real-data-1|08 — Modelling Real Data 1: Generated Data, Least Squares and Residuals]] — fitting and checking, the scepticism applied to real data
- [[languages/index|Languages]] — the other language subjects, R among them

## About this lesson
<!-- bite: 15ff9272-741f-47db-bca6-d7504aadc9e2 -->

- **Not run yet:** no R and no Rscript exist on the authoring machine (one bounded recheck: `which Rscript R` found nothing; `/usr/lib/R` and `/opt/R*` do not exist; nothing was installed or downloaded), so every R fragment above is what it should return, modelled in pure Python in `scripts/diagrams/r_course.py` — conditioning $\frac{12}{19} \approx 0.632$, Bayes $\frac{2}{13} \approx 0.154$ from the $10{,}000$-person counts, Bernoulli convolution $\frac{9}{25}, \frac{12}{25}, \frac{4}{25}$ — exact fractions asserted there, not observed R behaviour. The law-of-large-numbers trace is one seeded Python run (`random.Random(99)`, Bernoulli $0.3$): $0.4$ at $n = 10$, $0.34$ at $n = 100$, $0.323$ at $n = 1{,}000$, $0.3028$ at $n = 20{,}000$ — labelled this-seed-this-machine wherever it appears, and the picture drawn from it is a modelled trace, not an R plot. A LIVE-style queue entry for this subject puts the first real R run of this lesson's fragments first among [[languages/12-r/01-installing-and-setting-up-r|lesson 01]]–[[languages/12-r/08-modelling-real-data-1|lesson 08]]'s risks: install R, record `Rscript --version`, run everything.
- **Level:** Beginner. Part 1 of 2 on Probability Ideas in R, in [[languages/12-r/index|R]]: conditioning, Bayes, convolution and the law of large numbers by simulation.
- **Sources:** planned from the GEG 222 outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide.
