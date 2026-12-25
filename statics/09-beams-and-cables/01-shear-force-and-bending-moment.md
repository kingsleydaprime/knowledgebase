---
id: 2658a4bb-da2a-4975-ac2e-ab2c9007a232
---

# Shear Force and Bending Moment

**Every cut you imagine through a loaded beam shows two hidden jobs: stopping one side from sliding past the other, and stopping the beam from folding.**

## Before you start
<!-- bite: 540d532b-035b-487e-a586-9f632c140204 -->

- You can find the support forces of a beam: [[statics/04-equilibrium-of-rigid-bodies|Equilibrium of Rigid Bodies]].
- You can replace a spread load by one force: [[statics/05-distributed-forces|Distributed Forces]].

**What you will be able to do after this lesson:**

1. Find the shear force and the bending moment anywhere in a beam.
2. Draw both diagrams.
3. Find where the bending moment is greatest, which is where the beam is likely to break.

## Look inside the beam
<!-- bite: 7272c78b-1a11-4719-922c-7b71912cf8b0 -->

Snap a biscuit with two hands. It breaks somewhere in the middle, not at your fingers. So the forces **inside** the biscuit are not the same everywhere. For a beam, we want to know them at every point.

Here is the trick: imagine that you cut the beam at one place, and keep the left piece. It must still be in equilibrium, so the cut face must be giving it exactly what it lost.

![A beam on two supports, cut in the middle, and the left piece with a force V and a moment M on the cut face.](../images/bmc-cut.svg)

## What shear force and bending moment are
<!-- bite: 7573f52c-4925-4c7d-b7ce-395397d141b9 -->

> **The shear force $V$ at a section of a beam is the sum of all the forces at right angles to the beam on one side of the section.**

> **The bending moment $M$ at a section is the sum of the moments, about that section, of all the forces on one side of it.**

Don't run away yet! A **section** is only the place where you cut. "On one side" means that you look at the left piece alone and forget the rest.

- **Shear** tries to slide the two faces past each other, the way scissors cut. ("Shears" are big scissors.) It is in newtons.
- **Bending** tries to fold the beam at the cut. It is in newton metres.

## Which way is positive?
<!-- bite: a47579c9-3dad-4966-a629-7a8e5802c320 -->

Work from the left end:

- $V$ is **positive** when the forces on the left add up to **up**.
- $M$ is **positive** when the beam bends like a smile. This is called **sagging**: the bottom is stretched.
- $M$ is **negative** when the beam bends like a frown. This is called **hogging**: the top is stretched.

A force up on the left piece gives a plus to $M$. A force down gives a minus.

![A sagging beam with a plus sign and a hogging beam with a minus sign.](../images/bmc-signs.svg)

## How the two are related
<!-- bite: 447c56b6-8354-4a74-8ca3-04e46cf09b3c -->

Walk along the beam from left to right.

1. **A point load** makes $V$ jump by the size of the load. Up is a jump up; down is a jump down.
2. **No load** between two points: $V$ is level, and $M$ is a straight slope.
3. **A uniform load** $w$: $V$ is a straight slope going down, and $M$ is a curve (a parabola).
4. **The slope of $M$ is $V$:** $\dfrac{dM}{dx} = V$. (And $\dfrac{dV}{dx} = -w$.)

Number 4 gives the most useful fact in the lesson. $M$ stops growing exactly where $V$ passes through zero:

> **The bending moment is greatest where the shear force is zero or changes sign.**

## The method on one page
<!-- bite: b096bbad-c7a4-4d0a-8436-f58624693cb9 -->

1. **Find the support forces.**
2. **Write $V$ from left to right**: add forces up, subtract forces down.
3. **Draw $V$.** It must come back to 0 at the right end.
4. **Find where $V = 0$** or changes sign.
5. **Work out $M$ there**, and at each load: force × distance for everything on the left.
6. **Draw $M$.** At a hinge, a roller or a free end, $M = 0$.

**Shortcuts** for a beam of length $L$ on end supports:

- one load $W$ in the middle: $M_{\max} = \dfrac{WL}{4}$
- a uniform load $w$ all along: $M_{\max} = \dfrac{wL^2}{8}$

## Worked example 1: one load
<!-- bite: 15ebf359-c2c6-462c-8478-f580b65b2727 -->

A beam 6 m long rests on supports $A$ and $B$ at its ends. A 600 N load hangs 2 m from $A$. Draw both diagrams.

**Supports**, moments about $A$: $6R_B = 600 \times 2$, so $R_B = 200$ N, and $R_A = 400$ N.

**Shear:** 400 N from $A$ to the load. Then $400 - 600 = \mathbf{-200 \text{ N}}$ from the load to $B$.

**Bending:** $V$ changes sign at the load, so the greatest $M$ is there. The unknown $M = ?$

