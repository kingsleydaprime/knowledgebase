---
id: cdcae978-c828-4db6-b1f9-830a9252bcd2
---

# Linear Models 1: Linear Regression and Least Squares

Our models so far used distance, questions and probability. But what is the simplest model of all? A weighted sum of the features: a linear model.

## Before you start
<!-- bite: 3c3bad11-c551-4a07-bc44-c502e4a1d0bd -->

You should know what regression and classification are ([[machine-learning/01-foundations-of-ml/04-types-of-learning-1|What ML Is]]) and what MSE measures ([[machine-learning/05-model-evaluation/05-evaluation-metrics-5|Evaluation Metrics 5]] — or come back to it).

After this lesson you will be able to:

- make a prediction from a linear regression model's weights;
- fit a straight line by hand with the least-squares formulas;
- show that the least-squares line beats another line on the same points.

## What a linear model is
<!-- bite: d1a46677-fff4-4c01-8fe7-93c43a63ff6c -->

A linear model makes its prediction from a weighted sum of the features. It is the simplest kind of model, and it is the starting point for the Kernel Machines section that follows, which begins by saying that simple linear models fail when the data cannot be separated by a straight line.

And here "weight" is back, from [[machine-learning/01-foundations-of-ml/02-what-is-a-model|What Is a Model]]. Just to remind you: a weight is one of the numbers a model learns, like the 71 and −15 in the Mama Put model. So a weighted sum means: multiply each feature by its weight, then add them all up.

Next: linear regression, then how `fit` finds the line.

## Linear regression
<!-- bite: 8a3a5e7b-5b63-4ba5-a4be-f94c524bf362 -->

Linear regression predicts a number. For each feature it learns a weight, and the prediction is the weighted sum plus a starting value w₀:

$$
\hat{y} = w_0 + w_1 x_1 + w_2 x_2 + \cdots + w_n x_n
$$

The weights are chosen so that the total squared error on the training data is as small as possible (the least squares method). This is the same squared error we used in MSE (see [[machine-learning/05-model-evaluation/05-evaluation-metrics-5|regression metrics]]):

$$
\min \sum_{i=1}^{N} (y_i - \hat{y}_i)^2
$$

Example: suppose the model learned w₀ = 10 and w₁ = 3, and x₁ = 4:

$$
\hat{y} = 10 + 3 \times 4 = 22
$$

## Seeing least squares
<!-- bite: c1b0c022-beed-46e1-b3c2-debfbf010eef -->

Each orange bar is a residual, the gap between a point and the line. Least squares picks the one line that makes the sum of the squared bars as small as possible.

![Six points with the least-squares line through them and the vertical residual gaps between each point and the line.](../images/least-squares-line.svg)

## How fit finds the line
<!-- bite: 46b786f4-0fd8-4b40-8349-3ba10154e32a -->

With one feature, least squares has a short answer. First the idea in words: the best line always passes through the **average point** $(\bar{x}, \bar{y})$, and its slope is how much $x$ and $y$ move together, divided by how much $x$ moves on its own.

$$
w_1 = \frac{\sum (x_i - \bar{x})(y_i - \bar{y})}{\sum (x_i - \bar{x})^2} \qquad w_0 = \bar{y} - w_1 \bar{x}
$$

Here $\bar{x}$ and $\bar{y}$ are the averages of the $x$ and $y$ values. Proving that this slope makes the squared error smallest needs calculus ([[machine-learning/07-linear-algebra-calculus-and-optimisation/02-calculus/01-derivatives|Derivatives]]). Using it only needs a table.

Next: three worked examples of fitting.

## Worked example 1: fitting a line by hand
<!-- bite: 1daa251d-897a-44d0-87d3-1e13d6e6a7cc -->

Four points: (1, 3), (2, 5), (3, 4), (4, 8). The averages are $\bar{x} = \frac{10}{4} = 2.5$ and $\bar{y} = \frac{20}{4} = 5$.

