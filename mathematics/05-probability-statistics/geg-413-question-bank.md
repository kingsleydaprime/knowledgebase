---
id: 7b20aed2-6eda-49cf-a4f9-1c99408cf01b
kind: reference
---

# GEG 413 Question Bank

Past questions for GEG 413 Engineering Statistics (in 2019/20 titled Advanced Engineering Probability and Statistics), with worked answers. Each question points to the lesson that teaches it. Calculation answers sit in a hidden "Check" block.

**How to use this:** attempt each question closed-book, on paper, then open the Check block. If you are off, go to the linked lesson. Keep four significant figures in probabilities.

**To sit a whole paper against the clock:** the four papers are also [[old-unilag-systems-engineering/400l/geg-413-mock-exam-1|Mock Exam 1]] (2025/26), [[old-unilag-systems-engineering/400l/geg-413-mock-exam-2|Mock Exam 2]] (2024/25), [[old-unilag-systems-engineering/400l/geg-413-mock-exam-3|Mock Exam 3]] (2019/20) and [[old-unilag-systems-engineering/400l/geg-413-mock-exam-4|Mock Exam 4]] (the undated paper), with full working and marks.

**Paper format:** 2 to 2½ hours. Up to 2024/25: Question 1 (compulsory) and any three others. 2025/26: any five of seven.

**What comes up every year:** a frequency table or pdf to summarise; a conditional-probability or Bayes question; binomial and Poisson probabilities; a lifetime pdf applied to several independent components; and one of joint distributions, transformations, estimation, hypothesis tests, regression or ANOVA.

---

## Undated paper

Transcribed from the scanned paper (Question 1 and any three; 2¼ hours).

### Question 1

- **(a)** Mention five importances of this course in your field of engineering. **(b)** Briefly discuss, with technical measures: engineering statistics, random variables, the cdf, the pdf, expectation. → [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions|Random Variables and Distributions]], [[mathematics/05-probability-statistics/04-random-variables-and-distributions/02-random-variables-by-hand|Random Variables by Hand]]

  <details><summary>Check</summary>

  Importances: quality control and process capability; reliability and lifetime prediction; design under uncertain loads and tolerances; signal detection and communication in noise; planning experiments and judging test results; forecasting demand. Definitions: a random variable maps outcomes to numbers; the cdf $F(x) = P(X \le x)$ rises from 0 to 1; the pdf $f = F'$ has unit area and gives probabilities as areas; $E(X) = \int x f(x)\,dx$ is the balance point.

  </details>

- **(c)** For $x = 0, 1, \dots, 8$ with frequencies 3, 6, 3, 2, 4, 1, 0, 0, 1, find the mean, mode, median and standard deviation, then draw and explain the cumulative frequency curve. → [[mathematics/05-probability-statistics/02-dispersion-and-cumulative-frequency/02-frequency-tables-by-hand|Frequency Tables by Hand]]

  <details><summary>Check</summary>

  $n = 20$, $\sum fx = 47$: mean 2.35. Mode 1. Median 2 (positions 10 and 11). $\sum fx^2 = 189$: SD 1.98 (population) or 2.03 (sample). Cumulative frequencies 3, 9, 12, 14, 18, 19, 19, 19, 20: the ogive rises steeply over 0–4 and is flat over 5–7, showing that most values are small, with one outlier at 8.

  </details>

- **(d)** A red and a black die are thrown. $X$ is the sum, $Y$ the difference (red minus black). Find the point probabilities of $X$ and $Y$. Are $X$ and $Y$ independent? → [[mathematics/05-probability-statistics/04-random-variables-and-distributions/09-covariance-and-correlation|Covariance and Correlation]]

  <details><summary>Check</summary>

  $P(X = s) = (6 - |s - 7|)/36$ for $s = 2, \dots, 12$; $P(Y = d) = (6 - |d|)/36$ for $d = -5, \dots, 5$. Each of the 36 pairs gives a different $(X, Y)$, so the joint probabilities are $1/36$ on the 36 possible points. $P(X = 12, Y = 0) = 1/36 \ne P(X = 12)P(Y = 0) = 1/216$: **dependent** (though $\operatorname{Cov}(X, Y) = 0$).

  </details>

