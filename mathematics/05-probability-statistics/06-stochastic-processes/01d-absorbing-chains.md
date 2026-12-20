---
id: 1cc77fd3-912c-470c-b20a-074dbee5910a
---

# Absorbing Markov Chains

**An absorbing state is a state a Markov chain can enter but never leave; an absorbing chain is one that can reach such a state from every state.**

## Before you start
<!-- bite: 1a6fb19e-7bd4-4ec9-b173-6bad49d32910 -->

You should have worked through [[mathematics/05-probability-statistics/06-stochastic-processes/01c-steady-state-and-regular-chains|The Steady State and Regular Chains]], and be able to invert a $2 \times 2$ matrix.

After this lesson you will be able to:

1. define an absorbing state and an absorbing chain, with properties and examples;
2. rearrange a transition matrix into standard form;
3. compute the fundamental matrix $F = (I - Q)^{-1}$ and the absorption probabilities $FR$;
4. find the expected number of steps before absorption.

## What absorbing chains are
<!-- bite: e38a872a-2324-43a6-ab69-9b54cb42c503 -->

Some chains end. A farm sold to a developer is never farmed again; a gambler with no money stops playing. Once a chain can stop, the questions change: not "what fraction of time in each state?" but "where does it end up, and how long does that take?". One matrix inverse answers both. In symbols, state $i$ is **absorbing** if $p_{ii} = 1$: its row is all zeros except a 1 on the diagonal, and in the diagram its only arrow is a self-loop labelled 1.

A chain is an **absorbing chain** if

1. it has at least one absorbing state, and
2. from **every** state it is possible to reach some absorbing state.

The other states are **transient** (non-absorbing): the chain passes through them and eventually leaves for good.

## Think of it like this
<!-- bite: bed5d366-808f-4b20-81dc-93dfb3634076 -->

Think of a ball bouncing round a pinball table with two holes. It may bounce for a while, but once it drops into a hole it stays there. The holes are the absorbing states, the bumpers are the transient states, and the questions are which hole it falls into and how many bounces that takes.

Where it stops matching: a real ball follows physics. In a chain every bounce is a fresh throw of the dice that depends only on where the ball is now.

## Properties and examples
<!-- bite: 6448f97e-a526-4082-898d-ed1467c7ab9e -->

**Properties:** an absorbing state has a self-loop of probability 1 and no outgoing arrows; once entered it is never left; with probability 1 the chain is eventually absorbed; the chain is not regular, since powers of $P$ keep the zeros in the absorbing rows.

**Examples:** gambler's ruin (absorbed at 0 or at the target); a birth-death population with extinction at 0; a random walk with absorbing barriers; a customer journey ending in "bought" or "left"; farms bought by companies.

## A chain with absorbing states that is not an absorbing chain
<!-- bite: 8fa0dc5e-7a28-4e85-9129-77b580cf76fa -->

Take

$P = \begin{bmatrix} 0.6 & 0 & 0.4 & 0 \\ 0 & 1 & 0 & 0 \\ 0.9 & 0 & 0.1 & 0 \\ 0 & 0 & 0 & 1 \end{bmatrix}.$

States 2 and 4 are absorbing (diagonal 1). But states 1 and 3 only ever go to each other, so neither absorbing state can be reached from them. Condition 2 fails: this chain **has** absorbing states but is **not an absorbing chain**. Always check reachability, not just the diagonal.

## Standard form and the fundamental matrix
<!-- bite: cb48a989-b870-4f22-a666-0c5e0e5613e7 -->

Reorder the states so the absorbing ones come **first**. The matrix splits into blocks:

$P = \begin{bmatrix} I & 0 \\ R & Q \end{bmatrix}$

- $I$: absorbing to absorbing (stays put).
- $0$: absorbing to transient (impossible).
- $R$: transient to absorbing, one step.
- $Q$: transient to transient, one step.

Then

$F = (I - Q)^{-1}, \qquad \text{absorption probabilities} = FR, \qquad \text{expected steps to absorption} = F\mathbf{1}.$

**What they mean.** Entry $(i, j)$ of $F$ is the expected number of visits to transient state $j$ starting from transient state $i$ (counting the start). Entry $(i, k)$ of $FR$ is the probability of ending in absorbing state $k$ from $i$. The row sums of $F$ count every step before absorption.

## Worked example 1: farms bought by two companies (2023/24)
<!-- bite: 52ac7442-cdda-49f2-8b57-bf794cd9ea8e -->

**Formula.** $F = (I - Q)^{-1}$, then $FR$.

