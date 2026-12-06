---
id: e81aaec3-118d-45e9-93c5-dc9ae601f1bd
---

# Bayesian Networks 2: Working Out Probabilities

Bayesian Networks 1 drew the network and its tables. But how do we actually calculate a probability with it?

## Before you start
<!-- bite: 814f7c9a-df8c-4e27-995a-153f722a9a94 -->

Read [[machine-learning/06-classical-ml/21-bayesian-networks-1|Bayesian Networks 1]] first, so CPTs and P(A|B) are familiar.

After this lesson you will be able to:

- calculate a joint probability by multiplying each node's probability given its parents;
- calculate a single probability like P(J) by summing out the unknown variables;
- reason backwards from evidence to a cause, such as P(Burglary | Alarm);
- explain conditional independence and the main ways to do inference.

## The burglary alarm network
<!-- bite: 80e10b79-3dae-437c-9f32-55deba0ec8a7 -->

Now we use the network and Bayes theorem on an example. The network has two causes (Burglary and Earthquake) that can set off an Alarm. When the Alarm sounds, John and Mary may call.

The arcs are: Burglary → Alarm, Earthquake → Alarm, Alarm → John Calls and Alarm → Mary Calls.

As a picture:

![Bayesian network: Burglary and Earthquake both point to Alarm, and Alarm points to John Calls and Mary Calls.](../images/burglary-alarm-network.svg)

## The burglary network's tables
<!-- bite: 158a12ce-e48f-4062-a936-7bc9edd3bd6a -->

Each node has a table of probabilities. Alarm depends on Burglary and Earthquake; John and Mary depend on Alarm.

| P(B) | P(E) |
| --- | --- |
| 0.001 | 0.002 |

| B | E | P(A\|B,E) |
| --- | --- | --- |
| T | T | 0.95 |
| T | F | 0.94 |
| F | T | 0.29 |
| F | F | 0.001 |

| A | P(J\|A) | P(M\|A) |
| --- | --- | --- |
| T | 0.90 | 0.70 |
| F | 0.05 | 0.01 |

## Example 1
<!-- bite: 7de67f7b-6eb8-4edf-8b8e-2d9674958fc6 -->

**What is the probability that the alarm has sounded but neither a burglary nor an earthquake has occurred, and both John and Mary call?**

$$
\begin{aligned}P(J \cap M \cap A \cap \neg B \cap \neg E) &= P(J \mid A) \times P(M \mid A) \times P(A \mid \neg B, \neg E) \times P(\neg B) \times P(\neg E) \\ &= 0.90 \times 0.70 \times 0.001 \times (1 - 0.001) \times (1 - 0.002) \\ &= 0.90 \times 0.70 \times 0.001 \times 0.999 \times 0.998 \\ &= 0.000628\end{aligned}
$$

## Example 2
<!-- bite: cc69bba7-a376-4b3a-8028-e5b765e1189b -->

**What is the probability that John calls?**

John can call when the alarm sounded (A) or when it did not (¬A), so we add the two cases:

$$
P(J) = P(J \mid A)\,P(A) + P(J \mid \neg A)\,P(\neg A)
$$

**Case 1: the alarm sounded.** P(A) is found by adding up every way the alarm can sound (burglary and/or earthquake):

$$
\begin{aligned}P(J \mid A)\,P(A) &= 0.90 \times [(0.95 \times 0.001 \times 0.002) + (0.29 \times 0.999 \times 0.002) + (0.94 \times 0.001 \times 0.998) + (0.001 \times 0.999 \times 0.998)] \\ &= 0.90 \times 0.00251644 \\ &= 0.00226\end{aligned}
$$

## Example 2, case 2: the alarm did not sound
<!-- bite: 38421364-68e3-4975-b09a-497b37839628 -->

Now the second case from Example 2. John can still call when the alarm is silent.

