---
id: 1dbdeb72-ad7d-434a-b082-4cc8aae816fb
kind: exam
minutes: 120
choose: 4
---

# SSG 511 Mock Exam 5

A second full practice paper in the format of the 2025/26 SSG 511 exam, with new questions. Take it after Mocks 1 to 4, closed book, on paper, with a calculator and graph paper, in one go.

**Instructions:** answer **Question 1 and any other three** questions. Question 1 carries 35 marks and the others 10 each, so the paper is out of 65 marks. Time allowed: **2 hours**. Draw neat diagrams where a question asks for one. The worked answers and marking scheme open after you submit; mark your own long answers against them honestly. (The app counts your best four questions, so answer Question 1: it is worth the most.)

## Question 1

### (a) The frame buffer
<!-- q: open id="a75097f7" marks="5" -->

Explain what a raster-scan display and a frame buffer are, and what the refresh rate means. A screen is $1280 \times 1024$ pixels with 24 bits per pixel and refreshes at 60 Hz. How many bytes does its frame buffer need, how many pixels must be sent to the screen each second, and how long does one frame last? (5 marks)

<details><summary>Solution</summary>

**The ideas (2 marks).**

- A **raster-scan display** draws the picture as rows of pixels, top to bottom, one row after another, the way you read a page.
- The **frame buffer** is the memory that holds one colour value for every pixel. The display reads it row by row and lights the screen to match.
- The **refresh rate** is how many times per second the whole screen is redrawn from the frame buffer. Too low, and the picture flickers.

**The numbers (3 marks, 1 each).**

1. Memory: $1280 \times 1024 \times 24 \div 8 = 3{,}932{,}160$ bytes, which is exactly 3.75 MiB ($3{,}932{,}160 \div 2^{20}$).
2. Pixels per second: $1280 \times 1024 \times 60 = 78{,}643{,}200$.
3. One frame: $1000 \div 60 \approx 16.67$ ms.

**Revise:** [[computer-graphics/02-graphics-systems-and-display-hardware|Graphics Systems and Display Hardware]].

</details>

### (b) The midpoint circle algorithm
<!-- q: open id="9b3d7d8d" marks="15" -->

Explain eight-way symmetry and state the midpoint circle algorithm: its decision parameter, start value and the two updates. Then use it to draw a circle of radius $r = 11$ centred at $(3, 4)$: construct the table for the first octant, give the octant's pixels on the real centre, plot them, and list the eight pixels that come from the octant point $(7, 8)$. (15 marks)

<details><summary>Solution</summary>

**Eight-way symmetry (2 marks).** A circle centred at the origin looks the same when you swap $x$ and $y$ or change their signs. So one point $(x, y)$ gives eight: $(\pm x, \pm y)$ and $(\pm y, \pm x)$. Compute only the octant from $(0, r)$ to the line $y = x$, and mirror the rest. Do it about the origin, then add the centre.

**The algorithm (5 marks).**

1. **Choice (1 mark).** Start at $(0, r)$. Each step $x$ goes up by 1, and you choose between E $= (x_k + 1, y_k)$ and SE $= (x_k + 1, y_k - 1)$.
2. **Decision parameter (1 mark).** $p_k = (x_k + 1)^2 + (y_k - \tfrac12)^2 - r^2$, the circle function at the midpoint between E and SE. $p_k < 0$: the midpoint is inside, choose E. $p_k \ge 0$: choose SE.
3. **Start (1 mark).** $p_0 = \tfrac54 - r$, used as $p_0 = 1 - r$ for whole-number $r$.
4. **Updates (2 marks).** With the *new* $x$ and $y$: $p_{k+1} = p_k + 2x_{k+1} + 1$ after E, and $p_{k+1} = p_k + 2x_{k+1} + 1 - 2y_{k+1}$ after SE.

**The table (4 marks).** $p_0 = 1 - 11 = -10$.

