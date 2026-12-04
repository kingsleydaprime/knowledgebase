---
id: cdcae978-c828-4db6-b1f9-830a9252bcd2
---

# Linear Models and Regression

A linear model predicts from a weighted sum of the features.

## Before you start
<!-- bite: 3c3bad11-c551-4a07-bc44-c502e4a1d0bd -->

You should know what regression and classification are ([[machine-learning/01-foundations-of-ml/04-types-of-learning-1|What ML Is]]) and what MSE measures ([[machine-learning/05-model-evaluation/03-evaluation-metrics-3|Evaluation Metrics 3]] — or come back to it).

After this lesson you will be able to:

- fit a straight line by hand with the least-squares formulas, and check it beats another line;
- make a prediction from a linear regression model's weights;
- turn a logistic regression score into a probability and a class;
- say what a linear classifier can't do, and work out a ridge-regularized loss.

## What a linear model is
<!-- bite: d1a46677-fff4-4c01-8fe7-93c43a63ff6c -->

A linear model makes its prediction from a weighted sum of the features. It is the simplest kind of model, and it is the starting point for the Kernel Machines section that follows, which begins by saying that simple linear models fail when the data cannot be separated by a straight line.

Next: linear regression, then logistic regression for classes.

## Linear regression
<!-- bite: 8a3a5e7b-5b63-4ba5-a4be-f94c524bf362 -->

Linear regression predicts a number. For each feature it learns a weight, and the prediction is the weighted sum plus a starting value w₀:

$$
\hat{y} = w_0 + w_1 x_1 + w_2 x_2 + \cdots + w_n x_n
$$

The weights are chosen so that the total squared error on the training data is as small as possible (the least squares method). This is the same squared error we used in MSE (see [[machine-learning/05-model-evaluation/03-evaluation-metrics-3|regression metrics]]):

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

## Logistic regression and linear classifiers
<!-- bite: adebfcfd-0d2e-4a63-96cb-e3d42ac503b7 -->

Despite its name, logistic regression is a classification method. It first works out a score z from the features, then squeezes that score into a probability between 0 and 1 with the sigmoid function:

$$
z = w_1 x_1 + w_2 x_2 + \cdots + w_n x_n + b \qquad \sigma(z) = \frac{1}{1 + e^{-z}}
$$

If the probability is 0.5 or more, we predict class 1. Otherwise we predict class 0. Example: if z = 0.8,

$$
\sigma(0.8) = \frac{1}{1 + e^{-0.8}} = \frac{1}{1 + 0.4493} = 0.690
$$

which is above 0.5, so we predict class 1.

The boundary between the two classes is where z = 0, and that is a straight line (or a flat plane when there are more features). Any method that separates classes with a straight boundary like this is called a **linear classifier**. A linear SVM is another example.

## Seeing the sigmoid
<!-- bite: c83f0da3-3fd0-4205-8873-6d52a4388623 -->

The sigmoid takes any score z and squeezes it into a probability between 0 and 1. Every z above 0 lands above the 0.5 line, so it is class 1; every z below 0 is class 0. The green dot is the example above, z = 0.8 giving 0.69.

![The S-shaped sigmoid curve rising from 0 to 1, crossing the 0.5 threshold at z = 0; the point z = 0.8 sits at probability 0.69, in the class 1 region.](../images/sigmoid.svg)

## Worked example 4: logistic regression with two features
<!-- bite: 9469c40c-35e5-4bdd-a1b4-ddfc1912ca30 -->

A model has learned $w_1 = 0.5$, $w_2 = -1$ and $b = 0.2$. A new example has $x = (2, 3)$.

**Score:**

$$
z = 0.5 \times 2 + (-1) \times 3 + 0.2 = 1 - 3 + 0.2 = -1.8
$$

**Probability:** $e^{1.8} \approx 6.050$, so

$$
\sigma(-1.8) = \frac{1}{1 + e^{1.8}} = \frac{1}{7.050} \approx 0.142
$$

0.142 is below 0.5, so the model predicts **class 0**. Watch the sign: $e^{-z}$ with $z = -1.8$ is $e^{1.8}$. Any negative $z$ gives a probability below 0.5.

## Seeing example 4
<!-- bite: a7484dbc-b81a-4de1-a184-edc595390782 -->

The point sits on the low side of the S, below the threshold.

![The sigmoid curve with the 0.5 threshold. The point z = −1.8 sits at probability 0.142, below the threshold, so class 0.](../images/lm-ex4-logistic.svg)

## Strengths and weaknesses
<!-- bite: 14a03496-0221-41a8-8bfa-f4ec5cc1ce6e -->

- **Strengths:** very fast to train and to predict, works on large datasets, and is easy to explain, because each weight tells us how much a feature pushes the result up or down.
- **Weaknesses:** it can only draw straight boundaries. If the classes are tangled together, a linear model underfits (see [[machine-learning/05-model-evaluation/04-overfitting-and-regularization|overfitting]]). Kernel machines fix this, and they come next.

