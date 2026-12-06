---
id: a00cc136-fd79-4944-9c1f-a1c25b2fc4b3
---

# Linear Models 2: Logistic Regression and Regularization

Linear Models 1 predicted a number. But what if we want a class, like yes or no? That's logistic regression.

## Before you start
<!-- bite: 22b9cc8e-119f-4d4a-a248-a956880e3f91 -->

Read [[machine-learning/06-classical-ml/23-linear-models-1|Linear Models 1]] first.

After this lesson you will be able to:

- turn a logistic regression score into a probability and a class;
- say what a linear classifier can't do;
- say what regularization is for, and work out a ridge loss.

## What logistic regression and regularization are
<!-- bite: 8fc8221e-ac78-463e-8ca5-2f22f2b59880 -->

Linear Models 1 predicted a number. Logistic regression keeps the same weighted sum but squeezes it into a probability, so it can predict a class. Regularization is a penalty that stops the weights growing too big and fitting noise.

Next: logistic regression, then what linear models can't do, then regularization.

## Logistic regression and linear classifiers
<!-- bite: adebfcfd-0d2e-4a63-96cb-e3d42ac503b7 -->

So how do you squeeze any score, even 50 or −3, into a probability between 0 and 1?

Despite its name, logistic regression is a classification method. It first works out a score z from the features, then squeezes that score into a probability between 0 and 1 with the sigmoid function:

$$
z = w_1 x_1 + w_2 x_2 + \cdots + w_n x_n + b \qquad \sigma(z) = \frac{1}{1 + e^{-z}}
$$

If the probability is 0.5 or more, we predict class 1. Otherwise we predict class 0. Example: if z = 0.8,

$$
\sigma(0.8) = \frac{1}{1 + e^{-0.8}} = \frac{1}{1 + 0.4493} = 0.690
$$

which is above 0.5, so we predict class 1.

The boundary between the two classes is where z = 0, and that is a straight line (or a flat plane when there are more features). Any method that separates classes with a straight boundary like this is called a **linear classifier**. A linear SVM is another example (SVMs come in [[machine-learning/06-classical-ml/26-kernel-machines-2|Kernel Machines 2]]).

## Seeing the sigmoid
<!-- bite: c83f0da3-3fd0-4205-8873-6d52a4388623 -->

The sigmoid takes any score z and squeezes it into a probability between 0 and 1. Every z above 0 lands above the 0.5 line, so it is class 1; every z below 0 is class 0. The green dot is the example above, z = 0.8 giving 0.69.

![The S-shaped sigmoid curve rising from 0 to 1, crossing the 0.5 threshold at z = 0; the point z = 0.8 sits at probability 0.69, in the class 1 region.](../images/sigmoid.svg)

## Worked example 1: logistic regression with two features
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

## Seeing example 1
<!-- bite: a7484dbc-b81a-4de1-a184-edc595390782 -->

The point sits on the low side of the S, below the threshold.

![The sigmoid curve with the 0.5 threshold. The point z = −1.8 sits at probability 0.142, below the threshold, so class 0.](../images/lm-ex4-logistic.svg)

## Strengths and weaknesses
<!-- bite: 14a03496-0221-41a8-8bfa-f4ec5cc1ce6e -->

- **Strengths:** very fast to train and to predict, works on large datasets, and is easy to explain, because each weight tells us how much a feature pushes the result up or down.
- **Weaknesses:** it can only draw straight boundaries. If the classes are tangled together, a linear model underfits (see [[machine-learning/05-model-evaluation/06-overfitting-and-regularization-1|overfitting]]). Kernel machines fix this, and they come next.

```python
from sklearn.linear_model import LinearRegression, LogisticRegression

reg = LinearRegression().fit(X_train, y_train)   # predicts a number
clf = LogisticRegression().fit(X_train, y_train) # predicts a class
print(clf.score(X_test, y_test))
```

## Polynomial regression — curved relationships
<!-- bite: bdb044f9-8221-4080-874f-d899ddac2a84 -->

But what if the relationship isn't a straight line at all?

Still linear *in the weights*, but you add powers of features (`x², x³`) so the model can fit curves. Powerful but the classic overfitting trap: a high enough degree fits the training points perfectly and generalizes terribly ([[machine-learning/05-model-evaluation/06-overfitting-and-regularization-1|overfitting]]). Degree is a hyperparameter to tune, not maximize.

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

Regularization is the concrete mechanism behind the bias-variance tradeoff ([[machine-learning/05-model-evaluation/07-overfitting-and-regularization-2|overfitting & regularization]]): more penalty = simpler model = more bias, less variance. `alpha` is tuned via [[machine-learning/05-model-evaluation/08-validation-and-tuning-1|cross-validation]]. The same L1/L2 idea reappears in deep learning as weight decay.

## Worked example 2: what ridge changes
<!-- bite: 5ecd4024-4bda-4bbe-81fd-061c0f34c411 -->

Ridge adds a penalty to the squared error: $\text{loss} = \sum (y_i - \hat{y}_i)^2 + \alpha \sum w_j^2$. Two models were fitted to the same data, and $\alpha = 0.1$.

| | Squared error | Weights | Penalty $0.1 \times \sum w^2$ | Ridge loss |
|---|---|---|---|---|
| A | 10 | 3 and 0.1 | $0.1 \times (9 + 0.01) = 0.901$ | 10.901 |
| B | 8 | 8 and −6 | $0.1 \times (64 + 36) = 10$ | 18 |

Plain least squares prefers B, because $8 < 10$. Ridge prefers A, because $10.901 < 18$. B fits the training data slightly better, but only with huge weights, which is the classic sign of fitting noise. A bigger α pushes even harder towards small weights.

