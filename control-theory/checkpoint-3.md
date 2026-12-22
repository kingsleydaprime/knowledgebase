---
id: 56153cd2-05ec-4eb6-abaa-38b4f1f5228c
kind: checkpoint
minutes: 60
---

# Control Theory Checkpoint 3: State Space, Optimal and Digital Control, Nonlinear Systems

A 1-hour test on [[control-theory/01-what-control-theory-is-1|lesson 01]] to [[control-theory/86-nonlinear-systems|lesson 86]], leaning on the newest stretch: state space and estimation, optimal control, digital control, and nonlinear systems. Take it when you have finished [[control-theory/86-nonlinear-systems|lesson 86]], before [[control-theory/87-phase-plane-1|lesson 87]].

**Instructions:** answer **all 20 questions**. The paper is out of 60 marks. Time allowed: **1 hour**; you can pause it. Have paper, a pen and a calculator ready. The short questions are marked for you; for the longer ones, write your answer on paper, then mark yourself against the worked answer after you submit. All the questions use fresh examples, so you apply what you learned rather than remember the lessons' own examples.

## Question 1
<!-- q: exact id="73259576" marks="3" answer="-10" tolerance="0.1" -->

For $A = \begin{bmatrix}-3 & 7 \\ 0 & -7\end{bmatrix}$, what is the sum of the eigenvalues? (3 marks)

<details><summary>Solution</summary>

The eigenvalues sum to the trace: $-3 + (-7) = \mathbf{-10}$ (for a triangular matrix they are the diagonal entries themselves).

**Revise:** [[control-theory/57-state-space-2|57 — State Space 2: Solution, Eigenvalues and Conversions]].

</details>

## Question 2
<!-- q: exact id="937d93dd" marks="3" answer="7" tolerance="0.1" -->

A transfer function has denominator $s^2 + 7s + 12$. In controllable canonical form, what is the $a_1$ coefficient (the $s$ coefficient)? (3 marks)

<details><summary>Solution</summary>

The $s$ coefficient of the denominator is $\mathbf{7}$ — it becomes the $-a_1$ entry of the companion matrix's bottom row.

**Revise:** [[control-theory/59-state-space-4|59 — State Space 4: From Transfer Function to State Space]].

</details>

## Question 3
<!-- q: exact id="cb30c9ed" marks="3" answer="0.812" tolerance="0.01" -->

A scalar state obeys $\dot{x} = -2x$ with $x(0) = 6$. Find $x(1)$. (3 marks)

<details><summary>Solution</summary>

$x(t) = 6e^{-2t}$, so $x(1) = 6e^{-2} \approx \mathbf{0.812}$.

**Revise:** [[control-theory/60-state-space-5|60 — State Space 5: Solving the State Equation with Laplace]].

</details>

## Question 4
<!-- q: exact id="ed3ad197" marks="3" answer="16" tolerance="0.5" -->

An analogue integrator with $RC = 0.5\ \text{s}$ receives a constant input of $8$. How fast does its output change (magnitude, units per second)? (3 marks)

<details><summary>Solution</summary>

Rate magnitude $= |\text{input}|/RC = 8/0.5 = \mathbf{16}$ units per second (in the negative direction for a positive input on the inverting integrator).

**Revise:** [[control-theory/61-analogue-computer-simulation|61 — Analogue Computer Simulation]].

</details>

## Question 5
<!-- q: exact id="c8878828" marks="3" answer="-3" tolerance="0.1" -->

For $A = \mathrm{diag}(-2, -5)$ and $B = [1, 1]^T$, compute the determinant of the controllability matrix $[B\ AB]$. (3 marks)

<details><summary>Solution</summary>

$[B\ AB] = \begin{bmatrix}1 & -2 \\ 1 & -5\end{bmatrix}$, determinant $= (1)(-5) - (-2)(1) = \mathbf{-3}$: nonzero, so the system is controllable.

