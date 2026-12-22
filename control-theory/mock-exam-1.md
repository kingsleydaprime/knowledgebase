---
id: c322861d-cd42-41c7-9fea-fa4d6aa3faf1
kind: exam
minutes: 180
choose: 4
---

# Control Theory Mock Exam 1

A 3-hour whole-subject mock in standard university format: six questions, answer any four. Sit it closed book, on paper, in one go. This mock samples every part of the subject (see the About note); Mocks 2 and 3 sample the same ground differently, and together the three mocks test every lesson.

**Instructions:** answer **any four questions out of six**. Each question carries 20 marks (four parts of 5 marks), so the paper is out of 80 marks. Time allowed: **3 hours**. Show all working for calculations — method marks are in the steps, not only the final figure. Draw neat diagrams where a question asks for one. The app counts your best four questions. Worked answers open after you submit; mark long answers against them honestly, step by step.

## Question 1

A motor drive is being commissioned: a sensor amplifier, a nonlinear load, and a rewired feedback take-off.

### (a) Disturbance division
<!-- q: open id="7ccc5bed" marks="5" -->

The loop gain product is $GH = 24$ and an output disturbance of $100$ units acts. Find the closed-loop movement and state the general rule. (5 marks)

<details><summary>Solution</summary>

Closed-loop movement $= 100/(1+24) = \mathbf{4}$ units (3 marks: formula and value). Rule: feedback divides any output disturbance — and any plant change — by $1+GH$; the division is the benefit, whatever the disturbance (2 marks).

**Revise:** [[control-theory/01-what-control-theory-is-1|01 — What Control Theory Is 1: The Feedback Loop]].

</details>

### (b) Sensor amplifier gain
<!-- q: open id="d5ad5aa0" marks="5" -->

A non-inverting amplifier has $R_1 = 2\ \text{k}\Omega$ to ground and $R_f = 18\ \text{k}\Omega$ in feedback. Find its gain, and its output for a $0.4\ \text{V}$ input. (5 marks)

<details><summary>Solution</summary>

Gain $= 1 + R_f/R_1 = 1 + 18/2 = \mathbf{10}$ (3 marks). Output $= 10 \times 0.4 = \mathbf{4\ V}$ (2 marks). The $+1$ is the part students drop; with resistor ratios this large it is a 10% error, not a detail (in the marks).

**Revise:** [[control-theory/06-modelling-4|06 — Modelling 4: Electrical Circuits, Worked]].

</details>

### (c) Tangent model against the truth
<!-- q: open id="40469fae" marks="5" -->

A load force is $F = 0.05v^2$. At $v_0 = 10$ the speed rises by $2$. Compare the linearised prediction of the force increase with the true increase. (5 marks)

<details><summary>Solution</summary>

Tangent slope at $10$: $dF/dv = 0.1v = \mathbf{1.0}$ (2 marks). Linear prediction for $\Delta v = 2$: $+2.0$ (1 mark). True increase: $0.05(12^2 - 10^2) = 0.05 \times 44 = \mathbf{2.2}$ (2 marks). The tangent under-predicts by $0.2$ because the curve bends away — linearisation is local, and the error is the price of leaving its neighbourhood.

**Revise:** [[control-theory/10-modelling-8|10 — Modelling 8: Linearisation and System Identification]].

</details>

### (d) Moving a take-off point
<!-- q: open id="0cbcf17f" marks="5" -->

A take-off picking up $0.2$ of the output sits downstream of a block of gain $5$. It is moved upstream of that block. What does the pick-off become? The forward path gain is $10$. Find the new closed-loop gain. (5 marks)

<details><summary>Solution</summary>

Upstream, the same physical point is smaller by the block gain $5$, so the pick-off must be multiplied by $5$: $0.2 \times 5 = \mathbf{1.0}$ (3 marks — the inverted move: backwards across a block multiplies by the block gain). New closed loop $= 10/(1 + 10 \times 1.0) = 10/11 \approx \mathbf{0.909}$ (2 marks).

**Revise:** [[control-theory/14-block-diagrams-2|14 — Block Diagrams 2: Reduction Rules]].

</details>

## Question 2

A graph, a stability range, a disturbance error, and one PID instant.

### (a) Mason's formula
<!-- q: open id="fc97ac06" marks="5" -->

A signal flow graph has two forward paths of gains $3$ and $5$, and one loop of gain $-2$ touching both paths. Find the overall transfer function by Mason's formula. (5 marks)

<details><summary>Solution</summary>

