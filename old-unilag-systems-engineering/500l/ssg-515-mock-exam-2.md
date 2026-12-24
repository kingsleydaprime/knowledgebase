---
id: 7a9da05b-7204-43aa-9a6b-79844d5e6609
kind: exam
minutes: 120
choose: 4
---

# SSG 515 Mock Exam 2

This mock covers the whole SSG 515 course: numerical inverse kinematics, constrained and compliant motion, obstacle avoidance, grasping, parallel manipulators, robot dynamics, and redundancy, singularities and performance. Sit it closed book, on paper, in one go.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Take $g = 9.81\ \text{m/s}^2$. Show all working for calculations: method marks are in the steps, not only the final figure. Draw neat diagrams where a question asks for one. The app counts your best four questions. Worked answers open after you submit; mark long answers against them honestly.

## Question 1

A two-link arm has $l = (1.5, 1.0)\ \text{m}$ and is at $q = (0^\circ, 90^\circ)$, with the elbow angle measured from the first link. Its hand must move to $(1.3, 1.2)\ \text{m}$.

### (a) The Jacobian
<!-- q: open id="c4b2c65f" marks="4" -->

Find the hand position, the error vector, the Jacobian and its determinant at this pose. (4 marks)

<details><summary>Solution</summary>

From the x-axis, link 1 is at $0^\circ$ and link 2 is at $90^\circ$.

**Hand (1 mark).** $(1.5 + 0,\ 0 + 1.0) = \mathbf{(1.5,\ 1.0)\ \text{m}}$.

**Error (1 mark).** $\mathbf{e} = (1.3 - 1.5,\ 1.2 - 1.0) = \mathbf{(-0.2,\ 0.2)\ \text{m}}$.

**Jacobian (1 mark).** $J = \begin{bmatrix}-(0 + 1.0) & -1.0 \\ 1.5 + 0 & 0\end{bmatrix} = \begin{bmatrix}-1 & -1 \\ 1.5 & 0\end{bmatrix}$

**Determinant (1 mark).** $\det J = 0 + 1.5 = \mathbf{1.5}$. Check: $l_1l_2\sin 90^\circ = 1.5$.

**Revise:** [[mechatronics/31-numerical-inverse-kinematics|Numerical Methods for Inverse Kinematics]].

</details>

### (b) One Newton–Raphson step
<!-- q: open id="bfceac23" marks="5" -->

At this pose $J = \begin{bmatrix}-1 & -1 \\ 1.5 & 0\end{bmatrix}$ and the error is $\mathbf{e} = (-0.2, 0.2)\ \text{m}$. Carry out one Newton–Raphson step. Then find the new hand position and show that the error has fallen to about a twelfth of what it was. (5 marks)

<details><summary>Solution</summary>

**Inverse (1 mark).** $J^{-1} = \dfrac{1}{1.5}\begin{bmatrix}0 & 1 \\ -1.5 & -1\end{bmatrix}$

**Step (2 marks).**

$$\Delta\theta = J^{-1}\mathbf{e} = \frac{1}{1.5}\begin{bmatrix}0.2 \\ 0.3 - 0.2\end{bmatrix} = \mathbf{\begin{bmatrix}0.133 \\ 0.067\end{bmatrix}\ \text{rad}}$$

**New hand (1 mark).** Link 1 is now at 0.1333 rad and link 2 at $1.5708 + 0.1333 + 0.0667 = 1.7708$ rad, so

$$x = 1.5\cos 0.1333 + \cos 1.7708 = 1.288, \qquad y = 1.5\sin 0.1333 + \sin 1.7708 = 1.179$$

**Error (1 mark).** It was $\sqrt{0.2^2 + 0.2^2} = 0.283\ \text{m}$. It is now $\sqrt{0.012^2 + 0.021^2} = \mathbf{0.024\ \text{m}}$, about a twelfth.

**Revise:** [[mechatronics/31-numerical-inverse-kinematics|Numerical Methods for Inverse Kinematics]].

</details>

### (c) One damped step
<!-- q: open id="1bac5dad" marks="4" -->

