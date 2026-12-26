---
id: 15c3c8a5-b409-49e5-9312-e2fbfebd6779
---

# Stochastic Processes and the Bernoulli Process

**A stochastic process is a family of random variables $X(t)$, one for each moment $t$: a model of something that changes by chance over time.**

## Before you start
<!-- bite: cacd87bb-6965-423d-a469-2bb86305db14 -->

You should have worked through [[mathematics/05-probability-statistics/06-stochastic-processes/01-markov-chains|Stochastic Processes]] and know the binomial distribution from [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions|Random Variables and Distributions]].

After this lesson you will be able to:

1. define a stochastic process, its index set and its state space;
2. classify a process as discrete or continuous in time and in state, with an example of each;
3. state the Bernoulli process, its pmf, mean and variance;
4. answer "first failure" (geometric) and "how many in n trials" (binomial) questions about it.

## What a stochastic process is
<!-- bite: 90d331ec-a9fd-46ee-9e56-a942af5e51a8 -->

[[mathematics/05-probability-statistics/06-stochastic-processes/01-markov-chains|Stochastic Processes]] gave the big picture. How do you describe one precisely enough to compute probabilities about its future? Write it as $\{X(t),\ t \in T\}$ and name two sets.

- The **index set** $T$ is the set of times. If it is $\{0, 1, 2, \dots\}$ we write $X_n$ and call the process **discrete-time**; if it is an interval such as $[0, \infty)$ the process is **continuous-time**.
- The **state space** $S$ is the set of values $X(t)$ can take. It can be a short list (OK, faulty), a count $\{0, 1, 2, \dots\}$, or the real line.

**Random function** is another name for the same thing. An ordinary function, such as $y = 2t$, gives a number for each $t$, and always the same one. A random function gives a **random variable** for each $t$. The wind force on a bridge through a day is one: at 3 p.m. there will be some force, but nobody can say in advance which. Measure on another day, and you get another curve.

## Think of it like this
<!-- bite: 8881cca1-245c-41f3-a897-4ffa959c31d5 -->

Think of the number of passengers on a danfo bus through the day. At each moment there is one number, and you cannot say in advance what it will be. The whole day's list of numbers is one run of the process. Tomorrow's run will be different, but it follows the same rules of chance.

Where it stops matching: a passenger count is one kind of process, a whole number watched all the time. Others are read only once a day, or take any real value, as the four types below show.

## An example: the car each morning
<!-- bite: e2418381-5ab7-439b-9a48-df3051cf8b3f -->

Each morning you record whether a car is *Faulty* (the ignition does not work) or *OK*. The state space is $\{\text{OK}, \text{Faulty}\}$ and the index set is the mornings $n = 0, 1, 2, \dots$, so this is a discrete-time process: the state is only registered once a day, not continuously.

## The four types
<!-- bite: e1fe7f86-0055-4654-8350-790cd4af561a -->

Crossing the two choices gives four types.

| | Discrete state | Continuous state |
| :--- | :--- | :--- |
| **Discrete time** | A Markov chain: machine OK/slow/faulty each morning; a random walk | Closing share price each day; daily rainfall |
| **Continuous time** | The Poisson process: number of customers so far; queue length | Brownian motion; room temperature read by a sensor |

Named processes sit inside this grid:

- **Random walk:** discrete time; each step adds an independent random amount (often $\pm 1$).
- **Markov process:** the future depends only on the current state, not on the path that led there.
- **Poisson process:** continuous time, counts events that happen independently at a constant average rate.
- **Bernoulli process:** discrete time, each step is an independent success/failure trial (below).

## Seeing the four types
<!-- bite: b2ec7ef0-2d8c-4567-a866-d5b442b40688 -->

![Four panels. Discrete time and discrete state: dots at whole days, each on OK, Slow or Faulty. Discrete time and continuous state: dots at whole days at any price level. Continuous time and discrete state: a staircase that jumps up by one at random moments. Continuous time and continuous state: a wiggly continuous line of temperature.](../../images/ssg411-process-types.svg)

