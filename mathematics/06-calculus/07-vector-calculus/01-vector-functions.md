---
id: 722518ae-d2e2-42ea-865e-dc257a90ad7b
---

# Vector Functions

**A vector function gives you a vector for every value of a number, such as the place of a moving bus at every time t.**

## Before you start
<!-- bite: 47b3cc53-4a64-49f2-960b-8738bf031a23 -->

- You can write a vector with $\mathbf i$, $\mathbf j$ and $\mathbf k$ and find its length: [[mathematics/04-linear-algebra/02-vectors/05-direction-cosines|Direction Cosines]].
- You can use the dot product: [[mathematics/04-linear-algebra/02-vectors/03-vectors-3|Vectors 3]].
- You can differentiate powers, sines and cosines: [[mathematics/06-calculus/02-calculus-1/07-derivative-rules/01-rules|Derivative Rules]].
- You can integrate powers: [[mathematics/06-calculus/03-calculus-2/01-integration-by-parts|Integration]].

**What you will be able to do after this lesson:**

1. Differentiate a vector function, one component at a time.
2. Find a velocity, a speed and an acceleration.
3. Differentiate a dot product of two vector functions.
4. Integrate a vector function, and find its constant.

## What a vector function is
<!-- bite: 7f6f1545-8659-43e0-aeb9-7ab40d182867 -->

Your phone shows a dot on a map. As you ride, the dot moves. For each time there is one place, and a place is a vector.

> **A vector function is a rule that gives one vector $\mathbf r(t)$ for each value of $t$: $\mathbf r(t) = x(t)\,\mathbf i + y(t)\,\mathbf j + z(t)\,\mathbf k$.**

## A moving arrow draws a curve
<!-- bite: ac5b5398-24df-49bf-b7fb-0849ef2a0157 -->

A **rule** is a machine: put in a number, and get an answer out. Here the answer is an arrow. It is really three ordinary functions, travelling together. The arrow $\mathbf r$ from the origin to the place is called the **position vector**. As $t$ changes, the tip draws a curve.

![The tip of the arrow r(t) = (t, t²) at t = 0, 1, 2 and 3, drawing out a curve.](../../images/vfun-tip.svg)

## What its derivative is
<!-- bite: 135ec67a-4024-4881-ba9d-5821a2f5205d -->

Between time $t$ and a little later, the tip moves by a small arrow $\Delta\mathbf r$. Divide by the small time $\Delta t$ and let it shrink.

> **The derivative of a vector function is $\dfrac{d\mathbf r}{dt} = \displaystyle\lim_{\Delta t \to 0}\frac{\mathbf r(t + \Delta t) - \mathbf r(t)}{\Delta t}$.**

It is the same limit as in ordinary calculus. "Lim" means the value that you close in on as $\Delta t$ gets smaller and smaller. The small arrow joins two points of the curve. As the points come together, it lies along the curve, so **$\dfrac{d\mathbf r}{dt}$ is a tangent to the path**.

![Chords from one point on a curve getting shorter, and turning into the tangent.](../../images/vfun-tangent.svg)

## One component at a time
<!-- bite: af0db4a6-4b96-4757-8e64-ab9256d64205 -->

The unit vectors $\mathbf i$, $\mathbf j$, $\mathbf k$ never change, so only the numbers in front of them are differentiated:

$$\frac{d\mathbf r}{dt} = \frac{dx}{dt}\,\mathbf i + \frac{dy}{dt}\,\mathbf j + \frac{dz}{dt}\,\mathbf k$$

When $t$ is the time:

- the **velocity** is $\mathbf v = \dfrac{d\mathbf r}{dt}$
- the **speed** is the length $|\mathbf v|$
- the **acceleration** is $\mathbf a = \dfrac{d\mathbf v}{dt} = \dfrac{d^2\mathbf r}{dt^2}$

## Rules for products
<!-- bite: b43d12c4-d2d1-42e6-b01a-36d4aa713121 -->

