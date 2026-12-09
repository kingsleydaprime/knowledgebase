---
id: 1231abaa-7146-4b2e-a3d1-25251d7cd225
---

# Decision Trees 7: Entropy, Information Gain and Gini on the Same Data

We now have two ways to pick a split, entropy and Gini. But do they agree? Let's use both on the same data.

## Before you start
<!-- bite: 8d3ccad9-f0eb-4f2c-a3f3-39b2e19876f7 -->

You should be able to calculate information gain ([[machine-learning/06-classical-ml/11-decision-trees-3|Decision Trees 3]]) and the Gini Index ([[machine-learning/06-classical-ml/13-decision-trees-5|Decision Trees 5]]).

After this lesson you will be able to:

- choose the root attribute with information gain and with the Gini Index;
- say which direction (highest or smallest) wins for each;
- explain why the two methods usually agree.

## What we are comparing
<!-- bite: df75be08-27b9-43b6-ad72-a5134047b2f4 -->

This lesson uses both methods on the same small dataset, so we can compare them. This is how to compute Entropy, Information Gain and Gini Index.

Next: the data, then entropy and information gain, then the Gini Index.

## The a1 and a2 data
<!-- bite: ece2b9d9-be7f-4e88-a93e-d04763504262 -->

| Instance | a1 | a2 | Target Class |
| --- | --- | --- | --- |
| 1 | T | T | + |
| 2 | T | T | + |
| 3 | T | F | − |
| 4 | F | F | + |
| 5 | F | T | − |
| 6 | F | T | − |
| 7 | F | F | − |
| 8 | T | F | + |
| 9 | F | T | − |

## Entropy and information gain on a1 and a2
<!-- bite: 67834a42-d3f2-44b3-9f2b-d3f43df784aa -->

$$
Entropy = -\sum_{i=1}^{n} P_i \log_2 (P_i)
$$

**Target class:** (+) = 4, (−) = 5, total = 9.

$$
\text{Entropy} (S) = - \left[(\frac{4}{9} \log_2 \left(\frac{4}{9}\right)) + (\frac{5}{9} \log_2 \left(\frac{5}{9}\right))\right] = 0.9911
$$

## Seeing a1 split by entropy
<!-- bite: 12323a9c-12e9-4d8f-b66e-2fd3d6297c75 -->

![Splitting 9 rows (4 +, 5 −), entropy 0.991 on a1. a1 = T: 3 +, 1 −, entropy 0.811, weight 4/9; a1 = F: 1 +, 4 −, entropy 0.722, weight 5/9. Weighted entropy after the split is 0.762, so the information gain is 0.991 - 0.762 = 0.229](../images/sweep-dt-a1-entropy.svg)

a1 sorts the 9 rows well: True is 3 to 1 and False is 1 to 4. The entropy falls from 0.991 to 0.762, a gain of 0.2295.

## Information gain of a1
<!-- bite: d28a6ea5-2ec0-4b1c-bce3-ffae60382a6d -->

| a1 | T | F | Total |
| --- | --- | --- | --- |
| + | 3 | 1 | 4 |
| − | 1 | 4 | 5 |
| Total | 4 | 5 | 9 |

$$
\text{Entropy} (a_{1}, \text{True}) = - \left[(\frac{3}{4} \log_2 \left(\frac{3}{4}\right)) + (\frac{1}{4} \log_2 \left(\frac{1}{4}\right))\right] = 0.8113
$$

$$
\text{Entropy} (a_{1}, \text{False}) = - \left[(\frac{1}{5} \log_2 \left(\frac{1}{5}\right)) + (\frac{4}{5} \log_2 \left(\frac{4}{5}\right))\right] = 0.7219
$$

$$
\text{Information Gain for a1} = 0.9911 - \left[\left(\frac{4}{9} \times 0.8113\right) + \left(\frac{5}{9} \times 0.7219\right)\right] = 0.2295
$$

## Information gain of a2
<!-- bite: 9a97a51d-c810-4367-90fe-2d225e7405c7 -->

| a2 | T | F | Total |
| --- | --- | --- | --- |
| + | 2 | 2 | 4 |
| − | 3 | 2 | 5 |
| Total | 5 | 4 | 9 |

$$
\text{Entropy} (a_{2}, \text{True}) = - \left[(\frac{2}{5} \log_2 \left(\frac{2}{5}\right)) + (\frac{3}{5} \log_2 \left(\frac{3}{5}\right))\right] = 0.97095
$$

$$
\text{Entropy} (a_{2}, \text{False}) = - \left[(\frac{2}{4} \log_2 \left(\frac{2}{4}\right)) + (\frac{2}{4} \log_2 \left(\frac{2}{4}\right))\right] = 1
$$

