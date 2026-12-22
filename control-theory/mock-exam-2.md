---
id: 42295389-055b-4483-b185-24fc6a434e3f
kind: exam
minutes: 180
choose: 4
---

# Control Theory Mock Exam 2

A 3-hour whole-subject mock in standard university format: six questions, answer any four. Sit it closed book, on paper, in one go. This mock samples every part of the subject (see the About note); Mocks 1 and 3 sample the same ground differently, and together the three mocks test every lesson.

**Instructions:** answer **any four questions out of six**. Each question carries 20 marks (four parts of 5 marks), so the paper is out of 80 marks. Time allowed: **3 hours**. Show all working for calculations — method marks are in the steps, not only the final figure. Draw neat diagrams where a question asks for one. The app counts your best four questions. Worked answers open after you submit; mark long answers against them honestly, step by step.

## Question 1

Requirements, springs, a heated block, and a coupled plant.

### (a) Requirements verdict
<!-- q: open id="fb5b04a9" marks="5" -->

A specification allows at most $20\%$ step overshoot. A candidate design has $\zeta = 0.5$, $\omega_n = 4\ \text{rad/s}$. Give the verdict on overshoot, and its settling time. (5 marks)

<details><summary>Solution</summary>

Overshoot $= \exp(-\pi(0.5)/\sqrt{0.75}) \approx \mathbf{16.3\%}$ (2 marks) — inside the $20\%$ limit, so it passes on overshoot (1 mark). Settling (2%) $= 4/(0.5 \times 4) = \mathbf{2.0\ s}$ (2 marks). A requirements sheet is judged number by number; passing one line never excuses another.

**Revise:** [[control-theory/02-what-control-theory-is-2|02 — What Control Theory Is 2: Costs, Feedforward and Requirements]].

</details>

### (b) Springs end to end
<!-- q: open id="2976af8a" marks="5" -->

Two springs of $400\ \text{N/m}$ each are joined end to end (in series) and loaded with $100\ \text{N}$. Find each spring's deflection and the total. (5 marks)

<details><summary>Solution</summary>

In series each spring carries the full $100\ \text{N}$ (2 marks): deflection each $= 100/400 = \mathbf{0.25\ m}$ (2 marks), total $\mathbf{0.50\ m}$ (1 mark). Series compliances add; the combined stiffness $200\ \text{N/m}$ is softer than either spring.

**Revise:** [[control-theory/07-modelling-5|07 — Modelling 5: Translational Mechanical Systems]].

</details>

### (c) Heated block lag
<!-- q: open id="5e1607ba" marks="5" -->

A block has thermal resistance $2\ \text{K/W}$ and capacitance $30\ \text{J/K}$, heated with $10\ \text{W}$. Find the time constant and the steady temperature rise. (5 marks)

<details><summary>Solution</summary>

Time constant $RC = 2 \times 30 = \mathbf{60\ s}$ (2 marks); steady rise $qR = 10 \times 2 = \mathbf{20\ K}$ (3 marks). One lag again: resistance sets both how far and (with capacitance) how fast.

**Revise:** [[control-theory/11-modelling-9|11 — Modelling 9: Thermal Systems]].

</details>

### (d) Coupled steady gains
<!-- q: open id="dba9b6cf" marks="5" -->

A two-input plant has steady gain matrix $\begin{bmatrix}2 & 1 \\ 0 & 3\end{bmatrix}$, output $y = Gu$. For $u = [4, 5]$, find $y$, showing the contributions of each input. (5 marks)

<details><summary>Solution</summary>

$y_1 = 2(4) + 1(5) = \mathbf{13}$ (2 marks, with $8$ from $u_1$ and $5$ from $u_2$); $y_2 = 0(4) + 3(5) = \mathbf{15}$ (2 marks). The coupling term is the $1 \times u_2$ in $y_1$ (1 mark): ignoring it understates $y_1$ by five units.

**Revise:** [[control-theory/15-block-diagrams-3|15 — Block Diagrams 3: Multiple Inputs and Disturbances]].

</details>

## Question 2

A first-order clock, Routh's awkward case, sensitivity in numbers, and asymptote geometry.

### (a) First-order times
<!-- q: open id="e70c2bcc" marks="5" -->

A first-order plant has $\tau = 0.25\ \text{s}$. Find the times to reach 63% and (approximately) 98% of a step's final value. (5 marks)

<details><summary>Solution</summary>

63% occurs at $t = \tau = \mathbf{0.25\ s}$ by definition of $\tau$ (2 marks). 98% needs about $4\tau = \mathbf{1.0\ s}$ (3 marks: $1 - e^{-4} \approx 0.98$). The long tail is why "settled" always needs a percentage attached.

