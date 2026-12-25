---
id: dfdf363a-a3e2-4327-9e79-07e1f66a9661
---

# Kinematics of a Particle 1: Motion in a Straight Line

**Kinematics describes motion: where a thing is, how fast it moves, and how its speed changes, without asking what pushes it.**

## Before you start
<!-- bite: fd8cb0b1-9a99-4d05-9e75-75838f8fbe4b -->

- You can differentiate: [[mathematics/06-calculus/02-calculus-1/07-derivative-rules/01-rules|Derivative Rules]].
- For the examples that go backwards, you can integrate powers and $e^x$: [[mathematics/06-calculus/03-calculus-2/01-integration-by-parts|Integration]]. Examples 1, 2, 4, 5 and 6 don't need it.

**What you will be able to do after this lesson:**

1. Go from position to velocity to acceleration, and back.
2. Tell distance from displacement, and speed from velocity.
3. Use the equations for constant acceleration.
4. Read a velocity-time graph.
5. Handle an acceleration that depends on the speed or on the place.

## What kinematics is
<!-- bite: 54f1a3a9-9437-412a-9ccd-38255d90e7d3 -->

> **Kinematics is the study of motion without its causes. Rectilinear motion is motion along a straight line.**

The next subject, kinetics, asks why the thing moves. Here we only watch.

A **particle** is a body whose size we ignore. A bus is a big particle, but on the road from Lagos to Ibadan nobody asks where its back seat is. One point is enough.

Pick a point on the line to be 0, and pick which way is positive. Then one number, $s$, says where the particle is. That is its **position**. If $s$ is negative, it is on the other side of 0.

## Distance is not displacement
<!-- bite: c83d495c-251f-4b98-8006-80e85819b696 -->

You walk 50 m to a shop, and then 30 m back towards home.

![A line from 0 to 50 metres. A green arrow goes 50 m forward, and a red arrow comes 30 m back, ending at 20.](../images/kin-walk.svg)

- **Distance** is all the ground you covered: $50 + 30 = 80$ m. It never goes down.
- **Displacement** is how far you ended from where you started, with a sign for the direction: $50 - 30 = 20$ m.

The same split happens with speed. **Velocity** has a sign: $-3$ m/s means 3 m/s backwards. **Speed** is its size, without the sign.

## Velocity and acceleration
<!-- bite: ba4a9b74-2b0b-468f-a872-80ede3adb964 -->

> **Velocity is the rate of change of position, $v = \dfrac{ds}{dt}$. Acceleration is the rate of change of velocity, $a = \dfrac{dv}{dt} = \dfrac{d^2s}{dt^2}$.**

So velocity tells you how fast the position is changing, and acceleration tells you how fast the velocity is changing. Going down the ladder, you differentiate. Going back up, you integrate, and each time you need one known value to find the constant.

![A ladder: s, v and a. Differentiate to go from s to v to a. Integrate, with a constant, to come back.](../images/kin-ladder.svg)

A negative acceleration doesn't always mean slowing down. The particle slows down when $v$ and $a$ have **opposite** signs, and speeds up when they have the same sign.

## Worked example 1: from position down
<!-- bite: aa64f7f8-2428-48a8-ad4d-ef80d25761c5 -->

**A particle is at $s = t^3 - 9t^2 + 24t$ metres after $t$ seconds. When is it at rest, and what is its acceleration then?**

"At rest" means $v = 0$.

$$\begin{aligned}
v &= \frac{ds}{dt} &&\text{differentiate } s \\
&= 3t^2 - 18t + 24 &&\text{at rest, this is 0} \\
0 &= 3t^2 - 18t + 24 &&\text{divide both sides by 3} \\
0 &= t^2 - 6t + 8 &&\text{factorise} \\
0 &= (t - 2)(t - 4)
\end{aligned}$$

So it is at rest at $\mathbf{t = 2 \text{ s}}$ and $\mathbf{t = 4 \text{ s}}$.

$$\begin{aligned}
a &= \frac{dv}{dt} &&\text{differentiate } v \\
&= 6t - 18 &&\text{put } t = 2 \text{, then } t = 4 \text{ in}
\end{aligned}$$

At $t = 2$ it is $\mathbf{-6 \text{ m/s}^2}$, and at $t = 4$ it is $\mathbf{6 \text{ m/s}^2}$. At rest doesn't mean no acceleration: the particle is turning round.

