---
id: 3c6234b8-8bd0-4ea7-9b4c-52bfb60790dd
kind: exam
minutes: 180
choose: 4
---

# Control Theory Mock Exam 3

A 3-hour whole-subject mock in standard university format: six questions, answer any four. Sit it closed book, on paper, in one go. This mock samples every part of the subject (see the About note); Mocks 1 and 2 sample the same ground differently, and together the three mocks test every lesson.

**Instructions:** answer **any four questions out of six**. Each question carries 20 marks (four parts of 5 marks), so the paper is out of 80 marks. Time allowed: **3 hours**. Show all working for calculations — method marks are in the steps, not only the final figure. Draw neat diagrams where a question asks for one. The app counts your best four questions. Worked answers open after you submit; mark long answers against them honestly, step by step.

## Question 1

From a differential equation to a motor speed, a block combination, and a graph count.

### (a) Pole and gain from the equation
<!-- q: open id="615d7287" marks="5" -->

A plant obeys $4\dot{x} + 20x = 10u$. Find its pole and its steady (zero-frequency) gain. (5 marks)

<details><summary>Solution</summary>

Pole at $s = -20/4 = \mathbf{-5}$ (2 marks); steady gain $= 10/20 = \mathbf{0.5}$ (3 marks). The pole fixes the speed, the ratio of the constant terms fixes the gain — the two numbers every first-order model must report.

**Revise:** [[control-theory/03-modelling-1|03 — Modelling 1: From Physics to Transfer Functions]].

</details>

### (b) Direct-current motor steady speed
<!-- q: open id="03a014b7" marks="5" -->

A direct-current (DC) motor has armature resistance $R_a = 2\ \Omega$, torque constant $K_t = 0.5\ \text{N·m/A}$, back-emf constant $K_e = 0.4\ \text{V·s/rad}$, supply $24\ \text{V}$, and load torque $1\ \text{N·m}$. Find the steady speed. (5 marks)

<details><summary>Solution</summary>

Steady current $I = T/K_t = 1/0.5 = 2\ \text{A}$ (2 marks). Back-emf $E = V - IR_a = 24 - 4 = 20\ \text{V}$ (1 mark). Speed $\omega = E/K_e = 20/0.4 = \mathbf{50\ rad/s}$ (2 marks).

**Revise:** [[control-theory/09-modelling-7|09 — Modelling 7: Rotational Systems and the DC Motor, Worked]].

</details>

### (c) Parallel branches in a loop
<!-- q: open id="394cb3eb" marks="5" -->

Two parallel branches of gains $2$ and $3$ feed a series block of gain $4$, all inside a feedback loop of gain $0.1$. Find the closed-loop gain. (5 marks)

<details><summary>Solution</summary>

Parallel gains add: $2+3 = 5$ (1 mark); series with $4$: forward gain $\mathbf{20}$ (1 mark). Closed loop $= 20/(1 + 20 \times 0.1) = 20/3 \approx \mathbf{6.67}$ (3 marks).

**Revise:** [[control-theory/13-block-diagrams-1|13 — Block Diagrams 1: Connections and the Feedback Rule]].

</details>

### (d) Counting paths and loops
<!-- q: open id="4997f820" marks="5" -->

A signal flow graph has nodes $R, A, B, C$ in order. Branches: $R\to A$, $A\to B$, $B\to C$ (forward), a second branch $A\to C$, and one feedback branch $B\to A$. List the forward paths and the loop, and give Mason's determinant $\Delta$ in terms of the loop gain $L_1$. (5 marks)

<details><summary>Solution</summary>

Forward paths: $R\to A\to B\to C$ and $R\to A\to C$ — $\mathbf{2}$ paths (3 marks; neither repeats a node). One loop: $A\to B\to A$ with gain $L_1$ (1 mark); it touches both paths, so $\Delta = 1 - L_1$ with both cofactors $1$ (1 mark). Counting carefully is most of Mason's formula — the arithmetic afterwards is short.