| $k$ | $p_k$ | Choice | Next $(x, y)$ | $p_{k+1}$ |
|---|---|---|---|---|
| start | | | (0, 11) | |
| 0 | −10 | E | (1, 11) | −10 + 2(1) + 1 = −7 |
| 1 | −7 | E | (2, 11) | −7 + 2(2) + 1 = −2 |
| 2 | −2 | E | (3, 11) | −2 + 2(3) + 1 = 5 |
| 3 | 5 | SE | (4, 10) | 5 + 2(4) + 1 − 2(10) = −6 |
| 4 | −6 | E | (5, 10) | −6 + 2(5) + 1 = 5 |
| 5 | 5 | SE | (6, 9) | 5 + 2(6) + 1 − 2(9) = 0 |
| 6 | 0 | SE | (7, 8) | 0 + 2(7) + 1 − 2(8) = −1 |
| 7 | −1 | E | (8, 8) | −1 + 2(8) + 1 = 16 |

Stop at $(8, 8)$ because $x = y$.

**On the real centre (2 marks).** Add $(3, 4)$ to each: $(3,15), (4,15), (5,15), (6,15), (7,14), (8,14), (9,13), (10,12), (11,12)$.

**The plot (1 mark).**

![The first octant of the midpoint circle with radius 11 about the origin, from (0,11) to (8,8): the pixels in blue, each showing the p that chose it; y drops on the pixels outlined in orange](../../computer-graphics/images/paper-m3-circle-r11.svg)

**The eight from $(7, 8)$ (1 mark).** $(\pm7, \pm8)$ and $(\pm8, \pm7)$, each plus $(3, 4)$: $(10,12), (11,11), (-4,12), (-5,11), (10,-4), (11,-3), (-4,-4), (-5,-3)$.

**What to check in your drawing:**

- Nine pixels from $(0, 11)$ to $(8, 8)$ (or the same shifted by $(3, 4)$), one in every column.
- $y$ drops exactly three times, at $x = 4$, 6 and 7, the steps where $p \ge 0$.
- The last pixel sits on the line $y = x$.

**Revise:** [[computer-graphics/09-circle-drawing|Circle Drawing]].

</details>

### (c)(i) A cubic Bézier: position and velocity
<!-- q: open id="841da8c3" marks="6" -->

A cubic Bézier curve has control points $P_0 = (0,0)$, $P_1 = (1,4)$, $P_2 = (5,4)$ and $P_3 = (6,0)$. Write $x(t)$ and $y(t)$ as polynomials in $t$, find the velocity $B'(t)$, and show that $B'(0) = 3(P_1 - P_0)$ and $B'(1) = 3(P_3 - P_2)$. (6 marks)

<details><summary>Solution</summary>

**Position (3 marks).** $B(t) = (1-t)^3P_0 + 3t(1-t)^2P_1 + 3t^2(1-t)P_2 + t^3P_3$. Since $P_0 = (0,0)$ its term is zero.

- $x(t) = 3t(1-t)^2 + 15t^2(1-t) + 6t^3 = 3t + 9t^2 - 6t^3$.
- $y(t) = 12t(1-t)^2 + 12t^2(1-t) = 12t(1-t) = 12t - 12t^2$.

**Velocity (2 marks).** Differentiate each: $B'(t) = (3 + 18t - 18t^2,\ 12 - 24t)$.

**The end velocities (1 mark).** $B'(0) = (3, 12)$ and $3(P_1 - P_0) = 3(1, 4) = (3, 12)$. $B'(1) = (3, -12)$ and $3(P_3 - P_2) = 3(1, -4) = (3, -12)$. Both match.

**Revise:** [[computer-graphics/21-curves-3|Curves 3: The Cubic Bézier: Velocity and End Conditions]].

</details>

### (c)(ii) The point at t = ¼
<!-- q: gap id="1bfdfe75" marks="3" answers="1.21875|39/32|1.219;2.25|9/4" -->

