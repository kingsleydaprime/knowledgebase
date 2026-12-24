---
id: 10cdb9f7-1b3a-49a1-8c74-cecb895981a0
kind: exam
minutes: 120
choose: 4
---

# SSG 515 Mock Exam 3

This mock covers the whole SSG 515 course: numerical inverse kinematics, performance and optimisation, singularities and redundancy, parallel manipulators, robot dynamics, grasping, obstacles, and constrained and compliant motion. Sit it closed book, on paper, in one go.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Take $g = 9.81\ \text{m/s}^2$. Show all working for calculations: method marks are in the steps, not only the final figure. Draw neat diagrams where a question asks for one. The app counts your best four questions. Worked answers open after you submit; mark long answers against them honestly.

## Question 1

A planar arm has three 1 m links and is at $q = (0^\circ, 90^\circ, 0^\circ)$, with each angle measured from the link before it. Its hand must move to $(0.8, 2.2)\ \text{m}$.

### (a) The Jacobian
<!-- q: open id="272b3833" marks="4" -->

Find the hand position, the error vector and the Jacobian at this pose. (4 marks)

<details><summary>Solution</summary>

From the x-axis, the links are at $0^\circ$, $90^\circ$ and $90^\circ$ (1 mark).

**Hand (1 mark).** $(1 + 0 + 0,\ 0 + 1 + 1) = \mathbf{(1,\ 2)\ \text{m}}$, so the error is $\mathbf{e} = \mathbf{(-0.2,\ 0.2)\ \text{m}}$.

**Jacobian (2 marks).** Column $k$ adds up the links from joint $k$ onwards:

$$J = \begin{bmatrix}-(0 + 1 + 1) & -(1 + 1) & -1 \\ 1 + 0 + 0 & 0 & 0\end{bmatrix} = \begin{bmatrix}-2 & -2 & -1 \\ 1 & 0 & 0\end{bmatrix}$$

**Revise:** [[mechatronics/31-numerical-inverse-kinematics|Numerical Methods for Inverse Kinematics]].

</details>

### (b) One pseudoinverse step
<!-- q: open id="5517ddab" marks="6" -->

At this pose $J = \begin{bmatrix}-2 & -2 & -1 \\ 1 & 0 & 0\end{bmatrix}$ and $\mathbf{e} = (-0.2, 0.2)\ \text{m}$. Find the joint step $\Delta q = J^T(JJ^T)^{-1}\mathbf{e}$, and check that $J\Delta q = \mathbf{e}$. (6 marks)

<details><summary>Solution</summary>

**$JJ^T$ and its inverse (2 marks).**

$$JJ^T = \begin{bmatrix}9 & -2 \\ -2 & 1\end{bmatrix}, \qquad \det = 5, \qquad (JJ^T)^{-1} = \frac15\begin{bmatrix}1 & 2 \\ 2 & 9\end{bmatrix}$$

**Solve (1 mark).** $\mathbf{v} = \tfrac15(-0.2 + 0.4,\ -0.4 + 1.8) = (0.04,\ 0.28)$.

**Step (2 marks).**

$$\Delta q = J^T\mathbf{v} = \begin{bmatrix}-0.08 + 0.28 \\ -0.08 \\ -0.04\end{bmatrix} = \mathbf{\begin{bmatrix}0.20 \\ -0.08 \\ -0.04\end{bmatrix}\ \text{rad}}$$

**Check (1 mark).** $J\Delta q = (-0.4 + 0.16 + 0.04,\ 0.2) = (-0.2,\ 0.2) = \mathbf{e}$.

**Revise:** [[mechatronics/31-numerical-inverse-kinematics|Numerical Methods for Inverse Kinematics]].

</details>

### (c) The hand after the step
<!-- q: open id="e7592159" marks="3" -->

The first step from $q = (0, 1.5708, 0)$ rad is $\Delta q = (0.20, -0.08, -0.04)$ rad. Find the new hand position and the error that is left. Why isn't the error zero? (3 marks)

<details><summary>Solution</summary>

**New hand (1 mark).** From the x-axis, the links are now at 0.200, 1.6908 and 1.6508 rad:

$$x = \cos 0.2 + \cos 1.6908 + \cos 1.6508 = \mathbf{0.780}, \qquad y = \sin 0.2 + \sin 1.6908 + \sin 1.6508 = \mathbf{2.188\ \text{m}}$$

**Error (1 mark).** $\sqrt{(0.8 - 0.780)^2 + (2.2 - 2.188)^2} = \mathbf{0.023\ \text{m}}$, down from 0.283 m.

