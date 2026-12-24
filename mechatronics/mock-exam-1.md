---
id: 502381c0-8d79-4b70-ac39-6cad2155a067
kind: exam
minutes: 120
choose: 4
---

# Mock Exam 1: Whole Subject (Mixed)

A 2-hour whole-subject paper in the standard format described in the About note below. Sit it closed book, on paper, in one go.

**Instructions:** answer **any four** questions. Each question carries $25$ marks, so the paper is out of $100$ marks. Time allowed: **2 hours**. Show all working for calculations — method marks are in the steps, not only the final figure. Draw neat diagrams where a question asks for one. The app counts your best four questions. Worked answers open after you submit; mark long answers against them honestly, step by step.

## Question 1
### (a) Sensitivity
<!-- q: exact id="2cf4edf9" marks="8" answer="12" tolerance="0.01" -->

A sensor gives $0.9\ \text{V}$ at $40\ ^\circ\text{C}$ and $2.1\ \text{V}$ at $140\ ^\circ\text{C}$. What is its sensitivity in mV/°C? (8 marks)

<details><summary>Solution</summary>

$S = (2.1 - 0.9)/(140 - 40) = 1.2/100 = 0.012\ \text{V}/^\circ\text{C} = \mathbf{12\ \text{mV}/^\circ\text{C}}$ (4 marks for the difference setup, 4 for units/value).

**Revise:** [[mechatronics/06-sensor-performance-characteristics|06 — Sensor Performance Characteristics]].

</details>

### (b) Power-rule uncertainty
<!-- q: exact id="c7847e9c" marks="8" answer="5" tolerance="0.01" -->

A result is $q = x^2y^2$. Relative uncertainties are $x$: $1.5\ \%$, $y$: $2\ \%$. What is the relative uncertainty of $q$ in percent? (8 marks)

<details><summary>Solution</summary>

Components $(2 \times 1.5, 2 \times 2) = (3\ \%, 4\ \%)$; root-sum-square $\sqrt{9 + 16} = \mathbf{5\ \%}$ (4 marks powers, 4 marks combination).

**Revise:** [[mechatronics/08-measurement-uncertainty|Measurement Uncertainty and Error Propagation]].

</details>

### (c) Datasheet choice
<!-- q: open id="7e139bdb" marks="9" -->

A height sensor for a drone must cover $0$–$120\ \text{m}$, land within $\pm 10\ \text{cm}$, and update at least every control cycle of a $400\ \text{Hz}$ controller. Candidate X: range $0$–$150\ \text{m}$, accuracy $\pm 25\ \text{cm}$, $500\ \text{Hz}$. Candidate Y: range $0$–$8\ \text{m}$, accuracy $\pm 3\ \text{cm}$, $500\ \text{Hz}$. Decide for each with ratios, and state the final design. (9 marks)

<details><summary>Solution</summary>

Coverage X $= 150/120 = 1.25$ ✓; accuracy margin $= 10/25 = 0.4$ ✗; rate $1.25$ ✓. Y: coverage $8/120 = 0.067$ ✗ (transit), margin $3.33$ ✓, rate ✓. (6 marks: one per ratio with verdict.) Design (3 marks): neither alone — Y for landing ($0$–$8\ \text{m}$) paired with a transit sensor meeting the $\pm 10\ \text{cm}$ margin at altitude (X fails accuracy even in transit); any must-have ratio below 1 rules that use out.

**Revise:** [[mechatronics/07-choosing-and-classifying-sensors|Choosing and Classifying Sensors]].

</details>

## Question 2
### (a) Forward kinematics
<!-- q: exact id="784614e5" marks="8" answer="1.746" sigfigs="3" -->

A two-link arm has $l_1 = 1.4\ \text{m}$, $l_2 = 0.9\ \text{m}$, $\theta_1 = 50^\circ$, $\theta_2 = -70^\circ$. What is the hand $x$-coordinate in metres (3 s.f.)? (8 marks)

<details><summary>Solution</summary>

Link 2 absolute angle $= 50 - 70 = -20^\circ$: $x = 1.4\cos 50^\circ + 0.9\cos(-20^\circ) = 0.900 + 0.846 = \mathbf{1.75\ \text{m}}$ (with $y = 1.4\sin 50^\circ + 0.9\sin(-20^\circ) \approx 0.765\ \text{m}$). (4 marks cumulative angle, 4 marks substitution.)