| $x$ | $y$ | $x - \bar{x}$ | $y - \bar{y}$ | product | $(x - \bar{x})^2$ |
|---|---|---|---|---|---|
| 1 | 3 | −1.5 | −2 | 3 | 2.25 |
| 2 | 5 | −0.5 | 0 | 0 | 0.25 |
| 3 | 4 | 0.5 | −1 | −0.5 | 0.25 |
| 4 | 8 | 1.5 | 3 | 4.5 | 2.25 |
| **Sum** | | | | **7** | **5** |

$$
w_1 = \frac{7}{5} = 1.4 \qquad w_0 = 5 - 1.4 \times 2.5 = 1.5
$$

The line is $\hat{y} = 1.5 + 1.4x$. For $x = 5$ it predicts $1.5 + 1.4 \times 5 = 8.5$.

## Seeing example 1
<!-- bite: 468a7e5e-bba5-41f4-8daa-f2fcce091bbd -->

The line goes through the average point (2.5, 5). The red dashes are the misses it keeps as small as possible.

![Four points (1, 3), (2, 5), (3, 4), (4, 8) with the least-squares line y = 1.5 + 1.4x passing through their average point (2.5, 5); dashed red lines show each miss.](../images/lm-ex1-fit.svg)

## Worked example 2: why it is the best line
<!-- bite: 42bc0647-7343-47eb-bd03-ea4e85f74a36 -->

Compare our line with another reasonable guess, $\hat{y} = 2x$, on the same four points:

| $x$ | $y$ | $1.5 + 1.4x$ | miss² | $2x$ | miss² |
|---|---|---|---|---|---|
| 1 | 3 | 2.9 | 0.01 | 2 | 1 |
| 2 | 5 | 4.3 | 0.49 | 4 | 1 |
| 3 | 4 | 5.7 | 2.89 | 6 | 4 |
| 4 | 8 | 7.1 | 0.81 | 8 | 0 |
| **Sum** | | | **4.2** | | **6** |

$y = 2x$ hits the last point exactly, yet its total is bigger, 6 against 4.2. Least squares judges the whole set, not one point. No straight line can get below 4.2 on these points.

## Seeing example 2
<!-- bite: e0288a3b-6beb-4cba-a7f6-c88e18ae5f3f -->

Each pink square has a miss as its side, so its area is the squared miss.

![Two panels with the same four points. Left, the least-squares line y = 1.5 + 1.4x, whose squared misses add to 4.2. Right, the line y = 2x, whose squared misses add to 6. Pink squares show each squared miss.](../images/lm-ex2-compare.svg)

## Worked example 3: Mama Put's 71 and −15
<!-- bite: b442925d-ab2a-479e-b0fd-b2a1a7d82690 -->

In [[machine-learning/01-foundations-of-ml/10-scikit-learn-1/index|scikit-learn 1]], `fit` learned 71 and −15 from six days. Now the formula gives the same. Rained is $x$: 0, 0, 1, 0, 1, 0. Plates is $y$: 70, 74, 57, 72, 55, 68.

$\bar{x} = \frac{2}{6} = \frac{1}{3}$ and $\bar{y} = \frac{396}{6} = 66$. The dry days have $x - \bar{x} = -\frac{1}{3}$ and $y - \bar{y} = 4, 8, 6, 2$. The rainy days have $x - \bar{x} = \frac{2}{3}$ and $y - \bar{y} = -9, -11$.

$$
\sum (x - \bar{x})(y - \bar{y}) = -\tfrac{1}{3}(4 + 8 + 6 + 2) + \tfrac{2}{3}(-9 - 11) = -\tfrac{20}{3} - \tfrac{40}{3} = -20
$$

$$
\sum (x - \bar{x})^2 = 4 \times \tfrac{1}{9} + 2 \times \tfrac{4}{9} = \tfrac{4}{3} \qquad w_1 = \frac{-20}{4/3} = -15 \qquad w_0 = 66 - (-15) \times \tfrac{1}{3} = 71
$$