$$
\begin{aligned}P(J \mid \neg A)\,P(\neg A) &= 0.05 \times [(0.05 \times 0.001 \times 0.002) + (0.71 \times 0.999 \times 0.002) + (0.06 \times 0.001 \times 0.998) + (0.999 \times 0.999 \times 0.998)] \\ &= 0.05 \times 0.99748 \\ &= 0.04987\end{aligned}
$$

Add them:

$$
P(J) = 0.00226 + 0.04987 = 0.05213
$$

Next: the same network, used backwards.

## Example 3: from the alarm back to a burglary
<!-- bite: ab61c182-922a-4e0f-bb57-10ab6c36f4eb -->

**The alarm has sounded. How likely is a burglary?** This is diagnosis: we see the effect and ask about the cause.

First, how likely is the alarm if there *is* a burglary? An earthquake may or may not happen too, so add both cases:

$$
P(A \mid B) = 0.95 \times 0.002 + 0.94 \times 0.998 = 0.0019 + 0.93812 = 0.94002
$$

Example 2 found $P(A) = 0.00251644$ (the sum in its brackets). Now Bayes theorem flips it:

$$
P(B \mid A) = \frac{P(A \mid B)\,P(B)}{P(A)} = \frac{0.94002 \times 0.001}{0.00251644} \approx 0.374
$$

Only about 37%. Burglaries are so rare (0.001) that most alarms come from earthquakes and the small false-alarm rate. Even so, the alarm raised the chance of a burglary from 0.1% to 37%.

## Seeing example 3
<!-- bite: ace0bd30-3488-4d90-9738-00b917e458ee -->

We observe the Alarm and reason back up to Burglary.

![The alarm network: Burglary and Earthquake point to Alarm. With the alarm observed, burglary rises from 0.001 before to 0.374 after: P(A given B) = 0.94002, P(A) = 0.00251644, so P(B given A) = 0.94002 × 0.001 / 0.00251644.](../images/bn2-ex3-diagnosis.svg)

## Conditional Independence
<!-- bite: 96554ed4-7bee-4243-91d4-c031159707f2 -->

Here's a phrase you'll meet in exam questions: conditional independence. But what does it mean?

The fundamental property of Bayesian networks is that they encode conditional independence relationships between variables. This means that each node is conditionally independent of its non-descendants given its parents. This property significantly reduces the complexity of the network by breaking down the joint probability distribution into simpler, local distributions.

## Joint Probability Distribution
<!-- bite: 1f782451-5462-45ce-8120-99c5e323edc4 -->

And what is a joint probability distribution? It's the probability of every variable taking a particular value, all at the same time, like "cloudy, sprinkler off, rain, wet grass".

A Bayesian network defines a joint probability distribution over its variables. The joint probability of a set of variables can be expressed as the product of the conditional probabilities of each variable given its parents:

$$
P(X_1, X_2, \ldots, X_n) = \prod_{i=1}^{n} P(X_i \mid Parents(X_i))
$$

This factorization is what allows Bayesian networks to efficiently represent the probabilistic relationships in a system.

## The sprinkler network's joint distribution
<!-- bite: e4342878-fe5d-4083-a897-060ff04c4d70 -->

What does that product look like on a real network?

For the Cloudy, Sprinkler, Rain, WetGrass network from earlier, the full joint probability distribution is:

$$
P(C, S, R, W) = P(C)\,P(S|C)\,P(R|C)\,P(W|S,R)
$$

To find P(W), we sum over all the other variables. We can pull each sum inside, step by step:

$$
P(W) = \sum_{C}\sum_{S}\sum_{R} P(C,S,R,W) = \sum_{C} P(C) \sum_{S} P(S|C) \sum_{R} P(R|C)\,P(W|S,R)
$$

## Inference in Bayesian Networks
<!-- bite: ba9c888f-6185-482b-a8d7-a0df1a42d7d1 -->

You'll hear the word inference here. But what does it mean for a network?

Inference in Bayesian networks involves computing the probability distribution of a subset of variables given known values for other variables. This can be achieved through various methods:

- **Exact inference:** Algorithms like Variable Elimination and Junction Tree Algorithm.
- **Approximate inference:** Techniques like Monte Carlo methods and Loopy Belief Propagation.

