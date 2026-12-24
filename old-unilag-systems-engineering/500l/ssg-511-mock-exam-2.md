---
id: dc943114-0848-4a13-a584-7df51d713796
kind: exam
minutes: 120
choose: 3
---

# SSG 511 Mock Exam 2: The 2024/25 Paper

This is the real 2024/2025 SSG 511 (Computer Graphics) exam, set out as a timed paper. Take it after Mock 1. Sit it closed book, on paper, with a calculator and graph paper, in one go. Question 5 is the exception: it is done at a computer.

**Instructions:** answer **Question 1 and any other two questions**. Question 1 carries 30 marks and the others 15 each, so the paper is out of 60 marks. Time allowed: **2 hours**. Show all your working, because most of the marks are for the steps. Draw neat diagrams where a question asks for one. The app counts your best three questions, so answer Question 1: it is worth the most. Worked answers open after you submit; mark your long answers against them honestly.

## Question 1

### (a) Why line algorithms matter, and why Bresenham
<!-- q: open id="3194f820" marks="5" -->

Why are line and curve drawing algorithms important in computer graphics? State three reasons why Bresenham's algorithm is preferred over the digital differential analyser (DDA) for practical applications. (5 marks)

<details><summary>Solution</summary>

**Why they matter (2 marks).** A screen is a grid of pixels, so it can't hold a true line or curve. Every edge, chart, letter and CAD drawing must first be turned into a set of pixels, and line and curve algorithms do that job. They run millions of times a second, so they must be **accurate** (no gaps, pixels close to the true line) and **fast**.

**Three reasons for Bresenham (3 marks), one mark each:**

1. **Whole numbers only.** It adds, subtracts and compares integers. DDA adds a decimal and rounds it at every step.
2. **No build-up of error.** DDA adds a slope that may already be rounded, so on a long line the error grows. Bresenham's decision parameter is exact, so the last pixel is always the end point.
3. **Faster and cheaper.** Integer steps take less time than decimal steps with rounding, and they are simple enough to build into hardware.

**Revise:** [[computer-graphics/03-line-drawing-and-antialiasing-1|Line Drawing 1]], [[computer-graphics/04-line-drawing-and-antialiasing-2|Line Drawing 2]], [[computer-graphics/05-line-drawing-and-antialiasing-3|Line Drawing 3]].

</details>

### (b) The decision parameter for gentle slopes
<!-- q: open id="ea169c30" marks="10" -->

The figure shows one step of Bresenham's line scan conversion algorithm. The slope of the line is $m$, the last pixel plotted is $(x_k, y_k)$, and the next pixel is either the lower candidate $(x_k + 1, y_k)$ or the upper candidate $(x_k + 1, y_k + 1)$.

![At column x_k + 1 the true line sits at height y between the lower pixel y_k and the upper pixel y_k + 1; d_lower is the gap down to y_k and d_upper the gap up to y_k + 1](../../computer-graphics/images/bresenham-two-distances.svg)

Show that for a line segment with $0 \le m \le 1$ or $-1 \le m \le 0$, the decision parameter is given by

$$p_{k+1} = \begin{cases} p_k + 2\Delta y, & p_k < 0 \\ p_k + 2\Delta y - 2\Delta x, & p_k > 0 \end{cases}$$

(10 marks)

<details><summary>Solution</summary>

Start with $0 \le m \le 1$. The line runs more than it rises, so $x$ goes up by 1 at every step, and we only decide whether $y$ moves.

**Step 1: the height of the true line at the next column (1 mark).**

$$\begin{aligned}
y &= mx + b &&\text{put } x_k + 1 \text{ in for } x \\
y &= m(x_k + 1) + b
\end{aligned}$$

**Step 2: the two gaps (2 marks).**

$$\begin{aligned}
d_{lower} &= y - y_k &&\text{put step 1 in for } y \\
d_{lower} &= m(x_k + 1) + b - y_k
\end{aligned}$$

$$\begin{aligned}
d_{upper} &= (y_k + 1) - y &&\text{put step 1 in for } y \\
d_{upper} &= (y_k + 1) - [m(x_k + 1) + b] &&\text{open the brackets} \\
d_{upper} &= y_k + 1 - m(x_k + 1) - b
\end{aligned}$$

**Step 3: the difference between the gaps (1 mark).**

$$\begin{aligned}
D &= d_{lower} - d_{upper} &&\text{put step 2 in} \\
D &= [m(x_k + 1) + b - y_k] - [y_k + 1 - m(x_k + 1) - b] &&\text{open the brackets} \\
D &= m(x_k + 1) + b - y_k - y_k - 1 + m(x_k + 1) + b &&\text{collect like terms} \\
D &= 2m(x_k + 1) - 2y_k + 2b - 1
\end{aligned}$$

