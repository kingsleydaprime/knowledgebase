---
id: d7d9cd39-3839-406e-9f1d-1cf8e90c3e5b
---

# Forward and Inverse Kinematics

**Kinematics is the study of motion without considering the forces that cause it; forward kinematics finds where a robot's end-effector is from its joint angles, and inverse kinematics finds the joint angles that put the end-effector where you want it.**

When you reach for a cup, your brain does inverse kinematics without asking you: it knows where the cup is and works out how to bend your shoulder, elbow and wrist. A robot has to be told how.

## Before you start
<!-- bite: 8a2b4e39-ba13-4e11-bbc1-76727d34a38d -->

You should know what a serial manipulator, a link and a joint are ([[mechatronics/29-serial-and-parallel-manipulators|Serial and Parallel Manipulators]]). You need sine, cosine, the cosine rule, and atan2 (the two-argument arctangent that gives an angle in the right quadrant).

After this lesson you will be able to:

1. write the forward kinematics of a planar arm with any number of links;
2. explain the four challenges of inverse kinematics and check whether a target is reachable;
3. solve the inverse kinematics of a two-link arm analytically, finding both solutions.

## What kinematics is for
<!-- bite: 8850a4ad-00ae-43f7-8faa-342d66c04e5b -->

In the last lesson we said a serial arm is "easier to model". This lesson shows what that model is. It answers two questions, one in each direction:

1. **Forward kinematics (FK):** "My joints are at these angles. Where is the hand?" Direct substitution into a formula — easy, and always exactly one answer.
2. **Inverse kinematics (IK):** "I want the hand *there*. What joint angles do that?" Nonlinear equations to solve — hard, and there may be no answer, one, two, or infinitely many.

## Why a robot needs both
<!-- bite: 61599982-1452-4a10-98f4-dd8584b938df -->

A robot needs both. FK to know where it is, IK to know how to get where it is told to go. The running example is a **two-link planar arm** — an arm that moves in a flat plane, like a desk lamp.

## Think of it like this
<!-- bite: 055cef8e-275e-4938-9e9c-0d4326712713 -->

Imagine a desk lamp with two hinges. If someone tells you how far each hinge is bent, you can easily say where the bulb ends up: just follow the arm along. That is forward. But if someone points at a spot and says "put the bulb there", you have to think: maybe bend the elbow up, maybe down, and if the spot is too far away, you simply can't. That is inverse.

**Where the analogy stops working.** You solve the lamp by feel, trying and adjusting. A robot needs either an exact formula, which only exists for simple arms, or a numerical method that does the "trying and adjusting" systematically — that is the next lesson.

## Forward kinematics in general
<!-- bite: e8970262-2005-4487-8719-6102fb02639a -->

For a general robot, each joint's position and orientation is described by a 4 × 4 homogeneous transformation matrix Aᵢ, and the end-effector's pose is the product of all of them, from base to tip:

$$T = A_1A_2\cdots A_n$$

Each Aᵢ says "turn by this joint's angle, then move along this link". Multiplying them chains the moves together. For an arm that moves in a plane, this collapses to simple trigonometry, which is what the course uses.


## Seeing the chain of frames
<!-- bite: 88895626-7242-481e-917a-e12c109e59e7 -->

Picture a small set of axes stuck to the base, another to the elbow, another to the hand. Each $A_i$ carries one frame to the next; multiplying them all together carries the base frame straight to the hand.

![Forward kinematics as a chain of transforms: a small coordinate frame sits at the base, at the elbow and at the hand; A1 carries the base frame to the elbow frame, A2 carries the elbow frame to the hand frame, and multiplying them, T = A1 A2, carries the base frame straight to the hand](images/robot-frames-chain.svg)

## Forward kinematics of a two-link arm
<!-- bite: 8976f505-08c8-4f60-9565-744800738b43 -->

