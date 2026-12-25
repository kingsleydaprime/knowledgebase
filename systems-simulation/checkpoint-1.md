---
id: 1026a3a5-ad51-487c-acd2-4b93ae0a55e8
kind: checkpoint
minutes: 60
---

# SSG 517 Checkpoint 1: Systems, Models and Measuring a Queue

A 1-hour test on [[systems-simulation/01-what-simulation-is|lesson 01]] to [[systems-simulation/14-measuring-a-queue-1|lesson 14]]: what a system, a model and a simulation are, when to simulate, describing systems, modelling choices, mathematical models, discrete-event simulation, queueing systems, and measuring a queue. Take it when you have finished [[systems-simulation/14-measuring-a-queue-1|lesson 14]], before the hand simulation of [[systems-simulation/15-measuring-a-queue-2|lesson 15]].

**Instructions:** answer **all 20 questions**. The paper is out of 60 marks. Time allowed: **1 hour**; you can pause it. Have paper, a pen and a calculator ready. The short questions are marked for you; for the longer ones, write your answer on paper, then mark yourself against the worked answer after you submit. All the questions use fresh examples, so you apply what you learned rather than remember the lessons' own examples.

## Question 1
<!-- q: mcq id="f8329a5b" marks="3" -->

Which statement best says what a system is?

- [ ] A collection of parts listed one by one
- [x] Different elements whose relationships together produce results none of them produces alone
- [ ] Any computer program that runs over time
- [ ] A scale model of something real

<details><summary>Solution</summary>

A system is elements **plus their relationships**: a bank's tellers, customers and first‑come rule together make a queue, which no part makes alone. A program running over time is a simulation, and a scale model is one way to study a system.

**Revise:** [[systems-simulation/01-what-simulation-is|01 — What Simulation Is]].

</details>

## Question 2
<!-- q: gap id="c1546ba0" marks="3" answers="model;simulation" -->

A clinic's ___ is a representation of arrivals, doctors and rules used in place of the real clinic. Running that representation over a week of patients is a ___.

<details><summary>Solution</summary>

**Model**, then **simulation**. The model is what you build; simulation is carrying it out over time.

**Revise:** [[systems-simulation/01-what-simulation-is|01 — What Simulation Is]].

</details>

## Question 3
<!-- q: mcq id="961d2e57" marks="3" -->

A ferry queue follows the neat exponential patterns a standard queueing formula needs, and the question only asks for the average wait. Should you simulate?

- [ ] Yes, simulation is always more accurate than formulas
- [x] No, the analytical formula answers it more cheaply and exactly
- [ ] Yes, because formulas cannot model queues
- [ ] No, because ferries cannot be modelled

<details><summary>Solution</summary>