A cubic Bézier curve has control points $P_0 = (0,0)$, $P_1 = (1,4)$, $P_2 = (5,4)$ and $P_3 = (6,0)$. Use de Casteljau's algorithm to find $B(\tfrac14)$. (3 marks)

$B(\tfrac14) = ($ ___ , ___ $)$

<details><summary>Solution</summary>

Each new point is $\tfrac34$ of the first neighbour plus $\tfrac14$ of the second.

| Level | Points |
|---|---|
| 0 | (0,0), (1,4), (5,4), (6,0) |
| 1 | (0.25,1), (2,4), (5.25,3) |
| 2 | (0.6875,1.75), (2.8125,3.75) |
| 3 | (1.21875,2.25) |

So $B(\tfrac14) = (1.21875,\ 2.25)$. Check with (c)(i): $x(\tfrac14) = \tfrac34 + \tfrac9{16} - \tfrac6{64} = 1.21875$ and $y(\tfrac14) = 3 - \tfrac34 = 2.25$.

**Revise:** [[computer-graphics/22-curves-4|Curves 4: de Casteljau, Splitting and Drawing with Lines]].

</details>

### (c)(iii) The top of the curve
<!-- q: sketch id="138517df" marks="6" -->

For the cubic Bézier curve with control points $P_0 = (0,0)$, $P_1 = (1,4)$, $P_2 = (5,4)$ and $P_3 = (6,0)$, where $y(t) = 12t - 12t^2$ and $B'(t) = (3 + 18t - 18t^2,\ 12 - 24t)$: find the value of $t$ where the curve is highest, the point there, and the velocity there. Then sketch the curve with its control polygon. (6 marks)

<details><summary>Solution</summary>

**Highest point (3 marks).** The top is where the $y$-velocity is zero: $12 - 24t = 0$, so $t = \tfrac12$. Then $B(\tfrac12) = \frac{P_0 + 3P_1 + 3P_2 + P_3}{8} = \frac{(0 + 3 + 15 + 6,\ 0 + 12 + 12 + 0)}{8} = (3, 3)$.

**Velocity there (1 mark).** $B'(\tfrac12) = (3 + 9 - 4.5,\ 0) = (7.5,\ 0)$: moving straight to the right, as you'd expect at the top.

**The sketch (2 marks).**

![The cubic with control points P0(0,0), P1(1,4), P2(5,4), P3(6,0): it rises from P0 towards P1, is level at its top B(1/2) = (3, 3), and comes down into P3 from P2; B(1/4) = (1.22, 2.25) is marked](../../computer-graphics/images/paper-m3-q1c-curve.svg)

**What to check in your drawing:**

- The curve starts at $P_0$ and ends at $P_3$, but does not pass through $P_1$ or $P_2$.
- It leaves $P_0$ heading towards $P_1$ and arrives at $P_3$ coming from $P_2$.
- Its top is at $(3, 3)$, below the control polygon's top edge at $y = 4$, and the curve is symmetric about $x = 3$.

**Revise:** [[computer-graphics/21-curves-3|Curves 3]].

</details>

## Question 2

A triangle has vertices $A(2,2)$, $B(4,2)$ and $C(2,3)$. Points are row vectors $[x\ y\ 1]$, multiplied on the right by the matrix. The triangle is first rotated 90° anticlockwise about the point $(2,2)$, and then scaled by 2 in the $x$ direction only, about the origin.

### (a) The composite matrix
<!-- q: open id="a4c300c0" marks="5" -->

Write down the matrices for each step in the right order for row vectors, and multiply them into one matrix. (5 marks)

<details><summary>Solution</summary>

**The steps (2 marks).** Rotating about $(2,2)$ is: translate $(2,2)$ to the origin, rotate, translate back. Then scale. With row vectors the first step is on the **left**:

$$M = T(-2,-2)\;R(90°)\;T(2,2)\;S(2,1)$$