### Question 2

- **(a)** Vehicles come with or without automatic transmission, with or without air-conditioning, with one of two stereo systems and one of three colours. How many outcomes are in the sample space? → [[mathematics/05-probability-statistics/03-probability/02-probability-by-hand|Probability by Hand]]

  <details><summary>Check</summary>

  $2 \times 2 \times 2 \times 3 = 24$.

  </details>

- **(b)** In the switching network of Figure Q2, $S_1$ is in parallel with a branch made of $S_2$ in series with ($S_3$ parallel to $S_4$). Each switch is equally likely to work or not. Find the probability of a closed path between $a$ and $b$. → [[mathematics/05-probability-statistics/03-probability/02-probability-by-hand|Probability by Hand]]

  <details><summary>Check</summary>

  $S_3$ or $S_4$: $1 - 0.5^2 = 0.75$. Lower branch: $0.5 \times 0.75 = 0.375$. Whole network: $1 - (1 - 0.5)(1 - 0.375) = 1 - 0.3125 = 0.6875$.

  </details>

### Question 3

- **(a)** Express the mean and variance of a continuous $X$ in terms of expectation, using calculus. **(b)** A petrol station's weekly sales $X$ (units of 10,000 litres) have $f(x) = 6(x - 2)(3 - x)$ on $2 \le x \le 3$. Find the mean and variance, and the tank capacity for which the probability of the tank being emptied in a week is 5%. → [[mathematics/05-probability-statistics/04-random-variables-and-distributions/02-random-variables-by-hand|Random Variables by Hand]]

  <details><summary>Check</summary>

  $E(X) = \int xf\,dx$, $\operatorname{Var}(X) = \int x^2f\,dx - [E(X)]^2$. Symmetric about 2.5, so $E(X) = 2.5$; $\operatorname{Var}(X) = 0.05$. With $u = x - 2$, $F = 3u^2 - 2u^3$; solve $3u^2 - 2u^3 = 0.95$: $u = 0.865$, so capacity $c = 2.865$ units, about **28,650 litres**.

  </details>

- **(c)** A bulb's lifetime (thousands of hours) has $f(x) = 6[0.25 - (x - 1.5)^2]$ on $1 \le x \le 2$. Find the probability that none of the three bulbs in a set of traffic lights needs replacing in the first 1200 hours (lifetimes independent). → [[mathematics/05-probability-statistics/04-random-variables-and-distributions/05-continuous-distributions-by-hand|Continuous Distributions by Hand]]

  <details><summary>Check</summary>

  With $u = x - 1.5$: $P(X > 1.2) = 6\big[0.25u - u^3/3\big]_{-0.3}^{0.5} = 6(0.08333 + 0.066) = 0.896$. All three: $0.896^3 = 0.7193$.

  </details>

### Question 4

- **(a)** Mention four error types used in linear regression. **(b)** State the assumptions of the underlying data process. **(c)** Fit a linear regression to household size $x$ = 2, 3, 4, 5, 6 and trips per day $y$ = 5, 7, 8, 10, 10 ($t$ for 3 df at 5% is 2.353). **(d)** Find the coefficient of determination, the standard error of estimate and the standard deviation. **(e)** Validate the model. **(f)** Interpret it. → [[mathematics/05-probability-statistics/05-inference-and-estimation/05-regression-analysis|Regression Analysis]]

  <details><summary>Check</summary>

  (a) SSE (residual), SSR (regression), SST (total), and the mean squared error or standard error of estimate. (b) Linearity, independent errors, constant variance, normal errors. (c) $\hat y = 2.8 + 1.3x$. (d) $R^2 = 0.939$; $s_e = 0.606$; $s_y = 2.12$. (e) $t = 1.3/(0.606/\sqrt{10}) = 6.79 > 2.353$: the slope is significant, and $s_e$ is well below $s_y$. (f) Each extra household member adds about 1.3 trips per day.

  </details>

