---
id: ee4028b3-99ad-4c15-9ebc-597a162ca605
---

# Kinematics of a Particle 2: Motion Along a Curve

**Motion along a curve is straight-line motion done twice at once: once across, and once up.**

## Before you start
<!-- bite: 93af4067-3c5f-4932-8176-0ca901820e17 -->

- You can handle motion in a straight line: [[rigid-body-dynamics/01-kinematics-of-a-particle/01-kinematics-of-a-particle-1|Kinematics of a Particle 1]].
- You know that a vector is an arrow with a size and a direction, and how to find its size with Pythagoras.

**What you will be able to do after this lesson:**

1. Find the velocity and the acceleration of a particle on a curved path.
2. Solve projectile problems.
3. Split an acceleration into the part that changes the speed and the part that turns the path.
4. Work with relative velocity.

## What curvilinear motion is
<!-- bite: 207e0122-f93d-4283-ae11-e6c48a58f6f7 -->

> **Curvilinear motion is motion along a curved path. The position is a vector, $\mathbf r = x\mathbf i + y\mathbf j$, and $\mathbf v = \dfrac{d\mathbf r}{dt}$ and $\mathbf a = \dfrac{d\mathbf v}{dt}$.**

$\mathbf i$ means "one step across" and $\mathbf j$ means "one step up". So $\mathbf r = 4\mathbf i + 3\mathbf j$ is the point 4 across and 3 up, and we also write it as $(4, 3)$.

To differentiate a vector, differentiate each part on its own. So one curved problem becomes two straight-line problems.

The velocity always points **along the path**. The acceleration can point elsewhere, towards the inside of the bend.

## Worked example 1: a path in two parts
<!-- bite: 1649c16a-18c4-486a-bbfd-7975520ce246 -->

**A particle is at $\mathbf r = t^2\mathbf i + \dfrac{t^3}{3}\mathbf j$ metres. Find its velocity, its speed and its acceleration at $t = 2$.**

$$\begin{aligned}
\mathbf v &= \frac{d\mathbf r}{dt} &&\text{differentiate each part} \\
&= 2t\,\mathbf i + t^2\,\mathbf j &&\text{put } t = 2 \text{ in} \\
&= \mathbf{4i + 4j \text{ m/s}}
\end{aligned}$$

$$\begin{aligned}
\text{Speed} &= \sqrt{v_x^2 + v_y^2} &&\text{put the values in} \\
&= \sqrt{16 + 16} &&\text{add, and take the root} \\
&= \mathbf{5.66 \text{ m/s}}
\end{aligned}$$

$$\begin{aligned}
\mathbf a &= \frac{d\mathbf v}{dt} &&\text{differentiate each part of } \mathbf v \\
&= 2\,\mathbf i + 2t\,\mathbf j &&\text{put } t = 2 \text{ in} \\
&= \mathbf{2i + 4j \text{ m/s}^2}
\end{aligned}$$

![The curved path. At t = 2 the velocity (4, 4) points along the path, and the acceleration (2, 4) points to the inside of the bend.](../images/kin-path.svg)

## What a projectile is
<!-- bite: 0593a0b8-4a98-411b-9b1d-c249a3cc2c62 -->

> **A projectile is a body that is thrown and then moves under gravity alone.**

A kicked ball, a stone, water from a hose. We ignore the air. Then:

- **Across:** nothing pushes, so the velocity stays the same. $x = u_x t$.
- **Up:** gravity pulls down, so $a = -g$. $v_y = u_y - gt$ and $y = u_yt - \frac12gt^2$.

The two don't know about each other. They share only the time $t$. If the throw has speed $u$ at angle $\theta$, then $u_x = u\cos\theta$ and $u_y = u\sin\theta$.

## Worked example 2: a kicked ball
<!-- bite: 9331543d-0c4f-48eb-b3fa-c3b593413d37 -->

**A ball is kicked from flat ground at 20 m/s, at an angle $\theta$ with $\sin\theta = 0.8$ and $\cos\theta = 0.6$. Take $g = 10$ m/s². Find the time in the air, the range and the greatest height.**

