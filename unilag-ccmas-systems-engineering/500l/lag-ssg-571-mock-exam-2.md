---
id: e49e3c4e-d814-402c-a528-928487f3bf8e
kind: exam
minutes: 120
choose: 4
---

# LAG-SSG 571 Mock Exam 2

This paper covers meshes, shapes made by rules, classes, matrices, projective transformations, shading, textures, and solid modelling through an API. Sit it closed book, on paper, in one go. You need a calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) A pyramid in memory
<!-- q: open id="4d419e35" marks="7" -->

A closed pyramid has a square base, and its base is cut into two triangles. Every position takes 12 bytes, and every index takes 2 bytes. Find the bytes for an indexed mesh, and the bytes without an index buffer. (7 marks)

<details><summary>Solution</summary>

**What we know:** 5 corners, 4 sides plus 2 base triangles, so 6 triangles; 12 bytes a position, 2 bytes an index. **What we want:** indexed $= ?$, not indexed $= ?$

Counting the corners and triangles earns (1 mark).

$$\begin{aligned}
\text{indices} &= 3 \times \text{triangles} &&\text{put the value in} \\
\text{indices} &= 3 \times 6 &&\text{multiply} \\
\text{indices} &= \mathbf{18}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\text{indexed} &= (\text{vertices} \times 12) + (\text{indices} \times 2) &&\text{put the values in} \\
\text{indexed} &= (5 \times 12) + (18 \times 2) &&\text{multiply in the first bracket} \\
\text{indexed} &= 60 + (18 \times 2) &&\text{multiply in the bracket} \\
\text{indexed} &= 60 + 36 &&\text{add} \\
\text{indexed} &= \mathbf{96 \text{ bytes}}
\end{aligned}$$

This earns (3 marks).

Without indices, each of the 18 corners is stored in full:

$$\begin{aligned}
\text{not indexed} &= \text{corners} \times 12 &&\text{put the value in} \\
\text{not indexed} &= 18 \times 12 &&\text{multiply} \\
\text{not indexed} &= \mathbf{216 \text{ bytes}}
\end{aligned}$$

This earns (2 marks).

![A pyramid with five numbered corners and its base cut into two triangles by a dashed line](../../computer-graphics/images/ssg571-m2-pyramid.svg)

**Revise:** [[computer-graphics/26-geometry-and-meshes|Geometry and Meshes]].

</details>

### (b) Is it closed?
<!-- q: open id="8089036d" marks="5" -->

A closed pyramid has 5 corners, 9 edges and 6 triangles. Check it with Euler's formula. Then the two triangles of the base are taken away, together with the edge that they shared. Find $V - E + F$ again, and say what it tells you. (5 marks)

<details><summary>Solution</summary>

**What we know:** first $V = 5$, $E = 9$, $F = 6$; then $V = 5$, $E = 8$, $F = 4$. **What we want:** $V - E + F = ?$ for each

Finding the second counts earns (1 mark).

$$\begin{aligned}
\chi &= V - E + F &&\text{put the values in} \\
\chi &= 5 - 9 + 6 &&\text{subtract} \\
\chi &= -4 + 6 &&\text{add} \\
\chi &= \mathbf{2}
\end{aligned}$$

This earns (2 marks). It is 2, so the pyramid is closed.

$$\begin{aligned}
\chi &= V - E + F &&\text{put the values in} \\
\chi &= 5 - 8 + 4 &&\text{subtract} \\
\chi &= -3 + 4 &&\text{add} \\
\chi &= \mathbf{1}
\end{aligned}$$

This earns (1 mark). It is no longer 2, so the mesh is open: you can look in from below (1 mark). (The letter $\chi$ is only a short name for $V - E + F$.)

**Revise:** [[computer-graphics/26-geometry-and-meshes|Geometry and Meshes]].

</details>

### (c) One corner, three copies
<!-- q: open id="ce325b8d" marks="3" -->

A cube has 8 corners, but many programs store 24 vertices for it. Why? (3 marks)

<details><summary>Solution</summary>