**Revise:** [[mechatronics/30-forward-and-inverse-kinematics|30 — Forward and Inverse Kinematics]].

</details>

### (b) Transfer function of a cart variant
<!-- q: open id="d613f367" marks="9" -->

A cart moves with displacement $u(t)$ (input). Inside, spring $K$ and damper $f$ in parallel join the cart wall to mass $M$ (displacement $y(t)$, output), everything at rest for $t < 0$. Derive $Y(s)/U(s)$ following the nine-step procedure, and interpret its $s \to 0$ limit. (9 marks)

<details><summary>Solution</summary>

Equation: $M\ddot y = -K(y - u) - f(\dot y - \dot u)$, i.e. $M\ddot y + f\dot y + Ky = f\dot u + Ku$ (3 marks). Transform (zero ICs): $(Ms^2 + fs + K)Y = (fs + K)U$, so $Y/U = \mathbf{(fs + K)/(Ms^2 + fs + K)}$ (3 marks). As $s \to 0$ the ratio $\to K/K = 1$: a very slow push carries the mass along with the cart (2 marks), and the system is second-order, strictly proper (1 mark).

**Revise:** [[mechatronics/15-transfer-functions|15 — Transfer Functions]].

</details>

### (c) Poles
<!-- q: exact id="4ddf2b30" marks="8" answer="-5" tolerance="0.01" -->

A characteristic equation is $s^2 + 9s + 20 = 0$. What is its more negative pole? (8 marks)

<details><summary>Solution</summary>

$(s + 4)(s + 5) = 0$: poles $-4, \mathbf{-5}$ (both negative: settles, no oscillation).

**Revise:** [[mechatronics/15-transfer-functions|15 — Transfer Functions]].

</details>

## Question 3
### (a) One-link gravity torque
<!-- q: exact id="b26c7402" marks="8" answer="12.74" sigfigs="3" -->

A one-link arm has $m = 2\ \text{kg}$, $a = 1.5\ \text{m}$, held at $\theta = 60^\circ$ from hanging-down, at rest. What gravity torque in N·m must the joint supply (3 s.f.)? (8 marks)

<details><summary>Solution</summary>

$\tau_g = \tfrac12 m g a \sin\theta = 0.5 \times 2 \times 9.81 \times 1.5 \times \sin 60^\circ = \mathbf{12.7\ \text{N·m}}$ (inertia term zero at rest).

**Revise:** [[mechatronics/35-robot-dynamics|Robot Dynamics: Newton–Euler and Lagrangian]].

</details>

### (b) Lagrangian derivation
<!-- q: open id="e82ac86b" marks="8" -->

For the same one-link arm, derive $\tau = \tfrac13 ma^2\ddot\theta + \tfrac12 mga\sin\theta$ from $L = K - P$, stating $K$, $P$, and both derivatives. (8 marks)

<details><summary>Solution</summary>

Rod about its end: $I = \tfrac13 ma^2$, so $K = \tfrac16 ma^2\dot\theta^2$ (2 marks). Centre at $a/2$, height $-(a/2)\cos\theta$: $P = -\tfrac12 mga\cos\theta$ (2 marks). $L = K - P$; $\partial L/\partial\dot\theta = \tfrac13 ma^2\dot\theta \to \tfrac13 ma^2\ddot\theta$ and $\partial L/\partial\theta = -\tfrac12 mga\sin\theta$ (2 marks). Euler–Lagrange difference gives the result (2 marks).

**Revise:** [[mechatronics/35-robot-dynamics|Robot Dynamics: Newton–Euler and Lagrangian]].

</details>

### (c) Holding torque τ = JᵀF
<!-- q: exact id="90865669" marks="9" answer="15" tolerance="0.01" -->

A unit two-link arm ($l_1 = l_2 = 1$) is at $q = (90^\circ, -90^\circ)$, so $J = \begin{bmatrix} -1 & 0 \\ 1 & 1 \end{bmatrix}$. Its hand pushes with $\mathbf{F} = (0, 15)\ \text{N}$. Using $\boldsymbol\tau = J^T\mathbf{F}$, what elbow torque $\tau_2$ in N·m results? (9 marks)

