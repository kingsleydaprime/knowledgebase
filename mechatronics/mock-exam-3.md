---
id: 0eab234f-0175-40cf-8a98-75aaf2bb0d36
kind: exam
minutes: 120
choose: 4
---

# Mock Exam 3: Robotics Core

A 2-hour whole-subject paper in the standard format described in the About note below, leaning on the robotics core ([[mechatronics/29-serial-and-parallel-manipulators|lesson 29]]–[[mechatronics/37-compliant-motion-and-obstacle-avoidance|lesson 37]]) with modelling and logic revisited. Sit it closed book, on paper, in one go.

**Instructions:** answer **any four** questions. Each question carries $25$ marks, so the paper is out of $100$ marks. Time allowed: **2 hours**. Show all working — method marks are in the steps. Draw neat diagrams where asked. The app counts your best four. Worked answers open after you submit.

## Question 1
### (a) Cumulative-angle FK
<!-- q: exact id="167d8561" marks="8" answer="1.485" sigfigs="3" -->

A planar arm has links $(0.8, 0.6, 0.5)\ \text{m}$ at relative angles $(20^\circ, 40^\circ, -30^\circ)$. What is the hand $x$-coordinate in metres (3 s.f.)? (8 marks)

<details><summary>Solution</summary>

Cumulatives: $20^\circ, 60^\circ, 30^\circ$. $x = 0.8\cos 20^\circ + 0.6\cos 60^\circ + 0.5\cos 30^\circ = 0.752 + 0.300 + 0.433 = \mathbf{1.48\ \text{m}}$ (with $y \approx 1.04\ \text{m}$).

**Revise:** [[mechatronics/30-forward-and-inverse-kinematics|30 — Forward and Inverse Kinematics]].

</details>

### (b) FK pose sketch
<!-- q: sketch id="e952cfb6" marks="9" -->

Sketch the arm of part (a): three links, elbow joints, hand; mark the cumulative direction of each link. (9 marks)

<details><summary>Solution</summary>

![Three-link arm links 0.8, 0.6, 0.5 m at cumulative angles 20, 60, 30 degrees; hand at (1.485, 1.043) m](images/robot-mock3-fk.svg)

What to check:
- link 1 at $20^\circ$, link 2 at $60^\circ$ cumulative, link 3 at $30^\circ$ cumulative (not $-30^\circ$ from horizontal) (4 marks);
- joints joined in series, hand marked $\approx (1.48, 1.04)$ (5 marks).

**Revise:** [[mechatronics/30-forward-and-inverse-kinematics|30 — Forward and Inverse Kinematics]].

</details>

### (c) Reachability with limits
<!-- q: open id="e905eefe" marks="8" -->

That arm's joints are limited to relative angles in $[-60^\circ, 60^\circ]$. Is the part (a) pose admissible? Target $(2.1, 0.3)$: reachable by distance alone? State both answers with the governing check. (8 marks)

<details><summary>Solution</summary>

Part (a) pose: relatives $(20, 40, -30)^\circ$ all within $\pm 60^\circ$: admissible (4 marks). Target distance $d = \sqrt{2.1^2 + 0.3^2} = 2.12\ \text{m} > R_{\max} = 1.9\ \text{m}$: unreachable by distance alone, limits irrelevant (4 marks: distance computation + inequality verdict).

**Revise:** [[mechatronics/37-compliant-motion-and-obstacle-avoidance|37 — Compliant Motion and Obstacle Avoidance]].

</details>

## Question 2
### (a) Degree of redundancy
<!-- q: exact id="65ff50ca" marks="8" answer="3" tolerance="0.01" -->

An 8-joint arm must satisfy a 5-coordinate task. What is its degree of redundancy? (8 marks)

<details><summary>Solution</summary>

$d_r = 8 - 5 = \mathbf{3}$ spare freedoms (a three-parameter pose family per hand pose).

**Revise:** [[mechatronics/32-redundancy-and-singularities|32 — Redundancy and Singularities]].

</details>

### (b) Manipulability value
<!-- q: exact id="757d8421" marks="8" answer="1.299" sigfigs="3" -->

A two-link arm has $l_1 = 1.5\ \text{m}$, $l_2 = 1.0\ \text{m}$, elbow $\theta_2 = 120^\circ$. What is $w = l_1l_2|\sin\theta_2|$ (3 s.f.)? (8 marks)

<details><summary>Solution</summary>

$w = 1.5 \times 1.0 \times \sin 120^\circ = 1.5 \times 0.866 = \mathbf{1.30}$.

**Revise:** [[mechatronics/32-redundancy-and-singularities|32 — Redundancy and Singularities]].

</details>

### (c) Using the null space
<!-- q: open id="273b996a" marks="9" -->