$u_x = 20 \times 0.6 = 12$ and $u_y = 20 \times 0.8 = 16$. It lands when $y = 0$:

$$\begin{aligned}
y &= u_yt - \tfrac12gt^2 &&\text{put the values in} \\
0 &= 16t - 5t^2 &&\text{take out } t \\
0 &= t(16 - 5t)
\end{aligned}$$

$t = 0$ is the kick, so it lands at $t = \dfrac{16}{5} = \mathbf{3.2 \text{ s}}$. The **range** is how far across it goes: $x = 12 \times 3.2 = \mathbf{38.4 \text{ m}}$.

At the top, $v_y = 0$:

$$\begin{aligned}
v_y^2 &= u_y^2 - 2gy &&\text{put the values in} \\
0 &= 256 - 20y &&\text{add } 20y \text{, then divide by 20} \\
y &= \mathbf{12.8 \text{ m}}
\end{aligned}$$

![The path of the ball: up to 12.8 m at 1.6 s, and down at 38.4 m. The dots are 0.4 s apart.](../images/kin-proj.svg)

The dots are 0.4 s apart, and they are evenly spaced across the page. That is the constant velocity across.

## Worked example 3: off a roof
<!-- bite: 53b3af7a-5f53-4514-a5a7-8e4ca2bc5c56 -->

**A stone is thrown level at 8 m/s from a roof 45 m high. Take $g = 10$ m/s². How far from the building does it land, and how fast is it moving then?**

"Level" means $u_y = 0$. It falls 45 m:

$$\begin{aligned}
45 &= \tfrac12gt^2 &&\text{put } g = 10 \text{ in} \\
45 &= 5t^2 &&\text{divide both sides by 5} \\
9 &= t^2 &&\text{take the positive square root} \\
3 &= t
\end{aligned}$$

So it lands $8 \times 3 = \mathbf{24 \text{ m}}$ away. At that moment $v_x = 8$, and $v_y = -10 \times 3 = -30$:

$$\begin{aligned}
\text{Speed} &= \sqrt{v_x^2 + v_y^2} &&\text{put the values in} \\
&= \sqrt{64 + 900} &&\text{add, and take the root} \\
&= \mathbf{31.0 \text{ m/s}}
\end{aligned}$$

A stone that is simply dropped also takes 3 s. The 8 m/s across doesn't change the fall at all.

![The stone leaves the roof level at 8 m/s. After 1, 2 and 3 seconds it is 8, 16 and 24 m across.](../images/kin-roof.svg)

## Along the path, and across it
<!-- bite: 653e4173-7a0f-442a-b356-4d4feaf1f169 -->

On a bend, instead of "across" and "up", it helps to use the path itself.

> **The tangential acceleration $a_t = \dfrac{dv}{dt}$ changes the speed $v$. The normal acceleration $a_n = \dfrac{v^2}{\rho}$ turns the path, and points to the inside of the bend.**

**Tangential** means along the path, and **normal** means at right angles to it. $\rho$ (say "row") is the **radius of curvature**: the radius of the circle that fits the bend best at that point. On a circle, it is just the radius.

![A bend. The tangential acceleration points along the path, and the normal acceleration points to the centre of the bend.](../images/kin-tn.svg)

## Feel it in a bus
<!-- bite: a2aa25cb-2e65-4eaf-a7ca-6268b8987f38 -->

You feel both in a bus. When the driver steps on the accelerator, you are pressed into your seat: that's $a_t$. When the bus takes a corner, you lean to the outside: that's $a_n$, even at a steady speed. The whole acceleration is $a = \sqrt{a_t^2 + a_n^2}$.

## Worked example 4: a car on a bend
<!-- bite: e6a578e6-5894-4664-a103-e94a7d83b7c4 -->

**A car goes round a bend of radius 50 m. At one moment its speed is 20 m/s, and it is growing by 6 m/s every second. Find its acceleration.**

$a_t = 6$ m/s².

$$\begin{aligned}
a_n &= \frac{v^2}{\rho} &&\text{put the values in} \\
&= \frac{400}{50} &&\text{divide} \\
&= 8 \text{ m/s}^2
\end{aligned}$$

