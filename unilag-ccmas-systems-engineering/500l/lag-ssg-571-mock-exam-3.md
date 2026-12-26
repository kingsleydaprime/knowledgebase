---
id: d84eb6ff-df4f-4811-bb54-0592579ba242
kind: exam
minutes: 120
choose: 4
---

# LAG-SSG 571 Mock Exam 3

This paper covers Bézier curves, a DDA program, noise, several lights, highlights, metals, mistakes in an object-oriented program, choosing an API, textures, and simulation with a CAD model. Sit it closed book, on paper, in one go. You need a calculator and squared paper.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Halfway along
<!-- q: open id="d7e26e1b" marks="6" -->

The edge of a chair is a curve with $P_0 = (2, 1)$, $P_1 = (2, 5)$ and $P_2 = (6, 5)$. Use the three line steps to find the point at $t = 0.5$. (6 marks)

<details><summary>Solution</summary>

**What we know:** $P_0 = (2, 1)$, $P_1 = (2, 5)$, $P_2 = (6, 5)$, $t = 0.5$. **What we want:** $Q = ?$, $R = ?$, $C = ?$

$$\begin{aligned}
Q &= P_0 + t(P_1 - P_0) &&\text{put the values in} \\
Q &= (2,\ 1) + 0.5(0,\ 4) &&\text{multiply} \\
Q &= (2,\ 1) + (0,\ 2) &&\text{add} \\
Q &= \mathbf{(2,\ 3)}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
R &= P_1 + t(P_2 - P_1) &&\text{put the values in} \\
R &= (2,\ 5) + 0.5(4,\ 0) &&\text{multiply} \\
R &= (2,\ 5) + (2,\ 0) &&\text{add} \\
R &= \mathbf{(4,\ 5)}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
C &= Q + t(R - Q) &&\text{put the values in} \\
C &= (2,\ 3) + 0.5(2,\ 2) &&\text{multiply} \\
C &= (2,\ 3) + (1,\ 1) &&\text{add} \\
C &= \mathbf{(3,\ 4)}
\end{aligned}$$

This earns (2 marks).

![A curve from (2, 1) to (6, 5) that bends towards the control point (2, 5). The points at t = 0.5, (3, 4), and at t = 0.75, (4.25, 4.75), are marked on it](../../computer-graphics/images/ssg571-m3-chair.svg)

**Revise:** [[computer-graphics/19-curves-1|Curves 1]].

</details>

### (b) With one formula
<!-- q: open id="3b7ac05d" marks="5" -->

For the same curve, $P_0 = (2, 1)$, $P_1 = (2, 5)$ and $P_2 = (6, 5)$, use the formula for $C(t)$ to find the point at $t = 0.75$. (5 marks)

<details><summary>Solution</summary>

The formula is $C(t) = (1 - t)^2P_0 + 2(1 - t)t\,P_1 + t^2P_2$ (1 mark).

**What we know:** the three points and $t = 0.75$, so $(1 - t)^2 = 0.0625$, $2(1 - t)t = 0.375$ and $t^2 = 0.5625$. **What we want:** $x = ?$, $y = ?$

The three numbers earn (2 marks). They add up to 1, which is a good check.

$$\begin{aligned}
x &= 0.0625x_0 + 0.375x_1 + 0.5625x_2 &&\text{put the values in} \\
x &= 0.0625(2) + 0.375(2) + 0.5625(6) &&\text{multiply the first pair} \\
x &= 0.125 + 0.375(2) + 0.5625(6) &&\text{multiply the next pair} \\
x &= 0.125 + 0.75 + 0.5625(6) &&\text{multiply} \\
x &= 0.125 + 0.75 + 3.375 &&\text{add} \\
x &= \mathbf{4.25}
\end{aligned}$$

$$\begin{aligned}
y &= 0.0625y_0 + 0.375y_1 + 0.5625y_2 &&\text{put the values in} \\
y &= 0.0625(1) + 0.375(5) + 0.5625(5) &&\text{multiply the first pair} \\
y &= 0.0625 + 0.375(5) + 0.5625(5) &&\text{multiply the next pair} \\
y &= 0.0625 + 1.875 + 0.5625(5) &&\text{multiply} \\
y &= 0.0625 + 1.875 + 2.8125 &&\text{add} \\
y &= \mathbf{4.75}
\end{aligned}$$

