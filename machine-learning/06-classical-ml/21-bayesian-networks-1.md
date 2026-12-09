---
id: 653eb995-911d-4873-ba42-f71d171e19ad
---

# Bayesian Networks 1: Nodes, Arcs and Bayes Theorem

Naive Bayes looks at each feature on its own. But what if the variables affect each other? That's a Bayesian network.

## Before you start
<!-- bite: 0ec5014c-ebef-4e43-89b1-cc19eb364edc -->

You should know what a probability is, and what P(A|B), "the probability of A given B", means.

After this lesson you will be able to:

- describe a Bayesian network's nodes, arcs and conditional probability tables;
- read a probability from a conditional probability table (CPT);
- derive Bayes theorem from the definition of conditional probability;
- work out a joint probability, a total probability and a Bayes flip on a small network by hand.

## What a Bayesian network is
<!-- bite: bb2060d5-27de-4cf9-bef7-39f6c388f4fe -->

A Bayesian network is a graphical model that represents the probabilistic relationships among variables. It is used to handle uncertainty and make predictions or decisions based on probabilities.

Naive Bayes looks at each feature on its own. A Bayesian network goes further: it shows how the variables are connected to each other.

Bayesian networks, also known as belief networks or Bayesian belief networks (BBNs), are powerful tools for representing and reasoning about uncertain knowledge. These networks use a graphical structure to encode probabilistic relationships among variables, making them invaluable in fields such as artificial intelligence, bioinformatics and decision analysis.

## Basic Structure of a Bayesian Network
<!-- bite: 0f70f7d8-0a10-49f2-a3ee-225e8ca239c2 -->

A network is drawn with just two kinds of thing. But what are they?

A Bayesian network (BN) is a probabilistic graphical model for representing knowledge about an uncertain domain where each **node** corresponds to a random variable (which can be continuous or discrete), and each **edge** represents the conditional probability for the corresponding random variables.

In plain words: a **node** is a circle, one variable, such as Cloudy or Rain. An **arc** is the arrow between two nodes. The notes also call it an **edge**; arc, edge and arrow all mean the same thing here.

> **Note:** Arcs show a link between one node and its influence on another.

## A Simple Example (Directed Acyclic Graph with 4 nodes)
<!-- bite: 1ac0461d-8388-4abf-973b-a68b6623c959 -->

You'll see a network like this called a directed acyclic graph, or DAG. But what does that mean? Directed: every arrow points one way. Acyclic: you can never follow the arrows round in a circle back to where you started.

Our example has four nodes: Cloudy, Sprinkler, Rain and WetGrass. The arcs are: Cloudy → Sprinkler, Cloudy → Rain, Sprinkler → WetGrass and Rain → WetGrass.

So whether it is cloudy affects the sprinkler and the rain, and those two affect whether the grass is wet.

## Seeing the network
<!-- bite: 409a527a-4466-48eb-88cf-090ba36ca210 -->

Here are the four arcs as a picture. Each arrow points from a cause to what it affects.

![Bayesian network with four nodes: Cloudy points to Sprinkler and to Rain, and Sprinkler and Rain both point to WetGrass.](../images/sprinkler-network.svg)

## Conditional Probability Tables (CPTs)
<!-- bite: f20c938e-d277-4039-a33d-ac4a9953421f -->

Each node carries a table. But what is in it?

The nodes with an arrow pointing into a node are its **parents**. Sprinkler's parent is Cloudy; WetGrass has two parents, Sprinkler and Rain; Cloudy has none.

