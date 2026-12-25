---
id: 4838f53e-515a-4d42-9ff1-88a0bb0d7c3b
kind: checkpoint
minutes: 60
---

# SSG 511 Checkpoint 3: Curves and Visible Surfaces

A 1-hour test on [[computer-graphics/01-introduction-to-computer-graphics|lesson 01]] to [[computer-graphics/24-visible-surface-detection|lesson 24]], the whole of Part 1, leaning on the newest lessons: the five on curves and visible surface detection. Take it when you've finished [[computer-graphics/24-visible-surface-detection|lesson 24]], before Part 2 or the mock exams.

**Instructions:** answer **all 20 questions**. The paper is out of 53 marks. Time allowed: **1 hour**; you can pause it. Have paper, a pen, a calculator and graph paper ready. The short questions and the pixel grid are marked for you; for the longer ones, write your answer on paper, then mark yourself against the worked answer after you submit. All the questions use fresh examples, so you apply what you learned rather than remember the lessons' own examples.

## Question 1
<!-- q: grid id="cbcb1dc2" marks="3" cols="7" rows="5" axes="true" line="0,0 6,4" answer="0,0 1,1 2,1 3,2 4,3 5,3 6,4" given="0,0 6,4" -->

Draw the line from $(0,0)$ to $(6,4)$ with Bresenham's algorithm. Light every pixel; the end points are already lit. (3 marks)

<details><summary>Solution</summary>

$dx = 6$, $dy = 4$: $p_0 = 2dy - dx = 2$, $2dy = 8$, $2dy - 2dx = -4$. The $p$ values are $2, -2, 6, 2, -2, 6$, and $y$ moves when $p \ge 0$:

$(0,0), (1,1), (2,1), (3,2), (4,3), (5,3), (6,4)$: $y$ moves 4 times.

**Revise:** [[computer-graphics/05-line-drawing-and-antialiasing-3|Line Drawing 3: Bresenham for Gentle Slopes]].

</details>

## Question 2
<!-- q: mcq id="58e8e233" marks="2" -->

The midpoint circle algorithm computes only one octant of the circle. When does it stop? (2 marks)

- [ ] When $y$ reaches 0
- [x] When $x$ becomes greater than or equal to $y$
- [ ] When $p$ becomes positive
- [ ] After exactly $r$ steps

<details><summary>Solution</summary>

**When $x \ge y$.** The octant runs from $(0, r)$ to the line $y = x$; the other seven octants come from eight-way symmetry.

**Revise:** [[computer-graphics/09-circle-drawing|Circle Drawing]].

</details>

## Question 3
<!-- q: mcq id="2943c7f7" marks="2" -->

Points are row vectors $[x\ y\ 1]$, multiplied on the right by
$$\begin{pmatrix}-1&0&0\\0&1&0\\0&0&1\end{pmatrix}.$$
What does it do? (2 marks)

- [x] Reflects in the $y$-axis
- [ ] Reflects in the $x$-axis
- [ ] Rotates by 180°
- [ ] Reflects in the line $y = x$

<details><summary>Solution</summary>

**A reflection in the $y$-axis.** $[x\ y\ 1]$ goes to $(-x, y)$: left and right swap, heights stay. A 180° rotation would send it to $(-x, -y)$, and a reflection in $y = x$ to $(y, x)$.

**Revise:** [[computer-graphics/14-2d-and-3d-transformations-1|2D and 3D Transformations 1]].

</details>

## Question 4
<!-- q: mcq id="09d2ee2d" marks="2" -->

For $a = (3, -1, 2)$ and $b = (1, 4, 0)$, what is $a \cdot b$, and what does it say about the angle between them? (2 marks)

- [ ] 7, so the angle is less than 90°
- [ ] 0, so they are at right angles
- [x] −1, so the angle is a little more than 90°
- [ ] −1, so they point in exactly opposite directions

<details><summary>Solution</summary>

