---
id: 23109adb-0ca7-45d5-a81d-0cc68dbe3407
kind: exam
minutes: 120
choose: 4
---

# SSG 532 Mock Exam 3

This paper covers solving a problem with pictures, colours for results, three springs, writing a NASTRAN deck, a stepped rod, a broken drawing program and the choice of a solar lamp. Sit it closed book, on paper, in one go. You need a calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) A bridge that people complain about
<!-- q: open id="812cc37c" marks="6" -->

A footbridge shakes when students run across it. An engineer must fix it. Name the three parts of visual problem solving, and say what the engineer does with computer graphics in each part. (6 marks)

<details><summary>Solution</summary>

- **Comprehend** (1 mark): look at a drawing and a video of the bridge, and at a coloured picture of how it moves (1 mark).
- **Conceive** (1 mark): add a stiffer beam to the 3D model, and run the simulation again to test the idea (1 mark).
- **Communicate** (1 mark): show the university an animation of the bridge before and after (1 mark).

**Revise:** [[computer-graphics/01-introduction-to-computer-graphics|Introduction to Computer Graphics]].

</details>

### (b) More than taking orders
<!-- q: open id="3b2bacfd" marks="3" -->

What is augmentation in computer graphics, and why does it need a fast computer? (3 marks)

<details><summary>Solution</summary>

- Augmentation means that the computer extends what you can do, instead of only carrying out your orders (1 mark). You and the computer work at the same time (1 mark).
- If the picture is redrawn too slowly, it lags behind your hand and the loop breaks (1 mark).

**Revise:** [[computer-graphics/01-introduction-to-computer-graphics|Introduction to Computer Graphics]].

</details>

### (c) How hot is that blue?
<!-- q: open id="b0026a28" marks="6" -->

In a simulation of an engine cover, the temperature goes from 25 °C to 75 °C. Blue is the coldest and red is the hottest, with $\text{colour} = (t, 0, 1 - t)$. Find the colour of a node at 45 °C. (6 marks)

<details><summary>Solution</summary>

**What we know:** value 45 °C, smallest 25 °C, biggest 75 °C. **What we want:** $t = ?$, colour $= ?$

$$\begin{aligned}
t &= \dfrac{\text{value} - \text{smallest}}{\text{biggest} - \text{smallest}} &&\text{put the values in} \\
t &= \dfrac{45 - 25}{75 - 25} &&\text{subtract on top} \\
t &= \dfrac{20}{75 - 25} &&\text{subtract below} \\
t &= \dfrac{20}{50} &&\text{divide} \\
t &= \mathbf{0.4}
\end{aligned}$$

The formula earns (1 mark), and the answer (3 marks).

$$\begin{aligned}
\text{colour} &= (t,\ 0,\ 1 - t) &&\text{put the value in} \\
\text{colour} &= (0.4,\ 0,\ 1 - 0.4) &&\text{subtract} \\
\text{colour} &= \mathbf{(0.4,\ 0,\ 0.6)}
\end{aligned}$$

This earns (2 marks). It is a purple, a little nearer to blue.

![A scale from blue at 25 degrees to red at 75 degrees. The node at 45 degrees stands on a purple a little nearer to the blue end](../../computer-graphics/images/ssg532-m3-scale.svg)

**Revise:** [[computer-graphics/48-graphics-api-programming|Graphics API Programming]].

</details>

## Question 2

Three springs stand in a row between two walls: $k_1 = 100$, $k_2 = 100$ and $k_3 = 200$ N/mm. A force of 500 N pushes node 3 to the right. Nothing pushes node 2.

![Three springs of 100, 100 and 200 newtons per millimetre between two walls, with 500 newtons pushing node 3 to the right](../../computer-graphics/images/ssg532-m3-springs.svg)

### (a) Where do the nodes go?
<!-- q: open id="fb1193c7" marks="10" -->

Find the movements of nodes 2 and 3, and the reactions at the two walls. Check that the forces balance. (10 marks)

<details><summary>Solution</summary>

