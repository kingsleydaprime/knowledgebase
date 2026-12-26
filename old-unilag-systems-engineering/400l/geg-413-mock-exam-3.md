---
id: da2140cb-4396-55da-8417-b4d4ebe362df
kind: exam
minutes: 120
choose: 4
---

# GEG 413 Mock Exam 3: The 2019/2020 Paper

This is the 2019/2020 GEG 413 exam, set out as a timed paper. That year the course was called Advanced Engineering Probability and Statistics, and the paper leans on proofs. The questions and numbers are the paper's. We hold it only as a summary, so the wording is ours. Take it after Mocks 1 and 2. Sit it closed book, on paper, with a calculator, in one go.

**Instructions:** answer **Question 1 and any other three**, four questions in all. Each question carries 20 marks, so the paper is out of 80 marks. Time allowed: **2 hours**, 30 minutes a question. The app counts your best four questions, so make sure Question 1 is one of them. Keep four significant figures in probabilities. Worked answers open after you submit; mark your working against them honestly.

## Question 1

### (a) Why an engineer needs this course
<!-- q: open id="f5eb39c2" marks="6" -->

Discuss the relevance of probability and statistics to engineering. Use an engineering illustration for each of these: a random function, a discrete distribution, a continuous distribution, and sampling with its sampling distribution. (6 marks)

<details><summary>Solution</summary>

**Relevance (2 marks).** No two loads, parts or measurements are ever exactly the same. Probability describes that variation, and statistics uses a few measurements to make a decision about all of them. Engineers need both to set safe limits, control quality, predict failures and judge test results.

**Illustrations (4 marks, 1 each):**

1. **Random function:** a quantity that changes by chance over time, so that its value at each moment is a random variable. The wind force on a bridge through the day is one. The full path is not known in advance. It is also called a random (stochastic) process.
2. **Discrete distribution:** a count. The number of faulty chips in a box of 100 can be binomial, and the number of breakdowns in a month can be Poisson.
3. **Continuous distribution:** a measurement. The diameter of a machined shaft can be normal, and the time until a pump fails can be exponential.
4. **Sampling and sampling distributions:** we crush 10 concrete cubes, not the whole building, and take the mean strength. Another 10 cubes would give another mean. The distribution of all those possible means is the sampling distribution, and it tells us how far to trust the one mean we have.

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions|Random Variables and Distributions]], [[mathematics/05-probability-statistics/05-inference-and-estimation/02-sampling-distributions-by-hand|Sampling Distributions by Hand]], [[mathematics/05-probability-statistics/06-stochastic-processes/02-stochastic-processes-and-the-bernoulli-process|Stochastic Processes and the Bernoulli Process]], [[mathematics/05-probability-statistics/01-descriptive-statistics/01-descriptive-statistics|Descriptive Statistics]].

</details>

### (b) March rainfall
<!-- q: open id="e225bbfb" marks="6" -->

The rainfall $X$ in March, in suitable units, has the pdf

$$f(x) = \begin{cases} \tfrac13 & 0 < x < 1 \\ \tfrac23 & 1 < x < 2 \\ 0 & \text{elsewhere} \end{cases}$$

Find the cumulative distribution function (cdf) $F(x)$ and sketch it. (6 marks)

<details><summary>Solution</summary>

$F(x)$ is the area under the pdf up to $x$.

**First piece, $0 \le x < 1$ (1 mark).** A rectangle of height $\tfrac13$ and width $x$: $F(x) = \tfrac x3$.

**Second piece, $1 \le x < 2$ (2 marks).** All of the first rectangle, then part of the second:

$$\begin{aligned}
F(x) &= \tfrac13 + \tfrac23(x - 1) &&\text{open the bracket} \\
F(x) &= \tfrac13 + \tfrac23x - \tfrac23 &&\text{collect the numbers} \\
F(x) &= \tfrac{2x - 1}{3}
\end{aligned}$$