If $D$ is negative, the lower pixel is nearer. If $D$ is positive, the upper pixel is nearer.

**Step 4: clear the fraction (2 marks).** The slope $m = \dfrac{\Delta y}{\Delta x}$ is a fraction. $\Delta x$ is positive, so multiplying $D$ by it does not change the sign. Call the result $p_k$.

$$\begin{aligned}
p_k &= \Delta x \, D &&\text{put step 3 in for } D \\
p_k &= \Delta x\,[2m(x_k + 1) - 2y_k + 2b - 1] &&\text{put } \tfrac{\Delta y}{\Delta x} \text{ in for } m \\
p_k &= \Delta x\left[2\tfrac{\Delta y}{\Delta x}(x_k + 1) - 2y_k + 2b - 1\right] &&\text{multiply by } \Delta x \\
p_k &= 2\Delta y(x_k + 1) - 2\Delta x\,y_k + \Delta x(2b - 1) &&\text{open the first bracket} \\
p_k &= 2\Delta y\,x_k + 2\Delta y - 2\Delta x\,y_k + \Delta x(2b - 1) &&\text{call the parts that never change } c \\
p_k &= 2\Delta y\,x_k - 2\Delta x\,y_k + c
\end{aligned}$$

Here $c = 2\Delta y + \Delta x(2b - 1)$.

**Step 5: how $p$ changes in one step (2 marks).** Write step 4 again for the next pixel, then take $p_k$ away. $c$ is the same in both, so it cancels.

$$\begin{aligned}
p_{k+1} - p_k &= [2\Delta y\,x_{k+1} - 2\Delta x\,y_{k+1} + c] - [2\Delta y\,x_k - 2\Delta x\,y_k + c] &&\text{open the brackets} \\
p_{k+1} - p_k &= 2\Delta y\,x_{k+1} - 2\Delta x\,y_{k+1} + c - 2\Delta y\,x_k + 2\Delta x\,y_k - c &&\text{cancel } c \\
p_{k+1} - p_k &= 2\Delta y\,x_{k+1} - 2\Delta x\,y_{k+1} - 2\Delta y\,x_k + 2\Delta x\,y_k &&\text{group the } x \text{ and } y \text{ terms} \\
p_{k+1} - p_k &= 2\Delta y(x_{k+1} - x_k) - 2\Delta x(y_{k+1} - y_k) &&x \text{ moves by 1, so put 1 in} \\
p_{k+1} - p_k &= 2\Delta y - 2\Delta x(y_{k+1} - y_k) &&\text{add } p_k \text{ to both sides} \\
p_{k+1} &= p_k + 2\Delta y - 2\Delta x(y_{k+1} - y_k)
\end{aligned}$$

**Step 6: the two cases (1 mark).**

- $p_k < 0$: the lower pixel is chosen, so $y_{k+1} - y_k = 0$ and $p_{k+1} = p_k + 2\Delta y$.
- $p_k > 0$: the upper pixel is chosen, so $y_{k+1} - y_k = 1$ and $p_{k+1} = p_k + 2\Delta y - 2\Delta x$.

If $p_k = 0$ the two pixels are equally near. Either is correct, and the usual choice is the upper one.

**Step 7: slopes from $-1$ to $0$ (1 mark).** Turn the picture upside down. The falling line becomes a rising line with slope between 0 and 1, and all the gaps stay the same size. So the same rule works, with $\Delta y$ taken as the positive size of the fall, $|y_{end} - y_{start}|$, and $y$ going **down** by 1 where it went up before.

![Bresenham on a line rising with slope 0.4 and on its mirror image falling with slope -0.4: x steps by 1 on both, the p values are the same on both, -1, 3, -3, 1, -5, and y moves by one pixel, up on the first and down on the second, after p = 3 and p = 1](../../computer-graphics/images/ssg511-bresenham-two-slopes.svg)

**Revise:** [[computer-graphics/05-line-drawing-and-antialiasing-3|Line Drawing 3: Bresenham for Gentle Slopes]], [[computer-graphics/06-line-drawing-and-antialiasing-4|Line Drawing 4]] (every direction).

</details>

### (c)(i) The particle: equations and control points
<!-- q: open id="64263798" marks="6" -->

A particle is animated in $\mathbb{R}^3$ so that it starts at $(0, 0, 0)$ at time $t = 0$ and arrives at $(4, 0, 2)$ at time $t = 1$. The initial velocity (at time $t = 0$) is $(6, 0, 0)$ and its final velocity (at time $t = 1$) is $(0, 0, 3)$. The motion is modelled with a degree-three Bézier curve $B(t)$. Derive the equations for computing the position and velocity of the particle, and give the control points $P_1$ and $P_2$. (6 marks)

