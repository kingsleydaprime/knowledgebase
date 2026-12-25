---
id: 7627c280-ddeb-4466-8be4-48af367d3920
---

# Lami's Theorem and the Polygon of Forces

**If you draw balanced forces one after another, tip to tail, you come back to where you started.**

## Before you start
<!-- bite: 0b9c5cde-761a-4b09-993e-4441fc6bb649 -->

- You know the resultant, and equilibrium at a point: [[statics/02-equilibrium-of-coplanar-forces|Equilibrium of Coplanar Forces]].
- You can use the sine rule: [[mathematics/03-geometry-trigonometry/04-trigonometry/03-sine-and-cosine-rules|Sine and Cosine Rules]].

**What you will be able to do after this lesson:**

1. Use Lami's theorem for three forces at a point.
2. Say where the lines of three balanced forces must meet.
3. Find a resultant by drawing a polygon.
4. Use the polygon to test for balance, or to find a missing force.

## Tip to tail
<!-- bite: 4f8372d4-cca6-435c-a278-949f2c16e8d1 -->

Walk 3 steps east, then 4 steps north. You can draw the walk as two arrows, the second starting at the tip of the first. Forces add in the same way.

If three forces are balanced, their resultant is zero. So the third arrow must end exactly where the first began: they make a closed triangle.

> **The triangle of forces: if three forces at a point are in equilibrium, they can be drawn tip to tail as the sides of a closed triangle.**

Each side has the direction of its force, and a length that shows its size.

![Left: three balanced forces P, Q and R on a ring. Right: the same three arrows, tip to tail, making a closed triangle.](images/lam-triangle.svg)

## What Lami's theorem says
<!-- bite: 81be3cef-8979-482e-8895-2790acba4203 -->

> **Lami's theorem: if three forces at a point are in equilibrium, each force is proportional to the sine of the angle between the other two: $\dfrac{P}{\sin\alpha} = \dfrac{Q}{\sin\beta} = \dfrac{R}{\sin\gamma}$.**

- $\alpha$ is the angle between $Q$ and $R$, the two that are **not** $P$.
- $\beta$ is between $P$ and $R$, and $\gamma$ is between $P$ and $Q$.
- The three angles add up to 360°, all the way round the point.

"Proportional" means that the ratio is the same for all three.

![Three forces at a point. The angle α is opposite to P, β is opposite to Q, and γ is opposite to R.](images/lam-angles.svg)

## Why it works
<!-- bite: e35943c0-baa1-445d-9351-412a7742e02d -->

It is the sine rule in the triangle of forces. When you slide the arrows tip to tail, the angle **inside** the triangle between $Q$ and $R$ is not $\alpha$. It is what is left of a straight line: $180° - \alpha$.

$$\begin{aligned}
\frac{P}{\sin(180° - \alpha)} &= \frac{Q}{\sin(180° - \beta)} &&\sin(180° - \alpha) = \sin\alpha \\
\frac{P}{\sin\alpha} &= \frac{Q}{\sin\beta}
\end{aligned}$$

And the same for $R$. So you never have to draw the triangle.

## Lami's theorem on one page
<!-- bite: 941a7028-d7ec-42bc-a8b0-158d0a8d8710 -->

1. Check that there are exactly **three** forces, that they meet at one point, and that they balance.
2. Draw all three arrows pointing **away** from the point.
3. Find the three angles between them. Check that they add up to 360°.
4. Write each force over the sine of the angle opposite to it.
5. Use the force that you know, usually the weight, to find the other two.

A useful picture: if a rope rises at 30° above the level, it makes $90° + 30° = 120°$ with the weight, which points straight down.

## Worked example 1: a lamp on two wires
<!-- bite: 3cb23f58-d771-4553-973c-80b4bfd8588c -->

A 100 N lamp hangs from two wires. Wire 1 rises to the left at 30° to the level, and wire 2 rises to the right at 60°. Find both tensions. The unknowns $T_1 = ?$ and $T_2 = ?$

The angles between the forces:

- between the two wires: $180° - 30° - 60° = 90°$, opposite to the weight
- between wire 2 and the weight: $90° + 60° = 150°$, opposite to $T_1$
- between wire 1 and the weight: $90° + 30° = 120°$, opposite to $T_2$

They add up to 360°. ✓

$$\begin{aligned}
\frac{T_1}{\sin150°} = \frac{T_2}{\sin120°} &= \frac{100}{\sin90°} &&\sin90° = 1 \\
&= 100 &&\text{multiply by the sine for each wire} \\
T_1 &= 100\sin150° = \mathbf{50 \text{ N}} \\
T_2 &= 100\sin120° = \mathbf{86.6 \text{ N}}
\end{aligned}$$

The steeper wire carries more.

