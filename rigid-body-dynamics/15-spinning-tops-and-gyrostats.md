---
id: ef5183f5-6548-4517-a314-21b220fcc76d
---

# Spinning Tops and Gyrostats

**Push a spinning top over and it doesn't fall; it walks sideways in a circle, at right angles to your push.**

## Before you start
<!-- bite: 090f57fe-1e94-411e-8d01-a80afeba4dd6 -->

- You can use $\mathbf L = I\boldsymbol\omega$, $\boldsymbol\tau = \dfrac{d\mathbf L}{dt}$ and the right-hand rule: [[rigid-body-dynamics/10-angular-velocity-and-angular-momentum|Angular Velocity and Angular Momentum]].

**What you will be able to do after this lesson:**

1. Say what a gyroscope and a gyrostat are.
2. Explain why a spinning top doesn't fall.
3. Work out how fast it precesses.
4. Say how fast a top must spin to stand up straight.

## What a gyroscope is
<!-- bite: 6189e38c-ed9a-47a5-8d0a-9f1a89ed3243 -->

Balance a coin on its edge. It falls. Now flick it so that it spins. It stands there as if it had read a book on physics.

> **A gyroscope is a wheel or disc that spins fast about an axle which is free to point in any direction.**

> **A gyrostat is a body that carries a spinning wheel inside it, fixed to its case.**

A child's top is a gyroscope that stands on one leg. A box with a spinning wheel hidden inside is a gyrostat: from outside it looks dead, but try to turn it over, and it argues.

![A top on its point, a wheel in rings that lets it point anywhere, and a box with a wheel inside.](images/top-three.svg)

## Three motions of a top
<!-- bite: 2964e4e2-1417-4c79-b995-2468c2f4d837 -->

> **Spin is the fast turning about the top's own axle. Precession is the slow turning of the axle itself round a vertical line. Nutation is the small nodding of the axle up and down as it goes round.**

![A leaning top: spin about its axle, precession round the vertical, and nutation as a wavy path.](images/top-motions.svg)

Think of a person who walks round a compound (precession) while turning a ring on their finger (spin) and nodding to greet people (nutation).

## Why it doesn't fall
<!-- bite: 9ed26196-98c3-442c-8b97-181f57fa59de -->

Hold one end of a wheel's axle on a stand, with the wheel spinning. The weight pulls down.

1. The weight has a **torque** about the stand. By the right-hand rule, this torque is **level**, pointing sideways.
2. A torque adds to $\mathbf L$, in **its own direction**. In a short time $\Delta t$ it adds $\boldsymbol\tau\,\Delta t$.
3. The wheel already has a large $\mathbf L$ along the axle. Add a small **sideways** arrow to it, and it gets no longer. It only **turns** sideways.
4. So the axle moves sideways, and not down.

![From above: a long arrow L, a short arrow tau delta t across its tip, and the new L turned a little.](images/top-why.svg)

If the wheel **isn't** spinning, there is no $\mathbf L$ to turn. The torque makes one from nothing, about the level line. That is what we call *falling*.

## How fast does it precess?
<!-- bite: e87bf6de-444d-440e-8659-4114523615a6 -->

In a time $\Delta t$ the arrow $\mathbf L$ turns through a small angle $\Delta\phi$. For a small angle, the angle is the short side over the long side:

$$\begin{aligned}
\Delta\phi &= \frac{\tau\,\Delta t}{L} &&\text{divide by Δt} \\
\frac{\Delta\phi}{\Delta t} &= \frac{\tau}{L} &&\text{this is the rate of precession} \\
\Omega &= \frac{\tau}{L} &&\text{put τ = mgr and L = Iω in} \\
&= \boldsymbol{\frac{mgr}{I\omega}}
\end{aligned}$$

> **A fast gyroscope precesses at $\Omega = \dfrac{mgr}{I\omega}$, in rad/s.**

- $r$ is the distance from the support to the centre of mass.
- $I$ and $\omega$ belong to the **spin**.
- $\Omega$ is a capital *omega*.

