---
id: e0096fd5-ccb6-45e5-9c52-f5a61caab7e8
kind: exam
minutes: 120
choose: 4
---

# SSG 515 Mock Exam 1

This mock covers the whole SSG 515 course: numerical inverse kinematics, redundancy and singularities, performance and optimisation, parallel manipulators, robot dynamics, grasping, and constrained and compliant motion. Sit it closed book, on paper, in one go.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Take $g = 9.81\ \text{m/s}^2$. Show all working for calculations: method marks are in the steps, not only the final figure. Draw neat diagrams where a question asks for one. The app counts your best four questions. Worked answers open after you submit; mark long answers against them honestly.

## Question 1

A planar arm has three links, $l = (1.6, 1.2, 0.8)\ \text{m}$, with each joint angle measured from the link before it. It starts at $q = (0, 0, 0)$ and must put its hand at $(2.4, 1.8)\ \text{m}$. Use the Jacobian transpose method with $\alpha = 0.05$ and $\varepsilon = 0.0001$.

### (a) Reach and starting error
<!-- q: open id="3cb2c779" marks="3" -->

Check that the target can be reached. Then find the starting error vector and its size, and say whether the method should stop. (3 marks)

<details><summary>Solution</summary>

**Reach (1 mark).** $R_{\max} = 1.6 + 1.2 + 0.8 = 3.6\ \text{m}$ and $d = \sqrt{2.4^2 + 1.8^2} = \mathbf{3.0\ \text{m}}$. Since $d < R_{\max}$, the target can be reached.

**Error (1 mark).** All the links lie along the x-axis, so the hand starts at $(3.6, 0)$:

$$\mathbf{e} = (2.4 - 3.6,\ 1.8 - 0) = \mathbf{(-1.2,\ 1.8)\ \text{m}}$$

**Stop? (1 mark)** $\lVert\mathbf{e}\rVert = \sqrt{1.44 + 3.24} = \mathbf{2.163\ \text{m}}$, far bigger than $\varepsilon$, so carry on.

**Revise:** [[mechatronics/31-numerical-inverse-kinematics|Numerical Methods for Inverse Kinematics]].

</details>

### (b) The first step
<!-- q: open id="b6f11003" marks="6" -->

Write down the Jacobian at the start, and find the joint angles after one iteration. (6 marks)

<details><summary>Solution</summary>

**Jacobian (2 marks).** Row 1 holds negative sines, and every sine is 0. Row 2 holds the lengths from each joint to the hand:

$$J = \begin{bmatrix}0 & 0 & 0 \\ 3.6 & 2.0 & 0.8\end{bmatrix}$$

**Transpose times error (2 marks).**

$$J^T\mathbf{e} = \begin{bmatrix}3.6(1.8) \\ 2.0(1.8) \\ 0.8(1.8)\end{bmatrix} = \begin{bmatrix}6.48 \\ 3.60 \\ 1.44\end{bmatrix}$$

**Step and update (2 marks).** $\Delta q = \alpha J^T\mathbf{e} = 0.05\,J^T\mathbf{e}$. The start was zero, so

$$q_1 = \mathbf{(0.324,\ 0.180,\ 0.072)\ \text{rad}}$$

**Revise:** [[mechatronics/31-numerical-inverse-kinematics|Numerical Methods for Inverse Kinematics]].

</details>

### (c) Did the step help?
<!-- q: sketch id="ad4276ff" marks="4" -->

Find the new hand position and the new error. By what percentage did the error fall? Sketch the arm before and after the step, with the target. (4 marks)

<details><summary>Solution</summary>

**New hand (2 marks).** The angles from the x-axis add up along the arm: 0.324, 0.504 and 0.576 rad.

$$x = 1.6\cos 0.324 + 1.2\cos 0.504 + 0.8\cos 0.576 = \mathbf{3.238\ \text{m}}$$

$$y = 1.6\sin 0.324 + 1.2\sin 0.504 + 0.8\sin 0.576 = \mathbf{1.525\ \text{m}}$$