<details><summary>Solution</summary>

$\boldsymbol\tau = \begin{bmatrix} -1 & 1 \\ 0 & 1 \end{bmatrix} \begin{bmatrix} 0 \\ 15 \end{bmatrix} = (15, \mathbf{15})\ \text{N·m}$ — elbow torque $15\ \text{N·m}$ (5 marks transpose setup, 4 marks value/sign).

**Revise:** [[mechatronics/35-robot-dynamics|Robot Dynamics: Newton–Euler and Lagrangian]].

</details>

## Question 4
### (a) Inverting gain
<!-- q: exact id="ace30a28" marks="8" answer="-5" tolerance="0.01" -->

An inverting amplifier has $R_f = 150\ \text{k}\Omega$, $R_{in} = 30\ \text{k}\Omega$. What is its gain? (8 marks)

<details><summary>Solution</summary>

$A = -R_f/R_{in} = -150/30 = \mathbf{-5}$.

**Revise:** [[mechatronics/21-analogue-signal-processing|21 — Analogue Signal Processing]].

</details>

### (b) Counter frequency division
<!-- q: exact id="7578e8d5" marks="8" answer="62.5" tolerance="0.01" -->

A $2\ \text{MHz}$ clock feeds a 5-bit binary counter. What frequency in kilohertz appears at its most significant output? (8 marks)

<details><summary>Solution</summary>

Modulus $2^5 = 32$; $f_{out} = 2\,000\,000/32 = 62\,500\ \text{Hz} = \mathbf{62.5\ \text{kHz}}$.

**Revise:** [[mechatronics/22-counters-and-timers|22 — Counters and Timers]].

</details>

### (c) LabVIEW honesty
<!-- q: open id="a92fc893" marks="9" -->

A student traces a VI loop by hand (running average over 5 readings), then runs a Python equivalent and matches values. They write: “The LabVIEW prototype is therefore verified.” Correct the claim precisely, naming what is and is not established. (9 marks)

<details><summary>Solution</summary>

Established (up to 4 marks): the loop *logic* — accumulation, running average, stop at 5, dataflow order — and its numeric trace, verified two independent ways. Not established (5 marks): that any VI exists or was built/run in LabVIEW (panels, wiring, execution on that platform unverified — indeed LabVIEW was not installed/used here); hardware reads, timing and driver behaviour similarly unproven. Correct statement: “the algorithm is verified by hand trace and Python equivalent; the LabVIEW implementation remains to be built and run on a LabVIEW machine.”

**Revise:** [[mechatronics/23-labview-for-prototyping|23 — LabVIEW for Prototyping]].

</details>

## Question 5
### (a) Cylinder force
<!-- q: exact id="2250cce7" marks="8" answer="42.41" sigfigs="3" -->

A hydraulic cylinder has bore $60\ \text{mm}$ at $15\ \text{MPa}$. What push force in kilonewtons (3 s.f.) results? (8 marks)

<details><summary>Solution</summary>

$A = \pi \times 0.06^2/4 = 2.83 \times 10^{-3}\ \text{m}^2$; $F = 15 \times 10^6 \times 2.83 \times 10^{-3} = \mathbf{42.4\ \text{kN}}$.

**Revise:** [[mechatronics/25-hydraulic-and-pneumatic-actuators|25 — Hydraulic and Pneumatic Actuators]].

</details>

### (b) Torque budget
<!-- q: exact id="25f5bec7" marks="8" answer="46" tolerance="0.01" -->

An output load has $J = 2\ \text{kg·m}^2$ accelerating at $10\ \text{rad/s}^2$, friction $6\ \text{N·m}$, working load $20\ \text{N·m}$. What starting torque in N·m is required? (8 marks)

<details><summary>Solution</summary>

$T = J\alpha + T_f + T_{load} = 2 \times 10 + 6 + 20 = \mathbf{46\ \text{N·m}}$.

**Revise:** [[mechatronics/27-designing-an-actuator-system|27 — Designing an Actuator System]].

</details>

### (c) Gear sizing sketch
<!-- q: sketch id="c8a029eb" marks="9" -->