$$\begin{aligned}
M &= R_A x &&\text{put the values in} \\
&= 400 \times 2 &&\text{multiply} \\
&= \mathbf{800 \text{ N m}}
\end{aligned}$$

![The beam, its shear diagram at 400 N and then −200 N, and its bending diagram, a triangle with its top at 800 N m.](../images/bmc-ex1.svg)

## Worked example 2: a uniform load
<!-- bite: ccc1b138-5d42-411b-8dc0-90e79fc3a7b3 -->

The same beam, 6 m long on end supports, now carries 200 N/m all along. Find the greatest bending moment.

The total is 1200 N, so each support gives 600 N. At a distance $x$ from $A$:

$$\begin{aligned}
V &= R_A - wx &&\text{put the values in} \\
V &= 600 - 200x &&\text{put V = 0} \\
0 &= 600 - 200x &&\text{add 200x to both sides, and divide by 200} \\
x &= \mathbf{3 \text{ m}}
\end{aligned}$$

The load on the left piece is $wx$, and it acts at **its** middle, $\frac{x}{2}$ from the cut. The unknown $M = ?$

$$\begin{aligned}
M &= R_A x - wx \times \frac{x}{2} &&\text{put the values in} \\
&= 600 \times 3 - 200 \times 3 \times 1.5 &&\text{multiply} \\
&= 1800 - 900 &&\text{subtract} \\
&= \mathbf{900 \text{ N m}}
\end{aligned}$$

**Check:** $\dfrac{wL^2}{8} = \dfrac{200 \times 36}{8} = 900$. ✓

![A uniform load, a shear line falling from 600 N to −600 N, and a bending curve with its top at 900 N m.](../images/bmc-ex2.svg)

## Worked example 3: a cantilever
<!-- bite: a227b8a1-0c4f-4fc2-a885-25d313282042 -->

A balcony beam sticks out 2 m from a wall. It carries 100 N/m all along, and 300 N at its free end. Find $V$ and $M$ at the wall.

Start from the free end, so the support forces aren't needed. Everything on that side of the wall counts.

$$\begin{aligned}
V &= wL + W &&\text{put the values in} \\
&= 100 \times 2 + 300 &&\text{multiply, and add} \\
&= \mathbf{500 \text{ N}}
\end{aligned}$$

The uniform load of 200 N acts 1 m from the wall. The beam droops like a frown, so $M$ is negative:

$$\begin{aligned}
M &= -(200 \times 1 + 300 \times 2) &&\text{multiply} \\
&= -(200 + 600) &&\text{add} \\
&= \mathbf{-800 \text{ N m}}
\end{aligned}$$

A cantilever is worst at the wall. The top is stretched there, so that is where the steel goes in a concrete balcony.

![The cantilever, its shear falling from 500 N to 300 N, and its bending rising from −800 N m at the wall to 0 at the end.](../images/bmc-ex3.svg)

## Worked example 4: a uniform load and a point load
<!-- bite: f0bd1d4e-eee9-4aea-a2a6-56affd2283e2 -->

A beam 8 m long rests on supports $A$ and $B$ at its ends. It carries 100 N/m all along, and 400 N at 2 m from $A$. Find the greatest bending moment, and where it is.

**Supports**, moments about $A$:

$$\begin{aligned}
8R_B &= 800 \times 4 + 400 \times 2 &&\text{multiply, and add} \\
8R_B &= 4000 &&\text{divide both sides by 8} \\
R_B &= 500 \text{ N}
\end{aligned}$$

So $R_A = 1200 - 500 = 700$ N.

**Where is $V = 0$?** Just before the 400 N load, $V = 700 - 200 = 500$ N. Just after it, 100 N. So $V$ reaches 0 further on:

$$\begin{aligned}
V &= 700 - 400 - 100x &&\text{put V = 0} \\
0 &= 300 - 100x &&\text{add 100x to both sides, and divide by 100} \\
x &= \mathbf{3 \text{ m}}
\end{aligned}$$

**$M$ there:**

$$\begin{aligned}
M &= 700 \times 3 - 400 \times 1 - 300 \times 1.5 &&\text{multiply} \\
&= 2100 - 400 - 450 &&\text{subtract} \\
&= \mathbf{1250 \text{ N m}}
\end{aligned}$$

The greatest $M$ is **not** under the point load. At 2 m it is only 1200 N m.

![The beam, a sloping shear diagram with a jump of 400 N that reaches zero at 3 m, and a bending curve with its top at 1250 N m.](../images/bmc-ex4.svg)

## Worked example 5: an overhang that bends both ways
<!-- bite: 29b61b2f-08f7-40a0-a2bb-77271f668624 -->

A beam 6 m long rests on supports at $A$ (the left end) and $C$, 4 m from $A$. Loads of 600 N at 2 m and 200 N at the far end hang on it. Draw both diagrams, and find where the beam changes from sagging to hogging.

