---
id: fec354ed-29c9-4d6d-906b-79fba2305784
---

# Rotation About a Fixed Axis

**A body turning about a fixed axis obeys the same laws as a body in a straight line, with angles in place of distances.**

## Before you start
<!-- bite: 62685881-fe31-4c4a-b2e5-a7d4c2a87f62 -->

- You know what a moment, an angular momentum and a rigid body are: [[rigid-body-dynamics/11-systems-of-particles-and-rigid-bodies|Systems of Particles and Rigid Bodies]].
- You can use the three equations for constant acceleration: [[rigid-body-dynamics/01-kinematics-of-a-particle/01-kinematics-of-a-particle-1|Kinematics of a Particle 1]].
- You have seen the moments of inertia of a rod and a disc: [[statics/07-moments-of-inertia|Moments of Inertia]].

**What you will be able to do after this lesson:**

1. Use the angle, the angular velocity and the angular acceleration of a turning body.
2. Find the velocity and the acceleration of any point on it.
3. Use $M = I\alpha$, energy and angular momentum.
4. Find the time of swing of a hanging body.

## What rotation about a fixed axis is
<!-- bite: 7156c1a7-d8e8-48f2-bb57-784ada4e3815 -->

A ceiling fan goes round and round, but it goes nowhere. How do we measure motion that goes nowhere? With an **angle**.

> **A rigid body rotates about a fixed axis when every point of it moves on a circle whose centre is on that fixed line.**

- $\theta$ is the angle turned, in **radians**. One full turn is $2\pi$ radians, about 6.28.
- $\omega = \dfrac{d\theta}{dt}$ is the **angular velocity**, in rad/s.
- $\alpha = \dfrac{d\omega}{dt}$ is the **angular acceleration**, in rad/s².

![A fan blade turning about its centre. Theta is the angle turned, and omega is how fast it grows.](../images/rot-angle.svg)

## From rpm to rad/s
<!-- bite: cdc7163c-b12e-48e2-9f84-7f3c8f5f00ef -->

Fans are sold in "revolutions per minute" (rpm). One revolution is $2\pi$ rad and one minute is 60 s, so multiply rpm by $\dfrac{2\pi}{60}$ to get rad/s.

## The same laws in other clothes
<!-- bite: 49316fa6-b2da-439b-af78-f78bc484f8fe -->

Here is the good news. You already know this whole lesson. Change the letters:

| Straight line | Turning |
| :--- | :--- |
| position $s$ | angle $\theta$ |
| velocity $v$ | angular velocity $\omega$ |
| acceleration $a$ | angular acceleration $\alpha$ |
| mass $m$ | moment of inertia $I$ |
| force $F$ | moment $M$ |
| $v = u + at$ | $\omega = \omega_0 + \alpha t$ |
| $s = ut + \frac12at^2$ | $\theta = \omega_0t + \frac12\alpha t^2$ |
| $v^2 = u^2 + 2as$ | $\omega^2 = \omega_0^2 + 2\alpha\theta$ |
| $F = ma$ | $M = I\alpha$ |
| $\frac12mv^2$ | $\frac12I\omega^2$ |
| $W = Fs$, $\;P = Fv$ | $W = M\theta$, $\;P = M\omega$ |
| momentum $mv$ | angular momentum $I\omega$ |

$\omega_0$ is the angular velocity at the start. The three equations of motion need a constant $\alpha$, as before.

## Worked example 1: switch on the fan
<!-- bite: b1be7e45-d00d-45a8-b0c4-ab96741ec97a -->

**A fan starts from rest and reaches 300 rpm in 5 s, speeding up steadily. Find its angular acceleration, and how many turns it makes in that time.**

First, $\omega = 300 \times \dfrac{2\pi}{60} = 31.4$ rad/s.

$$\begin{aligned}
\omega &= \omega_0 + \alpha t &&\text{put the values in} \\
31.4 &= 0 + 5\alpha &&\text{divide both sides by 5} \\
\alpha &= \mathbf{6.28 \text{ rad/s}^2}
\end{aligned}$$

