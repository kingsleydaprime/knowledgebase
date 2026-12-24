---
id: b3ae877f-f636-597c-ac02-db4838c1de18
kind: exam
minutes: 150
choose: 4
---

# GEG 413 Mock Exam 2: The 2024/2025 Paper

This is the 2024/2025 GEG 413 (Engineering Statistics) exam, set out as a timed paper. The questions and numbers are the paper's. We hold it only as a summary, so the wording is ours. Take it after Mock 1. Sit it closed book, on paper, with a calculator, in one go.

**Instructions:** answer **Question 1 and any other three**, four questions in all. Each question carries 20 marks, so the paper is out of 80 marks. Time allowed: **2½ hours**, about 37 minutes a question. The app counts your best four questions, so make sure Question 1 is one of them. Keep four significant figures in probabilities. Worked answers open after you submit; mark your working against them honestly.

## Question 1

### (a) One ball in each hand
<!-- q: open id="327e051c" marks="4" -->

A bag holds 15 balls: 10 blue and 5 red. You draw one ball with your left hand and one with your right, without putting any back. (i) What is the random phenomenon? (ii) Write the sample space, with the probability of each outcome. (iii) Write the event "the ball in my left hand is red" as a subset of the sample space, and find its probability. (4 marks)

<details><summary>Solution</summary>

**(i) (1 mark).** The random phenomenon is the pair of colours drawn, left hand first. We can't tell it in advance.

**(ii) (2 marks).** $S = \{BB, BR, RB, RR\}$. The second ball comes from the 14 that are left:

| Outcome | Working | Probability |
| --- | --- | --- |
| $BB$ | $\tfrac{10}{15} \times \tfrac{9}{14}$ | 3/7 |
| $BR$ | $\tfrac{10}{15} \times \tfrac{5}{14}$ | 5/21 |
| $RB$ | $\tfrac{5}{15} \times \tfrac{10}{14}$ | 5/21 |
| $RR$ | $\tfrac{5}{15} \times \tfrac{4}{14}$ | 2/21 |

They add up to $\tfrac{9 + 5 + 5 + 2}{21} = 1$.

**(iii) (1 mark).** The event is $\{RB, RR\}$, with probability $\tfrac{5}{21} + \tfrac{2}{21} = \mathbf{\tfrac13}$.

**Revise:** [[mathematics/05-probability-statistics/03-probability/02-probability-by-hand|Probability by Hand]].

</details>

### (b) A binomial sum
<!-- q: open id="676c81ab" marks="4" -->

$X$ is binomial with parameters $n$ and $p$. Evaluate $\sum_{x=0}^{n} x^2p(x)$. (4 marks)

<details><summary>Solution</summary>

The sum is $E(X^2)$. Use the variance of a binomial, $\operatorname{Var}(X) = np(1 - p)$, and its mean, $E(X) = np$.

**Set up (2 marks).** Start from the variance formula and make $E(X^2)$ the subject:

$$\begin{aligned}
\operatorname{Var}(X) &= E(X^2) - [E(X)]^2 &&\text{add the squared mean to both sides} \\
\operatorname{Var}(X) + [E(X)]^2 &= E(X^2)
\end{aligned}$$

**Put the values in (2 marks).**

$$\begin{aligned}
E(X^2) &= \operatorname{Var}(X) + [E(X)]^2 &&\text{put the binomial values in} \\
E(X^2) &= \mathbf{np(1 - p) + (np)^2}
\end{aligned}$$

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/03-moment-generating-functions|Moment-Generating Functions]], [[mathematics/05-probability-statistics/04-random-variables-and-distributions/04-discrete-distributions-by-hand|Discrete Distributions by Hand]].

</details>

### (c) The normal curve has area 1
<!-- q: open id="79f3b04c" marks="5" -->

Show that the normal pdf integrates to 1. (5 marks)

<details><summary>Solution</summary>

**Standardise (1 mark).** With $z = (x - \mu)/\sigma$, the integral becomes $\dfrac{1}{\sqrt{2\pi}}\displaystyle\int_{-\infty}^{\infty}e^{-z^2/2}\,dz$. So we must show that $I = \int_{-\infty}^{\infty}e^{-z^2/2}\,dz$ equals $\sqrt{2\pi}$.

**Square it (1 mark).** $I$ has no simple antiderivative, but $I^2$ is a double integral over the whole plane:

$$I^2 = \int_{-\infty}^{\infty}\int_{-\infty}^{\infty}e^{-(z^2 + w^2)/2}\,dz\,dw$$

**Change to polar coordinates (2 marks).** Here $z^2 + w^2 = r^2$ and $dz\,dw = r\,dr\,d\theta$:

$$\begin{aligned}
I^2 &= \int_0^{2\pi}\int_0^{\infty}e^{-r^2/2}\,r\,dr\,d\theta &&\text{integrate over r} \\
I^2 &= \int_0^{2\pi}\left[-e^{-r^2/2}\right]_0^{\infty}d\theta &&\text{put the limits in} \\
I^2 &= \int_0^{2\pi}1\,d\theta &&\text{integrate over the angle} \\
I^2 &= 2\pi
\end{aligned}$$

**Finish (1 mark).** $I$ is positive, so $I = \sqrt{2\pi}$, and $\dfrac{1}{\sqrt{2\pi}} \times \sqrt{2\pi} = \mathbf{1}$.

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/05-continuous-distributions-by-hand|Continuous Distributions by Hand]].

</details>

### (d) Is the claim about spending believable?
<!-- q: open id="3e6e59cf" marks="7" -->

A report claims that police spend ₦500 on average at a checkpoint stop, with a standard deviation of ₦75. A random sample of 40 stops has a mean of ₦465. (i) What does the central limit theorem say about the sample mean? (ii) Give its mean and standard error. (iii) Find $P(\bar X < 465)$ if the claim is true, and say what it means. Take $\Phi(2.95) = 0.9984$. (7 marks)

<details><summary>Solution</summary>

**(i) (2 marks).** For a large sample, the sample mean is close to normal, whatever the shape of the population. A sample of 40 is large enough here.

**(ii) (2 marks).** The mean of $\bar X$ is ₦500. Its standard error (SE) is:

$$\begin{aligned}
SE &= \frac{\sigma}{\sqrt n} &&\text{put the values in} \\
SE &= \frac{75}{\sqrt{40}} &&\text{work it out} \\
SE &= \mathbf{11.86}
\end{aligned}$$

**(iii) (3 marks).**

$$\begin{aligned}
z &= \frac{\bar x - \mu}{SE} &&\text{put the values in} \\
z &= \frac{465 - 500}{11.86} &&\text{subtract} \\
z &= \frac{-35}{11.86} &&\text{divide} \\
z &= -2.95
\end{aligned}$$

$$\begin{aligned}
P(\bar X < 465) &= \Phi(-2.95) &&\text{use symmetry} \\
P(\bar X < 465) &= 1 - \Phi(2.95) &&\text{put the value in} \\
P(\bar X < 465) &= 1 - 0.9984 &&\text{subtract} \\
P(\bar X < 465) &= \mathbf{0.0016}
\end{aligned}$$

If the claim were true, a sample mean this low would come up only about 16 times in 10,000. So the claim is doubtful: the true mean is probably below ₦500.

![The normal curve of the sample mean, centred at 500 naira with standard error 11.86. The sample's 465 naira is 2.95 standard errors to the left, with only 0.0016 of the area beyond it](../../mathematics/images/geg413-m2-clt.svg)

**Revise:** [[mathematics/05-probability-statistics/05-inference-and-estimation/02-sampling-distributions-by-hand|Sampling Distributions by Hand]].

</details>

## Question 2

### (a) How big can the box be?
<!-- q: open id="710b4386" marks="12" -->

A machine makes 1% defective items, independently. The items are packed in boxes of $n$. Find the largest $n$ for which the probability of two or more defectives in a box is at most 0.5. Then find the mean and standard deviation of the number of defectives in that box. (12 marks)

<details><summary>Solution</summary>

**Set up (3 marks).** $X \sim \text{Binomial}(n, 0.01)$, and "two or more" is the opposite of "none or one":

$$P(X \ge 2) = 1 - 0.99^n - n(0.01)(0.99)^{n-1} \le 0.5$$

**A first guess with the Poisson (3 marks).** With $m = 0.01n$, we need $e^{-m}(1 + m) = 0.5$. Try values: $m = 1.6$ gives 0.5249, and $m = 1.7$ gives 0.4932. The answer is near $m = 1.68$, so $n$ is near 168.

**Check around the guess (3 marks).**

| $n$ | $0.99^n$ | $n(0.01)(0.99)^{n-1}$ | $P(X \ge 2)$ |
| --- | --- | --- | --- |
| 167 | 0.1867 | 0.3149 | **0.4984** |
| 168 | 0.1848 | 0.3136 | 0.5016 |

The probability first passes 0.5 at 168, so the largest box is $n = \mathbf{167}$.

**Mean (1 mark).** $np = 167 \times 0.01 = \mathbf{1.67}$ defectives.

**Standard deviation (2 marks).**

$$\begin{aligned}
\sigma &= \sqrt{np(1 - p)} &&\text{put the values in} \\
\sigma &= \sqrt{167(0.01)(0.99)} &&\text{multiply} \\
\sigma &= \sqrt{1.6533} &&\text{take the root} \\
\sigma &= \mathbf{1.29}
\end{aligned}$$

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/04-discrete-distributions-by-hand|Discrete Distributions by Hand]].

