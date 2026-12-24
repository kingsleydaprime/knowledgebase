---
id: 2ea07eff-582d-4fc4-949e-29a5d4fc7330
kind: reference
---

# Computer Graphics Question Bank

Extra practice questions for the Computer Graphics subject, grouped by topic, each with a worked solution. Use it alongside the quizzes at the end of each lesson, the three checkpoints and the mock exams. Each question points to the lesson that teaches the method, and the solution is hidden under **Solution**, so you attempt it first.

**How to use this:** when you finish a topic, try its questions closed-book, on paper, with a calculator and graph paper. Open the solution only after you have an answer, then compare step by step. For timed practice on the real SSG 511 papers, sit [[old-unilag-systems-engineering/500l/ssg-511-mock-exam-1|Mock Exam 1]] (2025/26), [[old-unilag-systems-engineering/500l/ssg-511-mock-exam-2|Mock Exam 2]] (2024/25) and [[old-unilag-systems-engineering/500l/ssg-511-mock-exam-3|Mock Exam 3]] (2023/24).

**Where the questions come from:** the SSG 511 (2025/26) assignment, Parts A and B, and the supplementary questions, labelled with their number; plus new questions written from the lessons, with no label. Four assignment questions are left out because the figures or matrices they need weren't in the source: B-2 (the 2023/24 paper asks the same kind of question with its figure: Mock Exam 3, Question 3), B-4(iii), B-5 and B-6(a). [[computer-graphics/37-ssg-511-question-bank|Note 37]] keeps every SSG 511 question, unsolved, for a first attempt.

## 01. Screens and display hardware

What computer graphics is, how a screen draws a picture, and how much memory it needs.

### Computer graphics and its applications (SSG 511 Assignment B-11(a))

→ [[computer-graphics/01-introduction-to-computer-graphics|Introduction to Computer Graphics]]

**Define computer graphics and explain its applications.**

<details><summary>Solution</summary>

**Definition.** Computer graphics is the field of making a computer create, store, change and display pictures on a screen, using programming. It is about interaction: the user acts, the computer redraws at once, and the user acts again.

**Applications (explain any four):**

1. **Design (CAD):** architects and engineers draw and change buildings, cars and circuits on screen.
2. **Graphical user interfaces:** windows, icons, menus and pointers on every computer and phone.
3. **Entertainment:** games, films and animation.
4. **Visualisation:** turning data into charts, maps, and scans such as medical images.
5. **Simulation and training:** flight simulators and virtual reality.
6. **Image processing:** editing and enhancing photos.

</details>

### A frame buffer at full HD

→ [[computer-graphics/02-graphics-systems-and-display-hardware|Graphics Systems and Display Hardware]]

**A $1920 \times 1080$ display stores 32 bits per pixel and refreshes at 60 Hz. How many bytes does the frame buffer need, and how long does one refresh last?**

<details><summary>Solution</summary>

$1920 \times 1080 \times 32 \div 8 = 8{,}294{,}400$ bytes, about 7.9 MiB. One refresh lasts $1000 \div 60 \approx 16.67$ ms, so a program that wants a new picture on every refresh has under 17 ms to draw it.

</details>

## 02. Line drawing

DDA, Bresenham in every direction, the midpoint view, shapes, styled lines and antialiasing.

### Programming tasks (SSG 511 Assignment A-1 to A-5)

→ [[computer-graphics/03-line-drawing-and-antialiasing-1|Line Drawing 1]], [[computer-graphics/06-line-drawing-and-antialiasing-4|Line Drawing 4]], [[computer-graphics/07-line-drawing-and-antialiasing-5|Line Drawing 5]]

**(A-1) Implement DDA, prompting for the end points. (A-2) Implement Bresenham for $0 < m < 1$ with integer arithmetic only. (A-3) Write one application that draws the same segment with both, in different colours, to compare them. (A-4) Extend Bresenham to every slope and quadrant. (A-5) Draw a triangle, a rectangle and any polygon by calling the line function in sequence.**

<details><summary>Solution</summary>

Each program is written out and run in the lessons, so type them from there:

- **A-1:** the DDA program in Line Drawing 1. It steps along the longer axis, $\text{steps} = \max(|dx|, |dy|)$, and rounds each point.
- **A-2 and A-4:** the Bresenham program in Line Drawing 4. The $|m| \le 1$ branch alone is A-2. The signs $s_x$, $s_y$ and the second branch (step in $y$) make it A-4.
- **A-3:** call both functions on the same end points and plot one set in red and the other in blue. [[old-unilag-systems-engineering/500l/ssg-511-mock-exam-5|Mock Exam 5]], Question 6, has the comparison program and a line where the two differ.
- **A-5:** the polygon function in Line Drawing 5: draw from `vertices[i]` to `vertices[(i + 1) % n]` for every `i`; the `% n` closes the shape.

**Test cases to run:** a gentle line, a steep line, a line drawn right to left, a horizontal and a vertical line, and a single point (both end points equal).

</details>

### DDA and Bresenham by hand, (20,10) to (30,18) (SSG 511 Assignment A-6)

→ [[computer-graphics/03-line-drawing-and-antialiasing-1|Line Drawing 1: DDA]], [[computer-graphics/05-line-drawing-and-antialiasing-3|Line Drawing 3: Bresenham for Gentle Slopes]]

**Rasterise the line from $A(20,10)$ to $B(30,18)$ by DDA, by hand, and compare it with Bresenham's algorithm on the same line.**

<details><summary>Solution</summary>

**DDA.** $dx = 10$, $dy = 8$, so 10 steps, with $x$ up 1 and $y$ up 0.8 each step. Rounding with halves going up:

| $x$ | 20 | 21 | 22 | 23 | 24 | 25 | 26 | 27 | 28 | 29 | 30 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| exact $y$ | 10 | 10.8 | 11.6 | 12.4 | 13.2 | 14 | 14.8 | 15.6 | 16.4 | 17.2 | 18 |
| pixel $y$ | 10 | 11 | 12 | 12 | 13 | 14 | 15 | 16 | 16 | 17 | 18 |

**Bresenham.** $p_0 = 2dy - dx = 6$, $2dy = 16$, $2dy - 2dx = -4$. The $p$ values are $6, 2, -2, 14, 10, 6, 2, -2, 14, 10$; $y$ moves on every step except the two where $p = -2$. It lights exactly the same eleven pixels.

![DDA and Bresenham from (20,10) to (30,18) light the same eleven pixels: y = 10, 11, 12, 12, 13, 14, 15, 16, 16, 17, 18 for x = 20 to 30](images/paper-qb-dda-20-10-to-30-18.svg)

**The comparison:** the same pixels here, but DDA needed a floating-point add and a rounding at every step, and its 0.8 is exact only because this line is short and simple. Bresenham used whole-number adds only.

</details>

### The cross (SSG 511 Assignment A-7)

→ [[computer-graphics/06-line-drawing-and-antialiasing-4|Line Drawing 4: Bresenham for Every Direction]]

**Run full-octant integer Bresenham, by hand, on the "cross" made of $(10,10)$–$(50,50)$ and $(50,10)$–$(10,50)$.**

<details><summary>Solution</summary>

**$(10,10)$ to $(50,50)$, $m = 1$:** $dx = dy = 40$, so $p_0 = 2dy - dx = 40$, and the update after a move is $2dy - 2dx = 0$. So $p$ stays at 40 and $y$ moves on every step: the pixels are $(10 + i,\ 10 + i)$ for $i = 0$ to 40, 41 in all.

**$(50,10)$ to $(10,50)$, $m = -1$:** $s_x = -1$, $s_y = +1$, and again $p$ stays at 40, so both coordinates change every step: $(50 - i,\ 10 + i)$ for $i = 0$ to 40.

The two lines cross at $(30, 30)$, which both light. A perfect diagonal is the one slope where every step moves both ways.

</details>

### A hexagon (SSG 511 Assignment A-8)

→ [[computer-graphics/07-line-drawing-and-antialiasing-5|Line Drawing 5: The Midpoint View and Drawing Shapes]]

**Give the six vertices of a regular hexagon centred at $(100,100)$ with radius 50, the first vertex at angle 0°, rounded to whole pixels.**

<details><summary>Solution</summary>

Vertex $i$ is at $(100 + 50\cos 60i°,\ 100 + 50\sin 60i°)$:

| $i$ | angle | exact | pixel |
|---|---|---|---|
| 0 | 0° | (150, 100) | (150, 100) |
| 1 | 60° | (125, 143.30) | (125, 143) |
| 2 | 120° | (75, 143.30) | (75, 143) |
| 3 | 180° | (50, 100) | (50, 100) |
| 4 | 240° | (75, 56.70) | (75, 57) |
| 5 | 300° | (125, 56.70) | (125, 57) |

