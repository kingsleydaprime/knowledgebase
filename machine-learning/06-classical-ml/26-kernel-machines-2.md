---
id: b97e4771-8c24-4376-9e0e-51f7a643b3b5
---

# Kernel Machines 2: Support Vector Machines

Kernel Machines 1 lifted the data so a straight line can split it. But which line? A support vector machine picks the one with the widest gap.

## Before you start
<!-- bite: 31c41b90-7702-408a-b2ed-e4c09bb5cb3b -->

Read [[machine-learning/06-classical-ml/25-kernel-machines-1|Kernel Machines 1]] first.

After this lesson you will be able to:

- describe an SVM's margin and support vectors;
- work out an SVM's decision value and margin width by hand;
- weigh a kernel SVM against a linear classifier, KNN or naive Bayes for a given dataset.

## What a support vector machine is
<!-- bite: 94a9f84c-5d46-4a6c-bb76-e02713930564 -->

Kernel Machines 1 showed how a kernel lifts data so a straight line can separate it. A support vector machine is the classifier that picks that line: the one with the widest gap, the margin, between the classes.

Next: kernels inside SVMs, then the margin in scikit-learn, then the SVM's rule in numbers.

## Kernel Methods in Support Vector Machine (SVM)
<!-- bite: 05ca459a-cd5a-440d-b811-eb78786934c4 -->

Support Vector Machines (SVMs) are powerful classification algorithms that separate data points using the optimal hyperplanes. However, when data is not linearly separable, SVMs rely on a kernel function to transform the input space into a higher-dimensional representation where a clear separation exists.

But what is a hyperplane? It's a straight boundary in any number of dimensions: a line in 2D, a flat plane in 3D, and the same idea with more axes.

By applying kernel methods, SVMs can efficiently classify complex, nonlinear patterns. The Radial Basis Function (RBF) kernel is the most commonly used because it captures intricate decision boundaries. Polynomial kernels work well when the relationship between features follows a polynomial function.

## A kernelized SVM in action
<!-- bite: 9595b6a5-f56e-45cd-8a07-d7aa4a4d6005 -->

So where does a kernel actually help an SVM?

**Example of kernelized SVM in action:** In handwritten digit recognition, linear SVMs struggle to classify digits due to their complex shapes. By applying an RBF kernel, the SVM effectively differentiates digits by mapping them into a higher-dimensional space where separation becomes possible.

SVMs with kernel functions are widely used in image classification, bioinformatics and text analysis where data is high-dimensional and complex.

## Kernel Ridge Regression: A Regularized Approach
<!-- bite: 0aa3cabe-c684-41e0-9417-63863d0d5782 -->

Ridge is back from [[machine-learning/06-classical-ml/24-linear-models-2|Linear Models 2]]: least squares plus a penalty on big weights. So what happens when you give it a kernel?

Kernel Ridge Regression (KRR) extends linear regression by incorporating kernel methods to handle nonlinear relationships in data. Unlike standard regression, which assumes a direct linear relationship between inputs and outputs, KRR transforms the feature space using kernels to model complex functions.

## Applications of Kernel Methods
<!-- bite: 679b0f5d-4224-4255-99d9-c27d9319184b -->

Kernel methods are widely used across various domains due to their ability to handle complex, nonlinear patterns in high-dimensional spaces.

- **Image Classification & Face Recognition:** Support Vector Machine (SVM) with RBF and polynomial kernels are used in facial recognition systems, enabling accurate identity verification.
- **Bioinformatics & Genomic Data Analysis:** Kernel methods help analyze DNA sequences and protein structures, where traditional linear models fail to capture intricate patterns.
- **Text Classification & NLP:** SVMs with kernels are essential for spam filtering, sentiment analysis, and document categorization, as they efficiently process high-dimensional textual data.

## Support vector machines in scikit-learn
<!-- bite: e11fd089-9e1c-4b08-b5d4-9ca67fc59021 -->

But what exactly is the margin, and which points are the support vectors?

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

## Worked example 1: the SVM's rule in numbers
<!-- bite: cdc9c0b0-7d76-4614-8c0c-e997110f9985 -->

A linear SVM classifies with $f(x) = w \cdot x + b$: class B if $f(x) > 0$, class A if $f(x) < 0$. The margin lines are where $f(x) = 1$ and $f(x) = -1$, and the margin's width is $\frac{2}{\lVert w \rVert}$.

The picture above has the boundary $x_1 + x_2 = 6$, so $w = (1, 1)$ and $b = -6$. Three new points:

- $(2, 2)$: $f = 2 + 2 - 6 = -2$. Negative, so **class A**.
- $(4, 5)$: $f = 4 + 5 - 6 = 3$. Positive, so **class B**.
- $(3, 3.5)$: $f = 3 + 3.5 - 6 = 0.5$. Positive, so **class B**, but it is between 0 and 1, so it sits inside the margin. The SVM is less sure about it.

The margin width is $\frac{2}{\lVert (1, 1) \rVert} = \frac{2}{\sqrt{2}} \approx 1.414$.

## Seeing example 1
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

All three are worth recognizing, but for most tabular problems [[machine-learning/06-classical-ml/16-decision-trees-8|gradient boosting]] will beat them — these earn their place on specific data shapes (SVM on clean small margins, Naive Bayes on text, KNN as a dead-simple baseline).

## Check your understanding
<!-- bite: cebc8fe2-0e78-46bf-91f1-84cf478d7985 -->

Try each one before you open the answer.

1. <!-- q: gap id="ea161877" answers="margin;support vectors|support vector" -->
   Fill in the gaps. An SVM picks the boundary that maximizes the ___ between the classes. The points sitting on the edge of that gap are called the ___.

   <details><summary>Answer</summary>

   Margin, then support vectors. Only the support vectors affect the boundary.

   </details>

