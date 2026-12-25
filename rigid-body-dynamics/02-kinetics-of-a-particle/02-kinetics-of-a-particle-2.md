---
id: d33c0a94-49da-48cb-bf24-42641eae21bc
---

# Kinetics of a Particle 2: Curves, Throws and Air Resistance

**A force can turn a moving body without changing its speed, and it can also change its speed without turning it.**

## Before you start
<!-- bite: 68eb6084-0328-4e2d-a1f5-23d1af2af757 -->

- You can draw a free-body diagram and write $F = ma$: [[rigid-body-dynamics/02-kinetics-of-a-particle/01-kinetics-of-a-particle-1|Kinetics of a Particle 1]].
- You know the normal acceleration on a bend, $\dfrac{v^2}{r}$, and the projectile equations: [[rigid-body-dynamics/01-kinematics-of-a-particle/02-kinematics-of-a-particle-2|Kinematics of a Particle 2]].
- For the last three worked examples, you can separate the variables and integrate: [[rigid-body-dynamics/01-kinematics-of-a-particle/01-kinematics-of-a-particle-1|Kinematics of a Particle 1]], worked examples 7 and 8.

**What you will be able to do after this lesson:**

1. Find the force that keeps a body on a circle.
2. Find the safe speed on a flat bend and on a banked one.
3. Write the path of a projectile as one equation, and use the range formula.
4. Find the speed of a body that falls or rises through air.

## Who is turning the car?
<!-- bite: 37b87c79-172e-4c57-965c-6ad333f9872f -->

A car goes round a bend at a steady 15 m/s. The speed isn't changing, so do we need a force? Yes! The **direction** is changing, and that is an acceleration too: $\dfrac{v^2}{r}$, towards the centre. By Newton's second law, something must be pushing the car towards the centre.

> **The centripetal force is the resultant force towards the centre that keeps a body moving on a circle: $F = \dfrac{mv^2}{r}$.**

## A job, not a new force
<!-- bite: da6b211d-bed5-46ca-bc3a-a13ccfee31d4 -->

"Centripetal" means "centre-seeking". It is **not a new force**. It is a job, and some real force must do it: the friction on the tyres, the tension in a string, or gravity on the Moon.

![A car on a circle, seen from above. Its velocity points along the circle and the force points to the centre.](../images/knt-centre.svg)

## There is no outward force
<!-- bite: 42526482-f327-49ea-9086-8664d4da9615 -->