$a \cdot b = 3 - 4 + 0 = -1$. A negative dot product means the angle is more than 90°. It's small compared with $|a||b| = \sqrt{14}\sqrt{17} \approx 15.4$, so the angle is only a little over 90° (about 94°), nowhere near opposite.

**Revise:** [[mathematics/04-linear-algebra/02-vectors/03-vectors-3|Vectors 3 (maths): The Dot and Cross Products]].

</details>

## Question 5
<!-- q: exact id="927f8e95" marks="2" answer="(4, 3)" accept="4,3|(4,3)" -->

A quadratic Bézier curve has control points $P_0 = (0,0)$, $P_1 = (4,6)$ and $P_2 = (8,0)$. Find the point on the curve at $t = \tfrac12$. Write it as $(x, y)$. (2 marks)

<details><summary>Solution</summary>

Halfway along each leg: $(2, 3)$ and $(6, 3)$. Halfway between those: $(4, 3)$. Or by the formula, $B(\tfrac12) = \tfrac14P_0 + \tfrac12P_1 + \tfrac14P_2 = (0 + 2 + 2,\ 0 + 3 + 0) = (4, 3)$. The curve only gets half as high as $P_1$.

**Revise:** [[computer-graphics/19-curves-1|Curves 1: Bézier Curves from Straight Lines]].

</details>

## Question 6
<!-- q: open id="83c1fcf7" marks="3" -->

Explain, without a formula, how a quadratic Bézier curve is built from three points using only the straight-line formula $P(t) = A + t(B - A)$. Why does the curve not pass through the middle point? (3 marks)

<details><summary>Solution</summary>

1. **Two moving points (1 mark).** For one value of $t$, walk the same fraction $t$ along each leg: one point on $P_0P_1$ and one on $P_1P_2$.
2. **A third (1 mark).** Join those two points with a line, and walk the same fraction $t$ along it. That point is on the curve. Doing it for every $t$ from 0 to 1 traces the whole curve.
3. **Why it misses $P_1$ (1 mark).** $P_1$ only pulls the curve towards it: at every $t$ between 0 and 1 the curve point is a blend of all three points, so it never reaches $P_1$ itself. Only the end points are on the curve.

**Revise:** [[computer-graphics/19-curves-1|Curves 1: Bézier Curves from Straight Lines]].

</details>

## Question 7
<!-- q: gap id="e6adc133" marks="4" answers="8/27|0.296;12/27|4/9|0.444;6/27|2/9|0.222;1/27|0.037" -->

Find the four cubic Bézier weights (the Bernstein polynomials) at $t = \tfrac13$, as fractions. (4 marks)

$(1-t)^3 =$ ___, $3t(1-t)^2 =$ ___, $3t^2(1-t) =$ ___, $t^3 =$ ___.

<details><summary>Solution</summary>

With $t = \tfrac13$ and $1 - t = \tfrac23$:

- $(\tfrac23)^3 = \tfrac{8}{27}$
- $3 \cdot \tfrac13 \cdot (\tfrac23)^2 = \tfrac{12}{27} = \tfrac49$
- $3 \cdot (\tfrac13)^2 \cdot \tfrac23 = \tfrac{6}{27} = \tfrac29$
- $(\tfrac13)^3 = \tfrac{1}{27}$

They add up to $\tfrac{27}{27} = 1$, as the weights must. At $t = \tfrac13$ the curve is pulled most by $P_1$.