Then draw six lines, the last from vertex 5 back to vertex 0.

</details>

### A dashed rectangle (SSG 511 Assignment A-9)

→ [[computer-graphics/07-line-drawing-and-antialiasing-5|Line Drawing 5]] (dashed lines)

**A rectangle has corners $(50,50)$, $(200,50)$, $(200,150)$ and $(50,150)$. It is drawn dashed with 4 pixels on and 3 off, and the pattern carries on round the corners instead of restarting. Taking the outline as 500 pixel steps, how many pixels are drawn?**

<details><summary>Solution</summary>

The perimeter is $2(150 + 100) = 500$ steps. The pattern repeats every 7: $500 = 71 \times 7 + 3$. Each full repeat draws 4, and the last 3 steps are all in the "on" part, so $71 \times 4 + 3 = 287$ pixels are drawn. Say which choice you made at the corners: restarting the pattern on each side gives a different count.

</details>

### The two axes swapped (SSG 511 Assignment B-11(b))

→ [[computer-graphics/04-line-drawing-and-antialiasing-2|Line Drawing 2]], [[computer-graphics/06-line-drawing-and-antialiasing-4|Line Drawing 4]]

**List the major differences between DDA and Bresenham. For $A(2,2)$ and $B(9,2)$, run Bresenham, develop the table and show the plot. If the $x$ and $y$ axes were switched, giving $A'(2,2)$ and $B'(2,9)$, derive the expression Bresenham uses for $A'B'$, plot it and compare it with $AB$.**

<details><summary>Solution</summary>

**Differences:**

| | DDA | Bresenham |
|---|---|---|
| Arithmetic | floating point, with rounding | integers only |
| Error | grows over long lines | none: $p$ is exact |
| Speed | slower | faster |
| Idea | add the slope each step | decide between two pixels with $p$ |

**$AB$:** $dx = 7$, $dy = 0$, a horizontal line. $p_0 = 2dy - dx = -7$, and $p$ goes up by $2dy = 0$, so it stays $-7$ and $y$ never moves: $(2,2), (3,2), \dots, (9,2)$, 8 pixels.

**$A'B'$:** $dx = 0$, $dy = 7$, so $m > 1$ (vertical). Swap the roles of $x$ and $y$: step in $y$, decide when $x$ moves, with $p_0 = 2dx - dy$, $p \mathrel{+}= 2dx$ if $x$ stays, and $p \mathrel{+}= 2dx - 2dy$ if it moves. Here $p_0 = -7$ and stays $-7$: $(2,2), (2,3), \dots, (2,9)$.

**Comparison:** the same 8 pixels mirrored in $y = x$, with the same $p$ values. Swapping the axes is exactly how the steep case is derived from the gentle one.

</details>

### Antialiasing (SSG 511 Supplementary 1)

→ [[computer-graphics/08-line-drawing-and-antialiasing-6|Line Drawing 6: Antialiasing]]

**Define antialiasing.**

<details><summary>Solution</summary>

Aliasing is the staircase look ("jaggies") a line or edge gets on a raster screen, because each pixel can only be fully on or off at fixed grid positions. Antialiasing is any method that reduces it, usually by giving the edge pixels in-between intensities: higher resolution, area sampling, supersampling, or pixel phasing. The price is more computation and a slightly softer edge.

</details>

### How much work DDA and Bresenham do (SSG 511 Supplementary 3)

→ [[computer-graphics/05-line-drawing-and-antialiasing-3|Line Drawing 3]]

**What is the computational complexity of basic DDA, and of Bresenham? What makes Bresenham more efficient?**

<details><summary>Solution</summary>

Both are $O(n)$, where $n = \max(|dx|, |dy|)$ is the number of pixels: one step per pixel. The difference is the cost of each step. DDA does two floating-point additions and two roundings per step. Bresenham does one integer comparison and one or two integer additions, and its update amounts ($2dy$ and $2dy - 2dx$) are worked out once, before the loop. Integer adds are cheaper than floating-point ones, nothing is rounded, and no error builds up.

</details>

## 03. Circles and polygon filling

The midpoint circle algorithm, eight-way symmetry and the ways of filling a shape.

### A midpoint circle of radius 7

→ [[computer-graphics/09-circle-drawing|Circle Drawing]]

**Use the midpoint circle algorithm to find the first octant of a circle of radius 7 about the origin.**