$$\begin{aligned}
a &= \sqrt{a_t^2 + a_n^2} &&\text{put the values in} \\
&= \sqrt{36 + 64} &&\text{add, and take the root} \\
&= \mathbf{10 \text{ m/s}^2}
\end{aligned}$$

![6 along the path and 8 towards the centre make a total of 10.](../images/kin-bend.svg)

## Worked example 5: from the vectors
<!-- bite: b0cb51a8-3514-429e-9728-e53f73afb77f -->

**For the particle of worked example 1, find $a_t$, $a_n$ and the radius of curvature at $t = 2$.**

We had $\mathbf v = (4, 4)$, $\mathbf a = (2, 4)$ and a speed of $\sqrt{32}$. $a_t$ is the part of $\mathbf a$ that points along $\mathbf v$, and the dot product finds it:

$$\begin{aligned}
a_t &= \frac{\mathbf v \cdot \mathbf a}{v} &&\text{put the values in} \\
&= \frac{4(2) + 4(4)}{\sqrt{32}} &&\text{work it out} \\
&= \mathbf{4.24 \text{ m/s}^2}
\end{aligned}$$

$$\begin{aligned}
a_n^2 &= a^2 - a_t^2 &&a^2 = 2^2 + 4^2 = 20 \text{, and } a_t^2 = \tfrac{24^2}{32} = 18 \\
&= 20 - 18 &&\text{subtract, and take the root} \\
a_n &= \mathbf{1.41 \text{ m/s}^2}
\end{aligned}$$

$$\begin{aligned}
\rho &= \frac{v^2}{a_n} &&\text{put the values in} \\
&= \frac{32}{1.414} &&\text{divide} \\
&= \mathbf{22.6 \text{ m}}
\end{aligned}$$

A big radius means a gentle bend. Look at the path in worked example 1: near $t = 2$ it is nearly straight.

## Relative motion
<!-- bite: fc39d721-ef18-4bf1-a4a3-03b55240ceab -->

You sit in a bus at 25 m/s. The phone in your hand isn't moving, you say. Someone at the roadside says that it is moving at 25 m/s. Both of you are right, because every velocity is measured from somewhere.

> **The velocity of $A$ relative to $B$ is $\mathbf v_{A/B} = \mathbf v_A - \mathbf v_B$: the velocity of $A$ as seen from $B$.**

Turn it round and you get the form for boats and aeroplanes: $\mathbf v_A = \mathbf v_{A/B} + \mathbf v_B$. What the bank sees is the boat in the water, plus the water.

## Worked example 6: two cars on one road
<!-- bite: 18a26e35-b26e-49b8-8062-548389257ade -->

**Car $A$ goes east at 25 m/s, and car $B$ comes west at 15 m/s. How fast does $A$ seem to move, as seen from $B$?**

Take east as positive, so $v_B = -15$.

$$\begin{aligned}
v_{A/B} &= v_A - v_B &&\text{put the values in} \\
&= 25 - (-15) &&\text{subtract} \\
&= \mathbf{40 \text{ m/s}}
\end{aligned}$$

That is why a head-on crash is so bad. If they were going the same way, it would be only 10 m/s.

![Car A goes right at 25 m/s and car B goes left at 15 m/s. They close at 40 m/s.](../images/kin-rel.svg)

## Worked example 7: a boat and a river
<!-- bite: 51ba2c97-9372-4f2f-a27b-12a3cb12402e -->

**A river is 120 m wide and flows at 3 m/s. A boat does 4 m/s in still water. (i) It points straight across. How long does it take, and how far downstream does it land? (ii) Where must it point to land straight across?**

**(i)** Across, only the 4 m/s matters: $t = \dfrac{120}{4} = \mathbf{30 \text{ s}}$. In that time the river carries it $3 \times 30 = \mathbf{90 \text{ m}}$ downstream. From the bank, its speed is $\sqrt{4^2 + 3^2} = 5$ m/s.

**(ii)** It must point upstream, so that 3 of its 4 m/s cancel the river. Let $\theta$ be the angle from straight across.

