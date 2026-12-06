---
id: 1d2a8899-e981-4339-9942-02ab0fc14076
---

# Dimensionality Reduction with PCA

Clustering finds groups without labels. But what if the problem is too many columns? That's what PCA shrinks.

## Before you start
<!-- bite: 23900c06-725c-49c8-a2e9-5885e053ddf0 -->

You should know what features are ([[machine-learning/01-foundations-of-ml/04-types-of-learning-1|What ML Is]]). The maths behind PCA uses [[machine-learning/07-linear-algebra-calculus-and-optimisation/01-linear-algebra/index|linear algebra]], but you can use it without that. For the worked examples you need variance ([[machine-learning/04-probability-and-statistics/02-expectation-and-variance|Expectation and Variance]]) and what an eigenvalue is ([[mathematics/04-linear-algebra/06-eigenvalues/01-eigenvalues-and-eigenvectors|Eigenvalues and Eigenvectors]]): a direction $v$ that a matrix $A$ only stretches, $Av = \lambda v$, and $\lambda$ is how much.

After this lesson you will be able to:

- say what PCA does and three reasons to reduce dimensions;
- run PCA in scikit-learn;
- explain what is lost when you use principal components;
- work PCA by hand on a small dataset: centre it, find the covariance, read off the components and their share of the variance, project the points, and choose how many components to keep.

## What PCA is
<!-- bite: edcfe4cc-5033-4ab1-b98b-701f23df48a0 -->

PCA (principal component analysis) is a way of shrinking data with many columns down to a few that still keep most of the information. It is unsupervised, like clustering: no labels are needed.

Next: how PCA works, then why you would use it.

## PCA — dimensionality reduction
<!-- bite: c6b13f10-f877-431a-a16a-1f97b1c3b132 -->

**Principal Component Analysis** compresses many features into fewer, keeping as much of the variation as possible. It finds the directions (principal components) along which the data varies most — mathematically, the [[machine-learning/07-linear-algebra-calculus-and-optimisation/01-linear-algebra/index|eigenvectors]] of the data's covariance — and projects the data onto the top few:

```python
from sklearn.decomposition import PCA
X_reduced = PCA(n_components=2).fit_transform(X)   # e.g. 100 features → 2, for plotting
```

## Seeing the principal components
<!-- bite: a8f767f1-80fc-49a0-95b0-c334845b4e27 -->

The first principal component points along the direction the cloud is most spread out. The second is at right angles and carries much less. Keep only PC 1 and you have squeezed two features into one, keeping most of the variation.

![A cloud of points stretched along a diagonal, with PC 1 pointing along the long direction and a short PC 2 at right angles.](../images/pca-directions.svg)

## PCA by hand, in four steps
<!-- bite: 8c725f74-189e-41e7-91bb-eae207a77bd6 -->

Variance is back from [[machine-learning/04-probability-and-statistics/02-expectation-and-variance|Expectation and Variance]]: the average squared gap from the mean, a number for how spread out a feature is. PCA is all about spread.

On a small dataset PCA is four steps, each one a short calculation:

1. **Centre** the data: subtract each feature's mean, so the cloud sits on (0, 0).
2. **Covariance matrix:** the variances of the features on the diagonal, and their **covariance** off it. Covariance is like variance for two features at once: the average of $(x - \bar{x})(y - \bar{y})$. Positive means they rise together. We divide by $n - 1$, as scikit-learn does; dividing by $n$ changes every number by the same factor, so the directions and percentages stay the same.
3. **Eigenvectors and eigenvalues** of that matrix. The eigenvectors are the principal components. Each eigenvalue is the variance along its component.
4. **Project:** each point's new feature is its dot product with the unit-length first component.

## Eigenvectors and eigenvalues
<!-- bite: 572cd338-2cda-4edc-b518-9ea5756e00b7 -->

Step 3 brings two new words. But what are eigenvectors and eigenvalues? An eigenvector of a matrix is a direction that the matrix only stretches, never turns. Its eigenvalue is how much it stretches. Worked example 2 finds them for our data.

