---
id: 6fab62ce-d0cd-486f-9e04-b656cfb56c81
---

# Equilibrium of Coplanar Forces

**Forces in one plane balance when they don't push the body in any direction and don't turn it either way.**

## Before you start
<!-- bite: 302fe27f-edc6-44e9-803b-ecb32d692e94 -->

- You can split a vector into two parts, and find its length: [[mathematics/04-linear-algebra/02-vectors/01-vectors-1|Vectors 1]].
- You can use $\sin$, $\cos$ and $\tan$ in a right triangle: [[mathematics/03-geometry-trigonometry/04-trigonometry/01-ratios-and-right-triangles|Trigonometric Ratios]].
- You can solve two simple equations.

**What you will be able to do after this lesson:**

1. Add several forces into one resultant.
2. Find the force that balances the others.
3. Find the moment of a force about a point.
4. Use the three conditions to find tensions and the forces at supports.
5. Say when a plank will tip.

## What a force is
<!-- bite: 5c202a7c-25b2-42f8-8284-412af35c8ffd -->

> **A force is a push or a pull. It has a size, a direction, and a point where it acts. It is measured in newtons (N).**

The **weight** of a body is the pull of the Earth on it: $mg$, straight down, with $g = 10$ m/s² here. So a 6 kg bag weighs 60 N, about as much as 60 small oranges.

## Forces on one flat sheet
<!-- bite: eabc311e-4d06-413b-82e1-5384c25c6130 -->

> **Coplanar forces are forces that all lie in one plane.**

A **plane** is a flat sheet, such as this page. If you can draw all the forces on one page, they are coplanar. If they also all pass through one point, they are called **concurrent**.

![Three forces drawn on one flat sheet, all pulling on one ring.](images/eql-ring.svg)

## What equilibrium is
<!-- bite: fda21e25-d354-4852-935a-8c32bc0528e1 -->

> **A body is in equilibrium when it has no acceleration: it stays at rest, or keeps moving at a steady speed in a straight line, without starting to turn.**

"Equilibrium" means "equal balance". The forces are still there. A book on a table is pulled down by its weight and pushed up by the table, and the two cancel.

Two things can go wrong: the forces can **push** the body along, or they can **turn** it. So we need two kinds of conditions. We begin with pushing.

## Splitting a force
<!-- bite: 2224f681-cdaf-4de4-9f48-16a67bd2524d -->

A force $F$ at an angle $\theta$ to the $x$ direction does two jobs at once. Its **components** are:

$$F_x = F\cos\theta \qquad F_y = F\sin\theta$$

The part **next to** the angle takes the cosine. If the angle is measured from the vertical, the vertical part takes the cosine.

![A 50 N force split into 40 N along and 30 N up.](images/eql-split.svg)

## The resultant of several forces
<!-- bite: d603a66c-65c9-485e-99f2-e6601721e0a7 -->

> **The resultant of a set of forces is the single force that does the same pushing as all of them together.**

To find it: split every force, add all the $x$ parts, and add all the $y$ parts.

$$R_x = \sum F_x \qquad R_y = \sum F_y \qquad R = \sqrt{R_x^2 + R_y^2} \qquad \tan\theta = \frac{R_y}{R_x}$$

$\sum$ is the Greek letter sigma, and it means "add them all up". The force that would **balance** the set has the same size as $R$ and the opposite direction. It is called the **equilibrant**.

## Worked example 1: three pulls, one resultant
<!-- bite: aea6d656-05fd-447b-869a-67dfcb188554 -->

Three ropes pull on a ring: 50 N along $(3, 4)$, 26 N along $(-5, 12)$, and 43 N straight down. Find the resultant. The unknown $R = ?$

The first direction has length 5 and the second has length 13, so the forces are $10(3, 4) = (30, 40)$ and $2(-5, 12) = (-10, 24)$.

$$\begin{aligned}
R_x &= \sum F_x &&\text{put the } x \text{ parts in} \\
&= 30 - 10 + 0 &&\text{add} \\
&= 20
\end{aligned}$$

$$\begin{aligned}
R_y &= \sum F_y &&\text{put the } y \text{ parts in} \\
&= 40 + 24 - 43 &&\text{add} \\
&= 21
\end{aligned}$$

$$\begin{aligned}
R &= \sqrt{R_x^2 + R_y^2} &&\text{put the values in} \\
&= \sqrt{400 + 441} &&\text{add, and take the root} \\
&= \mathbf{29 \text{ N}}
\end{aligned}$$

Its direction is $\tan^{-1}\frac{21}{20} = \mathbf{46.4°}$ above the $x$ direction.

![The three pulls on the ring, and the single resultant of 29 N.](images/eql-ex1.svg)

## The moment of a force
<!-- bite: 417c002b-15ca-4703-92aa-ab278b2ad448 -->