A node's table answers one question: what are the chances of this node's values, given the values of its parents? That is $P(A \mid B)$ from [[machine-learning/04-probability-and-statistics/03-bayes-theorem|Bayes' Theorem]], with the node as $A$ and its parents as $B$: Sprinkler's table is $P(S \mid C)$, WetGrass's is $P(W \mid S, R)$. So the table has one row for each mix of its parents' values. How many rows is that? The next section works it out.

The strength of these relationships is defined in the **Conditional Probability Tables (CPTs)** attached to each node. CPTs specify the degree of belief (expressed as probabilities) that the node will be in a particular state given the states of the parent nodes (the nodes that directly affect the node).

| Method | Theoretical basis | Black-box or model-based | Possibility of incorporation of expert opinion | Use for data analysis |
| --- | --- | --- | --- | --- |
| Bayesian Networks | Probability Theory | Model-based | Yes | Yes |

## How many rows a table needs
<!-- bite: 433b7244-060b-41d7-9929-38ab77f7067f -->

When every parent is yes/no (T/F), each parent doubles the rows.

**The formula:** $\text{rows} = 2^n$, where $n$ is the number of parents.

| Parents $n$ | Rows $2^n$ | Example |
| --- | --- | --- |
| 0 | $2^0 = 1$ | Cloudy |
| 1 | $2^1 = 2$ | Sprinkler, Rain |
| 2 | $2^2 = 4$ | WetGrass |
| 3 | $2^3 = 8$ | |

## When a parent has more than two values
<!-- bite: 5c11f106-aac2-4e37-8291-f63313b09599 -->

The 2 is there because each parent has two values. When a parent has more values, multiply by its own count instead. Weather (Sunny/Cloudy/Rainy) and Weekend (yes/no) as parents give $3 \times 2 = 6$ rows.

Two three-valued parents, such as Weather and Traffic (Low/Medium/High), give $3 \times 3 = 9$ rows: every value of one pairs with every value of the other.

> **Note:** Multiply the number of **values** of each parent, not the rows of its own table. Weather may have no parents, so its own table has 1 row, but it has 3 values.

## The Cloudy and Sprinkler tables
<!-- bite: bf99d4bc-ac39-402c-9a1c-274376f24d45 -->

**Cloudy** has no parents, so there is nothing after a bar: its table is just $P(C)$, the chance of each value. P(C=T) means the chance that Cloudy is True, that is, it is cloudy.

| Cloudy: P(C=T) | P(C=F) |
| --- | --- |
| 0.5 | 0.5 |

**Sprinkler** has one parent, Cloudy, so it has one row for each value of Cloudy. P(S=T | C) is the chance the sprinkler is on, given the value of Cloudy in that row.

| Cloudy (C) | P(S=T \| C) | P(S=F \| C) |
| --- | --- | --- |
| T | 0.1 | 0.9 |
| F | 0.5 | 0.5 |

Read it row by row: when it is cloudy, the sprinkler is on with probability 0.1 (nobody waters on a cloudy day); when it is not cloudy, 0.5. Each row adds up to 1, because the sprinkler is either on or off.

## The Rain table
<!-- bite: 3d95609f-c9a1-4612-b1b3-56d001d17671 -->

**Rain** has one parent, Cloudy: when it is cloudy, rain has probability 0.8; when it is not, 0.2.

| Cloudy (C) | P(R=T \| C) | P(R=F \| C) |
| --- | --- | --- |
| T | 0.8 | 0.2 |
| F | 0.2 | 0.8 |

## The WetGrass table
<!-- bite: db79cc8c-2ae1-499a-81c9-a5b982df4eac -->

**WetGrass** has two parents, Sprinkler and Rain, so it needs a row for every mix of the two: 2 × 2 = 4 rows.

| Sprinkler (S) | Rain (R) | P(W=T \| S, R) | P(W=F \| S, R) | In words |
| --- | --- | --- | --- | --- |
| T | T | 0.99 | 0.01 | both on, almost surely wet |
| T | F | 0.9 | 0.1 | only the sprinkler |
| F | T | 0.9 | 0.1 | only the rain |
| F | F | 0.0 | 1.0 | neither, so it can't be wet |

> **Note:** The probabilities of the wet grass can be changed based on the information on the cloud, rain and sprinkler condition. For example, if it rains and the sprinkler is on, the probability that the grass is wet is 0.99. With neither, it is 0: nothing wets the grass.

## Bayes Theorem
<!-- bite: cf20d53e-973d-476e-aa97-49c8d9d7e05e -->

Bayes' theorem is back, from [[machine-learning/04-probability-and-statistics/03-bayes-theorem|Bayes' Theorem]] and Naive Bayes 1. Just to remind you: it flips a probability around, from P(B | A) to P(A | B). This time we also see where it comes from.

Bayesian networks are built on Bayes theorem. P(A|B) means the probability of A given B.

$$
P(A|B) = \frac{P(B|A)\,P(A)}{P(B)}
$$

## Seeing Bayes theorem as counting
<!-- bite: 75d3fe82-9560-4419-ba89-efb1a198d26e -->