Draw the sizing picture for a $2400\ \text{rpm}$ motor driving a $60\ \text{rpm}$ load: both shafts, the gear ratio, and the load speed in rad/s. State the ideal torque multiplication. (9 marks)

<details><summary>Solution</summary>

![Gear sizing: motor shaft at 2400 rpm geared 40 to 1 down to a load shaft at 60 rpm = 6.28 rad/s; ideal torque multiplies by 40 (times efficiency in practice)](images/logic-cp3-gear.svg)

What to check:
- motor and load shafts with gear between (3 marks);
- ratio $2400/60 = \mathbf{40{:}1}$ (3 marks);
- load speed $60\ \text{rpm} = 6.28\ \text{rad/s}$ and ideal torque ×40 (3 marks).

**Revise:** [[mechatronics/27-designing-an-actuator-system|27 — Designing an Actuator System]].

</details>

## Question 6
### (a) Elbow angle size
<!-- q: exact id="f66d6f1f" marks="8" answer="80.28" sigfigs="3" -->

A two-link arm has $l_1 = 2\ \text{m}$, $l_2 = 1.2\ \text{m}$ and must reach $(2, 1.5)$. What is $|\theta_2|$ in degrees (3 s.f.)? (8 marks)

<details><summary>Solution</summary>

$\cos\theta_2 = (4 + 2.25 - 4 - 1.44)/(2 \times 2 \times 1.2) = 0.81/4.8 = 0.169$; $|\theta_2| = \cos^{-1}(0.169) = \mathbf{80.3^\circ}$ (report both signs as the two solutions).

**Revise:** [[mechatronics/30-forward-and-inverse-kinematics|30 — Forward and Inverse Kinematics]].

</details>

### (b) FK pose sketch
<!-- q: sketch id="dd7cae12" marks="9" -->

Sketch a two-link arm with $l_1 = 1.4\ \text{m}$, $l_2 = 0.9\ \text{m}$, $\theta_1 = 50^\circ$, $\theta_2 = -70^\circ$. Mark the elbow and hand, and state the hand position. (9 marks)

<details><summary>Solution</summary>

![Forward kinematics pose: links 1.4 m at 50 degrees and 0.9 m at absolute -20 degrees; elbow near (0.90, 1.07), hand at (1.746, 0.765) m](images/robot-mock1-fk.svg)

What to check:
- link 1 at $50^\circ$ from base to elbow $\approx (0.90, 1.07)$ (3 marks);
- link 2 at absolute $-20^\circ$ (not $-70^\circ$ from horizontal) (3 marks);
- hand $\approx (1.75, 0.76)\ \text{m}$ marked (3 marks).

**Revise:** [[mechatronics/30-forward-and-inverse-kinematics|30 — Forward and Inverse Kinematics]].

</details>

### (c) Serial vs parallel choice
<!-- q: open id="02a1330a" marks="8" -->

A factory needs (i) welding all round car bodies, and (ii) sorting small parts at very high speed and precision in a small cell. Choose serial or parallel for each with two reasons each, naming the governing trade-off. (8 marks)

<details><summary>Solution</summary>

(i) **Serial** (2 marks reasons + 2 trade-off): wide workspace/reach around the body and simple modelling outweigh cumulative error/low stiffness here. (ii) **Parallel** (2+2): stiffness, load sharing, light moving parts and error averaging at speed/precision outweigh limited workspace and hard FK/control. Trade-off named: reach-and-simplicity versus stiffness-speed-precision (any coherent pairing of reasons to builds earns the marks).

**Revise:** [[mechatronics/29-serial-and-parallel-manipulators|29 — Serial and Parallel Manipulators]].

</details>

## About this mock exam

Mock 1 of 3: a standard 2-hour whole-subject paper (answer any four of six questions, 25 marks each, 100 total), since no real SSG 415/515 paper format is held in the vault's sources — no real format is claimed. Coverage: sensors and uncertainty (Q1), kinematics and transfer functions (Q2, Q6), dynamics (Q3), signals (Q4), actuation (Q5). Every number is asserted in the wave-16 blocks of `mechatronics_models.py`, `mechatronics_robotics.py` and `mechatronics_logic.py`; fresh sketch pictures generated there.
