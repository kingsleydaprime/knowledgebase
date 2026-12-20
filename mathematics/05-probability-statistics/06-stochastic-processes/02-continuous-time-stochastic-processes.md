---
id: 974ffbbf-6685-429f-ac83-44ffedce96c0
---

# Continuous-Time Stochastic Processes: the Poisson Process

**A Poisson process counts events that happen one at a time, at random moments, independently of each other, at a constant average rate $\lambda$.**

## Before you start
<!-- bite: 049bf7d8-2ff7-4a58-a2a5-4581dc1d0b44 -->

You should have worked through [[mathematics/05-probability-statistics/06-stochastic-processes/01d-absorbing-chains|Absorbing Markov Chains]], and know the Poisson and exponential distributions from [[mathematics/05-probability-statistics/04-random-variables-and-distributions/01-distributions|Random Variables and Distributions]].

After this lesson you will be able to:

1. define a counting process, independent increments and the Poisson process;
2. state the three equivalent characterisations of a Poisson process;
3. compute probabilities of counts in one interval and in disjoint intervals;
4. find the distribution of the time of the $n$th event, and derive $E[X^2] = \lambda^2 + \lambda$;
5. describe the non-stationary and Markov-modulated batch Poisson processes.

## What a Poisson process counts
<!-- bite: 6117df5d-8280-46be-a5d6-34960a53ddd5 -->

Customers walk into a shop, calls reach a switchboard, accidents happen on a site: at random moments, any time of day, not at fixed steps. How do you model the count of such events? Start with a **counting process**: $N(t)$ is the number of events in $(0, t]$. It starts at 0, takes whole-number values and only ever steps up. The number in an interval $(t_1, t_2]$ is the increment $N(t_2) - N(t_1)$.

It has **independent increments** if the counts in non-overlapping intervals are independent: what happened between 10:00 and 10:20 tells you nothing about 10:20 to 11:00.

## Think of it like this
<!-- bite: 09cf8631-ad54-4133-af85-12561f1518f0 -->

Think of raindrops landing on one roof tile during steady rain. You cannot say when the next drop will land, but each minute brings about the same number, and the drops in one minute tell you nothing about the next. That is a Poisson process: random moments, a steady average rate, no memory.

Where it stops matching: real rain gets heavier and lighter. A Poisson process keeps $\lambda$ fixed; the non-stationary version at the end of this lesson lets it change.

## The Poisson process
<!-- bite: 705452d9-e5e1-492d-a1a9-ca92e2de6583 -->

$\{N(t), t \ge 0\}$ is a **Poisson process with rate $\lambda > 0$** if

1. $N(0) = 0$;
2. it has independent increments;
3. the count in any interval of length $t$ is Poisson with mean $\lambda t$:

$P\big(N(s + t) - N(s) = n\big) = \frac{e^{-\lambda t}(\lambda t)^n}{n!}, \qquad n = 0, 1, 2, \dots$

$\lambda$ is the **arrival rate**: the mean number of events per unit time. The model fits when events come from a large population of independent sources, each unlikely to act at any moment: customers arriving at a store, cars at an intersection, calls at an exchange. Two events never happen at exactly the same instant.

## Three equivalent descriptions
<!-- bite: 380bc9ef-33db-48d5-ac44-69983d9ebcf0 -->

Any one of these implies the other two:

1. **Pure birth:** in a tiny interval $dt$ there is one arrival with probability $\lambda\,dt$ and none otherwise, independently of everything outside it.
2. **Poisson counts:** the count in an interval of length $t$ is Poisson$(\lambda t)$, and counts in non-overlapping intervals are independent.
3. **Exponential gaps:** the times between events $T_1, T_2, \dots$ are independent exponentials with rate $\lambda$: $P(T > t) = e^{-\lambda t}$, mean $1/\lambda$.

**Why 1 gives 2.** Let $G_t(z) = E\big[z^{N(t)}\big]$. In the next $dt$ there are 0 arrivals (probability $1 - \lambda\,dt$) or 1 (probability $\lambda\,dt$), independently, so

$G_{t+dt}(z) = G_t(z)\big[(1 - \lambda\,dt) + \lambda\,dt\,z\big] \;\Rightarrow\; \frac{dG_t}{dt} = \lambda(z - 1)G_t.$

