---
id: e81aaec3-118d-45e9-93c5-dc9ae601f1bd
---

# Bayesian Networks 2: Working Out Probabilities

**Inference in a Bayesian network is calculating a probability from it: multiplying each node's probability given its parents, and summing out the variables you don't know.**

## Before you start
<!-- bite: 814f7c9a-df8c-4e27-995a-153f722a9a94 -->

Read [[machine-learning/06-classical-ml/21-bayesian-networks-1|Bayesian Networks 1]] first, so CPTs and P(A|B) are familiar.

After this lesson you will be able to:

- calculate a joint probability by multiplying each node's probability given its parents;
- calculate a single probability like P(J) by summing out the unknown variables;
- reason backwards from evidence to a cause, such as P(Burglary | Alarm);
- explain conditional independence and the main ways to do inference.

## What inference in a Bayesian network is
<!-- bite: f335ecb2-dba7-4543-ac1f-a4d9e83c2784 -->

Bayesian Networks 1 drew a network and its tables. But how do you get an answer out of it, like "how likely is a burglary, now that John has called?"

That's inference. You never need a new table for it. Every answer comes from the tables you already have, put together with the product rule and Bayes' theorem, one example at a time.

## The burglary alarm network
<!-- bite: 80e10b79-3dae-437c-9f32-55deba0ec8a7 -->

The network has two causes (Burglary and Earthquake) that can set off an Alarm. When the Alarm sounds, John and Mary may call.

The arcs are: Burglary → Alarm, Earthquake → Alarm, Alarm → John Calls and Alarm → Mary Calls.

## Seeing the burglary network
<!-- bite: 96fa1151-d27f-4246-bbbe-5ce118b1976e -->

Burglary and Earthquake both point into Alarm, so Alarm has two parents. Alarm points to both callers.

![Bayesian network: Burglary and Earthquake both point to Alarm, and Alarm points to John Calls and Mary Calls.](../images/burglary-alarm-network.svg)

## The burglary network's tables
<!-- bite: 158a12ce-e48f-4062-a936-7bc9edd3bd6a -->

Each node has a table of probabilities: the node given its parents, as in [[machine-learning/06-classical-ml/21-bayesian-networks-1|Bayesian Networks 1]]. Alarm has two parents, Burglary and Earthquake; John and Mary each have one parent, Alarm.

**Burglary** and **Earthquake** have no parents, so their tables are just $P(B)$ and $P(E)$:

| P(B) | P(E) |
| --- | --- |
| 0.001 | 0.002 |

A burglary happens on 1 day in 1000, an earthquake on 2 days in 1000.

The sign $\neg$ means "not": $\neg B$ is "no burglary", the same as $B = F$. Each row adds up to 1, so $P(\neg B) = 1 - 0.001 = 0.999$ and $P(\neg E) = 1 - 0.002 = 0.998$.

## The Alarm table
<!-- bite: 6ef83ea4-5a2e-43da-9d59-98bd98f47cdf -->

**Alarm** has two parents, so it has $2^2 = 4$ rows, one for each mix of Burglary and Earthquake.

| B | E | P(A\|B,E) | In words |
| --- | --- | --- | --- |
| T | T | 0.95 | both, almost surely rings |
| T | F | 0.94 | only a burglary |
| F | T | 0.29 | only an earthquake |
| F | F | 0.001 | neither: a false alarm |

The table only shows the alarm ringing. For "not ringing", take 1 minus the row: $P(\neg A \mid \neg B, \neg E) = 1 - 0.001 = 0.999$.

## The John and Mary tables
<!-- bite: c8097c04-21f7-471b-8a12-d54c86755162 -->

**John Calls** and **Mary Calls** each have one parent, Alarm, so each has 2 rows.

| A | P(J\|A) | P(M\|A) |
| --- | --- | --- |
| T | 0.90 | 0.70 |
| F | 0.05 | 0.01 |

When the alarm rings, John calls with probability 0.90 and Mary with 0.70. When it is silent, John still calls with 0.05 (he sometimes mistakes the phone for the alarm), and Mary with 0.01.

## Worked example 1: a false alarm, and both call
<!-- bite: 7de67f7b-6eb8-4edf-8b8e-2d9674958fc6 -->

**What is the probability that the alarm has sounded but neither a burglary nor an earthquake has occurred, and both John and Mary call?**

**What we are looking for:** $P(J \cap M \cap A \cap \neg B \cap \neg E) = ?$

But we don't have that directly. No table holds all five nodes at once.