**New error (1 mark).** $\sqrt{(2.4 - 3.238)^2 + (1.8 - 1.525)^2} = \mathbf{0.883\ \text{m}}$. It fell by $(2.163 - 0.883)/2.163 = \mathbf{59\ \%}$.

**The drawing (1 mark).**

![The arm lying straight along the x-axis with its hand at (3.6, 0), then bent upwards with its hand at (3.24, 1.52), closer to the target at (2.4, 1.8)](../../mechatronics/images/ssg515-m1-step.svg)

**What to check in your drawing:**

- The first arm is straight along the x-axis and ends at 3.6.
- The second arm curves upwards, each link a little steeper than the one before.
- The new hand is closer to the target but hasn't reached it.

**Revise:** [[mechatronics/31-numerical-inverse-kinematics|Numerical Methods for Inverse Kinematics]].

</details>

### (d) Other methods
<!-- q: open id="c857f5f7" marks="2" -->

Why can't Newton–Raphson be used on this arm? Why would damped least squares work, even from this starting pose? (2 marks)

<details><summary>Solution</summary>

Newton–Raphson needs $J^{-1}$, but this $J$ is $2 \times 3$, and only a square matrix has an inverse (1 mark).

Damped least squares inverts $JJ^T + \lambda^2 I$ instead. The $\lambda^2$ keeps that matrix invertible even though the straight arm is singular (1 mark).

**Revise:** [[mechatronics/31-numerical-inverse-kinematics|Numerical Methods for Inverse Kinematics]].

</details>

## Question 2

### (a) Redundancy
<!-- q: open id="03156be3" marks="5" -->

Define a redundant manipulator and its degree of redundancy. Find the degree of redundancy of a 9-joint arm that must place and turn its hand in space (6 coordinates). Name the two types of redundancy, and give two benefits. (5 marks)

<details><summary>Solution</summary>

**Definition (1 mark).** A redundant manipulator has more joints $n$ than the number of coordinates $m$ its task needs. Its degree of redundancy is $d_r = n - m$.

**This arm (1 mark).** $d_r = 9 - 6 = \mathbf{3}$.

**Types (2 marks).** *Kinematic redundancy* is more joints than task coordinates. *Over-actuation* is more actuators than degrees of freedom, such as two motors on one joint.

**Benefits (1 mark for any two).** Flexibility, avoiding obstacles, avoiding singularities, saving energy, carrying on when a joint fails, and better dexterity.

**Revise:** [[mechatronics/32-redundancy-and-singularities|Redundancy and Singularities]].

</details>

### (b) Nearly singular
<!-- q: open id="0904938a" marks="4" -->

A two-link arm has $l_1 = 1.8\ \text{m}$ and $l_2 = 1.0\ \text{m}$. Find its manipulability at elbow angles of $60^\circ$ and $10^\circ$. State the elbow angles at which it is singular, and say what happens to the joint speeds near them. (4 marks)

<details><summary>Solution</summary>

$w = l_1l_2|\sin\theta_2| = 1.8|\sin\theta_2|$.

- At $60^\circ$: $w = 1.8 \times 0.866 = \mathbf{1.559\ \text{m}^2}$ (1 mark).
- At $10^\circ$: $w = 1.8 \times 0.174 = \mathbf{0.313\ \text{m}^2}$, about a fifth as much (1 mark).

It is singular when $\sin\theta_2 = 0$: at $\mathbf{0^\circ}$ (stretched) and $\mathbf{180^\circ}$ (folded) (1 mark). Near these poses $J^{-1}$ becomes very large, so an ordinary hand speed along the arm demands enormous joint speeds (1 mark).

**Revise:** [[mechatronics/32-redundancy-and-singularities|Redundancy and Singularities]].

</details>

### (c) Null-space projection
<!-- q: open id="9c30f514" marks="6" -->

A three-joint arm has $J = \begin{bmatrix}-1 & -1 & 0 \\ 1 & 0 & 1\end{bmatrix}$ at some pose. Project the joint motion $z = (0, 3, 0)$ into the null space of $J$ using $(I - J^+J)z$, and prove that the result doesn't move the hand. (6 marks)