## Seeing example 2
<!-- bite: 2d079741-8661-43b1-b75b-92de858cfd1f -->

Blue is the squared error and orange is the penalty. B's huge weights make its orange part bigger than its whole error.

![Two bars. Model A: squared error 10 plus penalty 0.901 gives 10.901. Model B: squared error 8 plus penalty 10 gives 18. Least squares picks B; ridge picks A.](../images/lm-ex5-ridge.svg)

## When regression is the right tool
<!-- bite: 9cbc75d4-b30f-4f95-853c-08e95ff64043 -->

For **structured/tabular data**, a regularized linear or logistic model is often competitive with far fancier methods, trains instantly, and is interpretable — a real advantage when you need to *explain* a decision ([[machine-learning/12-building-and-fine-tuning/04-explainable-ai|explainable AI]]). Reach past it to [[machine-learning/06-classical-ml/16-decision-trees-8|trees/ensembles]] when relationships are strongly non-linear, or to [[machine-learning/08-deep-learning/index|deep learning]] for unstructured data (text/images).

## Check your understanding
<!-- bite: 520a7293-3758-4110-9558-77eedf12db8f -->

Try each one before you open the answer.

1. <!-- q: mcq id="785b2af3" -->
   Logistic regression gives z = −1. Is the prediction class 0 or class 1?

   - [x] Class 0
   - [ ] Class 1

   <details><summary>Answer</summary>

   σ(−1) = 1 / (1 + e¹) ≈ 0.269, which is below 0.5, so class 0. (Quick check: any z below 0 gives class 0.)

   </details>

2. <!-- q: mcq id="4d2c6ae0" -->
   You want regularization that drives some weights to exactly zero, so it picks features for you. Which one?

   - [ ] Ridge (L2)
   - [x] Lasso (L1)

   <details><summary>Answer</summary>

   Lasso (L1). Ridge shrinks every weight toward zero, but none become exactly zero. Elastic Net mixes the two.

   </details>

3. <!-- q: gap id="cf97a960" answers="classification|classifying" -->
   Fill in the gap. Despite its name, logistic regression is a ___ method.

   <details><summary>Answer</summary>

   Classification. It turns a score into a probability with the sigmoid, then predicts class 1 if the probability is 0.5 or more.

   </details>

4. <!-- q: open id="0d6e2d5a" -->
   Why does a linear model underfit when the classes are tangled together?

   <details><summary>Answer</summary>

   It can only draw straight boundaries (z = 0 is a straight line or flat plane).

   </details>

## Check your understanding: worked problems
<!-- bite: 14a96aa0-c40d-4cc8-a466-9cc93788afb1 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="1c6524e3" answer="0.5" accept="1/2" -->
   What is σ(0), the sigmoid of zero?

   <details><summary>Answer</summary>

   0.5. 1 ÷ (1 + e⁰) = 1/2. z = 0 is exactly the decision boundary.

   </details>

2. <!-- q: exact id="2965f416" answer="0.880797077978" sigfigs="2" -->
   Logistic regression gives z = 2. What is the probability of class 1?

   <details><summary>Answer</summary>

   About 0.88. σ(2) = 1 ÷ (1 + e⁻²) = 1 ÷ 1.1353 ≈ 0.881, so it predicts class 1.

   </details>

3. <!-- q: sketch id="f3d75f5e" -->
   Sketch the sigmoid σ(z) for z from −6 to 6. Mark σ(0), the 0.5 threshold, and which side is class 1.

   <details><summary>Answer</summary>

   ![The S-shaped sigmoid curve rising from 0 to 1, crossing the 0.5 threshold at z = 0; the point z = 0.8 sits at probability 0.69, in the class 1 region.](../images/sigmoid.svg)

   What to check:
   - An S shape that never goes below 0 or above 1.
   - It passes through (0, 0.5).
   - Positive z is above 0.5, which is class 1; negative z is class 0.
   - It is almost flat beyond about ±4.

   </details>

4. <!-- q: exact id="c39b71f4" answer="14.5" -->
   A ridge model has squared error 12, weights 2 and −1, and $\alpha = 0.5$. What is its ridge loss?

   <details><summary>Answer</summary>

   14.5. Penalty $= 0.5 \times (2^2 + (-1)^2) = 0.5 \times 5 = 2.5$. Loss $= 12 + 2.5 = 14.5$.

   </details>

## Before moving on
<!-- bite: c3db99e8-6deb-47fd-96a3-0b233f8eb489 -->

Logistic regression squeezes a weighted sum into a probability with the sigmoid: 0.5 or more is class 1. Linear and logistic regression can only draw straight boundaries. Ridge and lasso add a penalty on the weights, so a model that fits only slightly better with huge weights loses.

**Next:** [[machine-learning/06-classical-ml/25-kernel-machines-1|Kernel Machines 1]]. Kernel machines fix the straight-line problem.

## About this lesson
<!-- bite: 4874553f-f357-45cf-a120-aaa79387a691 -->

**Level:** Intermediate. **Covers:** logistic regression and the sigmoid with a two-feature worked example, linear classifiers, strengths and weaknesses, polynomial regression, and regularization with a ridge loss worked out. Part 2 of 2 on linear models. The polynomial and regularization parts come from the roadmap.sh machine-learning roadmap. **Source:** SSG 535 (Introduction to Machine Learning) class notes, 2025/2026 first semester. The wording is kept from the notes; the worked examples, headings, links and checks were added. The examples' numbers are asserted by `scripts/diagrams/ml_more_examples_3.py`. Split from the longer lesson on 2026-12-04, so each part fits one sitting.