## A slower spin walks faster
<!-- bite: f4312a02-8243-4110-99b6-5ce94ea2529f -->

In $\Omega = \dfrac{mgr}{I\omega}$, look where $\omega$ is: **below** the line. So a top that is running down precesses **faster** and faster, until it falls over.

![The precession rate falls as the spin grows: a curve like one over omega.](images/top-rate.svg)

## Worked example 1: a wheel on a string
<!-- bite: c8d92482-6b5c-4814-b016-8365e177f069 -->

**A 2 kg bicycle wheel is a ring of radius 0.3 m. It spins at 40 rad/s. One end of its axle hangs on a string, 0.15 m from the wheel. Find the rate of precession, and the time for one trip round. Take $g = 10$ m/s².**

$$\begin{aligned}
I &= mR^2 &&\text{put the values in} \\
&= 2 \times 0.3^2 &&\text{multiply} \\
&= 0.18 \text{ kg m}^2
\end{aligned}$$

$$\begin{aligned}
\Omega &= \frac{mgr}{I\omega} &&\text{put the values in} \\
&= \frac{2 \times 10 \times 0.15}{0.18 \times 40} &&\text{multiply} \\
&= \frac{3}{7.2} &&\text{divide} \\
&= \mathbf{0.417 \text{ rad/s}}
\end{aligned}$$

$$\begin{aligned}
T &= \frac{2\pi}{\Omega} &&\text{put the value in} \\
&= \frac{6.283}{0.4167} &&\text{divide} \\
&= \mathbf{15.1 \text{ s}}
\end{aligned}$$

![A wheel held by a string at one end of its axle, going slowly round.](images/top-ex1.svg)

The wheel hangs by **one** end and doesn't drop. Do this at a party once in your life.

## What if the top leans?
<!-- bite: 1889ecf2-85cb-43b9-b388-bbba624a9cd4 -->

A top leans at an angle $\theta$ from the vertical. Two things shrink together:

- the torque is $mgr\sin\theta$;
- only the **level** part of $\mathbf L$ has to turn, and that is $L\sin\theta$.

$$\begin{aligned}
\Omega &= \frac{mgr\sin\theta}{L\sin\theta} &&\text{cancel sin θ} \\
&= \boldsymbol{\frac{mgr}{I\omega}}
\end{aligned}$$

![A leaning top: its level part L sin theta goes round in a circle.](images/top-lean.svg)

The angle cancels. A top that leans a lot and one that leans a little go round **equally fast**, as long as they spin fast.

## Worked example 2: a wooden top
<!-- bite: 30aebf01-e55a-4778-981a-75829c7a58d2 -->

**A 0.1 kg top has $I = 5 \times 10^{-5}$ kg m² about its axle. Its centre of mass is 3 cm from the point. It spins at 200 rad/s. Find $\Omega$. Take $g = 10$ m/s².**

$$\begin{aligned}
\Omega &= \frac{mgr}{I\omega} &&\text{put the values in} \\
&= \frac{0.1 \times 10 \times 0.03}{5 \times 10^{-5} \times 200} &&\text{multiply} \\
&= \frac{0.03}{0.01} &&\text{divide} \\
&= \mathbf{3 \text{ rad/s}}
\end{aligned}$$

That is about one trip round in 2 seconds.

![The wooden top with its weight, its spin and its precession.](images/top-ex2.svg)

## Worked example 3: read the spin from the walk
<!-- bite: 4bde902f-33f1-47bd-885e-08751759438e -->

**The same top now goes round at 5 rad/s. How fast is it spinning?**

$$\begin{aligned}
\Omega &= \frac{mgr}{I\omega} &&\text{make ω the subject} \\
\omega &= \frac{mgr}{I\Omega} &&\text{put the values in} \\
&= \frac{0.03}{5 \times 10^{-5} \times 5} &&\text{multiply below} \\
&= \frac{0.03}{2.5 \times 10^{-4}} &&\text{divide} \\
&= \mathbf{120 \text{ rad/s}}
\end{aligned}$$

![Two points on the curve of precession against spin: 200 with 3, and 120 with 5.](images/top-ex3.svg)