**Revise:** [[control-theory/16-signal-flow-graphs-1|16 — Signal Flow Graphs 1: Nodes, Branches and Loops]].

</details>

## Question 2

Identifying a plant from its step, error types, a filtered derivative, and a departure angle.

### (a) Step-test identification
<!-- q: open id="1d14ef7d" marks="5" -->

A step test applies $\Delta u = 3$ to a heater and sees $\Delta y = 9$ eventually, after a $2\ \text{s}$ dead time; the 63% point (above dead time) occurs at $t = 7\ \text{s}$. Find the gain, dead time and time constant of a first-order-plus-dead-time model. (5 marks)

<details><summary>Solution</summary>

Gain $K = \Delta y/\Delta u = 9/3 = \mathbf{3}$ (2 marks); dead time $\theta = \mathbf{2\ s}$ (1 mark); time constant $\tau = 7 - 2 = \mathbf{5\ s}$ (2 marks). Forgetting to subtract the dead time before reading $\tau$ is the classic slip — the two numbers in the model name are read in that order.

**Revise:** [[control-theory/22-time-response-4|22 — Time Response 4: Reading a Step Test]].

</details>

### (b) Type 2 and a parabola
<!-- q: open id="18084d5e" marks="5" -->

A type 2 loop has acceleration constant $K_a = 40$. What steady-state error does a parabolic input of coefficient $A = 80$ (input $\tfrac12 A t^2$) leave? (5 marks)

<details><summary>Solution</summary>

A type 2 loop tracks step and ramp exactly and leaves $e_{ss} = A/K_a$ for the parabola (3 marks): $80/40 = \mathbf{2}$ (2 marks). Each integrator promotes the loop by one input kind — and no further.

**Revise:** [[control-theory/26-steady-state-error-1|26 — Steady-State Error 1: Test Inputs and Error Constants]].

</details>

### (c) Filtered derivative
<!-- q: open id="206c6d8a" marks="5" -->

A derivative term is filtered by $\dot{d}_f = \alpha(\dot{e} - d_f)$ in discrete update form $d_f \leftarrow 0.5d_f + 0.5\dot{e}$ per sample, with $K_d = 0.4$. The previous filtered value is $2$ and the new raw error rate is $6$. Find the new filtered value and the derivative contribution to the output. (5 marks)

<details><summary>Solution</summary>

New filtered rate $= 0.5(2) + 0.5(6) = \mathbf{4}$ (3 marks); contribution $K_d \times 4 = \mathbf{1.6}$ (2 marks). The filter trades a little phase lag for a derivative that measurement noise cannot blow up — an unfiltered differentiator at a noisy sample is a spike generator.

**Revise:** [[control-theory/33-pid-control-2|33 — PID Control 2: The Derivative Term]].

</details>

### (d) Departure angle at the origin
<!-- q: open id="ace04689" marks="5" -->

For $G(s)H(s) = K(s+4)/(s(s+2)(s+6))$, find the departure angle of the locus from the pole at the origin. (5 marks)

<details><summary>Solution</summary>

Angle condition at a locus point just leaving the pole at the origin: the departing branch direction $\theta$ satisfies $\theta + \sum(\text{angles to other poles}) - \sum(\text{angles to zeros}) = 180^\circ$, angles being those of (departing pole minus singularity). Vectors from the origin to the other poles at $-2, -6$ and to the zero at $-4$ all point left, so (pole minus singularity) vectors point right: $0^\circ$ each (3 marks). Hence $\theta = 180^\circ - 0 + 0 = \mathbf{180^\circ}$: the branch leaves the origin into the left half-plane along the real axis, as the real-axis odd-count test (one singularity to the right just left of the origin) confirms (2 marks).

**Revise:** [[control-theory/38-root-locus-3|38 — Root Locus 3: Test Points, Departure Angles and Positive Feedback]].

</details>

## Question 3

Margins, a polar point, physical states, and a Laplace decay.