With the same $J = \begin{bmatrix}-1 & -1 \\ 1.5 & 0\end{bmatrix}$ and $\mathbf{e} = (-0.2, 0.2)\ \text{m}$, find one damped least squares step with $\lambda = 0.5$. (4 marks)

<details><summary>Solution</summary>

$\Delta\theta = J^T(JJ^T + \lambda^2I)^{-1}\mathbf{e}$, with $\lambda^2 = 0.25$.

**Matrix (2 marks).** $JJ^T = \begin{bmatrix}2 & -1.5 \\ -1.5 & 2.25\end{bmatrix}$, so $JJ^T + 0.25I = \begin{bmatrix}2.25 & -1.5 \\ -1.5 & 2.5\end{bmatrix}$, with determinant $5.625 - 2.25 = 3.375$.

**Solve (1 mark).**

$$\mathbf{v} = \frac{1}{3.375}\begin{bmatrix}2.5 & 1.5 \\ 1.5 & 2.25\end{bmatrix}\begin{bmatrix}-0.2 \\ 0.2\end{bmatrix} = \begin{bmatrix}-0.0593 \\ 0.0444\end{bmatrix}$$

**Step (1 mark).** $\Delta\theta = J^T\mathbf{v} = (0.0593 + 0.0667,\ 0.0593) = \mathbf{(0.126,\ 0.059)\ \text{rad}}$.

**Revise:** [[mechatronics/31-numerical-inverse-kinematics|Numerical Methods for Inverse Kinematics]].

</details>

### (d) Which to trust
<!-- q: open id="3e8d4c75" marks="2" -->

For the same error, a damped least squares step is a little shorter than a Newton–Raphson step. What does the damping buy, and when does it matter most? (2 marks)

<details><summary>Solution</summary>

$JJ^T + \lambda^2I$ can always be inverted, so the step never blows up (1 mark). It matters most near a singular pose, where $\det J \to 0$ and the Newton–Raphson step becomes huge (1 mark).

**Revise:** [[mechatronics/31-numerical-inverse-kinematics|Numerical Methods for Inverse Kinematics]].

</details>

## Question 2

### (a) Choosing a pose within limits
<!-- q: sketch id="6dec5e9c" marks="6" -->

A two-link arm with $l = (2.0, 1.5)\ \text{m}$ must put its hand at $(1.5, 2.0)\ \text{m}$. Its limits are $0^\circ \le \theta_1 \le 60^\circ$ and $-120^\circ \le \theta_2 \le 120^\circ$. Find both inverse kinematics solutions, say which is allowed, and sketch both poses. (6 marks)

<details><summary>Solution</summary>

**Elbow (2 marks).** $d^2 = 1.5^2 + 2.0^2 = 6.25$, so

$$\cos\theta_2 = \frac{d^2 - l_1^2 - l_2^2}{2l_1l_2} = \frac{6.25 - 4 - 2.25}{6} = 0 \quad\Rightarrow\quad \theta_2 = \mathbf{\pm90^\circ}$$

**Shoulder (2 marks).** The target is at $\operatorname{atan2}(2.0, 1.5) = 53.1^\circ$, and the elbow bend turns link 1 away from it by $\operatorname{atan2}(l_2\sin 90^\circ,\ l_1 + l_2\cos 90^\circ) = \operatorname{atan2}(1.5, 2.0) = 36.9^\circ$. So:

- $\theta_2 = +90^\circ$: $\theta_1 = 53.1^\circ - 36.9^\circ = \mathbf{16.3^\circ}$
- $\theta_2 = -90^\circ$: $\theta_1 = 53.1^\circ + 36.9^\circ = \mathbf{90^\circ}$

(16.3° comes from the unrounded angles.)

**Limits (1 mark).** $(16.3^\circ, 90^\circ)$ is **allowed**. $(90^\circ, -90^\circ)$ is rejected, because $90^\circ > 60^\circ$.

**The drawing (1 mark).**

![The allowed pose with a low shoulder and the elbow out to the right, and the rejected pose with the upper arm vertical, both ending at (1.5, 2.0)](../../mechatronics/images/ssg515-m2-limits.svg)

**What to check in your drawing:**

- Both poses end at the same target.
- One has the elbow below and to the right of the line to the target, the other above and to the left.
- The rejected pose has link 1 straight up and link 2 level.