**The matrices (1 mark).**

$$T(-2,-2) = \begin{pmatrix}1&0&0\\0&1&0\\-2&-2&1\end{pmatrix},\ R(90°) = \begin{pmatrix}0&1&0\\-1&0&0\\0&0&1\end{pmatrix},\ T(2,2) = \begin{pmatrix}1&0&0\\0&1&0\\2&2&1\end{pmatrix},\ S(2,1) = \begin{pmatrix}2&0&0\\0&1&0\\0&0&1\end{pmatrix}$$

**The product (2 marks).** $T(-2,-2)R(90°) = \begin{pmatrix}0&1&0\\-1&0&0\\2&-2&1\end{pmatrix}$; times $T(2,2)$ gives $\begin{pmatrix}0&1&0\\-1&0&0\\4&0&1\end{pmatrix}$; times $S(2,1)$ doubles the first column:

$$M = \begin{pmatrix}0&1&0\\-2&0&0\\8&0&1\end{pmatrix}$$

**Revise:** [[computer-graphics/14-2d-and-3d-transformations-1|2D and 3D Transformations 1]] (rotation about a pivot).

</details>

### (b) The image
<!-- q: sketch id="846c01bf" marks="3" -->

Apply the matrix $M = \begin{pmatrix}0&1&0\\-2&0&0\\8&0&1\end{pmatrix}$ (row vectors) to the triangle $A(2,2)$, $B(4,2)$, $C(2,3)$, and draw the triangle and its image on one grid. (3 marks)

<details><summary>Solution</summary>

$[x\ y\ 1]M = (8 - 2y,\ x)$.

- $A'= (8 - 4,\ 2) = (4, 2)$
- $B' = (8 - 4,\ 4) = (4, 4)$
- $C' = (8 - 6,\ 2) = (2, 2)$

