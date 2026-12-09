---
id: 810bdab8-7464-4cdd-9b83-de095e22bdcf
---

# Distance Measures

KNN keeps asking which point is closest. But what does "close" mean, as a number? That's a distance measure.

## Before you start
<!-- bite: c14b1766-c8df-46bd-90c8-c35cbce35cdd -->

You should know how KNN works ([[machine-learning/06-classical-ml/02-k-nearest-neighbours-1|K-Nearest Neighbours 1]]). The only maths is squaring, square roots and absolute values.

After this lesson you will be able to:

- calculate Euclidean, Manhattan, Minkowski and Hamming distance by hand, with two or more features;
- say how Minkowski distance includes both, and when to use Hamming distance;
- show with numbers how scaling the features can change which point is nearest.

## What a distance measure is
<!-- bite: b7842a76-141b-47f4-a71a-0db4cdad354a -->

KNN, clustering and LVQ all depend on one idea: how close are two points? In KNN 1 we used one answer, the straight-line (Euclidean) distance. There are others. A **distance measure** gives that closeness as a number. Smaller means more alike. Let p and q be two points, each with n features.

Next: the four distance measures, then five worked examples.

## The four distance measures
<!-- bite: d24d31e4-dbc0-4876-857e-188585e49daa -->

**Euclidean distance** is the straight-line distance, the one we normally think of:

$$
d(p, q) = \sqrt{\sum_{i=1}^{n} (p_i - q_i)^2}
$$

But what if you can't go in a straight line, like walking through a city with blocks in the way?

**Manhattan distance** adds up the differences along each feature, like walking along city blocks:

$$
d(p, q) = \sum_{i=1}^{n} |p_i - q_i|
$$

## Seeing Euclidean and Manhattan
<!-- bite: 9c7f452c-76c4-4255-9f90-e80bfdbc4206 -->

![Euclidean and Manhattan distance between (1, 1) and (4, 5). Euclidean goes straight across: √(3² + 4²) = 5. Manhattan walks along the grid, like streets between blocks: 3 across plus 4 up = 7. Every grid path that only goes right and up has the same length, 7](../images/sweep-dist-euclid-manhattan.svg)

From $(1, 1)$ to $(4, 5)$: straight across is $\sqrt{3^2 + 4^2} = 5$; along the grid, like walking between blocks, it is $3 + 4 = 7$. Every path that only goes right and up is 7.

## Two more distance measures
<!-- bite: a968b642-2207-4046-8a63-9d02be10f1ec -->

Euclidean and Manhattan are the two you'll use most. Is there one formula that covers both of them? Yes.

**Minkowski distance** is a general form. When r = 1 it becomes Manhattan, and when r = 2 it becomes Euclidean:

$$
d(p, q) = \left( \sum_{i=1}^{n} |p_i - q_i|^r \right)^{1/r}
$$

And what if the features aren't numbers at all, but categories like city or food?

**Hamming distance** is for categories. It counts the number of features where the two points are different.

## Seeing what $r$ does
<!-- bite: 994a2fc4-6151-49ca-bb7d-5c9d7b0aadac -->

![Every point at Minkowski distance 1 from the centre, for three values of r. With r = 1, Manhattan, they form a diamond: (1, 0) and (0.5, 0.5) are both at distance 1. With r = 2, Euclidean, a circle. As r grows very large the shape becomes a square, where only the largest single difference counts: (1, 1) is at distance 1](../images/sweep-dist-minkowski-shapes.svg)

Every point at Minkowski distance 1 from the centre. With $r = 1$ (Manhattan) they make a diamond, with $r = 2$ (Euclidean) a circle, and as $r$ grows very large a square, where only the biggest single difference counts.

## Worked example 1: two features
<!-- bite: 0d004b99-0d89-4b84-a613-5fd5f4f863ca -->

Let $p = (1, 2)$ and $q = (4, 6)$.

$$
d_{Euclidean} = \sqrt{(4-1)^2 + (6-2)^2} = \sqrt{9 + 16} = \sqrt{25} = 5
$$

$$
d_{Manhattan} = |4-1| + |6-2| = 3 + 4 = 7
$$

The straight line is shorter than the walk along the grid, as it always is.