Next: the four steps on one small dataset.

## Worked example 1: centre and covariance
<!-- bite: 6ce19114-8c10-4a33-8cfd-064c221350b8 -->

Four points: (1, 2), (2, 1), (3, 4), (4, 3). Both features have mean 2.5, so the centred points are (−1.5, −0.5), (−0.5, −1.5), (0.5, 1.5) and (1.5, 0.5).

$$
\text{var}(x) = \frac{1.5^2 + 0.5^2 + 0.5^2 + 1.5^2}{3} = \frac{5}{3} \qquad \text{var}(y) = \frac{5}{3} \text{ (the same numbers)}
$$

$$
\text{cov}(x, y) = \frac{(-1.5)(-0.5) + (-0.5)(-1.5) + (0.5)(1.5) + (1.5)(0.5)}{3} = \frac{0.75 \times 4}{3} = 1
$$

So the covariance matrix is $C = \begin{pmatrix} 5/3 & 1 \\ 1 & 5/3 \end{pmatrix}$.

## Seeing PCA example 1
<!-- bite: 04f522a7-c8a6-4a09-b7ce-5d754123bef7 -->

The centred points around (0, 0), and the three numbers that summarise their spread.

![Four points centred on (0, 0): (−1.5, −0.5), (−0.5, −1.5), (0.5, 1.5) and (1.5, 0.5). Their variances are 5/3 each and their covariance is 1, giving the covariance matrix with 5/3 on the diagonal and 1 off it.](../images/pca-ex1-centre.svg)

## Worked example 2: the components and their share
<!-- bite: fd3f25d1-8be3-4418-8f47-8029463947f3 -->

For a matrix of the form $\begin{pmatrix} a & b \\ b & a \end{pmatrix}$, check the direction (1, 1):

$$
\begin{pmatrix} a & b \\ b & a \end{pmatrix} \begin{pmatrix} 1 \\ 1 \end{pmatrix} = \begin{pmatrix} a + b \\ a + b \end{pmatrix} = (a + b) \begin{pmatrix} 1 \\ 1 \end{pmatrix}
$$

So (1, 1) is an eigenvector with eigenvalue $a + b$. The same check shows (1, −1) has eigenvalue $a - b$. Here $a = \frac{5}{3}$ and $b = 1$:

- **PC 1**, direction (1, 1): $\lambda_1 = \frac{5}{3} + 1 = \frac{8}{3}$.
- **PC 2**, direction (1, −1): $\lambda_2 = \frac{5}{3} - 1 = \frac{2}{3}$.

The total variance is $\frac{5}{3} + \frac{5}{3} = \frac{10}{3}$, and so is $\frac{8}{3} + \frac{2}{3}$. PC 1's share is $\frac{8/3}{10/3} = 0.8$. **80% of the spread lies along one direction.**

## Seeing PCA example 2
<!-- bite: 2c1524c0-7be2-4f96-b816-7e480a5de597 -->

Each bar is a component's share of the total variance.

![Two bars: PC 1, direction (1, 1), eigenvalue 8/3, 80% of the variance; PC 2, direction (1, −1), eigenvalue 2/3, 20%.](../images/pca-ex2-eigen.svg)

## Worked example 3: projecting onto PC 1
<!-- bite: 8bd0bd4e-a33e-4279-b07c-a3c000b36e08 -->

To project, use the unit-length direction $u = \frac{(1, 1)}{\sqrt{2}}$. Each centred point's score is its dot product with $u$:

$$
(0.5, 1.5) \cdot \tfrac{(1, 1)}{\sqrt{2}} = \frac{0.5 + 1.5}{\sqrt{2}} = \frac{2}{\sqrt{2}} \approx 1.414
$$

The four points give −1.414, −1.414, 1.414 and 1.414. Two features have become one. Check: the variance of these four scores is $\frac{4 \times 2}{3} = \frac{8}{3}$, exactly $\lambda_1$, as it should be.