But in the bus you feel thrown outwards! What happens is that your body wants to go straight on (Newton's first law) while the bus turns under you. Nobody pushes you out. The side of the bus pushes you **in**.

Cut the string of a whirling stone, and the stone flies off **along** the circle, not away from the centre.

So for a circle, the method is the same as before, with one change: take **towards the centre** as positive, and write the total force that way $= \dfrac{mv^2}{r}$.

## Worked example 1: the safe speed on a flat bend
<!-- bite: 736d15fa-4330-4b26-8a5c-59e1931619d6 -->

**A car goes round a flat bend of radius 45 m. The coefficient of friction is 0.5. What is the greatest speed before it skids?**

$r = 45$, $\mu = 0.5$, $g = 10$, $v = \;?$

![The car from behind. Weight mg down, N up, and friction pointing to the centre of the bend.](../images/knt-ex7.svg)

The road is flat, so $N = mg$. Friction does the turning, and it can't be more than $\mu N$.

$$\begin{aligned}
\mu mg &= \frac{mv^2}{r} &&\text{divide both sides by } m \\
\mu g &= \frac{v^2}{r} &&\text{multiply both sides by } r \\
v^2 &= \mu gr &&\text{put the values in} \\
&= 0.5 \times 10 \times 45 &&\text{multiply} \\
&= 225 &&\text{take the positive square root} \\
v &= \mathbf{15 \text{ m/s}}
\end{aligned}$$

The mass cancelled! A loaded truck and a small car have the same limit. But if rain takes $\mu$ down to 0.2, the limit falls to $\sqrt{90} = 9.5$ m/s.

## Worked example 2: a banked road
<!-- bite: 0747219f-e167-49de-aeb3-76ffd389bfbf -->

**A bend of radius 80 m is tilted, so that cars at 20 m/s need no friction at all. Find the angle of the tilt.**

A tilted bend is called a **banked** bend. $N$ now leans towards the centre, so a part of it does the turning.

![A car on a road tilted at angle theta. N leans towards the centre: N cos theta holds up the weight, and N sin theta points to the centre.](../images/knt-ex8.svg)

- Up and down: $N\cos\theta = mg$
- To the centre: $N\sin\theta = \dfrac{mv^2}{r}$

$$\begin{aligned}
\frac{N\sin\theta}{N\cos\theta} &= \frac{mv^2}{r} \div mg &&\text{cancel } N \text{ on the left and } m \text{ on the right} \\
\tan\theta &= \frac{v^2}{rg} &&\text{put the values in} \\
&= \frac{400}{800} &&\text{divide} \\
&= 0.5 &&\text{take } \tan^{-1} \\
\theta &= \mathbf{26.6°}
\end{aligned}$$

## Worked example 3: a stone that goes round and round
<!-- bite: 040b30f7-d487-4437-b820-6f4a68a0d9f8 -->

**A 0.5 kg stone on a string 1.25 m long moves in a flat circle. The string makes an angle $\theta$ with the vertical, with $\cos\theta = 0.8$ and $\sin\theta = 0.6$. Find the tension and the speed.**

This is called a **conical pendulum**, because the string draws a cone. The radius is $1.25 \times 0.6 = 0.75$ m, not 1.25.

![The string slopes down to the stone, which moves on a flat circle of radius 0.75 m. T pulls along the string and the weight of 5 N pulls down.](../images/knt-ex9.svg)

Up and down, it balances:

$$\begin{aligned}
T\cos\theta &= mg &&\text{put the values in} \\
0.8T &= 5 &&\text{divide both sides by 0.8} \\
T &= \mathbf{6.25 \text{ N}}
\end{aligned}$$

To the centre:

$$\begin{aligned}
T\sin\theta &= \frac{mv^2}{r} &&\text{put the values in} \\
6.25 \times 0.6 &= \frac{0.5v^2}{0.75} &&\text{multiply both sides by 0.75, then divide by 0.5} \\
5.625 &= v^2 &&\text{take the positive square root} \\
v &= \mathbf{2.37 \text{ m/s}}
\end{aligned}$$

## Worked example 4: over the top
<!-- bite: d49bb36b-bded-47c9-9a89-2cc3845f9227 -->

**A 2 kg bucket of water is swung in an upright circle of radius 1.6 m. (i) What is the least speed at the top that keeps the string tight? (ii) Find the tension at the top when the speed there is 6 m/s.**

At the top, the centre is **below** the bucket. Both the weight and the tension point down, towards the centre.

![The bucket at the top of the circle. Its weight and the tension both point down to the centre.](../images/knt-ex10.svg)

$$\begin{aligned}
T + mg &= \frac{mv^2}{r}
\end{aligned}$$

**(i)** At the least speed, the string is just going slack, so $T = 0$.

$$\begin{aligned}
mg &= \frac{mv^2}{r} &&\text{divide by } m \text{, and multiply by } r \\
v^2 &= gr &&\text{put the values in} \\
&= 10 \times 1.6 &&\text{multiply, and take the root} \\
v &= \mathbf{4 \text{ m/s}}
\end{aligned}$$

**(ii)**

$$\begin{aligned}
T &= \frac{mv^2}{r} - mg &&\text{put the values in} \\
&= \frac{2 \times 36}{1.6} - 20 &&\text{work out the fraction} \\
&= 45 - 20 &&\text{subtract} \\
&= \mathbf{25 \text{ N}}
\end{aligned}$$

## The forces on a projectile
<!-- bite: 4e282ed3-42a4-4fec-93ee-8d801ead3238 -->

In the kinematics lesson we said that a thrown ball has $a_x = 0$ and $a_y = -g$. Now we can say why. Once it leaves your hand, the only force on it is its weight.

- Across: $0 = ma_x$, so $a_x = 0$.
- Up: $-mg = ma_y$, so $a_y = -g$. The mass cancels, so a big stone and a small one fly the same way.

Then $x = ut\cos\theta$ and $y = ut\sin\theta - \frac12gt^2$. Get $t = \dfrac{x}{u\cos\theta}$ from the first, put it in the second, and time is gone:

## The path in one equation
<!-- bite: b2d64865-0cef-4e85-b69c-8007842a09fd -->

> **The path of a projectile is $y = x\tan\theta - \dfrac{gx^2}{2u^2\cos^2\theta}$. It is a parabola.**

Use it when a question gives you a **place** and says nothing about time.

![The path y against x. The straight line x tan theta is where the ball would go without gravity, and it falls below that line.](../images/knt-path.svg)

## Worked example 5: will it clear the wall?
<!-- bite: 32703c99-136e-4995-9888-72081f214b66 -->

**A ball is kicked from the ground at 25 m/s, with $\sin\theta = 0.6$ and $\cos\theta = 0.8$. A wall 10 m high stands 30 m away. Does the ball go over it?**

$x = 30$, $u = 25$, $\tan\theta = \dfrac{0.6}{0.8} = 0.75$, $y = \;?$

$$\begin{aligned}
y &= x\tan\theta - \frac{gx^2}{2u^2\cos^2\theta} &&\text{put the values in} \\
&= 30(0.75) - \frac{10 \times 900}{2 \times 625 \times 0.64} &&\text{work out each part} \\
&= 22.5 - 11.25 &&\text{subtract} \\
&= \mathbf{11.25 \text{ m}}
\end{aligned}$$

The wall is 10 m high, so **yes**, it clears it by 1.25 m.

![The ball is 11.25 m high when it passes over the 10 m wall.](../images/knt-ex11.svg)

## The range in one line
<!-- bite: 0fad1ecc-aee7-4ed2-a6e8-14307a41294b -->

The ball lands when $y = 0$ again. Put $y = 0$ in the path, solve for $x$, and use $2\sin\theta\cos\theta = \sin 2\theta$:

> **The range on level ground is $R = \dfrac{u^2\sin 2\theta}{g}$. It is greatest at $\theta = 45°$, where $R = \dfrac{u^2}{g}$.**

$\sin 2\theta$ can't be more than 1, and it is 1 when $2\theta = 90°$. That's where the 45° comes from.

Two different angles can give the **same** range: one low and fast, one high and slow. The two always add up to 90°.

## Worked example 6: two ways to hit one spot
<!-- bite: 333e4288-2439-4b8c-b41e-b73dcf45d3cf -->

**A hose throws water at 20 m/s. At what angles will it hit a fire 20 m away on level ground?**

$$\begin{aligned}
R &= \frac{u^2\sin 2\theta}{g} &&\text{put the values in} \\
20 &= \frac{400\sin 2\theta}{10} &&\text{divide 400 by 10} \\
20 &= 40\sin 2\theta &&\text{divide both sides by 40} \\
0.5 &= \sin 2\theta
\end{aligned}$$

$\sin$ is 0.5 at 30° and also at $180° - 30° = 150°$. So $2\theta = 30°$ or $150°$, and $\theta = \mathbf{15°}$ or $\mathbf{75°}$.

![Two paths to the same point 20 m away: a low one at 15 degrees and a high one at 75 degrees.](../images/knt-ex12.svg)

## When the air pushes back
<!-- bite: d23e276b-0e02-4cd2-ae0b-e4bc6e6ca75c -->

Drop a sheet of paper and a coin. The coin wins, so the air matters. The air's push is called the **resistance** or the **drag**. It acts against the motion, and it grows with the speed. Two models are used:

- slow and small things: resistance $= mkv$
- fast and big things: resistance $= mkv^2$

$k$ is a number found by experiment. The $m$ is put there only to make it cancel.

## Why falling things stop speeding up
<!-- bite: dd294103-2c6d-49b5-b1d9-24c24df06cd4 -->

A falling body starts fast on the increase. As it speeds up, the drag grows, until it is as big as the weight. Then the resultant is 0, and the speed stops growing.

> **Terminal velocity is the steady speed at which the resistance equals the weight.**

![Three pictures of a falling ball. The drag arrow grows from nothing until it equals the weight.](../images/knt-drag.svg)

## Worked example 7: drag that goes with the speed
<!-- bite: ae02ad50-64eb-42ba-8993-5a05b1cb22f1 -->

**A body falls from rest with resistance $mkv$, where $k = 0.5$. Find its terminal velocity, and its speed after 2 s.**

Down is positive.

$$\begin{aligned}
mg - mkv &= ma &&\text{divide both sides by } m \\
g - kv &= a
\end{aligned}$$

At terminal velocity, $a = 0$, so $v = \dfrac gk = \dfrac{10}{0.5} = \mathbf{20 \text{ m/s}}$.

For the speed at a time, use $a = \dfrac{dv}{dt}$:

$$\begin{aligned}
\frac{dv}{dt} &= 10 - 0.5v &&\text{take out 0.5} \\
\frac{dv}{dt} &= 0.5(20 - v) &&\text{separate the variables} \\
\int\frac{dv}{20 - v} &= \int 0.5\,dt &&\text{integrate both sides} \\
-\ln(20 - v) &= 0.5t + C &&v = 0 \text{ at } t = 0 \text{, so } C = -\ln 20 \\
\ln\frac{20}{20 - v} &= 0.5t &&\text{raise } e \text{ to both sides, and rearrange} \\
v &= 20\left(1 - e^{-0.5t}\right) &&\text{put } t = 2 \text{ in} \\
&= \mathbf{12.6 \text{ m/s}}
\end{aligned}$$

![The speed climbs towards 20 m/s and flattens. Without air it would be a straight line that never stops climbing.](../images/knt-ex13.svg)

## Worked example 8: drag that goes with the speed squared
<!-- bite: 7f51494e-c55d-49b5-926f-40982363d280 -->

**A body falls from rest with resistance $mkv^2$, where $k = 0.1$. Find its terminal velocity, and its speed after falling 5 m.**

$g - kv^2 = a$. At terminal velocity $a = 0$, so $v^2 = \dfrac{10}{0.1} = 100$ and $v = \mathbf{10 \text{ m/s}}$.

The question gives a **distance**, so use $a = v\dfrac{dv}{dx}$:

$$\begin{aligned}
v\frac{dv}{dx} &= 10 - 0.1v^2 &&\text{take out 0.1} \\
v\frac{dv}{dx} &= 0.1(100 - v^2) &&\text{separate the variables} \\
\int\frac{v\,dv}{100 - v^2} &= \int 0.1\,dx &&\text{integrate both sides} \\
-\tfrac12\ln(100 - v^2) &= 0.1x + C &&v = 0 \text{ at } x = 0 \text{, so } C = -\tfrac12\ln 100 \\
\ln\frac{100}{100 - v^2} &= 0.2x &&\text{raise } e \text{ to both sides, and rearrange} \\
v^2 &= 100\left(1 - e^{-0.2x}\right) &&\text{put } x = 5 \text{ in} \\
&= 63.2 &&\text{take the positive square root} \\
v &= \mathbf{7.95 \text{ m/s}}
\end{aligned}$$

![The speed against the distance fallen. It passes 7.95 m/s at 5 m and flattens towards 10 m/s.](../images/knt-ex14.svg)

## Worked example 9: thrown up into the air
<!-- bite: e58a375b-4d5d-449f-8e1e-8121614b1405 -->

**A ball is thrown straight up at 10 m/s, with resistance $mkv^2$ and $k = 0.1$. How high does it go?**

Going up, the weight **and** the drag both point down. Up is positive, so $a = -g - kv^2$.

$$\begin{aligned}
v\frac{dv}{dx} &= -(10 + 0.1v^2) &&\text{take out 0.1} \\
v\frac{dv}{dx} &= -0.1(100 + v^2) &&\text{separate the variables} \\
\int\frac{v\,dv}{100 + v^2} &= -\int 0.1\,dx &&\text{integrate both sides} \\
\tfrac12\ln(100 + v^2) &= -0.1x + C &&v = 10 \text{ at } x = 0 \text{, so } C = \tfrac12\ln 200 \\
0.1x &= \tfrac12\ln\frac{200}{100 + v^2} &&\text{at the top, put } v = 0 \text{ in} \\
0.1x &= \tfrac12\ln 2 &&\text{multiply both sides by 10} \\
x &= \mathbf{3.47 \text{ m}}
\end{aligned}$$

Without air it would reach $\dfrac{u^2}{2g} = 5$ m.

![Two heights: 5 m without air, and 3.47 m with air.](../images/knt-ex15.svg)

## Curves and drag on one page
<!-- bite: ea4448ee-3d8f-4ca5-a80b-1c55e88d9023 -->

1. **On a circle:** total force to the centre $= \dfrac{mv^2}{r}$. Across it, the forces balance.
2. **Flat bend:** $v^2 = \mu gr$. **Banked, no friction:** $\tan\theta = \dfrac{v^2}{rg}$.
3. **Upright circle, at the top:** $T + mg = \dfrac{mv^2}{r}$. Least speed: $v^2 = gr$. At the bottom: $T - mg = \dfrac{mv^2}{r}$.
4. **Projectile, a place and no time:** $y = x\tan\theta - \dfrac{gx^2}{2u^2\cos^2\theta}$. **Range:** $\dfrac{u^2\sin 2\theta}{g}$.
5. **Drag, falling:** $a = g - (\text{drag})$, each divided by $m$. **Drag, rising:** $a = -g - (\text{drag})$.
6. Asked about **time**, use $a = \dfrac{dv}{dt}$. Asked about **distance**, use $a = v\dfrac{dv}{dx}$.
7. **Terminal velocity:** set $a = 0$.

## Check your understanding
<!-- bite: 82191921-6017-4437-a368-cf856e8ca95e -->

1. <!-- q: mcq id="ef0c4289" -->
   A stone on a string moves in a circle on a smooth table. The string is cut. Which way does the stone go?

   - [ ] Straight out, away from the centre
   - [ ] In towards the centre
   - [x] Straight on, along the line that it was moving on
   - [ ] It keeps going round

   <details><summary>Answer</summary>

   Straight on. With the string cut, no force acts across its path, so it keeps the velocity that it had, and that pointed along the circle.

   </details>

2. <!-- q: gap id="5806e37a" answers="weight;zero|0" -->
   At terminal velocity, the air resistance equals the ___, and the acceleration is ___.

   <details><summary>Answer</summary>

   The resistance equals the weight, so the resultant force is zero, and so is the acceleration.

   </details>

3. <!-- q: mcq id="fe058357" -->
   A ball is thrown at 35° and lands some distance away. At which other angle, with the same speed, would it land at the same place?

   - [ ] 45°
   - [x] 55°
   - [ ] 70°
   - [ ] 145°

   <details><summary>Answer</summary>

   55°. The two angles add up to 90°.

   </details>

4. <!-- q: open id="5cadf16c" -->
   Why does a ball that is thrown straight up with air resistance take longer to come down than to go up?

   <details><summary>Answer</summary>

   At every height, the ball has lost energy to the air since it last passed there, so it comes down through each height more slowly than it went up. The same distance at lower speeds takes longer.

   </details>

## Check your understanding: worked problems
<!-- bite: 4c2cd7b5-57a8-402c-be78-a3413edf4f48 -->

1. <!-- q: exact id="091cfd2c" answer="20" accept="20 m/s" -->
   A flat bend has a radius of 100 m, and the coefficient of friction is 0.4. Take $g = 10$ m/s². Find the greatest safe speed in m/s.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   v^2 &= \mu gr &&\text{put the values in} \\
   &= 0.4 \times 10 \times 100 &&\text{multiply} \\
   &= 400 &&\text{take the positive square root} \\
   v &= \mathbf{20 \text{ m/s}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="607835bc" answer="58" accept="58 N" -->
   A 2 kg bucket is swung in an upright circle of radius 1 m. At the **bottom** its speed is $\sqrt{19}$ m/s. Take $g = 10$ m/s². Find the tension in newtons.

   <details><summary>Answer</summary>

   At the bottom, the centre is above, so $T$ helps and the weight is against.

   $$\begin{aligned}
   T - mg &= \frac{mv^2}{r} &&\text{add } mg \text{ to both sides} \\
   T &= \frac{mv^2}{r} + mg &&\text{put the values in} \\
   &= \frac{2 \times 19}{1} + 20 &&\text{work it out} \\
   &= \mathbf{58 \text{ N}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="269a5226" answer="7" accept="7 m" -->
   A ball is kicked from the ground at 20 m/s, with $\tan\theta = 0.75$ and $\cos\theta = 0.8$. Take $g = 10$ m/s². How high is it, in metres, when it is 16 m away?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   y &= x\tan\theta - \frac{gx^2}{2u^2\cos^2\theta} &&\text{put the values in} \\
   &= 16(0.75) - \frac{10 \times 256}{2 \times 400 \times 0.64} &&\text{work out each part} \\
   &= 12 - 5 &&\text{subtract} \\
   &= \mathbf{7 \text{ m}}
   \end{aligned}$$

   </details>

4. <!-- q: open id="7d887e1f" -->
   A body falls from rest with resistance $mkv$, where $k = 0.4$. Take $g = 10$ m/s². Find its terminal velocity, and the time it takes to reach half of it.

   <details><summary>Answer</summary>

   $a = 10 - 0.4v$. At terminal velocity $a = 0$, so $v = \dfrac{10}{0.4} = \mathbf{25 \text{ m/s}}$.

   $$\begin{aligned}
   \frac{dv}{dt} &= 0.4(25 - v) &&\text{separate the variables, and integrate} \\
   \ln\frac{25}{25 - v} &= 0.4t &&\text{put } v = 12.5 \text{ in} \\
   \ln 2 &= 0.4t &&\text{divide both sides by 0.4} \\
   t &= \mathbf{1.73 \text{ s}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: b9c96428-001e-4545-8acc-8b8283b43180 -->

1. <!-- card: id="03832c33" --> What is the centripetal force?

   <details><summary>Answer</summary>

   The resultant force towards the centre that keeps a body on a circle, $\dfrac{mv^2}{r}$.

   </details>

2. <!-- card: id="c39a142f" --> What is the safe speed on a flat bend?

   <details><summary>Answer</summary>

   $v = \sqrt{\mu gr}$. The mass doesn't matter.

   </details>

3. <!-- card: id="0cff9959" --> State the angle of banking for no friction.

   <details><summary>Answer</summary>

   $\tan\theta = \dfrac{v^2}{rg}$.

   </details>

4. <!-- card: id="dc009ef7" --> State the range on level ground, and the angle for the greatest range.

   <details><summary>Answer</summary>

   $R = \dfrac{u^2\sin 2\theta}{g}$, greatest at 45°.

   </details>

5. <!-- card: id="263d3ea7" --> What is terminal velocity?

   <details><summary>Answer</summary>

   The steady speed at which the resistance equals the weight.

   </details>

6. <!-- card: id="85d79f83" --> With drag, when do you use $v\dfrac{dv}{dx}$ for $a$?

   <details><summary>Answer</summary>

   When the question is about a distance or a height, not a time.

   </details>

## Before moving on
<!-- bite: 3160698d-f747-48e0-b91f-3c0e8c60a794 -->

You are done when you can, with the lesson closed:

- [ ] Explain why a car at a steady speed on a bend still needs a force.
- [ ] Find the angle of a banked bend from its two equations.
- [ ] Get the terminal velocity for resistance $mkv$ and for $mkv^2$.

Did you notice how long the way was from a force to a speed? Find $a$, then use kinematics or integrate. For many questions there is a shortcut that never mentions $a$. **Next:** [[rigid-body-dynamics/03-energy-and-momentum-methods/01-energy-and-momentum-methods-1|Energy and Momentum Methods 1]].

## Related
<!-- bite: 835e0d28-3039-4ff9-8682-8af561022894 -->

- [[rigid-body-dynamics/01-kinematics-of-a-particle/02-kinematics-of-a-particle-2|Kinematics of a Particle 2]]: curved motion without the forces
- [[rigid-body-dynamics/05-particle-dynamics-and-moving-axes|Particle Dynamics and Moving Axes]]: throws in three dimensions

## About this lesson
<!-- bite: eaa64ef9-8638-4fa3-a911-08b5746e46d2 -->

**Level:** Foundation. Part 2 of 2 on the kinetics of a particle. **Covers:** circular motion, flat and banked bends, the conical pendulum, upright circles, the projectile's path and range, and vertical motion with resistance $mkv$ and $mkv^2$. $g$ is taken as 10 m/s². Every answer is checked, and every picture drawn, by `scripts/diagrams/mechanics_124.py`.
