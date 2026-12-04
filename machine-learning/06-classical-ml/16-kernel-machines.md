---
id: 1a468ea4-9343-4012-b991-5e1dee4b6711
---

# Kernel Machines and Support Vector Machines

Kernel machines let linear models solve problems a straight line can't.

## Before you start
<!-- bite: b939c4db-d7c9-448a-a70a-25ebbe70b311 -->

You should know what a linear classifier is and why it fails on tangled data ([[machine-learning/06-classical-ml/15-linear-models-and-regression|Linear Models and Regression]]), and how to take the dot product of two vectors ([[mathematics/04-linear-algebra/02-vectors/03-vectors-3|Vectors 3]]): multiply matching parts and add, so $(1, 2) \cdot (3, 1) = 3 + 2 = 5$.

After this lesson you will be able to:

- explain the kernel trick in plain words;
- name four common kernels and what each is good for;
- weigh a kernel SVM against a linear classifier for a given dataset;
- calculate a mapping, a polynomial kernel, an RBF kernel and an SVM decision value by hand.

## What kernel machines are
<!-- bite: 6cfaf886-fe47-4d6d-a3f2-92af4fcaf9f0 -->

Kernel Machines are a class of algorithms for pattern analysis, whose best known member is the **Support-Vector Machine (SVM)**. It uses a mathematical function called a **kernel function**, to process data in an implicit, high-dimensional feature space without explicitly calculating the transformed coordinates. This approach, known as the **kernel trick**, enables linear models to solve complex, non-linear problems efficiently.

Some problems cannot be solved well by simple linear models, because the data cannot be separated by a straight line. Kernel machines are one way to solve this.

Next: what a kernel function computes, then the kernel trick.

## What a kernel function computes
<!-- bite: 0b0b212b-5a2e-4da9-bab1-1b46fc07fa4a -->

Mathematically, a kernel function K(x,y) computes an inner product in a transformed space:

$$
K(x, y) = \phi(x) \cdot \phi(y)
$$

where φ(x) is a transformation that maps input data into a higher-dimensional space.

Kernel methods are especially useful in classification and regression problems where traditional linear models fail. They enable algorithms like Support Vector Machines (SVMs) and Kernel Ridge Regression to capture nonlinear relationships without explicitly performing complex transformations.

## Kernel Trick
<!-- bite: 6512906a-6165-44cb-a310-806055f651e0 -->

The kernel trick is a mathematical technique that allows machine learning models to operate in higher-dimensional spaces without explicitly computing the transformation. Instead of performing expensive feature mapping, the kernel trick directly computes the similarity between data points in the transformed space using kernel functions.

For example, instead of manually transforming two-dimensional data into three-dimensional space, a kernel function calculates the transformed dot product directly. This avoids computational complexity and enables algorithms to work with large datasets efficiently.

Common kernel functions include:

| Kernel | What it is good for |
| --- | --- |
| **Linear Kernel** | Suitable for simple, linearly separable data |
| **Polynomial Kernel** | Captures complex decision boundaries |
| **Radial Basis Function (RBF) Kernel** | Highly effective for nonlinear problems |
| **Sigmoid Kernel** | Neural networks, mimicking the behaviours of activation functions |

## Seeing the kernel trick
<!-- bite: b1d68ccb-fd77-48e6-8d2b-c2678e065000 -->

On the left, the classes sit on a line with A in the middle, so no single cut separates them. Map each x to (x, x²) and the B points rise high above the A points, so a straight line now separates them. A kernel gets that effect without computing the new coordinates.

![Left: points on a line, with class A in the middle and class B on both sides, so they can’t be separated with one cut. Right: the same points mapped to (x, x squared), where a horizontal line separates them.](../images/kernel-lift.svg)

## Worked example 1: lifting points so a line can split them
<!-- bite: 779a96b2-532c-470a-882f-01d364417e46 -->