<details><summary>Solution</summary>

$p_0 = 1 - 7 = -6$.

| $k$ | $p_k$ | Choice | Next $(x, y)$ | $p_{k+1}$ |
|---|---|---|---|---|
| start | | | (0, 7) | |
| 0 | −6 | E | (1, 7) | −6 + 3 = −3 |
| 1 | −3 | E | (2, 7) | −3 + 5 = 2 |
| 2 | 2 | SE | (3, 6) | 2 + 7 − 12 = −3 |
| 3 | −3 | E | (4, 6) | −3 + 9 = 6 |
| 4 | 6 | SE | (5, 5) | 6 + 11 − 10 = 7 |

Stop at $(5, 5)$, where $x = y$. Octant: $(0,7), (1,7), (2,7), (3,6), (4,6), (5,5)$; mirror for the other seven.

</details>

### Flood fill and boundary fill

→ [[computer-graphics/10-polygon-filling|Polygon Filling]]

**Explain the difference between flood fill and boundary fill, and when you would choose scan-line filling instead of either.**

<details><summary>Solution</summary>

- **Flood fill** starts at a seed pixel and recolours every connected pixel that has the *same old colour* as the seed. It's the paint-bucket tool.
- **Boundary fill** starts at a seed and spreads until it reaches pixels of a given *boundary colour*, whatever colours lie inside.
- Both can be 4-connected or 8-connected, and both are recursive (or use a stack), so they can be slow and use a lot of memory on big areas.
- **Scan-line filling** works from the polygon's vertices rather than pixels already on the screen: for each row it finds where the edges cross, sorts the crossings and fills between pairs. Use it when you have the polygon itself (as a renderer does), because it touches each pixel once and needs no seed.

</details>

## 04. Clipping

Region codes, Cohen–Sutherland and Liang–Barsky.

### Clipping algorithms (SSG 511 Assignment B-7, parts 1 to 4)

→ [[computer-graphics/15-clipping-1|Clipping 1]] and [[computer-graphics/16-clipping-2|Clipping 2]]

**(1) Describe an algorithm for clipping a line against a rectangle. (2) Describe Cohen–Sutherland in detail. (3) Extend the algorithm to clip a line against a 3D viewing frustum. (4) Describe how to clip a Bézier curve against a screen rectangle.**

<details><summary>Solution</summary>

**(1) and (2): Cohen–Sutherland.** Give each end point a 4-bit region code (Top, Bottom, Right, Left). Both codes 0000: accept. Codes AND to non-zero: reject. Otherwise cut the line at an edge an outside end is beyond, recode that end, and test again. Mock Exam 5, Question 5(a), has the full marking scheme. Liang–Barsky is the other good answer for (1): write the line as $P(t)$ and find the entering and leaving $t$ values directly.

**(3) The frustum.** Use 6 bits, one per plane: left, right, bottom, top, near, far. In clip space a point is inside when $-w \le x, y, z \le w$, so each plane test is one comparison, and the line is cut at the plane where its parametric $t$ makes the test an equality. The accept and reject tests are the same as in 2D.

**(4) A Bézier curve.** Use the convex-hull property: the curve lies inside its control polygon's convex hull. If the hull is entirely inside the window, draw the curve whole; if it's entirely outside, skip it. Otherwise split the curve in half with de Casteljau and test each half again, until the pieces are flat enough to treat as lines, and clip those lines with Cohen–Sutherland.

</details>

### Two lines against a window (SSG 511 Assignment B-7, part 5)

→ [[computer-graphics/15-clipping-1|Clipping 1]]

**Apply Cohen–Sutherland to $P_1(40,15)$–$P_2(75,45)$ and $P_3(70,20)$–$P_4(100,10)$, against the window with corners $A(50,10)$, $B(80,10)$, $C(80,40)$ and $D(50,40)$.**

<details><summary>Solution</summary>

The window is $50 \le x \le 80$, $10 \le y \le 40$.

**$P_1P_2$.** Codes: $P_1$ is left, 0001; $P_2$ is above, 1000. AND = 0000, so clip.

- $P_1$ on the left edge $x = 50$: $y = 15 + 30 \times \frac{10}{35} \approx 23.57$. Now $(50, 23.57)$, code 0000.
- $P_2$ on the top edge $y = 40$: $x = 40 + 35 \times \frac{25}{30} \approx 69.17$. Now $(69.17, 40)$, code 0000.
- Visible: **$(50, 23.57)$ to $(69.17, 40)$**.