![The triangle A(2,2), B(4,2), C(2,3), dashed grey, and its image in green after a 90 degree anticlockwise turn about (2,2) and then doubling x: A'(4,2), B'(4,4), C'(2,2)](../../computer-graphics/images/paper-m3-q2-composite.svg)

**What to check in your drawing:**

- The image corners are $(4,2)$, $(4,4)$ and $(2,2)$, labelled $A'$, $B'$, $C'$.
- The side $AB$ (along $x$) has turned to point up, and the side $AC$ (1 unit up) now runs 2 units left, because of the doubling.

**Revise:** [[computer-graphics/14-2d-and-3d-transformations-1|2D and 3D Transformations 1]].

</details>

### (c) The pivot check
<!-- q: open id="d0bbbeba" marks="2" -->

When you rotate a shape about a point $P$ that isn't the origin, why do you translate before and after the rotation, and what quick check tells you the order of your matrices is right? (2 marks)

<details><summary>Solution</summary>

- **Why (1 mark).** The rotation matrix always turns about the origin. Moving $P$ to the origin first, then moving it back, makes the turn happen about $P$ instead.
- **The check (1 mark).** The pivot must not move under the rotation. Here $A = (2,2)$ is the pivot, so after the rotation it is still $(2,2)$; the scaling then sends it to $(4,2)$, which is what $M$ gives. If the pivot moves during the rotation, the order is wrong.

**Revise:** [[computer-graphics/14-2d-and-3d-transformations-1|2D and 3D Transformations 1]] (the pivot check).

</details>

## Question 3
<!-- q: open id="54932d1c" marks="10" -->

Describe the three terms of the Blinn–Phong lighting model and the halfway vector, and explain the difference between flat, Gouraud and Phong shading, saying why Gouraud shading can lose a highlight. At a point on a surface the unit normal is $N = (0,0,1)$, the unit vector to the light is $L = (0, 0.6, 0.8)$ and the unit vector to the viewer is $V = (0,0,1)$. With diffuse coefficient $k_d = 0.7$, specular coefficient $k_s = 0.3$, shininess 8, a light of intensity 1 and no ambient light, find the halfway vector $H$ and the intensity $I = k_d\,(N \cdot L) + k_s\,(N \cdot H)^8$. (10 marks)

<details><summary>Solution</summary>

**The three terms (3 marks).**

1. **Ambient:** a constant amount of light, so faces turned away from every light aren't pitch black.
2. **Diffuse (Lambert):** $k_d \max(0, N \cdot L)$. A matte surface is brightest when it faces the light and darkens as it turns away. It doesn't depend on where the viewer stands.
3. **Specular:** the shiny highlight. Blinn–Phong uses $k_s (N \cdot H)^{n}$, where $n$ is the shininess: a bigger $n$ gives a smaller, sharper highlight.

**The halfway vector (1 mark).** $H = \frac{L + V}{\|L + V\|}$, halfway between the light and viewer directions. The highlight is strongest when $H$ lines up with $N$. It's cheaper than Phong's reflection vector and behaves better at grazing angles.

**Flat, Gouraud and Phong shading (2 marks).** They differ in *where* the lighting is worked out. Flat: once per triangle, so faces look faceted. Gouraud: at the vertices, with the colours interpolated across the triangle. Phong: at every pixel (fragment), with the normals interpolated. **Gouraud can lose a highlight** that falls in the middle of a large triangle, because the lighting was never computed there, only at the corners.

**The numbers (4 marks).**

1. $L + V = (0, 0.6, 1.8)$, with length $\sqrt{0.36 + 3.24} = \sqrt{3.6} \approx 1.897$. So $H \approx (0,\ 0.316,\ 0.949)$. (1 mark)
2. $N \cdot L = 0.8$, so diffuse $= 0.7 \times 0.8 = 0.56$. (1 mark)
3. $N \cdot H \approx 0.949$, and $0.949^8 \approx 0.656$, so specular $= 0.3 \times 0.656 \approx 0.197$. (1 mark)
4. $I \approx 0.56 + 0.197 = 0.757$. (1 mark)

**Revise:** [[computer-graphics/30-shading-and-lighting|Shading and Lighting]], [[computer-graphics/13-vectors-in-graphics-3|Vectors in Graphics 3: Lighting, Normals and the Camera]].

</details>

## Question 4
<!-- q: open id="b3424810" marks="10" -->

Explain how to rotate a 3D object about an axis that doesn't pass through the origin. Using column vectors ($p' = Mp$) and $4 \times 4$ homogeneous matrices, find the single matrix that rotates points by 90° anticlockwise (looking down from $+z$) about the line through $(1, 2, 0)$ parallel to the $z$-axis. Use it to find the image of $P(3, 2, 1)$, and show that the point $(1, 2, 5)$ doesn't move. Say what extra steps are needed when the axis isn't parallel to a coordinate axis. (10 marks)

<details><summary>Solution</summary>

**The method (2 marks).** Move the axis onto the matching coordinate axis, rotate about that, then move it back: $M = T(1,2,0)\,R_z(90°)\,T(-1,-2,0)$. With column vectors the rightmost matrix acts first.

**The matrices (2 marks).**

$$T(1,2,0) = \begin{pmatrix}1&0&0&1\\0&1&0&2\\0&0&1&0\\0&0&0&1\end{pmatrix},\ R_z(90°) = \begin{pmatrix}0&-1&0&0\\1&0&0&0\\0&0&1&0\\0&0&0&1\end{pmatrix},\ T(-1,-2,0) = \begin{pmatrix}1&0&0&-1\\0&1&0&-2\\0&0&1&0\\0&0&0&1\end{pmatrix}$$

**The product (2 marks).**

$$M = \begin{pmatrix}0&-1&0&3\\1&0&0&1\\0&0&1&0\\0&0&0&1\end{pmatrix}$$

