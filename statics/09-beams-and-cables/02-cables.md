---
id: 2ac5eab1-b0a7-476a-b08e-afd31c96ef5d
---

# Cables

**A cable can't push and can't resist bending, so it hangs in whatever shape lets it carry the load by pulling alone.**

## Before you start
<!-- bite: 7e716498-f0c8-4dda-af89-6a708d819108 -->

- You can balance forces at a point and take moments: [[statics/04-equilibrium-of-rigid-bodies|Equilibrium of Rigid Bodies]].
- For the last part only: you have met $\cosh$ and $\sinh$, which are buttons on your calculator: [[mathematics/03-geometry-trigonometry/04-trigonometry/05-hyperbolic-functions|Hyperbolic Functions]].

**What you will be able to do after this lesson:**

1. Find the tension in a cable that carries point loads.
2. Find the tension in a cable that carries a level road.
3. Find the shape and length of a cable that hangs under its own weight.
4. Say why a tight cable is in more danger than a slack one.

## What a cable does
<!-- bite: 83c40e44-7021-4c0b-822c-a5815ef39ffa -->

> **A cable is a member that is so easily bent that it can only carry tension, and the tension always acts along it.**

- **Span**, $L$: the distance across between the two supports.
- **Sag**, $h$: how far the lowest point is below the supports.

Think of a clothes line. One wet shirt in the middle pulls it into a V. Many shirts give a curve. The line changes its shape until pulling alone can do the job.

![A clothes line with one shirt making a V, and one with many shirts making a curve.](../images/cbl-line.svg)

## The one fact behind every cable
<!-- bite: 01a75678-bd0d-4cbc-83da-b587a8bca753 -->

Cut out any piece of a cable with loads that hang straight down. The only sideways forces on the piece are the sideways parts of the tension at its two ends. So they must be equal:

> **When all the loads on a cable are vertical, the horizontal part $H$ of the tension is the same everywhere along it.**

And if $V$ is the upward part at some place, the tension there is:

$$T = \sqrt{H^2 + V^2}$$

$H$ never changes, so $T$ is greatest where the cable is **steepest**: at a support.

![A piece of cable with the tension at each end split into the same H and a different V.](../images/cbl-piece.svg)

## Cables with point loads: the method
<!-- bite: 946f6600-4f58-46dd-8c43-73a5ec518f80 -->

1. **Find the upward support forces** with moments, just as for a beam (when the supports are at the same level).
2. **Cut the cable at a point whose sag you know.** Take moments about it for the piece on the left. This gives $H$.
3. **Use $H$ again** to find the sag at any other load.
4. **Tension in each part:** $T = \sqrt{H^2 + V^2}$, where $V$ is the upward part in that piece.

Between two loads a light cable is a straight line.

## Worked example 1: tight or slack?
<!-- bite: e34033d4-1e5c-423c-9c53-4f2b0763fdf8 -->

A 600 N load hangs from the middle of a light cable with a span of 8 m. Find the tension when the sag is (i) 3 m, (ii) 1 m.

Each half carries $V = 300$ N. The unknowns $H = ?$ and $T = ?$

**(i)** Moments about the load, for the left half:

$$\begin{aligned}
H \times h &= V \times \frac{L}{2} &&\text{put the values in} \\
H \times 3 &= 300 \times 4 &&\text{multiply, then divide both sides by 3} \\
H &= 400 \text{ N}
\end{aligned}$$

$$\begin{aligned}
T &= \sqrt{H^2 + V^2} &&\text{put the values in} \\
&= \sqrt{400^2 + 300^2} &&\text{square, add, and take the root} \\
&= \mathbf{500 \text{ N}}
\end{aligned}$$

**(ii)** Now $H \times 1 = 300 \times 4$, so $H = 1200$ N.

$$\begin{aligned}
T &= \sqrt{H^2 + V^2} &&\text{put the values in} \\
&= \sqrt{1200^2 + 300^2} &&\text{square, add, and take the root} \\
&= \mathbf{1240 \text{ N}}
\end{aligned}$$

The **tighter** cable has more than twice the pull, for the same load. A perfectly straight cable would need an infinite tension. That is why a clothes line always sags.