<details><summary>Solution</summary>

**Position (1 mark).** A degree-three Bézier curve has four control points:

$$B(t) = (1-t)^3P_0 + 3t(1-t)^2P_1 + 3t^2(1-t)P_2 + t^3P_3$$

**Velocity (2 marks).** Velocity is how fast the position changes, so differentiate with respect to $t$ and group the terms:

$$B'(t) = 3(1-t)^2(P_1 - P_0) + 6t(1-t)(P_2 - P_1) + 3t^2(P_3 - P_2)$$

At the two ends only one term is left: $B'(0) = 3(P_1 - P_0)$ and $B'(1) = 3(P_3 - P_2)$.

**What we know:** $P_0 = (0, 0, 0)$, $P_3 = (4, 0, 2)$, $B'(0) = (6, 0, 0)$, $B'(1) = (0, 0, 3)$. **What we want:** $P_1 = ?$ and $P_2 = ?$

**The first control point (1 mark):**

$$\begin{aligned}
B'(0) &= 3(P_1 - P_0) &&\text{divide both sides by 3} \\
\tfrac13 B'(0) &= P_1 - P_0 &&\text{add } P_0 \text{ to both sides} \\
P_1 &= P_0 + \tfrac13 B'(0) &&\text{put the values in} \\
P_1 &= (0, 0, 0) + \tfrac13(6, 0, 0) &&\text{multiply} \\
P_1 &= (0, 0, 0) + (2, 0, 0) &&\text{add} \\
P_1 &= \mathbf{(2, 0, 0)}
\end{aligned}$$

**The second control point (1 mark):**

$$\begin{aligned}
B'(1) &= 3(P_3 - P_2) &&\text{divide both sides by 3} \\
\tfrac13 B'(1) &= P_3 - P_2 &&\text{add } P_2 \text{ to both sides} \\
P_2 + \tfrac13 B'(1) &= P_3 &&\text{subtract } \tfrac13 B'(1) \text{ from both sides} \\
P_2 &= P_3 - \tfrac13 B'(1) &&\text{put the values in} \\
P_2 &= (4, 0, 2) - \tfrac13(0, 0, 3) &&\text{multiply} \\
P_2 &= (4, 0, 2) - (0, 0, 1) &&\text{subtract} \\
P_2 &= \mathbf{(4, 0, 1)}
\end{aligned}$$

**The particle's own equations (1 mark).** Put the four points into $B(t)$ and collect the powers of $t$:

- position: $B(t) = (6t - 2t^3,\ 0,\ 3t^2 - t^3)$
- velocity: $B'(t) = (6 - 6t^2,\ 0,\ 6t - 3t^2)$

Check: the velocity is $(6, 0, 0)$ at $t = 0$ and $(0, 0, 3)$ at $t = 1$, as the question says.

**Revise:** [[computer-graphics/21-curves-3|Curves 3: The Cubic Bézier: Velocity and End Conditions]].

</details>

### (c)(ii) The position at t = ½
<!-- q: gap id="15f12c09" marks="3" answers="2.75|11/4;0;0.625|5/8" -->

A particle moves on the cubic Bézier curve with control points $P_0 = (0, 0, 0)$, $P_1 = (2, 0, 0)$, $P_2 = (4, 0, 1)$ and $P_3 = (4, 0, 2)$. Find the position of the particle at time $t = \tfrac12$. (3 marks)

$B(\tfrac12) = ($ ___ , ___ , ___ $)$

<details><summary>Solution</summary>

**Put $t = \tfrac12$ in the position equation (1 mark), then work it out (2 marks):**

$$\begin{aligned}
B(t) &= (1-t)^3P_0 + 3t(1-t)^2P_1 + 3t^2(1-t)P_2 + t^3P_3 &&\text{put } \tfrac12 \text{ in for } t \\
B(\tfrac12) &= \tfrac18P_0 + \tfrac38P_1 + \tfrac38P_2 + \tfrac18P_3 &&\text{take out } \tfrac18 \\
B(\tfrac12) &= \tfrac18(P_0 + 3P_1 + 3P_2 + P_3) &&\text{put the points in} \\
B(\tfrac12) &= \tfrac18[(0, 0, 0) + 3(2, 0, 0) + 3(4, 0, 1) + (4, 0, 2)] &&\text{multiply} \\
B(\tfrac12) &= \tfrac18[(0, 0, 0) + (6, 0, 0) + (12, 0, 3) + (4, 0, 2)] &&\text{add} \\
B(\tfrac12) &= \tfrac18(22, 0, 5) &&\text{divide by 8} \\
B(\tfrac12) &= \mathbf{(2.75, 0, 0.625)}
\end{aligned}$$

**Revise:** [[computer-graphics/21-curves-3|Curves 3]].

