---
id: 67179d85-3a2d-42fc-a588-39e4fa9b4d08
kind: exam
minutes: 120
choose: 4
---

# Mock Exam 2: Modelling and Actuation

A 2-hour whole-subject paper in the standard format described in the About note below, leaning on modelling, analogies and actuation. Sit it closed book, on paper, in one go.

**Instructions:** answer **any four** questions. Each question carries $25$ marks, so the paper is out of $100$ marks. Time allowed: **2 hours**. Show all working — method marks are in the steps. Draw neat diagrams where asked. The app counts your best four. Worked answers open after you submit.

## Question 1
### (a) Density uncertainty
<!-- q: exact id="79c50b46" marks="8" answer="2.915" sigfigs="3" -->

Density $\rho = m/V$ with $m$ known to $\pm 1.5\ \%$ and $V$ to $\pm 2.5\ \%$ (independent, powers 1). What is the relative uncertainty in $\rho$, in percent (3 s.f.)? (8 marks)

<details><summary>Solution</summary>

$\sqrt{1.5^2 + 2.5^2} = \sqrt{8.5} = \mathbf{2.92\ \%}$.

**Revise:** [[mechatronics/08-measurement-uncertainty|Measurement Uncertainty and Error Propagation]].

</details>

### (b) Converter step
<!-- q: exact id="ec0f3eae" marks="8" answer="3.226" sigfigs="3" -->

A 10-bit converter spans $0$–$3.3\ \text{V}$. What is its step in millivolts (3 s.f.)? (8 marks)

<details><summary>Solution</summary>

$3300/(2^{10} - 1) = 3300/1023 = \mathbf{3.23\ \text{mV}}$ per code.

**Revise:** [[mechatronics/12-designing-a-sensor-system|12 — Designing a Sensor System]].

</details>

### (c) Budget a temperature channel
<!-- q: open id="e9657883" marks="9" -->

Design the paper budgets for a channel measuring $-20$ to $120\ ^\circ\text{C}$ at $0.5\ ^\circ\text{C}$ resolution, signal content to $5\ \text{Hz}$: state range, resolution (bits needed from a $0$–$5\ \text{V}$ span at $10\ \text{mV}/^\circ\text{C}$ sensitivity... or choose gain), and sampling checks with numbers. (9 marks)

<details><summary>Solution</summary>

Range: span $140\ ^\circ\text{C}$ — sensor must cover $-20$ to $120$ with margin at both ends (2 marks). Resolution at $10\ \text{mV}/^\circ\text{C}$: needed step $\le 0.5 \times 10 = 5\ \text{mV}$; a 10-bit $0$–$5\ \text{V}$ step is $4.89\ \text{mV} \le 5$ ✓ (just passes; 12-bit gives $1.22\ \text{mV}$ comfortably) (4 marks for step computation + verdict). Sampling: Nyquist $>10\ \text{Hz}$; choose e.g. $50\ \text{Hz}$ (5 samples/cycle at the top frequency, 2 marks), with one mark for naming aliasing as the failure mode avoided.

**Revise:** [[mechatronics/12-designing-a-sensor-system|12 — Designing a Sensor System]].

</details>

## Question 2
### (a) Force–voltage spring value
<!-- q: exact id="6298a1f2" marks="8" answer="0.025" tolerance="0.0001" -->

In a force–voltage analogue, a spring has $K = 40\ \text{N/m}$. What capacitance represents it, in farads? (8 marks)

<details><summary>Solution</summary>

$C = 1/K = 1/40 = \mathbf{0.025\ \text{F}}$.

**Revise:** [[mechatronics/18-electrical-systems-and-analogies|18 — Electrical Systems and the Two Analogies]].

</details>

### (b) Force–current damper value
<!-- q: exact id="08dc1fdd" marks="8" answer="0.2" tolerance="0.001" -->

In a force–current analogue, a damper has $f = 5\ \text{N·s/m}$. What resistance in ohms represents it? (8 marks)

