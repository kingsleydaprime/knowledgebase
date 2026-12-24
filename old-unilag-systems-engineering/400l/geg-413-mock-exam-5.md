---
id: 43b3fbe8-1674-5e76-9eaa-20555f53d5a9
kind: exam
minutes: 150
choose: 5
---

# GEG 413 Mock Exam 5

This is a full practice paper in the format of the 2025/2026 GEG 413 (Engineering Statistics) exam, with new questions. It leans on the topics the past papers left out: grouped data, the multinomial, the gamma and chi-square distributions, confidence intervals and the $F$ test for two variances. Take it after Mocks 1 to 4. Sit it closed book, on paper, with a calculator, in one go.

**Instructions:** answer **any 5 of the 7 questions**. Each question carries 20 marks, so the paper is out of 100 marks. Time allowed: **2½ hours**, about 30 minutes a question. Keep four significant figures in probabilities. Table values you need are given in the questions. Worked answers open after you submit; mark your working against them honestly.

## Question 1

Forty concrete cubes were crushed, and their strengths were grouped:

| Strength (MPa) | 20–25 | 25–30 | 30–35 | 35–40 | 40–45 |
| --- | --- | --- | --- | --- | --- |
| Number of cubes | 4 | 10 | 14 | 8 | 4 |

### (a) Mean and standard deviation
<!-- q: open id="0211c57a" marks="8" -->

Estimate the mean and the standard deviation of the strengths. (8 marks)

<details><summary>Solution</summary>

**The working table (4 marks).** Use the middle $m$ of each class.

| Class | $m$ | $f$ | $fm$ | $fm^2$ |
| --- | --- | --- | --- | --- |
| 20–25 | 22.5 | 4 | 90 | 2025 |
| 25–30 | 27.5 | 10 | 275 | 7562.5 |
| 30–35 | 32.5 | 14 | 455 | 14787.5 |
| 35–40 | 37.5 | 8 | 300 | 11250 |
| 40–45 | 42.5 | 4 | 170 | 7225 |
| **Total** | | **40** | **1290** | **42850** |

**Mean (2 marks).**

$$\begin{aligned}
\bar x &= \frac{\sum fm}{n} &&\text{put the values in} \\
\bar x &= \frac{1290}{40} &&\text{divide} \\
\bar x &= \mathbf{32.25}
\end{aligned}$$

**Standard deviation (2 marks).**

$$\begin{aligned}
s &= \sqrt{\frac{\sum fm^2}{n} - \bar x^2} &&\text{put the values in} \\
s &= \sqrt{\frac{42850}{40} - 32.25^2} &&\text{divide, and square} \\
s &= \sqrt{1071.25 - 1040.0625} &&\text{subtract} \\
s &= \sqrt{31.1875} &&\text{take the root} \\
s &= \mathbf{5.585}
\end{aligned}$$

Both are in MPa. They are estimates, because we don't know where each cube falls inside its class.

**Revise:** [[mathematics/05-probability-statistics/02-dispersion-and-cumulative-frequency/02-frequency-tables-by-hand|Frequency Tables by Hand]].

</details>

### (b) Median and mode
<!-- q: open id="30172730" marks="6" -->

Estimate the median and the mode. (6 marks)

<details><summary>Solution</summary>

**Median (3 marks).** Half of 40 is 20. The first two classes hold 14 cubes, so the 20th is in 30–35. $L$ is the lower end of that class, $c$ the count before it, $f$ its frequency and $w$ its width.

$$\begin{aligned}
\text{median} &= L + \frac{n/2 - c}{f} \times w &&\text{put the values in} \\
\text{median} &= 30 + \frac{20 - 14}{14} \times 5 &&\text{work out the fraction} \\
\text{median} &= 30 + 2.143 &&\text{add} \\
\text{median} &= \mathbf{32.14}
\end{aligned}$$

**Mode (3 marks).** The tallest class is 30–35. It beats the class before by $d_1 = 14 - 10 = 4$ and the class after by $d_2 = 14 - 8 = 6$.

