---
id: 58ac4d37-4b25-4b5e-872d-8310cf4b2d40
kind: checkpoint
minutes: 60
---

# SSG 517 Checkpoint 2: Queues, Random Numbers and GPSS/H Begins

A 1-hour test on [[systems-simulation/01-what-simulation-is|lesson 01]] to [[systems-simulation/25-gpss-1|lesson 25]]: systems and measuring a queue, discrete-event simulation and queueing theory, random-number generation and testing, random variates and Monte Carlo, and the start of GPSS/H. Take it when you have finished [[systems-simulation/25-gpss-1|lesson 25]], before building complete GPSS models in [[systems-simulation/26-gpss-2|lesson 26]].

**Instructions:** answer **all 20 questions**. The paper is out of 60 marks. Time allowed: **1 hour**; you can pause it. Have paper, a pen and a calculator ready. The short questions are marked for you; for the longer ones, write your answer on paper, then mark yourself against the worked answer after you submit. All the questions use fresh examples, so you apply what you learned rather than remember the lessons' own examples.

## Question 1
<!-- q: exact id="e1bfa45a" marks="3" answer="16" -->
Use the linear congruential method with $X_0 = 9$, $a = 7$, $c = 3$ and $m = 50$. What is $X_1$? (3 marks)

<details><summary>Solution</summary>

Formula: $X_1 = (7 \times 9 + 3) \bmod 50 = 66 \bmod 50 = \mathbf{16}$.

**Revise:** [[systems-simulation/19-random-numbers-2|19 — Random Numbers 2]].

</details>

## Question 2
<!-- q: exact id="de95037e" marks="3" answer="0.32" -->
With $X_1 = 16$ and $m = 50$ from Question 1's generator, what is the random number $R_1$? (3 marks)

<details><summary>Solution</summary>

Formula: $R_1 = X_1/m = 16/50 = \mathbf{0.32}$.

**Revise:** [[systems-simulation/19-random-numbers-2|19 — Random Numbers 2]].

</details>

## Question 3
<!-- q: exact id="e90665eb" marks="3" answer="0.1" -->
Three random numbers are $0.25$, $0.6$, $0.9$. In the Kolmogorov-Smirnov test, what is $D^+$? (3 marks)

<details><summary>Solution</summary>

Sorted, they already are, with $i/N = 1/3, 2/3, 1$. Gaps $i/N - R_{(i)}$: $0.083$, $0.067$, $0.1$. Largest: $D^+ = \mathbf{0.1}$.

**Revise:** [[systems-simulation/21-testing-random-numbers-1|21 — Testing Random Numbers 1]].

</details>

## Question 4
<!-- q: exact id="31003287" marks="3" answer="0.266667" sigfigs="2" -->
Same three numbers $0.25$, $0.6$, $0.9$: what is $D^-$? (3 marks)

<details><summary>Solution</summary>

Gaps $R_{(i)} - (i-1)/N$: $0.25 - 0 = 0.25$, $0.6 - 1/3 \approx 0.267$, $0.9 - 2/3 \approx 0.233$. Largest: $D^- \approx \mathbf{0.27}$, so $D \approx 0.27$.

**Revise:** [[systems-simulation/21-testing-random-numbers-1|21 — Testing Random Numbers 1]].

</details>

## Question 5
<!-- q: exact id="4d4f7c3b" marks="3" answer="2.6" -->
$60$ random numbers are split into $6$ equal classes with observed counts $14$, $9$, $11$, $8$, $10$, $8$. What is the chi-square statistic? (3 marks)

<details><summary>Solution</summary>

Each class expects $60/6 = 10$. Squared deviations: $16, 1, 1, 4, 0, 4$, adding to $26$; $\chi_0^2 = 26/10 = \mathbf{2.6}$.

**Revise:** [[systems-simulation/22-testing-random-numbers-2|22 — Testing Random Numbers 2]].

</details>

## Question 6
<!-- q: exact id="aead554a" marks="3" answer="1.532477" sigfigs="3" -->
Inter-arrival times are exponential with mean $3$ minutes. Using $X = -(1/\lambda)\ln(1-R)$, what gap does $R = 0.4$ give, in minutes? (3 marks)

<details><summary>Solution</summary>

Formula: $X = -3\ln(0.6) = 3 \times 0.5108 \approx \mathbf{1.53}$ minutes.

**Revise:** [[systems-simulation/23-generating-random-variates|23 — Generating Random Variates]].

</details>

## Question 7
<!-- q: exact id="e3d2badc" marks="3" answer="8" -->
You estimate the area under $f(x) = x$ from $0$ to $4$ with two random numbers: $0.25$ and $0.75$. Using $x = a + (b-a)R$, what is the Monte Carlo estimate? (3 marks)

