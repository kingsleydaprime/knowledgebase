---
id: f8fa1489-1c50-4c85-b203-ecd09b55b96a
kind: reference
---

# Control Theory Question Bank

Extra worked practice questions for every part of the subject, for when you want more problems than the lessons and papers give you. Attempt each question closed-book on paper first, then open the solution.

**About these questions:** they are newly written from the 66 lessons, with fresh numbers, and every solution ends with a **Revise:** link to its lesson. No real SSG 531, SSG 435 or SSG 522 past paper is held in this vault (checked in `sources/` — only course listings are held), so nothing here recreates a real paper. Every number is asserted in `scripts/diagrams/control_testing.py` before it appears. The optimal-control problem bank already in this subject covers the optimal-control sheets separately; this bank covers the whole subject.

---

## Part 1: Getting oriented

### Feedback and a disturbance

**A loop has forward gain and feedback such that $GH = 9$. A disturbance reaching the output would move it by $50$ units open-loop. By how much does it move with the loop closed?**

<details><summary>Solution</summary>

Feedback divides a disturbance by $1 + GH$: the closed-loop movement is $50/(1+9) = \mathbf{5}$ units. The same loop divides a plant change by the same factor — that division is the whole benefit, and a loop gain of $9$ buys a tenfold reduction.

**Revise:** [[control-theory/01-what-control-theory-is-1|01 — What Control Theory Is 1: The Feedback Loop]].

</details>

### Feedforward cancelling a known load

**A load force of $400\ \text{N}$ acts on a motor. A feedforward path, driven by a load sensor, applies an opposing $320\ \text{N}$ before any error appears. What residual force is left for the feedback loop to handle, and what fraction is that?**

<details><summary>Solution</summary>

Residual $= 400 - 320 = \mathbf{80\ \text{N}}$, which is $80/400 = \mathbf{0.2}$, one fifth of the load. Feedforward removes the predictable part; feedback only mops up the remaining fifth, so its correction is five times smaller than without feedforward.

**Revise:** [[control-theory/02-what-control-theory-is-2|02 — What Control Theory Is 2: Costs, Feedforward and Requirements]].

</details>

---

## Part 2: Modelling physical systems

### Transfer function and a tangent line

**(a) A plant obeys $3\dot{x} + 6x = 12u$. Find its pole, its steady (zero-frequency) gain and its time constant. (b) A drag force is $F = 0.01v^2$. Find the tangent slope at $v = 30$.**

<details><summary>Solution</summary>

(a) $G(s) = 12/(3s+6)$: pole at $s = -6/3 = \mathbf{-2}$; steady gain $12/6 = \mathbf{2}$; time constant $3/6 = \mathbf{0.5\ s}$. (b) The tangent slope is $dF/dv = 0.02v$, which at $v=30$ is $\mathbf{0.6}$ per unit speed — the local linear model uses this slope, and it is only valid near $v=30$.

**Revise:** [[control-theory/03-modelling-1|03 — Modelling 1: From Physics to Transfer Functions]] and [[control-theory/10-modelling-8|10 — Modelling 8: Linearisation and System Identification]].

</details>

### Four domains, four small sums

**(a) A source feeds a $1\ \text{k}\Omega$ resistor in series with a $3\ \text{k}\Omega$ resistor to ground; the output is across the $3\ \text{k}\Omega$. What fraction of the source voltage appears? (b) Two springs of $200$ and $600\ \text{N/m}$ share a load in parallel. Their combined stiffness? (c) A gear ratio of $4$ reflects a load inertia of $0.05$ to the motor shaft. Reflected value? (d) A heater delivers $15\ \text{W}$ through a thermal resistance of $4\ \text{K/W}$ to a block of capacitance $25\ \text{J/K}$. Steady temperature rise and time constant?**

<details><summary>Solution</summary>

(a) Voltage divider: $3/(1+3) = \mathbf{0.75}$. (b) Parallel stiffnesses add: $200 + 600 = \mathbf{800\ \text{N/m}}$. (c) Reflected inertia scales with the square of the ratio: $0.05 \times 4^2 = \mathbf{0.8}$. (d) Steady rise $= qR = 15 \times 4 = \mathbf{60\ \text{K}}$; time constant $RC = 4 \times 25 = \mathbf{100\ s}$. One lag, four costumes: the same divider, sum and square rules appear in every domain.