**$P_3P_4$.** Codes: $P_3$ inside, 0000; $P_4$ is right, 0010. Clip $P_4$ on $x = 80$: $y = 20 - 10 \times \frac{10}{30} \approx 16.67$. Visible: **$(70, 20)$ to $(80, 16.67)$**.

![The window (50,10) to (80,40); P1P2 is cut at the left edge (50, 23.57) and the top edge (69.17, 40); P3P4 starts inside and is cut at the right edge (80, 16.67)](images/paper-qb-b7-clipping.svg)

</details>

## 05. Vectors and transformations

Vectors, the dot and cross products, and 2D and 3D transformation matrices.

### A square under two matrices (SSG 511 Assignment B-1)

→ [[computer-graphics/14-2d-and-3d-transformations-1|2D and 3D Transformations 1]]

**The square $A(-1,1)$, $B(1,1)$, $C(1,-1)$, $D(-1,-1)$ is transformed, separately, by (i) a 30° anticlockwise rotation and (ii) the matrix $\begin{pmatrix}1&0&0\\1&2&0\\0&0&1\end{pmatrix}$. Points are row vectors $[x\ y\ 1]$. Find each image.**

<details><summary>Solution</summary>

**(i)** $[x\ y\ 1]$ goes to $(x\cos30° - y\sin30°,\ x\sin30° + y\cos30°)$, with $\cos30° \approx 0.866$ and $\sin30° = 0.5$:

$A' \approx (-1.366, 0.366)$, $B' \approx (0.366, 1.366)$, $C' \approx (1.366, -0.366)$, $D' \approx (-0.366, -1.366)$. The square has turned, with its size unchanged.

**(ii)** $[x\ y\ 1]$ goes to $(x + y,\ 2y)$: a shear in $x$ (by $y$) together with a stretch by 2 in $y$.

$A' = (0, 2)$, $B' = (2, 2)$, $C' = (0, -2)$, $D' = (-2, -2)$: a parallelogram twice as tall.

</details>

### A triangle under column-vector matrices (SSG 511 Assignment B-3)

→ [[computer-graphics/14-2d-and-3d-transformations-1|2D and 3D Transformations 1]]

**A triangle has vertices $a = [0,0,1]^T$, $b = [1,0,1]^T$, $c = [0,1,1]^T$ as homogeneous column vectors. Find matrices that (a) translate it 5 units left, (b) rotate it 90° anticlockwise, (c) rotate it 90° anticlockwise about $a$ and then translate it 5 units left. (d) An affine $T$ maps it to $a' = [4,2,1]^T$, $b' = [2,4,1]^T$, $c' = [4,4,1]^T$. Find $T$.**

<details><summary>Solution</summary>

**(a)** $\begin{pmatrix}1&0&-5\\0&1&0\\0&0&1\end{pmatrix}$. **(b)** $\begin{pmatrix}0&-1&0\\1&0&0\\0&0&1\end{pmatrix}$.

**(c)** With column vectors the step applied first goes on the right: $M = T(-5, 0)\,R(90°)$. Rotating about $a$ is rotating about the origin, because $a$ is the origin.

$$M = \begin{pmatrix}0&-1&-5\\1&0&0\\0&0&1\end{pmatrix}$$

Images: $a \to (-5, 0)$, $b \to (-5, 1)$, $c \to (-6, 0)$.

**(d)** For an affine map, $T a$ is the last column (since $a$ is the origin), and $Tb - Ta$ and $Tc - Ta$ are the first two columns:

- third column: $a' = (4, 2)$;
- first column: $b' - a' = (-2, 2)$;
- second column: $c' - a' = (0, 2)$.

$$T = \begin{pmatrix}-2&0&4\\2&2&2\\0&0&1\end{pmatrix}$$

Check: $T b = (-2 + 4,\ 2 + 2) = (2, 4)$. ✓

</details>

### Homogeneous coordinates in 3D (SSG 511 Assignment B-4, parts (i) and (ii))

→ [[computer-graphics/17-2d-and-3d-transformations-2|2D and 3D Transformations 2]]

**(i) How do you convert $(x, y, z)$ to homogeneous coordinates, and back? (ii) A $4 \times 4$ transformation matrix is split into four blocks: the top-left $3 \times 3$ ($a_{11}$ to $a_{33}$), the top-right column ($b_1$ to $b_3$), the bottom row ($c_1$ to $c_3$) and the corner $d$. What does each block do?**