It has slowed from 200 to 120, and it walks faster. The end is near.

## Which way does it go round?
<!-- bite: 03482ecc-7b5c-4a74-a613-4d5917354b8a -->

Use the right hand twice.

1. **Spin:** curl your fingers with the spin. The thumb gives $\mathbf L$.
2. **Torque:** find the direction of $\mathbf r \times m\mathbf g$.
3. The tip of $\mathbf L$ **chases the torque**.

For a top on its point the result is simple: **it precesses the same way round as it spins**. Seen from above, an anticlockwise spin gives an anticlockwise walk.

![From above, the spin and the precession are both anticlockwise.](images/top-way.svg)

## How fast is fast enough?
<!-- bite: 73502e14-ade4-49c6-a1e1-5073fb6c462e -->

The formula for $\Omega$ is for a **fast** top. Now ask the opposite question. How slow is too slow?

> **A top can stand straight up, "asleep", only if $\omega \ge \dfrac{2\sqrt{Amgr}}{I}$.**

- $I$ is about the axle, as before.
- $A$ is the moment of inertia about a line **across** the axle, through the point.
- The full proof needs the exact equations of a top, so take this result on trust here.

A **sleeping top** spins so steadily that it seems not to move at all. When friction brings $\omega$ below this limit, it wakes up, wobbles and falls.

![A line of spin speeds: the top falls below the limit and sleeps above it.](images/top-sleep.svg)

## Worked example 4: wake-up time
<!-- bite: 668d138c-717e-4c02-91b0-a211b9ca608f -->

**For the wooden top, $I = 5 \times 10^{-5}$, $A = 1.2 \times 10^{-4}$ kg m² and $mgr = 0.03$ N m. Find the slowest spin at which it can sleep.**

$$\begin{aligned}
\omega &= \frac{2\sqrt{A\,mgr}}{I} &&\text{put the values in} \\
&= \frac{2\sqrt{1.2 \times 10^{-4} \times 0.03}}{5 \times 10^{-5}} &&\text{multiply under the root} \\
&= \frac{2\sqrt{3.6 \times 10^{-6}}}{5 \times 10^{-5}} &&\text{take the root} \\
&= \frac{2 \times 1.897 \times 10^{-3}}{5 \times 10^{-5}} &&\text{divide} \\
&= \mathbf{75.9 \text{ rad/s}}
\end{aligned}$$

That is about 725 turns a minute. A good flick of a string gives much more.

![The top asleep at 200 rad/s, and falling at 60 rad/s.](images/top-ex4.svg)

## When you force it to turn
<!-- bite: b17b0cab-4342-423b-a83d-c142e2e7a52e -->

Turn a spinning wheel yourself at a rate $\Omega$, and it needs a torque:

$$\tau = I\omega\Omega \quad \text{(when the turn is at right angles to the axle)}$$

**Worked example 5. A ship's turbine has $I = 50$ kg m² and spins at 300 rad/s, with its axle along the ship. The ship turns at 0.02 rad/s. What torque must the bearings give?**

$$\begin{aligned}
\tau &= I\omega\Omega &&\text{put the values in} \\
&= 50 \times 300 \times 0.02 &&\text{multiply} \\
&= \mathbf{300 \text{ N m}}
\end{aligned}$$

![A ship that turns, with a spinning turbine whose bearings push up at one end and down at the other.](images/top-ex5.svg)

The bearings push up at one end and down at the other, although the ship only turned left. An engineer who forgets this buys new bearings.

## What gyrostats are good for
<!-- bite: 5936f9cb-0dfc-4df6-a7b8-41baf1b41246 -->

- **Gyrocompass:** a spinning wheel that finds true north on a ship, with no magnet.
- **Stabiliser:** a heavy flywheel in a boat that resists rolling.
- **Spacecraft:** motors speed up or tilt wheels inside, and the craft turns the other way. No fuel is burned.
- **The Earth** is a top too. The Sun and the Moon pull on its fat waist, and its axis goes round once in about 26 000 years.

![A ship, a spacecraft and the leaning Earth.](images/top-uses.svg)