![Position against time. The curve is flat at t = 2, where s = 20, and at t = 4, where s = 16.](../images/kin-ex1.svg)

## Worked example 2: how far did it really go?
<!-- bite: 7e8d5b8e-b0af-4f74-b4cc-c9cfdd71befb -->

**For the same particle, find the displacement and the distance travelled in the first 5 seconds.**

It turns round at $t = 2$ and at $t = 4$, so find $s$ at the start, at each turn, and at the end:

| $t$ | 0 | 2 | 4 | 5 |
| :--- | :-: | :-: | :-: | :-: |
| $s$ | 0 | 20 | 16 | 20 |

- Displacement: $20 - 0 = \mathbf{20 \text{ m}}$.
- Distance: $20$ forward, $4$ back, $4$ forward. That is $20 + 4 + 4 = \mathbf{28 \text{ m}}$.

![Three arrows: 20 m forward, 4 m back, 4 m forward again.](../images/kin-ex2.svg)

If you only put $t = 5$ into $s$, you miss the 8 m of going back and coming again. Always look for the turns first.

## Worked example 3: from acceleration up
<!-- bite: a85462f6-aadc-4739-8573-9381c9722072 -->

**A particle has $a = 6t - 4$ m/s². At $t = 0$ it is at $s = 5$ m, moving at 3 m/s. Find where it is at $t = 2$.**

$$\begin{aligned}
v &= \int a\,dt &&\text{put } a \text{ in, and integrate} \\
&= 3t^2 - 4t + C &&v = 3 \text{ at } t = 0 \text{, so } C = 3 \\
&= 3t^2 - 4t + 3
\end{aligned}$$

$$\begin{aligned}
s &= \int v\,dt &&\text{put } v \text{ in, and integrate} \\
&= t^3 - 2t^2 + 3t + D &&s = 5 \text{ at } t = 0 \text{, so } D = 5 \\
&= t^3 - 2t^2 + 3t + 5 &&\text{put } t = 2 \text{ in} \\
&= 8 - 8 + 6 + 5 &&\text{add} \\
&= \mathbf{11 \text{ m}}
\end{aligned}$$

It started at 5 and moved 6 m. That 6 m is the area under the velocity graph.

![The velocity curve from t = 0 to t = 2, with the area under it shaded: 6 m.](../images/kin-ex3.svg)

## When the acceleration is constant
<!-- bite: b39c6ea8-e2e3-474d-b362-04937b270deb -->

Many motions have an acceleration that stays the same. Call the starting velocity $u$, the velocity after $t$ seconds $v$, and the displacement $s$.

![The velocity goes from u up to v in a straight line. The area under it is a rectangle, ut, and a triangle, half of t times at.](../images/kin-suvat.svg)

- The velocity gains $a$ every second: $v = u + at$.
- The displacement is the area, a rectangle and a triangle: $s = ut + \frac12at^2$.
- Get rid of $t$ between the two: $v^2 = u^2 + 2as$.

> **For constant acceleration: $v = u + at$, $\;s = ut + \frac12at^2$, $\;v^2 = u^2 + 2as$.**

## Which of the three?
<!-- bite: d3d2eb79-9ceb-44ec-8f0d-1e2a3b6ddb29 -->

Pick the one that has the thing you want and the three things you know. If $a$ changes with time, these are **wrong**: go back to the ladder.

## Worked example 4: braking
<!-- bite: ef7370d0-d610-40ca-bec5-5fcd7b4fdde2 -->

**A car is moving at 25 m/s. The driver brakes, and it slows by 5 m/s every second. How long does it take to stop, and how far does it go?**

$u = 25$, $v = 0$, $a = -5$, $t = \;?$, $s = \;?$

$$\begin{aligned}
v &= u + at &&\text{put the values in} \\
0 &= 25 - 5t &&\text{add } 5t \text{ to both sides} \\
5t &= 25 &&\text{divide both sides by 5} \\
t &= \mathbf{5 \text{ s}}
\end{aligned}$$

$$\begin{aligned}
v^2 &= u^2 + 2as &&\text{put the values in} \\
0 &= 625 - 10s &&\text{add } 10s \text{ to both sides} \\
10s &= 625 &&\text{divide both sides by 10} \\
s &= \mathbf{62.5 \text{ m}}
\end{aligned}$$

![Velocity falls in a straight line from 25 to 0 in 5 seconds. The area under it is 62.5 m.](../images/kin-ex4.svg)