</details>

### (c)(iii) The first half as a Bézier curve
<!-- q: open id="d07e652d" marks="6" -->

A particle moves on the cubic Bézier curve $B(t)$ with control points $P_0 = (0, 0, 0)$, $P_1 = (2, 0, 0)$, $P_2 = (4, 0, 1)$ and $P_3 = (4, 0, 2)$. The "first half" of the curve is $B_1(t) = B(t/2)$. Express $B_1(t)$ as a degree-three Bézier curve by giving its four control points. (6 marks)

<details><summary>Solution</summary>

**The method (1 mark):** run de Casteljau at $t = \tfrac12$. Each new point is the midpoint of two neighbours in the row above:

$$\begin{aligned}
M &= \tfrac12(P_0 + P_1) &&\text{put the points in} \\
M &= \tfrac12[(0, 0, 0) + (2, 0, 0)] &&\text{add} \\
M &= \tfrac12(2, 0, 0) &&\text{multiply} \\
M &= (1, 0, 0)
\end{aligned}$$

**Do the same for every pair (3 marks):**

| Level | Points |
|---|---|
| 0 | $(0, 0, 0)$, $(2, 0, 0)$, $(4, 0, 1)$, $(4, 0, 2)$ |
| 1 | $(1, 0, 0)$, $(3, 0, 0.5)$, $(4, 0, 1.5)$ |
| 2 | $(2, 0, 0.25)$, $(3.5, 0, 1)$ |
| 3 | $(2.75, 0, 0.625)$ |

**Read the first point of each level (2 marks).** These are the control points of the first half:

$$Q_0 = (0, 0, 0),\quad Q_1 = (1, 0, 0),\quad Q_2 = (2, 0, 0.25),\quad Q_3 = (2.75, 0, 0.625)$$

Check: $Q_3$ is $B(\tfrac12)$, the end of the first half.

![The particle from the side, x across and z up: control points P0(0,0), P1(2,0), P2(4,1), P3(4,2); the first half, in green, has its own control points (0,0), Q1(1,0), Q2(2,0.25), Q3(2.75,0.625)](../../computer-graphics/images/ssg511-particle-2425.svg)

$y$ is 0 all the way, so this side view shows the whole path.

**Revise:** [[computer-graphics/22-curves-4|Curves 4: de Casteljau, Splitting and Drawing with Lines]].

</details>

## Question 2

### (a) Homogeneous transformations in 2D and 3D
<!-- q: open id="9e861b56" marks="5" -->

Explain, with appropriate illustration and derivation, the different types of homogeneous transformation that exist for both 2D and 3D. Is there any similarity or distinction? (5 marks)

<details><summary>Solution</summary>

**What homogeneous means (1 mark).** We add one extra number, 1, to every point: $(x, y)$ becomes $(x, y, 1)$ and $(x, y, z)$ becomes $(x, y, z, 1)$. With the extra 1, moving a point can also be written as a matrix multiplication, so every transformation has the same form, $p' = Mp$, and several can be multiplied into one matrix.

**The types, with the equations each matrix comes from (2 marks):**

| Type | 2D equations | 2D matrix | In 3D |
|---|---|---|---|
| **Translation** (move) | $x' = x + t_x$, $y' = y + t_y$ | $\begin{pmatrix}1&0&t_x\\0&1&t_y\\0&0&1\end{pmatrix}$ | add $z' = z + t_z$ |
| **Scaling** (resize) | $x' = s_xx$, $y' = s_yy$ | $\begin{pmatrix}s_x&0&0\\0&s_y&0\\0&0&1\end{pmatrix}$ | add $z' = s_zz$ |
| **Rotation** (turn) | $x' = x\cos\theta - y\sin\theta$, $y' = x\sin\theta + y\cos\theta$ | $\begin{pmatrix}\cos\theta&-\sin\theta&0\\\sin\theta&\cos\theta&0\\0&0&1\end{pmatrix}$ | one matrix for each axis: $R_x$, $R_y$, $R_z$ |
| **Reflection** (flip) | $x' = -x$, $y' = y$ | $\begin{pmatrix}-1&0&0\\0&1&0\\0&0&1\end{pmatrix}$ | flip across a plane |
| **Shear** (slant) | $x' = x + ky$, $y' = y$ | $\begin{pmatrix}1&k&0\\0&1&0\\0&0&1\end{pmatrix}$ | slant by one or two of the other coordinates |

![Five basic transforms of a small house shape: translate, scale, rotate, shear and reflect; grey is the original, blue is the result](../../computer-graphics/images/basic-transforms.svg)

**Where the rotation comes from.** A point at distance $r$ and angle $\alpha$ is $x = r\cos\alpha$, $y = r\sin\alpha$. Turn it by $\theta$:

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

