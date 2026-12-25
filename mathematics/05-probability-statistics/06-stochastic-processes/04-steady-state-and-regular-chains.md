---
id: c1e52201-e09f-4e3b-bcd0-2d31a31999d2
---

# The Steady State and Regular Chains

**A steady state of a Markov chain is a distribution $\pi$ that one more step leaves unchanged: $\pi P = \pi$.**

## Before you start
<!-- bite: 57d286fd-aa65-45c7-a951-0916c18795dc -->

You should have worked through [[mathematics/05-probability-statistics/06-stochastic-processes/03-markov-chains-n-step-by-hand|Markov Chains: n-Step Probabilities by Hand]], and be able to solve two linear equations in two unknowns.

After this lesson you will be able to:

1. define a regular chain, and test a matrix for regularity;
2. define irreducible and aperiodic, and tell finite from infinite chains;
3. solve $\pi P = \pi$, $\sum \pi_i = 1$ for 2 and 3 states;
4. list the properties of a steady state and use it for long-run averages.

## What a steady state is
<!-- bite: eb9bab27-e3a5-4765-afd4-7ad3d53e904b -->

Push a chain forward long enough and, for most chains, the distribution stops changing. How do you find where it settles without multiplying matrices forever? Solve for the row vector $\pi$ (also called the **stationary** or **equilibrium distribution**):

$\pi P = \pi, \qquad \pi_1 + \pi_2 + \dots + \pi_r = 1, \qquad \pi_i \ge 0.$

If the chain starts in $\pi$ it stays in $\pi$ forever. For a regular chain, $S_0P^k \to \pi$ from **every** start, so $\pi_i$ is also the long-run fraction of time spent in state $i$.

## Think of it like this
<!-- bite: bcd19e50-a565-49ca-af7e-9c7c2e2c3b16 -->

Think of a market where traders move between stalls all day. Each minute some people leave a stall and others arrive, but after a while the crowd at each stall stays about the same size, because as many walk in as walk out. The people keep moving; the numbers stop changing. That balance is the steady state.

Where it stops matching: a real market empties in the evening. A Markov chain's rules never change, so its balance holds forever.

## Three properties of a steady state
<!-- bite: f9550b9f-9c45-48c6-afb7-e372b27d95b0 -->


1. **Stationarity:** the distribution is the same at every step.
2. **Independence of the start:** for a regular chain every row of $P^k$ tends to $\pi$, so the initial state is forgotten.
3. **Balance:** in each state, the probability flowing in equals the probability flowing out: $\sum_{i \ne j} \pi_i p_{ij} = \pi_j(1 - p_{jj})$.

## Regular chains
<!-- bite: 76e7fffa-9f6c-41af-a4ba-9e6c5cb1f852 -->

A chain is **regular** if some power $P^n$ has **every entry strictly positive**: after $n$ steps you can be anywhere from anywhere.

Properties of a regular chain:

1. It has a **unique** steady state $\pi$, with every $\pi_i > 0$.
2. $P^n$ converges to the matrix whose rows are all $\pi$.
3. $S_0P^n \to \pi$ from any start.
4. It has **no absorbing states** and is ergodic (time averages equal $\pi$).

A matrix can contain zeros and still be regular. $T = \begin{bmatrix} 0 & 0.7 & 0.3 \\ 0.8 & 0 & 0.2 \\ 0.4 & 0.6 & 0 \end{bmatrix}$ has zeros on its diagonal, but $T^2$ is all positive, so it is regular. $\begin{bmatrix} 0 & 1 \\ 1 & 0 \end{bmatrix}$ is not: its powers flip between itself and $I$ forever.

## Irreducible, aperiodic, finite and infinite
<!-- bite: ac1ed39a-2ef2-4bc9-b22c-210481f9b96f -->

- **Irreducible:** every state can be reached from every other (perhaps in several steps). In the diagram, you can follow arrows from any node to any node.
- **Aperiodic:** returns to a state are not locked to multiples of some $d > 1$. A self-loop with positive probability makes a state aperiodic at once.
- A **finite** chain that is irreducible and aperiodic is regular, so it has a unique steady state.

**Finite against infinite state chains** (2025/26 Q2a):

