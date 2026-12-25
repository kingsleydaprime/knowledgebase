---
id: 0c6b20f8-b136-493c-aabf-22f89cea3a91
---

# Gravitation and Orbits

**The Moon is falling all the time, just like a mango, but it moves sideways so fast that it keeps missing the Earth.**

## Before you start
<!-- bite: 0ec38534-49cc-4b2f-ab8c-ce1a51023090 -->

- You know the force towards the centre of a circle, $\frac{mv^2}{r}$: [[rigid-body-dynamics/02-kinetics-of-a-particle/02-kinetics-of-a-particle-2|Kinetics of a Particle 2]].
- You can use kinetic and potential energy: [[rigid-body-dynamics/03-energy-and-momentum-methods/01-energy-and-momentum-methods-1|Energy and Momentum Methods 1]].
- You know when angular momentum is conserved: [[rigid-body-dynamics/10-angular-velocity-and-angular-momentum|Angular Velocity and Angular Momentum]].

**What you will be able to do after this lesson:**

1. Find the pull between two masses, and $g$ at any height.
2. State and use Kepler's three laws.
3. Find the speed and the time of an orbit.
4. Find an escape velocity.

## What gravitation is
<!-- bite: e9bfee8b-5079-4f09-9909-a77f5f72f430 -->

> **Newton's law of gravitation: every two masses pull each other with a force $F = \dfrac{Gm_1m_2}{r^2}$ along the line between them.**

- $r$ is the distance between their **centres**.
- $G = 6.67 \times 10^{-11}$ N m²/kg² is the **gravitational constant**. It is the same everywhere.
- $r^2$ is below the line, so at **twice** the distance the pull is a **quarter**.

![Two balls pulling each other with equal forces, and the pull at one, two and three times the distance.](images/grv-law.svg)

So you pull the Earth up exactly as hard as it pulls you down. The Earth is only too heavy to be impressed.

## Worked example 1: two friends
<!-- bite: 25df5814-fa80-49d3-a71d-5aa3dceebd0d -->

**Two 70 kg friends stand 1 m apart. How strongly do they attract each other?**

$$\begin{aligned}
F &= \frac{Gm_1m_2}{r^2} &&\text{put the values in} \\
&= \frac{6.67 \times 10^{-11} \times 70 \times 70}{1^2} &&\text{multiply} \\
&= \mathbf{3.27 \times 10^{-7} \text{ N}}
\end{aligned}$$

![Two people one metre apart with tiny arrows between them.](images/grv-ex1.svg)

That is less than the weight of a grain of sand. Gravity matters only when at least one body is **huge**. If you feel more than this, it isn't physics.

## Where g comes from
<!-- bite: 6c15809a-5a1d-4787-a5e6-951e247d2ffa -->

The weight of a mass $m$ near a planet of mass $M$ **is** this pull:

$$\begin{aligned}
mg &= \frac{GMm}{r^2} &&\text{cancel m} \\
g &= \boldsymbol{\frac{GM}{r^2}}
\end{aligned}$$

$m$ cancels. So a stone and a feather fall alike, if there is no air.

In this lesson, the Earth has $M = 5.97 \times 10^{24}$ kg and radius $R = 6.37 \times 10^6$ m.

![The Earth with g arrows that shrink with the height above it.](images/grv-g.svg)

## Worked example 2: g on the ground and in a space station
<!-- bite: 47c67ff3-3fc9-446d-8d5b-a1af9fd41237 -->

**Find $g$ at the Earth's surface, and 400 km above it.**

$$\begin{aligned}
g &= \frac{GM}{r^2} &&\text{put r = R in} \\
&= \frac{6.67 \times 10^{-11} \times 5.97 \times 10^{24}}{(6.37 \times 10^6)^2} &&\text{work it out} \\
&= \mathbf{9.81 \text{ m/s}^2}
\end{aligned}$$

At 400 km, $r = 6.37 \times 10^6 + 0.40 \times 10^6 = 6.77 \times 10^6$ m:

$$\begin{aligned}
g &= \frac{GM}{r^2} &&\text{put the new r in} \\
&= \frac{6.67 \times 10^{-11} \times 5.97 \times 10^{24}}{(6.77 \times 10^6)^2} &&\text{work it out} \\
&= \mathbf{8.69 \text{ m/s}^2}
\end{aligned}$$