- A vertex isn't only a position. It also carries a normal, the direction that the surface faces (1 mark).
- At a corner of the cube three faces meet, and they face three different ways, so the corner is stored three times (1 mark).
- With 8 corners stored 3 times each, that makes 24 (1 mark).

**Revise:** [[computer-graphics/26-geometry-and-meshes|Geometry and Meshes]].

</details>

## Question 2

### (a) A line of hills
<!-- q: open id="dd0579d3" marks="7" -->

The line of a hill starts at height 10 where $x = 0$, and ends at height 6 where $x = 8$. Use midpoint displacement twice. The offset at $x = 4$ is $+4$. In the second round, the offset is $-2$ at $x = 2$ and $+1$ at $x = 6$. Find the three new heights. Why are the second offsets smaller? (7 marks)

<details><summary>Solution</summary>

**What we know:** $h_0 = 10$, $h_8 = 6$, offsets $+4$, $-2$, $+1$. **What we want:** $h_4 = ?$, $h_2 = ?$, $h_6 = ?$

$$\begin{aligned}
h_4 &= \dfrac{h_0 + h_8}{2} + \text{offset} &&\text{put the values in} \\
h_4 &= \dfrac{10 + 6}{2} + 4 &&\text{add on top} \\
h_4 &= \dfrac{16}{2} + 4 &&\text{divide} \\
h_4 &= 8 + 4 &&\text{add} \\
h_4 &= \mathbf{12}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
h_2 &= \dfrac{h_0 + h_4}{2} + \text{offset} &&\text{put the values in} \\
h_2 &= \dfrac{10 + 12}{2} - 2 &&\text{add on top} \\
h_2 &= \dfrac{22}{2} - 2 &&\text{divide} \\
h_2 &= 11 - 2 &&\text{subtract} \\
h_2 &= \mathbf{9}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
h_6 &= \dfrac{h_4 + h_8}{2} + \text{offset} &&\text{put the values in} \\
h_6 &= \dfrac{12 + 6}{2} + 1 &&\text{add on top} \\
h_6 &= \dfrac{18}{2} + 1 &&\text{divide} \\
h_6 &= 9 + 1 &&\text{add} \\
h_6 &= \mathbf{10}
\end{aligned}$$

This earns (2 marks).

The first offset makes the big hill, and the later ones only make it rough (1 mark).

![The line of the hill after each round: a straight line from 10 to 6, then a peak of 12 at x = 4, then 9 at x = 2 and 10 at x = 6](../../computer-graphics/images/ssg571-m2-hills.svg)

**Revise:** [[computer-graphics/27-procedural-modelling|Procedural Modelling]].

</details>

### (b) A plant that writes itself
<!-- q: open id="2e6bc948" marks="5" -->

An L-system starts with `X`. Its rules are `X` → `XY` and `Y` → `XX`. Write generations 1, 2 and 3. How many symbols does generation 4 have? (5 marks)

<details><summary>Solution</summary>

Every symbol is replaced at the same time:

- Generation 1: `XY` (1 mark).
- Generation 2: `XY` and then `XX`, so `XYXX` (1 mark).
- Generation 3: `XY`, `XX`, `XY`, `XY`, so `XYXXXYXY` (2 marks).
- Each symbol always becomes two, so the lengths are 1, 2, 4, 8, and generation 4 has **16** symbols (1 mark).

**Revise:** [[computer-graphics/27-procedural-modelling|Procedural Modelling]].

</details>

### (c) The same forest again
<!-- q: open id="0a01bf79" marks="3" -->

A game makes a forest from random numbers. The player saves, closes the game, and opens it the next day. How can the same forest come back without saving the place of every tree? (3 marks)

<details><summary>Solution</summary>

- Save the **seed**, the one number that starts the random generator (1 mark).
- The same seed and the same rule give the same "random" numbers in the same order (1 mark), so every tree grows in the same place as before (1 mark).

**Revise:** [[computer-graphics/27-procedural-modelling|Procedural Modelling]].

</details>

## Question 3

