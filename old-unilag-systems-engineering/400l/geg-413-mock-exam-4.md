---
id: 382c70a8-dc61-5cb6-b375-d3a84607a52c
kind: exam
minutes: 135
choose: 4
---

# GEG 413 Mock Exam 4: An Older Paper

This is a real GEG 413 (Engineering Statistics) exam whose year is not known, set out as a timed paper. The questions and numbers are the paper's. Take it after Mocks 1 to 3. Sit it closed book, on paper, with a calculator, in one go.

**Instructions:** answer **Question 1 and any other three**, four questions in all. Each question carries 20 marks, so the paper is out of 80 marks. Time allowed: **2¼ hours**, about 34 minutes a question. The app counts your best four questions, so make sure Question 1 is one of them. Keep four significant figures in probabilities. Worked answers open after you submit; mark your working against them honestly.

## Question 1

### (a) Five uses of statistics
<!-- q: open id="234f703b" marks="5" -->

Mention five ways in which this course is important in your field of engineering. (5 marks)

<details><summary>Solution</summary>

**One mark for each, up to five (5 marks):**

1. **Quality control:** checking a sample of parts to decide whether a whole batch is good.
2. **Reliability:** predicting how long a pump or a bulb will last, and planning its replacement.
3. **Safe design:** allowing for loads and strengths that vary from day to day and from part to part.
4. **Communication:** picking the right signal out of noise.
5. **Testing:** planning an experiment and deciding whether a new process is really better.
6. **Forecasting:** estimating future demand, traffic or power use from past data.

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions|Random Variables and Distributions]], [[mathematics/05-probability-statistics/05-inference-and-estimation/04-hypothesis-tests-and-decisions|Hypothesis Tests and Decisions]].

</details>

### (b) Five terms
<!-- q: open id="5cd2bce5" marks="5" -->

Briefly explain, with a formula or a measure where there is one: engineering statistics, random variable, cumulative distribution function (cdf), probability density function (pdf), expectation. (5 marks)

<details><summary>Solution</summary>

1. **Engineering statistics (1 mark):** collecting, summarising and interpreting data to make engineering decisions. Its measures include the mean $\bar x$ and the standard deviation $s$.
2. **Random variable (1 mark):** a rule that gives a number to every outcome of a random experiment, such as the total of two dice.
3. **Cdf (1 mark):** $F(x) = P(X \le x)$. It rises from 0 to 1 and never goes down.
4. **Pdf (1 mark):** $f(x) = F'(x)$ for a continuous variable. It is never negative, its total area is 1, and $P(a < X < b) = \int_a^b f(x)\,dx$.
5. **Expectation (1 mark):** the long-run average. $E(X) = \sum xP(X = x)$ for a discrete variable and $\int xf(x)\,dx$ for a continuous one.

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions|Random Variables and Distributions]], [[mathematics/05-probability-statistics/04-random-variables-and-distributions/02-random-variables-by-hand|Random Variables by Hand]].

</details>

### (c) A frequency table and its curve
<!-- q: open id="40c839dc" marks="6" -->

| $x$ | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| $f$ | 3 | 6 | 3 | 2 | 4 | 1 | 0 | 0 | 1 |

Find the mean, mode, median and standard deviation. Then draw the cumulative frequency curve and explain it. (6 marks)

<details><summary>Solution</summary>

**Totals.** $n = \sum f = 20$, $\sum fx = 47$ and $\sum fx^2 = 189$.

**Mean (1 mark).** $\bar x = \dfrac{\sum fx}{n} = \dfrac{47}{20} = \mathbf{2.35}$.

**Mode and median (1 mark).** The mode is $\mathbf{1}$, the value with the largest frequency. The 10th and 11th values are both 2, so the median is $\mathbf{2}$.

**Standard deviation (1 mark).**

$$\begin{aligned}
s &= \sqrt{\frac{\sum fx^2}{n} - \bar x^2} &&\text{put the values in} \\
s &= \sqrt{9.45 - 5.5225} &&\text{subtract} \\
s &= \sqrt{3.9275} &&\text{take the root} \\
s &= \mathbf{1.98}
\end{aligned}$$