With $G_0 = 1$ this solves to $G_t(z) = e^{\lambda t(z-1)}$, which is the generating function of a Poisson$(\lambda t)$ count.

## Worked example 1: injuries in a week (2021/22 and 2023/24)
<!-- bite: 43eabe2d-4a88-4c82-9cb5-615ebde33730 -->

**Formula.** $P(X < 2) = P(0) + P(1) = e^{-\lambda}(1 + \lambda)$.

**What we know:** injuries per week at a smart-chip factory are Poisson with $\lambda = 0.5$.

**What we want:** the probability of fewer than two accidents in a week.

**Put in the values.** $e^{-0.5}(1 + 0.5) = 0.6065 \times 1.5 = \mathbf{0.9098}$.

## Worked example 2: ice-cream packs (2021/22, 2023/24, 2025/26)
<!-- bite: 0f4f6d8b-96d0-4e5d-9ed4-28bbae254ae7 -->

**Formula.** $P(X = k) = e^{-\lambda}\lambda^k/k!$; rescale $\lambda$ to the interval.

**What we know:** weekly sales of ice-cream packs are Poisson with $\lambda = 3$.

**What we want:** the probability of selling (i) at least 3 in a week; (ii) at most 7 in a week; (iii) more than 20 in a month.

**Put in the values.**

- (i) $P(X \ge 3) = 1 - e^{-3}\left(1 + 3 + \tfrac{9}{2}\right) = 1 - 8.5e^{-3} = \mathbf{0.5768}$.
- (ii) $P(X \le 7) = e^{-3}\sum_{k=0}^{7} 3^k/k! = \mathbf{0.9881}$.
- (iii) Take a month as 4 weeks, so $\lambda = 12$: $P(X > 20) = 1 - \sum_{k=0}^{20} e^{-12}12^k/k! = \mathbf{0.0116}$.

State the month assumption in your answer; with $4\tfrac{1}{3}$ weeks ($\lambda = 13$) the answer changes.

## Seeing worked example 2
<!-- bite: 15088257-a54b-4891-8f09-8db0a1a405df -->

![Left, the Poisson pmf with mean 3, with the bars from 3 upwards highlighted (total 0.5768). Right, the Poisson pmf with mean 12 for a four-week month, with the small tail above 20 highlighted (0.0116).](../../images/ssg411-icecream.svg)

## Worked example 3: grocery arrivals in two intervals (2023/24, 2024/25)
<!-- bite: 7e6f94e9-461f-475d-a7f1-7cb3f3c8efca -->

**Formula.** One interval: Poisson$(\lambda t)$. Disjoint intervals: multiply.

**What we know:** customers arrive at a grocery store as a Poisson process with $\lambda = 10$ per hour.

**What we want:** (i) the probability of 2 customers between 10:00 and 10:20; (ii) of 3 between 10:00 and 10:20 **and** 7 between 10:20 and 11:00.

**Put in the values.**

- (i) 20 minutes is $1/3$ hour, so $\lambda t = 10/3$: $P = e^{-10/3}(10/3)^2/2! = \mathbf{0.1982}$.
- (ii) The intervals do not overlap, so the counts are independent. $P(3 \text{ in } 10/3) = 0.2202$ and $P(7 \text{ in } 20/3) = 0.1478$, giving $0.2202 \times 0.1478 = \mathbf{0.0325}$.

## Seeing worked example 3
<!-- bite: d5c33ae5-8db8-44b1-bab0-e91f5a7680e2 -->

![A timeline from 10:00 to 11:00 split at 10:20. The first 20 minutes have mean 10/3 and P(3) = 0.2202; the next 40 minutes have mean 20/3 and P(7) = 0.1478. Together 0.0325.](../../images/ssg411-grocery.svg)

## When the events happen: the gamma waiting time
<!-- bite: cd198f5c-accc-4ac0-9f28-708c8d0f593d -->

Let $S_n = T_1 + \dots + T_n$ be the time of the $n$th event. Since $S_n > t$ exactly when fewer than $n$ events have happened by $t$,

$$
P(S_n > t) = P\big(N(t) < n\big) = \sum_{j=0}^{n-1} e^{-\lambda t}\frac{(\lambda t)^j}{j!}, \qquad E[S_n] = \frac{n}{\lambda}.
$$

So $S_n$ has the gamma (Erlang) distribution with density $\lambda e^{-\lambda t}(\lambda t)^{n-1}/(n-1)!$.