The picture's points, on one line: class A at −1.2, −0.6, 0, 0.5 and 1.1; class B at −3, −2.4, −2, 2.1, 2.6 and 3.1. B is on both sides of A, so no single cut separates them.

Map each $x$ to $(x, x^2)$:

- Class A: $x^2$ = 1.44, 0.36, 0, 0.25, 1.21. The largest is **1.44**.
- Class B: $x^2$ = 9, 5.76, 4, 4.41, 6.76, 9.61. The smallest is **4**.

Every A is now below 1.44 and every B is above 4. So the flat line $x^2 = 2.5$ (any value between 1.44 and 4 works) separates them. A straight boundary in the new space is a curved one, $|x| = \sqrt{2.5} \approx 1.58$, in the old.

## Seeing example 1
<!-- bite: e8d05374-bab9-45d4-b4e7-943dbd1cf6de -->

The same points, lifted onto the curve $x^2$. The green line now separates the classes.

![Points mapped to (x, x squared): class A rises at most to 1.44, class B at least to 4, so the horizontal line x² = 2.5 separates them.](../images/km-ex1-lift.svg)

## Worked example 2: the kernel trick, checked by hand
<!-- bite: 8ca77960-3112-427d-aa8a-1a07bef4d784 -->

For two features, the mapping $\phi(x) = (x_1^2,\ \sqrt{2}\,x_1 x_2,\ x_2^2)$ goes with the kernel $K(x, y) = (x \cdot y)^2$. Take $x = (1, 2)$ and $y = (3, 1)$.

**The long way, map then dot:** $\phi(x) = (1,\ 2\sqrt{2},\ 4)$ and $\phi(y) = (9,\ 3\sqrt{2},\ 1)$.

$$
\phi(x) \cdot \phi(y) = 1 \times 9 + 2\sqrt{2} \times 3\sqrt{2} + 4 \times 1 = 9 + 12 + 4 = 25
$$

**The kernel, dot then square:** $x \cdot y = 1 \times 3 + 2 \times 1 = 5$, and $5^2 = 25$.

Same answer, and the kernel never built the three new features. That saving is the whole point of the trick: with many features, the mapped space can be huge, but the kernel stays one dot product and a square.

## Seeing example 2
<!-- bite: d0f1f132-e58a-4c68-9831-da64d954982a -->

Left, the long way. Right, the kernel. Both land on 25.

![Two boxes. The long way maps x = (1, 2) and y = (3, 1) to (1, 2√2, 4) and (9, 3√2, 1) and takes the dot product: 9 + 12 + 4 = 25. The kernel takes x · y = 5 and squares it: 25.](../images/km-ex2-trick.svg)

## Worked example 3: the RBF kernel as a similarity
<!-- bite: a7da45cb-7423-4b0b-866f-ec7516a685da -->

The RBF kernel is $K(x, y) = e^{-\gamma \lVert x - y \rVert^2}$, where $\lVert x - y \rVert^2$ is the squared distance. Take $\gamma = 0.5$ and measure from $x = (1, 1)$:

| $y$ | Squared distance | $K(x, y)$ |
|---|---|---|
| (1, 1) | 0 | $e^{0} = 1$ |
| (2, 1) | $1^2 + 0^2 = 1$ | $e^{-0.5} \approx 0.607$ |
| (3, 3) | $2^2 + 2^2 = 8$ | $e^{-4} \approx 0.018$ |

A point is 1 with itself, near points score close to 1, and far points close to 0. So the RBF kernel is a similarity score, and γ sets how fast it fades: a bigger γ makes it fade faster.

## Seeing example 3
<!-- bite: 5f5bedb2-e828-46ac-9ff2-cd5f8b760f85 -->

The curve is the RBF kernel against squared distance, with our three points on it.

![The RBF kernel e to the −0.5 times squared distance: 1 at distance 0, 0.607 at squared distance 1, and 0.018 at squared distance 8.](../images/km-ex3-rbf.svg)

