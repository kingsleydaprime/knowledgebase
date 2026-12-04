---
id: d9e1f26e-ab36-4302-a7eb-52d6ed7bf5e3
---

# Decision Trees 1: The Tree, Entropy and Information Gain

A decision tree makes a decision by asking questions about the features, one after another.

## Before you start
<!-- bite: f448c51b-02eb-4bf7-a2f4-198f48d40e39 -->

You should know what classification is ([[machine-learning/01-foundations-of-ml/04-types-of-learning-1|What ML Is]]). You need logarithms in base 2: log₂(0.5) = −1, and your calculator does the rest.

After this lesson you will be able to:

- name the parts of a decision tree;
- say what ID3, C4.5 and CART use to choose a split;
- calculate entropy for two or three classes, and information gain for an attribute, including groups of different sizes;
- compare two attributes by their information gain and pick the better split.

## What a decision tree is
<!-- bite: b4f01f74-84a9-4d80-9b09-b7d74478cb9b -->

A decision tree is a non-parametric supervised learning algorithm, which is utilized for both classification and regression tasks. It has a hierarchical tree structure which consists of a root node, branches, internal nodes and leaf nodes. They learn a hierarchy of if/else questions leading to a decision.

KNN makes decisions using distance. A decision tree uses a different idea: it asks questions about the features, one after the other.

Next: the parts of a tree, then how it chooses which question to ask first.

## Parts of a decision tree
<!-- bite: aa548a9d-5174-48b4-97fa-39c57d49c168 -->

The tree branches out into different possibilities based on features in the data:

1. **Root Node**: Starting point representing the whole dataset.
2. **Branches**: Lines connecting nodes showing the flow from one decision to another.
3. **Internal Node**: Points where decisions are made based on data features.
4. **Leaf Node**: Endpoints of the tree where the final decision or prediction is made. It is also known as a terminal node.

Here are the four parts on a small tree:

![A small decision tree labelled with its parts: Outlook at the top is the root node, Humidity below it is an internal node, the answers on the lines are branches, and Yes and No at the bottom are leaf nodes.](../images/tree-parts.svg)

## Types of Decision Trees
<!-- bite: a6a5b6a9-3e9d-4056-af41-bafa115c8ce5 -->

| Type | How it works |
| --- | --- |
| **ID3** (Iterative Dichotomizer 3) | This algorithm leverages entropy and information gain as metrics to evaluate candidate splits. **(This is the one we will be using for now)** |
| **C4.5** | It can use information gain or gain ratio to evaluate split points within the decision trees. |
| **CART** (Classification and Regression Trees) | This algorithm typically utilizes Gini impurity to identify the ideal attributes to split on. |

> **Note:** Gini Impurity measures how often a randomly chosen data point is misclassified. When evaluating Gini Impurity, a lower value is more ideal.

## How to Choose the Best Attribute at Each Node
<!-- bite: 2a4ebcef-0c47-496f-a894-8e45afce9ab4 -->

There are multiple ways to select the best attribute at each node:

- Entropy and Information Gain
- Gini Impurity

When building a decision tree, the big question is: which attribute should we ask about first? Entropy and information gain help us answer this.

In class, this part comes under **information theory**. All its decision tree calculations are in these lessons: the entropy and information gain formulas here, Play Tennis worked by hand in [[machine-learning/06-classical-ml/06-decision-trees-2|Decision Trees 2]] and [[machine-learning/06-classical-ml/07-decision-trees-3|3]], and entropy against Gini in [[machine-learning/06-classical-ml/09-decision-trees-5|Decision Trees 5]].

## Entropy
<!-- bite: 6de61aa5-6eb6-445c-9ab4-fe80b75e7e66 -->

**Entropy** is a concept that stems from information theory which measures the impurity of the sample values. Mathematically represented as:

$$
Entropy(S) = -\sum_{c} P_c \log_2 (P_c)
$$

where:

- **S** – The data set that entropy is calculated
- **C** – represents the classes in set S
- **P\_c** – The proportion of data points that belong to class C to the number of total data in set, S

## What entropy values mean
<!-- bite: ed27cf31-8a6d-4bf5-99bc-b51b7b67358f -->

The entropy formula gives a number. Here is how to read it.

> **Note:** If P\_c = 1 or 0, the entropy = 0. If P\_c = 0.5, the value of entropy is the highest possible entropy you can get for that set.