Dividing by $n - 1$ gives 2.03, which is also accepted.

**The curve (2 marks).** The cumulative frequencies are:

| $x$ | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Cumulative $f$ | 3 | 9 | 12 | 14 | 18 | 19 | 19 | 19 | 20 |

![The cumulative frequency curve: points at 3, 9, 12, 14, 18, 19, 19, 19 and 20 for x from 0 to 8. It climbs quickly up to 4, is flat from 5 to 7, and ends at 20](../../mathematics/images/geg413-m4-ogive.svg)

**What to check in your drawing:**

- $x$ is along the bottom and cumulative frequency is up the side, from 0 to 20.
- There are nine points, starting at (0, 3) and ending at (8, 20).
- The curve never goes down, and it is flat from 5 to 7.

**Explanation (1 mark).** The curve is steep where many values lie, from 0 to 4, so most values are small. The flat part shows that nothing falls at 6 or 7. The last step is one value far from the rest, at 8.

**Revise:** [[mathematics/05-probability-statistics/02-dispersion-and-cumulative-frequency/02-frequency-tables-by-hand|Frequency Tables by Hand]].

</details>

### (d) The sum and difference of two dice
<!-- q: open id="38b520cc" marks="4" -->

A red die and a black die are thrown. $X$ is their sum and $Y$ is their difference, red minus black. Find the probability function of $X$ and of $Y$. Are $X$ and $Y$ independent? (4 marks)

<details><summary>Solution</summary>

**The sum (1 mark).** $P(X = s) = \dfrac{6 - |s - 7|}{36}$ for $s = 2, \dots, 12$:

| $s$ | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| $36 \times P$ | 1 | 2 | 3 | 4 | 5 | 6 | 5 | 4 | 3 | 2 | 1 |

**The difference (1 mark).** $P(Y = d) = \dfrac{6 - |d|}{36}$ for $d = -5, \dots, 5$:

| $d$ | −5 | −4 | −3 | −2 | −1 | 0 | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| $36 \times P$ | 1 | 2 | 3 | 4 | 5 | 6 | 5 | 4 | 3 | 2 | 1 |

**Independence (2 marks).** One pair that breaks the product rule is enough. A sum of 12 needs (6, 6), and then the difference is 0:

- $P(X = 12, Y = 0) = \tfrac{1}{36}$
- $P(X = 12)P(Y = 0) = \tfrac{1}{36} \times \tfrac{6}{36} = \tfrac{1}{216}$

They are different, so $X$ and $Y$ are **not independent**.

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/09-covariance-and-correlation|Covariance and Correlation]].

</details>

## Question 2

### (a) Counting kinds of vehicle
<!-- q: open id="c7e1ef39" marks="6" -->

A maker's vehicles come with or without automatic transmission, with or without air-conditioning, with one of two stereo systems, and in one of three colours. How many outcomes are in the sample space of vehicle types? (6 marks)

<details><summary>Solution</summary>

**Method (3 marks).** The choices are made one after another, and each is free of the others, so multiply the number of options.

**Working (3 marks).**

$$\begin{aligned}
N &= 2 \times 2 \times 2 \times 3 &&\text{multiply} \\
N &= \mathbf{24}
\end{aligned}$$

**Revise:** [[mathematics/05-probability-statistics/03-probability/02-probability-by-hand|Probability by Hand]].

</details>

### (b) A network of switches
<!-- q: open id="f5b8b42b" marks="14" -->

In a switching network between $a$ and $b$, the switch $S_1$ is in parallel with a lower branch. The lower branch is $S_2$ in series with a pair, $S_3$ and $S_4$, that are in parallel with each other. Each switch works (is closed) with probability 0.5, independently. Draw the network, and find the probability that there is a closed path between $a$ and $b$. (14 marks)

<details><summary>Solution</summary>

**The network (3 marks).**

![The network: from a to b, an upper branch with switch S1 and a lower branch with S2 followed by S3 and S4 side by side. The pair works with probability 0.75, the lower branch with 0.375 and the whole network with 0.6875](../../mathematics/images/geg413-m4-network.svg)