$$
\text{Information Gain for a2} = 0.9911 - \left[\left(\frac{5}{9} \times 0.97095\right) + \left(\frac{4}{9} \times 1\right)\right] = 0.00724
$$

| Attribute | Information Gain |
| --- | --- |
| **a1** | **0.2295** (highest, root node) |
| a2 | 0.00724 |

So a1 has an information gain of 0.2295, which is the highest information gain.

## Seeing a2 split by entropy
<!-- bite: 8853692c-6329-43d8-8431-f8ed82277ef2 -->

![Splitting 9 rows (4 +, 5 −), entropy 0.991 on a2. a2 = T: 2 +, 3 −, entropy 0.971, weight 5/9; a2 = F: 2 +, 2 −, entropy 1, weight 4/9. Weighted entropy after the split is 0.984, so the information gain is 0.991 - 0.984 = 0.007](../images/sweep-dt-a2-entropy.svg)

a2 barely sorts anything: both groups are about as mixed as the set before, so the gain is only 0.007.

## The Gini Index on a1 and a2
<!-- bite: 3631e796-b9e9-480d-a90c-4b21063bf3cf -->

$$
G = 1 - \sum_{i=1}^{n} (P_i)^2
$$

## Gini Index of a1
<!-- bite: 6dbac135-86ee-4ff6-b38c-a5c0d3ac51b5 -->

$$
\text{Gini} (T) = 1 - \left[\left(\frac{3}{4}\right)^2 + \left(\frac{1}{4}\right)^2\right] = 0.375
$$

$$
\text{Gini} (F) = 1 - \left[\left(\frac{1}{5}\right)^2 + \left(\frac{4}{5}\right)^2\right] = 0.32
$$

$$
\text{Weighted Average of a1} = \left(\frac{4}{9} \times 0.375\right) + \left(\frac{5}{9} \times 0.32\right) = 0.3444
$$

## Seeing a1 split by Gini
<!-- bite: f067ef5e-52e2-4687-ac81-91f8bd906bd7 -->

![Splitting 9 rows (4 +, 5 −), Gini 0.494 on a1. a1 = T: 3 +, 1 −, Gini 0.375, weight 4/9; a1 = F: 1 +, 4 −, Gini 0.32, weight 5/9. Weighted Gini after the split is 0.344](../images/sweep-dt-a1-gini.svg)

The same a1 split measured with Gini: 0.375 and 0.32 in the groups, a weighted 0.344. Lower is better for Gini, and a1 wins again.

## Gini Index of a2
<!-- bite: af2d089f-3936-4cc3-83ad-29d1e47b6797 -->

$$
\text{Gini} (T) = 1 - \left[\left(\frac{2}{5}\right)^2 + \left(\frac{3}{5}\right)^2\right] = 0.48
$$

$$
\text{Gini} (F) = 1 - \left[\left(\frac{2}{4}\right)^2 + \left(\frac{2}{4}\right)^2\right] = 0.5
$$

$$
\text{Weighted Average of a2} = \left(\frac{5}{9} \times 0.48\right) + \left(\frac{4}{9} \times 0.5\right) = 0.4889
$$

| Attribute | Gini Index |
| --- | --- |
| **a1** | **0.3444** (smallest, root node) |
| a2 | 0.4889 |

So a1 is the best split attribute for the Gini Index too.

> **Note:**
>
> - Higher information gain produces the better split
> - Smaller the Gini Index produces the better split

Both methods picked the same attribute here. They are two different ways of measuring the same thing: how pure the groups are after the split.

## Seeing entropy and Gini side by side
<!-- bite: aacb4513-a1f3-487a-b3cc-d11f930fd026 -->

Both measures for a two-class node, plotted against the share of class 1. Both are 0 for a pure node and highest at 50/50, which is why they nearly always pick the same split.

![Entropy and Gini impurity against the share of class 1: both are 0 at the ends, entropy peaks at 1 and Gini at 0.5 when the classes are evenly mixed.](../images/entropy-vs-gini.svg)

Next: two more comparisons, one where an attribute has three values, and one where the two measures disagree.

## Worked example 2: a three-way split
<!-- bite: 28ddf8dd-1d06-47f2-bcfb-8cfa895dfeb4 -->

A set has 5 + and 5 −, so its entropy is 1 and its Gini is 0.5. Two attributes are on offer.

**Colour** splits it three ways: red 3 +, 0 −; green 1 +, 3 −; blue 1 +, 2 −. There is just one more weighted term per branch:

| Branch | Weight | Entropy | Gini |
|---|---|---|---|
| red (3, 0) | $\frac{3}{10}$ | 0 | 0 |
| green (1, 3) | $\frac{4}{10}$ | 0.811 | $1 - \frac{1 + 9}{16} = 0.375$ |
| blue (1, 2) | $\frac{3}{10}$ | 0.918 | $1 - \frac{1 + 4}{9} \approx 0.444$ |