> **Note:** Entropy values can fall between 0 and 1 (when there are two classes). If all samples in data set, S, belong to one class, then entropy will equal zero (0). To select the best feature to split on and find the optimal decision tree, the attribute with the smallest amount of entropy should be used. This means the smallest entropy left after the split, which is the same as the highest information gain.

## Worked example 1: a pure set and an even set
<!-- bite: 0ae0829e-e175-4ecf-9f09-edc7aa227cc2 -->

Start with the two ends. Each term in the formula is $P_c \log_2 P_c$ for one class.

**5 Yes, 0 No.** $P_{Yes} = 1$ and $P_{No} = 0$. Since $\log_2 1 = 0$, the Yes term is 0. A class with no members adds nothing (we take $0 \log_2 0$ as 0). So

$$
Entropy = -(1 \times 0 + 0) = 0
$$

**4 Yes, 4 No.** Both proportions are $\frac{1}{2}$, and $\log_2 \frac{1}{2} = -1$:

$$
Entropy = -\left(\tfrac{1}{2} \times (-1) + \tfrac{1}{2} \times (-1)\right) = -(-1) = 1
$$

A set of one class has no surprise in it: entropy 0. Half and half is as mixed as two classes get: entropy 1.

## Seeing example 1
<!-- bite: 7184f0e5-5261-4d2f-96cb-23e221865639 -->

Green is Yes and red is No. One colour gives 0; an even split gives 1.

![Two bars: 5 Yes and 0 No, all green, entropy 0; 4 Yes and 4 No, half green and half red, entropy 1.](../images/dt-ex1-pure-even.svg)

## Worked example 2: an uneven set
<!-- bite: daebe9d4-9862-4631-9ec8-8e8c4b67d052 -->

**1 Yes, 4 No.** $P_{Yes} = \frac{1}{5} = 0.2$ and $P_{No} = \frac{4}{5} = 0.8$. From a calculator, $\log_2 0.2 \approx -2.322$ and $\log_2 0.8 \approx -0.322$.

$$
Entropy = -\left(0.2 \times (-2.322) + 0.8 \times (-0.322)\right) = 0.464 + 0.258 = 0.722
$$

The minus sign in front of the formula cancels the negative logs, so entropy is never negative. 0.722 sits between 0 (pure) and 1 (even), which matches how mixed the set is: mostly No, with one Yes.

**Calculator tip:** if your calculator has no $\log_2$ key, use $\log_2 x = \frac{\ln x}{\ln 2}$.

## Seeing example 2
<!-- bite: ef0a8fb4-d035-4ef7-82a0-d82846bd6686 -->

The curve is the entropy for every mix of two classes. Our set, 0.2 Yes, sits at 0.722.

![The two-class entropy curve: 0 when the proportion of Yes is 0 or 1, peaking at 1 when it is 0.5. The point for 1 Yes and 4 No, proportion 0.2, sits at entropy 0.722.](../images/dt-ex2-curve.svg)

## Worked example 3: three classes
<!-- bite: 50a92397-938b-4174-82b2-c3a43a8fe342 -->

**2 Yes, 1 No, 1 Maybe** (4 in all). The proportions are $\frac{1}{2}$, $\frac{1}{4}$ and $\frac{1}{4}$, and $\log_2 \frac{1}{2} = -1$, $\log_2 \frac{1}{4} = -2$:

$$
Entropy = -\left(\tfrac{1}{2}(-1) + \tfrac{1}{4}(-2) + \tfrac{1}{4}(-2)\right) = 0.5 + 0.5 + 0.5 = 1.5
$$

That is more than 1. The rule "entropy is between 0 and 1" only holds for **two** classes. With three classes the top is $\log_2 3 \approx 1.585$, reached when all three are equal. In general the top is $\log_2$ of the number of classes.

## Seeing example 3
<!-- bite: a2635144-053e-4b2f-af7e-32a1e611c8c2 -->

Each class gives one term. Here all three terms happen to be 0.5.

![A bar split into Yes one half, No one quarter and Maybe one quarter. Their terms are 0.5 each, so the entropy is 1.5, more than 1, which three classes allow; the most is log2 of 3, about 1.585.](../images/dt-ex3-three-classes.svg)

Next: with entropy in hand, we can measure how much a split helps.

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

## Worked example 4: comparing two attributes
<!-- bite: ad17d7d5-8489-46f6-afcb-8c28ff6b04fc -->