These inference methods are crucial for querying the network and making predictions based on observed data.

## Summing Out Variables (Marginalization)
<!-- bite: 2385c9a2-6f1a-495a-88d4-8bbdae98113a -->

We've been adding up cases all lesson. But what is that step called?

The sums we used above all come from the same idea:

$$
P(X) = \sum_{Y} P(X, Y)
$$

$$
P(A) = P(A \mid B)\,P(B) + P(A \mid \neg B)\,P(\neg B) = \sum_{B} P(A, B)
$$

$$
P(B) = P(B \mid A)\,P(A) + P(B \mid \neg A)\,P(\neg A) = \sum_{A} P(A, B)
$$

With more than one variable to sum out, we sum over each one:

$$
P(X) = \sum_{y} \sum_{z} P(X, y, z)
$$

Next: the sum for P(W) set up earlier, worked all the way through.

## Example 4: P(WetGrass) by summing out
<!-- bite: ca738b5a-4f14-4403-a204-226c10005246 -->

The Joint Probability Distribution section wrote $P(W)$ as a sum over Cloudy, Sprinkler and Rain. Do it in two steps, using the tables from [[machine-learning/06-classical-ml/21-bayesian-networks-1|Bayesian Networks 1]].

**Step 1: sum out Cloudy** to get each Sprinkler-and-Rain case. For both on:

$$
P(S = T, R = T) = 0.5 \times 0.1 \times 0.8 + 0.5 \times 0.5 \times 0.2 = 0.04 + 0.05 = 0.09
$$

The same way, $P(S = T, R = F) = 0.21$, $P(S = F, R = T) = 0.41$ and $P(S = F, R = F) = 0.29$. They add to 1, which is a good check.

**Step 2: sum out Sprinkler and Rain**, weighting each case by how likely wet grass is in it:

$$
P(W = T) = 0.09 \times 0.99 + 0.21 \times 0.9 + 0.41 \times 0.9 + 0.29 \times 0 = 0.0891 + 0.189 + 0.369 + 0 = 0.6471
$$

The grass is wet about 65% of the time. Rain without the sprinkler gives the biggest share.

## Seeing example 4
<!-- bite: 1857d848-b1d6-458a-910b-4fa4e6b45c20 -->

Each bar is one Sprinkler-and-Rain case. The dark part is the share of it where the grass is wet.

![Four bars, one for each case of Sprinkler and Rain: 0.09 × 0.99 = 0.0891, 0.21 × 0.9 = 0.189, 0.41 × 0.9 = 0.369 and 0.29 × 0 = 0. They add to P(W = T) = 0.6471.](../images/bn2-ex4-sum-out.svg)

## Learning Bayesian Networks
<!-- bite: 7d559e5b-4653-4335-88f8-f97d7504dd5b -->

Learning a Bayesian network involves two main tasks:

- **Structure learning:** Determining the network structure, i.e. the DAG
- **Parameter learning:** Estimating the conditional probability distributions

DAG is back from [[machine-learning/06-classical-ml/21-bayesian-networks-1|Bayesian Networks 1]]: the network's arrows, all pointing one way and never round in a circle.

## Applications of Bayesian Networks (Forecasting)
<!-- bite: 14bbac8c-d42d-4cae-8cf3-d308b0e99b94 -->

Bayesian networks are used in various applications, including:

- **Medical diagnosis:** where they model the probabilistic relationships between diseases and symptoms
- **Risk assessment:** for evaluating the likelihood of different risk factors leading to an adverse event
- **Decision support systems:** aiding in making informed decisions under uncertainty

## Check your understanding
<!-- bite: 3a413d86-4568-493b-a5b9-2bfff720649d -->

Try each one before you open the answer.