**What to check in your drawing:**

- $S_1$ alone joins $a$ straight to $b$.
- $S_2$ comes before the pair on the other branch.
- $S_3$ and $S_4$ sit side by side, not one after the other.

**The pair $S_3$, $S_4$ (4 marks).** In parallel, the pair fails only if both fail:

$$\begin{aligned}
P(\text{pair}) &= 1 - [1 - P(S_3)][1 - P(S_4)] &&\text{put the values in} \\
P(\text{pair}) &= 1 - (1 - 0.5)(1 - 0.5) &&\text{multiply} \\
P(\text{pair}) &= 1 - 0.25 &&\text{subtract} \\
P(\text{pair}) &= 0.75
\end{aligned}$$

**The lower branch (3 marks).** In series, both parts must work:

$$\begin{aligned}
P(\text{lower}) &= P(S_2) \times P(\text{pair}) &&\text{put the values in} \\
P(\text{lower}) &= 0.5 \times 0.75 &&\text{multiply} \\
P(\text{lower}) &= 0.375
\end{aligned}$$

**The whole network (4 marks).** $S_1$ and the lower branch are in parallel:

$$\begin{aligned}
P(\text{path}) &= 1 - [1 - P(S_1)][1 - P(\text{lower})] &&\text{put the values in} \\
P(\text{path}) &= 1 - (0.5)(0.625) &&\text{multiply} \\
P(\text{path}) &= 1 - 0.3125 &&\text{subtract} \\
P(\text{path}) &= \mathbf{0.6875}
\end{aligned}$$

**Revise:** [[mathematics/05-probability-statistics/03-probability/02-probability-by-hand|Probability by Hand]].

</details>

## Question 3

### (a) Mean and variance by calculus
<!-- q: open id="f69cc7e9" marks="3" -->

$X$ is a continuous random variable with pdf $f(x)$. Write its mean and its variance as integrals. (3 marks)

<details><summary>Solution</summary>

**Mean (1 mark).** $E(X) = \int_{-\infty}^{\infty}xf(x)\,dx = \mu$.

**Variance (2 marks).** $\operatorname{Var}(X) = \int_{-\infty}^{\infty}(x - \mu)^2f(x)\,dx = \int_{-\infty}^{\infty}x^2f(x)\,dx - \mu^2$. The second form is easier to work out.

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/02-random-variables-by-hand|Random Variables by Hand]].

</details>

### (b) A petrol station's tank
<!-- q: open id="cbbe43d2" marks="10" -->

A petrol station's weekly sales $X$, in units of 10,000 litres, have the pdf $f(x) = 6(x - 2)(3 - x)$ for $2 \le x \le 3$, and 0 elsewhere. The tank is filled once a week. Find the mean and the variance of the sales, and the tank capacity for which the probability of running dry in a week is 5%. (10 marks)

<details><summary>Solution</summary>

**Shift the variable (1 mark).** Let $u = x - 2$, so $u$ runs from 0 to 1 and the pdf is $6u(1 - u) = 6u - 6u^2$.

**Mean (2 marks).**

$$\begin{aligned}
E(u) &= \int_0^1(6u^2 - 6u^3)\,du &&\text{integrate and put the limits in} \\
E(u) &= 2 - 1.5 &&\text{subtract} \\
E(u) &= 0.5
\end{aligned}$$

So $E(X) = 2 + 0.5 = \mathbf{2.5}$, which is 25,000 litres.

**Variance (3 marks).** A shift does not change the variance.

$$\begin{aligned}
E(u^2) &= \int_0^1(6u^3 - 6u^4)\,du &&\text{integrate and put the limits in} \\
E(u^2) &= 1.5 - 1.2 &&\text{subtract} \\
E(u^2) &= 0.3
\end{aligned}$$

$$\begin{aligned}
\operatorname{Var}(X) &= E(u^2) - [E(u)]^2 &&\text{put the values in} \\
\operatorname{Var}(X) &= 0.3 - 0.25 &&\text{subtract} \\
\operatorname{Var}(X) &= \mathbf{0.05}
\end{aligned}$$