</details>

### (b) Did the radio campaign work?
<!-- q: open id="2225278c" marks="8" -->

A dealer sells 3.5 cars a month on average. In the month after a radio campaign, the dealer sold 7. Is this significant evidence, at the 5% level, that the campaign raised sales? Take the monthly sales as Poisson. (8 marks)

<details><summary>Solution</summary>

**Hypotheses (2 marks).** $H_0$: $\lambda = 3.5$ (no change). $H_1$: $\lambda > 3.5$ (sales went up).

**The chance of 7 or more if nothing changed (4 marks).** Here $e^{-3.5} = 0.030197$.

| $x$ | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| $P(X = x)$ | 0.0302 | 0.1057 | 0.1850 | 0.2158 | 0.1888 | 0.1322 | 0.0771 |

$$\begin{aligned}
P(X \ge 7) &= 1 - [P(0) + \dots + P(6)] &&\text{put the total in} \\
P(X \ge 7) &= 1 - 0.9347 &&\text{subtract} \\
P(X \ge 7) &= \mathbf{0.0653}
\end{aligned}$$

**Decision (2 marks).** $0.0653 > 0.05$, so the result is **not significant** at 5%. Selling 7 cars is unusual, but it happens by luck in about 1 month in 15.

**Revise:** [[mathematics/05-probability-statistics/05-inference-and-estimation/04-hypothesis-tests-and-decisions|Hypothesis Tests and Decisions]], [[mathematics/05-probability-statistics/04-random-variables-and-distributions/04-discrete-distributions-by-hand|Discrete Distributions by Hand]].

</details>

## Question 3

In duplicate bridge, your partner has bid 2 spades, and you must choose to bid 2, 3 or 4 spades. The hand makes four spades with probability 0.4, exactly three with probability 0.4, and only two with probability 0.2. The scores are:

| Bid | Only 2 made (0.2) | 3 made (0.4) | 4 made (0.4) |
| --- | --- | --- | --- |
| 2 spades | 110 | 140 | 170 |
| 3 spades, not vulnerable | −50 | 140 | 170 |
| 4 spades, not vulnerable | −100 | −50 | 420 |
| 3 spades, vulnerable | −100 | 140 | 170 |
| 4 spades, vulnerable | −200 | −100 | 620 |

A bid of 2 spades scores the same whether you are vulnerable or not.

### (a) The best bid when not vulnerable
<!-- q: open id="d84b4ebe" marks="6" -->

You are not vulnerable. Find the expected score of each bid, and choose the best one. (6 marks)

<details><summary>Solution</summary>

The expected score, or expected monetary value (EMV), is $\text{EMV} = \sum p_jx_j$. **Bid 2 (2 marks), bid 3 (1 mark) and bid 4 (2 marks):**

$$\begin{aligned}
\text{EMV}(2) &= \sum p_jx_j &&\text{put the values in} \\
\text{EMV}(2) &= 0.2(110) + 0.4(140) + 0.4(170) &&\text{multiply} \\
\text{EMV}(2) &= 22 + 56 + 68 &&\text{add} \\
\text{EMV}(2) &= \mathbf{146}
\end{aligned}$$

$$\begin{aligned}
\text{EMV}(3) &= \sum p_jx_j &&\text{put the values in} \\
\text{EMV}(3) &= 0.2(-50) + 0.4(140) + 0.4(170) &&\text{multiply} \\
\text{EMV}(3) &= -10 + 56 + 68 &&\text{add} \\
\text{EMV}(3) &= \mathbf{114}
\end{aligned}$$