1. <!-- q: open id="cf33bd11" -->
   Burglary (B) and Earthquake (E) cause Alarm (A); Alarm causes John (J) and Mary (M) to call. P(B) = 0.001, P(E) = 0.002, P(A | B, E) = 0.95, P(J | A) = 0.90 and P(M | A) = 0.70. Write the product for P(J ∩ M ∩ A ∩ B ∩ E): the alarm sounds, there is a burglary and an earthquake, and both call. (Just set it up.)

   <details><summary>Answer</summary>

   P(J|A) × P(M|A) × P(A|B,E) × P(B) × P(E) = 0.90 × 0.70 × 0.95 × 0.001 × 0.002.

   </details>

2. <!-- q: exact id="bf56f531" answer="0.999" tolerance="0.0001" -->
   P(B) = 0.001. What is P(¬B), the probability of no burglary?

   <details><summary>Answer</summary>

   0.999. P(¬B) = 1 − P(B) = 1 − 0.001.

   </details>

3. <!-- q: open id="3c44a691" -->
   What does "summing out" (marginalization) a variable mean?

   <details><summary>Answer</summary>

   To get the probability of X alone, we add up the joint probability over every value of the other variable: $P(X) = \sum_Y P(X, Y)$.

   </details>

4. <!-- q: gap id="6a06ec97" answers="structure;parameter" -->
   Fill in the gaps. The two tasks in learning a Bayesian network are ___ learning (finding the DAG) and ___ learning (estimating the conditional probability tables).

   <details><summary>Answer</summary>

   Structure learning (finding the DAG) and parameter learning (estimating the conditional probability tables).

   </details>

5. <!-- q: mcq id="a372abf1" -->
   Which of these are exact inference methods? Choose all that apply.

   - [x] Variable Elimination
   - [x] Junction Tree Algorithm
   - [ ] Monte Carlo methods
   - [ ] Loopy Belief Propagation

   <details><summary>Answer</summary>

   Variable Elimination and the Junction Tree Algorithm. Monte Carlo and Loopy Belief Propagation are approximate.

   </details>

## Check your understanding: worked problems
<!-- bite: c98bc9e1-71e4-4b6c-93f8-b000ef5cda5f -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="b82d7872" answer="0.05" accept="1/20" -->
   In the alarm network, P(A | B, E) = 0.95. What is P(¬A | B, E), the chance the alarm stays silent during a burglary and an earthquake?

   <details><summary>Answer</summary>

   0.05. 1 − P(A | B, E) = 1 − 0.95.

   </details>

2. <!-- q: exact id="6a1a37ba" answer="0.0006979014" sigfigs="2" -->
   P(M | A) = 0.70, P(A | ¬B, ¬E) = 0.001, P(B) = 0.001 and P(E) = 0.002. What is P(M ∩ A ∩ ¬B ∩ ¬E): the alarm sounds with no burglary and no earthquake, and Mary calls?

   <details><summary>Answer</summary>

   About 0.00070. P(M | A) × P(A | ¬B, ¬E) × P(¬B) × P(¬E) = 0.70 × 0.001 × 0.999 × 0.998 ≈ 0.000698.

   </details>

3. <!-- q: exact id="1a7386f6" answer="0.0117363436" sigfigs="2" -->
   P(A) = 0.00251644, P(M | A) = 0.70 and P(M | ¬A) = 0.01. What is P(M), the probability Mary calls? Add the alarm and no-alarm cases.

   <details><summary>Answer</summary>

   About 0.0117. P(M | A) P(A) + P(M | ¬A) P(¬A) = 0.70 × 0.00251644 + 0.01 × 0.99748356 ≈ 0.00176 + 0.00997 = 0.01174.

   </details>

4. <!-- q: exact id="7b3e90c5" answer="0.231009" sigfigs="2" -->
   In the alarm network, $P(B) = 0.001$, $P(E) = 0.002$, $P(A \mid B, E) = 0.95$, $P(A \mid \neg B, E) = 0.29$ and $P(A) = 0.00251644$. The alarm sounded. What is $P(E \mid A)$, the chance an earthquake happened?

   <details><summary>Answer</summary>

   About 0.23. $P(A \mid E) = 0.95 \times 0.001 + 0.29 \times 0.999 = 0.29066$. Then $P(E \mid A) = \frac{0.29066 \times 0.002}{0.00251644} \approx 0.231$.

   </details>