**Capacity (4 marks).** Sales must stay below the capacity $c$ with probability 0.95. With $v = c - 2$:

$$\begin{aligned}
F(v) &= \int_0^v(6u - 6u^2)\,du &&\text{integrate} \\
F(v) &= 3v^2 - 2v^3 &&\text{set equal to 0.95} \\
3v^2 - 2v^3 &= 0.95
\end{aligned}$$

Try values of $v$:

| $v$ | $3v^2 - 2v^3$ |
| --- | --- |
| 0.86 | 0.9467 |
| 0.87 | 0.9537 |
| 0.865 | 0.9502 |

So $v \approx 0.865$ and $c = 2.865$ units, which is about **28,650 litres**.

![The pdf of weekly sales, a hump from 2 to 3 with its mean at 2.5. The capacity 2.865 is marked, with 5 percent of the area to its right](../../mathematics/images/geg413-m4-tank.svg)

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/02-random-variables-by-hand|Random Variables by Hand]].

</details>

### (c) Three bulbs in a set of traffic lights
<!-- q: open id="231395d4" marks="7" -->

A bulb's life $X$, in thousands of hours, has the pdf $f(x) = 6\left[0.25 - (x - 1.5)^2\right]$ for $1 \le x \le 2$, and 0 elsewhere. A set of traffic lights has three of these bulbs, and they fail independently. Find the probability that none of them needs replacing in the first 1200 hours. (7 marks)

<details><summary>Solution</summary>

**One bulb (5 marks).** 1200 hours is $x = 1.2$. Let $u = x - 1.5$, so $u$ runs from $-0.3$ to $0.5$.

$$\begin{aligned}
P(X > 1.2) &= 6\int_{-0.3}^{0.5}(0.25 - u^2)\,du &&\text{integrate} \\
P(X > 1.2) &= 6\left[0.25u - \tfrac{u^3}{3}\right]_{-0.3}^{0.5} &&\text{put the limits in} \\
P(X > 1.2) &= 6\left[0.083333 - (-0.066)\right] &&\text{add} \\
P(X > 1.2) &= 6(0.149333) &&\text{multiply} \\
P(X > 1.2) &= 0.896
\end{aligned}$$

**All three (2 marks).**

$$\begin{aligned}
P(\text{none replaced}) &= [P(X > 1.2)]^3 &&\text{put the value in} \\
P(\text{none replaced}) &= 0.896^3 &&\text{work out the power} \\
P(\text{none replaced}) &= \mathbf{0.7193}
\end{aligned}$$

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/05-continuous-distributions-by-hand|Continuous Distributions by Hand]].

</details>

## Question 4

A survey counted the people in five households and the trips they make each day:

| Household size $x$ | 2 | 3 | 4 | 5 | 6 |
| --- | --- | --- | --- | --- | --- |
| Trips a day $y$ | 5 | 7 | 8 | 10 | 10 |

### (a) Measures of error
<!-- q: open id="43b1ab42" marks="2" -->

Mention four measures of error used in linear regression. (2 marks)

<details><summary>Solution</summary>

**Half a mark for each (2 marks):**

1. **SSE**, the sum of squared errors: $\sum(y - \hat y)^2$, what the line leaves unexplained.
2. **SSR**, the regression sum of squares: $\sum(\hat y - \bar y)^2$, what the line explains.
3. **SST**, the total sum of squares: $\sum(y - \bar y)^2 = SSR + SSE$.
4. **Standard error of estimate:** $s_e = \sqrt{SSE/(n - 2)}$, the typical distance of a point from the line.

The mean squared error, $SSE/(n - 2)$, is also accepted.

**Revise:** [[mathematics/05-probability-statistics/05-inference-and-estimation/05-regression-analysis|Regression Analysis]].

</details>

### (b) The assumptions
<!-- q: open id="53851cd5" marks="2" -->

State the assumptions that linear regression makes about the process behind the data. (2 marks)

<details><summary>Solution</summary>

**Half a mark for each (2 marks).** The model is $y = \beta_0 + \beta_1x + \varepsilon$, where $\varepsilon$ is the error.