**The formula:** as in Bayesian Networks 1, example 2: take each node given its parents, and multiply them all.

$$
P(J \cap M \cap A \cap \neg B \cap \neg E) = P(J \mid A)\,P(M \mid A)\,P(A \mid \neg B, \neg E)\,P(\neg B)\,P(\neg E)
$$

## Seeing the formula on the network
<!-- bite: 67f20e48-c0d9-424c-a9c7-05fd74fb11ef -->

![Worked example 1, the formula on the burglary network: one factor from each node. P(not B) and P(not E) from the two root nodes, P(A given not B, not E) from the alarm, and P(J given A) and P(M given A) from John and Mary. Step 2 looks up each number](../images/sweep-bn2-ex1-symbols.svg)

One factor per node: each node given its parents. Step 2 looks each one up in its table.

## Worked example 1, step 2: put in the values
<!-- bite: b9397b10-8462-4e66-a196-ed8706fe3234 -->

**What we know:**

| Term | Value | From |
| --- | --- | --- |
| $P(J \mid A)$ | 0.90 | John table, row A = T |
| $P(M \mid A)$ | 0.70 | Mary table, row A = T |
| $P(A \mid \neg B, \neg E)$ | 0.001 | Alarm table, row B = F, E = F |
| $P(\neg B)$ | $1 - 0.001 = 0.999$ | Burglary table |
| $P(\neg E)$ | $1 - 0.002 = 0.998$ | Earthquake table |

**Put in the values:**

$$
P(J \cap M \cap A \cap \neg B \cap \neg E) = 0.90 \times 0.70 \times 0.001 \times 0.999 \times 0.998 = \mathbf{0.000628}
$$

## Seeing example 1
<!-- bite: 333f031c-e2b0-4980-80fe-cdcbf405f1dd -->

![Worked example 1 on the burglary network: each node gives one factor. John calls given the alarm, 0.90; Mary calls given the alarm, 0.70; the alarm given no burglary and no earthquake, 0.001; no burglary, 0.999; no earthquake, 0.998. Multiplied together: 0.000628](../images/sweep-bn2-ex1-factors.svg)

Each of the five nodes gives one number from its table, and the five multiply to 0.000628. The false alarm, 0.001, is what makes it so small.

## Does the order matter?
<!-- bite: 91c31afd-af1d-479c-83e6-fe84b4d0cf73 -->

Could we write example 1's event as $P(A \cap \neg B \cap \neg E \cap J \cap M)$ instead? There are three different orders here, and only one of them matters.

1. **Writing the event: any order.** It is the same event, because "and" doesn't care about the order.
2. **Peeling with the chain rule: children first.** Peel $A$ first and you get $P(A \mid \neg B, \neg E, J, M)$. That is true, but $J$ and $M$ are **below** $A$, so they can't drop out, and no table gives it. Peel the children ($J$, $M$) before their parent ($A$), and $A$ before its parents ($B$, $E$). Then only nodes above or beside are ever behind the bar, and they drop out.
3. **Writing the final product: any order.** Once you have the table terms, it is just multiplication.

## Worked example 2: will John call?
<!-- bite: cc69bba7-a376-4b3a-8028-e5b765e1189b -->

**What is the probability that John calls?**

**What we are looking for:** $P(J) = ?$

But we don't have that directly. The John table only gives John given the Alarm, and we don't know if the alarm rang.

**The formula:** John can call when the alarm sounded ($A$) or when it did not ($\neg A$). The two cases can't both happen, so add them, each worked out as parent times child given parent:

$$
P(J) = P(J \mid A)\,P(A) + P(J \mid \neg A)\,P(\neg A)
$$

The John table gives $P(J \mid A)$ and $P(J \mid \neg A)$. But we don't have $P(A)$ directly either, so step 2 finds it.

## Seeing the two cases
<!-- bite: b25ed9ba-b426-468e-917d-c8e405f47cec -->

![Worked example 2 as two cases. John can call when the alarm has rung, with probability P(J given A) times P(A), or when it has not, P(J given not A) times P(not A). The two cases cannot both happen, so P(J) is their sum. P(A) is not in any table yet; step 2 finds it](../images/sweep-bn2-ex2-cases.svg)

Two paths lead to John calling: through the alarm ringing, or through it not ringing. Multiply along each path, then add the two.

## Worked example 2, step 2: how likely the alarm is
<!-- bite: d9c17dad-752b-4e37-bbaf-11c204ed05c9 -->

**What we are looking for:** $P(A) = ?$