![Bars: 9.81 on the ground and 8.69 at 400 km.](images/grv-ex2.svg)

Surprise: up there gravity is still 89% as strong. The people float because they and the station **fall together**, not because gravity has gone.

## Kepler's three laws
<!-- bite: c716c4a3-ca7e-4104-9e1b-07e522c6c462 -->

In the early 1600s Johannes Kepler studied years of careful notes on the planets, and found three rules.

> **1. Each planet moves on an ellipse, with the Sun at one focus.**

> **2. The line from the Sun to a planet sweeps out equal areas in equal times.**

> **3. The square of a planet's year grows as the cube of its average distance from the Sun: $T^2 \propto a^3$.**

- An **ellipse** is a stretched circle. Its two special points are the **foci** (one is a **focus**).
- $a$ is half the longest width of the ellipse. For a circle it is the radius.

![An ellipse with the Sun at one focus, and two shaded slices of equal area.](images/grv-kepler.svg)

## Why the second law is true
<!-- bite: 5598b19c-930f-4e2a-8813-ec5baf07fa5a -->

The Sun's pull points **along** the line to the planet. So its torque about the Sun is zero, and the planet's angular momentum $L$ never changes. In a time $\Delta t$ the line sweeps a thin triangle:

$$\text{area} = \frac12rv_\perp\Delta t = \frac{L}{2m}\Delta t$$

$v_\perp$ is the part of the speed across the line. $L$ is fixed, so equal times give equal areas.

It means that a planet moves **fast** when it is near the Sun and **slowly** when it is far. The Earth is nearest in January, whatever the weather in Jos may say.

![A planet with a long speed arrow near the Sun and a short one far from it.](images/grv-fast.svg)

## A circular orbit
<!-- bite: c4ccc453-ebfe-48ab-a860-3407d7920c15 -->

> **An orbit is the path of a body that goes round another one because of gravity.**

For a circle, the pull of gravity **is** the force towards the centre:

$$\begin{aligned}
\frac{mv^2}{r} &= \frac{GMm}{r^2} &&\text{cancel m and one r} \\
v^2 &= \frac{GM}{r} &&\text{take the root} \\
v &= \boldsymbol{\sqrt{\frac{GM}{r}}}
\end{aligned}$$

![A cannon on a high mountain. Slow balls hit the ground, and a fast one goes all the way round.](images/grv-cannon.svg)

The mass of the satellite cancelled. A bus and a spanner in the same orbit go equally fast. And a **higher** orbit is a **slower** one.

## Worked example 3: the space station
<!-- bite: 8d0fcc0d-e3d8-43ad-afdd-af9b1e3c34bc -->

**A station goes round 400 km above the Earth. Find its speed, and the time for one trip.**

$$\begin{aligned}
v &= \sqrt{\frac{GM}{r}} &&\text{put the values in} \\
&= \sqrt{\frac{3.982 \times 10^{14}}{6.77 \times 10^6}} &&\text{divide, and take the root} \\
&= \mathbf{7670 \text{ m/s}}
\end{aligned}$$

$$\begin{aligned}
T &= \frac{2\pi r}{v} &&\text{put the values in} \\
&= \frac{2\pi \times 6.77 \times 10^6}{7670} &&\text{work it out} \\
&= 5546 \text{ s} &&\text{divide by 60} \\
&= \mathbf{92.4 \text{ minutes}}
\end{aligned}$$