**Revise:** [[control-theory/62-controllability-and-observability-1|62 — Controllability and Observability 1: The Rank Tests]].

</details>

## Question 6
<!-- q: exact id="0d4bd8d7" marks="3" answer="5" tolerance="0.1" -->

A double integrator $\ddot{x} = u$ under $u = -k_1x - k_2\dot{x}$ must have poles at $-1$ and $-4$. What is the velocity gain $k_2$? (3 marks)

<details><summary>Solution</summary>

Desired polynomial $(s+1)(s+4) = s^2 + 5s + 4$, so $k_2 = \mathbf{5}$ (and $k_1 = 4$).

**Revise:** [[control-theory/64-pole-placement-1|64 — Pole Placement 1: State Feedback and Choosing Poles]].

</details>

## Question 7
<!-- q: exact id="3433a18f" marks="3" answer="-10" tolerance="0.5" -->

A scalar plant $\dot{x} = 3x + u$ is observed with $y = x$ and observer gain $L = 13$. Where is the estimation-error pole? (3 marks)

<details><summary>Solution</summary>

Error pole $= a - L = 3 - 13 = \mathbf{-10}$: estimation error decays ten times per second-scale $e^{-10t}$.

**Revise:** [[control-theory/66-observers-1|66 — Observers 1: The Luenberger Observer]].

</details>

## Question 8
<!-- q: exact id="e4ad6910" marks="3" answer="0.8" tolerance="0.01" -->

A Kalman filter has prior variance $P = 16$ and measurement variance $R = 4$. What is the gain? (3 marks)

<details><summary>Solution</summary>

$K = P/(P+R) = 16/20 = \mathbf{0.8}$: the measurement is trusted four times as much as the prediction, in variance terms.

**Revise:** [[control-theory/68-kalman-filter-1|68 — The Kalman Filter 1: Predict, Update and Tuning]].

</details>

## Question 9
<!-- q: exact id="2c441f6f" marks="3" answer="-2" tolerance="0.05" -->

In a discrete optimal plan, stationarity gives $u_k = -\lambda_{k+1}/r$. With $\lambda_{k+1} = 10$ and $r = 5$, find $u_k$. (3 marks)

<details><summary>Solution</summary>

$u_k = -10/5 = \mathbf{-2}$.

**Revise:** [[control-theory/70-optimal-control-1|70 — Optimal Control 1: The Performance Index and the Discrete Recipe]].

</details>

## Question 10
<!-- q: exact id="c54f2eaf" marks="3" answer="16" tolerance="0.5" -->

Two steps must achieve $u_0 + u_1 = 8$ minimising $J = \tfrac12(u_0^2 + u_1^2)$. What is the minimum cost? (3 marks)

<details><summary>Solution</summary>

Equal split is cheapest: $u_0 = u_1 = 4$, cost $= \tfrac12(16+16) = \mathbf{16}$.

**Revise:** [[control-theory/72-optimal-control-3|72 — Optimal Control 3: Minimum-Energy Control and Deadbeat]].

</details>

## Question 11
<!-- q: exact id="0ca2e954" marks="3" answer="2.2" tolerance="0.05" -->

A scalar Riccati sweep has $A = 0.5$, $B = 1$, $Q = 2$, $R = 1$ and next-step $P = 4$. Work one step back and give the new $P$. (3 marks)

<details><summary>Solution</summary>

Gain $K = APB/(R+B^2P) = (0.5 \times 4)/(1+4) = 0.4$. New $P = Q + A^2P - APBK = 2 + 1 - 0.8 = \mathbf{2.2}$.

**Revise:** [[control-theory/74-optimal-control-5|74 — Optimal Control 5: The Discrete Riccati Equation]].

</details>

## Question 12
<!-- q: exact id="b48f9cb8" marks="3" answer="-2" tolerance="0.05" -->

Continuous-time stationarity gives $u = -\lambda/(2r)$. With $\lambda = 12$ and $r = 3$, find $u$. (3 marks)