**The image of $P$ (1 mark).** $M(3,2,1,1)^T = (-2 + 3,\ 3 + 1,\ 1,\ 1)^T$, so $P' = (1, 4, 1)$. By hand: relative to the axis $P$ is $(2, 0)$ across; turned 90° it is $(0, 2)$; add back $(1, 2)$ to get $(1, 4)$, with $z = 1$ unchanged.

**A point on the axis (1 mark).** $M(1,2,5,1)^T = (-2 + 3,\ 1 + 1,\ 5,\ 1)^T = (1, 2, 5)$. It stays put, as every point on the axis must.

**A slanted axis (2 marks).** First translate a point of the axis to the origin, then rotate the axis onto a coordinate axis (for example onto $z$, with one rotation about $x$ and one about $y$), rotate by the angle, then undo the alignment rotations and the translation in reverse order.

**Revise:** [[computer-graphics/17-2d-and-3d-transformations-2|2D and 3D Transformations 2]] (rotation about an arbitrary axis).

</details>

## Question 5

### (a) Cohen–Sutherland
<!-- q: open id="7ea4d666" marks="6" -->

Describe the Cohen–Sutherland line-clipping algorithm: the region codes, the trivial accept and reject tests, and what it does with a line that neither test settles. (6 marks)

<details><summary>Solution</summary>

1. **Region codes (2 marks).** The window's edges, extended, split the plane into 9 regions. Each end point gets a 4-bit code in the order Top, Bottom, Right, Left (TBRL); a bit is 1 when the point is beyond that edge. Inside the window the code is 0000.
2. **Trivial accept (1 mark).** Both codes are 0000: the whole line is inside. Keep it.
3. **Trivial reject (1 mark).** The bitwise AND of the two codes isn't 0000: both ends are beyond the same edge, so the line can't cross the window. Throw it away.
4. **Otherwise (2 marks).** Pick an end point that is outside, take an edge its code says it is beyond, and replace that end with the line's intersection with the edge. Recompute its code and test again. Repeat until the line is accepted or rejected. A "maybe" isn't a "yes": a line that passes neither test may still miss the window completely.

**Revise:** [[computer-graphics/15-clipping-1|Clipping 1]].

</details>

### (b) Three lines against a window
<!-- q: open id="85fc73db" marks="4" -->

The window runs from $(10, 10)$ to $(50, 40)$. Use Cohen–Sutherland on the three lines $L_1$ from $(0, 20)$ to $(30, 50)$, $L_2$ from $(20, 15)$ to $(45, 35)$ and $L_3$ from $(55, 5)$ to $(60, 45)$. Give each end point's code, and the visible part of each line. (4 marks)

<details><summary>Solution</summary>

| Line | Codes (TBRL) | AND | Result |
|---|---|---|---|
| $L_1$ | 0001, 1000 | 0000 | clip |
| $L_2$ | 0000, 0000 | | accept whole |
| $L_3$ | 0110, 1010 | 0010 | reject (both right of the window) |

**Clipping $L_1$ (2 marks).** The start $(0, 20)$ is left of the window: on $x = 10$, $y = 20 + 30 \times \frac{10}{30} = 30$, so it becomes $(10, 30)$, code 0000. The end $(30, 50)$ is above: on $y = 40$, $x = 10 + 20 \times \frac{40 - 30}{50 - 30} = 20$, so it becomes $(20, 40)$. Visible part: **$(10, 30)$ to $(20, 40)$**.

$L_2$ is kept whole, from $(20, 15)$ to $(45, 35)$; $L_3$ isn't drawn.

![The window from (10,10) to (50,40) and three lines: L1 from (0,20) to (30,50) keeps (10,30) to (20,40); L2 is inside and kept whole; L3 lies right of the window and is rejected](../../computer-graphics/images/paper-m3-q5-clipping.svg)

**Revise:** [[computer-graphics/15-clipping-1|Clipping 1]].

</details>