A set has 4 Yes and 4 No, so its entropy is 1 (example 1). Which attribute is the better first question, Windy or Sunny?

**Windy** splits it into Windy = Yes: 3 Yes, 1 No, and Windy = No: 1 Yes, 3 No. Each group has entropy

$$
-\left(\tfrac{3}{4}\log_2\tfrac{3}{4} + \tfrac{1}{4}\log_2\tfrac{1}{4}\right) = 0.311 + 0.5 = 0.811
$$

Each group holds 4 of the 8, a weight of $\frac{1}{2}$:

$$
IG(S, Windy) = 1 - \left(\tfrac{1}{2} \times 0.811 + \tfrac{1}{2} \times 0.811\right) = 1 - 0.811 = 0.189
$$

**Sunny** splits it into two groups of 2 Yes and 2 No. Both have entropy 1, so

$$
IG(S, Sunny) = 1 - \left(\tfrac{1}{2} \times 1 + \tfrac{1}{2} \times 1\right) = 0
$$

Windy has the higher gain, so it is the better split. Sunny's groups are just as mixed as the whole set: asking about Sunny tells us nothing.

## Seeing example 4
<!-- bite: 19a6834c-2ddf-4584-8c69-910fc00254a7 -->

Left, Windy: each group leans one way, gain 0.189. Right, Sunny: each group is still half and half, gain 0.

![Two splits of 4 Yes and 4 No. Windy gives 3 Yes 1 No and 1 Yes 3 No, entropy 0.811 each, gain 0.189. Sunny gives 2 Yes 2 No twice, entropy 1 each, gain 0. Windy is the better split.](../images/dt-ex4-compare.svg)

## Worked example 5: groups of different sizes
<!-- bite: d4dafe29-7645-4bb9-bce7-9fae11e07a93 -->

A set has 6 Yes and 4 No. Its entropy is

$$
-\left(0.6 \log_2 0.6 + 0.4 \log_2 0.4\right) = 0.442 + 0.529 = 0.971
$$

An attribute splits it into a group of 4 (4 Yes, 0 No) and a group of 6 (2 Yes, 4 No). The first is pure, entropy 0. The second has entropy

$$
-\left(\tfrac{2}{6}\log_2\tfrac{2}{6} + \tfrac{4}{6}\log_2\tfrac{4}{6}\right) = 0.528 + 0.390 = 0.918
$$

Now the weights matter: $\frac{|S_v|}{|S|}$ is $\frac{4}{10}$ for the first group and $\frac{6}{10}$ for the second.

$$
IG = 0.971 - \left(\tfrac{4}{10} \times 0 + \tfrac{6}{10} \times 0.918\right) = 0.971 - 0.551 = 0.420
$$

The common slip is to average the two entropies equally, $\frac{0 + 0.918}{2} = 0.459$, which gives the wrong gain, 0.512. The bigger group must count more.

## Seeing example 5
<!-- bite: 2e566666-5ff5-40ca-8b8d-0dafa230b95b -->

The two groups have different sizes, so each line carries its weight.

![A split of 6 Yes and 4 No (entropy 0.971) into 4 Yes 0 No with weight 4/10 and entropy 0, and 2 Yes 4 No with weight 6/10 and entropy 0.918. The weighted entropy after is 0.551, so the gain is 0.420.](../images/dt-ex5-weighted.svg)

## Check your understanding
<!-- bite: ed352f81-72af-4ed9-bff2-b55c880c3556 -->

Try each one before you open the answer.

1. <!-- q: gap id="46be0cfe" answers="1|one;0|zero" -->
   Fill in the gaps. A set with 4 Yes and 4 No has entropy ___. A set with 8 Yes and 0 No has entropy ___.

   <details><summary>Answer</summary>

   4 Yes and 4 No: P = 0.5 for each class, so entropy is 1, the highest for two classes. 8 Yes and 0 No: the set is pure, so entropy is 0.

   </details>

2. <!-- q: exact id="c64236d5" answer="0.5" accept="1/2" tolerance="0.001" -->
   A set S has entropy 1. An attribute splits it into two halves, each with entropy 0.5. What is the information gain?

   <details><summary>Answer</summary>

   IG = 1 − [(½ × 0.5) + (½ × 0.5)] = 1 − 0.5 = 0.5.

   </details>