<details><summary>Solution</summary>

$u = -12/(2 \times 3) = -12/6 = \mathbf{-2}$.

**Revise:** [[control-theory/76-optimal-control-7|76 — Optimal Control 7: Continuous Time and the Euler–Lagrange Equations]].

</details>

## Question 13
<!-- q: exact id="29e60e07" marks="3" answer="4" tolerance="0.1" -->

For the linear-quadratic regulator (LQR) with $\dot{x} = u$ (so $a = 0$), $b = 1$, $q = 16$, $r = 1$: the scalar Riccati equation is $-P^2 + 16 = 0$. What is the feedback gain $K = P$? (3 marks)

<details><summary>Solution</summary>

$P = \sqrt{16} = \mathbf{4}$ (positive root), so $K = \mathbf{4}$ and the closed-loop pole sits at $-4$.

**Revise:** [[control-theory/78-lqr-1|78 — LQR 1: The Riccati Solution and Choosing Weights]].

</details>

## Question 14
<!-- q: exact id="0ec3b695" marks="3" answer="2" tolerance="0.05" -->

A plant obeys $x_{k+1} = 0.5x_k + u_k$ with $x_0 = 8$ and $u_k = 0$. Find $x_2$. (3 marks)

<details><summary>Solution</summary>

$x_1 = 4$, $x_2 = \mathbf{2}$.

**Revise:** [[control-theory/80-lqg-and-mpc-1|80 — LQG and MPC 1: Lost Margins and Receding Horizons]].

</details>

## Question 15
<!-- q: exact id="e11baf66" marks="3" answer="0.135" tolerance="0.005" -->

A pole at $s = -20$ is sampled with $T = 0.1\ \text{s}$. Where does it land in the $z$-plane? (3 marks)

<details><summary>Solution</summary>

$z = e^{sT} = e^{-2} \approx \mathbf{0.135}$.

**Revise:** [[control-theory/82-digital-control-1|82 — Digital Control 1: Sampling and the z-Transform]].

</details>

## Question 16
<!-- q: exact id="85d360d9" marks="3" answer="0.333" tolerance="0.01" -->

A pole at $s = -2$ is discretised by the Tustin (bilinear) substitution with $T = 0.5\ \text{s}$. Find its $z$ value. (3 marks)

<details><summary>Solution</summary>

$z = (1 + sT/2)/(1 - sT/2) = (1 - 0.5)/(1 + 0.5) = 0.5/1.5 \approx \mathbf{0.333}$.

**Revise:** [[control-theory/84-digital-control-3|84 — Digital Control 3: Discretising and Implementing a Controller]].

</details>

## Question 17
<!-- q: mcq id="0574c487" marks="3" -->

For $\dot{x} = x - x^3$, the equilibrium at $x = 1$ is:

- [ ] Unstable, because the slope there is positive
- [x] Stable, because the slope $1 - 3x^2$ is negative there
- [ ] Marginal, like every equilibrium of a cubic
- [ ] Not an equilibrium at all

<details><summary>Solution</summary>

$1 - 1 = 0$, so $x=1$ is an equilibrium; the slope $f'(1) = 1 - 3 = -2 < 0$ pushes perturbations back, so it is (locally) stable. The equilibrium at $0$ has slope $+1$ and is the unstable one.

**Revise:** [[control-theory/86-nonlinear-systems|86 — Nonlinear Systems]].

</details>

## Question 18
<!-- q: sketch id="7a734238" marks="3" -->

A signal $x(t) = \sin(4\pi t)$ is sampled every $T = 0.1\ \text{s}$ (sampling frequency $10\ \text{Hz}$) and held between samples. Sketch the sampled-and-held signal from $t=0$ to $t=1\ \text{s}$, marking the sample values at $t = 0.1\ \text{s}$ and $t = 0.3\ \text{s}$. (3 marks)

