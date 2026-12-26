---
id: 45cdb4cb-8601-4dfe-b3f5-a11d74797c71
kind: exam
minutes: 120
choose: 4
---

# SSG 533 Mock Exam 3

This paper covers a spring that jumps a node, a roof on a roller, a spanner on a beam, a machine and its control box, and a structure that is not symmetric. Sit it closed book, on paper, in one go. You need a calculator and a ruler.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

Take right and up as plus, unless the question says something else. A bar force is plus when the bar is stretched. MPa is the same as N/mm². Use $\pi = 3.142$.

## Question 1

### (a) A spring that jumps a node
<!-- q: open id="c4803fd2" marks="8" -->

Three springs hold two nodes. Spring 1 (100 N/mm) joins the wall to node 2. Spring 2 (100 N/mm) joins node 2 to node 3. Spring 3 (50 N/mm) goes past node 2, straight from the wall to node 3. A force of 400 N pulls node 3 to the right. Assemble the system, solve it, and check it with the pull on the wall.

![Two springs of 100 N/mm in a row from a wall through node 2 to node 3. A third spring of 50 N/mm goes from the wall past node 2 to node 3, which is pulled right with 400 N.](../../finite-element-method/images/s533-m3-jump.svg) (8 marks)

<details><summary>Solution</summary>

**What we know:** $k_1 = 100$, $k_2 = 100$, $k_3 = 50$ N/mm, $F_2 = 0$ N, $F_3 = 400$ N, $u_1 = 0$ mm. **What we want:** $u_2 = ?$, $u_3 = ?$, the forces $N_1 = ?$ and $N_3 = ?$

Node 2 touches springs 1 and 2, and node 3 touches springs 2 and 3:

$$\begin{aligned}
K_{22} &= k_1 + k_2 &&\text{put the values in} \\
K_{22} &= 100 + 100 &&\text{add} \\
K_{22} &= 200 \text{ N/mm}
\end{aligned}$$

$$\begin{aligned}
K_{33} &= k_2 + k_3 &&\text{put the values in} \\
K_{33} &= 100 + 50 &&\text{add} \\
K_{33} &= 150 \text{ N/mm}
\end{aligned}$$

$$\begin{bmatrix} 200 & -100 \\ -100 & 150 \end{bmatrix}\begin{bmatrix} u_2 \\ u_3 \end{bmatrix} = \begin{bmatrix} 0 \\ 400 \end{bmatrix}$$

This earns (3 marks). Row A:

$$\begin{aligned}
200u_2 - 100u_3 &= 0 &&\text{add $100u_3$ to both sides} \\
200u_2 &= 100u_3 &&\text{divide both sides by $100$} \\
2u_2 &= u_3
\end{aligned}$$

Row B:

$$\begin{aligned}
-100u_2 + 150u_3 &= 400 &&\text{put $u_3 = 2u_2$ in} \\
-100u_2 + 150(2u_2) &= 400 &&\text{multiply} \\
-100u_2 + 300u_2 &= 400 &&\text{add on the left} \\
200u_2 &= 400 &&\text{divide both sides by $200$} \\
u_2 &= \mathbf{2 \text{ mm}}
\end{aligned}$$

$$\begin{aligned}
u_3 &= 2u_2 &&\text{put the value in} \\
u_3 &= 2(2) &&\text{multiply} \\
u_3 &= \mathbf{4 \text{ mm}}
\end{aligned}$$

This earns (3 marks). Springs 1 and 3 pull on the wall:

$$\begin{aligned}
N_1 &= k_1(u_2 - u_1) &&\text{put the values in} \\
N_1 &= 100(2 - 0) &&\text{subtract in the bracket} \\
N_1 &= 100(2) &&\text{multiply} \\
N_1 &= 200 \text{ N}
\end{aligned}$$

$$\begin{aligned}
N_3 &= k_3(u_3 - u_1) &&\text{put the values in} \\
N_3 &= 50(4 - 0) &&\text{subtract in the bracket} \\
N_3 &= 50(4) &&\text{multiply} \\
N_3 &= 200 \text{ N}
\end{aligned}$$

Together 400 N, which is the load ✓ (2 marks).

**Revise:** [[finite-element-method/01-what-the-finite-element-method-is|What the Finite Element Method Is]].

</details>

### (b) Which places are empty?
<!-- q: open id="0d599e8b" marks="4" -->

Five nodes lie in a row, and a spring joins each node to the next. How big is the matrix $K$ before you put in the supports? How many springs are there? Is $K_{24}$ zero, and is $K_{34}$? Give a reason. Why is it good for a computer that a big matrix is mostly zeros? (4 marks)

<details><summary>Solution</summary>