$$
IG = 1 - (0.4 \times 0.811 + 0.3 \times 0.918) = 1 - 0.600 = 0.400
$$

$$
\text{Gini Index} = 0.4 \times 0.375 + 0.3 \times 0.444 = 0.150 + 0.133 = 0.283
$$

Next: the second attribute, and the verdict.

## Example 2: comparing with Size
<!-- bite: 5030c03c-c047-40fd-815f-8cdfe5e06538 -->

**Size** splits the same 5 +, 5 − into small 4 +, 1 − and large 1 +, 4 −. Each has entropy 0.722 and Gini $1 - \frac{16 + 1}{25} = 0.32$, so $IG = 1 - 0.722 = 0.278$ and the Gini Index is 0.32.

Colour has the higher gain (0.400 against 0.278) **and** the lower Gini Index (0.283 against 0.32). Both measures pick Colour.

## Seeing example 2
<!-- bite: 512c86e1-df7c-4fd4-983d-dc3b32e2f239 -->

Each child box shows both measures: H for entropy and G for Gini.

![5 plus and 5 minus split two ways. Colour gives 3+0−, 1+3− and 1+2−: gain 0.400, Gini Index 0.283. Size gives 4+1− and 1+4−: gain 0.278, Gini Index 0.32. Both measures pick Colour.](../images/dt5-ex2-three-way.svg)

## Worked example 3: when the two measures disagree
<!-- bite: 7a7204c2-d22e-40f2-b141-04931a0c05e7 -->

They nearly always agree, but not always. A set has 8 + and 2 −: entropy 0.722, Gini $1 - (0.64 + 0.04) = 0.32$.

**Split A** gives 6 +, 0 − and 2 +, 2 −. The pure group adds nothing, and the 50/50 group has entropy 1 and Gini 0.5:

$$
\text{entropy after} = \tfrac{4}{10} \times 1 = 0.400 \qquad \text{Gini Index} = \tfrac{4}{10} \times 0.5 = 0.200
$$

**Split B** gives 8 +, 1 − and 0 +, 1 −. The single − is pure. The big group has entropy 0.503 and Gini $1 - \frac{64 + 1}{81} \approx 0.198$:

$$
\text{entropy after} = \tfrac{9}{10} \times 0.503 = 0.453 \qquad \text{Gini Index} = \tfrac{9}{10} \times 0.198 = 0.178
$$

Next: put the two splits side by side.

## Example 3: the verdict
<!-- bite: 1383ce73-732e-4323-8a47-195858c473a8 -->

| | Split A | Split B | Better |
|---|---|---|---|
| Information gain | $0.722 - 0.400 = 0.322$ | $0.722 - 0.453 = 0.269$ | **A** |
| Gini Index | 0.200 | 0.178 | **B** |

Entropy picks A and Gini picks B. Entropy is harsher on a group with a few odd ones out: it rates 8 +, 1 − at half of its maximum (0.503 of 1), while Gini rates it at about 40% (0.198 of 0.5). So the two measures can rank two close splits differently. The gaps are small, which is why it rarely matters in practice.

## Seeing example 3
<!-- bite: b3add649-b2f2-4e76-b562-cb011e9c22f2 -->

Same data, two splits. The tick shows which measure prefers which split.

![8 plus and 2 minus. Split A gives 6+0− and 2+2−: gain 0.322, Gini Index 0.200. Split B gives 8+1− and 0+1−: gain 0.269, Gini Index 0.178. Entropy picks A, Gini picks B.](../images/dt5-ex3-disagree.svg)

## Check your understanding
<!-- bite: b070d3c2-c83a-46cc-afe4-21cebf03a72d -->

Try each one before you open the answer.

1. <!-- q: mcq id="3e61b7ae" -->
   Before you calculate: in the table, a1 = T has 3 + and 1 −. a2 = T has 2 + and 3 −. Which attribute do you expect to split better?

   - [x] a1
   - [ ] a2

   <details><summary>Answer</summary>

   a1. Its groups are much less mixed (3 to 1 and 1 to 4) than a2's (2 to 3 and 2 to 2). Both methods confirm it.

   </details>

2. <!-- q: gap id="50e08c68" answers="information gain;gini index|gini" -->
   Fill in the gaps. Higher ___ produces the better split, and smaller ___ produces the better split.

   <details><summary>Answer</summary>

   Higher information gain; smaller Gini Index.

   </details>

3. <!-- q: exact id="c6593080" answer="0.32" accept="8/25" tolerance="0.001" -->
   a1 = F has 1 + and 4 −. What is its Gini impurity?

   <details><summary>Answer</summary>

   0.32. G = 1 − [(1/5)² + (4/5)²] = 1 − (0.04 + 0.64) = 0.32.

   </details>