<details><summary>Solution</summary>

![Samples of a sine at 2 hertz every 0.1 seconds from 0 to 1 second, held between samples: values 0, plus 0.951, plus 0.588, minus 0.588 and minus 0.951 repeating.](images/ct-test-cp3-sampling.svg)

What to check:
- stems (samples) every $0.1\ \text{s}$ on a $10\ \text{Hz}$ grid, five samples per $0.5\ \text{s}$ cycle;
- sample at $0.1\ \text{s}$ marked $+0.951$ and the held level flat until the next sample;
- sample at $0.3\ \text{s}$ marked $-0.588$, with the held steps joining sample to sample (staircase), not a smooth sine.

**Revise:** [[control-theory/82-digital-control-1|82 — Digital Control 1: Sampling and the z-Transform]].

</details>

## Question 19
<!-- q: open id="a61b8e31" marks="3" -->

A diagonal state system has $A = \mathrm{diag}(-1, -4)$ and $x(0) = [6, 8]$, with no input. Find $x(1)$, component by component, via the Laplace-domain solution. (3 marks)

<details><summary>Solution</summary>

Each channel solves independently: $X_1(s) = 6/(s+1)$ and $X_2(s) = 8/(s+4)$, so $x_1(t) = 6e^{-t}$ and $x_2(t) = 8e^{-4t}$ (2 marks). At $t=1$: $x_1 = 6e^{-1} \approx \mathbf{2.21}$ and $x_2 = 8e^{-4} \approx \mathbf{0.147}$ (1 mark). The fast channel is effectively finished while the slow one still carries most of its start value.

**Revise:** [[control-theory/57-state-space-2|57 — State Space 2: Solution, Eigenvalues and Conversions]] and [[control-theory/60-state-space-5|60 — State Space 5: Solving the State Equation with Laplace]].

</details>

## Question 20
<!-- q: open id="91b5688e" marks="3" -->

(a) For LQR with $\dot{x} = u$, $q = 9$, $r = 1$, give the gain and closed-loop pole. (b) The actuator saturates at $|u| \le 2$. Why can model predictive control (MPC) respect that limit while plain LQR cannot, in one or two sentences? (3 marks)

<details><summary>Solution</summary>

(a) $-P^2 + 9 = 0$ gives $P = 3$, so $K = \mathbf{3}$ and the pole is at $\mathbf{-3}$ (2 marks). (b) MPC optimises a finite-horizon plan with the input bounds written into the optimisation, so its first move never commands more than the limit; LQR is an unconstrained linear law whose command grows without bound as the state grows (1 mark).

**Revise:** [[control-theory/78-lqr-1|78 — LQR 1: The Riccati Solution and Choosing Weights]] and [[control-theory/80-lqg-and-mpc-1|80 — LQG and MPC 1: Lost Margins and Receding Horizons]].

</details>

## About this checkpoint

Where the questions came from: fresh examples written from [[control-theory/01-what-control-theory-is-1|lesson 01]]–[[control-theory/86-nonlinear-systems|lesson 86]], leaning on the newest stretch with at least one question on every lesson from 34 to 50 (Q1–Q17 map one-to-one onto [[control-theory/57-state-space-2|lesson 57]]–[[control-theory/86-nonlinear-systems|lesson 86]]; Q18–Q20 reinforce [[control-theory/57-state-space-2|lesson 57]], [[control-theory/60-state-space-5|lesson 60]], [[control-theory/78-lqr-1|lesson 78]], [[control-theory/80-lqg-and-mpc-1|lesson 80]] and [[control-theory/82-digital-control-1|lesson 82]]). Every number is asserted in `scripts/diagrams/control_testing.py` (`checks_cp`) before use; the sampled-signal picture comes from the same script run on the sketch question's own data. No real SSG 531, SSG 435 or SSG 522 paper is held in this vault, so this is a standard-format checkpoint written from the lessons, and says so.
