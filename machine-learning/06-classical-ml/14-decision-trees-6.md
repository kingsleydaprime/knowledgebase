---
id: e8b19bd2-f703-4030-9a13-9aed746c9049
---

# Decision Trees 6: The Weekend Decision, Growing the Branches

Decision Trees 5 chose the root with Gini. But what about the branch that is still mixed? We repeat the steps until every leaf is pure.

## Before you start
<!-- bite: 9eb170a3-80e1-444f-9ebd-a337eaaf2bfa -->

Read [[machine-learning/06-classical-ml/13-decision-trees-5|Decision Trees 5]] first: you need the Weekend table and its root node, Parent.

After this lesson you will be able to:

- repeat the Gini Index on a branch, using only that branch's rows;
- stop when every leaf holds one decision;
- read a prediction from the final tree.

## What growing the branches means
<!-- bite: 40f704dc-6b96-416f-b6e9-4261e211a256 -->

Decision Trees 5 chose the root, Parent. Parent = Yes is already a leaf, but Parent = No still mixes four different decisions. So we repeat the same steps on just those rows, and again on any branch that is still mixed, until every leaf holds one decision.

Next: the Parent = No branch, then the Windy branch, then the final tree.

## Step 3: The Parent = No branch
<!-- bite: 32152270-ae36-4c58-b453-b86608579073 -->

When Parent = Yes, all 5 weekends are Cinema, so that branch is a leaf node: **Cinema (5)**. When Parent = No, we still have different decisions, so we repeat the steps with only the weekends in that branch.

| Weekend | Weather | Money | Decision |
| --- | --- | --- | --- |
| W2 | Sunny | Rich | Tennis |
| W5 | Rainy | Rich | Stay In |
| W7 | Windy | Poor | Cinema |
| W8 | Windy | Rich | Shopping |
| W10 | Sunny | Rich | Tennis |

Tennis = 2, Stay In = 1, Cinema = 1, Shopping = 1.

## Parent = No branch: Weather
<!-- bite: 582f3ea2-517b-4b49-940a-ca69ce3d0f2d -->

Sunny (W2, W10: both Tennis):

$$
\text{Gini} (\text{Sunny}) = 1 - \left[\left(\frac{2}{2}\right)^2\right] = 0
$$

Rainy (W5: Stay In):

$$
\text{Gini} (\text{Rainy}) = 1 - \left[\left(\frac{1}{1}\right)^2\right] = 0
$$

Windy (W7: Cinema, W8: Shopping):

$$
\text{Gini} (\text{Windy}) = 1 - \left[\left(\frac{1}{2}\right)^2 + \left(\frac{1}{2}\right)^2\right] = 0.5
$$

$$
\text{Weighted Average} = \left(\frac{2}{5} \times 0\right) + \left(\frac{1}{5} \times 0\right) + \left(\frac{2}{5} \times 0.5\right) = 0.2
$$

## Seeing Weather on the Parent = No branch
<!-- bite: 47d7bddd-b97f-462e-b9fb-456a7ff0c8f4 -->

![Splitting 5 rows (1 Cinema, 2 Tennis, 1 Stay In, 1 Shopping), Gini 0.72 on Weather. Weather = Sunny: 2 Tennis, Gini 0, weight 2/5; Weather = Rainy: 1 Stay In, Gini 0, weight 1/5; Weather = Windy: 1 Cinema, 1 Shopping, Gini 0.5, weight 2/5. Weighted Gini after the split is 0.2](../images/sweep-dt-parent-no-weather.svg)

The 5 weekends without parents. Sunny (both Tennis) and Rainy (Stay In) are pure; only Windy is still mixed, so the weighted Gini is $\tfrac25 \times 0.5 = 0.2$.

## Parent = No branch: Money
<!-- bite: 70a611e8-596d-4739-bebe-8b8f9a209f44 -->

Rich (W2, W5, W8, W10: Tennis 2, Stay In 1, Shopping 1):

$$
\text{Gini} (\text{Rich}) = 1 - \left[\left(\frac{2}{4}\right)^2 + \left(\frac{1}{4}\right)^2 + \left(\frac{1}{4}\right)^2\right] = 0.625
$$

Poor (W7: Cinema):

$$
\text{Gini} (\text{Poor}) = 1 - \left[\left(\frac{1}{1}\right)^2\right] = 0
$$

$$
\text{Weighted Average} = \left(\frac{4}{5} \times 0.625\right) + \left(\frac{1}{5} \times 0\right) = 0.5
$$

| Attribute | Gini Index |
| --- | --- |
| **Weather** | **0.2** (smallest) |
| Money | 0.5 |

Weather has the smallest Gini Index, so we split on it. Sunny is all Tennis and Rainy is all Stay In, so those become leaf nodes. Windy still has two different decisions, so we go one level deeper.

## The tree after the Weather split
<!-- bite: 2da1b9da-3978-4b02-ab65-aec4cfd188b1 -->

Weather is now the question under Parent = No. Sunny and Rainy are pure, so they are leaves. Windy still mixes Cinema and Shopping, so it stays a question mark for the next step.

![Weekend tree after step 2: under Parent No, a new Weather node outlined in orange splits into a Tennis leaf for Sunny and a Stay In leaf for Rainy; Windy is a dashed question mark with 2 weekends.](../images/weekend-step2-weather.svg)

## Step 4: The Windy branch
<!-- bite: 34914059-6690-4293-a648-a7d2da205359 -->