**Supports**, moments about $A$: $4R_C = 600 \times 2 + 200 \times 6 = 2400$, so $R_C = 600$ N and $R_A = 200$ N.

**Shear:** 200 N, then $200 - 600 = -400$ N, then $-400 + 600 = 200$ N.

**Bending:** at the 600 N load, $M = 200 \times 2 = \mathbf{400 \text{ N m}}$ (sagging). At $C$:

$$\begin{aligned}
M &= 200 \times 4 - 600 \times 2 &&\text{multiply} \\
&= 800 - 1200 &&\text{subtract} \\
&= \mathbf{-400 \text{ N m}} \text{ (hogging)}
\end{aligned}$$

**Where is $M = 0$?** Between the load and $C$:

$$\begin{aligned}
M &= 200x - 600(x - 2) &&\text{put M = 0} \\
0 &= 200x - 600(x - 2) &&\text{open the bracket} \\
0 &= 200x - 600x + 1200 &&\text{collect the x terms} \\
0 &= 1200 - 400x &&\text{add 400x to both sides, and divide by 400} \\
x &= \mathbf{3 \text{ m}}
\end{aligned}$$

This place is called the **point of contraflexure**: the bend changes from a smile to a frown.

![The overhanging beam, its shear diagram, and a bending diagram that crosses zero at 3 m.](../images/bmc-ex5.svg)

## Common pitfalls
<!-- bite: a9d273b5-8c7f-4a72-a75b-6f7115b53059 -->

1. **Using forces from both sides of the cut.** Pick one side and stay on it.
2. **Putting a uniform load at the wrong place.** Only the part on your side of the cut counts, and it acts at the middle of **that part**.
3. **Looking for the greatest $M$ only under the biggest load.** Find where $V$ is zero.
4. **Forgetting the minus sign for hogging.** Concrete is weak where it is stretched, so the sign tells the builder which face needs steel.

## Check your understanding
<!-- bite: acfd9756-fb01-4de5-b0c6-1806c3206801 -->

1. <!-- q: mcq id="86236107" -->
   Where is the bending moment of a loaded beam greatest?

   - [ ] Always at the middle
   - [ ] Where the shear force is greatest
   - [x] Where the shear force is zero or changes sign
   - [ ] At the supports, always

   <details><summary>Answer</summary>

   The slope of $M$ is $V$. When $V$ goes from plus to minus, $M$ stops rising and starts falling.

   </details>

2. <!-- q: mcq id="4a2470fd" -->
   Between two point loads, with no other load, the bending moment diagram is

   - [ ] level
   - [x] a straight slope
   - [ ] a parabola
   - [ ] a jump

   <details><summary>Answer</summary>

   $V$ is constant there, and $V$ is the slope of $M$. A constant slope is a straight line.

   </details>

3. <!-- q: gap id="795c6260" answers="sagging;hogging" -->
   A beam that bends like a smile is ___. One that bends like a frown is ___.

   <details><summary>Answer</summary>

   Sagging is counted as positive, and hogging as negative.

   </details>

4. <!-- q: open id="f5080615" -->
   Why is steel put near the **top** of a concrete balcony, but near the **bottom** of a concrete beam on two supports?

   <details><summary>Answer</summary>

   Concrete is weak when it is stretched, and steel is strong. A balcony hogs, so its top is stretched. A beam on two supports sags, so its bottom is stretched.

   </details>

5. <!-- q: open id="d362e399" -->
   What is the bending moment at the end of a beam that rests on a roller there?

   <details><summary>Answer</summary>

   Zero. There is no force beyond the end, and a roller gives no moment.

   </details>

## Check your understanding: worked problems
<!-- bite: a4fb0dcf-3de2-494a-be9c-a84129498ab1 -->

1. <!-- q: exact id="9b5f3210" answer="1500" accept="1500 N m|1500 Nm|1500N m" -->
   A beam 10 m long on end supports carries a single load of 600 N in the middle. Find the greatest bending moment, in N m.

   <details><summary>Answer</summary>

   Each support gives 300 N.

   $$\begin{aligned}
   M &= R_A x &&\text{put the values in} \\
   &= 300 \times 5 &&\text{multiply} \\
   &= \mathbf{1500 \text{ N m}}
   \end{aligned}$$

   **Check:** $\frac{WL}{4} = \frac{600 \times 10}{4} = 1500$. ✓

   </details>

2. <!-- q: open id="e4849c7e" -->
   A beam 4 m long on end supports carries 500 N/m all along. Find each support force, and the greatest bending moment.

   <details><summary>Answer</summary>

   The total is 2000 N, so each support gives $\mathbf{1000 \text{ N}}$.

   $$\begin{aligned}
   M_{\max} &= \frac{wL^2}{8} &&\text{put the values in} \\
   &= \frac{500 \times 16}{8} &&\text{multiply, and divide} \\
   &= \mathbf{1000 \text{ N m}}
   \end{aligned}$$

   </details>