### (a) Is it, or has it?
<!-- q: open id="5b7e829a" marks="4" -->

Say for each pair whether the first class should inherit from the second, or keep it in a field: (i) `Triangle` and `Shape`; (ii) `Bus` and `Mesh`; (iii) `SvgRenderer` and `Renderer`; (iv) `Scene` and `Light`. (4 marks)

<details><summary>Solution</summary>

Ask "is a" or "has a":

- **(i)** A triangle is a shape, so it inherits (1 mark).
- **(ii)** A bus has a mesh, so it keeps one in a field (1 mark).
- **(iii)** An SVG renderer is a renderer, so it inherits (1 mark).
- **(iv)** A scene has lights, so it keeps them in a field (1 mark).

**Revise:** [[computer-graphics/49-object-oriented-graphics-apis|Object-Oriented Graphics APIs]].

</details>

### (b) A new shape
<!-- q: open id="65362a81" marks="6" -->

A drawing program already has this class, and its renderer joins the points that `corners()` gives:

```python
class Shape:
    def corners(self):
        raise NotImplementedError
```

Write a class `Diamond` with a width and a height. Its middle is at $(0, 0)$, and its four corners lie on the axes. Which line of the renderer must change, and what is the name of this idea? (6 marks)

<details><summary>Solution</summary>

```python
class Diamond(Shape):
    def __init__(self, width, height):
        self.width, self.height = width, height

    def corners(self):
        w, h = self.width / 2, self.height / 2
        return [(w, 0), (0, h), (-w, 0), (0, -h)]
```

- It inherits from `Shape` (1 mark), and `__init__` keeps the width and height (1 mark).
- `corners` gives four points with half the width and half the height (1 mark), in order round the shape (1 mark).
- No line of the renderer changes (1 mark), because every shape answers the same call in its own way. This is **polymorphism** (1 mark).

**Revise:** [[computer-graphics/49-object-oriented-graphics-apis|Object-Oriented Graphics APIs]].

</details>

### (c) Changing brushes
<!-- q: open id="303894b8" marks="5" -->

Seven things wait to be drawn: road, tree, road, house, tree, house, road. Things of the same kind share a material, and every change of material takes 0.04 ms, counting the first. Find the time in this order, and the time after sorting by material. (5 marks)

<details><summary>Solution</summary>

**What we know:** the order above, 0.04 ms for each change. **What we want:** time now $= ?$, time after sorting $= ?$

No two neighbours are the same, so there are 7 changes (1 mark):

$$\begin{aligned}
\text{time} &= \text{changes} \times \text{time for one} &&\text{put the values in} \\
\text{time} &= 7 \times 0.04 &&\text{multiply} \\
\text{time} &= \mathbf{0.28 \text{ ms}}
\end{aligned}$$

This earns (1 mark).

Sorted, it is three roads, two trees and two houses, so there are 3 changes (1 mark):

$$\begin{aligned}
\text{time} &= \text{changes} \times \text{time for one} &&\text{put the values in} \\
\text{time} &= 3 \times 0.04 &&\text{multiply} \\
\text{time} &= \mathbf{0.12 \text{ ms}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[computer-graphics/49-object-oriented-graphics-apis|Object-Oriented Graphics APIs]].

</details>

## Question 4

### (a) Write the matrix
<!-- q: open id="d74d0d43" marks="6" -->

Using column vectors, write the 3 × 3 matrix that (i) moves a shape 5 to the left and 2 up; (ii) flips it in the $y$-axis, like a mirror; (iii) makes it three times as wide without changing its height. (6 marks)

<details><summary>Solution</summary>

$$\text{(i)}\ \begin{pmatrix} 1 & 0 & -5 \\ 0 & 1 & 2 \\ 0 & 0 & 1 \end{pmatrix}$$

This earns (2 marks). The move stands in the last column, and left is negative.

$$\text{(ii)}\ \begin{pmatrix} -1 & 0 & 0 \\ 0 & 1 & 0 \\ 0 & 0 & 1 \end{pmatrix}$$