Each answer earns 1, so that is (2 marks). The point is $(4.25, 4.75)$.

**Revise:** [[computer-graphics/19-curves-1|Curves 1]].

</details>

### (c) Making it straight
<!-- q: open id="1f90e02b" marks="4" -->

The end points stay at $(2, 1)$ and $(6, 5)$, but $P_1$ is moved to $(4, 3)$. What does the curve look like now? Why? (4 marks)

<details><summary>Solution</summary>

- It is a straight line from $(2, 1)$ to $(6, 5)$ (2 marks).
- $(4, 3)$ lies on the straight line between the two ends (1 mark). So $Q$ and $R$ are always on that line, and so is every point between them. Nothing pulls the curve to the side (1 mark).

**Revise:** [[computer-graphics/19-curves-1|Curves 1]].

</details>

## Question 2

### (a) Write the program
<!-- q: open id="0ae74b5a" marks="7" -->

Write a Python function `dda(x1, y1, x2, y2)` that gives back the list of pixels of a line. It must also work when both end points are the same, and it must round halves up. (7 marks)

<details><summary>Solution</summary>

```python
import math

def dda(x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1
    steps = max(abs(dx), abs(dy))
    if steps == 0:
        return [(x1, y1)]
    xinc, yinc = dx / steps, dy / steps
    x, y = x1, y1
    pixels = []
    for _ in range(steps + 1):
        pixels.append((math.floor(x + 0.5), math.floor(y + 0.5)))
        x += xinc
        y += yinc
    return pixels
```

- `dx` and `dy` (1 mark), and the steps from the bigger one without its sign (1 mark).
- One point alone is caught before dividing by 0 (1 mark).
- The two increments (1 mark).
- A loop that lights one pixel more than the number of steps, because the first pixel counts too (1 mark), and that adds both increments (1 mark).
- `math.floor(x + 0.5)` for rounding (1 mark). Python's `round` sends some halves down.

**Revise:** [[computer-graphics/03-line-drawing-and-antialiasing-1|Line Drawing and Antialiasing 1]].

</details>

### (b) Going down
<!-- q: open id="49deae63" marks="6" -->

Use DDA to list the pixels of the line from $(1, 6)$ to $(6, 4)$. (6 marks)

<details><summary>Solution</summary>

**What we know:** start $(1, 6)$, end $(6, 4)$, so $\Delta x = 5$ and $\Delta y = -2$. **What we want:** steps $= ?$, $x_{inc} = ?$, $y_{inc} = ?$, the pixels $= ?$

Without its sign, $\Delta y$ is 2, so the bigger change is 5 and there are **5 steps** (1 mark).

$$\begin{aligned}
x_{inc} &= \dfrac{\Delta x}{\text{steps}} &&\text{put the values in} \\
x_{inc} &= \dfrac{5}{5} &&\text{divide} \\
x_{inc} &= \mathbf{1}
\end{aligned}$$

$$\begin{aligned}
y_{inc} &= \dfrac{\Delta y}{\text{steps}} &&\text{put the values in} \\
y_{inc} &= \dfrac{-2}{5} &&\text{divide} \\
y_{inc} &= \mathbf{-0.4}
\end{aligned}$$

The increments earn (2 marks).

| Step | $x$ | $y$ | Pixel |
| :-: | :-: | :-: | :-: |
| 0 | 1 | 6 | (1, 6) |
| 1 | 2 | 5.6 | (2, 6) |
| 2 | 3 | 5.2 | (3, 5) |
| 3 | 4 | 4.8 | (4, 5) |
| 4 | 5 | 4.4 | (5, 4) |
| 5 | 6 | 4 | (6, 4) |

The table earns (3 marks).

![The falling line from (1, 6) to (6, 4) on a grid, with the pixels (1, 6), (2, 6), (3, 5), (4, 5), (5, 4) and (6, 4) filled](../../computer-graphics/images/ssg571-m3-dda.svg)

**Revise:** [[computer-graphics/03-line-drawing-and-antialiasing-1|Line Drawing and Antialiasing 1]].

</details>

### (c) How many steps?
<!-- q: open id="78553e7c" marks="2" -->

Without a table, say how many steps DDA takes for (i) a line with $\Delta x = 9$ and $\Delta y = -12$, and (ii) a flat line with $\Delta x = -7$. (2 marks)