4. <!-- q: open id="d43777a2" -->
   Entropy and the Gini Index picked the same attribute here. Why do the two methods usually agree?

   <details><summary>Answer</summary>

   They are two different ways of measuring the same thing: how pure the groups are after the split. A split that makes purer groups scores well on both.

   </details>

## Check your understanding: worked problems
<!-- bite: 117af2fc-1652-4b39-b78b-c15744ff15ea -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="fcf93682" answer="0.811278124459" sigfigs="2" -->
   a1 = T has 3 + and 1 −. What is its entropy?

   <details><summary>Answer</summary>

   About 0.811. −[(3/4) log₂(3/4) + (1/4) log₂(1/4)] = 0.8113.

   </details>

2. <!-- q: exact id="d38586c9" answer="0.5" accept="1/2" -->
   a2 = F has 2 + and 2 −. What is its Gini impurity?

   <details><summary>Answer</summary>

   0.5. 1 − [(2/4)² + (2/4)²] = 0.5.

   </details>

3. <!-- q: exact id="f093b5e6" answer="1" accept="one" -->
   And what is the entropy of a2 = F (2 + and 2 −)?

   <details><summary>Answer</summary>

   1. A 50/50 split of two classes has the highest possible entropy.

   </details>

4. <!-- q: exact id="b71e4c02" answer="0.344361" sigfigs="2" -->
   A set has 4 + and 4 − (entropy 1). An attribute splits it three ways: 2 +, 0 −; 1 +, 3 − (entropy 0.811); and 1 +, 1 −. What is the information gain?

   <details><summary>Answer</summary>

   About 0.34. After the split: $\frac{2}{8} \times 0 + \frac{4}{8} \times 0.811 + \frac{2}{8} \times 1 = 0.406 + 0.25 = 0.656$. $IG = 1 - 0.656 = 0.344$.

   </details>

5. <!-- q: exact id="d28f6a93" answer="0.3125" accept="5/16" -->
   A set of 4 + and 4 − is split three ways: 2 +, 0 −; 1 +, 3 −; and 1 +, 1 −. What is the split's Gini Index (the weighted average)?

   <details><summary>Answer</summary>

   0.3125. The Gini values are 0, $1 - \frac{1 + 9}{16} = 0.375$ and 0.5. Weighted: $\frac{2}{8} \times 0 + \frac{4}{8} \times 0.375 + \frac{2}{8} \times 0.5 = 0.1875 + 0.125 = 0.3125$.

   </details>

## Flashcards
<!-- bite: 6fd5a118-2543-4a08-9389-0f7acaa46948 -->

1. <!-- card: id="aba748fa" --> What do information gain and the Gini Index both measure?

   <details><summary>Answer</summary>

   How pure the groups are after a split. They are two ways of measuring the same thing.

   </details>

2. <!-- card: id="ea054fea" --> How do you compare entropy and Gini on the same data?

   <details><summary>Answer</summary>

   Work out the information gain and the Gini Index of every attribute. Pick the highest gain and the smallest Gini Index, then see whether they name the same attribute.

   </details>

3. <!-- card: id="026059dc" --> For a two-class node, where are entropy and Gini impurity highest, and what are their maximums?

   <details><summary>Answer</summary>

   Both are highest at a 50/50 mix. Entropy reaches 1; Gini reaches 0.5. Both are 0 for a pure node.

   </details>

4. <!-- card: id="9fa85786" --> Why can entropy and Gini sometimes pick different splits?

   <details><summary>Answer</summary>

   Entropy is harsher on a group with a few odd ones out than Gini is, so on two close splits they can rank them differently. The gap is small, so it rarely matters.

   </details>

## Before moving on
<!-- bite: 661d52cb-1466-4365-a68a-ec27ab9e7a27 -->

Information gain and the Gini Index are two different ways of measuring the same thing: how pure the groups are after the split. Here both picked a1.

**Next:** [[machine-learning/06-classical-ml/16-decision-trees-8|Decision Trees 8]]. A tree grown until every leaf is pure fits the training data too closely. Next: how to stop that, and how many trees together do even better.

## About this lesson
<!-- bite: 549fb2c9-1f94-4838-8341-d515b610292b -->

**Level:** Intermediate. **Covers:** entropy, information gain and the Gini Index calculated on one dataset and compared, plus a three-way split and a case where the two measures disagree. Part 7 of 8 on decision trees. **Source:** SSG 535 (Introduction to Machine Learning) class notes, 2025/2026 first semester. The wording is kept from the notes; the worked examples, headings, links and checks were added. Their numbers are asserted by `scripts/diagrams/ml_more_examples_2.py`.