<details><summary>Solution</summary>

**(i)** Add a fourth coordinate 1: $(x, y, z) \to (x, y, z, 1)$. More generally $(x, y, z)$ is any $(wx, wy, wz, w)$ with $w \ne 0$. To go back, divide by $w$: $(X, Y, Z, w) \to (X/w, Y/w, Z/w)$.

**(ii)** With column vectors:

1. **Top-left $3 \times 3$:** the linear part: rotation, scaling, reflection and shear.
2. **Top-right column $b$:** translation.
3. **Bottom row $c$:** perspective projection. When it isn't zero, $w$ depends on the point, and the divide by $w$ makes distant things smaller.
4. **Corner $d$:** overall scaling: dividing by $w = d$ scales the whole point by $1/d$.

With row vectors the matrix is transposed, so the translation sits in the bottom row and the perspective terms in the right-hand column.

</details>

### A triangle's normal and its lighting

→ [[mathematics/04-linear-algebra/02-vectors/03-vectors-3|Vectors 3 (maths): The Dot and Cross Products]], [[computer-graphics/13-vectors-in-graphics-3|Vectors in Graphics 3: Lighting, Normals and the Camera]]

**A light shines along the direction $(0, 3, 4)$ from a surface whose unit normal is $N = (0, 0, 1)$. How brightly does Lambert's law light the surface, as a fraction of full?**

<details><summary>Solution</summary>

Normalise the light direction first: $|(0,3,4)| = 5$, so $L = (0, 0.6, 0.8)$. Then brightness $= \max(0, N \cdot L) = 0.8$. Without normalising you would get 4, which is impossible for a fraction.

</details>

## 06. Curves

Bézier curves, velocity and end conditions, de Casteljau, B-splines and other curve families.

### A particle in 3D (SSG 511 Assignment B-8)

→ [[computer-graphics/21-curves-3|Curves 3]], [[computer-graphics/22-curves-4|Curves 4]]

**A particle moves on a cubic Bézier curve. It starts at $(1,0,1)$ at $t = 0$ with velocity $(6,0,0)$, and arrives at $(5,2,4)$ at $t = 1$ with velocity $(0,0,3)$. (a) Give $P_0$ to $P_3$. (b) Find the position at $t = \tfrac12$. (c) Express the first half, $B_1(t) = B(t/2)$, as a cubic Bézier by its four control points.**

<details><summary>Solution</summary>

**(a)** $P_0 = (1,0,1)$ and $P_3 = (5,2,4)$. From $B'(0) = 3(P_1 - P_0)$: $P_1 = (1,0,1) + \tfrac13(6,0,0) = (3,0,1)$. From $B'(1) = 3(P_3 - P_2)$: $P_2 = (5,2,4) - \tfrac13(0,0,3) = (5,2,3)$.

**(b)** $B(\tfrac12) = \frac{P_0 + 3P_1 + 3P_2 + P_3}{8} = \frac{(1 + 9 + 15 + 5,\ 0 + 0 + 6 + 2,\ 1 + 3 + 9 + 4)}{8} = (3.75,\ 1,\ 2.125)$.

**(c)** de Casteljau at $t = \tfrac12$:

| Level | Points |
|---|---|
| 0 | (1,0,1), (3,0,1), (5,2,3), (5,2,4) |
| 1 | (2,0,1), (4,1,2), (5,2,3.5) |
| 2 | (3,0.5,1.5), (4.5,1.5,2.75) |
| 3 | (3.75,1,2.125) |

The first half is the left edge, top to bottom: $(1,0,1)$, $(2,0,1)$, $(3,0.5,1.5)$, $(3.75,1,2.125)$.

</details>

### de Casteljau by hand (SSG 511 Assignment B-9)

→ [[computer-graphics/22-curves-4|Curves 4: de Casteljau, Splitting and Drawing with Lines]]

**A cubic Bézier has $P_0 = (0,0)$, $P_1 = (2,0)$, $P_2 = (0,2)$, $P_3 = (4,4)$. (a) Sketch the control points and polygon. (b) Use de Casteljau to compute $B(\tfrac12)$. (c) Sketch the curve, showing its start and end slopes.**

<details><summary>Solution</summary>

**(b)**