<details><summary>Solution</summary>

- **(i)** 12 steps (1 mark). We look at the size of the change, not at its sign.
- **(ii)** 7 steps (1 mark).

**Revise:** [[computer-graphics/03-line-drawing-and-antialiasing-1|Line Drawing and Antialiasing 1]].

</details>

## Question 3

### (a) Between two random numbers
<!-- q: open id="761ea4cf" marks="6" -->

Value noise in one dimension keeps 0.4 at $x = 2$ and 0.9 at $x = 3$. The easing is $s(t) = t^2(3 - 2t)$. Find the noise at $x = 2.25$. Why don't we just join the two values with a straight line? (6 marks)

<details><summary>Solution</summary>

**What we know:** $v_2 = 0.4$, $v_3 = 0.9$, $x = 2.25$, so $t = 0.25$. **What we want:** $s = ?$, noise $= ?$

$$\begin{aligned}
s &= t^2(3 - 2t) &&\text{put the value in} \\
s &= 0.25^2(3 - 2(0.25)) &&\text{multiply in the bracket} \\
s &= 0.25^2(3 - 0.5) &&\text{subtract in the bracket} \\
s &= 0.25^2(2.5) &&\text{square 0.25} \\
s &= 0.0625(2.5) &&\text{multiply} \\
s &= \mathbf{0.15625}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\text{noise} &= v_2 + s(v_3 - v_2) &&\text{put the values in} \\
\text{noise} &= 0.4 + 0.15625(0.9 - 0.4) &&\text{subtract in the bracket} \\
\text{noise} &= 0.4 + 0.15625(0.5) &&\text{multiply} \\
\text{noise} &= 0.4 + 0.078125 &&\text{add} \\
\text{noise} &= \mathbf{0.478125}
\end{aligned}$$

This earns (3 marks), and 0.478 is enough. Straight lines would make a sharp corner at every whole number. The easing makes the curve flat there, so the pieces join smoothly (1 mark).

**Revise:** [[computer-graphics/27-procedural-modelling|Procedural Modelling]].

</details>

### (b) Three layers of noise
<!-- q: open id="47226f29" marks="5" -->

At one point of a cloud, three octaves of noise have the values 0.5, 0.3 and 0.9. Their amplitudes are 1, 0.5 and 0.25. Find the fractal Brownian motion (fBm) value. (5 marks)

<details><summary>Solution</summary>

**What we know:** $n = 0.5,\ 0.3,\ 0.9$ and $a = 1,\ 0.5,\ 0.25$. **What we want:** fBm $= ?$

The formula is fBm $= \dfrac{\text{top}}{\text{bottom}}$ (1 mark), where:

$$\begin{aligned}
\text{top} &= a_1 n_1 + a_2 n_2 + a_3 n_3 &&\text{put the values in} \\
\text{top} &= 1(0.5) + 0.5(0.3) + 0.25(0.9) &&\text{multiply the first pair} \\
\text{top} &= 0.5 + 0.5(0.3) + 0.25(0.9) &&\text{multiply the next pair} \\
\text{top} &= 0.5 + 0.15 + 0.25(0.9) &&\text{multiply} \\
\text{top} &= 0.5 + 0.15 + 0.225 &&\text{add} \\
\text{top} &= \mathbf{0.875}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\text{bottom} &= a_1 + a_2 + a_3 &&\text{put the values in} \\
\text{bottom} &= 1 + 0.5 + 0.25 &&\text{add} \\
\text{bottom} &= \mathbf{1.75}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\text{fBm} &= \dfrac{\text{top}}{\text{bottom}} &&\text{put the values in} \\
\text{fBm} &= \dfrac{0.875}{1.75} &&\text{divide} \\
\text{fBm} &= \mathbf{0.5}
\end{aligned}$$

This earns (1 mark).

**Revise:** [[computer-graphics/27-procedural-modelling|Procedural Modelling]].

</details>

### (c) Which rule grows it?
<!-- q: open id="3c3bb3f2" marks="4" -->

Choose noise with several octaves (fBm), midpoint displacement, an L-system or a seed: (i) a fern whose branches carry smaller branches; (ii) the rough line of a mountain against the sky, made by cutting a line in two again and again; (iii) a soft cloud with large and small lumps; (iv) making the same mountain come out on two different phones. (4 marks)