This earns (2 marks). Only $x$ changes its sign.

$$\text{(iii)}\ \begin{pmatrix} 3 & 0 & 0 \\ 0 & 1 & 0 \\ 0 & 0 & 1 \end{pmatrix}$$

This earns (2 marks).

**Revise:** [[computer-graphics/14-2d-and-3d-transformations-1|2D and 3D Transformations 1]].

</details>

### (b) Growing about a corner
<!-- q: open id="562ee303" marks="5" -->

A window in a house plan has its bottom left corner at $(3, 1)$ and its top right corner at $(5, 4)$. Make it twice as big, but keep the bottom left corner where it is. Name the three steps in order, and find the new top right corner. (5 marks)

<details><summary>Solution</summary>

The steps are: move $(3, 1)$ to the origin, scale by 2, and move back by $(3, 1)$ (2 marks).

**What we know:** fixed corner $(3, 1)$, other corner $(5, 4)$, scale 2. **What we want:** $(x', y') = ?$

$$\begin{aligned}
(x', y') &= 2 \times \left((x,\ y) - (3,\ 1)\right) + (3,\ 1) &&\text{put the values in} \\
(x', y') &= 2 \times \left((5,\ 4) - (3,\ 1)\right) + (3,\ 1) &&\text{subtract in the bracket} \\
(x', y') &= 2 \times (2,\ 3) + (3,\ 1) &&\text{multiply} \\
(x', y') &= (4,\ 6) + (3,\ 1) &&\text{add each pair} \\
(x', y') &= \mathbf{(7,\ 7)}
\end{aligned}$$

This earns (3 marks).

![A small window from (3, 1) to (5, 4), and the bigger window from (3, 1) to (7, 7). Both have the same bottom left corner](../../computer-graphics/images/ssg571-m2-window.svg)

**Revise:** [[computer-graphics/14-2d-and-3d-transformations-1|2D and 3D Transformations 1]].

</details>

### (c) Far things look small
<!-- q: open id="26c7895a" marks="4" -->

With column vectors, a projective transformation has the matrix below. Find where it sends the points $(4, 2)$ and $(4, 6)$.

$$\begin{pmatrix} 1 & 0 & 0 \\ 0 & 1 & 0 \\ 0 & 0.5 & 1 \end{pmatrix}$$ (4 marks)

<details><summary>Solution</summary>

The top two rows leave $x$ and $y$ alone. The bottom row gives $h = 0.5y + 1$, and at the end we divide by $h$.

**What we know:** $(4, 2)$ and $(4, 6)$. **What we want:** $h = ?$ and the new point $= ?$ for each

$$\begin{aligned}
h &= 0.5y + 1 &&\text{put the value in} \\
h &= 0.5(2) + 1 &&\text{multiply} \\
h &= 1 + 1 &&\text{add} \\
h &= \mathbf{2}
\end{aligned}$$

$$\begin{aligned}
(x', y') &= \left(\dfrac{x}{h},\ \dfrac{y}{h}\right) &&\text{put the values in} \\
(x', y') &= \left(\dfrac{4}{2},\ \dfrac{2}{2}\right) &&\text{divide each one} \\
(x', y') &= \mathbf{(2,\ 1)}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
h &= 0.5y + 1 &&\text{put the value in} \\
h &= 0.5(6) + 1 &&\text{multiply} \\
h &= 3 + 1 &&\text{add} \\
h &= \mathbf{4}
\end{aligned}$$

$$\begin{aligned}
(x', y') &= \left(\dfrac{x}{h},\ \dfrac{y}{h}\right) &&\text{put the values in} \\
(x', y') &= \left(\dfrac{4}{4},\ \dfrac{6}{4}\right) &&\text{divide each one} \\
(x', y') &= \mathbf{(1,\ 1.5)}
\end{aligned}$$

This earns (2 marks). Both points had $x = 4$, but the farther one came nearer to the middle, as the edge of a long road does.

**Revise:** [[computer-graphics/14-2d-and-3d-transformations-1|2D and 3D Transformations 1]].

