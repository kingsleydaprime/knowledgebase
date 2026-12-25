---
id: bc0c4dfa-6ba5-4c8d-823f-d93cccdc863c
---

# Systems of Particles and Rigid Bodies

**However many particles a thing is made of, one point of it, the centre of mass, moves as if all the mass and all the outside forces were there.**

## Before you start
<!-- bite: 58891590-568e-491a-a254-56e1f4573a0f -->

- You can use momentum, impulse and conservation of momentum: [[rigid-body-dynamics/03-energy-and-momentum-methods/02-energy-and-momentum-methods-2|Energy and Momentum Methods 2]].
- You can find a kinetic energy: [[rigid-body-dynamics/03-energy-and-momentum-methods/01-energy-and-momentum-methods-1|Energy and Momentum Methods 1]].
- You know the acceleration towards the centre on a circle: [[rigid-body-dynamics/02-kinetics-of-a-particle/02-kinetics-of-a-particle-2|Kinetics of a Particle 2]].

**What you will be able to do after this lesson:**

1. Find the centre of mass of a few particles.
2. Say how the centre of mass moves, using only the outside forces.
3. Split the kinetic energy into two parts.
4. Find an angular momentum, and use the moment equation.
5. Say what makes a body rigid, and which two equations rule its motion.

## What a system of particles is
<!-- bite: 8674c7ad-177f-4e62-b6bc-bb3c47af6d03 -->

Throw a spanner across the room. It wobbles and spins, and no two parts of it follow the same path. Yet there is one point that flies in a clean, smooth curve, just like a stone. Which point is that, and why?

> **A system of particles is any group of particles that we choose to study together. The internal forces are those the particles put on each other, and the external forces come from outside the group.**

## Inside or outside?
<!-- bite: 557848c4-5ee0-45dd-9e0f-0644735efe72 -->

You choose the group. For two boats tied together, the rope is internal. For one boat alone, the same rope is external.

![Three particles inside a dashed line. The forces between them come in equal and opposite pairs. One force comes from outside.](images/sys-group.svg)

## Where is the average?
<!-- bite: cffc02fc-0188-4433-b177-53bd1a77c6df -->

> **The centre of mass $G$ is the average position of the mass, with heavier particles counting more: $\bar x = \dfrac{\sum mx}{\sum m}$, and the same for $\bar y$.**

$\sum mx$ says: multiply each mass by its position, and add. $\sum m$ is the whole mass, $M$. Think of a seesaw: the balance point is nearer to the heavier child.

## Worked example 1: three on a line
<!-- bite: cc399e8b-4946-497e-a426-054589078bcb -->

**Masses of 2 kg, 3 kg and 5 kg are at $x = 0$, $x = 2$ and $x = 6$ m. Where is the centre of mass?**

$$\begin{aligned}
\bar x &= \frac{\sum mx}{\sum m} &&\text{put the values in} \\
&= \frac{2(0) + 3(2) + 5(6)}{2 + 3 + 5} &&\text{multiply, and add} \\
&= \frac{36}{10} &&\text{divide} \\
&= \mathbf{3.6 \text{ m}}
\end{aligned}$$

![Masses of 2, 3 and 5 kg on a line at 0, 2 and 6. The balance point is at 3.6.](images/sys-ex1.svg)

The middle of the line is 3, but $G$ is pulled towards the 5 kg.

## Worked example 2: in a plane
<!-- bite: feeb38af-7102-445b-864c-533967e6dda5 -->

**Masses of 1 kg, 2 kg and 3 kg are at $(0, 0)$, $(6, 0)$ and $(2, 4)$. Find the centre of mass.**

A table keeps it tidy:

| $m$ | $x$ | $y$ | $mx$ | $my$ |
| :-: | :-: | :-: | :-: | :-: |
| 1 | 0 | 0 | 0 | 0 |
| 2 | 6 | 0 | 12 | 0 |
| 3 | 2 | 4 | 6 | 12 |
| **6** | | | **18** | **12** |

$$\begin{aligned}
\bar x &= \frac{\sum mx}{\sum m} &&\text{put the totals in} \\
&= \frac{18}{6} &&\text{divide} \\
&= 3
\end{aligned}$$

$$\begin{aligned}
\bar y &= \frac{\sum my}{\sum m} &&\text{put the totals in} \\
&= \frac{12}{6} &&\text{divide} \\
&= 2
\end{aligned}$$

So $G$ is at $\mathbf{(3, 2)}$.