**The formula:** the alarm can ring in four cases, one per mix of Burglary and Earthquake. Add them, each as parents times alarm given parents:

$$
P(A) = \sum_{B}\sum_{E} P(A \mid B, E)\,P(B)\,P(E)
$$

| B | E | $P(A \mid B, E)$ | $P(B)$ | $P(E)$ | Product |
| --- | --- | --- | --- | --- | --- |
| T | T | 0.95 | 0.001 | 0.002 | 0.0000019 |
| F | T | 0.29 | 0.999 | 0.002 | 0.00057942 |
| T | F | 0.94 | 0.001 | 0.998 | 0.00093812 |
| F | F | 0.001 | 0.999 | 0.998 | 0.00099700 |

Add the last column: $P(A) = 0.00251644$.

## Seeing the four ways the alarm rings
<!-- bite: 7ed73ea8-4acd-4f3b-9ae8-4d4e50136374 -->

![Worked example 2, step 2: the four ways the alarm can ring. Burglary and earthquake: 0.0000019, too small to see. Earthquake only: 0.00057942. Burglary only: 0.00093812. Neither, a false alarm: 0.00099700, the biggest. Added: P(A) = 0.00251644](../images/sweep-bn2-alarm-cases.svg)

The four rows of the table above as bars. Burglary with an earthquake is too small to see. The false alarm is the biggest single case; the four add to $P(A) = 0.00251644$.

## Worked example 2, step 3: put in the values
<!-- bite: 38421364-68e3-4975-b09a-497b37839628 -->

**What we know:**

| Term | Value | From |
| --- | --- | --- |
| $P(J \mid A)$ | 0.90 | John table, row A = T |
| $P(J \mid \neg A)$ | 0.05 | John table, row A = F |
| $P(A)$ | 0.00251644 | step 2 |
| $P(\neg A)$ | $1 - 0.00251644 = 0.99748$ | the alarm either rings or it doesn't |

**Put in the values:**

$$
P(J) = 0.90 \times 0.00251644 + 0.05 \times 0.99748 = 0.002265 + 0.049874 = \mathbf{0.05214}
$$

One way to get $P(\neg A)$ is by adding the four not-ringing cases, with 1 minus each Alarm row: $0.05, 0.71, 0.06, 0.999$. That gives the same 0.99748; $1 - P(A)$ is the short way.

## Seeing example 2 with the numbers in
<!-- bite: d65296fe-e99d-4033-b1e7-bc1f01c59385 -->