</details>

## Question 5

### (a) Where is the light worked out?
<!-- q: open id="82b12509" marks="6" -->

A ball is made of triangles. Say where the light is worked out in flat, Gouraud and Phong shading, and what the ball looks like with each one. A small bright spot falls in the middle of one big triangle. Which method loses it? (6 marks)

<details><summary>Solution</summary>

- **Flat:** once for each triangle (1 mark). You can see every triangle, so the ball looks like a cut stone.
- **Gouraud:** at the corners, and the colours are blended across the triangle (1 mark). The ball looks smooth, but its bright spots are poor.
- **Phong:** at every pixel, using a blended normal (1 mark). The ball looks smooth, with clean bright spots.
- What each one looks like earns (1 mark).
- Gouraud loses the spot (1 mark). It works out the light only at the corners, and the spot isn't at any corner (1 mark).

**Revise:** [[computer-graphics/30-shading|Shading]].

</details>

### (b) Between four dots
<!-- q: open id="d1b0a2d4" marks="5" -->

Four neighbouring texels have the values 40 at $(0, 0)$, 80 at $(1, 0)$, 120 at $(0, 1)$ and 200 at $(1, 1)$. Use bilinear filtering to find the value at $(0.5, 0.25)$. (5 marks)

<details><summary>Solution</summary>

**What we know:** $v_{00} = 40$, $v_{10} = 80$, $v_{01} = 120$, $v_{11} = 200$, $x = 0.5$, $y = 0.25$. **What we want:** bottom $= ?$, top $= ?$, value $= ?$

$$\begin{aligned}
\text{bottom} &= v_{00} + x(v_{10} - v_{00}) &&\text{put the values in} \\
\text{bottom} &= 40 + 0.5(80 - 40) &&\text{subtract in the bracket} \\
\text{bottom} &= 40 + 0.5(40) &&\text{multiply} \\
\text{bottom} &= 40 + 20 &&\text{add} \\
\text{bottom} &= \mathbf{60}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\text{top} &= v_{01} + x(v_{11} - v_{01}) &&\text{put the values in} \\
\text{top} &= 120 + 0.5(200 - 120) &&\text{subtract in the bracket} \\
\text{top} &= 120 + 0.5(80) &&\text{multiply} \\
\text{top} &= 120 + 40 &&\text{add} \\
\text{top} &= \mathbf{160}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\text{value} &= \text{bottom} + y(\text{top} - \text{bottom}) &&\text{put the values in} \\
\text{value} &= 60 + 0.25(160 - 60) &&\text{subtract in the bracket} \\
\text{value} &= 60 + 0.25(100) &&\text{multiply} \\
\text{value} &= 60 + 25 &&\text{add} \\
\text{value} &= \mathbf{85}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[computer-graphics/31-textures-and-sampling|Textures and Sampling]].

</details>

### (c) The small copies
<!-- q: open id="70064479" marks="4" -->

A wall uses a 256 × 256 texture. The wall is so far away that one pixel covers 8 × 8 texels. Which mipmap level should be read, and how big is the texture at that level? What would you see without mipmaps when the camera moves? (4 marks)

<details><summary>Solution</summary>

**What we know:** 8 texels across one pixel, level 0 is 256 texels wide. **What we want:** level $= ?$, width $= ?$

$$\begin{aligned}
\text{level} &= \log_2(\text{texels across one pixel}) &&\text{put the value in} \\
\text{level} &= \log_2 8 &&\text{ask: 2 to what power is 8?} \\
\text{level} &= \mathbf{3}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\text{width} &= \dfrac{256}{2^{\text{level}}} &&\text{put the value in} \\
\text{width} &= \dfrac{256}{2^3} &&\text{work out the power} \\
\text{width} &= \dfrac{256}{8} &&\text{divide} \\
\text{width} &= \mathbf{32 \text{ texels}}
\end{aligned}$$

This earns (1 mark), so that level is 32 × 32. Without mipmaps the wall would shimmer as the camera moves (1 mark).

