---
id: 6e663358-47f4-4f8a-82b6-92a92165fd21
kind: exam
minutes: 120
choose: 4
---

# LAG-SSG 571 Mock Exam 1

This paper covers how a picture is made, drawing a line with DDA, homogeneous coordinates, a Bézier curve, scenes made of objects, shading, textures and parametric CAD. Sit it closed book, on paper, in one go. You need a calculator and squared paper.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Two ways to make a picture
<!-- q: open id="40aaf410" marks="5" -->

A company wants a real-time game about danfo drivers, and also one beautiful still picture of a danfo with a shiny mirror. Name the two methods of rendering, say what each one loops over, and choose one for each job, with a reason. (5 marks)

<details><summary>Solution</summary>

- **Rasterisation** loops over the triangles, and asks which pixels each one covers (1 mark).
- **Ray tracing** loops over the pixels, and asks what each one sees (1 mark).
- The game takes rasterisation (1 mark), because a new picture is needed many times in a second and rasterisation is fast.
- The still picture takes ray tracing (1 mark). In the mirror you see other things in the scene. A ray can bounce off the mirror and go and look, but a triangle being rasterised knows nothing about the others (1 mark).

**Revise:** [[computer-graphics/25-how-rendering-works|How Rendering Works]].

</details>

### (b) Who is in front?
<!-- q: open id="3d7486c9" marks="5" -->

Three triangles cover the same pixel. In the order they are drawn, their depths (how far they are from the camera) are 6 m (yellow), 2.5 m (green) and 4 m (red). The nearest depth so far is kept for each pixel, and it starts very large.

Go through the three triangles and say what happens at each. What colour is the pixel at the end? Would another drawing order change it? (5 marks)

<details><summary>Solution</summary>

- **Yellow, 6 m:** nearer than the very large start, so the pixel turns yellow and keeps 6 (1 mark).
- **Green, 2.5 m:** 2.5 is less than 6, so the pixel turns green and keeps 2.5 (1 mark).
- **Red, 4 m:** 4 isn't less than 2.5, so red is thrown away (1 mark).
- The pixel ends **green** (1 mark).
- No. The nearest one wins in any order (1 mark).

**Revise:** [[computer-graphics/25-how-rendering-works|How Rendering Works]].

</details>

### (c) Less noise, more waiting
<!-- q: open id="1c95cfbb" marks="5" -->

A ray-traced picture uses 100 samples in each pixel, and its noise is 0.08. How many samples does each pixel need for the noise to fall to 0.02? The picture took 3 minutes before. How long will it take now? (5 marks)

<details><summary>Solution</summary>

**What we know:** $N_1 = 100$ samples, noise$_1 = 0.08$, noise$_2 = 0.02$, first time 3 minutes. Noise goes like $\dfrac{1}{\sqrt{N}}$. **What we want:** $N_2 = ?$, new time $= ?$

$$\begin{aligned}
N_2 &= N_1 \times \left(\dfrac{\text{noise}_1}{\text{noise}_2}\right)^2 &&\text{put the values in} \\
N_2 &= 100 \times \left(\dfrac{0.08}{0.02}\right)^2 &&\text{divide in the bracket} \\
N_2 &= 100 \times 4^2 &&\text{square 4} \\
N_2 &= 100 \times 16 &&\text{multiply} \\
N_2 &= \mathbf{1600 \text{ samples}}
\end{aligned}$$

The formula earns (1 mark), and the answer earns (2 marks).

The time grows with the samples, and there are 16 times as many:

$$\begin{aligned}
\text{time} &= 16 \times \text{first time} &&\text{put the value in} \\
\text{time} &= 16 \times 3 &&\text{multiply} \\
\text{time} &= \mathbf{48 \text{ minutes}}
\end{aligned}$$

This earns (2 marks). A quarter of the noise costs sixteen times the waiting.

**Revise:** [[computer-graphics/25-how-rendering-works|How Rendering Works]].

</details>

## Question 2

### (a) A DDA table
<!-- q: open id="b0f8028b" marks="7" -->

Use the DDA algorithm to draw the line from $(1, 2)$ to $(6, 4)$. Show the increments and the table, and plot the pixels on squared paper. (7 marks)

