---
id: 6743aee1-4e56-4aa9-b564-331c2de26e68
---

# Memoryless Times, Superposition and Thinning

**The exponential distribution is memoryless: having already waited a time $s$ does not change the chance of waiting a further time $t$.**

## Before you start
<!-- bite: 075a84df-297a-413c-b668-5313303f6fa2 -->

You should have worked through [[mathematics/05-probability-statistics/06-stochastic-processes/02-continuous-time-stochastic-processes|The Poisson Process]].

After this lesson you will be able to:

1. state and use the memoryless property of the exponential distribution;
2. combine Poisson processes (superposition) and split one (thinning);
3. find which of several exponential clocks rings first, and when;
4. use the uniformity of event times to find expected total waiting times.

## What the memoryless property is
<!-- bite: 7c2b8130-5e76-405d-b046-22b8aa97e535 -->

The gaps between Poisson events are exponential. What happens to the wait still ahead once you have already waited a while? Nothing changes, and that one fact solves most of the harder Poisson questions. $X \sim \text{Exp}(\lambda)$ has $P(X > t) = e^{-\lambda t}$, mean $1/\lambda$ and variance $1/\lambda^2$. It is **memoryless**:

$P(X > s + t \mid X > s) = \frac{e^{-\lambda(s+t)}}{e^{-\lambda s}} = e^{-\lambda t} = P(X > t).$

The exponential is the only continuous distribution with this property (the geometric is the discrete one). For example, with $\lambda = 0.5$ per hour, $P(X > 3 \mid X > 1) = P(X > 2) = e^{-1} = 0.3679$.

## Think of it like this
<!-- bite: a8b50c5d-71e4-4f0e-a5ab-873cb5aa6282 -->

Think of waiting at a bus stop where buses come at random, with no timetable. After 20 minutes you may feel a bus is "due". With truly random arrivals it is not: your expected wait from now is the same as when you first arrived. The stop has no memory of how long you have stood there.

Where it stops matching: real buses run to rough timetables, so a long wait does make a bus more likely soon. Only purely random arrivals forget.

## Superposition and thinning
<!-- bite: 4eda734e-ed80-4e0a-886c-b7715cb14d19 -->

**Superposition.** Independent Poisson processes with rates $\lambda_1$ and $\lambda_2$ add up to a Poisson process with rate $\lambda_1 + \lambda_2$: calls from two independent sources form one Poisson stream.

**Thinning.** If each event of a rate-$\lambda$ process is, independently, type I with probability $p$ and type II otherwise, the type I and type II events form **independent** Poisson processes with rates $\lambda p$ and $\lambda(1 - p)$.

The independence is the surprising part: seeing many type I events tells you nothing about type II.

## Worked example 1: men and women at a store (2023/24)
<!-- bite: 5f918383-932c-4946-b73a-f187acaba889 -->

**Formula.** Thinning: men $\sim$ Poisson$(\lambda p)$, independent of women.

**What we know:** customers arrive at 10 an hour; each is male or female with probability $\tfrac{1}{2}$. Exactly 10 women came in between 10 and 11 am.

**What we want:** (i) the probability that exactly 10 men also came; (ii) the probability that at least 20 customers came.

**Put in the values.** The men form a Poisson process with rate 5 an hour, independent of the women.

- (i) $P(\text{10 men}) = e^{-5}5^{10}/10! = \mathbf{0.0181}$.
- (ii) At least 20 customers means at least 10 men: $1 - \sum_{k=0}^{9} e^{-5}5^k/k! = \mathbf{0.0318}$.

## Seeing worked example 1
<!-- bite: 60d0851f-92b7-44dc-87a6-8a00b1455d2f -->

![One stream of customers at 10 an hour passes through a coin flip with p = 1/2 and splits into women at rate 5 (exactly 10 seen) and men at rate 5, with P(10) = 0.0181 and P(at least 10) = 0.0318.](../../images/ssg411-thinning.svg)

## Worked example 2: second in line for a lift
<!-- bite: 1fc0b627-05b3-433d-87c1-89b98b2a729e -->

**Formula.** Thinning, then $P(S_2 > t) = P(N(t) \le 1)$.

**What we know:** cars pass at 10 an hour; each picks up a hitchhiker with probability $\tfrac{1}{10}$. You are second in line.

**What we want:** the probability you wait more than 2 hours.

**Put in the values.** Pick-ups form a Poisson process with rate $10 \times 0.1 = 1$ an hour. You leave with the second pick-up, so you wait more than 2 hours if there is at most one pick-up in 2 hours: $e^{-2}(1 + 2) = 3e^{-2} = \mathbf{0.4060}$.

## Competing exponential clocks
<!-- bite: c7794d32-9fef-48be-997d-996f00cbbec6 -->