![The same load on a cable with 3 m of sag and on one with 1 m of sag.](../images/cbl-ex1.svg)

## Worked example 2: two loads
<!-- bite: 66af6e08-6ce0-4ded-97c1-6a938a311390 -->

A light cable hangs between $A$ and $D$, at the same level and 10 m apart. It carries 400 N at $B$, 4 m from $A$, and 300 N at $C$, 8 m from $A$. The sag at $B$ is 2 m. Find $H$, the sag at $C$, and the greatest tension.

**Upward forces**, moments about $D$:

$$\begin{aligned}
10V_A &= 400 \times 6 + 300 \times 2 &&\text{multiply, and add} \\
10V_A &= 3000 &&\text{divide both sides by 10} \\
V_A &= 300 \text{ N}
\end{aligned}$$

So $V_D = 700 - 300 = 400$ N.

**Moments about $B$**, for the piece $AB$. The unknown $H = ?$

$$\begin{aligned}
H \times 2 &= 300 \times 4 &&\text{multiply, then divide both sides by 2} \\
H &= \mathbf{600 \text{ N}}
\end{aligned}$$

**Moments about $C$**, for the piece $CD$. The unknown sag $y = ?$

$$\begin{aligned}
H \times y &= V_D \times 2 &&\text{put the values in} \\
600y &= 800 &&\text{divide both sides by 600} \\
y &= \mathbf{1.33 \text{ m}}
\end{aligned}$$

**Greatest tension.** The upward part is biggest in $CD$:

$$\begin{aligned}
T &= \sqrt{H^2 + V_D^2} &&\text{put the values in} \\
&= \sqrt{600^2 + 400^2} &&\text{square, add, and take the root} \\
&= \mathbf{721 \text{ N}}
\end{aligned}$$

![The cable from A to D with 400 N at B and 300 N at C, and sags of 2 m and 1.33 m.](../images/cbl-ex2.svg)

## A cable that carries a level road
<!-- bite: 45794677-6b88-4abf-83df-9c63827987f4 -->

On a suspension bridge, many hangers join the cable to the road. The load is $w$ newtons for each metre **of road**, so it is even along the level.

Take the right half of the cable. Its lowest point has only $H$. The road below it weighs $\frac{wL}{2}$, acting $\frac{L}{4}$ from the support. Moments about the support:

$$\begin{aligned}
H \times h &= \frac{wL}{2} \times \frac{L}{4} &&\text{multiply} \\
H \times h &= \frac{wL^2}{8} &&\text{divide both sides by h} \\
H &= \frac{wL^2}{8h}
\end{aligned}$$

## The shape is a parabola
<!-- bite: 32c776d8-7b9e-494d-8ef1-6a0fe76397fb -->

> **A cable with a load spread evenly along the level hangs in a parabola: $y = \dfrac{wx^2}{2H}$, measured from its lowest point.**

At a support the upward part is $V = \frac{wL}{2}$, so $T_{\max} = \sqrt{H^2 + \left(\frac{wL}{2}\right)^2}$.