If $u$ is an ordinary function, and $\mathbf a$ and $\mathbf b$ are vector functions, the product rule still works:

$$\frac{d}{dt}(u\,\mathbf a) = \frac{du}{dt}\mathbf a + u\frac{d\mathbf a}{dt}$$

$$\frac{d}{dt}(\mathbf a\cdot\mathbf b) = \frac{d\mathbf a}{dt}\cdot\mathbf b + \mathbf a\cdot\frac{d\mathbf b}{dt}$$

$$\frac{d}{dt}(\mathbf a\times\mathbf b) = \frac{d\mathbf a}{dt}\times\mathbf b + \mathbf a\times\frac{d\mathbf b}{dt}$$

"Differentiate the first and keep the second, then keep the first and differentiate the second." In the cross product, **never change the order**, because $\mathbf b\times\mathbf a = -\mathbf a\times\mathbf b$.

## Integrating a vector function
<!-- bite: 62c772b6-7b97-466c-b03c-8bc949050d5d -->

Integration also goes one component at a time:

$$\int\mathbf r\,dt = \left(\int x\,dt\right)\mathbf i + \left(\int y\,dt\right)\mathbf j + \left(\int z\,dt\right)\mathbf k + \mathbf C$$

The constant $\mathbf C$ is now a **vector**: each component has its own constant. You find it from a value that you know, usually the start.

- From acceleration to velocity: $\mathbf v = \displaystyle\int\mathbf a\,dt$, and $\mathbf C$ is the velocity at $t = 0$ when the rest is 0 there.
- From velocity to position: $\mathbf r = \displaystyle\int\mathbf v\,dt$.

## Worked example 1: velocity, speed and acceleration
<!-- bite: 127f4fe4-5c6d-485e-a42c-4a21bca2114d -->

A drone is at $\mathbf r = t^3\,\mathbf i + 2t^2\,\mathbf j + 4t\,\mathbf k$ metres after $t$ seconds. Find its velocity, speed and acceleration at $t = 1$. The unknown $\mathbf v = ?$

$$\begin{aligned}
\mathbf v &= \frac{d\mathbf r}{dt} &&\text{differentiate each component} \\
&= 3t^2\,\mathbf i + 4t\,\mathbf j + 4\,\mathbf k &&\text{put } t = 1 \text{ in} \\
&= \mathbf{(3, 4, 4) \text{ m/s}}
\end{aligned}$$

$$\begin{aligned}
|\mathbf v| &= \sqrt{3^2 + 4^2 + 4^2} &&\text{add, and take the root} \\
&= \mathbf{6.40 \text{ m/s}}
\end{aligned}$$

$$\begin{aligned}
\mathbf a &= \frac{d\mathbf v}{dt} &&\text{differentiate each component again} \\
&= 6t\,\mathbf i + 4\,\mathbf j &&\text{put } t = 1 \text{ in} \\
&= \mathbf{(6, 4, 0) \text{ m/s}^2}
\end{aligned}$$

![The three components of the position against time, with their slopes 3, 4 and 4 at t = 1.](../../images/vfun-ex1.svg)

## Worked example 2: round and round
<!-- bite: 4b8254b7-e305-4919-b5c3-e79847b3a90c -->

A bead moves so that $\mathbf r = 3\cos 2t\,\mathbf i + 3\sin 2t\,\mathbf j$. Show that its velocity is always at right angles to $\mathbf r$, and find its speed.

$$\begin{aligned}
\mathbf v &= \frac{d\mathbf r}{dt} &&\text{differentiate each component} \\
&= -6\sin 2t\,\mathbf i + 6\cos 2t\,\mathbf j
\end{aligned}$$

$$\begin{aligned}
\mathbf r\cdot\mathbf v &= r_xv_x + r_yv_y &&\text{put the values in} \\
&= -18\cos 2t\sin 2t + 18\sin 2t\cos 2t &&\text{add} \\
&= \mathbf{0}
\end{aligned}$$