**What we know:** $k_1 = 100$, $k_2 = 100$, $k_3 = 200$ N/mm, $F_2 = 0$, $F_3 = 500$ N, $u_1 = u_4 = 0$ mm. **What we want:** $u_2 = ?$, $u_3 = ?$, $R_1 = ?$, $R_4 = ?$

Node 2 holds $100 + 100 = 200$, and node 3 holds $100 + 200 = 300$. Cross out nodes 1 and 4 (3 marks):

- Row A: $200u_2 - 100u_3 = 0$
- Row B: $-100u_2 + 300u_3 = 500$

Row A says that $u_3$ is twice $u_2$:

$$\begin{aligned}
200u_2 - 100u_3 &= 0 &&\text{add $100u_3$ to both sides} \\
200u_2 &= 100u_3 &&\text{divide both sides by $100$} \\
2u_2 &= u_3
\end{aligned}$$

Put that into row B:

$$\begin{aligned}
-100u_2 + 300u_3 &= 500 &&\text{put $u_3 = 2u_2$ in} \\
-100u_2 + 300(2u_2) &= 500 &&\text{multiply} \\
-100u_2 + 600u_2 &= 500 &&\text{add the two terms} \\
500u_2 &= 500 &&\text{divide both sides by $500$} \\
u_2 &= \mathbf{1 \text{ mm}}
\end{aligned}$$

$$\begin{aligned}
u_3 &= 2u_2 &&\text{put the value in} \\
u_3 &= 2(1) &&\text{multiply} \\
u_3 &= \mathbf{2 \text{ mm}}
\end{aligned}$$

The movements earn (4 marks). Rows 1 and 4 give the reactions:

$$\begin{aligned}
R_1 &= -k_1u_2 &&\text{put the values in} \\
R_1 &= -100(1) &&\text{multiply} \\
R_1 &= \mathbf{-100 \text{ N}}
\end{aligned}$$

$$\begin{aligned}
R_4 &= -k_3u_3 &&\text{put the values in} \\
R_4 &= -200(2) &&\text{multiply} \\
R_4 &= \mathbf{-400 \text{ N}}
\end{aligned}$$

They earn (2 marks). Check: $500 - 100 - 400 = 0$ ✓ (1 mark).

**Revise:** [[finite-element-method/01-what-the-finite-element-method-is|What the Finite Element Method Is]].

</details>

### (b) The words of the method
<!-- q: open id="0837be00" marks="5" -->

Give the standard definition of the finite element method. Then say in plain words what an element and a node are. (5 marks)

<details><summary>Solution</summary>

- The finite element method is a numerical method that divides a body into small elements joined at nodes (1 mark), writes simple equations for each element (1 mark), and assembles them into one system that is solved for the unknowns at the nodes (1 mark).
- An **element** is one small piece of the body (1 mark).
- A **node** is a point where the pieces join, and it is where we find the answers (1 mark).

**Revise:** [[finite-element-method/01-what-the-finite-element-method-is|What the Finite Element Method Is]].

</details>

## Question 3

A steel rod hangs from a ceiling. It is 1000 mm long, and its area is 50 mm². $E = 200{,}000$ MPa. A load of 10,000 N hangs from its lower end. Node 1 is at the ceiling, at $(0, 0, 0)$. Node 2 is at the lower end, at $(0, -1000, 0)$.

### (a) Write the cards
<!-- q: open id="a6af155b" marks="9" -->

Write the bulk data for NASTRAN: two `GRID` cards, one `CROD`, one `PROD`, one `MAT1`, two `SPC1` cards, one `FORCE`, and the last line. Use mm, N and MPa. (9 marks)

<details><summary>Solution</summary>

```text
GRID,1,,0.0,0.0,0.0
GRID,2,,0.0,-1000.0,0.0
CROD,1,10,1,2
PROD,10,1,50.0
MAT1,1,200000.0,,0.3
SPC1,1,123456,1
SPC1,1,13456,2
FORCE,2,2,,10000.0,0.0,-1.0,0.0
ENDDATA
```

Each line earns 1, so (9 marks). Your numbers for the property, the material and the sets may be different, as long as they match each other. Node 2 may only slide along $y$, so its card holds 1, 3, 4, 5 and 6.

