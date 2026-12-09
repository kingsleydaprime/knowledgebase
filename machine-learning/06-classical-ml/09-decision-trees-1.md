---
id: d9e1f26e-ab36-4302-a7eb-52d6ed7bf5e3
---

# Decision Trees 1: The Tree and Entropy

KNN decides by distance. But what if a model decided by asking questions, one after another? That's a decision tree.

## Before you start
<!-- bite: f448c51b-02eb-4bf7-a2f4-198f48d40e39 -->

You should know what classification is ([[machine-learning/01-foundations-of-ml/04-types-of-learning-1|What ML Is]]). You need logarithms in base 2: $\log_2(0.5) = -1$, and your calculator does the rest.

After this lesson you will be able to:

- name the parts of a decision tree;
- say what ID3, C4.5 and CART use to choose a split;
- calculate entropy for two or three classes.

## What a decision tree is
<!-- bite: b4f01f74-84a9-4d80-9b09-b7d74478cb9b -->

A decision tree is a non-parametric supervised learning algorithm, which is utilized for both classification and regression tasks. It has a hierarchical tree structure which consists of a root node, branches, internal nodes and leaf nodes. They learn a hierarchy of if/else questions leading to a decision.

KNN makes decisions using distance. A decision tree uses a different idea: it asks questions about the features, one after the other.

Next: two words from earlier lessons, then the parts of a tree, then how it chooses which question to ask first.

## Two words from earlier lessons
<!-- bite: c0fd102c-df97-469d-bf31-1eebc83739eb -->

That definition used two words you've met before.

And now we see "supervised" again. In [[machine-learning/01-foundations-of-ml/04-types-of-learning-1|Types of Learning 1]] we explained what it was, but just to remind you: supervised means the model learns from examples where the right answer is already written down, either a class (classification) or a number (regression).

"Non-parametric" came up first in [[machine-learning/06-classical-ml/04-k-nearest-neighbours-3|K-Nearest Neighbours 3]]. Just to remind you: it means the model doesn't fix its shape before it sees the data. A tree grows as many questions as the data needs, instead of always having the same shape.

## Parts of a decision tree
<!-- bite: aa548a9d-5174-48b4-97fa-39c57d49c168 -->

A tree has parts, and their names come up in every lesson after this one. But what are they?

The tree branches out into different possibilities based on features in the data:

1. **Root Node**: Starting point representing the whole dataset.
2. **Branches**: Lines connecting nodes showing the flow from one decision to another.
3. **Internal Node**: Points where decisions are made based on data features.
4. **Leaf Node**: Endpoints of the tree where the final decision or prediction is made. It is also known as a terminal node.

Here are the four parts on a small tree:

![A small decision tree labelled with its parts: Outlook at the top is the root node, Humidity below it is an internal node, the answers on the lines are branches, and Yes and No at the bottom are leaf nodes.](../images/tree-parts.svg)

## Types of Decision Trees
<!-- bite: a6a5b6a9-3e9d-4056-af41-bafa115c8ce5 -->

You'll also hear three names thrown around: ID3, C4.5 and CART. But what are they? They are three ways of building a tree, and the difference is how each one chooses its questions.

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

In class, this part comes under **information theory**. All its decision tree calculations are in these lessons: the entropy and information gain formulas here, Play Tennis worked by hand in [[machine-learning/06-classical-ml/11-decision-trees-3|Decision Trees 3]] and [[machine-learning/06-classical-ml/12-decision-trees-4|4]], and entropy against Gini in [[machine-learning/06-classical-ml/15-decision-trees-7|Decision Trees 7]].

## Entropy
<!-- bite: 6de61aa5-6eb6-445c-9ab4-fe80b75e7e66 -->

So the first tool is entropy. But what is entropy?

**Entropy** is a concept that stems from information theory which measures the impurity of the sample values. Mathematically represented as:

$$
Entropy(S) = -\sum_{c} P_c \log_2 (P_c)
$$

where:

- **S** – The data set that entropy is calculated
- **C** – represents the classes in set S
- **P\_c** – The proportion of data points that belong to class C to the number of total data in set, S

## Seeing entropy
<!-- bite: 799077b0-657d-459e-81a0-9ae09481dda3 -->

![Entropy of a two-class set against the share of Yes. It is 0 when every row is the same class, rises to its highest, 1, when the classes are half and half, and is 0.811 for a 3 to 1 split. The curve is the same either side: 1 Yes to 3 No is as mixed as 3 Yes to 1 No](../images/sweep-dt-entropy-curve.svg)

Entropy of a two-class set against the share of Yes. It is 0 for a pure set, rises to 1 when the classes are half and half, and is 0.811 for a 3 to 1 split.

## What entropy values mean
<!-- bite: ed27cf31-8a6d-4bf5-99bc-b51b7b67358f -->

The entropy formula gives a number. Here is how to read it.

> **Note:** If P\_c = 1 or 0, the entropy = 0. If P\_c = 0.5, the value of entropy is the highest possible entropy you can get for that set.

> **Note:** Entropy values can fall between 0 and 1 (when there are two classes). If all samples in data set, S, belong to one class, then entropy will equal zero (0). To select the best feature to split on and find the optimal decision tree, the attribute with the smallest amount of entropy should be used. This means the smallest entropy left after the split, which is the same as the highest information gain.

## Worked example 1: a pure set
<!-- bite: 0ae0829e-e175-4ecf-9f09-edc7aa227cc2 -->

A set has 5 Yes and 0 No. What is its entropy?

**The formula:** $Entropy(S) = -\sum_{c} P_c \log_2 P_c$

**What we know:** 5 Yes, 0 No, 5 rows in all. **What we want:** $Entropy(S) = ?$

**Step 1: the proportions.** The formula is $P_c = \frac{n_c}{n}$, where $n_c$ is the number of rows in class $c$ and $n$ is the number of rows in the set. Put in the values: $P_{Yes} = \frac{5}{5} = 1$ and $P_{No} = \frac{0}{5} = 0$.

**Step 2: the entropy.** With two classes, the sum has two terms:

$$
Entropy(S) = -\left(P_{Yes} \log_2 P_{Yes} + P_{No} \log_2 P_{No}\right)
$$

Put in the values. $\log_2 1 = 0$, and a class with no members adds nothing (we take $0 \log_2 0$ as 0):

$$
Entropy(S) = -\left(1 \times 0 + 0\right) = \mathbf{0}
$$

## Seeing a pure set
<!-- bite: 77d3c972-a109-41be-bb31-648f14e7bd73 -->

![The whole set: 5 rows (5 Yes), entropy 0. only one class: nothing left to sort, so entropy is 0](../images/sweep-dt-pure-set.svg)

All 5 rows are Yes, so there is nothing left to sort: the entropy is 0.

## Worked example 2: an even set
<!-- bite: 3dda6bfd-37ba-4d43-84d3-6bc15f1b6431 -->

A set has 4 Yes and 4 No. What is its entropy?

**The formula:** $Entropy(S) = -\sum_{c} P_c \log_2 P_c$

**What we know:** 4 Yes, 4 No, 8 rows in all. **What we want:** $Entropy(S) = ?$

**Step 1: the proportions.** The formula is $P_c = \frac{n_c}{n}$. Put in the values: $P_{Yes} = \frac{4}{8} = \frac{1}{2}$ and $P_{No} = \frac{4}{8} = \frac{1}{2}$.

**Step 2: the entropy.** The formula for two classes:

$$
Entropy(S) = -\left(P_{Yes} \log_2 P_{Yes} + P_{No} \log_2 P_{No}\right)
$$

Put in the values. $\log_2 \frac{1}{2} = -1$, because $2^{-1} = \frac{1}{2}$:

$$
Entropy(S) = -\left(\tfrac{1}{2} \times (-1) + \tfrac{1}{2} \times (-1)\right) = -(-1) = \mathbf{1}
$$

