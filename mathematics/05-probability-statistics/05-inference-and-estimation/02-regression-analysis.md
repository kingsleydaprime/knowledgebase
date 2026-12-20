---
id: 70d14b90-1e97-46d3-87eb-395a3d3b3cc3
---

# Regression Analysis

**Regression fits a straight line $\hat y = b_0 + b_1 x$ through paired data by least squares, so that one variable can be predicted from the other.**

## Before you start
<!-- bite: c98d7779-47ce-4ff7-8f5a-5785c61912f6 -->

You should have worked through [[mathematics/05-probability-statistics/05-inference-and-estimation/01c-hypothesis-tests-and-decisions|Hypothesis Tests and Decisions]] and [[mathematics/05-probability-statistics/04-random-variables-and-distributions/04-covariance-and-correlation|Covariance and Correlation]].

After this lesson you will be able to:

1. compute the least-squares slope and intercept by hand;
2. state the four assumptions of the simple linear model;
3. compute SST, SSR, SSE, the coefficient of determination and the standard error of estimate;
4. test the slope with a $t$ statistic, interpret it, and predict.

## What least squares does
<!-- bite: 8a39f651-93b8-4bc5-a018-67e2cab65416 -->

Paired data, such as household size against trips per day, scatter around a trend. Which straight line describes it best?

Choose $b_0$, $b_1$ to make the sum of squared residuals $\sum(y_i - b_0 - b_1x_i)^2$ as small as possible. Setting both partial derivatives to zero gives:

- $S_{xx} = \sum(x - \bar x)^2$, $\;S_{xy} = \sum(x - \bar x)(y - \bar y)$;
- slope $b_1 = S_{xy}/S_{xx}$, intercept $b_0 = \bar y - b_1\bar x$.

The line always passes through $(\bar x, \bar y)$, and the residuals $e_i = y_i - \hat y_i$ add to zero.

**Assumptions** of the model $y = \beta_0 + \beta_1x + \varepsilon$: (1) the mean of $y$ is linear in $x$; (2) the errors are independent; (3) they have constant variance; (4) they are normally distributed. Check them with a residual plot.

## Think of it like this
<!-- bite: 54fa7a96-0237-4162-ba5b-5c266f61c2d6 -->

Think of a string stretched across a board of nails, with a small spring from each nail pulling the string straight up or down. The string settles where the springs' total stretch energy is least. That is the least-squares line: big misses pull hardest, because the energy grows with the square of the stretch.

Where it stops matching: real springs can pull at an angle, but least squares counts only the vertical misses, the errors in $y$.

## Worked example 1: fitting the line
<!-- bite: a8b4e927-b2f6-404d-a019-c75671a38bbe -->

**Formula.** $b_1 = S_{xy}/S_{xx}$, $b_0 = \bar y - b_1\bar x$.

**What we know:** household size $x$ = 2, 3, 4, 5, 6 and trips per day $y$ = 5, 7, 8, 10, 10. **What we want:** the least-squares line and the residuals.

**Put in the values.**

- $\bar x = 4$, $\bar y = 8$. Deviations $x - \bar x$: $-2, -1, 0, 1, 2$; $y - \bar y$: $-3, -1, 0, 2, 2$.
- $S_{xx} = 10$, $S_{xy} = 6 + 1 + 0 + 2 + 4 = 13$.
- $b_1 = \mathbf{1.3}$, $b_0 = 8 - 1.3(4) = \mathbf{2.8}$: $\hat y = 2.8 + 1.3x$.
- Fitted values 5.4, 6.7, 8.0, 9.3, 10.6; residuals $-0.4, 0.3, 0, 0.7, -0.6$ (sum 0 ✓).

## Seeing worked example 1
<!-- bite: 3f108d36-6429-4cdd-b365-f717b7de279a -->

![Left, the five data points with the line ŷ = 2.8 + 1.3x through (4, 8) and the residuals drawn as short vertical segments. Right, the residuals −0.4, 0.3, 0, 0.7, −0.6 plotted against x around zero.](../../images/geg413-reg-fit.svg)