**Revise:** [[finite-element-method/09-nastran|NASTRAN]].

</details>

### (b) What it should print
<!-- q: open id="c15dbc74" marks="6" -->

A steel rod 1000 mm long, with an area of 50 mm² and $E = 200{,}000$ MPa, carries 10,000 N at its end. Find the stress, and how far the end moves. (6 marks)

<details><summary>Solution</summary>

**What we know:** $F = 10{,}000$ N, $A = 50$ mm², $L = 1000$ mm, $E = 200{,}000$ MPa. **What we want:** $\sigma = ?$, $u = ?$

$$\begin{aligned}
\sigma &= \dfrac{F}{A} &&\text{put the values in} \\
\sigma &= \dfrac{10{,}000}{50} &&\text{divide} \\
\sigma &= \mathbf{200 \text{ MPa}}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
u &= \dfrac{\sigma L}{E} &&\text{put the values in} \\
u &= \dfrac{200 \times 1000}{200{,}000} &&\text{multiply on top} \\
u &= \dfrac{200{,}000}{200{,}000} &&\text{divide} \\
u &= \mathbf{1 \text{ mm}}
\end{aligned}$$

This earns (3 marks). NASTRAN prints it as −1 in the T2 column, because the end moves down.

**Revise:** [[finite-element-method/09-nastran|NASTRAN]].

</details>

## Question 4

### (a) A rod with two thicknesses
<!-- q: open id="911715d6" marks="10" -->

A steel rod ($E = 200{,}000$ MPa) is fixed at its left end. Its first 400 mm has an area of 200 mm², and its second 400 mm has an area of 100 mm². It is pulled at the right end with 20,000 N. Treat it as two elements. Find the two stiffnesses, the movement of the middle and of the right end, and the two stresses. (10 marks)

<details><summary>Solution</summary>

**What we know:** $E = 200{,}000$ MPa, $L = 400$ mm for each part, $A_1 = 200$, $A_2 = 100$ mm², $F = 20{,}000$ N. **What we want:** $k_1$, $k_2 = ?$, $u_1$, $u_2 = ?$, $\sigma_1$, $\sigma_2 = ?$

$$\begin{aligned}
k_1 &= \dfrac{EA_1}{L} &&\text{put the values in} \\
k_1 &= \dfrac{200{,}000 \times 200}{400} &&\text{multiply on top} \\
k_1 &= \dfrac{40{,}000{,}000}{400} &&\text{divide} \\
k_1 &= \mathbf{100{,}000 \text{ N/mm}}
\end{aligned}$$

Part 2 has half the area, so $k_2 = \mathbf{50{,}000}$ N/mm. The two earn (3 marks).

$$\begin{bmatrix} 150{,}000 & -50{,}000 \\ -50{,}000 & 50{,}000 \end{bmatrix} \begin{bmatrix} u_1 \\ u_2 \end{bmatrix} = \begin{bmatrix} 0 \\ 20{,}000 \end{bmatrix}$$

This earns (2 marks). Add the two rows, and $u_2$ goes:

$$\begin{aligned}
100{,}000u_1 &= 20{,}000 &&\text{divide both sides by $100{,}000$} \\
u_1 &= \mathbf{0.2 \text{ mm}}
\end{aligned}$$

$$\begin{aligned}
-50{,}000u_1 + 50{,}000u_2 &= 20{,}000 &&\text{put $u_1 = 0.2$ in} \\
-50{,}000(0.2) + 50{,}000u_2 &= 20{,}000 &&\text{multiply} \\
-10{,}000 + 50{,}000u_2 &= 20{,}000 &&\text{add 10,000 to both sides} \\
50{,}000u_2 &= 30{,}000 &&\text{divide both sides by $50{,}000$} \\
u_2 &= \mathbf{0.6 \text{ mm}}
\end{aligned}$$

The movements earn (3 marks). The same 20,000 N passes through both parts:

$$\begin{aligned}
\sigma_1 &= \dfrac{F}{A_1} &&\text{put the values in} \\
\sigma_1 &= \dfrac{20{,}000}{200} &&\text{divide} \\
\sigma_1 &= \mathbf{100 \text{ MPa}}
\end{aligned}$$