<details><summary>Solution</summary>

**What we know:** start $(1, 2)$, end $(6, 4)$, so $\Delta x = 5$ and $\Delta y = 2$. **What we want:** steps $= ?$, $x_{inc} = ?$, $y_{inc} = ?$, the pixels $= ?$

The bigger change is 5, so there are **5 steps** (1 mark).

$$\begin{aligned}
x_{inc} &= \dfrac{\Delta x}{\text{steps}} &&\text{put the values in} \\
x_{inc} &= \dfrac{5}{5} &&\text{divide} \\
x_{inc} &= \mathbf{1}
\end{aligned}$$

$$\begin{aligned}
y_{inc} &= \dfrac{\Delta y}{\text{steps}} &&\text{put the values in} \\
y_{inc} &= \dfrac{2}{5} &&\text{divide} \\
y_{inc} &= \mathbf{0.4}
\end{aligned}$$

The increments earn (2 marks).

| Step | $x$ | $y$ | Pixel |
| :-: | :-: | :-: | :-: |
| 0 | 1 | 2 | (1, 2) |
| 1 | 2 | 2.4 | (2, 2) |
| 2 | 3 | 2.8 | (3, 3) |
| 3 | 4 | 3.2 | (4, 3) |
| 4 | 5 | 3.6 | (5, 4) |
| 5 | 6 | 4 | (6, 4) |

The table earns (3 marks), and the plot earns (1 mark).

![The line from (1, 2) to (6, 4) on a grid, with the six pixels (1, 2), (2, 2), (3, 3), (4, 3), (5, 4) and (6, 4) filled](../../computer-graphics/images/ssg571-m1-dda.svg)

**Revise:** [[computer-graphics/03-line-drawing-and-antialiasing-1|Line Drawing and Antialiasing 1]].

</details>

### (b) The wrong number of steps
<!-- q: open id="c8a7069c" marks="4" -->

For the line from $(1, 2)$ to $(6, 4)$, another student used 2 steps, because $\Delta y = 2$. Find the three places that the student lands on, and say what is wrong with the line on the screen. (4 marks)

<details><summary>Solution</summary>

**What we know:** start $(1, 2)$, $\Delta x = 5$, $\Delta y = 2$, steps $= 2$. **What we want:** $x_{inc} = ?$, $y_{inc} = ?$, the places $= ?$

$$\begin{aligned}
x_{inc} &= \dfrac{\Delta x}{\text{steps}} &&\text{put the values in} \\
x_{inc} &= \dfrac{5}{2} &&\text{divide} \\
x_{inc} &= \mathbf{2.5}
\end{aligned}$$

$$\begin{aligned}
y_{inc} &= \dfrac{\Delta y}{\text{steps}} &&\text{put the values in} \\
y_{inc} &= \dfrac{2}{2} &&\text{divide} \\
y_{inc} &= \mathbf{1}
\end{aligned}$$

The increments earn (1 mark).

- The places are $(1, 2)$, $(3.5, 3)$ and $(6, 4)$ (1 mark).
- Only three pixels light up, with whole columns empty between them, so the line is dotted (1 mark).
- Counting by the bigger change moves at most one pixel at a time, so no gap can open (1 mark).

**Revise:** [[computer-graphics/03-line-drawing-and-antialiasing-1|Line Drawing and Antialiasing 1]].

</details>

### (c) A steep one
<!-- q: open id="b4c3471f" marks="4" -->

For the line from $(2, 1)$ to $(4, 9)$, find the number of steps and both increments. Which coordinate goes up by 1 every time? (4 marks)

<details><summary>Solution</summary>

**What we know:** start $(2, 1)$, end $(4, 9)$, so $\Delta x = 2$ and $\Delta y = 8$. **What we want:** steps $= ?$, $x_{inc} = ?$, $y_{inc} = ?$

The bigger change is 8, so there are **8 steps** (1 mark).

$$\begin{aligned}
x_{inc} &= \dfrac{\Delta x}{\text{steps}} &&\text{put the values in} \\
x_{inc} &= \dfrac{2}{8} &&\text{divide} \\
x_{inc} &= \mathbf{0.25}
\end{aligned}$$