1. **Linear:** the mean of $y$ lies on a straight line in $x$.
2. **Independent:** one error tells you nothing about another.
3. **Constant variance:** the errors spread equally at every $x$.
4. **Normal:** the errors are normally distributed with mean 0.

**Revise:** [[mathematics/05-probability-statistics/05-inference-and-estimation/05-regression-analysis|Regression Analysis]].

</details>

### (c) Fit the line
<!-- q: open id="634b05ee" marks="4" -->

Fit the linear regression of trips on household size. (4 marks)

<details><summary>Solution</summary>

**Means (1 mark).** $\bar x = 20/5 = 4$ and $\bar y = 40/5 = 8$.

**Sums (1 mark).**

| $x - \bar x$ | $y - \bar y$ | Product | $(x - \bar x)^2$ |
| --- | --- | --- | --- |
| −2 | −3 | 6 | 4 |
| −1 | −1 | 1 | 1 |
| 0 | 0 | 0 | 0 |
| 1 | 2 | 2 | 1 |
| 2 | 2 | 4 | 4 |
| | | $S_{xy} = 13$ | $S_{xx} = 10$ |

**Slope (1 mark).** $b_1 = \dfrac{S_{xy}}{S_{xx}} = \dfrac{13}{10} = 1.3$.

**Intercept (1 mark).**

$$\begin{aligned}
b_0 &= \bar y - b_1\bar x &&\text{put the values in} \\
b_0 &= 8 - 1.3(4) &&\text{multiply} \\
b_0 &= 8 - 5.2 &&\text{subtract} \\
b_0 &= 2.8
\end{aligned}$$

The line is $\hat y = \mathbf{2.8 + 1.3x}$.

![The five households plotted, with the fitted line 2.8 + 1.3x passing close to all of them](../../mathematics/images/geg413-m4-trips.svg)

**Revise:** [[mathematics/05-probability-statistics/05-inference-and-estimation/05-regression-analysis|Regression Analysis]].

</details>

### (d) How good is the fit?
<!-- q: open id="b42ece38" marks="4" -->

Find the coefficient of determination, the standard error of estimate and the standard deviation of $y$. (4 marks)

<details><summary>Solution</summary>

**Sums of squares (1 mark).** $SST = 9 + 1 + 0 + 4 + 4 = 18$. $SSR = b_1^2S_{xx} = 1.69 \times 10 = 16.9$. $SSE = 18 - 16.9 = 1.1$.

**Coefficient of determination (1 mark).** $R^2 = \dfrac{SSR}{SST} = \dfrac{16.9}{18} = \mathbf{0.939}$.

**Standard error of estimate (1 mark).**

$$\begin{aligned}
s_e &= \sqrt{\frac{SSE}{n - 2}} &&\text{put the values in} \\
s_e &= \sqrt{\frac{1.1}{3}} &&\text{divide, then take the root} \\
s_e &= \mathbf{0.606}
\end{aligned}$$

**Standard deviation (1 mark).**

$$\begin{aligned}
s_y &= \sqrt{\frac{SST}{n - 1}} &&\text{put the values in} \\
s_y &= \sqrt{\frac{18}{4}} &&\text{divide, then take the root} \\
s_y &= \mathbf{2.12}
\end{aligned}$$

**Revise:** [[mathematics/05-probability-statistics/05-inference-and-estimation/05-regression-analysis|Regression Analysis]].

</details>

### (e) Validate the model
<!-- q: open id="07ba15b7" marks="2" -->

Test whether the slope is real. The tables give $t = 2.353$ for 3 degrees of freedom at the 5% level. (2 marks)

<details><summary>Solution</summary>

$H_0$: the true slope is 0. The value of $t$ and the decision earn one mark each.

$$\begin{aligned}
t &= \frac{b_1}{s_e/\sqrt{S_{xx}}} &&\text{put the values in} \\
t &= \frac{1.3}{0.6055/\sqrt{10}} &&\text{work out the bottom} \\
t &= \frac{1.3}{0.1915} &&\text{divide} \\
t &= \mathbf{6.79}
\end{aligned}$$