$$\begin{aligned}
\sigma_2 &= \dfrac{F}{A_2} &&\text{put the values in} \\
\sigma_2 &= \dfrac{20{,}000}{100} &&\text{divide} \\
\sigma_2 &= \mathbf{200 \text{ MPa}}
\end{aligned}$$

The stresses earn (2 marks).

**Revise:** [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]].

</details>

### (b) A corner that never settles
<!-- q: open id="5e44c35e" marks="5" -->

An engineer refines the mesh at a sharp inside corner. The biggest stress goes 180, 240, 330 MPa and keeps climbing. What is happening, and what are two things the engineer can do? (5 marks)

<details><summary>Solution</summary>

- It is a **stress singularity** (1 mark). In the model the corner is perfectly sharp, so the true answer there is infinite, and a finer mesh only climbs towards it (1 mark).
- The "biggest stress" there means nothing, so don't report it (1 mark).
- Any two earn (2 marks): model the small round that the real corner has; read the stress a little away from the corner; use fracture mechanics.

**Revise:** [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]].

</details>

## Question 5

### (a) A stop sign
<!-- q: open id="cf4ed6d5" marks="8" -->

A stop sign has eight sides. A program draws it as 8 triangles that meet at its centre. Each vertex takes 20 bytes, and each index takes 2 bytes. Find the number of vertices and indices with an index buffer, the bytes used, and the bytes without an index buffer. (8 marks)

<details><summary>Solution</summary>

**What we know:** 8 triangles, 20 bytes a vertex, 2 bytes an index. **What we want:** vertices $= ?$, indices $= ?$, bytes with and without indices $= ?$

There are 8 corners and 1 centre, so **9 vertices** (1 mark). And 8 triangles need $8 \times 3 = \mathbf{24}$ indices (1 mark).

$$\begin{aligned}
\text{with indices} &= (\text{vertices} \times 20) + (\text{indices} \times 2) &&\text{put the values in} \\
\text{with indices} &= (9 \times 20) + (24 \times 2) &&\text{multiply the first bracket} \\
\text{with indices} &= 180 + (24 \times 2) &&\text{multiply the second bracket} \\
\text{with indices} &= 180 + 48 &&\text{add} \\
\text{with indices} &= \mathbf{228 \text{ bytes}}
\end{aligned}$$

This earns (3 marks).

![A stop sign with eight sides, cut into eight triangles that meet at the centre. Vertex 0 is the centre, and vertices 1 to 8 go round](../../computer-graphics/images/ssg532-m3-stop.svg)

Without an index buffer, every triangle stores its own 3 vertices, 24 in all:

$$\begin{aligned}
\text{without} &= \text{stored vertices} \times 20 &&\text{put the value in} \\
\text{without} &= 24 \times 20 &&\text{multiply} \\
\text{without} &= \mathbf{480 \text{ bytes}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[computer-graphics/48-graphics-api-programming|Graphics API Programming]].

</details>

### (b) Nothing on the screen
<!-- q: open id="f08b1b78" marks="7" -->

This part of a program should draw a red triangle. Each vertex has 2 floats for position and 3 for colour. The window opens and stays grey.

```python
glVertexAttribPointer(0, 2, GL_FLOAT, False, 5, ctypes.c_void_p(0))
glVertexAttribPointer(1, 3, GL_FLOAT, False, 5, ctypes.c_void_p(2))
glEnableVertexAttribArray(0)
glEnableVertexAttribArray(1)

while not glfw.window_should_close(window):
    glfw.poll_events()
    glUseProgram(program)
    glBindVertexArray(layout)
    glDrawArrays(GL_TRIANGLES, 0, 3)
    glClear(GL_COLOR_BUFFER_BIT)
```

Find the four mistakes, and correct each one. (7 marks)

<details><summary>Solution</summary>

- The stride is in bytes, so 5 must be $5 \times 4 = \mathbf{20}$ in both lines (2 marks).
- The offset of the colour is in bytes too, so 2 must be $2 \times 4 = \mathbf{8}$ (2 marks).
- `glClear` comes after the draw call, so it wipes the triangle away. Move it above `glUseProgram` (2 marks).
- There is no `glfw.swap_buffers(window)` at the end of the loop, so the hidden picture is never shown (1 mark).

