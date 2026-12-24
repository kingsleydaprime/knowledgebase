---
id: 4474a26b-e343-5081-a73a-b5dbd30ed510
kind: exam
minutes: 150
choose: 5
---

# GEG 413 Mock Exam 1: The 2025/2026 Paper

This is the 2025/2026 GEG 413 (Engineering Statistics) exam, set out as a timed paper. The questions and numbers are the paper's. We hold it only as a summary, so the wording is ours. Sit it closed book, on paper, with a calculator, in one go.

**Instructions:** answer **any 5 of the 7 questions**. Each question carries 20 marks, so the paper is out of 100 marks. Time allowed: **2½ hours**, about 30 minutes a question. Keep four significant figures in probabilities. Show your working: most of the marks are in the steps. Table values you need are given in the questions. Worked answers open after you submit; mark your working against them honestly.

## Question 1

### (a) Reworking defective parts
<!-- q: open id="ed579992" marks="8" -->

A defective part can be reworked with probability 0.6. A batch has 6 defective parts, and each one is independent of the others. Find the probability that (i) at least three can be reworked, (ii) none can, (iii) all can. (8 marks)

<details><summary>Solution</summary>

**Model (1 mark).** Six independent trials with the same chance of success: $X \sim \text{Binomial}(n = 6,\ p = 0.6)$, so $q = 1 - p = 0.4$.

**(i) At least three (4 marks).** It is shorter to take away the cases 0, 1 and 2.

| $x$ | $\binom{6}{x}\,0.6^x\,0.4^{6-x}$ | $P(X = x)$ |
| --- | --- | --- |
| 0 | $1 \times 1 \times 0.004096$ | 0.0041 |
| 1 | $6 \times 0.6 \times 0.01024$ | 0.0369 |
| 2 | $15 \times 0.36 \times 0.0256$ | 0.1382 |

$$\begin{aligned}
P(X \ge 3) &= 1 - [P(0) + P(1) + P(2)] &&\text{put the values in} \\
P(X \ge 3) &= 1 - [0.0041 + 0.0369 + 0.1382] &&\text{add inside the bracket} \\
P(X \ge 3) &= 1 - 0.1792 &&\text{subtract} \\
P(X \ge 3) &= \mathbf{0.8208}
\end{aligned}$$

**(ii) None (1 mark).** From the table, $P(X = 0) = 0.4^6 = \mathbf{0.0041}$.

**(iii) All (2 marks).**

$$\begin{aligned}
P(X = 6) &= p^6 &&\text{put the value in} \\
P(X = 6) &= 0.6^6 &&\text{work out the power} \\
P(X = 6) &= \mathbf{0.0467}
\end{aligned}$$

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/04-discrete-distributions-by-hand|Discrete Distributions by Hand]].

</details>

### (b) The life of a warning light
<!-- q: open id="d326a545" marks="12" -->

The life $X$ of a warning light, in thousands of hours, has the pdf

$$f(x) = \tfrac34\left[1 - (x - 1)^2\right], \quad 0 \le x \le 2,$$

and 0 elsewhere. Five of these lights are fitted, and they fail independently. Find the probability that (i) one light lasts beyond 1.2 thousand hours, (ii) none of the five fails before 1.2 thousand hours, (iii) at least two of the five fail before 1.2 thousand hours. (12 marks)

<details><summary>Solution</summary>

**(i) One light (6 marks).** Let $u = x - 1$. When $x = 1.2$, $u = 0.2$; when $x = 2$, $u = 1$.

$$\begin{aligned}
P(X > 1.2) &= \tfrac34\int_{0.2}^{1}(1 - u^2)\,du &&\text{integrate} \\
P(X > 1.2) &= \tfrac34\left[u - \tfrac{u^3}{3}\right]_{0.2}^{1} &&\text{put the limits in} \\
P(X > 1.2) &= \tfrac34\left[(1 - 0.33333) - (0.2 - 0.00267)\right] &&\text{work out each bracket} \\
P(X > 1.2) &= \tfrac34\left[0.66667 - 0.19733\right] &&\text{subtract} \\
P(X > 1.2) &= \tfrac34(0.46933) &&\text{multiply} \\
P(X > 1.2) &= \mathbf{0.352}
\end{aligned}$$