![A triangle of three masses with G at (3, 2), nearer to the 3 kg mass.](images/sys-ex2.svg)

## Why the inside forces vanish
<!-- bite: 2d15e45d-f387-4722-b46d-a8cd0636464b -->

Differentiate $M\bar x = \sum mx$ with respect to time. Positions become velocities, and then accelerations:

- $M\mathbf v_G = \sum m\mathbf v$: the total momentum is the whole mass times the velocity of $G$.
- $M\mathbf a_G = \sum m\mathbf a$, which is the sum of **all** the forces.

Now look at that sum. By Newton's third law, every internal force has an equal and opposite partner in the same group. They cancel in pairs! Only the outside is left:

## How the centre of mass moves
<!-- bite: a170aba4-d00c-43f9-b98e-2c5dbce01a40 -->

> **The motion of the centre of mass: $\sum\mathbf F_{\text{external}} = M\mathbf a_G$.**

So nothing inside can change the motion of $G$. A person falling can wave their arms as they like, and $G$ still follows the same curve. If there is no external force, $\mathbf v_G$ is constant, and that is conservation of momentum again.

![A spinning spanner in the air. Its ends make loops, but G follows a smooth curve.](images/sys-spanner.svg)

## Worked example 3: the pull on a pair
<!-- bite: c91c31ef-db80-46a7-bd68-0d4a7610ecb3 -->

**A 4 kg and a 6 kg block are joined by a spring on a smooth floor. A force of 20 N pulls the 6 kg block. What is the acceleration of the centre of mass?**

The blocks shake back and forth, and each one's motion is messy. But the spring is internal.

$$\begin{aligned}
\sum F_{\text{external}} &= Ma_G &&\text{put the values in} \\
20 &= 10a_G &&\text{divide both sides by 10} \\
a_G &= \mathbf{2 \text{ m/s}^2}
\end{aligned}$$

![Two blocks joined by a spring, with 20 N pulling the pair. G accelerates at 2.](images/sys-ex3.svg)

## Worked example 4: a rocket bursts
<!-- bite: a1668261-8958-4749-9bc0-98de98703ea5 -->

**A firework would land 60 m away. At the top of its path it bursts into two equal pieces. One piece falls straight down and lands 30 m away. Where does the other land? (Both land at the same moment.)**

The burst is internal, so $G$ still lands at 60 m. For two equal pieces, $G$ is halfway between them.

$$\begin{aligned}
\bar x &= \frac{x_1 + x_2}{2} &&\text{put the values in} \\
60 &= \frac{30 + x_2}{2} &&\text{multiply both sides by 2} \\
120 &= 30 + x_2 &&\text{take 30 from both sides} \\
x_2 &= \mathbf{90 \text{ m}}
\end{aligned}$$

![One piece lands at 30 m and the other at 90 m. The centre of mass still lands at 60 m.](images/sys-ex4.svg)

## Two kinds of moving energy
<!-- bite: 7b624d76-9acd-4d31-9a75-f9c432abf0e4 -->

A swarm of bees can fly across the field, and inside the swarm each bee is also buzzing about. Both are motion, so both are energy.

> **The kinetic energy of a system is $\frac12Mv_G^2$ plus the kinetic energy of the motion relative to $G$.**

"Relative to $G$" means: as seen by someone who travels with $G$, so use $v - v_G$ for each particle.

## Worked example 5: split the energy
<!-- bite: 5ac556da-87cf-4008-9917-d694da96cf23 -->

**A 2 kg particle moves at 6 m/s towards a 4 kg particle at rest. Find the two parts of the kinetic energy.**

$$\begin{aligned}
v_G &= \frac{\sum mv}{\sum m} &&\text{put the values in} \\
&= \frac{2(6) + 4(0)}{6} &&\text{work it out} \\
&= 2 \text{ m/s}
\end{aligned}$$

- Moving with $G$: $\frac12Mv_G^2 = \frac12(6)(4) = \mathbf{12 \text{ J}}$.
- Relative to $G$, the velocities are $6 - 2 = 4$ and $0 - 2 = -2$. So the energy is $\frac12(2)(16) + \frac12(4)(4) = \mathbf{24 \text{ J}}$.

The total is $36$ J, and straight from the start, $\frac12(2)(36) = 36$ ✓.

![36 J is split into 12 J of the whole moving and 24 J relative to G.](images/sys-ex5.svg)

In a crash the 12 J can never be lost, because $v_G$ can't change. At most, the 24 J goes.

## Turning: what angular momentum is
<!-- bite: 255b63e1-3c12-4555-892e-4b850ae73cbc -->