2. <!-- q: mcq id="91d43585" -->
   You have 5 million rows and need a model you can explain to a manager. Kernel SVM or linear classifier?

   - [ ] Kernel SVM
   - [x] Linear classifier

   <details><summary>Answer</summary>

   Start with the linear classifier. Kernel SVMs are slow on very large datasets and hard to explain. Move to a kernel only if the linear model performs badly.

   </details>

3. <!-- q: mcq id="05906406" -->
   Which of these are real downsides of SVMs? Choose all that apply.

   - [x] Training doesn't scale well to very large datasets
   - [x] Features need scaling
   - [x] The kernel, C and gamma need tuning
   - [ ] They only work on linearly separable data

   <details><summary>Answer</summary>

   The first three. With a kernel, SVMs handle non-linear data well, which is the whole point.

   </details>

## Check your understanding: worked problems
<!-- bite: c13c9ad1-ff48-41b4-88e9-5e702dc99a16 -->

Work each one out on paper first, then answer.

1. <!-- q: mcq id="2f93d6b1" -->
   A linear SVM has $w = (2, -1)$ and $b = 1$. It predicts class B when $f(x) = w \cdot x + b > 0$ and class A when $f(x) < 0$. Which class does it give $x = (1, 4)$, and is the point inside the margin?

   - [x] Class A, on the margin line
   - [ ] Class B, inside the margin
   - [ ] Class A, inside the margin

   <details><summary>Answer</summary>

   Class A, on the margin line. $f = 2 \times 1 - 1 \times 4 + 1 = -1$. Negative means class A, and $f = -1$ is exactly the margin line, so this point is a support vector.

   </details>

2. <!-- q: exact id="40e8b7c2" answer="0.4" accept="2/5" -->
   A linear SVM has $w = (3, 4)$. How wide is its margin, $\frac{2}{\lVert w \rVert}$?

   <details><summary>Answer</summary>

   0.4. $\lVert w \rVert = \sqrt{9 + 16} = 5$, so the width is $\frac{2}{5} = 0.4$.

   </details>

## Flashcards
<!-- bite: 5bb904d8-b326-4077-a72b-7e9f8182f2e5 -->

1. <!-- card: id="aa43d752" --> What rule does a linear SVM use to classify a point?

   <details><summary>Answer</summary>

   It works out $f(x) = w \cdot x + b$. A positive $f(x)$ gives one class and a negative $f(x)$ gives the other.

   </details>

2. <!-- card: id="3661d816" --> Where are an SVM's margin lines, and how wide is the margin?

   <details><summary>Answer</summary>

   The margin lines are where $f(x) = 1$ and $f(x) = -1$. The margin is $\frac{2}{\lVert w \rVert}$ wide.

   </details>

3. <!-- card: id="3e6de024" --> A point has $f(x) = 0.5$ in a linear SVM. What does that tell you?

   <details><summary>Answer</summary>

   It is on the positive side, but inside the margin, so the SVM is less sure about it.

   </details>

4. <!-- card: id="d32df5c9" --> How does an SVM handle data that is not linearly separable?

   <details><summary>Answer</summary>

   It uses a kernel to work in a higher-dimensional space where the classes can be separated. In the original space the boundary is curved.

   </details>

5. <!-- card: id="c3f84a08" --> What is kernel ridge regression?

   <details><summary>Answer</summary>

   Linear regression with a kernel (and regularisation), so it can model non-linear relationships between inputs and outputs.

   </details>

6. <!-- card: id="381909c8" --> Name three areas where kernel methods are used.

   <details><summary>Answer</summary>

   Image classification and face recognition, bioinformatics (DNA and protein data), and text classification such as spam filtering.

   </details>

7. <!-- card: id="5d05111e" --> When does each of these shine: SVM, KNN, naive Bayes?

   <details><summary>Answer</summary>

   SVM: small to medium data with clear margins, including high-dimensional data.
   KNN: small, low-dimensional data, or a simple baseline.
   Naive Bayes: text, sparse high-dimensional features, tiny data.

   </details>

## Practice — independent task
<!-- bite: aab09a01-40bc-4192-9d2d-b018d55d0184 -->

Past question 4(b) in the [[machine-learning/question-bank|question bank]] asks you to compare a linear classifier with a kernel SVM on complex non-linear data, covering computational complexity, overfitting, interpretability and scalability. **Done when** you have one advantage and one limitation for each of those four headings and a conclusion. Then check the solution.

## Before moving on
<!-- bite: ecd1f926-5b5f-444d-9216-f045f6f35722 -->

An SVM classifies by the sign of $f(x) = w \cdot x + b$ and keeps the widest margin, $\frac{2}{\lVert w \rVert}$. Only the support vectors on the margin decide where the boundary goes. With a kernel, the same idea draws curved boundaries.

**Next:** [[machine-learning/06-classical-ml/27-clustering-1|Clustering 1]]. Everything so far was supervised. Now we go back to unsupervised learning, where there are no labels at all.

## About this lesson
<!-- bite: 943e4049-f229-476d-b000-62ef2ab9582d -->

**Level:** Intermediate. **Covers:** kernel SVMs, kernel ridge regression, applications, SVMs in scikit-learn, the SVM decision value and margin worked by hand, and choosing between SVM, KNN and naive Bayes. Part 2 of 2 on kernel machines. The scikit-learn SVM part comes from the roadmap.sh machine-learning roadmap. **Source:** SSG 535 (Introduction to Machine Learning) class notes, 2025/2026 first semester. The wording is kept from the notes; the worked example, headings, links and checks were added. Its numbers are asserted by `scripts/diagrams/ml_more_examples_3.py`. Split from the longer lesson on 2026-12-04, so each part fits one sitting.