5. <!-- q: exact id="e40f6b28" answer="0.707928" sigfigs="2" -->
   In a sprinkler network, $P(S = T, R = T) = 0.09$, $P(S = F, R = T) = 0.41$, $P(W = T \mid S = T, R = T) = 0.99$, $P(W = T \mid S = F, R = T) = 0.9$ and $P(W = T) = 0.6471$. The grass is wet. What is $P(R = T \mid W = T)$?

   <details><summary>Answer</summary>

   About 0.71. $P(R = T, W = T) = 0.09 \times 0.99 + 0.41 \times 0.9 = 0.0891 + 0.369 = 0.4581$. Divide by $P(W = T)$: $\frac{0.4581}{0.6471} \approx 0.708$.

   </details>

## Flashcards
<!-- bite: 647430c6-c3f8-4254-a261-e40d370c2fe1 -->

1. <!-- card: id="57761071" --> State the joint probability of a Bayesian network.

   <details><summary>Answer</summary>

   $P(X_1, \ldots, X_n) = \prod_{i=1}^{n} P(X_i \mid Parents(X_i))$: multiply each variable's probability given its parents.

   </details>

2. <!-- card: id="506e54a9" --> What conditional independence does a Bayesian network encode?

   <details><summary>Answer</summary>

   Each node is conditionally independent of its non-descendants, given its parents.

   </details>

3. <!-- card: id="29c6016d" --> Why does conditional independence matter in a Bayesian network?

   <details><summary>Answer</summary>

   It breaks one huge joint table into small local tables, one per node, so far fewer numbers need storing and multiplying.

   </details>

4. <!-- card: id="17b50a1e" --> What is inference in a Bayesian network?

   <details><summary>Answer</summary>

   Working out the probabilities of some variables when the values of others are known.

   </details>

5. <!-- card: id="72abef3e" --> Name two approximate inference methods.

   <details><summary>Answer</summary>

   Monte Carlo methods and Loopy Belief Propagation.

   </details>

6. <!-- card: id="0c3d9194" --> What is diagnosis in a Bayesian network?

   <details><summary>Answer</summary>

   Seeing an effect and reasoning back to how likely each cause is, using Bayes theorem. For example: the alarm sounded, so how likely is a burglary?

   </details>

7. <!-- card: id="372813cc" --> An alarm almost always sounds during a burglary. Why can the chance of a burglary, given the alarm, still be small?

   <details><summary>Answer</summary>

   Burglaries are very rare, so most alarms come from other causes (earthquakes, false alarms). A small prior keeps the answer small, even though the alarm raises it a lot.

   </details>

8. <!-- card: id="cede17f8" --> Name three applications of Bayesian networks.

   <details><summary>Answer</summary>

   Medical diagnosis, risk assessment and decision support systems.

   </details>

## Before moving on
<!-- bite: 316ae2c8-ef45-4b1a-bff5-004a6962e500 -->

The joint probability of a Bayesian network is the product of each variable's probability given its parents. To find one variable's probability, we sum out the others.

**Next:** [[machine-learning/06-classical-ml/23-linear-models-1|Linear Models 1]]. Next we leave probability for the simplest kind of model: a weighted sum of the features.

## About this lesson
<!-- bite: 9bbbec24-ccaa-4ef8-9e17-1000e67dd9ad -->

**Level:** Intermediate. **Covers:** the burglary alarm worked examples (a joint probability, P(J) by adding cases, the diagnosis P(B | A)), P(WetGrass) summed out by hand, conditional independence, the joint probability distribution, inference, marginalization, learning and applications. Part 2 of 2 on Bayesian networks. **Source:** SSG 535 (Introduction to Machine Learning) class notes, 2025/2026 first semester. The wording is kept from the notes; the worked examples, headings, links and checks were added. The new examples' numbers are asserted by `scripts/diagrams/ml_more_examples_3.py`.