$$\begin{aligned}
4\sin\theta &= 3 &&\text{divide both sides by 4} \\
\sin\theta &= 0.75 &&\text{take } \sin^{-1} \\
\theta &= \mathbf{48.6°} \text{ upstream}
\end{aligned}$$

Across, $\sqrt{4^2 - 3^2} = \sqrt7 = 2.65$ m/s is left, so it takes $\dfrac{120}{2.65} = \mathbf{45.4 \text{ s}}$. Landing straight across costs more time.

![Left: the boat points straight across and drifts. Right: it points upstream, and moves straight across at 2.65 m/s.](../images/kin-boat.svg)

## Check your understanding
<!-- bite: f979a153-1196-48b5-ab86-f02b65ef69e2 -->

1. <!-- q: mcq id="0fe60255" -->
   A car goes round a circular track at a steady 15 m/s. What is true?

   - [ ] Its acceleration is 0
   - [ ] Its acceleration points along the track
   - [x] Its acceleration points to the centre
   - [ ] Its acceleration points away from the centre

   <details><summary>Answer</summary>

   The speed is steady, so $a_t = 0$. But the direction keeps changing, so $a_n = \frac{v^2}{\rho}$ is not 0, and it points to the centre.

   </details>

2. <!-- q: mcq id="f0599a44" -->
   One stone is dropped, and at the same moment another is thrown level from the same height. Ignore the air. Which lands first?

   - [ ] The dropped one
   - [ ] The thrown one
   - [x] They land together
   - [ ] It depends on how hard the second is thrown

   <details><summary>Answer</summary>

   Both start with no velocity up or down, and gravity is the same for both. The motion across changes nothing.

   </details>

3. <!-- q: gap id="20737a2c" answers="0|zero" -->
   At the top of a projectile's path, its velocity up is ___, but its velocity across is the same as at the start.

   <details><summary>Answer</summary>

   0. The ball is still moving across, so its speed at the top isn't 0.

   </details>

4. <!-- q: open id="12fb0fe9" -->
   Rain falls straight down. Why do you tilt your umbrella forward when you walk?

   <details><summary>Answer</summary>

   What matters is the velocity of the rain relative to you, $\mathbf v_{\text{rain}} - \mathbf v_{\text{you}}$. Subtracting your forward velocity gives the rain a part that comes towards you, so to you it falls at a slant, from the front.

   </details>

## Check your understanding: worked problems
<!-- bite: edd84a74-2e69-432c-9082-4a8953162070 -->