**Revise:** [[computer-graphics/31-textures-and-sampling|Textures and Sampling]].

</details>

## Question 6

### (a) Building a bracket
<!-- q: open id="6214dd96" marks="5" -->

Put these steps of making a bracket in a parametric CAD package in order: (i) round the edges with a fillet; (ii) draw a rectangle on a plane; (iii) extrude it into a solid; (iv) give the rectangle its width and height. Then say what the history tree lets you do. (5 marks)

<details><summary>Solution</summary>

- The order is (ii), (iv), (iii), (i): sketch, constrain, extrude, fillet (3 marks).
- The history tree keeps every step in order, so you can go back and change one, such as the width (1 mark). Every later step is then worked out again by itself (1 mark).

**Revise:** [[engineering-design-and-prototyping/20-cad-and-simulation|CAD and Simulation]].

</details>

### (b) The edge of a black roof
<!-- q: open id="38dd4fea" marks="4" -->

The edge of a black roof (value 0) crosses a pixel, and the sky behind it is white (value 1). The renderer takes 16 samples in the pixel, and 10 of them hit the roof. What value does the pixel get? What would it get from one sample in the middle, if the middle hits the roof? (4 marks)

<details><summary>Solution</summary>

**What we know:** 16 samples, 10 of them 0, so 6 of them 1. **What we want:** value $= ?$

$$\begin{aligned}
\text{value} &= \dfrac{\text{sum of the samples}}{\text{number of samples}} &&\text{put the values in} \\
\text{value} &= \dfrac{6}{16} &&\text{divide} \\
\text{value} &= \mathbf{0.375}
\end{aligned}$$

The formula earns (1 mark), and the answer earns (2 marks).

With one sample it gets 0, plain black, so the edge of the roof looks like stairs (1 mark).

**Revise:** [[computer-graphics/25-how-rendering-works|How Rendering Works]].

</details>

### (c) The tube that came out solid
<!-- q: open id="f0dfad26" marks="6" -->

A student makes a tube with a solid modelling API. It should have an outer radius of 10 mm, an inner radius of 8 mm and a length of 50 mm. The program prints a volume of 15,708 mm³. Work out the right volume, and find what the program did wrong. (6 marks)

<details><summary>Solution</summary>

**What we know:** $R = 10$ mm, $r = 8$ mm, $L = 50$ mm. **What we want:** $V = ?$

$$\begin{aligned}
V &= \pi (R^2 - r^2) L &&\text{put the values in} \\
V &= \pi (10^2 - 8^2) \times 50 &&\text{square 10} \\
V &= \pi (100 - 8^2) \times 50 &&\text{square 8} \\
V &= \pi (100 - 64) \times 50 &&\text{subtract in the bracket} \\
V &= \pi \times 36 \times 50 &&\text{multiply the numbers} \\
V &= \pi \times 1800 &&\text{multiply} \\
V &= \mathbf{5654.9 \text{ mm}^3}
\end{aligned}$$

The formula earns (1 mark), and the answer earns (2 marks).

The printed volume is too big. Try a solid rod with no hole:

$$\begin{aligned}
V &= \pi R^2 L &&\text{put the values in} \\
V &= \pi \times 10^2 \times 50 &&\text{square 10} \\
V &= \pi \times 100 \times 50 &&\text{multiply the numbers} \\
V &= \pi \times 5000 &&\text{multiply} \\
V &= \mathbf{15{,}708 \text{ mm}^3}
\end{aligned}$$

This earns (2 marks). It is the number that the program printed, so the hole was never cut out (1 mark).

![The end of the tube, a ring with an outer radius of 10 and an inner radius of 8, beside the end of the solid rod that the program made](../../computer-graphics/images/ssg571-m2-tube.svg)

**Revise:** [[computer-graphics/49-object-oriented-graphics-apis|Object-Oriented Graphics APIs]].

</details>

## About this mock exam

We hold no past paper for LAG-SSG 571, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three LAG-SSG 571 mocks together touch every topic on the course page. The shapes and their numbers are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ccmas571_mocks.py`.