$$\begin{aligned}
\text{mode} &= L + \frac{d_1}{d_1 + d_2} \times w &&\text{put the values in} \\
\text{mode} &= 30 + \frac{4}{4 + 6} \times 5 &&\text{work out the fraction} \\
\text{mode} &= 30 + 2 &&\text{add} \\
\text{mode} &= \mathbf{32}
\end{aligned}$$

**Revise:** [[mathematics/05-probability-statistics/02-dispersion-and-cumulative-frequency/02-frequency-tables-by-hand|Frequency Tables by Hand]].

</details>

### (c) Draw the ogive
<!-- q: sketch id="65084646" marks="6" -->

Draw the cumulative frequency curve (ogive) of the strengths, and show how to read the median from it. (6 marks)

<details><summary>Solution</summary>

![The ogive of cube strength: points at 0, 4, 14, 28, 36 and 40 above 20, 25, 30, 35, 40 and 45 MPa. A dashed line runs across from 20 cubes and down to about 32.1 MPa](../../mathematics/images/geg413-m5-ogive.svg)

**What to check in your drawing:**

- Strength is along the bottom and cumulative frequency is up the side (1 mark).
- The points sit above the **upper** end of each class: (25, 4), (30, 14), (35, 28), (40, 36), (45, 40) (3 marks).
- The curve starts at (20, 0) and never goes down (1 mark).
- A line goes across from 20 cubes, then down to about 32 MPa (1 mark).

**Revise:** [[mathematics/05-probability-statistics/02-dispersion-and-cumulative-frequency/02-frequency-tables-by-hand|Frequency Tables by Hand]].

</details>

## Question 2

A tyre inspector grades each used tyre as good (probability 0.8), needing repair (0.15) or scrap (0.05). The tyres are independent, and 8 are inspected.

### (a) One exact mix
<!-- q: open id="946fba84" marks="8" -->

Find the probability of 6 good tyres, 1 needing repair and 1 scrap. (8 marks)

<details><summary>Solution</summary>

**Model (2 marks).** Each trial has more than two outcomes, so this is the **multinomial** distribution.

**Working (6 marks).**

$$\begin{aligned}
P &= \frac{n!}{x_1!\,x_2!\,x_3!}\,p_1^{x_1}p_2^{x_2}p_3^{x_3} &&\text{put the values in} \\
P &= \frac{8!}{6!\,1!\,1!}(0.8)^6(0.15)^1(0.05)^1 &&\text{work out the factorials} \\
P &= 56(0.8)^6(0.15)(0.05) &&\text{work out the power} \\
P &= 56(0.262144)(0.15)(0.05) &&\text{multiply} \\
P &= \mathbf{0.1101}
\end{aligned}$$

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/07-the-multinomial-distribution|The Multinomial Distribution]].

</details>

### (b) Mean, variance and covariance
<!-- q: open id="9cc24862" marks="6" -->

Find the mean and variance of the number needing repair, and the covariance of the number needing repair and the number scrapped. Why is the covariance negative? (6 marks)

<details><summary>Solution</summary>

**Mean (1 mark).** $np_2 = 8 \times 0.15 = \mathbf{1.2}$.

**Variance (2 marks).**

$$\begin{aligned}
\operatorname{Var}(X_2) &= np_2(1 - p_2) &&\text{put the values in} \\
\operatorname{Var}(X_2) &= 8(0.15)(0.85) &&\text{multiply} \\
\operatorname{Var}(X_2) &= \mathbf{1.02}
\end{aligned}$$

**Covariance (2 marks).**

$$\begin{aligned}
\operatorname{Cov}(X_2, X_3) &= -np_2p_3 &&\text{put the values in} \\
\operatorname{Cov}(X_2, X_3) &= -8(0.15)(0.05) &&\text{multiply} \\
\operatorname{Cov}(X_2, X_3) &= \mathbf{-0.06}
\end{aligned}$$

**Why negative (1 mark).** There are only 8 tyres, so more in one grade leaves fewer for the others.

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/07-the-multinomial-distribution|The Multinomial Distribution]].

</details>

### (c) At least one scrap tyre
<!-- q: open id="14c2a525" marks="6" -->

Find the probability that at least one tyre is scrap. (6 marks)

<details><summary>Solution</summary>

**Model (2 marks).** One grade on its own is binomial: scrap or not scrap, so $X_3 \sim \text{Binomial}(8, 0.05)$.