3. <!-- q: mcq id="dad93b27" -->
   Which decision tree algorithm uses Gini impurity?

   - [ ] ID3
   - [ ] C4.5
   - [x] CART

   <details><summary>Answer</summary>

   CART (Classification and Regression Trees). ID3 uses entropy and information gain; C4.5 uses information gain or gain ratio.

   </details>

4. <!-- q: mcq id="066f54b7" -->
   Where in a decision tree is the final decision or prediction made?

   - [ ] Root node
   - [ ] Internal node
   - [x] Leaf node

   <details><summary>Answer</summary>

   The leaf node, also called a terminal node. The root node stands for the whole dataset, and internal nodes are where decisions on features are made.

   </details>

5. <!-- q: open id="d7173c82" -->
   At a node, why do we split on the attribute with the highest information gain?

   <details><summary>Answer</summary>

   Information gain is how much the entropy drops after the split. The highest gain leaves the smallest entropy, so the groups after the split are the purest. That attribute does the best job of separating the classes.

   </details>

## Check your understanding: worked problems
<!-- bite: 3d3a7950-baaf-48cd-ab00-70783e4304b2 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="c0ae3f93" answer="0.811278124459" sigfigs="2" -->
   A set has 3 Yes and 1 No. What is its entropy?

   <details><summary>Answer</summary>

   About 0.81. −[(3/4) log₂(3/4) + (1/4) log₂(1/4)] = 0.311 + 0.5 = 0.811.

   </details>

2. <!-- q: exact id="d4ac2789" answer="0.954434002925" sigfigs="2" -->
   A set has 5 Yes and 3 No. What is its entropy?

   <details><summary>Answer</summary>

   About 0.95. −[(5/8) log₂(5/8) + (3/8) log₂(3/8)] ≈ 0.954. Close to 1, because the classes are fairly evenly mixed.

   </details>

3. <!-- q: exact id="9000ca6c" answer="1" accept="one" -->
   A set of 4 Yes and 4 No is split into one group of 4 Yes and one group of 4 No. What is the information gain?

   <details><summary>Answer</summary>

   1. The entropy before is 1, and both groups after are pure (entropy 0), so IG = 1 − 0 = 1, the most possible for two classes.

   </details>

4. <!-- q: exact id="e2b81c5d" answer="1.58496" sigfigs="3" -->
   A set has 3 Yes, 3 No and 3 Maybe. What is its entropy?

   <details><summary>Answer</summary>

   About 1.585. Each proportion is $\frac{1}{3}$, so the entropy is $-3 \times \frac{1}{3}\log_2\frac{1}{3} = \log_2 3 \approx 1.585$, the most possible for three classes.

   </details>

5. <!-- q: exact id="7f40d9a6" answer="0.311278" sigfigs="2" -->
   A set of 4 Yes and 4 No (entropy 1) is split into a group of 2 Yes, 0 No and a group of 2 Yes, 4 No. The second group's entropy is 0.918. What is the information gain?

   <details><summary>Answer</summary>

   About 0.31. The weights are $\frac{2}{8}$ and $\frac{6}{8}$. $IG = 1 - \left(\frac{2}{8} \times 0 + \frac{6}{8} \times 0.918\right) = 1 - 0.689 = 0.311$.

   </details>

## Before moving on
<!-- bite: 6aa6b979-14d5-47c2-a8d4-4cf74d18e5f3 -->

A decision tree is a hierarchy of if/else questions. Entropy measures how mixed a set is, and information gain is how much the entropy drops after a split. The attribute with the highest information gain is the best split.

**Next:** [[machine-learning/06-classical-ml/06-decision-trees-2|Decision Trees 2]]. Now we use these two formulas to build a whole tree by hand, on the Play Tennis data.

## About this lesson
<!-- bite: 6cd8087e-24e4-4803-a0ad-7f63cbafdd97 -->

**Level:** Intermediate. **Covers:** the parts of a decision tree, ID3, C4.5 and CART, entropy and information gain, with five worked examples (pure and even sets, an uneven set, three classes, comparing two attributes, groups of different sizes). Part 1 of 4 on decision trees. **Source:** SSG 535 (Introduction to Machine Learning) class notes, 2025/2026 first semester. The wording is kept from the notes; the worked examples, headings, links and checks were added. Their numbers are asserted by `scripts/diagrams/ml_more_examples.py`.
