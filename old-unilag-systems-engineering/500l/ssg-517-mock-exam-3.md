---
id: b1170b8c-01fa-4089-b60b-68b0ccef2838
kind: exam
minutes: 120
choose: 4
---

# SSG 517 Mock Exam 3: Queues, GPSS and Random Numbers

A 2-hour mock in the SSG 517 format: answer four questions out of six, 15 marks each split 5 + 5 + 5, every question a short case study with fresh numbers. Sit it closed book, on paper, in one go.

**Instructions:** answer **four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**. Show all working for calculations — method marks are in the steps, not only the final figure. Draw neat diagrams where a question asks for one. The app counts your best four questions. Worked answers open after you submit; mark long answers against them honestly, step by step.

## Question 1

### (a) The third departure
<!-- q: exact id="59a1c681" marks="5" answer="9" -->

One server, FIFO: customers arrive at minutes $0$, $2$, $5$, $11$ with service times $4$, $3$, $2$, $2$ minutes. At what minute does the third customer leave? (5 marks)

<details><summary>Solution</summary>

Customer 1: $0$ to $4$ (1 mark). Customer 2: starts $\max(2, 4) = 4$, leaves $7$ (2 marks). Customer 3: starts $\max(5, 7) = 7$, leaves $7 + 2 = \mathbf{9}$ minutes (2 marks for the start rule applied again).

**Revise:** [[systems-simulation/11-discrete-event-simulation|11 — Discrete-Event Simulation]].

</details>

### (b) Mean delay for the same run
<!-- q: exact id="f4e2188e" marks="5" answer="1" -->

Same data: arrivals $0$, $2$, $5$, $11$ and services $4$, $3$, $2$, $2$ minutes, one server FIFO. What is the mean delay, in minutes? (5 marks)

<details><summary>Solution</summary>

Delays (start $-$ arrival): $0$, $2$, $2$, $0$ (3 marks for the three starts, including customer 4 starting at its arrival $11$). Mean delay $= (0 + 2 + 2 + 0)/4 = \mathbf{1}$ minute (2 marks for the sum and division).

**Revise:** [[systems-simulation/14-measuring-a-queue-1|14 — Measuring a Queue 1]].

</details>

### (c) The run on a timeline
<!-- q: sketch id="411adc35" marks="5" -->

Draw the run of part (a) on a timeline from $0$ to $13$, one row per customer, showing waiting and service. (5 marks)

<details><summary>Solution</summary>

![A timeline from minute 0 to 13: customer 1 is served 0 to 4, customer 2 waits 2 to 4 and is served 4 to 7, customer 3 waits 5 to 7 and is served 7 to 9, and customer 4 is served 11 to 13 with no wait.](../../systems-simulation/images/ss-m2-timeline.svg)

What to check:
- customer 1 served $0$–$4$ with no wait;
- customer 2 waiting $2$–$4$, then served $4$–$7$;
- customer 3 waiting $5$–$7$, then served $7$–$9$;
- customer 4 served $11$–$13$ with no wait after the idle gap $9$–$11$.

**Revise:** [[systems-simulation/15-measuring-a-queue-2|15 — Measuring a Queue 2]].

</details>

## Question 2

### (a) How many servers for stability?
<!-- q: exact id="6dd24776" marks="5" answer="3" -->

Customers arrive at $\lambda = 9$ per minute; each server handles $\mu = 4$ per minute. What is the fewest number of identical servers, sharing one line, that keeps the queue stable? (5 marks)

<details><summary>Solution</summary>

Offered load $a = 9/4 = 2.25$ (2 marks). Stability needs $\rho = a/c < 1$, i.e. $c > 2.25$ (2 marks), so $c = \mathbf{3}$ servers, giving $\rho = 0.75$ (1 mark). Two servers give $\rho = 1.125 > 1$: unstable.

**Revise:** [[systems-simulation/17-the-mmc-queue|17 — The M/M/c Queue]].

</details>

### (b) Probability the system is empty
<!-- q: exact id="f53c2090" marks="5" answer="0.0748" sigfigs="2" -->

Same queue with $c = 3$: $\lambda = 9$, $\mu = 4$ per minute. What is $P_0$, the probability the system is empty? (5 marks)

<details><summary>Solution</summary>

$a = 2.25$, $\rho = 0.75$ (1 mark). Sum $n = 0..2$: $1 + 2.25 + 2.53125 = 5.78125$ (2 marks). Last term: $(a^3/3!)/(1-\rho) = (11.3906/6)/0.25 \approx 1.8984/0.25 \approx 7.5938$ (1 mark). $P_0 = 1/(5.78125 + 7.5938) \approx \mathbf{0.075}$ (1 mark).

**Revise:** [[systems-simulation/17-the-mmc-queue|17 — The M/M/c Queue]].

</details>

### (c) Average wait for the same queue
<!-- q: exact id="540fbede" marks="5" answer="0.1893" sigfigs="2" -->

Same queue: $P(\text{wait}) \approx 7.5938 \times P_0 \approx 0.568$. What is $W_q$, the average wait in the queue, in minutes? (5 marks)

<details><summary>Solution</summary>