One movement for each node, so $K$ is $5 \times 5$, and there are four springs (1 mark). $K_{24}$ is zero, because no spring joins node 2 to node 4 (1 mark). $K_{34}$ isn't zero, because a spring joins nodes 3 and 4: it is minus that spring's stiffness (1 mark). The computer needn't store the zeros or calculate with them, so it can solve far bigger structures (1 mark).

**Revise:** [[finite-element-method/01-what-the-finite-element-method-is|What the Finite Element Method Is]].

</details>

### (c) Held too tightly
<!-- q: open id="bd32a93a" marks="3" -->

A rod is fixed at one end, and its other end is free to slide. By mistake, a student fixes both ends in the program. The load is in the middle of the rod. What will be wrong with the movement and with the reactions? How could the student have noticed? (3 marks)

<details><summary>Solution</summary>

The movement comes out too small, because the extra support makes the model stiffer than the real rod (1 mark). A reaction appears at the end that is really free, so the reaction at the true support is too small (1 mark). The student should list the supports of the real part and compare: a free end must have no reaction (1 mark).

**Revise:** [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]], [[finite-element-method/01-what-the-finite-element-method-is|What the Finite Element Method Is]].

</details>

## Question 2

A roof frame has three steel bars ($E = 200{,}000$ MPa). Node 1 (0, 0) is pinned. Node 2 (3200, 0) stands on a roller, so it can slide across but not move up or down. Node 3 (1600, 1200) is the top, and a load of 10,800 N presses it down. All positions are in millimetres. The flat bar joins nodes 1 and 2, with $A = 192$ mm². The two sloping bars each have $A = 250$ mm² and are 2000 mm long.

![A triangle of three bars. Node 1 is pinned, node 2 stands on a roller 3200 mm away, and node 3 is the top, 1200 mm up, with 10,800 N pressing down.](../../finite-element-method/images/s533-m3-roof.svg)

### (a) Three unknown movements
<!-- q: open id="0ade8c46" marks="5" -->

Find the stiffness of the flat bar and of a sloping bar. Say which three movements are unknown. Then show where the numbers 28,000, 32,000 and 18,000 on the diagonal of $K$ come from. A sloping bar has $c^2 = 0.64$ and $s^2 = 0.36$. (5 marks)

<details><summary>Solution</summary>

**What we know:** $E = 200{,}000$ MPa, flat bar $A = 192$ mm² and $L = 3200$ mm, sloping bars $A = 250$ mm² and $L = 2000$ mm. **What we want:** $k_\text{flat} = ?$, $k_\text{slope} = ?$, the diagonal of $K$

$$\begin{aligned}
k_\text{flat} &= \dfrac{EA}{L} &&\text{put the values in} \\
k_\text{flat} &= \dfrac{200{,}000 \times 192}{3200} &&\text{multiply on top} \\
k_\text{flat} &= \dfrac{38{,}400{,}000}{3200} &&\text{divide} \\
k_\text{flat} &= \mathbf{12{,}000 \text{ N/mm}}
\end{aligned}$$

$$\begin{aligned}
k_\text{slope} &= \dfrac{EA}{L} &&\text{put the values in} \\
k_\text{slope} &= \dfrac{200{,}000 \times 250}{2000} &&\text{multiply on top} \\
k_\text{slope} &= \dfrac{50{,}000{,}000}{2000} &&\text{divide} \\
k_\text{slope} &= \mathbf{25{,}000 \text{ N/mm}}
\end{aligned}$$

This earns (2 marks). The unknown movements are $u_2$, $u_3$ and $v_3$ (1 mark). For a sloping bar:

$$\begin{aligned}
kc^2 &= k \times c^2 &&\text{put the values in} \\
kc^2 &= 25{,}000 \times 0.64 &&\text{multiply} \\
kc^2 &= 16{,}000 \text{ N/mm}
\end{aligned}$$

$$\begin{aligned}
ks^2 &= k \times s^2 &&\text{put the values in} \\
ks^2 &= 25{,}000 \times 0.36 &&\text{multiply} \\
ks^2 &= 9000 \text{ N/mm}
\end{aligned}$$

| Movement | Flat bar | Sloping bar from 1 | Sloping bar from 2 | Total |
| :-- | --: | --: | --: | --: |
| $u_2$ | 12,000 | – | 16,000 | **28,000** |
| $u_3$ | – | 16,000 | 16,000 | **32,000** |
| $v_3$ | – | 9000 | 9000 | **18,000** |

This earns (2 marks).

**Revise:** [[finite-element-method/02-truss-elements|Truss Elements]], [[finite-element-method/05-static-analysis-of-complex-structures|Static Analysis of Complex Structures]].