![The lamp on two wires at 30 and 60 degrees, with the angles 90, 150 and 120 degrees between the forces.](images/lam-ex1.svg)

## Worked example 2: angles that are not neat
<!-- bite: 9dc232a9-8783-4afc-9d26-14bf51f956e6 -->

A 200 N sign hangs from two chains. Chain 1 rises to the left at 45° to the level, and chain 2 to the right at 30°. Find both tensions. The unknowns $T_1 = ?$ and $T_2 = ?$

The angles are $180 - 45 - 30 = 105°$ opposite to the weight, $90 + 30 = 120°$ opposite to $T_1$, and $90 + 45 = 135°$ opposite to $T_2$.

$$\begin{aligned}
\frac{T_1}{\sin120°} = \frac{T_2}{\sin135°} &= \frac{200}{\sin105°} &&\text{divide on the right} \\
&= 207.06 &&\text{multiply by the sine for each chain} \\
T_1 &= 207.06 \times 0.8660 = \mathbf{179 \text{ N}} \\
T_2 &= 207.06 \times 0.7071 = \mathbf{146 \text{ N}}
\end{aligned}$$

**Check:** up = $179.3\sin45° + 146.4\sin30° = 126.8 + 73.2 = 200$. ✓

![The sign on two chains at 45 and 30 degrees, and its triangle of forces.](images/lam-ex2.svg)

## Worked example 3: a ball against a wall
<!-- bite: 1416bc33-b973-44c3-b6bc-0fb5bb59dc42 -->

A 50 N ball hangs by a string from a smooth wall and rests against it. The string makes 30° with the wall. Find the tension $T$ and the push $N$ of the wall.

The wall is smooth, so $N$ is level. All three forces point at the centre of the ball. The unknowns $T = ?$ and $N = ?$

- $T$ and $N$: $N$ points straight away from the wall. The string goes up, leaning 30° back towards the wall. So the angle is $90° + 30° = 120°$, opposite to $W$.
- $N$ and $W$: $90°$, opposite to $T$.
- $T$ and $W$: $180° - 30° = 150°$, opposite to $N$.

$$\begin{aligned}
\frac{T}{\sin90°} = \frac{N}{\sin150°} &= \frac{50}{\sin120°} &&\text{divide on the right} \\
&= 57.74 &&\text{multiply by the sine for each force} \\
T &= 57.74 \times 1 = \mathbf{57.7 \text{ N}} \\
N &= 57.74 \times 0.5 = \mathbf{28.9 \text{ N}}
\end{aligned}$$

![The ball against the wall: the string at 30 degrees, the push of the wall, and the weight, all through the centre.](images/lam-ex3.svg)

## Three forces must meet
<!-- bite: d3afea10-f22a-478a-9c91-568acdb8042a -->

> **If three forces that are not parallel keep a body in equilibrium, their lines all pass through one point.**

Why? Two of the lines cross somewhere. Take moments about that point: those two forces have none. If the third line missed the point, it would turn the body. So it must go through it too.

This often gives the direction of an unknown force for free.

## Worked example 4: a ladder on a smooth wall
<!-- bite: 03533929-d494-4393-81d3-41336df03a67 -->

A uniform ladder of 240 N leans on a smooth wall. Its foot is 3 m from the wall and its top is 4 m up. Find the push $N$ of the wall and the force $S$ of the ground on the foot. The unknowns $N = ?$ and $S = ?$

$N$ is level, at a height of 4 m. The weight acts at the middle, 1.5 m from the foot. Their lines meet at the point 1.5 m along and 4 m above the foot. So $S$ goes from the foot through that point: it rises 4 for every 1.5 across.

In the triangle of forces, the upright side is 240 N, and the level side is $N$:

$$\begin{aligned}
\frac{N}{240} &= \frac{1.5}{4} &&\text{multiply both sides by 240} \\
N &= \mathbf{90 \text{ N}}
\end{aligned}$$

$$\begin{aligned}
S &= \sqrt{240^2 + 90^2} &&\text{add, and take the root} \\
&= \mathbf{256 \text{ N}}
\end{aligned}$$

![The ladder. The lines of the weight, the push of the wall and the force of the ground meet at one point.](images/lam-ex4.svg)

## What the polygon of forces is
<!-- bite: 708899e7-8536-4eda-9a07-e8c33f8dbf2f -->

With more than three forces, keep going: tip to tail, one after another.

> **The polygon of forces: draw the forces tip to tail, in any order. The line from the start of the first to the tip of the last is their resultant. If the shape closes, the forces at a point are in equilibrium.**

A **polygon** is a closed shape with straight sides. On paper you choose a **scale**, such as 1 cm for 10 N, draw with a ruler and a protractor, and measure the last side.