| Weekend | Money | Decision |
| --- | --- | --- |
| W7 | Poor | Cinema |
| W8 | Rich | Shopping |

$$
\text{Gini} (\text{Rich}) = 1 - \left[\left(\frac{1}{1}\right)^2\right] = 0
$$

$$
\text{Gini} (\text{Poor}) = 1 - \left[\left(\frac{1}{1}\right)^2\right] = 0
$$

$$
\text{Weighted Average} = \left(0 \times \frac{1}{2}\right) + \left(0 \times \frac{1}{2}\right) = 0
$$

Both parts are pure, so we split on Money and stop.

## The tree after the Money split
<!-- bite: 77483b04-c102-405d-8f2c-29e685186a6e -->

Money splits the last mixed branch, so every branch now ends in a leaf.

![Weekend tree after step 3: under Windy, a new Money node outlined in orange splits into a Shopping leaf for Rich and a Cinema leaf for Poor; every branch now ends in a leaf.](../images/weekend-step3-money.svg)

## The final tree
<!-- bite: 6b7b1287-891e-47e0-baf1-47df36e129a7 -->

Every branch ends in a leaf, so this is the finished tree. Parent is asked first because it had the smallest Gini Index. Money is only asked on the Windy branch, the one place it is still needed.

![The finished Weekend decision tree: Parent at the root; Parent Yes gives Cinema for 5 weekends; Parent No splits on Weather into Sunny gives Tennis, Rainy gives Stay In, and Windy splits on Money into Rich gives Shopping and Poor gives Cinema.](../images/weekend-gini-tree.svg)

## Check your understanding
<!-- bite: 254013e1-237a-4a23-9ca6-bf37dde1230e -->

Try each one before you open the answer.

1. <!-- q: mcq id="df073415" -->
   Use this tree:

   ![The Weekend decision tree: Parent at the root; Parent Yes gives Cinema; Parent No splits on Weather into Sunny gives Tennis, Rainy gives Stay In, and Windy splits on Money into Rich gives Shopping and Poor gives Cinema.](../images/weekend-gini-tree.svg)

   A weekend has Parent = No, Weather = Windy and Money = Poor. What does the tree give?

   - [x] Cinema
   - [ ] Shopping
   - [ ] Tennis
   - [ ] Stay In

   <details><summary>Answer</summary>

   Cinema: Parent = No leads to Weather, Windy leads to Money, and Poor gives Cinema.

   </details>

2. <!-- q: exact id="e0628682" answer="0.72" accept="18/25" -->
   A branch holds 5 weekends: 2 Tennis, 1 Stay In, 1 Cinema and 1 Shopping. What is its Gini impurity?

   <details><summary>Answer</summary>

   0.72. $1 - \frac{4 + 1 + 1 + 1}{25} = 1 - \frac{7}{25} = \frac{18}{25} = 0.72$.

   </details>

3. <!-- q: exact id="54678698" answer="0.222222" accept="2/9" sigfigs="2" -->
   A branch of 6 rows is split into a group of 3 that are all Cinema and a group of 3 with 2 Cinema and 1 Tennis. What is the split's Gini Index?

   <details><summary>Answer</summary>

   About 0.22. The pure group has Gini 0. The mixed group: $1 - \frac{4 + 1}{9} = \frac{4}{9} \approx 0.444$. Weighted: $\frac{3}{6} \times 0 + \frac{3}{6} \times 0.444 \approx 0.222$.

   </details>

## Flashcards
<!-- bite: d79e7eaf-4463-4bc0-b630-49b0c02fe066 -->

1. <!-- card: id="d78f4fc8" --> After the root is chosen with the Gini Index, how do you grow a mixed branch?

   <details><summary>Answer</summary>

   Work out the Gini Index of each remaining attribute using only that branch's rows, and split on the smallest.

   </details>

2. <!-- card: id="94e8184e" --> When does a branch stop growing?

   <details><summary>Answer</summary>

   When every row in it has the same decision. Its Gini impurity is 0, so it becomes a leaf.

   </details>

3. <!-- card: id="d109f6ea" --> Does a branch's tree have to end at the same depth as the other branches?

   <details><summary>Answer</summary>

   No. A branch that is already pure stops at once, while a mixed branch can split again and again.

   </details>

4. <!-- card: id="2e12d96d" --> When is a decision tree finished?

   <details><summary>Answer</summary>

   When every branch ends in a leaf, so each leaf holds one decision.

   </details>

## Before moving on
<!-- bite: 6e8e431a-72de-4207-b56b-9e5461efb8e9 -->

Each mixed branch repeats the Gini Index on its own rows. Under Parent = No, Weather wins (0.2 against 0.5); Sunny and Rainy become leaves, and Windy splits once more on Money. Every leaf now holds one decision.

**Next:** [[machine-learning/06-classical-ml/15-decision-trees-7|Decision Trees 7]]. We now have two ways to choose a split. Next we run both on the same small dataset and compare.

## About this lesson
<!-- bite: db76e699-cc4f-495f-bb0c-1221c9805155 -->

**Level:** Intermediate. **Covers:** the Parent = No and Windy branches of the Weekend Decision tree and the final tree. Part 6 of 8 on decision trees. **Source:** SSG 535 (Introduction to Machine Learning) class notes, 2025/2026 first semester. The wording is kept from the notes; headings, links and checks were added. Split from the longer lesson on 2026-12-04, so each part fits one sitting.