**The whole cdf (1 mark).**

$$F(x) = \begin{cases} 0 & x < 0 \\ \tfrac x3 & 0 \le x < 1 \\ \tfrac{2x - 1}{3} & 1 \le x < 2 \\ 1 & x \ge 2 \end{cases}$$

**The sketch (2 marks):**

![The cdf of March rainfall: 0 up to x = 0, a straight line up to one-third at x = 1, a steeper straight line up to 1 at x = 2, then flat at 1](../../mathematics/images/geg413-m3-rain.svg)

**What to check in your drawing:**

- It starts at 0 and never goes down.
- It passes through $(1, \tfrac13)$ and reaches 1 at $x = 2$.
- The second line is twice as steep as the first.
- It has corners but no jumps, and it stays at 1 after $x = 2$.

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/02-random-variables-by-hand|Random Variables by Hand]].

</details>

### (c) Two identities
<!-- q: open id="7d1a8a3e" marks="4" -->

Show that (i) $\sigma^2 = E(X^2) - [E(X)]^2$, and (ii) $E(X^2) = E[X(X - 1)] + E(X)$. (4 marks)

<details><summary>Solution</summary>

**(i) (2 marks).** Write $\mu = E(X)$.

$$\begin{aligned}
\sigma^2 &= E[(X - \mu)^2] &&\text{open the square} \\
\sigma^2 &= E[X^2 - 2\mu X + \mu^2] &&\text{take the expectation of each term} \\
\sigma^2 &= E(X^2) - 2\mu E(X) + \mu^2 &&\text{replace E(X) by its symbol} \\
\sigma^2 &= E(X^2) - 2\mu^2 + \mu^2 &&\text{collect like terms} \\
\sigma^2 &= E(X^2) - \mu^2
\end{aligned}$$

**(ii) (2 marks).** Start from the right-hand side:

$$\begin{aligned}
E[X(X - 1)] + E(X) &= E[X^2 - X] + E(X) &&\text{split the expectation} \\
E[X(X - 1)] + E(X) &= E(X^2) - E(X) + E(X) &&\text{cancel} \\
E[X(X - 1)] + E(X) &= E(X^2)
\end{aligned}$$

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/02-random-variables-by-hand|Random Variables by Hand]].

</details>

### (d) The mean is the best centre
<!-- q: open id="9c29c7e9" marks="4" -->

Show that $E[(X - c)^2]$ is smallest when $c = \mu$. (4 marks)

<details><summary>Solution</summary>

**Bring in the mean (3 marks).** Write $X - c = (X - \mu) + (\mu - c)$:

$$\begin{aligned}
E[(X - c)^2] &= E\left[\{(X - \mu) + (\mu - c)\}^2\right] &&\text{open the square} \\
E[(X - c)^2] &= E[(X - \mu)^2] + 2(\mu - c)E(X - \mu) + (\mu - c)^2 &&\text{the middle term is 0} \\
E[(X - c)^2] &= E[(X - \mu)^2] + (\mu - c)^2 &&\text{name the first term} \\
E[(X - c)^2] &= \sigma^2 + (\mu - c)^2
\end{aligned}$$

The middle term is 0 because $E(X - \mu) = \mu - \mu = 0$.

**Conclude (1 mark).** $\sigma^2$ does not depend on $c$, and $(\mu - c)^2$ is never negative. It is 0 only at $c = \mu$. So the smallest value is $\sigma^2$, at $c = \mathbf{\mu}$.

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/02-random-variables-by-hand|Random Variables by Hand]].

</details>

## Question 2

### (a) Contacts until the first infection
<!-- q: open id="0e8680b9" marks="12" -->

A person with COVID-19 meets people one after another. Each meeting passes on the virus with probability $p$, independently. Let $X$ be the number of meetings up to and including the first one that passes it on. (i) Name the distribution of $X$ and write its probability function $f(x)$. (ii) Show that $\sum f(x) = 1$. (iii) Find the cdf $F(x)$. (iv) Find the mean and the variance. (12 marks)

