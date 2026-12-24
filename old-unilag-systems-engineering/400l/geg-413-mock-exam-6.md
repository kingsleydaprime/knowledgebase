---
id: 75c128f7-cea9-5d82-9a37-e2bba0bae680
kind: exam
minutes: 150
choose: 5
---

# GEG 413 Mock Exam 6

This is a second full practice paper in the format of the 2025/2026 GEG 413 (Engineering Statistics) exam, with new questions. Together with Mock 5 it covers the topics the past papers left out, and it gives you a second go at regression, networks and decision tables. Take it last. Sit it closed book, on paper, with a calculator, in one go.

**Instructions:** answer **any 5 of the 7 questions**. Each question carries 20 marks, so the paper is out of 100 marks. Time allowed: **2½ hours**, about 30 minutes a question. Keep four significant figures in probabilities. Table values you need are given in the questions. Worked answers open after you submit; mark your working against them honestly.

## Question 1

### (a) Skewness and kurtosis
<!-- q: open id="69a6e181" marks="12" -->

Eight machines had these numbers of stoppages in a week: 1, 2, 2, 3, 3, 3, 4, 6. Find the coefficients of skewness and kurtosis by moments, and say what they tell you about the shape. (12 marks)

<details><summary>Solution</summary>

**Mean (1 mark).** $\bar x = 24/8 = 3$.

**The table (4 marks).** Let $d = x - 3$.

| $x$ | $d$ | $d^2$ | $d^3$ | $d^4$ |
| --- | --- | --- | --- | --- |
| 1 | −2 | 4 | −8 | 16 |
| 2 | −1 | 1 | −1 | 1 |
| 2 | −1 | 1 | −1 | 1 |
| 3 | 0 | 0 | 0 | 0 |
| 3 | 0 | 0 | 0 | 0 |
| 3 | 0 | 0 | 0 | 0 |
| 4 | 1 | 1 | 1 | 1 |
| 6 | 3 | 9 | 27 | 81 |
| **Total** | **0** | **16** | **18** | **100** |

**The moments (2 marks).** Divide each total by 8: $m_2 = 2$, $m_3 = 2.25$ and $m_4 = 12.5$.

**Skewness (2 marks).**

$$\begin{aligned}
g_1 &= \frac{m_3}{m_2^{3/2}} &&\text{put the values in} \\
g_1 &= \frac{2.25}{2^{3/2}} &&\text{work out the power} \\
g_1 &= \frac{2.25}{2.828} &&\text{divide} \\
g_1 &= \mathbf{0.795}
\end{aligned}$$

**Kurtosis (2 marks).**

$$\begin{aligned}
b_2 &= \frac{m_4}{m_2^2} &&\text{put the values in} \\
b_2 &= \frac{12.5}{2^2} &&\text{square} \\
b_2 &= \frac{12.5}{4} &&\text{divide} \\
b_2 &= \mathbf{3.125}
\end{aligned}$$

**Shape (1 mark).** $g_1$ is positive, so the longer tail is on the right, caused by the machine with 6 stoppages. $b_2$ is close to 3, the value for a normal curve, so the tails are about as heavy as a normal curve's.

**Revise:** [[mathematics/05-probability-statistics/02-dispersion-and-cumulative-frequency/02-frequency-tables-by-hand|Frequency Tables by Hand]].

</details>

### (b) A fair histogram
<!-- q: sketch id="97eba9ec" marks="8" -->

The journey times of 45 workers were grouped into classes of different widths:

| Time (minutes) | 0–10 | 10–20 | 20–40 | 40–70 |
| --- | --- | --- | --- | --- |
| Workers | 6 | 14 | 16 | 9 |

Draw a histogram of the times. Show how you found the height of each bar. (8 marks)

<details><summary>Solution</summary>

**Heights (4 marks).** The classes have different widths, so the **area** of a bar must show the frequency. The height is the frequency density, $f$ divided by the class width:

| Class | $f$ | Width | Density |
| --- | --- | --- | --- |
| 0–10 | 6 | 10 | **0.6** |
| 10–20 | 14 | 10 | **1.4** |
| 20–40 | 16 | 20 | **0.8** |
| 40–70 | 9 | 30 | **0.3** |