$$\begin{aligned}
y_{inc} &= \dfrac{\Delta y}{\text{steps}} &&\text{put the values in} \\
y_{inc} &= \dfrac{8}{8} &&\text{divide} \\
y_{inc} &= \mathbf{1}
\end{aligned}$$

Each increment earns 1, so that is (2 marks). $y$ goes up by 1 every time (1 mark), because the line is steep.

**Revise:** [[computer-graphics/03-line-drawing-and-antialiasing-1|Line Drawing and Antialiasing 1]].

</details>

## Question 3

### (a) Why a third number?
<!-- q: open id="860768a9" marks="4" -->

A flat picture has only $x$ and $y$. Why do we write its points with a third number, as $(x, y, 1)$? And what does it mean when the third number is 0? (4 marks)

<details><summary>Solution</summary>

- Turning and stretching can be done by a 2 × 2 matrix, but moving can't, because it adds a number (1 mark).
- With a third number, moving also becomes a multiplication, by a 3 × 3 matrix (1 mark). So a whole chain of changes can be multiplied into one matrix (1 mark).
- With a 0 it is a direction, not a point. Moving doesn't change it (1 mark).

**Revise:** [[computer-graphics/14-2d-and-3d-transformations-1|2D and 3D Transformations 1]].

</details>

### (b) Order matters
<!-- q: open id="508b3ec8" marks="7" -->

The corner of a shape is at $(2, 5)$. $S$ makes everything twice as big about the origin, and $T$ moves everything by $(3, -1)$. Find where the corner goes (i) with $S$ first and then $T$, and (ii) with $T$ first and then $S$. With column vectors, which product of matrices is (i)? (7 marks)

<details><summary>Solution</summary>

**What we know:** corner $(2, 5)$, scale 2, move $(3, -1)$. **What we want:** the corner for (i) $= ?$, the corner for (ii) $= ?$

**(i) Scale, then move.**

$$\begin{aligned}
(x', y') &= 2 \times (x,\ y) + (3,\ -1) &&\text{put the values in} \\
(x', y') &= 2 \times (2,\ 5) + (3,\ -1) &&\text{multiply} \\
(x', y') &= (4,\ 10) + (3,\ -1) &&\text{add each pair} \\
(x', y') &= \mathbf{(7,\ 9)}
\end{aligned}$$

This earns (3 marks).

**(ii) Move, then scale.**

$$\begin{aligned}
(x', y') &= 2 \times \left((x,\ y) + (3,\ -1)\right) &&\text{put the values in} \\
(x', y') &= 2 \times \left((2,\ 5) + (3,\ -1)\right) &&\text{add in the bracket} \\
(x', y') &= 2 \times (5,\ 4) &&\text{multiply} \\
(x', y') &= \mathbf{(10,\ 8)}
\end{aligned}$$

This earns (3 marks).

The product for (i) is $TS$ (1 mark). The one nearest the point works first.

**Revise:** [[computer-graphics/14-2d-and-3d-transformations-1|2D and 3D Transformations 1]].

</details>

### (c) Back to ordinary numbers
<!-- q: open id="c95d7930" marks="4" -->

After a projective transformation, a point has the homogeneous coordinates $(6, 9, 3)$. Find the ordinary point. Is $(8, 12, 4)$ the same point? (4 marks)

<details><summary>Solution</summary>

**What we know:** $x_h = 6$, $y_h = 9$, $h = 3$; and then $x_h = 8$, $y_h = 12$, $h = 4$. **What we want:** both ordinary points $= ?$

$$\begin{aligned}
(x, y) &= \left(\dfrac{x_h}{h},\ \dfrac{y_h}{h}\right) &&\text{put the values in} \\
(x, y) &= \left(\dfrac{6}{3},\ \dfrac{9}{3}\right) &&\text{divide each one} \\
(x, y) &= \mathbf{(2,\ 3)}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
(x, y) &= \left(\dfrac{x_h}{h},\ \dfrac{y_h}{h}\right) &&\text{put the values in} \\
(x, y) &= \left(\dfrac{8}{4},\ \dfrac{12}{4}\right) &&\text{divide each one} \\
(x, y) &= \mathbf{(2,\ 3)}
\end{aligned}$$