Twice the speed needs **four** times the distance, because $u$ is squared. That is why speed limits matter.

## Worked example 5: up, then down past the start
<!-- bite: a9ad2441-6c30-458f-86b5-87ecabd9575f -->

**A stone is thrown straight up at 10 m/s from the top of a building 15 m high. Take $g = 10$ m/s². Find the greatest height above the ground, the time to reach the ground, and the speed there.**

Take up as positive, and the top of the building as 0. Gravity pulls down, so $a = -10$.

At the top, $v = 0$:

$$\begin{aligned}
v^2 &= u^2 + 2as &&\text{put the values in} \\
0 &= 100 - 20s &&\text{add } 20s \text{, then divide by 20} \\
s &= 5
\end{aligned}$$

So the greatest height is $15 + 5 = \mathbf{20 \text{ m}}$. On the ground, $s = -15$:

$$\begin{aligned}
s &= ut + \tfrac12at^2 &&\text{put the values in} \\
-15 &= 10t - 5t^2 &&\text{bring everything to the left} \\
5t^2 - 10t - 15 &= 0 &&\text{divide both sides by 5} \\
t^2 - 2t - 3 &= 0 &&\text{factorise} \\
(t - 3)(t + 1) &= 0
\end{aligned}$$

Time can't be negative, so $\mathbf{t = 3 \text{ s}}$. Then $v = 10 - 10(3) = -20$, a speed of $\mathbf{20 \text{ m/s}}$, downwards.

![The stone rises 5 m from a 15 m building to 20 m, and then falls 20 m to the ground.](../images/kin-ex5.svg)

One equation covers the whole trip, up and down. You don't have to split it.

## Worked example 6: read the graph
<!-- bite: 7e04a131-df4b-4f5b-8002-88cf8492e8c5 -->

**A bus leaves a stop, reaches 20 m/s after 20 s, stays at that speed for 30 s, and then stops in 10 s. Find its acceleration in the first part, and the distance between the stops.**

On a velocity-time graph, the **slope** is the acceleration and the **area** is the displacement.

First part: slope $= \dfrac{20}{20} = \mathbf{1 \text{ m/s}^2}$.

$$\begin{aligned}
\text{Distance} &= \text{triangle} + \text{rectangle} + \text{triangle} &&\text{put the sides in} \\
&= \tfrac12(20)(20) + 30(20) + \tfrac12(10)(20) &&\text{multiply} \\
&= 200 + 600 + 100 &&\text{add} \\
&= \mathbf{900 \text{ m}}
\end{aligned}$$

![The velocity graph is a trapezium. Its three parts have areas 200, 600 and 100 metres.](../images/kin-ex6.svg)

## When the acceleration is not a function of time
<!-- bite: 136d1da7-3397-4d7a-b0eb-790e7847e96b -->

Sometimes you know $a$ from the speed, as with drag, or from the place, as with a spring. Choose the form of $a$ that gives two separate sides:

- $a$ depends on $v$: use $\dfrac{dv}{dt} = a$.
- $a$ depends on $s$: use $v\dfrac{dv}{ds} = a$.

The second one is the chain rule: $\dfrac{dv}{dt} = \dfrac{dv}{ds} \times \dfrac{ds}{dt}$, and $\dfrac{ds}{dt}$ is $v$.

Then move everything with $v$ to one side and the rest to the other, and integrate both sides. That is called **separating the variables**.

## Worked example 7: acceleration from the speed
<!-- bite: 4c067fec-6cb6-4118-ac17-df62990531fb -->

**A boat moving at 20 m/s cuts its engine. The water slows it with $a = -0.5v$. Find $v$ after $t$ seconds, and when it is down to 5 m/s.**

$$\begin{aligned}
\frac{dv}{dt} &= -0.5v &&\text{separate the variables} \\
\int\frac{dv}{v} &= \int-0.5\,dt &&\text{integrate both sides} \\
\ln v &= -0.5t + C &&v = 20 \text{ at } t = 0 \text{, so } C = \ln 20 \\
\ln v - \ln 20 &= -0.5t &&\text{join the logarithms, and raise } e \text{ to both sides} \\
\frac{v}{20} &= e^{-0.5t} &&\text{multiply both sides by 20} \\
v &= \mathbf{20e^{-0.5t}}
\end{aligned}$$