Determinant $\Delta = 1 - (\text{loop gain}) = 1 - (-2) = \mathbf{3}$ (2 marks). Both paths touch the loop, so both cofactors are $1$: $T = (3 + 5)/3 = \mathbf{2.67}$ (to 3 s.f.) (3 marks).

**Revise:** [[control-theory/17-signal-flow-graphs-2|17 — Signal Flow Graphs 2: Mason's Gain Formula]].

</details>

### (b) Gain range by Routh
<!-- q: open id="ee2317a2" marks="5" -->

The characteristic equation is $s^3 + 7s^2 + 6s + K$. Find the range of $K$ for stability. (5 marks)

<details><summary>Solution</summary>

Routh's table: the $s^1$ entry is proportional to $7 \times 6 - K = 42 - K$ (3 marks for the table). Stability needs every first-column entry positive, so $\mathbf{0 < K < 42}$ (2 marks).

**Revise:** [[control-theory/24-stability-2|24 — Stability 2: Routh with the Gain Left In]].

</details>

### (c) Disturbance error
<!-- q: open id="767fe764" marks="5" -->

A unity-feedback type 0 loop has $K_p = 14$. An output disturbance of $30$ units acts. Find the steady-state error it causes. (5 marks)

<details><summary>Solution</summary>

Disturbance error $= D/(1+K_p) = 30/15 = \mathbf{2}$ units (3 marks for the formula applied, 2 marks for the value with units). The same $1+K_p$ that sets the step error also divides the disturbance.

**Revise:** [[control-theory/28-steady-state-error-3|28 — Steady-State Error 3: Non-Unity Feedback]].

</details>

### (d) PID output and windup
<!-- q: open id="2af3e0cb" marks="5" -->

A PID controller has $K_p = 8$, $K_i = 2$, $K_d = 0.5$. At one instant $e = 2$, the integral of error is $5$, and the error rate is $-1$. Find the output. Then explain, in one or two sentences, what integral windup is and the standard fix. (5 marks)

<details><summary>Solution</summary>

Output $= 8(2) + 2(5) + 0.5(-1) = 16 + 10 - 0.5 = \mathbf{25.5}$ (3 marks). Windup: while the actuator is saturated the error persists and the integral keeps growing, so the controller overshoots long after the error changes sign (1 mark); anti-windup stops or back-calculates the integral while saturated (1 mark).

**Revise:** [[control-theory/35-pid-control-4|35 — PID Control 4: Setpoint Weighting, Implementation and Cascade]].

</details>

## Question 3

Loop shaping decisions, a Bode plot read backwards, delay, and a decaying state.

### (a) Lead phase needed
<!-- q: open id="14b459a1" marks="5" -->

A design needs phase margin $55^\circ$; the uncompensated loop shows $35^\circ$ at the intended crossover. Allowing $5^\circ$ for the pole that follows the zero, what phase must a lead compensator add there? (5 marks)

<details><summary>Solution</summary>

Deficiency $= 55 - 35 = 20^\circ$ (2 marks). Add the $5^\circ$ safety allowance for the compensator's own pole: lead must contribute $\mathbf{25^\circ}$ at crossover (3 marks). Without the allowance the realised margin falls short of target by roughly that $5^\circ$.

**Revise:** [[control-theory/40-root-locus-design-1|40 — Design by Root Locus 1: Lead and Lag Compensators]].

</details>

### (b) Reading a Bode plot backwards
<!-- q: open id="c89e6d24" marks="5" -->

A Bode magnitude plot starts falling at $-20\ \text{dB/decade}$; at $\omega = 2$ the slope steepens to $-40\ \text{dB/decade}$; at $\omega = 20$ it shallows back to $-20\ \text{dB/decade}$. Identify the type, and the pole and zero locations. (5 marks)

<details><summary>Solution</summary>

Starting slope $-20\ \text{dB/decade}$ means one integrator: $\mathbf{type\ 1}$ (2 marks). Steepening by $-20$ at $\omega=2$ is a pole at $\mathbf{-2}$; shallowing by $+20$ at $\omega=20$ is a zero at $\mathbf{-20}$ (3 marks). Slope changes are the plot's table of contents: read them in order and the transfer function rebuilds itself.

**Revise:** [[control-theory/47-frequency-response-5|47 — Frequency Response 5: Reading Bode Plots and Design by Gain Adjustment]].

</details>

### (c) Delay margin against a change
<!-- q: open id="cafd6324" marks="5" -->

A loop has phase margin $40^\circ$ at crossover $2\ \text{rad/s}$. A proposed sensor change adds $0.2\ \text{s}$ delay. Decide whether it survives. (5 marks)

<details><summary>Solution</summary>

Delay margin $= \text{PM(rad)}/\omega_c = (40\pi/180)/2 \approx \mathbf{0.349\ s}$ (3 marks). The added $0.2\ \text{s}$ is inside the margin, so the loop survives — with $0.15\ \text{s}$ to spare (2 marks for the verdict with the comparison).

**Revise:** [[control-theory/52-nyquist-4|52 — Nyquist 4: Uncertainty and Fundamental Limits]].

</details>

### (d) Two decaying states
<!-- q: open id="38fec5ac" marks="5" -->

A diagonal system has $A = \mathrm{diag}(-1, -6)$ and $x(0) = [10, 12]$, no input. Find $x(1)$. (5 marks)

<details><summary>Solution</summary>

Each channel decays on its own pole: $x_1(t) = 10e^{-t}$, $x_2(t) = 12e^{-6t}$ (3 marks). At $t=1$: $x_1 \approx \mathbf{3.68}$, $x_2 \approx \mathbf{0.030}$ (2 marks). The fast channel is gone for practical purposes; the slow one still carries over a third of its start.

**Revise:** [[control-theory/57-state-space-2|57 — State Space 2: Solution, Eigenvalues and Conversions]].

</details>

## Question 4

Simulating on an old machine, estimating a state, reaching a target cheaply, and the standard optimal law.

### (a) Amplitude scaling
<!-- q: open id="f705bdb8" marks="5" -->

A signal peaks at $180$ units. The machine's safe limit is $10$ units. (i) What amplitude scale factor $s$ (divide by $s$) keeps the peak at $6$ units? (ii) A student uses $s = 15$ instead. What goes wrong? (5 marks)

<details><summary>Solution</summary>

(i) $s = 180/6 = \mathbf{30}$ (2 marks). (ii) Peak on the machine $= 180/15 = 12 > 10$: the trace clips flat at the limit and the true peak is lost, however carefully it is read (3 marks). Scale is chosen from the expected peak first; readings are multiplied back by $s$ afterwards.

**Revise:** [[control-theory/61-analogue-computer-simulation|61 — Analogue Computer Simulation]].

</details>

### (b) Observer gain for a pole
<!-- q: open id="7e14fa15" marks="5" -->

A scalar plant is $\dot{x} = -2x + u$ with $y = x$. Choose the observer gain $L$ so the estimation-error pole is at $-12$. (5 marks)

<details><summary>Solution</summary>

Error dynamics have pole $a - L$ (2 marks). Setting $-2 - L = -12$ gives $L = \mathbf{10}$ (3 marks). The observer is then roughly six times faster than the plant pole at $-2$, so the estimate settles long before the state moves much.

**Revise:** [[control-theory/66-observers-1|66 — Observers 1: The Luenberger Observer]].

</details>

### (c) Deadbeat with least effort
<!-- q: open id="baf136ec" marks="5" -->

A plant obeys $x_{k+1} = x_k + 2u_k$ with $x_0 = 0$. In two steps it must reach $x_2 = 8$. Minimising $\tfrac12(u_0^2+u_1^2)$, find the inputs and the cost. (5 marks)

<details><summary>Solution</summary>

$x_2 = 2u_0 + 2u_1 = 8$, so $u_0 + u_1 = 4$ (2 marks). Minimum effort spreads evenly: $u_0 = u_1 = \mathbf{2}$ (2 marks), cost $= \tfrac12(4+4) = \mathbf{4}$ (1 mark). Two steps is also the fastest possible arrival — deadbeat and minimum-energy coincide here.

**Revise:** [[control-theory/72-optimal-control-3|72 — Optimal Control 3: Minimum-Energy Control and Deadbeat]].

</details>

### (d) Scalar LQR
<!-- q: open id="69093dca" marks="5" -->

For the linear-quadratic regulator (LQR) with $\dot{x} = u$, $q = 25$, $r = 1$, solve the scalar Riccati equation $-P^2 + 25 = 0$ and give the gain and closed-loop pole. (5 marks)

<details><summary>Solution</summary>

$P = \mathbf{5}$ (positive root) (2 marks); gain $K = P = \mathbf{5}$ (1 mark); closed-loop pole $= -K = \mathbf{-5}$ (2 marks). Raising $q$ from $9$ to $25$ (against the same $r=1$) moved the pole from $-3$ to $-5$: the weights are the tuning knobs.

**Revise:** [[control-theory/78-lqr-1|78 — LQR 1: The Riccati Solution and Choosing Weights]].

</details>

## Question 5

Discretising, a phase portrait, a divergence test, and an energy proof.

### (a) Tustin pole map
<!-- q: open id="522ed3a9" marks="5" -->

A pole at $s = -6$ is discretised with $T = 0.2\ \text{s}$ by the Tustin substitution. Find its $z$ value and say whether stability is preserved. (5 marks)

<details><summary>Solution</summary>

$z = (1 + sT/2)/(1 - sT/2) = (1 - 0.6)/(1 + 0.6) = \mathbf{0.25}$ (3 marks). Inside the unit circle, so a stable pole stays stable (2 marks). Tustin also puts the whole left half-plane inside the circle — the mapping's one guarantee.

**Revise:** [[control-theory/84-digital-control-3|84 — Digital Control 3: Discretising and Implementing a Controller]].

</details>

### (b) Phase portrait sketch
<!-- q: sketch id="1bb122b5" marks="5" -->

For $\dot{x}_1 = -x_1 - 2x_2$, $\dot{x}_2 = 2x_1 - x_2$, sketch the phase portrait: mark the equilibrium, draw trajectories from at least two starting points, and put arrowheads showing the direction of motion. (5 marks)

<details><summary>Solution</summary>

![Phase portrait with axes from minus 3 to 3: four trajectories spiral inward toward the origin, each marked with an arrowhead.](images/ct-test-m1-phase.svg)

What to check:
- the only equilibrium marked at the origin (trace $-2$, determinant $5$);
- trajectories from different starts curving the same rotational sense (counterclockwise here) while shrinking;
- arrowheads pointing along decreasing radius — a stable spiral, eigenvalues $-1 \pm 2j$, not closed orbits and not a centre.

**Revise:** [[control-theory/89-phase-plane-3|89 — Phase Plane 3: The Equilibria of Linear Systems]].

</details>

### (c) Bendixson's test
<!-- q: open id="e4b67579" marks="5" -->

For $\dot{x} = x - x^3 - y$, $\dot{y} = x - 3y$, compute the divergence and state what Bendixson's criterion concludes about closed orbits. (5 marks)

<details><summary>Solution</summary>

Divergence $= \partial\dot{x}/\partial x + \partial\dot{y}/\partial y = (1 - 3x^2) - 3 = \mathbf{-2 - 3x^2} < 0$ everywhere (3 marks). Areas strictly shrink under the flow, so no closed orbit can exist in any simply connected region (2 marks). Failing the test would prove nothing; passing it is decisive.

**Revise:** [[control-theory/95-limit-cycles-3|95 — Limit Cycles 3: Proving They Exist or Don't]].

</details>

### (d) A Lyapunov proof
<!-- q: open id="90c8b30c" marks="5" -->

For $\dot{x} = -x$, $\dot{y} = -2y$ with $V = x^2 + 2y^2$, find $\dot{V}$ along trajectories and conclude about the origin. (5 marks)

<details><summary>Solution</summary>

$\dot{V} = 2x(-x) + 4y(-2y) = \mathbf{-2x^2 - 8y^2}$ (3 marks), negative definite and zero only at the origin, so the origin is asymptotically stable — globally, since $V \to \infty$ as the state grows (2 marks).

**Revise:** [[control-theory/101-lyapunov-stability-3|101 — Lyapunov Stability 3: The Direct Method]].

</details>

## Question 6

A sector disc, a relay balance, a fast second-order loop, and a state derivative.

### (a) Circle criterion disc
<!-- q: open id="7ca62b7d" marks="5" -->

A nonlinearity lies in sector $[0.5, 2]$. Find the centre and radius of the disc the Nyquist plot must avoid, and state the test. (5 marks)

<details><summary>Solution</summary>

The disc joins $-1/0.5 = -2$ and $-1/2 = -0.5$: centre $\mathbf{-1.25}$, radius $\mathbf{0.75}$ (3 marks). Test: the locus of $G(j\omega)$ must stay outside this disc and not go round it (with the linear part stable) for absolute stability for every nonlinearity in the sector (2 marks).

**Revise:** [[control-theory/108-absolute-stability-1|108 — Absolute Stability 1: The Circle Criterion]].

</details>

### (b) Relay describing function balance
<!-- q: open id="cae3072c" marks="5" -->

An ideal relay of height $M = 4$ sits in a loop whose linear part has $|L(j\omega_c)| = 0.4$ at the $-180^\circ$ phase crossover. Find the predicted oscillation amplitude. (5 marks)

<details><summary>Solution</summary>

Balance needs $N(A)|L| = 1$, so $N(A) = 1/0.4 = 2.5$ (2 marks). Relay: $N = 4M/(\pi A) = 16/(\pi A) = 2.5$, giving $A = 16/(2.5\pi) \approx \mathbf{2.04}$ (3 marks). Frequency comes from the linear side (the crossover); amplitude comes from this balance.

**Revise:** [[control-theory/111-nonlinear-design-1|111 — Nonlinear Design 1: Describing Functions and Gain Scheduling]].

</details>

### (c) Fast loop step numbers
<!-- q: open id="08fd367e" marks="5" -->

A second-order loop has $\zeta = 0.4$, $\omega_n = 10\ \text{rad/s}$. Find its percentage overshoot, peak time and 2% settling time. (5 marks)

<details><summary>Solution</summary>

Overshoot $= \exp(-\pi(0.4)/\sqrt{1-0.16}) \approx \exp(-1.371) \approx \mathbf{25.4\%}$ (2 marks). Peak time $= \pi/(10\sqrt{0.84}) \approx \mathbf{0.343\ s}$ (1 mark). Settling $= 4/(0.4 \times 10) = \mathbf{1.0\ s}$ (2 marks). Fast and lively — the low damping shows in the overshoot.

**Revise:** [[control-theory/20-time-response-2|20 — Time Response 2: Second-Order Systems and Step Specifications]].

</details>

### (d) State derivative from a physical model
<!-- q: open id="6d417cfd" marks="5" -->

A spring-mass-damper has $A = \begin{bmatrix}0 & 1 \\ -6 & -5\end{bmatrix}$, $B = [0, 1]^T$, state $x = [1, 2]$ and input $u = 3$. Find $\dot{x}$. (5 marks)

<details><summary>Solution</summary>

$\dot{x}_1 = 2$ (1 mark). $\dot{x}_2 = -6(1) - 5(2) + 3 = -6 - 10 + 3 = \mathbf{-13}$ (3 marks). So $\dot{x} = [2, -13]$ (1 mark): the velocity state is falling hard under spring and damper, with the input barely denting it.

**Revise:** [[control-theory/56-state-space-1|56 — State Space 1: States and the State Equation]].

</details>

## About this mock exam

Format chosen: no real SSG 531, SSG 435 or SSG 522 paper is held in this vault (`sources/` was checked — only course listings are held), so this is an honest standard university format, stated plainly: 3 hours, answer any four of six questions, 20 marks each (four 5-mark parts), out of 80. The compromise is sampling: with a choose-four format no single mock can test all 66 lessons, so each mock's six-question pool samples all eleven parts, and across the three mocks every lesson is the primary subject of at least one part. This mock's pool covers [[control-theory/01-what-control-theory-is-1|lesson 01]], [[control-theory/05-modelling-3|lesson 05]], [[control-theory/10-modelling-8|lesson 10]], [[control-theory/14-block-diagrams-2|lesson 14]], [[control-theory/17-signal-flow-graphs-2|lesson 17]], [[control-theory/19-time-response-1|lesson 19]], [[control-theory/23-stability-1|lesson 23]], [[control-theory/28-steady-state-error-3|lesson 28]], [[control-theory/34-pid-control-3|lesson 34]], [[control-theory/40-root-locus-design-1|lesson 40]], [[control-theory/47-frequency-response-5|lesson 47]], [[control-theory/52-nyquist-4|lesson 52]], [[control-theory/56-state-space-1|lesson 56]], [[control-theory/57-state-space-2|lesson 57]], [[control-theory/61-analogue-computer-simulation|lesson 61]], [[control-theory/66-observers-1|lesson 66]], [[control-theory/72-optimal-control-3|lesson 72]], [[control-theory/78-lqr-1|lesson 78]], [[control-theory/84-digital-control-3|lesson 84]], [[control-theory/89-phase-plane-3|lesson 89]], [[control-theory/95-limit-cycles-3|lesson 95]], [[control-theory/101-lyapunov-stability-3|lesson 101]], [[control-theory/108-absolute-stability-1|lesson 108]] and [[control-theory/111-nonlinear-design-1|lesson 111]]. Every number is asserted in `scripts/diagrams/control_testing.py` (`checks_mocks`) before use; the phase-portrait picture comes from the same script run on the sketch part's own system.