![A histogram with bars of different widths. Their heights are the frequency densities 0.6, 1.4, 0.8 and 0.3 workers a minute](../../mathematics/images/geg413-m6-density.svg)

**What to check in your drawing (4 marks, 1 each):**

- The side axis says frequency density, not frequency.
- The bars touch, and their widths are 10, 10, 20 and 30.
- The heights are 0.6, 1.4, 0.8 and 0.3.
- The 20–40 bar is lower than the 10–20 bar, although it holds more workers.

**Revise:** [[mathematics/05-probability-statistics/02-dispersion-and-cumulative-frequency/02-frequency-tables-by-hand|Frequency Tables by Hand]].

</details>

## Question 2

### (a) Which factory made it?
<!-- q: open id="a417a43b" marks="10" -->

A shop buys sockets from three factories: 50% from A, 30% from B and 20% from C. Of these, 2%, 3% and 5% are faulty. (i) Find the probability that a socket is faulty. (ii) A socket is faulty. Which factory most likely made it? (10 marks)

<details><summary>Solution</summary>

**(i) (4 marks).** $D$ is "faulty".

$$\begin{aligned}
P(D) &= P(A)P(D \mid A) + P(B)P(D \mid B) + P(C)P(D \mid C) &&\text{put the values in} \\
P(D) &= 0.5(0.02) + 0.3(0.03) + 0.2(0.05) &&\text{multiply} \\
P(D) &= 0.010 + 0.009 + 0.010 &&\text{add} \\
P(D) &= \mathbf{0.029}
\end{aligned}$$

**(ii) Bayes' theorem (5 marks).** Divide each part by the total:

| Factory | Part of $P(D)$ | $P(\text{factory} \mid D)$ |
| --- | --- | --- |
| A | 0.010 | $0.010/0.029 = \mathbf{0.3448}$ |
| B | 0.009 | $0.009/0.029 = \mathbf{0.3103}$ |
| C | 0.010 | $0.010/0.029 = \mathbf{0.3448}$ |

**Answer (1 mark).** **A and C are equally likely.** C makes few of the sockets but has the worst fault rate; A has the best rate but makes the most.

**Revise:** [[mathematics/05-probability-statistics/03-probability/02-probability-by-hand|Probability by Hand]].

</details>

### (b) A water supply
<!-- q: open id="35b8de45" marks="10" -->

A water supply has two pumps in parallel, each working with probability 0.9. They feed one valve in series, which works with probability 0.95. All three are independent. (i) Find the probability that water flows. (ii) No water is flowing. Find the probability that the valve has failed. (10 marks)

<details><summary>Solution</summary>

**(i) The pumps (3 marks).** At least one must work:

$$\begin{aligned}
P(\text{pumps}) &= 1 - P(\text{both fail}) &&\text{put the values in} \\
P(\text{pumps}) &= 1 - (1 - 0.9)(1 - 0.9) &&\text{multiply} \\
P(\text{pumps}) &= 1 - 0.01 &&\text{subtract} \\
P(\text{pumps}) &= 0.99
\end{aligned}$$

**The whole supply (2 marks).**

$$\begin{aligned}
P(\text{flow}) &= P(\text{pumps}) \times P(\text{valve}) &&\text{put the values in} \\
P(\text{flow}) &= 0.99 \times 0.95 &&\text{multiply} \\
P(\text{flow}) &= \mathbf{0.9405}
\end{aligned}$$

**(ii) (5 marks).** $P(\text{no flow}) = 1 - 0.9405 = 0.0595$. If the valve has failed there is certainly no flow, so the overlap of the two events is just "the valve failed", with probability 0.05.

$$\begin{aligned}
P(\text{valve failed} \mid \text{no flow}) &= \frac{P(\text{valve failed})}{P(\text{no flow})} &&\text{put the values in} \\
P(\text{valve failed} \mid \text{no flow}) &= \frac{0.05}{0.0595} &&\text{divide} \\
P(\text{valve failed} \mid \text{no flow}) &= \mathbf{0.8403}
\end{aligned}$$

So check the valve first.

**Revise:** [[mathematics/05-probability-statistics/03-probability/02-probability-by-hand|Probability by Hand]].

