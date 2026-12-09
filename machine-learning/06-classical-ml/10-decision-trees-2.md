---
id: 209f18b5-e654-451c-aafb-14d0761be265
---

# Decision Trees 2: Information Gain

Decision Trees 1 measured how mixed a set is. But how does the tree choose which question to ask? That's information gain.

## Before you start
<!-- bite: 3f57ba9b-1088-44c5-9b4d-714011b78581 -->

Read [[machine-learning/06-classical-ml/09-decision-trees-1|Decision Trees 1]] first: you need entropy.

After this lesson you will be able to:

- calculate the information gain of an attribute, including groups of different sizes;
- compare two attributes by their information gain and pick the better split.

## What information gain is
<!-- bite: 400c7f5d-0a61-418d-b4c8-dbb45b3760c3 -->

And now we see "entropy" again. In [[machine-learning/06-classical-ml/09-decision-trees-1|Decision Trees 1]] we explained what it was, but just to remind you: entropy is a number for how mixed a set is. It is 0 when every example has the same class, and 1 when two classes are split half and half.

Decision Trees 1 measured how mixed one set is. A split turns one set into several smaller ones, and if those are purer, the entropy has dropped. That drop is information gain, and it is how ID3 picks each question in the tree.

Next: what a split is, then the definition and the formula, then three worked examples.

## What a split is
<!-- bite: 28cc97e8-bfd4-4d5f-b702-eac636b54f1c -->

Information gain works out the entropy for each group of a split. So what is the split?

First, pick a column (feature) and find the values in it. It could be Yes/No, it could be Red/Green/Blue. Now divide the rows based on those values, and look at the final labels in each group. Something like: when this feature is Red, what are the final labels? It gives you something like: when Color is Red, we have 3 Yes and 1 No; when Color is Blue, we have 2 Yes and 3 No.

That division of the rows by the feature's values is what we call the split. Each piece is a group, and we find the entropy of each group.

> **Note:** Values and classes are different things. Red, Green and Blue are the **values** of the feature Color. Yes and No are the **classes** of the final label.

## Checking a split
<!-- bite: 5d365391-93ef-48ad-89f6-dd00a4d2e446 -->

Each row goes into exactly one group, so the group sizes add up to the whole set. In the Color example, $4 + 5 = 9$ rows, so the set had 9 rows. If the group sizes don't add up to $|S|$, a row has been miscounted.

## Information gain
<!-- bite: 8cdddcd1-6ba3-4c4e-95af-2f97446f0556 -->

**Information Gain** is the difference in entropy before and after a split on a given attribute.

> **Note:** The attribute with the highest information gain will produce the best split as it's doing the best job at classifying the training data according to its target classification.

## The information gain formula
<!-- bite: 0ce30787-aedd-478e-8d67-8a3b1e814fa9 -->

Mathematical representation:

$$
IG(S, a) = Entropy(S) - \sum_{v} \frac{|S_v|}{|S|} Entropy(S_v)
$$

where:

- **a** – specific attribute or class label
- **S** – the data set (all the data before the split)
- **S\_v** – the part of S that has value v for attribute a
- **|S\_v|/|S|** – The proportion of values in S\_v, to the number of values in the data set S

## Seeing what the formula does
<!-- bite: 63353bc6-2355-4e83-9aaf-95b59ebb3613 -->

![What the information gain formula does. Start with the entropy of the whole set S. Split it on attribute a into groups S_v, one for each value v. Work out each group's entropy, weight it by the group's share of the rows, |S_v| / |S|, and add them up. The gain is the entropy before minus that weighted entropy after: how much the split reduced the mix](../images/sweep-dt-ig-schematic.svg)

Entropy before, minus the groups' entropies after, each weighted by its share of the rows. The worked examples below fill in every box with numbers.

## Worked example 1: the gain of Windy
<!-- bite: ad17d7d5-8489-46f6-afcb-8c28ff6b04fc -->