## Seeing the two distances
<!-- bite: 173f523a-9af0-4449-aad0-84d7d65c37cc -->

Between (1, 2) and (4, 6): the straight line is the Euclidean distance, 5. Walking along the grid, 3 across and 4 up, is the Manhattan distance, 7.

![From (1, 2) to (4, 6): the straight Euclidean line has length 5, while the Manhattan path of 3 across and 4 up has length 7.](../images/euclidean-vs-manhattan.svg)

## Worked example 2: three features, with negatives
<!-- bite: dde254fd-54fd-471a-b51a-07afebba5df9 -->

Let $p = (1, -2, 4)$ and $q = (3, 1, -2)$. Work feature by feature, and watch the minus signs:

| Feature | Difference | Absolute | Squared |
|---|---|---|---|
| 1 | $3 - 1$ | 2 | 4 |
| 2 | $1 - (-2)$ | 3 | 9 |
| 3 | $-2 - 4$ | 6 | 36 |
| **Total** | | **11** | **49** |

$$
d_{Euclidean} = \sqrt{49} = 7 \qquad d_{Manhattan} = 2 + 3 + 6 = 11
$$

The commonest slip is $1 - (-2)$: it is $1 + 2 = 3$, not $-1$. Squaring or taking the absolute value makes every difference positive, so the order you subtract in doesn't matter.

## Seeing example 2
<!-- bite: fdb9ee76-8ac9-49dd-9a1d-c285b8bdbab4 -->

The blue bars are the squares and the orange strips are the plain differences. Squaring makes the biggest difference, 6, count far more than the others.

![Three features between (1, −2, 4) and (3, 1, −2): differences 2, 3 and 6. Blue bars show their squares 4, 9 and 36, adding to 49, so Euclidean is 7; orange strips show the plain differences adding to 11, the Manhattan distance.](../images/dist-ex2-three-features.svg)

## Worked example 3: Minkowski with r = 1, 2 and 3
<!-- bite: 52807054-7e41-49bf-aaf5-9019901faa11 -->

Let $p = (0, 0)$ and $q = (3, 4)$. The differences are 3 and 4. Put them into the Minkowski formula with three values of r:

$$
r = 1: \ (3^1 + 4^1)^{1/1} = 7 \qquad \text{(Manhattan)}
$$

$$
r = 2: \ (3^2 + 4^2)^{1/2} = \sqrt{25} = 5 \qquad \text{(Euclidean)}
$$

$$
r = 3: \ (3^3 + 4^3)^{1/3} = 91^{1/3} \approx 4.50
$$

As r grows the distance shrinks, from 7 to 5 to 4.50. It gets closer and closer to 4, the largest single difference, because raising to a big power lets the biggest difference take over.

## Seeing example 3
<!-- bite: 8968a9cb-d857-49c2-bda7-97f404715d24 -->

The curve is the Minkowski distance from (0, 0) to (3, 4) as r changes. It falls towards the dashed line at 4.

![Minkowski distance from (0, 0) to (3, 4) against r: 7 at r = 1 (Manhattan), 5 at r = 2 (Euclidean), about 4.50 at r = 3, and falling towards 4, the largest single difference, as r grows.](../images/dist-ex3-minkowski.svg)

## Worked example 4: Hamming distance
<!-- bite: 910d7eb9-aa27-4b42-987a-b655281bb5af -->

Two customers are described by four categories:

| | City | Gender | Order | Pays by |
|---|---|---|---|---|
| Customer 1 | Lagos | female | jollof | card |
| Customer 2 | Lagos | male | fried rice | card |
| Same or different? | same: 0 | different: 1 | different: 1 | same: 0 |

The Hamming distance is $0 + 1 + 1 + 0 = 2$. You can't subtract "jollof" from "fried rice", so we only ask "same or not?"

It works the same way on bit strings: 10110 and 11100 differ in the 2nd and 4th places, so their Hamming distance is also 2.

## Seeing example 4
<!-- bite: fbe617e8-0fa4-4846-bbee-641789a2cdbf -->

Green boxes match and red boxes differ. Count the red columns.

![Two customers, (Lagos, female, jollof, card) and (Lagos, male, fried rice, card), differ on gender and order, so the Hamming distance is 2. Below, the bit strings 10110 and 11100 also differ in 2 places.](../images/dist-ex4-hamming.svg)

