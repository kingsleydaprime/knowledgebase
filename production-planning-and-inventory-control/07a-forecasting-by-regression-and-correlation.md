---
id: bc9c0d74-5516-408b-91e2-e04bf78b3beb
---

# Forecasting by Regression and Correlation

**A least-squares line $Y = a + bx$ fitted to past data forecasts demand from time (a trend projection) or from an economic index (a causal forecast), and the correlation coefficient $r$ says how far to trust it. Question 1 of almost every SSG 439 paper is this calculation.**

## Before you start
<!-- bite: 3bac678c-9b57-42ef-ba7f-e609e0c5d07c -->

You should have worked through [[production-planning-and-inventory-control/07-forecasting|Forecasting]].

After this lesson you will be able to:

1. lay out the regression table ($x$, $Y$, $xY$, $x^2$, $Y^2$) quickly and accurately;
2. compute the slope $b$ and intercept $a$ of the least-squares line;
3. compute and interpret the correlation coefficient $r$;
4. forecast by trend projection and from an economic indicator.

## What least-squares regression is
<!-- bite: 674f70f4-2844-4319-959f-668949114d21 -->

Given pairs $(x, Y)$, the **least-squares line** is the straight line $Y = a + bx$ that makes the sum of the squared vertical distances from the points to the line as small as possible. Two properties follow: the deviations $Y - Y_c$ add to zero, and the sum of their squares is a minimum.

- If $x$ is the period number (1, 2, 3, …), the line is a **trend projection**.
- If $x$ is an economic index, it is a **causal forecast** from an indicator.

## Think of it like this
<!-- bite: b66cad59-aa96-40ca-90e5-6e88e8027464 -->

Think of stretching a rubber band through a cloud of pins on a board so that it sits as close as possible to all of them at once. The band's slope tells you how much $Y$ rises per unit of $x$; how tightly the pins hug the band tells you how much to believe it.

Where it stops matching: the band would favour near pins, while least squares weighs every vertical miss by its square, so one far-off point pulls the line strongly.

## The formulas
<!-- bite: c5a3e6e7-0fe9-4eb6-a64e-aa832dc232bc -->

With $n$ pairs:

- slope $b = \dfrac{n\sum xY - \sum x \sum Y}{n \sum x^2 - (\sum x)^2}$
- intercept $a = \bar{Y} - b\bar{x}$
- correlation $r = \dfrac{n\sum xY - \sum x \sum Y}{\sqrt{[n\sum x^2 - (\sum x)^2][n\sum Y^2 - (\sum Y)^2]}}$

The same line comes from the **normal equations** $\sum Y = na + b\sum x$ and $\sum xY = a\sum x + b\sum x^2$, solved together.

**Reading $r$** (class scale): 0.90 to 1.00 very high; 0.70 to 0.90 high; 0.40 to 0.70 moderate; 0.20 to 0.40 low; 0 to 0.20 slight. The sign gives the direction.

## Worked example 1: a trend projection (2024/25 Q4)
<!-- bite: c2bf6642-a60d-4126-b3e3-e532a3e7909e -->

Action Bitters demand for periods 1 to 12: 37, 40, 41, 37, 45, 50, 43, 47, 56, 52, 55, 54. Forecast period 13.

**Sums.** $n = 12$, $\sum x = 78$, $\sum Y = 557$, $\sum xY = 3867$, $\sum x^2 = 650$.

**Slope.** $b = \dfrac{12(3867) - 78(557)}{12(650) - 78^2} = \dfrac{46404 - 43446}{7800 - 6084} = \dfrac{2958}{1716} = 1.724$.

**Intercept.** $a = 557/12 - 1.724(78/12) = 46.42 - 11.21 = 35.21$.

**Line.** $Y = 35.2 + 1.72x$. **Period 13:** $35.21 + 1.724(13) = 57.6$.

## Worked example 2: the apple sales (2025/26 Q1d and the class test)
<!-- bite: 7fe401dc-ba57-4c1a-8c09-c663fe67c2a7 -->

