---
id: 6fe469fc-d734-43d6-bbe5-0be02723e80c
---

# Centroids and Centres of Gravity

**The centre of gravity is the one point where you could balance a whole body on a fingertip.**

## Before you start
<!-- bite: b2fa4a46-6d74-45f7-ad6e-c20c66f991c6 -->

- You can take moments about a point: [[statics/02-equilibrium-of-coplanar-forces|Equilibrium of Coplanar Forces]].
- You know that one force can stand in for a spread-out load: [[statics/05-distributed-forces|Distributed Forces]].
- You can integrate powers of $x$: [[mathematics/06-calculus/03-calculus-2/01-integration-by-parts|Integration]].

**What you will be able to do after this lesson:**

1. Find the centre of gravity of several weights.
2. Find the centroid of a shape made of simple parts, or with a hole.
3. Find the centroid of an area under a curve.
4. Say how a body hangs, and when it topples.

## What a centre of gravity is
<!-- bite: 01a94e87-ae5b-4604-9ec9-a34d6d5d8b97 -->

Put a ruler across one finger, and slide it until it balances. The Earth pulls on every bit of the ruler, but it behaves as if the whole pull were at that one place.

> **The centre of gravity $G$ of a body is the point through which its whole weight acts, however the body is turned.**

> **The centroid of a shape is its geometric centre: the average position of all its area.**

**Geometric** means "of the shape only", with no weight. For a flat plate that is the same all over (**uniform**), the two are the same point.

![A ruler balanced on a finger at its middle, and a hammer balanced near its heavy head.](images/cen-balance.svg)

## The formula
<!-- bite: 5b455f1f-c652-4c0e-9fd8-7cf52f97b1e2 -->

The one weight $W$ at $G$ must have the same moment as all the small weights together:

$$\bar x = \frac{\sum W_ix_i}{\sum W_i} \qquad \bar y = \frac{\sum W_iy_i}{\sum W_i}$$

It is a **weighted average**: each place counts as much as the weight that sits there. For a uniform plate, weight goes with area, so use areas:

$$\bar x = \frac{\sum A_ix_i}{\sum A_i} \qquad \bar y = \frac{\sum A_iy_i}{\sum A_i}$$

## Shapes to know
<!-- bite: da29341b-bbb2-4505-ac9a-26f477b032e7 -->

| Shape | Its centroid |
| :--- | :--- |
| rectangle, circle | the centre |
| triangle | $\frac13$ of the height from the base |
| half circle, radius $r$ | $\dfrac{4r}{3\pi}$ from the flat side |
| quarter circle, radius $r$ | $\dfrac{4r}{3\pi}$ from each flat side |

If a shape has a line of symmetry, $G$ is **on that line**. Two such lines cross at $G$. **Symmetry** means that one side is the mirror picture of the other.

![A rectangle, a triangle and a half circle, each with its centroid marked.](images/cen-shapes.svg)

## The method on one page
<!-- bite: 405c9f5f-ee55-4c6a-be5a-e5d82a1ba888 -->

1. **Choose** a corner as the origin.
2. **Cut** the shape into rectangles, triangles and circles.
3. **Make a table** with $A$, $x$, $y$, $Ax$ and $Ay$ for each part.
4. **Add** the columns, and divide: $\bar x = \dfrac{\sum Ax}{\sum A}$.
5. A **hole** is a part with a **negative** area.
6. **Check** that $G$ looks right. It must be nearer to the bigger parts.

For an area under $y = f(x)$, from $a$ to $b$, use integrals:

$$A = \int_a^b y\,dx \qquad \bar x = \frac{\int_a^b xy\,dx}{A} \qquad \bar y = \frac{\int_a^b \frac12y^2\,dx}{A}$$

The $\frac12$ is there because a thin strip of height $y$ has its own centre at half its height.

## Worked example 1: bags on a pole
<!-- bite: 5cf30cdf-751f-433e-bdbd-4ec1303a4291 -->