If $X_1, \dots, X_k$ are independent exponentials with rates $\lambda_1, \dots, \lambda_k$, then

$\min(X_1, \dots, X_k) \sim \text{Exp}(\lambda_1 + \dots + \lambda_k), \qquad P(X_i \text{ is the smallest}) = \frac{\lambda_i}{\lambda_1 + \dots + \lambda_k}.$

**Order of events.** For two Poisson processes, each next event belongs to process 1 with probability $\lambda_1/(\lambda_1 + \lambda_2)$, independently (memoryless restart). So "$n$ events of process 1 before $m$ of process 2" is a binomial question about the first $n + m - 1$ events. With $\lambda_1 = 5$ and $\lambda_2 = 1$: 5 events of the first before any of the second has probability $(5/6)^5 = 0.4019$.

## Worked example 3: which friend calls first?
<!-- bite: d50ec96f-c818-4301-9542-1e76c2a0b9c7 -->

**Formula.** $P(A \text{ first}) = \lambda_A/(\lambda_A + \lambda_B + \lambda_C)$.

**What we know:** friends A, B and C will call after exponential times with means 30 minutes, 1 hour and 2.5 hours.

**What we want:** the probability A calls first, and the expected wait for the first call.

**Put in the values.** Rates are 2, 1 and 0.4 per hour. $P(A \text{ first}) = 2/3.4 = \mathbf{10/17 = 0.588}$. The first call is exponential with rate 3.4, mean $1/3.4$ hour $\approx \mathbf{17.6}$ minutes.

## Worked example 4: a customer who can be displaced (2024/25)
<!-- bite: 24ac6c01-bdad-447a-a1ff-9c316cdfa7cb -->

**Formula.** Memoryless race at each stage: $P(\text{stage } i \text{ finishes first}) = \lambda_i/(\lambda_i + \mu)$.

**What we know:** service has two stations in turn, with exponential times of rates $\lambda_1$ and $\lambda_2$. Customers arrive as a Poisson process with rate $\mu$; a new arrival makes the customer in service leave at once.

**What we want:** the proportion of customers who complete service.

**Put in the values.** At station 1 the service clock races the next arrival: it wins with probability $\lambda_1/(\lambda_1 + \mu)$. By memorylessness the race restarts at station 2, won with probability $\lambda_2/(\lambda_2 + \mu)$. So

$$
P(\text{complete}) = \frac{\lambda_1}{\lambda_1 + \mu}\cdot\frac{\lambda_2}{\lambda_2 + \mu}.
$$

With $\lambda_1 = 1$, $\lambda_2 = 2$ and $\mu = 0.5$ this is $\tfrac{2}{3} \times \tfrac{4}{5} = 0.5333$.

## Seeing worked example 3
<!-- bite: 5bf9020a-9e61-464a-aa97-3c9ffc755150 -->

![Left, bars of the probability each friend calls first: 10/17, 5/17 and 2/17. Right, survival curves e to the minus rate times t for A, B and C, and a steeper red curve for the first call, with rate 3.4.](../../images/ssg411-race.svg)

## Uniformity of event times
<!-- bite: cfe083d9-264e-41ac-bb9a-c9a690f78d5e -->

Given that $N(t) = k$, the $k$ event times are distributed like $k$ independent **uniform** points on $[0, t]$, put in order. Knowing how many arrived, each arrival is equally likely to have been at any moment.

So a passenger's expected wait until a fixed departure time $T$ is $T/2$, whichever passenger you pick.

## Worked example 5: the Lagos ferry (2021/22, 2023/24, 2025/26)
<!-- bite: f6f6e4fb-0d10-4023-9b9e-76ece4d4a63e -->

**Formula.** $E[W] = E[N(T)]\cdot\tfrac{T}{2} = \tfrac{\lambda T^2}{2}$.

**What we know:** a ferry leaves every $T$ minutes ($T$ fixed). Passengers arrive as a Poisson process with rate $\lambda$; the ferry has room for all.

**What we want:** the expected total waiting time of all passengers joining one crossing.

**Put in the values.** Given $N(T) = k$, the $k$ arrival times are uniform on $[0, T]$, each waiting $T/2$ on average, so the total is $kT/2$ on average. Averaging over $k$:

$$
E[W] = \sum_k k\frac{T}{2}P\big(N(T) = k\big) = \frac{T}{2}E[N(T)] = \frac{T}{2}\lambda T = \boldsymbol{\frac{\lambda T^2}{2}}.
$$

For example, 2 passengers a minute and a ferry every 15 minutes give $2(225)/2 = 225$ passenger-minutes per crossing. If instead the departure time $T$ were exponential with rate $\nu$, the answer becomes $\tfrac{\lambda}{2}E[T^2] = \lambda/\nu^2$.