$6.79 > 2.353$, so we reject $H_0$: household size really does affect trips. **The model is valid (2 marks).** The value 2.353 is for a one-sided test. The two-sided value, 3.182, gives the same decision.

**Revise:** [[mathematics/05-probability-statistics/05-inference-and-estimation/05-regression-analysis|Regression Analysis]].

</details>

### (f) Interpret the model
<!-- q: open id="a7305c1f" marks="1" -->

Say in words what the fitted model tells you. (1 mark)

<details><summary>Solution</summary>

**Each extra person adds about 1.3 trips a day (1 mark).** Household size explains about 94% of the variation in trips. The 2.8 has no real meaning, because no household has 0 people.

**Revise:** [[mathematics/05-probability-statistics/05-inference-and-estimation/05-regression-analysis|Regression Analysis]].

</details>

### (g) Customers in a shop
<!-- q: open id="40170fea" marks="5" -->

A shop gets 10 customers an hour on average, at random. Find the probability that (i) at most 8 enter in a given hour, (ii) at most 80 enter in a 10-hour day. Take $\Phi(1.95) = 0.9744$. (5 marks)

<details><summary>Solution</summary>

**(i) Poisson with $\lambda = 10$ (2 marks).** Add the probabilities from 0 to 8:

$$\begin{aligned}
P(X \le 8) &= e^{-10}\sum_{x=0}^{8}\frac{10^x}{x!} &&\text{add the nine terms} \\
P(X \le 8) &= \mathbf{0.3328}
\end{aligned}$$

**(ii) Ten hours (3 marks).** Now $\lambda = 100$, which is large, so use the normal with mean 100 and standard deviation $\sqrt{100} = 10$. The count is a whole number, so go up to 80.5 (the continuity correction).

$$\begin{aligned}
z &= \frac{80.5 - \lambda}{\sqrt\lambda} &&\text{put the value in} \\
z &= \frac{80.5 - 100}{10} &&\text{work it out} \\
z &= -1.95
\end{aligned}$$

$$\begin{aligned}
P(X \le 80) &\approx 1 - \Phi(1.95) &&\text{put the value in} \\
P(X \le 80) &\approx 1 - 0.9744 &&\text{subtract} \\
P(X \le 80) &\approx \mathbf{0.0256}
\end{aligned}$$

The exact Poisson answer is 0.0226. Without the correction the normal gives 0.0228, which is also accepted.

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/04-discrete-distributions-by-hand|Discrete Distributions by Hand]], [[mathematics/05-probability-statistics/05-inference-and-estimation/02-sampling-distributions-by-hand|Sampling Distributions by Hand]].

</details>

## Question 5

### (a) Covariance and correlation
<!-- q: open id="8381fda6" marks="4" -->

Explain covariance and the correlation coefficient. (4 marks)

<details><summary>Solution</summary>

**Covariance (2 marks):** a measure of whether two variables move together. $\operatorname{Cov}(X, Y) = E(XY) - E(X)E(Y)$. It is positive if they tend to rise together and negative if one falls as the other rises. Its size depends on the units.

**Correlation coefficient (2 marks):** the covariance with the units removed. $\rho = \dfrac{\operatorname{Cov}(X, Y)}{\sigma_X\sigma_Y}$. It is always between $-1$ and $1$: $\pm1$ means a perfect straight line, and 0 means no linear relationship.

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/09-covariance-and-correlation|Covariance and Correlation]].

</details>

### (b) The red die and the total
<!-- q: open id="3b04194a" marks="6" -->

A red die and a black die are thrown. $X$ is the score on the red die and $Y$ is the total of both. You are given $E(X) = 3.5$, $E(Y) = 7$, $\sigma_X = 1.71$ and $\sigma_Y = 2.42$. Find the covariance and the correlation coefficient of $X$ and $Y$. (6 marks)

<details><summary>Solution</summary>

**$E(XY)$ (3 marks).** Let $B$ be the black die, so $Y = X + B$. The mean of a squared die score is $E(X^2) = \tfrac{1 + 4 + 9 + 16 + 25 + 36}{6} = \tfrac{91}{6} = 15.167$, and the two dice are independent.