| | Finite-state chain | Infinite-state chain |
| :--- | :--- | :--- |
| States | A finite list | Countably many, such as $0, 1, 2, \dots$ |
| Description | A finite square matrix | A rule, or an infinite matrix |
| Examples | Weather, brand choice, machine OK/faulty | Queue length, random walk on the integers |
| Long run | Irreducible means a unique steady state exists | States can be transient or null recurrent; a steady state may not exist (a symmetric random walk wanders off) |

## Two states: a formula
<!-- bite: 0ec9cb27-0995-4cb1-b4ba-392c81953c37 -->

For $P = \begin{bmatrix} 1 - a & a \\ b & 1 - b \end{bmatrix}$ the balance equation is "flow from 1 to 2 equals flow from 2 to 1": $\pi_1 a = \pi_2 b$. With $\pi_1 + \pi_2 = 1$:

$\pi_1 = \frac{b}{a + b}, \qquad \pi_2 = \frac{a}{a + b}.$

A classic case is an **ON/OFF switch**: if it goes from 0 to 1 with probability $a$ and from 1 to 0 with probability $b$, its stationary distribution is $\nu = \left(\frac{b}{a+b}, \frac{a}{a+b}\right)$, whatever $\nu_0$ was.

## Worked example 1: Dell and Gateway in the long run (2023/24)
<!-- bite: 0afe492f-1461-474e-880e-3c1179dadbc4 -->

**Formula.** $\pi_{\text{Dell}} = b/(a + b)$.

**What we know:** $a = 0.10$ (Dell to Gateway), $b = 0.35$ (Gateway to Dell).

**What we want:** the steady state.

**Put in the values.** $\pi_{\text{Dell}} = 0.35/0.45 = \mathbf{7/9 = 0.778}$ and $\pi_{\text{Gateway}} = 0.10/0.45 = \mathbf{2/9 = 0.222}$. In the long run about 78% own a Dell, which is where both curves of the 5-year picture were heading.

## Seeing worked example 1
<!-- bite: 096469c9-559a-44e7-8aca-cdef1fe3a4cd -->

![Left, the Dell and Gateway diagram: Dell stays with 0.90 and switches to Gateway with 0.10; Gateway switches to Dell with 0.35 and stays with 0.65. Right, bars of the long-run shares: Dell 7/9 and Gateway 2/9. The flow across balances, because 7/9 times 0.10 equals 2/9 times 0.35.](../../images/ssg411-dell-steady.svg)

## Three states: the method
<!-- bite: db531cd1-5c29-46a3-b69f-9d32f22f7d56 -->

Write out $\pi P = \pi$ column by column. You get three equations, but they are **dependent** (any two imply the third), so:

1. Keep two of the balance equations and **drop one**.
2. Set one unknown to 1 temporarily (or use $\sum \pi_i = 1$ straight away).
3. Solve the two equations, then **divide by the total** so the entries add to 1.

Always check the answer against the equation you dropped.

## Worked example 2: Island of Joy weather (2021/22 and 2023/24)
<!-- bite: 8c1dc3ce-02c4-43b8-9972-5b198d22a2ec -->

**Formula.** $\pi P = \pi$, $\pi_S + \pi_C + \pi_R = 1$.

**What we know:** from sunny the next day is sunny, cloudy, rainy with 0.70, 0.10, 0.20; from cloudy 0.50, 0.25, 0.25; from rainy 0.40, 0.30, 0.30.

**What we want:** how often it is sunny, cloudy and rainy in the long run.

**Put in the values.** The cloudy and rainy columns give

$$
\pi_C = 0.10\pi_S + 0.25\pi_C + 0.30\pi_R, \qquad \pi_R = 0.20\pi_S + 0.25\pi_C + 0.30\pi_R.
$$

Set $\pi_S = 1$: $0.75\pi_C - 0.30\pi_R = 0.10$ and $-0.25\pi_C + 0.70\pi_R = 0.20$. Solving, $\pi_C = 13/45$ and $\pi_R = 7/18$. The total is $1 + 13/45 + 7/18 = 151/90$, so dividing through:

$$
\pi = \left(\tfrac{90}{151},\ \tfrac{26}{151},\ \tfrac{35}{151}\right) = (\mathbf{0.596},\ \mathbf{0.172},\ \mathbf{0.232}).
$$

Sunny about 60% of days, cloudy 17%, rainy 23%.

## Seeing worked example 2
<!-- bite: 6fc5620b-b682-4ff0-9a21-83f710722b4c -->