</details>

## Question 3

### (a) Two kinds of call
<!-- q: open id="2ea4503e" marks="10" -->

A help desk gets $X$ billing calls and $Y$ technical calls in an hour. They are independent and Poisson, with means 2 and 3. (i) Use moment-generating functions to show that $X + Y$ is Poisson with mean 5. (ii) Find the probability of at most 2 calls in an hour. (10 marks)

<details><summary>Solution</summary>

**(i) (5 marks).** The mgf of a Poisson variable with mean $\lambda$ is $e^{\lambda(e^t - 1)}$. For independent variables, the mgf of the sum is the product:

$$\begin{aligned}
M_{X+Y}(t) &= M_X(t) \times M_Y(t) &&\text{put the two mgfs in} \\
M_{X+Y}(t) &= e^{2(e^t - 1)} \times e^{3(e^t - 1)} &&\text{add the powers} \\
M_{X+Y}(t) &= e^{5(e^t - 1)}
\end{aligned}$$

This is the mgf of a Poisson variable with mean 5. An mgf belongs to only one distribution, so $X + Y$ **is Poisson with mean 5**.

**(ii) (5 marks).**

$$\begin{aligned}
P(X + Y \le 2) &= e^{-\lambda}\left(1 + \lambda + \tfrac{\lambda^2}{2}\right) &&\text{put the value in} \\
P(X + Y \le 2) &= e^{-5}\left(1 + 5 + \tfrac{5^2}{2}\right) &&\text{work out the bracket} \\
P(X + Y \le 2) &= 18.5e^{-5} &&\text{multiply} \\
P(X + Y \le 2) &= \mathbf{0.1247}
\end{aligned}$$

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/03-moment-generating-functions|Moment-Generating Functions]], [[mathematics/05-probability-statistics/04-random-variables-and-distributions/04-discrete-distributions-by-hand|Discrete Distributions by Hand]].

</details>

### (b) Shafts inside their limits
<!-- q: open id="53f4205d" marks="10" -->

The diameter of a shaft is normal with mean 50.00 mm and standard deviation 0.04 mm. (i) A shaft is accepted if it is between 49.92 mm and 50.06 mm. What fraction is accepted? (ii) What upper limit would only 1% of shafts exceed? Take $\Phi(1.5) = 0.9332$, $\Phi(2) = 0.9772$ and $z_{0.01} = 2.326$. (10 marks)

<details><summary>Solution</summary>

**(i) Standardise (3 marks).** $z = \dfrac{x - \mu}{\sigma}$:

- $z_1 = \dfrac{49.92 - 50}{0.04} = -2$
- $z_2 = \dfrac{50.06 - 50}{0.04} = 1.5$

**The fraction (3 marks).**

$$\begin{aligned}
P(-2 < Z < 1.5) &= \Phi(1.5) - \Phi(-2) &&\text{use symmetry} \\
P(-2 < Z < 1.5) &= \Phi(1.5) - [1 - \Phi(2)] &&\text{put the values in} \\
P(-2 < Z < 1.5) &= 0.9332 - [1 - 0.9772] &&\text{work out the bracket} \\
P(-2 < Z < 1.5) &= 0.9332 - 0.0228 &&\text{subtract} \\
P(-2 < Z < 1.5) &= \mathbf{0.9104}
\end{aligned}$$

About 91% are accepted.

**(ii) (4 marks).**

$$\begin{aligned}
x &= \mu + z_{0.01}\sigma &&\text{put the values in} \\
x &= 50 + 2.326(0.04) &&\text{multiply} \\
x &= 50 + 0.093 &&\text{add} \\
x &= \mathbf{50.093}
\end{aligned}$$

The limit is 50.093 mm.

![The normal curve of shaft diameter centred at 50 mm. The accepted part from 49.92 to 50.06 is shaded and holds 0.9104 of the area](../../mathematics/images/geg413-m6-shaft.svg)

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/05-continuous-distributions-by-hand|Continuous Distributions by Hand]].

</details>

## Question 4

The fuel a generator uses was measured at five loads:

| Load $x$ (kW) | 10 | 20 | 30 | 40 | 50 |
| --- | --- | --- | --- | --- | --- |
| Fuel $y$ (litres an hour) | 14 | 19 | 23 | 30 | 34 |