<details><summary>Solution</summary>

Write $q = 1 - p$.

**(i) (2 marks).** $X$ is **geometric**. The first $x - 1$ meetings fail and the next one succeeds: $f(x) = q^{x-1}p$ for $x = 1, 2, 3, \dots$

**(ii) (2 marks).** This is a geometric series with first term $p$ and ratio $q$:

$$\begin{aligned}
\sum_{x=1}^{\infty}pq^{x-1} &= \frac{p}{1 - q} &&\text{replace 1 minus q by p} \\
\sum_{x=1}^{\infty}pq^{x-1} &= \frac pp &&\text{divide} \\
\sum_{x=1}^{\infty}pq^{x-1} &= 1
\end{aligned}$$

**(iii) (2 marks).** $X > x$ means that the first $x$ meetings all failed, which has probability $q^x$. So $F(x) = \mathbf{1 - (1 - p)^x}$ for $x = 1, 2, \dots$

**(iv) Mean (3 marks).** Differentiating $\sum q^x = \dfrac{1}{1 - q}$ with respect to $q$ gives $\sum xq^{x-1} = \dfrac{1}{(1 - q)^2}$.

$$\begin{aligned}
E(X) &= p\sum xq^{x-1} &&\text{use the sum above} \\
E(X) &= p \times \frac{1}{(1 - q)^2} &&\text{replace 1 minus q by p} \\
E(X) &= \frac{p}{p^2} &&\text{cancel p} \\
E(X) &= \mathbf{\frac1p}
\end{aligned}$$

**Variance (3 marks).** Differentiating again gives $\sum x(x - 1)q^{x-2} = \dfrac{2}{(1 - q)^3}$. So $E[X(X - 1)] = pq \times \dfrac{2}{p^3} = \dfrac{2q}{p^2}$.

$$\begin{aligned}
\operatorname{Var}(X) &= E[X(X - 1)] + E(X) - [E(X)]^2 &&\text{put the values in} \\
\operatorname{Var}(X) &= \frac{2q}{p^2} + \frac1p - \frac{1}{p^2} &&\text{use one denominator} \\
\operatorname{Var}(X) &= \frac{2q + p - 1}{p^2} &&\text{replace p minus 1 by minus q} \\
\operatorname{Var}(X) &= \frac{2q - q}{p^2} &&\text{subtract} \\
\operatorname{Var}(X) &= \mathbf{\frac{1 - p}{p^2}}
\end{aligned}$$

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/04-discrete-distributions-by-hand|Discrete Distributions by Hand]], [[mathematics/05-probability-statistics/04-random-variables-and-distributions/03-moment-generating-functions|Moment-Generating Functions]].

</details>

### (b) Forces in a bridge
<!-- q: open id="8cd645d6" marks="8" -->

The internal force $X$ in a bridge member is equally likely to take any value between $a$ and $b$. Write its pdf, and find its expectation and variance by integration. (8 marks)

<details><summary>Solution</summary>

**The pdf (1 mark).** $X$ is uniform: $f(x) = \dfrac{1}{b - a}$ for $a \le x \le b$, and 0 elsewhere.

**Expectation (3 marks).**

$$\begin{aligned}
E(X) &= \int_a^b\frac{x}{b - a}\,dx &&\text{integrate} \\
E(X) &= \frac{b^2 - a^2}{2(b - a)} &&\text{factorise the top} \\
E(X) &= \frac{(b - a)(b + a)}{2(b - a)} &&\text{cancel the common factor} \\
E(X) &= \mathbf{\frac{a + b}{2}}
\end{aligned}$$

**Mean of the square (2 marks).**

