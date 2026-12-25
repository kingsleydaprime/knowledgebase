---
id: dddbb6aa-890e-4916-a643-ea774e31e6a8
---

# Decision Trees 5: Gini Impurity and the Weekend Root Node

**Gini impurity is the probability of incorrectly classifying a random data point in a node, so it measures how impure, or mixed, the node is.**

## Before you start
<!-- bite: 64c97012-00ce-4133-a36e-8588760721e9 -->

You should have built the Play Tennis tree with entropy ([[machine-learning/06-classical-ml/12-decision-trees-4|Decision Trees 4]]).

After this lesson you will be able to:

- calculate the Gini impurity of a node, with two or three classes;
- calculate the Gini Index (the weighted average) of an attribute;
- choose a tree's root node by the smallest Gini Index.

## What Gini impurity is
<!-- bite: 359ea63b-85d9-4f26-bd3d-dbff5dfb2c51 -->

Entropy is one way to pick the best split. But is there another? Yes: Gini impurity.

Gini impurity is the second way of choosing the best attribute (the first was entropy and information gain). It is the one CART uses.

CART is back from [[machine-learning/06-classical-ml/09-decision-trees-1|Decision Trees 1]]: it's one of the three tree-building methods, the one that picks its splits with Gini instead of entropy.

## The Gini formula
<!-- bite: beb273be-dff7-476d-a0e6-29ec8c6ac201 -->

So how do we actually calculate Gini impurity?

Similar to entropy, if set S, is pure i.e. belonging to one (same) class, then its impurity is zero.

Mathematical representation:

$$
G = 1 - \sum_{i=1} (P_i)^2
$$

You'll also see "Gini Index". But is that the same thing as Gini impurity? Not quite:

> **Note:** Gini Index selects the lowest weighted average of the Gini Impurity.

## Seeing Gini beside entropy
<!-- bite: 27f1832c-3d8d-4d57-b88c-c953344b7416 -->

![Entropy and Gini impurity against the share of class 1: both are 0 at the ends, entropy peaks at 1 and Gini at 0.5 when the classes are evenly mixed.](../images/entropy-vs-gini.svg)

Gini impurity has the same shape as entropy from [[machine-learning/06-classical-ml/09-decision-trees-1|lesson 09]]: 0 for a pure node, highest at half and half. For two classes its peak is 0.5, where entropy's is 1.

Next: three short examples of the Gini impurity of one node, then a whole tree.

## Gini worked example 1: a pure node and an even node
<!-- bite: 51d85795-5ff0-4d37-9af1-11fad92d3cea -->

Square each class's proportion, add the squares, and take the total away from 1.

**5 Yes, 0 No.** The proportions are 1 and 0:

$$
G = 1 - (1^2 + 0^2) = 1 - 1 = 0
$$

**3 Yes, 3 No.** Both proportions are $\frac{1}{2}$:

$$
G = 1 - \left(\left(\tfrac{1}{2}\right)^2 + \left(\tfrac{1}{2}\right)^2\right) = 1 - \tfrac{1}{2} = 0.5
$$

Same ends as entropy: 0 when pure, highest when even. But the top for two classes is 0.5, not 1.

## Seeing Gini example 1
<!-- bite: 4470ebaf-ac8d-497d-a510-9e6b55b390de -->

One colour gives 0. Half and half gives 0.5.

![Two bars: 5 Yes and 0 No, all green, Gini 0; 3 Yes and 3 No, half green and half red, Gini 0.5.](../images/dt4-ex1-gini-pure-even.svg)

## Gini worked example 2: an uneven node
<!-- bite: de83e52e-7cfc-428f-9791-ab0bff4dabfe -->

**1 Yes, 5 No.** The proportions are $\frac{1}{6}$ and $\frac{5}{6}$:

$$
G = 1 - \left(\left(\tfrac{1}{6}\right)^2 + \left(\tfrac{5}{6}\right)^2\right) = 1 - \left(\tfrac{1}{36} + \tfrac{25}{36}\right) = \tfrac{10}{36} \approx 0.278
$$

Working in 36ths keeps it exact. No logarithms are needed, which is one reason CART uses Gini: it is quicker to compute.