![The pdf of the warning light's life, a hump from 0 to 2 with its top at 1. The part to the right of 1.2 is shaded, and its area is 0.352](../../mathematics/images/geg413-m1-light.svg)

**(ii) None fails early (2 marks).** All five must last beyond 1.2, and they are independent:

$$\begin{aligned}
P(\text{none fails}) &= [P(X > 1.2)]^5 &&\text{put the value in} \\
P(\text{none fails}) &= 0.352^5 &&\text{work out the power} \\
P(\text{none fails}) &= \mathbf{0.0054}
\end{aligned}$$

**(iii) At least two fail early (4 marks).** Let $Y$ be the number that fail before 1.2. One light fails early with probability $1 - 0.352 = 0.648$, so $Y \sim \text{Binomial}(5, 0.648)$.

$$\begin{aligned}
P(Y = 1) &= 5p(1 - p)^4 &&\text{put the value in} \\
P(Y = 1) &= 5(0.648)(0.352)^4 &&\text{work out the power} \\
P(Y = 1) &= 5(0.648)(0.015352) &&\text{multiply} \\
P(Y = 1) &= 0.0497
\end{aligned}$$

$$\begin{aligned}
P(Y \ge 2) &= 1 - P(Y = 0) - P(Y = 1) &&\text{put the values in} \\
P(Y \ge 2) &= 1 - 0.0054 - 0.0497 &&\text{subtract} \\
P(Y \ge 2) &= \mathbf{0.9449}
\end{aligned}$$

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/05-continuous-distributions-by-hand|Continuous Distributions by Hand]], [[mathematics/05-probability-statistics/04-random-variables-and-distributions/04-discrete-distributions-by-hand|Discrete Distributions by Hand]].

</details>

## Question 2

### (a) Three processes compared
<!-- q: open id="b29b32ec" marks="12" -->

Four parts from each of three processes were tested for tensile strength:

| Process | Strengths |
| --- | --- |
| 1 | 2, 5, 10, 11 |
| 2 | 7, 11, 14, 16 |
| 3 | 3, 8, 9, 12 |

Use analysis of variance (ANOVA) to test, at the 5% level, whether the three mean strengths are equal. Take $F_{0.05}(2, 9) = 4.26$. (12 marks)

<details><summary>Solution</summary>

**Hypotheses (1 mark).** $H_0$: $\mu_1 = \mu_2 = \mu_3$. $H_1$: at least one mean is different.

**Means (2 marks).** Process 1: $28/4 = 7$. Process 2: $48/4 = 12$. Process 3: $32/4 = 8$. All twelve: $108/12 = 9$.

**Between the processes (2 marks).** Each process has $n = 4$ parts.

$$\begin{aligned}
SSB &= n\sum(\bar x_j - \bar x)^2 &&\text{put the values in} \\
SSB &= 4\left[(7 - 9)^2 + (12 - 9)^2 + (8 - 9)^2\right] &&\text{work out the squares} \\
SSB &= 4\left[4 + 9 + 1\right] &&\text{add} \\
SSB &= 4(14) &&\text{multiply} \\
SSB &= 56
\end{aligned}$$

**Within the processes (3 marks).** Take each value from its own process mean, then square:

| Process | Squares | Sum |
| --- | --- | --- |
| 1 | 25 + 4 + 9 + 16 | 54 |
| 2 | 25 + 1 + 4 + 16 | 46 |
| 3 | 25 + 0 + 1 + 16 | 42 |

So $SSW = 54 + 46 + 42 = 142$.

**ANOVA table (3 marks).** There are $k = 3$ processes and $N = 12$ parts. Each mean square is the sum of squares divided by its degrees of freedom (df).