**Why (1 mark).** $\Delta\mathbf{x} \approx J\Delta q$ is a straight-line approximation, but the hand moves along curves. That is why the method repeats.

**Revise:** [[mechatronics/31-numerical-inverse-kinematics|Numerical Methods for Inverse Kinematics]].

</details>

### (d) A bad starting pose
<!-- q: open id="5c5a3ed8" marks="2" -->

What goes wrong if the pseudoinverse method starts from $q = (0, 0, 0)$ on a three-link planar arm, and what is the usual fix? (2 marks)

<details><summary>Solution</summary>

The arm is straight, the top row of $J$ is all zeros, and $\det(JJ^T) = 0$, so $JJ^T$ can't be inverted (1 mark). Start from a slightly bent pose instead, such as $q = (0.1, 0.1, 0.1)$ rad (1 mark).

**Revise:** [[mechatronics/31-numerical-inverse-kinematics|Numerical Methods for Inverse Kinematics]].

</details>

## Question 2

A planar arm has links $l = (1.2, 1.0, 0.6)\ \text{m}$. In this question each angle is measured from the horizontal, not from the link before.

### (a) Workspace area
<!-- q: open id="a2c4eef0" marks="4" -->

Every angle can be anything from $0^\circ$ to $180^\circ$. Find an upper bound on the workspace area. A student estimates the area by picking random joint angles and counting the squares the hand lands in. Why does this give too small an answer? (4 marks)

<details><summary>Solution</summary>

**Bound (2 marks).** $R_{\max} = 1.2 + 1.0 + 0.6 = 2.8\ \text{m}$, and the hand stays in the upper half-disc: $\tfrac12\pi(2.8)^2 = \mathbf{12.3\ \text{m}^2}$.

**Too small (2 marks).** The hand only gets near the outer edge when all the links line up, and random angles almost never do that. So the squares near the rim are missed.

**Revise:** [[mechatronics/33-manipulator-performance-evaluation|Manipulator Performance Evaluation]].

</details>

### (b) Joint performance index
<!-- q: open id="fc7293dc" marks="3" -->

The three joints have ranges of $180^\circ$, $170^\circ$ and $120^\circ$, in link order. Rank them by joint performance index, highest first. (3 marks)

<details><summary>Solution</summary>

$\text{JPI} = \text{range}/\text{length}$ (2 marks):

- Joint 1: $180/1.2 = 150$
- Joint 2: $170/1.0 = 170$
- Joint 3: $120/0.6 = 200$ degrees per metre

Ranking: **joint 3, joint 2, joint 1** (1 mark). The joint with the largest range comes last, because its link is the longest.

**Revise:** [[mechatronics/33-manipulator-performance-evaluation|Manipulator Performance Evaluation]].

</details>

### (c) Manipulability and error
<!-- q: open id="e476c8b7" marks="8" -->

The arm is at $q = (120^\circ, 45^\circ, 0^\circ)$, and each joint may be wrong by 0.01 rad, independently. Find the Jacobian, the manipulability, and the root-sum-square and worst-case hand errors in $x$ and in $y$. (8 marks)

<details><summary>Solution</summary>

**Jacobian (2 marks).** One column per link, $(-l_i\sin q_i,\ l_i\cos q_i)$:

$$J = \begin{bmatrix}-1.039 & -0.707 & 0 \\ -0.600 & 0.707 & 0.600\end{bmatrix}$$

**Manipulability (3 marks).**

$$JJ^T = \begin{bmatrix}1.580 & 0.124 \\ 0.124 & 1.220\end{bmatrix}, \qquad \det(JJ^T) = 1.912, \qquad w = \sqrt{1.912} = \mathbf{1.383}$$

**Root-sum-square (2 marks).** The sums of squares are already on the diagonal of $JJ^T$:

$$\delta x = 0.01\sqrt{1.580} = \mathbf{0.0126\ \text{m}}, \qquad \delta y = 0.01\sqrt{1.220} = \mathbf{0.0110\ \text{m}}$$

**Worst case (1 mark).** $\delta x = 0.01(1.039 + 0.707) = \mathbf{0.0175\ \text{m}}$ and $\delta y = 0.01(0.600 + 0.707 + 0.600) = \mathbf{0.0191\ \text{m}}$.

**Revise:** [[mechatronics/33-manipulator-performance-evaluation|Manipulator Performance Evaluation]].

</details>

## Question 3

### (a) A stretched arm
<!-- q: open id="df1931b9" marks="5" -->

