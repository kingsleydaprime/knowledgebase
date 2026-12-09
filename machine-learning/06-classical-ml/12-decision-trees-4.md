---
id: ba98dc34-d8c0-4def-8a76-8e7de6b41a77
---

# Decision Trees 4: Play Tennis, Growing the Branches

Decision Trees 3 picked the root. But what about the branches that are still mixed? We grow them the same way.

## Before you start
<!-- bite: 7e7543b9-8514-4ccd-b0d3-071b42269603 -->

Finish [[machine-learning/06-classical-ml/11-decision-trees-3|Decision Trees 3]] first: you need its root node (Outlook) and the entropy of 0.97095 for a 2-and-3 split.

After this lesson you will be able to:

- repeat ID3 on a branch using only that branch's rows;
- stop when every leaf is pure;
- draw the final tree and read a prediction from it.

## What growing the branches means
<!-- bite: f969644c-fd8f-4ed8-9a7e-4328078a639d -->

This lesson finishes the Play Tennis tree. Sunny and Rain do not have a final answer yet, so we repeat the same steps for each of them, using only the days in that branch.

Next: the Sunny branch, then the Rain branch.

## Step 2: Sunny branch
<!-- bite: c60b70b5-1805-4bee-8b86-b44c31054b64 -->

We no longer use Outlook, because every day here is Sunny.

| Day | Temp | Humidity | Wind | Play Tennis |
| --- | --- | --- | --- | --- |
| 1 | Hot | High | Weak | No |
| 2 | Hot | High | Strong | No |
| 8 | Mild | High | Weak | No |
| 9 | Cool | Normal | Weak | Yes |
| 11 | Mild | Normal | Strong | Yes |

There are 2 Yes and 3 No, so

$$
E (\text{Play Tennis}) = - \left[(\frac{2}{5} \log_2 \left(\frac{2}{5}\right)) + (\frac{3}{5} \log_2 \left(\frac{3}{5}\right))\right] = 0.97095
$$

Now we find the IG for each attribute.

## Seeing the Sunny branch's data
<!-- bite: 264bc1cc-4466-4b76-b661-039c7649c6e7 -->

![The whole set: 5 rows (2 Yes, 3 No), entropy 0.971. the 5 Sunny days: the set the Sunny branch has to sort](../images/sweep-dt-sunny-branch.svg)

Only the 5 Sunny days come down this branch: 2 Yes and 3 No, entropy 0.971. Each attribute below is measured against this, not the 0.940 of the whole set.

## Sunny branch: Temp
<!-- bite: 738714a2-288a-483e-bd57-a9a4dfd92bf9 -->

Hot: D1, D2 are both No, so

$$
E (\text{Hot}) = 0
$$

Mild: D8 is No, D11 is Yes, so

$$
E (\text{Mild}) = 1
$$

Cool: D9 is Yes, so

$$
E (\text{Cool}) = 0
$$

$$
\text{IG} (\text{Temp}) = 0.97095 - \left[\left(\frac{2}{5} \times 0\right) + \left(\frac{2}{5} \times 1\right) + \left(\frac{1}{5} \times 0\right)\right] = 0.97095 - 0.4 = 0.57095
$$

## Seeing Temp on the Sunny branch
<!-- bite: 675cbda8-0dde-4c91-8ccc-347b15025d4f -->

![Splitting 5 rows (2 Yes, 3 No), entropy 0.971 on Temp. Temp = Hot: 2 No, entropy 0, weight 2/5; Temp = Mild: 1 Yes, 1 No, entropy 1, weight 2/5; Temp = Cool: 1 Yes, entropy 0, weight 1/5. Weighted entropy after the split is 0.4, so the information gain is 0.971 - 0.4 = 0.571](../images/sweep-dt-sunny-temp.svg)

Hot and Cool are pure, Mild is half and half: $\tfrac25 \times 1 = 0.4$ after, a gain of 0.571.

## Sunny branch: Humidity
<!-- bite: 241c5cf5-3919-460e-ad37-a746b0daf297 -->

High: D1, D2, D8 are all No, so

$$
E (\text{High}) = 0
$$

Normal: D9, D11 are both Yes, so

$$
E (\text{Normal}) = 0
$$

$$
\text{IG} (\text{Humidity}) = 0.97095 - \left[\left(\frac{3}{5} \times 0\right) + \left(\frac{2}{5} \times 0\right)\right] = 0.97095
$$

## Sunny branch: Wind
<!-- bite: 39c0a647-a92a-4d9c-a235-2dd80b4875be -->

Weak: D1 is No, D8 is No, D9 is Yes, so

$$
E (\text{Weak}) = - \left[(\frac{1}{3} \log_2 \left(\frac{1}{3}\right)) + (\frac{2}{3} \log_2 \left(\frac{2}{3}\right))\right] = 0.9183
$$