$$\begin{aligned}
\theta &= \omega_0t + \tfrac12\alpha t^2 &&\text{put the values in} \\
&= 0 + \tfrac12(6.283)(25) &&\text{multiply} \\
&= 78.5 \text{ rad}
\end{aligned}$$

One turn is $2\pi$ rad, so it makes $\dfrac{78.5}{2\pi} = \mathbf{12.5 \text{ turns}}$.

![The angular velocity climbs in a straight line to 31.4 in 5 s. The area under it is 78.5 rad.](../images/rot-ex1.svg)

## How fast is a point on it?
<!-- bite: 6f8b91aa-7e93-457c-b098-56cb022a0370 -->

Two people stand on a roundabout, one near the middle and one at the edge. Both turn at the same $\omega$. But the one at the edge covers a far bigger circle in the same time.

> **A point at a distance $r$ from the axis has speed $v = r\omega$, tangential acceleration $a_t = r\alpha$, and normal acceleration $a_n = r\omega^2$ towards the axis.**

These come from the bend in kinematics: $a_t$ changes the speed, and $a_n = \dfrac{v^2}{r} = r\omega^2$ turns the path.

![A disc with two points. The outer one has the longer velocity arrow. Its acceleration has a part along the circle and a part to the centre.](../images/rot-point.svg)

## Worked example 2: a point on the rim
<!-- bite: 2b06ed58-d756-4d61-9b63-fc9d7b5881be -->

**A wheel of radius 0.3 m is turning at 10 rad/s, and its angular acceleration is 20 rad/s². Find the speed and the acceleration of a point on its rim.**

$v = r\omega = 0.3 \times 10 = \mathbf{3 \text{ m/s}}$

- $a_t = r\alpha = 0.3 \times 20 = 6$ m/s²
- $a_n = r\omega^2 = 0.3 \times 100 = 30$ m/s²

$$\begin{aligned}
a &= \sqrt{a_t^2 + a_n^2} &&\text{put the values in} \\
&= \sqrt{36 + 900} &&\text{add, and take the root} \\
&= \mathbf{30.6 \text{ m/s}^2}
\end{aligned}$$

![At the rim, 6 along the circle and 30 to the centre give 30.6.](../images/rot-ex2.svg)

## What makes it turn
<!-- bite: 4bad1e47-42af-4ce0-a461-137a185518b5 -->

For a rigid body we found $L = I\omega$. Put it in the moment equation $\sum M = \dfrac{dL}{dt}$. $I$ doesn't change, so:

> **The equation of rotational motion about a fixed axis $O$ is $\sum M_O = I_O\alpha$.**

## The moments of inertia to know
<!-- bite: 434be24d-737a-49a8-9da3-b79db3bd72b3 -->

The moments of inertia that you need most, for a mass $m$:

| Body | Axis | $I$ |
| :--- | :--- | :--- |
| Hoop, radius $r$ | centre | $mr^2$ |
| Disc or solid cylinder | centre | $\frac12mr^2$ |
| Solid ball | centre | $\frac25mr^2$ |
| Rod, length $l$ | middle | $\frac{1}{12}ml^2$ |
| Rod, length $l$ | one end | $\frac13ml^2$ |

To move from $G$ to another axis a distance $d$ away, use the **parallel-axis theorem**: $I_O = I_G + md^2$.

![The five bodies, each with its axis and its moment of inertia.](../images/rot-table.svg)

## Worked example 3: stopping a grinding wheel
<!-- bite: f186bfc8-13d3-4c26-8aa0-d21caf0155e3 -->

**A 20 kg grinding wheel is a disc of radius 0.3 m. It turns at 40 rad/s when the power goes off, and friction stops it steadily in 8 s. Find the moment of the friction.**

