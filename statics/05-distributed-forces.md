---
id: 53ddf44c-09e8-47fe-9255-6ba569bf6283
---

# Distributed Forces

**A distributed force is spread out along a length or over an area, like sand on a plank or water against a wall.**

## Before you start
<!-- bite: 31feaa1a-d0e1-4c67-990f-6c5259e7d60d -->

- You can find the forces at two supports with moments: [[statics/02-equilibrium-of-coplanar-forces|Equilibrium of Coplanar Forces]].
- You can integrate powers of $x$: [[mathematics/06-calculus/03-calculus-2/01-integration-by-parts|Integration]].

**What you will be able to do after this lesson:**

1. Read a load diagram.
2. Replace a spread-out load by one force, at the right place.
3. Find the support forces of a beam under even, triangular and curved loads.
4. Find the push of water on a wall.

## What a distributed force is
<!-- bite: a378dd3e-0cc8-48e6-8916-6108a0d04af3 -->

A lamp pulls on the ceiling at one point. A heap of sand on a plank presses everywhere at once. So does snow on a roof, or the weight of the plank itself.

> **A distributed force is a force spread along a length or over an area. Its intensity $w$ is the force on each unit of length (N/m) or of area (N/m²).**

**Intensity** means how strong it is at that spot. "200 N/m" says that every metre of the beam carries 200 N.

![Left: a load at one point. Right: sand along a plank, drawn as many small arrows.](images/dst-what.svg)

## The load diagram
<!-- bite: 8f930ee3-d01b-4577-ab2e-ffac42bddd0c -->

Draw the beam, and above it a graph of the intensity $w$ at every place. That graph is the **load diagram**.

- Flat top: a **uniform** load, the same everywhere.
- A straight slope from 0: a **triangular** load.
- A sloping top that doesn't start at 0: a **trapezium**.

![Three load diagrams: a rectangle, a triangle and a trapezium.](images/dst-shapes.svg)

## One force instead of many
<!-- bite: b97f33f0-cb41-4f06-abc9-21c32fa4a920 -->

Cut the beam into tiny pieces of length $dx$. Each carries $w\,dx$: a thin strip of the load diagram. Add them all:

> **The resultant of a distributed load is the area under its load diagram, $W = \displaystyle\int w\,dx$. It acts at $\bar x = \dfrac{\int xw\,dx}{\int w\,dx}$, the balance point of that area.**

$\bar x$ is read "x bar". The top of the fraction adds up the moments of all the strips. The one force $W$ must have the same moment, $W\bar x$. That gives the formula.