**What we know:** each year 10% of farmers sell to company A, 40% sell to company B, and the rest keep farming. Neither company ever sells.

**What we want:** (i) the diagram and whether the chain is absorbing; (ii) the standard form; (iii) the long-run share of farms each company buys.

**Put in the values.**

- (i) A and B loop with 1; F goes to A (0.1), B (0.4) and itself (0.5). Both can be reached from F: the chain **is absorbing**.
- (ii) With A, B first:

$$
P = \begin{bmatrix} 1 & 0 & 0 \\ 0 & 1 & 0 \\ 0.1 & 0.4 & 0.5 \end{bmatrix}, \qquad R = [0.1\ \ 0.4], \quad Q = [0.5].
$$

- (iii) $F = (1 - 0.5)^{-1} = 2$, and $FR = 2[0.1\ \ 0.4] = [\mathbf{0.2}\ \ \mathbf{0.8}]$. Company A ends up with **20%** of the farms and company B with **80%**.

## Seeing worked example 1
<!-- bite: 8a6851d4-7c3a-4910-bd3c-e7e6b931deec -->

![The farms chain: F loops to itself with 0.5 and sends arrows of 0.1 to A and 0.4 to B; A and B each loop with 1. Beside it, bars of the shares bought: 0.2 for A and 0.8 for B.](../../images/ssg411-farms.svg)

$F = 2$ also says a farm stays in farming for 2 years on average, counting the first.

## Worked example 2: one transient state
<!-- bite: b227e109-b479-4a51-9b77-c217cf783bce -->

**Formula.** With one transient state, $F = 1/(1 - q)$ and $FR = R/(1 - q)$.

**What we know:** from the transient state the chain stays with probability $Q = [0.3]$ and is absorbed into states 2 and 3 with $R = [0.2\ \ 0.5]$.

**What we want:** the absorption probabilities.

**Put in the values.** $F = 1/0.7 = 10/7$, so $FR = \tfrac{10}{7}[0.2\ \ 0.5] = [\mathbf{2/7}\ \ \mathbf{5/7}]$. The rule is intuitive: once the chain leaves, it goes to 2 or 3 in the ratio $0.2 : 0.5$.

## Worked example 3: gambler's ruin
<!-- bite: 74e98e67-2002-44df-b82f-21f3ff0d94e0 -->

**Formula.** Invert the $2 \times 2$: $\begin{bmatrix} a & b \\ c & d \end{bmatrix}^{-1} = \frac{1}{ad - bc}\begin{bmatrix} d & -b \\ -c & a \end{bmatrix}$.

**What we know:** a player bets 1 naira at a time on a fair coin, starting with 1 or 2 naira, and stops at 0 (ruined) or 3 (target). Transient states 1, 2; absorbing 0, 3.

$$
Q = \begin{bmatrix} 0 & 0.5 \\ 0.5 & 0 \end{bmatrix}, \quad R = \begin{bmatrix} 0.5 & 0 \\ 0 & 0.5 \end{bmatrix} \quad (\text{columns } 0, 3).
$$

**What we want:** the probability of ruin from each start, and the expected number of bets.

**Put in the values.**

- $I - Q = \begin{bmatrix} 1 & -0.5 \\ -0.5 & 1 \end{bmatrix}$, determinant $1 - 0.25 = 0.75$, so $F = \frac{1}{0.75}\begin{bmatrix} 1 & 0.5 \\ 0.5 & 1 \end{bmatrix} = \begin{bmatrix} 4/3 & 2/3 \\ 2/3 & 4/3 \end{bmatrix}$.
- $FR = \begin{bmatrix} 2/3 & 1/3 \\ 1/3 & 2/3 \end{bmatrix}$: starting with 1 naira, ruin has probability $\mathbf{2/3}$; with 2 naira, $\mathbf{1/3}$.
- Row sums of $F$: $4/3 + 2/3 = \mathbf{2}$ bets on average from either start.

## Seeing worked example 3
<!-- bite: 5055ce1b-0f08-483c-91fe-5af7cf8b76e1 -->