### (a) Gain margin in decibels
<!-- q: open id="db7a9455" marks="5" -->

At the phase crossover frequency a loop's magnitude is $0.2$. Find the gain margin as a factor and in decibels. (5 marks)

<details><summary>Solution</summary>

GM $= 1/0.2 = \mathbf{5}$ (3 marks), i.e. $20\log_{10}5 \approx \mathbf{14.0\ dB}$ (2 marks). The gain could grow fivefold before the $180^\circ$ point is reached — margin as a factor first, decibels second.

**Revise:** [[control-theory/45-frequency-response-3|45 — Frequency Response 3: Loop Shaping, Bandwidth and Margins]].

</details>

### (b) A polar point in the third quadrant
<!-- q: open id="2e4f0cc3" marks="5" -->

For $G(s) = 15/(s+3)$, find $G(j\omega)$ at $\omega = 3$. (5 marks)

<details><summary>Solution</summary>

$G(3j) = 15/(3+3j) = 15(3-3j)/18 = \mathbf{2.5 - 2.5j}$ (4 marks for the complex division, 1 mark for the value). Magnitude $2.5\sqrt2$ at $-45^\circ$: exactly halfway through the first lag's phase swing, as a corner-frequency point should be.

**Revise:** [[control-theory/51-nyquist-3|51 — Nyquist 3: Sketching Polar and Nyquist Plots]].

</details>

### (c) States of a damped mass
<!-- q: open id="2e01da20" marks="5" -->

A mass $m = 2$, damper $b = 6$, spring $k = 40$ obeys $m\ddot{x} + b\dot{x} + kx = u$. With states $x_1 = x$, $x_2 = \dot{x}$, write $\dot{x}_2$ in terms of the states and $u$. (5 marks)

<details><summary>Solution</summary>

$\dot{x}_2 = (u - bx_2 - kx_1)/m = \mathbf{-20x_1 - 3x_2 + 0.5u}$ (4 marks for the three coefficients $40/2$, $6/2$, $1/2$; 1 mark for the form). Every coefficient is divided by the mass — the equation you normalised is the model you simulate.

**Revise:** [[control-theory/56-state-space-1|56 — State Space 1: States and the State Equation]].

</details>

### (d) Laplace decay, two channels
<!-- q: open id="50928cdb" marks="5" -->

A diagonal system has $A = \mathrm{diag}(-2, -5)$ and $x(0) = [4, 10]$, no input. Find $x(0.5)$ via the Laplace-domain solution. (5 marks)

<details><summary>Solution</summary>

$X_1(s) = 4/(s+2)$, $X_2(s) = 10/(s+5)$, so $x_1(t) = 4e^{-2t}$, $x_2(t) = 10e^{-5t}$ (3 marks). At $t=0.5$: $x_1 = 4e^{-1} \approx \mathbf{1.47}$, $x_2 = 10e^{-2.5} \approx \mathbf{0.82}$ (2 marks).

**Revise:** [[control-theory/60-state-space-5|60 — State Space 5: Solving the State Equation with Laplace]].

</details>

## Question 4

Placing poles, a two-step Hamiltonian, Euler–Lagrange, and aliasing.

### (a) Ackermann gains
<!-- q: open id="f59ebb7d" marks="5" -->

A double integrator is to have closed-loop poles at $-5$ and $-6$ under $u = -k_1x - k_2\dot{x}$. Find $k_1$ and $k_2$. (5 marks)

<details><summary>Solution</summary>

Desired $(s+5)(s+6) = s^2 + 11s + 30$, so $k_2 = \mathbf{11}$ and $k_1 = \mathbf{30}$ (4 marks for matching coefficients, 1 mark for both values). Pole placement is coefficient matching — the art is choosing poles the actuators and sensors can actually deliver.

**Revise:** [[control-theory/64-pole-placement-1|64 — Pole Placement 1: State Feedback and Choosing Poles]].

</details>