**Revise:** [[control-theory/06-modelling-4|06 — Modelling 4: Electrical Circuits, Worked]], [[control-theory/07-modelling-5|07 — Modelling 5: Translational Mechanical Systems]], [[control-theory/08-modelling-6|08 — Modelling 6: Rotational Systems, Gears and the DC Motor]] and [[control-theory/11-modelling-9|11 — Modelling 9: Thermal Systems]].

</details>

---

## Part 3: Block diagrams and signal flow graphs

### Series blocks in a feedback loop

**Two blocks of gain $2$ and $3$ sit in series in the forward path, with feedback gain $0.5$. Find the closed-loop gain.**

<details><summary>Solution</summary>

Series gains multiply: forward gain $= 2 \times 3 = 6$. Closed loop $= 6/(1 + 6 \times 0.5) = 6/4 = \mathbf{1.5}$.

**Revise:** [[control-theory/13-block-diagrams-1|13 — Block Diagrams 1: Connections and the Feedback Rule]].

</details>

### Nested loops, then superposition

**(a) An inner loop has forward gain $3$ and unity feedback. It sits inside an outer loop of forward gain $8$ and feedback $0.25$. Find the overall closed-loop gain. (b) A system obeys $C = 0.8R + 0.25D$. Find $C$ when $R = 10$ and $D = 20$, handling each input in turn.**

<details><summary>Solution</summary>

(a) Inner closed loop: $3/(1+3) = 0.75$. Outer: $(8 \times 0.75)/(1 + 8 \times 0.75 \times 0.25) = 6/2.5 = \mathbf{2.4}$. (b) Reference alone: $0.8 \times 10 = 8$; disturbance alone: $0.25 \times 20 = 5$; together $C = 8 + 5 = \mathbf{13}$. Superposition is why (a) can be reduced one loop at a time.

**Revise:** [[control-theory/14-block-diagrams-2|14 — Block Diagrams 2: Reduction Rules]] and [[control-theory/15-block-diagrams-3|15 — Block Diagrams 3: Multiple Inputs and Disturbances]].

</details>

---

## Part 4: Time response and stability

### Designing against the step response

**A second-order system has damping ratio $\zeta = 0.6$ and natural frequency $\omega_n = 5\ \text{rad/s}$. Find its percentage overshoot, peak time and 2% settling time.**

<details><summary>Solution</summary>

Overshoot $= \exp(-\pi\zeta/\sqrt{1-\zeta^2}) = \exp(-2.356) \approx \mathbf{9.5\%}$. Peak time $= \pi/(\omega_n\sqrt{1-\zeta^2}) = \pi/4 \approx \mathbf{0.785\ s}$. Settling time (2%) $= 4/(\zeta\omega_n) = 4/3 \approx \mathbf{1.33\ s}$. The same two numbers, $\zeta$ and $\omega_n$, answer every standard question about the step.

**Revise:** [[control-theory/20-time-response-2|20 — Time Response 2: Second-Order Systems and Step Specifications]].

</details>

### Dominant poles, delay, and the Routh limit

**(a) A plant has poles at $-1.5$ and $-15$. Why may the fast pole be ignored in a first design? (b) A dead time of $0.2\ \text{s}$ sits in a loop. How much phase does it cost at $\omega = 3\ \text{rad/s}$, in degrees? (c) A characteristic equation is $s^3 + 5s^2 + 4s + K$. For what $K$ is the loop stable, and what are the marginal poles at the limit?**

<details><summary>Solution</summary>

(a) The fast pole is ten times farther left, so its transient dies ten times sooner; $-1.5$ dominates the visible response. (b) Phase cost $= \omega\theta = 3 \times 0.2 = 0.6\ \text{rad} \approx \mathbf{34.4^\circ}$ — delay buys no phase back. (c) Routh's first column needs $5 \times 4 - K > 0$, so $\mathbf{0 < K < 20}$. At $K=20$ the auxiliary row $4s^2 + 20$ gives poles at $\pm j\sqrt{5} \approx \mathbf{\pm 2.24j}$: oscillatory, on the boundary.