Link 1 has length l₁ and joint angle θ₁, measured from the x-axis. Link 2 has length l₂ and joint angle θ₂, measured from link 1. So link 2 points at the **absolute** angle θ₁ + θ₂. Following the arm from the base:

$$x = l_1\cos\theta_1 + l_2\cos(\theta_1 + \theta_2)$$

$$y = l_1\sin\theta_1 + l_2\sin(\theta_1 + \theta_2)$$

and the hand's orientation is φ = θ₁ + θ₂. With l₁ = l₂ = 1, θ₁ = 0 and θ₂ = 90°: x = 1 + cos 90° = 1 and y = 0 + sin 90° = 1. The hand is at (1, 1).


## Seeing the two-link formula
<!-- bite: a3815c7e-a277-4a4a-90f6-c8f1d7790f3b -->

Here is the formula for an arm with $l_1 = 1.0$, $\theta_1 = 30°$, $l_2 = 0.8$, $\theta_2 = 45°$. Each link adds a step across (green, its cosine part) and a step up (orange, its sine part). Notice that $\theta_2$ is measured from the line of link 1, so link 2's direction is $\theta_1 + \theta_2$.

![Forward kinematics of a two-link arm with l1 = 1.0 m at theta1 = 30 degrees and l2 = 0.8 m at theta2 = 45 degrees: theta1 is measured from the x-axis, theta2 from the line of link 1; the hand is at x = l1 cos theta1 + l2 cos(theta1 + theta2) = 0.866 + 0.207 = 1.073 and y = l1 sin theta1 + l2 sin(theta1 + theta2) = 0.5 + 0.773 = 1.273, shown as green steps across and orange steps up](images/robot-fk-two-link.svg)

## Worked example 1: FK with a negative elbow angle
<!-- bite: 404879d1-a52b-4a28-b597-1411fb43350c -->

**Formula.** $x = l_1\cos\theta_1 + l_2\cos(\theta_1 + \theta_2)$, $y = l_1\sin\theta_1 + l_2\sin(\theta_1 + \theta_2)$.

**Knowns:** $l_1 = 2\ \text{m}$, $l_2 = 1\ \text{m}$, $\theta_1 = 60^\circ$, $\theta_2 = -90^\circ$. **Want:** hand position $= ?$

**Put in the values:** link 2's absolute angle is $60^\circ + (-90^\circ) = -30^\circ$, so $x = 2\cos 60^\circ + \cos(-30^\circ) = 1 + 0.866 = \mathbf{1.866\ \text{m}}$ and $y = 2\sin 60^\circ + \sin(-30^\circ) = 1.732 - 0.5 = \mathbf{1.232\ \text{m}}$. The slip guarded against: feeding $-90^\circ$ alone into link 2's cosine (absolute vs relative — pitfall one). Negative relative angles are ordinary poses, not errors.

## Seeing worked example 1
<!-- bite: b7ed2711-f1aa-4edf-88fb-09c1cf297079 -->

![Worked example 1: links 2 m and 1 m at theta1 = 60 degrees, theta2 = -90 degrees (link 2 absolute -30 degrees); hand at (1.866, 1.232) m](images/robot-fk-we1.svg)

## Forward kinematics of an n-link arm
<!-- bite: a54d679f-ce4e-4e34-94b7-6013e40ebde5 -->

The same pattern works for any number of links in a plane. Define the **cumulative angles** — each link's absolute direction is the sum of the joint angles up to it:

$$\varphi_1 = q_1,\quad \varphi_2 = q_1 + q_2,\quad \ldots,\quad \varphi_n = q_1 + q_2 + \cdots + q_n$$

Then the hand is at

$$x = \sum_{i=1}^{n} l_i\cos\varphi_i, \qquad y = \sum_{i=1}^{n} l_i\sin\varphi_i$$

In words: add up each link as a little arrow pointing at its absolute angle. Joint angles are written as q in the numerical lessons and θ in the analytical ones; they mean the same thing.


## Seeing the cumulative angles
<!-- bite: 6a73232d-26af-43ee-8bf7-b4c3522eb560 -->