$$\begin{aligned}
E(X^2) &= \int_a^b\frac{x^2}{b - a}\,dx &&\text{integrate} \\
E(X^2) &= \frac{b^3 - a^3}{3(b - a)} &&\text{factorise and cancel} \\
E(X^2) &= \frac{a^2 + ab + b^2}{3}
\end{aligned}$$

**Variance (2 marks).**

$$\begin{aligned}
\operatorname{Var}(X) &= E(X^2) - [E(X)]^2 &&\text{put the values in} \\
\operatorname{Var}(X) &= \frac{a^2 + ab + b^2}{3} - \frac{a^2 + 2ab + b^2}{4} &&\text{use the denominator 12} \\
\operatorname{Var}(X) &= \frac{4a^2 + 4ab + 4b^2 - 3a^2 - 6ab - 3b^2}{12} &&\text{collect like terms} \\
\operatorname{Var}(X) &= \frac{a^2 - 2ab + b^2}{12} &&\text{factorise} \\
\operatorname{Var}(X) &= \mathbf{\frac{(b - a)^2}{12}}
\end{aligned}$$

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/05-continuous-distributions-by-hand|Continuous Distributions by Hand]].

</details>

## Question 3

### (a) A vaccine trial
<!-- q: open id="9fbcef89" marks="8" -->

A vaccine works on each volunteer with probability $p$, independently, and $n$ volunteers take it. $X$ is the number it works on. Find the moment-generating function (mgf) of $X$, and use it to find the expectation and the variance. (8 marks)

<details><summary>Solution</summary>

**The mgf (3 marks).** $X \sim \text{Binomial}(n, p)$. With $q = 1 - p$:

$$\begin{aligned}
M(t) &= \sum_{x=0}^{n}e^{tx}\binom nx p^xq^{n-x} &&\text{join the powers of x} \\
M(t) &= \sum_{x=0}^{n}\binom nx(pe^t)^xq^{n-x} &&\text{use the binomial theorem} \\
M(t) &= \mathbf{(pe^t + q)^n}
\end{aligned}$$

**Expectation (2 marks).** $M'(t) = npe^t(pe^t + q)^{n-1}$. At $t = 0$ the bracket is $p + q = 1$, so $E(X) = M'(0) = \mathbf{np}$.

**Variance (3 marks).** Differentiate again and put $t = 0$: $E(X^2) = M''(0) = np + n(n - 1)p^2$.

$$\begin{aligned}
\operatorname{Var}(X) &= E(X^2) - [E(X)]^2 &&\text{put the values in} \\
\operatorname{Var}(X) &= np + n(n - 1)p^2 - n^2p^2 &&\text{open the bracket} \\
\operatorname{Var}(X) &= np + n^2p^2 - np^2 - n^2p^2 &&\text{cancel} \\
\operatorname{Var}(X) &= np - np^2 &&\text{take out the common factor} \\
\operatorname{Var}(X) &= \mathbf{np(1 - p)}
\end{aligned}$$

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/03-moment-generating-functions|Moment-Generating Functions]].

</details>

### (b) At most one success
<!-- q: open id="66dec3ba" marks="6" -->

(i) Show that the binomial probabilities add up to 1. (ii) With $n = 6$ and $p = 0.1$, find the probability of at most one success. (6 marks)

<details><summary>Solution</summary>

**(i) (2 marks).** By the binomial theorem, $\sum\binom nx p^xq^{n-x} = (p + q)^n = 1^n = \mathbf{1}$.

**(ii) (4 marks).**

$$\begin{aligned}
P(X \le 1) &= q^6 + 6pq^5 &&\text{put the values in} \\
P(X \le 1) &= 0.9^6 + 6(0.1)(0.9)^5 &&\text{work out the powers} \\
P(X \le 1) &= 0.53144 + 6(0.1)(0.59049) &&\text{multiply} \\
P(X \le 1) &= 0.53144 + 0.35429 &&\text{add} \\
P(X \le 1) &= \mathbf{0.8857}
\end{aligned}$$

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/04-discrete-distributions-by-hand|Discrete Distributions by Hand]].

