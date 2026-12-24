---
id: 15e43fe4-44d8-4a29-85ed-0e21bae6a5a8
kind: exam
minutes: 120
choose: 3
---

# SSG 511 Mock Exam 3: The 2023/24 Paper

This is the real 2023/2024 SSG 511 (Computer Graphics) exam, set out as a timed paper. Take it after Mocks 1 and 2. Sit it closed book, on paper, with a calculator and graph paper, in one go. Question 5 is the exception: it is done at a computer.

**Instructions:** answer **Question 1 and any other two questions**. Question 1 carries 40 marks and the others 20 each, so the paper is out of 80 marks. Time allowed: **2 hours**. Show all your working, because most of the marks are for the steps. Draw neat diagrams where a question asks for one. The app counts your best three questions, so answer Question 1: it is worth the most. Worked answers open after you submit; mark your long answers against them honestly.

The real paper was out of 60 and used quarter marks, such as 3.75. Here every mark is multiplied by $\tfrac43$ to make it a whole number, so 3.75 is 5 and 7.5 is 10. Each question is still worth the same share of the paper.

## Question 1

### (a) Why line algorithms matter, and why Bresenham
<!-- q: open id="10c878f7" marks="5" -->

Why are line and curve drawing algorithms important in computer graphics? State three reasons why Bresenham's algorithm is preferred over the digital differential analyser (DDA) for practical applications. (5 marks)

<details><summary>Solution</summary>

**Why they matter (2 marks).** A screen is a grid of pixels, so it can't hold a true line or curve. Every edge, chart, letter and CAD drawing must first be turned into a set of pixels, and line and curve algorithms do that job. They run millions of times a second, so they must be **accurate** (no gaps, pixels close to the true line) and **fast**.

**Three reasons for Bresenham (3 marks), one mark each:**

1. **Whole numbers only.** It adds, subtracts and compares integers. DDA adds a decimal and rounds it at every step.
2. **No build-up of error.** DDA adds a slope that may already be rounded, so on a long line the error grows. Bresenham's decision parameter is exact, so the last pixel is always the end point.
3. **Faster and cheaper.** Integer steps take less time than decimal steps with rounding, and they are simple enough to build into hardware.

**Revise:** [[computer-graphics/03-line-drawing-and-antialiasing-1|Line Drawing 1]], [[computer-graphics/04-line-drawing-and-antialiasing-2|Line Drawing 2]], [[computer-graphics/05-line-drawing-and-antialiasing-3|Line Drawing 3]].

</details>

### (b) Bresenham for slopes greater than one
<!-- q: open id="5353d68e" marks="10" -->

With illustration, derive an expression to execute Bresenham's algorithm with slope greater than one. Given two end points $A(1, 1)$ and $B(2, 8)$, construct a table and produce the plot to rasterise A and B using Bresenham's algorithm. (10 marks)

<details><summary>Solution</summary>

**The picture (1 mark).** When $m > 1$ the line rises more than it runs, so $y$ goes up by 1 at every step, and we only decide whether $x$ moves.

![For a steep line, at row y_k + 1 the true line sits at x between the left pixel x_k and the right pixel x_k + 1; d_left is the gap back to x_k and d_right the gap on to x_k + 1](../../computer-graphics/images/bresenham-two-distances-steep.svg)

**Where the true line is at the next row (1 mark).**

$$\begin{aligned}
y &= mx + b &&\text{put } y_k + 1 \text{ in for } y \\
y_k + 1 &= mx + b &&\text{subtract } b \text{ from both sides} \\
y_k + 1 - b &= mx &&\text{divide both sides by } m \\
x &= \frac{y_k + 1 - b}{m}
\end{aligned}$$

**The difference between the two gaps (1 mark).** The gaps are $d_{left} = x - x_k$ and $d_{right} = (x_k + 1) - x$.

$$\begin{aligned}
D &= d_{left} - d_{right} &&\text{put the gaps in} \\
D &= (x - x_k) - [(x_k + 1) - x] &&\text{open the brackets} \\
D &= x - x_k - x_k - 1 + x &&\text{collect like terms} \\
D &= 2x - 2x_k - 1 &&\text{put the true } x \text{ in} \\
D &= \frac{2(y_k + 1 - b)}{m} - 2x_k - 1
\end{aligned}$$

If $D$ is negative, the left pixel is nearer, so $x$ stays. If not, $x$ moves right.

**The decision parameter (1 mark).** Multiply $D$ by $\Delta y$, which is positive, so the sign does not change. Use $\dfrac1m = \dfrac{\Delta x}{\Delta y}$.

$$\begin{aligned}
p_k &= \Delta y\,D &&\text{put } D \text{ in} \\
p_k &= \Delta y\left[\frac{2(y_k + 1 - b)}{m} - 2x_k - 1\right] &&\text{put } \tfrac{\Delta x}{\Delta y} \text{ in for } \tfrac1m \\
p_k &= \Delta y\left[\frac{2\Delta x(y_k + 1 - b)}{\Delta y} - 2x_k - 1\right] &&\text{multiply by } \Delta y \\
p_k &= 2\Delta x(y_k + 1 - b) - 2\Delta y\,x_k - \Delta y &&\text{open the bracket} \\
p_k &= 2\Delta x\,y_k + 2\Delta x(1 - b) - 2\Delta y\,x_k - \Delta y &&\text{call the parts that never change } c \\
p_k &= 2\Delta x\,y_k - 2\Delta y\,x_k + c
\end{aligned}$$

**The update (1 mark).** Take $p_k$ away from the next one. $c$ cancels, and $y$ always moves by 1.

$$\begin{aligned}
p_{k+1} - p_k &= 2\Delta x(y_{k+1} - y_k) - 2\Delta y(x_{k+1} - x_k) &&\text{put 1 in for the move in } y \\
p_{k+1} - p_k &= 2\Delta x - 2\Delta y(x_{k+1} - x_k) &&\text{add } p_k \text{ to both sides} \\
p_{k+1} &= p_k + 2\Delta x - 2\Delta y(x_{k+1} - x_k)
\end{aligned}$$

- $p_k < 0$: $x$ stays, and $p_{k+1} = p_k + 2\Delta x$.
- $p_k \ge 0$: $x$ moves right by 1, and $p_{k+1} = p_k + 2\Delta x - 2\Delta y$.

