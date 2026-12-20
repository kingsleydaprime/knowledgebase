---
id: 55b2bdcc-53c9-4cec-822d-523b3fdb43f1
---

# Covariance and Correlation

**A joint distribution describes two random variables together; from it come each one's marginal and conditional distributions, and covariance and correlation measure how the two move together.**

## Before you start
<!-- bite: 532a92af-32f8-4c5a-84d2-435343dc672f -->

You should have worked through [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01a-random-variables-by-hand|Random Variables by Hand]] and be able to do a double integral.

After this lesson you will be able to:

1. find marginal and conditional distributions from a joint pmf or pdf;
2. test whether two random variables are independent;
3. compute covariance and the correlation coefficient, and interpret their signs;
4. explain why zero correlation does not mean independence.

## What a joint distribution is
<!-- bite: 137ff654-0206-41c7-a583-64886ee2a20d -->

Most engineering questions involve two random quantities at once: load and strength, input and noise, two funds in one portfolio. How do you describe a pair?

| | Discrete | Continuous |
| :--- | :--- | :--- |
| Joint | $p(x, y) = P(X = x, Y = y)$, $\sum\sum p = 1$ | $f(x, y)$, $\iint f = 1$ |
| Marginal of $X$ | $p_X(x) = \sum_y p(x, y)$ | $f_X(x) = \int f(x, y)\,dy$ |
| Conditional of $Y$ given $X = x$ | $p(y \mid x) = p(x, y)/p_X(x)$ | $f(y \mid x) = f(x, y)/f_X(x)$ |

$X$ and $Y$ are **independent** exactly when the joint factorises: $p(x, y) = p_X(x)p_Y(y)$ (or $f = f_Xf_Y$) for **every** $x, y$. One pair where it fails proves dependence. A quick warning sign: if the region where $f > 0$ is not a rectangle, they are dependent.

## Think of it like this
<!-- bite: e9d1b2b5-9046-400b-9e93-5b3cdbd0b7d2 -->

Think of a class register that records each student's height and weight together. The whole table is the joint distribution. The height column on its own is the marginal distribution of height. The heights of only the students who weigh 60 kg form a conditional distribution. Covariance asks whether taller students tend to be heavier.

Where it stops matching: a register is a finite list of people, while a joint pdf spreads probability over every possible pair of values.

## Worked example 1: sum and difference of two dice
<!-- bite: cfb2cf12-922f-40c1-9012-654c742dcd5a -->

**Formula.** Independent only if $P(X = x, Y = y) = P(X = x)P(Y = y)$ for all pairs.

**What we know:** a red and a black die are thrown. $X$ = sum, $Y$ = red minus black. **What we want:** some point probabilities, and whether $X$ and $Y$ are independent.

**Put in the values.**

- Each of the 36 (red, black) pairs has probability $\tfrac1{36}$, and each gives a different $(X, Y)$. So, for example, $P(X = 7, Y = 1) = \tfrac{1}{36}$ (only red 4, black 3).
- $P(X = 12) = \tfrac{1}{36}$ and $P(Y = 0) = \tfrac{6}{36} = \tfrac16$, but $P(X = 12, Y = 0) = \tfrac{1}{36} \ne \tfrac{1}{216}$.
- So $X$ and $Y$ are **dependent**: a sum of 12 forces a difference of 0.

## Seeing worked example 1
<!-- bite: 036ed8c5-23a0-4143-8221-7d61887a0543 -->