<details><summary>Solution</summary>

- **(i)** An L-system (1 mark).
- **(ii)** Midpoint displacement (1 mark).
- **(iii)** Noise with several octaves (1 mark).
- **(iv)** The same seed (1 mark).

**Revise:** [[computer-graphics/27-procedural-modelling|Procedural Modelling]].

</details>

## Question 4

### (a) Three lamps
<!-- q: open id="ee0391e9" marks="6" -->

A grey point has the albedo $(0.4, 0.4, 0.4)$ and is matte. Lamp A is white, with $\mathbf{n} \cdot \mathbf{l} = 0.5$. Lamp B has the colour $(1, 0.5, 0)$, with $\mathbf{n} \cdot \mathbf{l} = 0.9$. Lamp C is white, with $\mathbf{n} \cdot \mathbf{l} = -0.3$. Every lamp has the strength $\pi$, so the $\pi$ in the formula cancels. Find the colour of the point. (6 marks)

<details><summary>Solution</summary>

**What we know:** albedo $\rho = 0.4$ in every channel; dot products 0.5, 0.9 and $-0.3$; lamp colours white, $(1, 0.5, 0)$ and white. **What we want:** $A = ?$, $B = ?$, $C = ?$, total $= ?$

$$\begin{aligned}
A &= \rho \times (\mathbf{n} \cdot \mathbf{l}) \times \text{colour} &&\text{put the values in} \\
A &= 0.4 \times 0.5 \times (1,\ 1,\ 1) &&\text{multiply the first two} \\
A &= 0.2 \times (1,\ 1,\ 1) &&\text{multiply each one} \\
A &= \mathbf{(0.2,\ 0.2,\ 0.2)}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
B &= \rho \times (\mathbf{n} \cdot \mathbf{l}) \times \text{colour} &&\text{put the values in} \\
B &= 0.4 \times 0.9 \times (1,\ 0.5,\ 0) &&\text{multiply the first two} \\
B &= 0.36 \times (1,\ 0.5,\ 0) &&\text{multiply each one} \\
B &= \mathbf{(0.36,\ 0.18,\ 0)}
\end{aligned}$$

This earns (2 marks).

Lamp C is behind the surface, so it gives $C = (0, 0, 0)$, and never less than that (1 mark).

$$\begin{aligned}
\text{total} &= A + B + C &&\text{put the values in} \\
\text{total} &= (0.2,\ 0.2,\ 0.2) + (0.36,\ 0.18,\ 0) + (0,\ 0,\ 0) &&\text{add each channel} \\
\text{total} &= \mathbf{(0.56,\ 0.38,\ 0.2)}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[computer-graphics/30-shading|Shading]].

</details>

### (b) The bright spot
<!-- q: open id="0eca5a4a" marks="5" -->

A shiny floor has the normal $\mathbf{n} = (0, 0, 1)$. The direction to the light is $\mathbf{l} = (0.8, 0, 0.6)$, and the direction to the eye is $\mathbf{v} = (-0.8, 0, 0.6)$. With $k_s = 0.5$ and $\alpha = 20$, find the Blinn–Phong highlight. Why is it as strong as it can be? (5 marks)

<details><summary>Solution</summary>

**What we know:** $\mathbf{n} = (0, 0, 1)$, $\mathbf{l} = (0.8, 0, 0.6)$, $\mathbf{v} = (-0.8, 0, 0.6)$, $k_s = 0.5$, $\alpha = 20$. **What we want:** $\mathbf{h} = ?$, highlight $= ?$

$$\begin{aligned}
\mathbf{s} &= \mathbf{l} + \mathbf{v} &&\text{put the values in} \\
\mathbf{s} &= (0.8,\ 0,\ 0.6) + (-0.8,\ 0,\ 0.6) &&\text{add each pair} \\
\mathbf{s} &= \mathbf{(0,\ 0,\ 1.2)}
\end{aligned}$$

This earns (1 mark). Its length is 1.2, so:

$$\begin{aligned}
\mathbf{h} &= \dfrac{\mathbf{s}}{\text{length of } \mathbf{s}} &&\text{put the values in} \\
\mathbf{h} &= \dfrac{(0,\ 0,\ 1.2)}{1.2} &&\text{divide each one} \\
\mathbf{h} &= \mathbf{(0,\ 0,\ 1)}
\end{aligned}$$