## Seeing examples 1 and 2
<!-- bite: 7184f0e5-5261-4d2f-96cb-23e221865639 -->

A set of one class has no surprise in it: entropy 0. Half and half is as mixed as two classes get: entropy 1. Green is Yes and red is No.

![Two bars: 5 Yes and 0 No, all green, entropy 0; 4 Yes and 4 No, half green and half red, entropy 1.](../images/dt-ex1-pure-even.svg)

## Logs in base 2 on a calculator
<!-- bite: 39e7415a-b6fd-434d-8b5e-dbddf455b23c -->

The next example needs $\log_2 0.2$ and $\log_2 0.8$. If your calculator has no $\log_2$ key, use this formula:

$$
\log_2 x = \frac{\ln x}{\ln 2}
$$

**What we know:** $x = 0.2$, $\ln 0.2 = -1.609$ and $\ln 2 = 0.693$. **What we want:** $\log_2 0.2 = ?$

Put in the values: $\log_2 0.2 = \frac{-1.609}{0.693} = -2.322$.

The same way, with $\ln 0.8 = -0.223$: $\log_2 0.8 = \frac{-0.223}{0.693} = -0.322$.

## Worked example 3: an uneven set
<!-- bite: daebe9d4-9862-4631-9ec8-8e8c4b67d052 -->

A set has 1 Yes and 4 No. What is its entropy?

**The formula:** $Entropy(S) = -\sum_{c} P_c \log_2 P_c$

**What we know:** 1 Yes, 4 No, 5 rows in all. **What we want:** $Entropy(S) = ?$

**Step 1: the proportions.** The formula is $P_c = \frac{n_c}{n}$. Put in the values: $P_{Yes} = \frac{1}{5} = 0.2$ and $P_{No} = \frac{4}{5} = 0.8$.

**Step 2: the entropy.** The formula for two classes:

$$
Entropy(S) = -\left(P_{Yes} \log_2 P_{Yes} + P_{No} \log_2 P_{No}\right)
$$

Put in the values, with the logs from the last section:

$$
Entropy(S) = -\left(0.2 \times (-2.322) + 0.8 \times (-0.322)\right) = 0.464 + 0.258 = \mathbf{0.722}
$$

## Seeing example 3
<!-- bite: ef0a8fb4-d035-4ef7-82a0-d82846bd6686 -->

The curve is the entropy for every mix of two classes. Our set, 0.2 Yes, sits at 0.722: between 0 (pure) and 1 (even), because it is mostly No with one Yes. The minus sign in front of the formula cancels the negative logs, so entropy is never negative.

![The two-class entropy curve: 0 when the proportion of Yes is 0 or 1, peaking at 1 when it is 0.5. The point for 1 Yes and 4 No, proportion 0.2, sits at entropy 0.722.](../images/dt-ex2-curve.svg)

## Worked example 4: three classes
<!-- bite: 50a92397-938b-4174-82b2-c3a43a8fe342 -->

A set has 2 Yes, 1 No and 1 Maybe. What is its entropy?

**The formula:** $Entropy(S) = -\sum_{c} P_c \log_2 P_c$

**What we know:** 2 Yes, 1 No, 1 Maybe, 4 rows in all. **What we want:** $Entropy(S) = ?$

**Step 1: the proportions.** The formula is $P_c = \frac{n_c}{n}$. Put in the values: $P_{Yes} = \frac{2}{4} = \frac{1}{2}$, $P_{No} = \frac{1}{4}$ and $P_{Maybe} = \frac{1}{4}$.

**Step 2: the entropy.** With three classes, the sum has three terms:

$$
Entropy(S) = -\left(P_{Yes} \log_2 P_{Yes} + P_{No} \log_2 P_{No} + P_{Maybe} \log_2 P_{Maybe}\right)
$$

Put in the values. $\log_2 \frac{1}{2} = -1$ and $\log_2 \frac{1}{4} = -2$, because $2^{-2} = \frac{1}{4}$:

$$
Entropy(S) = -\left(\tfrac{1}{2}(-1) + \tfrac{1}{4}(-2) + \tfrac{1}{4}(-2)\right) = 0.5 + 0.5 + 0.5 = \mathbf{1.5}
$$

## Seeing example 4
<!-- bite: a2635144-053e-4b2f-af7e-32a1e611c8c2 -->

1.5 is more than 1. The rule "entropy is between 0 and 1" only holds for **two** classes. With three classes the top is $\log_2 3 \approx 1.585$, reached when all three are equal. In general the top is $\log_2$ of the number of classes.

![A bar split into Yes one half, No one quarter and Maybe one quarter. Their terms are 0.5 each, so the entropy is 1.5, more than 1, which three classes allow; the most is log2 of 3, about 1.585.](../images/dt-ex3-three-classes.svg)

## Check your understanding
<!-- bite: ed352f81-72af-4ed9-bff2-b55c880c3556 -->

Try each one before you open the answer.

1. <!-- q: gap id="46be0cfe" answers="1|one;0|zero" -->
   Fill in the gaps. A set with 4 Yes and 4 No has entropy ___. A set with 8 Yes and 0 No has entropy ___.

   <details><summary>Answer</summary>

   4 Yes and 4 No: P = 0.5 for each class, so entropy is 1, the highest for two classes. 8 Yes and 0 No: the set is pure, so entropy is 0.

   </details>

2. <!-- q: mcq id="dad93b27" -->
   Which decision tree algorithm uses Gini impurity?

   - [ ] ID3
   - [ ] C4.5
   - [x] CART

   <details><summary>Answer</summary>

   CART (Classification and Regression Trees). ID3 uses entropy and information gain; C4.5 uses information gain or gain ratio.

   </details>

3. <!-- q: mcq id="066f54b7" -->
   Where in a decision tree is the final decision or prediction made?

   - [ ] Root node
   - [ ] Internal node
   - [x] Leaf node

   <details><summary>Answer</summary>

   The leaf node, also called a terminal node. The root node stands for the whole dataset, and internal nodes are where decisions on features are made.

   </details>

## Check your understanding: worked problems
<!-- bite: 3d3a7950-baaf-48cd-ab00-70783e4304b2 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="c0ae3f93" answer="0.811278124459" sigfigs="2" -->
   A set has 3 Yes and 1 No. What is its entropy?

   <details><summary>Answer</summary>

   About 0.81.

   - **The formula:** $Entropy(S) = -\left(P_{Yes} \log_2 P_{Yes} + P_{No} \log_2 P_{No}\right)$, with $P_c = \frac{n_c}{n}$.
   - **What we know:** 3 Yes, 1 No, 4 rows. **What we want:** $Entropy(S) = ?$
   - **Proportions:** $P_{Yes} = \frac{3}{4}$, $P_{No} = \frac{1}{4}$.
   - **Put in the values:** $Entropy(S) = -\left(\frac{3}{4} \log_2 \frac{3}{4} + \frac{1}{4} \log_2 \frac{1}{4}\right) = -\left(\frac{3}{4}(-0.415) + \frac{1}{4}(-2)\right) = 0.311 + 0.5 = 0.811$

   </details>

2. <!-- q: exact id="d4ac2789" answer="0.954434002925" sigfigs="2" -->
   A set has 5 Yes and 3 No. What is its entropy?

   <details><summary>Answer</summary>

   About 0.95. Close to 1, because the classes are fairly evenly mixed.

   - **The formula:** $Entropy(S) = -\left(P_{Yes} \log_2 P_{Yes} + P_{No} \log_2 P_{No}\right)$, with $P_c = \frac{n_c}{n}$.
   - **What we know:** 5 Yes, 3 No, 8 rows. **What we want:** $Entropy(S) = ?$
   - **Proportions:** $P_{Yes} = \frac{5}{8} = 0.625$, $P_{No} = \frac{3}{8} = 0.375$.
   - **Put in the values:** $Entropy(S) = -\left(0.625 \times (-0.678) + 0.375 \times (-1.415)\right) = 0.4238 + 0.5306 = 0.954$

   </details>