### (b) Hamiltonian cost of a plan
<!-- q: open id="7691c3fe" marks="5" -->

A discrete plan has costates $\lambda_1 = 4$, $\lambda_2 = -2$ with $r = 2$, using $u_k = -\lambda_{k+1}/r$. Find the two inputs and the cost $J = \tfrac12(u_0^2 + u_1^2)$. (5 marks)

<details><summary>Solution</summary>

Inputs: $u_0 = -4/2 = \mathbf{-2}$, $u_1 = -(-2)/2 = \mathbf{1}$ (3 marks). Cost $= \tfrac12(4 + 1) = \mathbf{2.5}$ (2 marks). The costate is the price of state: a negative costate next step buys a positive (cost-incurring) move now.

**Revise:** [[control-theory/70-optimal-control-1|70 — Optimal Control 1: The Performance Index and the Discrete Recipe]].

</details>

### (c) Euler–Lagrange gives an oscillator
<!-- q: open id="94b3ef6e" marks="5" -->

A calculus-of-variations problem has integrand $\tfrac12\dot{x}^2 - \tfrac12x^2$. Write the Euler–Lagrange equation and find the period of its solutions. (5 marks)

<details><summary>Solution</summary>

Euler–Lagrange: $\ddot{x} + x = 0$ (3 marks) — differentiating $-\tfrac12x^2$ contributes $-x$, moving it across gives the harmonic oscillator. Solutions oscillate with $\omega = 1$, period $2\pi/\omega = \mathbf{2\pi \approx 6.28}$ time units (2 marks). Optimality conditions are differential equations in their own right.

**Revise:** [[control-theory/76-optimal-control-7|76 — Optimal Control 7: Continuous Time and the Euler–Lagrange Equations]].

</details>

### (d) Aliasing the other way
<!-- q: open id="22c6a4f8" marks="5" -->

A signal at $14\ \text{Hz}$ is sampled at $20\ \text{Hz}$. At what frequency does it appear in the samples? (5 marks)

<details><summary>Solution</summary>

Nyquist frequency is $10\ \text{Hz}$; $14\ \text{Hz}$ folds about it: $20 - 14 = \mathbf{6\ Hz}$ (3 marks), with reversed phase progression (1 mark for naming the fold, 1 mark for the value). Without prior low-pass filtering, the samples cannot distinguish $6$ from $14\ \text{Hz}$.

**Revise:** [[control-theory/82-digital-control-1|82 — Digital Control 1: Sampling and the z-Transform]].

</details>

## Question 5

Isoclines, a radial portrait, the epsilon-delta meaning, and the Lyapunov equation.

### (a) Slope field at a point
<!-- q: open id="33ab63d9" marks="5" -->

For $\dot{x} = x - y$, $\dot{y} = x + y$: (i) find the slope $dy/dx$ of trajectories at $(2, 1)$; (ii) find the $\dot{x} = 0$ isocline. (5 marks)

<details><summary>Solution</summary>

(i) Slope $= \dot{y}/\dot{x} = (2+1)/(2-1) = \mathbf{3}$ (3 marks). (ii) $\dot{x} = 0$ where $y = x$ (2 marks): there trajectories are vertical — the isocline picture and the slope field are the same drawing read two ways.

**Revise:** [[control-theory/87-phase-plane-1|87 — Phase Plane 1: Trajectories, Vector Fields and Isoclines]].

</details>

### (b) Which cycle attracts?
<!-- q: open id="0dd87ca6" marks="5" -->

A radial equation is $\dot{r} = r(r^2-1)(4-r^2)$. Find the limit cycles and say which attracts trajectories from nearby radii. (5 marks)

<details><summary>Solution</summary>

Cycles where $\dot{r} = 0$ (away from the origin): $r = \mathbf{1}$ and $r = \mathbf{2}$ (2 marks). Signs: $\dot{r} < 0$ for $r<1$ (falling to the origin), $> 0$ between $1$ and $2$ (rising away from $1$), $< 0$ beyond $2$ (falling back to $2$) (2 marks). So $r=1$ is unstable and $\mathbf{r=2}$ is the stable, attracting cycle (1 mark).