$$\begin{aligned}
I &= \tfrac12mr^2 &&\text{put the values in} \\
&= \tfrac12 \times 20 \times 0.09 &&\text{multiply} \\
&= 0.9 \text{ kg m}^2
\end{aligned}$$

$$\begin{aligned}
\omega &= \omega_0 + \alpha t &&\text{put the values in} \\
0 &= 40 + 8\alpha &&\text{take 40 from both sides, and divide by 8} \\
\alpha &= -5 \text{ rad/s}^2
\end{aligned}$$

$$\begin{aligned}
M &= I\alpha &&\text{put the values in} \\
&= 0.9 \times (-5) &&\text{multiply} \\
&= -4.5 \text{ N m}
\end{aligned}$$

So the friction has a moment of $\mathbf{4.5 \text{ N m}}$, against the turning.

![A disc turning at 40 rad/s, with a friction moment of 4.5 N m the other way.](../images/rot-ex3.svg)

## Worked example 4: the bucket falls into the well
<!-- bite: 061399f2-72df-428c-89ad-3a39535a635f -->

**A rope is wound on a drum, a disc of mass 8 kg and radius 0.25 m. A 4 kg bucket hangs from the rope. The drum is let go. Find the acceleration of the bucket and the tension.**

There are two bodies: the bucket falls, and the drum turns. The rope joins them, so $a = r\alpha$.

![A drum with a rope and a bucket. T pulls the bucket up, and T turns the drum.](../images/rot-ex4.svg)

The bucket, with down as positive: $mg - T = ma$, so $40 - T = 4a$.

The drum, with $I = \frac12(8)(0.25)^2 = 0.25$:

$$\begin{aligned}
Tr &= I\alpha &&\text{put } \alpha = \tfrac ar \text{ in} \\
Tr &= I\frac ar &&\text{divide both sides by } r \\
T &= \frac{I}{r^2}a &&\text{put the values in} \\
T &= \frac{0.25}{0.0625}a &&\text{divide} \\
T &= 4a
\end{aligned}$$

Put this in the bucket's equation:

$$\begin{aligned}
40 - 4a &= 4a &&\text{add } 4a \text{ to both sides} \\
40 &= 8a &&\text{divide both sides by 8} \\
a &= \mathbf{5 \text{ m/s}^2}
\end{aligned}$$

Then $T = 4 \times 5 = \mathbf{20 \text{ N}}$. It is less than the weight of 40 N, because the bucket is speeding up downwards.

## Energy of turning
<!-- bite: acab1be5-11c3-4e2a-8f78-fa6d37ced426 -->

Each particle has $\frac12mv^2$, and $v = r\omega$. Add them all up:

> **The kinetic energy of rotation is $\frac12I\omega^2$, and the work done by a moment is $M\theta$.**

Everything else about energy is as before. For a body that falls while it turns, the potential energy is $Mgh$, with $h$ the drop of its **centre of mass**.

## Worked example 5: a falling gate
<!-- bite: 8fd1672e-7d3f-46fe-9b04-ef44b8bcb812 -->

**A uniform rod 1.2 m long is hinged at one end. It is held level and let go. How fast is it turning when it hangs straight down, and how fast is its free end?**

$G$ is in the middle, so it drops $\dfrac l2$. About the hinge, $I = \frac13ml^2$.

$$\begin{aligned}
mg\frac l2 &= \tfrac12I\omega^2 &&\text{put } I = \tfrac13ml^2 \text{ in} \\
mg\frac l2 &= \tfrac16ml^2\omega^2 &&\text{divide both sides by } ml \text{, and multiply by 6} \\
3g &= l\omega^2 &&\text{divide both sides by } l \\
\omega^2 &= \frac{3g}{l} &&\text{put the values in} \\
&= 25 &&\text{take the positive square root} \\
\omega &= \mathbf{5 \text{ rad/s}}
\end{aligned}$$

The free end: $v = r\omega = 1.2 \times 5 = \mathbf{6 \text{ m/s}}$.