The dot product is 0, so they are at right angles.

$$\begin{aligned}
|\mathbf v| &= \sqrt{36\sin^2 2t + 36\cos^2 2t} &&\sin^2 + \cos^2 = 1 \\
&= \mathbf{6 \text{ m/s}}
\end{aligned}$$

![A circle of radius 3. At three places the velocity arrow is at right angles to the radius.](../../images/vfun-ex2.svg)

## When the length never changes
<!-- bite: fcf92df1-d11c-4957-83de-5617b5012229 -->

Worked example 2 is a case of a general rule. Suppose $|\mathbf r|$ is constant. Then $\mathbf r\cdot\mathbf r = |\mathbf r|^2$ is constant too, so its derivative is 0:

$$\begin{aligned}
\frac{d}{dt}(\mathbf r\cdot\mathbf r) &= 0 &&\text{use the product rule} \\
\frac{d\mathbf r}{dt}\cdot\mathbf r + \mathbf r\cdot\frac{d\mathbf r}{dt} &= 0 &&\text{the two parts are equal, so add them} \\
2\,\mathbf r\cdot\frac{d\mathbf r}{dt} &= 0 &&\text{divide both sides by 2} \\
\mathbf r\cdot\frac{d\mathbf r}{dt} &= 0
\end{aligned}$$

> **A vector of constant length is always at right angles to its derivative.**

Think of a goat on a tight rope tied to a post. It can't get nearer or farther, so it can only move sideways.

## Worked example 3: up a spiral staircase
<!-- bite: b3ad54d2-646e-42a2-b48d-7011e0c598b7 -->

A child climbs a spiral slide: $\mathbf r = 3\cos t\,\mathbf i + 3\sin t\,\mathbf j + 4t\,\mathbf k$. Find the speed, and the unit vector along the path at $t = 0$.

$$\begin{aligned}
\mathbf v &= \frac{d\mathbf r}{dt} &&\text{differentiate each component} \\
&= -3\sin t\,\mathbf i + 3\cos t\,\mathbf j + 4\,\mathbf k
\end{aligned}$$

$$\begin{aligned}
|\mathbf v| &= \sqrt{9\sin^2t + 9\cos^2t + 16} &&\sin^2 + \cos^2 = 1 \\
&= \sqrt{25} &&\text{take the root} \\
&= \mathbf{5}
\end{aligned}$$

The speed never changes. At $t = 0$, $\mathbf v = (0, 3, 4)$, so the unit vector along the path, called the **unit tangent**, is

$$\hat{\mathbf T} = \frac{\mathbf v}{|\mathbf v|} = \mathbf{\left(0, \tfrac35, \tfrac45\right)}$$

![A spiral that climbs as it goes round.](../../images/vfun-ex3.svg)

## Worked example 4: the product rule, checked
<!-- bite: 3ff3d07c-9ffc-462f-993f-81a3f83b0381 -->

Let $\mathbf a = t\,\mathbf i + t^2\,\mathbf j$ and $\mathbf b = t^2\,\mathbf i + \mathbf j$. Find $\dfrac{d}{dt}(\mathbf a\cdot\mathbf b)$ in two ways.

**With the rule.** $\dfrac{d\mathbf a}{dt} = (1, 2t)$ and $\dfrac{d\mathbf b}{dt} = (2t, 0)$.

$$\begin{aligned}
\frac{d}{dt}(\mathbf a\cdot\mathbf b) &= \frac{d\mathbf a}{dt}\cdot\mathbf b + \mathbf a\cdot\frac{d\mathbf b}{dt} &&\text{put the values in} \\
&= (1, 2t)\cdot(t^2, 1) + (t, t^2)\cdot(2t, 0) &&\text{multiply out each dot product} \\
&= t^2 + 2t + 2t^2 &&\text{collect like terms} \\
&= \mathbf{3t^2 + 2t}
\end{aligned}$$

