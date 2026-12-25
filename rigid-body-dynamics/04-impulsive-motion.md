---
id: e0e5f57c-c513-4096-a44d-c271e5e4bd5a
---

# Impulsive Motion

**In impulsive motion, a very big force acts for a very short time, so the velocity jumps while the body has hardly moved.**

## Before you start
<!-- bite: 84861cc7-8efb-4cd3-a793-5e6d6f514271 -->

- You can use impulse and conservation of momentum: [[rigid-body-dynamics/03-energy-and-momentum-methods/02-energy-and-momentum-methods-2|Energy and Momentum Methods 2]].
- You can solve two equations with two unknowns by adding or subtracting them.

**What you will be able to do after this lesson:**

1. Find how high a ball bounces.
2. Find both speeds after two spheres collide head-on.
3. Handle a slanted bounce, and a slanted collision of smooth spheres.
4. Find the energy lost, and the jerk in a string.

## What impulsive motion is
<!-- bite: b347446f-fe32-48ed-8159-56e8bf9a11d3 -->

Clap your hands. The clap lasts a few thousandths of a second. Kick a ball, hammer a nail, let a phone hit the floor: it is all the same kind of event.

> **Impulsive motion is motion in which a very large force acts for a very short time and changes the velocity suddenly. The force is called an impulsive force.**

We never see the force itself, only its impulse $J$. Two things make life easy during the hit:

- The time is so short that the body **doesn't move** while it is hit.
- Ordinary forces, such as the weight, are tiny beside the hit, so we **ignore** them until it is over.

So we only compare "just before" with "just after".

## How bouncy?
<!-- bite: 1eaa8ba8-aaa5-45ca-a237-31b0434f3345 -->

Drop a tennis ball and a ball of wet clay. The tennis ball comes back. The clay goes "pat" and stays. We need a number for this.

> **Newton's law of restitution: for two bodies that hit, $\dfrac{\text{speed of separation}}{\text{speed of approach}} = e$. The number $e$ is the coefficient of restitution, and $0 \le e \le 1$.**

"Restitution" means "giving back". **Approach** is how fast the gap closes before, and **separation** is how fast it opens after.

## From wet clay to a perfect bounce
<!-- bite: cfe0885e-e889-4a1f-a6e2-8e8b8025f718 -->

- $e = 1$: **perfectly elastic**. They separate as fast as they came, and no energy is lost.
- $e = 0$: **perfectly inelastic**. They stay together, like the clay.
- Real things are in between: a tennis ball on concrete is about 0.75.

![A scale from 0 to 1: wet clay at 0, a tennis ball at 0.75, and a perfect bounce at 1.](images/imp-scale.svg)

## Impact on one page
<!-- bite: e3d38291-5a9a-41ff-b686-379c25907000 -->

**A body hits a fixed smooth surface:** the speed at right angles to it is multiplied by $e$ and turned back. The speed along it doesn't change.

**Two bodies in a line:** take one direction as positive, and write

1. momentum: $m_1u_1 + m_2u_2 = m_1v_1 + m_2v_2$
2. restitution: $v_2 - v_1 = e(u_1 - u_2)$

and then solve the two together. Body 1 is the one behind.

**Two smooth spheres, slanted:** use 1 and 2 **along the line of centres**. The parts at right angles to it don't change.

**Impulse on one body:** $J = mv - mu$. **Energy lost:** kinetic energy before − after.

**Traps:** in equation 2, the order on the right is turned round ($v_2 - v_1$, but $u_1 - u_2$). A body coming the other way has a **negative** $u$.

## Worked example 1: drop a ball
<!-- bite: 9e572145-5704-45ca-bffd-552281733ab8 -->

**A ball is dropped from 1.8 m onto a floor, with $e = 0.5$. How high does it bounce?**

Falling: $v^2 = 2gh = 2 \times 10 \times 1.8 = 36$, so it hits the floor at 6 m/s.

$$\begin{aligned}
\text{speed after} &= e \times \text{speed before} &&\text{put the values in} \\
&= 0.5 \times 6 &&\text{multiply} \\
&= 3 \text{ m/s}
\end{aligned}$$

Rising again:

$$\begin{aligned}
v^2 &= 2gh &&\text{put the values in} \\
9 &= 20h &&\text{divide both sides by 20} \\
h &= \mathbf{0.45 \text{ m}}
\end{aligned}$$