<details><summary>Solution</summary>

Work out $J^+Jz = J^T(JJ^T)^{-1}(Jz)$, then take it away from $z$.

**Step 1 (1 mark).** $Jz = (-3,\ 0)$.

**Step 2 (2 marks).**

$$JJ^T = \begin{bmatrix}2 & -1 \\ -1 & 2\end{bmatrix}, \qquad (JJ^T)^{-1} = \frac13\begin{bmatrix}2 & 1 \\ 1 & 2\end{bmatrix}$$

so $(JJ^T)^{-1}(Jz) = \tfrac13(-6,\ -3) = (-2,\ -1)$.

**Step 3 (1 mark).** Multiply by $J^T$: $J^+Jz = (2 - 1,\ 2,\ -1) = (1,\ 2,\ -1)$.

**Step 4 (1 mark).** $z - J^+Jz = (0 - 1,\ 3 - 2,\ 0 + 1) = \mathbf{(-1,\ 1,\ 1)}$.

**Proof (1 mark).** $J(-1, 1, 1) = (1 - 1 + 0,\ -1 + 0 + 1) = \mathbf{(0, 0)}$. The joints move and the hand stays still.

**Revise:** [[mechatronics/32-redundancy-and-singularities|Redundancy and Singularities]].

</details>

## Question 3

A planar arm has links $l = (1.0, 0.8, 0.5)\ \text{m}$. In this question each angle $q_i$ is measured from the horizontal, not from the link before, and every $q_i$ can be anything from $0^\circ$ to $180^\circ$.

### (a) Workspace bounds
<!-- q: open id="b60d6703" marks="4" -->

Find the range of $x$ and of $y$ the hand can reach, and an upper bound on the workspace area. Why is it only an upper bound? (4 marks)

<details><summary>Solution</summary>

$\sum l_i = 1.0 + 0.8 + 0.5 = 2.3\ \text{m}$.

- $x$ runs from $\mathbf{-2.3}$ (every link at $180^\circ$) to $\mathbf{2.3\ \text{m}}$ (every link at $0^\circ$) (1 mark).
- $y$ runs from $\mathbf{0}$ to $\mathbf{2.3\ \text{m}}$ (every link at $90^\circ$) (1 mark).

The hand stays inside a half-disc of radius 2.3 m, so the area is at most $\tfrac12\pi(2.3)^2 = \mathbf{8.31\ \text{m}^2}$ (1 mark).

It is only a bound because the arm can't fill the whole half-disc. For example, along the x-axis only certain sums of the link lengths can be made, which leaves gaps (1 mark).

**Revise:** [[mechatronics/33-manipulator-performance-evaluation|Manipulator Performance Evaluation]].

</details>

### (b) Manipulability at a pose
<!-- q: open id="5568ce2f" marks="6" -->

For $q = (90^\circ, 60^\circ, 0^\circ)$, find the hand position, the Jacobian and the manipulability. (6 marks)

<details><summary>Solution</summary>

**Hand (1 mark).** $x = 0 + 0.8(0.5) + 0.5 = \mathbf{0.900\ \text{m}}$ and $y = 1.0 + 0.8(0.866) + 0 = \mathbf{1.693\ \text{m}}$.

**Jacobian (2 marks).** The angles are independent, so each link gives one column, $(-l_i\sin q_i,\ l_i\cos q_i)$:

$$J = \begin{bmatrix}-1.0 & -0.693 & 0 \\ 0 & 0.400 & 0.500\end{bmatrix}$$

**$JJ^T$ (2 marks).**

$$JJ^T = \begin{bmatrix}1.480 & -0.277 \\ -0.277 & 0.410\end{bmatrix}, \qquad \det(JJ^T) = 0.6068 - 0.0768 = 0.530$$

**Manipulability (1 mark).** $w = \sqrt{0.530} = \mathbf{0.728}$.

**Revise:** [[mechatronics/33-manipulator-performance-evaluation|Manipulator Performance Evaluation]].

</details>