Yes, it is the same point (2 marks).

**Revise:** [[computer-graphics/14-2d-and-3d-transformations-1|2D and 3D Transformations 1]].

</details>

## Question 4

### (a) A point on a curve
<!-- q: open id="1948f7d6" marks="7" -->

A curve has the control points $P_0 = (0, 0)$, $P_1 = (4, 8)$ and $P_2 = (8, 0)$. Use the three line steps to find the point at $t = 0.25$. (7 marks)

<details><summary>Solution</summary>

**What we know:** $P_0 = (0, 0)$, $P_1 = (4, 8)$, $P_2 = (8, 0)$, $t = 0.25$. **What we want:** $Q = ?$, $R = ?$, $C = ?$

$$\begin{aligned}
Q &= P_0 + t(P_1 - P_0) &&\text{put the values in} \\
Q &= (0,\ 0) + 0.25(4,\ 8) &&\text{multiply} \\
Q &= (0,\ 0) + (1,\ 2) &&\text{add} \\
Q &= \mathbf{(1,\ 2)}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
R &= P_1 + t(P_2 - P_1) &&\text{put the values in} \\
R &= (4,\ 8) + 0.25(4,\ -8) &&\text{multiply} \\
R &= (4,\ 8) + (1,\ -2) &&\text{add} \\
R &= \mathbf{(5,\ 6)}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
C &= Q + t(R - Q) &&\text{put the values in} \\
C &= (1,\ 2) + 0.25(4,\ 4) &&\text{multiply} \\
C &= (1,\ 2) + (1,\ 1) &&\text{add} \\
C &= \mathbf{(2,\ 3)}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[computer-graphics/19-curves-1|Curves 1]].

</details>

### (b) Does it touch?
<!-- q: open id="6cabd88c" marks="3" -->

For a curve with three control points, which of them does the curve always pass through? What does the other one do? (3 marks)

<details><summary>Solution</summary>

- It starts at $P_0$, where $t = 0$ (1 mark), and ends at $P_2$, where $t = 1$ (1 mark).
- $P_1$ pulls the curve towards itself like a magnet, but the curve usually doesn't touch it (1 mark).

**Revise:** [[computer-graphics/19-curves-1|Curves 1]].

</details>

### (c) Draw it
<!-- q: sketch id="f638385e" marks="5" -->

Draw the curve with $P_0 = (0, 0)$, $P_1 = (4, 8)$ and $P_2 = (8, 0)$. Show the two straight lines between the control points, and the helper points $Q = (1, 2)$, $R = (5, 6)$ and $C = (2, 3)$ for $t = 0.25$. (5 marks)

<details><summary>Solution</summary>

![A curve that starts at (0, 0), rises to a height of 4 and ends at (8, 0). The control lines go up to (4, 8). Q is at (1, 2), R at (5, 6), and C at (2, 3) is on the curve, a quarter of the way from Q to R](../../computer-graphics/images/ssg571-m1-curve.svg)

**What to check in your drawing:**

- The two straight lines go from $(0, 0)$ up to $(4, 8)$ and down to $(8, 0)$ (1 mark).
- The curve starts and ends at the right points, and its top is well below $P_1$ (2 marks).
- $Q$ is on the first line and $R$ is on the second (1 mark).
- $C$ is on the line from $Q$ to $R$, and on the curve (1 mark).

**Revise:** [[computer-graphics/19-curves-1|Curves 1]].

</details>

## Question 5

### (a) Finding the classes
<!-- q: open id="3fad81b1" marks="5" -->

A program draws a bus stop with one bus, its four wheels, and a hundred people waiting. For each of `Mesh`, `Material` and `Node`, say what it keeps. Then say how many wheel meshes the program needs, and why the wheels should hang on the bus. (5 marks)

<details><summary>Solution</summary>

- `Mesh` keeps the shape (1 mark).
- `Material` keeps the look: the shaders, the colour and the textures (1 mark).
- `Node` keeps the place, points to a mesh and a material, and holds its children (1 mark).
- One wheel mesh is enough, because all four wheels point to it (1 mark).
- A wheel that hangs on the bus is measured from the bus, so when the bus moves, the wheels go along by themselves (1 mark).