A three-link planar arm has $l = (1.0, 0.6, 0.4)\ \text{m}$ and is stretched straight up: $q = (90^\circ, 0^\circ, 0^\circ)$, each angle measured from the link before. Find its Jacobian, show that the pose is singular, and say which way the hand can't move. (5 marks)

<details><summary>Solution</summary>

**Jacobian (2 marks).** Every link is at $90^\circ$ from the x-axis, so every sine is 1 and every cosine is 0:

$$J = \begin{bmatrix}-2.0 & -1.0 & -0.4 \\ 0 & 0 & 0\end{bmatrix}$$

**Singular (2 marks).** $JJ^T = \begin{bmatrix}5.16 & 0 \\ 0 & 0\end{bmatrix}$, so $\det(JJ^T) = \mathbf{0}$. The Jacobian has rank 1.

**Direction (1 mark).** The $y$ row is all zeros, so the hand can't move **up or down**, along the arm. It can only move sideways.

**Revise:** [[mechatronics/32-redundancy-and-singularities|Redundancy and Singularities]].

</details>

### (b) Drifting to a comfortable pose
<!-- q: open id="cf9b73a8" marks="6" -->

A redundant arm is at $q = (0.9, 0.1, 0.6)\ \text{rad}$, and its comfortable pose is $q_0 = (0.6, 0.4, 0.6)\ \text{rad}$. At this pose $J = \begin{bmatrix}-1 & -1 & 0 \\ 0 & 1 & 1\end{bmatrix}$. Take the cost $C = \lVert q - q_0\rVert^2$ and $z = -0.5\nabla C$. Find $z$, then project it into the null space of $J$, and check that the hand doesn't move. (6 marks)

<details><summary>Solution</summary>

**Gradient (1 mark).** $\nabla C = 2(q - q_0) = 2(0.3,\ -0.3,\ 0) = (0.6,\ -0.6,\ 0)$.

**$z$ (1 mark).** $z = -0.5\nabla C = \mathbf{(-0.3,\ 0.3,\ 0)}$.

**The part that moves the hand (2 marks).** $Jz = (0,\ 0.3)$ and

$$(JJ^T)^{-1} = \begin{bmatrix}2 & -1 \\ -1 & 2\end{bmatrix}^{-1} = \frac13\begin{bmatrix}2 & 1 \\ 1 & 2\end{bmatrix}$$

so $\mathbf{v} = (0.1,\ 0.2)$ and $J^+Jz = J^T\mathbf{v} = (-0.1,\ 0.1,\ 0.2)$.

**Projection (1 mark).** $z - J^+Jz = \mathbf{(-0.2,\ 0.2,\ -0.2)}$.

**Check (1 mark).** $J(-0.2, 0.2, -0.2) = (0.2 - 0.2,\ 0.2 - 0.2) = (0, 0)$. Joints 1 and 2 drift towards $q_0$, joint 3 makes room for them, and the hand stays still.

**Revise:** [[mechatronics/32-redundancy-and-singularities|Redundancy and Singularities]].

</details>

### (c) Staying out of trouble
<!-- q: open id="76fcfc74" marks="4" -->

Give two effects of a singularity on a working robot, and two ways to handle singularities. (4 marks)

<details><summary>Solution</summary>

**Effects (2 marks, one each for any two).** The hand can't move in some direction; the joint speeds needed become enormous; and motors driven to their limits give jerky motion and wear.

**Ways (2 marks, one each for any two).** Plan the path around singular regions; use spare joints, through the null space, to climb towards higher manipulability; use damped least squares, so that the step stays finite.

**Revise:** [[mechatronics/32-redundancy-and-singularities|Redundancy and Singularities]].

</details>

## Question 4

A three-legged planar parallel manipulator has its base anchors at $B_1 = (0, 0)$, $B_2 = (1.0, 0)$ and $B_3 = (0.5, 0.866)\ \text{m}$. Its legs are $l = (0.9, 1.0, 0.8)\ \text{m}$ at $q = (50^\circ, 110^\circ, -20^\circ)$, each measured from the x-direction at its own anchor. The platform position is taken as the centroid of the three leg tips.

### (a) Draw the pose
<!-- q: sketch id="19ecc7bb" marks="6" -->

Find the three leg tips and the platform position, and sketch the manipulator. (6 marks)

<details><summary>Solution</summary>

**Tips (3 marks).** Each is its anchor plus $l_i(\cos q_i, \sin q_i)$:

- Leg 1: $(0.9\cos 50^\circ,\ 0.9\sin 50^\circ) = (0.579,\ 0.689)$
- Leg 2: $(1 + \cos 110^\circ,\ \sin 110^\circ) = (0.658,\ 0.940)$
- Leg 3: $(0.5 + 0.8\cos 20^\circ,\ 0.866 - 0.8\sin 20^\circ) = (1.252,\ 0.592)$

**Platform (1 mark).** The average is $\mathbf{(0.829,\ 0.741)\ \text{m}}$.

**The drawing (2 marks).**

![Leg 1 leaning right from the origin, leg 2 leaning left from (1, 0), and leg 3 sloping down to the right from (0.5, 0.866), with the centroid of the three tips marked](../../mechatronics/images/ssg515-m3-legs.svg)

**What to check in your drawing:**

- The three anchors make a triangle with two at the bottom and one on top.
- Leg 1 leans right, leg 2 leans left, and leg 3 slopes down to the right.
- The platform point is the centre of the three tips, not of the anchors.

**Revise:** [[mechatronics/34-parallel-manipulators|Parallel Manipulators]].

</details>

### (b) Joint velocities
<!-- q: open id="ff6950b0" marks="7" -->

The platform must move at $\dot{\mathbf{x}} = (0.5, 1.0)\ \text{m/s}$. Find the minimum-norm joint velocities. (7 marks)

<details><summary>Solution</summary>

**Jacobian (2 marks).**

$$J = \begin{bmatrix}-0.689 & -0.940 & 0.274 \\ 0.579 & -0.342 & 0.752\end{bmatrix}$$

**$JJ^T$ (2 marks).**

$$JJ^T = \begin{bmatrix}1.433 & 0.128 \\ 0.128 & 1.017\end{bmatrix}, \qquad \det(JJ^T) = \mathbf{1.441}$$

**Solve $\mathbf{v} = (JJ^T)^{-1}\dot{\mathbf{x}}$ (1 mark).**

$$\mathbf{v} = \frac{1}{1.441}\begin{bmatrix}1.017 & -0.128 \\ -0.128 & 1.433\end{bmatrix}\begin{bmatrix}0.5 \\ 1.0\end{bmatrix} = \begin{bmatrix}0.264 \\ 0.950\end{bmatrix}$$

**$\dot{\mathbf{q}} = J^T\mathbf{v}$ (2 marks).**

- $\dot q_1 = -0.689(0.264) + 0.579(0.950) = \mathbf{+0.368\ \text{rad/s}}$
- $\dot q_2 = -0.940(0.264) - 0.342(0.950) = \mathbf{-0.573\ \text{rad/s}}$
- $\dot q_3 = 0.274(0.264) + 0.752(0.950) = \mathbf{+0.787\ \text{rad/s}}$

**Revise:** [[mechatronics/34-parallel-manipulators|Parallel Manipulators]].

</details>

### (c) What the model leaves out
<!-- q: open id="d2d27dc0" marks="2" -->

State two ways in which a real planar parallel robot differs from this simple model. (2 marks)

<details><summary>Solution</summary>

One mark each for any two:

- Each real leg has two links with a passive joint between them, not one rigid link.
- The legs are pinned to a rigid platform, so they always meet it. Here the platform is only the average of three separate tips.
- The platform is only where every leg can reach at once. Here the legs may only point at the target.

**Revise:** [[mechatronics/34-parallel-manipulators|Parallel Manipulators]].

</details>

## Question 5

### (a) Torque at an instant
<!-- q: open id="37739a24" marks="4" -->

A one-link arm obeys $\tau = \tfrac13ma^2\ddot\theta + \tfrac12mga\sin\theta$, with $m = 2.5\ \text{kg}$ and $a = 1.2\ \text{m}$. Find the torque when $\theta = 40^\circ$ and $\ddot\theta = 2\ \text{rad/s}^2$. Which term is larger? (4 marks)

<details><summary>Solution</summary>

**Inertia (1 mark).** $\tfrac13(2.5)(1.2)^2(2) = 2.40\ \text{N·m}$.

**Gravity (2 marks).** $\tfrac12(2.5)(9.81)(1.2)\sin 40^\circ = 14.715 \times 0.643 = 9.46\ \text{N·m}$.

**Total (1 mark).** $\tau = 2.40 + 9.46 = \mathbf{11.9\ \text{N·m}}$. Gravity is the larger term, about four times the inertia term.

**Revise:** [[mechatronics/35-robot-dynamics|Robot Dynamics: Newton–Euler and Lagrangian]].

