---
id: c6697fbb-20dd-4d47-bbb0-5948728b859b
---

# Probability by Hand

**Working probability by hand means listing or counting the possible outcomes, writing each event as a set of them, and combining probabilities with the addition, multiplication, conditional and Bayes rules.**

## Before you start
<!-- bite: 5ea697c3-a5bd-48fc-988e-1b7e385d53bc -->

You should have read [[mathematics/05-probability-statistics/03-probability/01-probability|Probability]].

After this lesson you will be able to:

1. count the outcomes of a multi-stage experiment and list a small sample space;
2. describe an event as a subset of the sample space and find its probability with a tree;
3. compute conditional probabilities from $P(A)$, $P(B)$ and $P(A \cap B)$;
4. apply the total-probability rule and Bayes' theorem;
5. find the probability that a switching network has a closed path.

## What a sample space is
<!-- bite: a315c77e-601d-4778-9549-fc5026790a7b -->

[[mathematics/05-probability-statistics/03-probability/01-probability|Probability]] set out the rules. Where does any probability calculation start? With the list of everything that could happen.

A **random experiment** is one whose outcome cannot be predicted, though the set of possible outcomes is known. That set is the **sample space** $S$; an **event** is any subset of $S$.

**Multiplication principle.** If a choice is made in $k$ stages with $n_1, n_2, \dots, n_k$ options at each, there are $n_1 n_2 \cdots n_k$ outcomes. Use it to count $S$ when listing it would take too long.

## Think of it like this
<!-- bite: 7ba6aef0-a73b-481e-b48c-06bad5f463ab -->

Think of every possible result as a marble in a bag, one marble per outcome. An event is a handful of marbles you mark, and when all the marbles are equally likely, its probability is the share of the bag you marked. Conditional probability is throwing away the marbles you know did not happen and taking the share again from what is left.

Where it stops matching: outcomes are not always equally likely, so in general each marble carries its own weight, and you add weights instead of counting marbles.

## Worked example 1: counting outcomes
<!-- bite: 7b10399c-1c1f-4dc0-8d53-37b8fbc4f198 -->

**Formula.** $|S| = n_1 n_2 \cdots n_k$.

**What we know:** a car comes in 3 body styles, with 2 engines, in 4 colours and with 2 trim levels. **What we want:** the number of outcomes in the sample space of "choose a car".

**Put in the values:** $|S| = 3 \times 2 \times 4 \times 2 = \mathbf{48}$.

## Seeing worked example 1
<!-- bite: 4d8d2507-cf0d-4a35-afb7-533ae193e00d -->

![Four boxes, 3 body styles times 2 engines times 4 colours times 2 trims, equal 48. Each car is one path through the four stages.](../../images/geg413-prob-count.svg)

## Worked example 2: an event as a subset
<!-- bite: 9a1017a1-23f8-45b1-8186-1c826476dc70 -->

**Formula.** Along a branch, multiply; for an event, add its outcomes.

**What we know:** a bag holds 6 green and 4 yellow balls. You draw one ball with your left hand, then one with your right, and record the colours (left first). **What we want:** the sample space, and the probability of "the ball in my left hand is yellow".

**Put in the values.**

- $S = \{GG, GY, YG, YY\}$.
- $P(GG) = \frac{6}{10}\cdot\frac{5}{9} = \frac13$, $P(GY) = \frac{6}{10}\cdot\frac{4}{9} = \frac{4}{15}$, $P(YG) = \frac{4}{10}\cdot\frac{6}{9} = \frac{4}{15}$, $P(YY) = \frac{4}{10}\cdot\frac{3}{9} = \frac{2}{15}$. They add to 1.
- "Left hand yellow" $= \{YG, YY\}$, so its probability is $\frac{4}{15} + \frac{2}{15} = \mathbf{\tfrac25}$, which matches $4/10$ directly.

## Seeing worked example 2
<!-- bite: da524ed8-80c1-472e-8a3b-279d51ed2959 -->