### (c) Joint errors at the hand
<!-- q: open id="a4eb8cf2" marks="3" -->

At the pose in this question, $q = (90^\circ, 60^\circ, 0^\circ)$, each joint may be wrong by 0.01 rad, independently. Find the hand error in $x$ and in $y$ by root-sum-square, and the worst-case error in $x$. (3 marks)

<details><summary>Solution</summary>

Small joint errors reach the hand through the Jacobian: $\delta\mathbf{x} \approx J\,\delta q$. With $J = \begin{bmatrix}-1.0 & -0.693 & 0 \\ 0 & 0.400 & 0.500\end{bmatrix}$:

- $\delta x = 0.01\sqrt{1.0^2 + 0.693^2} = \mathbf{0.0122\ \text{m}}$ (1 mark)
- $\delta y = 0.01\sqrt{0.4^2 + 0.5^2} = \mathbf{0.0064\ \text{m}}$ (1 mark)
- Worst case in $x$: $0.01(1.0 + 0.693) = \mathbf{0.0169\ \text{m}}$ (1 mark)

**Revise:** [[mechatronics/33-manipulator-performance-evaluation|Manipulator Performance Evaluation]].

</details>

### (d) Improving the design
<!-- q: open id="3acb83f2" marks="2" -->

Suggest two changes that would make this arm more precise, and give the reason for each. (2 marks)

<details><summary>Solution</summary>

One mark each for any two, with the reason:

- Shorten or stiffen the longest link. It has the biggest Jacobian entry, so it magnifies its joint's error most.
- Put the best encoder on the joint with the biggest Jacobian entry, because its error counts most at the hand.
- Do the work at poses with high manipulability, away from singularities.

**Revise:** [[mechatronics/33-manipulator-performance-evaluation|Manipulator Performance Evaluation]].

</details>

## Question 4

A three-legged planar parallel manipulator has its base anchors at $B_1 = (0, 0)$, $B_2 = (1.0, 0)$ and $B_3 = (0.5, 0.866)\ \text{m}$. Its legs are $l = (1.0, 0.8, 1.2)\ \text{m}$ at $q = (60^\circ, 120^\circ, 30^\circ)$, each measured from the x-direction at its own anchor. The platform position is taken as the centroid of the three leg tips.

### (a) Forward kinematics
<!-- q: open id="e35184b9" marks="4" -->

Find the three leg tips and the platform position. (4 marks)

<details><summary>Solution</summary>

Each tip is its anchor plus $l_i(\cos q_i, \sin q_i)$ (3 marks, one per tip):

- Leg 1: $(1.0\cos 60^\circ,\ 1.0\sin 60^\circ) = (0.500,\ 0.866)$
- Leg 2: $(1 + 0.8\cos 120^\circ,\ 0.8\sin 120^\circ) = (0.600,\ 0.693)$
- Leg 3: $(0.5 + 1.2\cos 30^\circ,\ 0.866 + 1.2\sin 30^\circ) = (1.539,\ 1.466)$

The average of the three (1 mark) is $\mathbf{(0.880,\ 1.008)\ \text{m}}$.

**Revise:** [[mechatronics/34-parallel-manipulators|Parallel Manipulators]].

</details>

### (b) Joint velocities
<!-- q: open id="c05ce239" marks="7" -->

The platform must move at $\dot{\mathbf{x}} = (0.6, 0.9)\ \text{m/s}$. Find the Jacobian, show that the pose isn't singular, and find the minimum-norm joint velocities. (7 marks)

<details><summary>Solution</summary>

**Jacobian (2 marks).** One column per leg, $(-l_i\sin q_i,\ l_i\cos q_i)$:

$$J = \begin{bmatrix}-0.866 & -0.693 & -0.600 \\ 0.500 & -0.400 & 1.039\end{bmatrix}$$

**Not singular (2 marks).**

$$JJ^T = \begin{bmatrix}1.590 & -0.779 \\ -0.779 & 1.490\end{bmatrix}, \qquad \det(JJ^T) = \mathbf{1.762} \ne 0$$