</details>

### (c) Defective robot arms
<!-- q: open id="4e7211b5" marks="6" -->

The number of defective robot arms in a production run is Poisson, with 6 expected. (i) Show that the Poisson probabilities add up to 1. (ii) Find the probability of more than 2 defective arms. (6 marks)

<details><summary>Solution</summary>

**(i) (2 marks).** The series for $e^\lambda$ is $\sum\dfrac{\lambda^x}{x!}$:

$$\begin{aligned}
\sum_{x=0}^{\infty}\frac{e^{-\lambda}\lambda^x}{x!} &= e^{-\lambda}\sum_{x=0}^{\infty}\frac{\lambda^x}{x!} &&\text{use the series} \\
\sum_{x=0}^{\infty}\frac{e^{-\lambda}\lambda^x}{x!} &= e^{-\lambda} \times e^{\lambda} &&\text{multiply} \\
\sum_{x=0}^{\infty}\frac{e^{-\lambda}\lambda^x}{x!} &= 1
\end{aligned}$$

**(ii) (4 marks).**

$$\begin{aligned}
P(X > 2) &= 1 - e^{-\lambda}\left(1 + \lambda + \tfrac{\lambda^2}{2}\right) &&\text{put the value in} \\
P(X > 2) &= 1 - e^{-6}(1 + 6 + 18) &&\text{add} \\
P(X > 2) &= 1 - 25e^{-6} &&\text{work out the product} \\
P(X > 2) &= 1 - 0.0620 &&\text{subtract} \\
P(X > 2) &= \mathbf{0.9380}
\end{aligned}$$

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/04-discrete-distributions-by-hand|Discrete Distributions by Hand]].

</details>

## Question 4

### (a) A species spread over a circle
<!-- q: open id="623f9cb3" marks="8" -->

A species is spread evenly over a circular region of radius $R$, so the position $(X, Y)$ of one animal, measured from the centre, has the pdf $f(x, y) = k$ for $x^2 + y^2 \le R^2$, and 0 elsewhere. Find (i) $k$, (ii) the marginal pdfs of $X$ and $Y$, (iii) the probability that the animal is within a distance $a$ of the centre, where $a \le R$. (8 marks)

<details><summary>Solution</summary>

**(i) (2 marks).** The total probability is height times area, and it must be 1:

$$\begin{aligned}
k \times \pi R^2 &= 1 &&\text{divide both sides by the area} \\
k &= \mathbf{\frac{1}{\pi R^2}}
\end{aligned}$$

**(ii) (4 marks).** For a fixed $x$, $y$ runs from $-\sqrt{R^2 - x^2}$ to $\sqrt{R^2 - x^2}$, a length of $2\sqrt{R^2 - x^2}$:

$$\begin{aligned}
f_X(x) &= \int f(x, y)\,dy &&\text{height times length} \\
f_X(x) &= \mathbf{\frac{2\sqrt{R^2 - x^2}}{\pi R^2}}
\end{aligned}$$

This holds for $-R \le x \le R$. The region is the same in both directions, so $f_Y(y) = \mathbf{\dfrac{2\sqrt{R^2 - y^2}}{\pi R^2}}$ for $-R \le y \le R$.

**(iii) (2 marks).** The smaller circle has area $\pi a^2$:

$$\begin{aligned}
P(\text{distance} \le a) &= \frac{\pi a^2}{\pi R^2} &&\text{cancel} \\
P(\text{distance} \le a) &= \mathbf{\frac{a^2}{R^2}}
\end{aligned}$$

![A circle of radius R with a smaller shaded circle of radius a at its centre, and a vertical strip at x whose length is twice the square root of R squared minus x squared](../../mathematics/images/geg413-m3-circle.svg)

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/09-covariance-and-correlation|Covariance and Correlation]].

</details>