A set S has 4 Yes and 4 No. Windy splits it into $S_1$ (when Windy = Yes, we have 3 Yes, 1 No) and $S_2$ (when Windy = No, we have 1 Yes, 3 No). What is the information gain of Windy?

**The formula:** $IG(S, a) = Entropy(S) - \sum_{v} \frac{|S_v|}{|S|} Entropy(S_v)$

**What we know:** $Entropy(S) = 1$ (Decision Trees 1, example 2), $|S| = 8$, $|S_1| = 4$, $|S_2| = 4$. **What we want:** $IG(S, Windy) = ?$

## Worked example 1: the set S as a table
<!-- bite: 4a6ac792-360b-451d-96b7-0f6080230332 -->

Here are the 8 rows of S. Count the Class column: 4 Yes and 4 No, so $Entropy(S) = 1$.

| Day | Windy | Class |
| --- | ----- | ----- |
| 1   | Yes   | Yes   |
| 2   | No    | No    |
| 3   | Yes   | Yes   |
| 4   | No    | Yes   |
| 5   | Yes   | No    |
| 6   | No    | No    |
| 7   | Yes   | Yes   |
| 8   | No    | No    |

## Worked example 1, step 1: the group Windy = Yes
<!-- bite: 51871b00-23f6-4d63-a7ad-a2c8e55d8fd3 -->

**Step 1: the entropy of each group.** Splitting on Windy pulls out the rows where Windy = Yes. That is $S_1$:

| Day | Windy | Class |
| --- | ----- | ----- |
| 1   | Yes   | Yes   |
| 3   | Yes   | Yes   |
| 5   | Yes   | No    |
| 7   | Yes   | Yes   |

4 rows: 3 Yes and 1 No. So $P_{Yes} = \frac{3}{4}$ and $P_{No} = \frac{1}{4}$.

The formula is $Entropy(S_v) = -\left(P_{Yes} \log_2 P_{Yes} + P_{No} \log_2 P_{No}\right)$. Put in the values:

$$
Entropy(S_1) = -\left(\tfrac{3}{4}(-0.415) + \tfrac{1}{4}(-2)\right) = 0.311 + 0.5 = 0.811
$$

## Seeing the two Windy groups
<!-- bite: e7e1d79e-985d-45d0-95c0-8156a8999f45 -->

![Splitting 8 rows (4 Yes, 4 No), entropy 1 on Windy. Windy = Yes: 3 Yes, 1 No, entropy 0.811, weight 4/8; Windy = No: 1 Yes, 3 No, entropy 0.811, weight 4/8.](../images/sweep-dt-windy-groups.svg)

Step 1 drawn: Windy = Yes holds 3 Yes and 1 No, Windy = No holds 1 Yes and 3 No. Same shares the other way round, so both have entropy 0.811.

## Worked example 1, step 1: the group Windy = No
<!-- bite: 3dedb511-0c4a-423d-8cd9-4d17b36b6f18 -->

The rows left, where Windy = No, make $S_2$:

| Day | Windy | Class |
| --- | ----- | ----- |
| 2   | No    | No    |
| 4   | No    | Yes   |
| 6   | No    | No    |
| 8   | No    | No    |

4 rows: 1 Yes and 3 No. So $P_{Yes} = \frac{1}{4}$ and $P_{No} = \frac{3}{4}$. Put in the values:

$$
Entropy(S_2) = -\left(\tfrac{1}{4}(-2) + \tfrac{3}{4}(-0.415)\right) = 0.5 + 0.311 = 0.811
$$

Same shares as $S_1$, the other way round, so the same entropy.

## Worked example 1, step 2: the gain
<!-- bite: 73a33a77-7209-4330-a0cf-2467d881f9fd -->

**Step 2: the gain.** Here is everything we now know, one row per set:

| Set                   | Rows | Yes | No | Weight $\frac{\vert S_v \vert}{\vert S \vert}$ | Entropy |
| --------------------- | ---- | --- | -- | ------------------------------------------------ | ------- |
| $S$ (before)          | 8    | 4   | 4  | –                                                | 1       |
| $S_1$ (Windy = Yes)   | 4    | 3   | 1  | $\frac{4}{8}$                                    | 0.811   |
| $S_2$ (Windy = No)    | 4    | 1   | 3  | $\frac{4}{8}$                                    | 0.811   |

With two groups, the sum has two terms:

$$
IG(S, Windy) = Entropy(S) - \left(\tfrac{|S_1|}{|S|} Entropy(S_1) + \tfrac{|S_2|}{|S|} Entropy(S_2)\right)
$$

Put in the values: $IG(S, Windy) = 1 - \left(\frac{4}{8} \times 0.811 + \frac{4}{8} \times 0.811\right) = 1 - 0.811 = \mathbf{0.189}$

## Seeing the gain of Windy
<!-- bite: fd96d13f-22e3-42fc-83a0-3a73cbb991d1 -->

![Splitting 8 rows (4 Yes, 4 No), entropy 1 on Windy. Windy = Yes: 3 Yes, 1 No, entropy 0.811, weight 4/8; Windy = No: 1 Yes, 3 No, entropy 0.811, weight 4/8. Weighted entropy after the split is 0.811, so the information gain is 1 - 0.811 = 0.189](../images/sweep-dt-windy-gain.svg)

The whole example: entropy 1 before, $\tfrac48 \times 0.811 + \tfrac48 \times 0.811 = 0.811$ after, so the gain is $1 - 0.811 = 0.189$.

## Worked example 2: the gain of Sunny
<!-- bite: cbfb5fe9-c821-4087-adb0-6233c17b351b -->

The same set S, 4 Yes and 4 No. Sunny splits it into $S_1$ (when Sunny = Yes, we have 2 Yes, 2 No) and $S_2$ (when Sunny = No, we have 2 Yes, 2 No). What is the information gain of Sunny?

**The formula:** $IG(S, a) = Entropy(S) - \sum_{v} \frac{|S_v|}{|S|} Entropy(S_v)$

**What we know:** $Entropy(S) = 1$, $|S| = 8$, $|S_1| = 4$, $|S_2| = 4$. **What we want:** $IG(S, Sunny) = ?$

## Worked example 2: the set S as a table
<!-- bite: b634dd86-2502-42c3-a29d-089ae51430e8 -->

The same 8 days and the same Class column as example 1, now with a Sunny column. Still 4 Yes and 4 No, so $Entropy(S) = 1$.

| Day | Sunny | Class |
| --- | ----- | ----- |
| 1   | Yes   | Yes   |
| 2   | Yes   | No    |
| 3   | No    | Yes   |
| 4   | Yes   | Yes   |
| 5   | No    | No    |
| 6   | Yes   | No    |
| 7   | No    | Yes   |
| 8   | No    | No    |

## Worked example 2, step 1: the group Sunny = Yes
<!-- bite: 5fe946d0-9d3a-418c-81c9-72d71c1d4f15 -->

**Step 1: the entropy of each group.** The rows where Sunny = Yes make $S_1$:

| Day | Sunny | Class |
| --- | ----- | ----- |
| 1   | Yes   | Yes   |
| 2   | Yes   | No    |
| 4   | Yes   | Yes   |
| 6   | Yes   | No    |

4 rows: 2 Yes and 2 No. So $P_{Yes} = \frac{1}{2}$ and $P_{No} = \frac{1}{2}$.

The formula is $Entropy(S_v) = -\left(P_{Yes} \log_2 P_{Yes} + P_{No} \log_2 P_{No}\right)$. Put in the values, with $\log_2 \frac{1}{2} = -1$:

$$
Entropy(S_1) = -\left(\tfrac{1}{2}(-1) + \tfrac{1}{2}(-1)\right) = 1
$$

## Seeing the two Sunny groups
<!-- bite: 87f58ec4-8dbe-44fe-8d6e-adaae117c14e -->