The first value is $p_0 = 2\Delta x - \Delta y$.

**The values for A and B (1 mark).** $\Delta x = 2 - 1 = 1$ and $\Delta y = 8 - 1 = 7$.

$$\begin{aligned}
p_0 &= 2\Delta x - \Delta y &&\text{put the values in} \\
p_0 &= 2(1) - 7 &&\text{multiply} \\
p_0 &= 2 - 7 &&\text{subtract} \\
p_0 &= -5
\end{aligned}$$

When $x$ stays, add $2\Delta x = 2$. When $x$ moves, add $2\Delta x - 2\Delta y = 2 - 14 = -12$.

**The table (3 marks).** Start at $(1, 1)$. $\Delta y = 7$, so there are 7 steps.

| $k$ | $p_k$ | $x$ moves? | Next pixel | $p_{k+1}$ |
|---|---|---|---|---|
| 0 | $-5$ | no | $(1, 2)$ | $-5 + 2 = -3$ |
| 1 | $-3$ | no | $(1, 3)$ | $-3 + 2 = -1$ |
| 2 | $-1$ | no | $(1, 4)$ | $-1 + 2 = 1$ |
| 3 | $1$ | yes | $(2, 5)$ | $1 - 12 = -11$ |
| 4 | $-11$ | no | $(2, 6)$ | $-11 + 2 = -9$ |
| 5 | $-9$ | no | $(2, 7)$ | $-9 + 2 = -7$ |
| 6 | $-7$ | no | $(2, 8)$ | $-7 + 2 = -5$ |

**The plot (1 mark).** The eight pixels are $(1,1), (1,2), (1,3), (1,4), (2,5), (2,6), (2,7), (2,8)$.

![Bresenham from (1,1) to (2,8), slope 7: y steps every time; p is written beside each row and x moves only once, to the pixel outlined in orange, where p was 1](../../computer-graphics/images/ssg511-bresenham-1-1-to-2-8.svg)

**What to check in your drawing:**

- The first picture shows the row $y_k + 1$, the two candidate pixels, the true line between them, and both gaps.
- The plot has one pixel in every row from 1 to 8.
- $x$ moves once only, between row 4 and row 5, and the last pixel is B.

**Revise:** [[computer-graphics/06-line-drawing-and-antialiasing-4|Line Drawing 4: Bresenham for Steep Slopes]].

</details>

### (c) Chaikin's and Bézier's curves
<!-- q: open id="cde511a7" marks="5" -->

Explain, with diagrammatic illustrations, the George Chaikin and Bézier curve drawing algorithms. (5 marks)

<details><summary>Solution</summary>

**Chaikin's algorithm (2 marks)** makes a curve by **cutting corners**. Start with points joined by straight lines. On each edge, mark a point a quarter of the way along and another three quarters of the way along:

$$Q_i = \tfrac34P_i + \tfrac14P_{i+1},\qquad R_i = \tfrac14P_i + \tfrac34P_{i+1}$$

Throw away the old corners, join the new points in order, and repeat. Each round has more, shorter edges, so the shape gets smoother. A few rounds are enough for the eye.