$L_q = P(\text{wait}) \times \rho/(1-\rho) \approx 0.568 \times 3 \approx 1.703$ customers (3 marks: formula, substitution, value). $W_q = L_q/\lambda \approx 1.703/9 \approx \mathbf{0.19}$ minutes (2 marks).

**Revise:** [[systems-simulation/17-the-mmc-queue|17 — The M/M/c Queue]].

</details>

## Question 3

### (a) The telephone block diagram
<!-- q: sketch id="9aabd8aa" marks="5" -->

Draw the block diagram for this telephone model: `GENERATE 1.667,1`; `GATE SNF Sets,Occupied`; `ENTER Sets`; `ADVANCE 3,1`; `LEAVE Sets`; `TABULATE Transit`; `TERMINATE 1`; with `Occupied: ADVANCE 5,1` then `TRANSFER ,Again`. `Sets` is a storage of capacity $2$. (5 marks)

<details><summary>Solution</summary>

![Telephone block diagram: GENERATE flows to a GATE checking the two-line storage; a free line goes through ENTER, ADVANCE 3,1, LEAVE, TABULATE and TERMINATE, while both lines busy sends the caller to Occupied for the redial wait and back through TRANSFER to the GATE.](../../systems-simulation/images/ss-m2-gpss.svg)

What to check:
- GATE as the decision diamond, with the yes path ENTER → ADVANCE → LEAVE → TABULATE → TERMINATE;
- the no path Occupied (ADVANCE 5,1) → TRANSFER back to the GATE, forming the redial loop;
- TABULATE immediately before TERMINATE, so $M1$ covers the whole attempt history.

**Revise:** [[systems-simulation/26-gpss-2|26 — GPSS/H 2]].

</details>

### (b) One blocked caller's total time
<!-- q: exact id="76bba2b0" marks="5" answer="6" -->

In the model of part (a), a caller finds both lines busy, waits a drawn $4$ minutes in `Occupied`, then on the retry talks for a drawn $2$ minutes. What total time $M1$ is tabulated at `TABULATE Transit`? (5 marks)

<details><summary>Solution</summary>

$M1$ counts everything since creation (2 marks): redial wait $4$ (2 marks) plus talk time $2$ (1 mark) $= \mathbf{6}$ minutes. Tabulating just before TERMINATE is what lets it include the failed first attempt.

**Revise:** [[systems-simulation/26-gpss-2|26 — GPSS/H 2]].

</details>

### (c) Adding a third line
<!-- q: open id="f8039247" marks="5" -->

The storage `Sets` is changed from capacity $2$ to capacity $3$. Explain two effects on the model and its tabulated transit times. (5 marks)

<details><summary>Solution</summary>

Fewer calls find all lines busy (2 marks): the GATE's no‑path to Occupied is taken less often, so fewer redial waits of about $5$ minutes are added into $M1$ and the tabulated transit‑time distribution shifts down and concentrates near the talk time (2 marks). Utilisation per line also falls (1 mark) — the same offered load spread over three lines instead of two — which the report's storage utilisation would show.

**Revise:** [[systems-simulation/26-gpss-2|26 — GPSS/H 2]].

</details>

## Question 4

### (a) One congruential step
<!-- q: exact id="ccbd7b6e" marks="5" answer="38" -->

Use the linear congruential method with $X_0 = 21$, $a = 11$, $c = 7$, $m = 100$. What is $X_1$? (5 marks)

<details><summary>Solution</summary>

Formula: $X_1 = (11 \times 21 + 7) \bmod 100 = 238 \bmod 100 = \mathbf{38}$ (full product 2 marks, remainder 2 marks, value 1 mark).

**Revise:** [[systems-simulation/19-random-numbers-2|19 — Random Numbers 2]].

</details>

### (b) A KS gap
<!-- q: exact id="c5424f2f" marks="5" answer="0.183333" sigfigs="2" -->

Three random numbers are $0.15$, $0.5$, $0.85$. In the Kolmogorov‑Smirnov test, what is $D^+$? (5 marks)

<details><summary>Solution</summary>

Sorted, with $i/N = 1/3, 2/3, 1$: gaps $i/N - R_{(i)}$ are $0.183$, $0.167$, $0.15$ (3 marks for the three gaps). Largest: $D^+ \approx \mathbf{0.18}$ (2 marks).

**Revise:** [[systems-simulation/21-testing-random-numbers-1|21 — Testing Random Numbers 1]].

</details>

### (c) A chi‑square statistic
<!-- q: exact id="3d19140d" marks="5" answer="10.6" -->
$60$ random numbers in $6$ equal classes give observed counts $18$, $12$, $10$, $8$, $7$, $5$. What is the chi‑square statistic? (5 marks)

<details><summary>Solution</summary>

Each class expects $60/6 = 10$ (1 mark). Squared deviations: $64, 4, 0, 4, 9, 25$, adding to $106$ (2 marks). $\chi_0^2 = 106/10 = \mathbf{10.6}$ (2 marks). Against $11.07$ for $5$ degrees of freedom at $\alpha = 0.05$ that would not reject uniformity — but the statistic itself is what was asked.