**Revise:** [[control-theory/21-time-response-3|21 — Time Response 3: Dominant Poles and Time Delay]], [[control-theory/23-stability-1|23 — Stability 1: What Stability Means and the Routh Array]] and [[control-theory/25-stability-3|25 — Stability 3: Routh's Special Cases and Stability Design]].

</details>

---

## Part 5: Steady-state error and PID control

### Error constants decide the leftovers

**(a) A type 0 loop has position constant $K_p = 20$. What is its steady-state error for a unit step? (b) A type 1 loop has velocity constant $K_v = 10$. What is its error for a ramp of slope $30$?**

<details><summary>Solution</summary>

(a) $e_{ss} = 1/(1+K_p) = 1/21 \approx \mathbf{0.048}$. (b) $e_{ss} = A/K_v = 30/10 = \mathbf{3}$. Each integrator in the loop promotes the loop to track one more kind of input exactly.

**Revise:** [[control-theory/26-steady-state-error-1|26 — Steady-State Error 1: Test Inputs and Error Constants]].

</details>

### Non-unity feedback and sensitivity

**A loop has forward gain $10$ at steady state and sensor gain $H = 0.5$. (a) Find the closed-loop steady gain. (b) Find the sensitivity $S = 1/(1+GH)$. (c) The plant gain rises by 30% to $13$. Find the new closed-loop gain and the percentage change.**

<details><summary>Solution</summary>

(a) $10/(1 + 10 \times 0.5) = 10/6 \approx \mathbf{1.67}$. (b) $S = 1/(1+5) = \mathbf{1/6 \approx 0.17}$: a fractional plant change shows up scaled by about one sixth. (c) New gain $= 13/(1+6.5) = 13/7.5 \approx \mathbf{1.73}$, a rise of $\mathbf{4.0\%}$ from $1.67$, far less than the plant's 30%.

**Revise:** [[control-theory/28-steady-state-error-3|28 — Steady-State Error 3: Non-Unity Feedback]] and [[control-theory/30-sensitivity-to-parameter-changes-1|30 — Sensitivity to Parameter Changes 1: How Feedback Shrinks Drift]].

</details>

### One PID instant, and Ziegler–Nichols gains

**(a) At one instant a proportional-integral-derivative (PID) controller sees error $e = 3$, integral of error $10$, and error rate $-2$, with gains $K_p = 2$, $K_i = 0.4$, $K_d = 0.5$. Find its output. (b) Ziegler–Nichols tuning finds ultimate gain $K_u = 16$ and ultimate period $P_u = 2\ \text{s}$. Give the three gains.**

<details><summary>Solution</summary>

(a) $u = 2(3) + 0.4(10) + 0.5(-2) = 6 + 4 - 1 = \mathbf{9}$. (b) $K_p = 0.6K_u = \mathbf{9.6}$; $T_i = P_u/2 = \mathbf{1\ s}$; $K_i = K_p/T_i = \mathbf{9.6}$ (integral); $T_d = P_u/8 = 0.25\ \text{s}$ (derivative time).

**Revise:** [[control-theory/32-pid-control-1|32 — PID Control 1: Proportional and Integral]] and [[control-theory/34-pid-control-3|34 — PID Control 3: Tuning by Hand, Ziegler–Nichols and Lambda]].

</details>

---

## Part 6: The root locus

### Asymptotes and centroid

**A loop has poles at $0, -2, -4, -6, -8$ and zeros at $-1, -3$. Find the asymptote angles and the centroid.**

<details><summary>Solution</summary>

There are $n - m = 5 - 2 = 3$ asymptotes, at angles $(2k+1)180^\circ/3$ for $k = 0, 1, 2$: $\mathbf{60^\circ, 180^\circ, 300^\circ}$. Centroid $= (\text{sum of poles} - \text{sum of zeros})/(n-m) = (-20 + 4)/3 = \mathbf{-5.33}$ on the real axis. All three asymptotes pass through that one point.

**Revise:** [[control-theory/36-root-locus-1|36 — Root Locus 1: Sketching the Locus]].

</details>

### Gain at a test point, and what lag buys

**(a) For poles at $0, -1, -4$ and a zero at $-3$, find the gain $K$ that puts a locus point at $s = -2$. (b) A lag compensator $(s+z)/(s+p)$ with $z/p = 10$ is added. By what factor does it (ideally) improve the velocity constant, and what does it cost?**

<details><summary>Solution</summary>

(a) Distances from $s=-2$: to the poles $2, 1, 2$ and to the zero $1$. So $K = (2 \times 1 \times 2)/1 = \mathbf{4}$. (b) The low-frequency gain rises by about $z/p = \mathbf{10}$, so steady-state accuracy improves tenfold; the cost is a moved locus near the origin and slower settling if the zero is placed carelessly.

**Revise:** [[control-theory/38-root-locus-3|38 — Root Locus 3: Test Points, Departure Angles and Positive Feedback]] and [[control-theory/40-root-locus-design-1|40 — Design by Root Locus 1: Lead and Lag Compensators]].

</details>

---

## Part 7: Frequency response and Nyquist

### One transfer function at its corner

**For $G(s) = 20/(s+5)$, find the steady gain in decibels, and the magnitude and phase at the corner frequency $\omega = 5\ \text{rad/s}$.**

<details><summary>Solution</summary>

Steady gain $= 20/5 = 4$, which is $20\log_{10}4 \approx \mathbf{12.0\ dB}$. At $\omega = 5$: $|G| = 20/(5\sqrt{2}) \approx \mathbf{2.83}$ (about $9.0\ \text{dB}$, exactly half the steady power — the $-3\ \text{dB}$ of the corner), and phase $\mathbf{-45^\circ}$.

**Revise:** [[control-theory/42-frequency-response-1|42 — Frequency Response 1: Bode Plots]].

</details>

### Margins, read off a plot

**At the gain crossover the phase is $-135^\circ$. At the phase crossover the magnitude is $0.25$. (a) Find the phase margin (PM). (b) Find the gain margin (GM), as a factor and in decibels. (c) A Bode magnitude plot starts flat, then falls at $-20\ \text{dB/decade}$ after $\omega=2$, then at $-40\ \text{dB/decade}$ after $\omega=20$. What type is the system, and where are its poles?**

<details><summary>Solution</summary>

(a) PM $= 180^\circ - 135^\circ = \mathbf{45^\circ}$. (b) GM $= 1/0.25 = \mathbf{4}$, i.e. $20\log_{10}4 \approx \mathbf{12.0\ dB}$. (c) A flat start is a type 0 system; each slope change of $-20\ \text{dB/decade}$ is a pole, so poles sit at $\omega = \mathbf{2}$ and $\mathbf{20\ rad/s}$.

**Revise:** [[control-theory/44-frequency-response-3|44 — Frequency Response 3: Loop Shaping, Bandwidth and Margins]] and [[control-theory/46-frequency-response-5|46 — Frequency Response 5: Reading Bode Plots and Design by Gain Adjustment]].

</details>

### Counting encirclements, one polar point, and $S+T=1$

**(a) A loop has $P = 2$ unstable open-loop poles and its Nyquist curve encircles $-1$ once anticlockwise. How many unstable closed-loop poles are there? (b) For $G(s) = 6/(s(s+2))$, find $G(j\omega)$ at $\omega = 2$. (c) At some frequency the sensitivity is $S = 0.3$ (real). What is the complementary sensitivity $T$ there?**

<details><summary>Solution</summary>

(a) Anticlockwise once is $N = -1$ (clockwise counts positive), so $Z = N + P = -1 + 2 = \mathbf{1}$: still unstable, it needed two anticlockwise wraps. (b) $G(2j) = 6/(2j(2+2j)) = 6/(-4+4j) = \mathbf{-0.75 - 0.75j}$. (c) $S + T = 1$ always, so $T = \mathbf{0.7}$: error rejected here means noise passed there.

**Revise:** [[control-theory/48-nyquist-1|48 — Nyquist 1: The Nyquist Criterion]], [[control-theory/50-nyquist-3|50 — Nyquist 3: Sketching Polar and Nyquist Plots]] and [[control-theory/51-nyquist-4|51 — Nyquist 4: Uncertainty and Fundamental Limits]].

</details>

### The inverse plot

**At one frequency $G = 2 - 2j$. (a) Find $1/G$ and its magnitude. (b) The inverse curve crosses the negative real axis at $-0.4$. What is the gain margin?**

<details><summary>Solution</summary>

(a) $1/G = (2+2j)/8 = \mathbf{0.25 + 0.25j}$, magnitude $\mathbf{0.354}$ — the reciprocal size, the flipped angle. (b) A crossing at $-0.4$ means $L$ crossed at $-2.5$, so GM $= \mathbf{2.5}$.

**Revise:** [[control-theory/53-inverse-nyquist-plots-1|53 — Inverse Nyquist Plots 1: Reading the Inverse Plot]].

</details>

---

## Part 8: State space and estimation

### State derivative and eigenvalues

**A system has $A = \begin{bmatrix}0 & 1 \\ -6 & -5\end{bmatrix}$, $B = [0, 1]^T$, state $x = [2, 3]$ and input $u = 4$. (a) Find $\dot{x}$. (b) Find the eigenvalues.**

<details><summary>Solution</summary>

(a) $\dot{x}_1 = 3$; $\dot{x}_2 = -6(2) - 5(3) + 4 = \mathbf{-23}$. So $\dot{x} = [3, -23]$: the second state is falling fast. (b) The characteristic polynomial is $s^2 + 5s + 6 = 0$, roots $\mathbf{-2}$ and $\mathbf{-3}$ — the poles, as always.

**Revise:** [[control-theory/55-state-space-1|55 — State Space 1: States and the State Equation]] and [[control-theory/56-state-space-2|56 — State Space 2: Solution, Eigenvalues and Conversions]].

</details>

### Canonical form, and a decay by Laplace

**(a) Write a controllable canonical state-space model for $G(s) = (s+1)/(s^2+6s+9)$. (b) A scalar state obeys $\dot{x} = -4x$ with $x(0) = 8$. Find $x(1)$ via its Laplace transform.**

<details><summary>Solution</summary>

(a) Denominator coefficients $9$ and $6$ give $A = \begin{bmatrix}0 & 1 \\ -9 & -6\end{bmatrix}$, $B = [0, 1]^T$, $C = [1, 1]$ (the numerator's $1$ and $s$). (b) $X(s) = 8/(s+4)$, so $x(t) = 8e^{-4t}$ and $x(1) = 8e^{-4} \approx \mathbf{0.147}$.

**Revise:** [[control-theory/58-state-space-4|58 — State Space 4: From Transfer Function to State Space]] and [[control-theory/59-state-space-5|59 — State Space 5: Solving the State Equation with Laplace]].

</details>

### An integrator patch, and a controllability determinant

**(a) An analogue integrator has $RC = 0.25\ \text{s}$ and input $-8$. How fast does its output change? (b) For $A = \mathrm{diag}(-2, -5)$ and $B = [3, 1]^T$, compute the controllability matrix determinant and say whether the system is controllable.**

<details><summary>Solution</summary>

(a) Output rate $= -\text{input}/RC = 8/0.25 = \mathbf{32}$ units per second (the integrator inverts, so a negative input drives the output up). (b) $[B\ AB] = \begin{bmatrix}3 & -6 \\ 1 & -5\end{bmatrix}$, determinant $= 3(-5) - (-6)(1) = \mathbf{-9 \ne 0}$: full rank, so $\mathbf{controllable}$ — the input reaches both modes.

**Revise:** [[control-theory/60-analogue-computer-simulation|60 — Analogue Computer Simulation]] and [[control-theory/61-controllability-and-observability-1|61 — Controllability and Observability 1: The Rank Tests]].

</details>

### Placing poles, an observer, and one Kalman update

**(a) A double integrator $\ddot{x} = u$ is to have closed-loop poles at $-3$ and $-4$ under $u = -k_1x - k_2\dot{x}$. Find $k_1, k_2$. (b) A scalar observer for $\dot{x} = 2x + u$, $y = x$ uses gain $L = 12$. Where is the estimation-error pole? (c) A Kalman filter has prior variance $P = 9$ and measurement variance $R = 3$. Find the gain and the posterior variance.**

<details><summary>Solution</summary>

(a) Desired polynomial $(s+3)(s+4) = s^2 + 7s + 12$, so $k_2 = \mathbf{7}$ and $k_1 = \mathbf{12}$. (b) Error pole $= a - L = 2 - 12 = \mathbf{-10}$: estimation error decays as $e^{-10t}$. (c) Gain $K = P/(P+R) = 9/12 = \mathbf{0.75}$; posterior variance $(1-K)P = \mathbf{2.25}$ — the measurement cut the uncertainty fourfold.

**Revise:** [[control-theory/63-pole-placement-1|63 — Pole Placement 1: State Feedback and Choosing Poles]], [[control-theory/65-observers-1|65 — Observers 1: The Luenberger Observer]] and [[control-theory/67-kalman-filter-1|67 — The Kalman Filter 1: Predict, Update and Tuning]].

</details>

---

## Part 9: Optimal control

### Stationarity, and spreading effort

**(a) In a discrete optimal plan with $J = \tfrac12\sum u_k^2$ weighted by $r = 2$, the next costate is $\lambda_{k+1} = 6$. Find the optimal $u_k$. (b) A plant needs $u_0 + u_1 = 6$ over two steps. Minimising $\tfrac12(u_0^2 + u_1^2)$, find the inputs and the cost.**

<details><summary>Solution</summary>

(a) Stationarity gives $u_k = -\lambda_{k+1}/r = -6/2 = \mathbf{-3}$. (b) Spreading evenly is cheapest for a sum of squares: $u_0 = u_1 = \mathbf{3}$, cost $= \tfrac12(9+9) = \mathbf{9}$. Any uneven split reaching the same total costs more.

**Revise:** [[control-theory/69-optimal-control-1|69 — Optimal Control 1: The Performance Index and the Discrete Recipe]] and [[control-theory/71-optimal-control-3|71 — Optimal Control 3: Minimum-Energy Control and Deadbeat]].

</details>

### One Riccati step, a Hamiltonian, and scalar LQR

**(a) A scalar discrete Riccati sweep has $A = B = Q = R = 1$ and next-step $P = 1$. Find the gain and the new $P$. (b) In continuous time, Hamiltonian stationarity for a control weight $r$ gives $u = -\lambda/(2r)$; with $\lambda = 8$ and $r = 2$, find $u$. (c) For the linear-quadratic regulator (LQR) problem $\dot{x} = -x + u$ with weights $q = 9$, $r = 1$, solve the scalar Riccati equation and give the feedback gain and closed-loop pole.**

<details><summary>Solution</summary>

(a) Gain $K = APB/(R + B^2P) = 1/2 = \mathbf{0.5}$; new $P = Q + A^2P - APBK = 1 + 1 - 0.5 = \mathbf{1.5}$. (b) $u = -8/4 = \mathbf{-2}$. (c) The algebraic equation is $-2P - P^2 + 9 = 0$, i.e. $P^2 + 2P - 9 = 0$, so $P = -1 + \sqrt{10} \approx \mathbf{2.16}$; gain $K = P \approx \mathbf{2.16}$ and closed-loop pole $-1 - K \approx \mathbf{-3.16}$.

**Revise:** [[control-theory/73-optimal-control-5|73 — Optimal Control 5: The Discrete Riccati Equation]], [[control-theory/75-optimal-control-7|75 — Optimal Control 7: Continuous Time and the Euler–Lagrange Equations]] and [[control-theory/77-lqr-1|77 — LQR 1: The Riccati Solution and Choosing Weights]].

</details>

### Predicting with model predictive control

**A discrete plant obeys $x_{k+1} = 0.8x_k + u_k$ with $x_0 = 10$ and $u_k = 0$. Find $x_1, x_2, x_3$. Why does applying only the first move of each optimised plan (rather than the whole plan) suit model predictive control (MPC)?**

<details><summary>Solution</summary>

$x_1 = \mathbf{8}$, $x_2 = \mathbf{6.4}$, $x_3 = \mathbf{5.12}$ — each step multiplies by $0.8$. Re-planning every step means new measurements correct the plan through disturbances and model error, and input limits can be imposed on the very next move; the rest of the plan is a forecast, not a commitment.

**Revise:** [[control-theory/79-lqg-and-mpc-1|79 — LQG and MPC 1: Lost Margins and Receding Horizons]].

</details>

---

## Part 10: Digital control

### Sampling moves the pole, and aliases a sine

**(a) A continuous pole at $s = -10$ is sampled every $T = 0.05\ \text{s}$. Where does it go in the $z$-plane? (b) A $12\ \text{Hz}$ sine is sampled at $10\ \text{Hz}$. At what frequency does it appear?**

<details><summary>Solution</summary>

(a) $z = e^{sT} = e^{-0.5} \approx \mathbf{0.607}$: inside the unit circle, as a stable pole should stay. (b) It folds about the $5\ \text{Hz}$ Nyquist frequency and appears at $12 - 10 = \mathbf{2\ Hz}$ — indistinguishable from a real $2\ \text{Hz}$ signal, which is why anti-alias filtering comes before sampling.

**Revise:** [[control-theory/81-digital-control-1|81 — Digital Control 1: Sampling and the z-Transform]].

</details>

### Two discretisations of one pole

**A controller pole at $s = -3$ is discretised with $T = 0.2\ \text{s}$. Find its $z$ value under forward Euler and under the bilinear (Tustin) substitution.**

<details><summary>Solution</summary>

Forward Euler: $z = 1 + sT = \mathbf{0.4}$. Tustin: $z = (1 + sT/2)/(1 - sT/2) = (1-0.3)/(1+0.3) = \mathbf{0.538}$. Both stay inside the unit circle here; they differ in where imaginary-axis poles land, which is why the choice of method is a design decision, not a detail.

**Revise:** [[control-theory/83-digital-control-3|83 — Digital Control 3: Discretising and Implementing a Controller]].

</details>

---

## Part 11: Nonlinear systems

### Equilibria, and an isocline

**(a) For $\dot{x} = x - x^3$, find the equilibria and classify each. (b) For $\dot{x} = y$, $\dot{y} = -x - y$, find the $\dot{x} = 0$ isocline.**

<details><summary>Solution</summary>

(a) Equilibria at $x = 0, \pm 1$. The slope $1 - 3x^2$ is $+1$ at $0$ (unstable) and $-2$ at $\pm1$ (stable): perturbations near $\pm1$ are pushed back. (b) $\dot{x} = y = 0$ is the horizontal line $\mathbf{y = 0}$; on it the trajectory is vertical.

**Revise:** [[control-theory/85-nonlinear-systems|85 — Nonlinear Systems]] and [[control-theory/86-phase-plane-1|86 — Phase Plane 1: Trajectories, Vector Fields and Isoclines]].

</details>

### A spiral, a saddle, and a stable cycle

**(a) For $\dot{x} = -x - 2y$, $\dot{y} = 2x - y$, classify the origin. (b) Linearise $\dot{x} = -x + xy$, $\dot{y} = -2y + x^2 + 1$ at its equilibrium $(1, 1)$ and classify it. (c) A radial equation $\dot{r} = r(1 - r^2)$ governs distance from the origin. What happens from $r = 0.5$ and from $r = 2$?**

<details><summary>Solution</summary>

(a) Trace $-2$, determinant $5$: eigenvalues $-1 \pm 2j$, a $\mathbf{stable\ spiral}$. (b) Jacobian at $(1,1)$ is $\begin{bmatrix}0 & 1 \\ 2 & -2\end{bmatrix}$, trace $-2$, determinant $-2$: eigenvalues $-1 \pm \sqrt{3} \approx 0.73, -2.73$ — opposite signs, a $\mathbf{saddle}$. (c) $\dot{r} > 0$ inside $r=1$ and $\dot{r} < 0$ outside it, so both starts settle onto the $\mathbf{stable\ limit\ cycle}$ at $r = 1$.

**Revise:** [[control-theory/88-phase-plane-3|88 — Phase Plane 3: The Equilibria of Linear Systems]], [[control-theory/90-phase-plane-5|90 — Phase Plane 5: Linearising Around an Equilibrium]] and [[control-theory/92-limit-cycles-1|92 — Limit Cycles 1: Stable, Unstable and Semi-Stable]].

</details>

### No cycle by divergence; Lyapunov in two times

**(a) For $\dot{x} = x - x^3 - y$, $\dot{y} = x - 2y$, compute the divergence and say what Bendixson's criterion concludes. (b) For $\dot{x} = -2x$, $\dot{y} = -y$ with $V = x^2 + y^2$, find $\dot{V}$ and conclude. (c) In discrete time $x_{k+1} = 0.6x_k$ with $V = x^2$. Find $V_{k+1} - V_k$. (d) Solve $2aP = -q$ for $a = -3$, $q = 18$.**

<details><summary>Solution</summary>

(a) Divergence $= (1 - 3x^2) - 2 = -1 - 3x^2 < 0$ everywhere: areas only shrink, so $\mathbf{no\ closed\ orbit}$ exists in any region. (b) $\dot{V} = -4x^2 - 2y^2$, negative definite: the origin is $\mathbf{(globally)\ asymptotically\ stable}$. (c) $V_{k+1} - V_k = (0.36 - 1)x_k^2 = \mathbf{-0.64x_k^2} \le 0$: decreasing, so stable. (d) $P = -q/(2a) = 18/6 = \mathbf{3}$.

**Revise:** [[control-theory/94-limit-cycles-3|94 — Limit Cycles 3: Proving They Exist or Don't]], [[control-theory/98-lyapunov-stability-1|98 — Lyapunov Stability 1: What Stable Means]], [[control-theory/100-lyapunov-stability-3|100 — Lyapunov Stability 3: The Direct Method]], [[control-theory/102-lyapunov-stability-5|102 — Lyapunov Stability 5: Global Stability, LaSalle and Discrete Time]] and [[control-theory/104-lyapunov-stability-7|104 — Lyapunov Stability 7: The Lyapunov Equation and the Indirect Method]].

</details>

### Sector tests, a balance, scheduling, and sliding

**(a) A nonlinearity lies in sector $[1, 2]$. Give the centre and radius of its disc in the circle criterion. (b) A relay of height $M = 3$ sits in a loop with $|L(j\omega_c)| = 0.5$ at phase crossover. Find the envelope-balance amplitude. (c) Gain scheduling interpolates between gain $2$ at $x=-1$ and gain $6$ at $x=1$. What gain is used at $x = 0.25$? (d) A sliding surface is $s = \dot{x} + 3x$. Evaluate it at $x=1$, $\dot{x}=2$, and say what control then does.**

<details><summary>Solution</summary>

(a) The disc joining $-1/1$ and $-1/2$ has centre $\mathbf{-0.75}$ and radius $\mathbf{0.25}$. (b) Balance needs $N(A)|L| = 1$, so $N = 2$; with $N = 4M/(\pi A) = 12/(\pi A)$, $A = 12/(2\pi) = \mathbf{6/\pi \approx 1.91}$. (c) Linear interpolation: $2 + 4 \times (1.25/2) = \mathbf{4.5}$. (d) $s = 2 + 3 = \mathbf{5 \ne 0}$: the state is off the surface, so the control drives it back toward $s = 0$ and holds it there by switching.

**Revise:** [[control-theory/106-absolute-stability-1|106 — Absolute Stability 1: The Circle Criterion]], [[control-theory/108-envelope-methods|108 — Envelope Methods]], [[control-theory/109-nonlinear-design-1|109 — Nonlinear Design 1: Describing Functions and Gain Scheduling]] and [[control-theory/111-nonlinear-design-3|111 — Nonlinear Design 3: Feedback Linearisation, Sliding Mode and Adaptive Control]].

</details>

### Where control is going

**Name two directions in which control design is heading, and the price each exacts.**

<details><summary>Solution</summary>

Model predictive control (MPC) is spreading from process plants into vehicles and buildings because it handles limits directly, at the price of solving an optimisation at every step. Learning-based tuning and estimation (learned models inside the loop) promise better models from data, at the price of guarantees: a learned model needs the same stability and robustness checks as any other model, and data that never excited a mode cannot certify it. The classical limits in Part 7 do not retire; they become the acceptance tests for the new designs.

**Revise:** [[control-theory/113-where-control-is-going|113 — Where Control Is Going]].

</details>

---

## About this question bank

Written from the lessons for this subject (66 lessons, 11 parts), with fresh numbers throughout — no question copies a lesson's worked example numbers. Every number above is asserted in `scripts/diagrams/control_testing.py` (`checks_bank`) before use; that script also draws the six sketch answer pictures for the checkpoints and mocks (prefix `ct-test-`). No real past paper is held for SSG 531, SSG 435 or SSG 522, so this bank is practice written from the lessons, and says so.