$$\begin{aligned}
20e^{-0.5t} &= 5 &&\text{divide both sides by 20} \\
e^{-0.5t} &= \tfrac14 &&\text{take } \ln \text{ of both sides} \\
-0.5t &= -\ln 4 &&\text{divide both sides by } -0.5 \\
t &= 2\ln 4 &&\text{work it out} \\
&= \mathbf{2.77 \text{ s}}
\end{aligned}$$

![The speed falls towards 0 but never reaches it. The distance climbs towards 40 m and never passes it.](../images/kin-ex7.svg)

## Worked example 8: acceleration from the place
<!-- bite: 7aefec69-bfac-4b90-b1e3-9649f5705aed -->

**A mass on a spring has $a = -4x$, where $x$ is its position. It is let go from rest at $x = 3$ m. Find its greatest speed.**

$a$ depends on the place, so use $v\dfrac{dv}{dx}$.

$$\begin{aligned}
v\frac{dv}{dx} &= -4x &&\text{separate the variables} \\
\int v\,dv &= \int-4x\,dx &&\text{integrate both sides} \\
\frac{v^2}{2} &= -2x^2 + C &&v = 0 \text{ at } x = 3 \text{, so } C = 18 \\
\frac{v^2}{2} &= 18 - 2x^2 &&\text{multiply both sides by 2} \\
v^2 &= 36 - 4x^2
\end{aligned}$$

This is biggest at $x = 0$, where $v^2 = 36$. So the greatest speed is $\mathbf{6 \text{ m/s}}$, in the middle.

![The speed at each place: 0 at both ends, x = −3 and x = 3, and 6 m/s in the middle.](../images/kin-ex8.svg)

## Check your understanding
<!-- bite: ca4c8d55-3528-4c9c-a824-16cbef41c495 -->

1. <!-- q: mcq id="54c556cb" -->
   A particle has $v = -4$ m/s and $a = -2$ m/s². What is it doing?

   - [ ] Moving forwards and slowing down
   - [ ] Moving backwards and slowing down
   - [x] Moving backwards and speeding up
   - [ ] Standing still

   <details><summary>Answer</summary>

   $v$ is negative, so it moves backwards. $v$ and $a$ have the same sign, so it speeds up.

   </details>

2. <!-- q: gap id="25fa7fce" answers="acceleration;displacement|distance" -->
   On a velocity-time graph, the slope is the ___ and the area under the graph is the ___.

   <details><summary>Answer</summary>

   The slope is the acceleration, and the area is the displacement.

   </details>

3. <!-- q: mcq id="45763f7d" -->
   For which motion may you use $s = ut + \frac12at^2$?

   - [ ] $a = 6t$
   - [x] $a = -9.8$
   - [ ] $a = -2v$
   - [ ] $a = -4x$

   <details><summary>Answer</summary>

   Only when the acceleration is constant. The others change with the time, the speed or the place.

   </details>

4. <!-- q: open id="a9cad0a0" -->
   A ball thrown straight up stops for an instant at the top. A friend says that its acceleration there is 0. Are they right?

   <details><summary>Answer</summary>

   No. Its **velocity** is 0 at the top, but gravity still pulls, so its acceleration is still $g$ downwards. If the acceleration were 0 too, the ball would stay up there.

   </details>

## Check your understanding: worked problems
<!-- bite: 719d585f-3c06-42c8-87fc-ce22361e57bc -->

1. <!-- q: open id="ec92fa89" -->
   A particle is at $s = 2t^3 - 15t^2 + 24t$ metres after $t$ seconds. When is it at rest? Find the distance it travels in the first 5 seconds.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   v &= \frac{ds}{dt} &&\text{differentiate } s \\
   &= 6t^2 - 30t + 24 &&\text{take out 6} \\
   &= 6(t^2 - 5t + 4) &&\text{factorise} \\
   &= 6(t - 1)(t - 4)
   \end{aligned}$$

   So it is at rest at $\mathbf{t = 1}$ **and** $\mathbf{t = 4}$. The positions at $t = 0, 1, 4, 5$ are $0$, $11$, $-16$ and $-5$. The moves are 11, 27 and 11, so the distance is $11 + 27 + 11 = \mathbf{49 \text{ m}}$.

   </details>