![The rod swings from level to straight down. G drops 0.6 m, and the end moves at 6 m/s.](../images/rot-ex5.svg)

A stone that falls 1.2 m reaches only $\sqrt{24} = 4.9$ m/s. The end of the rod is faster than free fall!

## A body that swings
<!-- bite: 477951f6-06d9-4b9c-8e46-993d71231c6e -->

Hang a ruler from a nail through one end, push it a little, and let it go. It swings like the pendulum of a clock.

> **A compound pendulum is a rigid body that swings about a fixed level axis under its own weight. For small swings, its period is $T = 2\pi\sqrt{\dfrac{I_O}{mgh}}$.**

The **period** is the time for one full swing, there and back. $h$ is the distance from the axis $O$ to $G$. (Careful: here $T$ is a time, not a tension.)

## Why it swings like that
<!-- bite: 6d0aeb20-bacf-4190-9149-e817641f0114 -->

Where does that period come from? At a small angle $\theta$ the weight has a moment $-mgh\sin\theta$, and for small angles $\sin\theta \approx \theta$. So $I_O\alpha = -mgh\theta$. This is the same pattern as $a = -\omega^2x$ for a mass on a spring, which repeats every $\dfrac{2\pi}{\omega}$ seconds.

![A body hanging from O. Its weight acts at G, a distance h away, and pulls it back to the middle.](../images/rot-pendulum.svg)

## Worked example 6: a swinging rod
<!-- bite: 13cd58bf-c828-4b72-9d73-f70611f60a03 -->

**A uniform rod 0.6 m long swings about one end. Find its period.**

$I_O = \frac13ml^2$ and $h = \dfrac l2$.

$$\begin{aligned}
T &= 2\pi\sqrt{\frac{I_O}{mgh}} &&\text{put } I_O \text{ and } h \text{ in} \\
&= 2\pi\sqrt{\frac{ml^2/3}{mgl/2}} &&\text{cancel } m \text{ and one } l \\
&= 2\pi\sqrt{\frac{2l}{3g}} &&\text{put the values in} \\
&= 2\pi\sqrt{\frac{1.2}{30}} &&\text{divide, and take the root} \\
&= 2\pi \times 0.2 &&\text{multiply} \\
&= \mathbf{1.26 \text{ s}}
\end{aligned}$$

![The rod swings 0.3 m from the axis to G, and one full swing takes 1.26 s.](../images/rot-ex6.svg)

The mass cancelled again. A heavy rod and a light one of the same length swing together.

## Worked example 7: clay lands on a turntable
<!-- bite: eb46a926-a1aa-4a8e-9590-f42a7e49c8f0 -->

**A turntable with $I = 0.5$ kg m² turns freely at 6 rad/s. A 2 kg lump of clay drops straight down onto it, 0.5 m from the axis, and sticks. Find the new angular velocity.**

The clay comes straight down, so it brings no turning with it. There is no external moment about the axis, so $I\omega$ is kept.

The new moment of inertia is $0.5 + mr^2 = 0.5 + 2(0.25) = 1$ kg m².

$$\begin{aligned}
I_1\omega_1 &= I_2\omega_2 &&\text{put the values in} \\
0.5 \times 6 &= 1 \times \omega_2 &&\text{multiply} \\
\omega_2 &= \mathbf{3 \text{ rad/s}}
\end{aligned}$$

![Before: the empty turntable at 6 rad/s. After: with the clay on it, 3 rad/s.](../images/rot-ex7.svg)

## Fixed axis on one page
<!-- bite: f61ad238-1994-4c44-b709-2b67651239e6 -->