**Working (4 marks).**

$$\begin{aligned}
P(X_3 \ge 1) &= 1 - (1 - p_3)^8 &&\text{put the value in} \\
P(X_3 \ge 1) &= 1 - 0.95^8 &&\text{work out the power} \\
P(X_3 \ge 1) &= 1 - 0.6634 &&\text{subtract} \\
P(X_3 \ge 1) &= \mathbf{0.3366}
\end{aligned}$$

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/07-the-multinomial-distribution|The Multinomial Distribution]], [[mathematics/05-probability-statistics/04-random-variables-and-distributions/04-discrete-distributions-by-hand|Discrete Distributions by Hand]].

</details>

## Question 3

### (a) The gamma function
<!-- q: open id="a4a40d4c" marks="4" -->

Find $\Gamma(4.5)$, given that $\Gamma(0.5) = \sqrt\pi$. (4 marks)

<details><summary>Solution</summary>

Use $\Gamma(\alpha) = (\alpha - 1)\Gamma(\alpha - 1)$ until you reach 0.5. **Setting up is worth 2 marks and the answer 2 marks (4 marks).**

$$\begin{aligned}
\Gamma(4.5) &= 3.5 \times 2.5 \times 1.5 \times 0.5 \times \Gamma(0.5) &&\text{multiply the numbers} \\
\Gamma(4.5) &= 6.5625 \times \Gamma(0.5) &&\text{put the given value in} \\
\Gamma(4.5) &= 6.5625\sqrt\pi &&\text{work it out} \\
\Gamma(4.5) &= \mathbf{11.63}
\end{aligned}$$

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/08-the-gamma-distribution|The Gamma Distribution]].

</details>

### (b) Waiting for the third breakdown
<!-- q: open id="70abb0d2" marks="10" -->

A generator breaks down at random, 0.5 times a week on average. A spare part lasts until the third breakdown. (i) Name the distribution of the time $T$ until the third breakdown. (ii) Find its mean and variance. (iii) Find the probability that the part lasts more than 4 weeks. (10 marks)

<details><summary>Solution</summary>

**(i) (2 marks).** $T$ is **gamma**, with shape $\alpha = 3$ and rate $\lambda = 0.5$ a week.

**(ii) (3 marks).**

$$\begin{aligned}
E(T) &= \frac{\alpha}{\lambda} &&\text{put the values in} \\
E(T) &= \frac{3}{0.5} &&\text{divide} \\
E(T) &= \mathbf{6}
\end{aligned}$$

$$\begin{aligned}
\operatorname{Var}(T) &= \frac{\alpha}{\lambda^2} &&\text{put the values in} \\
\operatorname{Var}(T) &= \frac{3}{0.25} &&\text{divide} \\
\operatorname{Var}(T) &= \mathbf{12}
\end{aligned}$$

The mean is 6 weeks, and the variance is 12 weeks squared.

**(iii) (5 marks).** The third breakdown comes after 4 weeks if there are 0, 1 or 2 breakdowns in those 4 weeks. The number in 4 weeks is Poisson with mean $0.5 \times 4 = 2$.

$$\begin{aligned}
P(T > 4) &= e^{-m}\left(1 + m + \tfrac{m^2}{2}\right) &&\text{put m = 2 in} \\
P(T > 4) &= e^{-2}\left(1 + 2 + \tfrac{2^2}{2}\right) &&\text{work out the bracket} \\
P(T > 4) &= 5e^{-2} &&\text{multiply} \\
P(T > 4) &= \mathbf{0.6767}
\end{aligned}$$

![The gamma pdf of the time to the third breakdown, highest at 4 weeks with its mean at 6. The area to the right of 4 weeks, 0.6767, is shaded](../../mathematics/images/geg413-m5-wait.svg)

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/08-the-gamma-distribution|The Gamma Distribution]], [[mathematics/05-probability-statistics/04-random-variables-and-distributions/04-discrete-distributions-by-hand|Discrete Distributions by Hand]].

</details>

### (c) How large can a sample variance get?
<!-- q: open id="f6f285fd" marks="6" -->