This earns (1 mark). $\mathbf{h}$ is the same as $\mathbf{n}$, so $\mathbf{n} \cdot \mathbf{h} = 1$.

$$\begin{aligned}
\text{highlight} &= k_s (\mathbf{n} \cdot \mathbf{h})^{\alpha} &&\text{put the values in} \\
\text{highlight} &= 0.5 \times 1^{20} &&\text{work out the power} \\
\text{highlight} &= 0.5 \times 1 &&\text{multiply} \\
\text{highlight} &= \mathbf{0.5}
\end{aligned}$$

This earns (2 marks). The light comes down on one side at the same slant as the eye looks from the other, so the floor sends it straight to the eye, like a mirror (1 mark).

**Revise:** [[computer-graphics/30-shading|Shading]].

</details>

### (c) Gold or plastic?
<!-- q: open id="18b05ff8" marks="4" -->

In physically based rendering, give the metallic value (0 or 1) and say whether the roughness is low or high for (i) a polished gold ring, and (ii) a dull plastic bucket. Which of the two has highlights in its own colour? (4 marks)

<details><summary>Solution</summary>

- **(i)** The ring has metallic 1 and low roughness (1 mark).
- **(ii)** The bucket has metallic 0 and high roughness (1 mark).
- The gold ring (1 mark). A metal colours the light that it reflects, but the highlights of plastic are white under white light (1 mark).

**Revise:** [[computer-graphics/30-shading|Shading]].

</details>

## Question 5

### (a) The wheel that ran away
<!-- q: open id="0f2fca2b" marks="5" -->

In a scene graph, a node keeps its place measured from its parent. A bus stands at $(5, 1)$ and isn't turned. Its wheel should be 1 m along the bus, at $(6, 1)$ in the scene. A student writes:

```python
bus = scene.add(Node(BODY, "yellow", 5, 1))
wheel = bus.add(Node(WHEEL, "black", 6, 1))
```

Where does the wheel really appear, and why? Write the right line for the wheel. (5 marks)

<details><summary>Solution</summary>

**What we know:** bus at $(5, 1)$, wheel written as $(6, 1)$, no turning. **What we want:** place in the scene $= ?$

$$\begin{aligned}
\text{place} &= \text{bus} + \text{wheel} &&\text{put the values in} \\
\text{place} &= (5,\ 1) + (6,\ 1) &&\text{add each pair} \\
\text{place} &= \mathbf{(11,\ 2)}
\end{aligned}$$

This earns (2 marks). The student gave the wheel its place in the scene, so the place of the bus is added twice (1 mark). Measured from the bus, the wheel is at $(1, 0)$:

```python
wheel = bus.add(Node(WHEEL, "black", 1, 0))
```

This earns (2 marks).

**Revise:** [[computer-graphics/49-object-oriented-graphics-apis|Object-Oriented Graphics APIs]].

</details>

### (b) Draw the tree
<!-- q: sketch id="60b6f21b" marks="5" -->

A market has a stall and a lamp post. The stall has a table and an umbrella, and two baskets stand on the table. The lamp hangs on the post. Draw the scene graph. The boy carries the table to another place in the scene: which things move? (5 marks)

<details><summary>Solution</summary>

![A tree with the market at the top. Below it are the stall and the post. The stall holds a table and an umbrella, the table holds two baskets, and the post holds a lamp](../../computer-graphics/images/ssg571-m3-tree.svg)

**What to check in your drawing:**

- The market is at the top, with the stall and the post below it (1 mark).
- The table and the umbrella hang on the stall (1 mark).
- Both baskets hang on the table, and not on the stall (1 mark).
- The lamp hangs on the post (1 mark).
- The table and the two baskets move. The umbrella stays (1 mark).

**Revise:** [[computer-graphics/49-object-oriented-graphics-apis|Object-Oriented Graphics APIs]].

</details>

### (c) Pick the API
<!-- q: open id="91c81770" marks="5" -->

Choose three.js, VTK or CadQuery: (i) a furniture shop wants customers to turn a chair round on its website; (ii) an engineer has the stress at a million points of a bridge and wants a coloured 3D picture; (iii) a workshop needs the same bracket in 200 sizes, as exact solids for its machines. Give a reason for (iii). Then say why these three are easier to use than plain OpenGL. (5 marks)