**Without it.** $\mathbf a\cdot\mathbf b = t^3 + t^2$, and its derivative is $3t^2 + 2t$. ✓

![The graph of t³ + t². Its slope at t = 1 is 5, the same as 3t² + 2t there.](../../images/vfun-ex4.svg)

## Worked example 5: from acceleration back to position
<!-- bite: a0be7077-2d15-4a18-b4fc-9f3b86a4805e -->

A stone is thrown from a wall 2 m high with a velocity of $8\mathbf i + 15\mathbf j$ m/s. Its acceleration is $\mathbf a = -10\,\mathbf j$. Find where it is after $t$ seconds. The unknown $\mathbf r = ?$

$$\begin{aligned}
\mathbf v &= \int\mathbf a\,dt &&\text{put } \mathbf a \text{ in, and integrate} \\
&= -10t\,\mathbf j + \mathbf C &&\mathbf v = (8, 15) \text{ at } t = 0 \text{, so } \mathbf C = (8, 15) \\
&= 8\,\mathbf i + (15 - 10t)\,\mathbf j
\end{aligned}$$

$$\begin{aligned}
\mathbf r &= \int\mathbf v\,dt &&\text{put } \mathbf v \text{ in, and integrate} \\
&= 8t\,\mathbf i + (15t - 5t^2)\,\mathbf j + \mathbf D &&\mathbf r = (0, 2) \text{ at } t = 0 \text{, so } \mathbf D = (0, 2) \\
&= \mathbf{8t\,\mathbf i + (2 + 15t - 5t^2)\,\mathbf j}
\end{aligned}$$

After 1 s it is at $(8, 12)$: 8 m along and 12 m up.

![The path of the stone from (0, 2), through (8, 12), and down to the ground.](../../images/vfun-ex5.svg)

## Worked example 6: a push that changes
<!-- bite: 8522195e-b351-4b78-ab40-0c5a0d04fe90 -->

A force $\mathbf F = 6t\,\mathbf i + 4\,\mathbf j$ newtons acts on a 2 kg box at rest, from $t = 0$ to $t = 2$ s. Find its final velocity. We use $\displaystyle\int\mathbf F\,dt = m\mathbf v - m\mathbf u$ ([[rigid-body-dynamics/03-energy-and-momentum-methods/02-energy-and-momentum-methods-2|Energy and Momentum Methods 2]]). The unknown $\mathbf v = ?$

$$\begin{aligned}
m\mathbf v - m\mathbf u &= \int_0^2\mathbf F\,dt &&\text{put the values in, and integrate} \\
2\mathbf v - 0 &= \left[3t^2\,\mathbf i + 4t\,\mathbf j\right]_0^2 &&\text{put the limits in} \\
2\mathbf v &= 12\,\mathbf i + 8\,\mathbf j &&\text{divide both sides by 2} \\
\mathbf v &= \mathbf{6\,\mathbf i + 4\,\mathbf j \text{ m/s}}
\end{aligned}$$

![Two graphs of force against time. The area under 6t is 12, and the area under 4 is 8.](../../images/vfun-ex6.svg)

## Common pitfalls
<!-- bite: b7fd5f50-a361-4681-b736-abdb2d70e158 -->

1. **Differentiating the length.** The speed is the length **of the derivative**. The derivative of the length says only how fast you get farther from the origin. On a circle that is 0, but you are still moving.
2. **One constant for all.** $\mathbf C$ is a vector, with its own number in each component.
3. **Swapping a cross product.** Keep $\mathbf a$ before $\mathbf b$ in both terms.
4. **Mixing the components.** The $x$ part of the answer comes only from the $x$ part of the question.

## Check your understanding
<!-- bite: 01ffc13c-37ca-4906-88b2-b6891c9f481d -->