When a problem can be solved analytically, simulation is not appropriate: it costs more time and adds sampling error to an answer the formula gives directly ([[systems-simulation/02-when-to-simulate|lesson 02]]'s list).

**Revise:** [[systems-simulation/02-when-to-simulate|02 — When to Simulate]].

</details>

## Question 4
<!-- q: exact id="30fbb1cf" marks="3" answer="2" -->
Customers arrive at an average rate of $30$ per hour. What is the average inter-arrival time, in minutes? (3 marks)

<details><summary>Solution</summary>

Formula: mean gap $= 60/\lambda = 60/30 = \mathbf{2}$ minutes.

**Revise:** [[systems-simulation/12-queueing-systems-1|12 — Queueing Systems 1]].

</details>

## Question 5
<!-- q: mcq id="ad8bfa63" marks="3" -->

Which of these variables is continuous?

- [ ] The number of cars waiting at a barrier
- [ ] The number of patients in a clinic
- [x] The temperature of water in a heating tank
- [ ] The number of books on a shelf

<details><summary>Solution</summary>

Temperature changes smoothly through every value. The others are counts that jump between whole numbers: a discrete system ([[systems-simulation/03-systems-and-their-components|lesson 03]]).

**Revise:** [[systems-simulation/03-systems-and-their-components|03 — Systems and Their Components]].

</details>

## Question 6
<!-- q: exact id="5d7daed7" marks="3" answer="6" -->
A clinic system starts with $5$ patients in it. In order: a patient arrives, a patient arrives, a patient finishes and leaves. How many patients are in the system now? (3 marks)

<details><summary>Solution</summary>

$5 + 1 + 1 - 1 = \mathbf{6}$. The count is the state variable, changing only at those events.

**Revise:** [[systems-simulation/03-systems-and-their-components|03 — Systems and Their Components]].

</details>

## Question 7
<!-- q: gap id="205f70d4" marks="3" answers="deterministic;stochastic" -->

A ___ system's output is fully predictable from its input. A ___ system is partly or wholly random.

<details><summary>Solution</summary>

**Deterministic**, then **stochastic**. Most systems worth simulating are stochastic, because randomness is what makes formulas hard.

**Revise:** [[systems-simulation/03-systems-and-their-components|03 — Systems and Their Components]].

</details>

## Question 8
<!-- q: mcq id="7a7ecd44" marks="3" -->

A drone operator only needs the battery used along a planned delivery route. Which model is enough?

- [x] A particle: one point with mass following the route path
- [ ] A system of rigid bodies
- [ ] A system of deformable bodies
- [ ] A full-size drone built for testing

<details><summary>Solution</summary>

A particle. Battery use along a path needs the path and the mass; rotation and flexing are detail this question does not use.

**Revise:** [[systems-simulation/04-modelling-1|04 — Modelling 1]].

</details>

## Question 9
<!-- q: open id="ff27e622" marks="3" -->

A stadium wants a model to decide whether to open a fourth turnstile row on match days. Using the list for developing a model, name the purpose, one performance measure, and the design alternatives. (3 marks)

<details><summary>Solution</summary>

Purpose: decide on the fourth row for match‑day entry. Performance measure: average (or longest) time from approach to inside, or maximum queue length. Alternatives: three rows against four, compared on that measure. (1 mark each; the system boundary — approaches and turnstiles inside, the stadium bowl outside — earns the detail.)

**Revise:** [[systems-simulation/04-modelling-1|04 — Modelling 1]].

</details>

## Question 10
<!-- q: exact id="64deaac2" marks="3" answer="5" -->
A tank gains $14$ litres per minute from a pipe, loses $9$ litres per minute through a drain, and produces nothing. By the flow balance, at what rate does the amount of water change, in litres per minute? (3 marks)

<details><summary>Solution</summary>

Formula: accumulation $=$ inflow $-$ outflow $+$ production $= 14 - 9 + 0 = \mathbf{5}$ litres per minute. The tank is filling.

**Revise:** [[systems-simulation/05-modelling-2|05 — Modelling 2]].

</details>

## Question 11
<!-- q: exact id="b7946b89" marks="3" answer="3" -->
In an RC filter, $R = 1200\\ \Omega$ and $C = 2500\\ \mu\text{F}$ ($0.0025\\ \text{F}$). What is the time constant $RC$, in seconds? (3 marks)

<details><summary>Solution</summary>

Formula: $RC = 1200 \times 0.0025 = \mathbf{3}$ seconds.

**Revise:** [[systems-simulation/05-modelling-2|05 — Modelling 2]].

</details>

## Question 12
<!-- q: mcq id="19f89efa" marks="3" -->

Which of these is a constitutive relationship rather than a conservation or balance law?

- [ ] Inflow minus outflow equals accumulation
- [ ] Newton's second law as a force balance
- [x] Ohm's law, $V = IR$
- [ ] Kirchhoff's voltage law

<details><summary>Solution</summary>

Ohm's law: a static relation between voltage and current, true at every instant. The others are balances — accumulation or effort equations.

**Revise:** [[systems-simulation/05-modelling-2|05 — Modelling 2]].

</details>

## Question 13
<!-- q: exact id="b674f8b7" marks="3" answer="6" -->
An event list holds events at minutes $14$, $6$ and $20$, and the clock is at $2$. To what minute does the clock jump next? (3 marks)

<details><summary>Solution</summary>

The earliest event: $\min(14, 6, 20) = \mathbf{6}$ minutes. The clock jumps straight there; nothing happens in between.

**Revise:** [[systems-simulation/11-discrete-event-simulation|11 — Discrete-Event Simulation]].

</details>

## Question 14
<!-- q: exact id="43955813" marks="3" answer="9" -->
One server, FIFO: customers arrive at minutes $1$ and $5$ with service times $6$ and $2$ minutes. At what minute does the second customer leave? (3 marks)

<details><summary>Solution</summary>

Customer 1: $1$ to $7$. Customer 2 arrives at $5$, starts at $\max(5, 7) = 7$, leaves $7 + 2 = \mathbf{9}$ minutes.

**Revise:** [[systems-simulation/11-discrete-event-simulation|11 — Discrete-Event Simulation]].

</details>

## Question 15
<!-- q: exact id="8093ae15" marks="3" answer="5" -->
A customer arrives at minute $4$ and starts service at minute $9$ with one server. How long is the delay, in minutes? (3 marks)

<details><summary>Solution</summary>

Formula: delay $=$ start $-$ arrival $= 9 - 4 = \mathbf{5}$ minutes.

**Revise:** [[systems-simulation/14-measuring-a-queue-1|14 — Measuring a Queue 1]].

</details>

## Question 16
<!-- q: exact id="f370688d" marks="3" answer="0.75" accept="3/4|75%" -->
Over a $24$‑minute run a server's service times add up to $18$ minutes. What is its utilisation? (3 marks)

<details><summary>Solution</summary>

Formula: $\rho = B/T = 18/24 = \mathbf{0.75}$. Idle time is $24 - 18 = 6$ minutes.

**Revise:** [[systems-simulation/14-measuring-a-queue-1|14 — Measuring a Queue 1]].

</details>

## Question 17
<!-- q: sketch id="b9b11162" marks="3" -->

One server, FIFO. Customers arrive at minutes $1$, $4$ and $9$ with service times $3$, $2$ and $4$ minutes. Draw the run on a timeline from $0$ to $13$, one row per customer, showing waiting and service. (3 marks)

<details><summary>Solution</summary>

![A timeline for checkpoint 1 from minute 0 to 13: customer 1 is served 1 to 4, customer 2 is served 4 to 6 with no wait, and customer 3 is served 9 to 13 with no wait, because each arrives as the server becomes free or after it.](images/ss-cp1-timeline.svg)

What to check:
- customer 1's service from 1 to 4, with no wait;
- customer 2 served 4 to 6 with no wait (arrives exactly as customer 1 leaves);
- customer 3 served 9 to 13 with no wait, after an idle gap 6 to 9.

**Revise:** [[systems-simulation/15-measuring-a-queue-2|15 — Measuring a Queue 2]].

</details>

## Question 18
<!-- q: exact id="996cf9cc" marks="3" answer="1" -->
One server, FIFO: arrivals at $0$, $2$, $9$ minutes with service times $5$, $3$, $2$ minutes. What is the mean delay, in minutes? (3 marks)

<details><summary>Solution</summary>

Delays: customer 1 starts $0$, delay $0$; customer 2 starts $\max(2, 5) = 5$, delay $3$; customer 3 starts $9$, delay $0$. Mean delay $= (0 + 3 + 0)/3 = \mathbf{1}$ minute.

**Revise:** [[systems-simulation/14-measuring-a-queue-1|14 — Measuring a Queue 1]].

</details>

## Question 19
<!-- q: mcq id="cc142b9c" marks="3" -->

In $D/M/2/15$, what does the $15$ mean?

- [ ] Fifteen servers
- [x] Room for at most $15$ customers in the system
- [ ] Fifteen arrivals per hour
- [ ] A calling population of $15$

<details><summary>Solution</summary>

The fourth slot $N$ is system capacity: at most $15$ in the system. The $2$ is the servers; $D$ and $M$ are deterministic service and exponential arrivals.

**Revise:** [[systems-simulation/13-queueing-systems-2|13 — Queueing Systems 2]].

</details>

## Question 20
<!-- q: open id="3c01292c" marks="3" -->

At a bus stop: (a) a traveller sees the long line and walks to the next stop without joining; (b) a traveller joins, waits ten minutes, then leaves; (c) a traveller leaves a long line for a shorter one at the next shelter. Name each behaviour and the test that decides it. (3 marks)

<details><summary>Solution</summary>

(a) **Balking** — never joined. (1 mark) (b) **Reneging** — joined, then left before service. (1 mark) (c) **Jockeying** — left one line for another, which needs at least two lines. (1 mark)

**Revise:** [[systems-simulation/13-queueing-systems-2|13 — Queueing Systems 2]].

</details>

## About this checkpoint

Where the questions came from: fresh examples written from [[systems-simulation/01-what-simulation-is|lesson 01]]–[[systems-simulation/14-measuring-a-queue-1|lesson 14]], leaning on the newest section (09–12) with at least one question on each of [[systems-simulation/11-discrete-event-simulation|lesson 11]], [[systems-simulation/12-queueing-systems-1|lesson 12]], [[systems-simulation/13-queueing-systems-2|lesson 13]] and [[systems-simulation/14-measuring-a-queue-1|lesson 14]]. Every number is asserted in `scripts/diagrams/systems_simulation.py` (`ss22_checks`) before use; the timeline picture comes from the same script run on the sketch question's own data.