![A probability tree. The first branches are green 6/10 and yellow 4/10 for the left hand; the second are the right hand's draws from the nine left. The four outcomes have probabilities 1/3, 4/15, 4/15 and 2/15.](../../images/geg413-prob-tree.svg)

## Conditional probability
<!-- bite: 37e913b6-ee92-4750-9b0b-0eb7709c6b8e -->

$P(A \mid B) = \dfrac{P(A \cap B)}{P(B)}$: the probability of $A$ once you know $B$ happened. The sample space shrinks to $B$.

Useful consequences:

- $P(A \cup B) = P(A) + P(B) - P(A \cap B)$.
- If $A \subseteq C$ then $A \cap C = A$, so $P(A \mid C) = P(A)/P(C)$.
- $A$ and $B$ are **independent** exactly when $P(A \cap B) = P(A)P(B)$, which is the same as $P(A \mid B) = P(A)$.

## Worked example 3: five conditional probabilities
<!-- bite: e8607aae-2bd2-4a33-bd04-461e50136bad -->

**Formula.** $P(A \mid B) = P(A \cap B)/P(B)$.

**What we know:** $P(A) = 0.6$, $P(B) = 0.4$, $P(A \cap B) = 0.2$. **What we want:** $P(A \mid B)$, $P(B \mid A)$, $P(A \mid A \cup B)$, $P(A \cap B \mid A \cup B)$, and whether $A$, $B$ are independent.

**Put in the values.**

- $P(A \mid B) = 0.2/0.4 = \mathbf{\tfrac12}$; $\;P(B \mid A) = 0.2/0.6 = \mathbf{\tfrac13}$.
- $P(A \cup B) = 0.6 + 0.4 - 0.2 = 0.8$.
- $A \subseteq A \cup B$, so $P(A \mid A \cup B) = 0.6/0.8 = \mathbf{\tfrac34}$.
- $A \cap B \subseteq A \cup B$, so $P(A \cap B \mid A \cup B) = 0.2/0.8 = \mathbf{\tfrac14}$.
- $P(A)P(B) = 0.24 \ne 0.2$: **not independent**.

## Seeing worked example 3
<!-- bite: 84d1329e-1ac5-4d0f-a2eb-df1b09d7bf25 -->

![A Venn diagram: 0.4 in A only, 0.2 in both, 0.2 in B only and 0.2 outside both. The conditional probabilities read straight off it: 1/2, 1/3, 3/4 and 1/4.](../../images/geg413-prob-venn.svg)

## Total probability and Bayes' theorem
<!-- bite: d8193e9c-de23-4d1d-b506-dad7e448b7f9 -->

If $A_1, \dots, A_k$ split the sample space (exactly one happens), then

- **total probability:** $P(B) = \sum_i P(B \mid A_i)\,P(A_i)$;
- **Bayes' theorem:** $P(A_j \mid B) = \dfrac{P(B \mid A_j)\,P(A_j)}{P(B)}$.

Bayes turns a forward probability (defect given supplier) into a backward one (supplier given defect). Lay the numbers out as a tree or a table; the arithmetic is two lines.

## Worked example 4: which supplier?
<!-- bite: 28990994-a8c9-4995-9c2d-086b27646698 -->

**Formula.** As above.

**What we know:** suppliers $S_1, S_2, S_3$ provide 50%, 30% and 20% of a factory's parts, with defect rates 1%, 2% and 3%. **What we want:** $P(\text{defective})$ and $P(S_3 \mid \text{defective})$.

**Put in the values.**

- $P(D) = 0.5(0.01) + 0.3(0.02) + 0.2(0.03) = 0.005 + 0.006 + 0.006 = \mathbf{0.017}$.
- $P(S_3 \mid D) = 0.006/0.017 = \mathbf{0.3529}$. (Likewise $P(S_1 \mid D) = 0.2941$, $P(S_2 \mid D) = 0.3529$; the three add to 1.)

## Worked example 5: did the student know?
<!-- bite: f0ebe6e8-df4a-4495-a464-1cc621a0db51 -->

**Formula.** As above, with "knew" and "guessed" splitting the space.

**What we know:** on a four-option multiple-choice question a student knows the answer with probability 0.6; otherwise they guess. **What we want:** $P(\text{knew} \mid \text{correct})$.

**Put in the values:** $P(\text{correct}) = 0.6(1) + 0.4(0.25) = 0.7$, so $P(\text{knew} \mid \text{correct}) = 0.6/0.7 = \mathbf{0.857}$.

## Seeing worked examples 4 and 5
<!-- bite: c118371f-fcd4-442a-ba77-adc50c3ef8de -->

![Bars whose widths are the suppliers' shares, 0.5, 0.3 and 0.2, and whose heights are their defect rates. The areas 0.005, 0.006 and 0.006 add to P(D) = 0.017, and supplier 3's share of that area is 0.3529.](../../images/geg413-prob-bayes.svg)

## Worked example 6: a switching network
<!-- bite: 20357a19-bed5-4d8f-9bf7-390681e89f0e -->

**Formula.** Series: $P(\text{both work}) = p_1 p_2$. Parallel: $P(\text{at least one}) = 1 - (1 - p_1)(1 - p_2)$. Switches act independently.

**What we know:** switches 1 and 2 in series, that pair in parallel with switch 3, each closed with probability $p$. **What we want:** $P(\text{closed path from } a \text{ to } b)$.

**Put in the values:** the upper branch works with probability $p^2$, so $P = 1 - (1 - p^2)(1 - p)$. At $p = 0.5$: $1 - (0.75)(0.5) = \mathbf{0.625}$. At $p = 0.9$: $1 - (0.19)(0.1) = \mathbf{0.981}$.

## Seeing worked example 6
<!-- bite: 7ebba6c2-85f9-44da-82f1-d98bdc6b2662 -->

![Terminal a splits into two branches that rejoin at b: the top branch has switches 1 and 2 in series, the bottom has switch 3. P(path) = 1 − (1 − p²)(1 − p).](../../images/geg413-prob-network.svg)

## Your turn: guessing with five options
<!-- bite: a00ad4a2-21dc-4f1e-92f0-913e10b9f0fd -->

A five-option question: you know the answer with probability 0.75, otherwise you guess at random. Given that you answered correctly, what is the probability that you knew it?

<details><summary>Check</summary>

$P(\text{correct}) = 0.75 + 0.25(0.2) = 0.8$, so $P(\text{knew} \mid \text{correct}) = 0.75/0.8 = 0.9375$.

</details>

## Common pitfalls
<!-- bite: 8f112acd-db32-4c65-a0f9-335d7af251e7 -->

1. **Confusing $P(A \mid B)$ with $P(B \mid A)$.** Bayes exists because they differ.
2. **Forgetting to subtract $P(A \cap B)$** in the addition rule.
3. **Calling disjoint events independent.** Disjoint events with non-zero probabilities are always dependent.
4. **Drawing without replacement but keeping the first denominator** on the second branch.
5. **Adding series reliabilities.** Series multiplies; parallel uses $1 - \prod(1 - p_i)$.

## Check your understanding
<!-- bite: aaa72ede-8697-4a96-97f6-21787b2174ed -->

Try each one before you open the answer.

1. <!-- q: exact id="31441604-adb2-4bc6-95c3-d82d45827cae" answer="0.019" sigfigs="2" -->
   Three suppliers provide 50%, 30% and 20% of a plant's parts, with defect rates 1%, 2% and 4%. What is the probability that a part picked at random is defective?

   <details><summary>Answer</summary>

   $0.5(0.01) + 0.3(0.02) + 0.2(0.04) = 0.005 + 0.006 + 0.008 = 0.019$.

   </details>

2. <!-- q: mcq id="f2836446-a0a9-47bc-a119-f7b6e47f236f" -->
   $P(A) = 0.5$, $P(B) = 0.3$, $P(A \cap B) = 0.1$. What is $P(A \mid A \cap B)$?

   - [ ] 0.2
   - [ ] 0.5
   - [x] 1
   - [ ] 1/3

   <details><summary>Answer</summary>

   If $A \cap B$ happened then $A$ certainly did: $P(A \cap (A \cap B))/P(A \cap B) = 0.1/0.1 = 1$.

   </details>

3. <!-- q: exact id="ef24f231-bd89-49e8-9a21-34e3a244a579" answer="0.744" sigfigs="3" -->
   Switches A and B are in series, and that pair is in parallel with switch C. Each switch is closed independently with probability 0.6. What is the probability of a closed path?

   <details><summary>Answer</summary>

   The series pair is closed with probability $0.6^2 = 0.36$. The path fails only if the pair and C both fail: $1 - (1 - 0.36)(1 - 0.6) = 1 - 0.256 = 0.744$.

   </details>

4. <!-- q: exact id="191e7cc8-c500-4167-9979-ef00673bedf3" answer="24" sigfigs="2" -->
   A vehicle comes with or without automatic transmission, with or without air-conditioning, with one of two stereos, and in one of three colours. How many outcomes are in the sample space?

   <details><summary>Answer</summary>

   $2 \times 2 \times 2 \times 3 = 24$.

   </details>

5. <!-- q: open id="a480d4e0-9b9f-43ce-84ad-9542f779bed3" -->
   Machine M1 makes 70% of a plant's output with a 1% defect rate, and M2 makes 30% with a 5% defect rate. Why is $P(M_2 \mid \text{defective})$ much bigger than M2's 30% share?

   <details><summary>Answer</summary>

   M2's defect rate is five times M1's, so it makes $0.3 \times 0.05 = 0.015$ of the $0.007 + 0.015 = 0.022$ defective share: $P(M_2 \mid D) = 0.015/0.022 = 0.68$, far above 0.30.

   </details>

## Before moving on
<!-- bite: dc8531aa-1b0d-40e1-86d7-aedd9573d89e -->

You can count outcomes, write events as subsets, and use conditional probability and Bayes by hand. **Next:** [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions|Random Variables and Distributions]] — attaching numbers to outcomes, and the handful of distributions that describe most of reality.

## Related
<!-- bite: 60be738c-1d42-4dcc-9de4-0e2960010643 -->

- [[mathematics/02-discrete-math/06-combinatorics-and-counting|Combinatorics and counting]]: permutations and combinations for bigger sample spaces
- [[mathematics/05-probability-statistics/geg-413-question-bank|GEG 413 question bank]]: the probability questions from the past papers
- [[mathematics/05-probability-statistics/index|Probability and Statistics map]]

## About this lesson
<!-- bite: fb3c884d-b404-4046-8c22-f1c05a9b7291 -->

**Level:** Beginner to Intermediate. **Covers:** the multiplication principle, sample spaces and events, conditional probability, independence, total probability, Bayes' theorem and series–parallel reliability. **Sources:** the GEG 413 lecture notes on random events and the course's past papers.