## Seeing Gini example 2
<!-- bite: e83da2a0-ea2f-4444-b248-ec3bb8b0536b -->

The curve is the Gini impurity for every mix of two classes. Our node, one sixth Yes, sits at 0.278.

![The two-class Gini curve: 0 when the proportion of Yes is 0 or 1, peaking at 0.5 in the middle. The point for 1 Yes and 5 No, proportion one sixth, sits at 0.278.](../images/dt4-ex2-gini-curve.svg)

## Gini worked example 3: three classes
<!-- bite: 1633bcc1-b847-4d70-80b3-3fbe3942881d -->

**3 Cinema, 2 Tennis, 1 Shopping** (6 in all). Square each proportion:

$$
G = 1 - \left(\left(\tfrac{3}{6}\right)^2 + \left(\tfrac{2}{6}\right)^2 + \left(\tfrac{1}{6}\right)^2\right) = 1 - \tfrac{9 + 4 + 1}{36} = \tfrac{22}{36} \approx 0.611
$$

With three classes Gini can go above 0.5. The top is $1 - \frac{1}{3} \approx 0.667$, when all three are equal. In general the top is $1 - \frac{1}{k}$ for $k$ classes.

## Seeing Gini example 3
<!-- bite: d802178f-95e6-4c55-82df-d5487723bba6 -->

Each class adds one square. The squares add to 14/36, so Gini is 22/36.

![A bar split into Cinema 3/6, Tennis 2/6 and Shopping 1/6. Their squares are 9/36, 4/36 and 1/36, adding to 14/36, so the Gini impurity is 22/36, about 0.611; the most for three classes is 2/3.](../images/dt4-ex3-gini-three-classes.svg)

Next: the same formula, used over and over, to build a whole tree.

## Gini Index Worked Example: Weekend Decision
<!-- bite: e5a07592-c8a0-4bb5-9f21-a6a9c9ade1b0 -->

We used entropy and information gain to build the Play Tennis tree. Now we build a tree with the Gini Index instead. The rule is: the attribute with the **smallest** Gini Index (the lowest weighted average of the Gini Impurity) is the best one to split on.

**Compute the Gini Index for the overall collection of training examples.**

| Weekend | Weather | Parent | Money | Decision |
| --- | --- | --- | --- | --- |
| W1 | Sunny | Yes | Rich | Cinema |
| W2 | Sunny | No | Rich | Tennis |
| W3 | Windy | Yes | Rich | Cinema |
| W4 | Rainy | Yes | Poor | Cinema |
| W5 | Rainy | No | Rich | Stay In |
| W6 | Rainy | Yes | Poor | Cinema |
| W7 | Windy | No | Poor | Cinema |
| W8 | Windy | No | Rich | Shopping |
| W9 | Windy | Yes | Rich | Cinema |
| W10 | Sunny | No | Rich | Tennis |

## Step 1: Gini Index of the whole dataset
<!-- bite: 254e3dda-0a63-4d1b-a410-c8e9708c223a -->

The Decision is what we want to predict: Cinema = 6, Tennis = 2, Stay In = 1, Shopping = 1 (out of 10).

$$
\text{Gini Index} (S) = 1 - \left[\left(\frac{6}{10}\right)^2 + \left(\frac{2}{10}\right)^2 + \left(\frac{1}{10}\right)^2 + \left(\frac{1}{10}\right)^2\right] = 0.58
$$

## Seeing the Weekend data
<!-- bite: bed4045a-8d19-4d7c-b243-d8496b776f8d -->

![The whole set: 10 rows (6 Cinema, 2 Tennis, 1 Stay In, 1 Shopping), Gini 0.58. four classes, so Gini can go above 0.5](../images/sweep-dt-weekend-whole.svg)

Ten weekends in four classes: 6 Cinema, 2 Tennis, 1 Stay In, 1 Shopping. Gini is 0.58; with four classes it can go above 0.5.

## Step 2: Choose the root node
<!-- bite: 8cc5c9d4-8ab9-4f8f-87da-ff7bb5a6a140 -->

We find the Gini Index of each attribute (Weather, Parent and Money). The smallest one becomes the root.

## Root node: Weather
<!-- bite: b3e84a84-6341-469a-b5f5-570494c70c1c -->