Sales (₦10,000) and an economic index for ten periods:

| Period | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Sales $Y$ | 2.1 | 1.9 | 2.3 | 1.5 | 1.2 | 2.7 | 3.6 | 1.4 | 0.9 | 2.0 |
| Index $x$ | 104 | 101 | 106 | 99 | 95 | 109 | 120 | 98 | 90 | 103 |

**Sums** (from the table of $xY$, $x^2$, $Y^2$): $\sum x = 1025$, $\sum Y = 19.6$, $\sum xY = 2067.1$, $\sum x^2 = 105673$, $\sum Y^2 = 44.02$.

**Common pieces.** $n\sum xY - \sum x\sum Y = 20671 - 20090 = 581$. $n\sum x^2 - (\sum x)^2 = 1056730 - 1050625 = 6105$. $n\sum Y^2 - (\sum Y)^2 = 440.2 - 384.16 = 56.04$.

## Worked example 2, continued: line, r and the forecast
<!-- bite: 7d667ff4-0f9a-4d42-a160-c40a8f7f22af -->

**(i) Correlation.** $r = \dfrac{581}{\sqrt{6105 \times 56.04}} = \dfrac{581}{\sqrt{342124}} = \dfrac{581}{584.9} = 0.993$: a very high positive relationship.

**(ii) Line of best fit.** $b = 581/6105 = 0.0952$; $a = 1.96 - 0.0952(102.5) = -7.79$. So $Y = -7.79 + 0.0952x$.

**(iii) Forecast at $x = 112$.** $Y = -7.795 + 0.09517(112) = 2.86$, about ₦28,600. (With the rounded coefficients you get 2.87; the small gap is rounding.)

## Seeing the fit
<!-- bite: a5cd3589-0066-4c6c-9732-58708edc82c0 -->

![Apple sales against the economic index for ten periods, with the least-squares line Y = -7.79 + 0.0952x; the points lie close to the line (r = 0.993), and at x = 112 the line gives 2.86](images/ssg439-regression.svg)

Every point sits close to the line, which is what $r = 0.993$ says in numbers. The forecast at 112 lies inside the range of past $x$ values (90 to 120), so it is an interpolation and fairly safe.

## Worked example 3: the wholesale distributor (2023/24 Q2c)
<!-- bite: 972632ad-e4f7-47e7-a92f-5ecd916443b9 -->

Seven years of an economic index $x$ and sales $Y$ (1000 units): (87, 13.1), (122, 17.4), (119, 15.3), (130, 22.8), (93, 11.6), (124, 19.2), (115, 14.7).

**Sums.** $\sum x = 790$, $\sum Y = 114.1$, $\sum xY = 13197.3$, $\sum x^2 = 90764$, $\sum Y^2 = 1947.59$.

**Pieces.** $7(13197.3) - 790(114.1) = 92381.1 - 90139 = 2242.1$. $7(90764) - 790^2 = 635348 - 624100 = 11248$. $7(1947.59) - 114.1^2 = 13633.13 - 13018.81 = 614.32$.

**(a) Line.** $b = 2242.1/11248 = 0.1993$; $a = 16.30 - 0.1993(112.86) = -6.20$. So $Y = -6.20 + 0.1993x$.

**(b) Correlation.** $r = 2242.1/\sqrt{11248 \times 614.32} = 2242.1/2628.7 = 0.853$: high.

**(c) Index 127.** $Y = -6.196 + 0.19933(127) = 19.12$ thousand units.

## Your turn: the producer and the index
<!-- bite: cd89816b-8a06-4b9c-a9db-d842eda090dd -->

A producer's sales (10,000 units) against an economic index over ten years gave $\sum x = 1311$, $\sum Y = 24.6$, $\sum xY = 3284.9$, $\sum x^2 = 177253$, $\sum Y^2 = 61.36$. Find the line and $r$.

<details><summary>Answer</summary>