## The error measures
<!-- bite: c6341a5c-fef2-49d4-8265-bf08c3f5ea05 -->

- **SST** $= \sum(y - \bar y)^2$: total variation of $y$.
- **SSR** $= \sum(\hat y - \bar y)^2 = b_1^2S_{xx}$: variation explained by the line.
- **SSE** $= \sum(y - \hat y)^2$: residual (unexplained) variation. $\text{SST} = \text{SSR} + \text{SSE}$.
- **Mean squared error** $\text{MSE} = \text{SSE}/(n - 2)$ and the **standard error of estimate** $s_e = \sqrt{\text{MSE}}$: the typical size of a residual. ($n - 2$ because two parameters were estimated.)
- **Coefficient of determination** $R^2 = \text{SSR}/\text{SST} = 1 - \text{SSE}/\text{SST}$; for one predictor $R^2 = r^2$.

## Worked example 2: how good is the fit?
<!-- bite: e9826610-6137-4a05-a3bb-4d79e9552b36 -->

**Formula.** As above.

**What we know:** the fit of worked example 1. **What we want:** $R^2$, $s_e$, the standard deviation of $y$, and $r$.

**Put in the values.**

- SST $= 9 + 1 + 0 + 4 + 4 = 18$; SSR $= 1.69 \times 10 = 16.9$; SSE $= 0.16 + 0.09 + 0 + 0.49 + 0.36 = 1.1$ (and $16.9 + 1.1 = 18$ ✓).
- $R^2 = 16.9/18 = \mathbf{0.939}$: household size explains about 94% of the variation in trips.
- $s_e = \sqrt{1.1/3} = \mathbf{0.606}$ trips; $s_y = \sqrt{18/4} = 2.12$, so the line cuts the typical error from 2.12 to 0.61.
- $r = +\sqrt{0.939} = 0.969$ (positive, like the slope).

## Testing the slope
<!-- bite: e53440c6-77e2-4666-b7ba-b94f165ef186 -->

To test $H_0$: $\beta_1 = 0$ (no linear relation), use $t = \dfrac{b_1}{s_e/\sqrt{S_{xx}}}$ with $n - 2$ degrees of freedom. Reject at level $\alpha$ (two-sided) if $|t| > t_{\alpha/2}(n - 2)$. A significant slope **validates** the model; then **interpret** $b_1$ as the change in mean $y$ per unit of $x$.

## Worked example 3: is the slope real?
<!-- bite: a6baddcc-5939-401f-9d1e-ce33310d264f -->

**Formula.** $t = b_1\big/\big(s_e/\sqrt{S_{xx}}\big)$.

**What we know:** $b_1 = 1.3$, $s_e = 0.606$, $S_{xx} = 10$, $n = 5$. **What we want:** test the slope at 5%, interpret it, and predict trips for a household of 7.

**Put in the values.**

- Standard error of $b_1 = 0.606/\sqrt{10} = 0.192$, so $t = 1.3/0.192 = \mathbf{6.79}$.
- $t_{0.025}(3) = 3.182$ (two-sided); the one-sided $t_{0.05}(3) = 2.353$ is smaller still. Either way $6.79$ is far beyond it: **the slope is significant**.
- Each extra household member adds about **1.3 trips per day**. Prediction for $x = 7$: $2.8 + 9.1 = \mathbf{11.9}$ trips, a mild extrapolation beyond the data.

## Seeing worked example 3
<!-- bite: 6289d0c5-3206-4d58-a994-938645befcb1 -->

