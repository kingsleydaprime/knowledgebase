---
id: e010d81d-e150-4f49-bc85-e66f44dec097
kind: checkpoint
minutes: 60
---

# Control Theory Checkpoint 1: Feedback, Modelling, Diagrams and Time Response

A 1-hour test on [[control-theory/01-what-control-theory-is-1|lesson 01]] to [[control-theory/24-stability-2|lesson 24]]: the feedback loop, modelling physical systems, block diagrams and signal flow graphs, time response, and stability. Take it when you have finished [[control-theory/24-stability-2|lesson 24]], before [[control-theory/25-stability-3|lesson 25]].

**Instructions:** answer **all 20 questions**. The paper is out of 60 marks. Time allowed: **1 hour**; you can pause it. Have paper, a pen and a calculator ready. The short questions are marked for you; for the longer ones, write your answer on paper, then mark yourself against the worked answer after you submit. All the questions use fresh examples, so you apply what you learned rather than remember the lessons' own examples.

## Question 1
<!-- q: exact id="c21408b3" marks="3" answer="4" tolerance="0.01" -->

A loop has loop gain product $GH = 4$. A disturbance that would move the output by $20$ units open-loop acts on it. By how much does the output move with the loop closed, in the same units? (3 marks)

<details><summary>Solution</summary>

The disturbance is divided by $1 + GH$: $20/(1+4) = \mathbf{4}$ units.

**Revise:** [[control-theory/01-what-control-theory-is-1|01 — What Control Theory Is 1: The Feedback Loop]].

</details>

## Question 2
<!-- q: mcq id="e99e98f1" marks="3" -->

What does feedforward do that feedback cannot?

- [ ] It replaces the sensor, so no measurement is needed
- [x] It acts on a measured disturbance before any error appears
- [ ] It removes the need for a model of the plant
- [ ] It increases the loop gain without limit

<details><summary>Solution</summary>

Feedforward measures the disturbance itself and cancels it upstream, so the error never forms. Feedback can only react to the error after it appears — and it needs no disturbance sensor, which is feedforward's cost.

**Revise:** [[control-theory/02-what-control-theory-is-2|02 — What Control Theory Is 2: Costs, Feedforward and Requirements]].

</details>

## Question 3
<!-- q: exact id="a176f094" marks="3" answer="0.75" tolerance="0.01" -->

A plant obeys $2\dot{x} + 8x = 6u$. What is its steady (zero-frequency) gain? (3 marks)

<details><summary>Solution</summary>

At steady state the derivative is zero, so gain $= 6/8 = \mathbf{0.75}$.

**Revise:** [[control-theory/03-modelling-1|03 — Modelling 1: From Physics to Transfer Functions]].

</details>

## Question 4
<!-- q: exact id="65a04dcf" marks="3" answer="0.5" tolerance="0.01" -->

An $RC$ circuit has $R = 2000\ \Omega$ and $C = 250\ \mu\text{F}$. What is its time constant, in seconds? (3 marks)

<details><summary>Solution</summary>

$\tau = RC = 2000 \times 0.00025 = \mathbf{0.5\ s}$.

**Revise:** [[control-theory/05-modelling-3|05 — Modelling 3: Transfer Functions of Electrical Circuits]].

</details>

## Question 5
<!-- q: exact id="f97b2edf" marks="3" answer="200" tolerance="1" -->

Two springs of $600\ \text{N/m}$ and $300\ \text{N/m}$ carry a load in series (end to end). What is the combined stiffness, in N/m? (3 marks)

<details><summary>Solution</summary>

Series stiffness: $1/k = 1/600 + 1/300$, so $k = (600 \times 300)/900 = \mathbf{200\ N/m}$ — softer than either spring alone.

**Revise:** [[control-theory/07-modelling-5|07 — Modelling 5: Translational Mechanical Systems]].

</details>

## Question 6
<!-- q: exact id="0dd77435" marks="3" answer="0.36" tolerance="0.01" -->

A gear ratio of $3$ (motor speed to load speed) reflects a load inertia of $0.04$ to the motor shaft. What is the reflected inertia? (3 marks)

<details><summary>Solution</summary>

Reflected inertia scales with the square of the ratio: $0.04 \times 3^2 = \mathbf{0.36}$.

**Revise:** [[control-theory/09-modelling-7|09 — Modelling 7: Rotational Systems and the DC Motor, Worked]].

</details>

## Question 7
<!-- q: exact id="7602186d" marks="3" answer="0.6" tolerance="0.01" -->

A drag force is $F = 0.01v^2$. At the operating point $v = 30$, what is the tangent (linearised) slope $dF/dv$? (3 marks)

<details><summary>Solution</summary>

$dF/dv = 0.02v$, so at $v = 30$ the slope is $\mathbf{0.6}$ force units per speed unit — the coefficient the linear model uses near that point.