**Solve $\mathbf{v} = (JJ^T)^{-1}\dot{\mathbf{x}}$ (1 mark).**

$$\mathbf{v} = \frac{1}{1.762}\begin{bmatrix}1.490 & 0.779 \\ 0.779 & 1.590\end{bmatrix}\begin{bmatrix}0.6 \\ 0.9\end{bmatrix} = \begin{bmatrix}0.906 \\ 1.078\end{bmatrix}$$

**Then $\dot{\mathbf{q}} = J^T\mathbf{v}$ (2 marks).**

- $\dot q_1 = -0.866(0.906) + 0.500(1.078) = \mathbf{-0.245\ \text{rad/s}}$
- $\dot q_2 = -0.693(0.906) - 0.400(1.078) = \mathbf{-1.059\ \text{rad/s}}$
- $\dot q_3 = -0.600(0.906) + 1.039(1.078) = \mathbf{+0.577\ \text{rad/s}}$

Check: $J\dot{\mathbf{q}}$ gives back $(0.6, 0.9)$.

**Revise:** [[mechatronics/34-parallel-manipulators|Parallel Manipulators]].

</details>

### (c) The two singularities
<!-- q: sketch id="8751e03c" marks="4" -->

With the aid of sketches, describe the two types of singularity of a parallel manipulator. Which one is more dangerous, and why? (4 marks)

<details><summary>Solution</summary>

**Type 1 (1 mark).** The legs line up parallel, so $\det(JJ^T) = 0$. The platform can't move in some direction, and the joint speeds needed to push it that way go to infinity.

**Type 2 (1 mark).** The lines of action of all the legs pass through one point. The platform can turn or wobble even with every actuator locked.

**More dangerous (1 mark):** type 2, because the robot loses control of the load, and the motors can't stop it.

**The sketches (1 mark).**

![Left: three parallel legs whose tips can only be pushed the same way. Right: three legs whose lines all pass through one point, about which the platform can turn](../../mechatronics/images/robot-parallel-singularities.svg)

**What to check in your drawing:**

- Type 1 shows all three legs parallel.
- Type 2 shows the three lines, extended, meeting at a single point.
- Type 2 marks the platform turning about that point.

**Revise:** [[mechatronics/34-parallel-manipulators|Parallel Manipulators]].

</details>

## Question 5

### (a) The equation of motion
<!-- q: open id="1d5fd380" marks="6" -->

A robot arm is one uniform rod of mass $m$ and length $a$ that swings from a pivot at its end. $\theta$ is measured from hanging straight down, and the joint supplies a torque $\tau$. Use the Lagrangian method to show that $\tau = \tfrac13ma^2\ddot\theta + \tfrac12mga\sin\theta$. (6 marks)

<details><summary>Solution</summary>

**Kinetic energy (1 mark).** A uniform rod about its end has inertia $\tfrac13ma^2$, so $K = \tfrac12\left(\tfrac13ma^2\right)\dot\theta^2 = \tfrac16ma^2\dot\theta^2$.

**Potential energy (1 mark).** The centre of mass is $\tfrac{a}{2}\cos\theta$ below the pivot, so $P = -\tfrac12mga\cos\theta$.

**Lagrangian (1 mark).** $L = K - P = \tfrac16ma^2\dot\theta^2 + \tfrac12mga\cos\theta$.

**Differentiate (2 marks).**

$$\frac{d}{dt}\left(\frac{\partial L}{\partial\dot\theta}\right) = \tfrac13ma^2\ddot\theta, \qquad \frac{\partial L}{\partial\theta} = -\tfrac12mga\sin\theta$$

**Put together (1 mark).** $\dfrac{d}{dt}\left(\dfrac{\partial L}{\partial\dot\theta}\right) - \dfrac{\partial L}{\partial\theta} = \tau$ gives

$$\tau = \tfrac13ma^2\ddot\theta + \tfrac12mga\sin\theta$$

**Revise:** [[mechatronics/35-robot-dynamics|Robot Dynamics: Newton–Euler and Lagrangian]].