A light pole 10 m long carries bags of 30 N at its left end, 50 N at 4 m, and 20 N at the right end. Where must you hold it? The unknown $\bar x = ?$

$$\begin{aligned}
\bar x &= \frac{\sum Wx}{\sum W} &&\text{put the values in} \\
&= \frac{30(0) + 50(4) + 20(10)}{30 + 50 + 20} &&\text{multiply, and add} \\
&= \frac{400}{100} &&\text{divide} \\
&= \mathbf{4 \text{ m}} \text{ from the left end}
\end{aligned}$$

![A pole with 30 N, 50 N and 20 N, held at the 4 m mark.](images/cen-ex1.svg)

## Worked example 2: an L-shape
<!-- bite: fc4fea1a-a863-456b-a816-b34e0dd9899c -->

An L-shaped plate has a foot 6 cm wide and 2 cm high. On its left end stands an upright part 2 cm wide and 6 cm high. Find its centroid.

Origin: the bottom left corner.

| Part | $A$ | $x$ | $y$ | $Ax$ | $Ay$ |
| :--- | :-: | :-: | :-: | :-: | :-: |
| foot, 6 × 2 | 12 | 3 | 1 | 36 | 12 |
| upright, 2 × 6 | 12 | 1 | 5 | 12 | 60 |
| sum | 24 | | | 48 | 72 |

$$\begin{aligned}
\bar x &= \frac{\sum Ax}{\sum A} &&\text{put the values in} \\
&= \frac{48}{24} &&\text{divide} \\
&= \mathbf{2 \text{ cm}}
\end{aligned}$$

And $\bar y = \dfrac{72}{24} = \mathbf{3 \text{ cm}}$. The point $(2, 3)$ is just outside the plate. That is allowed: the balance point of a ring is in its empty middle.

![The L-shape cut in two, with the centres (3, 1) and (1, 5) and the centroid (2, 3) halfway between.](images/cen-ex2.svg)

## Worked example 3: a plate with a hole
<!-- bite: 9bae9c39-9fbe-4b9c-b4aa-8a1cf1e83d3b -->

A plate is 8 cm wide and 6 cm high. A square hole 2 cm wide is cut out, with its centre 6 cm from the left side and 3 cm from the bottom. Find the centroid.

By symmetry $\bar y = \mathbf{3 \text{ cm}}$. The unknown $\bar x = ?$

$$\begin{aligned}
\bar x &= \frac{\sum Ax}{\sum A} &&\text{the plate, take away the hole} \\
&= \frac{48 \times 4 - 4 \times 6}{48 - 4} &&\text{multiply, and subtract} \\
&= \frac{168}{44} &&\text{divide} \\
&= \mathbf{3.82 \text{ cm}}
\end{aligned}$$

A little left of the middle, away from the hole.

![The plate with a square hole on the right, and its centroid at (3.82, 3).](images/cen-ex3.svg)

## Worked example 4: the front of a house
<!-- bite: 61e264dd-c34e-4f20-9293-31e59ce98ebb -->

The front wall of a house is a rectangle 6 m wide and 4 m high, with a triangle 3 m high on top. How high is its centroid?

- Rectangle: $A = 24$, centre at a height of 2 m.
- Triangle: $A = \frac12 \times 6 \times 3 = 9$, centre at $4 + \frac33 = 5$ m.

$$\begin{aligned}
\bar y &= \frac{\sum Ay}{\sum A} &&\text{put the values in} \\
&= \frac{24 \times 2 + 9 \times 5}{24 + 9} &&\text{multiply, and add} \\
&= \frac{93}{33} &&\text{divide} \\
&= \mathbf{2.82 \text{ m}}
\end{aligned}$$

It is on the middle line, by symmetry.

![The house front, with the centre of the rectangle at 2 m, of the triangle at 5 m, and the centroid at 2.82 m.](images/cen-ex4.svg)