| Level | Points |
|---|---|
| 0 | (0,0), (2,0), (0,2), (4,4) |
| 1 | (1,0), (1,1), (2,3) |
| 2 | (1,0.5), (1.5,2) |
| 3 | (1.25,1.25) |

$B(\tfrac12) = (1.25, 1.25)$.

**(a) and (c)** The control polygon zigzags: right to $(2,0)$, back up-left to $(0,2)$, then up-right to $(4,4)$. The curve leaves $(0,0)$ heading along $P_0P_1$, horizontally to the right; it passes through $(1.25, 1.25)$, on the line $y = x$; and it arrives at $(4,4)$ along $P_2P_3$, with slope $\frac{4 - 2}{4 - 0} = \tfrac12$. It stays inside the convex hull of the four points and doesn't reach $(2,0)$ or $(0,2)$.

</details>

### A particle that turns back (SSG 511 Assignment B-10)

→ [[computer-graphics/21-curves-3|Curves 3]], [[computer-graphics/22-curves-4|Curves 4]]

**A particle in the plane moves on a cubic Bézier. At $t = 0$ it is at $(0,0)$ with velocity $(6,0)$; at $t = 1$ it is at $(0,4)$ with velocity $(-12,0)$. (a) Find the control points. (b) Draw them and the control polygon. (c) Calculate $B(\tfrac12)$, showing the work on the graph. (d) Sketch the curve with its start and end slopes. (e) The second half, $\tfrac12 \le t \le 1$, is also a cubic Bézier: give its control points.**

<details><summary>Solution</summary>

**(a)** $P_0 = (0,0)$, $P_1 = (0,0) + \tfrac13(6,0) = (2,0)$, $P_2 = (0,4) - \tfrac13(-12,0) = (4,4)$, $P_3 = (0,4)$.

**(c)** de Casteljau at $t = \tfrac12$:

| Level | Points |
|---|---|
| 0 | (0,0), (2,0), (4,4), (0,4) |
| 1 | (1,0), (3,2), (2,4) |
| 2 | (2,1), (2.5,3) |
| 3 | (2.25,2) |

$B(\tfrac12) = (2.25, 2)$.

**(b) and (d)**

![B-10: control points P0(0,0), P1(2,0), P2(4,4), P3(0,4), the control polygon dashed and the curve in red; it leaves P0 heading right, swings out to x = 2.25 at B(1/2) = (2.25, 2), and arrives at P3 heading left](images/paper-qb-b10-particle.svg)

The curve leaves $(0,0)$ heading right (slope 0), swings out to $x = 2.25$, and comes into $(0,4)$ heading left (slope 0 again).

**(e)** The right edge of the table, bottom to top: $(2.25, 2)$, $(2.5, 3)$, $(2, 4)$, $(0, 4)$.

</details>

### A curve through two points with given slopes (SSG 511 Supplementary 6)

→ [[computer-graphics/21-curves-3|Curves 3: The Cubic Bézier: Velocity and End Conditions]]

**Find a Bézier curve that passes through $(0,5)$ with slope 2 and through $(6,1)$ with slope 3. Sketch it.**

<details><summary>Solution</summary>

A slope fixes only the direction of the velocity, not its size, so there are many answers: **state your choice.** Use a cubic with $P_0 = (0,5)$ and $P_3 = (6,1)$, and put $P_1$ one unit across along slope 2 and $P_2$ one unit back along slope 3 ($a = b = 1$):

- $P_1 = (0 + 1,\ 5 + 2) = (1, 7)$
- $P_2 = (6 - 1,\ 1 - 3) = (5, -2)$

Check the slopes: $B'(0) = 3(1, 2)$, slope $2/1 = 2$ ✓; $B'(1) = 3(1, 3)$, slope $3/1 = 3$ ✓. The midpoint is $B(\tfrac12) = \frac{(0 + 3 + 15 + 6,\ 5 + 21 - 6 + 1)}{8} = (3, 2.625)$.

**The sketch:** the curve rises from $(0,5)$ towards $(1,7)$, turns down through $(3, 2.625)$, dips towards $(5,-2)$, and comes up into $(6,1)$ at slope 3. Choosing $a = b = 2$ instead gives $P_1 = (2,9)$, $P_2 = (4,-5)$, a curve that bends further; both are correct.

</details>

### Distance from a point to a segment, and drawing a curve with lines (SSG 511 Supplementary 4 and 5)

→ [[computer-graphics/22-curves-4|Curves 4: de Casteljau, Splitting and Drawing with Lines]]