```python
from sklearn.linear_model import LinearRegression, LogisticRegression

reg = LinearRegression().fit(X_train, y_train)   # predicts a number
clf = LogisticRegression().fit(X_train, y_train) # predicts a class
print(clf.score(X_test, y_test))
```

## Polynomial regression — curved relationships
<!-- bite: bdb044f9-8221-4080-874f-d899ddac2a84 -->

Still linear *in the weights*, but you add powers of features (`x², x³`) so the model can fit curves. Powerful but the classic overfitting trap: a high enough degree fits the training points perfectly and generalizes terribly ([[machine-learning/05-model-evaluation/04-overfitting-and-regularization|overfitting]]). Degree is a hyperparameter to tune, not maximize.

## Regularization — the cure for overfitting
<!-- bite: 01370fe4-0bb5-40c5-bba1-805e3f71c58b -->

The single most important idea attached to linear models: add a penalty on large weights to the loss, discouraging the model from fitting noise. Three flavors:

| Method | Penalty | Effect |
|---|---|---|
| **Ridge (L2)** | sum of squared weights | shrinks all weights toward zero, none exactly zero — handles correlated features well |
| **Lasso (L1)** | sum of absolute weights | drives some weights to *exactly* zero → automatic **feature selection** |
| **Elastic Net** | mix of L1 + L2 | best of both; the pragmatic default when unsure |

```python
from sklearn.linear_model import Ridge, Lasso
Ridge(alpha=1.0).fit(X_train, y_train)   # alpha = regularization strength, a key hyperparameter
```

Regularization is the concrete mechanism behind the bias-variance tradeoff ([[machine-learning/05-model-evaluation/04-overfitting-and-regularization|overfitting & regularization]]): more penalty = simpler model = more bias, less variance. `alpha` is tuned via [[machine-learning/05-model-evaluation/05-validation-and-tuning|cross-validation]]. The same L1/L2 idea reappears in deep learning as weight decay.

## Worked example 5: what ridge changes
<!-- bite: 5ecd4024-4bda-4bbe-81fd-061c0f34c411 -->

Ridge adds a penalty to the squared error: $\text{loss} = \sum (y_i - \hat{y}_i)^2 + \alpha \sum w_j^2$. Two models were fitted to the same data, and $\alpha = 0.1$.

| | Squared error | Weights | Penalty $0.1 \times \sum w^2$ | Ridge loss |
|---|---|---|---|---|
| A | 10 | 3 and 0.1 | $0.1 \times (9 + 0.01) = 0.901$ | 10.901 |
| B | 8 | 8 and −6 | $0.1 \times (64 + 36) = 10$ | 18 |

Plain least squares prefers B, because $8 < 10$. Ridge prefers A, because $10.901 < 18$. B fits the training data slightly better, but only with huge weights, which is the classic sign of fitting noise. A bigger α pushes even harder towards small weights.

## Seeing example 5
<!-- bite: 2d079741-8661-43b1-b75b-92de858cfd1f -->

Blue is the squared error and orange is the penalty. B's huge weights make its orange part bigger than its whole error.

![Two bars. Model A: squared error 10 plus penalty 0.901 gives 10.901. Model B: squared error 8 plus penalty 10 gives 18. Least squares picks B; ridge picks A.](../images/lm-ex5-ridge.svg)

## When regression is the right tool
<!-- bite: 9cbc75d4-b30f-4f95-853c-08e95ff64043 -->

For **structured/tabular data**, a regularized linear or logistic model is often competitive with far fancier methods, trains instantly, and is interpretable — a real advantage when you need to *explain* a decision ([[machine-learning/12-building-and-fine-tuning/04-explainable-ai|explainable AI]]). Reach past it to [[machine-learning/06-classical-ml/10-decision-trees-6|trees/ensembles]] when relationships are strongly non-linear, or to [[machine-learning/08-deep-learning/index|deep learning]] for unstructured data (text/images).

## Check your understanding
<!-- bite: e9a42d21-d5ff-4c74-a6ec-89d48b17051b -->

Try each one before you open the answer.

1. <!-- q: exact id="02c92949" answer="7" accept="seven" -->
   A model learned w₀ = 5, w₁ = 2 and w₂ = −1. Predict ŷ for x₁ = 3 and x₂ = 4.

   <details><summary>Answer</summary>

   ŷ = 5 + 2 × 3 + (−1) × 4 = 5 + 6 − 4 = 7.

   </details>

2. <!-- q: mcq id="785b2af3" -->
   Logistic regression gives z = −1. Is the prediction class 0 or class 1?

   - [x] Class 0
   - [ ] Class 1

   <details><summary>Answer</summary>

   σ(−1) = 1 / (1 + e¹) ≈ 0.269, which is below 0.5, so class 0. (Quick check: any z below 0 gives class 0.)

   </details>