Phones measure turning too, but with tiny vibrating parts, not with a spinning wheel.

## Common pitfalls
<!-- bite: adb1c722-3c15-4b0e-a3c6-40ce09b00f87 -->

- **"The spin cancels gravity."** It doesn't. The support still carries the whole weight. The spin only changes what the **torque** does.
- **Mixing $\omega$ and $\Omega$.** Small omega is the fast spin; capital Omega is the slow walk.
- **Using the wrong $r$.** It goes from the **support** to the centre of mass. It is not the radius of the wheel.
- **Using $\Omega = \frac{mgr}{I\omega}$ for a slow top.** It is only good when $\omega$ is much bigger than $\Omega$.

## Check your understanding
<!-- bite: 3b1f69af-d9ce-44ae-af59-cfa9cda27415 -->

1. <!-- q: mcq id="312c5a9c" -->
   A top slows down because of friction. Its precession becomes

   - [x] faster
   - [ ] slower
   - [ ] the same
   - [ ] zero

   <details><summary>Answer</summary>

   $\omega$ is below the line in $\Omega = \frac{mgr}{I\omega}$.

   </details>

2. <!-- q: mcq id="ce726b22" -->
   What is the slow turning of a top's axle round the vertical called?

   - [ ] spin
   - [x] precession
   - [ ] nutation
   - [ ] rolling

   <details><summary>Answer</summary>

   Nutation is the small nodding, and spin is the fast turning about the axle.

   </details>

3. <!-- q: mcq id="46c979ea" -->
   What does the weight's torque do to the $\mathbf L$ of a fast gyroscope with a level axle?

   - [ ] makes it longer
   - [ ] makes it shorter
   - [x] changes its direction only
   - [ ] nothing

   <details><summary>Answer</summary>

   The torque is at right angles to $\mathbf L$.

   </details>

4. <!-- q: gap id="75b640ea" answers="gyrostat;nutation" -->
   A body with a spinning wheel fixed inside its case is a ___. The small nodding of a top's axle is called ___.

   <details><summary>Answer</summary>

   The first resists being turned over, though it looks still from outside.

   </details>

5. <!-- q: open id="c5f921be" -->
   Why does a bicycle wheel that isn't spinning simply fall when it is hung by one end of its axle?

   <details><summary>Answer</summary>

   It has no angular momentum along its axle to be turned sideways. The torque of the weight builds up a new angular momentum about the level line through the support, and that motion is falling.

   </details>

## Check your understanding: worked problems
<!-- bite: ab185dd0-0e65-4f12-b855-c738fc202f5c -->

1. <!-- q: open id="374be967" -->
   A gyroscope is a 0.5 kg disc of radius 0.04 m, spinning at 300 rad/s. The support is 0.05 m from its centre. Find $\Omega$. Take $g = 10$ m/s².

   <details><summary>Answer</summary>

   $I = \frac12mR^2 = \frac12 \times 0.5 \times 0.04^2 = 4 \times 10^{-4}$ kg m².

   $$\begin{aligned}
   \Omega &= \frac{mgr}{I\omega} &&\text{put the values in} \\
   &= \frac{0.5 \times 10 \times 0.05}{4 \times 10^{-4} \times 300} &&\text{multiply} \\
   &= \frac{0.25}{0.12} &&\text{divide} \\
   &= \mathbf{2.08 \text{ rad/s}}
   \end{aligned}$$

   </details>

2. <!-- q: open id="c248fce1" -->
   A toy gyroscope with $mgr = 0.02$ N m goes round once in 4 s. $I = 4 \times 10^{-5}$ kg m². Find its spin.

   <details><summary>Answer</summary>

   $\Omega = \dfrac{2\pi}{4} = 1.571$ rad/s.

   $$\begin{aligned}
   \Omega &= \frac{mgr}{I\omega} &&\text{make ω the subject} \\
   \omega &= \frac{mgr}{I\Omega} &&\text{put the values in} \\
   &= \frac{0.02}{4 \times 10^{-5} \times 1.571} &&\text{work it out} \\
   &= \mathbf{318 \text{ rad/s}}
   \end{aligned}$$

   </details>