## Worked example 5: under a curve
<!-- bite: 1c71c8c4-9ecb-44ed-807c-b8f1e6113749 -->

Find the centroid of the area under $y = x^2$ from $x = 0$ to $x = 3$.

First the area: $A = \displaystyle\int_0^3x^2\,dx = 9$. The unknowns $\bar x = ?$ and $\bar y = ?$

$$\begin{aligned}
\bar x &= \frac{\int_0^3xy\,dx}{A} &&\text{put } y = x^2 \text{ in, and integrate} \\
&= \frac{\left[\frac14x^4\right]_0^3}{9} &&\text{put the limits in} \\
&= \frac{20.25}{9} &&\text{divide} \\
&= \mathbf{2.25}
\end{aligned}$$

$$\begin{aligned}
\bar y &= \frac{\int_0^3\frac12y^2\,dx}{A} &&\text{put } y = x^2 \text{ in, and integrate} \\
&= \frac{\left[\frac{1}{10}x^5\right]_0^3}{9} &&\text{put the limits in} \\
&= \frac{24.3}{9} &&\text{divide} \\
&= \mathbf{2.7}
\end{aligned}$$

![The area under y = x² from 0 to 3, with its centroid at (2.25, 2.7).](images/cen-ex5.svg)

## Worked example 6: why 4r/3π?
<!-- bite: ade7c5ae-3c2f-47c5-ac94-a7f83b613827 -->

Show that the centroid of a half circle of radius $r$ is $\dfrac{4r}{3\pi}$ above its flat side.

The top edge is $y = \sqrt{r^2 - x^2}$, from $-r$ to $r$, and the area is $\frac12\pi r^2$. The unknown $\bar y = ?$

$$\begin{aligned}
\bar y &= \frac{\int_{-r}^r\frac12y^2\,dx}{A} &&\text{put } y^2 = r^2 - x^2 \text{ in} \\
&= \frac{\frac12\int_{-r}^r(r^2 - x^2)\,dx}{\frac12\pi r^2} &&\text{integrate the top} \\
&= \frac{\frac12 \times \frac43r^3}{\frac12\pi r^2} &&\text{cancel the halves and } r^2 \\
&= \mathbf{\frac{4r}{3\pi}}
\end{aligned}$$

For $r = 3$ it is $\dfrac{12}{3\pi} = \mathbf{1.27}$: less than half of the radius, because the shape is widest at the bottom.

![A half circle of radius 3 with its centroid 1.27 above the flat side.](images/cen-ex6.svg)

## How a body hangs
<!-- bite: cb9b81a1-e375-462c-97e2-3f727c087eac -->

Hang a plate from a pin, and let it swing until it stops. Only two forces act: the weight at $G$ and the pull of the pin. Two forces balance only if they are on one line.

> **A body that hangs freely comes to rest with its centre of gravity straight below the pin.**

This gives a way to find $G$ with no sums. Hang the plate from one hole and draw the upright line. Hang it from another hole and draw again. $G$ is where the lines cross.

## Worked example 7: the L hangs crooked
<!-- bite: b5992d7a-cb67-446c-bed5-154153cf631d -->

The L-shaped plate of Worked example 2 is hung from its top left corner, $(0, 8)$. What angle does its long left side make with the vertical? The unknown $\theta = ?$

$G$ is at $(2, 3)$: 2 across from the left side and $8 - 3 = 5$ down from the pin. The line from the pin to $G$ is the vertical.

$$\begin{aligned}
\tan\theta &= \frac{\text{across}}{\text{down}} &&\text{put the values in} \\
&= \frac25 &&\text{take } \tan^{-1} \\
\theta &= \mathbf{21.8°}
\end{aligned}$$

![The L-shape hanging from its corner, turned by 21.8 degrees, with G straight below the pin.](images/cen-ex7.svg)

## When does it topple?
<!-- bite: d7c11827-9cb8-4460-9ee9-2fd5178f5f86 -->

Tilt a box slowly. It falls back as long as its weight acts **inside** its base. Past the edge, the weight turns it over.