![Bayes theorem as counting, on 100 days from the sprinkler tables. 50 days are cloudy (blue, left) and 50 clear (orange, right). The sprinkler is on (filled dots) on 5 of the cloudy days and 25 of the clear ones, 30 in all. P(S given C) reads within the cloudy days: 5 of 50 = 0.1. P(C given S) reads within the sprinkler days: 5 of 30 = 0.167. Same 5 days, different total: Bayes theorem flips one into the other](../images/sweep-bn-bayes-grid.svg)

One hundred days from the Cloudy and Sprinkler tables. The sprinkler is on for 5 of the 50 cloudy days, so $P(S \mid C) = 0.1$. Turn it round: of the 30 sprinkler days, 5 are cloudy, so $P(C \mid S) = 5/30 = 0.167$. Same 5 days, a different total.

## Where Bayes theorem comes from
<!-- bite: f8251161-3bd2-42cd-ae46-4adbd3224641 -->

But why is the theorem true? It falls out of the definition of P(A | B).

Where this comes from:

$$
P(A \mid B) = \frac{P(A \cap B)}{P(B)}
$$

Note:

$$
P(A \cap B) = P(B \cap A)
$$

$$
P(B \mid A) = \frac{P(B \cap A)}{P(A)} = \frac{P(A \cap B)}{P(A)}
$$

So

$$
P(A \cap B) = P(B \mid A)\,P(A)
$$

Putting it together:

$$
P(A \mid B) = \frac{P(B \mid A)\,P(A)}{P(B)}
$$

## Seeing the overlap counted two ways
<!-- bite: 778c68e5-a655-4c37-adb9-88b7890e654f -->

![Where Bayes theorem comes from, on the same 100 days. The cloudy-and-sprinkler days are the same 5 days whichever way you count them. Starting from cloudy: 50 of 100 days, and 5 of those 50 have the sprinkler, so P(C and S) = P(S given C) P(C) = 0.1 × 0.5 = 0.05. Starting from the sprinkler: 30 of 100 days, and 5 of those 30 are cloudy, so P(C and S) = P(C given S) P(S) = 0.167 × 0.3 = 0.05. Setting the two equal and dividing by P(S) gives Bayes theorem](../images/sweep-bn-bayes-overlap.svg)

The 5 days that are cloudy with the sprinkler on, reached from either side. From cloudy: $\tfrac{5}{50} \times \tfrac{50}{100}$. From the sprinkler: $\tfrac{5}{30} \times \tfrac{30}{100}$. Both are $P(C \cap S) = 0.05$; set them equal and divide by $P(S)$.

Next: four worked examples on the Cloudy, Sprinkler, Rain and WetGrass network, using the tables above.

## Worked example 1: two nodes on one arrow
<!-- bite: b0b2f3e0-3d90-4917-9afe-5f1a65ffc24a -->

**What is the probability that it is clear (not cloudy) and the sprinkler is on?**

**What we are looking for:** $P(C = F \cap S = T) = ?$ Books also write it with a comma, $P(C = F,\ S = T)$. The comma means "and", the same as $\cap$.

But we don't have that directly. The tables only give a node given its parents, such as $P(S = T \mid C = F)$, never "this and that" together.

**The formula:** start from the definition of conditional probability:

$$
P(S = T \mid C = F) = \frac{P(S = T \cap C = F)}{P(C = F)}
$$

**Rearrange:** multiply both sides by $P(C = F)$:

$$
P(S = T \cap C = F) = P(S = T \mid C = F) \times P(C = F)
$$

## Seeing the rearranged formula
<!-- bite: ddc7c30b-f83e-41da-8df6-dd63cd11a253 -->

![Worked example 1 as an area. The square is every day, area 1. Its right half is the clear days, P(C = F) = 0.5. Inside that half, the sprinkler is on in the lower half, P(S = T given C = F) = 0.5. The shaded block is clear and sprinkler on: 0.5 wide times 0.5 tall, an area of 0.25](../images/sweep-bn1-ex1-area.svg)

The square is every day. $P(C = F)$ is the width of the clear half; $P(S = T \mid C = F)$ is the height inside it. Width times height is the shaded area, $P(S = T \cap C = F)$, which step 2 works out.

## Worked example 1, step 2: put in the values
<!-- bite: 4620c160-69ef-4d05-bde8-5d4ad3232b37 -->

**What we know:**