The two points that share a score differ only along PC 2, which we dropped. That is the 20% we chose to lose.

## Seeing PCA example 3
<!-- bite: 0890ccc2-bba1-480c-973b-32ac9790df9d -->

Each point drops straight onto the PC 1 line. Its position along the line is its score.

![The centred points projected onto the PC 1 line through (0, 0) at 45 degrees. The scores are −1.414, −1.414, 1.414 and 1.414.](../images/pca-ex3-project.svg)

## Worked example 4: how many components to keep
<!-- bite: aeef4e4b-53e5-41bc-9bf9-9298f0678544 -->

A dataset with four features has eigenvalues 4.2, 2.1, 0.5 and 0.2, so the total variance is 7. Keep adding components until the running share passes your target, say 95%:

| Components kept | Variance kept | Share |
|---|---|---|
| 1 | 4.2 | $\frac{4.2}{7} = 60\%$ |
| 2 | 4.2 + 2.1 = 6.3 | 90% |
| 3 | 6.3 + 0.5 = 6.8 | 97.1% |
| 4 | 7 | 100% |

Two components fall short of 95%, and three pass it, so keep **3**. In scikit-learn, `PCA(n_components=0.95)` does this choice for you.

## Seeing PCA example 4
<!-- bite: 21c20c8a-3c4a-4a7b-a0ac-93d9db80cdeb -->

The bars are the running share. The first bar above the dashed 95% line is the answer.

![Cumulative share of variance kept: 60% with 1 component, 90% with 2, 97.1% with 3 and 100% with 4. The 95% target is first passed at 3 components.](../images/pca-ex4-how-many.svg)

## Why reduce dimensions
<!-- bite: 0f227db0-f2f0-4d3f-89a5-dc32fa5eb780 -->

There are three main reasons:

- **Visualization** — squash high-dimensional data to 2D/3D to actually see it.
- **Speed & the curse of dimensionality** — fewer features means faster training and less overfitting; many algorithms (like [[machine-learning/06-classical-ml/05-k-nearest-neighbours-4|KNN]]) degrade badly in high dimensions.
- **Denoising** — dropping low-variance components discards noise.

The cost: the new components are **linear combinations** of original features, so interpretability is lost (a component isn't "age" anymore, it's a blend). For non-linear structure, **t-SNE** and **UMAP** are the go-to visualization alternatives (great for seeing clusters, but for plotting only, not as features).

## Where these fit
<!-- bite: 577d40a8-5851-4b56-b400-ec0770582481 -->

Unsupervised methods are often a *step* in a pipeline rather than the end: cluster to create segment labels, or PCA to compress features before feeding a supervised model. They're also central to the [[data-science/index|Data Scientist]] path's exploratory analysis. And the "compress to a meaningful lower-dimensional representation" idea reappears, learned rather than linear, in [[machine-learning/11-other-architectures/01-autoencoders-and-gans|autoencoders]] and in [[ai-engineering/06-rag-and-embeddings/index|embeddings]].

## Check your understanding
<!-- bite: 3a1174cf-3603-47f7-9639-0c3ea3a61165 -->

Try each one before you open the answer.

1. <!-- q: mcq id="fbc62cd4" -->
   Which of these are good reasons to reduce 100 features to 2? Choose all that apply.

   - [x] To plot and actually see the data
   - [x] To train faster and over-fit less
   - [x] To remove noise
   - [ ] To make each feature easier to explain

   <details><summary>Answer</summary>

   The first three. Interpretability gets worse, not better: each component is a blend of the original features.

   </details>

2. <!-- q: mcq id="a9d96365" -->
   Does PCA need labels?

   - [ ] Yes, it is supervised
   - [x] No, it is unsupervised

   <details><summary>Answer</summary>

   No. Like clustering, PCA only looks at the features.

   </details>