### (a) Fit the line
<!-- q: open id="3737d338" marks="6" -->

Fit the least-squares line of fuel on load. (6 marks)

<details><summary>Solution</summary>

**Means (1 mark).** $\bar x = 150/5 = 30$ and $\bar y = 120/5 = 24$.

**Sums (2 marks).** $S_{xx} = 400 + 100 + 0 + 100 + 400 = 1000$. $S_{xy} = (-20)(-10) + (-10)(-5) + (0)(-1) + (10)(6) + (20)(10) = 510$.

**Slope (1 mark).** $b_1 = \dfrac{S_{xy}}{S_{xx}} = \dfrac{510}{1000} = 0.51$.

**Intercept (2 marks).**

$$\begin{aligned}
b_0 &= \bar y - b_1\bar x &&\text{put the values in} \\
b_0 &= 24 - 0.51(30) &&\text{multiply} \\
b_0 &= 24 - 15.3 &&\text{subtract} \\
b_0 &= 8.7
\end{aligned}$$

The line is $\hat y = \mathbf{8.7 + 0.51x}$.

![The five points of fuel against load with the fitted line 8.7 + 0.51x running through them](../../mathematics/images/geg413-m6-fuel.svg)

**Revise:** [[mathematics/05-probability-statistics/05-inference-and-estimation/05-regression-analysis|Regression Analysis]].

</details>

### (b) How good is the fit?
<!-- q: open id="32af57d1" marks="6" -->

The least-squares line is $\hat y = 8.7 + 0.51x$. Find the coefficient of determination and the standard error of estimate. (6 marks)

<details><summary>Solution</summary>

**Sums of squares (2 marks).** $SST = 100 + 25 + 1 + 36 + 100 = 262$. $SSR = b_1^2S_{xx} = 0.2601 \times 1000 = 260.1$. $SSE = 262 - 260.1 = 1.9$.

**Coefficient of determination (2 marks).** $R^2 = \dfrac{SSR}{SST} = \dfrac{260.1}{262} = \mathbf{0.993}$.

**Standard error of estimate (2 marks).**

$$\begin{aligned}
s_e &= \sqrt{\frac{SSE}{n - 2}} &&\text{put the values in} \\
s_e &= \sqrt{\frac{1.9}{3}} &&\text{divide, then take the root} \\
s_e &= \mathbf{0.796}
\end{aligned}$$

**Revise:** [[mathematics/05-probability-statistics/05-inference-and-estimation/05-regression-analysis|Regression Analysis]].

</details>

### (c) Is the slope real?
<!-- q: open id="e923910e" marks="5" -->

The slope is 0.51, the standard error of estimate is 0.796 and $S_{xx} = 1000$. Test at the 5% level whether the true slope is 0. Take $t_{0.025}(3) = 3.182$. (5 marks)

<details><summary>Solution</summary>

**Hypotheses (1 mark).** $H_0$: $\beta_1 = 0$. $H_1$: $\beta_1 \ne 0$.

**Test value (3 marks).**

$$\begin{aligned}
t &= \frac{b_1}{s_e/\sqrt{S_{xx}}} &&\text{put the values in} \\
t &= \frac{0.51}{0.796/\sqrt{1000}} &&\text{work out the bottom} \\
t &= \frac{0.51}{0.02517} &&\text{divide} \\
t &= \mathbf{20.3}
\end{aligned}$$

**Decision (1 mark).** $20.3 > 3.182$, so we **reject** $H_0$: fuel use really does rise with load.

**Revise:** [[mathematics/05-probability-statistics/05-inference-and-estimation/05-regression-analysis|Regression Analysis]].

</details>

### (d) Use the line with care
<!-- q: open id="7d06969c" marks="3" -->

The line $\hat y = 8.7 + 0.51x$ was fitted to loads from 10 to 50 kW. Predict the fuel used at 35 kW. Why should you not use the line at 120 kW? (3 marks)

<details><summary>Solution</summary>

**At 35 kW (2 marks).**