**Revise:** [[computer-graphics/49-object-oriented-graphics-apis|Object-Oriented Graphics APIs]].

</details>

### (b) Seats in a stadium
<!-- q: open id="7d2ac706" marks="5" -->

One seat has 1,200 vertices of 32 bytes each. A stadium has 500 of these seats, and each needs its own place of 64 bytes. How many bytes are used if all the seats share one mesh? How many if every seat has its own copy of the mesh, without counting the places? (5 marks)

<details><summary>Solution</summary>

**What we know:** 1,200 vertices, 32 bytes each, 500 seats, 64 bytes a place. **What we want:** bytes when shared $= ?$, bytes for the copies $= ?$

$$\begin{aligned}
\text{one mesh} &= \text{vertices} \times \text{bytes each} &&\text{put the values in} \\
\text{one mesh} &= 1200 \times 32 &&\text{multiply} \\
\text{one mesh} &= \mathbf{38{,}400 \text{ bytes}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\text{shared} &= \text{one mesh} + (\text{seats} \times \text{one place}) &&\text{put the values in} \\
\text{shared} &= 38{,}400 + (500 \times 64) &&\text{multiply in the bracket} \\
\text{shared} &= 38{,}400 + 32{,}000 &&\text{add} \\
\text{shared} &= \mathbf{70{,}400 \text{ bytes}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\text{copies} &= \text{seats} \times \text{one mesh} &&\text{put the values in} \\
\text{copies} &= 500 \times 38{,}400 &&\text{multiply} \\
\text{copies} &= \mathbf{19{,}200{,}000 \text{ bytes}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[computer-graphics/49-object-oriented-graphics-apis|Object-Oriented Graphics APIs]].

</details>

### (c) The bucket of the digger
<!-- q: open id="81479a21" marks="5" -->

A digger is drawn from above. Its arm stands at $(4, 1)$ and is turned by 90°. The bucket is at $(3, 2)$ as the arm sees it. Where is the bucket in the scene? (5 marks)

<details><summary>Solution</summary>

**What we know:** $p = (3, 2)$, arm at $(4, 1)$, $\cos 90° = 0$, $\sin 90° = 1$. **What we want:** $x' = ?$, $y' = ?$

$$\begin{aligned}
x' &= x + p_x\cos\theta - p_y\sin\theta &&\text{put the values in} \\
x' &= 4 + 3(0) - 2(1) &&\text{multiply the first pair} \\
x' &= 4 + 0 - 2(1) &&\text{multiply} \\
x' &= 4 + 0 - 2 &&\text{work it from the left} \\
x' &= \mathbf{2}
\end{aligned}$$

$$\begin{aligned}
y' &= y + p_x\sin\theta + p_y\cos\theta &&\text{put the values in} \\
y' &= 1 + 3(1) + 2(0) &&\text{multiply the first pair} \\
y' &= 1 + 3 + 2(0) &&\text{multiply} \\
y' &= 1 + 3 + 0 &&\text{add} \\
y' &= \mathbf{4}
\end{aligned}$$

The two formulas earn (1 mark), and each answer earns 2, so that is (4 marks). The bucket is at $(2, 4)$.

![The arm of a digger at (4, 1). Before the turn the bucket is at (7, 3). After a turn of 90 degrees it is at (2, 4)](../../computer-graphics/images/ssg571-m1-digger.svg)

**Revise:** [[computer-graphics/49-object-oriented-graphics-apis|Object-Oriented Graphics APIs]].

</details>

## Question 6

### (a) Light on a wall
<!-- q: open id="a40febed" marks="6" -->

A point on a wall has the normal $\mathbf{n} = (0, 0, 1)$. The direction to the light is $\mathbf{l} = (0, 0.8, 0.6)$. The wall is matte, with the albedo $\rho = (0.5, 0.9, 0.2)$, and the light is white with $L_i = \pi$. Find the colour. What would the colour be if the light were behind the wall? (6 marks)

<details><summary>Solution</summary>

**What we know:** $\mathbf{n} = (0, 0, 1)$, $\mathbf{l} = (0, 0.8, 0.6)$, $\rho = (0.5, 0.9, 0.2)$, $L_i = \pi$. **What we want:** $\mathbf{n} \cdot \mathbf{l} = ?$, $L_o = ?$

$$\begin{aligned}
\mathbf{n} \cdot \mathbf{l} &= n_x l_x + n_y l_y + n_z l_z &&\text{put the values in} \\
\mathbf{n} \cdot \mathbf{l} &= 0(0) + 0(0.8) + 1(0.6) &&\text{multiply the first pair} \\
\mathbf{n} \cdot \mathbf{l} &= 0 + 0(0.8) + 1(0.6) &&\text{multiply the next pair} \\
\mathbf{n} \cdot \mathbf{l} &= 0 + 0 + 1(0.6) &&\text{multiply} \\
\mathbf{n} \cdot \mathbf{l} &= 0 + 0 + 0.6 &&\text{add} \\
\mathbf{n} \cdot \mathbf{l} &= \mathbf{0.6}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
L_o &= \dfrac{\rho}{\pi} \times L_i \times (\mathbf{n} \cdot \mathbf{l}) &&\text{put $L_i$ and the dot product in} \\
L_o &= \dfrac{\rho}{\pi} \times \pi \times 0.6 &&\text{cancel $\pi$} \\
L_o &= \rho \times 0.6 &&\text{put $\rho$ in} \\
L_o &= (0.5,\ 0.9,\ 0.2) \times 0.6 &&\text{multiply each one} \\
L_o &= \mathbf{(0.3,\ 0.54,\ 0.12)}
\end{aligned}$$

The formula earns (1 mark), and the answer earns (2 marks).

Behind the wall, $\mathbf{n} \cdot \mathbf{l}$ is negative, and the formula uses 0 in its place. The colour is black, $(0, 0, 0)$ (1 mark).

**Revise:** [[computer-graphics/30-shading|Shading]].

</details>

### (b) Off the edge of the picture
<!-- q: open id="0b23177c" marks="5" -->

A texture is read at $u = 2.3$ and at $u = -0.4$. Give the place that is really read with (i) repeat and (ii) clamp. Which mode suits floor tiles, and which one suits a label that must appear only once? (5 marks)

<details><summary>Solution</summary>

**What we know:** $u = 2.3$ and $u = -0.4$. **What we want:** $u' = ?$ for each mode

**(i) Repeat**, for $u = 2.3$ and then for $u = -0.4$:

$$\begin{aligned}
u' &= u - \lfloor u \rfloor &&\text{put the value in} \\
u' &= 2.3 - 2 &&\text{subtract} \\
u' &= \mathbf{0.3}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
u' &= u - \lfloor u \rfloor &&\text{put the value in} \\
u' &= -0.4 - (-1) &&\text{subtract} \\
u' &= \mathbf{0.6}
\end{aligned}$$

This earns (1 mark). The floor of $-0.4$ is $-1$, the whole number below it.

**(ii) Clamp:** $2.3$ is past the end, so it reads $1$. $-0.4$ is before the start, so it reads $0$ (1 mark).

Repeat suits the tiles (1 mark), and clamp suits the label (1 mark).

**Revise:** [[computer-graphics/31-textures-and-sampling|Textures and Sampling]].

</details>

### (c) The hole that stays in the middle
<!-- q: open id="946fca8a" marks="4" -->

In a parametric CAD package, a plate is 80 mm wide with a hole in the middle. Designer A places the hole 40 mm from the left edge. Designer B ties the hole to the centre line. The plate is then made 100 mm wide. Where is the hole in each model, and what do we call the thing that B did right? (4 marks)

<details><summary>Solution</summary>

- In A's model the hole is still 40 mm from the left edge, so it is no longer in the middle (1 mark). It is 10 mm away from it (1 mark).
- In B's model the hole moves to 50 mm, the new middle (1 mark).
- This is **design intent**: building the model so that it changes the way that the designer means (1 mark).

**Revise:** [[engineering-design-and-prototyping/20-cad-and-simulation|CAD and Simulation]].

</details>

## About this mock exam

We hold no past paper for LAG-SSG 571, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three LAG-SSG 571 mocks together touch every topic on the course page. The scenes and their numbers are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ccmas571_mocks.py`.