3. <!-- q: mcq id="4d2c6ae0" -->
   You want regularization that drives some weights to exactly zero, so it picks features for you. Which one?

   - [ ] Ridge (L2)
   - [x] Lasso (L1)

   <details><summary>Answer</summary>

   Lasso (L1). Ridge shrinks every weight toward zero, but none become exactly zero. Elastic Net mixes the two.

   </details>

4. <!-- q: gap id="cf97a960" answers="classification|classifying" -->
   Fill in the gap. Despite its name, logistic regression is a ___ method.

   <details><summary>Answer</summary>

   Classification. It turns a score into a probability with the sigmoid, then predicts class 1 if the probability is 0.5 or more.

   </details>

5. <!-- q: open id="0d6e2d5a" -->
   Why does a linear model underfit when the classes are tangled together?

   <details><summary>Answer</summary>

   It can only draw straight boundaries (z = 0 is a straight line or flat plane).

   </details>

## Check your understanding: worked problems
<!-- bite: f0ee0315-c5d0-4f4a-9ec5-3cb0486816f5 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="f563b627" answer="9" -->
   w₀ = 1, w₁ = 0.5 and w₂ = 2. Predict ŷ for x₁ = 4 and x₂ = 3.

   <details><summary>Answer</summary>

   9. 1 + 0.5 × 4 + 2 × 3 = 1 + 2 + 6 = 9.

   </details>

2. <!-- q: exact id="1c6524e3" answer="0.5" accept="1/2" -->
   What is σ(0), the sigmoid of zero?

   <details><summary>Answer</summary>

   0.5. 1 ÷ (1 + e⁰) = 1/2. z = 0 is exactly the decision boundary.

   </details>

3. <!-- q: exact id="2965f416" answer="0.880797077978" sigfigs="2" -->
   Logistic regression gives z = 2. What is the probability of class 1?

   <details><summary>Answer</summary>

   About 0.88. σ(2) = 1 ÷ (1 + e⁻²) = 1 ÷ 1.1353 ≈ 0.881, so it predicts class 1.

   </details>

4. <!-- q: sketch id="f3d75f5e" -->
   Sketch the sigmoid σ(z) for z from −6 to 6. Mark σ(0), the 0.5 threshold, and which side is class 1.

   <details><summary>Answer</summary>

   ![The S-shaped sigmoid curve rising from 0 to 1, crossing the 0.5 threshold at z = 0; the point z = 0.8 sits at probability 0.69, in the class 1 region.](../images/sigmoid.svg)

   What to check:
   - An S shape that never goes below 0 or above 1.
   - It passes through (0, 0.5).
   - Positive z is above 0.5, which is class 1; negative z is class 0.
   - It is almost flat beyond about ±4.

   </details>

5. <!-- q: gap id="0f6d2a8e" answers="3.5;-2|−2" -->
   Fill in the gaps. Fit a least-squares line to the points (1, 2), (2, 4) and (3, 9). The slope is ___ and the intercept is ___.

   <details><summary>Answer</summary>

   $\bar{x} = 2$ and $\bar{y} = 5$. The products are $(-1)(-3) + 0 \times (-1) + 1 \times 4 = 7$, and $\sum (x - \bar{x})^2 = 2$. Slope $= \frac{7}{2} = 3.5$. Intercept $= 5 - 3.5 \times 2 = -2$.

   </details>

6. <!-- q: exact id="c39b71f4" answer="14.5" -->
   A ridge model has squared error 12, weights 2 and −1, and $\alpha = 0.5$. What is its ridge loss?

   <details><summary>Answer</summary>

   14.5. Penalty $= 0.5 \times (2^2 + (-1)^2) = 0.5 \times 5 = 2.5$. Loss $= 12 + 2.5 = 14.5$.

   </details>

## Before moving on
<!-- bite: e31518cb-5fa9-483d-ae49-64bd28c57615 -->

A linear model predicts from a weighted sum of the features. Linear regression gives a number, chosen by least squares. Logistic regression squeezes the sum into a probability with the sigmoid. Both can only draw straight boundaries.

**Next:** [[machine-learning/06-classical-ml/16-kernel-machines|Kernel Machines]]. Kernel machines fix the straight-line problem.

## About this lesson
<!-- bite: 6ca82c5d-554a-4fe9-89fb-bfbc202f9938 -->

**Level:** Intermediate. **Covers:** linear regression, least squares with the one-feature formulas and three worked fits (a new line, comparing with another line, Mama Put's 71 and −15), a two-feature logistic example, a ridge loss worked out, logistic regression and the sigmoid, linear classifiers, polynomial regression and regularization. The polynomial and regularization parts come from the roadmap.sh machine-learning roadmap. **Source:** SSG 535 (Introduction to Machine Learning) class notes, 2025/2026 first semester. The wording is kept from the notes; the worked examples, headings, links and checks were added. The new examples' numbers are asserted by `scripts/diagrams/ml_more_examples_3.py`.