![Left, the weather diagram with states S, C, R and all nine arrows. Right, the probabilities of sunny, cloudy and rainy day by day from a sunny start; they level off at 0.596, 0.172 and 0.232 within about four days.](../../images/ssg411-weather.svg)

Check the answer with the dropped (sunny) equation, scaled by 151: $0.70(90) + 0.50(26) + 0.40(35) = 63 + 13 + 14 = 90$. ✓

## Worked example 3: irreducible, aperiodic and the steady state (2025/26)
<!-- bite: 0baebbbf-249b-4fb3-b4b8-c9956496467b -->

**Formula.** $\pi P = \pi$, $\sum \pi_i = 1$.

**What we know:** the diagram on $S_1, S_2, S_3$ gives $P = \begin{bmatrix} 0.2 & 0.1 & 0.7 \\ 0.4 & 0.1 & 0.5 \\ 0.3 & 0.4 & 0.3 \end{bmatrix}$.

**What we want:** (i) is the chain irreducible and aperiodic? (ii) its steady state.

**Put in the values.**

- (i) All off-diagonal entries are positive: **irreducible**. Every state has a self-loop: **aperiodic**.
- (ii) Keep the $S_1$ and $S_2$ columns: $\pi_1 = 0.2\pi_1 + 0.4\pi_2 + 0.3\pi_3$ and $\pi_2 = 0.1\pi_1 + 0.1\pi_2 + 0.4\pi_3$. Setting $\pi_3 = 1$ gives $0.8\pi_1 - 0.4\pi_2 = 0.3$ and $-0.1\pi_1 + 0.9\pi_2 = 0.4$, so $\pi_1 = 43/68$ and $\pi_2 = 35/68$. Dividing by the total $146/68$:

$$
\pi = \left(\tfrac{43}{146},\ \tfrac{35}{146},\ \tfrac{68}{146}\right) = (\mathbf{0.2945},\ \mathbf{0.2397},\ \mathbf{0.4658}).
$$

## Seeing worked example 3
<!-- bite: b383207a-36ac-4d3b-b2f6-b03e46a3755d -->

![Left, the diagram of the 2025/26 chain: every pair of states joined both ways and every state has a self-loop. Right, bars of the steady state: 43/146, 35/146 and 68/146.](../../images/ssg411-regular.svg)

## Worked example 4: long-run cost per step (2025/26)
<!-- bite: c864b2a7-37c5-4a30-a914-0eade680ce24 -->

**Formula.** Long-run average of $c(X_n)$ $= \sum_i \pi_i c_i$.

**What we know:** a chain on $\{1, 2, 3\}$ has $\pi = (0.2, 0.5, 0.3)$; a visit costs 4, 1 and 6 units.

**What we want:** the long-run expected cost per step.

**Put in the values.** $0.2(4) + 0.5(1) + 0.3(6) = 0.8 + 0.5 + 1.8 = \mathbf{3.1}$ units per step. This is why the steady state matters: it turns a random process into an average you can budget for.

## Seeing worked example 4
<!-- bite: 18274702-8b33-4459-8e27-ac820a18c578 -->

![Bars of the long-run shares 0.2, 0.5 and 0.3 for states 1, 2 and 3. Beside them, bars of each share times its cost: 0.8, 0.5 and 1.8 units. The three contributions add to 3.1 units per step.](../../images/ssg411-longrun-cost.svg)

## Your turn: three car makers (2024/25)
<!-- bite: 0471e304-ae9c-4bad-b100-93302910978d -->

GM keeps 85% of its customers, loses 10% to Ford and 5% to Chrysler. Ford keeps 80%, loses 10% to GM and 10% to Chrysler. Chrysler keeps 60%, loses 25% to GM and 15% to Ford. Find the long-run market shares.

<details><summary>Check</summary>

$P = \begin{bmatrix} 0.85 & 0.10 & 0.05 \\ 0.10 & 0.80 & 0.10 \\ 0.25 & 0.15 & 0.60 \end{bmatrix}$. Solving gives $\pi = (26/53,\ 19/53,\ 8/53) = (0.491,\ 0.358,\ 0.151)$: GM 49.1%, Ford 35.8%, Chrysler 15.1%.

</details>

## Common pitfalls
<!-- bite: a4cf8803-e1ad-4c07-9303-552389272598 -->