$$\begin{aligned}
\text{EMV}(4) &= \sum p_jx_j &&\text{put the values in} \\
\text{EMV}(4) &= 0.2(-100) + 0.4(-50) + 0.4(420) &&\text{multiply} \\
\text{EMV}(4) &= -20 - 20 + 168 &&\text{add} \\
\text{EMV}(4) &= \mathbf{128}
\end{aligned}$$

**Choice (1 mark).** Bid **2 spades**: 146 is the largest.

**Revise:** [[operations-research/15-payoff-tables-by-hand|Payoff Tables by Hand]].

</details>

### (b) The best bid when vulnerable
<!-- q: open id="cb636ded" marks="6" -->

You are vulnerable. Find the expected score of each bid, and choose the best one. (6 marks)

<details><summary>Solution</summary>

**Bid 2 (1 mark).** Its scores don't change: $0.2(110) + 0.4(140) + 0.4(170) = \mathbf{146}$.

**Bid 3 (2 marks).**

$$\begin{aligned}
\text{EMV}(3) &= \sum p_jx_j &&\text{put the values in} \\
\text{EMV}(3) &= 0.2(-100) + 0.4(140) + 0.4(170) &&\text{multiply} \\
\text{EMV}(3) &= -20 + 56 + 68 &&\text{add} \\
\text{EMV}(3) &= \mathbf{104}
\end{aligned}$$

**Bid 4 (2 marks).**

$$\begin{aligned}
\text{EMV}(4) &= \sum p_jx_j &&\text{put the values in} \\
\text{EMV}(4) &= 0.2(-200) + 0.4(-100) + 0.4(620) &&\text{multiply} \\
\text{EMV}(4) &= -40 - 40 + 248 &&\text{add} \\
\text{EMV}(4) &= \mathbf{168}
\end{aligned}$$

**Choice (1 mark).** Bid **4 spades**. The bigger bonus for making four is worth more than the bigger penalties cost.

![Bars of the expected score of each bid. Not vulnerable: 146, 114 and 128, so bid 2 is best. Vulnerable: 146, 104 and 168, so bid 4 is best](../../mathematics/images/geg413-m2-bridge.svg)

**Revise:** [[operations-research/15-payoff-tables-by-hand|Payoff Tables by Hand]].

</details>

### (c) The variation in the score
<!-- q: open id="5aa480fe" marks="8" -->

You are vulnerable and bid 4 spades. Find the standard deviation of your score, and say what it tells you about this bid. (8 marks)

<details><summary>Solution</summary>

**Mean of the squares (3 marks).**

$$\begin{aligned}
E(X^2) &= \sum p_jx_j^2 &&\text{put the values in} \\
E(X^2) &= 0.2(-200)^2 + 0.4(-100)^2 + 0.4(620)^2 &&\text{square} \\
E(X^2) &= 0.2(40000) + 0.4(10000) + 0.4(384400) &&\text{multiply} \\
E(X^2) &= 8000 + 4000 + 153760 &&\text{add} \\
E(X^2) &= 165760
\end{aligned}$$

**Variance and standard deviation (3 marks).** The mean score is 168.

$$\begin{aligned}
\operatorname{Var}(X) &= E(X^2) - [E(X)]^2 &&\text{put the values in} \\
\operatorname{Var}(X) &= 165760 - 168^2 &&\text{square} \\
\operatorname{Var}(X) &= 165760 - 28224 &&\text{subtract} \\
\operatorname{Var}(X) &= 137536
\end{aligned}$$

$$\begin{aligned}
\sigma &= \sqrt{\operatorname{Var}(X)} &&\text{put the value in} \\
\sigma &= \sqrt{137536} &&\text{take the root} \\
\sigma &= \mathbf{370.9}
\end{aligned}$$

**Meaning (2 marks).** The spread is more than twice the mean, so this bid is a gamble: it scores below zero 60% of the time. For comparison, bidding 2 spades has a standard deviation of only 22.4. Over many hands bid 4 wins, but on one hand it can go badly.

If you chose another bid, the method is the same: bid 2 gives 22.4.

**Revise:** [[operations-research/15-payoff-tables-by-hand|Payoff Tables by Hand]].