$$\begin{aligned}
E(XY) &= E(X^2) + E(X)E(B) &&\text{put the values in} \\
E(XY) &= 15.167 + 3.5(3.5) &&\text{multiply} \\
E(XY) &= 15.167 + 12.25 &&\text{add} \\
E(XY) &= 27.417
\end{aligned}$$

**Covariance (2 marks).**

$$\begin{aligned}
\operatorname{Cov}(X, Y) &= E(XY) - E(X)E(Y) &&\text{put the values in} \\
\operatorname{Cov}(X, Y) &= 27.417 - 3.5(7) &&\text{multiply} \\
\operatorname{Cov}(X, Y) &= 27.417 - 24.5 &&\text{subtract} \\
\operatorname{Cov}(X, Y) &= \mathbf{2.917}
\end{aligned}$$

**Correlation (1 mark).**

$$\begin{aligned}
\rho &= \frac{\operatorname{Cov}(X, Y)}{\sigma_X\sigma_Y} &&\text{put the values in} \\
\rho &= \frac{2.917}{1.71 \times 2.42} &&\text{work it out} \\
\rho &= \mathbf{0.705}
\end{aligned}$$

With unrounded standard deviations it is $1/\sqrt2 = 0.707$.

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/09-covariance-and-correlation|Covariance and Correlation]].

</details>

### (c) Is the machine as good as claimed?
<!-- q: open id="3c181bdd" marks="10" -->

A machine is claimed to make at most one-sixth defective chips. On its first day it makes 20 chips, and 6 are defective. Can the company reject the claim at the 5% level? (10 marks)

<details><summary>Solution</summary>

**Hypotheses (2 marks).** $H_0$: $p = \tfrac16$, the worst case the claim allows. $H_1$: $p > \tfrac16$.

**Model (1 mark).** If $H_0$ is true, $X \sim \text{Binomial}(20, \tfrac16)$, with mean $20/6 = 3.33$.

**The chance of 6 or more (5 marks).**

| $x$ | 0 | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- | --- |
| $P(X = x)$ | 0.0261 | 0.1043 | 0.1982 | 0.2379 | 0.2022 | 0.1294 |

$$\begin{aligned}
P(X \ge 6) &= 1 - [P(0) + \dots + P(5)] &&\text{put the total in} \\
P(X \ge 6) &= 1 - 0.8982 &&\text{subtract} \\
P(X \ge 6) &= \mathbf{0.1018}
\end{aligned}$$

**Decision (2 marks).** $0.1018 > 0.05$, so the company **cannot reject** the claim. Six defectives is more than expected, but a machine that meets the claim does this badly about 1 day in 10. More chips should be tested.

**Revise:** [[mathematics/05-probability-statistics/05-inference-and-estimation/04-hypothesis-tests-and-decisions|Hypothesis Tests and Decisions]].

</details>

## Question 6

### (a) A function of three variables
<!-- q: open id="db1073c8" marks="5" -->

$\mathbf X = (X_1, X_2, X_3)$ has the joint pdf $f_{\mathbf X}$, and $\mathbf Y = g(\mathbf X)$, where $\mathbf Y$ also has three parts. Show how to find the pdf of $\mathbf Y$. (5 marks)

<details><summary>Solution</summary>

**One-to-one case.**

1. **Invert (1 mark):** write each $x_i$ in terms of $y_1, y_2, y_3$.
2. **Jacobian (1 mark):** find the determinant $J = \dfrac{\partial(x_1, x_2, x_3)}{\partial(y_1, y_2, y_3)}$, the factor by which volume changes.
3. **Substitute (2 marks):** $f_{\mathbf Y}(\mathbf y) = \mathbf{f_{\mathbf X}(\mathbf x(\mathbf y))\,|J|}$.

**Otherwise (1 mark).** If $Y$ is a single number, or the map is not one-to-one, find the cdf $F_Y(y) = P(g(\mathbf X) \le y)$ by integrating $f_{\mathbf X}$ over the region where $g(\mathbf x) \le y$. Then differentiate it.

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/10-functions-of-random-variables|Functions of Random Variables]].