## Question 6
<!-- q: open id="472e4e10" marks="10" -->

Develop a program that draws a line between two user-given end points with **both** the DDA algorithm and Bresenham's algorithm, in every direction, and reports whether the two give the same pixels. Justify your results with **three** use cases, at least one of which is a line drawn from right to left. (10 marks)

<details><summary>Solution</summary>

**The program (6 marks):** DDA steps along the longer axis in floating point and rounds; Bresenham uses only integers and the signs $s_x$, $s_y$. Rounding is "halves go up", $\lfloor v + 0.5 \rfloor$, as in the lessons.

```python
import math

def dda(x0, y0, x1, y1):
    steps = max(abs(x1 - x0), abs(y1 - y0))
    if steps == 0:
        return [(x0, y0)]
    xinc, yinc = (x1 - x0) / steps, (y1 - y0) / steps
    x, y = x0, y0
    pixels = [(x0, y0)]
    for _ in range(steps):
        x, y = x + xinc, y + yinc
        pixels.append((math.floor(x + 0.5), math.floor(y + 0.5)))
    return pixels

def bresenham(x0, y0, x1, y1):
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx = 1 if x1 >= x0 else -1
    sy = 1 if y1 >= y0 else -1
    x, y = x0, y0
    pixels = [(x, y)]
    if dx >= dy:
        p = 2 * dy - dx
        for _ in range(dx):
            x += sx
            if p >= 0:
                y += sy
                p += 2 * dy - 2 * dx
            else:
                p += 2 * dy
            pixels.append((x, y))
    else:
        p = 2 * dx - dy
        for _ in range(dy):
            y += sy
            if p >= 0:
                x += sx
                p += 2 * dx - 2 * dy
            else:
                p += 2 * dx
            pixels.append((x, y))
    return pixels

x0, y0, x1, y1 = map(int, input("x0 y0 x1 y1: ").split())
a, b = dda(x0, y0, x1, y1), bresenham(x0, y0, x1, y1)
print("DDA:      ", a)
print("Bresenham:", b)
print("same" if a == b else "different")
```

**Three use cases (4 marks):**

1. **$(0,0)$ to $(7,3)$, gentle slope:** both give $(0,0), (1,0), (2,1), (3,1), (4,2), (5,2), (6,3), (7,3)$. Same.
2. **$(2,1)$ to $(5,9)$, steep:** both give $(2,1), (2,2), (3,3), (3,4), (4,5), (4,6), (4,7), (5,8), (5,9)$. Same.
3. **$(4,2)$ to $(0,0)$, drawn backwards:** DDA gives $(4,2), (3,2), (2,1), (1,1), (0,0)$, exactly the pixels it gives forwards. Bresenham gives $(4,2), (3,1), (2,1), (1,0), (0,0)$ (its $p$ values are 0, −4, 0, −4). **Different.** On this line the true $y$ falls exactly halfway between two pixels at $x = 3$ and $x = 1$. DDA's "halves go up" always picks the upper pixel. Bresenham's "$p \ge 0$ moves" picks the pixel in the direction it is travelling, which is downwards here. Both are correct lines; they break ties differently. That's why a program that must draw the same pixels both ways (so a line erased from the other end leaves no dots) swaps the end points so it always draws in one direction.

**Revise:** [[computer-graphics/03-line-drawing-and-antialiasing-1|Line Drawing 1: DDA]], [[computer-graphics/06-line-drawing-and-antialiasing-4|Line Drawing 4: Bresenham for Every Direction]].

</details>

## About this paper

New questions in the exact format of the 2025/26 SSG 511 exam: Question 1 (35 marks, compulsory) on display hardware, the midpoint circle algorithm and a cubic Bézier, then five 10-mark questions on a composite 2D transformation, lighting (Part 2), rotation about a 3D axis, clipping and a program. Every number in the worked answers, and every answer picture, is computed and checked by `scripts/diagrams/cg_papers.py`.