## Worked example 5: scaling changes the nearest point
<!-- bite: c7e891a7-bf93-4ed3-be57-15b9e29c5cc8 -->

Distances only make sense when the features are on a similar scale (see [[machine-learning/03-working-with-data/02-feature-engineering-and-scaling|feature scaling]]). Here is that in numbers. Each customer has an age and an income in thousands of naira. A new customer is (30, 200). Who is nearer, A = (32, 260) or B = (50, 205)?

**Raw units:**

$$
d(A) = \sqrt{2^2 + 60^2} = \sqrt{3604} \approx 60.03 \qquad d(B) = \sqrt{20^2 + 5^2} = \sqrt{425} \approx 20.62
$$

B is nearer, even though B is 20 years older. Income differences are in the tens, so they swamp the age differences.

Next: the same three customers after scaling.

## Example 5 after scaling
<!-- bite: 26fbb6f3-66d2-40f3-ac20-012f4400a4b1 -->

**Min-max scaled**, with ages from 20 to 60 and incomes from 100 to 500: the new customer becomes (0.25, 0.25), A becomes (0.3, 0.4) and B becomes (0.75, 0.2625).

$$
d(A) = \sqrt{0.05^2 + 0.15^2} \approx 0.158 \qquad d(B) = \sqrt{0.5^2 + 0.0125^2} \approx 0.500
$$

Now A is nearer. Same three customers, a different answer. That is why we scale before KNN, clustering or LVQ.

## Seeing example 5
<!-- bite: 13af86d6-39fa-4c5f-9a18-263c341e0986 -->

Left, raw units: the green line goes to B. Right, after scaling: the green line goes to A.

![Left, raw age and income: the new customer (30, 200) is 20.62 from B (50, 205) and 60.03 from A (32, 260), so B is nearest. Right, min-max scaled: A is 0.158 away and B is 0.500, so A is nearest.](../images/dist-ex5-scaling.svg)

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

4. <!-- q: gap id="5c1d9e42" answers="6;10" -->
   Fill in the gaps. Between $p = (0, 2, -1)$ and $q = (4, -2, 1)$, the Euclidean distance is ___ and the Manhattan distance is ___.

   <details><summary>Answer</summary>

   The differences are 4, 4 and 2. Euclidean: $\sqrt{16 + 16 + 4} = \sqrt{36} = 6$. Manhattan: $4 + 4 + 2 = 10$.

   </details>

5. <!-- q: exact id="a7f3e0b8" answer="0.353553" sigfigs="2" -->
   Ages run from 20 to 60 and incomes from 100 to 500 (thousands). After min-max scaling both features to 0–1, what is the Euclidean distance between the customers (30, 200) and (40, 300)?

   <details><summary>Answer</summary>

   About 0.35. Scaled, (30, 200) becomes (0.25, 0.25) and (40, 300) becomes (0.5, 0.5). The differences are 0.25 and 0.25, so $\sqrt{0.0625 + 0.0625} = \sqrt{0.125} \approx 0.354$.

   </details>

## Before moving on
<!-- bite: 3a073940-d19c-4037-9b38-d3a1aa7e3786 -->

A distance measure turns "how alike are these two points?" into a number. Euclidean is the straight line, Manhattan adds up the differences, Minkowski is the general form and Hamming counts differences between categories.

**Next:** [[machine-learning/06-classical-ml/07-learning-vector-quantization-1|Learning Vector Quantization]]. KNN measures distance to every stored point. LVQ uses the same distances but keeps only a few points.

## About this lesson
<!-- bite: 4a959887-400d-4880-8b35-e2c81cf4c808 -->

**Level:** Beginner. **Covers:** Euclidean, Manhattan, Minkowski and Hamming distance, with five worked examples (two features, three features with negatives, Minkowski for r = 1, 2, 3, Hamming on categories and bits, and scaling changing the nearest point). **Source:** SSG 535 (Introduction to Machine Learning) class notes, 2025/2026 first semester. The wording is kept from the notes; the worked examples, headings, links and checks were added. The numbers in examples 2–5 are asserted by `scripts/diagrams/ml_more_examples.py`.