**Revise:** [[control-theory/93-limit-cycles-1|93 — Limit Cycles 1: Stable, Unstable and Semi-Stable]].

</details>

### (c) Epsilon-delta for a cubic decay
<!-- q: open id="2a4158bd" marks="5" -->

For $\dot{x} = -x^3$, take $\varepsilon = 0.5$. Using that $|x(t)|$ never increases (since $\dot{x}$ has the opposite sign to $x$), exhibit a $\delta$ for Lyapunov stability of the origin, and say whether the convergence is exponential. (5 marks)

<details><summary>Solution</summary>

Choose $\delta = \varepsilon = \mathbf{0.5}$ (3 marks): starting inside $|x| < 0.5$, the state moves only toward $0$, so it stays inside $|x| < 0.5$ forever. Convergence is algebraic, not exponential — solutions decay like $1/\sqrt{t}$ at large times, slower and slower (2 marks). Stability (the $\varepsilon$–$\delta$ promise) is strictly weaker than exponential decay.

**Revise:** [[control-theory/99-lyapunov-stability-1|99 — Lyapunov Stability 1: What Stable Means]].

</details>

### (d) Verifying a Lyapunov matrix
<!-- q: open id="4c7a19c9" marks="5" -->

For $A = \begin{bmatrix}-2 & 1 \\ 0 & -3\end{bmatrix}$ and $P = I$, compute $Q = -(A^T P + P A)$ and conclude. (5 marks)

<details><summary>Solution</summary>

$A^T + A = \begin{bmatrix}-4 & 1 \\ 1 & -6\end{bmatrix}$, so $Q = \mathbf{\begin{bmatrix}4 & -1 \\ -1 & 6\end{bmatrix}}$ (3 marks). $Q$ is positive definite (leading minors $4 > 0$ and $24 - 1 = 23 > 0$), with $P = I$ positive definite: the Lyapunov equation certifies $A$ Hurwitz (2 marks) — as its eigenvalues $-2, -3$ already said.

**Revise:** [[control-theory/105-lyapunov-stability-7|105 — Lyapunov Stability 7: The Lyapunov Equation and the Indirect Method]].

</details>

## Question 6

An envelope balance, the subject's frontier, a locus sketch, and a well-damped loop.

### (a) Relay envelope balance
<!-- q: open id="70c77da6" marks="5" -->

An ideal relay of height $M = 5$ sits in a loop with $|L(j\omega_c)| = 0.2$ at phase crossover. Find the predicted oscillation amplitude. (5 marks)

<details><summary>Solution</summary>

Balance $N(A)|L| = 1$ needs $N(A) = 5$ (2 marks). Relay describing function $N = 4M/(\pi A) = 20/(\pi A) = 5$, so $A = 20/(5\pi) = 4/\pi \approx \mathbf{1.27}$ (3 marks).

**Revise:** [[control-theory/110-envelope-methods|110 — Envelope Methods]].

</details>

### (b) Prediction windows and learning
<!-- q: open id="81e84b5e" marks="5" -->

(a) A model predictive control (MPC) controller plans $20$ steps ahead at $T = 0.1\ \text{s}$. What prediction window does it optimise over? (b) Give one benefit and one risk of putting a learned model inside a control loop. (5 marks)

<details><summary>Solution</summary>

(a) $20 \times 0.1 = \mathbf{2.0\ s}$ of predicted future per optimisation (2 marks). (b) Benefit (1 mark): the model can capture behaviour the first-principles model missed, improving prediction where data is rich. Risk (2 marks): data that never excited a mode cannot certify it — the learned model needs the same stability and robustness checks (margins, sensitivity bounds) as any other model, and can fail silently outside its data range.

**Revise:** [[control-theory/116-where-control-is-going|116 — Where Control Is Going]].