<details><summary>Solution</summary>

$R = 1/f = 1/5 = \mathbf{0.2\ \Omega}$.

**Revise:** [[mechatronics/18-electrical-systems-and-analogies|18 — Electrical Systems and the Two Analogies]].

</details>

### (c) Comparing the two circuits
<!-- q: open id="3b15fccc" marks="9" -->

For a mass–spring–damper, compare the force–voltage and force–current analogues: structure, analysis equations, and which you would draw first in an exam and why. (9 marks)

<details><summary>Solution</summary>

Force–current copies the mechanical network (nodes = velocities as node voltages, elements in parallel, KCL) — quickest to draw and check (3 marks). Force–voltage is its dual: nodes become loops, parallel becomes series, shared branches for between-node elements (KVL) (3 marks). Both obey identical equations, so both correct; draw force–current first for reliability under time pressure, force–voltage when the question frames force-as-push intuition (3 marks).

**Revise:** [[mechatronics/18-electrical-systems-and-analogies|18 — Electrical Systems and the Two Analogies]].

</details>

## Question 3
### (a) One transpose step
<!-- q: exact id="192266fd" marks="8" answer="0.1055" sigfigs="3" -->

A 2-link arm $l = (1.5, 1.0)$ at $q = (0.2, 0.2)$ rad must reach $(1.8, 1.4)$. One Jacobian-transpose iteration with $\alpha = 0.05$: at this pose $J \approx \begin{bmatrix} -0.687 & -0.389 \\ 2.391 & 0.921 \end{bmatrix}$ and hand $\approx (2.391, 0.687)$. What is $\Delta q_1$ in radians (3 s.f.)? (8 marks)

<details><summary>Solution</summary>

$e = (1.8 - 2.391, 1.4 - 0.687) = (-0.591, 0.713)$. $(J^Te)_1 = -0.687 \times (-0.591) + 2.391 \times 0.713 \approx 0.406 + 1.705 = 2.111$; $\Delta q_1 = 0.05 \times 2.111 = \mathbf{0.106\ \text{rad}}$ (method 5 marks, value 3 marks).

**Revise:** [[mechatronics/31-numerical-inverse-kinematics|31 — Numerical Methods for Inverse Kinematics]].

</details>

### (b) Singular behaviour compared
<!-- q: open id="f2b048fe" marks="9" -->

Compare Newton–Raphson, Jacobian transpose and damped least squares at a singular pose: what does each step do, and what practical fix accompanies the fragile ones? (9 marks)

<details><summary>Solution</summary>

NR/pseudoinverse invert (near-)singular matrices: steps explode ([[mechatronics/31-numerical-inverse-kinematics|lesson 31]]: $-7.6, +14.1$ rad example), cured by perturbing the start and clipping steps (3 marks). Transpose never inverts: stable but slow linear creep (3 marks). DLS inverts $JJ^T + \lambda^2 I$, always invertible: sane steps through the singularity at medium speed (3 marks).

**Revise:** [[mechatronics/31-numerical-inverse-kinematics|31 — Numerical Methods for Inverse Kinematics]].

</details>

### (c) Determinant check
<!-- q: exact id="f942b601" marks="8" answer="7.5" tolerance="0.01" -->

A two-link arm has $l_1 = 3\ \text{m}$, $l_2 = 2.5\ \text{m}$, elbow $\theta_2 = 90^\circ$. What is $\det J = l_1l_2\sin\theta_2$? (8 marks)

<details><summary>Solution</summary>

$\det J = 3 \times 2.5 \times \sin 90^\circ = \mathbf{7.5}$ (maximally non-singular at a right elbow).

**Revise:** [[mechatronics/31-numerical-inverse-kinematics|31 — Numerical Methods for Inverse Kinematics]].

</details>

## Question 4
### (a) Jacobian column entry
<!-- q: exact id="ccb99c13" marks="8" answer="-0.689" sigfigs="3" -->