</details>

### (b) Solve the roof
<!-- q: open id="9ed848e9" marks="6" -->

The three equations of the roof, in N and mm, are

- Row A: $28{,}000u_2 - 16{,}000u_3 + 12{,}000v_3 = 0$
- Row B: $-16{,}000u_2 + 32{,}000u_3 = 0$
- Row C: $12{,}000u_2 + 18{,}000v_3 = -10{,}800$

Find $u_2$, $u_3$ and $v_3$. (6 marks)

<details><summary>Solution</summary>

**What we know:** the three equations. **What we want:** $u_2 = ?$, $u_3 = ?$, $v_3 = ?$

Row B gives $u_3$ in terms of $u_2$:

$$\begin{aligned}
-16{,}000u_2 + 32{,}000u_3 &= 0 &&\text{add $16{,}000u_2$ to both sides} \\
32{,}000u_3 &= 16{,}000u_2 &&\text{divide both sides by $32{,}000$} \\
u_3 &= 0.5u_2
\end{aligned}$$

This earns (1 mark). Row A gives $u_2$ in terms of $v_3$:

$$\begin{aligned}
28{,}000u_2 - 16{,}000u_3 + 12{,}000v_3 &= 0 &&\text{put $u_3 = 0.5u_2$ in} \\
28{,}000u_2 - 16{,}000(0.5u_2) + 12{,}000v_3 &= 0 &&\text{multiply} \\
28{,}000u_2 - 8000u_2 + 12{,}000v_3 &= 0 &&\text{subtract} \\
20{,}000u_2 + 12{,}000v_3 &= 0 &&\text{subtract $12{,}000v_3$ from both sides} \\
20{,}000u_2 &= -12{,}000v_3 &&\text{divide both sides by $20{,}000$} \\
u_2 &= -0.6v_3
\end{aligned}$$

This earns (2 marks). Row C:

$$\begin{aligned}
12{,}000u_2 + 18{,}000v_3 &= -10{,}800 &&\text{put $u_2 = -0.6v_3$ in} \\
12{,}000(-0.6v_3) + 18{,}000v_3 &= -10{,}800 &&\text{multiply} \\
-7200v_3 + 18{,}000v_3 &= -10{,}800 &&\text{add on the left} \\
10{,}800v_3 &= -10{,}800 &&\text{divide both sides by $10{,}800$} \\
v_3 &= \mathbf{-1 \text{ mm}}
\end{aligned}$$

This earns (1 mark). Now go back:

$$\begin{aligned}
u_2 &= -0.6v_3 &&\text{put the value in} \\
u_2 &= -0.6(-1) &&\text{multiply} \\
u_2 &= \mathbf{0.6 \text{ mm}}
\end{aligned}$$

$$\begin{aligned}
u_3 &= 0.5u_2 &&\text{put the value in} \\
u_3 &= 0.5(0.6) &&\text{multiply} \\
u_3 &= \mathbf{0.3 \text{ mm}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[finite-element-method/01-what-the-finite-element-method-is|What the Finite Element Method Is]], [[finite-element-method/05-static-analysis-of-complex-structures|Static Analysis of Complex Structures]].

</details>

### (c) Draw how it moves
<!-- q: sketch id="4ae709a7" marks="4" -->

In the loaded roof, node 1 stays, node 2 slides 0.6 mm to the right, and node 3 goes 0.3 mm right and 1 mm down. The flat bar has $k = 12{,}000$ N/mm. Find the force in the flat bar. Then draw the roof before and after loading, with the movements much exaggerated. (4 marks)

<details><summary>Solution</summary>

**What we know:** $k = 12{,}000$ N/mm, $u_1 = 0$ mm, $u_2 = 0.6$ mm. **What we want:** $N = ?$

$$\begin{aligned}
N &= k(u_2 - u_1) &&\text{put the values in} \\
N &= 12{,}000(0.6 - 0) &&\text{subtract in the bracket} \\
N &= 12{,}000(0.6) &&\text{multiply} \\
N &= \mathbf{7200 \text{ N}}
\end{aligned}$$

It is plus: the flat bar is stretched, and holds the feet together (2 marks).

![The roof before loading, dashed, and after, solid. Node 1 stays, node 2 slides 0.6 mm to the right along the ground, and the top goes 0.3 mm right and 1 mm down.](../../finite-element-method/images/s533-m3-roof-moved.svg)

**What to check in your drawing:**

- Node 1 stays, and node 2 slides to the right without leaving the ground (1 mark).
- The top goes down, and half as far to the right as node 2 (1 mark).

**Revise:** [[finite-element-method/02-truss-elements|Truss Elements]], [[finite-element-method/05-static-analysis-of-complex-structures|Static Analysis of Complex Structures]].