</details>

## Question 4

### (a) Five conditional probabilities
<!-- q: open id="4e3b17b1" marks="12" -->

$P(A) = 0.5$, $P(B) = 0.3$ and $P(A \cap B) = 0.1$. Find (i) $P(A \mid B)$, (ii) $P(B \mid A)$, (iii) $P(A \mid A \cup B)$, (iv) $P(A \mid A \cap B)$, (v) $P(A \cap B \mid A \cup B)$. (12 marks)

<details><summary>Solution</summary>

**The union first (2 marks).**

$$\begin{aligned}
P(A \cup B) &= P(A) + P(B) - P(A \cap B) &&\text{put the values in} \\
P(A \cup B) &= 0.5 + 0.3 - 0.1 &&\text{work it out} \\
P(A \cup B) &= 0.7
\end{aligned}$$

Every part uses $P(C \mid D) = \dfrac{P(C \cap D)}{P(D)}$, and each is worth 2 marks.

**(i) (2 marks).** $P(A \mid B) = \dfrac{P(A \cap B)}{P(B)} = \dfrac{0.1}{0.3} = \mathbf{\tfrac13}$.

**(ii) (2 marks).** $P(B \mid A) = \dfrac{P(A \cap B)}{P(A)} = \dfrac{0.1}{0.5} = \mathbf{0.2}$.

**(iii) (2 marks).** All of $A$ is inside $A \cup B$, so the top is just $P(A)$: $\dfrac{0.5}{0.7} = \mathbf{\tfrac57}$.

**(iv) (2 marks).** If $A \cap B$ happened, then $A$ certainly did: $\dfrac{0.1}{0.1} = \mathbf{1}$.

**(v) (2 marks).** All of $A \cap B$ is inside $A \cup B$: $\dfrac{0.1}{0.7} = \mathbf{\tfrac17}$.

![Two overlapping circles. A alone holds 0.4, the overlap holds 0.1, B alone holds 0.2, and 0.3 lies outside both, so the union is 0.7](../../mathematics/images/geg413-m2-venn.svg)

**Revise:** [[mathematics/05-probability-statistics/03-probability/02-probability-by-hand|Probability by Hand]].

</details>

### (b) Did you know, or did you guess?
<!-- q: open id="a00e069e" marks="8" -->

A multiple-choice question has five options. You know the answer with probability 0.75; otherwise you guess at random. You got it right. What is the probability that you knew the answer? (8 marks)

<details><summary>Solution</summary>

**Events (1 mark).** $K$: you knew it, $P(K) = 0.75$. $C$: you were correct. $P(C \mid K) = 1$ and $P(C \mid K') = \tfrac15 = 0.2$.

**Total probability (4 marks).**

$$\begin{aligned}
P(C) &= P(K)P(C \mid K) + P(K')P(C \mid K') &&\text{put the values in} \\
P(C) &= 0.75(1) + 0.25(0.2) &&\text{multiply} \\
P(C) &= 0.75 + 0.05 &&\text{add} \\
P(C) &= 0.8
\end{aligned}$$

**Bayes' theorem (3 marks).**

$$\begin{aligned}
P(K \mid C) &= \frac{P(K)P(C \mid K)}{P(C)} &&\text{put the values in} \\
P(K \mid C) &= \frac{0.75}{0.8} &&\text{divide} \\
P(K \mid C) &= \mathbf{0.9375}
\end{aligned}$$

**Revise:** [[mathematics/05-probability-statistics/03-probability/02-probability-by-hand|Probability by Hand]].

</details>

## Question 5

### (a) A normal variable that is positive
<!-- q: open id="c3df336d" marks="8" -->

$X$ is normal with mean 0 and variance $\sigma^2$. Find $E(X \mid X > 0)$ and $\operatorname{Var}(X \mid X > 0)$. (8 marks)

<details><summary>Solution</summary>

**The conditional pdf (2 marks).** $P(X > 0) = \tfrac12$, so we divide the pdf by $\tfrac12$, which doubles it:

$$f(x \mid X > 0) = \frac{2}{\sigma\sqrt{2\pi}}e^{-x^2/(2\sigma^2)}, \quad x > 0$$

**The mean (3 marks).**

$$\begin{aligned}
E(X \mid X > 0) &= \frac{2}{\sigma\sqrt{2\pi}}\int_0^{\infty}x\,e^{-x^2/(2\sigma^2)}\,dx &&\text{integrate} \\
E(X \mid X > 0) &= \frac{2}{\sigma\sqrt{2\pi}}\left[-\sigma^2e^{-x^2/(2\sigma^2)}\right]_0^{\infty} &&\text{put the limits in} \\
E(X \mid X > 0) &= \frac{2}{\sigma\sqrt{2\pi}} \times \sigma^2 &&\text{simplify} \\
E(X \mid X > 0) &= \mathbf{\sigma\sqrt{\frac2\pi}}
\end{aligned}$$

**The variance (3 marks).** $x^2$ is the same on both sides of 0, so $E(X^2 \mid X > 0) = E(X^2) = \sigma^2$.

$$\begin{aligned}
\operatorname{Var}(X \mid X > 0) &= E(X^2 \mid X > 0) - [E(X \mid X > 0)]^2 &&\text{put the values in} \\
\operatorname{Var}(X \mid X > 0) &= \sigma^2 - \frac{2\sigma^2}{\pi} &&\text{take out the common factor} \\
\operatorname{Var}(X \mid X > 0) &= \mathbf{\sigma^2\left(1 - \frac2\pi\right)}
\end{aligned}$$

![The pdf of a standard normal and, above it for positive x, the pdf given that x is positive, which is twice as high. Its mean is at 0.798](../../mathematics/images/geg413-m2-half.svg)

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/09-covariance-and-correlation|Covariance and Correlation]].