## Kernel Methods in Support Vector Machine (SVM)
<!-- bite: 05ca459a-cd5a-440d-b811-eb78786934c4 -->

Support Vector Machines (SVMs) are powerful classification algorithms that separate data points using the optimal hyperplanes. However, when data is not linearly separable, SVMs rely on a kernel function to transform the input space into a higher-dimensional representation where a clear separation exists.

By applying kernel methods, SVMs can efficiently classify complex, nonlinear patterns. The Radial Basis Function (RBF) kernel is the most commonly used because it captures intricate decision boundaries. Polynomial kernels work well when the relationship between features follows a polynomial function.

**Example of kernelized SVM in action:** In handwritten digit recognition, linear SVMs struggle to classify digits due to their complex shapes. By applying an RBF kernel, the SVM effectively differentiates digits by mapping them into a higher-dimensional space where separation becomes possible.

SVMs with kernel functions are widely used in image classification, bioinformatics and text analysis where data is high-dimensional and complex.

## Kernel Ridge Regression: A Regularized Approach
<!-- bite: 0aa3cabe-c684-41e0-9417-63863d0d5782 -->

Kernel Ridge Regression (KRR) extends linear regression by incorporating kernel methods to handle nonlinear relationships in data. Unlike standard regression, which assumes a direct linear relationship between inputs and outputs, KRR transforms the feature space using kernels to model complex functions.

## Applications of Kernel Methods
<!-- bite: 679b0f5d-4224-4255-99d9-c27d9319184b -->

Kernel methods are widely used across various domains due to their ability to handle complex, nonlinear patterns in high-dimensional spaces.

- **Image Classification & Face Recognition:** Support Vector Machine (SVM) with RBF and polynomial kernels are used in facial recognition systems, enabling accurate identity verification.
- **Bioinformatics & Genomic Data Analysis:** Kernel methods help analyze DNA sequences and protein structures, where traditional linear models fail to capture intricate patterns.
- **Text Classification & NLP:** SVMs with kernels are essential for spam filtering, sentiment analysis, and document categorization, as they efficiently process high-dimensional textual data.

## Support vector machines in scikit-learn
<!-- bite: e11fd089-9e1c-4b08-b5d4-9ca67fc59021 -->

An SVM finds the decision boundary that **maximizes the margin** — the widest possible gap between the two classes. The points sitting on the edge of that gap (the "support vectors") are the only ones that matter; the rest don't affect the boundary.

Its superpower is the **kernel trick**: by implicitly mapping data into a higher-dimensional space, an SVM can find a linear boundary there that corresponds to a complex non-linear boundary in the original space — without ever computing the high-dimensional coordinates.

```python
from sklearn.svm import SVC
SVC(kernel="rbf", C=1.0).fit(X_train, y_train)   # rbf = the common non-linear kernel
```

Strong on **small-to-medium datasets with clear margins** and high-dimensional data (text classification historically). The catch: **doesn't scale** to very large datasets (training is roughly quadratic), needs feature scaling, and the kernel/`C`/`gamma` choices need tuning. Largely superseded by gradient boosting for tabular and by deep learning for text/images, but conceptually important and still useful on the right small problem.

## Seeing the margin
<!-- bite: e51b6f49-1c4c-4dce-bc8a-72b51d92231c -->

The red boundary sits in the middle of the widest gap between the classes. The dashed margin lines touch the circled support vectors, the only points that decide where the boundary goes.

![Two classes of points with the SVM boundary x + y = 6 between them and dashed margin lines on either side touching four circled support vectors.](../images/svm-margin.svg)

## Worked example 4: the SVM's rule in numbers
<!-- bite: cdc9c0b0-7d76-4614-8c0c-e997110f9985 -->

A linear SVM classifies with $f(x) = w \cdot x + b$: class B if $f(x) > 0$, class A if $f(x) < 0$. The margin lines are where $f(x) = 1$ and $f(x) = -1$, and the margin's width is $\frac{2}{\lVert w \rVert}$.