|  | Sunny | Windy | Rainy | Total |
| --- | --- | --- | --- | --- |
| Cinema | 1 | 3 | 2 | 6 |
| Tennis | 2 | 0 | 0 | 2 |
| Stay In | 0 | 0 | 1 | 1 |
| Shopping | 0 | 1 | 0 | 1 |
| Total | 3 | 4 | 3 | 10 |

$$
\text{Gini} (\text{Sunny}) = 1 - \left[\left(\frac{1}{3}\right)^2 + \left(\frac{2}{3}\right)^2\right] = 0.4444
$$

$$
\text{Gini} (\text{Windy}) = 1 - \left[\left(\frac{3}{4}\right)^2 + \left(\frac{1}{4}\right)^2\right] = 0.375
$$

$$
\text{Gini} (\text{Rainy}) = 1 - \left[\left(\frac{2}{3}\right)^2 + \left(\frac{1}{3}\right)^2\right] = 0.4444
$$

## Seeing the Weather split
<!-- bite: d47093a9-ed98-4d6b-8105-f0d9ed5bef6c -->

![Splitting 10 rows (6 Cinema, 2 Tennis, 1 Stay In, 1 Shopping), Gini 0.58 on Weather. Weather = Sunny: 1 Cinema, 2 Tennis, Gini 0.444, weight 3/10; Weather = Windy: 3 Cinema, 1 Shopping, Gini 0.375, weight 4/10; Weather = Rainy: 2 Cinema, 1 Stay In, Gini 0.444, weight 3/10. Weighted Gini after the split is 0.417](../images/sweep-dt-weekend-weather.svg)

Each Weather group is still mixed (Gini 0.444, 0.375, 0.444). Weighted by size, Weather leaves a Gini of 0.417.

## Root node: Weather's weighted average
<!-- bite: 69f3d195-8b61-49ba-af07-7b46e7eb0a0c -->

Now we weight each Weather value's Gini by how many weekends it has.

The weighted average is:

$$
\text{Weighted Average} = \text{Gini}(\text{Sunny}) \times \frac{\text{Total of Sunny}}{\text{Total Decision}} + \text{Gini}(\text{Windy}) \times \frac{\text{Total of Windy}}{\text{Total Decision}} + \text{Gini}(\text{Rainy}) \times \frac{\text{Total of Rainy}}{\text{Total Decision}}
$$

$$
\text{Weighted Average} = \left(\frac{3}{10} \times 0.4444\right) + \left(\frac{4}{10} \times 0.375\right) + \left(\frac{3}{10} \times 0.4444\right) = 0.41664
$$

## Root node: Parent
<!-- bite: d543973b-f225-42bf-9710-e7efb8c349c1 -->

|  | Yes | No | Total |
| --- | --- | --- | --- |
| Cinema | 5 | 1 | 6 |
| Tennis | 0 | 2 | 2 |
| Stay In | 0 | 1 | 1 |
| Shopping | 0 | 1 | 1 |
| Total | 5 | 5 | 10 |

$$
\text{Gini} (\text{Yes}) = 1 - \left[\left(\frac{5}{5}\right)^2\right] = 0
$$

$$
\text{Gini} (\text{No}) = 1 - \left[\left(\frac{1}{5}\right)^2 + \left(\frac{2}{5}\right)^2 + \left(\frac{1}{5}\right)^2 + \left(\frac{1}{5}\right)^2\right] = 0.72
$$

$$
\text{Weighted Average} = \left(\frac{5}{10} \times 0\right) + \left(\frac{5}{10} \times 0.72\right) = 0.36
$$

## Seeing the Parent split
<!-- bite: 5b104607-5739-4cf2-9c31-fc46924436e8 -->

![Splitting 10 rows (6 Cinema, 2 Tennis, 1 Stay In, 1 Shopping), Gini 0.58 on Parent. Parent = Yes: 5 Cinema, Gini 0, weight 5/10; Parent = No: 1 Cinema, 2 Tennis, 1 Stay In, 1 Shopping, Gini 0.72, weight 5/10. Weighted Gini after the split is 0.36](../images/sweep-dt-weekend-parent.svg)