![A ball falls 1.8 m, hits at 6 m/s, leaves at 3 m/s and rises 0.45 m.](images/imp-ex1.svg)

$0.45$ is a quarter of $1.8$, and a quarter is $e^2$. That is always so: $\dfrac{\text{height after}}{\text{height before}} = e^2$. It's how you measure $e$ with only a ruler.

## Worked example 2: one ball hits another
<!-- bite: ce62a7f8-7156-4cbc-a70b-1f6a6ff4af7e -->

**A 2 kg ball at 6 m/s hits a 1 kg ball at rest, with $e = 0.5$. Find both speeds after.**

$m_1 = 2$, $u_1 = 6$, $m_2 = 1$, $u_2 = 0$, $v_1 = \;?$, $v_2 = \;?$

![Before: 2 kg at 6 m/s and 1 kg at rest. After: 3 m/s and 6 m/s.](images/imp-ex2.svg)

Momentum:

$$\begin{aligned}
m_1u_1 + m_2u_2 &= m_1v_1 + m_2v_2 &&\text{put the values in} \\
12 &= 2v_1 + v_2
\end{aligned}$$

Restitution:

$$\begin{aligned}
v_2 - v_1 &= e(u_1 - u_2) &&\text{put the values in} \\
v_2 - v_1 &= 0.5(6 - 0) &&\text{multiply} \\
v_2 - v_1 &= 3
\end{aligned}$$

Take the second from the first, and $v_2$ goes away:

$$\begin{aligned}
(2v_1 + v_2) - (v_2 - v_1) &= 12 - 3 &&\text{collect like terms} \\
3v_1 &= 9 &&\text{divide both sides by 3} \\
v_1 &= \mathbf{3 \text{ m/s}}
\end{aligned}$$

Then $v_2 = 3 + 3 = \mathbf{6 \text{ m/s}}$.

## Worked example 3: head-on
<!-- bite: 7f3d8f46-3cf0-462f-b0ba-6c2c59ceec1d -->

**A 3 kg ball at 4 m/s meets a 1 kg ball coming the other way at 4 m/s, with $e = 0.5$. Find both velocities after.**

Right is positive, so $u_1 = 4$ and $u_2 = -4$.

- Momentum: $3(4) + 1(-4) = 3v_1 + v_2$, so $3v_1 + v_2 = 8$.
- Restitution: $v_2 - v_1 = 0.5(4 - (-4))$, so $v_2 - v_1 = 4$.

$$\begin{aligned}
(3v_1 + v_2) - (v_2 - v_1) &= 8 - 4 &&\text{collect like terms} \\
4v_1 &= 4 &&\text{divide both sides by 4} \\
v_1 &= \mathbf{1 \text{ m/s}}
\end{aligned}$$

Then $v_2 = 4 + 1 = \mathbf{5 \text{ m/s}}$. Both are positive, so both now go to the right. The small ball was turned round.

![Before: 4 m/s to the right and 4 m/s to the left. After: 1 m/s and 5 m/s, both to the right.](images/imp-ex3.svg)

Always check: the one in front must be at least as fast as the one behind. If not, they would go through each other.

## Worked example 4: the hit and the heat
<!-- bite: a0c39ad2-c50d-4b5b-afa3-0fd89b18e061 -->

**For the collision of a 2 kg ball at 6 m/s with a 1 kg ball at rest, after which they move at 3 m/s and 6 m/s, find the impulse on the 1 kg ball and the energy lost.**

$$\begin{aligned}
J &= m_2v_2 - m_2u_2 &&\text{put the values in} \\
&= 1(6) - 0 &&\text{subtract} \\
&= \mathbf{6 \text{ N s}}
\end{aligned}$$

The 2 kg ball gets the same impulse backwards: $2(3) - 2(6) = -6$ ✓.

$$\begin{aligned}
\text{Lost} &= \text{energy before} - \text{energy after} &&\tfrac12mv^2 \text{ for each ball} \\
&= \tfrac12(2)(36) - \left[\tfrac12(2)(9) + \tfrac12(1)(36)\right] &&\text{multiply} \\
&= 36 - 27 &&\text{subtract} \\
&= \mathbf{9 \text{ J}}
\end{aligned}$$