Strong: D2 is No, D11 is Yes, so

$$
E (\text{Strong}) = 1
$$

$$
\text{IG} (\text{Wind}) = 0.97095 - \left[\left(\frac{3}{5} \times 0.9183\right) + \left(\frac{2}{5} \times 1\right)\right] = 0.97095 - 0.95098 = 0.01997
$$

| Attribute | Information Gain |
| --- | --- |
| Temp | 0.57095 |
| **Humidity** | **0.97095** (highest) |
| Wind | 0.01997 |

Since Humidity has the highest IG, it becomes the attribute we use to split at this node.

## Sunny branch: the winner
<!-- bite: 476e31d9-bd3a-4c18-bef5-3e5c2bda1e24 -->

The Sunny branch now splits on Humidity: High → **No**, Normal → **Yes**. The tree so far:

![Play Tennis tree after step 2: under Sunny, a new Humidity node outlined in orange splits into a No leaf for High and a Yes leaf for Normal; Rain is still a dashed question mark.](../images/play-tennis-step2-sunny.svg)

Both branches are pure (all No or all Yes), so they become leaf nodes and we stop here.

## Step 3: Rain branch
<!-- bite: ea9c821a-3943-4142-a1cd-312f18dbc924 -->

We do the same for Rain.

| Day | Temp | Humidity | Wind | Play Tennis |
| --- | --- | --- | --- | --- |
| 4 | Mild | High | Weak | Yes |
| 5 | Cool | Normal | Weak | Yes |
| 6 | Cool | Normal | Strong | No |
| 10 | Mild | Normal | Weak | Yes |
| 14 | Mild | High | Strong | No |

There are 3 Yes and 2 No, so

$$
E (\text{Play Tennis}) = - \left[(\frac{3}{5} \log_2 \left(\frac{3}{5}\right)) + (\frac{2}{5} \log_2 \left(\frac{2}{5}\right))\right] = 0.97095
$$

## Rain branch: Temperature
<!-- bite: 92dbf3c5-626d-4da4-ac63-c7357a366b22 -->

There is no Hot day in this branch.

Mild: D4, D10 are Yes, D14 is No, so

$$
E (\text{Mild}) = 0.9183
$$

Cool: D5 is Yes, D6 is No, so

$$
E (\text{Cool}) = 1
$$

$$
\text{IG} (\text{Temp}) = 0.97095 - \left[\left(\frac{3}{5} \times 0.9183\right) + \left(\frac{2}{5} \times 1\right)\right] = 0.97095 - 0.95098 = 0.01997
$$

## Seeing Temperature on the Rain branch
<!-- bite: 0fed2e60-11a4-4e86-a5ab-24a22daa7999 -->

![Splitting 5 rows (3 Yes, 2 No), entropy 0.971 on Temp. Temp = Mild: 2 Yes, 1 No, entropy 0.918, weight 3/5; Temp = Cool: 1 Yes, 1 No, entropy 1, weight 2/5. Weighted entropy after the split is 0.951, so the information gain is 0.971 - 0.951 = 0.02](../images/sweep-dt-rain-temp.svg)

On the 5 Rain days Temperature leaves both groups mixed: 0.951 after, a gain of only 0.020.

## Rain branch: Humidity
<!-- bite: d61f63be-a28c-4b5e-881c-1e742ba659d4 -->

High: D4 is Yes, D14 is No, so

$$
E (\text{High}) = 1
$$

Normal: D5, D10 are Yes, D6 is No, so

$$
E (\text{Normal}) = 0.9183
$$

$$
\text{IG} (\text{Humidity}) = 0.97095 - \left[\left(\frac{2}{5} \times 1\right) + \left(\frac{3}{5} \times 0.9183\right)\right] = 0.97095 - 0.95098 = 0.01997
$$

## Rain branch: Wind
<!-- bite: 2b6ccad3-ce56-446f-8b54-91c53b360e38 -->

Weak: D4, D5, D10 are all Yes, so

$$
E (\text{Weak}) = 0
$$

Strong: D6, D14 are both No, so

$$
E (\text{Strong}) = 0
$$

$$
\text{IG} (\text{Wind}) = 0.97095 - \left[\left(\frac{3}{5} \times 0\right) + \left(\frac{2}{5} \times 0\right)\right] = 0.97095
$$

| Attribute | Information Gain |
| --- | --- |
| Temp | 0.01997 |
| Humidity | 0.01997 |
| **Wind** | **0.97095** (highest) |

Wind has the highest IG, so we split on it.

## Rain branch: the winner
<!-- bite: 4f57bf45-d66c-4e9d-aa5a-ddbe6d5c838b -->