**Revise:** [[computer-graphics/20-curves-2|Curves 2: The Bézier Formula and Pascal's Triangle]].

</details>

## Question 8
<!-- q: mcq id="820d2278" marks="2" -->

Which row of Pascal's triangle gives the numbers in front of the cubic Bézier weights? (2 marks)

- [ ] 1 2 1
- [x] 1 3 3 1
- [ ] 1 4 6 4 1
- [ ] 1 1 1 1

<details><summary>Solution</summary>

**1 3 3 1**, the row for $n = 3$: the weights are $1(1-t)^3$, $3t(1-t)^2$, $3t^2(1-t)$ and $1t^3$. The quadratic uses 1 2 1, and a degree-4 curve would use 1 4 6 4 1.

**Revise:** [[computer-graphics/20-curves-2|Curves 2: The Bézier Formula and Pascal's Triangle]].

</details>

## Question 9
<!-- q: gap id="323e1691" marks="4" answers="(4,1);(7,6)" -->

A cubic Bézier path starts at $P_0 = (1,1)$ with velocity $(9, 0)$ and ends at $P_3 = (7,4)$ with velocity $(0, -6)$. Find the two inner control points. Write each as $(x,y)$. (4 marks)

$P_1 =$ ___ and $P_2 =$ ___.

<details><summary>Solution</summary>

The end velocities are $B'(0) = 3(P_1 - P_0)$ and $B'(1) = 3(P_3 - P_2)$. So:

- $P_1 = P_0 + \tfrac13(9, 0) = (1 + 3,\ 1) = (4, 1)$.
- $P_2 = P_3 - \tfrac13(0, -6) = (7,\ 4 + 2) = (7, 6)$.

**Revise:** [[computer-graphics/21-curves-3|Curves 3: The Cubic Bézier: Velocity and End Conditions]].

</details>

## Question 10
<!-- q: exact id="2fbb60f3" marks="2" answer="(4, 3)" accept="4,3|(4,3)" -->

A cubic Bézier curve has control points $(0,0)$, $(2,4)$, $(6,4)$ and $(8,0)$. Find $B(\tfrac12)$. Write it as $(x, y)$. (2 marks)

<details><summary>Solution</summary>

$B(\tfrac12) = \frac{P_0 + 3P_1 + 3P_2 + P_3}{8} = \frac{(0 + 6 + 18 + 8,\ 0 + 12 + 12 + 0)}{8} = \frac{(32, 24)}{8} = (4, 3)$.

**Revise:** [[computer-graphics/21-curves-3|Curves 3]].

</details>

## Question 11
<!-- q: sketch id="7cee675e" marks="6" -->

A cubic Bézier curve has control points $P_0 = (0,0)$, $P_1 = (2,6)$, $P_2 = (8,6)$ and $P_3 = (10,0)$. Run de Casteljau's algorithm at $t = \tfrac12$: give every level, the curve point, and the four control points of the first half ($0 \le t \le \tfrac12$). Sketch the control polygon, the curve and the point. (6 marks)

<details><summary>Solution</summary>

**The levels (3 marks).** Each new point is the midpoint of two neighbours.

| Level | Points |
|---|---|
| 0 | (0,0), (2,6), (8,6), (10,0) |
| 1 | (1,3), (5,6), (9,3) |
| 2 | (3,4.5), (7,4.5) |
| 3 | (5,4.5) |

So $B(\tfrac12) = (5, 4.5)$.

**The first half (2 marks).** The left edge of the table, read top to bottom: $(0,0)$, $(1,3)$, $(3,4.5)$, $(5,4.5)$.

**The sketch (1 mark).**

![de Casteljau at t = 1/2 on P0(0,0), P1(2,6), P2(8,6), P3(10,0): the control polygon dashed, the curve in red, and the curve point B(1/2) = (5, 4.5) in green](images/paper-cp3-casteljau.svg)

**What to check in your drawing:**

- The curve starts at $(0,0)$, ends at $(10,0)$, and is symmetric about $x = 5$.
- Its top is at $(5, 4.5)$, below the control polygon's top edge at $y = 6$.
- It leaves $P_0$ heading towards $P_1$ and arrives at $P_3$ from $P_2$.

**Revise:** [[computer-graphics/22-curves-4|Curves 4: de Casteljau, Splitting and Drawing with Lines]].

</details>

## Question 12
<!-- q: gap id="3c45de0e" marks="3" answers="0.5|1/2;(4,3);5" -->

To draw a curve with straight lines, a program needs the distance from a point to a line segment. Find the distance from $P(1, 7)$ to the segment from $A(0,0)$ to $B(8,6)$: the parameter $t$ of the closest point (after clamping to $[0,1]$), the closest point, and the distance. (3 marks)

$t =$ ___, the closest point is ___ (write it as $(x,y)$), and the distance is ___.

<details><summary>Solution</summary>

$\vec{AB} = (8, 6)$ and $\vec{AP} = (1, 7)$. $t = \frac{\vec{AP} \cdot \vec{AB}}{|\vec{AB}|^2} = \frac{8 + 42}{100} = 0.5$, already between 0 and 1, so no clamping is needed. The closest point is $A + 0.5\vec{AB} = (4, 3)$, and the distance is $|P - (4,3)| = |(-3, 4)| = 5$.

**Revise:** [[computer-graphics/22-curves-4|Curves 4]] (distance to a segment).

</details>

## Question 13
<!-- q: mcq id="a313b37c" marks="2" -->

A designer is shaping a 40-point road outline and wants to bend one corner without the rest of the road moving. Which curve suits her, and why? (2 marks)

- [ ] One Bézier curve through all 40 points, because it is smoothest
- [x] A B-spline, because each control point only affects a nearby piece of the curve
- [ ] One Bézier curve, because moving a point only changes the curve near it
- [ ] A Lagrange curve, because its degree stays low

<details><summary>Solution</summary>

**A B-spline.** It has **local control**: each control point only changes the few pieces of the curve near it, and its degree doesn't grow with the number of points. A single Bézier curve with 40 points would be degree 39, and moving any point would change the whole curve (global control).

**Revise:** [[computer-graphics/23-curves-5|Curves 5: B-splines and Other Curve Families]].

</details>

## Question 14
<!-- q: gap id="c7bd856d" marks="2" answers="3;2" -->

A B-spline has order $k = 4$ and distinct knots. (2 marks)

Its degree is ___, and it has continuity $C^n$ with $n =$ ___.

<details><summary>Solution</summary>

The degree is $k - 1 = 3$ (a cubic B-spline). With distinct knots the continuity is $C^{k-2} = C^2$: smooth up to the second derivative, which is why cubic B-splines are the default in modelling tools.

**Revise:** [[computer-graphics/23-curves-5|Curves 5: B-splines and Other Curve Families]].

</details>

## Question 15
<!-- q: gap id="d8a8d98f" marks="2" answers="(2,1);(6,3)" -->

In one round of Chaikin's corner-cutting algorithm, the edge from $(0,0)$ to $(8,4)$ is replaced by two new points, a quarter and three-quarters of the way along it. Find them. Write each as $(x,y)$. (2 marks)

$Q =$ ___ and $R =$ ___.

<details><summary>Solution</summary>

$Q = \tfrac34P_0 + \tfrac14P_1 = (2, 1)$ and $R = \tfrac14P_0 + \tfrac34P_1 = (6, 3)$. Doing this to every edge cuts every corner off, and repeated rounds converge to a smooth quadratic B-spline.

**Revise:** [[computer-graphics/18-chaikins-algorithm|Chaikin's Algorithm]] (corner cutting).

</details>

## Question 16
<!-- q: mcq id="9d184eea" marks="2" -->

Which of these curves passes through every one of its control points? (2 marks)

- [ ] Bézier
- [ ] B-spline
- [x] Catmull–Rom spline
- [ ] NURBS

<details><summary>Solution</summary>

**Catmull–Rom.** It is an interpolating curve, like Hermite and Lagrange curves: it goes through each point, which makes it handy for camera paths through given positions. Bézier curves, B-splines and NURBS are approximating curves: they are pulled towards their points but generally don't touch the inner ones.

**Revise:** [[computer-graphics/23-curves-5|Curves 5: B-splines and Other Curve Families]].

</details>

## Question 17
<!-- q: exact id="fe917ca8" marks="2" answer="green" -->

A depth buffer uses the SSG 511 convention: it is cleared to 0, and a larger $z$ is nearer the viewer. Three polygons cover one pixel and are drawn in this order: red at $z = 0.3$, green at $z = 0.7$, blue at $z = 0.5$. What colour does the pixel end up? (2 marks)

<details><summary>Solution</summary>

- Red: $0.3 > 0$, so the pixel becomes red and the depth 0.3.
- Green: $0.7 > 0.3$, so it becomes green, depth 0.7.
- Blue: $0.5$ isn't more than $0.7$, so it is thrown away.

The pixel ends **green**: the nearest surface wins, whatever order they're drawn in.

**Revise:** [[computer-graphics/24-visible-surface-detection|Visible Surface Detection]] (the depth buffer).

</details>

## Question 18
<!-- q: mcq id="602a45cb" marks="2" -->

The viewer looks down the $-z$ axis, so the viewing direction is $V = (0, 0, -1)$. A face is a back face when $V \cdot N > 0$. Face 1 has outward normal $(0, 0.6, 0.8)$ and face 2 has $(0, 0.6, -0.8)$. Which is culled? (2 marks)

- [ ] Face 1
- [x] Face 2
- [ ] Both
- [ ] Neither

<details><summary>Solution</summary>

$V \cdot N_1 = -0.8 < 0$: face 1 faces the viewer, so it's kept. $V \cdot N_2 = 0.8 > 0$: face 2 faces away, so it's culled. A quick rule for this view: back faces have $N_z < 0$.

**Revise:** [[computer-graphics/24-visible-surface-detection|Visible Surface Detection]] (back-face detection).

</details>

## Question 19
<!-- q: open id="6e1fce84" marks="4" -->

Why is back-face culling not enough on its own to draw a scene correctly? Give two advantages and two disadvantages of the depth-buffer method. (4 marks)

<details><summary>Solution</summary>

**Not enough (1 mark).** Back-face culling only removes faces turned away from the viewer. When there are several objects, or one concave object, front faces can still hide each other, so you still need a method such as the depth buffer to decide which is in front.

**Advantages (1 mark for two):** it's simple and works for any shapes in any order, with no sorting; it's easy to build in hardware, one pixel at a time.

**Disadvantages (1 mark for two):** it needs a second buffer as big as the screen; it only keeps one surface per pixel, so it can't handle transparency on its own; it wastes time shading pixels that are later covered; limited depth precision can make nearly-equal surfaces flicker (z-fighting).

**Naming (1 mark):** it's an image-space method; back-face culling is an object-space pre-pass.

**Revise:** [[computer-graphics/24-visible-surface-detection|Visible Surface Detection]].

</details>

## Question 20
<!-- q: mcq id="41b80ab5" marks="2" -->

Which of these is an image-space visible-surface method? (2 marks)

- [ ] Back-face detection
- [ ] The painter's algorithm
- [ ] BSP trees
- [x] The depth (z) buffer

<details><summary>Solution</summary>

**The depth buffer.** Image-space methods decide visibility pixel by pixel. Back-face detection, the painter's algorithm and BSP trees are object-space methods: they compare whole objects or faces with each other.

**Revise:** [[computer-graphics/24-visible-surface-detection|Visible Surface Detection]] (two families).

</details>

## About this checkpoint

New questions on [[computer-graphics/01-introduction-to-computer-graphics|lesson 01]] to [[computer-graphics/24-visible-surface-detection|lesson 24]], four from the earlier lessons and the rest from curves and visible surface detection, with fresh numbers rather than the lessons' own. Every number and the answer picture are computed and checked by `scripts/diagrams/cg_papers.py` (its `checkpoints()` function).