$$\begin{aligned}
\hat y &= 8.7 + 0.51x &&\text{put the value in} \\
\hat y &= 8.7 + 0.51(35) &&\text{multiply} \\
\hat y &= 8.7 + 17.85 &&\text{add} \\
\hat y &= \mathbf{26.55}
\end{aligned}$$

That is 26.55 litres an hour.

**At 120 kW (1 mark).** It is far outside the loads measured. We have no evidence that the line stays straight there.

**Revise:** [[mathematics/05-probability-statistics/05-inference-and-estimation/05-regression-analysis|Regression Analysis]].

</details>

## Question 5

### (a) Do the batteries last as claimed?
<!-- q: open id="f468919a" marks="10" -->

A maker claims that its batteries last 50 hours on average. Nine batteries last 47 hours on average, with a sample standard deviation of 4.5 hours. Test at the 5% level whether the true mean is below 50. Battery life is normal. Take $t_{0.05}(8) = 1.860$. (10 marks)

<details><summary>Solution</summary>

**Hypotheses (2 marks).** $H_0$: $\mu = 50$. $H_1$: $\mu < 50$.

**Which test (1 mark).** $\sigma$ is not known and $n$ is small, so use $t$ with $9 - 1 = 8$ degrees of freedom.

**Test value (4 marks).**

$$\begin{aligned}
t &= \frac{\bar x - \mu_0}{s/\sqrt n} &&\text{put the values in} \\
t &= \frac{47 - 50}{4.5/\sqrt9} &&\text{work out top and bottom} \\
t &= \frac{-3}{1.5} &&\text{divide} \\
t &= \mathbf{-2}
\end{aligned}$$

**Decision (3 marks).** The test is on the left side, so reject $H_0$ if $t < -1.860$. $-2 < -1.860$, so we **reject** $H_0$. The batteries last less than 50 hours on average. The result is close to the limit, so a larger sample would be wise.

**Revise:** [[mathematics/05-probability-statistics/05-inference-and-estimation/04-hypothesis-tests-and-decisions|Hypothesis Tests and Decisions]], [[mathematics/05-probability-statistics/05-inference-and-estimation/02-sampling-distributions-by-hand|Sampling Distributions by Hand]].

</details>

### (b) The errors in a delivery check
<!-- q: open id="4f9dc2ff" marks="10" -->

A courier says that 10% of its deliveries are late. You check 20 deliveries, and reject the claim if 5 or more are late. (i) Find the probability of a Type I error. (ii) Find the probability of a Type II error if 30% are really late. (iii) What could you do to make both smaller? (10 marks)

<details><summary>Solution</summary>

**(i) (4 marks).** Reject although $p = 0.1$ is true, with $X \sim \text{Binomial}(20, 0.1)$:

| $x$ | 0 | 1 | 2 | 3 | 4 |
| --- | --- | --- | --- | --- | --- |
| $P(X = x)$ | 0.1216 | 0.2702 | 0.2852 | 0.1901 | 0.0898 |

$$\begin{aligned}
\alpha &= 1 - P(X \le 4 \mid p = 0.1) &&\text{put the total in} \\
\alpha &= 1 - 0.9568 &&\text{subtract} \\
\alpha &= \mathbf{0.0432}
\end{aligned}$$

**(ii) (4 marks).** Keep the claim although $p = 0.3$, with $X \sim \text{Binomial}(20, 0.3)$:

| $x$ | 0 | 1 | 2 | 3 | 4 |
| --- | --- | --- | --- | --- | --- |
| $P(X = x)$ | 0.0008 | 0.0068 | 0.0278 | 0.0716 | 0.1304 |

$$\begin{aligned}
\beta &= P(X \le 4 \mid p = 0.3) &&\text{add the five probabilities} \\
\beta &= \mathbf{0.2375}
\end{aligned}$$

**(iii) (2 marks).** Check more deliveries. With 20, moving the cut-off makes one error smaller and the other bigger; only a larger sample can make both smaller.

**Revise:** [[mathematics/05-probability-statistics/05-inference-and-estimation/04-hypothesis-tests-and-decisions|Hypothesis Tests and Decisions]].

</details>

## Question 6

### (a) From a uniform to a chi-square
<!-- q: open id="9607aa68" marks="10" -->