**Revise:** [[computer-graphics/48-graphics-api-programming|Graphics API Programming]].

</details>

## Question 6

Five solar lamps are for sale. A student wants a low price and many hours of light.

| Lamp | Price (₦) | Hours |
| :-- | --: | --: |
| V | 5,000 | 5 |
| W | 7,000 | 9 |
| X | 8,000 | 8 |
| Y | 10,000 | 11 |
| Z | 13,000 | 11 |

### (a) Draw the front
<!-- q: sketch id="5966755a" marks="8" -->

Draw the five lamps with the price along the bottom and the hours up the side. Mark the good corner, join the Pareto front, and say why each of the other lamps is behind it. (8 marks)

<details><summary>Solution</summary>

![Five lamps with price across and hours up. V, W and Y are joined along the top left. X stands below W, and Z stands to the right of Y](../../computer-graphics/images/ssg532-m3-lamps.svg)

**What to check in your drawing:**

- The two lines have names and numbers (1 mark), and the five dots are in the right places (2 marks).
- The good corner is the **top left**: cheap, with many hours (1 mark).
- The front joins **V, W and Y** (2 marks).
- **X** is behind, because W is cheaper and lasts longer (1 mark).
- **Z** is behind, because Y gives the same hours for less money (1 mark).

**Revise:** [[engineering-design-and-prototyping/22-multi-objective-design-optimisation|Multi-Objective Design Optimisation]].

</details>

### (b) Equal weights
<!-- q: open id="161df74b" marks="7" -->

Three lamps are left: V (₦5,000, 5 hours), W (₦7,000, 9 hours) and Y (₦10,000, 11 hours). Scale each goal from 0 (best) to 1 (worst), and give both goals a weight of 0.5. Which lamp wins? (7 marks)

<details><summary>Solution</summary>

**What we know:** price: best 5,000 and worst 10,000. Hours: best 11 and worst 5. **What we want:** the totals of V, W and Y $= ?$

V is best on price (0) and worst on hours (1). Y is worst on price (1) and best on hours (0). This earns (1 mark). Now W:

$$\begin{aligned}
\text{scaled price} &= \dfrac{\text{value} - \text{best}}{\text{worst} - \text{best}} &&\text{put the values in} \\
\text{scaled price} &= \dfrac{7000 - 5000}{10{,}000 - 5000} &&\text{subtract on top} \\
\text{scaled price} &= \dfrac{2000}{10{,}000 - 5000} &&\text{subtract below} \\
\text{scaled price} &= \dfrac{2000}{5000} &&\text{divide} \\
\text{scaled price} &= \mathbf{0.4}
\end{aligned}$$

$$\begin{aligned}
\text{scaled hours} &= \dfrac{\text{value} - \text{best}}{\text{worst} - \text{best}} &&\text{put the values in} \\
\text{scaled hours} &= \dfrac{9 - 11}{5 - 11} &&\text{subtract on top} \\
\text{scaled hours} &= \dfrac{-2}{5 - 11} &&\text{subtract below} \\
\text{scaled hours} &= \dfrac{-2}{-6} &&\text{divide} \\
\text{scaled hours} &= \mathbf{0.333}
\end{aligned}$$

Each earns 2, so (4 marks). With weights of 0.5:

| Lamp | Price part | Hours part | Total |
| :-- | --: | --: | --: |
| V | 0 | 0.5 | **0.5** |
| W | 0.2 | 0.167 | **0.367** |
| Y | 0.5 | 0 | **0.5** |

This earns (1 mark). The lowest total is best, so **lamp W** wins (1 mark).

**Revise:** [[engineering-design-and-prototyping/22-multi-objective-design-optimisation|Multi-Objective Design Optimisation]].

</details>

## About this mock exam

We hold no past paper for SSG 532, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three SSG 532 mocks together touch every topic on the course page. The designs and their numbers are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ccmas532_mocks.py`.