## Seeing worked example 5
<!-- bite: 8220239e-bee2-4cb1-90eb-0ddbce7237ed -->

![Arrival time on the horizontal axis and waiting time on the vertical: a falling line from 15 at time 0 to 0 at time 15 encloses a shaded triangle of area T squared over 2. Blue vertical segments show four passengers' waits. Expected total = lambda T times T/2 = lambda T squared / 2.](../../images/ssg411-ferry.svg)

## Your turn: parking fines (2024/25)
<!-- bite: b67fc48f-3220-43b7-b2ce-a956a4eb6e41 -->

A businessman parks illegally twice a day, each time for exactly one hour. Patrols pass as a Poisson process with mean $\lambda$ per hour, and any pass during a session means a fine. Find the probability of at least one fine on a given day.

<details><summary>Check</summary>

No pass in one hour: $e^{-\lambda}$. The two hours do not overlap, so no fine all day has probability $e^{-\lambda}e^{-\lambda} = e^{-2\lambda}$, and at least one fine is $1 - e^{-2\lambda}$ (for $\lambda = 0.5$, 0.6321).

</details>

## Common pitfalls
<!-- bite: ddea3b31-455e-4ba4-867d-aac14acb501b -->

1. **Treating the thinned streams as dependent.** Under independent splitting they are independent; that is what makes question (i) of worked example 1 a single Poisson probability.
2. **Adding probabilities instead of rates** when combining streams. Superposition adds rates.
3. **Forgetting memorylessness at a restart.** After station 1 finishes, the arrival clock does not "remember" how long it has run; the race at station 2 starts fresh.
4. **Using $E[N(T)]\cdot T$ for the ferry.** Each passenger waits $T/2$ on average, not $T$.

## Check your understanding
<!-- bite: 8a0ff9d7-bad7-4fc0-a898-cd12267cbc56 -->

1. <!-- q: exact id="228ccf8c-07e1-4d5a-a36b-a2f4065ef675" answer="0.0181" sigfigs="3" -->
   Customers arrive at 10 an hour, each male with probability ½. What is the probability that exactly 10 men arrive in an hour?

   <details><summary>Answer</summary>

   Men are Poisson with mean 5: $e^{-5}5^{10}/10! = 0.0181$.

   </details>

2. <!-- q: exact id="0de352e5-bb44-4bee-a1c2-f02e2cb12c71" answer="0.5882" sigfigs="3" -->
   Three exponential clocks have rates 2, 1 and 0.4. What is the probability the rate-2 clock rings first?

   <details><summary>Answer</summary>

   $2/3.4 = 10/17 = 0.5882$.

   </details>

3. <!-- q: mcq id="c43ffb13-fa78-4671-b4bf-4f619b5673e1" -->
   Passengers arrive at rate $\lambda$ and a ferry leaves at fixed time $T$. What is the expected total waiting time?

   - [ ] $\lambda T$
   - [x] $\lambda T^2/2$
   - [ ] $\lambda^2 T/2$
   - [ ] $T/2$

   <details><summary>Answer</summary>

   $\lambda T$ passengers on average, each waiting $T/2$: $\lambda T^2/2$.

   </details>

4. <!-- q: open id="126cfdb6-5a87-4a82-8992-82a4cd304575" -->
   Why does knowing that a bulb with an exponential lifetime has already burned for 1,000 hours not change the chance it lasts another 100?

   <details><summary>Answer</summary>

   The exponential is memoryless: $P(X > 1100 \mid X > 1000) = P(X > 100)$. The model says the bulb does not age; failures come from sudden shocks at a constant rate. Parts that wear out need a different model.

   </details>

## Before moving on
<!-- bite: a82f978e-8e6f-49ba-a55c-eae79c8c0344 -->

You can use memorylessness, superposition, thinning, competing clocks and uniform event times. **Next:** [[mathematics/05-probability-statistics/06-stochastic-processes/03-renewal-processes|Renewal Processes]].

## Related
<!-- bite: 85b2fea6-c4d0-4a64-ad51-234cb47da515 -->

- [[operations-research/17a-finite-queues-by-hand|Finite Queues by Hand]]: exponential arrivals and services in a queue
- [[mathematics/05-probability-statistics/06-stochastic-processes/ssg-411-question-bank|SSG 411 question bank]]: the maintenance, displacement and ferry questions in full
- [[mathematics/05-probability-statistics/index|Probability and Statistics map]]

## About this lesson
<!-- bite: 07f2a3f6-6f24-4cc5-a96f-fbf0ee3caf12 -->

**Level:** Advanced. **Covers:** the memoryless property, superposition, thinning, competing exponentials, order of events, uniformity of event times, the ferry waiting-time problem. **Sources:** the Poisson-process chapter in the SSG 411 materials, the model answers and the course's past papers.