Push a door near the hinge, and then at the handle. The same push does far more at the handle. For turning, the **distance from the axis** counts.

> **The moment of a force about a point $O$ is the force times its perpendicular distance from $O$: $M_O = Fd$. The angular momentum of a particle about $O$ is its momentum times the perpendicular distance from $O$: $L_O = mvd$.**

![The particle moves along a line. The distance d is measured from O at right angles to that line.](images/sys-ang.svg)

**Perpendicular distance** means the shortest distance from $O$ to the line that the arrow lies on. Moment is also called **torque**. We count anticlockwise as positive.

For a particle on a circle, $d = r$ and $v = r\omega$, where $\omega$ (say "omega") is how fast it turns, in radians per second. So $L = mr^2\omega$.

## Worked example 6: add the angular momenta
<!-- bite: 5f400743-d290-4d87-a8fe-8199800b026f -->

**A 2 kg particle passes $O$ at a distance of 3 m, at 5 m/s, going round anticlockwise. A 1 kg particle passes at a distance of 4 m, at 6 m/s, going round clockwise. Find the total angular momentum about $O$.**

$$\begin{aligned}
L_O &= m_1v_1d_1 - m_2v_2d_2 &&\text{clockwise is negative. Put the values in} \\
&= 2(5)(3) - 1(6)(4) &&\text{multiply} \\
&= 30 - 24 &&\text{subtract} \\
&= \mathbf{6 \text{ kg m}^2/\text{s}} \text{, anticlockwise}
\end{aligned}$$

![Two particles pass O on opposite sides of the balance: 30 anticlockwise and 24 clockwise.](images/sys-ex6.svg)

## The moment equation
<!-- bite: db123d6c-4ab2-4356-b373-7d327d49fa19 -->

Force changes momentum. In just the same way, moment changes angular momentum. And again the internal ones cancel in pairs, because the two partners pull along the same line.

> **The rate of change of angular momentum equals the total moment of the external forces: $\sum M_O = \dfrac{dL_O}{dt}$. It holds about a fixed point $O$, and about the centre of mass $G$.**

If there is no external moment, $L$ stays the same. That is **conservation of angular momentum**.

## Worked example 7: a turning dumb-bell
<!-- bite: e7800a9e-b56d-4376-a4c2-ecf72cc4ead5 -->

**Two 3 kg balls sit at the ends of a light rod 1 m long, which can turn about its middle. A moment of 6 N m is put on the rod. How fast does its turning speed up?**

Each ball is 0.5 m from the middle.

$$\begin{aligned}
L &= 2 \times mr^2\omega &&\text{put the values in} \\
&= 2 \times 3 \times 0.25\,\omega &&\text{multiply} \\
&= 1.5\omega
\end{aligned}$$

The rate of change of $\omega$ is called $\alpha$ (say "alpha"), the **angular acceleration**.

$$\begin{aligned}
M &= \frac{dL}{dt} &&\text{put } L = 1.5\omega \text{ in, and differentiate} \\
M &= 1.5\alpha &&\text{put } M = 6 \text{ in} \\
6 &= 1.5\alpha &&\text{divide both sides by 1.5} \\
\alpha &= \mathbf{4 \text{ rad/s}^2}
\end{aligned}$$

![Two 3 kg balls on a rod, 0.5 m each side of the axis, with a moment of 6 N m.](images/sys-ex7.svg)

## Worked example 8: pull your arms in
<!-- bite: 7f640884-06f3-4789-95d6-d54232389238 -->

**Two 2 kg masses turn at 2 rad/s on a light frame, each 0.8 m from the axis. A string pulls them in to 0.4 m. How fast do they turn then?**

The string pulls straight at the axis, so its distance $d$ is 0 and it has no moment. $L$ stays the same.

$$\begin{aligned}
2mr_1^2\omega_1 &= 2mr_2^2\omega_2 &&\text{divide both sides by } 2m \\
r_1^2\omega_1 &= r_2^2\omega_2 &&\text{put the values in} \\
0.64(2) &= 0.16\,\omega_2 &&\text{multiply, then divide both sides by 0.16} \\
\omega_2 &= \mathbf{8 \text{ rad/s}}
\end{aligned}$$

![The masses move from 0.8 m to 0.4 m, and the turning goes from 2 to 8 rad/s.](images/sys-ex8.svg)

Half the distance, four times the speed. This is what dancers do when they pull in their arms.