1. <!-- q: mcq id="6168e774" -->
   In which direction does $\dfrac{d\mathbf r}{dt}$ point?

   - [ ] From the origin to the particle
   - [x] Along the tangent to the path
   - [ ] At right angles to the path, always
   - [ ] Towards the origin

   <details><summary>Answer</summary>

   It is the limit of small arrows between two nearby points of the path, so it lies along the path.

   </details>

2. <!-- q: mcq id="13e4ae02" -->
   $|\mathbf r|$ is constant while $\mathbf r$ changes. What is $\mathbf r\cdot\dfrac{d\mathbf r}{dt}$?

   - [x] 0
   - [ ] 1
   - [ ] $|\mathbf r|^2$
   - [ ] It can't be known

   <details><summary>Answer</summary>

   $\mathbf r\cdot\mathbf r$ is constant, so $2\,\mathbf r\cdot\dfrac{d\mathbf r}{dt} = 0$.

   </details>

3. <!-- q: gap id="5a3ac4b8" answers="2t;6" -->
   If $\mathbf r = t^2\,\mathbf i + 6t\,\mathbf j$, then $\dfrac{d\mathbf r}{dt} =$ ___ $\mathbf i +$ ___ $\mathbf j$.

   <details><summary>Answer</summary>

   Differentiate each component: $t^2 \to 2t$ and $6t \to 6$.

   </details>

4. <!-- q: open id="68b8a8fe" -->
   A car drives round a roundabout at a steady 10 m/s. Is its velocity constant? Is its acceleration zero?

   <details><summary>Answer</summary>

   Neither. The speed is constant, but the direction of $\mathbf v$ keeps changing, so the vector $\mathbf v$ changes. Its derivative, the acceleration, isn't zero. It points to the centre.

   </details>

## Check your understanding: worked problems
<!-- bite: d72e4ca2-d318-4483-81c0-3dc1e3c303ba -->

1. <!-- q: exact id="98266750" answer="13" accept="13 m/s" -->
   $\mathbf r = 5t\,\mathbf i + 3t^2\,\mathbf j$ metres. Find the speed at $t = 2$ s, in m/s.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \mathbf v &= \frac{d\mathbf r}{dt} &&\text{differentiate each component} \\
   &= 5\,\mathbf i + 6t\,\mathbf j &&\text{put } t = 2 \text{ in} \\
   &= (5, 12) &&\text{find the length, } \sqrt{25 + 144} \\
   |\mathbf v| &= \mathbf{13 \text{ m/s}}
   \end{aligned}$$

   </details>

2. <!-- q: open id="b45e92f4" -->
   $\mathbf r = \sin 3t\,\mathbf i + \cos 3t\,\mathbf j$. Show that $\mathbf a = -9\mathbf r$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \mathbf v &= \frac{d\mathbf r}{dt} &&\text{differentiate each component} \\
   &= 3\cos 3t\,\mathbf i - 3\sin 3t\,\mathbf j &&\text{differentiate again} \\
   \mathbf a &= -9\sin 3t\,\mathbf i - 9\cos 3t\,\mathbf j &&\text{take out } -9 \\
   &= \mathbf{-9\,\mathbf r}
   \end{aligned}$$

   </details>

3. <!-- q: open id="c3abce83" -->
   $\mathbf v = 4t\,\mathbf i + 3\,\mathbf j$, and $\mathbf r = \mathbf i - \mathbf j$ at $t = 0$. Find $\mathbf r$ at $t = 3$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \mathbf r &= \int\mathbf v\,dt &&\text{put } \mathbf v \text{ in, and integrate} \\
   &= 2t^2\,\mathbf i + 3t\,\mathbf j + \mathbf C &&\mathbf C = (1, -1) \\
   &= (2t^2 + 1)\,\mathbf i + (3t - 1)\,\mathbf j &&\text{put } t = 3 \text{ in} \\
   &= \mathbf{19\,\mathbf i + 8\,\mathbf j}
   \end{aligned}$$

   </details>