In the three-legged parallel model, a leg has $l = 0.7\ \text{m}$ at $q = 100^\circ$. What is its first-row Jacobian entry $-l\sin q$ (3 s.f.)? (8 marks)

<details><summary>Solution</summary>

$-0.7 \times \sin 100^\circ = -0.7 \times 0.985 = \mathbf{-0.689\ \text{m/rad}}$.

**Revise:** [[mechatronics/34-parallel-manipulators|34 — Parallel Manipulators]].

</details>

### (b) Minimum-norm joint velocities
<!-- q: exact id="c44e26e8" marks="8" answer="-1" tolerance="0.01" -->

For legs $l = (1, 1, 1)$ at $q = (45^\circ, 90^\circ, 0^\circ)$, $J = \begin{bmatrix} -0.707 & -1 & 0 \\ 0.707 & 0 & 1 \end{bmatrix}$. Platform velocity required is $\dot{\mathbf{x}} = (1, 1)\ \text{m/s}$. Using $\dot{\mathbf{q}} = J^T(JJ^T)^{-1}\dot{\mathbf{x}}$, what is $\dot q_2$ in rad/s? (8 marks)

<details><summary>Solution</summary>

$JJ^T = \begin{bmatrix} 1.5 & -0.5 \\ -0.5 & 1.5 \end{bmatrix}$, $\det = 2.0$; solving gives $\dot{\mathbf{q}} = (0, \mathbf{-1}, 1)\ \text{rad/s}$ — check: $J\dot{\mathbf{q}} = (1, 1)$ ✓. So $\dot q_2 = \mathbf{-1\ \text{rad/s}}$.

**Revise:** [[mechatronics/34-parallel-manipulators|34 — Parallel Manipulators]].

</details>

### (c) Two singularity types
<!-- q: open id="e4365be4" marks="9" -->

Distinguish the two parallel-manipulator singularity types by condition, symptom, and danger. (9 marks)

<details><summary>Solution</summary>

Type 1 (inverse): $\det(JJ^T) = 0$, legs parallel; platform cannot move some direction, joint speeds $\to\infty$ (3 marks). Type 2 (direct, parallel-only): $\det(J_x) = 0$, leg lines of action concurrent; platform gains an uncontrollable DOF and moves *with actuators locked* (4 marks). Danger contrast (2 marks): type 1 wastes speed/accuracy; type 2 loses the load itself.

**Revise:** [[mechatronics/34-parallel-manipulators|34 — Parallel Manipulators]].

</details>

## Question 5
### (a) Pump power
<!-- q: exact id="2bdba41a" marks="8" answer="16.667" sigfigs="3" -->

A pump works against $\Delta p = 20\ \text{MPa}$ delivering $50\ \text{L/min}$. What hydraulic power in kilowatts (3 s.f.)? (8 marks)

<details><summary>Solution</summary>

$P = 20 \times 10^6 \times (50 \times 10^{-3}/60) = \mathbf{16.7\ \text{kW}}$.

**Revise:** [[mechatronics/25-hydraulic-and-pneumatic-actuators|25 — Hydraulic and Pneumatic Actuators]].

</details>

### (b) Piston speed
<!-- q: exact id="87b53486" marks="8" answer="0.212" sigfigs="3" -->

A $50\ \text{mm}$ bore cylinder is fed $25\ \text{L/min}$. What piston speed in m/s (3 s.f.)? (8 marks)

<details><summary>Solution</summary>

$A = \pi \times 0.05^2/4 = 1.96 \times 10^{-3}\ \text{m}^2$; $Q = 4.17 \times 10^{-4}\ \text{m}^3/\text{s}$; $v = Q/A = \mathbf{0.212\ \text{m/s}}$.

**Revise:** [[mechatronics/25-hydraulic-and-pneumatic-actuators|25 — Hydraulic and Pneumatic Actuators]].

</details>