- $P(S = T \mid C = F) = 0.5$, from the Sprinkler table, row C = F, column S = T;
- $P(C = F) = 0.5$, from the Cloudy table.

**Put in the values:**

$$
P(S = T \cap C = F) = 0.5 \times 0.5 = 0.25
$$

But $P(C = F \cap S = T) = P(S = T \cap C = F)$: "and" doesn't care about the order. Therefore:

$$
P(C = F \cap S = T) = \mathbf{0.25}
$$

## Seeing example 1
<!-- bite: c9d7d02c-f13c-4d0c-8fee-8768143a5ff0 -->

Only the two nodes on the arrow are used.

![The sprinkler network with Cloudy and Sprinkler highlighted: P(C = F) = 0.5 and P(S = T given C = F) = 0.5, so P(C = F, S = T) = 0.25.](../images/bn1-ex1-two-nodes.svg)

## Why we multiply each node given its parents, step 1
<!-- bite: b4c89048-831f-49cc-88f7-574b06bce68a -->

Example 2 needs all four nodes at once: $P(C \cap S \cap R \cap W)$. We don't have that directly, so we build it from example 1's step, used again and again.

**The formula** (from example 1): $P(X \cap Y) = P(X \mid Y) \times P(Y)$. Peel off one node at a time, last node first. Take $X = W$ and $Y = C \cap S \cap R$:

$$
P(C \cap S \cap R \cap W) = P(W \mid C \cap S \cap R) \times P(C \cap S \cap R)
$$

Now do the same to $P(C \cap S \cap R)$, with $X = R$ and $Y = C \cap S$:

$$
P(C \cap S \cap R) = P(R \mid C \cap S) \times P(C \cap S)
$$

And $P(C \cap S) = P(S \mid C) \times P(C)$ is example 1 itself. Put the three together:

$$
P(C \cap S \cap R \cap W) = P(C)\,P(S \mid C)\,P(R \mid C \cap S)\,P(W \mid C \cap S \cap R)
$$

This is called the **chain rule**. It is always true, for any four events, network or not.

## Why we multiply each node given its parents, step 2
<!-- bite: eec6fbf2-15cd-49d9-a6d4-2eee260586f3 -->

But two of those terms are not in our tables. The Rain table gives $P(R \mid C)$, not $P(R \mid C \cap S)$. The WetGrass table gives $P(W \mid S, R)$, not $P(W \mid C \cap S \cap R)$.

This is where the arrows come in. A network says: **once you know a node's parents, the nodes above it and beside it tell you nothing more about it.** Nodes below it (its children, their children, and so on) still can; "Above, beside and below" shows why, after the proof. This is called **conditional independence**, and Bayesian Networks 2 gives its full definition.

- Rain's only parent is Cloudy. Once we know whether it is cloudy, knowing the sprinkler changes nothing about rain: $P(R \mid C \cap S) = P(R \mid C)$.
- WetGrass's parents are Sprinkler and Rain. Once we know those, cloudiness adds nothing, because the grass only cares whether water fell on it: $P(W \mid C \cap S \cap R) = P(W \mid S, R)$.

## Why we multiply each node given its parents, step 3
<!-- bite: d9d22d3b-f119-4698-a0d8-d791cd43705d -->

Swap those two into the chain rule:

$$
P(C \cap S \cap R \cap W) = P(C)\,P(S \mid C)\,P(R \mid C)\,P(W \mid S, R)
$$

Each node given only its parents: exactly the four tables.

## Seeing one factor per node
<!-- bite: cf0e660f-8cd0-44c9-b9ef-51021e7e6d2a -->

![The sprinkler network with each node labelled by its own table: P(C) for Cloudy, which has no parents; P(S given C) for Sprinkler and P(R given C) for Rain, whose parent is Cloudy; and P(W given S, R) for WetGrass, whose parents are Sprinkler and Rain. The joint probability of all four is these four multiplied together](../images/sweep-bn-factorised.svg)

Each node brings exactly one factor, its own table: the node given only its parents. Cloudy has no parents, so it brings plain $P(C)$.

## Above, beside and below
<!-- bite: a16348c0-8ef3-499a-a5b7-e18df9296ee2 -->

Take Rain, and say we know its parent: it is cloudy, so $P(R = T \mid C = T) = 0.8$.