The Rain branch now splits on Wind: Strong → **No**, Weak → **Yes**. The tree so far:

![Play Tennis tree after step 3: under Rain, a new Wind node outlined in orange splits into a No leaf for Strong and a Yes leaf for Weak; every branch now ends in a leaf.](../images/play-tennis-step3-rain.svg)

Both branches are pure, so they become leaf nodes.

## The final decision tree
<!-- bite: 0e90d6d0-122c-4001-88b3-25ff24e8e699 -->

Every branch now ends in a leaf node (a final answer), so the tree is complete. That gives us our decision tree:

![The finished Play Tennis decision tree: Outlook at the root with 9 Yes and 5 No; Sunny splits on Humidity (High gives No, Normal gives Yes); Overcast is always Yes; Rain splits on Wind (Strong gives No, Weak gives Yes).](../images/play-tennis-tree.svg)

The numbers in brackets count the Yes days (+) and No days (−) at each node. A leaf node is pure when one of the two numbers is 0. To read a prediction, start at Outlook and follow the branch that matches the day until you reach a green leaf.

## Check your understanding
<!-- bite: 0d11b373-e4cf-4b99-a6cb-87c0a520aa74 -->

Try each one before you open the answer.

1. <!-- q: mcq id="f2cf8ab1" -->
   Use this tree:

   ![Loan decision tree: Credit at the root; Bad credit gives Reject; Good credit asks Income, where High gives Approve and Low asks Employed, where Yes gives Approve and No gives Reject.](../images/loan-tree.svg)

   An applicant has Credit = Good, Income = Low and Employed = Yes. What does the tree predict?

   - [x] Approve
   - [ ] Reject

   <details><summary>Answer</summary>

   Approve. Credit = Good leads to Income. Income = Low leads to Employed. Employed = Yes gives Approve.

   </details>

2. <!-- q: exact id="d3097ef0" answer="0.970950594455" sigfigs="2" -->
   A branch holds 2 Yes and 3 No, so its entropy is 0.971. An attribute splits it into one group of 2 Yes, 0 No and one group of 0 Yes, 3 No. What is the information gain?

   <details><summary>Answer</summary>

   About 0.97. Both groups are pure, so the entropy after the split is 0, and the gain is the whole 0.971. A split can't do better than this.

   </details>

3. <!-- q: mcq id="d4821a32" -->
   Here is a loan decision tree:

   ![Loan decision tree: Credit at the root; Bad credit gives Reject; Good credit asks Income, where High gives Approve and Low asks Employed, where Yes gives Approve and No gives Reject.](../images/loan-tree.svg)

   An applicant has Credit = Bad, Income = High and Employed = Yes. What does the tree predict, and how many questions does it ask?

   - [x] Reject, after 1 question
   - [ ] Approve, after 2 questions
   - [ ] Reject, after 3 questions

   <details><summary>Answer</summary>

   Reject, after 1 question. Credit = Bad goes straight to a leaf. High income and a job are never even asked about on this path.

   </details>

4. <!-- q: open id="68bc13bd" -->
   In the Sunny branch, why do we no longer use Outlook?

   <details><summary>Answer</summary>

   Every day in that branch is already Sunny, so asking about Outlook again gives no information.

   </details>

5. <!-- q: open id="d76c4d56" -->
   In the Rain branch, Temp and Humidity both had a gain of 0.01997. Why didn't the tie matter?

   <details><summary>Answer</summary>

   Wind had a gain of 0.97095, far higher than both, so Wind was chosen.

   </details>

6. <!-- q: sketch id="6b0fdaf1" -->
   Grow a tree by hand. Eight commutes: Near and not raining → Walk (3 times); Near and raining → Bus (1); Far and not raining → Bus (2); Far and raining → Bus (2). Use ID3 to pick the root, then sketch the full tree with the Walk/Bus counts at every node.

   <details><summary>Answer</summary>

   ![Decision tree with Distance at the root (3 Walk, 5 Bus); Far is a pure Bus leaf (0 Walk, 4 Bus); Near splits on Raining, where No gives Walk (3) and Yes gives Bus (1).](../images/commute-tree.svg)

   What to check:
   - Root is Distance: IG(Distance) ≈ 0.549 beats IG(Raining) ≈ 0.348, because Far is already pure.
   - Far is a leaf (all 4 are Bus), so it needs no more questions.
   - Near (3 Walk, 1 Bus) splits on Raining, and both children are pure.
   - Every node shows its counts, and the leaves' counts add up to 8.

   </details>