**Revise:** [[control-theory/10-modelling-8|10 — Modelling 8: Linearisation and System Identification]].

</details>

## Question 8
<!-- q: exact id="94773b4f" marks="3" answer="36" tolerance="0.5" -->

A heater puts $12\ \text{W}$ into a block through a thermal resistance of $3\ \text{K/W}$. What is the steady temperature rise, in kelvins? (3 marks)

<details><summary>Solution</summary>

Steady rise $= qR = 12 \times 3 = \mathbf{36\ K}$.

**Revise:** [[control-theory/11-modelling-9|11 — Modelling 9: Thermal Systems]].

</details>

## Question 9
<!-- q: exact id="9b322296" marks="3" answer="2.4" tolerance="0.01" -->

A unity-feedback loop has forward-path gain $6$ and feedback-path gain $0.25$ in place of unity feedback. What is the closed-loop gain? (3 marks)

<details><summary>Solution</summary>

Closed loop $= G/(1 + GH) = 6/(1 + 6 \times 0.25) = 6/2.5 = \mathbf{2.4}$.

**Revise:** [[control-theory/13-block-diagrams-1|13 — Block Diagrams 1: Connections and the Feedback Rule]].

</details>

## Question 10
<!-- q: mcq id="dbb0a9f7" marks="3" -->

When a take-off point is moved backwards across a block of gain $G_a$, the signal it picks up must be multiplied by what, to keep the diagram equivalent?

- [ ] $G_a$
- [x] $1/G_a$
- [ ] $1 + G_a$
- [ ] Nothing — take-off points can always move freely

<details><summary>Solution</summary>

Moving a take-off point back across a block means the picked-up signal was smaller by $G_a$ upstream, so it must be scaled by $1/G_a$ to represent the same quantity. Moving a summing point forward carries the reciprocal factor, $G_a$.

**Revise:** [[control-theory/14-block-diagrams-2|14 — Block Diagrams 2: Reduction Rules]].

</details>

## Question 11
<!-- q: exact id="efe70353" marks="3" answer="7" tolerance="0.01" -->

A system obeys $C = 0.5R + 0.2D$. Find $C$ when $R = 8$ and $D = 15$. (3 marks)

<details><summary>Solution</summary>

Reference part: $0.5 \times 8 = 4$. Disturbance part: $0.2 \times 15 = 3$. Total $C = 4 + 3 = \mathbf{7}$ — superposition: handle each input alone with the others set to zero, then add.

**Revise:** [[control-theory/15-block-diagrams-3|15 — Block Diagrams 3: Multiple Inputs and Disturbances]].

</details>

## Question 12
<!-- q: mcq id="f2b33d7b" marks="3" -->

In a signal flow graph, a forward path is a path that:

- [ ] Visits every node exactly once
- [x] Goes from input to output without repeating a node
- [ ] Returns to its starting node
- [ ] Never touches a feedback branch

<details><summary>Solution</summary>

A forward path runs from the input node to the output node and repeats no node. Paths that return to their start are loops; a forward path may pass through nodes on loops, but never twice through any node.

**Revise:** [[control-theory/16-signal-flow-graphs-1|16 — Signal Flow Graphs 1: Nodes, Branches and Loops]].

</details>

## Question 13
<!-- q: exact id="e862c7e9" marks="3" answer="2" tolerance="0.01" -->

Mason's gain formula is applied to a graph whose forward-path gains sum to $3$ and whose determinant is $\Delta = 1.5$. What is the overall transfer function? (3 marks)

<details><summary>Solution</summary>

$T = (\text{sum of path gains})/\Delta = 3/1.5 = \mathbf{2}$ (here every path touches the single loop, so each cofactor is $1$).