Explain how null-space projection lets a redundant arm pursue a secondary goal (e.g. staying near a comfortable pose) without disturbing the hand task, giving the velocity law and the role of the gradient sign. (9 marks)

<details><summary>Solution</summary>

Law: $\dot q = J^+\dot x_d + (I - J^+J)z$ (3 marks). First term: minimum-norm task motion. Projector: $J(I - J^+J) = 0$, so the second term moves joints only — hand undisturbed (3 marks). Secondary goal enters via $z = -k\nabla C$ for a cost $C$ (descend) or $+k\nabla w$ for a benefit (ascend); sign by shrink-vs-grow (3 marks).

**Revise:** [[mechatronics/32-redundancy-and-singularities|32 — Redundancy and Singularities]].

</details>

## Question 3
### (a) Joint performance index
<!-- q: exact id="bdb3bdd1" marks="8" answer="400" tolerance="0.01" -->

A joint has range $180^\circ$ on a $0.45\ \text{m}$ link. What is its joint performance index in degrees per metre? (8 marks)

<details><summary>Solution</summary>

$\text{JPI} = 180/0.45 = \mathbf{400}$ degrees per metre.

**Revise:** [[mechatronics/33-manipulator-performance-evaluation|33 — Manipulator Performance Evaluation]].

</details>

### (b) Workspace bound
<!-- q: exact id="fc7f46ad" marks="8" answer="25.13" sigfigs="3" -->

A planar arm confined to the upper half-plane has total length $4\ \text{m}$. What is its workspace area upper bound in $\text{m}^2$ (3 s.f.)? (8 marks)

<details><summary>Solution</summary>

$\tfrac12\pi R_{\max}^2 = 0.5\pi \times 16 = \mathbf{25.1\ \text{m}^2}$ (upper bound; true area smaller).

**Revise:** [[mechatronics/33-manipulator-performance-evaluation|33 — Manipulator Performance Evaluation]].

</details>

### (c) Improving a design with indices
<!-- q: open id="163ea7c1" marks="9" -->

An arm scores high workspace bound, low JPI on its long links, near-zero manipulability at the task pose, and large root-sum-square hand error. For each index, name one design change it motivates. (9 marks)

<details><summary>Solution</summary>

Workspace (2 marks): trim total length toward the task reach (wasted reach, [[mechatronics/33-manipulator-performance-evaluation|lesson 33]] Q5 logic) or widen limits only where gaps matter. JPI (2 marks): shorten the low-JPI long links or widen their joint ranges. Manipulability (3 marks): move task poses (or link ratios) away from stretched/folded configurations — w near zero is a pose warning, fix the pose plan first. Error (2 marks): shorten/stiffen the largest-Jacobian-entry links and put the best encoders nearest the base.

**Revise:** [[mechatronics/33-manipulator-performance-evaluation|33 — Manipulator Performance Evaluation]].

</details>

## Question 4
### (a) A₂₁ value
<!-- q: exact id="c701a4f6" marks="8" answer="-9.81" tolerance="0.001" -->

A one-link arm has $m = 3\ \text{kg}$, $a = 1.5\ \text{m}$. In its linearised state matrix $A = [0\ 1; A_{21}\ 0]$, what is $A_{21} = -3g/(2a)$? (8 marks)

<details><summary>Solution</summary>

$A_{21} = -3 \times 9.81/(2 \times 1.5) = -29.43/3 = \mathbf{-9.81}$.

**Revise:** [[mechatronics/35-robot-dynamics|Robot Dynamics: Newton–Euler and Lagrangian]].

</details>

### (b) B₂ value
<!-- q: exact id="1714e375" marks="8" answer="0.444" sigfigs="3" -->

For the same arm, what is $B_2 = 3/(ma^2)$ (3 s.f.)? (8 marks)

<details><summary>Solution</summary>

$B_2 = 3/(3 \times 1.5^2) = 3/6.75 = \mathbf{0.444}$.

**Revise:** [[mechatronics/35-robot-dynamics|Robot Dynamics: Newton–Euler and Lagrangian]].

</details>

### (c) Method choice
<!-- q: open id="035f34ed" marks="9" -->

A 6-joint arm needs torques hundreds of times per second in a real-time controller, and separately its equations must be derived once for a design study. Which method (Newton–Euler or Lagrangian) for each job, and why? (9 marks)

<details><summary>Solution</summary>

Real-time: **Newton–Euler** (4 marks) — recursive forward/backward passes, each link once, $O(n)$ per evaluation, built for controllers. Design derivation: **Lagrangian** (3 marks) — scalar energies, systematic differentiation, whole equations at once, comfortable offline. Constraint handling note (2 marks): Lagrangian also suits constrained/multibody derivations cleanly; the Newton–Euler speed is its domain.

**Revise:** [[mechatronics/35-robot-dynamics|Robot Dynamics: Newton–Euler and Lagrangian]].