</details>

### (b) The pdf of a product
<!-- q: open id="98abb95d" marks="6" -->

$X$ and $Y$ have the joint pdf $f_{XY}(x, y)$. Find the pdf of $Z = XY$. (6 marks)

<details><summary>Solution</summary>

**Fix $X = x$ (2 marks).** Then $Z = xY$ is just $Y$ multiplied by a number, and $y = z/x$.

**Stretching factor (2 marks).** $\left|\dfrac{dy}{dz}\right| = \dfrac{1}{|x|}$. The bars are needed because $x$ can be negative and a pdf cannot.

**Add up over every $x$ (2 marks).**

$$f_Z(z) = \mathbf{\int_{-\infty}^{\infty}f_{XY}\left(x, \frac zx\right)\frac{1}{|x|}\,dx}$$

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/10-functions-of-random-variables|Functions of Random Variables]].

</details>

### (c) From $x$ and $y$ to polar coordinates
<!-- q: open id="b4a07327" marks="6" -->

$R = \sqrt{X^2 + Y^2}$ and $\Theta = \tan^{-1}(Y/X)$. Find the joint pdf $f_{R\Theta}(r, \theta)$ in terms of $f_{XY}$. (6 marks)

<details><summary>Solution</summary>

**Turn it round (2 marks).** $x = r\cos\theta$ and $y = r\sin\theta$, with $r \ge 0$ and $0 \le \theta < 2\pi$. The angle is measured in the correct quadrant, so each point has one $(r, \theta)$.

**The Jacobian (3 marks).**

$$\begin{aligned}
J &= \begin{vmatrix} \partial x/\partial r & \partial x/\partial\theta \\ \partial y/\partial r & \partial y/\partial\theta \end{vmatrix} &&\text{differentiate} \\
J &= \begin{vmatrix} \cos\theta & -r\sin\theta \\ \sin\theta & r\cos\theta \end{vmatrix} &&\text{multiply across} \\
J &= r\cos^2\theta + r\sin^2\theta &&\text{cos squared plus sin squared is 1} \\
J &= r
\end{aligned}$$

**The pdf (1 mark).** $f_{R\Theta}(r, \theta) = \mathbf{r\,f_{XY}(r\cos\theta,\ r\sin\theta)}$.

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/10-functions-of-random-variables|Functions of Random Variables]].

</details>

## Question 6

### (a) Two defective tools
<!-- q: open id="b784aa96" marks="6" -->

A process makes 10% defective tools. Find the probability that a sample of 10 has exactly 2 defectives, using (i) the binomial distribution, (ii) the Poisson approximation. (6 marks)

<details><summary>Solution</summary>

**(i) Binomial (3 marks).**