</details>

## Question 3

### (a) Four sizes of number
<!-- q: open id="26cbd8b7" marks="6" -->

A steel beam element has $E = 200{,}000$ MPa, $I = 640{,}000$ mm⁴ and $L = 400$ mm. Find $k_b = \dfrac{EI}{L^3}$ and the four sizes of number in its matrix: $12k_b$, $6Lk_b$, $4L^2k_b$ and $2L^2k_b$. (6 marks)

<details><summary>Solution</summary>

**What we know:** $E = 200{,}000$ MPa, $I = 640{,}000$ mm⁴, $L = 400$ mm. **What we want:** $k_b = ?$, $12k_b = ?$, $6Lk_b = ?$, $4L^2k_b = ?$, $2L^2k_b = ?$

$$\begin{aligned}
k_b &= \dfrac{EI}{L^3} &&\text{put the values in} \\
k_b &= \dfrac{200{,}000 \times 640{,}000}{400^3} &&\text{multiply on top} \\
k_b &= \dfrac{128{,}000{,}000{,}000}{400^3} &&\text{cube $400$} \\
k_b &= \dfrac{128{,}000{,}000{,}000}{64{,}000{,}000} &&\text{divide} \\
k_b &= \mathbf{2000 \text{ N/mm}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
12k_b &= 12 \times k_b &&\text{put the value in} \\
12k_b &= 12 \times 2000 &&\text{multiply} \\
12k_b &= \mathbf{24{,}000}
\end{aligned}$$

$$\begin{aligned}
6Lk_b &= 6 \times L \times k_b &&\text{put the values in} \\
6Lk_b &= 6 \times 400 \times 2000 &&\text{multiply the first two} \\
6Lk_b &= 2400 \times 2000 &&\text{multiply} \\
6Lk_b &= \mathbf{4{,}800{,}000}
\end{aligned}$$

$$\begin{aligned}
4L^2k_b &= 4 \times L^2 \times k_b &&\text{put the values in} \\
4L^2k_b &= 4 \times 400^2 \times 2000 &&\text{square $400$} \\
4L^2k_b &= 4 \times 160{,}000 \times 2000 &&\text{multiply the first two} \\
4L^2k_b &= 640{,}000 \times 2000 &&\text{multiply} \\
4L^2k_b &= \mathbf{1{,}280{,}000{,}000}
\end{aligned}$$

$$\begin{aligned}
2L^2k_b &= \dfrac{4L^2k_b}{2} &&\text{put the value in} \\
2L^2k_b &= \dfrac{1{,}280{,}000{,}000}{2} &&\text{divide} \\
2L^2k_b &= \mathbf{640{,}000{,}000}
\end{aligned}$$

One mark for each of the four (4 marks).

**Revise:** [[finite-element-method/03-beam-elements|Beam Elements]].

</details>

### (b) Twisting a spanner
<!-- q: open id="5f51dbc7" marks="6" -->

A beam is built into a wall at node 1. At its free end, node 2, a spanner turns it anticlockwise with a moment of 1,000,000 N mm, and no force. The two rows for the free end, in N and mm, are

$$\begin{bmatrix} 6000 & -3{,}000{,}000 \\ -3{,}000{,}000 & 2{,}000{,}000{,}000 \end{bmatrix}\begin{bmatrix} v_2 \\ \theta_2 \end{bmatrix} = \begin{bmatrix} 0 \\ 1{,}000{,}000 \end{bmatrix}$$

Find $v_2$ and $\theta_2$. The wall's force is $R_1 = -6000v_2 + 3{,}000{,}000\theta_2$. Find it, and explain the answer. (6 marks)

<details><summary>Solution</summary>

**What we know:** the two rows, $F_2 = 0$ N, $M_2 = 1{,}000{,}000$ N mm. **What we want:** $v_2 = ?$, $\theta_2 = ?$, $R_1 = ?$

Row A:

$$\begin{aligned}
6000v_2 - 3{,}000{,}000\theta_2 &= 0 &&\text{add $3{,}000{,}000\theta_2$ to both sides} \\
6000v_2 &= 3{,}000{,}000\theta_2 &&\text{divide both sides by $6000$} \\
v_2 &= 500\theta_2
\end{aligned}$$

This earns (1 mark). Row B:

$$\begin{aligned}
-3{,}000{,}000v_2 + 2{,}000{,}000{,}000\theta_2 &= 1{,}000{,}000 &&\text{put $v_2 = 500\theta_2$ in} \\
-3{,}000{,}000(500\theta_2) + 2{,}000{,}000{,}000\theta_2 &= 1{,}000{,}000 &&\text{multiply} \\
-1{,}500{,}000{,}000\theta_2 + 2{,}000{,}000{,}000\theta_2 &= 1{,}000{,}000 &&\text{add on the left} \\
500{,}000{,}000\theta_2 &= 1{,}000{,}000 &&\text{divide both sides by $500{,}000{,}000$} \\
\theta_2 &= \mathbf{0.002 \text{ rad}}
\end{aligned}$$

$$\begin{aligned}
v_2 &= 500\theta_2 &&\text{put the value in} \\
v_2 &= 500(0.002) &&\text{multiply} \\
v_2 &= \mathbf{1 \text{ mm}}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
R_1 &= -6000v_2 + 3{,}000{,}000\theta_2 &&\text{put the values in} \\
R_1 &= -6000(1) + 3{,}000{,}000(0.002) &&\text{multiply the first pair} \\
R_1 &= -6000 + 3{,}000{,}000(0.002) &&\text{multiply the last pair} \\
R_1 &= -6000 + 6000 &&\text{add} \\
R_1 &= \mathbf{0 \text{ N}}
\end{aligned}$$

This earns (1 mark). Nothing pushes the beam up or down, so the wall needs no force. It only holds against the turning (1 mark).

**Revise:** [[finite-element-method/03-beam-elements|Beam Elements]].

</details>

### (c) How many elements?
<!-- q: open id="f3deb510" marks="3" -->

A beam carries (i) one heavy load in its middle, or (ii) sand, spread evenly over its whole length. In which case do two beam elements give the exact shape, and why? What do you do in the other case? (3 marks)

<details><summary>Solution</summary>

In case (i), with a node under the load. Beam elements are exact when all the loads act at the nodes (1 mark). In case (ii) the load also acts between the nodes, and the shape that the element assumes doesn't fit exactly (1 mark). Use more elements, and solve again until the answer hardly changes (1 mark).

**Revise:** [[finite-element-method/03-beam-elements|Beam Elements]], [[finite-element-method/01-what-the-finite-element-method-is|What the Finite Element Method Is]].

</details>

## Question 4

A rigid machine base is 2400 mm long. It rests on spring A at its left end, with $k_A = 250$ N/mm, and on spring B at its right end, with $k_B = 400$ N/mm. A machine presses down with 6000 N, 600 mm from A. Its control box presses down with 3000 N, 2000 mm from A.

### (a) Two loads on one base
<!-- q: open id="76fd880e" marks="8" -->

Find the force in each spring, how far each end sinks, and the tilt of the base. (8 marks)

<details><summary>Solution</summary>

**What we know:** $W_1 = 6000$ N at $b_1 = 600$ mm, $W_2 = 3000$ N at $b_2 = 2000$ mm, spring B at $a = 2400$ mm, $k_A = 250$, $k_B = 400$ N/mm. **What we want:** $F_A = ?$, $F_B = ?$, $\delta_A = ?$, $\delta_B = ?$, $\theta = ?$

Take moments about A. Both loads turn the base the same way:

$$\begin{aligned}
F_B \times a &= W_1 b_1 + W_2 b_2 &&\text{put the values in} \\
F_B \times 2400 &= 6000 \times 600 + 3000 \times 2000 &&\text{multiply the first pair} \\
F_B \times 2400 &= 3{,}600{,}000 + 3000 \times 2000 &&\text{multiply the second pair} \\
F_B \times 2400 &= 3{,}600{,}000 + 6{,}000{,}000 &&\text{add} \\
F_B \times 2400 &= 9{,}600{,}000 &&\text{divide both sides by $2400$} \\
F_B &= \mathbf{4000 \text{ N}}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
F_A + F_B &= W_1 + W_2 &&\text{put the values in} \\
F_A + 4000 &= 6000 + 3000 &&\text{add on the right} \\
F_A + 4000 &= 9000 &&\text{subtract $4000$ from both sides} \\
F_A &= \mathbf{5000 \text{ N}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\delta_A &= \dfrac{F_A}{k_A} &&\text{put the values in} \\
\delta_A &= \dfrac{5000}{250} &&\text{divide} \\
\delta_A &= \mathbf{20 \text{ mm}}
\end{aligned}$$

$$\begin{aligned}
\delta_B &= \dfrac{F_B}{k_B} &&\text{put the values in} \\
\delta_B &= \dfrac{4000}{400} &&\text{divide} \\
\delta_B &= \mathbf{10 \text{ mm}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\theta &= \dfrac{\delta_A - \delta_B}{L} &&\text{put the values in} \\
\theta &= \dfrac{20 - 10}{2400} &&\text{subtract on top} \\
\theta &= \dfrac{10}{2400} &&\text{divide} \\
\theta &= \mathbf{0.0042 \text{ rad}}
\end{aligned}$$

The left end is lower (2 marks).

**Revise:** [[finite-element-method/04-rigid-elements-in-an-elastic-environment|Rigid Elements in an Elastic Environment]].

</details>

### (b) Under the machine
<!-- q: open id="1a2fc66f" marks="4" -->

A rigid base is 2400 mm long. Its left end sinks 20 mm and its right end sinks 10 mm. How far does the point 600 mm from the left end sink? (4 marks)

<details><summary>Solution</summary>

**What we know:** $\delta_A = 20$ mm, $\delta_B = 10$ mm, $L = 2400$ mm, $x = 600$ mm. **What we want:** $\delta = ?$

A rigid base stays straight, so the sinking changes evenly from one end to the other (1 mark):

$$\begin{aligned}
\delta &= \delta_A - (\delta_A - \delta_B) \times \dfrac xL &&\text{put the values in} \\
\delta &= 20 - (20 - 10) \times \dfrac{600}{2400} &&\text{subtract in the bracket} \\
\delta &= 20 - 10 \times \dfrac{600}{2400} &&\text{divide} \\
\delta &= 20 - 10 \times 0.25 &&\text{multiply} \\
\delta &= 20 - 2.5 &&\text{subtract} \\
\delta &= \mathbf{17.5 \text{ mm}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[finite-element-method/04-rigid-elements-in-an-elastic-environment|Rigid Elements in an Elastic Environment]].

</details>

### (c) Rigid or elastic?
<!-- q: open id="eb6aba0f" marks="3" -->

An engine block sits on four rubber mounts, and the mounts are bolted to a long, thin plank. We want to know how far the engine shakes. Which of the three parts would you make rigid, and which elastic? Give a reason for each. (3 marks)

<details><summary>Solution</summary>

1. The engine block is rigid: it bends far less than the rubber gives (1 mark).
2. The rubber mounts are elastic: nearly all the movement happens in them, so they are springs (1 mark).
3. The plank is elastic: it is long and thin, so it bends too. Model it with beam elements (1 mark).

**Revise:** [[finite-element-method/04-rigid-elements-in-an-elastic-environment|Rigid Elements in an Elastic Environment]].

</details>

## Question 5

### (a) Mind the units
<!-- q: open id="177e4cc3" marks="6" -->

Two masses of 10 kg and 5 kg stand in a row beside a wall. A spring of 3 N/mm joins the wall to the first mass, and one of 1.5 N/mm joins the two masses. Accelerations are in m/s², so the springs must be in N/m. Write $M$, $K$ and the two equations of motion. (6 marks)

<details><summary>Solution</summary>

**What we know:** $m_1 = 10$ kg, $m_2 = 5$ kg, $k_1 = 3$ N/mm, $k_2 = 1.5$ N/mm. **What we want:** $k_1$ and $k_2$ in N/m $= ?$, $M = ?$, $K = ?$

There are 1000 mm in a metre, so a spring needs 1000 times more newtons for a metre:

$$\begin{aligned}
k_1 &= 1000 \times \text{N/mm} &&\text{put the value in} \\
k_1 &= 1000 \times 3 &&\text{multiply} \\
k_1 &= 3000 \text{ N/m}
\end{aligned}$$

$$\begin{aligned}
k_2 &= 1000 \times \text{N/mm} &&\text{put the value in} \\
k_2 &= 1000 \times 1.5 &&\text{multiply} \\
k_2 &= 1500 \text{ N/m}
\end{aligned}$$

This earns (1 mark).

$$M = \begin{bmatrix} 10 & 0 \\ 0 & 5 \end{bmatrix} \text{ kg}$$

This earns (1 mark).

$$\begin{aligned}
K &= \begin{bmatrix} k_1 + k_2 & -k_2 \\ -k_2 & k_2 \end{bmatrix} &&\text{put the values in} \\
K &= \begin{bmatrix} 3000 + 1500 & -1500 \\ -1500 & 1500 \end{bmatrix} &&\text{add} \\
K &= \begin{bmatrix} 4500 & -1500 \\ -1500 & 1500 \end{bmatrix} \text{ N/m}
\end{aligned}$$

This earns (2 marks).

$$10\ddot x_1 + 4500x_1 - 1500x_2 = F_1$$

$$5\ddot x_2 - 1500x_1 + 1500x_2 = F_2$$

This earns (2 marks).

**Revise:** [[finite-element-method/06-odes-in-a-finite-element-formulation|Systems of Ordinary Differential Equations in a Finite Element Formulation]].

</details>

### (b) At this very moment
<!-- q: open id="a68290a6" marks="5" -->

Two masses obey $10\ddot x_1 + 4500x_1 - 1500x_2 = 0$ and $5\ddot x_2 - 1500x_1 + 1500x_2 = 0$, in kg, N and m. At one moment, $x_1 = 0.01$ m and $x_2 = 0.03$ m. Find both accelerations. What do they tell you? (5 marks)

<details><summary>Solution</summary>

**What we know:** the two equations, $x_1 = 0.01$ m, $x_2 = 0.03$ m. **What we want:** $\ddot x_1 = ?$, $\ddot x_2 = ?$

$$\begin{aligned}
10\ddot x_1 + 4500x_1 - 1500x_2 &= 0 &&\text{put the values in} \\
10\ddot x_1 + 4500(0.01) - 1500(0.03) &= 0 &&\text{multiply the first pair} \\
10\ddot x_1 + 45 - 1500(0.03) &= 0 &&\text{multiply the last pair} \\
10\ddot x_1 + 45 - 45 &= 0 &&\text{subtract} \\
10\ddot x_1 &= 0 &&\text{divide both sides by $10$} \\
\ddot x_1 &= \mathbf{0 \text{ m/s}^2}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
5\ddot x_2 - 1500x_1 + 1500x_2 &= 0 &&\text{put the values in} \\
5\ddot x_2 - 1500(0.01) + 1500(0.03) &= 0 &&\text{multiply the first pair} \\
5\ddot x_2 - 15 + 1500(0.03) &= 0 &&\text{multiply the last pair} \\
5\ddot x_2 - 15 + 45 &= 0 &&\text{put the two plain numbers together} \\
5\ddot x_2 + 30 &= 0 &&\text{subtract $30$ from both sides} \\
5\ddot x_2 &= -30 &&\text{divide both sides by $5$} \\
\ddot x_2 &= \mathbf{-6 \text{ m/s}^2}
\end{aligned}$$

This earns (2 marks). At this moment the two springs pull equally hard on mass 1, so its speed isn't changing. Mass 2 is being pulled back towards the wall (1 mark).

**Revise:** [[finite-element-method/06-odes-in-a-finite-element-formulation|Systems of Ordinary Differential Equations in a Finite Element Formulation]].

</details>

### (c) Two wrong signs of life
<!-- q: open id="cf2f2947" marks="4" -->

For masses of 10 kg and 5 kg, joined by a spring of 1500 N/m, a student writes $M = \begin{bmatrix} 10 & 5 \\ 0 & 0 \end{bmatrix}$ kg, and puts $+1500$ in both places of $K$ that lie off the diagonal. Correct both mistakes and explain them. (4 marks)

<details><summary>Solution</summary>

Each mass belongs on the diagonal, in the row of its own node (1 mark):

$$M = \begin{bmatrix} 10 & 0 \\ 0 & 5 \end{bmatrix} \text{ kg}$$

With the student's $M$, mass 2 would have no inertia at all (1 mark). The two numbers off the diagonal of $K$ must be $-1500$ N/m (1 mark). When mass 2 moves away, the spring pulls mass 1 after it. A plus sign would push mass 1 the other way (1 mark).

**Revise:** [[finite-element-method/06-odes-in-a-finite-element-formulation|Systems of Ordinary Differential Equations in a Finite Element Formulation]].

</details>

## Question 6

### (a) A structure that isn't symmetric
<!-- q: open id="ea72b83b" marks="9" -->

Two masses of 1 kg stand in a row beside a wall, so that $M = \begin{bmatrix} 1 & 0 \\ 0 & 1 \end{bmatrix}$ kg and $K = \begin{bmatrix} 5 & -2 \\ -2 & 2 \end{bmatrix}$ N/m. Find both natural frequencies and both mode shapes. For a $2 \times 2$ matrix, the determinant is (first diagonal product) − (second diagonal product). (9 marks)

<details><summary>Solution</summary>

**What we know:** $M$ and $K$. **What we want:** $\omega_1 = ?$, $\omega_2 = ?$, $\phi_1 = ?$, $\phi_2 = ?$

Write $\lambda$ for $\omega^2$, to keep the lines short:

$$\begin{aligned}
\det(K - \lambda M) &= 0 &&\text{write the determinant} \\
(5 - \lambda)(2 - \lambda) - (-2)(-2) &= 0 &&\text{multiply the last pair} \\
(5 - \lambda)(2 - \lambda) - 4 &= 0 &&\text{open the brackets} \\
10 - 5\lambda - 2\lambda + \lambda^2 - 4 &= 0 &&\text{put the two $\lambda$ terms together} \\
10 - 7\lambda + \lambda^2 - 4 &= 0 &&\text{put the two plain numbers together} \\
\lambda^2 - 7\lambda + 6 &= 0 &&\text{write as two brackets} \\
(\lambda - 1)(\lambda - 6) &= 0
\end{aligned}$$

This earns (3 marks). So $\omega_1^2 = 1$ and $\omega_2^2 = 6$:

$$\begin{aligned}
\omega_1 &= \sqrt{\omega_1^2} &&\text{put the value in} \\
\omega_1 &= \sqrt 1 &&\text{take the square root} \\
\omega_1 &= \mathbf{1 \text{ rad/s}}
\end{aligned}$$

$$\begin{aligned}
\omega_2 &= \sqrt{\omega_2^2} &&\text{put the value in} \\
\omega_2 &= \sqrt 6 &&\text{take the square root} \\
\omega_2 &= \mathbf{2.45 \text{ rad/s}}
\end{aligned}$$

This earns (2 marks). For the shapes, write $\phi = (a, b)$. With $\omega^2 = 1$, row 1 is:

$$\begin{aligned}
(5 - 1)a - 2b &= 0 &&\text{subtract in the bracket} \\
4a - 2b &= 0 &&\text{add $2b$ to both sides} \\
4a &= 2b &&\text{divide both sides by $2$} \\
2a &= b
\end{aligned}$$

So $\phi_1 = \mathbf{(1, 2)}$: both go the same way, and the outer mass goes twice as far (2 marks). With $\omega^2 = 6$, row 1 is:

$$\begin{aligned}
(5 - 6)a - 2b &= 0 &&\text{subtract in the bracket} \\
-a - 2b &= 0 &&\text{add $a$ to both sides} \\
-2b &= a
\end{aligned}$$

So $\phi_2 = \mathbf{(2, -1)}$: they move against each other (2 marks).

**Revise:** [[finite-element-method/07-dynamic-analysis-of-complex-structures|Dynamic Analysis of Complex Structures]].

</details>

### (b) Test a mode shape
<!-- q: open id="aee14948" marks="3" -->

A program says that (2, −1) is a mode shape of a structure with $K = \begin{bmatrix} 5 & -2 \\ -2 & 2 \end{bmatrix}$ N/m and masses of 1 kg each. Show that this is true by working out $K\phi$, and read off $\omega^2$. (3 marks)

<details><summary>Solution</summary>

**What we know:** $K$, $\phi = (2, -1)$, both masses 1 kg. **What we want:** $K\phi = ?$, $\omega^2 = ?$

$$\begin{aligned}
K\phi &= \begin{bmatrix} 5 & -2 \\ -2 & 2 \end{bmatrix}\begin{bmatrix} 2 \\ -1 \end{bmatrix} &&\text{multiply each row into the column} \\
K\phi &= \begin{bmatrix} 5(2) - 2(-1) \\ -2(2) + 2(-1) \end{bmatrix} &&\text{multiply each pair} \\
K\phi &= \begin{bmatrix} 10 + 2 \\ -4 - 2 \end{bmatrix} &&\text{add} \\
K\phi &= \begin{bmatrix} 12 \\ -6 \end{bmatrix} &&\text{take out $6$} \\
K\phi &= 6\begin{bmatrix} 2 \\ -1 \end{bmatrix}
\end{aligned}$$

This earns (2 marks). $K\phi$ is the same shape again, 6 times as big. So $K\phi = \omega^2M\phi$ is true, with $\omega^2 = \mathbf{6}$ (1 mark).

**Revise:** [[finite-element-method/07-dynamic-analysis-of-complex-structures|Dynamic Analysis of Complex Structures]].

</details>

### (c) Static or dynamic?
<!-- q: open id="673501d1" marks="3" -->

Which analysis do you need, static or dynamic? Give a reason. (i) How far does a bridge sag under a lorry that has been parked on it all night? (ii) Will a footbridge swing when a crowd walks over it? (iii) How does a mast move after a branch hits it? (3 marks)

<details><summary>Solution</summary>

1. Static: the load is steady, and nothing moves any more (1 mark).
2. Dynamic: the steps come and go, and the bridge has its own natural frequencies (1 mark).
3. Dynamic: after the blow the mast swings freely, as a sum of its mode shapes (1 mark).

**Revise:** [[finite-element-method/07-dynamic-analysis-of-complex-structures|Dynamic Analysis of Complex Structures]], [[finite-element-method/05-static-analysis-of-complex-structures|Static Analysis of Complex Structures]].

</details>

## About this mock exam

We hold no past paper for SSG 533, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three SSG 533 mocks together touch every topic on the course page. The structures, loads and sizes are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ssg533_mocks.py`.