![Splitting 8 rows (4 Yes, 4 No), entropy 1 on Sunny. Sunny = Yes: 2 Yes, 2 No, entropy 1, weight 4/8; Sunny = No: 2 Yes, 2 No, entropy 1, weight 4/8.](../images/sweep-dt-sunny-groups.svg)

Both Sunny groups are 2 Yes and 2 No: as mixed as the set before. Each has entropy 1.

## Worked example 2, step 1: the group Sunny = No
<!-- bite: 0b8c753d-fd70-4041-90f5-12a1beba7196 -->

The rows left, where Sunny = No, make $S_2$:

| Day | Sunny | Class |
| --- | ----- | ----- |
| 3   | No    | Yes   |
| 5   | No    | No    |
| 7   | No    | Yes   |
| 8   | No    | No    |

4 rows: 2 Yes and 2 No, half and half again. Put in the values:

$$
Entropy(S_2) = -\left(\tfrac{1}{2}(-1) + \tfrac{1}{2}(-1)\right) = 1
$$

## Worked example 2, step 2: the gain
<!-- bite: f683586b-dfd1-41e4-8f2c-65ebda8158b7 -->

**Step 2: the gain.** Here is everything we now know, one row per set:

| Set                   | Rows | Yes | No | Weight $\frac{\vert S_v \vert}{\vert S \vert}$ | Entropy |
| --------------------- | ---- | --- | -- | ------------------------------------------------ | ------- |
| $S$ (before)          | 8    | 4   | 4  | –                                                | 1       |
| $S_1$ (Sunny = Yes)   | 4    | 2   | 2  | $\frac{4}{8}$                                    | 1       |
| $S_2$ (Sunny = No)    | 4    | 2   | 2  | $\frac{4}{8}$                                    | 1       |

The formula with two groups:

$$
IG(S, Sunny) = Entropy(S) - \left(\tfrac{|S_1|}{|S|} Entropy(S_1) + \tfrac{|S_2|}{|S|} Entropy(S_2)\right)
$$

Put in the values: $IG(S, Sunny) = 1 - \left(\frac{4}{8} \times 1 + \frac{4}{8} \times 1\right) = 1 - 1 = \mathbf{0}$

Windy (0.189) beats Sunny (0), so Windy is the better first question.

## Seeing examples 1 and 2
<!-- bite: 19a6834c-2ddf-4584-8c69-910fc00254a7 -->

Left, Windy: each group leans one way, gain 0.189. Right, Sunny: each group is still half and half, gain 0. Sunny's groups are just as mixed as the whole set, so asking about Sunny tells us nothing.

![Two splits of 4 Yes and 4 No. Windy gives 3 Yes 1 No and 1 Yes 3 No, entropy 0.811 each, gain 0.189. Sunny gives 2 Yes 2 No twice, entropy 1 each, gain 0. Windy is the better split.](../images/dt-ex4-compare.svg)

## Worked example 3: groups of different sizes
<!-- bite: d4dafe29-7645-4bb9-bce7-9fae11e07a93 -->

A set S has 6 Yes and 4 No. Humid splits it into $S_1$ (when Humid = No, we have 4 Yes, 0 No) and $S_2$ (when Humid = Yes, we have 2 Yes, 4 No). What is the information gain of Humid?

**The formula:** $IG(S, a) = Entropy(S) - \sum_{v} \frac{|S_v|}{|S|} Entropy(S_v)$

**What we know:** $|S| = 10$, $|S_1| = 4$, $|S_2| = 6$. **What we want:** $IG(S, Humid) = ?$

## Worked example 3: the set S as a table
<!-- bite: 0bd384b6-3787-4b81-aa82-6dbdc690e13d -->

Here are the 10 rows of S. Count the Class column: 6 Yes and 4 No.

| Day | Humid | Class |
| --- | ----- | ----- |
| 1   | No    | Yes   |
| 2   | Yes   | No    |
| 3   | Yes   | Yes   |
| 4   | No    | Yes   |
| 5   | Yes   | No    |
| 6   | Yes   | No    |
| 7   | No    | Yes   |
| 8   | Yes   | Yes   |
| 9   | Yes   | No    |
| 10  | No    | Yes   |