Each joint angle $q_i$ is measured from the link before it, so to get a link's direction from the x-axis you add up every joint angle so far. The arcs show $\varphi_1$, $\varphi_2$ and $\varphi_3$, each measured from a horizontal line at its joint:

![Cumulative angles in a three-link arm: each joint angle q is measured from the link before, so each link's direction from the x-axis is the sum of all the joint angles up to it: phi1 = q1 = 30 degrees, phi2 = q1 + q2 = 60 degrees, phi3 = q1 + q2 + q3 = 40 degrees, shown as arcs from a dashed horizontal line at each joint](images/robot-fk-cumulative.svg)

## Worked example 2: three-link FK by cumulative angles
<!-- bite: e8f2a52c-12da-471e-8fb7-a79cc8797cac -->

**Formula.** $x = \sum l_i\cos\varphi_i$, $y = \sum l_i\sin\varphi_i$ with cumulative $\varphi$.

**Knowns:** links $0.6, 0.5, 0.4\ \text{m}$; relative angles $30^\circ, 60^\circ, -45^\circ$. **Want:** hand position $= ?$

**Put in the values:** cumulatives are $30^\circ, 90^\circ, 45^\circ$, so $x = 0.6\cos 30^\circ + 0.5\cos 90^\circ + 0.4\cos 45^\circ = 0.520 + 0 + 0.283 = \mathbf{0.802\ \text{m}}$ and $y = 0.6\sin 30^\circ + 0.5\sin 90^\circ + 0.4\sin 45^\circ = 0.300 + 0.500 + 0.283 = \mathbf{1.083\ \text{m}}$. Build the cumulative column first; every later error in FK traces to skipping it.

![Worked example 2: three links 0.6, 0.5, 0.4 m with relative angles 30, 60, -45 degrees (cumulative 30, 90, 45); hand at (0.802, 1.083) m](images/robot-fk-we2.svg)

## The four challenges of inverse kinematics
<!-- bite: 10bbe6ab-7dde-4f30-b227-ce67b9caa4fd -->

FK maps $\theta \to x$: direct substitution, a unique answer. IK maps the desired position $x_d \to \theta$, and there are four reasons it is hard:

1. **Nonlinear trigonometric equations.** The unknowns sit inside sines and cosines, so you cannot just rearrange.
2. **Multiple solutions.** The classic case is **elbow-up** versus **elbow-down**: two different arm shapes put the hand in the same place.
3. **Joint limits.** A mathematical solution may need a joint to bend further than it physically can.
4. **Singularities.** At some poses the arm loses a direction of motion and the equations break down (the Jacobian loses rank — [[mechatronics/32-redundancy-and-singularities|lesson 32]]).

There may also be **no solution**: the target is out of reach. So always check reachability first.

## Checking reachability
<!-- bite: c8aaf531-315c-46ce-b285-22f2524aafca -->

A two-link arm can reach every point whose distance d = √(x² + y²) from the base lies between the arm folded back and the arm stretched out:

$$|l_1 - l_2| \le d \le l_1 + l_2$$

For any planar arm, $R_{\max} = l_1 + l_2 + \dots + l_n$ is the furthest it can reach. If $d > R_{\max}$, stop: there is no solution, and no amount of iterating will find one.


## Seeing the reachable ring
<!-- bite: ea29b681-86ea-422e-84b3-107d3b223a88 -->

Fully stretched, the arm reaches $l_1 + l_2$; fully folded back, it still reaches $|l_1 - l_2|$. Everything in between is reachable, so the workspace is a ring:

![Which points a two-link arm with l1 = 1.0 m and l2 = 0.6 m can reach: every point whose distance d from the base satisfies 0.4 ≤ d ≤ 1.6, the shaded ring between a circle of radius l1 - l2 = 0.4 and one of radius l1 + l2 = 1.6. The target (1.0, 0.8), d = 1.28, is inside the ring; (1.6, 0.9), d = 1.84, is too far; and (0.2, 0.1), d = 0.22, is too close](images/robot-reach-annulus.svg)

## Worked example 3: reachable? (just outside counts as out)
<!-- bite: 0bb95149-80e4-4823-acd9-31ec3a7fcd76 -->

**Formula.** $|l_1 - l_2| \le d \le l_1 + l_2$ with $d = \sqrt{x^2 + y^2}$.

**Knowns:** $l_1 = 1.2\ \text{m}$, $l_2 = 0.7\ \text{m}$; target $(1.5, 1.2)$. **Want:** reachable $= ?$

**Put in the values:** $d = \sqrt{1.5^2 + 1.2^2} = \sqrt{3.69} = \mathbf{1.921\ \text{m}}$, but $l_1 + l_2 = 1.9\ \text{m}$: **unreachable**, by $21\ \text{mm}$. No elbow choice, iteration or optimism changes a length inequality. The slip is rounding $1.921$ to “about $1.9$” and proceeding — reachability is exact arithmetic, checked first, always.

![Worked example 3: links 1.2 and 0.7 m reach at most 1.9 m (ring from 0.5 m); target (1.5, 1.2) at d = 1.921 m lies just outside, so no solution exists](images/robot-reach-we3.svg)

## Solving the two-link arm: the elbow angle
<!-- bite: 09a1d4b9-cfb4-4020-96e1-1e4c5bbad5bf -->

For two links there is an exact formula. Square and add the two FK equations; the cross terms combine by the cosine rule into

$$x^2 + y^2 = l_1^2 + l_2^2 + 2l_1l_2\cos\theta_2$$

which gives the elbow angle directly:

$$\theta_2 = \cos^{-1}\!\left(\frac{x^2 + y^2 - l_1^2 - l_2^2}{2l_1l_2}\right)$$

Since cos θ₂ = cos(−θ₂), both **+θ₂ and −θ₂** work: those are the two solutions, elbow-down and elbow-up. If the bracket is bigger than 1 or smaller than −1, the target is out of reach.


## Seeing the elbow triangle
<!-- bite: 4a4bfead-e6b2-4f06-897f-24c9c64fcce6 -->

The base, the elbow and the target make a triangle with sides $l_1$, $l_2$ and $d$. Knowing all three sides fixes the angle at the elbow, which is what the law of cosines gives. Here for $l_1 = 1.0$, $l_2 = 0.8$ and the target $(0.6, 1.2)$:

![The elbow angle from the law of cosines: the base, the elbow and the target (0.6, 1.2) form a triangle with sides l1 = 1.0, l2 = 0.8 and d, where d squared = x squared + y squared = 1.8. The elbow angle theta2 is the turn from the line of link 1 to link 2; the law of cosines gives cos theta2 = (1.8 - 1 - 0.64)/1.6 = 0.1, so theta2 = 84.3 degrees](images/robot-ik-elbow.svg)

## Solving the two-link arm: the shoulder angle
<!-- bite: e9087c0a-d571-4977-9c6f-7fbf87183de8 -->

With θ₂ known, the shoulder angle is the direction to the target minus the angle the bent arm makes with its first link:

$$\theta_1 = \tan^{-1}\!\left(\frac{y}{x}\right) - \tan^{-1}\!\left(\frac{l_2\sin\theta_2}{l_1 + l_2\cos\theta_2}\right)$$

Compute both arctangents with **atan2**, which takes the numerator and denominator separately and so gets the quadrant right. A plain tan⁻¹(y/x) cannot tell (1, 1) from (−1, −1).


## Seeing the shoulder angle
<!-- bite: 60e2ceb2-7359-4b9e-8251-4b2f46925c85 -->

The first $\tan^{-1}$ is $\gamma$, the direction from the base to the target. The second is $\beta$, how far link 1 sits below that line, fixed by the triangle. The shoulder angle is the difference:

![The shoulder angle as a difference of two angles: gamma = atan(y/x) = 63.4 degrees is the direction from the base to the target; beta = 36.4 degrees is the angle between that line and link 1, set by the triangle; so theta1 = gamma - beta = 27.1 degrees](images/robot-ik-shoulder.svg)

## Worked example: two links reaching (1, 1)
<!-- bite: 8ab471ec-b2ab-45d6-93d4-30524b251981 -->

An interactive example: $l_1 = l_2 = 1$, target $(x_d, y_d) = (1, 1)$.

1. **Reachable?** d = √2 = 1.414, and 0 ≤ 1.414 ≤ 2. Yes.
2. **Elbow:** cos θ₂ = (1 + 1 − 1 − 1)/(2 × 1 × 1) = 0, so θ₂ = +90° or −90°.
3. **Shoulder for θ₂ = +90°:** atan2(1, 1) − atan2(1, 1 + 0) = 45° − 45° = 0°.
4. **Shoulder for θ₂ = −90°:** atan2(1, 1) − atan2(−1, 1) = 45° + 45° = 90°.

Check the first with FK: x = cos 0° + cos 90° = 1, y = sin 0° + sin 90° = 1. ✓

## Worked example 4: two-link IK, fresh numbers, both elbows checked
<!-- bite: c1c7c40e-be1a-46ff-81e6-908db05c3d45 -->

**Formula.** $\cos\theta_2 = (x^2 + y^2 - l_1^2 - l_2^2)/(2l_1l_2)$, then $\theta_1 = \operatorname{atan2}(y,x) - \operatorname{atan2}(l_2\sin\theta_2,\ l_1 + l_2\cos\theta_2)$, for both signs of $\theta_2$.

**Knowns:** $l_1 = 1.5\ \text{m}$, $l_2 = 1.0\ \text{m}$; target $(1.5, 1.5)$. **Want:** both $(\theta_1, \theta_2) = ?$

**Put in the values:** $\cos\theta_2 = (2.25 + 2.25 - 2.25 - 1)/(2 \times 1.5 \times 1) = 1.25/3 = 0.417$, so $\theta_2 = \pm 65.38^\circ$. For $+65.38^\circ$: $\theta_1 = 45^\circ - \operatorname{atan2}(0.909, 1.917) = 45^\circ - 25.37^\circ = \mathbf{19.6^\circ}$. For $-65.38^\circ$: $\theta_1 = 45^\circ + 25.37^\circ = \mathbf{70.4^\circ}$. FK-checking the first: $x = 1.5\cos 19.6^\circ + \cos 85^\circ = 1.413 + 0.087 = 1.500$, $y = 1.5\sin 19.6^\circ + \sin 85^\circ = 0.504 + 0.996 = 1.500$ ✓ (the second checks the same way). Two solutions, one target — report both, then let joint limits choose.

## Seeing worked example 4
<!-- bite: 49269e9f-5964-4f93-ade2-0dd7741f9a42 -->

![Worked example 4: links 1.5 and 1.0 m reaching (1.5, 1.5) two ways: elbow-down (19.6, 65.4) degrees in blue and elbow-up (70.4, -65.4) degrees in orange, both FK-checked](images/robot-ik-we4.svg)

## Seeing both solutions
<!-- bite: 81003cee-f641-4ea5-b34d-fb99f01edfad -->

![A two-link arm with both links 1 m long reaching the target (1, 1) in two ways: elbow-down with theta1 = 0 and theta2 = 90 degrees, and elbow-up with theta1 = 90 and theta2 = -90 degrees](images/robot-two-link-ik.svg)

Two arm shapes, same hand position. A real controller picks one — usually the one closer to the current pose, or the one that respects the joint limits.

## The same thing in MATLAB
<!-- bite: d34dfc70-fa2e-41f9-9bf6-7ef97145158a -->

The course appendix gives these as MATLAB fragments (not full programs):

```matlab
% forward kinematics, 2-DOF
x   = l1*cos(theta1) + l2*cos(theta1 + theta2);
y   = l1*sin(theta1) + l2*sin(theta1 + theta2);
phi = theta1 + theta2;

% analytical inverse kinematics, 2-DOF
cos_theta2 = (x^2 + y^2 - l1^2 - l2^2) / (2*l1*l2);
theta2 = acos(cos_theta2);          % use -acos(...) for the other elbow
k1 = l1 + l2*cos(theta2);
k2 = l2*sin(theta2);
theta1 = atan2(y, x) - atan2(k2, k1);
```

Every number in this lesson is checked in `scripts/diagrams/mechatronics_robotics.py`, which implements the same formulas in Python.

## Why we model at all
<!-- bite: ac3b1920-357e-426d-b9aa-d14cee4fa9e1 -->

End the topic by asking why all this modelling is worth it. Four reasons:

1. **Precision control** — the controller can only command what it can calculate.
2. **Simulation and testing** — try a motion on the model before risking the real robot.
3. **Design optimisation** — choose link lengths and joint ranges that suit the task.
4. **Fault diagnosis** — when the real arm and the model disagree, something is wrong.

## Terms used in kinematics
<!-- bite: c42172c6-bb53-4091-b150-1813f6bf6a13 -->

1. **Kinematics**: this is the study of motion — positions, velocities, angles — without considering the forces that cause it.
2. **Forward kinematics (FK)**: this is finding the end-effector's position and orientation from the joint angles.
3. **Inverse kinematics (IK)**: this is finding the joint angles that put the end-effector at a desired position.
4. **Cumulative angle**: this is the absolute direction of a link in a planar arm, the sum of the joint angles up to and including it.
5. **Workspace**: this is the set of all points the end-effector can reach.
6. **Elbow-up / elbow-down**: these are the two mirror-image solutions of a two-link arm, with the elbow bent one way or the other.
7. **atan2(y, x)**: this is the arctangent that takes y and x separately and so returns the angle in the correct quadrant, from −180° to 180°.

## Common pitfalls and traps
<!-- bite: 7350a498-f825-4cec-9c0f-460732d2a169 -->

- **Using θ₂ as an absolute angle.** θ₂ is measured from link 1; link 2's absolute angle is θ₁ + θ₂.
- **Reporting one IK solution.** There are usually two (±θ₂); say so and give both.
- **Using tan⁻¹(y/x) instead of atan2.** It puts the arm in the wrong quadrant for targets with negative x.
- **Skipping the reachability check.** If |cos θ₂| > 1 the target is unreachable — no answer exists.
- **Mixing degrees and radians.** Calculators and MATLAB's cos use radians unless told otherwise.
- **Rounding a reachability miss away.** $1.921 > 1.9$ is unreachable (worked example 3), however “close” it looks. Length inequalities do not round kindly.

## Limits: formulas for two links, methods beyond
<!-- bite: 4a6b9735-c5db-4d52-b7ca-b8818f0a8881 -->

- **Planar, serial, two-link closed form.** The exact IK above belongs to the planar two-link arm. Three or more links (or 3-D arms with DH parameters) need numerical methods — [[mechatronics/31-numerical-inverse-kinematics|lesson 31]] — because the closed form stops existing.
- **Ideal joints.** FK assumes rigid links and angles exactly as commanded. Encoder error ([[mechatronics/29-serial-and-parallel-manipulators|lesson 29]]), backlash and compliance all move the real hand off the formula.
- **Reach ring assumes free joints.** Joint limits shrink the reachable ring to patches; reachability by distance is necessary, not sufficient, once limits bind ([[mechatronics/37-compliant-motion-and-obstacle-avoidance|lesson 37]] handles constrained choices).

## Check your understanding
<!-- bite: 2a1accc0-bae4-4529-88ae-f6c50d5f4024 -->

Try each one before you open the answer.

1. <!-- q: exact id="1faf99d3" answer="0.5" tolerance="0.001" -->
   A two-link arm has l₁ = 1.0 m and l₂ = 0.5 m. The joints are at θ₁ = 90° and θ₂ = −90°. What is the x-coordinate of the hand, in metres?

   <details><summary>Answer</summary>

   x = 1.0 cos 90° + 0.5 cos(90° − 90°) = 0 + 0.5 = 0.5 m. (And y = 1.0 sin 90° + 0.5 sin 0° = 1.0 m.)

   </details>

2. <!-- q: exact id="1b2ca559" answer="1.36603" sigfigs="3" -->
   A planar arm has three links, each 1 m long, and every joint is at 30°. Using cumulative angles, what is the x-coordinate of the hand, in metres?

   <details><summary>Answer</summary>

   The cumulative angles are 30°, 60° and 90°. x = cos 30° + cos 60° + cos 90° = 0.866 + 0.5 + 0 = 1.37 m. (y = 0.5 + 0.866 + 1 = 2.37 m.)

   </details>

3. <!-- q: exact id="27161e1c" answer="90" accept="-90|±90" tolerance="0.01" -->
   A two-link arm has l₁ = 3 m and l₂ = 4 m and must reach (5, 0). What is the size of the elbow angle θ₂, in degrees?

   <details><summary>Answer</summary>

   cos θ₂ = (25 + 0 − 9 − 16)/(2 × 3 × 4) = 0, so θ₂ = ±90°. The 3-4-5 triangle has its right angle at the elbow.

   </details>

4. <!-- q: mcq id="e5a6cbac" -->
   A two-link arm has l₁ = 2 m and l₂ = 1 m. Which of these targets can it reach? (choose all that apply)

   - [x] (2.0, 1.0)
   - [x] (0.0, 1.5)
   - [ ] (0.5, 0.5)
   - [ ] (2.5, 2.0)

   <details><summary>Answer</summary>

   It reaches distances from |2 − 1| = 1 to 3 m. (2, 1): 2.24 ✓. (0, 1.5): 1.5 ✓. (0.5, 0.5): 0.71, too close. (2.5, 2.0): 3.20, too far.

   </details>

5. <!-- q: gap id="502b80ae" answers="unique|one|exactly one;nonlinear|non-linear" -->
   Forward kinematics always gives a ___ answer by direct substitution, while inverse kinematics needs ___ trigonometric equations to be solved and may have none, one or many answers.

   <details><summary>Answer</summary>

   A unique answer; nonlinear equations.

   </details>

6. <!-- q: open id="e1090b8a" -->
   State the four challenges of inverse kinematics and give a one-line example of each.

   <details><summary>Answer</summary>

   (1) Nonlinear trigonometric equations — the unknown angles sit inside sines and cosines, so they cannot be isolated by simple algebra. (2) Multiple solutions — a two-link arm can reach the same point elbow-up or elbow-down. (3) Joint limits — a solution may need a joint to turn further than its range, so it is unusable. (4) Singularities — when a two-link arm is fully stretched, det J = 0 and it cannot move in some directions, so numerical methods break down.

   </details>

## Check your understanding: worked problems
<!-- bite: 0be7347c-6ef0-4a5d-81d0-c090ef1980d1 -->

Fresh numbers. Degrees throughout.

1. <!-- q: exact id="143e0a93" answer="1.561" sigfigs="3" -->
   A two-link arm has $l_1 = 1.5\ \text{m}$, $l_2 = 0.5\ \text{m}$, $\theta_1 = 45^\circ$, $\theta_2 = 45^\circ$. What is the hand's $y$-coordinate, in metres (3 s.f.)?

   <details><summary>Answer</summary>

   Absolute angle of link 2 is $90^\circ$: $y = 1.5\sin 45^\circ + 0.5\sin 90^\circ = 1.061 + 0.5 = \mathbf{1.56\ \text{m}}$.

   </details>

2. <!-- q: exact id="10388b6f" answer="-0.2083" sigfigs="3" -->
   For $l_1 = 2\ \text{m}$, $l_2 = 1.5\ \text{m}$ and target $(2, 1)$, what is $\cos\theta_2$ from the elbow formula?

   <details><summary>Answer</summary>

   $\cos\theta_2 = (4 + 1 - 4 - 2.25)/(2 \times 2 \times 1.5) = -1.25/6 = \mathbf{-0.208}$.

   </details>

3. <!-- q: exact id="ae393f65" answer="1.92" tolerance="0.01" -->
   An arm with links $1.2\ \text{m}$ and $0.7\ \text{m}$ must reach $(1.5, 1.2)$. What is the target distance $d$ from the base, in metres? (Compare with $l_1 + l_2 = 1.9\ \text{m}$ in your answer.)

   <details><summary>Answer</summary>

   $d = \sqrt{1.5^2 + 1.2^2} = \sqrt{3.69} = \mathbf{1.92\ \text{m}} > 1.9\ \text{m}$: unreachable (worked example 3's numbers, recognised).

   </details>

## Practice — independent task
<!-- bite: 412a7584-96b9-4597-a2e4-6ec89ec324de -->

A two-link arm has l₁ = l₂ = 1 m. Find **both** sets of joint angles that put the hand at (1.2, 0.8), then check each one with forward kinematics.

**Done when** both of your solutions give x = 1.2 and y = 0.8 to three decimal places.

<details><summary>Answer (open after your attempt)</summary>

cos θ₂ = (1.44 + 0.64 − 1 − 1)/2 = 0.04, so θ₂ = ±87.71°.
For θ₂ = +87.71°: θ₁ = atan2(0.8, 1.2) − atan2(sin 87.71°, 1 + cos 87.71°) = 33.69° − 43.85° = −10.16°.
For θ₂ = −87.71°: θ₁ = 33.69° + 43.85° = 77.54°.

</details>

## Before moving on
<!-- bite: f79b7413-ba79-47bb-867e-5ca7a4e2751a -->

You are done when you can write planar FK for any number of links, check reachability, and solve two-link IK for both elbows, checking each answer with FK.

Recap: FK x = Σ lᵢ cos φᵢ, y = Σ lᵢ sin φᵢ with cumulative angles; IK for two links: cos θ₂ = (x² + y² − l₁² − l₂²)/(2l₁l₂), θ₁ = atan2(y, x) − atan2(l₂ sin θ₂, l₁ + l₂ cos θ₂); two solutions, and none outside |l₁ − l₂| ≤ d ≤ l₁ + l₂.

**Next:** [[mechatronics/31-numerical-inverse-kinematics|Numerical Methods for Inverse Kinematics]] handles arms with three or more links, where no neat formula exists — the four iterative methods the exam tests.

## Related
<!-- bite: 74050962-bde4-455f-8498-7c51b7db8ac3 -->

- Previous: [[mechatronics/29-serial-and-parallel-manipulators|29 — Serial and Parallel Manipulators]] — the builds whose hands this lesson places.
- [[robotics/06-forward-kinematics-and-dh-parameters|Forward Kinematics]] and [[robotics/08-inverse-kinematics|Inverse Kinematics]]: the same ideas in 3D, with Denavit–Hartenberg parameters.

## About this lesson
<!-- bite: d9662abc-92c9-4fb9-a224-08da5c787b9c -->

**Level:** trigonometry. It covers kinematics, forward kinematics for two and n links, the four challenges of inverse kinematics, reachability, the analytical two-link solution with both elbows, the course's MATLAB fragments, and why robots are modelled. It is in section G. Every number here is checked in `scripts/diagrams/mechatronics_robotics.py`.

**Source:** University of Lagos SSG 515 Week 3 lecture, "Robotic Manipulators II" (slides 8–13 on kinematic analysis, slides 19–25 on the advantages of modelling, and the MATLAB appendix), and the SSG 515/519 Topic 1 deep dive (Part 1, inverse-kinematics fundamentals).