Dots mean the process only exists at whole steps; a line means it exists at every instant. Levels you can list (OK, Slow, Faulty; 0, 1, 2, ...) mean a discrete state; any real value means a continuous one.

## Five more words
<!-- bite: 7c915d7c-b6e2-477a-97aa-4241356ad005 -->

- **State space:** the set of all values the process can take.
- **Transition probability:** the probability of moving from one state to another in one step.
- **Stationarity:** the probability law does not change with time; shifting the clock changes nothing.
- **Ergodicity:** long-run averages along one realisation equal averages over the distribution, so one long run tells you the statistics.
- **Discrete-time stochastic process:** $\{X(n),\ n = 0, 1, 2, \dots\}$, observed at separate instants; for example stock prices, population size or queue length counted each day.

## The Bernoulli process
<!-- bite: 751597f2-fec7-4324-a847-6fd03e51e379 -->

A **Bernoulli process** is a sequence $X_1, X_2, X_3, \dots$ of independent trials, each a success ($X = 1$) with the same probability $p$, or a failure ($X = 0$) with probability $q = 1 - p$.

**Formula.** One trial has pmf $P(X = k) = p^k(1 - p)^{1-k}$ for $k \in \{0, 1\}$, so

$E[X] = p, \qquad \operatorname{Var}(X) = p(1 - p).$

Two questions about the same sequence give the two distributions you already know:

- **How many successes in $n$ trials?** Binomial: $P(Y = y) = \binom{n}{y}p^y q^{n-y}$.
- **On which trial does the first success come?** Geometric: $P(K = k) = q^{k-1}p$ for $k = 1, 2, \dots$, with mean $1/p$.

"Success" is just the event you are counting; in a reliability question it is usually a failure.

## Worked example 1: a label-cutting machine (2025/26)
<!-- bite: 6101d6fb-2285-4f9a-9e0a-6791d8570015 -->

**Formula.** No failure in $n$ independent uses: $q^n$. First failure at use $k$: $q^{k-1}p$.

**What we know:** a label-cutting machine fails with probability $p = 0.1$ on each use, independently.

**What we want:** (i) the probability of no failure in 6 uses; (ii) the probability that the first failure happens at the 4th use.

**Put in the values.**

- (i) All six uses must succeed: $0.9^6 = \mathbf{0.5314}$.
- (ii) Three good uses, then a failure: $0.9^3 \times 0.1 = 0.729 \times 0.1 = \mathbf{0.0729}$.

On average the first failure comes at use $1/0.1 = 10$.

## Worked example 2: tagged order forms (2024/25)
<!-- bite: 9f12243c-d19b-4714-9e38-7ff76f8cb1d0 -->

**Formula.** $P(Y < 3) = P(0) + P(1) + P(2)$ with $Y \sim \text{binomial}(4, 0.1)$.

**What we know:** each order form is tagged with probability 0.1, independently; we take a sample of four.

**What we want:** the probability that fewer than three are tagged.

**Put in the values.**

- $P(0) = 0.9^4 = 0.6561$
- $P(1) = 4(0.1)(0.9)^3 = 0.2916$
- $P(2) = 6(0.1)^2(0.9)^2 = 0.0486$
- $P(Y < 3) = 0.6561 + 0.2916 + 0.0486 = \mathbf{0.9963}$

## Seeing worked examples 1 and 2
<!-- bite: f4c19433-8057-4605-a1b8-56411a9e09b3 -->

![Left, the geometric pmf for p = 0.1: bars falling by a factor of 0.9 each use, with the bar at k = 4 highlighted at 0.0729. Right, the binomial pmf for 4 trials and p = 0.1: bars at 0, 1 and 2 highlighted, adding to 0.9963.](../../images/ssg411-bernoulli.svg)