## What a rigid body is
<!-- bite: cbe81c7b-c9ad-4003-8105-2155c90fe9a2 -->

> **A rigid body is a system of particles in which the distance between any two particles never changes.**

A stone, a spanner, a wheel. (Nothing is perfectly rigid, but steel is close enough.) Because the shape can't change, every particle turns at the same $\omega$.

## The moment of inertia comes out
<!-- bite: dadbfd2a-511c-4703-b4fa-d37d29061077 -->

In a rigid body every particle turns at the same $\omega$, and that makes the angular momentum simple:

$$\begin{aligned}
L &= \sum mr^2\omega &&\omega \text{ is the same for all, so take it out} \\
&= \left(\sum mr^2\right)\omega &&\text{call the bracket } I \\
&= I\omega
\end{aligned}$$

$I$ is the **moment of inertia**. For real bodies the sum becomes an integral, and the answers are in [[statics/07-moments-of-inertia|Moments of Inertia]].

![A solid body cut into small pieces, each at its own distance r from the axis, all turning at the same rate.](images/sys-rigid.svg)

## A rigid body on one page
<!-- bite: cf0666ee-84cf-488c-a413-30fe6f3bbf61 -->

A rigid body that moves in a plane can do only two things: move along and turn. So it needs only two laws.

> **1. $\sum\mathbf F = M\mathbf a_G$ : the outside forces move the centre of mass.**
>
> **2. $\sum M_G = I_G\alpha$ : the outside moments about $G$ turn the body.**

1. Centre of mass: $\bar x = \dfrac{\sum mx}{\sum m}$.
2. Total momentum: $M\mathbf v_G$. It is kept when there is no external **force**.
3. Kinetic energy: $\frac12Mv_G^2$ + energy relative to $G$. For a rigid body, the second part is $\frac12I_G\omega^2$.
4. Angular momentum: $mvd$ for a particle, $I\omega$ for a rigid body. It is kept when there is no external **moment**.

**Traps:** internal forces never move $G$, but they **can** change the kinetic energy (a burst does). Use perpendicular distances for $d$.

## Check your understanding
<!-- bite: 3f7d1fa7-35ef-4163-b185-01c724dc0911 -->

1. <!-- q: mcq id="12f41bb5" -->
   An astronaut floats at rest, touching nothing. By moving their arms and legs, can they move their centre of mass?

   - [ ] Yes, if they kick hard enough
   - [x] No, because all those forces are internal
   - [ ] Yes, but only sideways
   - [ ] No, because they have no mass in space

   <details><summary>Answer</summary>

   No. Without an external force, the centre of mass keeps its velocity, which is zero. They can turn and change shape, but $G$ stays.

   </details>

2. <!-- q: gap id="fdff5275" answers="external|outside;moment|torque" -->
   Only ___ forces can change the motion of the centre of mass. Angular momentum is kept when there is no external ___.

   <details><summary>Answer</summary>

   External forces move $G$, and external moments change the angular momentum.

   </details>

3. <!-- q: mcq id="aa8d998a" -->
   What makes a body rigid?

   - [ ] It is heavy
   - [ ] It can't move
   - [x] The distance between any two of its particles never changes
   - [ ] All of its particles have the same velocity

   <details><summary>Answer</summary>

   The distances are fixed. The particles can still have different velocities, as in a turning wheel.

   </details>

4. <!-- q: open id="8093a621" -->
   A dancer turning on the spot pulls in their arms and turns faster. Explain why.

   <details><summary>Answer</summary>

   Nothing outside puts a moment on the dancer (the ice or floor has very little friction), so the angular momentum $I\omega$ stays the same. Pulling in the arms brings mass closer to the axis, so $I$ gets smaller. Then $\omega$ must get bigger.

   </details>

## Check your understanding: worked problems
<!-- bite: 27352edc-180b-40f8-9354-5cd8b0a9fa49 -->