**Revise:** [[control-theory/19-time-response-1|19 — Time Response 1: First-Order Systems]].

</details>

### (b) The auxiliary equation
<!-- q: open id="4cb1c29d" marks="5" -->

In a Routh table a row of first-column entries reads $0, 5$, and the row above forms the auxiliary equation $4s^2 + 36 = 0$. Find its roots and say what the zero row above it means. (5 marks)

<details><summary>Solution</summary>

$4s^2 + 36 = 0$ gives $s^2 = -9$, roots $\mathbf{\pm 3j}$ (3 marks). A zero in the first column with an auxiliary equation above it signals imaginary-axis poles: marginally stable — sustained oscillation, not asymptotic decay (2 marks). The epsilon method (replace $0$ by $\varepsilon \to 0^+$) recovers the remaining signs.

**Revise:** [[control-theory/25-stability-3|25 — Stability 3: Routh's Special Cases and Stability Design]].

</details>

### (c) Sensitivity, exactly
<!-- q: open id="bf8e404d" marks="5" -->

A unity-feedback loop has steady loop gain $19$, hence closed-loop gain $19/20$. The plant gain then rises by $50\%$ (loop gain to $28.5$). Find the new closed-loop gain, its percentage change, and the comment it invites. (5 marks)

<details><summary>Solution</summary>

New gain $= 28.5/29.5 \approx \mathbf{0.966}$ (2 marks), a change of $(0.966/0.95 - 1) \approx \mathbf{+1.7\%}$ (2 marks). A 50% plant change appears as under 2% at the output — sensitivity $S = 1/20 = 0.05$ at work (1 mark).

**Revise:** [[control-theory/30-sensitivity-to-parameter-changes-1|30 — Sensitivity to Parameter Changes 1: How Feedback Shrinks Drift]].

</details>

### (d) Four asymptotes
<!-- q: open id="92404479" marks="5" -->

A locus has poles at $0, -1, -3, -5, -9$ and one zero at $-2$. Find the asymptote angles and the centroid. (5 marks)

<details><summary>Solution</summary>

$n - m = 4$ asymptotes at $(2k+1)180^\circ/4$: $\mathbf{45^\circ, 135^\circ, 225^\circ, 315^\circ}$ (3 marks). Centroid $= (\text{pole sum} - \text{zero})/4 = (-18 + 2)/4 = \mathbf{-4}$ (2 marks).

**Revise:** [[control-theory/36-root-locus-1|36 — Root Locus 1: Sketching the Locus]].

</details>

## Question 3

Frequency magnitudes, a Nyquist sketch, the inverse count, and canonical form.

### (a) Magnitude a decade out
<!-- q: open id="108aeb44" marks="5" -->

For $G(s) = 20/(s+10)$, find the magnitude and phase at $\omega = 100\ \text{rad/s}$ (a decade past the corner), exactly and in the usual approximation. (5 marks)

<details><summary>Solution</summary>

Exact: $|G| = 20/\sqrt{100^2+10^2} \approx \mathbf{0.199}$ (2 marks); phase $= -\tan^{-1}(100/10) \approx \mathbf{-84.3^\circ}$ (1 mark). Approximation a decade past the corner: $20/100 = 0.20$ at $-90^\circ$ (2 marks) — within half a percent here, which is why Bode asymptotes earn their keep.

**Revise:** [[control-theory/43-frequency-response-1|43 — Frequency Response 1: Bode Plots]].

</details>

### (b) Nyquist sketch
<!-- q: sketch id="855cebf5" marks="5" -->

Sketch the Nyquist plot of $G(s) = 30/(s(s+1)(s+4))$ for $\omega \ge 0$, marking the $-1$ point, the real-axis crossing, and the behaviour as $\omega \to 0$ and $\omega \to \infty$. State the closed-loop stability. (5 marks)

<details><summary>Solution</summary>

![Nyquist plot for 30 over s times s plus 1 times s plus 4: the curve crosses the negative real axis at minus 1.5 when omega equals 2, curls into the origin, and the dashed mirror completes the picture around minus 1.](images/ct-test-m2-nyquist.svg)

What to check:
- as $\omega \to 0$ the plant is essentially an integrator: the curve leaves the frame downward (toward $-j\infty$), starting phase $-90^\circ$ pulled toward $-180^\circ$;
- real-axis crossing marked at $\mathbf{-1.5}$ at $\omega = 2$ (phase $-180^\circ$ there), then curling into the origin as $\omega \to \infty$;
- with the mirror image, $-1$ is encircled twice clockwise: $N = 2$, $P = 0$, so $Z = 2$ — unstable (the Routh limit for this shape is crossed well before this gain).

**Revise:** [[control-theory/49-nyquist-1|49 — Nyquist 1: The Nyquist Criterion]].

</details>

### (c) Counting on the inverse plot
<!-- q: open id="db2aac1b" marks="5" -->

On an inverse Nyquist plot the curve wraps $-1$ once clockwise, and the loop has one right-half-plane zero ($P_z = 1$). How many unstable closed-loop poles are there? (5 marks)

<details><summary>Solution</summary>

Inverse criterion: $Z = P_z + N_{\mathrm{inv}} = 1 + 1 = \mathbf{2}$ (3 marks for the formula with the zero counted, 2 marks for the value). With no right-half-plane zeros the count alone would have given $Z$; each such zero shifts it by one (in the marks).

**Revise:** [[control-theory/54-inverse-nyquist-plots-1|54 — Inverse Nyquist Plots 1: Reading the Inverse Plot]].

</details>

### (d) Canonical form with a zero
<!-- q: open id="9c1ea91d" marks="5" -->

Write a controllable canonical state-space model for $G(s) = (3s+6)/(s^2+4s+5)$. (5 marks)

<details><summary>Solution</summary>

Denominator coefficients $5, 4$ give $A = \begin{bmatrix}0 & 1 \\ -5 & -4\end{bmatrix}$, $B = [0, 1]^T$ (3 marks). The numerator $6 + 3s$ gives $C = [6, 3]$ (2 marks). The integrator chain carries the poles; the output row carries the zero.

**Revise:** [[control-theory/59-state-space-4|59 — State Space 4: From Transfer Function to State Space]].

</details>

## Question 4

Observability, one Kalman update, a Riccati sweep, and a constrained prediction.

### (a) Observability determinant
<!-- q: open id="5a6f2688" marks="5" -->

For $A = \mathrm{diag}(-1, -4)$ and $C = [1, 2]$, form the observability matrix and its determinant. Is the system observable? (5 marks)

<details><summary>Solution</summary>

$CA = [-1, -8]$, so the observability matrix is $\begin{bmatrix}1 & 2 \\ -1 & -8\end{bmatrix}$ (2 marks) with determinant $(1)(-8) - (2)(-1) = \mathbf{-6} \ne 0$ (2 marks): observable — both modes show in the output (1 mark).

**Revise:** [[control-theory/62-controllability-and-observability-1|62 — Controllability and Observability 1: The Rank Tests]].

</details>

### (b) Kalman gain, equal variances
<!-- q: open id="3be76512" marks="5" -->

A scalar Kalman filter has prior variance $P = 25$ and measurement variance $R = 25$. Find the gain and the posterior variance. (5 marks)

<details><summary>Solution</summary>

Gain $K = 25/(25+25) = \mathbf{0.5}$ (2 marks); posterior $(1-K)P = \mathbf{12.5}$ (3 marks). Equal variances, equal votes — and the update still halves the variance, which is the point of fusing.

**Revise:** [[control-theory/68-kalman-filter-1|68 — The Kalman Filter 1: Predict, Update and Tuning]].

</details>

### (c) Two Riccati steps back
<!-- q: open id="9f37b4d9" marks="5" -->

A scalar sweep has $A = B = R = 1$, $Q = 9$ and terminal $P_N = 0$. Work two steps back: give $P_{N-1}$, then the gain and $P_{N-2}$. (5 marks)

<details><summary>Solution</summary>

One step: gain uses $P_N = 0$, so $P_{N-1} = Q + A^2P_N - \cdots = \mathbf{9}$ (2 marks). Next gain $K = APB/(R+B^2P) = 9/10 = \mathbf{0.9}$ (1 mark); $P_{N-2} = 9 + 9 - 9(0.9) = \mathbf{9.9}$ (2 marks). The sweep converges toward its steady value from the terminal condition — horizon length matters near the end.

**Revise:** [[control-theory/74-optimal-control-5|74 — Optimal Control 5: The Discrete Riccati Equation]].

</details>

### (d) Saturated prediction
<!-- q: open id="23fab827" marks="5" -->

Model predictive control plans for $x_{k+1} = 0.5x_k + u_k$ from $x_0 = 8$, with $|u| \le 3$. With the plan $u = [3, 3]$, find $x_1$ and $x_2$, and say why the plan respects the limit. (5 marks)

<details><summary>Solution</summary>

$x_1 = 0.5(8) + 3 = \mathbf{7}$ (2 marks); $x_2 = 0.5(7) + 3 = \mathbf{6.5}$ (1 mark). The bound is written into the optimisation, so every planned move already obeys it (2 marks); an unconstrained law would simply command more and be clipped in execution, voiding its own predictions.

**Revise:** [[control-theory/80-lqg-and-mpc-1|80 — LQG and MPC 1: Lost Margins and Receding Horizons]].

</details>

## Question 5

Hard nonlinearities, a Jacobian, Van der Pol, and global stability.

### (a) Saturation breaks superposition
<!-- q: open id="973a9ce4" marks="5" -->

An actuator saturates at $\pm4$: output $= 4$ for any input $\ge 4$, input otherwise. (i) Give the outputs for inputs $6$ and $-6$. (ii) Show superposition failing in one line. (5 marks)

<details><summary>Solution</summary>

(i) $+4$ and $-4$ (2 marks). (ii) Outputs for $6$ and $-6$ sum to $0$, matching the linear answer — but outputs for $6$ and $2$ give $4 + 2 = 6$, while the summed input $8$ saturates to $4$: $\mathbf{6 \ne 4}$ (3 marks). A hard nonlinearity has no single gain; its effective gain depends on where you push it.

**Revise:** [[control-theory/86-nonlinear-systems|86 — Nonlinear Systems]].

</details>

### (b) Jacobian at a saddle
<!-- q: open id="365dfa37" marks="5" -->

For $\dot{x} = x + y^2$, $\dot{y} = -y$, linearise at the origin and classify it. (5 marks)

<details><summary>Solution</summary>

Jacobian at $(0,0)$: $\begin{bmatrix}1 & 2y \\ 0 & -1\end{bmatrix}$ evaluated gives $\begin{bmatrix}1 & 0 \\ 0 & -1\end{bmatrix}$ (3 marks). Eigenvalues $+1$ and $-1$: a $\mathbf{saddle}$ — stable along the $y$ axis, unstable along $x$ (2 marks).

**Revise:** [[control-theory/91-phase-plane-5|91 — Phase Plane 5: Linearising Around an Equilibrium]].

</details>

### (c) Van der Pol energetics
<!-- q: open id="b6ea83b8" marks="5" -->

The Van der Pol oscillator is $\ddot{x} - \mu(1-x^2)\dot{x} + x = 0$ with $\mu = 5$. Explain where the loop gains energy, where it loses it, and the shape of the resulting oscillation. (5 marks)

<details><summary>Solution</summary>

The damping term $-\mu(1-x^2)\dot{x}$ is negative damping (energy input) for $|x| < 1$ and positive (loss) for $|x| > 1$ (3 marks). With $\mu = 5$ the cycle is a relaxation oscillation: slow creep along the outer branches, fast jumps across — a limit cycle, not a sine (2 marks).

**Revise:** [[control-theory/97-lienards-equation-1|97 — Liénard's Equation 1: The Transformation and When a Cycle Exists]].

</details>

### (d) Global from radial growth
<!-- q: open id="cea6d9ca" marks="5" -->

For $\dot{x} = -x^3$, $\dot{y} = -y^3$ with $V = x^2 + y^2$, show global asymptotic stability of the origin. (5 marks)

<details><summary>Solution</summary>

$\dot{V} = -2x^4 - 2y^4$, negative definite (3 marks). And $V \to \infty$ as $|(x,y)| \to \infty$ (radially unbounded), so no trajectory can escape to infinity or settle on a finite cycle outside the origin's basin: $\mathbf{globally\ asymptotically\ stable}$ (2 marks).

**Revise:** [[control-theory/103-lyapunov-stability-5|103 — Lyapunov Stability 5: Global Stability, LaSalle and Discrete Time]].

</details>

## Question 6

A Popov bound, cancelling a nonlinearity, and two short calculations.

### (a) Popov multiplier bound
<!-- q: open id="8a7e829c" marks="5" -->

At $\omega = 3$, $G(j\omega) = -0.4 - 0.5j$ for a loop whose nonlinearity lies in sector $[0, 5]$. Using the Popov value $\mathrm{Re}\,G - \omega q\,\mathrm{Im}\,G + 1/b > 0$, find the bound on $q$ from this frequency. (5 marks)

<details><summary>Solution</summary>

Value $= -0.4 - 3q(-0.5) + 0.2 = -0.2 + 1.5q > 0$ (3 marks), so $q > 0.2/1.5 \approx \mathbf{0.133}$ (2 marks). Positive $q$ helps here because $\mathrm{Im}\,G < 0$ at this (lag) frequency — the multiplier tilts the locus back toward the safe side.

**Revise:** [[control-theory/109-absolute-stability-2|109 — Absolute Stability 2: The Popov Criterion]].

</details>

### (b) Feedback linearisation arithmetic
<!-- q: open id="a04aadbd" marks="5" -->

A pendulum-like plant obeys $\ddot{x} = -\sin x + u$. The control $u = \sin x + v$ is applied. Simplify the equation, and evaluate the cancelled term at $x = 0.5$. (5 marks)

<details><summary>Solution</summary>

Substituting: $\ddot{x} = -\sin x + \sin x + v = \mathbf{v}$ — a pure double integrator (3 marks). At $x = 0.5$ the cancelled term is $\sin(0.5) \approx \mathbf{0.479}$ (2 marks). The nonlinearity is not removed from the world; it is measured and subtracted, so model error in it reappears as disturbance.

**Revise:** [[control-theory/113-nonlinear-design-3|113 — Nonlinear Design 3: Feedback Linearisation, Sliding Mode and Adaptive Control]].

</details>

### (c) Disturbance division, large loop gain
<!-- q: open id="90f3948d" marks="5" -->

A loop has loop gain product $GH = 99$. A disturbance would move the open-loop output by $500$ units. Find the closed-loop movement. (5 marks)

<details><summary>Solution</summary>

$500/(1+99) = \mathbf{5}$ units (3 marks for formula and value, 2 marks withheld if the $+1$ is dropped and $500/99$ used). At high loop gain the $+1$ is a 1% correction; at low gain it is the whole story.

**Revise:** [[control-theory/01-what-control-theory-is-1|01 — What Control Theory Is 1: The Feedback Loop]].

</details>

### (d) Velocity state of a spring-mass
<!-- q: open id="e356943d" marks="5" -->

A mass $m=2$ with spring $k=50$ and damper $b=4$ has states $x_1$ (position), $x_2$ (velocity) and input $u$. At $x = [0.1, 0.5]$ with $u = 20$, find $\dot{x}_2$. (5 marks)

<details><summary>Solution</summary>

Newton: $m\dot{x}_2 = u - bx_2 - kx_1$, so $\dot{x}_2 = (20 - 4(0.5) - 50(0.1))/2 = (20-2-5)/2 = \mathbf{6.5}$ (4 marks for setup and value, 1 mark for the sign reasoning: input wins here, so acceleration is positive).

**Revise:** [[control-theory/56-state-space-1|56 — State Space 1: States and the State Equation]].

</details>

## About this mock exam

Format chosen: no real SSG 531, SSG 435 or SSG 522 paper is held in this vault (`sources/` was checked — only course listings are held), so this is an honest standard university format, stated plainly: 3 hours, answer any four of six questions, 20 marks each (four 5-mark parts), out of 80. The compromise is sampling: with a choose-four format no single mock can test all 66 lessons, so each mock's six-question pool samples all eleven parts, and across the three mocks every lesson is the primary subject of at least one part. This mock's pool covers [[control-theory/01-what-control-theory-is-1|lesson 01]], [[control-theory/02-what-control-theory-is-2|lesson 02]], [[control-theory/07-modelling-5|lesson 07]], [[control-theory/11-modelling-9|lesson 11]], [[control-theory/15-block-diagrams-3|lesson 15]], [[control-theory/19-time-response-1|lesson 19]], [[control-theory/25-stability-3|lesson 25]], [[control-theory/30-sensitivity-to-parameter-changes-1|lesson 30]], [[control-theory/36-root-locus-1|lesson 36]], [[control-theory/43-frequency-response-1|lesson 43]], [[control-theory/49-nyquist-1|lesson 49]], [[control-theory/54-inverse-nyquist-plots-1|lesson 54]], [[control-theory/56-state-space-1|lesson 56]], [[control-theory/59-state-space-4|lesson 59]], [[control-theory/62-controllability-and-observability-1|lesson 62]], [[control-theory/68-kalman-filter-1|lesson 68]], [[control-theory/74-optimal-control-5|lesson 74]], [[control-theory/80-lqg-and-mpc-1|lesson 80]], [[control-theory/86-nonlinear-systems|lesson 86]], [[control-theory/91-phase-plane-5|lesson 91]], [[control-theory/97-lienards-equation-1|lesson 97]], [[control-theory/103-lyapunov-stability-5|lesson 103]], [[control-theory/109-absolute-stability-2|lesson 109]] and [[control-theory/113-nonlinear-design-3|lesson 113]]. Every number is asserted in `scripts/diagrams/control_testing.py` (`checks_mocks`) before use; the Nyquist picture comes from the same script run on the sketch part's own plant.