![Energy bars: 36 J before, 27 J after, 9 J lost.](images/imp-ex4.svg)

If you ever get more energy after than before, there is a mistake somewhere.

## Worked example 5: a slanted bounce
<!-- bite: c7fbd627-5021-4600-977e-93455544bca9 -->

**A ball hits a smooth floor with a velocity of 8 m/s across and 6 m/s down, and $e = 0.5$. Find its speed and direction after.**

"Smooth" means no friction, so nothing pushes it along the floor.

- Along the floor: 8 m/s, no change.
- Away from the floor: $0.5 \times 6 = 3$ m/s, upwards.

$$\begin{aligned}
v &= \sqrt{v_x^2 + v_y^2} &&\text{put the values in} \\
&= \sqrt{64 + 9} &&\text{add, and take the root} \\
&= \mathbf{8.54 \text{ m/s}}
\end{aligned}$$

The angle with the floor is $\tan^{-1}\dfrac38 = \mathbf{20.6°}$. It came in at $\tan^{-1}\dfrac68 = 36.9°$, so it leaves flatter.

![The ball comes in at 36.9 degrees and leaves at 20.6 degrees. The 8 m/s along the floor is the same.](images/imp-ex5.svg)

## When two spheres hit at a slant
<!-- bite: 4a353bfa-410e-4b52-83ee-3da4553e28a7 -->

Think of two snooker balls that don't meet head-on. Smooth spheres can only push each other **along the line that joins their centres**. We call it the **line of centres**.

![Two spheres touching. The push acts only along the line through their centres.](images/imp-line.svg)

So split each velocity into two parts:

- **along** the line of centres: a head-on collision, as in worked examples 2 and 3;
- **across** it: no push, so no change.

> **When the velocities are along the line of centres, the impact is direct. When they are not, it is oblique.**

## Worked example 6: snooker
<!-- bite: 616bea61-f420-4a3c-933b-099128bcc1bb -->

**Two smooth spheres have a mass of 2 kg each. Sphere $A$ has a velocity of $(4, 3)$ m/s when it hits $B$, which is at rest. The line of centres is the $x$ direction, and $e = 0.5$. Find both velocities after.**

**Across** ($y$): $A$ keeps 3, and $B$ keeps 0.

**Along** ($x$):

- Momentum: $2(4) + 0 = 2v_1 + 2v_2$, so $v_1 + v_2 = 4$.
- Restitution: $v_2 - v_1 = 0.5(4 - 0)$, so $v_2 - v_1 = 2$.

$$\begin{aligned}
(v_1 + v_2) + (v_2 - v_1) &= 4 + 2 &&\text{collect like terms} \\
2v_2 &= 6 &&\text{divide both sides by 2} \\
v_2 &= 3
\end{aligned}$$

Then $v_1 = 4 - 3 = 1$. So $A$ moves at $\mathbf{(1, 3) \text{ m/s}}$, a speed of $\sqrt{10} = 3.16$ m/s, and $B$ moves at $\mathbf{(3, 0) \text{ m/s}}$.

![Sphere A comes in at (4, 3). After, A goes off at (1, 3) and B goes along the line of centres at (3, 0).](images/imp-ex6.svg)

$B$ was at rest, so it must go off along the line of centres. That's how players aim.

## Worked example 7: the string jerks tight
<!-- bite: 566740c4-8895-48a8-925e-590dfc22f008 -->

**A 2 kg block slides at 6 m/s on a smooth table. A slack string joins it to a 1 kg block at rest. Find the common speed when the string goes tight, and the impulse in the string.**

A string that goes tight gives an **impulsive tension**: a pull of the same size at both ends. It doesn't stretch, so afterwards both blocks have the same speed.

$$\begin{aligned}
m_1u_1 + m_2u_2 &= (m_1 + m_2)v &&\text{put the values in} \\
2(6) + 0 &= 3v &&\text{multiply, then divide both sides by 3} \\
v &= \mathbf{4 \text{ m/s}}
\end{aligned}$$

$$\begin{aligned}
J &= m_2v - m_2u_2 &&\text{put the values in, for the 1 kg block} \\
&= 1(4) - 0 &&\text{subtract} \\
&= \mathbf{4 \text{ N s}}
\end{aligned}$$

![Before: the string is slack, and only the 2 kg block moves. After: it is tight, and both move at 4 m/s.](images/imp-ex7.svg)