**Restart property.** After any event (or any time you stop the clock on information so far) the future is a fresh Poisson process with the same rate. That is why the gaps are independent.

## Worked example 4: waiting for the 10th event
<!-- bite: ae105e15-3985-4d56-bc82-cf7e053a0fc7 -->

**Formula.** $E[S_n] = n/\lambda$; a single gap exceeds $t$ with probability $e^{-\lambda t}$.

**What we know:** events occur at rate $\lambda = 2$ per hour.

**What we want:** (a) the expected time of the 10th event; (b) the probability that the 10th event comes at least 2 hours after the 9th; (c) the probability that the 3rd event comes after 1 hour.

**Put in the values.**

- (a) $10/2 = \mathbf{5}$ hours.
- (b) The gap $T_{10}$ is exponential: $e^{-2 \times 2} = e^{-4} = \mathbf{0.0183}$.
- (c) $P(S_3 > 1) = P(N(1) \le 2) = e^{-2}(1 + 2 + 2) = 5e^{-2} = \mathbf{0.6767}$.

## Seeing a Poisson process
<!-- bite: 896073de-6921-4044-930e-0c55ecc30046 -->

![A staircase N(t) over three hours that jumps by one at each of seven event times, marked as red dots on the time axis. Orange bars under the axis show the first four gaps T1 to T4, which are independent exponential times.](../../images/ssg411-poisson-path.svg)

## Worked example 5: deriving $E[X^2]$ (2025/26, 13 marks)
<!-- bite: 4a886a18-2b4e-4792-a512-a5c654baf82f -->

**Formula.** $E[X^2] = E[X(X - 1)] + E[X]$; use $\sum_{j \ge 0} \lambda^j/j! = e^{\lambda}$.

**What we know:** $P(X = k) = e^{-\lambda}\lambda^k/k!$ for $k = 0, 1, 2, \dots$

**What we want:** an expression for $E[X^2]$.

**Put in the values.**

- **Mean.** $E[X] = \sum_{k \ge 1} k\,e^{-\lambda}\frac{\lambda^k}{k!} = \lambda e^{-\lambda}\sum_{k \ge 1}\frac{\lambda^{k-1}}{(k-1)!} = \lambda e^{-\lambda}e^{\lambda} = \lambda$.
- **Factorial moment.** The $k = 0, 1$ terms vanish, and $k(k-1)/k! = 1/(k-2)!$:

$$
E[X(X-1)] = \sum_{k \ge 2} e^{-\lambda}\frac{\lambda^k}{(k-2)!} = \lambda^2 e^{-\lambda}\sum_{j \ge 0}\frac{\lambda^j}{j!} = \lambda^2.
$$

- **Combine.** $E[X^2] = E[X(X-1)] + E[X] = \boldsymbol{\lambda^2 + \lambda}$, and so $\operatorname{Var}(X) = E[X^2] - (E[X])^2 = \lambda$.

Check with $\lambda = 3$: $E[X^2] = 12$, which a direct sum $\sum k^2 P(k)$ confirms.

## Two variations
<!-- bite: b234111b-1894-4932-b220-11d6e33c3b9b -->

**Non-stationary (non-homogeneous) Poisson process.** The rate is a function $\lambda(t)$ instead of a constant: a restaurant is busier at lunchtime. The count in $(a, b]$ is Poisson with mean $\int_a^b \lambda(t)\,dt$, and increments are still independent. Use it when the arrival rate changes noticeably over the day.

**Markov-modulated batch Poisson process (MMBPP).** An underlying "environment" or phase process, itself a continuous-time Markov chain, switches between states; in each phase, arrivals come in **batches** at that phase's rate and batch-size distribution. It generalises the compound Poisson process by making the gaps between arrivals correlated (busy phases cluster arrivals). It is used in teletraffic, for example multiplexed on-off voice or data sources; the phase process evolves independently of the arrivals.

## Your turn: calls to a help line
<!-- bite: 1cae1323-830e-4de3-af3d-8a27c6c45721 -->

Calls arrive as a Poisson process at 4 an hour. Find the probability of no call in a 30-minute period, and of at least 2 calls in it.

<details><summary>Check</summary>

30 minutes gives $\lambda t = 2$. $P(0) = e^{-2} = 0.1353$; $P(\ge 2) = 1 - e^{-2}(1 + 2) = 1 - 3e^{-2} = 0.5940$.