**Revise:** [[mechatronics/30-forward-and-inverse-kinematics|Forward and Inverse Kinematics]], [[mechatronics/37-compliant-motion-and-obstacle-avoidance|Compliant Motion and Obstacle Avoidance]].

</details>

### (b) Stuck in front of an obstacle
<!-- q: sketch id="17d82c0d" marks="6" -->

A robot moves along the x-axis from $(0, 0)$ to its goal at $(6, 0)\ \text{m}$, using a potential field with $k_a = 1$, $k_r = 4$ and $r_0 = 2.0\ \text{m}$. An obstacle is centred at $(3, 0)$, and $r$ is measured to its centre. The pull to the goal is $k_a \times$ (distance to goal), and the push from the obstacle is $\dfrac{k_r}{r^2}\left(\dfrac1r - \dfrac1{r_0}\right)$. (i) Find the total potential at $(2, 0)$. (ii) Find the pull and the push at $x = 2.0$ and at $x = 2.2$, and explain why the robot stops between them. (iii) Sketch the situation at the point where it stops. (iv) Give one way to free it. (6 marks)

<details><summary>Solution</summary>

**(i) (2 marks)** The goal is 4 m away and $r = 1$ m:

$$U = \tfrac12(1)(4)^2 + \tfrac42\left(\tfrac11 - \tfrac12\right)^2 = 8 + 0.5 = \mathbf{8.5}$$

**(ii) (2 marks)**

| $x$ (m) | $r$ (m) | Pull (N) | Push (N) | Moves |
| --- | --- | --- | --- | --- |
| 2.0 | 1.0 | 4.0 | 2.0 | forward |
| 2.2 | 0.8 | 3.8 | 4.69 | backward |

The net force changes from forward to backward, so somewhere between them it is zero. The robot stops there: a **local minimum**, short of the goal.

**(iii) (1 mark)**

![The robot on the straight line between start and goal, with equal arrows pulling it to the goal and pushing it back from the obstacle](../../mechatronics/images/ssg515-m2-stall.svg)

**What to check in your drawing:**

- The start, robot, obstacle and goal are all on one line, in that order.
- The pull points to the goal and the push points straight back.
- The two arrows are the same length.

**(iv) (1 mark for any one)** Nudge the robot sideways or at random when it stops short; add a rotational field round the obstacle; or plan a global path first and use the field only for local motion.

**Revise:** [[mechatronics/37-compliant-motion-and-obstacle-avoidance|Compliant Motion and Obstacle Avoidance]].

</details>

### (c) Touching a surface
<!-- q: open id="b4fcf3cd" marks="3" -->

A robot hand presses on a window under compliant control with $K = 250\ \text{N/m}$ and $B = 30\ \text{N·s/m}$. The position error is 0.02 m and the velocity error is 0.05 m/s. Find the contact force. Then explain what hybrid position/force control would do in this task. (3 marks)

<details><summary>Solution</summary>

**Force (2 marks).** $F = K(x_d - x) + B(\dot x_d - \dot x) = 250(0.02) + 30(0.05) = 5 + 1.5 = \mathbf{6.5\ \text{N}}$.

**Hybrid control (1 mark).** It controls force in the direction the hand touches, pressing on the glass, and position in the directions it moves, sliding across the glass.

**Revise:** [[mechatronics/37-compliant-motion-and-obstacle-avoidance|Compliant Motion and Obstacle Avoidance]].

</details>

## Question 3

### (a) How hard to squeeze
<!-- q: open id="15b3f841" marks="4" -->

Two fingers press a 1.2 kg object from exactly opposite sides, with $\mu = 0.5$ at each contact. Find the least normal force per finger that holds it up, and the force with a safety factor of 1.5. (4 marks)

<details><summary>Solution</summary>

**Weight (1 mark).** $W = 1.2 \times 9.81 = 11.77\ \text{N}$.

**Balance (2 marks).** Friction at the two contacts must carry the weight: $2\mu N \ge W$, so

$$N \ge \frac{W}{2\mu} = \frac{11.77}{2 \times 0.5} = \mathbf{11.8\ \text{N}}$$