</details>

### (b) Holding a load
<!-- q: sketch id="ffdddaa5" marks="5" -->

A two-link arm with $l = (1.0, 0.8)\ \text{m}$ is at $q = (30^\circ, -30^\circ)$, with the elbow angle measured from the first link. Its hand pushes up with 20 N. Use $\boldsymbol\tau = J^T\mathbf{F}$ to find the joint torques, and check them with a sketch of the lever arms. (5 marks)

<details><summary>Solution</summary>

**Jacobian (2 marks).** From the x-axis, link 1 is at $30^\circ$ and link 2 is level:

$$J = \begin{bmatrix}-0.5 & 0 \\ 1.666 & 0.8\end{bmatrix}$$

**Torques (1 mark).** $\boldsymbol\tau = J^T\mathbf{F}$ with $\mathbf{F} = (0, 20)$:

$$\tau_1 = 1.666(20) = \mathbf{33.3\ \text{N·m}}, \qquad \tau_2 = 0.8(20) = \mathbf{16.0\ \text{N·m}}$$

**The sketch (2 marks).** A torque is the force times its sideways distance from the joint: 1.666 m from the shoulder and 0.8 m from the elbow, the same numbers.

![The upper arm at 30 degrees and the forearm level, with the upward force 1.666 m to the side of the shoulder and 0.8 m to the side of the elbow](../../mechatronics/images/ssg515-m3-lever.svg)

**What to check in your drawing:**

- The upper arm slopes up and the forearm is level.
- The force points straight up at the hand.
- Both lever arms are measured sideways, at right angles to the force.

**Revise:** [[mechatronics/35-robot-dynamics|Robot Dynamics: Newton–Euler and Lagrangian]].

</details>

### (c) When the linear model fails
<!-- q: open id="87bca6d5" marks="3" -->

A one-link arm with $a = 0.6\ \text{m}$ swings freely about its hanging position. Its linear model is $\ddot\theta = -\dfrac{3g}{2a}\theta$. Find its natural frequency and its period. How does the real arm differ when it is let go from $60^\circ$? (3 marks)

<details><summary>Solution</summary>

**Frequency (1 mark).** $\omega_n = \sqrt{\dfrac{3 \times 9.81}{1.2}} = \sqrt{24.525} = \mathbf{4.95\ \text{rad/s}}$.

**Period (1 mark).** $T = 2\pi/\omega_n = \mathbf{1.27\ \text{s}}$.

**At $60^\circ$ (1 mark).** $\sin\theta$ is smaller than $\theta$, so gravity pulls the real arm back less strongly than the linear model says. It swings more slowly, with a longer period.

**Revise:** [[mechatronics/35-robot-dynamics|Robot Dynamics: Newton–Euler and Lagrangian]].

</details>

### (d) Why dynamics is hard
<!-- q: open id="8e56e846" marks="3" -->

State three challenges of using a dynamic model to control a real robot. (3 marks)

<details><summary>Solution</summary>

One mark each for any three:

- The equations must be worked out hundreds of times a second.
- Friction and bending links are hard to model.
- The true masses and inertias are rarely known exactly.
- The model has to fit inside the controller's loop.

**Revise:** [[mechatronics/35-robot-dynamics|Robot Dynamics: Newton–Euler and Lagrangian]].

</details>

## Question 6

### (a) Will the hand hold it?
<!-- q: open id="a712ab75" marks="5" -->

Three fingers press with 9, 12 and 10 N at 0.04, 0.05 and 0.03 m from the hand's centre. (i) Find the total finger torque, taking each force at right angles to its radius, and compare it with a threshold of 1.5 N·m. (ii) The object weighs 2.4 kg and is gripped 0.05 m from its centre of mass. Find the extra torque this puts on the fingers. (iii) Suggest one way to make the grasp stronger, and say where the fingers should go for good dexterity. (5 marks)

<details><summary>Solution</summary>

**(i) (2 marks)** $\sum\tau_i = 9(0.04) + 12(0.05) + 10(0.03) = 0.36 + 0.60 + 0.30 = \mathbf{1.26\ \text{N·m}}$. This is below 1.5, so the grasp **fails** the test.

**(ii) (1 mark)** $W = 2.4 \times 9.81 = 23.5\ \text{N}$, so the extra torque is $Wd = 23.5 \times 0.05 = \mathbf{1.18\ \text{N·m}}$.