3. <!-- q: exact id="e2b81c5d" answer="1.58496" sigfigs="3" -->
   A set has 3 Yes, 3 No and 3 Maybe. What is its entropy?

   <details><summary>Answer</summary>

   About 1.585, the most possible for three classes.

   - **The formula:** $Entropy(S) = -\left(P_{Yes} \log_2 P_{Yes} + P_{No} \log_2 P_{No} + P_{Maybe} \log_2 P_{Maybe}\right)$, with $P_c = \frac{n_c}{n}$.
   - **What we know:** 3 Yes, 3 No, 3 Maybe, 9 rows. **What we want:** $Entropy(S) = ?$
   - **Proportions:** each is $\frac{3}{9} = \frac{1}{3}$, and $\log_2 \frac{1}{3} = -1.585$.
   - **Put in the values:** the three terms are the same, so $Entropy(S) = -3 \times \frac{1}{3} \times (-1.585) = 1.585$

   </details>

## Flashcards
<!-- bite: 2cfb0092-cc8f-4a7d-b984-e10e0f5f98f0 -->

1. <!-- card: id="335e9021" --> What is a decision tree?

   <details><summary>Answer</summary>

   A supervised learning algorithm, used for classification and regression, that learns a hierarchy of if/else questions about the features, leading to a decision.

   </details>

2. <!-- card: id="5940068b" --> What is the root node of a decision tree?

   <details><summary>Answer</summary>

   The starting point at the top of the tree. It represents the whole dataset.

   </details>

3. <!-- card: id="2c42e9f1" --> What is the difference between an internal node and a leaf node?

   <details><summary>Answer</summary>

   An internal node asks a question about a feature. A leaf (terminal) node asks nothing: it holds the final decision.

   </details>

4. <!-- card: id="0acdbb5d" --> What does ID3 stand for, and what does it use to choose a split?

   <details><summary>Answer</summary>

   Iterative Dichotomiser 3. It uses entropy and information gain.

   </details>

5. <!-- card: id="aa342805" --> What does CART stand for?

   <details><summary>Answer</summary>

   Classification and Regression Trees.

   </details>

6. <!-- card: id="d19d7844" --> State the entropy formula.

   <details><summary>Answer</summary>

   $Entropy(S) = -\sum_{c} P_c \log_2 (P_c)$, where $P_c$ is the share of the set $S$ that belongs to class $c$.

   </details>

7. <!-- card: id="c463b0d0" --> What does entropy measure?

   <details><summary>Answer</summary>

   How mixed (impure) a set is. It is 0 when every item belongs to one class.

   </details>

8. <!-- card: id="47cfc97f" --> What is the highest entropy a set with $k$ classes can have?

   <details><summary>Answer</summary>

   $\log_2 k$, when every class has the same share. For two classes that is 1.

   </details>

## Before moving on
<!-- bite: 6aa6b979-14d5-47c2-a8d4-4cf74d18e5f3 -->

A decision tree is a hierarchy of if/else questions. Entropy measures how mixed a set is: 0 when it holds one class, 1 for an even two-class set, and up to $\log_2$ of the number of classes in general.

**Next:** [[machine-learning/06-classical-ml/10-decision-trees-2|Decision Trees 2]]. Entropy says how mixed one set is. Next: how much a split lowers it, which is information gain.

## About this lesson
<!-- bite: 6cd8087e-24e4-4803-a0ad-7f63cbafdd97 -->

**Level:** Intermediate. **Covers:** the parts of a decision tree, ID3, C4.5 and CART, and entropy, with four worked examples (a pure set, an even set, an uneven set, three classes). Part 1 of 8 on decision trees. **Source:** SSG 535 (Introduction to Machine Learning) class notes, 2025/2026 first semester. The wording is kept from the notes; the worked examples, headings, links and checks were added. Their numbers are asserted by `scripts/diagrams/ml_more_examples.py`. Split from the longer lesson on 2026-12-04, so each part fits one sitting.