3. <!-- q: open id="933036f4" -->
   A motorbike wheel has $I = 0.6$ kg m² and spins at 80 rad/s. The rider turns the bike at 0.5 rad/s. What torque does the wheel need?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \tau &= I\omega\Omega &&\text{put the values in} \\
   &= 0.6 \times 80 \times 0.5 &&\text{multiply} \\
   &= \mathbf{24 \text{ N m}}
   \end{aligned}$$

   </details>

4. <!-- q: open id="9ee0e495" -->
   A top has $I = 2 \times 10^{-4}$, $A = 5 \times 10^{-4}$ kg m² and $mgr = 0.08$ N m. Can it sleep at 50 rad/s?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \omega &= \frac{2\sqrt{A\,mgr}}{I} &&\text{put the values in} \\
   &= \frac{2\sqrt{4 \times 10^{-5}}}{2 \times 10^{-4}} &&\text{take the root} \\
   &= \frac{0.01265}{2 \times 10^{-4}} &&\text{divide} \\
   &= \mathbf{63.2 \text{ rad/s}}
   \end{aligned}$$

   50 is less than 63.2, so **no**: it wobbles and falls.

   </details>

## Flashcards
<!-- bite: f4b76b56-75f1-402a-947c-cd6a65dc2879 -->

1. <!-- card: id="b3a156a5" --> What is a gyroscope?

   <details><summary>Answer</summary>

   A wheel that spins fast about an axle which is free to point in any direction.

   </details>

2. <!-- card: id="3a1cfc25" --> What is a gyrostat?

   <details><summary>Answer</summary>

   A body that carries a spinning wheel inside it, fixed to its case.

   </details>

3. <!-- card: id="32e21fd3" --> Define precession.

   <details><summary>Answer</summary>

   The slow turning of a top's axle round a vertical line.

   </details>

4. <!-- card: id="2aba26e9" --> Define nutation.

   <details><summary>Answer</summary>

   The small nodding of a top's axle up and down as it goes round.

   </details>

5. <!-- card: id="51dd53ad" --> Give the rate of precession of a fast top.

   <details><summary>Answer</summary>

   $\Omega = \frac{mgr}{I\omega}$.

   </details>

6. <!-- card: id="ec18ccd3" --> Does the lean of a fast top change $\Omega$?

   <details><summary>Answer</summary>

   No. $\sin\theta$ cancels.

   </details>

7. <!-- card: id="b5a3888f" --> What is a sleeping top?

   <details><summary>Answer</summary>

   One that spins upright so steadily that it seems not to move.

   </details>

8. <!-- card: id="b2ae129f" --> What torque turns a spinning wheel at a rate $\Omega$?

   <details><summary>Answer</summary>

   $\tau = I\omega\Omega$, if the turn is at right angles to the axle.

   </details>

## Before moving on
<!-- bite: 011080c4-a76b-496b-b498-0c663a1fdb14 -->

You are done when you can, with the lesson closed:

- [ ] Explain with one arrow diagram why a top doesn't fall.
- [ ] Find the precession of a wheel on a string.
- [ ] Say what happens as the top slows down.

The Earth spins like a top, and it also goes round the Sun. What holds it there, and how fast must a rocket go to get away? **Next:** [[rigid-body-dynamics/23-gravitation-and-orbits|Gravitation and Orbits]].

## Related
<!-- bite: 328bd1ca-e669-4a04-80e3-51c20f03168d -->

- [[rigid-body-dynamics/14-motion-under-no-forces|Motion Under No Forces]] (coming soon): how a body spins when nothing pulls it

## About this lesson
<!-- bite: aff759e8-6c5c-4f7f-a3f0-ea8b5c83e5f8 -->

**Level:** Intermediate. **Covers:** gyroscopes and gyrostats, spin, precession and nutation, the fast-top formula, the sleeping top and gyroscopic torque. The formula for a fast top is an approximation, and it is compared with the exact equations of a top, step by step, in `scripts/diagrams/physics_101.py`, which also draws every picture.