<details><summary>Solution</summary>

The $x$ values are $1$ and $3$, heights the same, averaging $2$. Estimate $= 4 \times 2 = \mathbf{8}$ — coincidentally the true area $8$, which two samples cannot be trusted to hit.

**Revise:** [[systems-simulation/24-monte-carlo-simulation|24 — Monte Carlo Simulation]].

</details>

## Question 8
<!-- q: exact id="9843a838" marks="3" answer="64" -->
A multiplicative generator has $m = 256$ ($2^8$), $a = 3 + 8k$ and an odd seed. What is its period? (3 marks)

<details><summary>Solution</summary>

Formula: multiplicative $m = 2^b$ longest period is $m/4 = 256/4 = \mathbf{64}$.

**Revise:** [[systems-simulation/20-random-numbers-3|20 — Random Numbers 3]].

</details>

## Question 9
<!-- q: exact id="00bb9475" marks="3" answer="1.5" -->
An M/M/1 queue has $\lambda = 6$ per hour and $\mu = 10$ per hour. What is $L$, the average number in the system? (3 marks)

<details><summary>Solution</summary>

Formula: $\rho = 6/10 = 0.6$, then $L = \rho/(1-\rho) = 0.6/0.4 = \mathbf{1.5}$ customers.

**Revise:** [[systems-simulation/16-littles-law-and-the-mm1-queue|16 — Little's Law and the M/M/1 Queue]].

</details>

## Question 10
<!-- q: exact id="ceede705" marks="3" answer="2" -->
A queue has arrival rate $\lambda = 8$ per hour and average waiting time $W_q = 0.25$ hours. By Little's law for the queue alone, what is $L_q$? (3 marks)

<details><summary>Solution</summary>

Formula: $L_q = \lambda W_q = 8 \times 0.25 = \mathbf{2}$ customers waiting on average.

**Revise:** [[systems-simulation/16-littles-law-and-the-mm1-queue|16 — Little's Law and the M/M/1 Queue]].

</details>

## Question 11
<!-- q: exact id="a1fbb38d" marks="3" answer="0.142857" sigfigs="2" accept="1/7" -->
An M/M/2 queue has $\lambda = 6$ per minute and $\mu = 4$ per minute. What is $P_0$, the probability the system is empty? (3 marks)

<details><summary>Solution</summary>

$a = 1.5$, $\rho = 0.75$. Sum: $1 + 1.5 = 2.5$. Last term: $(1.5^2/2!)/(1 - 0.75) = 1.125/0.25 = 4.5$. So $P_0 = 1/(2.5 + 4.5) = 1/7 \approx \mathbf{0.14}$.

**Revise:** [[systems-simulation/17-the-mmc-queue|17 — The M/M/c Queue]].

</details>

## Question 12
<!-- q: mcq id="43795c9b" marks="3" -->

A building has five identical lifts that any passenger can use. How should they be defined in GPSS/H?

- [ ] As five separate facilities used with SEIZE
- [x] As a storage of capacity 5, used with ENTER and LEAVE
- [ ] As a queue of capacity 5
- [ ] As one facility, since passengers queue anyway

<details><summary>Solution</summary>

A storage of capacity $5$: five identical parallel units. A single facility would serialise all passengers onto one lift.

**Revise:** [[systems-simulation/25-gpss-1|25 — GPSS/H 1]].

</details>

## Question 13
<!-- q: exact id="9cc2b8f0" marks="3" answer="7" -->
A model has `GENERATE 11,4`. What is the smallest possible gap between arrivals, in time units? (3 marks)

<details><summary>Solution</summary>

Formula: lower bound $= A - B = 11 - 4 = \mathbf{7}$ time units (arrivals uniform from $7$ to $15$).

**Revise:** [[systems-simulation/25-gpss-1|25 — GPSS/H 1]].

</details>

## Question 14
<!-- q: sketch id="71509af8" marks="3" -->

Draw the GPSS block diagram for this one-bay wash model: `GENERATE 8,2`, `QUEUE Line`, `SEIZE Bay`, `DEPART Line`, `ADVANCE 6,1`, `RELEASE Bay`, `TERMINATE 1`. (3 marks)

<details><summary>Solution</summary>

![Checkpoint 2 GPSS block diagram: GENERATE 8,2 flows to QUEUE Line, SEIZE Bay, DEPART Line, ADVANCE 6,1, RELEASE Bay and TERMINATE 1, the single-server heart of lesson 25.](images/ss-cp2-gpss-blocks.svg)

What to check:
- the seven blocks in order, each named as given;
- QUEUE before SEIZE and DEPART after SEIZE, so waiting is bounded by QUEUE–DEPART;
- matching names: Line with Line, Bay with Bay;
- ADVANCE sitting between SEIZE and RELEASE (the service), TERMINATE last.

**Revise:** [[systems-simulation/25-gpss-1|25 — GPSS/H 1]].

</details>

## Question 15
<!-- q: exact id="ea11ac3a" marks="3" answer="0.714286" sigfigs="2" -->
Parts arrive at a spray booth as `GENERATE 14,3` and are served as `ADVANCE 10,2`, one server. What utilisation should you expect in a long run? (3 marks)

<details><summary>Solution</summary>

Formula: expected utilisation $=$ mean service $/$ mean inter-arrival $= 10/14 \approx \mathbf{0.71}$.

**Revise:** [[systems-simulation/14-measuring-a-queue-1|14 — Measuring a Queue 1]] (utilisation) with [[systems-simulation/12-queueing-systems-1|12 — Queueing Systems 1]] (rates).

</details>

## Question 16
<!-- q: gap id="668f0263" marks="3" answers="clock;event list" -->

The ___ keeps track of simulation time, and the ___ holds the times of future events in increasing order.

<details><summary>Solution</summary>

**Clock**, then **event list** — the two-word machinery [[systems-simulation/11-discrete-event-simulation|lesson 11]]'s loop moves between.

**Revise:** [[systems-simulation/11-discrete-event-simulation|11 — Discrete-Event Simulation]].

</details>

## Question 17
<!-- q: mcq id="ad172f3e" marks="3" -->

A generator produces $0.05$, $0.15$, $0.25$, $0.35$, \ldots continuing in steps of $0.1$. The numbers spread evenly across $[0, 1]$, yet each one is perfectly predictable from its predecessor. Which property fails?

- [ ] Uniformity
- [x] Independence
- [ ] Both properties hold
- [ ] Neither; this is exactly a good generator

<details><summary>Solution</summary>

Independence. The spread is even — uniformity in the loose sense — but knowing one number determines the next with certainty, the evenly‑spaced trap of [[systems-simulation/18-random-numbers-1|lesson 18]].

**Revise:** [[systems-simulation/18-random-numbers-1|18 — Random Numbers 1]].

</details>

## Question 18
<!-- q: open id="df8669e3" marks="3" -->

A ticket office compares one window against two windows. Why should arrivals, service times and breakdowns each use their own random number stream in the comparison? (3 marks)

<details><summary>Solution</summary>

So changing the design does not reshuffle the randomness (1 mark): with separate streams both designs face identical arrival times and identical service times per customer. Any difference in waiting then comes from the extra window, not from a luckier sequence (1 mark for the fair-comparison point, 1 for naming the streams). One shared stream would let the extra window's extra service draws shift every later arrival as well (1 mark).

**Revise:** [[systems-simulation/20-random-numbers-3|20 — Random Numbers 3]].

</details>

## Question 19
<!-- q: exact id="3e6148c1" marks="3" answer="14" -->
One server, FIFO: customers arrive at minutes $3$, $4$, $10$ with service times $5$, $2$, $4$ minutes. At what minute does the third customer leave? (3 marks)

<details><summary>Solution</summary>

Customer 1: $3$ to $8$. Customer 2: starts $\max(4, 8) = 8$, leaves $10$. Customer 3: starts $\max(10, 10) = 10$, leaves $10 + 4 = \mathbf{14}$ minutes.

**Revise:** [[systems-simulation/11-discrete-event-simulation|11 — Discrete-Event Simulation]].

</details>

## Question 20
<!-- q: open id="c79471e0" marks="3" -->

Why are the M/M/1 formulas useful for checking a simulation even when the real system being modelled is not M/M/1? (3 marks)

<details><summary>Solution</summary>

Run the model first with exponential arrivals and service, where the formulas are exact (1 mark). If its averages match the formulas within sampling error, the model's logic is probably right (1 mark); then change the inputs to the real, non‑exponential ones, where only simulation gives the answer (1 mark). The formula case is a known‑answer test of the code, not a claim about the real system.

**Revise:** [[systems-simulation/16-littles-law-and-the-mm1-queue|16 — Little's Law and the M/M/1 Queue]].

</details>

## About this checkpoint

Where the questions came from: fresh examples written from [[systems-simulation/01-what-simulation-is|lesson 01]]–[[systems-simulation/25-gpss-1|lesson 25]], leaning on the newest sections (16–23, each covered at least once) with the queueing core of [[systems-simulation/11-discrete-event-simulation|lesson 11]]–[[systems-simulation/17-the-mmc-queue|lesson 17]] revisited. Every number is asserted in `scripts/diagrams/systems_simulation.py` (`ss22_checks`) before use; the GPSS picture comes from the same script.