2. <!-- q: exact id="18d124ca" answer="20" accept="20 m" -->
   A bike at 20 m/s brakes at 10 m/s². How many metres does it need to stop?

   <details><summary>Answer</summary>

   $u = 20$, $v = 0$, $a = -10$, $s = \;?$

   $$\begin{aligned}
   v^2 &= u^2 + 2as &&\text{put the values in} \\
   0 &= 400 - 20s &&\text{add } 20s \text{ to both sides} \\
   20s &= 400 &&\text{divide both sides by 20} \\
   s &= \mathbf{20 \text{ m}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="8aecd7a5" answer="750" accept="750 m" -->
   A train goes from rest to 20 m/s in 10 s, holds that speed for 30 s, and stops in 5 s. How many metres does it cover?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{Distance} &= \text{triangle} + \text{rectangle} + \text{triangle} &&\text{put the sides in} \\
   &= \tfrac12(10)(20) + 30(20) + \tfrac12(5)(20) &&\text{multiply} \\
   &= 100 + 600 + 50 &&\text{add} \\
   &= \mathbf{750 \text{ m}}
   \end{aligned}$$

   </details>

4. <!-- q: mcq id="1e0d7017" -->
   A particle starts from rest at $s = 0$ with $a = 12t$. Where is it at $t = 2$?

   - [ ] 24 m
   - [ ] 48 m
   - [x] 16 m
   - [ ] 8 m

   <details><summary>Answer</summary>

   $a$ changes, so integrate twice. Both constants are 0.

   $$\begin{aligned}
   v &= \int 12t\,dt &&\text{integrate} \\
   &= 6t^2 &&\text{integrate again for } s \\
   s &= 2t^3 &&\text{put } t = 2 \text{ in} \\
   &= \mathbf{16 \text{ m}}
   \end{aligned}$$

   48 comes from using $\frac12at^2$ with the last value of $a$, which is not allowed.

   </details>

## Flashcards
<!-- bite: 348831c9-baa1-4e96-8962-ae6f4deb42eb -->

1. <!-- card: id="2cb150e6" --> What is the difference between distance and displacement?

   <details><summary>Answer</summary>

   Distance is all the ground covered. Displacement is how far the end is from the start, with a sign for the direction.

   </details>

2. <!-- card: id="467a4fca" --> How do you get $v$ and $a$ from $s$?

   <details><summary>Answer</summary>

   $v = \dfrac{ds}{dt}$ and $a = \dfrac{dv}{dt}$.

   </details>

3. <!-- card: id="58439047" --> What are the three equations for constant acceleration?

   <details><summary>Answer</summary>

   $v = u + at$, $s = ut + \frac12at^2$ and $v^2 = u^2 + 2as$.

   </details>

4. <!-- card: id="9ad6b7db" --> How do you find the distance travelled when the particle turns round?

   <details><summary>Answer</summary>

   Solve $v = 0$ for the turning times, find $s$ at each one and at both ends, and add the sizes of the moves.

   </details>

5. <!-- card: id="97d46442" --> Which form of $a$ do you use when it depends on the place?

   <details><summary>Answer</summary>

   $v\dfrac{dv}{ds}$.

   </details>

## Before moving on
<!-- bite: 8852b18f-4b1d-4f7c-b6af-9829a0306bcd -->

You are done when you can, with the lesson closed:

- [ ] Find when $s = t^3 - 9t^2 + 24t$ is at rest, and the distance in 5 seconds.
- [ ] Get the three constant-acceleration equations from a graph.
- [ ] Say which of them you may use when $a = 6t$. (None.)

A ball doesn't always go straight up. Kick it, and it goes up and forward at the same time. **Next:** [[rigid-body-dynamics/01-kinematics-of-a-particle/02-kinematics-of-a-particle-2|Kinematics of a Particle 2]], where the path is a curve.

## Related
<!-- bite: cee29f95-72c0-4fa2-a502-062c4e623968 -->

- [[mathematics/06-calculus/02-calculus-1/08-applications/01-related-rates|Applications of the Derivative]]: more on rates of change
- [[rigid-body-dynamics/02-kinetics-of-a-particle|Kinetics of a Particle]]: the forces behind the motion

## About this lesson
<!-- bite: f5926e88-db3c-4e75-a126-f0098b72b0af -->

**Level:** Foundation. Part 1 of 2 on the kinematics of a particle. **Covers:** position, displacement, velocity and acceleration, going between them by differentiating and integrating, constant acceleration, velocity-time graphs, and acceleration as a function of the velocity or the position. Every answer is checked, and every picture drawn, by `scripts/diagrams/calculus_117.py`.