1. <!-- q: exact id="57dcf963" answer="10.8166538" sigfigs="3" -->
   A particle is at $\mathbf r = t^2\mathbf i + \dfrac{t^3}{3}\mathbf j$ metres. Find its speed at $t = 3$, in m/s.

   <details><summary>Answer</summary>

   $\mathbf v = 2t\,\mathbf i + t^2\,\mathbf j$, which is $6\mathbf i + 9\mathbf j$ at $t = 3$.

   $$\begin{aligned}
   \text{Speed} &= \sqrt{v_x^2 + v_y^2} &&\text{put the values in} \\
   &= \sqrt{36 + 81} &&\text{add, and take the root} \\
   &= \mathbf{10.8 \text{ m/s}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="5f1c5318" answer="3" accept="3 s" -->
   A ball is kicked from flat ground at 30 m/s, at 30° to the ground. Take $g = 10$ m/s². For how many seconds is it in the air?

   <details><summary>Answer</summary>

   $u_y = 30\sin 30° = 15$. It lands when $y = 0$.

   $$\begin{aligned}
   y &= u_yt - \tfrac12gt^2 &&\text{put the values in} \\
   0 &= 15t - 5t^2 &&\text{take out } 5t \\
   0 &= 5t(3 - t)
   \end{aligned}$$

   $t = 0$ is the kick, so $\mathbf{t = 3 \text{ s}}$.

   </details>

3. <!-- q: exact id="2c0f0b49" answer="90" accept="90 m" -->
   A ball is kicked from flat ground at 30 m/s, at 45° to the ground. Take $g = 10$ m/s². Find its range in metres.

   <details><summary>Answer</summary>

   The time in the air is $\dfrac{2u\sin\theta}{g}$, and the velocity across is $u\cos\theta$.

   $$\begin{aligned}
   x &= u\cos\theta \times \frac{2u\sin\theta}{g} &&\text{multiply} \\
   &= \frac{2u^2\sin\theta\cos\theta}{g} &&\sin 45°\cos 45° = \tfrac12 \\
   &= \frac{u^2}{g} &&\text{put the values in} \\
   &= \frac{900}{10} &&\text{divide} \\
   &= \mathbf{90 \text{ m}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="f79eb196" answer="1" accept="1 m/s²|1 m/s^2" -->
   An aeroplane flies at a steady 60 m/s round a circle of radius 3,600 m. Find its acceleration in m/s².

   <details><summary>Answer</summary>

   $$\begin{aligned}
   a_n &= \frac{v^2}{\rho} &&\text{put the values in} \\
   &= \frac{3600}{3600} &&\text{divide} \\
   &= \mathbf{1 \text{ m/s}^2}
   \end{aligned}$$

   The speed is steady, so $a_t = 0$ and this is the whole acceleration.

   </details>

5. <!-- q: exact id="8f26e3d0" answer="100" accept="100 m/s" -->
   Aeroplane $A$ flies east at 60 m/s, and aeroplane $B$ flies north at 80 m/s. Find the speed of $A$ relative to $B$, in m/s.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \mathbf v_{A/B} &= \mathbf v_A - \mathbf v_B &&\text{put the values in} \\
   &= 60\mathbf i - 80\mathbf j &&\text{find its size} \\
   v_{A/B} &= \sqrt{60^2 + 80^2} &&\text{add, and take the root} \\
   &= \mathbf{100 \text{ m/s}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: ab5efda5-93b6-4eff-9d24-157d880f5539 -->

1. <!-- card: id="76314625" --> How do you differentiate a position vector?

   <details><summary>Answer</summary>

   Differentiate each part on its own.

   </details>

2. <!-- card: id="e730a6cd" --> What are the two motions of a projectile?

   <details><summary>Answer</summary>

   Across: constant velocity. Up: constant acceleration $-g$. They share only the time.

   </details>

3. <!-- card: id="95f628c6" --> What do $a_t$ and $a_n$ do?

   <details><summary>Answer</summary>

   $a_t = \dfrac{dv}{dt}$ changes the speed. $a_n = \dfrac{v^2}{\rho}$ turns the path.

   </details>

4. <!-- card: id="6cc1032b" --> What is the velocity of $A$ relative to $B$?

   <details><summary>Answer</summary>

   $\mathbf v_{A/B} = \mathbf v_A - \mathbf v_B$.

   </details>

## Before moving on
<!-- bite: 4f1d0752-f13d-4d04-a3f8-20f6907cb329 -->

You are done when you can, with the lesson closed:

- [ ] Find $\mathbf v$ and $\mathbf a$ from $\mathbf r$.
- [ ] Find the range and the greatest height of a kicked ball.
- [ ] Say why a car at a steady speed on a bend is accelerating.
- [ ] Say where a boat must point to land straight across.

We now know how to describe any motion of a particle. But why did the car turn, and what slowed the boat? **Next:** [[rigid-body-dynamics/02-kinetics-of-a-particle|Kinetics of a Particle]], where the forces come in.

## Related
<!-- bite: f2115383-e2cc-4892-8903-91cb307a4e6c -->

- [[rigid-body-dynamics/01-kinematics-of-a-particle/01-kinematics-of-a-particle-1|Kinematics of a Particle 1]]: motion in a straight line

## About this lesson
<!-- bite: f2fa2672-83d0-4785-8e17-76e54968126c -->

**Level:** Foundation. Part 2 of 2 on the kinematics of a particle. **Covers:** position, velocity and acceleration as vectors, projectiles, tangential and normal acceleration, the radius of curvature, and relative motion. Every answer is checked, and every picture drawn, by `scripts/diagrams/calculus_117.py`.