## Worked example 8: a bullet into a block
<!-- bite: 044fcd33-ef7b-4f53-b99c-8b92f08c69c5 -->

**A 0.02 kg bullet at 300 m/s stops inside a 1.98 kg block that hangs on a long string. How high does the block swing?**

First the hit, by momentum. The bullet and the block together have 2 kg.

$$\begin{aligned}
m_1u_1 + m_2u_2 &= (m_1 + m_2)v &&\text{put the values in} \\
0.02(300) + 0 &= 2v &&\text{multiply, then divide both sides by 2} \\
v &= 3 \text{ m/s}
\end{aligned}$$

Then the swing, by energy:

$$\begin{aligned}
\tfrac12mv^2 &= mgh &&\text{divide both sides by } mg \\
h &= \frac{v^2}{2g} &&\text{put the values in} \\
&= \frac{9}{20} &&\text{divide} \\
&= \mathbf{0.45 \text{ m}}
\end{aligned}$$

![The bullet enters the block. The two together leave at 3 m/s and swing up 0.45 m.](images/imp-ex8.svg)

This is a **ballistic pendulum**, a real way to measure the speed of a bullet. Never use energy across the hit itself: the bullet had 900 J, and the block starts with only 9 J.

## Check your understanding
<!-- bite: 42f20f30-95cf-4b19-928f-b3f7ae064481 -->

1. <!-- q: mcq id="4b24642e" -->
   A ball hits a smooth floor at a slant. Which part of its velocity does the floor change?

   - [ ] Only the part along the floor
   - [x] Only the part at right angles to the floor
   - [ ] Both parts, by the same factor $e$
   - [ ] Neither

   <details><summary>Answer</summary>

   A smooth floor can only push at right angles to itself. That part is turned round and multiplied by $e$.

   </details>

2. <!-- q: gap id="2f53b560" answers="0|zero;1|one" -->
   Two bodies that stick together after a hit have $e =$ ___. In a perfectly elastic hit, $e =$ ___.

   <details><summary>Answer</summary>

   Sticking means no separation, so $e = 0$. Perfectly elastic means separation as fast as approach, so $e = 1$.

   </details>

3. <!-- q: mcq id="2e54b919" -->
   Two smooth spheres of the same mass collide head-on, one of them at rest, with $e = 1$. What happens?

   - [ ] They stick together
   - [ ] Both move at half the speed
   - [x] The moving one stops, and the other takes its whole speed
   - [ ] The moving one bounces straight back

   <details><summary>Answer</summary>

   Momentum gives $v_1 + v_2 = u$ and restitution gives $v_2 - v_1 = u$. So $v_1 = 0$ and $v_2 = u$.

   </details>

4. <!-- q: open id="01296b1e" -->
   Why may we ignore the weight of a ball while a bat hits it?

   <details><summary>Answer</summary>

   The hit lasts a very short time. The impulse of the weight, $mg \times t$, is tiny beside the impulse of the bat, so it changes the velocity by almost nothing in that time.

   </details>

## Check your understanding: worked problems
<!-- bite: 473e9e85-ae32-4d57-ad73-9afe477bed7d -->

1. <!-- q: exact id="577b458f" answer="0.8" accept="4/5" -->
   A ball dropped from 2.5 m bounces to a height of 1.6 m. Find $e$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   e^2 &= \frac{\text{height after}}{\text{height before}} &&\text{put the values in} \\
   &= \frac{1.6}{2.5} &&\text{divide} \\
   &= 0.64 &&\text{take the positive square root} \\
   e &= \mathbf{0.8}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="43478697" answer="4" accept="4 m/s" -->
   A 4 kg sphere at 5 m/s hits a 2 kg sphere moving ahead of it at 2 m/s in the same direction, with $e = 0$. Find their common speed in m/s.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   m_1u_1 + m_2u_2 &= (m_1 + m_2)v &&\text{put the values in} \\
   20 + 4 &= 6v &&\text{add, then divide both sides by 6} \\
   v &= \mathbf{4 \text{ m/s}}
   \end{aligned}$$

   </details>