**With the safety factor (1 mark).** $1.5 \times 11.77 = \mathbf{17.7\ \text{N}}$ per finger.

**Revise:** [[mechatronics/36-multi-fingered-grasping|Multi-Fingered Grasping]].

</details>

### (b) Force closure and form closure
<!-- q: sketch id="dc6f4759" marks="5" -->

With the aid of sketches, explain the difference between force closure and form closure in a plane. (5 marks)

<details><summary>Solution</summary>

**Force closure (1 mark).** The fingers can resist any outside force and torque by adjusting their contact forces while staying inside their friction cones.

**Form closure (1 mark).** The positions of the fingers alone trap the object, with no help from friction.

**How many contacts (1 mark).** In a plane, two opposite contacts with friction can give force closure. Form closure needs at least four frictionless contacts.

**The sketches (2 marks).**

![Left: two fingers pressing a block from opposite sides, with the line between them inside both friction cones. Right: four contacts, one on each side of a square, placed off centre so it can't turn either way](../../mechatronics/images/ssg515-m2-closure.svg)

**What to check in your drawing:**

- Force closure has two fingers exactly opposite each other, and the line joining them lies inside both friction cones.
- Form closure has at least four contacts, with at least one on each side.
- The form closure contacts are off centre. Four at the middles of the sides would let the square turn.

**Revise:** [[mechatronics/36-multi-fingered-grasping|Multi-Fingered Grasping]].

</details>

### (c) Quality of a grasp
<!-- q: open id="98485107" marks="4" -->

A hand presses with 10, 14 and 12 N at $P_1 = (0.12, 0.05)$, $P_2 = (-0.08, 0.06)$ and $P_3 = (0, -0.10)\ \text{m}$ from the object's centre. Find $Q = \sum r_iF_i$. The task needs $Q = 5.0\ \text{N·m}$. By what factor must all the forces grow? (4 marks)

<details><summary>Solution</summary>

**Distances (1 mark).** $r_1 = \sqrt{0.12^2 + 0.05^2} = 0.13$, $r_2 = \sqrt{0.08^2 + 0.06^2} = 0.10$ and $r_3 = 0.10\ \text{m}$.

**Quality (2 marks).** $Q = 10(0.13) + 14(0.10) + 12(0.10) = 1.3 + 1.4 + 1.2 = \mathbf{3.9\ \text{N·m}}$.

**Factor (1 mark).** $3.9 < 5.0$, so the grasp fails. $Q$ grows in step with the forces, so they must grow by $5.0/3.9 = \mathbf{1.28}$ times.

**Revise:** [[mechatronics/36-multi-fingered-grasping|Multi-Fingered Grasping]].

</details>

### (d) Dexterity
<!-- q: open id="23fb3a3b" marks="2" -->

What is the dexterity of a hand, and how is it measured? (2 marks)

<details><summary>Solution</summary>

Dexterity is how well the hand can move and turn an object while holding it (1 mark). It is measured with the manipulability index of the hand's Jacobian, $w = \sqrt{\det(JJ^T)}$: the larger it is, the more freely the fingers can move the object in every direction (1 mark).

**Revise:** [[mechatronics/36-multi-fingered-grasping|Multi-Fingered Grasping]].

</details>

## Question 4

A three-legged planar parallel manipulator has its base anchors at $B_1 = (0, 0)$, $B_2 = (1.0, 0)$ and $B_3 = (0.5, 0.866)\ \text{m}$. Its legs are $l = (1.1, 0.9, 0.8)\ \text{m}$, and each leg angle is measured from the x-direction at its own anchor.

### (a) Inverse kinematics
<!-- q: open id="132a2d15" marks="5" -->

Find the angle each leg needs to point at the target $(1.4, 1.6)\ \text{m}$. Which legs are long enough to reach it? (5 marks)

<details><summary>Solution</summary>

**Angles (3 marks).** $q_i = \operatorname{atan2}(y_d - B_{iy},\ x_d - B_{ix})$:

- $q_1 = \operatorname{atan2}(1.6, 1.4) = \mathbf{48.8^\circ}$
- $q_2 = \operatorname{atan2}(1.6, 0.4) = \mathbf{76.0^\circ}$
- $q_3 = \operatorname{atan2}(0.734, 0.9) = \mathbf{39.2^\circ}$

**Reach (2 marks).** The anchors are 2.13, 1.65 and 1.16 m from the target. The legs are 1.1, 0.9 and 0.8 m long, so **none** of them reaches it. The formula gives a direction only; reach has to be checked separately.

**Revise:** [[mechatronics/34-parallel-manipulators|Parallel Manipulators]].

</details>

### (b) Joint velocities
<!-- q: open id="00f537e2" marks="7" -->

The legs are now at $q = (45^\circ, 90^\circ, 20^\circ)$, and the platform must move at $\dot{\mathbf{x}} = (1.0, 0.5)\ \text{m/s}$. Find the minimum-norm joint velocities. (7 marks)

<details><summary>Solution</summary>

**Jacobian (2 marks).**

$$J = \begin{bmatrix}-0.778 & -0.900 & -0.274 \\ 0.778 & 0 & 0.752\end{bmatrix}$$

**$JJ^T$ (2 marks).**

$$JJ^T = \begin{bmatrix}1.490 & -0.811 \\ -0.811 & 1.170\end{bmatrix}, \qquad \det(JJ^T) = \mathbf{1.086}$$

**Solve $\mathbf{v} = (JJ^T)^{-1}\dot{\mathbf{x}}$ (1 mark).**

$$\mathbf{v} = \frac{1}{1.086}\begin{bmatrix}1.170 & 0.811 \\ 0.811 & 1.490\end{bmatrix}\begin{bmatrix}1.0 \\ 0.5\end{bmatrix} = \begin{bmatrix}1.451 \\ 1.432\end{bmatrix}$$

**$\dot{\mathbf{q}} = J^T\mathbf{v}$ (2 marks).**

- $\dot q_1 = 0.778(-1.451 + 1.432) = \mathbf{-0.014\ \text{rad/s}}$
- $\dot q_2 = -0.900(1.451) = \mathbf{-1.306\ \text{rad/s}}$
- $\dot q_3 = -0.274(1.451) + 0.752(1.432) = \mathbf{+0.680\ \text{rad/s}}$

Leg 1 hardly moves. Rounding may change its last digit.

**Revise:** [[mechatronics/34-parallel-manipulators|Parallel Manipulators]].

</details>

### (c) Serial or parallel
<!-- q: open id="051fb0e7" marks="3" -->

Give three differences between a serial and a parallel manipulator, including one about which kinematics is easy. (3 marks)

<details><summary>Solution</summary>

One mark each for three, one of them the first:

- In a serial arm, forward kinematics is easy and inverse is hard. In a parallel one it is the other way round.
- Serial joint angles add up along the chain. Parallel leg angles are independent.
- A parallel manipulator is stiffer and faster, because its legs share the load. A serial arm has the larger workspace.
- A parallel manipulator has a second type of singularity, where the platform can move with its actuators locked.

**Revise:** [[mechatronics/29-serial-and-parallel-manipulators|Serial and Parallel Manipulators]], [[mechatronics/34-parallel-manipulators|Parallel Manipulators]].

</details>

## Question 5

A two-link arm moves in a vertical plane. Both links are 1 m long and have a mass of 1 kg, $q_1$ is measured from the horizontal, and $q_2$ from the line of link 1. Its equations of motion are

$$\tau_1 = (1.7 + \cos q_2)\ddot q_1 + (0.35 + 0.5\cos q_2)\ddot q_2 - 0.5\sin q_2\,(2\dot q_1\dot q_2 + \dot q_2^2) + 1.5g\cos q_1 + 0.5g\cos(q_1 + q_2)$$

$$\tau_2 = (0.35 + 0.5\cos q_2)\ddot q_1 + 0.35\,\ddot q_2 + 0.5\sin q_2\,\dot q_1^2 + 0.5g\cos(q_1 + q_2)$$

### (a) Reading the equations
<!-- q: open id="256268f3" marks="3" -->

The general form is $\boldsymbol\tau = M(q)\ddot q + C(q, \dot q)\dot q + g(q)$. Say what each of the three parts means, and pick out one term of each from the equation for $\tau_1$. (3 marks)

<details><summary>Solution</summary>

One mark each:

- **Inertia**, $M(q)\ddot q$: the torque needed to accelerate the links, such as $(1.7 + \cos q_2)\ddot q_1$.
- **Coupling**, $C(q, \dot q)\dot q$: Coriolis and centrifugal effects, where one link's motion tugs on the other, such as $-0.5\sin q_2\,\dot q_2^2$.
- **Gravity**, $g(q)$: the torque needed to hold the links up, such as $1.5g\cos q_1$.

**Revise:** [[mechatronics/35-robot-dynamics|Robot Dynamics: Newton–Euler and Lagrangian]].

</details>

### (b) Still, then moving
<!-- q: open id="05ea493c" marks="5" -->

The arm is at $q = (0^\circ, 90^\circ)$. Find both torques (i) when it is held still, and (ii) when $\dot q = (1, 2)\ \text{rad/s}$ and $\ddot q = (0, 0)$. (5 marks)

<details><summary>Solution</summary>

Here $\cos q_1 = 1$, $\cos(q_1 + q_2) = \cos 90^\circ = 0$ and $\sin q_2 = 1$.

**(i) Still (2 marks).** Only gravity is left: $\tau_1 = 1.5(9.81) = \mathbf{14.7\ \text{N·m}}$ and $\tau_2 = \mathbf{0}$. The forearm stands straight above the elbow, so its weight has no lever arm there.

**(ii) Moving (3 marks).** Add the coupling terms:

$$\tau_1 = 14.715 - 0.5\left(2(1)(2) + 2^2\right) = 14.715 - 4 = \mathbf{10.7\ \text{N·m}}$$

$$\tau_2 = 0.5(1)(1)^2 = \mathbf{0.5\ \text{N·m}}$$

**Revise:** [[mechatronics/35-robot-dynamics|Robot Dynamics: Newton–Euler and Lagrangian]].

</details>

### (c) A one-link arm in state space
<!-- q: open id="ba162349" marks="4" -->

A one-link arm obeys $\tau = \tfrac13ma^2\ddot\theta + \tfrac12mga\sin\theta$, with $m = 2\ \text{kg}$, $a = 1.5\ \text{m}$ and $\theta$ measured from hanging down. With $x_1 = \theta$ and $x_2 = \dot\theta$, write its two state equations and linearise them about $\theta = 0$. Then find the angle at which a steady torque of 1.0 N·m holds it. (4 marks)

<details><summary>Solution</summary>

**State equations (1 mark).** $\dot x_1 = x_2$ and $\dot x_2 = -\dfrac{3g}{2a}\sin x_1 + \dfrac{3}{ma^2}\tau$.

**Linearise (2 marks).** With $\sin x_1 \approx x_1$, $\dfrac{3g}{2a} = \dfrac{29.43}{3} = 9.81$ and $\dfrac{3}{ma^2} = \dfrac{3}{4.5} = 0.667$:

$$\dot x_1 = x_2, \qquad \dot x_2 = -9.81x_1 + 0.667\tau$$

**Held still (1 mark).** $\dot x_2 = 0$ gives $x_1 = 0.667(1.0)/9.81 = \mathbf{0.068\ \text{rad}}$, about $3.9^\circ$. That is small, so the linear model is a fair one to use.

**Revise:** [[mechatronics/35-robot-dynamics|Robot Dynamics: Newton–Euler and Lagrangian]].

</details>

### (d) Newton–Euler
<!-- q: open id="886c5829" marks="3" -->

Describe the two passes of the Newton–Euler method, and say why real-time controllers use it. (3 marks)

<details><summary>Solution</summary>

**Forward pass (1 mark).** From the base to the tip, find each link's velocity and acceleration from the link before it.

**Backward pass (1 mark).** From the tip to the base, find the force and torque each joint must supply.

**Why (1 mark).** Each pass visits each link once, so it is fast enough to run hundreds of times a second.

**Revise:** [[mechatronics/35-robot-dynamics|Robot Dynamics: Newton–Euler and Lagrangian]].

</details>

## Question 6

### (a) Types of singularity
<!-- q: open id="6adc7bcf" marks="4" -->

Name and describe the four types of singularity of a serial manipulator. (4 marks)

<details><summary>Solution</summary>

One mark each:

- **Wrist:** two wrist axes line up, so the wrist loses a rotation.
- **Arm:** the elbow is fully stretched or fully folded, so the hand can't move along the arm.
- **Base:** the target is directly above the base, where turning the base doesn't move the hand.
- **Elbow:** other joint alignments that remove a direction of motion.

**Revise:** [[mechatronics/32-redundancy-and-singularities|Redundancy and Singularities]].

</details>

### (b) The manipulability curve
<!-- q: sketch id="e814c62c" marks="5" -->

A two-link arm has $l_1 = 1.6\ \text{m}$ and $l_2 = 1.25\ \text{m}$. Sketch its manipulability $w$ against the elbow angle from $0^\circ$ to $180^\circ$. Mark the values at $30^\circ$, $90^\circ$ and $150^\circ$ and the singular poses. Over what range of elbow angles is $w$ at least 1.0? (5 marks)

<details><summary>Solution</summary>

$w = l_1l_2|\sin\theta_2| = 2.0|\sin\theta_2|$ (1 mark).

**Values (1 mark).** $w(30^\circ) = \mathbf{1.0}$, $w(90^\circ) = \mathbf{2.0}$ and $w(150^\circ) = \mathbf{1.0}\ \text{m}^2$.

**Range (1 mark).** $w \ge 1.0$ from $\mathbf{30^\circ}$ to $\mathbf{150^\circ}$.

**The drawing (2 marks).**

![Half a sine wave: zero at 0 degrees (stretched), 1.0 at 30 degrees, a peak of 2.0 at 90 degrees, 1.0 at 150 degrees and zero at 180 degrees (folded)](../../mechatronics/images/ssg515-m2-curve.svg)

**What to check in your drawing:**

- It is zero at $0^\circ$ (stretched) and $180^\circ$ (folded), and both are marked singular.
- It has one peak, 2.0, at $90^\circ$.
- It is symmetric about $90^\circ$.

**Revise:** [[mechatronics/32-redundancy-and-singularities|Redundancy and Singularities]].

</details>

### (c) Joint performance index
<!-- q: open id="173cb147" marks="3" -->

Three joints have ranges of $160^\circ$, $90^\circ$ and $150^\circ$ on links of 0.8, 0.5 and 0.6 m. Rank them by joint performance index, highest first. (3 marks)

<details><summary>Solution</summary>

$\text{JPI} = \text{range}/\text{length}$ (2 marks):

- Joint 1: $160/0.8 = 200$
- Joint 2: $90/0.5 = 180$
- Joint 3: $150/0.6 = 250$ degrees per metre

Ranking: **joint 3, joint 1, joint 2** (1 mark).

**Revise:** [[mechatronics/33-manipulator-performance-evaluation|Manipulator Performance Evaluation]].

</details>

### (d) Optimising with the spare joints
<!-- q: open id="2bd59d81" marks="3" -->

A redundant arm can reach its target in infinitely many ways. Write the optimisation problem that keeps its joints close to a comfortable pose $q_0$ while the hand does its job. State one other quantity that could be optimised instead. (3 marks)

<details><summary>Solution</summary>

$$\min\ C = \lVert q - q_0\rVert^2 \quad\text{subject to}\quad J(q)\dot q = \dot x_d$$

One mark for the cost, and one for the condition that the hand follows its task. Another quantity (1 mark): the manipulability $w$, to be made as large as possible, or the energy or torque used, to be made as small as possible.

**Revise:** [[mechatronics/32-redundancy-and-singularities|Redundancy and Singularities]].

</details>

## About this mock exam

No whole SSG 515 past paper is held in this vault. The format (2 hours, any four of six, 15 marks each) follows other 500 Level Systems Engineering papers, such as SSG 518 and SSG 535, and isn't confirmed for SSG 515. Question 4 (b) follows a past exam question worked in the lessons, with new numbers, and the rest are ours. Every topic in the course outline is tested at least once. Every number is asserted in `scripts/diagrams/mechatronics_ssg515.py` (`checks_mock2`), which also draws the answer pictures.