- **(g)** A shop averages 10 customers an hour. Find the probability that (i) at most 8 enter in a given hour; (ii) at most 80 enter in a 10-hour day. → [[mathematics/05-probability-statistics/04-random-variables-and-distributions/04-discrete-distributions-by-hand|Discrete Distributions by Hand]], [[mathematics/05-probability-statistics/05-inference-and-estimation/02-sampling-distributions-by-hand|Sampling Distributions by Hand]]

  <details><summary>Check</summary>

  (i) Poisson(10): $P(X \le 8) = 0.3328$. (ii) Poisson(100): exact 0.0226; normal approximation $\Phi(-1.95) = 0.0256$ with continuity correction, 0.0228 without.

  </details>

### Question 5

- **(a)** Explain covariance and the correlation coefficient. **(b)** $X$ is the red die and $Y$ the total of a red and a black die; $E(X) = 3.5$, $E(Y) = 7$, $\sigma_X = 1.71$, $\sigma_Y = 2.42$. Find the covariance and correlation. → [[mathematics/05-probability-statistics/04-random-variables-and-distributions/09-covariance-and-correlation|Covariance and Correlation]]

  <details><summary>Check</summary>

  $\operatorname{Cov}(X, Y) = E(XY) - E(X)E(Y)$; $\rho = \operatorname{Cov}/(\sigma_X\sigma_Y)$ in $[-1, 1]$. $\operatorname{Cov}(X, X + B) = \operatorname{Var}(X) = 35/12 = 2.92$; $\rho = 2.92/(1.71 \times 2.42) = 0.71$.

  </details>

- **(c)** A machine is claimed to make at most one-sixth defective chips. On the first day it makes 20 chips, 6 defective. Can the company reject the claim? → [[mathematics/05-probability-statistics/05-inference-and-estimation/04-hypothesis-tests-and-decisions|Hypothesis Tests and Decisions]]

  <details><summary>Check</summary>

  Under $p = 1/6$, $P(X \ge 6) = 0.102 > 0.05$: the claim cannot be rejected at 5%.

  </details>

### Question 6

- **(a)** If $Y = f(X)$ with $X = (X_1, X_2, X_3)$, find the pdf of $Y$. **(b)** Find the pdf of $Y = \tan X$ when $X$ is uniform on $(-\pi/2, \pi/2)$. **(c)** $X_1, X_2, X_3$ are independent standard normals; $Y_1 = X_1 + X_2 + X_3$, $Y_2 = X_1 - X_2$, $Y_3 = X_2 - X_3$. Find the joint pdf of $Y_1, Y_2, Y_3$. → [[mathematics/05-probability-statistics/04-random-variables-and-distributions/10-functions-of-random-variables|Functions of Random Variables]]

  <details><summary>Check</summary>

  (a) For a one-to-one map, $f_Y(\mathbf y) = f_X(\mathbf x(\mathbf y))\,|J|$ with $J = \partial(x_1, x_2, x_3)/\partial(y_1, y_2, y_3)$; otherwise use the cdf method. (b) $f_Y(y) = \dfrac{1}{\pi(1 + y^2)}$ (Cauchy). (c) $\det A = 3$; $f(\mathbf y) = \dfrac{1}{3(2\pi)^{3/2}}\exp\big[-\tfrac16(y_1^2 + 2y_2^2 + 2y_2y_3 + 2y_3^2)\big]$.

  </details>

---

## 2019/20 paper

Summarised from the compiled course notes (Question 1 and any three; 2 hours).

- **Q1.** The relevance of the course, with engineering illustrations of a random function, discrete and continuous distributions, sampling and sampling distributions. March rainfall has pdf $f = 1/3$ on $(0, 1)$, $2/3$ on $(1, 2)$: find and sketch the cdf. Show $\sigma^2 = E(X^2) - [E(X)]^2$ and $E(X^2) = E[X(X - 1)] + E(X)$, and that $E[(X - c)^2]$ is smallest at $c = \mu$. → [[mathematics/05-probability-statistics/04-random-variables-and-distributions/02-random-variables-by-hand|Random Variables by Hand]]

  <details><summary>Check</summary>

  $F = 0$ ($x < 0$); $x/3$ ($0 \le x < 1$); $1/3 + 2(x - 1)/3$ ($1 \le x < 2$); 1 ($x \ge 2$). Expand $E[(X - \mu)^2]$; and $E[X(X - 1)] + E(X) = E(X^2)$. $E[(X - c)^2] = \sigma^2 + (\mu - c)^2$, smallest ($= \sigma^2$) at $c = \mu$.

  </details>