![The station's orbit, only a little bigger than the Earth.](images/grv-ex3.svg)

Lagos to Abuja in about 70 seconds. The people inside see a sunrise every hour and a half.

## The third law from the first page
<!-- bite: a4645ae0-5c2b-4a8e-a081-bffb94999f7a -->

Put $v = \dfrac{2\pi r}{T}$ into $v^2 = \dfrac{GM}{r}$:

$$\begin{aligned}
\frac{4\pi^2r^2}{T^2} &= \frac{GM}{r} &&\text{make T² the subject} \\
T^2 &= \boldsymbol{\frac{4\pi^2}{GM}\,r^3}
\end{aligned}$$

Everything in front of $r^3$ is the same for all bodies that go round the **same** $M$. That is Kepler's third law. For two of them:

$$\left(\frac{T_2}{T_1}\right)^2 = \left(\frac{r_2}{r_1}\right)^3$$

![A graph of T squared against a cubed for five planets: one straight line.](images/grv-third.svg)

## Worked example 4: a year on Mars
<!-- bite: a5560291-0b71-4280-8258-2452cca3f6d8 -->

**Mars is 1.52 times as far from the Sun as we are. How long is its year?**

$$\begin{aligned}
\left(\frac{T_2}{T_1}\right)^2 &= \left(\frac{r_2}{r_1}\right)^3 &&\text{T₁ is 1 year, and the ratio is 1.52} \\
T_2^2 &= 1.52^3 &&\text{cube} \\
&= 3.512 &&\text{take the root} \\
T_2 &= \mathbf{1.87 \text{ years}}
\end{aligned}$$

![The orbits of the Earth and Mars, with 1 year and 1.87 years.](images/grv-ex4.svg)

On Mars you would be about half your age. Your exams would still come.

## Worked example 5: a satellite that hangs still
<!-- bite: cec8eeb0-9908-46f9-9a7a-a7d2f0ad94d3 -->

**A TV satellite must go round once in 86 164 s, exactly as the Earth turns, so that it stays over one place. How high is it?**

$$\begin{aligned}
T^2 &= \frac{4\pi^2}{GM}\,r^3 &&\text{make r³ the subject} \\
r^3 &= \frac{GMT^2}{4\pi^2} &&\text{put the values in} \\
&= \frac{3.982 \times 10^{14} \times (86\,164)^2}{39.48} &&\text{work it out} \\
&= 7.488 \times 10^{22} &&\text{take the cube root} \\
r &= 4.215 \times 10^7 \text{ m}
\end{aligned}$$

Take away the Earth's radius: the height is $4.215 \times 10^7 - 0.637 \times 10^7 = 3.58 \times 10^7$ m, or about $\mathbf{35\,800}$ **km**.

![The Earth with a satellite far away over the equator, drawn to scale.](images/grv-ex5.svg)

This is called a **geostationary** orbit. That is why your dish never has to move.

## Energy far from the ground
<!-- bite: 5af1e26c-4b43-4351-9b95-6bfd2c07505e -->

Near the ground, potential energy is $mgh$. Far away $g$ shrinks, so we need a better formula.

> **The gravitational potential energy of two masses is $U = -\dfrac{GMm}{r}$. It is zero when they are infinitely far apart.**

The minus sign says that you are in a **hole**. You must *pay* energy to climb out, and at the very top you have zero.

![A curve like a well: deep near the planet, and rising towards zero far away.](images/grv-well.svg)

## Escape velocity
<!-- bite: 92396065-9a9a-4d6a-b0bd-66c447e6ddc2 -->

> **The escape velocity is the least speed at which a body must leave a planet so that it never falls back.**

To *just* escape, it arrives infinitely far away with nothing left. So the total energy is zero:

$$\begin{aligned}
\frac12mv^2 - \frac{GMm}{R} &= 0 &&\text{take the second term across, and cancel m} \\
\frac12v^2 &= \frac{GM}{R} &&\text{multiply by 2, and take the root} \\
v &= \boldsymbol{\sqrt{\frac{2GM}{R}}}
\end{aligned}$$

It is $\sqrt2$ times the speed of a circular orbit at the same distance. The mass of the rocket doesn't matter, but its fuel bill does.

## Worked example 6: leaving the Earth and the Moon
<!-- bite: 7b79b670-eafd-4d99-8e42-f62b8ab36cda -->

**Find the escape velocity from the Earth, and from the Moon ($M = 7.35 \times 10^{22}$ kg, $R = 1.74 \times 10^6$ m).**

$$\begin{aligned}
v &= \sqrt{\frac{2GM}{R}} &&\text{put the Earth's values in} \\
&= \sqrt{\frac{2 \times 3.982 \times 10^{14}}{6.37 \times 10^6}} &&\text{divide, and take the root} \\
&= \mathbf{11\,200 \text{ m/s}}
\end{aligned}$$

$$\begin{aligned}
v &= \sqrt{\frac{2GM}{R}} &&\text{put the Moon's values in} \\
&= \sqrt{\frac{2 \times 6.67 \times 10^{-11} \times 7.35 \times 10^{22}}{1.74 \times 10^6}} &&\text{divide, and take the root} \\
&= \mathbf{2370 \text{ m/s}}
\end{aligned}$$

![Two rockets: 11.2 km/s from the Earth and 2.37 km/s from the Moon.](images/grv-ex6.svg)

This is also why the Moon has no air. Its gas molecules moved fast enough to leave.

## Common pitfalls
<!-- bite: dbce16e6-6ba4-4052-85bf-cca88d815da9 -->

- **Height for distance.** $r$ is measured from the **centre**. Add the planet's radius.
- **"There is no gravity in space."** Then what holds the Moon?
- **$G$ and $g$.** $G$ is the same everywhere. $g$ changes with the planet and the height.
- **Kilometres in the formula.** Change them to metres first.
- **Using the third law for two different centres.** The Moon and Mars don't go round the same body.

## Check your understanding
<!-- bite: f39660f3-0a76-4e81-adc7-f94739475b56 -->

1. <!-- q: mcq id="668ea924" -->
   Two masses are moved to three times their distance. The pull between them becomes

   - [ ] a third
   - [ ] a sixth
   - [x] a ninth
   - [ ] nine times

   <details><summary>Answer</summary>

   $r^2$ is below the line, and $3^2 = 9$.

   </details>

2. <!-- q: mcq id="8eb5d3a0" -->
   Why do people float in a space station?

   - [ ] there is no gravity there
   - [ ] there is no air there
   - [x] they and the station fall together
   - [ ] the Moon pulls them up

   <details><summary>Answer</summary>

   $g$ is still about 8.7 m/s² there.

   </details>

3. <!-- q: mcq id="b0718ea9" -->
   Which satellite is faster?

   - [x] the one in the lower orbit
   - [ ] the one in the higher orbit
   - [ ] the heavier one
   - [ ] they are equally fast

   <details><summary>Answer</summary>

   $v = \sqrt{\frac{GM}{r}}$: a smaller $r$ gives a bigger $v$.

   </details>

4. <!-- q: gap id="b160cdfb" answers="ellipse;focus;areas" -->
   Kepler: a planet moves on an ___ with the Sun at one ___, and its line to the Sun sweeps out equal ___ in equal times.

   <details><summary>Answer</summary>

   These are the first and second laws.

   </details>

5. <!-- q: open id="85ada1ef" -->
   Explain why a planet moves faster when it is nearer to the Sun.

   <details><summary>Answer</summary>

   The Sun's pull has no torque about the Sun, so the planet's angular momentum $mrv_\perp$ stays the same. When $r$ is smaller, $v_\perp$ must be bigger.

   </details>

## Check your understanding: worked problems
<!-- bite: b088b65e-dd77-4667-93c5-7e89b6e80535 -->

1. <!-- q: open id="ea93d834" -->
   Find $g$ on the Moon. ($M = 7.35 \times 10^{22}$ kg, $R = 1.74 \times 10^6$ m.)

   <details><summary>Answer</summary>

   $$\begin{aligned}
   g &= \frac{GM}{r^2} &&\text{put the values in} \\
   &= \frac{6.67 \times 10^{-11} \times 7.35 \times 10^{22}}{(1.74 \times 10^6)^2} &&\text{work it out} \\
   &= \mathbf{1.62 \text{ m/s}^2}
   \end{aligned}$$

   </details>

2. <!-- q: open id="0bab9a6e" -->
   Jupiter is 5.20 times as far from the Sun as the Earth. How long is its year?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   T_2^2 &= 5.20^3 &&\text{cube} \\
   &= 140.6 &&\text{take the root} \\
   T_2 &= \mathbf{11.9 \text{ years}}
   \end{aligned}$$

   </details>

3. <!-- q: open id="04f0f02a" -->
   A planet has the same mass as the Earth, but half the radius. What is its escape velocity, if the Earth's is 11.2 km/s?

   <details><summary>Answer</summary>

   $v = \sqrt{\dfrac{2GM}{R}}$, so half the radius makes $v$ larger by $\sqrt2$.

   $11.2 \times 1.414 = \mathbf{15.8}$ km/s.

   </details>

4. <!-- q: open id="68c17381" -->
   A satellite goes round the Earth at $r = 1.00 \times 10^7$ m. Find its speed. ($GM = 3.982 \times 10^{14}$.)

   <details><summary>Answer</summary>

   $$\begin{aligned}
   v &= \sqrt{\frac{GM}{r}} &&\text{put the values in} \\
   &= \sqrt{\frac{3.982 \times 10^{14}}{1.00 \times 10^7}} &&\text{divide, and take the root} \\
   &= \mathbf{6310 \text{ m/s}}
   \end{aligned}$$

   </details>

5. <!-- q: open id="e8fbedd9" -->
   A comet is $8 \times 10^{10}$ m from the Sun at its nearest, where it moves at 50 km/s. At its farthest it is $4 \times 10^{12}$ m away. How fast is it there?

   <details><summary>Answer</summary>

   At both ends the speed is straight across the line, so $L = mrv$ is the same at both.

   $$\begin{aligned}
   r_1v_1 &= r_2v_2 &&\text{make v₂ the subject} \\
   v_2 &= \frac{r_1v_1}{r_2} &&\text{put the values in} \\
   &= \frac{8 \times 10^{10} \times 50}{4 \times 10^{12}} &&\text{work it out} \\
   &= \mathbf{1 \text{ km/s}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: b88a1c9c-9f44-4d11-9da2-544e9d2502c1 -->

1. <!-- card: id="458793d0" --> State Newton's law of gravitation.

   <details><summary>Answer</summary>

   Every two masses pull each other with a force $\frac{Gm_1m_2}{r^2}$ along the line between them.

   </details>

2. <!-- card: id="dbd1eaa2" --> Give $g$ at a distance $r$ from the centre of a planet.

   <details><summary>Answer</summary>

   $g = \frac{GM}{r^2}$.

   </details>

3. <!-- card: id="a340a1b4" --> State Kepler's first law.

   <details><summary>Answer</summary>

   Each planet moves on an ellipse, with the Sun at one focus.

   </details>

4. <!-- card: id="6c46412a" --> State Kepler's second law.

   <details><summary>Answer</summary>

   The line from the Sun to a planet sweeps out equal areas in equal times.

   </details>

5. <!-- card: id="59cf33c9" --> State Kepler's third law.

   <details><summary>Answer</summary>

   The square of the year grows as the cube of the average distance: $T^2 \propto a^3$.

   </details>

6. <!-- card: id="2025e4d3" --> Speed in a circular orbit?

   <details><summary>Answer</summary>

   $v = \sqrt{\frac{GM}{r}}$.

   </details>

7. <!-- card: id="52242d2c" --> Escape velocity?

   <details><summary>Answer</summary>

   $v = \sqrt{\frac{2GM}{R}}$, about 11.2 km/s from the Earth.

   </details>

8. <!-- card: id="11587291" --> What is a geostationary orbit?

   <details><summary>Answer</summary>

   One in which a satellite goes round once as the Earth turns once, so it stays over one place on the equator.

   </details>

## Before moving on
<!-- bite: 04954d85-ed66-4cdb-8845-0122789d55ac -->

You are done when you can, with the lesson closed:

- [ ] Find $g$ at any height.
- [ ] State Kepler's laws, and say why the second is true.
- [ ] Get the speed of an orbit and the escape velocity in a few lines.

Newton's law flies every rocket. Yet near a very heavy star it is slightly wrong, and Einstein found out why. **Next:** [[astronomy/06-gravity-and-relativity|Gravity and Relativity]].

## Related
<!-- bite: 31e6b936-1c38-4dc3-88d2-aca6ef4c2804 -->

- [[physics/02-dimensional-analysis|Dimensional Analysis]]: a quick check for $\sqrt{\frac{GM}{r}}$

## About this lesson
<!-- bite: bcc036cd-7d1f-4391-8077-f37d821edf54 -->

**Level:** Foundation. **Covers:** Newton's law of gravitation, $g$ and height, Kepler's laws, circular and geostationary orbits, potential energy and escape velocity. $G = 6.67 \times 10^{-11}$, so $GM = 3.982 \times 10^{14}$ N m²/kg for the Earth. Every answer is checked, an orbit is followed step by step to test the three laws, and every picture is drawn, by `scripts/diagrams/physics_101.py`.