1. Turn rpm into rad/s: multiply by $\dfrac{2\pi}{60}$.
2. Constant $\alpha$: use the three equations with $\theta$, $\omega$ and $\alpha$.
3. A point at $r$: $v = r\omega$, $a_t = r\alpha$, $a_n = r\omega^2$.
4. **Asked for $\alpha$, a tension or a moment:** $\sum M_O = I_O\alpha$. With a rope, also write $F = ma$ for the hanging body, and join them with $a = r\alpha$.
5. **Asked for a speed after an angle or a drop:** $mgh = \frac12I_O\omega^2$, with $h$ the drop of $G$.
6. **A hit, or a change of shape:** $I\omega$ before = $I\omega$ after.
7. **A swing:** $T = 2\pi\sqrt{\dfrac{I_O}{mgh}}$.

**Traps:** $I$ must be about the axis that the body turns on. With a heavy pulley, the two tensions are **not** equal: their difference turns it.

## Check your understanding
<!-- bite: 0cbed5da-240f-4909-8863-60f3d2592ef3 -->

1. <!-- q: mcq id="d377d433" -->
   Two children sit on a turning roundabout, one at 1 m from the middle and one at 2 m. Which is true?

   - [ ] Both have the same speed
   - [x] Both have the same angular velocity, and the outer one has twice the speed
   - [ ] The outer one has twice the angular velocity
   - [ ] The inner one is faster

   <details><summary>Answer</summary>

   A rigid body has one $\omega$. The speed is $r\omega$, so twice the distance means twice the speed.

   </details>

2. <!-- q: gap id="afac7d71" answers="moment of inertia|I;moment|torque" -->
   In turning, the job of mass is done by the ___, and the job of force is done by the ___.

   <details><summary>Answer</summary>

   $M = I\alpha$ matches $F = ma$: the moment of inertia $I$ is like mass, and the moment $M$ is like force.

   </details>

3. <!-- q: mcq id="cc7beb10" -->
   A hoop and a disc have the same mass and the same radius. The same moment acts on each. Which one speeds up faster?

   - [ ] The hoop
   - [x] The disc
   - [ ] They are the same
   - [ ] It depends on the colour

   <details><summary>Answer</summary>

   The hoop has $I = mr^2$ and the disc has $\frac12mr^2$. The disc has the smaller $I$, so its $\alpha = \frac MI$ is bigger.

   </details>

4. <!-- q: open id="0216ee22" -->
   Why is a door handle put far from the hinge?

   <details><summary>Answer</summary>

   The moment is the force times the distance from the hinge. Far from the hinge, a small force gives a big moment, so the door opens easily.

   </details>

## Check your understanding: worked problems
<!-- bite: 037b1a29-5750-471f-b4c2-449fff2f5dbf -->

