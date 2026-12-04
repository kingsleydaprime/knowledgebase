---
id: 810bdab8-7464-4cdd-9b83-de095e22bdcf
---

# Distance Measures

A distance measure says how close two points are, as a number.

## Before you start
<!-- bite: c14b1766-c8df-46bd-90c8-c35cbce35cdd -->

You should know how KNN works ([[machine-learning/06-classical-ml/01-k-nearest-neighbours-1|K-Nearest Neighbours 1]]). The only maths is squaring, square roots and absolute values.

After this lesson you will be able to:

- calculate Euclidean and Manhattan distance by hand;
- say how Minkowski distance includes both, and when to use Hamming distance;
- explain why features must be scaled before measuring distance.

## What a distance measure is
<!-- bite: b7842a76-141b-47f4-a71a-0db4cdad354a -->

KNN, clustering and LVQ all depend on one idea: how close are two points? In KNN 1 we used one answer, the straight-line (Euclidean) distance. There are others. A **distance measure** gives that closeness as a number. Smaller means more alike. Let p and q be two points, each with n features.

Next: the four distance measures, then a worked example.

## The four distance measures
<!-- bite: d24d31e4-dbc0-4876-857e-188585e49daa -->

**Euclidean distance** is the straight-line distance, the one we normally think of:

$$
d(p, q) = \sqrt{\sum_{i=1}^{n} (p_i - q_i)^2}
$$

**Manhattan distance** adds up the differences along each feature, like walking along city blocks:

$$
d(p, q) = \sum_{i=1}^{n} |p_i - q_i|
$$

**Minkowski distance** is a general form. When r = 1 it becomes Manhattan, and when r = 2 it becomes Euclidean:

$$
d(p, q) = \left( \sum_{i=1}^{n} |p_i - q_i|^r \right)^{1/r}
$$

**Hamming distance** is for categories. It counts the number of features where the two points are different.

## Worked example
<!-- bite: 0d004b99-0d89-4b84-a613-5fd5f4f863ca -->

**Worked example.** Let p = (1, 2) and q = (4, 6).

$$
d_{Euclidean} = \sqrt{(4-1)^2 + (6-2)^2} = \sqrt{9 + 16} = \sqrt{25} = 5
$$

$$
d_{Manhattan} = |4-1| + |6-2| = 3 + 4 = 7
$$

Distances only make sense when the features are on a similar scale, which is why scaling (see [[machine-learning/03-working-with-data/02-feature-engineering-and-scaling|feature scaling]]) matters so much for these methods.

## Seeing the two distances
<!-- bite: 173f523a-9af0-4449-aad0-84d7d65c37cc -->

Between (1, 2) and (4, 6): the straight line is the Euclidean distance, 5. Walking along the grid, 3 across and 4 up, is the Manhattan distance, 7.

![From (1, 2) to (4, 6): the straight Euclidean line has length 5, while the Manhattan path of 3 across and 4 up has length 7.](../images/euclidean-vs-manhattan.svg)

## Check your understanding
<!-- bite: a4f4fd3c-d630-4a0c-a5d7-ea8321add602 -->

Try each one before you open the answer.

1. <!-- q: gap id="28d7a2c6" answers="5;7" -->
   Fill in the gaps. Between p = (2, 1) and q = (5, 5), the Euclidean distance is ___ and the Manhattan distance is ___.

   <details><summary>Answer</summary>

   Euclidean: √((5−2)² + (5−1)²) = √(9 + 16) = 5. Manhattan: |5−2| + |5−1| = 3 + 4 = 7.

   </details>

2. <!-- q: exact id="0fe87b0e" answer="2" accept="two" -->
   What is the Hamming distance between (Red, Small, Round) and (Red, Large, Square)?

   <details><summary>Answer</summary>

   2, because the two points differ on two features (size and shape).

   </details>

3. <!-- q: mcq id="12b29604" -->
   Minkowski distance with r = 2 is which distance?

   - [ ] Manhattan
   - [x] Euclidean
   - [ ] Hamming

   <details><summary>Answer</summary>

   Euclidean distance. With r = 1 it is Manhattan.

   </details>

4. <!-- q: mcq id="4a0bc204" -->
   Your features are colour, size and shape, all categories. Which distance fits?

   - [ ] Euclidean
   - [ ] Manhattan
   - [x] Hamming

   <details><summary>Answer</summary>

   Hamming. It counts the features where two points differ, so it works for categories. The others need numbers.

   </details>

5. <!-- q: open id="28c3ceec" -->
   Why must features be scaled before you measure distances?

   <details><summary>Answer</summary>

   Distances only make sense when the features are on a similar scale. Otherwise a feature with a big range, like income, drowns out one with a small range, like age, and the distance ignores the small one.

   </details>

## Check your understanding: worked problems
<!-- bite: 8545db8c-ca46-46d0-ad29-31e58e5b9319 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="ac8bb1ab" answer="3" -->
   What is the Euclidean distance from (0, 0, 0) to (1, 2, 2)?

   <details><summary>Answer</summary>

   3. √(1 + 4 + 4) = √9 = 3.

   </details>

2. <!-- q: exact id="9a3109a3" answer="7" -->
   What is the Manhattan distance between (1, −2) and (4, 2)?

   <details><summary>Answer</summary>

   7. |4 − 1| + |2 − (−2)| = 3 + 4 = 7.

   </details>

3. <!-- q: exact id="2e449a6a" answer="1.25992104989" sigfigs="2" -->
   What is the Minkowski distance with r = 3 between (0, 0) and (1, 1)?

   <details><summary>Answer</summary>

   About 1.26. (1³ + 1³)^(1/3) = 2^(1/3) ≈ 1.26. It sits between Euclidean (√2 ≈ 1.41) and the largest single difference (1).

   </details>

## Before moving on
<!-- bite: 3a073940-d19c-4037-9b38-d3a1aa7e3786 -->

A distance measure turns "how alike are these two points?" into a number. Euclidean is the straight line, Manhattan adds up the differences, Minkowski is the general form and Hamming counts differences between categories.

**Next:** [[machine-learning/06-classical-ml/04-learning-vector-quantization|Learning Vector Quantization]]. KNN measures distance to every stored point. LVQ uses the same distances but keeps only a few points.

## About this lesson
<!-- bite: 4a959887-400d-4880-8b35-e2c81cf4c808 -->

**Level:** Beginner. **Covers:** Euclidean, Manhattan, Minkowski and Hamming distance, with a worked example. **Source:** SSG 535 (Introduction to Machine Learning) class notes, 2025/2026 first semester. The wording is kept from the notes; only headings, links and the checks were added.