| Source | Sum of squares | df | Mean square | $F$ |
| --- | --- | --- | --- | --- |
| Between | 56 | $k - 1 = 2$ | 28 | $28 / 15.78 = \mathbf{1.77}$ |
| Within | 142 | $N - k = 9$ | 15.78 | |
| Total | 198 | 11 | | |

**Decision (1 mark).** $1.77 < 4.26$, so we **do not reject** $H_0$. The data does not show a difference between the mean strengths.

![The twelve strengths plotted by process, with each process mean marked at 7, 12 and 8 and the overall mean at 9. The points inside each process are spread as widely as the means are](../../mathematics/images/geg413-m1-anova.svg)

**Revise:** [[mathematics/05-probability-statistics/05-inference-and-estimation/06-analysis-of-variance|Analysis of Variance]].

</details>

### (b) Chips in a cookie
<!-- q: open id="e39d6929" marks="8" -->

A biscuit factory's cookies have 6.0 chocolate chips each on average, and the number of chips follows a Poisson distribution. Find the probability that a cookie has (i) fewer than 5 chips, (ii) exactly 7, (iii) 5 or more, (iv) 4 or 5. (8 marks)

<details><summary>Solution</summary>

**Formula (1 mark).** $P(X = x) = \dfrac{e^{-\lambda}\lambda^x}{x!}$ with $\lambda = 6$ and $e^{-6} = 0.0024788$.

| $x$ | 0 | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- | --- |
| $P(X = x)$ | 0.0025 | 0.0149 | 0.0446 | 0.0892 | 0.1339 | 0.1606 |

**(i) Fewer than 5 (3 marks).** This means 0, 1, 2, 3 or 4:

$$\begin{aligned}
P(X < 5) &= P(0) + P(1) + P(2) + P(3) + P(4) &&\text{put the values in} \\
P(X < 5) &= 0.0025 + 0.0149 + 0.0446 + 0.0892 + 0.1339 &&\text{add} \\
P(X < 5) &= \mathbf{0.2851}
\end{aligned}$$

**(ii) Exactly 7 (2 marks).**

$$\begin{aligned}
P(X = 7) &= \frac{e^{-\lambda}\lambda^7}{7!} &&\text{put the values in} \\
P(X = 7) &= \frac{0.0024788 \times 279936}{5040} &&\text{work it out} \\
P(X = 7) &= \mathbf{0.1377}
\end{aligned}$$

**(iii) 5 or more (1 mark).** $1 - 0.2851 = \mathbf{0.7149}$.

**(iv) 4 or 5 (1 mark).** $0.1339 + 0.1606 = \mathbf{0.2945}$.

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/04-discrete-distributions-by-hand|Discrete Distributions by Hand]].

</details>

## Question 3

### (a) Who bid for the contract?
<!-- q: open id="a5e53265" marks="12" -->

Two construction companies, Base and Olive, compete for contracts. Base bids 70% of the time. If Base does not bid, Olive wins with probability 0.5. If Base bids, Olive wins with probability 0.25. (i) Find the probability that Olive wins a contract. (ii) Olive has just won one. What is the probability that Base did not bid? (12 marks)

<details><summary>Solution</summary>

**Name the events (2 marks).** Let $B$ be "Base bids" and $W$ be "Olive wins". Then $P(B) = 0.7$, $P(B') = 0.3$, $P(W \mid B) = 0.25$ and $P(W \mid B') = 0.5$.

**(i) Olive wins (5 marks).** Add the two ways it can happen (total probability):

$$\begin{aligned}
P(W) &= P(B')P(W \mid B') + P(B)P(W \mid B) &&\text{put the values in} \\
P(W) &= 0.3(0.5) + 0.7(0.25) &&\text{multiply} \\
P(W) &= 0.15 + 0.175 &&\text{add} \\
P(W) &= \mathbf{0.325}
\end{aligned}$$

**(ii) Base did not bid, given that Olive won (5 marks).** Use Bayes' theorem:

$$\begin{aligned}
P(B' \mid W) &= \frac{P(B')P(W \mid B')}{P(W)} &&\text{put the values in} \\
P(B' \mid W) &= \frac{0.15}{0.325} &&\text{divide} \\
P(B' \mid W) &= \mathbf{0.4615}
\end{aligned}$$

Before we knew the result, the chance that Base stayed out was 0.3. Olive's win raises it to about 0.46.

![A tree. Base does not bid with probability 0.3, then Olive wins with probability 0.5, giving 0.15. Base bids with probability 0.7, then Olive wins with probability 0.25, giving 0.175. The two wins add up to 0.325](../../mathematics/images/geg413-m1-bids.svg)

**Revise:** [[mathematics/05-probability-statistics/03-probability/02-probability-by-hand|Probability by Hand]].

</details>

### (b) The mean of two plants together
<!-- q: open id="6516d869" marks="8" -->

A company surveyed job satisfaction at two plants. Plant A has 120 workers with a mean score of 4.17, and Plant B has 180 workers with a mean score of 3.61. Find the mean score of all the workers together, and explain why it is not the plain average of 4.17 and 3.61. (8 marks)

<details><summary>Solution</summary>

**Combined mean (6 marks).**

$$\begin{aligned}
\bar x &= \frac{n_A\bar x_A + n_B\bar x_B}{n_A + n_B} &&\text{put the values in} \\
\bar x &= \frac{120(4.17) + 180(3.61)}{120 + 180} &&\text{multiply on top} \\
\bar x &= \frac{500.4 + 649.8}{120 + 180} &&\text{add on top and below} \\
\bar x &= \frac{1150.2}{300} &&\text{divide} \\
\bar x &= \mathbf{3.834}
\end{aligned}$$

**Why not the plain average (2 marks).** The plain average is $(4.17 + 3.61)/2 = 3.89$, which counts both plants equally. Plant B has more workers, so it must count for more, and it pulls the mean down towards 3.61.

**Revise:** [[mathematics/05-probability-statistics/02-dispersion-and-cumulative-frequency/02-frequency-tables-by-hand|Frequency Tables by Hand]].

</details>

## Question 4

### (a) Under or over seven
<!-- q: open id="0c941d54" marks="10" -->

In the game "under or over seven" you throw two fair dice and bet ₦1 on the total. A bet on "under 7" or on "over 7" wins ₦1 if it is right. A bet on "exactly 7" wins ₦4 if it is right. A wrong bet loses the ₦1. Show that all three bets have the same expected result. (10 marks)

<details><summary>Solution</summary>

**Count the totals (3 marks).** There are 36 equally likely outcomes. A total of 7 comes up in 6 of them: (1, 6), (2, 5), (3, 4), (4, 3), (5, 2), (6, 1). The other 30 split evenly, because the totals are symmetric about 7: 15 under and 15 over.

| Bet | $P(\text{win})$ | $P(\text{lose})$ | Win | Lose |
| --- | --- | --- | --- | --- |
| Under 7 | 15/36 | 21/36 | +1 | −1 |
| Exactly 7 | 6/36 | 30/36 | +4 | −1 |
| Over 7 | 15/36 | 21/36 | +1 | −1 |

**Under 7 (3 marks).**

$$\begin{aligned}
E &= \text{win} \times P(\text{win}) + \text{lose} \times P(\text{lose}) &&\text{put the values in} \\
E &= 1\left(\tfrac{15}{36}\right) + (-1)\left(\tfrac{21}{36}\right) &&\text{multiply} \\
E &= \tfrac{15}{36} - \tfrac{21}{36} &&\text{subtract} \\
E &= -\tfrac{6}{36} &&\text{simplify} \\
E &= -\tfrac16
\end{aligned}$$

**Over 7 (1 mark).** The numbers are the same as for under 7, so $E = -\tfrac16$.

**Exactly 7 (2 marks).**

$$\begin{aligned}
E &= \text{win} \times P(\text{win}) + \text{lose} \times P(\text{lose}) &&\text{put the values in} \\
E &= 4\left(\tfrac{6}{36}\right) + (-1)\left(\tfrac{30}{36}\right) &&\text{multiply} \\
E &= \tfrac{24}{36} - \tfrac{30}{36} &&\text{subtract} \\
E &= -\tfrac{6}{36} &&\text{simplify} \\
E &= -\tfrac16
\end{aligned}$$

**Conclusion (1 mark).** Every bet loses one-sixth of a naira (about 17 kobo) on average, so no bet is better than another.

**Revise:** [[operations-research/15-payoff-tables-by-hand|Payoff Tables by Hand]].

</details>

### (b) A uniform variable
<!-- q: open id="6ce9a6fa" marks="10" -->

$X$ is uniformly distributed on $[2, 10]$. Write down its pdf, then find $P(4 \le X \le 7)$, the mean and the variance. (10 marks)

<details><summary>Solution</summary>

Here $a = 2$ and $b = 10$.

**The pdf (3 marks).**

$$\begin{aligned}
f(x) &= \frac{1}{b - a} &&\text{put the values in} \\
f(x) &= \frac{1}{10 - 2} &&\text{subtract} \\
f(x) &= \mathbf{\frac18}
\end{aligned}$$

This holds for $2 \le x \le 10$; $f(x) = 0$ everywhere else.

**The probability (3 marks).** It is a rectangle, so its area is width times height:

$$\begin{aligned}
P(4 \le X \le 7) &= (7 - 4) \times \tfrac18 &&\text{subtract} \\
P(4 \le X \le 7) &= 3 \times \tfrac18 &&\text{multiply} \\
P(4 \le X \le 7) &= \mathbf{\tfrac38}
\end{aligned}$$

**The mean (2 marks).**

$$\begin{aligned}
E(X) &= \frac{a + b}{2} &&\text{put the values in} \\
E(X) &= \frac{2 + 10}{2} &&\text{work it out} \\
E(X) &= \mathbf{6}
\end{aligned}$$

**The variance (2 marks).**

$$\begin{aligned}
\operatorname{Var}(X) &= \frac{(b - a)^2}{12} &&\text{put the values in} \\
\operatorname{Var}(X) &= \frac{8^2}{12} &&\text{square, then divide} \\
\operatorname{Var}(X) &= \mathbf{5.333}
\end{aligned}$$

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/05-continuous-distributions-by-hand|Continuous Distributions by Hand]].

</details>

## Question 5

### (a) Streetlight bulbs
<!-- q: open id="e0a6dc0d" marks="10" -->

The life $X$ of a streetlight bulb, in thousands of hours, has the pdf

$$f(x) = 6\left[0.25 - (x - 2)^2\right], \quad 1.5 \le x \le 2.5,$$

and 0 elsewhere. A street has four of these bulbs, and they fail independently. Find the probability that (i) one bulb lasts at least 1800 hours, (ii) all four do, (iii) at least one of the four fails before 1800 hours. (10 marks)

<details><summary>Solution</summary>

**(i) One bulb (6 marks).** 1800 hours is $x = 1.8$. Let $u = x - 2$, so $u$ runs from $-0.2$ to $0.5$.

$$\begin{aligned}
P(X \ge 1.8) &= 6\int_{-0.2}^{0.5}(0.25 - u^2)\,du &&\text{integrate} \\
P(X \ge 1.8) &= 6\left[0.25u - \tfrac{u^3}{3}\right]_{-0.2}^{0.5} &&\text{put the limits in} \\
P(X \ge 1.8) &= 6\left[(0.125 - 0.041667) - (-0.05 + 0.002667)\right] &&\text{work out each bracket} \\
P(X \ge 1.8) &= 6\left[0.083333 + 0.047333\right] &&\text{add} \\
P(X \ge 1.8) &= 6(0.130667) &&\text{multiply} \\
P(X \ge 1.8) &= \mathbf{0.784}
\end{aligned}$$

**(ii) All four (2 marks).**

$$\begin{aligned}
P(\text{all four}) &= [P(X \ge 1.8)]^4 &&\text{put the value in} \\
P(\text{all four}) &= 0.784^4 &&\text{work out the power} \\
P(\text{all four}) &= \mathbf{0.378}
\end{aligned}$$

**(iii) At least one fails early (2 marks).** This is the opposite of "all four last":

$$\begin{aligned}
P(\text{at least one fails}) &= 1 - P(\text{all four}) &&\text{put the value in} \\
P(\text{at least one fails}) &= 1 - 0.378 &&\text{subtract} \\
P(\text{at least one fails}) &= \mathbf{0.622}
\end{aligned}$$

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/05-continuous-distributions-by-hand|Continuous Distributions by Hand]].