A filling machine has $\sigma^2 = 9$ ml². A sample of 16 bottles is measured. Find the value that the sample variance $S^2$ exceeds with a probability of only 5%. Take $\chi^2_{0.05}(15) = 25.00$. (6 marks)

<details><summary>Solution</summary>

**The distribution (2 marks).** $\dfrac{(n - 1)S^2}{\sigma^2}$ has a chi-square distribution with $n - 1 = 15$ degrees of freedom.

**Working (4 marks).**

$$\begin{aligned}
\frac{(n - 1)S^2}{\sigma^2} &= \chi^2_{0.05} &&\text{put the values in} \\
\frac{15S^2}{9} &= 25.00 &&\text{multiply both sides by 9} \\
15S^2 &= 225 &&\text{divide both sides by 15} \\
S^2 &= \mathbf{15.0}
\end{aligned}$$

A sample variance above 15 ml² would be a sign that the machine has become less steady.

**Revise:** [[mathematics/05-probability-statistics/05-inference-and-estimation/02-sampling-distributions-by-hand|Sampling Distributions by Hand]].

</details>

## Question 4

Sixteen cables from maker A have a mean breaking load of 84 kN with a sample standard deviation of 6 kN. Eleven cables from maker B have a sample standard deviation of 4 kN. Breaking loads are normal.

### (a) A confidence interval
<!-- q: open id="4a9450ff" marks="8" -->

Find a 95% confidence interval for the mean breaking load of maker A's cables. Take $t_{0.025}(15) = 2.131$. (8 marks)

<details><summary>Solution</summary>

**Which distribution (2 marks).** $\sigma$ is not known and the sample is small, so use $t$ with $16 - 1 = 15$ degrees of freedom.

**Margin (4 marks).**

$$\begin{aligned}
E &= t_{0.025} \times \frac{s}{\sqrt n} &&\text{put the values in} \\
E &= 2.131 \times \frac{6}{\sqrt{16}} &&\text{work out the fraction} \\
E &= 2.131 \times 1.5 &&\text{multiply} \\
E &= 3.20
\end{aligned}$$

**Interval (2 marks).** $84 - 3.20 = 80.80$ and $84 + 3.20 = 87.20$, so it runs from **80.80 kN to 87.20 kN**.

**Revise:** [[mathematics/05-probability-statistics/05-inference-and-estimation/02-sampling-distributions-by-hand|Sampling Distributions by Hand]], [[mathematics/05-probability-statistics/05-inference-and-estimation/01-inference|Inference and Estimation]].

</details>

### (b) Which maker is less steady?
<!-- q: open id="00d12a5d" marks="8" -->

Test at the 5% level whether maker A's loads vary more than maker B's. Take $F_{0.05}(15, 10) = 2.85$. (8 marks)

<details><summary>Solution</summary>

**Hypotheses (2 marks).** $H_0$: $\sigma_A^2 = \sigma_B^2$. $H_1$: $\sigma_A^2 > \sigma_B^2$.

**Test value (4 marks).** The larger variance goes on top.

$$\begin{aligned}
F &= \frac{s_A^2}{s_B^2} &&\text{put the values in} \\
F &= \frac{6^2}{4^2} &&\text{square} \\
F &= \frac{36}{16} &&\text{divide} \\
F &= \mathbf{2.25}
\end{aligned}$$

The degrees of freedom are $16 - 1 = 15$ and $11 - 1 = 10$.

**Decision (2 marks).** $2.25 < 2.85$, so we **do not reject** $H_0$. The samples do not show that A varies more.

**Revise:** [[mathematics/05-probability-statistics/05-inference-and-estimation/02-sampling-distributions-by-hand|Sampling Distributions by Hand]].

</details>

### (c) What 95% means
<!-- q: open id="43d5f49a" marks="4" -->

A manager says, "There is a 95% probability that the true mean is inside the interval we just worked out." What is wrong with this, and what does 95% really describe? (4 marks)

<details><summary>Solution</summary>

**What is wrong (2 marks).** The true mean is a fixed number, not a random one. Once the interval is worked out, the mean is either inside it or not.

**What 95% describes (2 marks).** It describes the method. If we took many samples and built an interval from each, about 95% of those intervals would contain the true mean.

**Revise:** [[mathematics/05-probability-statistics/05-inference-and-estimation/01-inference|Inference and Estimation]].