**Revise:** [[control-theory/17-signal-flow-graphs-2|17 — Signal Flow Graphs 2: Mason's Gain Formula]].

</details>

## Question 14
<!-- q: exact id="c5bf213d" marks="3" answer="16.3" tolerance="0.5" -->

A second-order system has damping ratio $\zeta = 0.5$. What is its percentage overshoot on a step? (3 marks)

<details><summary>Solution</summary>

Overshoot $= \exp(-\pi\zeta/\sqrt{1-\zeta^2}) \times 100\% = \exp(-1.814) \times 100\% \approx \mathbf{16.3\%}$.

**Revise:** [[control-theory/20-time-response-2|20 — Time Response 2: Second-Order Systems and Step Specifications]].

</details>

## Question 15
<!-- q: exact id="cd31f25f" marks="3" answer="1.33" tolerance="0.05" -->

A high-order plant is dominated by a pole pair with real part $-3$. Estimate its 2% settling time, in seconds. (3 marks)

<details><summary>Solution</summary>

Settling is governed by the slowest pole: $T_s \approx 4/|\sigma| = 4/3 \approx \mathbf{1.33\ s}$.

**Revise:** [[control-theory/21-time-response-3|21 — Time Response 3: Dominant Poles and Time Delay]].

</details>

## Question 16
<!-- q: exact id="4e26b154" marks="3" answer="30" tolerance="0.5" -->

The characteristic equation is $s^3 + 6s^2 + 5s + K$. By Routh's test, what is the largest $K$ (exclusive) for which the loop is stable? (3 marks)

<details><summary>Solution</summary>

The $s^1$ row entry is proportional to $6 \times 5 - K$; stability needs it positive, so $K < \mathbf{30}$.

**Revise:** [[control-theory/24-stability-2|24 — Stability 2: Routh with the Gain Left In]].

</details>

## Question 17
<!-- q: sketch id="55894044" marks="3" -->

Sketch the unit-step response of a second-order system with $\zeta = 0.5$ and $\omega_n = 2\ \text{rad/s}$, from $t=0$ to $t=4\ \text{s}$. Mark the peak value, the peak time and the final value. (3 marks)

<details><summary>Solution</summary>

![Step response from 0 to 4 seconds for zeta 0.5 and natural frequency 2: the curve rises, peaks at 1.163 near 1.81 seconds, then settles at 1.](images/ct-test-cp1-step.svg)

What to check:
- the curve starts at the origin with zero initial slope and rises through 1 without first overshooting at the start;
- one peak only, marked at value 1.163 (16.3% overshoot) near $t = 1.81\ \text{s}$;
- damped ringing below and above 1 afterwards, settling onto the dashed final-value line at 1.

**Revise:** [[control-theory/20-time-response-2|20 — Time Response 2: Second-Order Systems and Step Specifications]].

</details>

## Question 18
<!-- q: open id="917e5970" marks="3" -->

Reduce this loop by the block rules, showing each step. An inner loop has forward gain $4$ and feedback gain $0.5$. Around it, an outer loop has forward gain $6$ and feedback gain $0.5$. Find the overall closed-loop gain. (3 marks)

<details><summary>Solution</summary>

Inner loop closed: $4/(1 + 4 \times 0.5) = 4/3 \approx 1.33$ (1 mark). Outer loop: forward path $6 \times 4/3 = 8$, closed gain $8/(1 + 8 \times 0.5) = 8/5 = \mathbf{1.6}$ (2 marks for the outer reduction). Reducing the innermost loop first keeps every denominator honest.

**Revise:** [[control-theory/14-block-diagrams-2|14 — Block Diagrams 2: Reduction Rules]].

</details>

## Question 19
<!-- q: exact id="cbe8d1d5" marks="3" answer="63.2" tolerance="0.5" -->

A first-order plant with time constant $\tau = 2\ \text{s}$ receives a step. At $t = 2\ \text{s}$, what percentage of its final value has it reached? (3 marks)

<details><summary>Solution</summary>

At $t = \tau$ a first-order response reaches $1 - e^{-1} \approx \mathbf{63.2\%}$ of its final value — the step-test definition of $\tau$.

**Revise:** [[control-theory/21-time-response-3|21 — Time Response 3: Dominant Poles and Time Delay]].

</details>

## Question 20
<!-- q: open id="e115f6d5" marks="3" -->

A requirements sheet demands step overshoot below $10\%$. A candidate second-order design has $\zeta = 0.707$. (a) Find its overshoot and give the verdict. (b) State one cost of simply raising the loop gain to chase a faster response. (3 marks)

<details><summary>Solution</summary>

(a) Overshoot $= \exp(-\pi(0.707)/\sqrt{1-0.5}) \approx \exp(-3.14) \approx \mathbf{4.3\%}$ (2 marks) — inside the $10\%$ limit, so the design passes on overshoot. (b) Higher gain generally costs phase margin and actuator effort, and amplifies sensor noise (1 mark for any one such cost, with its reason).

**Revise:** [[control-theory/02-what-control-theory-is-2|02 — What Control Theory Is 2: Costs, Feedforward and Requirements]].

</details>

## About this checkpoint

Where the questions came from: fresh examples written from [[control-theory/01-what-control-theory-is-1|lesson 01]]–[[control-theory/24-stability-2|lesson 24]], with at least one question on every lesson in that range (Q1–Q16 map one-to-one onto [[control-theory/01-what-control-theory-is-1|lesson 01]]–[[control-theory/24-stability-2|lesson 24]]; Q17–Q20 reinforce [[control-theory/02-what-control-theory-is-2|lesson 02]], [[control-theory/14-block-diagrams-2|lesson 14]], [[control-theory/19-time-response-1|lesson 19]] and [[control-theory/21-time-response-3|lesson 21]]). Every number is asserted in `scripts/diagrams/control_testing.py` (`checks_cp`) before use; the step-response picture comes from the same script run on the sketch question's own data. No real SSG 531, SSG 435 or SSG 522 paper is held in this vault, so this is a standard-format checkpoint written from the lessons, and says so.