## Worked example 3, step 1: the entropy before
<!-- bite: 4c144ca8-be93-4d3e-ba5a-8c502a1cf292 -->

**Step 1: the entropy before.** From the table, $P_{Yes} = \frac{6}{10} = 0.6$ and $P_{No} = \frac{4}{10} = 0.4$.

The formula is $Entropy(S) = -\left(P_{Yes} \log_2 P_{Yes} + P_{No} \log_2 P_{No}\right)$. Put in the values:

$$
Entropy(S) = -\left(0.6(-0.737) + 0.4(-1.322)\right) = 0.442 + 0.529 = 0.971
$$

## Seeing the set before the split
<!-- bite: aa5c4517-abfa-436e-955d-b9c9c22206c1 -->

![The whole set: 10 rows (6 Yes, 4 No), entropy 0.971. 6 of 10 Yes: mixed, but not half and half](../images/sweep-dt-humid-before.svg)

6 Yes and 4 No: mixed, but not half and half, so the entropy is 0.971, a little under 1.

## Worked example 3, step 2: the group Humid = No
<!-- bite: 581bdfee-ecb6-4ae0-8010-444549469b98 -->

**Step 2: the entropy of each group.** The rows where Humid = No make $S_1$:

| Day | Humid | Class |
| --- | ----- | ----- |
| 1   | No    | Yes   |
| 4   | No    | Yes   |
| 7   | No    | Yes   |
| 10  | No    | Yes   |

4 rows: 4 Yes and 0 No. So $P_{Yes} = 1$ and $P_{No} = 0$. The group is pure. Put in the values ($\log_2 1 = 0$, and we take $0 \log_2 0$ as 0):

$$
Entropy(S_1) = -\left(1 \times 0 + 0\right) = 0
$$

## Worked example 3, step 2: the group Humid = Yes
<!-- bite: 68904887-97e5-4353-a2c3-aea2f4c7bd2f -->

The rows left, where Humid = Yes, make $S_2$:

| Day | Humid | Class |
| --- | ----- | ----- |
| 2   | Yes   | No    |
| 3   | Yes   | Yes   |
| 5   | Yes   | No    |
| 6   | Yes   | No    |
| 8   | Yes   | Yes   |
| 9   | Yes   | No    |

6 rows: 2 Yes and 4 No. So $P_{Yes} = \frac{2}{6} = \frac{1}{3}$ and $P_{No} = \frac{4}{6} = \frac{2}{3}$. Put in the values:

$$
Entropy(S_2) = -\left(\tfrac{1}{3}(-1.585) + \tfrac{2}{3}(-0.585)\right) = 0.528 + 0.390 = 0.918
$$

## Seeing the gain of Humid
<!-- bite: 49eec93f-6033-46f6-9136-ee5efb262043 -->

![Splitting 10 rows (6 Yes, 4 No), entropy 0.971 on Humid. Humid = No: 4 Yes, entropy 0, weight 4/10; Humid = Yes: 2 Yes, 4 No, entropy 0.918, weight 6/10. Weighted entropy after the split is 0.551, so the information gain is 0.971 - 0.551 = 0.42](../images/sweep-dt-humid-gain.svg)

Groups of different sizes: Humid = No is 4 rows, all Yes (entropy 0); Humid = Yes is 6 rows, 2 Yes and 4 No (entropy 0.918). Weighted, $\tfrac{6}{10} \times 0.918 = 0.551$, so the gain is $0.971 - 0.551 = 0.420$.

## Worked example 3, step 3: the gain
<!-- bite: bb2a703b-c9e9-479a-8f63-e749e7ecf5c6 -->

**Step 3: the gain.** Here is everything we now know, one row per set:

| Set                   | Rows | Yes | No | Weight $\frac{\vert S_v \vert}{\vert S \vert}$ | Entropy |
| --------------------- | ---- | --- | -- | ------------------------------------------------ | ------- |
| $S$ (before)          | 10   | 6   | 4  | –                                                | 0.971   |
| $S_1$ (Humid = No)    | 4    | 4   | 0  | $\frac{4}{10}$                                   | 0       |
| $S_2$ (Humid = Yes)   | 6    | 2   | 4  | $\frac{6}{10}$                                   | 0.918   |

The formula with two groups:

$$
IG(S, Humid) = Entropy(S) - \left(\tfrac{|S_1|}{|S|} Entropy(S_1) + \tfrac{|S_2|}{|S|} Entropy(S_2)\right)
$$

Now the weights matter: $\frac{|S_1|}{|S|} = \frac{4}{10}$ and $\frac{|S_2|}{|S|} = \frac{6}{10}$. Put in the values:

$$
IG(S, Humid) = 0.971 - \left(\tfrac{4}{10} \times 0 + \tfrac{6}{10} \times 0.918\right) = 0.971 - 0.551 = \mathbf{0.420}
$$

## Worked example 3: the common slip
<!-- bite: 1a4643a1-9922-42d4-a264-909adde01bbb -->

The common slip is to average the two entropies equally, $\frac{0 + 0.918}{2} = 0.459$, which gives the wrong gain, 0.512. The bigger group must count more.

## Seeing example 3
<!-- bite: 2e566666-5ff5-40ca-8b8d-0dafa230b95b -->

The two groups have different sizes, so each line carries its weight.

![A split of 6 Yes and 4 No (entropy 0.971) into 4 Yes 0 No with weight 4/10 and entropy 0, and 2 Yes 4 No with weight 6/10 and entropy 0.918. The weighted entropy after is 0.551, so the gain is 0.420.](../images/dt-ex5-weighted.svg)

## Check your understanding
<!-- bite: 28965764-836c-48d4-85bf-0de3b959e3c7 -->

Try each one before you open the answer.

1. <!-- q: exact id="c64236d5" answer="0.5" accept="1/2" tolerance="0.001" -->
   A set S has entropy 1. An attribute splits it into two halves, each with entropy 0.5. What is the information gain?

   <details><summary>Answer</summary>

   0.5.

   - **The formula:** $IG(S, a) = Entropy(S) - \left(\frac{|S_1|}{|S|} Entropy(S_1) + \frac{|S_2|}{|S|} Entropy(S_2)\right)$
   - **What we know:** $Entropy(S) = 1$, each half has weight $\frac{1}{2}$ and entropy 0.5. **What we want:** $IG = ?$
   - **Put in the values:** $IG = 1 - \left(\frac{1}{2} \times 0.5 + \frac{1}{2} \times 0.5\right) = 1 - 0.5 = 0.5$

   </details>

2. <!-- q: open id="d7173c82" -->
   At a node, why do we split on the attribute with the highest information gain?

   <details><summary>Answer</summary>

   Information gain is how much the entropy drops after the split. The highest gain leaves the smallest entropy, so the groups after the split are the purest. That attribute does the best job of separating the classes.

   </details>

3. <!-- q: mcq id="4bb4ce52" -->
   An attribute's information gain is 0. What does that tell you?

   - [x] The groups after the split are just as mixed as the set before it
   - [ ] The split separates the classes perfectly
   - [ ] The attribute has only one value

   <details><summary>Answer</summary>

   The groups are as mixed as before, so asking about this attribute tells us nothing. A perfect split would have the biggest possible gain.

   </details>