</details>

### (b) Summarising a frequency table
<!-- q: open id="a90231e5" marks="10" -->

| $x$ | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| $f$ | 3 | 6 | 3 | 2 | 4 | 1 | 0 | 0 | 1 |

Find the mean, the mode, the median and the standard deviation. (10 marks)

<details><summary>Solution</summary>

**The working table (3 marks).**

| $x$ | $f$ | $fx$ | $fx^2$ | Cumulative $f$ |
| --- | --- | --- | --- | --- |
| 0 | 3 | 0 | 0 | 3 |
| 1 | 6 | 6 | 6 | 9 |
| 2 | 3 | 6 | 12 | 12 |
| 3 | 2 | 6 | 18 | 14 |
| 4 | 4 | 16 | 64 | 18 |
| 5 | 1 | 5 | 25 | 19 |
| 6 | 0 | 0 | 0 | 19 |
| 7 | 0 | 0 | 0 | 19 |
| 8 | 1 | 8 | 64 | 20 |
| **Total** | **20** | **47** | **189** | |

**Mean (2 marks).**

$$\begin{aligned}
\bar x &= \frac{\sum fx}{n} &&\text{put the values in} \\
\bar x &= \frac{47}{20} &&\text{divide} \\
\bar x &= \mathbf{2.35}
\end{aligned}$$