1. **Keeping all three balance equations and no sum condition.** They are dependent; without $\sum \pi_i = 1$ there are infinitely many answers (any multiple works).
2. **Reading rows as columns** when writing $\pi P = \pi$. The equation for $\pi_j$ uses **column** $j$ of $P$: everything flowing into $j$.
3. **Calling a chain irregular because $P$ has zeros.** Check a power: $P^2$ or $P^3$ may be all positive.
4. **Copying an entry wrongly.** One slip changes everything; check the result against the dropped equation and that it adds to 1.
5. **Claiming a steady state for a chain with absorbing states.** It is not regular; the long run there is absorption, which is the next lesson.

## Check your understanding
<!-- bite: 3ee2ed9e-1482-406c-830f-4423c1dd4c10 -->

1. <!-- q: exact id="b18d9293-7878-419a-a447-23dc7d137a0e" answer="0.8" sigfigs="1" -->
   Each day a machine is working or broken. A working machine breaks by the next day with probability 0.1; a broken one is fixed by the next day with probability 0.4. What fraction of days is it working in the long run?

   <details><summary>Answer</summary>

   $b/(a + b) = 0.4/(0.1 + 0.4) = 0.8$.

   </details>

2. <!-- q: exact id="532749d5-3f7e-42ee-bbf0-3987a2dd78ad" answer="3.1" sigfigs="2" -->
   With $\pi = (0.2, 0.5, 0.3)$ and costs 4, 1, 6 per visit, what is the long-run cost per step?

   <details><summary>Answer</summary>

   $0.8 + 0.5 + 1.8 = 3.1$.

   </details>

3. <!-- q: mcq id="d7a1c80d-f81b-44db-b832-db5eda046038" -->
   Which matrix is regular?

   - [ ] $\begin{bmatrix} 0 & 1 \\ 1 & 0 \end{bmatrix}$
   - [ ] $\begin{bmatrix} 1 & 0 \\ 0.5 & 0.5 \end{bmatrix}$
   - [x] $\begin{bmatrix} 0 & 1 \\ 0.5 & 0.5 \end{bmatrix}$
   - [ ] $\begin{bmatrix} 1 & 0 \\ 0 & 1 \end{bmatrix}$

   <details><summary>Answer</summary>

   Its square is $\begin{bmatrix} 0.5 & 0.5 \\ 0.25 & 0.75 \end{bmatrix}$, all positive. The first flips forever, and the second and fourth have absorbing states.

   </details>

4. <!-- q: exact id="7c96d5a6-edf4-46eb-86cb-ea7e1e51072d" answer="0.6" sigfigs="1" -->
   An ON/OFF switch goes from OFF to ON with probability 0.2 and from ON to OFF with probability 0.3 each step. What is the long-run probability it is OFF?

   <details><summary>Answer</summary>

   $b/(a + b) = 0.3/0.5 = 0.6$.

   </details>

5. <!-- q: open id="d5ca7818-da54-443a-aef8-68a14a4f2030" -->
   Why can a symmetric random walk on all the integers have no steady state, while a finite irreducible chain always has one?

   <details><summary>Answer</summary>

   On infinitely many states the probability spreads out forever, so no fixed distribution can hold it: every state's long-run probability is 0, and zeros cannot add to 1. A finite chain cannot spread out forever, so an irreducible one settles on a unique steady state.

   </details>

## Before moving on
<!-- bite: 71f55dbc-5ef2-4ffc-928f-3dc88954ebd5 -->

You can test regularity, solve steady states by hand, and use them for long-run averages. **Next:** [[mathematics/05-probability-statistics/06-stochastic-processes/05-absorbing-chains|Absorbing Markov Chains]].

## Related
<!-- bite: 48e66b94-c3ff-4300-b139-4ad7d3dc5abf -->

- [[mathematics/05-probability-statistics/06-stochastic-processes/01-markov-chains|Stochastic Processes]]: the steady state as an eigenvector, and how fast a chain forgets its start
- [[mathematics/05-probability-statistics/06-stochastic-processes/ssg-411-question-bank|SSG 411 question bank]]: all the steady-state questions, with answers
- [[mathematics/05-probability-statistics/index|Probability and Statistics map]]

## About this lesson
<!-- bite: 601f9024-e2a9-4819-b0c5-932b3f7a8f68 -->

**Level:** Intermediate. **Covers:** steady state and its properties, regular chains, irreducible and aperiodic chains, finite and infinite state chains, two-state formula, solving 3-state steady states, long-run cost. **Sources:** the SSG 411 class notes and model answers, the 2024/25 marking guide, and the course's past papers.