### (b) Bits received in error
<!-- q: open id="40e3f271" marks="5" -->

Each bit sent over a channel is received in error with probability 0.01, independently. (i) What distribution describes the number of errors in $n$ bits? (ii) Find the probability of more than one error in 10 bits. (5 marks)

<details><summary>Solution</summary>

**(i) (2 marks).** Binomial, with $n$ trials and $p = 0.01$: $f(x) = \binom nx0.01^x0.99^{n-x}$.

**(ii) (3 marks).**

$$\begin{aligned}
P(X > 1) &= 1 - 0.99^n - n(0.01)(0.99)^{n-1} &&\text{put n = 10 in} \\
P(X > 1) &= 1 - 0.99^{10} - 10(0.01)(0.99)^9 &&\text{work out each term} \\
P(X > 1) &= 1 - 0.90438 - 0.09135 &&\text{subtract} \\
P(X > 1) &= \mathbf{0.0043}
\end{aligned}$$

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/04-discrete-distributions-by-hand|Discrete Distributions by Hand]].

</details>

### (c) Vehicles arriving
<!-- q: open id="77544adb" marks="7" -->

Vehicles arrive at a junction at random. Say which distribution describes the number that arrive in a fixed time, and why. Then show that its mean equals its variance. (7 marks)

<details><summary>Solution</summary>

**The distribution (2 marks).** **Poisson**, with $f(x) = \dfrac{e^{-\lambda}\lambda^x}{x!}$. It fits when vehicles arrive one at a time, independently, at a steady average rate $\lambda$ for the period.

**The mgf (2 marks).**

$$\begin{aligned}
M(t) &= \sum e^{tx}\frac{e^{-\lambda}\lambda^x}{x!} &&\text{join the powers of x} \\
M(t) &= e^{-\lambda}\sum\frac{(\lambda e^t)^x}{x!} &&\text{use the series for e} \\
M(t) &= e^{-\lambda}e^{\lambda e^t} &&\text{join the powers of e} \\
M(t) &= e^{\lambda(e^t - 1)}
\end{aligned}$$

**The mean (1 mark).** $M'(t) = \lambda e^tM(t)$, so $E(X) = M'(0) = \mathbf{\lambda}$.

**The variance (2 marks).** $M''(t) = \lambda e^tM(t) + (\lambda e^t)^2M(t)$, so $E(X^2) = M''(0) = \lambda + \lambda^2$.

$$\begin{aligned}
\operatorname{Var}(X) &= E(X^2) - [E(X)]^2 &&\text{put the values in} \\
\operatorname{Var}(X) &= \lambda + \lambda^2 - \lambda^2 &&\text{cancel} \\
\operatorname{Var}(X) &= \mathbf{\lambda}
\end{aligned}$$

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/03-moment-generating-functions|Moment-Generating Functions]], [[mathematics/05-probability-statistics/04-random-variables-and-distributions/04-discrete-distributions-by-hand|Discrete Distributions by Hand]].

</details>

## Question 5

### (a) A fair bet
<!-- q: open id="59ba409b" marks="6" -->

In a fair bet, $X = 1$ (you win ₦1) or $X = -1$ (you lose ₦1), each with probability $\tfrac12$. Find the mgf of $X$. Use it to show that every odd moment about the origin is 0 and every even moment is 1. (6 marks)

<details><summary>Solution</summary>

**The mgf (2 marks).**

$$\begin{aligned}
M(t) &= \sum e^{tx}P(X = x) &&\text{put the two values in} \\
M(t) &= \tfrac12e^t + \tfrac12e^{-t} &&\text{use the definition of cosh} \\
M(t) &= \mathbf{\cosh t}
\end{aligned}$$

**Its series (2 marks).** $\cosh t = 1 + \dfrac{t^2}{2!} + \dfrac{t^4}{4!} + \dots$, with only even powers.