4. <!-- q: open id="4b945348" -->
   $\mathbf a = (t, 1, 0)$ and $\mathbf b = (0, t, t^2)$. Find $\dfrac{d}{dt}(\mathbf a\cdot\mathbf b)$.

   <details><summary>Answer</summary>

   $\dfrac{d\mathbf a}{dt} = (1, 0, 0)$ and $\dfrac{d\mathbf b}{dt} = (0, 1, 2t)$.

   $$\begin{aligned}
   \frac{d}{dt}(\mathbf a\cdot\mathbf b) &= \frac{d\mathbf a}{dt}\cdot\mathbf b + \mathbf a\cdot\frac{d\mathbf b}{dt} &&\text{put the values in} \\
   &= 0 + 1 &&\text{add} \\
   &= \mathbf{1}
   \end{aligned}$$

   Check: $\mathbf a\cdot\mathbf b = t$, and its derivative is 1.

   </details>

5. <!-- q: open id="158fcd67" -->
   Find $\displaystyle\int_0^1\left(6t^2\,\mathbf i + 2t\,\mathbf j - 5\,\mathbf k\right)dt$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \int_0^1\left(6t^2, 2t, -5\right)dt &= \left[\left(2t^3, t^2, -5t\right)\right]_0^1 &&\text{put the limits in} \\
   &= \mathbf{(2, 1, -5)}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 731649b8-adb0-4ae1-8486-5a6bb2c1718f -->

1. <!-- card: id="0ff45249" --> What is a vector function?

   <details><summary>Answer</summary>

   A rule that gives one vector $\mathbf r(t)$ for each value of $t$.

   </details>

2. <!-- card: id="79d52d54" --> How do you differentiate a vector function?

   <details><summary>Answer</summary>

   One component at a time.

   </details>

3. <!-- card: id="19cf20a4" --> Which way does $\dfrac{d\mathbf r}{dt}$ point?

   <details><summary>Answer</summary>

   Along the tangent to the path.

   </details>

4. <!-- card: id="6e4b544e" --> State the product rule for $\mathbf a\cdot\mathbf b$.

   <details><summary>Answer</summary>

   $\dfrac{d\mathbf a}{dt}\cdot\mathbf b + \mathbf a\cdot\dfrac{d\mathbf b}{dt}$.

   </details>

5. <!-- card: id="5cac0619" --> What is true of a vector of constant length and its derivative?

   <details><summary>Answer</summary>

   They are at right angles.

   </details>

6. <!-- card: id="cc6a53b4" --> What is the constant of integration for a vector function?

   <details><summary>Answer</summary>

   A vector, with one number for each component.

   </details>

## Before moving on
<!-- bite: afe9f0ba-7d9c-4821-a79b-159d70ca3cc9 -->

You are done when you can, with the lesson closed:

- [ ] Go from $\mathbf r$ to $\mathbf v$ to $\mathbf a$, and back again with the right constants.
- [ ] Say why a goat on a tight rope moves at right angles to the rope.

Here one arrow changed with time. Now picture the wind over Lagos: at every **place** there is a different arrow, all at the same moment. **Next:** [[mathematics/06-calculus/07-vector-calculus/02-vector-fields-divergence-and-curl|Vector Fields, Divergence and Curl]].

## Related
<!-- bite: 984de12e-9ed4-409f-8fe0-9439d2d02eae -->

- [[rigid-body-dynamics/01-kinematics-of-a-particle/02-kinematics-of-a-particle-2|Kinematics of a Particle 2]]: velocity and acceleration along a curve
- [[mathematics/04-linear-algebra/02-vectors/05-direction-cosines|Direction Cosines]]: components and the unit vector

## About this lesson
<!-- bite: 44656ebd-de8a-4fba-b256-36df9c7ebfe8 -->

**Level:** Foundation. **Covers:** vector functions of one variable, their derivatives and integrals, velocity, speed and acceleration, the product rules, the unit tangent, and vectors of constant length. Every answer is checked, and every picture drawn, by `scripts/diagrams/applied_103.py`.