- **Q2.** (a) COVID transmission as Bernoulli trials until the first success: name the distribution, show $\sum f = 1$, find $F(x)$, the mean and the variance. (b) Uniform internal forces on a bridge: expectation and variance. → [[mathematics/05-probability-statistics/04-random-variables-and-distributions/04-discrete-distributions-by-hand|Discrete Distributions by Hand]], [[mathematics/05-probability-statistics/04-random-variables-and-distributions/05-continuous-distributions-by-hand|Continuous Distributions by Hand]]

  <details><summary>Check</summary>

  Geometric: $\sum p(1 - p)^{x-1} = p/(1 - (1 - p)) = 1$; $F(x) = 1 - (1 - p)^x$; mean $1/p$, variance $(1 - p)/p^2$. Uniform on $[a, b]$: mean $(a + b)/2$, variance $(b - a)^2/12$.

  </details>

- **Q3.** (a) Vaccine trials: binomial expectation, variance and mgf. (b) Show $\sum p(x) = 1$; with $n = 6$, $p = 0.1$, find $P(\text{at most one success})$. (c) Defective robot arms, Poisson with 6 expected: show $\sum f = 1$ and find $P(\text{more than 2})$. → [[mathematics/05-probability-statistics/04-random-variables-and-distributions/03-moment-generating-functions|Moment-Generating Functions]], [[mathematics/05-probability-statistics/04-random-variables-and-distributions/04-discrete-distributions-by-hand|Discrete Distributions by Hand]]

  <details><summary>Check</summary>

  mgf $(pe^t + q)^n$, mean $np$, variance $npq$. $P(X \le 1) = 0.9^6 + 6(0.1)(0.9)^5 = 0.8857$. $P(X > 2) = 1 - 25e^{-6} = 0.938$.

  </details>

- **Q4.** (a) Species uniform on a circle of radius $R$: find $k$, the marginals and $P(\text{distance} \le a)$. (b) Bits in error independently with $p = 0.01$: the model and $P(\text{more than one error})$. (c) Vehicle arrivals: discuss the distribution and show its mean equals its variance. → [[mathematics/05-probability-statistics/04-random-variables-and-distributions/09-covariance-and-correlation|Covariance and Correlation]], [[mathematics/05-probability-statistics/04-random-variables-and-distributions/04-discrete-distributions-by-hand|Discrete Distributions by Hand]], [[mathematics/05-probability-statistics/04-random-variables-and-distributions/03-moment-generating-functions|Moment-Generating Functions]]

  <details><summary>Check</summary>

  $k = 1/(\pi R^2)$; $f_X(x) = 2\sqrt{R^2 - x^2}/(\pi R^2)$ (likewise $f_Y$); $P = a^2/R^2$. Binomial($n$, 0.01), $P = 1 - 0.99^n - n(0.01)(0.99)^{n-1}$; reading the question as $n = 10$ bits, $P = 0.0043$. Poisson: $M = e^{\lambda(e^t - 1)}$ gives mean $\lambda$ and variance $\lambda$.

  </details>

- **Q5.** (a) A fair ±1 bet: mgf, odd moments 0, even moments 1. (b) Score pdf $f(x) = 4x(9 - x^2)/81$ on $(0, 3)$: the first four moments about the origin, mean, mode and median. → [[mathematics/05-probability-statistics/04-random-variables-and-distributions/03-moment-generating-functions|Moment-Generating Functions]], [[mathematics/05-probability-statistics/04-random-variables-and-distributions/02-random-variables-by-hand|Random Variables by Hand]]

  <details><summary>Check</summary>

  $M = \cosh t$. $E(X^k) = \tfrac{4}{81}\big[\tfrac{9 \cdot 3^{k+2}}{k+2} - \tfrac{3^{k+4}}{k+4}\big]$: 1.6, 3, 6.171, 13.5. Mean 1.6; mode $\sqrt3 = 1.732$; median solves $(18m^2 - m^4)/81 = 1/2$: $m = 1.624$. Mean < median < mode: left skew.

  </details>