## Your turn: a test rig
<!-- bite: df2a97da-dcad-4b3e-8ebd-1eb4c76707de -->

Each item on a test rig passes with probability 0.8, independently. Find the probability that the first item to fail is the 3rd, and the probability that the first 5 items all pass.

<details><summary>Check</summary>

First fail at the 3rd: $0.8^2 \times 0.2 = 0.128$. All five pass: $0.8^5 = 0.32768$.

</details>

## Common pitfalls
<!-- bite: 4dfb4952-d22f-4b98-b08b-1294de986d4e -->

1. **Calling a process continuous because its values are.** "Continuous-time" is about the index set (when you look), not the state space (what you see).
2. **Forgetting the failures before the first success.** The first failure at use 4 needs three successes first: $q^3p$, not $p$ alone.
3. **"Fewer than three" read as "at most three".** Fewer than three is $0, 1, 2$.
4. **Using the Bernoulli model when trials are not independent or $p$ drifts,** for instance a blade that wears out. Then the failure probability rises from use to use and the geometric answer is wrong.

## Check your understanding
<!-- bite: c96b3914-d1b2-4e51-923a-fd9c789e9181 -->

1. <!-- q: mcq id="684e1358-cd2f-41c8-b7b7-c0a584501557" -->
   A sensor records the number of cars in a car park at every instant. What type of process is this?

   - [ ] discrete time, discrete state
   - [ ] discrete time, continuous state
   - [x] continuous time, discrete state
   - [ ] continuous time, continuous state

   <details><summary>Answer</summary>

   It is read at every instant (continuous time) and the count takes whole-number values (discrete state).

   </details>

2. <!-- q: exact id="44019e2f-e3c8-48ec-a3dd-ef7676b9bdbc" answer="0.5314" sigfigs="4" -->
   A machine fails with probability 0.1 per use. What is the probability of no failure in 6 uses?

   <details><summary>Answer</summary>

   $0.9^6 = 0.5314$.

   </details>

3. <!-- q: exact id="37f5900a-3d17-4422-80b5-f5ca833a8bb6" answer="0.09" sigfigs="2" -->
   What is the variance of one Bernoulli trial with $p = 0.1$?

   <details><summary>Answer</summary>

   $p(1 - p) = 0.1 \times 0.9 = 0.09$.

   </details>

4. <!-- q: open id="1ef109bf-e28b-4881-9916-a9e21268c8ea" -->
   Why is the car-recording example a discrete-time process even though time itself flows continuously?

   <details><summary>Answer</summary>

   The state is only registered once each morning, so the index set is the list of mornings $0, 1, 2, \dots$. What matters is when the process is observed or defined, not how real time passes.

   </details>

## Before moving on
<!-- bite: 59c674a0-003f-4112-9660-5f9481f1658d -->

You can define and classify stochastic processes and answer Bernoulli-process questions. **Next:** [[mathematics/05-probability-statistics/06-stochastic-processes/03-markov-chains-n-step-by-hand|Markov Chains: n-Step Probabilities by Hand]].

## Related
<!-- bite: 3061c8ac-7178-4a65-aefe-f9529b00d43d -->

- [[mathematics/05-probability-statistics/06-stochastic-processes/06-continuous-time-stochastic-processes|The Poisson Process]]: the continuous-time counterpart of the Bernoulli process
- [[mathematics/05-probability-statistics/06-stochastic-processes/ssg-411-question-bank|SSG 411 question bank]]: the short-note and Bernoulli questions from the past papers
- [[mathematics/05-probability-statistics/index|Probability and Statistics map]]

## About this lesson
<!-- bite: 366348d8-d84c-4b3d-af2e-c6bc22e6900e -->

**Level:** Intermediate. **Covers:** stochastic processes, index set and state space, the four types, short-note definitions, the Bernoulli process, geometric and binomial questions. **Sources:** the SSG 411 class notes and model answers, and the course's past papers.