$n\sum xY - \sum x\sum Y = 32849 - 32250.6 = 598.4$; $n\sum x^2 - (\sum x)^2 = 1772530 - 1718721 = 53809$; $n\sum Y^2 - (\sum Y)^2 = 613.6 - 605.16 = 8.44$.

$b = 598.4/53809 = 0.0111$; $a = 2.46 - 0.0111(131.1) = 1.002$; $Y = 1.002 + 0.0111x$. $r = 598.4/\sqrt{53809 \times 8.44} = 598.4/673.9 = 0.89$, high. At $x = 175$, $Y = 2.95$, about 29,500 units.

</details>

## Common pitfalls
<!-- bite: efd0ed8d-f142-47bd-837b-9044377fd516 -->

- Mixing up $\sum x^2$ and $(\sum x)^2$. Square each value then add, versus add then square.
- Rounding $b$ to two places before computing $a$; the intercept then drifts a lot because $\bar{x}$ is large.
- Saying a high $r$ proves that the index *causes* sales. It shows association only.
- Forecasting far outside the range of past $x$ (extrapolation) with the same confidence.

## Check your understanding
<!-- bite: 8a26c520-b3e6-43d6-ac15-25bb9a17745d -->

1. <!-- q: mcq id="f6991302-38b8-4789-aa25-7b87defafb05" -->
   A fitted line has $r = -0.92$. What does that say?

   - [ ] A weak positive relationship
   - [x] A very high negative relationship: $Y$ falls as $x$ rises
   - [ ] No relationship
   - [ ] The line is wrong, since $r$ cannot be negative

   <details><summary>Answer</summary>

   The size (0.92) is very high and the sign is negative.

   </details>

2. <!-- q: exact id="72af90c0-c913-4407-b173-7680c3b89edc" answer="2" -->
   The data $x = 2, 6, 4$ with $Y = 4, 8, 6$ lie exactly on a line. What is its intercept $a$?

   <details><summary>Answer</summary>

   Each $Y$ is $x + 2$, so $b = 1$ and $a = 2$.

   </details>

3. <!-- q: open id="f383d7cc-313a-4a89-9bdc-be5de93b99c5" -->
   A regression gives the slope $b = 0.0952$, with means $\bar{x} = 250$ and $\bar{Y} = 3.1$. Why should you not round $b$ to 0.10 before computing the intercept $a = \bar{Y} - b\bar{x}$?

   <details><summary>Answer</summary>

   The rounding error in $b$ is $0.10 - 0.0952 = 0.0048$, and it is multiplied by $\bar{x} = 250$: $a$ moves from $3.1 - 23.8 = -20.7$ to $3.1 - 25 = -21.9$, an error of 1.2, which is large compared with values near 3.

   </details>

## Before moving on
<!-- bite: 0c6f43fe-2117-42ab-979f-a42da2450d5e -->

You can fit, judge and use a least-squares forecast by hand. **Next:** [[production-planning-and-inventory-control/08-aggregate-planning|08 — Aggregate Planning]], which turns forecasts into a production plan.

## Related
<!-- bite: 51714edb-c3b9-434a-b30c-967f160cc861 -->

- [[production-planning-and-inventory-control/07-forecasting|Forecasting]]: time-series methods and error measures
- [[production-planning-and-inventory-control/ssg-439-question-bank|SSG 439 question bank]]: every regression question, with the papers' wording

## About this lesson
<!-- bite: 2a4265b3-c4c1-4cd3-9edb-a69c7a381566 -->

**Level:** Intermediate. **Covers:** the least-squares line and its properties, the normal equations, the correlation coefficient and its reading, trend projection, causal forecasting from an economic index (SSG 439 2023/24 Q2c; 2024/25 Q4b; 2025/26 Q1d; class test). **Sources:** the SSG 439 class notes and past papers; every number checked, and the picture drawn, by `scripts/diagrams/ppc_ssg439.py`. An optional part beside lesson 07.