- **Q6.** (a) Define a statistical hypothesis test. (b) Memory cards fail with $p = 0.05$; 200 are tested and the new process is accepted if $X \le 5$; $H_0$: $p = 0.05$, $H_1$: $p < 0.05$. Find $P(\text{Type I error})$. → [[mathematics/05-probability-statistics/05-inference-and-estimation/04-hypothesis-tests-and-decisions|Hypothesis Tests and Decisions]]

  <details><summary>Check</summary>

  $\alpha = P(X \le 5;\ p = 0.05) = 0.0623$ (Poisson approximation 0.0671).

  </details>

---

## 2024/25 paper

Summarised from the compiled course notes (Question 1 and any three; 2½ hours).

- **Q1.** (a) 15 balls, 10 blue and 5 red; draw one with each hand: the random phenomenon, the sample space, and "the ball in my left hand is red" as a subset. (b) For the binomial, evaluate $\sum x^2p(x)$. (c) Show the normal pdf integrates to 1. (d) Police spending, $\mu = ₦500$, $\sigma = ₦75$, $n = 40$, $\bar x = ₦465$: what the CLT says, the mean and SE, $P(\bar X < 465)$ and its meaning. → [[mathematics/05-probability-statistics/03-probability/02-probability-by-hand|Probability by Hand]], [[mathematics/05-probability-statistics/04-random-variables-and-distributions/03-moment-generating-functions|Moment-Generating Functions]], [[mathematics/05-probability-statistics/04-random-variables-and-distributions/05-continuous-distributions-by-hand|Continuous Distributions by Hand]], [[mathematics/05-probability-statistics/05-inference-and-estimation/02-sampling-distributions-by-hand|Sampling Distributions by Hand]]

  <details><summary>Check</summary>

  (a) $S = \{BB, BR, RB, RR\}$ with probabilities $3/7, 5/21, 5/21, 2/21$; left red $= \{RB, RR\}$, probability $1/3$. (b) $npq + (np)^2$. (c) Polar coordinates give $\int e^{-z^2/2} = \sqrt{2\pi}$. (d) SE $11.86$; $P = \Phi(-2.95) = 0.0016$: the claim is doubtful.

  </details>

- **Q2.** (a) A machine makes 1% defectives: the largest box with $P(\text{two or more defective}) \le 0.5$, and the mean and SD of defectives in it. (b) 3.5 cars sold a month on average; 7 sold after a radio campaign. Significant? → [[mathematics/05-probability-statistics/04-random-variables-and-distributions/04-discrete-distributions-by-hand|Discrete Distributions by Hand]], [[mathematics/05-probability-statistics/05-inference-and-estimation/04-hypothesis-tests-and-decisions|Hypothesis Tests and Decisions]]

  <details><summary>Check</summary>

  (a) $n = 167$ ($P = 0.4984$; at 168 it is 0.5016); mean 1.67, SD $\sqrt{167(0.01)(0.99)} = 1.29$. (b) $P(X \ge 7 \mid \lambda = 3.5) = 0.065 > 0.05$: not significant at 5%.

  </details>

- **Q3.** Duplicate bridge: bid 2, 3 or 4 spades; four make 0.4, three 0.4, only two 0.2. (i) Best bid not vulnerable. (ii) Best bid vulnerable. (iii) The variation in score for one bid. → [[operations-research/15-payoff-tables-by-hand|Payoff Tables by Hand]]

  <details><summary>Check</summary>

  Not vulnerable EMVs 146, 114, 128: bid 2. Vulnerable 146, 104, 168: bid 4. SD of the score: bid 2 is 22.4; bid 4 vulnerable is 370.9.

  </details>