![A bar of total variation SST = 18 split into SSR = 16.9 explained by the line and SSE = 1.1 left over. Below it: R² = 0.939, standard error of estimate 0.606, and the slope's t = 6.79 against the critical value 3.182.](../../images/geg413-reg-anova.svg)

## Your turn: a small fit
<!-- bite: ed5fc6f6-c72f-4f74-8fc5-c2c54a2ecff1 -->

Fit the least-squares line to $x$ = 1, 2, 3, 4 and $y$ = 2, 4, 5, 7.

<details><summary>Check</summary>

$\bar x = 2.5$, $\bar y = 4.5$, $S_{xx} = 5$, $S_{xy} = (-1.5)(-2.5) + (-0.5)(-0.5) + (0.5)(0.5) + (1.5)(2.5) = 8$. $b_1 = 1.6$, $b_0 = 4.5 - 4 = 0.5$: $\hat y = 0.5 + 1.6x$.

</details>

## Common pitfalls
<!-- bite: 961ec9dc-ef42-49bd-9cdb-3e56af36787c -->

1. **Swapping $x$ and $y$.** Regressing $x$ on $y$ gives a different line.
2. **Dividing SSE by $n$** instead of $n - 2$ for $s_e$.
3. **Reading a high $R^2$ as causation**, or as proof the relation is linear: always look at the residuals.
4. **Extrapolating** far beyond the observed $x$.
5. **Using the wrong $t$ column**: two-sided tests need $t_{\alpha/2}$.

## Check your understanding
<!-- bite: 5ba5023e-09ab-4c22-9640-a794646bfca5 -->

Try each one before you open the answer.

1. <!-- q: exact id="25dc7953-254f-47fa-9622-392a9b2d87a6" answer="1.6" sigfigs="2" -->
   A data set gives $S_{xy} = 24$ and $S_{xx} = 15$. What is the least-squares slope?

   <details><summary>Answer</summary>

   $b_1 = S_{xy}/S_{xx} = 24/15 = 1.6$.

   </details>

2. <!-- q: exact id="30a4d081-2483-4a66-a2ad-7da194413bc6" answer="0.939" sigfigs="3" -->
   What is $R^2$ for the household data?

   <details><summary>Answer</summary>

   $16.9/18 = 0.939$.

   </details>

3. <!-- q: mcq id="fb6cc1e1-6ae5-47e2-b180-dca092bb8926" -->
   Which is **not** an assumption of simple linear regression?

   - [ ] errors are independent
   - [ ] errors have constant variance
   - [x] $x$ is normally distributed
   - [ ] errors are normally distributed

   <details><summary>Answer</summary>

   The assumptions are about the errors; $x$ is treated as fixed.

   </details>

4. <!-- q: mcq id="d9bcc6f8-aac8-49ca-bd63-f60e3627e24c" -->
   Why does $s_e$ divide SSE by $n - 2$?

   - [x] two parameters, $b_0$ and $b_1$, were estimated from the data
   - [ ] there are two variables
   - [ ] the residuals add to zero twice
   - [ ] to make $R^2$ smaller

   <details><summary>Answer</summary>

   Each estimated parameter uses up one degree of freedom.

   </details>

5. <!-- q: open id="6bf1cf33-b16f-45cf-a249-c28cddea69b9" -->
   A regression of a car's fuel use (litres) on distance driven (km) gives $b_1 = 0.08$. Interpret it.

   <details><summary>Answer</summary>

   On average, each extra kilometre driven goes with about 0.08 litres more fuel. It describes the average trend in the data, not an exact rule for every trip.

   </details>

## Before moving on
<!-- bite: 3b9781a7-0707-4d37-9edc-307c92cac49c -->

You can fit, assess, test and interpret a least-squares line. **Next:** [[mathematics/05-probability-statistics/05-inference-and-estimation/03-analysis-of-variance|Analysis of Variance]].

## Related
<!-- bite: 243273ac-738a-4282-ba70-23835e6ac87b -->

- [[mathematics/05-probability-statistics/04-random-variables-and-distributions/04-covariance-and-correlation|Covariance and Correlation]]: $r$ and covariance
- [[mathematics/05-probability-statistics/geg-413-question-bank|GEG 413 question bank]]: the regression question from the past papers
- [[mathematics/05-probability-statistics/index|Probability and Statistics map]]

## About this lesson
<!-- bite: 6c97c5f8-7440-4e1f-b5a0-c5f744ef456f -->

**Level:** Intermediate. **Covers:** least squares, the four assumptions, SST, SSR, SSE, MSE, the standard error of estimate, $R^2$, the $t$-test on the slope, interpretation and prediction. **Sources:** the GEG 413 course outline and past papers on regression.