**Mode (1 mark).** The largest frequency is 6, at $x = \mathbf{1}$.

**Median (1 mark).** With 20 values, the median is halfway between the 10th and the 11th. The cumulative column passes from 9 to 12 at $x = 2$, so both are 2 and the median is $\mathbf{2}$.

**Standard deviation (3 marks).**

$$\begin{aligned}
s &= \sqrt{\frac{\sum fx^2}{n} - \bar x^2} &&\text{put the values in} \\
s &= \sqrt{\frac{189}{20} - 2.35^2} &&\text{divide, and square} \\
s &= \sqrt{9.45 - 5.5225} &&\text{subtract} \\
s &= \sqrt{3.9275} &&\text{take the root} \\
s &= \mathbf{1.98}
\end{aligned}$$

Dividing by $n - 1 = 19$ instead gives the sample value, 2.03. Either is accepted if you say which one you used.

![Bars of the frequencies from 0 to 8, tallest at 1. The mode 1, the median 2 and the mean 2.35 are marked, and the single value at 8 stands far to the right](../../mathematics/images/geg413-m1-freq.svg)

**Revise:** [[mathematics/05-probability-statistics/02-dispersion-and-cumulative-frequency/02-frequency-tables-by-hand|Frequency Tables by Hand]].

</details>

## Question 6

A binary communication system sends a 0 or a 1 every $T$ seconds. Noise that is normal with mean 0 and variance 1 is added on the way. So the receiver sees $X \sim N(0, 1)$ when a 0 was sent ($H_0$) and $X \sim N(1, 1)$ when a 1 was sent ($H_1$).

### (a) The maximum likelihood decision
<!-- q: open id="723919be" marks="10" -->

The receiver observes $x = 0.6$. Find the likelihood ratio, state the maximum likelihood decision rule, and say which signal the receiver decides was sent. (10 marks)

<details><summary>Solution</summary>