![One round of Chaikin's algorithm on the corner P0 (0, 0), P1 (4, 4), P2 (8, 0). On each edge, Q sits a quarter of the way along and R three quarters: Q0 (1, 1), R0 (3, 3), Q1 (5, 3), R1 (7, 1). Joining Q0, R0, Q1, R1 cuts the sharp corner at P1 off with the short edge from (3, 3) to (5, 3)](../../computer-graphics/images/sweep-chaikin-corner.svg)

**The Bézier curve (2 marks)** is drawn from control points with a number $t$ that runs from 0 to 1. For a cubic:

$$B(t) = (1-t)^3P_0 + 3t(1-t)^2P_1 + 3t^2(1-t)P_2 + t^3P_3$$

To find one point by drawing (de Casteljau's algorithm), go the fraction $t$ along each line between neighbouring control points, join the new points, and repeat until one point is left. That point is on the curve. Do this for many values of $t$ and join the points. The curve starts at $P_0$, ends at $P_3$, and is only pulled towards $P_1$ and $P_2$.

![Cubic Bezier P0(1,2) P1(3,8) P2(8,9) P3(7,3) with de Casteljau at t = 1/2, giving B(1/2) = (5.125, 7)](../../computer-graphics/images/bezier-de-casteljau.svg)

**The difference (1 mark).** Chaikin always uses $\tfrac14$ and $\tfrac34$, has no formula in $t$, and gets closer to its curve round by round. Bézier gives the exact point for any $t$ you choose, and always passes through its two end points.

**What to check in your drawing:**

- Chaikin: the two new points on each edge at a quarter and three quarters, and the corner cut off.
- Bézier: the control points, the dashed lines joining them, the curve touching only the first and last, and the repeated points for one value of $t$.

**Revise:** [[computer-graphics/18-chaikins-algorithm|Chaikin's Algorithm]], [[computer-graphics/19-curves-1|Curves 1]], [[computer-graphics/20-curves-2|Curves 2]].

</details>

### (d)(i) The particle: equations and control points
<!-- q: open id="194b984b" marks="7" -->

A particle is animated in $\mathbb{R}^3$ so that it starts at $(1, 0, 1)$ at time $t = 0$ and arrives at $(5, 2, 4)$ at time $t = 1$. The initial velocity (at time $t = 0$) is $(6, 0, 0)$, and its final velocity (at time $t = 1$) is $(0, 0, 3)$. The motion is modelled with a degree-three Bézier curve $B(t)$. Derive the equations for computing the position and velocity of the particle, and give the control points $P_1$ and $P_2$. (7 marks)

<details><summary>Solution</summary>

**Position (1 mark).**

$$B(t) = (1-t)^3P_0 + 3t(1-t)^2P_1 + 3t^2(1-t)P_2 + t^3P_3$$

**Velocity (2 marks).** Differentiate with respect to $t$ and group the terms:

$$B'(t) = 3(1-t)^2(P_1 - P_0) + 6t(1-t)(P_2 - P_1) + 3t^2(P_3 - P_2)$$

At the two ends only one term is left: $B'(0) = 3(P_1 - P_0)$ and $B'(1) = 3(P_3 - P_2)$.

**What we know:** $P_0 = (1, 0, 1)$, $P_3 = (5, 2, 4)$, $B'(0) = (6, 0, 0)$, $B'(1) = (0, 0, 3)$. **What we want:** $P_1 = ?$ and $P_2 = ?$

**The first control point (1 mark):**

$$\begin{aligned}
B'(0) &= 3(P_1 - P_0) &&\text{divide both sides by 3} \\
\tfrac13 B'(0) &= P_1 - P_0 &&\text{add } P_0 \text{ to both sides} \\
P_1 &= P_0 + \tfrac13 B'(0) &&\text{put the values in} \\
P_1 &= (1, 0, 1) + \tfrac13(6, 0, 0) &&\text{multiply} \\
P_1 &= (1, 0, 1) + (2, 0, 0) &&\text{add} \\
P_1 &= \mathbf{(3, 0, 1)}
\end{aligned}$$

**The second control point (1 mark):**

$$\begin{aligned}
B'(1) &= 3(P_3 - P_2) &&\text{divide both sides by 3} \\
\tfrac13 B'(1) &= P_3 - P_2 &&\text{add } P_2 \text{ to both sides} \\
P_2 + \tfrac13 B'(1) &= P_3 &&\text{subtract } \tfrac13 B'(1) \text{ from both sides} \\
P_2 &= P_3 - \tfrac13 B'(1) &&\text{put the values in} \\
P_2 &= (5, 2, 4) - \tfrac13(0, 0, 3) &&\text{multiply} \\
P_2 &= (5, 2, 4) - (0, 0, 1) &&\text{subtract} \\
P_2 &= \mathbf{(5, 2, 3)}
\end{aligned}$$

**The particle's own equations (2 marks).** Put the four points into $B(t)$ and collect the powers of $t$:

- position: $B(t) = (1 + 6t - 2t^3,\ 6t^2 - 4t^3,\ 1 + 6t^2 - 3t^3)$
- velocity: $B'(t) = (6 - 6t^2,\ 12t - 12t^2,\ 12t - 9t^2)$

Check: the velocity is $(6, 0, 0)$ at $t = 0$ and $(0, 0, 3)$ at $t = 1$, as the question says.

**Revise:** [[computer-graphics/21-curves-3|Curves 3: The Cubic Bézier: Velocity and End Conditions]].

</details>

### (d)(ii) The position at t = ½
<!-- q: gap id="72622471" marks="5" answers="3.75|15/4;1;2.125|17/8" -->

A particle moves on the cubic Bézier curve with control points $P_0 = (1, 0, 1)$, $P_1 = (3, 0, 1)$, $P_2 = (5, 2, 3)$ and $P_3 = (5, 2, 4)$. Find the position of the particle at time $t = \tfrac12$. (5 marks)

$B(\tfrac12) = ($ ___ , ___ , ___ $)$

<details><summary>Solution</summary>

**Put $t = \tfrac12$ in the position equation (2 marks), then work it out (3 marks):**

$$\begin{aligned}
B(t) &= (1-t)^3P_0 + 3t(1-t)^2P_1 + 3t^2(1-t)P_2 + t^3P_3 &&\text{put } \tfrac12 \text{ in for } t \\
B(\tfrac12) &= \tfrac18P_0 + \tfrac38P_1 + \tfrac38P_2 + \tfrac18P_3 &&\text{take out } \tfrac18 \\
B(\tfrac12) &= \tfrac18(P_0 + 3P_1 + 3P_2 + P_3) &&\text{put the points in} \\
B(\tfrac12) &= \tfrac18[(1, 0, 1) + 3(3, 0, 1) + 3(5, 2, 3) + (5, 2, 4)] &&\text{multiply} \\
B(\tfrac12) &= \tfrac18[(1, 0, 1) + (9, 0, 3) + (15, 6, 9) + (5, 2, 4)] &&\text{add} \\
B(\tfrac12) &= \tfrac18(30, 8, 17) &&\text{divide by 8} \\
B(\tfrac12) &= \mathbf{(3.75, 1, 2.125)}
\end{aligned}$$

**Revise:** [[computer-graphics/21-curves-3|Curves 3]].

</details>

### (d)(iii) The first half as a Bézier curve
<!-- q: open id="cf5d27e6" marks="8" -->

A particle moves on the cubic Bézier curve $B(t)$ with control points $P_0 = (1, 0, 1)$, $P_1 = (3, 0, 1)$, $P_2 = (5, 2, 3)$ and $P_3 = (5, 2, 4)$. The "first half" of the curve is $B_1(t) = B(t/2)$. Express $B_1(t)$ as a degree-three Bézier curve by giving its four control points. (8 marks)

<details><summary>Solution</summary>

**The method (1 mark):** run de Casteljau at $t = \tfrac12$. Each new point is the midpoint of two neighbours in the row above:

$$\begin{aligned}
M &= \tfrac12(P_0 + P_1) &&\text{put the points in} \\
M &= \tfrac12[(1, 0, 1) + (3, 0, 1)] &&\text{add} \\
M &= \tfrac12(4, 0, 2) &&\text{multiply} \\
M &= (2, 0, 1)
\end{aligned}$$

**Do the same for every pair (3 marks):**

| Level | Points |
|---|---|
| 0 | $(1, 0, 1)$, $(3, 0, 1)$, $(5, 2, 3)$, $(5, 2, 4)$ |
| 1 | $(2, 0, 1)$, $(4, 1, 2)$, $(5, 2, 3.5)$ |
| 2 | $(3, 0.5, 1.5)$, $(4.5, 1.5, 2.75)$ |
| 3 | $(3.75, 1, 2.125)$ |

**Read the first point of each level (4 marks).** These are the control points of the first half:

$$Q_0 = (1, 0, 1),\quad Q_1 = (2, 0, 1),\quad Q_2 = (3, 0.5, 1.5),\quad Q_3 = (3.75, 1, 2.125)$$

Check: $Q_3$ is $B(\tfrac12)$, the end of the first half.

![The particle from the side, x across and z up: control points P0(1,1), P1(3,1), P2(5,3), P3(5,4); the first half, in green, has its own control points (1,1), Q1(2,1), Q2(3,1.5), Q3(3.75,2.125)](../../computer-graphics/images/ssg511-particle-2324.svg)

The picture looks along the $y$ direction, so it shows $x$ and $z$ only.

**Revise:** [[computer-graphics/22-curves-4|Curves 4: de Casteljau, Splitting and Drawing with Lines]].

</details>

## Question 2

### (a) Transformations in 2D and 3D
<!-- q: open id="93669ba8" marks="8" -->

Explain, with appropriate illustration and derivation, the different types of transformation that exist for both 2D and 3D. Is there any similarity or distinction? (8 marks)

<details><summary>Solution</summary>

**One form for all of them (1 mark).** Use homogeneous coordinates: we add one extra number, 1, to every point: $(x, y)$ becomes $(x, y, 1)$ and $(x, y, z)$ becomes $(x, y, z, 1)$. With the extra 1, moving a point can also be written as a matrix multiplication, so every transformation has the same form, $p' = Mp$, and several can be multiplied into one matrix.

**The types, with the equations each matrix comes from (4 marks):**

| Type | 2D equations | 2D matrix | In 3D |
|---|---|---|---|
| **Translation** (move) | $x' = x + t_x$, $y' = y + t_y$ | $\begin{pmatrix}1&0&t_x\\0&1&t_y\\0&0&1\end{pmatrix}$ | add $z' = z + t_z$ |
| **Scaling** (resize) | $x' = s_xx$, $y' = s_yy$ | $\begin{pmatrix}s_x&0&0\\0&s_y&0\\0&0&1\end{pmatrix}$ | add $z' = s_zz$ |
| **Rotation** (turn) | $x' = x\cos\theta - y\sin\theta$, $y' = x\sin\theta + y\cos\theta$ | $\begin{pmatrix}\cos\theta&-\sin\theta&0\\\sin\theta&\cos\theta&0\\0&0&1\end{pmatrix}$ | one matrix for each axis: $R_x$, $R_y$, $R_z$ |
| **Reflection** (flip) | $x' = -x$, $y' = y$ | $\begin{pmatrix}-1&0&0\\0&1&0\\0&0&1\end{pmatrix}$ | flip across a plane |
| **Shear** (slant) | $x' = x + ky$, $y' = y$ | $\begin{pmatrix}1&k&0\\0&1&0\\0&0&1\end{pmatrix}$ | slant by one or two of the other coordinates |

![Five basic transforms of a small house shape: translate, scale, rotate, shear and reflect; grey is the original, blue is the result](../../computer-graphics/images/basic-transforms.svg)

**Where the rotation comes from (1 mark).** A point at distance $r$ and angle $\alpha$ is $x = r\cos\alpha$, $y = r\sin\alpha$. Turn it by $\theta$:

$$\begin{aligned}
x' &= r\cos(\alpha + \theta) &&\text{open the bracket} \\
x' &= r\cos\alpha\cos\theta - r\sin\alpha\sin\theta &&\text{put } x \text{ and } y \text{ back in} \\
x' &= x\cos\theta - y\sin\theta
\end{aligned}$$

$y' = r\sin(\alpha + \theta)$ gives $y' = x\sin\theta + y\cos\theta$ in the same way.

**Similarities (1 mark).** Both have the same five types. Both use $p' = Mp$ with column vectors, both join steps by multiplying matrices, and in both the order matters.

**Distinctions (1 mark).** 2D matrices are $3 \times 3$ and 3D ones are $4 \times 4$. A 2D rotation turns about a **point**, so it has one matrix; a 3D rotation turns about an **axis**, so it has three basic ones. 2D reflects in a line, 3D in a plane.

![The three 3D rotations, each by 90 degrees. Rotating about z turns the x direction into y. Rotating about x turns y into z. Rotating about y turns z into x](../../computer-graphics/images/sweep-3d-rotations.svg)

**What to check in your drawing:** each type has a before and an after shape, and the 3D rotations show which axis the turn is about.

**Revise:** [[computer-graphics/14-2d-and-3d-transformations-1|2D and 3D Transformations 1]], [[computer-graphics/17-2d-and-3d-transformations-2|2D and 3D Transformations 2]].

</details>

### (b) Transforming a cone
<!-- q: open id="6005e8b1" marks="12" -->

A cone has a height of one unit, its apex at $(0, 1, 0)$, and a base of diameter one unit centred at the origin. Your aim is to transform this cone so that the apex is at $(-1, 2, -3)$, the base is centred at $(1, 4, -3)$, and the base's diameter is two units. What transformations are required to achieve this, and in what order should they be performed? Write down the product of the individual transformation matrices. (12 marks)

<details><summary>Solution</summary>

**The new height (2 marks).** The height is the distance from the base centre to the apex. First the arrow between them:

$$\begin{aligned}
v &= \text{apex} - \text{base centre} &&\text{put the points in} \\
v &= (-1, 2, -3) - (1, 4, -3) &&\text{subtract} \\
v &= (-2, -2, 0)
\end{aligned}$$

$$\begin{aligned}
h &= \sqrt{v_x^2 + v_y^2 + v_z^2} &&\text{put the values in} \\
h &= \sqrt{(-2)^2 + (-2)^2 + 0^2} &&\text{square} \\
h &= \sqrt{4 + 4 + 0} &&\text{add} \\
h &= \sqrt8 &&\text{take 4 out of the root} \\
h &= 2\sqrt2 \approx 2.828
\end{aligned}$$

**1. Scale (2 marks).** Do this first, while the cone still stands on the origin. The diameter goes from 1 to 2, so $x$ and $z$ need a factor of 2. The height goes from 1 to $2\sqrt2$, so $y$ needs a factor of $2\sqrt2$. This is $S(2, 2\sqrt2, 2)$, and the apex is now at $(0, 2\sqrt2, 0)$.

**2. Rotate (3 marks).** The cone points along $+y$ and must point along $(-2, -2, 0)$. Both directions have $z = 0$, so turn about the $z$ axis. $R_z(\theta)$ sends the apex to $(-2\sqrt2\sin\theta,\ 2\sqrt2\cos\theta,\ 0)$:

$$\begin{aligned}
-2\sqrt2\sin\theta &= -2 &&\text{divide both sides by } -2\sqrt2 \\
\sin\theta &= \tfrac{1}{\sqrt2}
\end{aligned}$$

$$\begin{aligned}
2\sqrt2\cos\theta &= -2 &&\text{divide both sides by } 2\sqrt2 \\
\cos\theta &= -\tfrac{1}{\sqrt2}
\end{aligned}$$

The sine is positive and the cosine is negative, so $\theta = 135°$. This is $R_z(135°)$, and the apex is now at $(-2, -2, 0)$.

**3. Translate (2 marks).** The base centre is still at the origin, so move it to its place with $T(1, 4, -3)$. The apex goes to $(-2 + 1, -2 + 4, 0 - 3) = (-1, 2, -3)$, as required.

**The product (3 marks).** With column vectors, the first transformation is written on the right:

$$\begin{aligned}
M &= T(1, 4, -3)\;R_z(135°)\;S(2, 2\sqrt2, 2) &&\text{write the matrices} \\
M &= \begin{pmatrix}1&0&0&1\\0&1&0&4\\0&0&1&-3\\0&0&0&1\end{pmatrix}\begin{pmatrix}-0.707&-0.707&0&0\\0.707&-0.707&0&0\\0&0&1&0\\0&0&0&1\end{pmatrix}\begin{pmatrix}2&0&0&0\\0&2.828&0&0\\0&0&2&0\\0&0&0&1\end{pmatrix} &&\text{multiply} \\
M &= \begin{pmatrix}-1.414&-2&0&1\\1.414&-2&0&4\\0&0&2&-3\\0&0&0&1\end{pmatrix}
\end{aligned}$$

Check: $M$ sends the apex $(0, 1, 0)$ to $(-1, 2, -3)$ and the base centre $(0, 0, 0)$ to $(1, 4, -3)$.

![The SSG 511 cone before and after. Grey: apex (0, 1, 0), base centred at the origin with radius 0.5. Blue: apex (-1, 2, -3), base centred at (1, 4, -3) with radius 1](../../computer-graphics/images/sweep-3d-cone.svg)

**Revise:** [[computer-graphics/17-2d-and-3d-transformations-2|2D and 3D Transformations 2]] (the "make these features end up there" method).

</details>

## Question 3

The figure shows a complicated 2D transformation applied to a unit square $A(0, 1)$, $B(0, 0)$, $C(1, 0)$, $D(1, 1)$. The image A′B′C′D′ has sides of length 2 units each. B′ is at $(3, 2)$, and the side B′A′ makes an angle of 60° with the vertical. The overall transformation can be described in terms of a number of simpler transformations.

![The unit square A(0,1), B(0,0), C(1,0), D(1,1) and its image A'B'C'D', a square of side 2 with B' at (3, 2) and the side B'A' turned 60 degrees clockwise from the vertical](../../computer-graphics/images/ssg511-square-question.svg)

### (a) The simple transformations
<!-- q: open id="7d61ecc7" marks="10" -->

Describe each of these simple transformations and give a matrix representation of each using homogeneous coordinates. Use the matrices to find the $(x, y)$ coordinates of the points A′, C′ and D′, the images of A, C and D under the overall transformation. (10 marks)

<details><summary>Solution</summary>

B is at the origin, so scale and rotate first, while B stays still, and move it last.

**1. Scale by 2 (1 mark).** The side goes from 1 to 2 in both directions.

$$S = \begin{pmatrix}2&0&0\\0&2&0\\0&0&1\end{pmatrix}$$

**2. Rotate 60° clockwise about the origin (2 marks).** BA points straight up. B′A′ leans 60° to the right of straight up, so the turn is clockwise. Clockwise is negative, so $\theta = -60°$, with $\cos(-60°) = 0.5$ and $\sin(-60°) = -0.866$.

$$\begin{aligned}
R &= \begin{pmatrix}\cos\theta&-\sin\theta&0\\\sin\theta&\cos\theta&0\\0&0&1\end{pmatrix} &&\text{put the values in} \\
R &= \begin{pmatrix}0.5&0.866&0\\-0.866&0.5&0\\0&0&1\end{pmatrix}
\end{aligned}$$

**3. Translate by $(3, 2)$ (1 mark).** B is still at the origin and must go to $(3, 2)$.

$$T = \begin{pmatrix}1&0&3\\0&1&2\\0&0&1\end{pmatrix}$$

**Join them (3 marks).** With column vectors, the first one is on the right:

$$\begin{aligned}
M &= T\,R\,S &&\text{multiply } R \text{ by } S \\
M &= \begin{pmatrix}1&0&3\\0&1&2\\0&0&1\end{pmatrix}\begin{pmatrix}1&1.732&0\\-1.732&1&0\\0&0&1\end{pmatrix} &&\text{multiply by } T \\
M &= \begin{pmatrix}1&1.732&3\\-1.732&1&2\\0&0&1\end{pmatrix}
\end{aligned}$$

**The points (3 marks), one mark each.** The matrix says $x' = x + 1.732y + 3$ and $y' = -1.732x + y + 2$:

| Point | $x' = x + 1.732y + 3$ | $y' = -1.732x + y + 2$ | Image |
|---|---|---|---|
| $A(0, 1)$ | $0 + 1.732 + 3 = 4.732$ | $0 + 1 + 2 = 3$ | $A'(4.732, 3)$ |
| $C(1, 0)$ | $1 + 0 + 3 = 4$ | $-1.732 + 0 + 2 = 0.268$ | $C'(4, 0.268)$ |
| $D(1, 1)$ | $1 + 1.732 + 3 = 5.732$ | $-1.732 + 1 + 2 = 1.268$ | $D'(5.732, 1.268)$ |

![The unit square and its image, a square of side 2 with B' at (3, 2) and the side B'A' turned 60 degrees clockwise from the vertical; A' is (4.732, 3), C' is (4, 0.268) and D' is (5.732, 1.268)](../../computer-graphics/images/ssg511-square.svg)

**Revise:** [[computer-graphics/14-2d-and-3d-transformations-1|2D and 3D Transformations 1]] (the 2D matrices and composing them).

</details>

### (b) Centring the image at the origin
<!-- q: open id="0d983a25" marks="5" -->

Show the transformation that happens to A′B′C′D′ such that it is centred at the origin. (5 marks)

<details><summary>Solution</summary>

**Find the centre (2 marks).** The centre $G$ of a square is halfway along a diagonal. Use B′ $(3, 2)$ and D′ $(5.732, 1.268)$:

$$\begin{aligned}
G &= \tfrac12(B' + D') &&\text{put the points in} \\
G &= \tfrac12[(3, 2) + (5.732, 1.268)] &&\text{add} \\
G &= \tfrac12(8.732, 3.268) &&\text{multiply} \\
G &= (4.366, 1.634)
\end{aligned}$$

**The transformation (1 mark)** is a translation that takes $G$ to $(0, 0)$, so move by $-G$:

$$T(-4.366, -1.634) = \begin{pmatrix}1&0&-4.366\\0&1&-1.634\\0&0&1\end{pmatrix}$$

**The new corners (2 marks).** Take $G$ away from each one:

- $(4.732, 3)$ goes to $A''(0.366, 1.366)$
- $(3, 2)$ goes to $B''(-1.366, 0.366)$
- $(4, 0.268)$ goes to $C''(-0.366, -1.366)$
- $(5.732, 1.268)$ goes to $D''(1.366, -0.366)$

Check: opposite corners are exact negatives of each other, so the centre is the origin. The size and the 60° turn have not changed.

![The square A'B'C'D' in grey, with its centre at (4.366, 1.634), and the same square in blue after moving by (-4.366, -1.634): its centre is now the origin and it has not turned or changed size](../../computer-graphics/images/ssg511-square-centred.svg)

**Revise:** [[computer-graphics/14-2d-and-3d-transformations-1|2D and 3D Transformations 1]].

</details>

### (c) Numerical simulation in engineering design
<!-- q: open id="41c41db6" marks="5" -->

Give an appropriate description of how numerical simulations can be performed in engineering design. (5 marks)

<details><summary>Solution</summary>

**What it is (1 mark).** A numerical simulation tests a design on the computer before it is built. The computer cuts the design into many small pieces, solves the equations of physics on each piece, and joins the answers. For example, it can show where a bracket will bend most under a load.

**The steps (3 marks), half a mark each:**

1. **Draw the shape** in a CAD package, and leave out tiny details that don't matter.
2. **Choose the physics and the material:** stress, heat or fluid flow, with values such as stiffness and density.
3. **Make the mesh:** cut the shape into small elements, smaller where things change quickly, such as round a hole.
4. **Set the conditions:** where the part is held, the loads on it, and the starting values if it changes with time.
5. **Solve** the equations with software such as COMSOL, ANSYS or NASTRAN.
6. **Look at the results** as coloured pictures, graphs and numbers, such as the highest stress.

**Check it and use it (1 mark).** Make the mesh finer and solve again; the answer should hardly change. Compare it with a hand calculation or a real test. Then change the design and run it again until it is good enough. This costs far less than building every version.

**Revise:** [[engineering-design-and-prototyping/20-cad-and-simulation|CAD and Simulation]], [[computer-graphics/38-comsol-ink-jet-breakup|COMSOL: Modelling Ink Jet Breakup]] (one full example).

</details>

## Question 4

### (a) Types of clipping, and one in detail
<!-- q: open id="163e1f11" marks="9" -->

Mention the different types of clipping algorithm, and give a detailed description of one of them to clip a straight-line segment against a rectangle. (9 marks)

<details><summary>Solution</summary>

**The types (3 marks):**

- **Point clipping:** keep a point if $x_{min} \le x \le x_{max}$ and $y_{min} \le y \le y_{max}$.
- **Line clipping:** Cohen–Sutherland, midpoint subdivision, Cyrus–Beck and Liang–Barsky.
- **Polygon clipping:** Sutherland–Hodgman and Weiler–Atherton.
- **Curve and text clipping:** test the box round the curve or the letters first, then cut only what crosses an edge.

**Cohen–Sutherland in detail:**

1. **Give each end point a region code (2 marks).** The code has 4 bits, in the order Top, Bottom, Right, Left. Top is 1 if $y > y_{max}$, Bottom is 1 if $y < y_{min}$, Right is 1 if $x > x_{max}$, Left is 1 if $x < x_{min}$. A point inside the window has the code 0000.
2. **Accept (1 mark).** If both codes are 0000, keep the whole line.
3. **Reject (1 mark).** AND the two codes. If the answer is not 0000, both ends are outside on the same side, so throw the line away.
4. **Otherwise, cut (2 marks).** Take an end point that is outside and move it to where the line meets that edge. For a left or right edge, $y = y_1 + m(x - x_1)$. For a top or bottom edge, $x = x_1 + \dfrac{y - y_1}{m}$. Work out its new code and go back to step 2.

![The three classes of line against the window x from 2 to 8, y from 2 to 6. The line from (3, 3) to (6, 5) has both ends inside, code 0000, so it is drawn as is. The line from (0, 0) to (1, 5) has both ends beyond the left edge, so it is rejected at once. The line from (0, 4) to (6, 8) has its ends out on different sides, so it needs clipping](../../computer-graphics/images/sweep-clip-classes.svg)

**Revise:** [[computer-graphics/15-clipping-1|Clipping 1]], [[computer-graphics/16-clipping-2|Clipping 2]].

</details>

### (b) Five lines against a window
<!-- q: open id="d9d2c411" marks="5" -->

A clipping window has its lower-left corner at $K(-3, 1)$ and its upper-right corner at $N(2, 6)$. Determine whether each of these lines can be clipped or not, and perform the clipping operation on each line as appropriate: $A(-2, 3)$ to $B(1, 2)$, $C(-4, 2)$ to $D(-1, 7)$, $E(0, 7)$ to $F(3, 2)$, $H(-4, 5)$ to $G(-6, 1)$, and $I(4, 5)$ to $J(5, 2)$. (5 marks)

<details><summary>Solution</summary>

**The window:** $x_{min} = -3$, $x_{max} = 2$, $y_{min} = 1$, $y_{max} = 6$.

**The codes and decisions (3 marks),** in the order Top, Bottom, Right, Left:

| Line | First end | Second end | AND | Decision |
|---|---|---|---|---|
| AB | 0000 | 0000 | 0000 | **keep whole**: both ends inside |
| CD | 0001 | 1000 | 0000 | **clip** |
| EF | 1000 | 0010 | 0000 | **clip** |
| HG | 0001 | 0001 | 0001 | **reject**: both ends left of the window |
| IJ | 0010 | 0010 | 0010 | **reject**: both ends right of the window |

**Clip CD (1 mark).** The slope:

$$\begin{aligned}
m &= \frac{y_D - y_C}{x_D - x_C} &&\text{put the values in} \\
m &= \frac{7 - 2}{-1 - (-4)} &&\text{subtract} \\
m &= \frac53
\end{aligned}$$

C is out on the left, so cut at $x = -3$:

$$\begin{aligned}
y &= y_C + m(x - x_C) &&\text{put the values in} \\
y &= 2 + \tfrac53(-3 - (-4)) &&\text{subtract in the bracket} \\
y &= 2 + \tfrac53(1) &&\text{multiply} \\
y &= 2 + 1.667 &&\text{add} \\
y &= 3.667
\end{aligned}$$

D is out at the top, so cut at $y = 6$:

$$\begin{aligned}
x &= x_C + \frac{y - y_C}{m} &&\text{put the values in} \\
x &= -4 + \frac{6 - 2}{5/3} &&\text{subtract} \\
x &= -4 + \frac{4}{5/3} &&\text{divide} \\
x &= -4 + 2.4 &&\text{add} \\
x &= -1.6
\end{aligned}$$

Kept: **$(-3, 3.667)$ to $(-1.6, 6)$**.

**Clip EF (1 mark).** The slope:

$$\begin{aligned}
m &= \frac{y_F - y_E}{x_F - x_E} &&\text{put the values in} \\
m &= \frac{2 - 7}{3 - 0} &&\text{subtract} \\
m &= -\frac53
\end{aligned}$$

E is out at the top, so cut at $y = 6$:

$$\begin{aligned}
x &= x_E + \frac{y - y_E}{m} &&\text{put the values in} \\
x &= 0 + \frac{6 - 7}{-5/3} &&\text{subtract} \\
x &= 0 + \frac{-1}{-5/3} &&\text{divide} \\
x &= 0 + 0.6 &&\text{add} \\
x &= 0.6
\end{aligned}$$

F is out on the right, so cut at $x = 2$:

$$\begin{aligned}
y &= y_E + m(x - x_E) &&\text{put the values in} \\
y &= 7 - \tfrac53(2 - 0) &&\text{subtract in the bracket} \\
y &= 7 - \tfrac53(2) &&\text{multiply} \\
y &= 7 - 3.333 &&\text{subtract} \\
y &= 3.667
\end{aligned}$$

Kept: **$(0.6, 6)$ to $(2, 3.667)$**.

![The window from (-3,1) to (2,6) with five dashed lines; the kept parts in green: all of AB, CD from (-3, 3.67) to (-1.6, 6) and EF from (0.6, 6) to (2, 3.67); HG and IJ are rejected](../../computer-graphics/images/ssg511-clip-2324.svg)

**Revise:** [[computer-graphics/15-clipping-1|Clipping 1]].

</details>

### (c)(i) A Bézier curve for an arc
<!-- q: open id="512957f0" marks="3" -->

A program is required to draw an arc from $(0, 1)$ to $(1, 0)$ of the circle centred at the origin with a unit radius. Derive the formula for the resulting Bézier curve, $B(t)$. (3 marks)

<details><summary>Solution</summary>

**The control points (1 mark).** The curve must leave and arrive in the same directions as the circle. At $(0, 1)$ the circle runs flat, along $y = 1$. At $(1, 0)$ it runs straight down, along $x = 1$. These two lines meet at $(1, 1)$. So three points are enough: $P_0 = (0, 1)$, $P_1 = (1, 1)$, $P_2 = (1, 0)$.

**The formula (2 marks).** Three points give a degree-two curve:

$$\begin{aligned}
B(t) &= (1-t)^2P_0 + 2t(1-t)P_1 + t^2P_2 &&\text{put the points in} \\
B(t) &= (1-t)^2(0, 1) + 2t(1-t)(1, 1) + t^2(1, 0) &&\text{write } x \text{ and } y \text{ apart} \\
B(t) &= \left(2t(1-t) + t^2,\ (1-t)^2 + 2t(1-t)\right) &&\text{open the brackets} \\
B(t) &= (2t - 2t^2 + t^2,\ 1 - 2t + t^2 + 2t - 2t^2) &&\text{collect like terms} \\
B(t) &= \mathbf{(2t - t^2,\ 1 - t^2)}
\end{aligned}$$

Check: $B(0) = (0, 1)$ and $B(1) = (1, 0)$.

**Revise:** [[computer-graphics/20-curves-2|Curves 2: The Bézier Formula]], [[computer-graphics/21-curves-3|Curves 3]] (end directions).

</details>

### (c)(ii) How far off the arc is it?
<!-- q: open id="42f63845" marks="3" -->

The Bézier curve $B(t) = (2t - t^2,\ 1 - t^2)$ is used to draw the arc from $(0, 1)$ to $(1, 0)$ of the circle centred at the origin with a unit radius. Calculate the coordinates of $B(\tfrac12)$. How large is the error? [Hint: $\sqrt2 \approx 1.414$] (3 marks)

<details><summary>Solution</summary>

**The point (1 mark):**

$$\begin{aligned}
B(t) &= (2t - t^2,\ 1 - t^2) &&\text{put } \tfrac12 \text{ in for } t \\
B(\tfrac12) &= \left(2(\tfrac12) - (\tfrac12)^2,\ 1 - (\tfrac12)^2\right) &&\text{square and multiply} \\
B(\tfrac12) &= (1 - \tfrac14,\ 1 - \tfrac14) &&\text{subtract} \\
B(\tfrac12) &= \mathbf{(\tfrac34, \tfrac34)}
\end{aligned}$$

**Its distance from the centre (1 mark):**

$$\begin{aligned}
d &= \sqrt{x^2 + y^2} &&\text{put the values in} \\
d &= \sqrt{(\tfrac34)^2 + (\tfrac34)^2} &&\text{add} \\
d &= \sqrt{2(\tfrac34)^2} &&\text{take } \tfrac34 \text{ out of the root} \\
d &= \tfrac34\sqrt2 &&\text{put 1.414 in for } \sqrt2 \\
d &= 0.75 \times 1.414 &&\text{multiply} \\
d &= 1.0605
\end{aligned}$$

**The error (1 mark).** Every point of the true arc is 1 unit from the centre:

$$\begin{aligned}
\text{error} &= d - \text{radius} &&\text{put the values in} \\
\text{error} &= 1.0605 - 1 &&\text{subtract} \\
\text{error} &= \mathbf{0.0605}
\end{aligned}$$

The curve is about 0.06 outside the circle, which is about 6% of the radius.

![The quarter circle of radius 1 from (0, 1) to (1, 0), green dashes, and the quadratic Bezier with control points (0,1), (1,1), (1,0), red. At its middle the Bezier is at (0.75, 0.75), about 0.06 outside the circle](../../computer-graphics/images/ssg511-arc.svg)

**Revise:** [[computer-graphics/20-curves-2|Curves 2: The Bézier Formula]], [[computer-graphics/23-curves-5|Curves 5]] (how weights make the arc exact).

</details>

## Question 5
<!-- q: open id="615b2469" marks="20" -->

**Do this question at a computer, not on paper.** Write a code to implement Bresenham's algorithm in OpenGL using Code::Blocks. The program should be tested on a relevant software platform. (In the exam, the program was submitted on a USB drive.) (20 marks)

<details><summary>Solution</summary>

**Set up the project (3 marks).** In Code::Blocks choose File → New → Project → **GLUT project** and select C++. GLUT is the small library that opens a window for OpenGL to draw in. The project must link three libraries: on Windows `freeglut`, `opengl32` and `glu32`; on Linux `glut`, `GLU` and `GL`. Replace everything in `main.cpp` with this:

```cpp
#include <GL/glut.h>
#include <cstdlib>
#include <iostream>
#include <utility>
#include <vector>

std::vector<std::pair<int, int>> pixels;   // the pixels of the line

// Bresenham's line algorithm: whole numbers only, any slope, any direction
std::vector<std::pair<int, int>> bresenham(int x0, int y0, int x1, int y1) {
    int dx = std::abs(x1 - x0), dy = std::abs(y1 - y0);
    int sx = (x1 >= x0) ? 1 : -1;          // which way x moves
    int sy = (y1 >= y0) ? 1 : -1;          // which way y moves
    int x = x0, y = y0;
    std::vector<std::pair<int, int>> out;
    out.push_back({x, y});

    if (dx >= dy) {                        // gentle slope: x moves every time
        int p = 2 * dy - dx;
        for (int k = 0; k < dx; k++) {
            x += sx;
            if (p >= 0) {
                y += sy;
                p += 2 * dy - 2 * dx;
            } else {
                p += 2 * dy;
            }
            out.push_back({x, y});
        }
    } else {                               // steep slope: y moves every time
        int p = 2 * dx - dy;
        for (int k = 0; k < dy; k++) {
            y += sy;
            if (p >= 0) {
                x += sx;
                p += 2 * dx - 2 * dy;
            } else {
                p += 2 * dx;
            }
            out.push_back({x, y});
        }
    }
    return out;
}

void display() {
    glClear(GL_COLOR_BUFFER_BIT);
    glColor3f(0.2f, 0.5f, 1.0f);
    glPointSize(18.0f);                    // big points, so each pixel is easy to see
    glBegin(GL_POINTS);
    for (auto &px : pixels)
        glVertex2i(px.first, px.second);
    glEnd();
    glFlush();
}

int main(int argc, char **argv) {
    int x0, y0, x1, y1;
    std::cout << "x0 y0 x1 y1 (0 to 24): ";
    if (!(std::cin >> x0 >> y0 >> x1 >> y1)) {
        std::cout << "Please type four whole numbers.\n";
        return 1;
    }

    pixels = bresenham(x0, y0, x1, y1);
    for (auto &px : pixels)
        std::cout << "(" << px.first << ", " << px.second << ")\n";

    glutInit(&argc, argv);
    glutInitDisplayMode(GLUT_SINGLE | GLUT_RGB);
    glutInitWindowSize(500, 500);
    glutCreateWindow("Bresenham's line");
    glClearColor(1.0f, 1.0f, 1.0f, 1.0f);
    gluOrtho2D(-0.5, 24.5, -0.5, 24.5);    // 25 by 25 grid, 20 screen pixels per square
    glutDisplayFunc(display);
    glutMainLoop();
    return 0;
}
```

**The algorithm (9 marks):** whole numbers only, one loop for gentle slopes and one for steep ones, and $s_x$, $s_y$ for the direction.

**The drawing (4 marks):** `gluOrtho2D` sets the grid, `glBegin(GL_POINTS)` with `glVertex2i` draws one point for each pixel, and `glFlush` sends them to the screen.

**The tests (4 marks).** Press F9 to build and run, type the numbers, and compare the printed pixels with these:

1. Gentle, `1 2 11 6`: (1, 2), (2, 2), (3, 3), (4, 3), (5, 4), (6, 4), (7, 4), (8, 5), (9, 5), (10, 6), (11, 6)
2. Steep, `1 1 2 8`: (1, 1), (1, 2), (1, 3), (1, 4), (2, 5), (2, 6), (2, 7), (2, 8), the same as the table in Question 1(b)
3. Straight up, `9 3 9 8`: (9, 3), (9, 4), (9, 5), (9, 6), (9, 7), (9, 8)

Each list ends on the end point you typed, with no gaps. For the first test the window should show this pattern of squares, without the red line:

![The window the program should show for the line from (1,2) to (11,6): one square pixel in each column from x = 1 to 11, rising to the end point](../../computer-graphics/images/ssg511-opengl-2324.svg)

**Revise:** [[computer-graphics/06-line-drawing-and-antialiasing-4|Line Drawing 4]] (the integer-only program for every slope).

</details>

## About this mock exam

These are the questions of the 2023/2024 SSG 511 paper, with its figures drawn again and its marks multiplied by $\tfrac43$. The lines in Question 4(b) were in a figure, so their end points are written into the question. The paper printed the first half of the curve as $B_1(t) = B(1/2)$, which is a single point, so it is written here as $B(t/2)$. `scripts/diagrams/ssg511_mocks.py` works every number out again and draws the pictures.