$X$ is uniform on $(0, 1)$. Find the pdf of $Y = -2\ln X$, and name its distribution. (10 marks)

<details><summary>Solution</summary>

**The range (1 mark).** As $X$ goes from 1 down to 0, $Y$ goes from 0 up to infinity, so $y > 0$.

**Invert (3 marks).**

$$\begin{aligned}
y &= -2\ln x &&\text{divide both sides by minus 2} \\
-\frac y2 &= \ln x &&\text{raise e to both sides} \\
e^{-y/2} &= x
\end{aligned}$$

**Stretching factor (2 marks).** $\left|\dfrac{dx}{dy}\right| = \tfrac12e^{-y/2}$.

**The pdf (2 marks).** $f_X(x) = 1$ on $(0, 1)$:

$$\begin{aligned}
f_Y(y) &= f_X(x)\left|\frac{dx}{dy}\right| &&\text{put the two parts in} \\
f_Y(y) &= 1 \times \tfrac12e^{-y/2} &&\text{multiply} \\
f_Y(y) &= \mathbf{\tfrac12e^{-y/2}}
\end{aligned}$$

**Name it (2 marks).** It is exponential with rate $\tfrac12$. That is also a gamma with $\alpha = 1$ and $\lambda = \tfrac12$, which is the **chi-square distribution with 2 degrees of freedom**.

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/10-functions-of-random-variables|Functions of Random Variables]], [[mathematics/05-probability-statistics/04-random-variables-and-distributions/08-the-gamma-distribution|The Gamma Distribution]].

</details>

### (b) A success rate, with and without a prior
<!-- q: open id="e2a185d9" marks="10" -->

A new valve passes a test with unknown probability $p$. The prior for $p$ is uniform on $(0, 1)$. Out of 8 valves, 6 pass. (i) Find the posterior pdf of $p$. (ii) Find the Bayes estimate (the posterior mean). (iii) Compare it with the maximum likelihood estimate. You may use $\int_0^1p^a(1 - p)^b\,dp = \dfrac{a!\,b!}{(a + b + 1)!}$. (10 marks)

<details><summary>Solution</summary>

**(i) (5 marks).** The posterior is proportional to likelihood times prior: $p^6(1 - p)^2 \times 1$. The area must be 1, so divide by

$$\begin{aligned}
\int_0^1p^6(1 - p)^2\,dp &= \frac{6!\,2!}{9!} &&\text{work out the factorials} \\
\int_0^1p^6(1 - p)^2\,dp &= \frac{1}{252}
\end{aligned}$$

So $f(p \mid \text{data}) = \mathbf{252\,p^6(1 - p)^2}$ for $0 < p < 1$.

**(ii) (3 marks).**

$$\begin{aligned}
p_B &= 252\int_0^1p^7(1 - p)^2\,dp &&\text{use the given integral} \\
p_B &= 252 \times \frac{7!\,2!}{10!} &&\text{work out the factorials} \\
p_B &= 252 \times \frac{1}{360} &&\text{divide} \\
p_B &= \mathbf{0.7}
\end{aligned}$$

It matches the short formula $\dfrac{m + 1}{n + 2} = \dfrac{7}{10}$.

**(iii) (2 marks).** The maximum likelihood estimate is $6/8 = \mathbf{0.75}$. The Bayes estimate is pulled towards $\tfrac12$, the mean of the prior. With more data the two would get closer.

![The posterior pdf of p, a hump leaning to the right. The maximum likelihood estimate 0.75 is at its top and the Bayes estimate 0.7 is a little to the left](../../mathematics/images/geg413-m6-posterior.svg)

**Revise:** [[mathematics/05-probability-statistics/05-inference-and-estimation/03-estimation-mle-and-bayes|Estimation: Maximum Likelihood and Bayes]].

</details>

## Question 7

A company must choose a generator before it knows how high demand will be. The payoffs are in thousands of naira a day:

| Generator | Low demand | Medium demand | High demand |
| --- | --- | --- | --- |
| Small | 40 | 40 | 40 |
| Medium | 20 | 60 | 60 |
| Large | −30 | 50 | 110 |

### (a) When the probabilities are known
<!-- q: open id="c888ef02" marks="12" -->