![Half of a suspension cable, with H at the lowest point, the road's weight, and the tension at the tower.](../images/cbl-road.svg)

## Worked example 3: a footbridge
<!-- bite: 247b08e3-4d7d-432a-bb9b-f05205109fe8 -->

A footbridge hangs from two cables. Each cable has a span of 40 m and a sag of 5 m, and carries 500 N per metre of road. Find $H$ and the greatest tension in one cable.

**Knowns:** $w = 500$ N/m, $L = 40$ m, $h = 5$ m. **Unknowns:** $H = ?$ and $T_{\max} = ?$

$$\begin{aligned}
H &= \frac{wL^2}{8h} &&\text{put the values in} \\
&= \frac{500 \times 1600}{8 \times 5} &&\text{multiply, and divide} \\
&= \mathbf{20\,000 \text{ N}}
\end{aligned}$$

$$\begin{aligned}
T_{\max} &= \sqrt{H^2 + \left(\frac{wL}{2}\right)^2} &&\text{put the values in} \\
&= \sqrt{20\,000^2 + 10\,000^2} &&\text{square, add, and take the root} \\
&= \mathbf{22\,400 \text{ N}}
\end{aligned}$$

![The footbridge cable, 40 m across with a sag of 5 m.](../images/cbl-ex3.svg)

## Worked example 4: how much must a power line sag?
<!-- bite: 65543439-64ad-419e-82be-95828bf4c6da -->

A power line weighs 8 N/m, and its poles are 50 m apart. The pull $H$ may not be more than 2500 N. How much sag is needed?

A line that is nearly flat has about the same weight for each metre along the level, so the parabola is good enough.

**Knowns:** $w = 8$ N/m, $L = 50$ m, $H = 2500$ N. **Unknown:** $h = ?$

$$\begin{aligned}
H &= \frac{wL^2}{8h} &&\text{multiply both sides by h, and divide both sides by H} \\
h &= \frac{wL^2}{8H} &&\text{put the values in} \\
&= \frac{8 \times 2500}{8 \times 2500} &&\text{divide} \\
&= \mathbf{1 \text{ m}}
\end{aligned}$$

Metal shrinks when it gets cold. If the workers pull the line too tight on a hot day, the sag gets too small on a cold night, and the line can snap.

![A power line between two poles 50 m apart, with a sag of 1 m.](../images/cbl-ex4.svg)

## A cable under its own weight
<!-- bite: e3a7ead3-5efb-47b8-bc3d-da734079c1ff -->

Hang a chain from your two hands and lower them until it is deep. The steep parts have more chain above each metre of floor, so the load is no longer even along the level. The curve isn't a parabola any more.

> **A uniform cable that hangs under its own weight takes the shape of a catenary: $y = c\cosh\dfrac{x}{c}$, where $c = \dfrac{H}{w}$.**

## The catenary's formulas
<!-- bite: acba77ce-56b1-4ce1-a30c-ba92dc111459 -->

**Catenary** comes from the Latin word for chain. Here $w$ is the weight of each metre **of cable**, $x$ is measured from the lowest point, and that point is at height $c$.

- Length from the lowest point: $s = c\sinh\dfrac{x}{c}$
- Tension: $T = wy$
- Sag: $h = y - c$ at the support

![A catenary with its lowest point at height c, and the point (x, y) with the length s along the cable.](../images/cbl-cat.svg)

## Worked example 5: a hanging chain
<!-- bite: cd52ae9e-b82d-4a9f-87b7-2dba8c392b87 -->

A chain weighs 20 N/m and hangs between two points at the same level, 40 m apart. The pull at its lowest point is 400 N. Find its sag, its length and the greatest tension.

**Knowns:** $w = 20$ N/m, $H = 400$ N, and $x = 20$ m at a support. **First,** $c = \dfrac{H}{w} = \dfrac{400}{20} = 20$ m.

$$\begin{aligned}
y &= c\cosh\frac{x}{c} &&\text{put the values in} \\
&= 20\cosh1 &&\text{use the calculator: cosh 1 = 1.543} \\
&= 30.86 \text{ m}
\end{aligned}$$

**Sag:** $h = y - c = 30.86 - 20 = \mathbf{10.9 \text{ m}}$.

**Length** (two halves):

$$\begin{aligned}
2s &= 2c\sinh\frac{x}{c} &&\text{put the values in} \\
&= 40\sinh1 &&\text{use the calculator: sinh 1 = 1.175} \\
&= \mathbf{47.0 \text{ m}}
\end{aligned}$$

**Greatest tension:** $T = wy = 20 \times 30.86 = \mathbf{617 \text{ N}}$.

The parabola would say that the sag is $\frac{20 \times 1600}{8 \times 400} = 10$ m. It is a fair guess, but it is nearly a metre out, because this chain is deep.

![The chain, 40 m across and 10.9 m deep, with the parabola drawn just inside it.](../images/cbl-ex5.svg)

## Which formula do I need?
<!-- bite: 55475abd-fa04-4152-ad28-3c9eaf338245 -->

| The load | The shape | Use |
| :--- | :--- | :--- |
| a few point loads | straight pieces | moments, then $T = \sqrt{H^2 + V^2}$ |
| even along the **level** (a road), or a nearly flat wire | parabola | $H = \frac{wL^2}{8h}$ |
| even along the **cable** (its own weight), with a deep sag | catenary | $c = \frac{H}{w}$, $y = c\cosh\frac{x}{c}$, $T = wy$ |

## Common pitfalls
<!-- bite: a092601c-32dd-4578-8db9-4844dedfdfe8 -->

1. **Saying that the tension is the same all along.** Only its horizontal part is.
2. **Using the span instead of half of it** for $x$ in the catenary.
3. **Leaving the calculator on $\sin$ and $\cos$.** You need $\sinh$ and $\cosh$.
4. **Thinking that a tight cable is a safe cable.** Less sag means more tension.

## Check your understanding
<!-- bite: 11fb1987-913b-4c5b-9cc0-e22ea8dcb58a -->

1. <!-- q: mcq id="3ba3ba39" -->
   Where is the tension in a hanging cable greatest?

   - [ ] At the lowest point
   - [x] At a support, where it is steepest
   - [ ] It is the same everywhere
   - [ ] Halfway along

   <details><summary>Answer</summary>

   $H$ is the same everywhere, and $V$ is biggest where the cable is steepest.

   </details>

2. <!-- q: mcq id="b402e672" -->
   The sag of a suspension cable is made half as big. The load and the span stay the same. What happens to $H$?

   - [ ] It halves
   - [ ] It stays the same
   - [x] It doubles
   - [ ] It becomes four times as big

   <details><summary>Answer</summary>

   $H = \frac{wL^2}{8h}$, so half the $h$ gives twice the $H$.

   </details>

3. <!-- q: gap id="db574f4a" answers="parabola;catenary" -->
   A cable that carries a level road hangs in a ___. A cable that carries only its own weight hangs in a ___.

   <details><summary>Answer</summary>

   The first load is even along the level, and the second is even along the cable.

   </details>

4. <!-- q: open id="95547961" -->
   Why can't a cable with a load in the middle ever be perfectly straight?

   <details><summary>Answer</summary>

   A straight, level cable has no upward part in its tension, so nothing would hold the load up. The flatter it gets, the bigger the tension must be, with no limit.

   </details>

## Check your understanding: worked problems
<!-- bite: d20ed9c2-e1bc-43c3-8290-bfc376c0bb89 -->

1. <!-- q: open id="3cea336c" -->
   A 480 N load hangs from the middle of a cable with a span of 10 m and a sag of 2 m. Find the tension.

   <details><summary>Answer</summary>

   Each half carries $V = 240$ N.

   $$\begin{aligned}
   H \times 2 &= 240 \times 5 &&\text{multiply, then divide both sides by 2} \\
   H &= 600 \text{ N}
   \end{aligned}$$

   $$\begin{aligned}
   T &= \sqrt{H^2 + V^2} &&\text{put the values in} \\
   &= \sqrt{600^2 + 240^2} &&\text{square, add, and take the root} \\
   &= \mathbf{646 \text{ N}}
   \end{aligned}$$

   </details>

2. <!-- q: open id="8a8626e7" -->
   A cable hangs between $A$ and $D$, level and 12 m apart. It carries 500 N at 3 m and 700 N at 6 m from $A$. The sag at the 700 N load is 3 m. Find $H$, and the sag at the 500 N load.

   <details><summary>Answer</summary>

   Moments about $D$: $12V_A = 500 \times 9 + 700 \times 6 = 8700$, so $V_A = 725$ N. Cut at the 700 N load and use the left piece:

   $$\begin{aligned}
   H \times 3 &= 725 \times 6 - 500 \times 3 &&\text{multiply, and subtract} \\
   H \times 3 &= 2850 &&\text{divide both sides by 3} \\
   H &= \mathbf{950 \text{ N}}
   \end{aligned}$$

   At the 500 N load:

   $$\begin{aligned}
   950y &= 725 \times 3 &&\text{multiply, then divide both sides by 950} \\
   y &= \mathbf{2.29 \text{ m}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="f4080a75" answer="45000" accept="45,000|45 000|45000 N|45 kN" -->
   A suspension cable has a span of 60 m and a sag of 6 m. It carries 600 N per metre of road. Find $H$, in newtons.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   H &= \frac{wL^2}{8h} &&\text{put the values in} \\
   &= \frac{600 \times 3600}{8 \times 6} &&\text{multiply, and divide} \\
   &= \mathbf{45\,000 \text{ N}}
   \end{aligned}$$

   </details>

4. <!-- q: open id="b2a9cc15" -->
   For a cable with $H = 45\,000$ N, $w = 600$ N per metre of road and a span of 60 m, find the greatest tension.

   <details><summary>Answer</summary>

   At a tower, $V = \frac{wL}{2} = \frac{600 \times 60}{2} = 18\,000$ N.

   $$\begin{aligned}
   T &= \sqrt{H^2 + V^2} &&\text{put the values in} \\
   &= \sqrt{45\,000^2 + 18\,000^2} &&\text{square, add, and take the root} \\
   &= \mathbf{48\,500 \text{ N}}
   \end{aligned}$$

   </details>

5. <!-- q: open id="03582aa6" -->
   A cable weighs 15 N/m. It hangs between two level points 60 m apart, with $H = 750$ N. Find $c$, the sag and the length. ($\cosh0.6 = 1.1855$, $\sinh0.6 = 0.6367$.)

   <details><summary>Answer</summary>

   $c = \frac{750}{15} = \mathbf{50 \text{ m}}$, and $x = 30$ m, so $\frac{x}{c} = 0.6$.

   $$\begin{aligned}
   h &= c\cosh\frac{x}{c} - c &&\text{put the values in} \\
   &= 50 \times 1.1855 - 50 &&\text{multiply, and subtract} \\
   &= \mathbf{9.27 \text{ m}}
   \end{aligned}$$

   The length is $2 \times 50 \times 0.6367 = \mathbf{63.7 \text{ m}}$.

   </details>

## Flashcards
<!-- bite: 16dc2d4c-306e-404e-8d82-39fc5920fe44 -->

1. <!-- card: id="129e5811" --> What stays the same all along a cable with vertical loads?

   <details><summary>Answer</summary>

   The horizontal part of the tension, $H$.

   </details>

2. <!-- card: id="e7b4d29d" --> What is the sag of a cable?

   <details><summary>Answer</summary>

   How far its lowest point is below the supports.

   </details>

3. <!-- card: id="202d52e1" --> State the formula for $H$ under a level road.

   <details><summary>Answer</summary>

   $H = \frac{wL^2}{8h}$

   </details>

4. <!-- card: id="a87ca09a" --> What shape does a cable take under its own weight?

   <details><summary>Answer</summary>

   A catenary, $y = c\cosh\frac{x}{c}$, with $c = \frac{H}{w}$.

   </details>

5. <!-- card: id="0a4aa4fe" --> Why does a tight cable have a bigger tension?

   <details><summary>Answer</summary>

   It is nearly level, so only a small part of its pull points up. The whole pull must be big to hold the load.

   </details>

## Before moving on
<!-- bite: 88beb351-381d-40d1-8706-664b28ff1a18 -->

You are done when you can, with the lesson closed:

- [ ] Find the tension in a clothes line from its load and its sag.
- [ ] Get $H = \frac{wL^2}{8h}$ by taking moments for half a cable.
- [ ] Say when to use a parabola and when to use a catenary.

Beams, bars and cables hold things up. But one force has been hiding at the foot of every ladder: the grip of the ground. How much can it give before it lets go? **Next:** [[statics/10-friction|Friction]].

## Related
<!-- bite: e65067a5-850b-49ce-ac6c-03511294476c -->

- [[statics/09-beams-and-cables/01-shear-force-and-bending-moment|Shear Force and Bending Moment]]: carrying a load by bending instead

## About this lesson
<!-- bite: 02bfc27c-663e-4174-a837-6ce55fb3cfe1 -->

**Level:** Foundation. **Covers:** cables with point loads, the parabolic cable of a suspension bridge, and the catenary, with sag, length and greatest tension. Every answer is checked, and every picture drawn, by `scripts/diagrams/statics_113.py`.