</details>

### (b) The tangent of a random angle
<!-- q: open id="d70a5f6e" marks="5" -->

$X$ is uniform on $(-\pi/2, \pi/2)$. Find the pdf of $Y = \tan X$. (5 marks)

<details><summary>Solution</summary>

**Set up (2 marks).** $f_X(x) = \dfrac1\pi$. The tangent always rises on this interval, so the map is one-to-one, with $x = \tan^{-1}y$ and $\dfrac{dx}{dy} = \dfrac{1}{1 + y^2}$.

**The pdf (3 marks).**

$$\begin{aligned}
f_Y(y) &= f_X(x)\left|\frac{dx}{dy}\right| &&\text{put the two parts in} \\
f_Y(y) &= \frac1\pi \times \frac{1}{1 + y^2} &&\text{multiply} \\
f_Y(y) &= \mathbf{\frac{1}{\pi(1 + y^2)}}
\end{aligned}$$

This holds for every real $y$. It is called the **Cauchy distribution**.

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/10-functions-of-random-variables|Functions of Random Variables]].

</details>

### (c) Three normals combined
<!-- q: open id="b8951ab8" marks="10" -->

$X_1, X_2, X_3$ are independent standard normals. $Y_1 = X_1 + X_2 + X_3$, $Y_2 = X_1 - X_2$ and $Y_3 = X_2 - X_3$. Find the joint pdf of $Y_1, Y_2, Y_3$. (10 marks)

<details><summary>Solution</summary>

**The determinant (3 marks).** Write $\mathbf Y = A\mathbf X$ and expand along the top row:

$$\begin{aligned}
\det A &= \begin{vmatrix} 1 & 1 & 1 \\ 1 & -1 & 0 \\ 0 & 1 & -1 \end{vmatrix} &&\text{expand along the top row} \\
\det A &= 1(1 - 0) - 1(-1 - 0) + 1(1 - 0) &&\text{work out each bracket} \\
\det A &= 1 + 1 + 1 &&\text{add} \\
\det A &= 3
\end{aligned}$$

So $|J| = \dfrac{1}{|\det A|} = \dfrac13$.

**Invert (3 marks).** Solving the three equations gives:

- $x_1 = \tfrac13(y_1 + 2y_2 + y_3)$
- $x_2 = \tfrac13(y_1 - y_2 + y_3)$
- $x_3 = \tfrac13(y_1 - y_2 - 2y_3)$

**Sum of squares (2 marks).** Square each one and add. The terms $y_1y_2$ and $y_1y_3$ cancel:

$$\begin{aligned}
x_1^2 + x_2^2 + x_3^2 &= \tfrac19(3y_1^2 + 6y_2^2 + 6y_3^2 + 6y_2y_3) &&\text{take out 3} \\
x_1^2 + x_2^2 + x_3^2 &= \tfrac13(y_1^2 + 2y_2^2 + 2y_3^2 + 2y_2y_3)
\end{aligned}$$

**The pdf (2 marks).** The joint pdf of the $X$s is $\dfrac{1}{(2\pi)^{3/2}}e^{-(x_1^2 + x_2^2 + x_3^2)/2}$. Put the sum of squares in, and multiply by $|J|$:

$$f(y_1, y_2, y_3) = \mathbf{\frac{1}{3(2\pi)^{3/2}}\exp\left[-\frac16\left(y_1^2 + 2y_2^2 + 2y_3^2 + 2y_2y_3\right)\right]}$$

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/10-functions-of-random-variables|Functions of Random Variables]].

</details>

## About this mock exam

These are the six questions of a real paper, transcribed from a scan that shows no year. It keeps the paper's numbers, its "Question 1 and any three" rule and its 2¼ hours. The marks are ours, at 20 a question, because our copy shows none. Our copy describes the network in Question 2(b) in words, so the mock asks you to draw it. Every number is checked in `scripts/diagrams/geg413_mocks.py`, which also draws the pictures.