![Gambler's ruin on 0, 1, 2, 3: the end states 0 and 3 loop with probability 1; 1 and 2 move left or right with 0.5 each. A table gives ruin probabilities 2/3 and 1/3, reaching 3 with 1/3 and 2/3, and 2 expected bets from each start.](../../images/ssg411-gamblers-ruin.svg)

## Your turn: a customer journey
<!-- bite: eecaa9d8-60c7-488e-9148-be4ba8998097 -->

A web visitor in the "browsing" state stays browsing with probability 0.6, buys with probability 0.3 and leaves with probability 0.1 each minute. Buying and leaving are absorbing. Find the probability the visitor eventually buys, and the expected minutes spent browsing.

<details><summary>Check</summary>

$Q = [0.6]$, $R = [0.3\ \ 0.1]$. $F = 1/0.4 = 2.5$ minutes; $FR = [0.75\ \ 0.25]$, so the visitor buys with probability **0.75**.

</details>

## Common pitfalls
<!-- bite: 55ef3d68-0975-4c70-ab6e-ea9623952d23 -->

1. **Not reordering.** $R$ and $Q$ only appear as blocks once the absorbing states come first (or you pick the rows and columns out carefully).
2. **Using $(I - Q)$ without the inverse,** or inverting $Q$ itself. It is $(I - Q)^{-1}$.
3. **Multiplying $RF$.** The order is $FR$: rows of $F$ are transient starts, columns of $R$ are absorbing ends.
4. **Calling any chain with a 1 on the diagonal absorbing.** Every state must be able to reach an absorbing state.
5. **Solving for a steady state** of an absorbing chain. The long run is just "absorbed"; the useful numbers are $FR$ and $F\mathbf{1}$.

## Check your understanding
<!-- bite: 190a8f0e-048c-43ad-864a-22695765c85d -->

1. <!-- q: exact id="c89f7dca-082a-4811-b660-f3a0b31a2525" answer="0.6" sigfigs="1" -->
   Each year 20% of farmers sell to company A, 30% sell to company B, and the rest keep farming. Neither company ever sells. What share of the farms does company B end up with?

   <details><summary>Answer</summary>

   $F = 1/(1 - 0.5) = 2$, so $FR = 2[0.2\ \ 0.3] = [0.4\ \ 0.6]$: 60%.

   </details>

2. <!-- q: mcq id="aa8c95dc-8205-48e9-a479-080c17b7fbf2" -->
   In standard form $\begin{bmatrix} I & 0 \\ R & Q \end{bmatrix}$, what does $Q$ hold?

   - [ ] absorbing to transient probabilities
   - [ ] transient to absorbing probabilities
   - [x] transient to transient probabilities
   - [ ] the absorption probabilities

   <details><summary>Answer</summary>

   $Q$ is the transient-to-transient block; $R$ is transient-to-absorbing.

   </details>

3. <!-- q: exact id="c68bb26c-a349-47f0-8638-a5dd686acad6" answer="0.2857" sigfigs="4" -->
   With $Q = [0.3]$ and $R = [0.2\ \ 0.5]$, what is the probability of absorption in the first absorbing state?

   <details><summary>Answer</summary>

   $0.2/0.7 = 2/7 = 0.2857$.

   </details>

4. <!-- q: open id="811effe2-dc39-463e-9b79-125dd58b88cd" -->
   A chain has $P = \begin{bmatrix} 1 & 0 & 0 \\ 0 & 0.5 & 0.5 \\ 0 & 0.3 & 0.7 \end{bmatrix}$. State 1 has a 1 on the diagonal. Why is the chain still not an absorbing chain?

   <details><summary>Answer</summary>

   From states 2 and 3 the chain only moves between 2 and 3, so it can never reach state 1. An absorbing chain needs every state to be able to reach an absorbing state.

   </details>

## Before moving on
<!-- bite: 2b7fd47d-5e29-42ef-8160-8287eaafca36 -->

You can recognise absorbing chains, put them in standard form, and compute $F$, $FR$ and the expected time to absorption. **Next:** [[mathematics/05-probability-statistics/06-stochastic-processes/02-continuous-time-stochastic-processes|The Poisson Process]].

## Related
<!-- bite: f1d34e7f-d90b-44ae-9cce-cbc6d560ccb6 -->

- [[mathematics/04-linear-algebra/01-matrices-and-determinants/01-matrices-and-determinants|Matrices and Determinants]]: inverses and determinants
- [[mathematics/05-probability-statistics/06-stochastic-processes/ssg-411-question-bank|SSG 411 question bank]]: the farms and absorbing-chain theory questions
- [[mathematics/05-probability-statistics/index|Probability and Statistics map]]

## About this lesson
<!-- bite: 83227237-5ebd-4f7c-9bf0-700fa7236fa2 -->

**Level:** Intermediate. **Covers:** absorbing states and chains, their properties and examples, standard form, the fundamental matrix, absorption probabilities, expected time to absorption. **Sources:** the SSG 411 class notes and model answers, and the course's past papers.