The probabilities of low, medium and high demand are 0.3, 0.5 and 0.2. (i) Which generator has the best expected payoff? (ii) What is the most the company should pay for a perfect forecast of demand? (12 marks)

<details><summary>Solution</summary>

**(i) (7 marks: 2 for each generator and 1 for the choice).** The expected payoff is $\text{EMV} = \sum p_jx_j$.

$$\begin{aligned}
\text{EMV}(\text{small}) &= \sum p_jx_j &&\text{put the values in} \\
\text{EMV}(\text{small}) &= 0.3(40) + 0.5(40) + 0.2(40) &&\text{multiply} \\
\text{EMV}(\text{small}) &= 12 + 20 + 8 &&\text{add} \\
\text{EMV}(\text{small}) &= 40
\end{aligned}$$

$$\begin{aligned}
\text{EMV}(\text{medium}) &= \sum p_jx_j &&\text{put the values in} \\
\text{EMV}(\text{medium}) &= 0.3(20) + 0.5(60) + 0.2(60) &&\text{multiply} \\
\text{EMV}(\text{medium}) &= 6 + 30 + 12 &&\text{add} \\
\text{EMV}(\text{medium}) &= \mathbf{48}
\end{aligned}$$

$$\begin{aligned}
\text{EMV}(\text{large}) &= \sum p_jx_j &&\text{put the values in} \\
\text{EMV}(\text{large}) &= 0.3(-30) + 0.5(50) + 0.2(110) &&\text{multiply} \\
\text{EMV}(\text{large}) &= -9 + 25 + 22 &&\text{add} \\
\text{EMV}(\text{large}) &= 38
\end{aligned}$$

Choose the **medium** generator.

**(ii) (5 marks).** With a perfect forecast (perfect information, PI), you pick the best generator for each level of demand: 40, 60 and 110.

$$\begin{aligned}
\text{EV with PI} &= \sum p_j \times \text{best payoff}_j &&\text{put the values in} \\
\text{EV with PI} &= 0.3(40) + 0.5(60) + 0.2(110) &&\text{multiply} \\
\text{EV with PI} &= 12 + 30 + 22 &&\text{add} \\
\text{EV with PI} &= 64
\end{aligned}$$

The expected value of perfect information (EVPI) is the gain over the best choice without it:

$$\begin{aligned}
\text{EVPI} &= \text{EV with PI} - \text{best EMV} &&\text{put the values in} \\
\text{EVPI} &= 64 - 48 &&\text{subtract} \\
\text{EVPI} &= \mathbf{16}
\end{aligned}$$

The most a forecast is worth is ₦16,000 a day.

![Bars of the expected payoff in thousands of naira a day: small 40, medium 48, large 38. The medium generator is best](../../mathematics/images/geg413-m6-payoff.svg)

**Revise:** [[operations-research/15-payoff-tables-by-hand|Payoff Tables by Hand]].

</details>

### (b) When the probabilities are unknown
<!-- q: open id="e9dba7d5" marks="8" -->

Suppose the probabilities are not known. Which generator would you choose by (i) the maximin rule, (ii) the minimax regret rule? (8 marks)

<details><summary>Solution</summary>

**(i) Maximin (3 marks).** The worst payoffs are 40 (small), 20 (medium) and −30 (large). The best of these is 40, so choose the **small** generator.

**(ii) Minimax regret (5 marks).** Regret is the best payoff in the column minus the payoff you got. The best in each column are 40, 60 and 110.

| Generator | Low | Medium | High | Largest regret |
| --- | --- | --- | --- | --- |
| Small | 0 | 20 | 70 | 70 |
| Medium | 20 | 0 | 50 | **50** |
| Large | 70 | 10 | 0 | 70 |

The smallest of the largest regrets is 50, so choose the **medium** generator.

**Revise:** [[operations-research/15-payoff-tables-by-hand|Payoff Tables by Hand]].

</details>

## About this mock exam

The format (2½ hours, any five of seven, 20 marks each) follows the 2025/2026 paper. The questions are ours. Between them, Mocks 5 and 6 test the outline topics that the past papers left out. Every number is checked in `scripts/diagrams/geg413_mocks.py`, which also draws the pictures.