- **Above** (Cloudy's own parents, if it had any) and **beside** (Sprinkler, another child of Cloudy): they drop out. Worked out from the four tables, $P(R = T \mid C = T, S = T) = 0.8$, no change. The sprinkler doesn't make it rain.
- **Below** (WetGrass, a child of Rain): it still counts. $P(R = T \mid C = T, W = T) = 0.976$. Wet grass needs water from somewhere, so seeing it makes rain more likely, even when we already know it is cloudy.

## Seeing above, beside and below
<!-- bite: 826fe418-8e2e-457b-801a-607196ef1b3d -->

Blue is what we know or ask about. Green says what each other node does.

![The sprinkler network. Cloudy is the parent of Rain and is known; Sprinkler, beside Rain, drops out: P(R = T given C = T, S = T) stays 0.8. WetGrass, below Rain, still counts: P(R = T given C = T, W = T) = 0.976.](../images/bn1-conditional-independence.svg)

The proof above never needed a node below: we peeled the last node first, so each term only had nodes above or beside it after the bar.

## Worked example 2: a whole chain of four nodes
<!-- bite: bbe8ca03-63f8-4e2d-95ac-9df883e69cd0 -->

**What is the probability that it is cloudy, the sprinkler is off, it rains and the grass is wet?**

**What we are looking for:** $P(C = T \cap S = F \cap R = T \cap W = T) = ?$

But we don't have that directly. No table holds all four nodes at once.

**The formula:** the one we just proved: each node given its parents, multiplied together.

$$
P(C \cap S \cap R \cap W) = P(C)\,P(S \mid C)\,P(R \mid C)\,P(W \mid S, R)
$$

## Worked example 2, step 2: put in the values
<!-- bite: 0bc661c1-5a75-4c6d-b2ab-bff2934065cb -->

**What we know:** one number from each table.

| Term | Value | From |
| --- | --- | --- |
| $P(C = T)$ | 0.5 | Cloudy table |
| $P(S = F \mid C = T)$ | 0.9 | Sprinkler table, row C = T, column S = F |
| $P(R = T \mid C = T)$ | 0.8 | Rain table, row C = T, column R = T |
| $P(W = T \mid S = F, R = T)$ | 0.9 | WetGrass table, row S = F, R = T |

**Put in the values:**

$$
P(C = T \cap S = F \cap R = T \cap W = T) = 0.5 \times 0.9 \times 0.8 \times 0.9 = \mathbf{0.324}
$$

## Seeing example 2
<!-- bite: ead5867c-a13f-4e14-9c86-36138a057c9c -->

Every node gives one number, and each number only depends on that node's parents.

![The sprinkler network with all four nodes highlighted, each with its number: P(C = T) = 0.5, P(S = F given C = T) = 0.9, P(R = T given C = T) = 0.8 and P(W = T given S = F, R = T) = 0.9, which multiply to 0.324.](../images/bn1-ex2-full-chain.svg)

## Worked example 3: adding up the cases
<!-- bite: 376af134-2f48-453f-a6be-43d20f7ba05f -->

**What is the probability that the sprinkler is on, when we don't know the weather?**

**What we are looking for:** $P(S = T) = ?$

But we don't have that directly. The Sprinkler table only gives the sprinkler given Cloudy, and we don't know Cloudy.

**The formula:** the sprinkler is on either on a cloudy day or on a clear day. The two cases can't both happen, so add them:

$$
P(S = T) = P(C = T \cap S = T) + P(C = F \cap S = T)
$$

Each case is example 1's rule, $P(S \cap C) = P(S \mid C) \times P(C)$. Put it in for both:

$$
P(S = T) = P(S = T \mid C = T)\,P(C = T) + P(S = T \mid C = F)\,P(C = F)
$$

## Worked example 3, step 2: put in the values
<!-- bite: 966b7de1-d79e-4217-950b-2a6463dba485 -->

**What we know:**

| Term | Value | From |
| --- | --- | --- |
| $P(S = T \mid C = T)$ | 0.1 | Sprinkler table, row C = T |
| $P(C = T)$ | 0.5 | Cloudy table |
| $P(S = T \mid C = F)$ | 0.5 | Sprinkler table, row C = F |
| $P(C = F)$ | 0.5 | Cloudy table |

**Put in the values:**

$$
P(S = T) = \underbrace{0.1 \times 0.5}_{\text{cloudy}} + \underbrace{0.5 \times 0.5}_{\text{clear}} = 0.05 + 0.25 = \mathbf{0.30}
$$

The clear-day case, 0.25, is example 1's answer. The sprinkler is on 30% of the time overall, and most of that is on clear days.

## Seeing example 3
<!-- bite: 5b3ecaba-d757-4178-9749-9185f7da4834 -->

Two cases, one per value of Cloudy, added together.

![The sprinkler network with Cloudy and Sprinkler highlighted. On a cloudy day the sprinkler is on with 0.5 × 0.1 = 0.05; on a clear day with 0.5 × 0.5 = 0.25; together P(S = T) = 0.30.](../images/bn1-ex3-add-cases.svg)

## Worked example 4: reasoning backwards with Bayes
<!-- bite: fbec08db-047d-4a7d-bbaa-dc79f9eb4a03 -->

**The sprinkler is on. How likely is it that the day is cloudy?**

**What we are looking for:** $P(C = T \mid S = T) = ?$

But we don't have that directly. The Sprinkler table gives $P(S \mid C)$, the other way round.

**The formula:** that flip is exactly what Bayes theorem does:

$$
P(A \mid B) = \frac{P(B \mid A)\,P(A)}{P(B)}
$$

Here $A$ is "cloudy" ($C = T$) and $B$ is "the sprinkler is on" ($S = T$):

$$
P(C = T \mid S = T) = \frac{P(S = T \mid C = T)\,P(C = T)}{P(S = T)}
$$

## Worked example 4, step 2: put in the values
<!-- bite: 66ef2f55-b595-43af-8c89-58278abf4f87 -->

**What we know:**

| Term | Value | From |
| --- | --- | --- |
| $P(S = T \mid C = T)$ | 0.1 | Sprinkler table, row C = T |
| $P(C = T)$ | 0.5 | Cloudy table |
| $P(S = T)$ | 0.30 | example 3 |

**Put in the values:**

$$
P(C = T \mid S = T) = \frac{0.1 \times 0.5}{0.30} = \frac{0.05}{0.30} \approx \mathbf{0.167}
$$

Before we saw the sprinkler, cloudy was 0.5. Seeing it on drops cloudy to about 0.167, because people rarely run sprinklers on cloudy days. Evidence flows back up the arrow.

## Seeing example 4
<!-- bite: 797e5e25-ee9e-4889-bb1d-dc8958257d09 -->

The arrow points down from Cloudy, but the reasoning goes up.

![The sprinkler network with Sprinkler observed on. Cloudy's probability drops from 0.5 before to 0.167 after, by Bayes theorem: (0.1 × 0.5) / 0.30.](../images/bn1-ex4-bayes-flip.svg)

## Check your understanding
<!-- bite: d115ff6f-61c1-451c-b08e-5b6a4b9bf459 -->

Try each one before you open the answer.

1. <!-- q: exact id="8f7fb0ee" answer="0.9" tolerance="0.001" -->
   WetGrass depends on Sprinkler (S) and Rain (R):

   | S | R | P(W = T \| S, R) |
   | --- | --- | --- |
   | T | T | 0.99 |
   | T | F | 0.9 |
   | F | T | 0.9 |
   | F | F | 0.0 |

   What is P(WetGrass = T) if the sprinkler is off and it rains?

   <details><summary>Answer</summary>

   0.9, read from the WetGrass CPT row S = F, R = T.

   </details>

2. <!-- q: mcq id="d6599db0" -->
   Which nodes are the parents of WetGrass? Choose all that apply.

   - [ ] Cloudy
   - [x] Sprinkler
   - [x] Rain

   <details><summary>Answer</summary>

   Sprinkler and Rain, because the arcs go Sprinkler → WetGrass and Rain → WetGrass.

   </details>

3. <!-- q: exact id="59584ffe" answer="0.4" accept="2/5" tolerance="0.001" -->
   P(B|A) = 0.8, P(A) = 0.1 and P(B) = 0.2. Use Bayes theorem to find P(A|B).

   <details><summary>Answer</summary>

   P(A|B) = (0.8 × 0.1) / 0.2 = 0.4.

   </details>

4. <!-- q: gap id="ab0cc316" answers="conditional probability tables|conditional probability table|cpts|cpt" -->
   Fill in the gap. The strength of each link in the network is defined in the ___ attached to each node.

   <details><summary>Answer</summary>

   Conditional probability tables (CPTs). They give the probability of each state of the node, given the states of its parents.

   </details>

5. <!-- q: exact id="2de6e6cb" answer="0.8" tolerance="0.001" -->
   P(C = T) = 0.5, and:

   | | C = T | C = F |
   | --- | --- | --- |
   | P(S = T \| C) | 0.1 | 0.5 |
   | P(R = T \| C) | 0.8 | 0.2 |

   It is cloudy. What is P(Rain = T)?

   <details><summary>Answer</summary>

   0.8, from the Rain CPT row C = T.

   </details>

6. <!-- q: exact id="26107c57" answer="0.2" accept="1/5" tolerance="0.001" -->
   Rain has one parent, Cloudy (C):

   | Cloudy (C) | P(R = T \| C) | P(R = F \| C) |
   | --- | --- | --- |
   | T | 0.8 | 0.2 |
   | F | 0.2 | 0.8 |

   It is **not** cloudy. What is P(Rain = T)?

   <details><summary>Answer</summary>

   0.2, from the row C = F. Pick the row from the parent's value first, then read the column you want.

   </details>

7. <!-- q: exact id="2a27dbeb" answer="8" -->
   A node has three parents, and each parent is yes/no (T/F). How many rows does the node's CPT need?

   <details><summary>Answer</summary>

   8. The table needs one row for every mix of the parents' values, and each yes/no parent doubles the rows: 2 × 2 × 2 = 8.

   </details>

8. <!-- q: exact id="8b3865ce" answer="6" -->
   A node has two parents: Weather, with three values (Sunny, Cloudy, Rainy), and Weekend, with two values (yes, no). How many rows does the node's CPT need?

   <details><summary>Answer</summary>

   6. Each parent multiplies the rows by its own number of values: $3 \times 2 = 6$. The rule $2^n$ only works when every parent is yes/no.

   </details>

## Check your understanding: worked problems
<!-- bite: 41d83707-88b5-4eba-a2d2-8e096b7f5295 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="d0fc8345" answer="0.4" accept="2/5" -->
   P(C = T) = 0.5, and:

   | | C = T | C = F |
   | --- | --- | --- |
   | P(S = T \| C) | 0.1 | 0.5 |
   | P(R = T \| C) | 0.8 | 0.2 |

   What is P(C = T and R = T)?

   <details><summary>Answer</summary>

   0.4. P(C = T) × P(R = T | C = T) = 0.5 × 0.8 = 0.4.

   </details>

2. <!-- q: exact id="ef7f377c" answer="0.36" -->
   P(C = T) = 0.5, and:

   | | C = T | C = F |
   | --- | --- | --- |
   | P(S = T \| C) | 0.1 | 0.5 |
   | P(R = T \| C) | 0.8 | 0.2 |

   What is P(C = T, S = F, R = T)? (S and R are independent once C is known.)

   <details><summary>Answer</summary>

   0.36. P(C = T) × P(S = F | C = T) × P(R = T | C = T) = 0.5 × 0.9 × 0.8 = 0.36.

   </details>

3. <!-- q: exact id="5d6c8221" answer="0.05" accept="1/20" -->
   P(C = T) = 0.5, and:

   | | C = T | C = F |
   | --- | --- | --- |
   | P(S = T \| C) | 0.1 | 0.5 |
   | P(R = T \| C) | 0.8 | 0.2 |

   What is P(C = T and S = T)?

   <details><summary>Answer</summary>

   0.05. 0.5 × 0.1 = 0.05. The sprinkler rarely runs on cloudy days.

   </details>

4. <!-- q: sketch id="141684b6" -->
   Draw the Bayesian network for this story: rain and the sprinkler can each make the grass wet, and wet grass makes the path slippery. Then say which node needs the biggest conditional probability table.

   <details><summary>Answer</summary>

   ![Bayesian network: Rain and Sprinkler both point to WetGrass, and WetGrass points to Slippery.](../images/slippery-network.svg)

   What to check:
   - Arrows go from cause to effect: Rain → WetGrass, Sprinkler → WetGrass, WetGrass → Slippery.
   - There is no arrow from Rain straight to Slippery: once you know the grass is wet, rain tells you nothing more.
   - WetGrass has the biggest table, one row for each of the 4 mixes of Rain and Sprinkler.

   </details>

5. <!-- q: exact id="91c2e7a4" answer="0.34" -->
   A network has Cloudy → Rain. $P(C = T) = 0.4$, $P(R = T \mid C = T) = 0.7$ and $P(R = T \mid C = F) = 0.1$. What is $P(R = T)$?

   <details><summary>Answer</summary>

   0.34. Add the cloudy and clear cases: $0.4 \times 0.7 + 0.6 \times 0.1 = 0.28 + 0.06 = 0.34$.

   </details>

6. <!-- q: exact id="d5a8f013" answer="0.823529" sigfigs="2" -->
   A network has Cloudy → Rain. $P(C = T) = 0.4$, $P(R = T \mid C = T) = 0.7$ and $P(R = T \mid C = F) = 0.1$, so $P(R = T) = 0.34$. It is raining. What is $P(C = T \mid R = T)$?

   <details><summary>Answer</summary>

   About 0.82. $\frac{P(R = T \mid C = T)\,P(C = T)}{P(R = T)} = \frac{0.7 \times 0.4}{0.34} = \frac{0.28}{0.34} \approx 0.824$. Rain makes cloudy much more likely than its prior of 0.4.

   </details>

## Flashcards
<!-- bite: 0b70f373-7cb7-4f2b-9d8b-5854beb83679 -->

1. <!-- card: id="ddc93525" --> What is a Bayesian network?

   <details><summary>Answer</summary>

   A graphical model of how variables affect each other's probabilities. It is a directed acyclic graph where each node is a random variable and each arc shows influence.

   </details>

2. <!-- card: id="2561644b" --> What are two other names for a Bayesian network?

   <details><summary>Answer</summary>

   A belief network, or a Bayesian belief network (BBN).

   </details>

3. <!-- card: id="1bbabd9a" --> In a Bayesian network, what does a node stand for, and what does an arc show?

   <details><summary>Answer</summary>

   A node is a random variable (discrete or continuous). An arc points from one node to a node it influences.

   </details>

4. <!-- card: id="6b8c58be" --> What does DAG stand for, and what does each word mean?

   <details><summary>Answer</summary>

   Directed acyclic graph. Directed: every arc has a direction. Acyclic: no path of arcs leads back to where it started.

   </details>

5. <!-- card: id="b58a8f82" --> What is a parent node?

   <details><summary>Answer</summary>

   A node with an arc pointing straight into another node. It directly affects that node.

   </details>

6. <!-- card: id="28898813" --> State Bayes theorem.

   <details><summary>Answer</summary>

   $P(A \mid B) = \frac{P(B \mid A)\,P(A)}{P(B)}$

   </details>

7. <!-- card: id="b726b648" --> Where does Bayes theorem come from?

   <details><summary>Answer</summary>

   $P(A \mid B) = \frac{P(A \cap B)}{P(B)}$ and $P(A \cap B) = P(B \mid A)\,P(A)$. Put the second into the first.

   </details>

8. <!-- card: id="01681491" --> Why do we need Bayes theorem to reason backwards in a network?

   <details><summary>Answer</summary>

   The tables give the chance of a child given its parents, $P(\text{effect} \mid \text{cause})$. Bayes theorem flips that to $P(\text{cause} \mid \text{effect})$, so seeing an effect updates our belief in its cause.

   </details>

## Before moving on
<!-- bite: fde07d20-998f-4a5c-9204-0ccf7e837d8b -->

A Bayesian network is a directed acyclic graph: each node is a random variable, each arc shows influence, and each node has a CPT given its parents. It is built on Bayes theorem.

**Next:** [[machine-learning/06-classical-ml/22-bayesian-networks-2|Bayesian Networks 2]]. Now we use the network and Bayes theorem to calculate real probabilities.

## About this lesson
<!-- bite: 918bdd5d-fcb7-455d-87f5-86224a5432f6 -->

**Level:** Intermediate. **Covers:** the structure of a Bayesian network, the Cloudy/Sprinkler/Rain/WetGrass example, CPTs and the derivation of Bayes theorem, with four worked examples (two nodes, a four-node chain, adding cases, a Bayes flip). Part 1 of 2 on Bayesian networks. **Source:** SSG 535 (Introduction to Machine Learning) class notes, 2025/2026 first semester. The wording is kept from the notes; the worked examples, headings, links and checks were added. The new examples' numbers are asserted by `scripts/diagrams/ml_more_examples_3.py`.