- **Q4.** (a) $P(A) = 0.5$, $P(B) = 0.3$, $P(A \cap B) = 0.1$: $P(A \mid B)$, $P(B \mid A)$, $P(A \mid A \cup B)$, $P(A \mid A \cap B)$, $P(A \cap B \mid A \cup B)$. (b) Five-option question; you know the answer with probability 0.75: $P(\text{knew} \mid \text{correct})$. → [[mathematics/05-probability-statistics/03-probability/02-probability-by-hand|Probability by Hand]]

  <details><summary>Check</summary>

  (a) $1/3$, $0.2$, $0.5/0.7 = 5/7$, $1$, $0.1/0.7 = 1/7$. (b) $0.75/0.8 = 0.9375$.

  </details>

- **Q5.** (a) $X \sim N(0, \sigma^2)$: $E(X \mid X > 0)$ and $\operatorname{Var}(X \mid X > 0)$. (b) The pdf of $Z = XY$ from $f_{XY}$. (c) $f_{R\Theta}$ for $R = \sqrt{X^2 + Y^2}$, $\Theta = \tan^{-1}(Y/X)$. → [[mathematics/05-probability-statistics/04-random-variables-and-distributions/09-covariance-and-correlation|Covariance and Correlation]], [[mathematics/05-probability-statistics/04-random-variables-and-distributions/10-functions-of-random-variables|Functions of Random Variables]]

  <details><summary>Check</summary>

  (a) $\sigma\sqrt{2/\pi}$; $\sigma^2(1 - 2/\pi)$. (b) $f_Z(z) = \int f_{XY}(x, z/x)\,dx/|x|$. (c) $f_{R\Theta}(r, \theta) = r\,f_{XY}(r\cos\theta, r\sin\theta)$.

  </details>

- **Q6.** (a) 10% of tools defective; sample of 10: $P(\text{exactly 2})$ by binomial and Poisson. (b) Injuries Poisson with mean 2.5 a month: $P(\text{none})$, $P(\text{at least one})$. (c) The covariance of the Dow Jones and Weak-Economy funds (recession 0.2: −300, +200; stable 0.5: +100, +50; expanding 0.3: +250, −100). → [[mathematics/05-probability-statistics/04-random-variables-and-distributions/04-discrete-distributions-by-hand|Discrete Distributions by Hand]], [[mathematics/05-probability-statistics/04-random-variables-and-distributions/09-covariance-and-correlation|Covariance and Correlation]]

  <details><summary>Check</summary>

  (a) 0.1937; 0.1839. (b) $e^{-2.5} = 0.0821$; 0.9179. (c) Means 65 and 35; covariance $-19\,275$ (correlation $-0.948$).

  </details>

---

## 2025/26 paper

Summarised from the compiled course notes (any five; 2½ hours).

- **Q1.** (a) 60% of defective parts can be reworked; batch of 6: $P(\text{at least three})$, $P(\text{none})$, $P(\text{all})$. (b) Warning-light life $f(x) = \tfrac34[1 - (x - 1)^2]$ on $[0, 2]$ (thousand hours): $P(\text{lasts beyond 1.2})$, $P(\text{none of five fails before 1.2})$, $P(\text{at least two fail before 1.2})$. → [[mathematics/05-probability-statistics/04-random-variables-and-distributions/04-discrete-distributions-by-hand|Discrete Distributions by Hand]], [[mathematics/05-probability-statistics/04-random-variables-and-distributions/05-continuous-distributions-by-hand|Continuous Distributions by Hand]]

  <details><summary>Check</summary>

  (a) 0.8208; 0.0041; 0.0467. (b) 0.352; $0.352^5 = 0.0054$; $1 - 0.352^5 - 5(0.648)(0.352)^4 = 0.9449$.

  </details>

- **Q2.** (a) Tensile strength: Process 1: 2, 5, 10, 11; Process 2: 7, 11, 14, 16; Process 3: 3, 8, 9, 12. Test equal means by ANOVA. (b) Cookies average 6.0 chips: $P(\text{fewer than 5})$, $P(\text{exactly 7})$, $P(\text{5 or more})$, $P(\text{4 or 5})$. → [[mathematics/05-probability-statistics/05-inference-and-estimation/06-analysis-of-variance|Analysis of Variance]], [[mathematics/05-probability-statistics/04-random-variables-and-distributions/04-discrete-distributions-by-hand|Discrete Distributions by Hand]]

  <details><summary>Check</summary>

  (a) SSB 56 (df 2), SSW 142 (df 9), $F = 1.77 < 4.26$: do not reject. (b) 0.2851; 0.1377; 0.7149; 0.2945.

  </details>