**(iii) (2 marks)** *Stronger* (1 mark for any one): grip at the centre of mass, so that the extra torque vanishes; move the fingers further from the hand's centre; or press at least $1.5/1.26 = 1.19$ times as hard. *Dexterity* (1 mark): spread the fingers around the object, not bunched together or in a line.

**Revise:** [[mechatronics/36-multi-fingered-grasping|Multi-Fingered Grasping]].

</details>

### (b) Inside the obstacle's zone
<!-- q: open id="a233961a" marks="4" -->

A robot at $(3.6, 4.8)\ \text{m}$ is heading for a goal at $(0, 0)$. An obstacle of radius 1.2 m is centred at $(3, 4)$, with $k_r = 50$, $r_0 = 2.0\ \text{m}$, and $r$ measured to its centre. Find the repulsive potential at the robot. Is the robot clear of the obstacle, and which way does the field push it? (4 marks)

<details><summary>Solution</summary>

**Distance (1 mark).** $r = \sqrt{0.6^2 + 0.8^2} = 1.0\ \text{m}$, which is inside $r_0$.

**Potential (1 mark).** $U_{rep} = \tfrac{50}{2}\left(\tfrac11 - \tfrac12\right)^2 = 25(0.25) = \mathbf{6.25}$.

**Clear? (1 mark)** No. $1.0 < 1.2$, so the robot is already **inside** the obstacle's outline.

**Push (1 mark).** Straight away from the centre, in the direction $(0.6, 0.8)$. That is directly away from the goal, so the robot must back off and go round.

**Revise:** [[mechatronics/37-compliant-motion-and-obstacle-avoidance|Compliant Motion and Obstacle Avoidance]].

</details>

### (c) Soft and stiff contact
<!-- q: sketch id="84790f99" marks="4" -->

A robot wipes a table that is 0.02 m higher than its model says, with a velocity error of 0.1 m/s and $B = 15\ \text{N·s/m}$. Find the contact force for $K = 300$ and for $K = 3000\ \text{N/m}$. Which would you choose? Sketch the spring and damper that this controller imitates. (4 marks)

<details><summary>Solution</summary>

$F = K(x_d - x) + B(\dot x_d - \dot x)$ (2 marks for both forces):

- Soft: $300(0.02) + 15(0.1) = 6 + 1.5 = \mathbf{7.5\ \text{N}}$
- Stiff: $3000(0.02) + 1.5 = \mathbf{61.5\ \text{N}}$

**Choice (1 mark).** The **soft** one, $K = 300$. The same small mistake in the model then makes a small force, not a crushing one.

**The sketch (1 mark).**

![A hand resting on a table, joined to the controller by a spring K and a damper B side by side, with the desired position below the table top](../../mechatronics/images/ssg515-m3-compliance.svg)

**What to check in your drawing:**

- The spring and the damper are side by side, not end to end.
- Both join the hand to the position the controller wants.
- The table stops the hand short of that position.

**Revise:** [[mechatronics/37-compliant-motion-and-obstacle-avoidance|Compliant Motion and Obstacle Avoidance]].

</details>

### (d) Out of reach
<!-- q: open id="ffbe5ed9" marks="2" -->

A two-link arm with $l = (1.2, 0.8)\ \text{m}$ and $0^\circ \le \theta_1 \le 60^\circ$ is sent to $(1.5, 1.6)\ \text{m}$. Show that it can't get there, and give the pose that brings its hand closest. (2 marks)

<details><summary>Solution</summary>

$d = \sqrt{1.5^2 + 1.6^2} = 2.19\ \text{m}$, more than $R_{\max} = 1.2 + 0.8 = 2.0\ \text{m}$, so the target is **out of reach** (1 mark).

The closest pose is stretched straight at it: $\theta_1 = \operatorname{atan2}(1.6, 1.5) = \mathbf{46.8^\circ}$ and $\theta_2 = \mathbf{0^\circ}$, which is inside the limit (1 mark).

**Revise:** [[mechatronics/37-compliant-motion-and-obstacle-avoidance|Compliant Motion and Obstacle Avoidance]].

</details>

## About this mock exam

No whole SSG 515 past paper is held in this vault. The format (2 hours, any four of six, 15 marks each) follows other 500 Level Systems Engineering papers, such as SSG 518 and SSG 535, and isn't confirmed for SSG 515. Question 4 (b) follows a past exam question worked in the lessons, with new numbers, and the rest are ours. Every topic in the course outline is tested at least once. Every number is asserted in `scripts/diagrams/mechatronics_ssg515.py` (`checks_mock3`), which also draws the answer pictures.