![The 36 possible (sum, difference) points form a diamond centred on (7, 0). The point (12, 0) is highlighted: P(X = 12, Y = 0) = 1/36 is not 1/36 × 1/6, so X and Y are dependent, even though the diamond's symmetry makes their covariance zero.](../../images/geg413-cov-dice-diamond.svg)

## Worked example 2: a continuous joint pdf
<!-- bite: 397e95c0-9f16-4c1d-a050-11edea14daeb -->

**Formula.** $f_X(x) = \int f(x, y)\,dy$; $f(y \mid x) = f(x, y)/f_X(x)$.

**What we know:** $f(x, y) = x + y$ on $0 \le x, y \le 1$. **What we want:** the marginal of $X$, the conditional of $Y$ given $X = x$, and whether they are independent.

**Put in the values.**

- $\iint (x + y) = \tfrac12 + \tfrac12 = 1$ ✓.
- $f_X(x) = \int_0^1 (x + y)\,dy = x + \tfrac12$; by symmetry $f_Y(y) = y + \tfrac12$.
- $f(y \mid x) = \dfrac{x + y}{x + \frac12}$, which changes with $x$.
- $f_Xf_Y = (x + \tfrac12)(y + \tfrac12) \ne x + y$ (try $x = y = 0$: $\tfrac14 \ne 0$): **dependent**.

## Seeing worked example 2
<!-- bite: 3e5b2e39-3536-4c95-b7bd-28a659ea4843 -->

![Left, the marginal pdf x + ½ rising from 0.5 to 1.5. Right, the conditional pdf of Y given x = 0.1 (steep) and given x = 0.9 (flatter). Because the conditional depends on x, X and Y are dependent.](../../images/geg413-cov-unit-square.svg)

## Worked example 3: uniform on a disc
<!-- bite: 90461102-ecf7-4c95-ac9d-5ab42b39c994 -->

**Formula.** As above, with the region $x^2 + y^2 \le R^2$.

**What we know:** an organism's position $(X, Y)$ is uniform over a circular habitat of radius $R$: $f = k$ inside. **What we want:** $k$, the marginal of $X$, and $P(\text{distance from the centre} \le a)$.

**Put in the values.**

- Area $\pi R^2$, so $k = \mathbf{1/(\pi R^2)}$.
- $f_X(x) = \int_{-\sqrt{R^2 - x^2}}^{\sqrt{R^2 - x^2}} \dfrac{dy}{\pi R^2} = \mathbf{\dfrac{2\sqrt{R^2 - x^2}}{\pi R^2}}$ for $|x| \le R$: a semicircle, not uniform.
- $P(\sqrt{X^2 + Y^2} \le a) = \dfrac{\pi a^2}{\pi R^2} = \mathbf{a^2/R^2}$.
- Given $X = x$, $Y$ is uniform on the chord $|y| \le \sqrt{R^2 - x^2}$. The region is not a rectangle, so $X$ and $Y$ are dependent.

## Seeing worked example 3
<!-- bite: 885ecd1b-66fc-4270-86c7-9215873e713d -->

![Left, a disc of radius R with a smaller disc of radius a shaded and a vertical chord at x. Right, the marginal pdf of X, a semicircle of height 2/(πR) at x = 0.](../../images/geg413-cov-disc.svg)

## Covariance and correlation
<!-- bite: 955a7f6c-211c-4b8e-a235-14657502c6b1 -->

$\operatorname{Cov}(X, Y) = E[(X - \mu_X)(Y - \mu_Y)] = E(XY) - E(X)E(Y)$.

$\rho = \dfrac{\operatorname{Cov}(X, Y)}{\sigma_X\sigma_Y}$, always between $-1$ and $1$.

- $\rho > 0$: large $X$ tends to go with large $Y$; $\rho < 0$: with small $Y$. $|\rho| = 1$ only for an exact straight line.
- $\operatorname{Var}(X \pm Y) = \operatorname{Var}X + \operatorname{Var}Y \pm 2\operatorname{Cov}(X, Y)$.
- Independent $\Rightarrow$ $\operatorname{Cov} = 0$. The converse is **false**: in worked example 1, $\operatorname{Cov}(X, Y) = \operatorname{Var}(\text{red}) - \operatorname{Var}(\text{black}) = 0$, yet they are dependent. Correlation only measures straight-line association.

For worked example 2: $E(X) = \tfrac7{12}$, $E(X^2) = \tfrac5{12}$, $E(XY) = \iint xy(x + y) = \tfrac13$, so $\operatorname{Cov} = \tfrac13 - \tfrac{49}{144} = -\tfrac{1}{144}$, $\operatorname{Var}X = \tfrac{11}{144}$ and $\rho = -\tfrac1{11}$.

## Worked example 4: red die and total
<!-- bite: 28c16c22-d339-4d90-a2bc-e844e435eab9 -->

**Formula.** $\operatorname{Cov}(X, X + B) = \operatorname{Var}(X) + \operatorname{Cov}(X, B)$.

**What we know:** $X$ = red die, $Y$ = total of red and black; $E(X) = 3.5$, $E(Y) = 7$, $\sigma_X = 1.71$, $\sigma_Y = 2.42$. **What we want:** the covariance and correlation.

**Put in the values.**

- The dice are independent, so $\operatorname{Cov}(X, B) = 0$ and $\operatorname{Cov}(X, Y) = \operatorname{Var}(X) = \tfrac{35}{12} = \mathbf{2.92}$.
- $\rho = 2.92/(1.71 \times 2.42) = \mathbf{0.71}$ (exactly $1/\sqrt2$).

## Worked example 5: two investments
<!-- bite: 5e95944a-c175-4da7-9bbb-c8ee7e5cdf34 -->

**Formula.** $\operatorname{Cov} = \sum p_i(x_i - \mu_X)(y_i - \mu_Y)$.

**What we know:** returns on \$1000 in two funds:

| Economy | Probability | Dow Jones fund | Weak-Economy fund |
| :--- | :--- | :--- | :--- |
| Recession | 0.2 | −\$300 | +\$200 |
| Stable | 0.5 | +\$100 | +\$50 |
| Expanding | 0.3 | +\$250 | −\$100 |

**What we want:** each mean, the covariance and the correlation.

**Put in the values.**

- $E(D) = -60 + 50 + 75 = \mathbf{65}$; $E(W) = 40 + 25 - 30 = \mathbf{35}$.
- $\operatorname{Cov} = 0.2(-365)(165) + 0.5(35)(15) + 0.3(185)(-135) = -12\,045 + 262.5 - 7\,492.5 = \mathbf{-19\,275}$.
- $\sigma_D = \sqrt{37\,525} = 193.7$, $\sigma_W = \sqrt{11\,025} = 105$, so $\rho = \mathbf{-0.948}$: the funds move strongly in opposite directions, which is why holding both reduces risk.

## Seeing worked examples 4 and 5
<!-- bite: b3bc6242-69ae-4e36-859f-de0d84151d5f -->

![Left, the 36 (red die, total) points with a rising dashed line: covariance 2.92, correlation 0.707. Right, the three economy outcomes for the two funds as circles sized by probability, falling from upper left to lower right: covariance −19,275, correlation −0.948.](../../images/geg413-cov-scatter.svg)

## Your turn: the half-normal
<!-- bite: 031ab189-0c95-41ab-b24f-411523b3450c -->

$X$ is normal with mean 0 and variance $\sigma^2$. Find $E(X \mid X > 0)$ and $\operatorname{Var}(X \mid X > 0)$.

<details><summary>Check</summary>

Given $X > 0$ the pdf doubles: $f(x \mid X > 0) = \dfrac{2}{\sigma\sqrt{2\pi}}e^{-x^2/2\sigma^2}$ for $x > 0$. Then $E = \dfrac{2}{\sigma\sqrt{2\pi}}\int_0^\infty xe^{-x^2/2\sigma^2}dx = \dfrac{2\sigma^2}{\sigma\sqrt{2\pi}} = \sigma\sqrt{2/\pi}$. By symmetry $E(X^2 \mid X > 0) = E(X^2) = \sigma^2$, so $\operatorname{Var} = \sigma^2(1 - 2/\pi)$.

</details>

## Common pitfalls
<!-- bite: 7b61341f-cfa5-45ea-a573-f37d1d69feb4 -->

1. **Integrating over the wrong limits** when the region is not a rectangle (the disc's limits depend on $x$).
2. **Checking independence at one point** where it happens to hold. It must hold everywhere.
3. **Reading $\rho = 0$ as independence.**
4. **Forgetting to divide by $f_X(x)$** for a conditional pdf.
5. **Reporting covariance as a strength.** Its size depends on units; use $\rho$ to compare.

## Check your understanding
<!-- bite: a7f190a0-db0a-4fbf-92cd-07043454ed9b -->

Try each one before you open the answer.

1. <!-- q: exact id="d6e0c6b7-3fa9-4441-90f0-56692f9ef11c" answer="1.25" sigfigs="3" -->
   $X$ is the score on a fair four-sided die (1 to 4), and $Y = X + Z$, where $Z$ is an independent roll of the same die. What is $\operatorname{Cov}(X, Y)$?

   <details><summary>Answer</summary>

   $\operatorname{Cov}(X, X + Z) = \operatorname{Var}(X) + \operatorname{Cov}(X, Z) = \operatorname{Var}(X) + 0$. $E(X) = 2.5$, $E(X^2) = 30/4 = 7.5$, so $\operatorname{Var}(X) = 7.5 - 6.25 = 1.25$.

   </details>

2. <!-- q: mcq id="f3adc3d1-bba2-463f-a13a-58794b370965" -->
   $\operatorname{Cov}(X, Y) = 0$. Which must be true?

   - [ ] $X$ and $Y$ are independent
   - [x] $\operatorname{Var}(X + Y) = \operatorname{Var}X + \operatorname{Var}Y$
   - [ ] $f(x, y) = f_X(x)f_Y(y)$
   - [ ] $E(X) = E(Y)$

   <details><summary>Answer</summary>

   The cross term $2\operatorname{Cov}$ vanishes. Independence does not follow.

   </details>

3. <!-- q: exact id="dce8334e-4cc2-4c99-b949-4f8aff7b9f74" answer="-49" sigfigs="2" -->
   Two funds' returns $(X, Y)$, in percent, are $(10, -5)$ with probability 0.5 and $(-4, 9)$ with probability 0.5. What is $\operatorname{Cov}(X, Y)$?

   <details><summary>Answer</summary>

   $E(X) = 3$, $E(Y) = 2$, $E(XY) = 0.5(-50) + 0.5(-36) = -43$, so $\operatorname{Cov} = -43 - 3 \times 2 = -49$.

   </details>

4. <!-- q: mcq id="53f2f682-745b-41cb-87ee-4316fc42664f" -->
   For $f = 1/(\pi R^2)$ on a disc, the marginal of $X$ is:

   - [ ] uniform on $[-R, R]$
   - [x] a semicircle shape, highest at $x = 0$
   - [ ] normal
   - [ ] zero at $x = 0$

   <details><summary>Answer</summary>

   $f_X(x) = 2\sqrt{R^2 - x^2}/(\pi R^2)$: the chord is longest through the centre.

   </details>

5. <!-- q: open id="a4dbb550-7d5b-47d1-9129-20b9e6cd247a" -->
   Explain why the sum and difference of two dice are uncorrelated but dependent.

   <details><summary>Answer</summary>

   $\operatorname{Cov}(R + B, R - B) = \operatorname{Var}R - \operatorname{Var}B = 0$, so there is no linear trend. But knowing the sum restricts the difference (sum 12 forces difference 0), so the joint pmf does not factorise.

   </details>

## Before moving on
<!-- bite: 57a6cdd4-1f3d-4838-aa2e-edc1c66dde56 -->

You can work with joint, marginal and conditional distributions and measure co-movement. **Next:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/04a-functions-of-random-variables|Functions of Random Variables]].

## Related
<!-- bite: 6eaa7ebb-3735-43cd-a134-09fc1df4a5a9 -->

- [[mathematics/05-probability-statistics/04-random-variables-and-distributions/02-the-multinomial-distribution|The Multinomial Distribution]]: negatively correlated counts
- [[mathematics/05-probability-statistics/geg-413-question-bank|GEG 413 question bank]]: the joint-distribution and covariance questions from the past papers
- [[mathematics/05-probability-statistics/index|Probability and Statistics map]]

## About this lesson
<!-- bite: c59c2c59-3080-417a-aa07-cfbdcb4403fd -->

**Level:** Intermediate. **Covers:** joint, marginal and conditional distributions, independence, covariance, the correlation coefficient, and uncorrelated-but-dependent variables. **Sources:** the GEG 413 lecture notes on conditional distributions and moments, and the course's past papers.
