---
id: 6f20962e-6e62-4361-8c4b-265eba1ca8ef
kind: reference
---

# SSG 435 Question Bank

Every question from the SSG 435 (Control Systems Analysis) papers the author collected, in one place: 2021/22, 2023/24 and 2024/25. The questions are left unsolved on purpose, and each one points to the lesson that teaches it. For calculation questions, the final figures sit in a hidden "Check" block so you can mark your attempt without seeing the working.

**How to use this:** attempt each question closed-book, on paper, as if in the exam. Then open the Check block, and if you're off, go to the linked lesson. The value is in the attempt.

**To sit a whole paper against the clock:** the 2024/25 paper is also [[old-unilag-systems-engineering/400l/ssg-435-mock-exam-1|Mock Exam 1]], with full working and marks.

**Paper format:** the 2024/25 paper says **answer all questions** (three questions). The 2021/22 and 2023/24 papers say **answer any three**.

**The most repeated items, so learn these cold:** the root locus of $s^2(s+a) + K(s+1) = 0$ (2021/22 and 2024/25), robustness and adaptive control, the effect of P, I and D on the response, lead versus lag compensation, and finding a stable range of gain with Routh.

Some figures on the papers could not be read. Where that happens the question says so, and the Check block gives the method instead of a number.

---

## 2024/25 paper

### Question 1: design considerations and the root locus

- **(a)** State the basic things to consider when designing a control system for a linear time-invariant plant. → [[control-theory/02-what-control-theory-is-2|02 — What Control Theory Is 2: Costs, Feedforward and Requirements]]

  <details><summary>Check</summary>

  Stability (every closed-loop pole in the left half-plane), the transient specifications (overshoot, rise time, settling time), steady-state accuracy (system type and error constants), rejecting disturbances and noise, robustness to parameter changes, actuator limits and cost, and a controller simple enough to build.

  </details>

- **(b)** Reduce the block diagram on the paper (its figure could not be read) and find the steady-state error to a unit step. → [[control-theory/14-block-diagrams-2|14 — Block Diagrams 2: Reduction Rules]] and [[control-theory/26-steady-state-error-1|26 — Steady-State Error 1: Test Inputs and Error Constants]]

  <details><summary>Check</summary>

  Reduce to one forward path $G(s)$ in a unity loop, then $e_{ss} = \dfrac{1}{1 + K_p}$ with $K_p = \lim_{s \to 0} G(s)$.

  </details>

- **(c)** The characteristic equation is $s^2(s + a) + K(s + 1) = 0$. Sketch the root locus as $K$ goes from $0$ to $\infty$ for $a = 10$, $a = 9$ and $a = 8$, finding the centroid and any break points. → [[control-theory/36-root-locus-1|36 — Root Locus 1: Sketching the Locus]]

  <details><summary>Check</summary>

  Two asymptotes at $\pm 90°$, centroid $\dfrac{1 - a}{2}$. For $a = 10$: centroid $-4.5$, break-in at $s = -2.5$ ($K = 31.25$), breakaway at $s = -4$ ($K = 32$). For $a = 9$: centroid $-4$, three branches meet at $s = -3$ ($K = 27$). For $a = 8$: centroid $-3.5$, no real break points.

  </details>

### Question 2: robust adaptive control and stability ranges

- **(a)** Explain robust adaptive control. → [[control-theory/42-robust-design-with-the-root-locus|42 — Robust Design with the Root Locus]] and [[control-theory/115-adaptive-control-mrac-and-self-tuning-regulators|115 — Adaptive Control: MRAC and Self-Tuning Regulators]]
- **(b)** An aircraft autopilot has loop gain $GH = \dfrac{K(s + 1)}{s(s - 1)(s^2 + 4s + 16)}$. Sketch the root locus and find the range of $K$ for stability and the frequencies where the locus crosses the $j\omega$ axis. → [[control-theory/23-stability-1|23 — Stability 1: What Stability Means and the Routh Array]] and [[control-theory/38-root-locus-3|38 — Root Locus 3: Test Points, Departure Angles and Positive Feedback]]

  <details><summary>Check</summary>

  Characteristic equation $s^4 + 3s^3 + 12s^2 + (K - 16)s + K = 0$. Stable for $23.3 < K < 35.7$. Crossings at $\omega = 1.56$ rad/s ($K = 23.3$) and $\omega = 2.56$ rad/s ($K = 35.7$).

  </details>