## Check your understanding: worked problems
<!-- bite: 96ab2a2b-c568-479e-846a-fa2778063fae -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="3b9e0c71" answer="0.918296" sigfigs="2" -->
   A branch holds 6 days: 2 Yes and 4 No. What is the entropy of this branch?

   <details><summary>Answer</summary>

   About 0.92. $-\left(\frac{2}{6}\log_2\frac{2}{6} + \frac{4}{6}\log_2\frac{4}{6}\right) = 0.528 + 0.390 = 0.918$.

   </details>

2. <!-- q: exact id="c84a17f2" answer="0.918296" sigfigs="2" -->
   A branch holds 6 days: 2 Yes and 4 No (entropy 0.918). It is split by Wind. Weak holds 2 Yes, 0 No. Strong holds 0 Yes, 4 No. What is the information gain of Wind?

   <details><summary>Answer</summary>

   About 0.92. Both groups are pure (entropy 0), so nothing is left after the split: $IG = 0.918 - 0 = 0.918$, all of the branch's entropy. Both new nodes become leaves.

   </details>

3. <!-- q: exact id="51d6fa08" answer="0.0441104" sigfigs="2" -->
   A branch holds 6 days: 2 Yes and 4 No (entropy 0.918). It is split by Humidity. High holds 1 Yes, 3 No (entropy 0.811). Normal holds 1 Yes, 1 No. What is the information gain of Humidity?

   <details><summary>Answer</summary>

   About 0.044. Normal has entropy 1. After the split: $\frac{4}{6} \times 0.811 + \frac{2}{6} \times 1 = 0.541 + 0.333 = 0.874$. $IG = 0.918 - 0.874 = 0.044$. A perfect split of this branch would gain the whole 0.918, so Humidity tells us very little.

   </details>

4. <!-- q: exact id="e6a3d295" answer="0.419973" sigfigs="2" -->
   A branch holds 5 days: 3 Yes and 2 No (entropy 0.971). Temperature splits it three ways: Hot holds 0 Yes, 1 No. Mild holds 2 Yes, 1 No (entropy 0.918). Cool holds 1 Yes, 0 No. What is the information gain of Temperature?

   <details><summary>Answer</summary>

   About 0.42. Hot and Cool are pure. After the split: $\frac{1}{5} \times 0 + \frac{3}{5} \times 0.918 + \frac{1}{5} \times 0 = 0.551$. $IG = 0.971 - 0.551 = 0.420$.

   </details>

## Flashcards
<!-- bite: 84c39749-d886-40ee-9aa2-f8548297a83e -->

1. <!-- card: id="dcab9660" --> When growing a branch, which rows do you use?

   <details><summary>Answer</summary>

   Only the rows that reach that branch, not the whole dataset.

   </details>

2. <!-- card: id="f9fd33fc" --> When does ID3 stop growing a branch?

   <details><summary>Answer</summary>

   When the branch is pure: all its rows have the same class, so it becomes a leaf.

   </details>

3. <!-- card: id="a3b2a380" --> How do you read a prediction from a finished decision tree?

   <details><summary>Answer</summary>

   Start at the root, follow the branch that matches the example's value at each question, and stop at a leaf. The leaf's class is the prediction.

   </details>

4. <!-- card: id="7f7a2009" --> In the classic 14-day Play Tennis data, what does the finished ID3 tree look like?

   <details><summary>Answer</summary>

   Outlook at the root. Sunny splits on Humidity (High gives No, Normal gives Yes). Overcast is always Yes. Rain splits on Wind (Strong gives No, Weak gives Yes).

   </details>

## Practice — independent task
<!-- bite: a25aa3f3-c5e3-4b18-9477-2655d1119d8d -->

Past question 1(b) in the [[machine-learning/question-bank|question bank]] gives a 10-day Buy Laptop table. Build its tree on paper with ID3, the same way as in this lesson and the last one. **Done when** you have the gain of all four attributes at the root, a test on every impure branch, and a tree that classifies all 10 days correctly. Then open the solution.

## Before moving on
<!-- bite: f40ae0b3-5563-4565-82f5-a974b17ab174 -->

ID3 repeats on each impure branch with only that branch's rows, and stops when every leaf is pure. Play Tennis ends as Outlook at the root, Humidity under Sunny and Wind under Rain.

**Next:** [[machine-learning/06-classical-ml/13-decision-trees-5|Decision Trees 5]]. We built this tree with entropy. Next is the other way of choosing the best attribute: Gini impurity.

## About this lesson
<!-- bite: 90c435bf-99be-4138-a090-09e63af194e7 -->

**Level:** Intermediate. **Covers:** the Sunny and Rain branches of the Play Tennis tree and the final decision tree, with a worked-problems quiz on fresh branches. Part 4 of 8 on decision trees. **Source:** SSG 535 (Introduction to Machine Learning) class notes, 2025/2026 first semester. The wording is kept from the notes; only headings, links and the checks were added.