**(a) Describe an algorithm that returns the minimum distance from a point to a line segment in 2D, with its assumptions and calculations. (b) Describe an algorithm that draws a quadratic Bézier $P(t) = (1-t)^2P_1 + 2t(1-t)P_2 + t^2P_3$ using only straight lines, to within a tolerance $\sigma$.**

<details><summary>Solution</summary>

**(a)** Assume a 2D segment from $A$ to $B$ with $A \ne B$, and a point $P$ (if $A = B$, the distance is $|P - A|$).

1. $t = \frac{(P - A) \cdot (B - A)}{|B - A|^2}$: how far along the line the foot of the perpendicular falls.
2. **Clamp** $t$ to $[0, 1]$, so the closest point stays on the segment, not the infinite line.
3. The closest point is $C = A + t(B - A)$, and the distance is $|P - C|$.

Example: $P(1,7)$, $A(0,0)$, $B(8,6)$ gives $t = 50/100 = 0.5$, $C = (4,3)$, distance 5.

**(b)** Recursive subdivision:

1. Find the curve's midpoint $M = P(\tfrac12)$.
2. If the distance from $M$ to the segment $P_1P_3$, by (a), is at most $\sigma$, the curve is flat enough: draw the line $P_1P_3$.
3. Otherwise split the curve at $t = \tfrac12$ with de Casteljau into two quadratics, $(P_1, \tfrac{P_1 + P_2}{2}, M)$ and $(M, \tfrac{P_2 + P_3}{2}, P_3)$, and repeat on each.

It stops because each split makes the pieces flatter, and a smaller $\sigma$ just means more, shorter lines.

</details>

## 07. Visible surface detection

The depth buffer, back-face culling and the other methods.

### A depth buffer in the OpenGL convention

→ [[computer-graphics/24-visible-surface-detection|Visible Surface Detection]]

**A depth buffer is cleared to 1.0, and a smaller depth is nearer (the OpenGL convention). Three fragments land on one pixel in this order: red at depth 0.7, green at 0.4, blue at 0.55. Trace the buffer and give the final colour.**

<details><summary>Solution</summary>

- Red: $0.7 < 1.0$, so the pixel becomes red, depth 0.7.
- Green: $0.4 < 0.7$, so it becomes green, depth 0.4.
- Blue: $0.55$ isn't less than $0.4$: rejected.

The pixel ends **green** at depth 0.4. The SSG 511 notes use the opposite convention (cleared to 0, larger is nearer); both work if you stay consistent and say which one you are using.

</details>

## 08. Part 2: modern rendering

The transform pipeline, rasterisation, shading, textures, the GPU and ray tracing.

### A point outside the view volume

→ [[computer-graphics/28-the-transform-pipeline|The Transform Pipeline]]

**After projection a vertex has clip coordinates $(4, -2, 1, 2)$. Find its normalised device coordinates. Is it visible?**

<details><summary>Solution</summary>

Divide by $w = 2$: NDC $= (2, -1, 0.5)$. Visible points have every NDC coordinate between $-1$ and 1 (in clip space, $-w \le x, y, z \le w$). Here $x = 2$ is outside, so the vertex is off the right of the screen and is clipped. In practice the test is done in clip space, before the divide.

</details>

### Mipmap levels

→ [[computer-graphics/31-textures-and-sampling|Textures and Sampling]]

**How many levels does a full mipmap chain have for a $1024 \times 1024$ texture, and why do mipmaps reduce shimmering?**

<details><summary>Solution</summary>

Each level halves the size: 1024, 512, 256, 128, 64, 32, 16, 8, 4, 2, 1. That is $\log_2 1024 + 1 = 11$ levels, and together they take only about a third more memory than the base texture. When a textured surface is far away, many texels fall into one pixel; sampling just one of them picks a different texel each frame as the camera moves, which shimmers. A mipmap level that has already been averaged down to about one texel per pixel gives a steady colour.

</details>

## About this question bank

The assignment and supplementary questions are from the SSG 511 (2025/26) handouts, with the source's typos fixed (B-8 read "t = 12" for $t = \tfrac12$, and B-9 labelled its points $P_1$ to $P_4$). Every number in the solutions, and every answer picture, is computed and checked by `scripts/diagrams/cg_papers.py` (its `bank()` function). More questions get added to each topic over time, including any written for a checkpoint or mock that didn't make the final paper.