</details>

## Question 5
### (a) Closed-loop denominator
<!-- q: exact id="2afd0923" marks="8" answer="10" tolerance="0.01" -->

Unity negative feedback around $G(s) = 8/(s + 2)$ gives $C/R = G/(1 + G)$. Write it as a single fraction and state the constant term of its denominator. (8 marks)

<details><summary>Solution</summary>

$C/R = [8/(s+2)] / [1 + 8/(s+2)] = 8/(s + 10)$. Denominator constant $= \mathbf{10}$.

**Revise:** [[mechatronics/17-block-diagram-reduction|17 — Block Diagram Reduction]].

</details>

### (b) Reduction sketch
<!-- q: sketch id="282b7986" marks="9" -->

Draw and reduce this loop (constant gains): $R$ minus $C$ (unity feedback) through block $4$, then block $6$ in series, to give $C$. Give $C/R$. (9 marks)

<details><summary>Solution</summary>

![Block diagram with numbers: R minus C through block 4 then block 6 to C, unity feedback; C/R = 24/(1+24) = 0.96](images/model-mock3-bd.svg)

What to check:
- summing junction $R - C$ (unity feedback branch) (3 marks);
- blocks $4$ and $6$ in series forward (3 marks);
- $C/R = 24/(1 + 24) = \mathbf{0.96}$ (3 marks).

**Revise:** [[mechatronics/17-block-diagram-reduction|17 — Block Diagram Reduction]].

</details>

### (c) Signal method
<!-- q: open id="a4a54aff" marks="8" -->

State the signal method for reducing an arbitrary block diagram in five steps, and why it beats moving pick-off points past blocks. (8 marks)

<details><summary>Solution</summary>

Steps (5 marks, one each): name every summing-junction output; one equation per junction; write $C$ in named signals; eliminate all but $C, R$; divide and tidy. Beats moving pick-offs (3 marks): no compensating $G$ or $1/G$ blocks to misplace — junctions/pick-offs never move, algebra handles the tangles, exactly as eliminating $X_2$ did for two masses.

**Revise:** [[mechatronics/17-block-diagram-reduction|17 — Block Diagram Reduction]].

</details>

## Question 6
### (a) K-map literals
<!-- q: exact id="1f02cd74" marks="8" answer="2" tolerance="0.01" -->

$F(A,B,C,D) = \sum m(2,3,6,7)$. How many literals in its minimal term? (8 marks)

<details><summary>Solution</summary>

Minterms $0010, 0011, 0110, 0111$: $A = 0$ and $C = 1$ throughout (group of 4), so $F = A'C$: $\mathbf{2}$ literals.

**Revise:** [[mechatronics/20-karnaugh-maps|20 — Karnaugh Maps and Boolean Minimisation]].

</details>

### (b) Overlapped cycle time
<!-- q: exact id="ee5060f4" marks="8" answer="42" tolerance="0.01" -->

State durations are $12, 18, 9, 6\ \text{s}$ in sequence, with a permitted, interlock-earned $3\ \text{s}$ overlap. What is the cycle time in seconds? (8 marks)

<details><summary>Solution</summary>

Sequential sum $45\ \text{s}$; minus earned overlap $3\ \text{s}$: $\mathbf{42\ \text{s}}$.

**Revise:** [[mechatronics/28-supervisory-and-sequential-control|28 — Supervisory and Sequential Control]].

</details>

### (c) Local minima and compliance
<!-- q: open id="73f3bac2" marks="9" -->

Explain (i) why a potential-field robot can stall short of its goal, with two fixes, and (ii) why compliant control is used for contact tasks, naming what $K$ and $B$ each set. (9 marks)

<details><summary>Solution</summary>

(i) Attractive and repulsive forces cancel exactly (obstacle on the goal line): gradient zero off-goal = local minimum (3 marks); fixes: sideways/random nudge, vortex field, or global planning first (2 marks, any two). (ii) Position error on contact otherwise becomes unbounded force against a mis-modelled surface; impedance $F = K(x_d - x) + B(\dot{x}_d - \dot{x})$ caps force by programmed softness (2 marks): $K$ sets stiffness/softness, $B$ damping of approach (2 marks).

**Revise:** [[mechatronics/37-compliant-motion-and-obstacle-avoidance|37 — Compliant Motion and Obstacle Avoidance]].

</details>

## About this mock exam

Mock 3 of 3: standard 2-hour format as in Mocks 1–2 (no real SSG 415/515 format is held in the vault; none is claimed), leaning on the robotics core (Q1–Q4, Q6c) with block diagrams, logic and sequences revisited. Every number asserted in the wave-16 blocks of `mechatronics_models.py`, `mechatronics_robotics.py` and `mechatronics_logic.py`; fresh sketch pictures generated there.