Exactly what `fit` found.

## Seeing example 3
<!-- bite: 92a6fe03-da1c-49d3-a95d-09a58d15403b -->

The same six days, and the same line, now found with the formula.

![Six days plotted: four dry days at 70, 74, 72 and 68 plates, two rainy days at 57 and 55. An orange line passes through 71 at dry and 56 at rained. The slope is labelled minus 15.](../images/ml-rain-fit.svg)

## Check your understanding
<!-- bite: e9a42d21-d5ff-4c74-a6ec-89d48b17051b -->

Try each one before you open the answer.

1. <!-- q: exact id="02c92949" answer="7" accept="seven" -->
   A model learned w₀ = 5, w₁ = 2 and w₂ = −1. Predict ŷ for x₁ = 3 and x₂ = 4.

   <details><summary>Answer</summary>

   ŷ = 5 + 2 × 3 + (−1) × 4 = 5 + 6 − 4 = 7.

   </details>

2. <!-- q: gap id="eabb25db" answers="squared|squares" -->
   Fill in the gap. Least squares picks the weights that make the sum of the ___ errors as small as possible.

   <details><summary>Answer</summary>

   Squared. Squaring makes every miss positive and makes big misses count more.

   </details>

3. <!-- q: mcq id="c45b4d32" -->
   With one feature, the least-squares line always passes through which point?

   - [ ] The origin, (0, 0)
   - [x] The average point, $(\bar{x}, \bar{y})$
   - [ ] The first training point

   <details><summary>Answer</summary>

   The average point. That is why the intercept is $w_0 = \bar{y} - w_1 \bar{x}$.

   </details>

## Check your understanding: worked problems
<!-- bite: f0ee0315-c5d0-4f4a-9ec5-3cb0486816f5 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="f563b627" answer="9" -->
   w₀ = 1, w₁ = 0.5 and w₂ = 2. Predict ŷ for x₁ = 4 and x₂ = 3.

   <details><summary>Answer</summary>

   9. 1 + 0.5 × 4 + 2 × 3 = 1 + 2 + 6 = 9.

   </details>

2. <!-- q: gap id="0f6d2a8e" answers="3.5;-2|−2" -->
   Fill in the gaps. Fit a least-squares line to the points (1, 2), (2, 4) and (3, 9). The slope is ___ and the intercept is ___.

   <details><summary>Answer</summary>

   $\bar{x} = 2$ and $\bar{y} = 5$. The products are $(-1)(-3) + 0 \times (-1) + 1 \times 4 = 7$, and $\sum (x - \bar{x})^2 = 2$. Slope $= \frac{7}{2} = 3.5$. Intercept $= 5 - 3.5 \times 2 = -2$.

   </details>

## Before moving on
<!-- bite: e31518cb-5fa9-483d-ae49-64bd28c57615 -->

A linear model predicts from a weighted sum of the features. Least squares picks the weights: with one feature the slope is $\frac{\sum (x - \bar{x})(y - \bar{y})}{\sum (x - \bar{x})^2}$, and the line passes through the average point. No other straight line has a smaller sum of squared misses.

**Next:** [[machine-learning/06-classical-ml/24-linear-models-2|Linear Models 2]]. The same weighted sum, turned into a probability so it can predict a class, and a way to keep the weights in check.

## About this lesson
<!-- bite: 6ca82c5d-554a-4fe9-89fb-bfbc202f9938 -->

**Level:** Intermediate. **Covers:** linear regression and least squares, with the one-feature formulas and three worked fits (a new line, comparing with another line, Mama Put's 71 and −15). Part 1 of 2 on linear models. **Source:** SSG 535 (Introduction to Machine Learning) class notes, 2025/2026 first semester. The wording is kept from the notes; the worked examples, headings, links and checks were added. The examples' numbers are asserted by `scripts/diagrams/ml_more_examples_3.py`. Split from the longer lesson on 2026-12-04, so each part fits one sitting.