Push a door near its hinge: it hardly moves. Push at the handle: it swings. The turning effect depends on the force **and** on how far away it acts.

> **The moment of a force about a point is the force multiplied by the perpendicular distance from the point to the line of the force: $M = Fd$.**

**Perpendicular distance** is the shortest distance, at right angles to the line of the force. A moment is measured in newton metres (N m), and it turns the body clockwise or anticlockwise. A force whose line goes through the point has no moment about it, because $d = 0$.

![A spanner turned by a force F, at a perpendicular distance d from the nut.](images/eql-moment.svg)

## The conditions for equilibrium
<!-- bite: d957c2c5-3eea-4c97-a043-b4d7558444b8 -->

> **Coplanar forces are in equilibrium when the parts in two directions add up to zero and the moments about any one point add up to zero: $\sum F_x = 0$, $\sum F_y = 0$ and $\sum M = 0$.**

In plain words: as much right as left, as much up as down, and as much clockwise as anticlockwise.

- **Three equations** can find three unknowns.
- If all the forces pass through one point, the moments are already zero, so the first two equations are enough.
- You may take moments about **any** point. Choose one that an unknown force passes through, and that force drops out.

## The method on one page
<!-- bite: b3d3fc67-7288-402b-9903-8cea61ce5837 -->

1. **Draw** the body alone, with every force on it: the weight, and one force from everything that touches it. This drawing is a **free-body diagram**.
2. **Split** the slanted forces.
3. **Balance:** left = right, and up = down.
4. **Take moments** about a point where an unknown acts: clockwise = anticlockwise.
5. **Solve**, then check with an equation that you haven't used.

A smooth surface pushes only at right angles to itself. A string only pulls, along its own line.

## Worked example 2: a lamp and two strings
<!-- bite: 793d2766-7c84-46c4-9aed-b82ac9de6f16 -->

A 60 N lamp hangs from a cord. A level string pulls the cord aside until it makes 30° with the vertical. Find the tension $T$ in the cord and the pull $P$ of the string.

Three forces meet at the lamp, so two equations are enough. The unknowns $T = ?$ and $P = ?$

**Up = down:**

$$\begin{aligned}
T\cos30° &= W &&\text{put 60 in} \\
0.8660\,T &= 60 &&\text{divide both sides by 0.8660} \\
T &= \mathbf{69.3 \text{ N}}
\end{aligned}$$

**Right = left:**

$$\begin{aligned}
P &= T\sin30° &&\text{put the value of } T \text{ in} \\
&= 69.28 \times 0.5 &&\text{multiply} \\
&= \mathbf{34.6 \text{ N}}
\end{aligned}$$

The cord carries more than the weight, because it also has to balance the string.

![The lamp with its three forces: 60 N down, P level, and T along the cord at 30 degrees to the vertical.](images/eql-ex2.svg)

## Worked example 3: a crate on a smooth ramp
<!-- bite: 867ffb9c-ba4f-4712-afcf-6dc50c8f8419 -->

A 10 kg crate is held still on a smooth ramp by a rope along the ramp. $\sin\theta = 0.6$ and $\cos\theta = 0.8$. Find the tension $T$ and the push $N$ of the ramp.

The weight is 100 N. Here it is easier to split along the ramp and at right angles to it. Then only the weight has to be split. The unknowns $T = ?$ and $N = ?$

- Along the ramp: $T = W\sin\theta = 100 \times 0.6 = \mathbf{60 \text{ N}}$.
- At right angles: $N = W\cos\theta = 100 \times 0.8 = \mathbf{80 \text{ N}}$.

**Check:** $\sqrt{60^2 + 80^2} = 100$. ✓ The two parts rebuild the weight.

![The crate on the ramp, with T up the ramp, N at right angles, and the weight of 100 N split into 60 N and 80 N.](images/eql-ex3.svg)

## Worked example 4: a seesaw
<!-- bite: c80b88c9-0868-414b-bd4a-110a10855d7e -->

A child of 300 N sits 2 m from the middle of a seesaw. Where must an adult of 600 N sit to balance it? What is the push of the pivot? The unknown $d = ?$

Take moments about the pivot. Its own push has no moment there.

$$\begin{aligned}
\text{one way} &= \text{the other way} &&\text{put force × distance for each person in} \\
600d &= 300 \times 2 &&\text{multiply, then divide both sides by 600} \\
d &= \mathbf{1 \text{ m}} \text{ from the middle}
\end{aligned}$$