3. <!-- q: open id="91ee455e" -->
   A beam 5 m long on end supports carries 250 N at 1 m and 500 N at 3 m from the left. Find the shear force in each part, and the greatest bending moment.

   <details><summary>Answer</summary>

   Moments about $A$: $5R_B = 250 \times 1 + 500 \times 3 = 1750$, so $R_B = 350$ N and $R_A = 400$ N.

   Shear: $\mathbf{400}$, then $400 - 250 = \mathbf{150}$, then $150 - 500 = \mathbf{-350 \text{ N}}$. It changes sign at 3 m.

   $$\begin{aligned}
   M &= 400 \times 3 - 250 \times 2 &&\text{multiply} \\
   &= 1200 - 500 &&\text{subtract} \\
   &= \mathbf{700 \text{ N m}}
   \end{aligned}$$

   </details>

4. <!-- q: open id="304e4622" -->
   A cantilever 3 m long carries 150 N/m all along. Find the shear force and the bending moment at the wall.

   <details><summary>Answer</summary>

   $V = 150 \times 3 = \mathbf{450 \text{ N}}$. This acts 1.5 m from the wall:

   $$\begin{aligned}
   M &= -450 \times 1.5 &&\text{multiply} \\
   &= \mathbf{-675 \text{ N m}}
   \end{aligned}$$

   </details>

5. <!-- q: open id="c152079c" -->
   A beam 6 m long on end supports carries 300 N/m on its left half only. Find where $V = 0$, and the greatest bending moment.

   <details><summary>Answer</summary>

   The load is 900 N, acting 1.5 m from $A$. $6R_B = 900 \times 1.5$, so $R_B = 225$ N and $R_A = 675$ N.

   $$\begin{aligned}
   V &= 675 - 300x &&\text{put V = 0, and solve} \\
   x &= \mathbf{2.25 \text{ m}}
   \end{aligned}$$

   The load on the left of this cut is $300 \times 2.25 = 675$ N, acting 1.125 m away:

   $$\begin{aligned}
   M &= 675 \times 2.25 - 675 \times 1.125 &&\text{multiply, and subtract} \\
   &= \mathbf{759 \text{ N m}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: ed039176-d7d3-4584-b0f2-5ce764304c96 -->

1. <!-- card: id="e828812a" --> What is the shear force at a section?

   <details><summary>Answer</summary>

   The sum of the forces at right angles to the beam, on one side of the section.

   </details>

2. <!-- card: id="e10cdad7" --> What is the bending moment at a section?

   <details><summary>Answer</summary>

   The sum of the moments, about the section, of all the forces on one side of it.

   </details>

3. <!-- card: id="02a33194" --> How are $M$ and $V$ related?

   <details><summary>Answer</summary>

   $\frac{dM}{dx} = V$: the shear force is the slope of the bending moment.

   </details>

4. <!-- card: id="99f43ebf" --> Greatest $M$ for a uniform load $w$ on end supports?

   <details><summary>Answer</summary>

   $\frac{wL^2}{8}$, at the middle.

   </details>

5. <!-- card: id="87ec1d59" --> Greatest $M$ for a central load $W$ on end supports?

   <details><summary>Answer</summary>

   $\frac{WL}{4}$, under the load.

   </details>

6. <!-- card: id="528836e9" --> What is a point of contraflexure?

   <details><summary>Answer</summary>

   A place where the bending moment is zero and changes sign, so the bend changes from sagging to hogging.

   </details>

## Before moving on
<!-- bite: 3db14006-0b8b-485b-bd0a-30c4be95fb37 -->

You are done when you can, with the lesson closed:

- [ ] Draw both diagrams for a beam with one load.
- [ ] Find the greatest moment under a uniform load and a point load together.
- [ ] Say why the top of a balcony needs the steel.

A beam carries its load by bending. A rope can't bend back: it can only pull, so it changes its shape instead. **Next:** [[statics/09-beams-and-cables/02-cables|Cables]].

## Related
<!-- bite: 29237e54-8f12-4a34-aba4-eda01d6c4f6a -->

- [[statics/07-moments-of-inertia|Moments of Inertia]]: how the shape of a beam resists the bending

## About this lesson
<!-- bite: 8e8b21fa-b199-469f-a534-43704c504e0b -->

**Level:** Foundation. **Covers:** shear force, bending moment, signs, the relation between load, shear and moment, and the diagrams for point loads, uniform loads, cantilevers and overhangs. Every answer is checked, and every picture drawn, by `scripts/diagrams/statics_113.py`.