**Likelihood ratio (5 marks).** Divide the pdf under $H_1$ by the pdf under $H_0$. The factor $1/\sqrt{2\pi}$ cancels.

$$\begin{aligned}
\Lambda(x) &= \frac{f(x \mid H_1)}{f(x \mid H_0)} &&\text{put the two normal pdfs in} \\
\Lambda(x) &= \frac{e^{-(x - 1)^2/2}}{e^{-x^2/2}} &&\text{subtract the powers} \\
\Lambda(x) &= e^{\left[x^2 - (x - 1)^2\right]/2} &&\text{open the square} \\
\Lambda(x) &= e^{\left[x^2 - x^2 + 2x - 1\right]/2} &&\text{cancel} \\
\Lambda(x) &= e^{(2x - 1)/2} &&\text{divide by 2} \\
\Lambda(x) &= \mathbf{e^{x - 1/2}}
\end{aligned}$$

**Rule (3 marks).** Decide 1 if $\Lambda(x) > 1$. That means $x - \tfrac12 > 0$, which is $x > \tfrac12$. In words: pick the signal whose mean is nearer to what you saw.

**Decision (2 marks).** $\Lambda(0.6) = e^{0.1} = 1.105 > 1$, so the receiver decides that **a 1 was sent**.

**Revise:** [[mathematics/05-probability-statistics/05-inference-and-estimation/04-hypothesis-tests-and-decisions|Hypothesis Tests and Decisions]].

</details>

### (b) The two error probabilities
<!-- q: open id="d27f73f0" marks="10" -->

A receiver decides 1 when $x > 0.5$ and 0 otherwise. Find the probabilities of a Type I error and of a Type II error. Take $\Phi(0.5) = 0.6915$. (10 marks)

<details><summary>Solution</summary>

**Type I error (5 marks).** We decide 1 when a 0 was sent, so $X \sim N(0, 1)$:

$$\begin{aligned}
P_I &= P(X > 0.5 \mid H_0) &&\text{standardise} \\
P_I &= P\left(Z > \frac{0.5 - 0}{1}\right) &&\text{use the normal table} \\
P_I &= 1 - \Phi(0.5) &&\text{put the value in} \\
P_I &= 1 - 0.6915 &&\text{subtract} \\
P_I &= \mathbf{0.3085}
\end{aligned}$$

**Type II error (5 marks).** We decide 0 when a 1 was sent, so $X \sim N(1, 1)$:

$$\begin{aligned}
P_{II} &= P(X \le 0.5 \mid H_1) &&\text{standardise} \\
P_{II} &= P\left(Z \le \frac{0.5 - 1}{1}\right) &&\text{subtract} \\
P_{II} &= \Phi(-0.5) &&\text{use symmetry} \\
P_{II} &= 1 - \Phi(0.5) &&\text{put the value in} \\
P_{II} &= \mathbf{0.3085}
\end{aligned}$$

The two are equal because the cut-off 0.5 is halfway between the two means.

![Two normal curves with means 0 and 1, and a cut-off line at 0.5. The tail of the first curve to the right of the line is the Type I error, and the tail of the second to the left is the Type II error. Both are 0.3085](../../mathematics/images/geg413-m1-signals.svg)

**Revise:** [[mathematics/05-probability-statistics/05-inference-and-estimation/04-hypothesis-tests-and-decisions|Hypothesis Tests and Decisions]].

</details>

## Question 7

### (a) Maximum likelihood for the normal
<!-- q: open id="3ab4977e" marks="12" -->

$X_1, \dots, X_n$ is a random sample from a normal distribution with unknown mean $\mu$ and unknown variance $\sigma^2$. Find the maximum likelihood estimators of $\mu$ and $\sigma^2$. (12 marks)

<details><summary>Solution</summary>

**Likelihood (2 marks).** The sample is independent, so multiply the pdfs:

$$L = (2\pi\sigma^2)^{-n/2}\exp\left[-\frac{1}{2\sigma^2}\sum(x_i - \mu)^2\right]$$