</details>

### (c) Root locus sketch
<!-- q: sketch id="81f38c18" marks="5" -->

Sketch the root locus for $G(s)H(s) = K(s+3)/(s(s+2)(s+4))$ with $K \ge 0$. Mark poles, zero, centroid and asymptotes, and the real-axis locus segments. (5 marks)

<details><summary>Solution</summary>

![Root locus for K times s plus 3 over s times s plus 2 times s plus 4: poles at 0, minus 2 and minus 4, zero at minus 3, centroid at minus 1.5, vertical asymptotes and red real-axis segments.](images/ct-test-m3-locus.svg)

What to check:
- crosses for poles at $0, -2, -4$ and a circle for the zero at $-3$;
- centroid marked at $s = -1.5$ with vertical dashed asymptotes (two branches to infinity);
- red real-axis locus over $[-4, -3]$ and $[-2, 0]$ only.

**Revise:** [[control-theory/36-root-locus-1|36 — Root Locus 1: Sketching the Locus]].

</details>

### (d) Well-damped numbers
<!-- q: open id="abe1c579" marks="5" -->

A second-order loop has $\zeta = 0.8$, $\omega_n = 3\ \text{rad/s}$. Find its percentage overshoot and 2% settling time. (5 marks)

<details><summary>Solution</summary>

Overshoot $= \exp(-\pi(0.8)/0.6) = \exp(-4.19) \approx \mathbf{1.5\%}$ (3 marks) — barely visible. Settling $= 4/(0.8 \times 3) = 4/2.4 \approx \mathbf{1.67\ s}$ (2 marks). At $\zeta = 0.8$ the loop is nearly critically damped: smooth, and only as fast as $\omega_n$ allows.

**Revise:** [[control-theory/20-time-response-2|20 — Time Response 2: Second-Order Systems and Step Specifications]].

</details>

## About this mock exam

Format chosen: no real SSG 531, SSG 435 or SSG 522 paper is held in this vault (`sources/` was checked — only course listings are held), so this is an honest standard university format, stated plainly: 3 hours, answer any four of six questions, 20 marks each (four 5-mark parts), out of 80. The compromise is sampling: with a choose-four format no single mock can test all 66 lessons, so each mock's six-question pool samples all eleven parts, and across the three mocks every lesson is the primary subject of at least one part. This mock's pool covers [[control-theory/03-modelling-1|lesson 03]], [[control-theory/08-modelling-6|lesson 08]], [[control-theory/13-block-diagrams-1|lesson 13]], [[control-theory/16-signal-flow-graphs-1|lesson 16]], [[control-theory/19-time-response-1|lesson 19]], [[control-theory/21-time-response-3|lesson 21]], [[control-theory/26-steady-state-error-1|lesson 26]], [[control-theory/32-pid-control-1|lesson 32]], [[control-theory/36-root-locus-1|lesson 36]], [[control-theory/38-root-locus-3|lesson 38]], [[control-theory/45-frequency-response-3|lesson 45]], [[control-theory/51-nyquist-3|lesson 51]], [[control-theory/56-state-space-1|lesson 56]], [[control-theory/60-state-space-5|lesson 60]], [[control-theory/64-pole-placement-1|lesson 64]], [[control-theory/70-optimal-control-1|lesson 70]], [[control-theory/76-optimal-control-7|lesson 76]], [[control-theory/82-digital-control-1|lesson 82]], [[control-theory/87-phase-plane-1|lesson 87]], [[control-theory/93-limit-cycles-1|lesson 93]], [[control-theory/99-lyapunov-stability-1|lesson 99]], [[control-theory/105-lyapunov-stability-7|lesson 105]], [[control-theory/110-envelope-methods|lesson 110]] and [[control-theory/116-where-control-is-going|lesson 116]]. Every number is asserted in `scripts/diagrams/control_testing.py` (`checks_mocks`) before use; the root-locus picture comes from the same script run on the sketch part's own plant.