**Read off the moments (2 marks).** The $k$-th moment $E(X^k)$ is the number multiplying $\dfrac{t^k}{k!}$. Odd powers are missing, so every odd moment is **0**. Each even power has the number 1, so every even moment is **1**.

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/03-moment-generating-functions|Moment-Generating Functions]].

</details>

### (b) A distribution of scores
<!-- q: open id="19b946c7" marks="14" -->

A score $X$ has the pdf $f(x) = \dfrac{4x(9 - x^2)}{81}$ for $0 \le x \le 3$, and 0 elsewhere. Find (i) the first four moments about the origin, (ii) the mean, the mode and the median. Say which way the distribution is skewed. (14 marks)

<details><summary>Solution</summary>

**(i) One formula for every moment (4 marks).**

$$\begin{aligned}
E(X^k) &= \int_0^3x^k\,\frac{4x(9 - x^2)}{81}\,dx &&\text{multiply out} \\
E(X^k) &= \frac{4}{81}\int_0^3\left(9x^{k+1} - x^{k+3}\right)dx &&\text{integrate and put 3 in} \\
E(X^k) &= \frac{4}{81}\left[\frac{9 \times 3^{k+2}}{k + 2} - \frac{3^{k+4}}{k + 4}\right] &&\text{write 9 as 3 squared} \\
E(X^k) &= \frac{4 \times 3^{k+4}}{81}\left[\frac{1}{k + 2} - \frac{1}{k + 4}\right] &&\text{subtract the fractions} \\
E(X^k) &= \frac{4 \times 3^{k+4}}{81} \times \frac{2}{(k + 2)(k + 4)} &&\text{cancel 81} \\
E(X^k) &= \frac{8 \times 3^k}{(k + 2)(k + 4)}
\end{aligned}$$

**The four moments (4 marks).**

| $k$ | Working | $E(X^k)$ |
| --- | --- | --- |
| 1 | $24/15$ | **1.6** |
| 2 | $72/24$ | **3** |
| 3 | $216/35$ | **6.171** |
| 4 | $648/48$ | **13.5** |

**(ii) Mean (1 mark).** It is the first moment, $\mathbf{1.6}$.

**Mode (2 marks).** The pdf is highest where its slope is 0:

$$\begin{aligned}
f'(x) &= \frac{4(9 - 3x^2)}{81} &&\text{set the slope to 0} \\
0 &= 9 - 3x^2 &&\text{add the squared term to both sides} \\
3x^2 &= 9 &&\text{divide both sides by 3} \\
x^2 &= 3 &&\text{take the root} \\
x &= \mathbf{1.732}
\end{aligned}$$

**Median (2 marks).** Half of the area lies below $m$:

$$\begin{aligned}
F(m) &= \frac{18m^2 - m^4}{81} &&\text{set the area to a half} \\
\frac{18m^2 - m^4}{81} &= \frac12 &&\text{multiply both sides by 81} \\
18m^2 - m^4 &= 40.5 &&\text{move everything to the right} \\
0 &= m^4 - 18m^2 + 40.5 &&\text{use the quadratic formula for m squared} \\
m^2 &= 9 - \sqrt{81 - 40.5} &&\text{work it out} \\
m^2 &= 2.636 &&\text{take the root} \\
m &= \mathbf{1.624}
\end{aligned}$$

We take the minus sign because the plus sign gives $m > 3$, outside the range.

**Skew (1 mark).** Mean 1.6 < median 1.624 < mode 1.732, so the longer tail is on the left: it is slightly **skewed to the left** (negative skew).

![The pdf of the score, a hump from 0 to 3. The mean 1.6, the median 1.624 and the mode 1.732 are marked in that order from left to right](../../mathematics/images/geg413-m3-score.svg)

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/03-moment-generating-functions|Moment-Generating Functions]], [[mathematics/05-probability-statistics/04-random-variables-and-distributions/02-random-variables-by-hand|Random Variables by Hand]].

</details>

## Question 6