The picture above has the boundary $x_1 + x_2 = 6$, so $w = (1, 1)$ and $b = -6$. Three new points:

- $(2, 2)$: $f = 2 + 2 - 6 = -2$. Negative, so **class A**.
- $(4, 5)$: $f = 4 + 5 - 6 = 3$. Positive, so **class B**.
- $(3, 3.5)$: $f = 3 + 3.5 - 6 = 0.5$. Positive, so **class B**, but it is between 0 and 1, so it sits inside the margin. The SVM is less sure about it.

The margin width is $\frac{2}{\lVert (1, 1) \rVert} = \frac{2}{\sqrt{2}} \approx 1.414$.

## Seeing example 4
<!-- bite: d27313a5-26b1-48f7-af01-630c7fd3ce16 -->

The red line is $f = 0$. The dashed lines are $f = -1$ and $f = +1$. Each point is labelled with its $f$.

![The SVM boundary x1 + x2 = 6 with dashed margin lines at f = −1 and f = +1. The point (2, 2) has f = −2, class A; (4, 5) has f = 3, class B; (3, 3.5) has f = 0.5, class B inside the margin. Margin width 2 / √2 ≈ 1.414.](../images/km-ex4-svm.svg)

## Choosing between SVM, KNN and naive Bayes
<!-- bite: beb3e8cf-9414-4b9b-bd30-42f274a7a78b -->

| Algorithm | Shines when | Avoid when |
|---|---|---|
| **SVM** | small/medium data, clear margins, high-dim | large datasets |
| **KNN** | small data, low dimensions, simple baseline | large data, many features |
| **Naive Bayes** | text, high-dim sparse features, tiny data | features are strongly dependent and you need calibrated probabilities |

All three are worth recognizing, but for most tabular problems [[machine-learning/06-classical-ml/10-decision-trees-6|gradient boosting]] will beat them — these earn their place on specific data shapes (SVM on clean small margins, Naive Bayes on text, KNN as a dead-simple baseline).

## Check your understanding
<!-- bite: 6e9a3f8f-6ce4-4fe5-98d7-c10cf9015b2d -->

Try each one before you open the answer.

1. <!-- q: open id="f9eb2070" -->
   In one sentence, what does the kernel trick avoid?

   <details><summary>Answer</summary>

   It avoids calculating the transformed, high-dimensional coordinates. The kernel computes the similarity (the dot product) in that space directly.

   </details>

2. <!-- q: mcq id="32ce77a4" -->
   Which kernel is the most commonly used for non-linear problems?

   - [ ] Linear
   - [ ] Polynomial
   - [x] Radial Basis Function (RBF)
   - [ ] Sigmoid

   <details><summary>Answer</summary>

   The Radial Basis Function (RBF) kernel.

   </details>

3. <!-- q: gap id="ea161877" answers="margin;support vectors|support vector" -->
   Fill in the gaps. An SVM picks the boundary that maximizes the ___ between the classes. The points sitting on the edge of that gap are called the ___.

   <details><summary>Answer</summary>

   Margin, then support vectors. Only the support vectors affect the boundary.

   </details>

4. <!-- q: mcq id="91d43585" -->
   You have 5 million rows and need a model you can explain to a manager. Kernel SVM or linear classifier?

   - [ ] Kernel SVM
   - [x] Linear classifier

   <details><summary>Answer</summary>

   Start with the linear classifier. Kernel SVMs are slow on very large datasets and hard to explain. Move to a kernel only if the linear model performs badly.

   </details>

5. <!-- q: mcq id="05906406" -->
   Which of these are real downsides of SVMs? Choose all that apply.

   - [x] Training doesn't scale well to very large datasets
   - [x] Features need scaling
   - [x] The kernel, C and gamma need tuning
   - [ ] They only work on linearly separable data

   <details><summary>Answer</summary>

   The first three. With a kernel, SVMs handle non-linear data well, which is the whole point.

   </details>