### (c) Retract sizing sketch
<!-- q: sketch id="204c8be8" marks="9" -->

Draw the annulus of an $80\ \text{mm}$ bore, $40\ \text{mm}$ rod cylinder and compute its retract force at $12\ \text{MPa}$. (9 marks)

<details><summary>Solution</summary>

![Retract annulus: bore circle 80 mm with concentric rod circle 40 mm shaded as the pressure area; annulus area 0.00377 square metres, force at 12 MPa = 45.2 kN](images/logic-mock2-annulus.svg)

What to check:
- annulus drawn = bore disk minus rod disk (3 marks);
- $A = \pi(0.08^2 - 0.04^2)/4 = 3.77 \times 10^{-3}\ \text{m}^2$ (3 marks);
- $F = 12 \times 10^6 \times A = \mathbf{45.2\ \text{kN}}$, correctly less than push (3 marks).

**Revise:** [[mechatronics/25-hydraulic-and-pneumatic-actuators|25 — Hydraulic and Pneumatic Actuators]].

</details>

## Question 6
### (a) Grasp quality
<!-- q: exact id="65202e90" marks="8" answer="5.08" sigfigs="3" -->

Contacts: $P_1 = (0.2, 0.1)\ \text{m}$ at $12\ \text{N}$; $P_2 = (0, 0.3)\ \text{m}$ at $8\ \text{N}$. Using $Q = \sum r_iF_i$, what is $Q$ in N·m (3 s.f.)? (8 marks)

<details><summary>Solution</summary>

$r_1 = \sqrt{0.04 + 0.01} = 0.224\ \text{m}$ ($12 \times = 2.68$); $r_2 = 0.3\ \text{m}$ ($8 \times = 2.40$); $Q = \mathbf{5.08\ \text{N·m}}$.

**Revise:** [[mechatronics/36-multi-fingered-grasping|36 — Multi-Fingered Grasping]].

</details>

### (b) Compliant force
<!-- q: exact id="8073b6e4" marks="8" answer="12" tolerance="0.01" -->

Compliant control: $K = 500\ \text{N/m}$, $B = 10\ \text{N·s/m}$, position error $0.02\ \text{m}$, velocity error $0.2\ \text{m/s}$. What force in newtons results? (8 marks)

<details><summary>Solution</summary>

$F = 500 \times 0.02 + 10 \times 0.2 = 10 + 2 = \mathbf{12\ \text{N}}$.

**Revise:** [[mechatronics/37-compliant-motion-and-obstacle-avoidance|37 — Compliant Motion and Obstacle Avoidance]].

</details>

### (c) Sequence interlock design
<!-- q: open id="b580aa10" marks="9" -->

For the lesson-28 batch tank, a new Rinse state must follow Drain: refill to level-high, agitate 30 s, then return to Fill. Write its state-table row (outputs, exit, interlocks) and state what happens if level-high never arrives within 60 s. (9 marks)

<details><summary>Solution</summary>

Rinse row (4 marks): outputs fill valve + stirrer on, drain valve forced off, heater off; entry only after Drain-complete (level-low seen false); exit when timer 30 s done *and* level-high true. Interlocks (3 marks): drain inhibited outside Drain (forced closed), heater inhibited without level-low. Timeout (2 marks): at 60 s without level-high, fault-hold (all valves closed, alarm to supervisor) — a state with a timeout exit, never a hung fill.

**Revise:** [[mechatronics/28-supervisory-and-sequential-control|28 — Supervisory and Sequential Control]].

</details>

## About this mock exam

Mock 2 of 3: standard 2-hour format as in Mock 1 (no real SSG 415/515 format is held in the vault; none is claimed), leaning on modelling (Q2–Q4), fluid actuation (Q5) and grasping/compliance/sequences (Q6). Every number asserted in the wave-16 blocks of `mechatronics_models.py`, `mechatronics_robotics.py` and `mechatronics_logic.py`; fresh annulus sketch generated there.