</details>

### (b) State space
<!-- q: open id="aa95e164" marks="5" -->

For an arm that obeys $\tau = \tfrac13ma^2\ddot\theta + \tfrac12mga\sin\theta$ with $m = 1.5\ \text{kg}$ and $a = 0.8\ \text{m}$, linearise about $\theta = 0$. Write the model as $\dot{\mathbf{x}} = A\mathbf{x} + B\tau$, $y = C\mathbf{x}$, with $x_1 = \theta$, $x_2 = \dot\theta$ and $y = \theta$. Find the natural frequency. (5 marks)

<details><summary>Solution</summary>

**Linearise (1 mark).** For small $\theta$ in radians, $\sin\theta \approx \theta$, so $\ddot\theta = -\dfrac{3g}{2a}\theta + \dfrac{3}{ma^2}\tau$.

**Numbers (2 marks).** $\dfrac{3g}{2a} = \dfrac{29.43}{1.6} = 18.39$ and $\dfrac{3}{ma^2} = \dfrac{3}{0.96} = 3.125$.

**Matrices (1 mark).**

$$A = \begin{bmatrix}0 & 1 \\ -18.39 & 0\end{bmatrix}, \qquad B = \begin{bmatrix}0 \\ 3.125\end{bmatrix}, \qquad C = \begin{bmatrix}1 & 0\end{bmatrix}$$

**Natural frequency (1 mark).** $\omega_n = \sqrt{18.39} = \mathbf{4.29\ \text{rad/s}}$.

**Revise:** [[mechatronics/35-robot-dynamics|Robot Dynamics: Newton–Euler and Lagrangian]].

</details>

### (c) Torques from a hand force
<!-- q: open id="fc428741" marks="4" -->

A two-link arm has $l_1 = l_2 = 1\ \text{m}$ and is at $q = (90^\circ, -90^\circ)$, with the elbow angle measured from the first link. Its hand pushes with $\mathbf{F} = (5, -12)\ \text{N}$. Find the Jacobian and the two joint torques. (4 marks)

<details><summary>Solution</summary>

**Angles (1 mark).** From the x-axis, link 1 is at $90^\circ$ and link 2 is at $90^\circ - 90^\circ = 0^\circ$.

**Jacobian (1 mark).** $J = \begin{bmatrix}-(1 + 0) & 0 \\ 0 + 1 & 1\end{bmatrix} = \begin{bmatrix}-1 & 0 \\ 1 & 1\end{bmatrix}$

**Torques (2 marks).**

$$\boldsymbol\tau = J^T\mathbf{F} = \begin{bmatrix}-1 & 1 \\ 0 & 1\end{bmatrix}\begin{bmatrix}5 \\ -12\end{bmatrix} = \mathbf{\begin{bmatrix}-17 \\ -12\end{bmatrix}\ \text{N·m}}$$

**Revise:** [[mechatronics/35-robot-dynamics|Robot Dynamics: Newton–Euler and Lagrangian]].

</details>

## Question 6

### (a) Grasp quality
<!-- q: open id="ce3a4200" marks="5" -->

Three fingers hold an object with forces 9, 11 and 12 N at $P_1 = (0.10, 0)$, $P_2 = (-0.06, 0.08)$ and $P_3 = (0, -0.12)\ \text{m}$, measured from its centre. Find the grasp quality $Q = \sum r_iF_i$, and compare it with a threshold of 3.0 N·m. State what this test doesn't prove. Then say how the fingers should be placed for good dexterity. (5 marks)

<details><summary>Solution</summary>

**Distances (1 mark).** $r_1 = 0.10$, $r_2 = \sqrt{0.06^2 + 0.08^2} = 0.10$ and $r_3 = 0.12\ \text{m}$.

**Quality (1 mark).** $Q = 9(0.10) + 11(0.10) + 12(0.12) = 0.90 + 1.10 + 1.44 = \mathbf{3.44\ \text{N·m}}$.

**Verdict (1 mark).** $3.44 > 3.0$, so it passes.