### (b) The black spot on the sphere
<!-- q: open id="3462ee5a" marks="10" -->

Consider a circular track of radius 4 units, centred at the origin, with negligible width. The track is placed on the XZ plane. A sphere of unit radius is initially resting on the track with its centre on the +Z axis and a black spot on it at $(0, 0, 6)$. When pushed, the sphere rotates around its own axis (parallel to the Y axis) at a speed of 1° per minute, as well as along the track (a complete rotation around the track requires 6 hours). Assume all rotations are anticlockwise. Suppose an observer is present at $(3, 0, 7)$. Will the black spot be visible to the observer after the sphere rotates and slides for an hour and a half? Give a schematic illustration of the problem. (10 marks)

<details><summary>Solution</summary>

**Where the sphere starts (1 mark).** Its centre is on the $+Z$ axis, its radius is 1 and the spot is at $(0, 0, 6)$, so the centre is $(0, 0, 5)$. It touches the track at $(0, 0, 4)$.

**The two angles (2 marks).** An hour and a half is 90 minutes. About its own axis:

$$\begin{aligned}
\text{angle} &= \text{speed} \times \text{time} &&\text{put the values in} \\
\text{angle} &= 1 \times 90 &&\text{multiply} \\
\text{angle} &= 90°
\end{aligned}$$

Along the track, one full turn is 360° in 6 hours, which is 360 minutes:

$$\begin{aligned}
\text{angle} &= \frac{360}{\text{time for one turn}} \times \text{time} &&\text{put the values in} \\
\text{angle} &= \frac{360}{360} \times 90 &&\text{divide} \\
\text{angle} &= 1 \times 90 &&\text{multiply} \\
\text{angle} &= 90°
\end{aligned}$$

**The transformations, in order (2 marks).** With column vectors:

1. Turn the sphere 90° about its own axis. The axis passes through $(0, 0, 5)$, not the origin, so move the centre to the origin, turn, and move it back: $T(0, 0, 5)\,R_y(90°)\,T(0, 0, -5)$.
2. Take the sphere 90° round the track, which is a turn about the Y axis through the origin: $R_y(90°)$.

$$M = R_y(90°)\;T(0, 0, 5)\;R_y(90°)\;T(0, 0, -5)$$

**Where the spot ends (2 marks).** $R_y(90°)$ sends $(x, y, z)$ to $(z, y, -x)$, because $\cos90° = 0$ and $\sin90° = 1$. Follow the spot and the centre, one matrix at a time from the right:

| Step | Spot | Centre |
|---|---|---|
| start | $(0, 0, 6)$ | $(0, 0, 5)$ |
| $T(0, 0, -5)$ | $(0, 0, 1)$ | $(0, 0, 0)$ |
| $R_y(90°)$ | $(1, 0, 0)$ | $(0, 0, 0)$ |
| $T(0, 0, 5)$ | $(1, 0, 5)$ | $(0, 0, 5)$ |
| $R_y(90°)$ | $\mathbf{(5, 0, -1)}$ | $\mathbf{(5, 0, 0)}$ |

**Can the observer see it? (2 marks)** Call the spot $S$, the centre $C$ and the observer $O$. The arrow $S - C$ points straight out of the sphere at the spot. The spot is visible only if the arrow to the observer, $O - S$, points outwards too, so their dot product must be positive.

$$\begin{aligned}
S - C &= (5, 0, -1) - (5, 0, 0) &&\text{subtract} \\
S - C &= (0, 0, -1)
\end{aligned}$$

$$\begin{aligned}
O - S &= (3, 0, 7) - (5, 0, -1) &&\text{subtract} \\
O - S &= (-2, 0, 8)
\end{aligned}$$

$$\begin{aligned}
(O - S) \cdot (S - C) &= (-2, 0, 8) \cdot (0, 0, -1) &&\text{multiply the matching parts} \\
(O - S) \cdot (S - C) &= 0 + 0 - 8 &&\text{add} \\
(O - S) \cdot (S - C) &= \mathbf{-8}
\end{aligned}$$

It is negative, so the spot is on the far side. **No, the black spot is not visible to the observer.**

**The schematic (1 mark):**

![The track seen from above, x to the right and z down the page: a circle of radius 4 about the origin. The sphere starts centred at (0, 0, 5) with its spot at (0, 0, 6); after 90 minutes it is centred at (5, 0, 0) with the spot at (5, 0, -1), on the far side from the observer at (3, 0, 7)](../../computer-graphics/images/ssg511-sphere.svg)

**What to check in your drawing:**

- The track has radius 4, and the sphere's centre is 5 from the origin.
- The spot is at $(0, 0, 6)$ before and $(5, 0, -1)$ after.
- The line from the observer to the spot passes through the sphere.