$$\begin{aligned}
P(X = 2) &= \binom{10}{2}p^2(1 - p)^8 &&\text{put the values in} \\
P(X = 2) &= 45(0.1)^2(0.9)^8 &&\text{work out the powers} \\
P(X = 2) &= 45(0.01)(0.43047) &&\text{multiply} \\
P(X = 2) &= \mathbf{0.1937}
\end{aligned}$$

**(ii) Poisson (3 marks).** $\lambda = np = 10 \times 0.1 = 1$.

$$\begin{aligned}
P(X = 2) &= \frac{e^{-\lambda}\lambda^2}{2!} &&\text{put the values in} \\
P(X = 2) &= \frac{e^{-1}(1)^2}{2} &&\text{work it out} \\
P(X = 2) &= \mathbf{0.1839}
\end{aligned}$$

The two are close but not equal. The Poisson does better when $n$ is large and $p$ is small.

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/04-discrete-distributions-by-hand|Discrete Distributions by Hand]].

</details>

### (b) Injuries at a plant
<!-- q: open id="3c1cd4a7" marks="4" -->

Injuries at a plant follow a Poisson distribution with a mean of 2.5 a month. Find the probability that a month has (i) no injuries, (ii) at least one. (4 marks)

<details><summary>Solution</summary>

**(i) (2 marks).**

$$\begin{aligned}
P(X = 0) &= e^{-\lambda} &&\text{put the value in} \\
P(X = 0) &= e^{-2.5} &&\text{work it out} \\
P(X = 0) &= \mathbf{0.0821}
\end{aligned}$$

**(ii) (2 marks).** $1 - 0.0821 = \mathbf{0.9179}$.

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/04-discrete-distributions-by-hand|Discrete Distributions by Hand]].

</details>

### (c) Two investment funds
<!-- q: open id="bcd37d8e" marks="10" -->

The return on ₦1,000 in each of two funds depends on the economy:

| Economy | Probability | Dow Jones fund $D$ | Weak-Economy fund $W$ |
| --- | --- | --- | --- |
| Recession | 0.2 | −300 | 200 |
| Stable | 0.5 | 100 | 50 |
| Expanding | 0.3 | 250 | −100 |

Find the covariance of the two returns, and say what its sign means for an investor. (10 marks)

<details><summary>Solution</summary>

**The means (4 marks).**

$$\begin{aligned}
E(D) &= \sum p\,d &&\text{put the values in} \\
E(D) &= 0.2(-300) + 0.5(100) + 0.3(250) &&\text{multiply} \\
E(D) &= -60 + 50 + 75 &&\text{add} \\
E(D) &= 65
\end{aligned}$$

$$\begin{aligned}
E(W) &= \sum p\,w &&\text{put the values in} \\
E(W) &= 0.2(200) + 0.5(50) + 0.3(-100) &&\text{multiply} \\
E(W) &= 40 + 25 - 30 &&\text{add} \\
E(W) &= 35
\end{aligned}$$

**The mean of the products (3 marks).** The products are $-60000$, $5000$ and $-25000$.

$$\begin{aligned}
E(DW) &= \sum p\,dw &&\text{put the values in} \\
E(DW) &= 0.2(-60000) + 0.5(5000) + 0.3(-25000) &&\text{multiply} \\
E(DW) &= -12000 + 2500 - 7500 &&\text{add} \\
E(DW) &= -17000
\end{aligned}$$

**The covariance (2 marks).**

$$\begin{aligned}
\operatorname{Cov}(D, W) &= E(DW) - E(D)E(W) &&\text{put the values in} \\
\operatorname{Cov}(D, W) &= -17000 - 65(35) &&\text{multiply} \\
\operatorname{Cov}(D, W) &= -17000 - 2275 &&\text{subtract} \\
\operatorname{Cov}(D, W) &= \mathbf{-19275}
\end{aligned}$$

**Meaning (1 mark).** It is negative, so when one fund does badly the other tends to do well. Holding both makes the total return steadier.

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/09-covariance-and-correlation|Covariance and Correlation]].

</details>

## About this mock exam

These are the six questions of the 2024/2025 paper, with its numbers, its "Question 1 and any three" rule and its 2½ hours. The exact wording is ours. The marks are ours too, at 20 a question, because our copy shows none. Our copy also leaves out the bridge scores in Question 3, so the table uses the standard duplicate bridge scores. Every number is checked in `scripts/diagrams/geg413_mocks.py`, which also draws the pictures.