**What it doesn't prove (1 mark).** It isn't a proof of force closure. That needs the friction cone at each contact and the grasp matrix.

**Dexterity (1 mark).** Spread the fingers around the object, away from its centre. Fingers that are bunched together or in a line are close to a singular grasp.

**Revise:** [[mechatronics/36-multi-fingered-grasping|Multi-Fingered Grasping]].

</details>

### (b) Past an obstacle
<!-- q: open id="4902a8d3" marks="6" -->

A mobile robot goes from $(1, 1)$ to $(5, 4)\ \text{m}$ at up to 0.5 m/s. A round obstacle of radius 0.5 m is centred at $(3, 1.5)$. (i) Find the straight-line distance and the least time. (ii) The obstacle's centre is 0.8 m from the straight line. Is the line clear? (iii) The robot drifts to $(2.2, 1.5)$. Find the attractive, repulsive and total potential there, with $k_a = 2$, $k_r = 4$, $r_0 = 1.2\ \text{m}$, and $r$ measured to the obstacle's centre. (6 marks)

<details><summary>Solution</summary>

**(i) (2 marks)** $d = \sqrt{4^2 + 3^2} = \mathbf{5.0\ \text{m}}$, and the least time is $5.0/0.5 = \mathbf{10\ \text{s}}$.

**(ii) (1 mark)** $0.8 > 0.5$, so the line is clear, by 0.3 m. A robot wider than 0.6 m would still hit the obstacle.

**(iii) (3 marks)**

- Attractive: the goal is $(2.8, 2.5)$ away, so $U_{att} = \tfrac12(2)(2.8^2 + 2.5^2) = \mathbf{14.09}$.
- Repulsive: $r = 3 - 2.2 = 0.8\ \text{m}$, which is inside $r_0$, so $U_{rep} = \tfrac42\left(\tfrac{1}{0.8} - \tfrac{1}{1.2}\right)^2 = 2(0.4167)^2 = \mathbf{0.347}$.
- Total: $\mathbf{14.4}$.

**Revise:** [[mechatronics/37-compliant-motion-and-obstacle-avoidance|Compliant Motion and Obstacle Avoidance]].

</details>

### (c) Limits and contact
<!-- q: open id="9b3773bb" marks="4" -->

(i) A two-link arm with 1 m links can reach a target at $(\theta_1, \theta_2) = (25^\circ, 70^\circ)$ or $(95^\circ, -70^\circ)$. Its limits are $0^\circ \le \theta_1 \le 90^\circ$ and $-60^\circ \le \theta_2 \le 120^\circ$. Which pose is allowed? (ii) The hand then touches a surface under compliant control with $K = 400\ \text{N/m}$ and $B = 25\ \text{N·s/m}$. The position error is 0.015 m and the velocity error is 0.04 m/s. Find the contact force. (4 marks)

<details><summary>Solution</summary>

**(i) (2 marks)** $(25^\circ, 70^\circ)$ is inside both limits, so it is **allowed**. $(95^\circ, -70^\circ)$ breaks both: $95^\circ > 90^\circ$ and $-70^\circ < -60^\circ$.

**(ii) (2 marks)** $F = K(x_d - x) + B(\dot x_d - \dot x) = 400(0.015) + 25(0.04) = 6 + 1 = \mathbf{7.0\ \text{N}}$.

**Revise:** [[mechatronics/37-compliant-motion-and-obstacle-avoidance|Compliant Motion and Obstacle Avoidance]].

</details>

## About this mock exam

No whole SSG 515 past paper is held in this vault. Two past exam questions are, and they are worked in the lessons: the joint velocities of a three-legged parallel manipulator, and the Jacobian transpose method on a three-link arm. Questions 1 and 4 follow them with new numbers, and the rest are ours. The format (2 hours, any four of six, 15 marks each) follows other 500 Level Systems Engineering papers, such as SSG 518 and SSG 535, and isn't confirmed for SSG 515. Every topic in the course outline is tested at least once. Every number is asserted in `scripts/diagrams/mechatronics_ssg515.py` (`checks_mock1`).