The order doesn't matter. The shape changes, but the start and the end stay the same.

![The same three forces drawn in two different orders. The two paths differ, but both end at the same point.](images/lam-order.svg)

## Worked example 5: a resultant by drawing
<!-- bite: 09377983-664b-40b2-ac13-e828b8f382cc -->

Three ropes pull on a post: 30 N to the east, 40 N at 60° north of east, and 20 N to the north. Find the resultant. The unknown $R = ?$

**By drawing**, with 1 cm for 10 N: draw 3 cm east, then 4 cm at 60°, then 2 cm north. Join the start to the end. The line measures about 7.4 cm at about 48°.

**By calculation:**

$$\begin{aligned}
R_x &= 30 + 40\cos60° + 0 &&\text{work it out} \\
&= 50 \\
R_y &= 0 + 40\sin60° + 20 &&\text{work it out} \\
&= 54.64 \\
R &= \sqrt{50^2 + 54.64^2} &&\text{add, and take the root} \\
&= \mathbf{74.1 \text{ N}}
\end{aligned}$$

The direction is $\tan^{-1}\frac{54.64}{50} = \mathbf{47.5°}$ north of east. The drawing agrees.

![The polygon: 30 N east, 40 N at 60 degrees, 20 N north, and the closing line of 74.1 N.](images/lam-ex5.svg)

## Worked example 6: the missing force
<!-- bite: ad919afb-c6f4-45ea-a5fe-cb0acaf30152 -->

Four forces act on a pin: 20 N to the east, 15 N to the north, 8 N to the west and 20 N to the south. Which fifth force keeps the pin still?

Draw the four tip to tail. The polygon doesn't close. The missing force is the side that takes you from the end **back to the start**.

$R_x = 20 - 8 = 12$ and $R_y = 15 - 20 = -5$. So the missing force is $(-12, 5)$:

$$\begin{aligned}
F &= \sqrt{12^2 + 5^2} &&\text{add, and take the root} \\
&= \mathbf{13 \text{ N}}
\end{aligned}$$

It points west and north, $\tan^{-1}\frac{5}{12} = \mathbf{22.6°}$ north of west.

![The open polygon of four forces, closed by a fifth side of 13 N that goes back to the start.](images/lam-ex6.svg)

## Common pitfalls
<!-- bite: 2e921d7b-6806-40b3-ba6f-85d09f3b5385 -->

1. **Lami with the wrong number of forces.** It works for exactly three, at one point, in equilibrium.
2. **Taking the angle next to the force.** Use the angle **opposite**: between the other two.
3. **Arrows into and out of the point.** Make all three point away before you read the angles.
4. **Closing the polygon the wrong way.** From start to end is the resultant. From end to start is the force that balances it.

## Check your understanding
<!-- bite: 340da938-b6f9-4379-ab6f-b7358f277e35 -->

1. <!-- q: mcq id="e249b088" -->
   In Lami's theorem, which angle goes under the force $Q$?

   - [ ] The angle between $Q$ and the level
   - [ ] The angle between $P$ and $Q$
   - [x] The angle between $P$ and $R$
   - [ ] The angle between $Q$ and $R$

   <details><summary>Answer</summary>

   Each force goes over the sine of the angle between the **other two**.

   </details>

2. <!-- q: mcq id="f8777271" -->
   Five forces at a point are drawn tip to tail, and the shape closes. What do you know?

   - [x] They are in equilibrium
   - [ ] Their resultant is the longest side
   - [ ] They are all equal
   - [ ] One of them must be zero

   <details><summary>Answer</summary>

   The end is at the start, so the resultant is zero.

   </details>

3. <!-- q: gap id="1ea75a68" answers="360;5" -->
   The three angles round a point add up to ___ degrees. Three equal forces of 5 N at 120° to each other are balanced, so the resultant of any two of them is ___ N.

   <details><summary>Answer</summary>

   Any two must balance the third, so their resultant has the third's size, 5 N.

   </details>

4. <!-- q: open id="ef05b4a8" -->
   A picture hangs from two strings. You shorten the strings, so that they are nearly level. What happens to the tension?

   <details><summary>Answer</summary>

   It gets very big. The angle between the strings gets near 180°, and its sine gets near 0. In $\dfrac{W}{\sin\gamma}$ the bottom is then tiny, so the ratio, and the tensions, are huge. That is why a washing line can never be pulled perfectly straight.

   </details>

## Check your understanding: worked problems
<!-- bite: dc0ffc89-df72-43e3-8b90-896290733523 -->

