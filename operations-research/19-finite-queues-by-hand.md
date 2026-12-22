---
id: 601d3097-1ac1-4ee9-93a9-8731b526059d
---

# Finite Queues by Hand

**A finite queue is a queue with room for at most $N$ customers; anyone who arrives when it is full is turned away and lost.**

## Before you start
<!-- bite: 8f7ac800-b973-4a99-86ab-de411a867443 -->

You should have read [[operations-research/18-queueing-theory|Queueing Theory]] (Little's law and the M/M/1 queue) and worked through [[mathematics/05-probability-statistics/06-stochastic-processes/06-continuous-time-stochastic-processes|The Poisson Process]].

After this lesson you will be able to:

1. read Kendall notation such as M/M/1 and M/M/1:(GD/5/∞);
2. compute $p_0$, $p_n$, $L$, $L_q$, $W$ and $W_q$ for an M/M/1 queue, and the chance the line passes a limit;
3. compute the same measures for a finite-capacity queue, using the effective arrival rate;
4. say how many customers are lost, and at what rate.

## What a finite queue is
<!-- bite: a4076626-1040-45a4-8209-840292c45fb1 -->

[[operations-research/18-queueing-theory|Queueing Theory]] showed why waits explode as a server gets busy. What changes when the waiting room is small? The line can never grow without limit, but now you must count the customers who are lost. Kendall notation, below, says which kind of queue you have, and the ordinary M/M/1 queue comes first because the finite one builds on it.

## Think of it like this
<!-- bite: cd429d85-dec2-4d49-a89a-a6651e44983b -->

Think of a barber's shop with three chairs. When all three are taken, a new customer looks in, sees no seat and walks on to another shop. The barber never faces an endless line, but he loses those customers' money.

Where it stops matching: real customers may wait outside or come back later. In the model a turned-away customer is gone for good.

## Kendall notation
<!-- bite: 53d79992-535b-45ab-8c8b-393fc2dcd047 -->

A queue is written **A/B/c:(discipline/N/population)**:

- **A**, **B**: the arrival and service patterns. **M** (Markov) means Poisson arrivals or exponential service times.
- **c**: the number of servers.
- **GD**: general discipline (often first come first served).
- **N**: the most customers the system can hold, **including the one in service**.
- The last entry is the size of the calling population.

So M/M/1:(GD/5/∞) is one server, Poisson arrivals, exponential service, at most 5 in the system (an arrival who finds 5 there is lost), and an unlimited population.

## The M/M/1 results
<!-- bite: fa432e1c-ad1c-4990-b5f7-d29697bd84f3 -->

With arrival rate $\lambda$, service rate $\mu$ and $\rho = \lambda/\mu < 1$:

| Quantity | Formula |
| :--- | :--- |
| Idle probability | $p_0 = 1 - \rho$ |
| $n$ in system | $p_n = (1 - \rho)\rho^n$ |
| More than $N$ in system | $P(n > N) = \rho^{N+1}$ |
| Number in system | $L = \rho/(1 - \rho)$ |
| Number waiting | $L_q = \rho^2/(1 - \rho)$ |
| Time in system | $W = 1/(\mu - \lambda)$ |
| Time waiting | $W_q = \lambda/\big(\mu(\mu - \lambda)\big)$ |

Little's law ties them together: $L = \lambda W$ and $L_q = \lambda W_q$. Always put $\lambda$ and $\mu$ in the **same time unit** first.

## Worked example 1: the drive-in window (2025/26)
<!-- bite: b598dcd9-de46-4e0c-8e35-2ce432a12052 -->

**Formula.** The M/M/1 table above.

**What we know:** cars arrive at a fast-food drive-in as a Poisson process, on average 2 every 5 minutes. The space in front of the window holds at most 10 cars including the one being served; other cars wait outside. Service is exponential with mean 1.5 minutes.

**What we want:** (i) the probability the facility is idle; (ii) the expected number waiting to be served; (iii) the expected time until a customer reaches the window; (iv) the probability the line exceeds the 10-space capacity.

**Put in the values.** Per hour: $\lambda = 2 \times 12 = 24$, $\mu = 60/1.5 = 40$, so $\rho = 0.6$. Nobody is turned away (they wait outside), so this is an ordinary M/M/1 queue.

- (i) $p_0 = 1 - 0.6 = \mathbf{0.4}$.
- (ii) $L_q = 0.6^2/0.4 = \mathbf{0.9}$ car.
- (iii) $W_q = 24/\big(40 \times 16\big) = 0.0375$ hour $= \mathbf{2.25}$ minutes (check: $L_q/\lambda = 0.9/24 = 0.0375$).
- (iv) More than 10 cars: $P(n > 10) = 0.6^{11} = \mathbf{0.0036}$.

## Seeing worked example 1
<!-- bite: 6b1c0ce9-cb00-463a-acad-99708f053ef8 -->

![Bars of P(n) = 0.4 times 0.6 to the n for n from 0 to 14. The bar at 0 (idle, 0.4) is highlighted, and the tiny bars beyond 10, totalling 0.0036, are highlighted in red.](images/ssg411-drive-in.svg)

## Finite capacity: M/M/1:(GD/N/∞)
<!-- bite: 6167e008-db4b-428c-b391-e84bdf77ca57 -->

When at most $N$ can be in the system, arrivals that find it full are **lost**. The balance equations still give $p_{n+1} = \rho\,p_n$, but only up to $N$, so

$$
p_0 = \frac{1 - \rho}{1 - \rho^{N+1}}\ (\rho \ne 1), \qquad p_n = p_0\rho^n,\ n = 0, \dots, N.
$$

$\rho$ may now be 1 or more, because the queue cannot grow forever. ($\rho = 1$ makes all $N + 1$ states equally likely.)

- Arrivals turned away: probability $p_N$, at rate $\lambda_{\text{lost}} = \lambda p_N$.
- Customers who get in arrive at the **effective rate** $\lambda_{\text{eff}} = \lambda(1 - p_N)$.
- $L = \sum n\,p_n$, $L_q = L - (1 - p_0)$ (subtract the one being served whenever the server is busy).
- Little's law with the effective rate: $W = L/\lambda_{\text{eff}}$, $W_q = L_q/\lambda_{\text{eff}}$.

## Worked example 2: room for five (2025/26)
<!-- bite: 0713eb91-34b8-4632-9aac-0c9531913643 -->

**Formula.** The finite-capacity results above, with $N = 5$.

**What we know:** M/M/1:(GD/5/∞), $\lambda = 5$ and $\mu = 8$ an hour, and

| $n$ | 0 | 1 | 2 | 3 | 4 | 5 |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| $p_n$ | 0.399 | 0.249 | 0.156 | 0.097 | 0.061 | 0.038 |

**What we want:** (i) the chance an arrival can enter; (ii) the rate turned away; (iii) $L$; (iv) $W_q$.

**Put in the values.**

- (i) The system is full with probability $p_5 = 0.038$, so a customer gets in with probability $1 - 0.038 = \mathbf{0.962}$.
- (ii) $\lambda p_5 = 5 \times 0.038 = \mathbf{0.19}$ customers an hour are lost.
- (iii) $L = \sum n\,p_n = 0.249 + 0.312 + 0.291 + 0.244 + 0.190 = \mathbf{1.286}$.
- (iv) $\lambda_{\text{eff}} = 5(0.962) = 4.81$; $L_q = 1.286 - (1 - 0.399) = 0.685$; $W_q = 0.685/4.81 = \mathbf{0.142}$ hour, about 8.5 minutes.

## Seeing worked example 2
<!-- bite: 935e93cf-0dcd-45a1-a517-7aa6552c9f1a -->

![Bars of P(n) for n = 0 to 5: 0.399, 0.249, 0.156, 0.097, 0.061 and 0.038, with the last (full system) in red. Beside it: 0.19 customers an hour are lost, effective arrival rate 4.81, L = 1.286, Lq = 0.685, Wq = 0.142 hour.](images/ssg411-mm15.svg)

The table follows from $\rho = 5/8$: $p_0 = 0.375/(1 - 0.625^6) = 0.399$, then multiply by 0.625 each time.

## Your turn: a tiny waiting room
<!-- bite: a1720d1c-7f29-4c9b-a239-8e9dd5953481 -->

A one-chair barber's shop has room for 3 customers in all (one in the chair, two waiting). Customers arrive at 6 an hour and haircuts take 10 minutes on average (exponential). Find the probability the shop is full, the rate at which customers are lost, and $L$.

<details><summary>Check</summary>

$\mu = 6$, so $\rho = 1$ and all four states 0 to 3 have probability $1/4$. Full: $p_3 = 0.25$; lost at $6 \times 0.25 = 1.5$ an hour; $L = (0 + 1 + 2 + 3)/4 = 1.5$.

</details>

## Common pitfalls
<!-- bite: 8ac61e3b-53b6-42d3-972a-b5783a251eb0 -->

1. **Mixing time units.** "2 every 5 minutes" and "mean 1.5 minutes" must both become per hour (or both per minute) before dividing.
2. **Using $\lambda$ instead of $\lambda_{\text{eff}}$ in Little's law** for a finite queue. Only customers who get in spend time in the system.
3. **"Able to enter" as $p_N$.** $p_N$ is the probability of being turned away; able to enter is $1 - p_N$.
4. **$L_q = L - 1$.** The server is only busy with probability $1 - p_0$, so $L_q = L - (1 - p_0)$.
5. **Calling a queue finite because the waiting area is.** In the drive-in, extra cars wait outside and nobody is lost, so it is an ordinary M/M/1 queue.

## Check your understanding
<!-- bite: 525bfe79-f5de-4007-8bcf-e3cb6fdca9fa -->

1. <!-- q: exact id="72c7c03a-5365-450f-84bf-ba9e43294aa5" answer="2.25" sigfigs="3" -->
   For the drive-in ($\lambda = 24$, $\mu = 40$ an hour), what is the expected wait before reaching the window, in minutes?

   <details><summary>Answer</summary>

   $W_q = 24/(40 \times 16) = 0.0375$ hour $= 2.25$ minutes.

   </details>

2. <!-- q: exact id="2d93771f-dea4-438d-8ea3-bcde2c3269da" answer="0.19" sigfigs="2" -->
   In the M/M/1/5 queue with $\lambda = 5$ an hour and $p_5 = 0.038$, how many customers an hour are turned away?

   <details><summary>Answer</summary>

   $5 \times 0.038 = 0.19$.

   </details>

3. <!-- q: mcq id="b0f5b76c-8db8-4b60-89a0-82e7365f031f" -->
   In a finite-capacity queue, which rate goes into Little's law?

   - [ ] the arrival rate $\lambda$
   - [x] the effective arrival rate $\lambda(1 - p_N)$
   - [ ] the service rate $\mu$
   - [ ] the lost rate $\lambda p_N$

   <details><summary>Answer</summary>

   Only customers who enter contribute to time in the system, so use $\lambda_{\text{eff}} = \lambda(1 - p_N)$.

   </details>

4. <!-- q: open id="466be96f-c029-488c-a590-e0f71ad4070f" -->
   Why can a finite-capacity queue have $\rho \ge 1$ and still settle down, when an M/M/1 queue cannot?

   <details><summary>Answer</summary>

   With unlimited room and $\rho \ge 1$, arrivals outpace service and the line grows without bound. With a cap of $N$, extra arrivals are turned away, so the number in the system stays between 0 and $N$ and has a steady-state distribution for any $\rho$.

   </details>

## Before moving on
<!-- bite: c2aabddb-a9d1-4f70-99ba-de06ee1dbf37 -->

You can work M/M/1 and finite-capacity queues by hand, including losses and the effective arrival rate. **Next:** [[operations-research/20-inventory-models|Inventory Models]] — the other classic stochastic problem: how much to keep in stock, and when to reorder.

## Related
<!-- bite: 928a5103-aee1-4bc9-a3c8-021fbdad801c -->

- [[mathematics/05-probability-statistics/06-stochastic-processes/07-memoryless-superposition-and-thinning|Memoryless Times, Superposition and Thinning]]: why exponential service makes these formulas work
- [[mathematics/05-probability-statistics/06-stochastic-processes/ssg-411-question-bank|SSG 411 question bank]]: the queue questions from the past papers
- [[operations-research/index|Operations research map]]

## About this lesson
<!-- bite: 51697b72-d583-469d-98e1-5b0291472664 -->

**Level:** Intermediate. **Covers:** Kendall notation, M/M/1 measures by hand, the probability a line exceeds a limit, M/M/1:(GD/N/∞) with lost customers, the effective arrival rate and Little's law. **Sources:** the SSG 411 2025/26 paper and the course's answer notes.