- **Q3.** (a) Base bids 70% of the time; Olive wins with probability 0.5 if Base does not bid and 0.25 if it does: $P(\text{Base did not bid} \mid \text{Olive won})$ and $P(\text{Olive wins})$. (b) Plant A: 120 workers, mean 4.17; Plant B: 180 workers, mean 3.61: the overall mean. → [[mathematics/05-probability-statistics/03-probability/02-probability-by-hand|Probability by Hand]], [[mathematics/05-probability-statistics/02-dispersion-and-cumulative-frequency/02-frequency-tables-by-hand|Frequency Tables by Hand]]

  <details><summary>Check</summary>

  (a) $P(\text{win}) = 0.3(0.5) + 0.7(0.25) = 0.325$; $0.15/0.325 = 0.4615$. (b) $(120 \times 4.17 + 180 \times 3.61)/300 = 3.834$.

  </details>

- **Q4.** (a) Under-or-over-seven: show the expected result of a ₦1 bet on under 7, over 7, and on 7 (paying ₦4) is the same. (b) $X$ uniform on $[2, 10]$: pdf, $P(4 \le X \le 7)$, mean, variance. → [[operations-research/15-payoff-tables-by-hand|Payoff Tables by Hand]], [[mathematics/05-probability-statistics/04-random-variables-and-distributions/05-continuous-distributions-by-hand|Continuous Distributions by Hand]]

  <details><summary>Check</summary>

  (a) Each is $-₦1/6$. (b) $f = 1/8$; $3/8$; 6; $16/3$.

  </details>

- **Q5.** (a) Streetlight bulb life $f(x) = 6[0.25 - (x - 2)^2]$ on $[1.5, 2.5]$; four bulbs: $P(\text{a bulb lasts at least 1800 h})$, $P(\text{all four do})$, $P(\text{at least one fails before 1800 h})$. (b) The frequency table of the undated paper's Q1(c). → [[mathematics/05-probability-statistics/04-random-variables-and-distributions/05-continuous-distributions-by-hand|Continuous Distributions by Hand]], [[mathematics/05-probability-statistics/02-dispersion-and-cumulative-frequency/02-frequency-tables-by-hand|Frequency Tables by Hand]]

  <details><summary>Check</summary>

  (a) 0.784; 0.378; 0.622. (b) Mean 2.35, mode 1, median 2, SD 1.98.

  </details>

- **Q6.** The binary communication system: noise $N(0, 1)$, signals 0 or 1, observation $x = 0.6$. Make the ML decision and find the Type I and II error probabilities. → [[mathematics/05-probability-statistics/05-inference-and-estimation/04-hypothesis-tests-and-decisions|Hypothesis Tests and Decisions]]

  <details><summary>Check</summary>

  $\Lambda(x) = e^{x - 1/2}$; decide 1 since $0.6 > 0.5$. $P_I = P_{II} = 0.3085$.

  </details>

- **Q7.** (a) The MLEs of $\mu$ and $\sigma^2$ for a normal sample. (b) Exponential data with an exponential prior (parameter $\alpha$) on $\lambda$: the Bayes estimator. → [[mathematics/05-probability-statistics/05-inference-and-estimation/03-estimation-mle-and-bayes|Estimation]]

  <details><summary>Check</summary>

  (a) $\hat\mu = \bar X$, $\hat\sigma^2 = \tfrac1n\sum(X_i - \bar X)^2$. (b) $\lambda_B = (n + 1)/(\alpha + \sum X_i)$.

  </details>

---

## Related

- [[mathematics/05-probability-statistics/index|Probability and Statistics map]]
- [[old-unilag-systems-engineering/400l/geg-413-engineering-statistics|GEG 413 course page]]