- **(c)** The characteristic equation is $s^4 + 12s^3 + 64s^2 + 128s + K = 0$. Give the commands to draw its root locus in MATLAB, then find the gain that makes the system critically stable and the gain that makes it critically damped. → [[control-theory/36-root-locus-1|36 — Root Locus 1: Sketching the Locus]] and [[control-theory/25-stability-3|25 — Stability 3: Routh's Special Cases and Stability Design]]

  <details><summary>Check</summary>

  Open-loop poles $0$, $-4$ and $-4 \pm j4$; asymptotes at $\pm 45°$ and $\pm 135°$ from $-3$. Critically stable at $K = 568.9$, oscillating at $\omega = 3.27$ rad/s. Critically damped at the breakaway $s = -1.577$, where $K = 83.6$.

  </details>

### Question 3: PID, cancellation and lead design

- **(a)** Using the closed-loop characteristic equation, show how proportional, integral and derivative action change the transient response and the steady-state error. → [[control-theory/32-pid-control-1|32 — PID Control 1: Proportional and Integral]]
- **(b)** Explain pole-zero cancellation and when it is safe. → [[control-theory/40-root-locus-design-1|40 — Design by Root Locus 1: Lead and Lag Compensators]]
- **(c)** Design a lead compensator for the plant on the paper so that the overshoot is 16% and the rise time 10 s (the plant's numerator could not be read). → [[control-theory/40-root-locus-design-1|40 — Design by Root Locus 1: Lead and Lag Compensators]]

  <details><summary>Check</summary>

  16% overshoot gives $\zeta = 0.504$. A rise time of 10 s gives $\omega_n \approx 0.18$ rad/s. Place the lead zero to cancel the slow plant pole, then use the angle and magnitude criteria.

  </details>

- **(d)** Draw an op-amp circuit that realises the lead compensator. → [[control-theory/05-modelling-3|05 — Modelling 3: Transfer Functions of Electrical Circuits]] and [[control-theory/40-root-locus-design-1|40]]

---

## 2023/24 paper

Only some of this paper's numbering was kept. The questions below are the ones whose number is known; the rest of its questions are under [[control-theory/ssg-435-question-bank#Other questions from the earlier papers|Other questions from the earlier papers]].

### Questions 1 and 2: optimal control and adaptive control

- **Euler–Lagrange.** Derive the Euler–Lagrange equation for $J = \int L(x, \dot x, t)\,dt$. → [[control-theory/76-optimal-control-7|76 — Optimal Control 7: Continuous Time and the Euler–Lagrange Equations]]
- **Spring and mass.** With $J = \tfrac{1}{2}\int (\dot x^2 - \omega_n^2 x^2)\,dt$, find the optimal path $x(t)$. → [[control-theory/76-optimal-control-7|76]]

  <details><summary>Check</summary>

  $\ddot x + \omega_n^2 x = 0$, so $x(t) = c_1 \cos \omega_n t + c_2 \sin \omega_n t$.

  </details>

- **Hypersonic drag.** Minimise $J = \int_0^1 x \dot x^3\,dt$ with $x(0) = 0$ and $x(1) = 1$. → [[control-theory/76-optimal-control-7|76]]

  <details><summary>Check</summary>

  $L$ has no $t$ in it, so $L - \dot x \,\partial L/\partial \dot x$ is constant, which gives $x(t) = t^{3/4}$.

  </details>

- **An extremal.** Find the extremal of $J = \int_0^2 \left(\tfrac{1}{2}\dot x^2 + x\dot x + \dot x + x\right)dt$. → [[control-theory/76-optimal-control-7|76]]

  <details><summary>Check</summary>

  $\ddot x = 1$, so $x(t) = \tfrac{1}{2}t^2 + c_1 t + c_2$, with the constants set by the end conditions.

  </details>

- **LQR.** Using the Hamiltonian, derive the optimal state-feedback law for $\dot x = Ax + Bu$ with a quadratic cost, and name the equation $P$ solves. Say how multi-stage optimal control differs. → [[control-theory/78-lqr-1|78 — LQR 1: The Riccati Solution and Choosing Weights]] and [[control-theory/74-optimal-control-5|74 — Optimal Control 5: The Discrete Riccati Equation]]

  <details><summary>Check</summary>

  $u = -R^{-1}B^{\mathsf T}Px$, where $P$ solves the Riccati equation ($0 = PA + A^{\mathsf T}P - PBR^{-1}B^{\mathsf T}P + Q$ for an infinite horizon). Multi-stage control works backwards one stage at a time with the discrete Riccati recursion.

  </details>

- **Adaptive control.** Explain why adaptive controllers estimate parameters, and describe model-reference adaptive control. → [[control-theory/115-adaptive-control-mrac-and-self-tuning-regulators|115 — Adaptive Control: MRAC and Self-Tuning Regulators]]

### Question 3 (c): lead design

- The plant $G(s) = \dfrac{4}{s(s + 2)}$ is in a unity loop. Design a lead compensator that halves the settling time while keeping $\zeta = 0.5$, and say how the rise time changes. → [[control-theory/40-root-locus-design-1|40 — Design by Root Locus 1: Lead and Lag Compensators]]

  <details><summary>Check</summary>

  Now $\omega_n = 2$, $\zeta = 0.5$, settling time 4 s. Target poles $-2 \pm j3.46$ ($\omega_n = 4$), settling time 2 s. The rise time is also about halved.

  </details>

### Question 4 (c): a second-order plant with P and PID

- A mass, spring and damper has $G = 1/P(s)$ with $P(s) = s^2 + 10s + 40$, in a unity loop. Find $\omega_n$, $\zeta$ and the overshoot, the proportional gain for a 20% step error, and the closed loop with PID gains $K_p = 200$, $K_i = 180$, $K_d = 60$. → [[control-theory/19-time-response-1|19 — Time Response 1: First-Order Systems]], [[control-theory/26-steady-state-error-1|26]] and [[control-theory/34-pid-control-3|34 — PID Control 3: Tuning by Hand, Ziegler–Nichols and Lambda]]

  <details><summary>Check</summary>

  $\omega_n = 6.32$ rad/s, $\zeta = 0.79$, overshoot 1.7%. $K_p = 160$. With PID the closed loop is $s^3 + 70s^2 + 240s + 180$, stable, with zero step error.

  </details>

---

## 2021/22 paper

As with 2023/24, only some numbering was kept.

### Question 4 (b): Routh with two gains

- For $T(s) = \dfrac{s^2 + k_1 s + k_2}{s^4 + k_1 s^3 + k_2 s^2 + 5s + 1}$, find the conditions on $k_1$ and $k_2$ for stability. → [[control-theory/25-stability-3|25 — Stability 3: Routh's Special Cases and Stability Design]]

  <details><summary>Check</summary>

  Stable when $k_1 > 0$ and $k_2 > \dfrac{k_1^2 + 25}{5k_1}$.

  </details>

### Question 4 (c): a drug-delivery loop

- A drug-delivery model of HIV has $G(s) = \dfrac{-520s - 10.3844}{s^3 + 2.6817s^2 + 0.11s + 0.0126}$ under proportional feedback $K$. Find the range of $K$ for stability. → [[control-theory/23-stability-1|23 — Stability 1: What Stability Means and the Routh Array]]

  <details><summary>Check</summary>

  Closed loop $s^3 + 2.6817s^2 + (0.11 - 520K)s + (0.0126 - 10.3844K) = 0$. Stable for $K < 2.04 \times 10^{-4}$.

  </details>

### The root locus with a = 9

- Sketch the root locus of $s^2(s + 9) + K(s + 1) = 0$. → [[control-theory/36-root-locus-1|36 — Root Locus 1: Sketching the Locus]]

  <details><summary>Check</summary>

  Centroid $-4$. Three branches meet at $s = -3$ when $K = 27$, then two leave towards the asymptotes at $\pm 90°$.

  </details>

---

## Other questions from the earlier papers

These were asked on one or both of the earlier papers; their numbering was not kept.

- **Robustness.** Define robustness, and say how it is measured. → [[control-theory/42-robust-design-with-the-root-locus|42 — Robust Design with the Root Locus]] and [[control-theory/30-sensitivity-to-parameter-changes-1|30 — Sensitivity to Parameter Changes 1: How Feedback Shrinks Drift]]

  <details><summary>Check</summary>

  Keeping stability and acceptable performance despite model errors, parameter changes, disturbances and noise. Measured by gain and phase margins, the sensitivity function and the $H_\infty$ norm.

  </details>

- **Feedback.** Compare open-loop, negative-feedback and positive-feedback control. → [[control-theory/01-what-control-theory-is-1|01 — What Control Theory Is 1: The Feedback Loop]]
- **P, I and D.** Tabulate the effect of raising $K_p$, $K_i$ and $K_d$ on rise time, overshoot, settling time and steady-state error, and give the reason for each. → [[control-theory/32-pid-control-1|32 — PID Control 1: Proportional and Integral]]
- **Lead and lag.** Compare lead and lag compensators, and say what adding a pole or a zero does to the root locus. → [[control-theory/40-root-locus-design-1|40 — Design by Root Locus 1: Lead and Lag Compensators]]
- **Root locus rules.** State the rules for sketching a root locus, and test whether $s = -3 + j4$ lies on the locus of the system on the paper. → [[control-theory/36-root-locus-1|36]] and [[control-theory/38-root-locus-3|38 — Root Locus 3: Test Points, Departure Angles and Positive Feedback]]
- **Block diagrams.** Reduce the block diagram on the paper to a single transfer function. → [[control-theory/14-block-diagrams-2|14 — Block Diagrams 2: Reduction Rules]]

---

## About this page

The questions come from the SSG 435 papers for 2021/22, 2023/24 and 2024/25, reworded. Every number in a Check block is asserted in `scripts/diagrams/control_robust.py`.

Related: [[control-theory/question-bank|Control Theory Question Bank]], [[control-theory/optimal-control-problem-bank|Optimal control problem bank]], [[control-theory/index|Control Theory]].