1. <!-- q: exact id="749f503a" answer="4" accept="4 m" -->
   Masses of 1 kg, 4 kg and 5 kg are on a line at $x = 0$, $x = 2.5$ m and $x = 6$ m. Find the centre of mass in metres from 0.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \bar x &= \frac{\sum mx}{\sum m} &&\text{put the values in} \\
   &= \frac{0 + 10 + 30}{10} &&\text{add, and divide} \\
   &= \mathbf{4 \text{ m}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="284dfe45" answer="1.5" accept="1.5 m/s" -->
   A 3 kg particle moves at 4 m/s to the right, and a 5 kg particle moves at 0 m/s. Find the velocity of the centre of mass in m/s.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   v_G &= \frac{\sum mv}{\sum m} &&\text{put the values in} \\
   &= \frac{3(4) + 0}{8} &&\text{work it out} \\
   &= \mathbf{1.5 \text{ m/s}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="60d13eb5" answer="9" accept="9 rad/s" -->
   Two equal masses turn at 4 rad/s, each 0.6 m from the axis. They are pulled in to 0.4 m. Find the new rate of turning in rad/s.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   r_1^2\omega_1 &= r_2^2\omega_2 &&\text{put the values in} \\
   0.36(4) &= 0.16\,\omega_2 &&\text{multiply, then divide both sides by 0.16} \\
   \omega_2 &= \mathbf{9 \text{ rad/s}}
   \end{aligned}$$

   </details>

4. <!-- q: open id="3be56b64" -->
   A 1 kg particle at 8 m/s moves towards a 3 kg particle at rest. Find $v_G$, the total kinetic energy, and the most energy that a crash could lose.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   v_G &= \frac{\sum mv}{\sum m} &&\text{put the values in} \\
   &= \frac{8 + 0}{4} &&\text{divide} \\
   &= \mathbf{2 \text{ m/s}}
   \end{aligned}$$

   The total is $\frac12(1)(64) = \mathbf{32 \text{ J}}$. The part that moves with $G$ is $\frac12(4)(4) = 8$ J, and it can't be lost. So the most is $32 - 8 = \mathbf{24 \text{ J}}$, when they stick together.

   </details>

## Flashcards
<!-- bite: b8f5b7e2-88b2-4c07-9648-e8e99507fdce -->

1. <!-- card: id="c62ddb96" --> State the formula for the centre of mass.

   <details><summary>Answer</summary>

   $\bar x = \dfrac{\sum mx}{\sum m}$, and the same for $\bar y$.

   </details>

2. <!-- card: id="2a973796" --> How does the centre of mass move?

   <details><summary>Answer</summary>

   As if all the mass and all the external forces were there: $\sum\mathbf F = M\mathbf a_G$.

   </details>

3. <!-- card: id="b3cd3da1" --> Why do internal forces not move $G$?

   <details><summary>Answer</summary>

   They come in equal and opposite pairs, so they cancel.

   </details>

4. <!-- card: id="089d4ab8" --> What is the angular momentum of a particle about $O$?

   <details><summary>Answer</summary>

   $mvd$, where $d$ is the perpendicular distance from $O$ to its line of motion.

   </details>

5. <!-- card: id="39ae3050" --> State the moment equation.

   <details><summary>Answer</summary>

   The total external moment equals the rate of change of angular momentum, $\sum M_O = \dfrac{dL_O}{dt}$.

   </details>

6. <!-- card: id="b2515dfb" --> What is a rigid body?

   <details><summary>Answer</summary>

   A system of particles in which the distance between any two never changes.

   </details>

## Before moving on
<!-- bite: e08ff373-0ceb-4f91-9a7f-2ce36805086c -->

You are done when you can, with the lesson closed:

- [ ] Find the centre of mass of three particles with a table.
- [ ] Explain why a burst in the air doesn't move the landing point of $G$.
- [ ] Write the two laws for a rigid body in a plane.

The simplest rigid motion is a body that can only turn: a door, a fan, a wheel on an axle. **Next:** [[rigid-body-dynamics/12-rotation-about-a-fixed-axis-and-plane-motion/01-rotation-about-a-fixed-axis|Rotation About a Fixed Axis]], where the second law does all the work.

## Related
<!-- bite: 6c6b7a27-bc05-4e86-a726-8e585c8d8adb -->

- [[rigid-body-dynamics/03-energy-and-momentum-methods/02-energy-and-momentum-methods-2|Energy and Momentum Methods 2]]: conservation of momentum for two bodies
- [[statics/07-moments-of-inertia|Moments of Inertia]]: the values of $I$ for common shapes
- [[rigid-body-dynamics/10-angular-velocity-and-angular-momentum|Angular Velocity and Angular Momentum]]: the same ideas in three dimensions

## About this lesson
<!-- bite: 589cdf80-f111-4785-8ee4-34b17806aa72 -->

**Level:** Foundation. **Covers:** internal and external forces, the centre of mass and its motion, kinetic energy about the centre of mass, angular momentum, the moment equation, conservation of angular momentum, and the two laws for a rigid body in plane motion. Every answer is checked, and every picture drawn, by `scripts/diagrams/mechanics_124.py`.