![Worked example 2 with the numbers in. Alarm: 0.00251644 times 0.90 is 0.002265. No alarm: 0.99748 times 0.05 is 0.049874. Added, P(J) = 0.05214: almost all of John's calls come from the no-alarm path, because the alarm so rarely rings](../images/sweep-bn2-ex2-john.svg)

The two paths with their numbers. The no-alarm path gives 0.049874, about 22 times the alarm path's 0.002265, so John's calls are mostly mistakes.

Next: the same network, used backwards.

## Worked example 3: from the alarm back to a burglary
<!-- bite: ab61c182-922a-4e0f-bb57-10ab6c36f4eb -->

**The alarm has sounded. How likely is a burglary?** This is diagnosis: we see the effect and ask about the cause.

**What we are looking for:** $P(B \mid A) = ?$

But we don't have that directly. The Alarm table gives the alarm given a burglary, the other way round.

**The formula:** that flip is Bayes theorem, with $A$ the alarm and $B$ the burglary:

$$
P(B \mid A) = \frac{P(A \mid B)\,P(B)}{P(A)}
$$

We have $P(B)$ and $P(A)$ (example 2, step 2), but not $P(A \mid B)$: the table needs Earthquake too. So step 2 finds it.

## Worked example 3, step 2: the alarm, given a burglary
<!-- bite: 965c9012-b101-43c9-baa2-2f29b169edfc -->

**What we are looking for:** $P(A \mid B) = ?$

**The formula:** with a burglary, an earthquake may or may not happen too. Add both cases:

$$
P(A \mid B) = P(A \mid B, E)\,P(E) + P(A \mid B, \neg E)\,P(\neg E)
$$

**What we know:** $P(A \mid B, E) = 0.95$ and $P(A \mid B, \neg E) = 0.94$ (Alarm table, rows B = T), $P(E) = 0.002$ and $P(\neg E) = 0.998$.

**Put in the values:**

$$
P(A \mid B) = 0.95 \times 0.002 + 0.94 \times 0.998 = 0.0019 + 0.93812 = 0.94002
$$

## Seeing the alarm given a burglary
<!-- bite: 4f3b579b-3e82-4279-933d-ea1006a0dcfc -->

![Worked example 3, step 2: the alarm given a burglary, as two cases. With a burglary there may also be an earthquake: 0.002 times 0.95 is 0.0019. Or not: 0.998 times 0.94 is 0.93812. Added, P(A given B) = 0.94002](../images/sweep-bn2-ex3-alarm-given-b.svg)

Given a burglary, two cases: with an earthquake ($0.002 \times 0.95$) or without ($0.998 \times 0.94$). They add to 0.94002.

## Worked example 3, step 3: put in the values
<!-- bite: dcbe3bd7-6a82-406a-be9c-5860ad6e96aa -->

**What we know:**

| Term | Value | From |
| --- | --- | --- |
| $P(A \mid B)$ | 0.94002 | step 2 |
| $P(B)$ | 0.001 | Burglary table |
| $P(A)$ | 0.00251644 | example 2, step 2 |

**Put in the values:**

$$
P(B \mid A) = \frac{0.94002 \times 0.001}{0.00251644} = \frac{0.00094002}{0.00251644} \approx \mathbf{0.374}
$$

Only about 37%. Burglaries are so rare (0.001) that most alarms come from earthquakes and the small false-alarm rate. Even so, the alarm raised the chance of a burglary from 0.1% to 37%.

## Seeing example 3
<!-- bite: ace0bd30-3488-4d90-9738-00b917e458ee -->

We observe the Alarm and reason back up to Burglary.

![The alarm network: Burglary and Earthquake point to Alarm. With the alarm observed, burglary rises from 0.001 before to 0.374 after: P(A given B) = 0.94002, P(A) = 0.00251644, so P(B given A) = 0.94002 × 0.001 / 0.00251644.](../images/bn2-ex3-diagnosis.svg)

## Conditional Independence
<!-- bite: 96554ed4-7bee-4243-91d4-c031159707f2 -->

Here's a phrase you'll meet in exam questions: conditional independence. But what does it mean? You met it in [[machine-learning/06-classical-ml/21-bayesian-networks-1|Bayesian Networks 1]]: once you know a node's parents, the nodes above it and beside it tell you nothing more about it (nodes below it still can). Here is the full definition; "non-descendants" means every node that is not below it.

The fundamental property of Bayesian networks is that they encode conditional independence relationships between variables. This means that each node is conditionally independent of its non-descendants given its parents. This property significantly reduces the complexity of the network by breaking down the joint probability distribution into simpler, local distributions.

## Joint Probability Distribution
<!-- bite: 1f782451-5462-45ce-8120-99c5e323edc4 -->

And what is a joint probability distribution? It's the probability of every variable taking a particular value, all at the same time, like "cloudy, sprinkler off, rain, wet grass".

A Bayesian network defines a joint probability distribution over its variables. The joint probability of a set of variables can be expressed as the product of the conditional probabilities of each variable given its parents:

$$
P(X_1, X_2, \ldots, X_n) = \prod_{i=1}^{n} P(X_i \mid Parents(X_i))
$$

This factorization is what allows Bayesian networks to efficiently represent the probabilistic relationships in a system.

## Seeing the product on a network
<!-- bite: 7167fbfc-de66-4515-8e10-fcf2f885c5fc -->

![The sprinkler network with each node labelled by its own table: P(C) for Cloudy, which has no parents; P(S given C) for Sprinkler and P(R given C) for Rain, whose parent is Cloudy; and P(W given S, R) for WetGrass, whose parents are Sprinkler and Rain. The joint probability of all four is these four multiplied together](../images/sweep-bn-factorised.svg)

The sprinkler network from Bayesian Networks 1. Each node is one factor of the product: $P(X_i \mid Parents(X_i))$ is that node's own table.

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

## Seeing every path to wet grass
<!-- bite: 42df58fe-a047-4bc1-9a5e-1995bc14933e -->

![P(W = T) by summing over every value of Cloudy, Sprinkler and Rain: a tree with 8 paths. Each path multiplies P(C), P(S given C), P(R given C) and P(W = T given S, R). The paths give 0.0396, 0.009, 0.324, 0, 0.0495, 0.18, 0.045 and 0; their sum is 0.6471. Two paths are 0 because with neither sprinkler nor rain the grass cannot be wet](../images/sweep-bn2-joint-tree.svg)

The triple sum written out as a tree: 2 values of Cloudy, then 2 of Sprinkler, then 2 of Rain, 8 paths. Multiply along each path and by $P(W = T \mid S, R)$, then add the 8. Worked example 4 below gets the same 0.6471 a shorter way.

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

## Seeing a variable summed out
<!-- bite: f357ddff-4f74-40e0-9c74-66af031c67dc -->

![Summing out, on the joint table of Cloudy and Sprinkler from Bayesian Networks 1. The four cells are P(C, S): cloudy and on 0.05, cloudy and off 0.45, clear and on 0.25, clear and off 0.25. Adding down the S = T column sums out Cloudy: P(S = T) = 0.05 + 0.25 = 0.30. Adding along a row sums out Sprinkler: P(C = T) = 0.05 + 0.45 = 0.5](../images/sweep-bn2-marginal-table.svg)

The joint table of Cloudy and Sprinkler. Adding down the $S = T$ column sums Cloudy out: $P(S = T) = 0.05 + 0.25 = 0.30$. Adding along a row sums Sprinkler out: $P(C = T) = 0.5$.

Next: the sum for P(W) set up earlier, worked all the way through.

## Worked example 4: P(WetGrass) by summing out
<!-- bite: ca738b5a-4f14-4403-a204-226c10005246 -->

**How likely is it that the grass is wet, when we know nothing else?** Use the sprinkler network's tables from [[machine-learning/06-classical-ml/21-bayesian-networks-1|Bayesian Networks 1]].

**What we are looking for:** $P(W = T) = ?$

But we don't have that directly. The WetGrass table gives wet grass given Sprinkler and Rain, and we don't know either of them.

**The formula:** sum out Sprinkler and Rain. Each of the four cases is its chance, times wet grass given that case:

$$
P(W = T) = \sum_{S}\sum_{R} P(S, R)\,P(W = T \mid S, R)
$$

And $P(S, R)$ itself is not in a table, because both depend on Cloudy. So sum out Cloudy first:

$$
P(S, R) = \sum_{C} P(C)\,P(S \mid C)\,P(R \mid C)
$$

## Worked example 4, step 1: sum out Cloudy
<!-- bite: 75e4cd8e-04be-4021-b368-d72cbf0246d5 -->

For both on, $S = T$ and $R = T$. **What we know:** $P(C = T) = P(C = F) = 0.5$; $P(S = T \mid C = T) = 0.1$, $P(S = T \mid C = F) = 0.5$ (Sprinkler table); $P(R = T \mid C = T) = 0.8$, $P(R = T \mid C = F) = 0.2$ (Rain table).

**Put in the values:**

$$
P(S = T, R = T) = \underbrace{0.5 \times 0.1 \times 0.8}_{\text{cloudy}} + \underbrace{0.5 \times 0.5 \times 0.2}_{\text{clear}} = 0.04 + 0.05 = 0.09
$$

The same way for the other three cases:

| S | R | $P(S, R)$ |
| --- | --- | --- |
| T | T | $0.04 + 0.05 = 0.09$ |
| T | F | $0.01 + 0.20 = 0.21$ |
| F | T | $0.36 + 0.05 = 0.41$ |
| F | F | $0.09 + 0.20 = 0.29$ |

They add to 1, which is a good check.

## Seeing Cloudy summed out
<!-- bite: e6988a24-53dd-4dd3-87c9-905f5af96aff -->

![Worked example 4, step 1: summing out Cloudy for each of the four Sprinkler and Rain cases. Each bar is the cloudy part plus the clear part. Both on: 0.04 + 0.05 = 0.09. Sprinkler only: 0.01 + 0.20 = 0.21. Rain only: 0.36 + 0.05 = 0.41. Neither: 0.09 + 0.20 = 0.29. The four add to 1](../images/sweep-bn2-sum-cloudy.svg)

Each bar is the cloudy part plus the clear part, for one mix of Sprinkler and Rain. The four bars are the table above, and they add to 1.

## Worked example 4, step 2: sum out Sprinkler and Rain
<!-- bite: 6f83d927-aacd-43bb-8839-7ea1f69effa7 -->

Weight each case by how likely wet grass is in it (WetGrass table):

| S | R | $P(S, R)$ | $P(W = T \mid S, R)$ | Product |
| --- | --- | --- | --- | --- |
| T | T | 0.09 | 0.99 | 0.0891 |
| T | F | 0.21 | 0.9 | 0.189 |
| F | T | 0.41 | 0.9 | 0.369 |
| F | F | 0.29 | 0 | 0 |

**Put in the values:** add the last column.

$$
P(W = T) = 0.0891 + 0.189 + 0.369 + 0 = \mathbf{0.6471}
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