## Check your understanding: worked problems
<!-- bite: affeb780-62a3-465f-b3ba-6e9ae3796439 -->

Work each one out on paper first, then answer.

1. <!-- q: exact id="5a7e1c93" answer="2" -->
   What is the linear kernel $K(x, y) = x \cdot y$ for $x = (2, -1)$ and $y = (3, 4)$?

   <details><summary>Answer</summary>

   2. $2 \times 3 + (-1) \times 4 = 6 - 4 = 2$.

   </details>

2. <!-- q: exact id="b8d02f46" answer="9" -->
   What is the polynomial kernel $K(x, y) = (x \cdot y + 1)^2$ for $x = (1, 2)$ and $y = (2, 0)$?

   <details><summary>Answer</summary>

   9. $x \cdot y = 2 + 0 = 2$, then $(2 + 1)^2 = 9$.

   </details>

3. <!-- q: exact id="e17c4a05" answer="0.135335" sigfigs="2" -->
   What is the RBF kernel $K(x, y) = e^{-\gamma \lVert x - y \rVert^2}$ for $x = (0, 0)$, $y = (1, 1)$ and $\gamma = 1$?

   <details><summary>Answer</summary>

   About 0.14. The squared distance is $1 + 1 = 2$, so $K = e^{-2} \approx 0.135$.

   </details>

4. <!-- q: mcq id="2f93d6b1" -->
   A linear SVM has $w = (2, -1)$ and $b = 1$. It predicts class B when $f(x) = w \cdot x + b > 0$ and class A when $f(x) < 0$. Which class does it give $x = (1, 4)$, and is the point inside the margin?

   - [x] Class A, on the margin line
   - [ ] Class B, inside the margin
   - [ ] Class A, inside the margin

   <details><summary>Answer</summary>

   Class A, on the margin line. $f = 2 \times 1 - 1 \times 4 + 1 = -1$. Negative means class A, and $f = -1$ is exactly the margin line, so this point is a support vector.

   </details>

5. <!-- q: exact id="40e8b7c2" answer="0.4" accept="2/5" -->
   A linear SVM has $w = (3, 4)$. How wide is its margin, $\frac{2}{\lVert w \rVert}$?

   <details><summary>Answer</summary>

   0.4. $\lVert w \rVert = \sqrt{9 + 16} = 5$, so the width is $\frac{2}{5} = 0.4$.

   </details>

## Practice — independent task
<!-- bite: aab09a01-40bc-4192-9d2d-b018d55d0184 -->

Past question 4(b) in the [[machine-learning/question-bank|question bank]] asks you to compare a linear classifier with a kernel SVM on complex non-linear data, covering computational complexity, overfitting, interpretability and scalability. **Done when** you have one advantage and one limitation for each of those four headings and a conclusion. Then check the solution.

## Before moving on
<!-- bite: 2040fb04-ca94-434f-b10f-98771aaddc9a -->

A kernel function computes a dot product in a higher-dimensional space without going there. That lets SVMs and kernel ridge regression capture non-linear patterns. RBF is the common default.

**Next:** [[machine-learning/06-classical-ml/17-clustering-1|Clustering 1]]. Everything so far was supervised. Now we go back to unsupervised learning, where there are no labels at all.

## About this lesson
<!-- bite: 9b09ca58-6d9f-46f4-be3a-d39bdee73450 -->

**Level:** Intermediate. **Covers:** kernel functions, the kernel trick, common kernels, four worked examples (lifting points with $x^2$, the kernel trick checked by hand, the RBF kernel as a similarity, the SVM decision value and margin), kernel SVMs, kernel ridge regression and applications. The scikit-learn SVM part comes from the roadmap.sh machine-learning roadmap. **Source:** SSG 535 (Introduction to Machine Learning) class notes, 2025/2026 first semester. The wording is kept from the notes; the worked examples, headings, links and checks were added. The new examples' numbers are asserted by `scripts/diagrams/ml_more_examples_3.py`.