> **A body topples when the vertical line through its centre of gravity falls outside its base.**

For a box of width $b$ with $G$ at a height $h$, that happens at $\tan\theta = \dfrac{b/2}{h}$. Low and wide is safe. High and narrow is not: that is why a loaded bus must not carry heavy bags on its roof.

A fridge 0.5 m wide, with $G$ 1 m up, topples at $\tan^{-1}\dfrac{0.25}{1} = \mathbf{14.0°}$.

![A low wide box and a tall narrow box on the same slope. The weight of the tall one falls outside its base.](images/cen-topple.svg)

## Common pitfalls
<!-- bite: 7d2bacc4-25b9-44ce-bed7-a9770432a239 -->

1. **Averaging the centres without the areas.** The big part counts more.
2. **Adding a hole.** Take away its area **and** its $Ax$.
3. **Measuring from different origins.** Use one origin for all the parts.
4. **Forgetting to lift the triangle.** Its centre is at the height of its base **plus** a third of its height.

## Check your understanding
<!-- bite: ee3e6f05-9560-4a5b-b8d3-786717113ab0 -->

1. <!-- q: mcq id="057e7bf1" -->
   Where is the centroid of a triangle 12 cm high?

   - [ ] 6 cm above the base
   - [x] 4 cm above the base
   - [ ] 8 cm above the base
   - [ ] 3 cm above the base

   <details><summary>Answer</summary>

   A third of the height, from the base: $\frac{12}{3} = 4$ cm.

   </details>

2. <!-- q: mcq id="1e838b92" -->
   You cut a hole on the left side of a plate. Which way does the centroid move?

   - [ ] To the left
   - [x] To the right
   - [ ] It stays
   - [ ] Down

   <details><summary>Answer</summary>

   There is less weight on the left, so the balance point moves away from the hole.

   </details>

3. <!-- q: gap id="38660888" answers="below|under;2.5" -->
   A body that hangs freely has $G$ straight ___ the pin. Equal weights at 1 m and 4 m on a pole balance at ___ m.

   <details><summary>Answer</summary>

   Equal weights balance halfway: $\frac{1 + 4}{2} = 2.5$.

   </details>

4. <!-- q: open id="deca47a1" -->
   Can the centre of gravity of a body be at a place where there is no material? Give an example.

   <details><summary>Answer</summary>

   Yes. A ring, a tyre and an empty cup all have $G$ in the hollow part. It is an average position, not a piece of the body.

   </details>

## Check your understanding: worked problems
<!-- bite: accce7fd-e183-4df8-adcc-4b3f9e023813 -->

1. <!-- q: exact id="e05ba854" answer="5" accept="5 m|5m" -->
   Weights of 10 N, 20 N and 10 N hang at 1 m, 4 m and 11 m from the end of a light rod. Find $\bar x$ in metres.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \bar x &= \frac{\sum Wx}{\sum W} &&\text{put the values in} \\
   &= \frac{10 + 80 + 110}{40} &&\text{add, and divide} \\
   &= \mathbf{5 \text{ m}}
   \end{aligned}$$

   </details>

2. <!-- q: open id="4e6cf13d" -->
   A T-shape has an upright stem 2 cm wide and 6 cm high, with a bar 6 cm wide and 2 cm high on top. How high is its centroid?

   <details><summary>Answer</summary>

   Stem: $A = 12$ at 3 cm. Bar: $A = 12$ at 7 cm.

   $$\begin{aligned}
   \bar y &= \frac{\sum Ay}{\sum A} &&\text{put the values in} \\
   &= \frac{36 + 84}{24} &&\text{add, and divide} \\
   &= \mathbf{5 \text{ cm}}
   \end{aligned}$$

   </details>

