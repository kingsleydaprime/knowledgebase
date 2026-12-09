---
id: 1a468ea4-9343-4012-b991-5e1dee4b6711
---

# Kernel Machines 1: Kernels and the Kernel Trick

Some data can't be split with a straight line. But then what do we do? Kernel machines are one answer.

## Before you start
<!-- bite: b939c4db-d7c9-448a-a70a-25ebbe70b311 -->

You should know what a linear classifier is and why it fails on tangled data ([[machine-learning/06-classical-ml/24-linear-models-2|Linear Models 2]]), and how to take the dot product of two vectors ([[mathematics/04-linear-algebra/02-vectors/03-vectors-3|Vectors 3]]): multiply matching parts and add, so $(1, 2) \cdot (3, 1) = 3 + 2 = 5$.

After this lesson you will be able to:

- explain the kernel trick in plain words;
- name four common kernels and what each is good for;
- calculate a mapping, a polynomial kernel and an RBF kernel by hand.

## What kernel machines are
<!-- bite: 6cfaf886-fe47-4d6d-a3f2-92af4fcaf9f0 -->

Kernel Machines are a class of algorithms for pattern analysis, whose best known member is the **Support-Vector Machine (SVM)**. It uses a mathematical function called a **kernel function**, to process data in an implicit, high-dimensional feature space without explicitly calculating the transformed coordinates. This approach, known as the **kernel trick**, enables linear models to solve complex, non-linear problems efficiently.

Some problems cannot be solved well by simple linear models, because the data cannot be separated by a straight line. Kernel machines are one way to solve this.

Next: what a kernel function computes, then the kernel trick.

## What a kernel function computes
<!-- bite: 0b0b212b-5a2e-4da9-bab1-1b46fc07fa4a -->

But what does a kernel function actually compute? One phrase first: a higher-dimensional space just means more axes, more numbers per point, than the data started with.

Mathematically, a kernel function K(x,y) computes an inner product in a transformed space:

$$
K(x, y) = \phi(x) \cdot \phi(y)
$$

where φ(x) is a transformation that maps input data into a higher-dimensional space.

And what is an inner product? It's also called a dot product: multiply two lists of numbers position by position, then add. For example, (1, 2) · (3, 1) = 1 × 3 + 2 × 1 = 5.

Kernel methods are especially useful in classification and regression problems where traditional linear models fail. They enable algorithms like Support Vector Machines (SVMs) and Kernel Ridge Regression to capture nonlinear relationships without explicitly performing complex transformations.

## Seeing what a kernel computes
<!-- bite: ddf22596-5cda-4020-9bf0-0ead392a7c34 -->

![What a kernel computes. The long way: map x and y with phi into more numbers, then take the dot product of the two long lists. The kernel K(x, y) jumps straight to that same number. A dot product itself, on x = (1, 2) and y = (3, 1): multiply position by position, 1 × 3 = 3 and 2 × 1 = 2, then add: 5](../images/sweep-km-kernel-dot.svg)

Top: the long way builds $\phi(x)$ and $\phi(y)$ and then takes their dot product; the kernel gives the same number directly. Bottom: a dot product, position by position, on $(1, 2) \cdot (3, 1) = 5$.

## Kernel Trick
<!-- bite: 6512906a-6165-44cb-a310-806055f651e0 -->

So what is the trick, then?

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

RBF is the kernel you'll meet most. But what does it measure?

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

3. <!-- q: mcq id="a4c5e36e" -->
   What does the RBF kernel give when you compare a point with itself?

   - [ ] 0
   - [x] 1
   - [ ] It depends on γ

   <details><summary>Answer</summary>

   1. The squared distance is 0, and $e^0 = 1$, whatever γ is. Points further away score closer to 0.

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

## Flashcards
<!-- bite: b29c7311-a82a-46bc-9704-c657dc367d81 -->

1. <!-- card: id="8b1a7663" --> What is a kernel machine, and what is its best-known member?

   <details><summary>Answer</summary>

   An algorithm for pattern analysis that uses a kernel function to work in a high-dimensional space without computing the new coordinates. The best-known one is the support vector machine (SVM).

   </details>

2. <!-- card: id="ad4515aa" --> What does a kernel function compute?

   <details><summary>Answer</summary>

   A dot product in a transformed space: $K(x, y) = \phi(x) \cdot \phi(y)$, where $\phi$ maps the data into a higher-dimensional space.

   </details>

3. <!-- card: id="efde9be7" --> Why can mapping points into a higher dimension help a linear model?

   <details><summary>Answer</summary>

   Classes that no straight line can separate may become separable by a straight line there. For example, mapping $x$ to $(x, x^2)$ lifts the outer points above the middle ones.

   </details>

4. <!-- card: id="92526c7f" --> A straight boundary in the lifted space looks like what in the original space?

   <details><summary>Answer</summary>

   A curved boundary.

   </details>

5. <!-- card: id="f8fa6e58" --> Name the four common kernel functions.

   <details><summary>Answer</summary>

   Linear, polynomial, radial basis function (RBF) and sigmoid.

   </details>

6. <!-- card: id="69950474" --> State the RBF kernel.

   <details><summary>Answer</summary>

   $K(x, y) = e^{-\gamma \lVert x - y \rVert^2}$, where $\lVert x - y \rVert^2$ is the squared distance between the points.

   </details>

7. <!-- card: id="27f99c11" --> In the RBF kernel, what does $\gamma$ control?

   <details><summary>Answer</summary>

   How fast the similarity fades as points get further apart. A bigger $\gamma$ makes it fade faster.

   </details>

## Before moving on
<!-- bite: 2040fb04-ca94-434f-b10f-98771aaddc9a -->

A kernel function computes a dot product in a higher-dimensional space without going there. Lifting points can make tangled classes separable by a straight line, the kernel gets the same answer as mapping first, and the RBF kernel works as a similarity score.

**Next:** [[machine-learning/06-classical-ml/26-kernel-machines-2|Kernel Machines 2]]. The best-known kernel machine is the support vector machine. Next: how it draws its boundary.

## About this lesson
<!-- bite: 9b09ca58-6d9f-46f4-be3a-d39bdee73450 -->

**Level:** Intermediate. **Covers:** kernel functions, the kernel trick, common kernels, and three worked examples (lifting points with $x^2$, the kernel trick checked by hand, the RBF kernel as a similarity). Part 1 of 2 on kernel machines. **Source:** SSG 535 (Introduction to Machine Learning) class notes, 2025/2026 first semester. The wording is kept from the notes; the worked examples, headings, links and checks were added. The examples' numbers are asserted by `scripts/diagrams/ml_more_examples_3.py`. Split from the longer lesson on 2026-12-04, so each part fits one sitting.