## Check your understanding: worked problems
<!-- bite: 5470ce0b-0bc8-49c6-a854-a373bb75d748 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="9000ca6c" answer="1" accept="one" -->
   A set of 4 Yes and 4 No is split into one group of 4 Yes and one group of 4 No. What is the information gain?

   <details><summary>Answer</summary>

   1, the most possible for two classes.

   - **The formula:** $IG(S, a) = Entropy(S) - \left(\frac{|S_1|}{|S|} Entropy(S_1) + \frac{|S_2|}{|S|} Entropy(S_2)\right)$
   - **What we know:** $Entropy(S) = 1$ (4 Yes, 4 No), $|S| = 8$, $|S_1| = |S_2| = 4$, and both groups are pure, so $Entropy(S_1) = Entropy(S_2) = 0$. **What we want:** $IG = ?$
   - **Put in the values:** $IG = 1 - \left(\frac{4}{8} \times 0 + \frac{4}{8} \times 0\right) = 1 - 0 = 1$

   </details>

2. <!-- q: exact id="7f40d9a6" answer="0.311278" sigfigs="2" -->
   A set of 4 Yes and 4 No (entropy 1) is split into a group of 2 Yes, 0 No and a group of 2 Yes, 4 No. The second group's entropy is 0.918. What is the information gain?

   <details><summary>Answer</summary>

   About 0.31.

   - **The formula:** $IG(S, a) = Entropy(S) - \left(\frac{|S_1|}{|S|} Entropy(S_1) + \frac{|S_2|}{|S|} Entropy(S_2)\right)$
   - **What we know:** $Entropy(S) = 1$, $|S| = 8$, $|S_1| = 2$ with $Entropy(S_1) = 0$ (pure), $|S_2| = 6$ with $Entropy(S_2) = 0.918$. **What we want:** $IG = ?$
   - **Put in the values:** $IG = 1 - \left(\frac{2}{8} \times 0 + \frac{6}{8} \times 0.918\right) = 1 - 0.689 = 0.311$

   </details>

## Flashcards
<!-- bite: a1d2fd8e-da49-47c1-8c0c-88c4dd19ce40 -->

1. <!-- card: id="d0450554" --> What is information gain?

   <details><summary>Answer</summary>

   The drop in entropy when a set is split on an attribute: the entropy before the split minus the weighted entropy after it.

   </details>

2. <!-- card: id="6dad5c89" --> State the information gain formula.

   <details><summary>Answer</summary>

   $IG(S, a) = Entropy(S) - \sum_{v} \frac{|S_v|}{|S|} Entropy(S_v)$

   </details>

3. <!-- card: id="5004a7ac" --> In the information gain formula, what does $\frac{|S_v|}{|S|}$ do?

   <details><summary>Answer</summary>

   It is the share of the rows that go into group $v$. It weights each group's entropy by the group's size, so a big group counts more than a small one.

   </details>

4. <!-- card: id="28766522" --> Why does the highest information gain mean the smallest entropy after the split?

   <details><summary>Answer</summary>

   At one node, the entropy before the split is the same for every attribute. So the smaller the weighted entropy after the split, the bigger the gain.

   </details>

5. <!-- card: id="4b68e356" --> Which attribute does ID3 split on at a node?

   <details><summary>Answer</summary>

   The one with the highest information gain, because it does the best job of separating the classes.

   </details>

## Before moving on
<!-- bite: 21133e05-5617-4e57-ad0a-2b6ef74f783d -->

Information gain is the entropy before a split minus the weighted entropy after it, each group weighted by its share of the rows. The attribute with the highest gain is the best split.

**Next:** [[machine-learning/06-classical-ml/11-decision-trees-3|Decision Trees 3]]. Now we use entropy and information gain to build a whole tree by hand, on the Play Tennis data.

## About this lesson
<!-- bite: 29d48bed-70e2-49a7-a7c8-8c2ddd4f2f10 -->

**Level:** Intermediate. **Covers:** information gain and its formula, with three worked examples (the gain of Windy, the gain of Sunny, groups of different sizes). Part 2 of 8 on decision trees. **Source:** SSG 535 (Introduction to Machine Learning) class notes, 2025/2026 first semester. The wording is kept from the notes; the worked examples, headings, links and checks were added. Their numbers are asserted by `scripts/diagrams/ml_more_examples.py`. Split from the longer lesson on 2026-12-04, so each part fits one sitting.
