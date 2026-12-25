---
id: c882264a-efd4-4f4b-b804-e4f37571a02d
---

# Markov Chains: n-Step Probabilities by Hand

**A Markov chain is a process in which the probability of the next state depends only on the present state, not on how the chain got there.**

## Before you start
<!-- bite: 3313274e-b7c8-4101-95d1-aba1ea892a9d -->

You should have worked through [[mathematics/05-probability-statistics/06-stochastic-processes/02-stochastic-processes-and-the-bernoulli-process|Stochastic Processes and the Bernoulli Process]], and be able to multiply matrices.

After this lesson you will be able to:

1. state the Markov property and define a Markov chain;
2. write the transition matrix from a story or a diagram, and draw the diagram from a matrix;
3. list the properties of a transition matrix;
4. compute $S_k = S_0P^k$ and read $k$-step probabilities from $P^k$.

## What a Markov chain is
<!-- bite: 59c9488e-4d15-4196-9b28-ecbd6602b434 -->

How do you step a process like the car each morning forward in time? With one rule, the **Markov property**. On a finite (or countable) set of states:

$P(X_{n+1} = j \mid X_n = i,\ X_{n-1}, \dots, X_0) = P(X_{n+1} = j \mid X_n = i) = p_{ij}.$

The chain "never looks back": once today's state is known, knowing yesterday's changes nothing about tomorrow. If the $p_{ij}$ do not change with $n$ the chain is **stationary** (time-homogeneous); every chain here is.

## Think of it like this
<!-- bite: 309fbe94-5fff-40ec-a072-d62f3ba51222 -->

Think of a board game where you roll a die and move. Where you go next depends only on the square you stand on and the roll, not on the squares you passed through to get there. A transition matrix is the rule book: for each square, the chance of each next square.

Where it stops matching: a board game has a finish square. Many chains run forever, and where they settle is the next lesson.

## The transition matrix
<!-- bite: 43378a15-5af9-4283-90ae-1e4c92e08f78 -->

Put $p_{ij}$, the probability of moving **from** state $i$ **to** state $j$, in row $i$ and column $j$. Its properties:

1. It is **square**, one row and one column per state.
2. Every entry is a probability: $0 \le p_{ij} \le 1$.
3. **Each row adds to 1**, because from state $i$ the chain must go somewhere.
4. Its powers are transition matrices too: entry $(i, j)$ of $P^k$ is the probability of going from $i$ to $j$ in exactly $k$ steps.

**A warning about convention.** The earlier lesson [[mathematics/05-probability-statistics/06-stochastic-processes/01-markov-chains|Stochastic Processes]] and some books, put "from" in the column, so columns add to 1 and the update is $P\mathbf{x}$. From here on rows are used, as in most exam papers. The two matrices are transposes of each other; just be consistent.

## The transition diagram
<!-- bite: daf968e4-8b4d-44c8-badd-54cb6c61f99a -->

A **transition diagram** draws the same information as a graph. Its three features:

1. **States** are nodes (circles).
2. **Transitions** are arrows from $i$ to $j$, drawn only when $p_{ij} > 0$; a self-loop for $p_{ii} > 0$.
3. **Labels** on the arrows give the probabilities (rates, for continuous-time chains).

The arrows leaving any node add to 1.

## Stepping forward: $S_k = S_0P^k$
<!-- bite: ac3aa297-7077-427b-8e81-8ba9567da00d -->

Write the distribution at step $k$ as a row vector $S_k$ (it adds to 1). One step is a vector-times-matrix product:

$S_1 = S_0P, \qquad S_2 = S_1P = S_0P^2, \qquad S_k = S_0P^k.$

Each entry of $S_{k+1}$ is "probability of being in each state now, times probability of moving to this state, added up". For two states $L, L'$:

$P(L \text{ next}) = P(L)\,p_{LL} + P(L')\,p_{L'L}.$

## Worked example 1: low-risk drivers (2021/22 and 2023/24)
<!-- bite: 547fb9c7-10f4-4703-81c0-e299f42dbfbe -->