Parent = Yes is pure: all 5 went to the cinema (Gini 0). Parent = No is mixed (0.72). Weighted: $\tfrac{5}{10} \times 0.72 = 0.36$, lower than Weather's 0.417.

## Root node: Money
<!-- bite: 3a06658f-fc1e-44fa-a8f8-c1272a25d222 -->

|  | Rich | Poor | Total |
| --- | --- | --- | --- |
| Cinema | 3 | 3 | 6 |
| Tennis | 2 | 0 | 2 |
| Stay In | 1 | 0 | 1 |
| Shopping | 1 | 0 | 1 |
| Total | 7 | 3 | 10 |

$$
\text{Gini} (\text{Rich}) = 1 - \left[\left(\frac{3}{7}\right)^2 + \left(\frac{2}{7}\right)^2 + \left(\frac{1}{7}\right)^2 + \left(\frac{1}{7}\right)^2\right] = 0.6939
$$

$$
\text{Gini} (\text{Poor}) = 1 - \left[\left(\frac{3}{3}\right)^2\right] = 0
$$

$$
\text{Weighted Average} = \left(\frac{7}{10} \times 0.6939\right) + \left(\frac{3}{10} \times 0\right) = 0.48573
$$

## Root node: picking the winner
<!-- bite: 7136a4d4-a944-4a95-8b21-1471e14dbffe -->

Now we compare the three Gini Indexes. The smallest one wins.

| Attribute | Gini Index |
| --- | --- |
| Weather | 0.41664 |
| **Parent** | **0.36** (smallest) |
| Money | 0.48573 |

Parent is selected as the smallest Gini Index, so it is our **root node**. Parent = Yes is all Cinema, so it is a leaf straight away:

![Weekend tree after step 1: Parent is the root, outlined in orange; Parent Yes is already a Cinema leaf with 5 weekends; Parent No is a dashed question mark with 5 weekends still to be split.](../images/weekend-step1-root.svg)

## Check your understanding
<!-- bite: 31d65933-9dcf-4377-aa16-6c36af81d64a -->

Try each one before you open the answer.

1. <!-- q: exact id="12cd9029" answer="0.375" accept="3/8" tolerance="0.001" -->
   A node has 3 Cinema and 1 Tennis. What is its Gini impurity?

   <details><summary>Answer</summary>

   G = 1 − [(3/4)² + (1/4)²] = 1 − (0.5625 + 0.0625) = 0.375.

   </details>

2. <!-- q: mcq id="c2eee78b" -->
   For information gain we pick the highest value. For the Gini Index, do we pick the highest or the smallest?

   - [ ] The highest
   - [x] The smallest

   <details><summary>Answer</summary>

   The smallest. A small Gini Index means the groups after the split are pure.

   </details>

3. <!-- q: exact id="b9bcdd8d" answer="0" accept="zero" -->
   A node holds only one class. What is its Gini impurity?

   <details><summary>Answer</summary>

   0. If the set is pure, 1 − (1)² = 0, just like entropy.

   </details>

4. <!-- q: mcq id="e30c9bd5" -->
   8 weekends, Cinema or Tennis. Two candidate attributes split them like this:

   | Attribute | Group 1 | Group 2 |
   | --- | --- | --- |
   | A | 4 Cinema, 0 Tennis | 1 Cinema, 3 Tennis |
   | B | 2 Cinema, 2 Tennis | 3 Cinema, 1 Tennis |

   Which attribute should be the root?

   - [x] A, with Gini Index 0.1875
   - [ ] B, with Gini Index 0.4375

   <details><summary>Answer</summary>

   A. Gini of A's groups: 0 and 1 − (1/16 + 9/16) = 0.375, so the Gini Index = 0.5 × 0 + 0.5 × 0.375 = 0.1875. B: 0.5 and 0.375, so 0.5 × 0.5 + 0.5 × 0.375 = 0.4375. The smaller Gini Index wins.

   </details>

## Check your understanding: worked problems
<!-- bite: 544fd7b0-3ea8-47c3-9300-c189962bdd5c -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="ea5d5e3e" answer="0.5" accept="1/2" -->
   A node has 2 of class A and 2 of class B. What is its Gini impurity?

   <details><summary>Answer</summary>

   0.5. 1 − [(1/2)² + (1/2)²] = 0.5, the most impure two classes can be.

   </details>