1. <!-- q: exact id="470eaaad" answer="25" accept="25 rad" -->
   A wheel at rest speeds up at 2 rad/s² for 5 s. Through what angle does it turn, in radians?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \theta &= \omega_0t + \tfrac12\alpha t^2 &&\text{put the values in} \\
   &= 0 + \tfrac12(2)(25) &&\text{multiply} \\
   &= \mathbf{25 \text{ rad}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="c8aae0df" answer="6" accept="6 rad/s²|6 rad/s^2" -->
   A disc of mass 10 kg and radius 0.4 m turns about its centre. A rope pulls along its rim with 12 N. Find its angular acceleration in rad/s².

   <details><summary>Answer</summary>

   $I = \frac12(10)(0.16) = 0.8$ kg m², and the moment is $12 \times 0.4 = 4.8$ N m.

   $$\begin{aligned}
   M &= I\alpha &&\text{put the values in} \\
   4.8 &= 0.8\alpha &&\text{divide both sides by 0.8} \\
   \alpha &= \mathbf{6 \text{ rad/s}^2}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="a5b8261a" answer="1.62" sigfigs="3" -->
   A uniform rod 1 m long swings about one end. Take $g = 10$ m/s². Its period is $2\pi\sqrt{\dfrac{2l}{3g}}$. Find it in seconds.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   T &= 2\pi\sqrt{\frac{2l}{3g}} &&\text{put the values in} \\
   &= 2\pi\sqrt{\frac{2}{30}} &&\text{divide, and take the root} \\
   &= 2\pi \times 0.2582 &&\text{multiply} \\
   &= \mathbf{1.62 \text{ s}}
   \end{aligned}$$

   </details>

4. <!-- q: open id="0cb5dc65" -->
   A 6 kg disc of radius 0.2 m has a rope wound on it, with a 2 kg stone hanging from the rope. Take $g = 10$ m/s². Use energy to find the speed of the stone after it has fallen 1 m from rest.

   <details><summary>Answer</summary>

   $I = \frac12(6)(0.04) = 0.12$ kg m², and $\omega = \dfrac vr = 5v$.

   $$\begin{aligned}
   mgh &= \tfrac12mv^2 + \tfrac12I\omega^2 &&\text{put the values in} \\
   20 &= \tfrac12(2)v^2 + \tfrac12(0.12)(25v^2) &&\text{multiply} \\
   20 &= v^2 + 1.5v^2 &&\text{add, then divide both sides by 2.5} \\
   v^2 &= 8 &&\text{take the positive square root} \\
   v &= \mathbf{2.83 \text{ m/s}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 48c310c5-7916-4b49-923e-3f844d830df9 -->

1. <!-- card: id="449a71db" --> How do you turn rpm into rad/s?

   <details><summary>Answer</summary>

   Multiply by $\dfrac{2\pi}{60}$.

   </details>

2. <!-- card: id="3d3858ad" --> State the velocity and the two accelerations of a point at distance $r$.

   <details><summary>Answer</summary>

   $v = r\omega$, $a_t = r\alpha$, $a_n = r\omega^2$ towards the axis.

   </details>

3. <!-- card: id="76d74e74" --> State the equation of rotation about a fixed axis.

   <details><summary>Answer</summary>

   $\sum M_O = I_O\alpha$.

   </details>

4. <!-- card: id="e0846c9e" --> What is the kinetic energy of rotation?

   <details><summary>Answer</summary>

   $\frac12I\omega^2$.

   </details>

5. <!-- card: id="a949f678" --> State the period of a compound pendulum.

   <details><summary>Answer</summary>

   $T = 2\pi\sqrt{\dfrac{I_O}{mgh}}$, for small swings, with $h$ the distance from the axis to $G$.

   </details>

6. <!-- card: id="cf701656" --> What is the moment of inertia of a rod about one end?

   <details><summary>Answer</summary>

   $\frac13ml^2$.

   </details>

## Before moving on
<!-- bite: e964dae3-6a82-4d19-9f24-050020e7d588 -->

You are done when you can, with the lesson closed:

- [ ] Fill in the "turning" column of the table from the "straight line" column.
- [ ] Solve the bucket and the drum with two equations.
- [ ] Say which $I$ and which $h$ to use for a hinged rod.

A fan stays where it is. A car wheel turns **and** goes to Ibadan. **Next:** [[rigid-body-dynamics/12-rotation-about-a-fixed-axis-and-plane-motion/02-plane-motion-of-a-rigid-body|Plane Motion of a Rigid Body]], where both happen at once.

## Related
<!-- bite: 1ca6767b-4918-4898-8129-479d59a6dd21 -->

- [[rigid-body-dynamics/11-systems-of-particles-and-rigid-bodies|Systems of Particles and Rigid Bodies]]: where $M = I\alpha$ comes from
- [[statics/07-moments-of-inertia|Moments of Inertia]]: how the values of $I$ are found

## About this lesson
<!-- bite: 66994750-3fd2-4758-8d00-9c400fdb37b0 -->

**Level:** Foundation. Part 1 of 2 on rotation and plane motion. **Covers:** angular displacement, velocity and acceleration, the motion of a point on a turning body, $M = I\alpha$, rope and drum problems, energy of rotation, the compound pendulum, and conservation of angular momentum about an axis. $g$ is taken as 10 m/s². Every answer is checked, and every picture drawn, by `scripts/diagrams/mechanics_124.py`.