<details><summary>Solution</summary>

- **(i)** three.js (1 mark).
- **(ii)** VTK (1 mark).
- **(iii)** CadQuery (1 mark). The size is only a number in the code, so a loop makes all 200, as real solids and not as triangles for the screen (1 mark).
- They give you objects such as scenes, meshes and solids, so you don't handle buffers and shaders yourself (1 mark).

**Revise:** [[computer-graphics/49-object-oriented-graphics-apis|Object-Oriented Graphics APIs]].

</details>

## Question 6

### (a) The price of a picture
<!-- q: open id="840543ad" marks="5" -->

A 128 × 128 texture has 3 bytes for each texel. Find the bytes for level 0, and for the whole chain of mipmaps, using the rule that the chain takes $\frac{4}{3}$ of level 0. (5 marks)

<details><summary>Solution</summary>

**What we know:** 128 × 128 texels, 3 bytes each, chain $= \frac{4}{3}$ of level 0. **What we want:** level 0 $= ?$, chain $= ?$

$$\begin{aligned}
\text{level 0} &= \text{width} \times \text{height} \times \text{bytes each} &&\text{put the values in} \\
\text{level 0} &= 128 \times 128 \times 3 &&\text{multiply the first two} \\
\text{level 0} &= 16{,}384 \times 3 &&\text{multiply} \\
\text{level 0} &= \mathbf{49{,}152 \text{ bytes}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\text{chain} &= \dfrac{4}{3} \times \text{level 0} &&\text{put the value in} \\
\text{chain} &= \dfrac{4}{3} \times 49{,}152 &&\text{divide by 3} \\
\text{chain} &= 4 \times 16{,}384 &&\text{multiply} \\
\text{chain} &= \mathbf{65{,}536 \text{ bytes}}
\end{aligned}$$

The formula earns (1 mark), and the answer earns (2 marks). (If you add the levels one by one, you get 65,535. The rule is only 1 byte off.)

**Revise:** [[computer-graphics/31-textures-and-sampling|Textures and Sampling]].

</details>

### (b) Can we trust it?
<!-- q: open id="4750bc04" marks="6" -->

A CAD package predicts the peak stress in a bracket with three meshes, each finer than the last: 104, 119 and 120 MPa. The steel yields at 300 MPa. Has the answer settled? Find the factor of safety. The real bracket is held by two bolts, but the student fixed the whole back face. Is the real bracket safer than this, or less safe? (6 marks)

<details><summary>Solution</summary>

- From the first mesh to the second the stress jumps by 15 MPa, but from the second to the third it moves by only 1 MPa (1 mark). So it has settled, and we can use 120 MPa (1 mark).

**What we know:** yield strength 300 MPa, peak stress 120 MPa. **What we want:** factor of safety $= ?$

$$\begin{aligned}
\text{factor of safety} &= \dfrac{\text{yield strength}}{\text{peak stress}} &&\text{put the values in} \\
\text{factor of safety} &= \dfrac{300}{120} &&\text{divide} \\
\text{factor of safety} &= \mathbf{2.5}
\end{aligned}$$

This earns (2 marks).

- The real one is less safe (1 mark). A whole fixed face holds the model much more firmly than two bolts do, so the model looks stronger than the bracket is (1 mark). A fine mesh doesn't mend a wrong support.

**Revise:** [[engineering-design-and-prototyping/20-cad-and-simulation|CAD and Simulation]].

</details>

### (c) One model, many uses
<!-- q: open id="61aafac3" marks="4" -->

A CAD model of a lantern is finished. Say what the package can give to (i) a 3D printer; (ii) a computer-controlled cutting machine; (iii) the person who buys the parts. (iv) The lid and the handle take up the same space. What is that called? (4 marks)

<details><summary>Solution</summary>

- **(i)** An STL file (1 mark).
- **(ii)** CAM toolpaths (1 mark).
- **(iii)** A bill of materials (1 mark).
- **(iv)** Interference (1 mark). The package can find it before anything is made.

**Revise:** [[engineering-design-and-prototyping/20-cad-and-simulation|CAD and Simulation]].

</details>

## About this mock exam

We hold no past paper for LAG-SSG 571, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three LAG-SSG 571 mocks together touch every topic on the course page. The products and their numbers are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ccmas571_mocks.py`.