If you took the 1° per minute as the sphere's whole turn, so that going round the track does not turn it any more, the spot ends at $(6, 0, 0)$. The dot product is then $-3$, so the answer is still no.

**Revise:** [[computer-graphics/17-2d-and-3d-transformations-2|2D and 3D Transformations 2]] (rotation about an axis that misses the origin), [[computer-graphics/24-visible-surface-detection|Visible Surface Detection]].

</details>

## Question 3
<!-- q: open id="a4370ca7" marks="15" -->

Figure (a) shows an object, the rectangle ABCD with length 2 units and height 1 unit, in its local coordinates. This object is used to define the chimney of the house in Figure (b), in the world coordinate scene. What transformations are required to achieve the new object vertices A′B′C′D′, and in what order should they be performed? Write down the product of the individual transformation matrices. (15 marks)

![Left, (a): the rectangle A(2,0), B(2,1), C(0,1), D(0,0), 2 long and 1 high. Right, (b): a house whose chimney is the square A'B'C'D' of side 1, with D' at (5, 5) on the roof](../../computer-graphics/images/ssg511-chimney-question.svg)

<details><summary>Solution</summary>

**Compare the two shapes (3 marks).** Both are upright, so there is no rotation.

| | Before | After |
|---|---|---|
| Length (along $x$) | 2 | 1 |
| Height (along $y$) | 1 | 1 |
| Corner D | $(0, 0)$ | $(5, 5)$ |

**First, scale (3 marks).** The scale factor is the new size over the old size:

$$\begin{aligned}
s_x &= \frac{\text{new length}}{\text{old length}} &&\text{put the values in} \\
s_x &= \frac12
\end{aligned}$$

$$\begin{aligned}
s_y &= \frac{\text{new height}}{\text{old height}} &&\text{put the values in} \\
s_y &= \frac11 &&\text{divide} \\
s_y &= 1
\end{aligned}$$

So the first transformation is $S(\tfrac12, 1)$. D is at the origin, so scaling leaves it there.

**Second, translate (2 marks).** D must go from $(0, 0)$ to $(5, 5)$, so the second transformation is $T(5, 5)$.

**The order matters (2 marks).** Scale first, translate second. If you translate first, the scaling also halves the distance from the origin, and D lands at $(2.5, 5)$, off the roof.

**The product (3 marks).** With column vectors, the first transformation is written on the right:

$$\begin{aligned}
M &= T(5, 5)\;S(\tfrac12, 1) &&\text{write the matrices} \\
M &= \begin{pmatrix}1&0&5\\0&1&5\\0&0&1\end{pmatrix}\begin{pmatrix}\tfrac12&0&0\\0&1&0\\0&0&1\end{pmatrix} &&\text{multiply} \\
M &= \begin{pmatrix}\tfrac12&0&5\\0&1&5\\0&0&1\end{pmatrix}
\end{aligned}$$

**Check all four corners (2 marks).** The matrix says $x' = \tfrac12x + 5$ and $y' = y + 5$:

| Corner | Before | $x' = \tfrac12x + 5$ | $y' = y + 5$ | After |
|---|---|---|---|---|
| A | $(2, 0)$ | $1 + 5 = 6$ | $0 + 5 = 5$ | A′ $(6, 5)$ |
| B | $(2, 1)$ | $1 + 5 = 6$ | $1 + 5 = 6$ | B′ $(6, 6)$ |
| C | $(0, 1)$ | $0 + 5 = 5$ | $1 + 5 = 6$ | C′ $(5, 6)$ |
| D | $(0, 0)$ | $0 + 5 = 5$ | $0 + 5 = 5$ | D′ $(5, 5)$ |

![The rectangle, 2 by 1 at the origin in grey, is first scaled to a 1 by 1 square at the origin in orange, then translated by (5, 5) to the chimney A'(6,5), B'(6,6), C'(5,6), D'(5,5) in blue](../../computer-graphics/images/ssg511-chimney.svg)

**Revise:** [[computer-graphics/14-2d-and-3d-transformations-1|2D and 3D Transformations 1]] (composing transformations).

</details>

## Question 4

### (a) Cohen–Sutherland
<!-- q: open id="90ee8c15" marks="6" -->

Give a detailed description of how Cohen–Sutherland can be used to clip a straight-line segment against a rectangle. (6 marks)

<details><summary>Solution</summary>

1. **Give each end point a region code (2 marks).** The code has 4 bits, in the order Top, Bottom, Right, Left. Top is 1 if $y > y_{max}$, Bottom is 1 if $y < y_{min}$, Right is 1 if $x > x_{max}$, Left is 1 if $x < x_{min}$. A point inside the window has the code 0000.
2. **Accept (1 mark).** If both codes are 0000, both ends are inside. Keep the whole line.
3. **Reject (1 mark).** AND the two codes. If the answer is not 0000, both ends are outside on the same side. Throw the whole line away.
4. **Otherwise, cut (2 marks).** Take an end point that is outside and one of its 1 bits. Move the point to where the line meets that edge. For a left or right edge, $x$ is the edge and $y = y_1 + m(x - x_1)$. For a top or bottom edge, $y$ is the edge and $x = x_1 + \dfrac{y - y_1}{m}$. Work out its new code and go back to step 2, until the line is accepted or rejected.

![The three classes of line against the window x from 2 to 8, y from 2 to 6. The line from (3, 3) to (6, 5) has both ends inside, code 0000, so it is drawn as is. The line from (0, 0) to (1, 5) has both ends beyond the left edge, so it is rejected at once. The line from (0, 4) to (6, 8) has its ends out on different sides, so it needs clipping](../../computer-graphics/images/sweep-clip-classes.svg)

**Revise:** [[computer-graphics/15-clipping-1|Clipping 1]].

</details>

### (b) Two lines against a window
<!-- q: open id="f7a740bc" marks="6" -->

Apply the Cohen–Sutherland algorithm to clip two lines, $P_1(3, 3)$ to $P_2(5, 2)$ and $P_3(1, 3)$ to $P_4(5, 2)$, against a window $A(2, 2)$, $B(4, 2)$, $C(4, 4)$ and $D(2, 4)$. (6 marks)

<details><summary>Solution</summary>

**The window:** $x_{min} = 2$, $x_{max} = 4$, $y_{min} = 2$, $y_{max} = 4$.

**The codes (2 marks),** in the order Top, Bottom, Right, Left. A point *on* an edge counts as inside, so $y = 2$ is not below the window.

| Line | First end | Second end | AND | Decision |
|---|---|---|---|---|
| $P_1P_2$ | $(3, 3)$: 0000 | $(5, 2)$: 0010 | 0000 | cut |
| $P_3P_4$ | $(1, 3)$: 0001 | $(5, 2)$: 0010 | 0000 | cut |

**Clip $P_1P_2$ (2 marks).** $P_2$ is out on the right. First the slope:

$$\begin{aligned}
m &= \frac{y_2 - y_1}{x_2 - x_1} &&\text{put the values in} \\
m &= \frac{2 - 3}{5 - 3} &&\text{subtract} \\
m &= -\frac12
\end{aligned}$$

Then the height where the line meets the right edge, $x = 4$:

$$\begin{aligned}
y &= y_1 + m(x - x_1) &&\text{put the values in} \\
y &= 3 - \tfrac12(4 - 3) &&\text{subtract in the bracket} \\
y &= 3 - \tfrac12(1) &&\text{multiply} \\
y &= 3 - 0.5 &&\text{subtract} \\
y &= 2.5
\end{aligned}$$

$(4, 2.5)$ has the code 0000, so accept. Kept: **$(3, 3)$ to $(4, 2.5)$**.

**Clip $P_3P_4$ (2 marks).** Both ends are out, so there are two cuts.

$$\begin{aligned}
m &= \frac{y_4 - y_3}{x_4 - x_3} &&\text{put the values in} \\
m &= \frac{2 - 3}{5 - 1} &&\text{subtract} \\
m &= -\frac14
\end{aligned}$$

Left edge, $x = 2$:

$$\begin{aligned}
y &= y_3 + m(x - x_3) &&\text{put the values in} \\
y &= 3 - \tfrac14(2 - 1) &&\text{subtract in the bracket} \\
y &= 3 - \tfrac14(1) &&\text{multiply} \\
y &= 3 - 0.25 &&\text{subtract} \\
y &= 2.75
\end{aligned}$$

Right edge, $x = 4$:

$$\begin{aligned}
y &= y_3 + m(x - x_3) &&\text{put the values in} \\
y &= 3 - \tfrac14(4 - 1) &&\text{subtract in the bracket} \\
y &= 3 - \tfrac14(3) &&\text{multiply} \\
y &= 3 - 0.75 &&\text{subtract} \\
y &= 2.25
\end{aligned}$$

Both new points have the code 0000, so accept. Kept: **$(2, 2.75)$ to $(4, 2.25)$**.

![The window from (2,2) to (4,4) with two dashed lines; the kept parts in green: P1P2 from (3,3) to (4,2.5), and P3P4 from (2,2.75) to (4,2.25)](../../computer-graphics/images/ssg511-clip-2425.svg)

**Revise:** [[computer-graphics/15-clipping-1|Clipping 1]].

</details>

### (c) A curve through two points with given slopes
<!-- q: open id="3462cd89" marks="3" -->

Find a formula for a Bézier curve that goes through the point $(1, 3)$ with a slope of $-2$ and through the point $(5, 3)$ with a slope of $-1$. Sketch the curve. (3 marks)

<details><summary>Solution</summary>

**The control points (1 mark).** Use a cubic, with $P_0 = (1, 3)$ and $P_3 = (5, 3)$. A curve leaves $P_0$ towards $P_1$ and reaches $P_3$ from $P_2$. So $P_1$ must be on the line of slope $-2$ through $P_0$, and $P_2$ on the line of slope $-1$ through $P_3$. How far along is our choice; take 1 unit in $x$.

$$\begin{aligned}
P_1 &= P_0 + 1(1, -2) &&\text{put the point in} \\
P_1 &= (1, 3) + (1, -2) &&\text{add} \\
P_1 &= (2, 1)
\end{aligned}$$

$$\begin{aligned}
P_2 &= P_3 - 1(1, -1) &&\text{put the point in} \\
P_2 &= (5, 3) - (1, -1) &&\text{subtract} \\
P_2 &= (4, 4)
\end{aligned}$$

**The formula (1 mark):**

$$B(t) = (1-t)^3(1, 3) + 3t(1-t)^2(2, 1) + 3t^2(1-t)(4, 4) + t^3(5, 3),\qquad 0 \le t \le 1$$

Multiplied out, this is $x = 1 + 3t + 3t^2 - 2t^3$ and $y = 3 - 6t + 15t^2 - 9t^3$. Halfway along, $B(\tfrac12) = (3, 2.625)$.

**The sketch (1 mark):**

![The cubic Bezier with control points P0(1,3), P1(2,1), P2(4,4), P3(5,3): it leaves P0 going down towards P1 with slope -2, passes (3, 2.625), and comes down into P3 from P2 with slope -1](../../computer-graphics/images/ssg511-slope-curve.svg)

**What to check in your drawing:**

- The curve starts at $(1, 3)$ going steeply down, and ends at $(5, 3)$ also going down.
- To do both, it must dip first and then rise above $y = 3$ before the end.
- If you chose other distances, your curve is different and still correct, as long as both slopes are right.

**Revise:** [[computer-graphics/21-curves-3|Curves 3]] (a curve through two points with given slopes).

</details>

## Question 5
<!-- q: open id="d1645e8c" marks="15" -->

**Do this question at a computer, not on paper.** Write a code to implement Bresenham's algorithm in OpenGL using Code::Blocks. The program should be tested on a relevant software platform. (In the exam, the program was submitted on a USB drive.) (15 marks)

<details><summary>Solution</summary>

**Set up the project (2 marks).** In Code::Blocks choose File → New → Project → **GLUT project** and select C++. GLUT is the small library that opens a window for OpenGL to draw in. The project must link three libraries: on Windows `freeglut`, `opengl32` and `glu32`; on Linux `glut`, `GLU` and `GL`. Replace everything in `main.cpp` with this:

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

**The algorithm (7 marks):** whole numbers only, one loop for gentle slopes and one for steep ones, and $s_x$, $s_y$ for the direction.

**The drawing (3 marks):** `gluOrtho2D` sets the grid, `glBegin(GL_POINTS)` with `glVertex2i` draws one point for each pixel, and `glFlush` sends them to the screen.

**The tests (3 marks).** Press F9 to build and run, type the numbers, and compare the printed pixels with these:

1. Gentle, `2 3 12 8`: (2, 3), (3, 4), (4, 4), (5, 5), (6, 5), (7, 6), (8, 6), (9, 7), (10, 7), (11, 8), (12, 8)
2. Steep, `3 2 6 12`: (3, 2), (3, 3), (4, 4), (4, 5), (4, 6), (5, 7), (5, 8), (5, 9), (5, 10), (6, 11), (6, 12)
3. Falling, `2 9 10 5`: (2, 9), (3, 8), (4, 8), (5, 7), (6, 7), (7, 6), (8, 6), (9, 5), (10, 5)

Each list ends on the end point you typed, with no gaps. For the first test the window should show this pattern of squares, without the red line:

![The window the program should show for the line from (2,3) to (12,8): one square pixel in each column from x = 2 to 12, rising to the end point](../../computer-graphics/images/ssg511-opengl-2425.svg)

**Revise:** [[computer-graphics/06-line-drawing-and-antialiasing-4|Line Drawing 4]] (the integer-only program for every slope).

</details>

## About this mock exam

These are the questions and marks of the 2024/2025 SSG 511 paper, with its three figures drawn again. The paper printed the first half of the curve as $B_1(t) = B(1/2)$, which is a single point, so it is written here as $B(t/2)$. `scripts/diagrams/ssg511_mocks.py` works every number out again and draws the pictures.