</details>

## Question 5

Three assembly lines were timed. The figures are minutes per unit:

| Line | Times |
| --- | --- |
| A | 12, 14, 13 |
| B | 16, 18, 17, 17 |
| C | 13, 15, 14 |

### (a) Do the lines differ?
<!-- q: open id="97c5a473" marks="14" -->

Use ANOVA to test at the 5% level whether the three mean times are equal. Take $F_{0.05}(2, 7) = 4.74$. (14 marks)

<details><summary>Solution</summary>

**Hypotheses (1 mark).** $H_0$: the three means are equal. $H_1$: at least one is different.

**Totals (2 marks).** $T_A = 39$, $T_B = 68$, $T_C = 42$, so $T = 149$ from $N = 10$ units.

**Correction (2 marks).** $CF = \dfrac{T^2}{N} = \dfrac{149^2}{10} = 2220.1$.

**Total sum of squares (2 marks).** The squares of all ten times add up to 2257.

$$\begin{aligned}
SST &= \sum x^2 - CF &&\text{put the values in} \\
SST &= 2257 - 2220.1 &&\text{subtract} \\
SST &= 36.9
\end{aligned}$$

**Between the lines (3 marks).** The lines have different sizes, so divide each squared total by its own size:

$$\begin{aligned}
SSB &= \frac{T_A^2}{3} + \frac{T_B^2}{4} + \frac{T_C^2}{3} - CF &&\text{put the values in} \\
SSB &= \frac{39^2}{3} + \frac{68^2}{4} + \frac{42^2}{3} - 2220.1 &&\text{work out each fraction} \\
SSB &= 507 + 1156 + 588 - 2220.1 &&\text{add, then subtract} \\
SSB &= 30.9
\end{aligned}$$

**ANOVA table (3 marks).** $SSW = SST - SSB = 36.9 - 30.9 = 6.0$.

| Source | Sum of squares | df | Mean square | $F$ |
| --- | --- | --- | --- | --- |
| Between | 30.9 | 2 | 15.45 | $15.45 / 0.857 = \mathbf{18.0}$ |
| Within | 6.0 | 7 | 0.857 | |
| Total | 36.9 | 9 | | |

**Decision (1 mark).** $18.0 > 4.74$, so we **reject** $H_0$: the lines do not all have the same mean time.

![The ten times plotted by line, with the line means marked at 13, 17 and 14. Line B sits well above the other two, and the points inside each line are close together](../../mathematics/images/geg413-m5-anova.svg)

**Revise:** [[mathematics/05-probability-statistics/05-inference-and-estimation/06-analysis-of-variance|Analysis of Variance]].

</details>

### (b) What ANOVA assumes
<!-- q: open id="d2ad2107" marks="6" -->

State the three assumptions behind this test. Which line would you look at first, and why does the $F$ test alone not prove it is the odd one out? (6 marks)

<details><summary>Solution</summary>

**Assumptions (3 marks, 1 each):** the times are independent; the times in each line are normally distributed; and the three lines have the same variance.

**Which line (1 mark).** Line B: its mean is 17 minutes, against 13 and 14.

**Why $F$ is not enough (2 marks).** $F$ only says that at least one mean is different. To show which one, you must compare the lines in pairs in a further test.

**Revise:** [[mathematics/05-probability-statistics/05-inference-and-estimation/06-analysis-of-variance|Analysis of Variance]].

</details>

## Question 6

The load $X$ and the wear $Y$ on a gear, each scaled to lie between 0 and 1, have the joint pdf $f(x, y) = k(x + 2y)$ for $0 \le x \le 1$ and $0 \le y \le 1$, and 0 elsewhere.

### (a) Find the constant
<!-- q: open id="b16dbd57" marks="4" -->

Find $k$. (4 marks)

<details><summary>Solution</summary>

The total probability is 1. **Setting up is worth 2 marks and solving 2 marks (4 marks).**

$$\begin{aligned}
\int_0^1\int_0^1k(x + 2y)\,dx\,dy &= 1 &&\text{integrate over x} \\
\int_0^1k\left(\tfrac12 + 2y\right)dy &= 1 &&\text{integrate over y} \\
k\left(\tfrac12 + 1\right) &= 1 &&\text{add} \\
\tfrac32k &= 1 &&\text{divide both sides by 3/2} \\
k &= \mathbf{\tfrac23}
\end{aligned}$$

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/09-covariance-and-correlation|Covariance and Correlation]].