### (a) What a hypothesis test is
<!-- q: open id="c8b2eea8" marks="6" -->

Define a statistical hypothesis test. Explain the null hypothesis, the alternative hypothesis, the critical region, and the two kinds of error. (6 marks)

<details><summary>Solution</summary>

1. **Statistical hypothesis test (2 marks):** a rule that uses sample data to decide whether to reject a statement about a population.
2. **Null hypothesis $H_0$ (1 mark):** the statement we assume is true to begin with, usually "nothing has changed".
3. **Alternative hypothesis $H_1$ (1 mark):** what we accept if the data goes strongly against $H_0$.
4. **Critical region (1 mark):** the set of results for which we reject $H_0$.
5. **The errors (1 mark):** a **Type I error** rejects $H_0$ when it is true, and its probability is $\alpha$. A **Type II error** keeps $H_0$ when it is false, and its probability is $\beta$.

**Revise:** [[mathematics/05-probability-statistics/05-inference-and-estimation/04-hypothesis-tests-and-decisions|Hypothesis Tests and Decisions]].

</details>

### (b) A new process for memory cards
<!-- q: open id="7aa423be" marks="14" -->

Memory cards fail with probability $p = 0.05$. A new process is tested on 200 cards, and it is accepted as better if the number of failures $X$ is 5 or fewer. The hypotheses are $H_0$: $p = 0.05$ and $H_1$: $p < 0.05$. (i) Say in words what a Type I error means here. (ii) Find its probability using the binomial distribution. (iii) Find it again with the Poisson approximation, and compare. (14 marks)

<details><summary>Solution</summary>

**(i) (2 marks).** A Type I error accepts the new process as better when it is really no better: $p$ is still 0.05.

**(ii) Binomial (7 marks).** If $H_0$ is true, $X \sim \text{Binomial}(200, 0.05)$. Start with $P(0) = 0.95^{200} = 0.000035$, then step up with

$$P(x + 1) = P(x) \times \frac{200 - x}{x + 1} \times \frac{0.05}{0.95}$$

| $x$ | 0 | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- | --- |
| $P(X = x)$ | 0.00004 | 0.00037 | 0.00193 | 0.00671 | 0.01740 | 0.03590 |

$$\begin{aligned}
\alpha &= P(X \le 5 \mid p = 0.05) &&\text{add the six probabilities} \\
\alpha &= \mathbf{0.0623}
\end{aligned}$$

**(iii) Poisson (4 marks).** $\lambda = np = 200 \times 0.05 = 10$.

$$\begin{aligned}
\alpha &\approx e^{-\lambda}\left(1 + \lambda + \tfrac{\lambda^2}{2} + \tfrac{\lambda^3}{6} + \tfrac{\lambda^4}{24} + \tfrac{\lambda^5}{120}\right) &&\text{put the value in} \\
\alpha &\approx e^{-10}(1 + 10 + 50 + 166.67 + 416.67 + 833.33) &&\text{add} \\
\alpha &\approx e^{-10}(1477.67) &&\text{multiply} \\
\alpha &\approx \mathbf{0.0671}
\end{aligned}$$

**Compare (1 mark).** The Poisson answer is close, about 0.005 too big. Either way the test wrongly accepts a process that is no better about 6 times in 100.

**Revise:** [[mathematics/05-probability-statistics/05-inference-and-estimation/04-hypothesis-tests-and-decisions|Hypothesis Tests and Decisions]].

</details>

## About this mock exam

These are the six questions of the 2019/2020 paper, with its numbers, its "Question 1 and any three" rule and its 2 hours. The exact wording is ours. The marks are ours too, at 20 a question, because our copy shows none. Our copy gives no number of bits in Question 4(b)(ii), so the 10 is ours. In Question 6(b), parts (i) and (iii) are ours; the paper asks only for the probability. Every number is checked in `scripts/diagrams/geg413_mocks.py`, which also draws the pictures.