**Take logs (2 marks).** The log is largest where $L$ is largest, and it is easier to differentiate:

$$\ln L = -\frac n2\ln(2\pi) - \frac n2\ln\sigma^2 - \frac{1}{2\sigma^2}\sum(x_i - \mu)^2$$

**The mean (4 marks).** Differentiate with respect to $\mu$ and set the result to 0:

$$\begin{aligned}
\frac{1}{\sigma^2}\sum(x_i - \mu) &= 0 &&\text{multiply both sides by the variance} \\
\sum(x_i - \mu) &= 0 &&\text{split the sum} \\
\sum x_i - n\mu &= 0 &&\text{add the second term to both sides} \\
\sum x_i &= n\mu &&\text{divide both sides by n} \\
\frac{\sum x_i}{n} &= \mu
\end{aligned}$$

So $\hat\mu = \mathbf{\bar X}$.

**The variance (4 marks).** Write $v = \sigma^2$, differentiate with respect to $v$ and set the result to 0:

$$\begin{aligned}
-\frac{n}{2v} + \frac{1}{2v^2}\sum(x_i - \mu)^2 &= 0 &&\text{multiply both sides by 2v squared} \\
-nv + \sum(x_i - \mu)^2 &= 0 &&\text{add nv to both sides} \\
\sum(x_i - \mu)^2 &= nv &&\text{divide both sides by n} \\
\frac1n\sum(x_i - \mu)^2 &= v
\end{aligned}$$

Put $\hat\mu = \bar X$ in place of $\mu$: $\hat\sigma^2 = \mathbf{\dfrac1n\sum(X_i - \bar X)^2}$. It divides by $n$, not $n - 1$, so it is slightly too small on average (biased).

**Revise:** [[mathematics/05-probability-statistics/05-inference-and-estimation/03-estimation-mle-and-bayes|Estimation: Maximum Likelihood and Bayes]].

</details>

### (b) A Bayes estimator
<!-- q: open id="2ba64037" marks="8" -->

$X_1, \dots, X_n$ are independent and exponential with rate $\lambda$. The prior for $\lambda$ is exponential with parameter $\alpha$: $f(\lambda) = \alpha e^{-\alpha\lambda}$ for $\lambda > 0$. Find the Bayes estimator of $\lambda$ (the mean of the posterior). (8 marks)

<details><summary>Solution</summary>

**Likelihood (2 marks).** $L(\lambda) = \lambda^n e^{-\lambda\sum x_i}$.

**Posterior (3 marks).** The posterior is proportional to the likelihood times the prior. We drop constants such as $\alpha$:

$$\begin{aligned}
f(\lambda \mid x) &\propto \lambda^n e^{-\lambda\sum x_i} \times e^{-\alpha\lambda} &&\text{add the powers of e} \\
f(\lambda \mid x) &\propto \lambda^n e^{-\lambda(\alpha + \sum x_i)}
\end{aligned}$$

**Recognise it (1 mark).** A gamma pdf with shape $a$ and rate $b$ is proportional to $\lambda^{a-1}e^{-b\lambda}$. So here $a = n + 1$ and $b = \alpha + \sum x_i$.

**Its mean (2 marks).** The mean of a gamma is $a/b$:

$$\lambda_B = \mathbf{\frac{n + 1}{\alpha + \sum X_i}}$$

**Revise:** [[mathematics/05-probability-statistics/05-inference-and-estimation/03-estimation-mle-and-bayes|Estimation: Maximum Likelihood and Bayes]], [[mathematics/05-probability-statistics/04-random-variables-and-distributions/08-the-gamma-distribution|The Gamma Distribution]].

</details>

## About this mock exam

These are the seven questions of the 2025/2026 paper, with its numbers, its "any five" rule and its 2½ hours. The exact wording is ours. The marks are ours too, at 20 a question, because our copy shows none. In Question 5(b) and Question 6 the split into parts is ours. Every number is checked in `scripts/diagrams/geg413_mocks.py`, which also draws the pictures.