3. <!-- q: gap id="55d54bdf" answers="variation|variance" -->
   Fill in the gap. PCA finds the directions along which the data has the most ___, and projects the data onto the top few.

   <details><summary>Answer</summary>

   Variation (variance). Those directions are the principal components.

   </details>

4. <!-- q: mcq id="61cc6e51" -->
   Your data has non-linear structure and you only want a 2D picture of the clusters. Which tools are the usual choice?

   - [x] t-SNE or UMAP
   - [ ] More principal components
   - [ ] Lasso regression

   <details><summary>Answer</summary>

   t-SNE or UMAP. They are great for seeing clusters, but use them for plotting only, not as features.

   </details>

5. <!-- q: open id="b0753418" -->
   Why is a principal component harder to explain than an original feature?

   <details><summary>Answer</summary>

   It is a blend (a linear combination) of the original features, so it is no longer just "age" or "income".

   </details>

## Check your understanding: worked problems
<!-- bite: 685c7ca8-d258-4524-8451-24559c0b0806 -->

Work each one out on paper first, then answer.

1. <!-- q: exact id="c7a59e12" answer="4" -->
   Two centred points are (−1, −2) and (1, 2). Dividing by $n - 1$, what is their covariance?

   <details><summary>Answer</summary>

   4. $\frac{(-1)(-2) + (1)(2)}{2 - 1} = \frac{2 + 2}{1} = 4$.

   </details>

2. <!-- q: gap id="19e4b0f6" answers="4;2" -->
   Fill in the gaps. The covariance matrix $\begin{pmatrix} 3 & 1 \\ 1 & 3 \end{pmatrix}$ has eigenvalue ___ along (1, 1) and eigenvalue ___ along (1, −1).

   <details><summary>Answer</summary>

   4, then 2. For $\begin{pmatrix} a & b \\ b & a \end{pmatrix}$ they are $a + b = 4$ and $a - b = 2$.

   </details>

3. <!-- q: exact id="d0e6f381" answer="0.666667" accept="2/3" sigfigs="2" -->
   A covariance matrix has eigenvalues 4 and 2. What share of the variance does PC 1 keep?

   <details><summary>Answer</summary>

   About 0.67. $\frac{4}{4 + 2} = \frac{2}{3}$.

   </details>

4. <!-- q: exact id="8a4c27e9" answer="2.82843" sigfigs="3" -->
   PC 1 points along (1, 1). What is the PC 1 score of the centred point (2, 2)?

   <details><summary>Answer</summary>

   About 2.83. Use the unit direction $\frac{(1, 1)}{\sqrt{2}}$: $\frac{2 + 2}{\sqrt{2}} = \frac{4}{\sqrt{2}} = 2\sqrt{2} \approx 2.83$.

   </details>

5. <!-- q: exact id="5f2b91d8" answer="2" accept="two" -->
   A dataset's eigenvalues are 5, 3, 1 and 1. What is the smallest number of components that keeps at least 80% of the variance?

   <details><summary>Answer</summary>

   2. The total is 10. One component keeps 50%, two keep $\frac{5 + 3}{10} = 80\%$.

   </details>

## Before moving on
<!-- bite: e85c6b8b-c8c0-4e4e-9118-bf7bed311eab -->

PCA projects the data onto the few directions where it varies most. It helps plotting, speed and noise, at the cost of interpretability.

**Next:** [[machine-learning/06-classical-ml/31-inductive-logic-programming|Inductive Logic Programming]]. So far every model learned from numbers in tables. ILP learns rules instead.

## About this lesson
<!-- bite: 846aba36-cbdc-4c20-ac00-5d9db8a8f6ae -->

**Level:** Intermediate. **Covers:** PCA, worked by hand on a small dataset (centring and covariance, the components and their share, projecting, choosing how many to keep), and where unsupervised methods fit in a pipeline. The worked examples' numbers are asserted by `scripts/diagrams/ml_more_examples_4.py`. This part was not in the SSG 535 notes; it comes from the roadmap.sh machine-learning roadmap.