1. <!-- q: open id="63a06417" -->
   A 40 N bag hangs from two cords, each at 30° to the level. Find the tension in each.

   <details><summary>Answer</summary>

   The angle between the cords is 120°, and each cord makes 120° with the weight. All three angles are equal.

   $$\begin{aligned}
   \frac{T}{\sin120°} &= \frac{40}{\sin120°} &&\text{multiply both sides by } \sin120° \\
   T &= \mathbf{40 \text{ N}}
   \end{aligned}$$

   </details>

2. <!-- q: open id="510955c3" -->
   A 90 N load hangs from two wires. The angles are 110° between the wires, 130° between wire 2 and the weight, and 120° between wire 1 and the weight. Find both tensions.

   <details><summary>Answer</summary>

   130° is opposite to $T_1$ and 120° is opposite to $T_2$.

   $$\begin{aligned}
   \frac{T_1}{\sin130°} = \frac{T_2}{\sin120°} &= \frac{90}{\sin110°} &&\text{divide on the right} \\
   &= 95.78 &&\text{multiply by the sine for each wire} \\
   T_1 &= 95.78 \times 0.7660 = \mathbf{73.4 \text{ N}} \\
   T_2 &= 95.78 \times 0.8660 = \mathbf{82.9 \text{ N}}
   \end{aligned}$$

   </details>

3. <!-- q: open id="504a7507" -->
   Forces of 8 N east, 6 N north and 10 N in the direction $(-4, -3)$ act on a pin. Are they in equilibrium?

   <details><summary>Answer</summary>

   The last force is $10 \times \frac{(-4, -3)}{5} = (-8, -6)$. The sums are $8 + 0 - 8 = 0$ and $0 + 6 - 6 = 0$. The polygon closes, so **yes**.

   </details>

4. <!-- q: open id="cfec5f34" -->
   Find the resultant of 10 N east, 10 N at 60° north of east, and 10 N at 120° (60° north of west).

   <details><summary>Answer</summary>

   $R_x = 10 + 5 - 5 = 10$. $R_y = 0 + 8.660 + 8.660 = 17.32$.

   $$\begin{aligned}
   R &= \sqrt{10^2 + 17.32^2} &&\text{add, and take the root} \\
   &= \mathbf{20 \text{ N}}
   \end{aligned}$$

   It points $\tan^{-1}1.732 = \mathbf{60°}$ north of east.

   </details>

## Flashcards
<!-- bite: 495e8c4c-7b6b-4b7c-8004-3f2995c71219 -->

1. <!-- card: id="e3315279" --> State Lami's theorem.

   <details><summary>Answer</summary>

   For three forces in equilibrium at a point, $\dfrac{P}{\sin\alpha} = \dfrac{Q}{\sin\beta} = \dfrac{R}{\sin\gamma}$, with each angle between the other two forces.

   </details>

2. <!-- card: id="714f3495" --> What is the triangle of forces?

   <details><summary>Answer</summary>

   Three balanced forces, drawn tip to tail, make a closed triangle.

   </details>

3. <!-- card: id="038aec60" --> What is the resultant in a polygon of forces?

   <details><summary>Answer</summary>

   The line from the start of the first arrow to the tip of the last.

   </details>

4. <!-- card: id="c927fb6f" --> What does a closed polygon of forces mean?

   <details><summary>Answer</summary>

   The forces at that point are in equilibrium.

   </details>

5. <!-- card: id="13f625aa" --> Three non-parallel forces keep a body at rest. What is true of their lines?

   <details><summary>Answer</summary>

   They all pass through one point.

   </details>

## Before moving on
<!-- bite: 6ecc8f8a-d6f8-4d4d-8885-882fb6a7efae -->

You are done when you can, with the lesson closed:

- [ ] Find the tensions of two wires at 30° and 60° with one line of working.
- [ ] Say why the angle under $P$ is the one between $Q$ and $R$.
- [ ] Draw a polygon for four forces and read the missing one.

So far the bodies were mostly points. A shelf, a crane or a gate has a size, and its supports push at different places. **Next:** [[statics/04-equilibrium-of-rigid-bodies|Equilibrium of Rigid Bodies]].

## Related
<!-- bite: 398bd683-0732-4f10-a8d5-91c466e7204e -->

- [[statics/02-equilibrium-of-coplanar-forces|Equilibrium of Coplanar Forces]]: the conditions that all of this rests on
- [[mathematics/03-geometry-trigonometry/04-trigonometry/03-sine-and-cosine-rules|Sine and Cosine Rules]]: the rule behind Lami's theorem

## About this lesson
<!-- bite: 3f5444bb-4216-4338-89a8-36ee8390f439 -->

**Level:** Foundation. **Covers:** the triangle of forces, Lami's theorem and why it holds, the three-force rule, and the polygon of forces for resultants, tests of balance and missing forces. Every answer is checked, and every picture drawn, by `scripts/diagrams/statics_132.py`.