Up = down: the pivot pushes with $300 + 600 = \mathbf{900 \text{ N}}$ (the plank's own weight not counted).

![A seesaw with 300 N at 2 m on the left and 600 N at 1 m on the right.](images/eql-ex4.svg)

## Worked example 5: who carries more?
<!-- bite: 57f836b9-859e-405d-8196-a07f7bdeba52 -->

A plank 6 m long rests on two supports, $A$ and $B$, at its ends. It weighs 200 N, and the weight acts at its middle. A man of 600 N stands 2 m from $A$. Find the push of each support. The unknowns $R_B = ?$ and $R_A = ?$

**Moments about $A$**, so that $R_A$ drops out:

$$\begin{aligned}
6R_B &= 600 \times 2 + 200 \times 3 &&\text{multiply, and add} \\
6R_B &= 1800 &&\text{divide both sides by 6} \\
R_B &= \mathbf{300 \text{ N}}
\end{aligned}$$

**Up = down:**

$$\begin{aligned}
R_A + R_B &= 600 + 200 &&\text{put 300 in, and take it from both sides} \\
R_A &= \mathbf{500 \text{ N}}
\end{aligned}$$

$A$ carries more, because the man is nearer to it.

![The plank with 600 N at 2 m, 200 N at 3 m, and the two supports pushing up 500 N and 300 N.](images/eql-ex5.svg)

## Worked example 6: when does it tip?
<!-- bite: e1986a82-b1d7-4338-b6ca-44357336b47c -->

The same plank, 6 m long and 200 N, now rests on supports at $A$ (the left end) and at $C$, 4 m from $A$. So 2 m of it sticks out past $C$. A boy of 400 N walks out past $C$. How far can he go? The unknown $d = ?$

When the plank is just about to tip, it turns about $C$ and lifts off $A$, so $R_A = 0$. The plank's weight acts $4 - 3 = 1$ m to the left of $C$. **Moments about $C$:**

$$\begin{aligned}
400d &= 200 \times 1 &&\text{divide both sides by 400} \\
d &= \mathbf{0.5 \text{ m}}
\end{aligned}$$

So he may go only 0.5 m past $C$. One more step and he goes down.

![The plank with 200 N acting 1 m left of the support C, and the boy 0.5 m to the right of it.](images/eql-ex6.svg)

## Common pitfalls
<!-- bite: 9b83d061-0682-4349-84e8-50aeda12825e -->

1. **Forgetting the moments.** Two equal and opposite forces on different lines cancel as pushes, but they still **turn** the body. Such a pair is called a **couple**.
2. **Using the slanted distance.** The distance in a moment is at right angles to the force.
3. **Leaving out the plank's own weight.** For an even plank it acts at the middle.
4. **Swapping sine and cosine.** The part next to the angle takes the cosine.

## Check your understanding
<!-- bite: bf7bddd4-4e2e-4685-a04b-0364ac22da04 -->

1. <!-- q: mcq id="686cc02c" -->
   A book lies still on a table. Which statement is right?

   - [ ] No forces act on it
   - [x] The forces on it add up to zero
   - [ ] Only its weight acts on it
   - [ ] The push of the table is bigger than its weight

   <details><summary>Answer</summary>

   Its weight pulls down and the table pushes up with the same size. They cancel, so there is no acceleration.

   </details>

2. <!-- q: mcq id="9df66d85" -->
   A door handle is far from the hinge. Why?

   - [ ] To make the door lighter
   - [ ] So that the force is bigger
   - [x] So that a small force has a big moment
   - [ ] So that the hinge pushes back less

   <details><summary>Answer</summary>

   $M = Fd$. A big $d$ gives a big moment with a small $F$.

   </details>

3. <!-- q: gap id="6de08728" answers="12;clockwise" -->
   A force of 4 N acts 3 m from a point, at right angles to the line to it. Its moment is ___ N m. If the moments balance and the anticlockwise ones add up to 12 N m, then the ___ ones do too.

   <details><summary>Answer</summary>

   $4 \times 3 = 12$ N m.

   </details>

4. <!-- q: open id="f62fc244" -->
   Two people push a car door with 100 N each, in opposite directions, one at the handle and the other near the hinge. Is the door in equilibrium?

   <details><summary>Answer</summary>

   No. The forces add up to zero, but the moments don't: 100 N at the handle has a bigger moment than 100 N near the hinge. The door turns.

   </details>

## Check your understanding: worked problems
<!-- bite: 4fa05096-3132-4c70-a0b5-931b65130d05 -->

1. <!-- q: open id="53dc2a19" -->
   Find the resultant of 12 N to the east, 9 N to the north and 4 N to the south.

   <details><summary>Answer</summary>

   $R_x = 12$ and $R_y = 9 - 4 = 5$.

   $$\begin{aligned}
   R &= \sqrt{R_x^2 + R_y^2} &&\text{put the values in} \\
   &= \sqrt{144 + 25} &&\text{add, and take the root} \\
   &= \mathbf{13 \text{ N}}
   \end{aligned}$$

   It points $\tan^{-1}\frac{5}{12} = \mathbf{22.6°}$ north of east.

   </details>

2. <!-- q: open id="d14e94b1" -->
   Forces of 8 N to the right and 15 N up act on a ring. Find the third force that keeps it still.

   <details><summary>Answer</summary>

   It must have parts of 8 N to the left and 15 N down. Its size is $\sqrt{64 + 225} = \mathbf{17 \text{ N}}$, pointing left and down, at $\tan^{-1}\frac{15}{8} = \mathbf{61.9°}$ below the level.

   </details>

3. <!-- q: exact id="9f8f935b" answer="1.5" accept="1.5 m|1.5m" -->
   A 400 N girl sits 1.8 m from the pivot of a seesaw. How far from the pivot, in metres, must a 480 N boy sit to balance her?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   480d &= 400 \times 1.8 &&\text{multiply, then divide both sides by 480} \\
   d &= \mathbf{1.5 \text{ m}}
   \end{aligned}$$

   </details>

4. <!-- q: open id="14f67228" -->
   A uniform beam 8 m long weighs 300 N and rests on supports at its ends, $A$ and $B$. A load of 500 N hangs 2 m from $B$. Find both support forces.

   <details><summary>Answer</summary>

   Moments about $A$. The load is 6 m from $A$ and the weight is 4 m from it.

   $$\begin{aligned}
   8R_B &= 500 \times 6 + 300 \times 4 &&\text{multiply, and add} \\
   8R_B &= 4200 &&\text{divide both sides by 8} \\
   R_B &= \mathbf{525 \text{ N}}
   \end{aligned}$$

   $R_A = 800 - 525 = \mathbf{275 \text{ N}}$.

   </details>

5. <!-- q: open id="af1f80b5" -->
   A 20 N picture hangs from a nail by two strings, each at 40° to the vertical. Find the tension in each.

   <details><summary>Answer</summary>

   By symmetry the tensions are equal. Up = down:

   $$\begin{aligned}
   2T\cos40° &= 20 &&\text{divide both sides by } 2\cos40° \\
   T &= \frac{10}{0.7660} &&\text{divide} \\
   &= \mathbf{13.1 \text{ N}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 48ee19a1-def4-492c-b9ba-3946daecc446 -->

1. <!-- card: id="0f1f5f97" --> What are coplanar forces?

   <details><summary>Answer</summary>

   Forces that all lie in one plane.

   </details>

2. <!-- card: id="4a6cf5c6" --> When is a body in equilibrium?

   <details><summary>Answer</summary>

   When it has no acceleration and doesn't start to turn.

   </details>

3. <!-- card: id="83975601" --> State the three conditions for equilibrium of coplanar forces.

   <details><summary>Answer</summary>

   $\sum F_x = 0$, $\sum F_y = 0$ and $\sum M = 0$ about any one point.

   </details>

4. <!-- card: id="8a215793" --> What is the resultant of a set of forces?

   <details><summary>Answer</summary>

   The single force that does the same pushing as all of them together.

   </details>

5. <!-- card: id="e168da83" --> What is the moment of a force?

   <details><summary>Answer</summary>

   Force × perpendicular distance from the point to the line of the force.

   </details>

6. <!-- card: id="f6658fee" --> What is a couple?

   <details><summary>Answer</summary>

   Two equal and opposite forces on different lines. It turns a body without pushing it.

   </details>

## Before moving on
<!-- bite: 4aeafa4f-1fa9-4a04-96da-057ebb117e5f -->

You are done when you can, with the lesson closed:

- [ ] Find a resultant from three slanted forces.
- [ ] Find the two support forces of a loaded plank.
- [ ] Say why you take moments about a support.

Three forces at one point come up again and again: a lamp on two wires, a ball against a wall. For them there is a shortcut that needs only one line. **Next:** [[statics/03-lamis-theorem-and-the-polygon-of-forces|Lami's Theorem and the Polygon of Forces]].

## Related
<!-- bite: 44d8553b-5586-4edf-a93b-d9b7b19bc8c3 -->

- [[mathematics/04-linear-algebra/02-vectors/01-vectors-1|Vectors 1]]: adding vectors and finding their length
- [[rigid-body-dynamics/02-kinetics-of-a-particle/01-kinetics-of-a-particle-1|Kinetics of a Particle 1]]: what happens when the forces don't balance

## About this lesson
<!-- bite: 6aa95971-01e2-4603-a24f-1952ca477bc1 -->

**Level:** Foundation. **Covers:** forces and their components, the resultant of several forces, moments, the conditions for equilibrium of coplanar forces, supports, and tipping. $g$ is taken as 10 m/s². Every answer is checked, and every picture drawn, by `scripts/diagrams/statics_132.py`.