</details>

## Common pitfalls
<!-- bite: 793f4fa5-2d0b-4331-b341-bdec139a18a4 -->

1. **Not rescaling the rate.** 10 an hour over 20 minutes is $10/3$, not 10.
2. **Multiplying probabilities for overlapping intervals.** Independence holds only for disjoint intervals.
3. **"At least 3" as $1 - P(3)$.** It is $1 - P(0) - P(1) - P(2)$.
4. **Confusing the count with the gap.** The count in a fixed time is Poisson; the time between events is exponential.
5. **Forgetting that $E[X^2] \ne (E[X])^2$.** The difference is the variance, $\lambda$.

## Check your understanding
<!-- bite: dda37955-0073-433d-8ad4-8772b6d31ca4 -->

1. <!-- q: exact id="5622a00c-2783-4350-9e98-304e92ca2d2c" answer="0.9098" sigfigs="4" -->
   Injuries are Poisson with mean 0.5 a week. What is the probability of fewer than two in a week?

   <details><summary>Answer</summary>

   $e^{-0.5}(1.5) = 0.9098$.

   </details>

2. <!-- q: exact id="cc0bb6b1-2ee8-4697-80d4-bdf073b2c24b" answer="0.1982" sigfigs="4" -->
   Customers arrive at 10 an hour. What is the probability of exactly 2 in a 20-minute period?

   <details><summary>Answer</summary>

   $e^{-10/3}(10/3)^2/2 = 0.1982$.

   </details>

3. <!-- q: mcq id="36c07f41-c034-4c59-ba34-45791d07b652" -->
   In a Poisson process with rate $\lambda$, how is the time between successive events distributed?

   - [ ] Poisson with mean $\lambda$
   - [x] exponential with mean $1/\lambda$
   - [ ] uniform on $[0, 1/\lambda]$
   - [ ] normal with mean $1/\lambda$

   <details><summary>Answer</summary>

   Exponential with rate $\lambda$, so mean $1/\lambda$; this is the third characterisation.

   </details>

4. <!-- q: exact id="e2a29fcd-043b-4570-b7a7-6b90435b4fa7" answer="12" sigfigs="2" -->
   For a Poisson variable with $\lambda = 3$, what is $E[X^2]$?

   <details><summary>Answer</summary>

   $\lambda^2 + \lambda = 9 + 3 = 12$.

   </details>

5. <!-- q: open id="88eced07-a38c-4c58-b513-60840c752abd" -->
   Give one situation where a non-stationary Poisson process fits better than an ordinary one, and say why.

   <details><summary>Answer</summary>

   Arrivals at a bank across the day: the rate peaks at lunchtime and drops in the afternoon, so a constant $\lambda$ would overstate quiet periods and understate busy ones. A rate $\lambda(t)$ follows the daily pattern.

   </details>

## Before moving on
<!-- bite: f2467f70-4d98-4530-81e5-7eb6d9d9e90f -->

You can define the Poisson process, compute counts in intervals, find waiting-time probabilities and derive its moments. **Next:** [[mathematics/05-probability-statistics/06-stochastic-processes/02a-memoryless-superposition-and-thinning|Memoryless Times, Superposition and Thinning]].

## Related
<!-- bite: 68632da7-0f7b-43cf-9a9a-a742f885d7bb -->

- [[mathematics/05-probability-statistics/06-stochastic-processes/01a-stochastic-processes-and-the-bernoulli-process|Stochastic Processes and the Bernoulli Process]]: the discrete-time cousin; a Poisson process is the limit of very many very unlikely Bernoulli trials
- [[operations-research/17-queueing-theory|Queueing Theory]]: Poisson arrivals feeding a queue
- [[mathematics/05-probability-statistics/06-stochastic-processes/ssg-411-question-bank|SSG 411 question bank]]: every Poisson question from the past papers

## About this lesson
<!-- bite: ae69c17a-8125-4d05-a8a7-d0f3f3668fa4 -->

**Level:** Intermediate. **Covers:** counting processes, independent increments, the Poisson process and its three characterisations, the generating-function proof, counts in intervals, gamma waiting times, Poisson moments, non-stationary and Markov-modulated batch Poisson processes. **Sources:** the SSG 411 class notes, the Poisson-process chapter in the course materials, the model answers and the course's past papers.