2. <!-- q: exact id="46fb2a71" answer="0.625" accept="5/8" -->
   A node has 2 Tennis, 1 Cinema and 1 Shopping. What is its Gini impurity?

   <details><summary>Answer</summary>

   0.625. 1 − [(2/4)² + (1/4)² + (1/4)²] = 1 − 0.375 = 0.625.

   </details>

3. <!-- q: exact id="89f3caab" answer="0.3" accept="3/10" -->
   An attribute splits 10 rows into a group of 4 with Gini 0 and a group of 6 with Gini 0.5. What is its Gini Index (the weighted average)?

   <details><summary>Answer</summary>

   0.3. (4/10) × 0 + (6/10) × 0.5 = 0.3.

   </details>

4. <!-- q: exact id="9d27f3b0" answer="0.666667" accept="2/3|24/36" sigfigs="2" -->
   A node has 3 Cinema, 1 Tennis, 1 Shopping and 1 Stay In. What is its Gini impurity?

   <details><summary>Answer</summary>

   About 0.67. $1 - \frac{9 + 1 + 1 + 1}{36} = 1 - \frac{12}{36} = \frac{24}{36} \approx 0.667$.

   </details>

5. <!-- q: exact id="40c5e8a1" answer="0.2" accept="1/5" -->
   An attribute splits 8 rows into a group of 3 (3 Yes, 0 No) and a group of 5 (1 Yes, 4 No). What is its Gini Index (the weighted average)?

   <details><summary>Answer</summary>

   0.2. The first group is pure, Gini 0. The second: $1 - \left(\frac{1}{25} + \frac{16}{25}\right) = \frac{8}{25} = 0.32$. Weighted: $\frac{3}{8} \times 0 + \frac{5}{8} \times 0.32 = 0.2$.

   </details>

## Flashcards
<!-- bite: e74d2086-957e-48ee-8bcd-541080eb41e8 -->

1. <!-- card: id="517fd357" --> State the formula for Gini impurity.

   <details><summary>Answer</summary>

   $G = 1 - \sum_{i} (P_i)^2$, where $P_i$ is the share of the node in class $i$.

   </details>

2. <!-- card: id="b6ca41c4" --> What does Gini impurity measure?

   <details><summary>Answer</summary>

   How often a randomly chosen item would be wrongly labelled if you labelled it at random by the node's class shares. Lower is purer.

   </details>

3. <!-- card: id="0bd91f90" --> What is the highest Gini impurity a two-class node can have?

   <details><summary>Answer</summary>

   0.5, when the two classes are split 50/50.

   </details>

4. <!-- card: id="61888a99" --> What is the Gini Index of an attribute?

   <details><summary>Answer</summary>

   The weighted average of the Gini impurity of its branches, each weighted by its share of the rows.

   </details>

5. <!-- card: id="3810c1e6" --> Which split measure does CART use?

   <details><summary>Answer</summary>

   Gini impurity: it splits on the attribute with the smallest Gini Index.

   </details>

## Before moving on
<!-- bite: 0c2caf75-9b4d-4785-9587-ecc9790e6837 -->

Gini impurity is 1 minus the sum of the squared class proportions. The Gini Index of an attribute is the weighted average of the Gini impurity of its branches, and the smallest one wins. On the Weekend data that is Parent, with 0.36.

**Next:** [[machine-learning/06-classical-ml/14-decision-trees-6|Decision Trees 6]]. The root is chosen. Next we grow its branches until every leaf holds one decision.

## About this lesson
<!-- bite: 1cf0e7c8-00e8-4a6a-98f7-6c7ff11f0710 -->

**Level:** Intermediate. **Covers:** Gini impurity with three worked examples (pure and even, uneven, three classes), the Gini Index, and choosing the root of the Weekend Decision tree. Part 5 of 8 on decision trees. **Source:** SSG 535 (Introduction to Machine Learning) class notes, 2025/2026 first semester. The wording is kept from the notes; the worked examples, headings, links and checks were added. The Gini examples' numbers are asserted by `scripts/diagrams/ml_more_examples_2.py`. Split from the longer lesson on 2026-12-04, so each part fits one sitting.