For the supports, the one force does the same as the whole load. (Inside the beam it doesn't: a plank bends less under spread sand than under one heavy stone.)

## The two shapes you need
<!-- bite: 43ac51ee-201f-4e08-9820-a1b2f1cb5bf1 -->

| Load | Resultant $W$ | Where |
| :--- | :--- | :--- |
| uniform $w$, over a length $L$ | $wL$ | the middle, $\frac L2$ |
| triangle, from 0 to $w$ over $L$ | $\frac12wL$ | $\frac L3$ from the tall end |
| trapezium | split it into a rectangle and a triangle | |

![A uniform load with its resultant at the middle, and a triangular load with its resultant a third of the way from the tall end.](images/dst-two.svg)

## Why a third?
<!-- bite: c20d521d-2743-4c86-9d13-18046ab454cf -->

For the triangle, measure $x$ from the end where the load is 0. Then the load at $x$ is $\dfrac{wx}{L}$.

$$\begin{aligned}
\bar x &= \frac{\int_0^L x \times \frac{wx}{L}\,dx}{\int_0^L \frac{wx}{L}\,dx} &&\text{the } \frac wL \text{ cancels. Integrate} \\
&= \frac{\frac13L^3}{\frac12L^2} &&\text{divide} \\
&= \tfrac23L
\end{aligned}$$

That is $\frac23$ of the way from the thin end, so $\frac13$ from the tall end. It makes sense: most of the load is on the tall side.

## Worked example 1: an even load
<!-- bite: 02da15fb-710a-409f-9601-0af9325b6699 -->

A beam 6 m long rests on supports $A$ and $B$ at its ends. It carries 200 N/m all along. Find the resultant and the support forces.

$$\begin{aligned}
W &= wL &&\text{put the values in} \\
&= 200 \times 6 &&\text{multiply} \\
&= \mathbf{1200 \text{ N}}
\end{aligned}$$

It acts at the middle, 3 m from $A$. By symmetry, each support carries half: $R_A = R_B = \mathbf{600 \text{ N}}$.

![The even load on a 6 m beam, its resultant of 1200 N at 3 m, and 600 N at each support.](images/dst-ex1.svg)

## Worked example 2: only half is loaded
<!-- bite: 5b3f44d2-8db2-414b-8ab5-26d80088bc25 -->

A beam 8 m long has supports $A$ and $B$ at its ends. Blocks press on the first 4 m, from $A$, with 300 N/m. Find the support forces. The unknown $R_B = ?$

The resultant is $300 \times 4 = 1200$ N, at the middle **of the blocks**: 2 m from $A$.

**Moments about $A$:**

$$\begin{aligned}
8R_B &= 1200 \times 2 &&\text{multiply, then divide both sides by 8} \\
R_B &= \mathbf{300 \text{ N}}
\end{aligned}$$

And $R_A = 1200 - 300 = \mathbf{900 \text{ N}}$.

![Blocks on the first 4 m of an 8 m beam, with the resultant 2 m from A.](images/dst-ex2.svg)

## Worked example 3: a triangle
<!-- bite: f0f0c206-8ec5-410b-892b-1a6cd9e52d1a -->

The load on a 6 m beam grows evenly from 0 at $A$ to 400 N/m at $B$. Find the support forces. The unknown $R_B = ?$

The resultant is $\frac12wL = \frac12 \times 400 \times 6 = \mathbf{1200 \text{ N}}$. It acts $\frac63 = 2$ m from $B$, so 4 m from $A$.

$$\begin{aligned}
6R_B &= 1200 \times 4 &&\text{multiply, then divide both sides by 6} \\
R_B &= \mathbf{800 \text{ N}}
\end{aligned}$$

And $R_A = 1200 - 800 = \mathbf{400 \text{ N}}$. The tall end carries twice as much.

![A triangular load on a 6 m beam, with its resultant 4 m from A.](images/dst-ex3.svg)

## Worked example 4: a trapezium
<!-- bite: 897bf69f-796a-4cae-8568-1e1e2daeba67 -->

The load on a 6 m beam grows evenly from 100 N/m at $A$ to 400 N/m at $B$. Find the resultant, its place, and the support forces.

Split it:

- a rectangle, 100 N/m over 6 m: 600 N, at 3 m from $A$
- a triangle, from 0 to 300 N/m: $\frac12 \times 300 \times 6 = 900$ N, at 4 m from $A$

The resultant is $600 + 900 = \mathbf{1500 \text{ N}}$. The unknown $\bar x = ?$

$$\begin{aligned}
W\bar x &= \sum(\text{part} \times \text{its place}) &&\text{put the values in} \\
1500\bar x &= 600 \times 3 + 900 \times 4 &&\text{multiply, and add} \\
1500\bar x &= 5400 &&\text{divide both sides by 1500} \\
\bar x &= \mathbf{3.6 \text{ m}}
\end{aligned}$$

Moments about $A$: $6R_B = 5400$, so $R_B = \mathbf{900 \text{ N}}$ and $R_A = \mathbf{600 \text{ N}}$.

![The trapezium cut into a rectangle of 600 N and a triangle of 900 N, with the resultant at 3.6 m.](images/dst-ex4.svg)

## Worked example 5: a curved load
<!-- bite: f78a6be2-758a-4e51-b075-de2f0a08d58e -->

Along a 4 m beam the load is $w = 30x^2$ N/m, with $x$ measured from $A$. Find the resultant and where it acts. The unknowns $W = ?$ and $\bar x = ?$

$$\begin{aligned}
W &= \int_0^4 w\,dx &&\text{put } w \text{ in, and integrate} \\
&= \left[10x^3\right]_0^4 &&\text{put the limits in} \\
&= \mathbf{640 \text{ N}}
\end{aligned}$$

$$\begin{aligned}
\bar x &= \frac{\int_0^4 xw\,dx}{W} &&\text{put the values in, and integrate the top} \\
&= \frac{\left[7.5x^4\right]_0^4}{640} &&\text{put the limits in} \\
&= \frac{1920}{640} &&\text{divide} \\
&= \mathbf{3 \text{ m}} \text{ from } A
\end{aligned}$$

![The load w = 30x² over 4 m, with its resultant of 640 N at 3 m.](images/dst-ex5.svg)

## Worked example 6: everything together
<!-- bite: 679e3f22-cc08-4fa3-82f3-36c2b94ec874 -->

A beam 10 m long rests on supports $A$ and $B$ at its ends. Its own weight is 50 N/m. A man of 700 N stands 3 m from $A$, and sand presses with 200 N/m on the last 5 m, up to $B$. Find the support forces. The unknown $R_B = ?$

- The beam: $50 \times 10 = 500$ N, at 5 m from $A$.
- The man: 700 N, at 3 m.
- The sand: $200 \times 5 = 1000$ N, at the middle of its 5 m: 7.5 m.

$$\begin{aligned}
10R_B &= 500 \times 5 + 700 \times 3 + 1000 \times 7.5 &&\text{multiply, and add} \\
10R_B &= 12\,100 &&\text{divide both sides by 10} \\
R_B &= \mathbf{1210 \text{ N}}
\end{aligned}$$

And $R_A = 2200 - 1210 = \mathbf{990 \text{ N}}$.

![The beam with its own weight, the man at 3 m and sand on the last 5 m.](images/dst-ex6.svg)

## Worked example 7: water against a wall
<!-- bite: 1b5f1511-019b-4fae-a46b-d9fccfabc384 -->

A tank has a flat side wall 3 m wide, and the water is 2 m deep. Find the push of the water on the wall, and where it acts.

At a depth $h$, water presses with $1000 \times 10 \times h = 10\,000h$ newtons on each square metre (its **pressure**). It is 0 at the top and $20\,000$ N/m² at the bottom. On a wall 3 m wide, each metre of depth at the bottom carries $20\,000 \times 3 = 60\,000$ N/m. So the load diagram is a triangle, lying on its side.

$$\begin{aligned}
W &= \tfrac12wL &&\text{put the values in} \\
&= \tfrac12 \times 60\,000 \times 2 &&\text{multiply} \\
&= \mathbf{60\,000 \text{ N}}
\end{aligned}$$

It acts a third of the way up from the bottom, the tall end: $\frac23 = \mathbf{0.667 \text{ m}}$ above the floor. That is the weight of about six small cars, and it is why dams are thickest at the bottom.

![The pressure of the water, 0 at the top and greatest at the bottom, with its resultant 0.667 m above the floor.](images/dst-ex7.svg)

## Common pitfalls
<!-- bite: 095559fa-6639-4a8f-a037-4af20cb5261e -->

1. **Putting the force at the middle of the beam.** It goes at the balance point of the **load**.
2. **Measuring the third from the wrong end.** It is a third from the **tall** end.
3. **Forgetting the half** in $\frac12wL$ for a triangle.
4. **Losing the beam's own weight.** If it is given in N/m, it is one more uniform load.

## Check your understanding
<!-- bite: 4b28882f-416f-4d11-abd7-efa7127b4785 -->

1. <!-- q: mcq id="891e2fd2" -->
   A load of 80 N/m covers 5 m of a beam. What is its resultant?

   - [ ] 16 N
   - [ ] 80 N
   - [ ] 85 N
   - [x] 400 N

   <details><summary>Answer</summary>

   $W = wL = 80 \times 5 = 400$ N, the area of the rectangle.

   </details>

2. <!-- q: mcq id="c541c63b" -->
   A triangular load is 0 at the left end of a 9 m beam and greatest at the right end. How far from the left end is its resultant?

   - [ ] 3 m
   - [ ] 4.5 m
   - [x] 6 m
   - [ ] 9 m

   <details><summary>Answer</summary>

   It is $\frac93 = 3$ m from the tall end, so 6 m from the left.

   </details>

3. <!-- q: gap id="f07bb64b" answers="area;moments|moment" -->
   The size of the resultant is the ___ under the load diagram. We find its place by comparing ___.

   <details><summary>Answer</summary>

   $W = \int w\,dx$, and $W\bar x = \int xw\,dx$, which is a sum of moments.

   </details>

4. <!-- q: open id="f5b59b14" -->
   Why does a snowshoe stop you from sinking into the snow, though your weight is the same?

   <details><summary>Answer</summary>

   Your weight is spread over a bigger area, so the intensity (N/m²) at each spot is smaller. The resultant is the same, but the snow breaks only where the intensity is too big.

   </details>

## Check your understanding: worked problems
<!-- bite: 40534be4-cb21-4ec4-a706-a5f7e79abe87 -->

1. <!-- q: open id="10a7e1d7" -->
   A 5 m beam on supports at its ends carries 120 N/m all along. Find the resultant and each support force.

   <details><summary>Answer</summary>

   $W = 120 \times 5 = \mathbf{600 \text{ N}}$ at the middle, so each support carries $\mathbf{300 \text{ N}}$.

   </details>

2. <!-- q: open id="e2df0d7f" -->
   A 12 m beam has supports $A$ and $B$ at its ends. A uniform load of 250 N/m covers the last 4 m, up to $B$. Find $R_A$ and $R_B$.

   <details><summary>Answer</summary>

   $W = 250 \times 4 = 1000$ N, at 10 m from $A$.

   $$\begin{aligned}
   12R_B &= 1000 \times 10 &&\text{multiply, then divide both sides by 12} \\
   R_B &= \mathbf{833 \text{ N}}
   \end{aligned}$$

   $R_A = 1000 - 833 = \mathbf{167 \text{ N}}$.

   </details>

3. <!-- q: open id="373ecd9a" -->
   The load on a 9 m beam falls evenly from 600 N/m at $A$ to 0 at $B$. Find both support forces.

   <details><summary>Answer</summary>

   $W = \frac12 \times 600 \times 9 = 2700$ N, at $\frac93 = 3$ m from $A$, the tall end.

   $$\begin{aligned}
   9R_B &= 2700 \times 3 &&\text{multiply, then divide both sides by 9} \\
   R_B &= \mathbf{900 \text{ N}}
   \end{aligned}$$

   $R_A = \mathbf{1800 \text{ N}}$.

   </details>

4. <!-- q: open id="85937035" -->
   Over a 3 m beam the load is $w = 40x$ N/m, with $x$ from $A$. Use integration to find $W$ and $\bar x$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   W &= \int_0^3 40x\,dx &&\text{integrate} \\
   &= \left[20x^2\right]_0^3 &&\text{put the limits in} \\
   &= \mathbf{180 \text{ N}}
   \end{aligned}$$

   $$\begin{aligned}
   \bar x &= \frac{\int_0^3 40x^2\,dx}{180} &&\text{integrate the top} \\
   &= \frac{360}{180} &&\text{divide} \\
   &= \mathbf{2 \text{ m}}
   \end{aligned}$$

   It is a triangle, so $\frac23 \times 3 = 2$ m checks. ✓

   </details>

## Flashcards
<!-- bite: 8391a269-8160-4c49-ad15-a156576199b8 -->

1. <!-- card: id="20b4baff" --> What is a distributed force?

   <details><summary>Answer</summary>

   A force spread along a length or over an area, with an intensity in N/m or N/m².

   </details>

2. <!-- card: id="f12e240e" --> What is the size of the resultant of a distributed load?

   <details><summary>Answer</summary>

   The area under the load diagram.

   </details>

3. <!-- card: id="bc03606b" --> Where does the resultant act?

   <details><summary>Answer</summary>

   At the balance point (centroid) of the load diagram: $\bar x = \dfrac{\int xw\,dx}{\int w\,dx}$.

   </details>

4. <!-- card: id="0fb67013" --> Where does the resultant of a triangular load act?

   <details><summary>Answer</summary>

   A third of the length from the tall end.

   </details>

5. <!-- card: id="5e1d5556" --> How do you handle a trapezium load?

   <details><summary>Answer</summary>

   Split it into a rectangle and a triangle.

   </details>

## Before moving on
<!-- bite: 5d76840e-f9c0-46a3-9092-e2845a7b01c9 -->

You are done when you can, with the lesson closed:

- [ ] Replace a triangular load by one force, at the right place.
- [ ] Find the supports of a beam with its own weight, a person and some sand.
- [ ] Say why a dam is thickest at the bottom.

The balance point of a load diagram was a rectangle's middle or a triangle's third. What about a more awkward shape: an L, a plate with a hole, a half circle? **Next:** [[statics/06-centroids-and-centres-of-gravity|Centroids and Centres of Gravity]].

## Related
<!-- bite: c8d0fd84-de8f-4418-8f34-4c554a94c874 -->

- [[statics/02-equilibrium-of-coplanar-forces|Equilibrium of Coplanar Forces]]: moments and supports
- [[statics/07-moments-of-inertia|Moments of Inertia]]: how spread-out an area is about a line

## About this lesson
<!-- bite: cd6b4b12-9df8-4633-bfd4-1835802c7e18 -->

**Level:** Foundation. **Covers:** intensity, load diagrams, the resultant of uniform, triangular, trapezium and curved loads, beams on two supports, and the push of water on a wall. $g$ is taken as 10 m/s². Every answer is checked, and every picture drawn, by `scripts/diagrams/statics_132.py`.