3. <!-- q: open id="c385fba5" -->
   A square plate of side 10 cm has a round hole of radius 2 cm, with its centre at $(7, 5)$. Find $\bar x$.

   <details><summary>Answer</summary>

   The hole has an area of $4\pi = 12.57$.

   $$\begin{aligned}
   \bar x &= \frac{\sum Ax}{\sum A} &&\text{the plate, take away the hole} \\
   &= \frac{100 \times 5 - 12.57 \times 7}{100 - 12.57} &&\text{work it out} \\
   &= \mathbf{4.71 \text{ cm}}
   \end{aligned}$$

   </details>

4. <!-- q: open id="7c8373c2" -->
   Find the centroid of the area under $y = 2x$ from 0 to 6.

   <details><summary>Answer</summary>

   $A = \left[x^2\right]_0^6 = 36$.

   $$\begin{aligned}
   \bar x &= \frac{\int_0^6 2x^2\,dx}{36} &&\text{integrate the top} \\
   &= \frac{144}{36} &&\text{divide} \\
   &= \mathbf{4}
   \end{aligned}$$

   $$\begin{aligned}
   \bar y &= \frac{\int_0^6\frac12(2x)^2\,dx}{36} &&\text{integrate the top} \\
   &= \frac{144}{36} &&\text{divide} \\
   &= \mathbf{4}
   \end{aligned}$$

   It is a triangle 6 wide and 12 high, so a third of 12 checks. ✓

   </details>

## Flashcards
<!-- bite: aee17185-6410-4e4f-8c66-d625c7f64e36 -->

1. <!-- card: id="0e8c878d" --> What is the centre of gravity of a body?

   <details><summary>Answer</summary>

   The point through which its whole weight acts, however it is turned.

   </details>

2. <!-- card: id="8da2379c" --> What is a centroid?

   <details><summary>Answer</summary>

   The geometric centre of a shape: the average position of all its area.

   </details>

3. <!-- card: id="07e3c1ce" --> How do you find the centroid of a composite shape?

   <details><summary>Answer</summary>

   $\bar x = \dfrac{\sum Ax}{\sum A}$ and $\bar y = \dfrac{\sum Ay}{\sum A}$.

   </details>

4. <!-- card: id="1bd130f2" --> How do you treat a hole?

   <details><summary>Answer</summary>

   As a part with a negative area.

   </details>

5. <!-- card: id="cc2e68b2" --> Where is the centroid of a half circle?

   <details><summary>Answer</summary>

   $\dfrac{4r}{3\pi}$ from the flat side.

   </details>

6. <!-- card: id="9471a6bf" --> Where is $G$ when a body hangs freely?

   <details><summary>Answer</summary>

   Straight below the pin.

   </details>

7. <!-- card: id="6cf55f46" --> When does a body topple?

   <details><summary>Answer</summary>

   When the vertical line through $G$ falls outside its base.

   </details>

## Before moving on
<!-- bite: 5ca2d798-4793-4a49-8343-3c5f33b90db9 -->

You are done when you can, with the lesson closed:

- [ ] Find the centroid of an L-shape with a table.
- [ ] Handle a hole.
- [ ] Say how you would find $G$ of a cardboard map of Nigeria with a pin and a thread.

The centroid says **where** an area is. It doesn't say how **spread out** it is, and that decides how stiff a beam is. **Next:** [[statics/07-moments-of-inertia|Moments of Inertia]].

## Related
<!-- bite: 67dc2c9f-e822-492a-8804-ba52c5169cbc -->

- [[statics/05-distributed-forces|Distributed Forces]]: where a spread-out load acts
- [[rigid-body-dynamics/11-systems-of-particles-and-rigid-bodies|Systems of Particles and Rigid Bodies]]: the centre of mass of things that move

## About this lesson
<!-- bite: c3164594-5ce0-4e91-b254-b6fb01fb9c3d -->

**Level:** Foundation. **Covers:** the centre of gravity and the centroid, separate weights, composite shapes, holes, areas under curves, hanging bodies and toppling. Every answer is checked, and every picture drawn, by `scripts/diagrams/statics_132.py`.