</details>

### (b) Marginals and independence
<!-- q: open id="06d32fc0" marks="6" -->

Take $k = \tfrac23$. Find the marginal pdfs of $X$ and $Y$. Are $X$ and $Y$ independent? (6 marks)

<details><summary>Solution</summary>

**Marginal of $X$ (2 marks).** Integrate over $y$:

$$\begin{aligned}
f_X(x) &= \tfrac23\int_0^1(x + 2y)\,dy &&\text{integrate} \\
f_X(x) &= \mathbf{\tfrac23(x + 1)}
\end{aligned}$$

**Marginal of $Y$ (2 marks).** Integrate over $x$:

$$\begin{aligned}
f_Y(y) &= \tfrac23\int_0^1(x + 2y)\,dx &&\text{integrate} \\
f_Y(y) &= \tfrac23\left(\tfrac12 + 2y\right) &&\text{multiply} \\
f_Y(y) &= \mathbf{\tfrac13(1 + 4y)}
\end{aligned}$$

Both hold between 0 and 1.

**Independence (2 marks).** $f_X(x)f_Y(y) = \tfrac29(x + 1)(1 + 4y)$ is not equal to $\tfrac23(x + 2y)$. For example, at $(0, 0)$ the first is $\tfrac29$ and the second is 0. So they are **not independent**.

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/09-covariance-and-correlation|Covariance and Correlation]].

</details>

### (c) The covariance
<!-- q: open id="010e7aba" marks="10" -->

Take $k = \tfrac23$. Find $\operatorname{Cov}(X, Y)$, and say what it tells you. (10 marks)

<details><summary>Solution</summary>

**$E(X)$ (3 marks).**

$$\begin{aligned}
E(X) &= \tfrac23\int_0^1x(x + 1)\,dx &&\text{integrate and put the limits in} \\
E(X) &= \tfrac23\left(\tfrac13 + \tfrac12\right) &&\text{add} \\
E(X) &= \tfrac23 \times \tfrac56 &&\text{multiply} \\
E(X) &= \tfrac59
\end{aligned}$$

**$E(Y)$ (3 marks).**

$$\begin{aligned}
E(Y) &= \tfrac13\int_0^1y(1 + 4y)\,dy &&\text{integrate and put the limits in} \\
E(Y) &= \tfrac13\left(\tfrac12 + \tfrac43\right) &&\text{add} \\
E(Y) &= \tfrac13 \times \tfrac{11}{6} &&\text{multiply} \\
E(Y) &= \tfrac{11}{18}
\end{aligned}$$

**$E(XY)$ (2 marks).**

$$\begin{aligned}
E(XY) &= \tfrac23\int_0^1\int_0^1(x^2y + 2xy^2)\,dx\,dy &&\text{integrate and put the limits in} \\
E(XY) &= \tfrac23\left(\tfrac16 + \tfrac13\right) &&\text{add} \\
E(XY) &= \tfrac23 \times \tfrac12 &&\text{multiply} \\
E(XY) &= \tfrac13
\end{aligned}$$

**Covariance (1 mark).**

$$\begin{aligned}
\operatorname{Cov}(X, Y) &= E(XY) - E(X)E(Y) &&\text{put the values in} \\
\operatorname{Cov}(X, Y) &= \tfrac13 - \tfrac59 \times \tfrac{11}{18} &&\text{multiply} \\
\operatorname{Cov}(X, Y) &= \tfrac{54}{162} - \tfrac{55}{162} &&\text{subtract} \\
\operatorname{Cov}(X, Y) &= \mathbf{-\tfrac{1}{162}}
\end{aligned}$$

**Meaning (1 mark).** It is about $-0.006$, very close to 0: load and wear have almost no linear relationship here, although they are not independent.

**Revise:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/09-covariance-and-correlation|Covariance and Correlation]].

</details>

## Question 7

### (a) The failure rate of an inverter
<!-- q: open id="f3dd84b1" marks="8" -->