**Formula.** $S_1 = S_0P$, $S_2 = S_1P$.

**What we know:** 98% of low-risk drivers ($R$) stay low-risk next year; 78% of drivers not in the low-risk class ($R'$) move into it. This year 90% are low-risk, so $S_0 = [0.9,\ 0.1]$ and

$$
P = \begin{bmatrix} 0.98 & 0.02 \\ 0.78 & 0.22 \end{bmatrix} \quad (\text{rows and columns } R, R').
$$

**What we want:** the probability a random driver is low-risk next year, and the year after.

**Put in the values.**

- Next year: $0.9(0.98) + 0.1(0.78) = 0.882 + 0.078 = \mathbf{0.96}$, so $S_1 = [0.96,\ 0.04]$.
- The year after: $0.96(0.98) + 0.04(0.78) = 0.9408 + 0.0312 = \mathbf{0.972}$, so $S_2 = [0.972,\ 0.028]$.

## Seeing worked example 1
<!-- bite: de44589c-122e-427a-b31a-12e06494a5bc -->

![Left, the two-state diagram: R loops to itself with 0.98 and goes to R' with 0.02; R' goes to R with 0.78 and loops with 0.22. Right, bars of P(low risk) for years 0 to 5: 0.9, 0.96, 0.972, then settling near 0.975.](../../images/ssg411-insurance.svg)

## A shortcut for two states
<!-- bite: ae7a184f-9fb4-46ee-949e-a08b73769d1d -->

For $P = \begin{bmatrix} 1 - a & a \\ b & 1 - b \end{bmatrix}$, the chance of being in state 1 settles at $b/(a + b)$, and its distance from that value shrinks by the factor $1 - a - b$ every step:

$$
P(\text{state 1 after } k \text{ steps}) = \frac{b}{a+b} + \left(P(\text{state 1 now}) - \frac{b}{a+b}\right)(1 - a - b)^k.
$$

It saves multiplying matrices five times; where $b/(a + b)$ comes from is the next lesson.

## Worked example 2: Dell or Gateway after 5 years (2023/24)
<!-- bite: 79e3f943-a2bd-4115-a1f0-a453ad4542c0 -->

**Formula.** Row $i$ of $P^5$ is the distribution after 5 years for someone who starts in state $i$.

**What we know:** each year 10% of Dell owners switch to Gateway and 35% of Gateway owners switch to Dell, so $P = \begin{bmatrix} 0.90 & 0.10 \\ 0.35 & 0.65 \end{bmatrix}$ (Dell, Gateway).

**What we want:** the probability of owning a Dell, and a Gateway, after 5 years.

**Put in the values.** Use the shortcut (or compute $P^5 = P^4P$): $b/(a + b) = 0.35/0.45 = 7/9$, and $(1 - 0.10 - 0.35)^5 = 0.55^5 = 0.0503$.

- Starting as a Dell owner: $P(\text{Dell}) = \tfrac{7}{9} + \tfrac{2}{9}(0.0503) = \mathbf{0.789}$, $P(\text{Gateway}) = \mathbf{0.211}$.
- Starting as a Gateway owner: $P(\text{Dell}) = \tfrac{7}{9} - \tfrac{7}{9}(0.0503) = \mathbf{0.739}$, $P(\text{Gateway}) = \mathbf{0.261}$.

The question does not say where the owner starts, so give both rows of $P^5$.

## Seeing worked example 2
<!-- bite: fbd77b2c-c03b-4a9c-aa3f-6dc35aa76250 -->

![P(owning a Dell) against year, from a Dell start (falling from 1) and a Gateway start (rising from 0). Both approach 7/9; at year 5 they are 0.789 and 0.739.](../../images/ssg411-dell.svg)

## Worked example 3: from a diagram to $M^3$ (2021/22)
<!-- bite: 519ebf3c-3ef6-4aa8-b687-58c80356548a -->

**Formula.** Read each node's outgoing arrows into its row; then $M^2 = MM$, $M^3 = M^2M$.

**What we know:** the diagram has A→A 0.6, A→B 0.2, A→C 0.2; B→A 0.9, B→B 0.02, B→C 0.08; C→A 0.4, C→C 0.6, and no arrow from C to B.

**What we want:** the matrix and its first three powers.

**Put in the values.**

$$
M = \begin{bmatrix} 0.6 & 0.2 & 0.2 \\ 0.9 & 0.02 & 0.08 \\ 0.4 & 0 & 0.6 \end{bmatrix}, \qquad
M^2 = \begin{bmatrix} 0.62 & 0.124 & 0.256 \\ 0.59 & 0.1804 & 0.2296 \\ 0.48 & 0.08 & 0.44 \end{bmatrix}
$$

For example, entry $(1,1)$ of $M^2$ is $0.6(0.6) + 0.2(0.9) + 0.2(0.4) = 0.36 + 0.18 + 0.08 = 0.62$. Then

$$
M^3 = \begin{bmatrix} 0.586 & 0.12648 & 0.28752 \\ 0.6082 & 0.121608 & 0.270192 \\ 0.536 & 0.0976 & 0.3664 \end{bmatrix}.
$$

Check: every row of each power adds to 1.

## Seeing worked example 3
<!-- bite: abc31b02-2e1c-413c-966d-3537522a9b09 -->

![The three-state diagram A, B, C with its arrows and self-loops, beside the transition matrix table. There is no arrow from C to B, so that entry is 0.](../../images/ssg411-three-state.svg)

## Worked example 4: is the 4th item defective? (2021/22 and 2025/26)
<!-- bite: 8c216b2b-77a2-4334-bd71-096dec5e6a15 -->

**Formula.** $P(X_4 = j \mid X_1 = i) = (P^3)_{ij}$: from item 1 to item 4 is **three** steps.

**What we know:** item quality $X_n$ is 0 (good) or 1 (defective), with

$$
P = \begin{bmatrix} 0.99 & 0.01 \\ 0.12 & 0.88 \end{bmatrix}.
$$

**What we want:** $P(X_4 = 1 \mid X_1 = 1)$.

**Put in the values.**

- Row 1 of $P^2$ (from defective): $[0.12(0.99) + 0.88(0.12),\ 0.12(0.01) + 0.88(0.88)] = [0.2244,\ 0.7756]$.
- One more step, landing on defective: $0.2244(0.01) + 0.7756(0.88) = 0.002244 + 0.682528 = \mathbf{0.6848}$.

## Seeing worked example 4
<!-- bite: 213651d1-635d-40ba-9be5-6c314fb14c10 -->

![Left, the two-state item diagram: good (0) loops to itself with 0.99 and goes to defective (1) with 0.01; defective goes to good with 0.12 and loops with 0.88. Right, bars of the probability that an item is defective, starting from a defective first item: 1, 0.88, 0.7756, then 0.6848 at the fourth item, falling toward 1/13 = 0.077.](../../images/ssg411-defective.svg)

## Your turn: a new grocery store
<!-- bite: c5faaebe-271e-488c-ad2f-cafab1e3cbaf -->

Each week 70% of a new store's customers return and 30% go back to the old store; 20% of the old store's customers switch to the new one. At the start 60% use the new store. What share uses it after three weeks?

<details><summary>Check</summary>

$P = \begin{bmatrix} 0.7 & 0.3 \\ 0.2 & 0.8 \end{bmatrix}$, $S_0 = [0.6, 0.4]$. $S_1 = [0.5, 0.5]$, $S_2 = [0.45, 0.55]$, $S_3 = [0.425, 0.575]$: **42.5%**.

</details>

## Common pitfalls
<!-- bite: d4c570a6-ac4c-4f1a-92d9-ea08b028844f -->

1. **Mixing conventions.** If your rows do not add to 1, you have built the column (transposed) matrix; then $S_0P$ is wrong.
2. **Miscounting steps.** Item 1 to item 4 is 3 steps; "next year" is 1 step and "the year after next" is 2.
3. **Multiplying in the wrong order.** With row vectors the vector goes on the left: $S_0P$, not $PS_0$.
4. **Dropping a missing arrow.** No arrow means a 0 in the matrix, and the row must still add to 1.
5. **Copying a number wrongly between lines.** Check each new matrix's rows add to 1 before moving on.

## Check your understanding
<!-- bite: 002b4242-f890-4d16-a334-cacd8fe0f4d0 -->

1. <!-- q: exact id="3da9ad1e-d2d1-49ba-9335-639f4d98a933" answer="0.825" sigfigs="3" -->
   Drivers in the low-risk class stay there next year with probability 0.9; drivers outside it move in with probability 0.6. This year half of all drivers are low-risk. What is the probability a driver is low-risk two years from now?

   <details><summary>Answer</summary>

   $S_1$: $0.5(0.9) + 0.5(0.6) = 0.75$. $S_2$: $0.75(0.9) + 0.25(0.6) = 0.675 + 0.15 = 0.825$.

   </details>

2. <!-- q: mcq id="81a92376-83a8-4f0a-95be-7c1a414cf88b" -->
   Which of these is always true of a transition matrix in the row convention?

   - [ ] each column adds to 1
   - [x] each row adds to 1
   - [ ] the diagonal entries are the largest
   - [ ] it is symmetric

   <details><summary>Answer</summary>

   Each row is the distribution of the next state from one state, so it adds to 1.

   </details>

3. <!-- q: exact id="d07e6064-7a01-45da-bdc8-fd0e87e7a9a9" answer="0.68" sigfigs="2" -->
   For $T = \begin{bmatrix} 0 & 0.7 & 0.3 \\ 0.8 & 0 & 0.2 \\ 0.4 & 0.6 & 0 \end{bmatrix}$ (2021/22), what is entry $(1,1)$ of $T^2$?

   <details><summary>Answer</summary>

   $0(0) + 0.7(0.8) + 0.3(0.4) = 0.56 + 0.12 = 0.68$. The whole square is $\begin{bmatrix} 0.68 & 0.18 & 0.14 \\ 0.08 & 0.68 & 0.24 \\ 0.48 & 0.28 & 0.24 \end{bmatrix}$.

   </details>

4. <!-- q: exact id="8b851283-2f52-4c12-adc5-968d425395d7" answer="0.25" sigfigs="2" -->
   Mice choose path A or B each day: of those on A, 30% take A next day; of those on B, 20% switch to A. On Monday half take each path. What fraction takes path A on Tuesday?

   <details><summary>Answer</summary>

   $0.5(0.3) + 0.5(0.2) = 0.25$, so 25% on A and 75% on B.

   </details>

## Before moving on
<!-- bite: c808ac79-dcc4-4255-9579-171c4d9a1752 -->

You can build a transition matrix and diagram and step a chain forward by hand. **Next:** [[mathematics/05-probability-statistics/06-stochastic-processes/04-steady-state-and-regular-chains|The Steady State and Regular Chains]].

## Related
<!-- bite: 080a6ab0-36da-4e34-80dc-9bd88c08a1fb -->

- [[mathematics/04-linear-algebra/06-eigenvalues/01-eigenvalues-and-eigenvectors|Eigenvalues and eigenvectors]]: why the gap shrinks by 0.55 a year (the second eigenvalue)
- [[mathematics/05-probability-statistics/06-stochastic-processes/ssg-411-question-bank|SSG 411 question bank]]: every n-step question from the past papers
- [[mathematics/05-probability-statistics/index|Probability and Statistics map]]

## About this lesson
<!-- bite: a2a36dc7-c9c7-4721-a131-7aabfc748a26 -->

**Level:** Intermediate. **Covers:** the Markov property, transition matrices and their properties, transition diagrams, $S_k = S_0P^k$, $k$-step probabilities. **Sources:** the SSG 411 class notes, a Markov-chain practice quiz used in the course, and the course's past papers.