3. <!-- q: open id="86ab4d0a" -->
   A 1 kg ball at 9 m/s hits a 2 kg ball at rest, with $e = \frac23$. Find both velocities after, and the energy lost.

   <details><summary>Answer</summary>

   - Momentum: $9 = v_1 + 2v_2$.
   - Restitution: $v_2 - v_1 = \frac23 \times 9 = 6$.

   $$\begin{aligned}
   (v_1 + 2v_2) + (v_2 - v_1) &= 9 + 6 &&\text{collect like terms} \\
   3v_2 &= 15 &&\text{divide both sides by 3} \\
   v_2 &= \mathbf{5 \text{ m/s}}
   \end{aligned}$$

   Then $v_1 = 5 - 6 = \mathbf{-1 \text{ m/s}}$, so it bounces back. The energy lost is $\frac12(1)(81) - \left[\frac12(1)(1) + \frac12(2)(25)\right] = 40.5 - 25.5 = \mathbf{15 \text{ J}}$.

   </details>

4. <!-- q: open id="ddbd8645" -->
   A ball hits a smooth wall with a velocity of 5 m/s along the wall and 12 m/s into it, and $e = 0.75$. Find its speed after, and the angle that it makes with the wall.

   <details><summary>Answer</summary>

   Along the wall: 5, no change. Away from the wall: $0.75 \times 12 = 9$.

   $$\begin{aligned}
   v &= \sqrt{5^2 + 9^2} &&\text{add, and take the root} \\
   &= \mathbf{10.3 \text{ m/s}}
   \end{aligned}$$

   The angle is $\tan^{-1}\dfrac95 = \mathbf{60.9°}$.

   </details>

## Flashcards
<!-- bite: c4a2a7ba-53a5-49f8-b453-5e35c0cb8c4c -->

1. <!-- card: id="e11c841f" --> What is impulsive motion?

   <details><summary>Answer</summary>

   Motion where a very large force acts for a very short time and changes the velocity suddenly.

   </details>

2. <!-- card: id="dacb86db" --> State Newton's law of restitution.

   <details><summary>Answer</summary>

   Speed of separation $= e \times$ speed of approach: $v_2 - v_1 = e(u_1 - u_2)$.

   </details>

3. <!-- card: id="15557b5c" --> How do the heights before and after a bounce give $e$?

   <details><summary>Answer</summary>

   $\dfrac{\text{height after}}{\text{height before}} = e^2$.

   </details>

4. <!-- card: id="b236ee34" --> What is an oblique impact?

   <details><summary>Answer</summary>

   One where the velocities are not along the line of centres.

   </details>

5. <!-- card: id="e8929d64" --> In an oblique impact of smooth spheres, what doesn't change?

   <details><summary>Answer</summary>

   Each sphere's velocity at right angles to the line of centres.

   </details>

6. <!-- card: id="3e5c94c2" --> A string goes tight. What is the same at both ends?

   <details><summary>Answer</summary>

   The impulse, and the speed along the string.

   </details>

## Before moving on
<!-- bite: d4ac7d12-6566-4ced-98f7-d1fb43651331 -->

You are done when you can, with the lesson closed:

- [ ] Find $e$ from two heights.
- [ ] Write the two equations for a head-on collision, with the right signs.
- [ ] Say why the speed of $B$ after a snooker shot points along the line of centres.

So far every body was a single point, or two of them. Real things are made of very many points. Does each one need its own equation? Luckily, no. **Next:** [[rigid-body-dynamics/11-systems-of-particles-and-rigid-bodies|Systems of Particles and Rigid Bodies]]. (Lessons 05 to 10 are not needed for it.)

## Related
<!-- bite: 26d90cc0-99f6-40d4-804e-54f0d9d9254d -->

- [[rigid-body-dynamics/03-energy-and-momentum-methods/02-energy-and-momentum-methods-2|Energy and Momentum Methods 2]]: impulse and conservation of momentum
- [[rigid-body-dynamics/02-kinetics-of-a-particle/01-kinetics-of-a-particle-1|Kinetics of a Particle 1]]: what happens before and after the hit

## About this lesson
<!-- bite: 0a1ce40e-c954-423f-993d-593b8559eaef -->

**Level:** Foundation. **Covers:** impulsive forces, the coefficient of restitution, direct and oblique impact of smooth spheres, bounces from a fixed surface, the energy lost, impulsive tension, and the ballistic pendulum. $g$ is taken as 10 m/s². Every answer is checked, and every picture drawn, by `scripts/diagrams/mechanics_124.py`.