**Revise:** [[systems-simulation/22-testing-random-numbers-2|22 — Testing Random Numbers 2]].

</details>

## Question 5

### (a) The officer's utilisation
<!-- q: exact id="60b9c7bd" marks="5" answer="0.75" accept="3/4|75%" -->

Passengers arrive at a security desk with EXPO$(4)$ minutes between them; the check takes TRIA$(1, 2, 6)$ minutes. What utilisation should the officer have? (5 marks)

<details><summary>Solution</summary>

Triangular mean $= (1 + 2 + 6)/3 = 3$ minutes (2 marks). Utilisation $\approx$ mean service $/$ mean gap $= 3/4 = \mathbf{0.75}$ (3 marks: formula, substitution, value).

**Revise:** [[systems-simulation/40-arena-4|40 — Arena 4]].

</details>

### (b) Expected denials
<!-- q: exact id="ae44bec6" marks="5" answer="15" -->

The desk's DECIDE by chance denies $5\%$ of passengers. Of $300$ passengers reaching it, how many are expected to be denied? (5 marks)

<details><summary>Solution</summary>

Formula: expected count $=$ total $\times$ probability $= 300 \times 0.05 = \mathbf{15}$ passengers (285 cleared), the expectation the two DISPOSE counts should hover around across replications.

**Revise:** [[systems-simulation/40-arena-4|40 — Arena 4]].

</details>

### (c) Modelling walk‑aways
<!-- q: open id="3f2afcca" marks="5" -->

Passengers who see $6$ or more already waiting leave without joining. Write the Arena condition for this balking rule and say where its DISPOSE sits. (5 marks)

<details><summary>Solution</summary>

A condition‑based DECIDE **before** the PROCESS (2 marks), testing `NQ(queue) >= 6` on arrival (2 marks): true sends the passenger to its own Balked DISPOSE so lost customers are counted (1 mark); false continues into the queue and service as usual. Placing it after PROCESS would count nobody lost, since the decision must precede joining.

**Revise:** [[systems-simulation/40-arena-4|40 — Arena 4]].

</details>

## Question 6

### (a) One Euler step on the RC equation
<!-- q: exact id="ffedb898" marks="5" answer="5" -->

Euler on $dy/dt = (10 - y)/2$ with $h = 1$ from $y(0) = 0$: what is $y(1)$, in volts? (5 marks)

<details><summary>Solution</summary>

Slope at $0$: $(10 - 0)/2 = 5$ (2 marks). $y(1) = 0 + 1 \times 5 = \mathbf{5}$ volts (3 marks: step formula, substitution, value) — against exact $3.9347$, the usual Euler overshoot on this curve.

**Revise:** [[systems-simulation/47-simulating-continuous-systems|47 — Simulating Continuous Systems]].

</details>

### (b) Why RK4 improves on it
<!-- q: open id="3679950b" marks="5" -->

Explain, with the RC numbers of part (a), why RK4 at the same step landed at $3.9323$ volts instead of Euler's $5$ volts. (5 marks)

<details><summary>Solution</summary>

Euler travels the whole step along the starting slope $5$, the steepest point of this concave‑down curve, so it overshoots (2 marks). RK4 samples four slopes — start $5$, two midpoints $3.75$ and $4.0625$, trial endpoint $2.9688$ — and steps by their weighted average $(5 + 2(3.75) + 2(4.0625) + 2.9688)/6 \approx 3.9323$ (2 marks for the sampled slopes and averaging), landing within $0.003$ of exact $3.9347$ (1 mark). Four evaluations buy the falling slope inside the step.

**Revise:** [[systems-simulation/47-simulating-continuous-systems|47 — Simulating Continuous Systems]].

</details>

### (c) Stability at a reckless step
<!-- q: mcq id="c59bfeeb" marks="5" -->

Euler on $dy/dt = -y/2$ from $y(0) = 10$ is run with $h = 5$, producing $10, -15, 22.5, -33.75, \ldots$ What is the diagnosis?

- [ ] The exact solution oscillates
- [x] The step is unstable for this dynamics: each step multiplies the error by $1 - h/2 = -1.5$, flipping sign and growing
- [ ] RK4 would diverge identically at every step size
- [ ] The initial condition should have been $0$

<details><summary>Solution</summary>

Instability ([[systems-simulation/45-animation-software|lesson 45]]): at $h = 5$ Euler's amplification per step is $-1.5$, so the stepped values alternate and grow instead of decaying — a step‑size failure, not a property of the exact decay $10e^{-t/2}$.

**Revise:** [[systems-simulation/47-simulating-continuous-systems|47 — Simulating Continuous Systems]].

</details>

## About this mock exam

New questions in the format of the 2025/26 SSG 517 paper (2 hours, answer four of six, 15 marks split 5 + 5 + 5), applied to fresh case studies spanning [[systems-simulation/09-the-simulation-study-1|lesson 09]]–[[systems-simulation/45-animation-software|lesson 45]]. Every number is asserted in `scripts/diagrams/systems_simulation.py` (`ss22_checks`) before use; both pictures come from the same script run on the questions' own data.