The life of an inverter is exponential with rate $\lambda$. Derive the maximum likelihood estimator of $\lambda$. Then use it on six inverters that failed after 40, 10, 25, 60, 35 and 30 days. (8 marks)

<details><summary>Solution</summary>

**Likelihood and its log (3 marks).** $L(\lambda) = \lambda^ne^{-\lambda\sum x_i}$, so $\ln L = n\ln\lambda - \lambda\sum x_i$.

**Maximise (3 marks).** Differentiate with respect to $\lambda$ and set the result to 0:

$$\begin{aligned}
\frac n\lambda - \sum x_i &= 0 &&\text{add the sum to both sides} \\
\frac n\lambda &= \sum x_i &&\text{multiply both sides by the rate} \\
n &= \lambda\sum x_i &&\text{divide both sides by the sum} \\
\frac{n}{\sum x_i} &= \lambda
\end{aligned}$$

So $\hat\lambda = \mathbf{n/\sum X_i = 1/\bar X}$. The second derivative, $-n/\lambda^2$, is negative, so it is a maximum.

**The data (2 marks).** $\sum x_i = 200$:

$$\begin{aligned}
\hat\lambda &= \frac{n}{\sum x_i} &&\text{put the values in} \\
\hat\lambda &= \frac{6}{200} &&\text{divide} \\
\hat\lambda &= \mathbf{0.03}
\end{aligned}$$

That is 0.03 failures a day, or a mean life of about 33 days.

**Revise:** [[mathematics/05-probability-statistics/05-inference-and-estimation/03-estimation-mle-and-bayes|Estimation: Maximum Likelihood and Bayes]].

</details>

### (b) Setting up a test and finding its errors
<!-- q: open id="17cbcb24" marks="12" -->

The strength of a weld is normal with $\sigma = 12$ MPa. The old method has a mean of 100 MPa. A new method is tried on 36 welds to test $H_0$: $\mu = 100$ against $H_1$: $\mu > 100$. (i) Find the critical value $c$ of the sample mean for a Type I error probability of 5%. (ii) Find the Type II error probability if the true mean is 105. (iii) Find the power of the test there. Take $z_{0.05} = 1.645$ and $\Phi(0.855) = 0.8037$. (12 marks)

<details><summary>Solution</summary>

**Standard error (2 marks).** $\sigma/\sqrt n = 12/\sqrt{36} = 2$.

**(i) (4 marks).**

$$\begin{aligned}
c &= \mu_0 + z_{0.05} \times \frac{\sigma}{\sqrt n} &&\text{put the values in} \\
c &= 100 + 1.645(2) &&\text{multiply} \\
c &= 100 + 3.29 &&\text{add} \\
c &= \mathbf{103.29}
\end{aligned}$$

Reject $H_0$ if the sample mean is above 103.29 MPa.

**(ii) (4 marks).** A Type II error keeps $H_0$ when the mean is really 105:

$$\begin{aligned}
\beta &= P(\bar X \le c \mid \mu = 105) &&\text{standardise} \\
\beta &= \Phi\left(\frac{103.29 - 105}{2}\right) &&\text{work out the bracket} \\
\beta &= \Phi(-0.855) &&\text{use symmetry} \\
\beta &= 1 - 0.8037 &&\text{subtract} \\
\beta &= \mathbf{0.1963}
\end{aligned}$$

**(iii) (2 marks).** Power is $1 - \beta = \mathbf{0.8037}$: the test spots a real improvement of 5 MPa about 80% of the time.

![Two normal curves for the sample mean, centred at 100 and 105, with the critical value 103.29 between them. The Type I area 0.05 is to its right under the first curve, and the Type II area 0.1963 is to its left under the second](../../mathematics/images/geg413-m5-power.svg)

**Revise:** [[mathematics/05-probability-statistics/05-inference-and-estimation/04-hypothesis-tests-and-decisions|Hypothesis Tests and Decisions]].

</details>

## About this mock exam

The format (2½ hours, any five of seven, 20 marks each) follows the 2025/2026 paper. The questions are ours. Between them, Mocks 5 and 6 test the outline topics that the past papers left out. Every number is checked in `scripts/diagrams/geg413_mocks.py`, which also draws the pictures.
