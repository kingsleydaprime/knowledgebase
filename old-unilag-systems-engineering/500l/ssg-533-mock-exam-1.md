---
id: 6af04b7d-a712-443e-a392-faf4000ce972
kind: exam
minutes: 120
choose: 4
---

# SSG 533 Mock Exam 1

This paper covers springs side by side, a hoist on a wall, a step on a bus, a generator that must stand level, and two trolleys between walls. Sit it closed book, on paper, in one go. You need a calculator and a ruler.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

Take right and up as plus, unless the question says something else. A bar force is plus when the bar is stretched. MPa is the same as N/mm². Use $\pi = 3.142$.

## Question 1

### (a) Two springs side by side
<!-- q: open id="a2578aaa" marks="7" -->

Two springs side by side, of 150 N/mm and 250 N/mm, both join a wall to node 2. A third spring of 200 N/mm joins node 2 to node 3. A force of 800 N pulls node 3 to the right. Assemble the system for $u_2$ and $u_3$, solve it, and find the force in each of the two side-by-side springs.

![Two springs of 150 and 250 N/mm side by side join a wall to node 2. One spring of 200 N/mm joins node 2 to node 3, which is pulled to the right with 800 N.](../../finite-element-method/images/s533-m1-springs.svg) (7 marks)

<details><summary>Solution</summary>

**What we know:** $k_1 = 150$ N/mm, $k_2 = 250$ N/mm, $k_3 = 200$ N/mm, $F_2 = 0$ N, $F_3 = 800$ N, $u_1 = 0$ mm. **What we want:** $u_2 = ?$, $u_3 = ?$, $N_1 = ?$, $N_2 = ?$

All three springs touch node 2, so all three add there:

$$\begin{aligned}
K_{22} &= k_1 + k_2 + k_3 &&\text{put the values in} \\
K_{22} &= 150 + 250 + 200 &&\text{add} \\
K_{22} &= 600 \text{ N/mm}
\end{aligned}$$

With the wall crossed out:

$$\begin{bmatrix} 600 & -200 \\ -200 & 200 \end{bmatrix}\begin{bmatrix} u_2 \\ u_3 \end{bmatrix} = \begin{bmatrix} 0 \\ 800 \end{bmatrix}$$

This earns (2 marks). Add the two rows, and $u_3$ goes:

$$\begin{aligned}
\text{left A} + \text{left B} &= \text{right A} + \text{right B} &&\text{put the rows in} \\
(600u_2 - 200u_3) + (-200u_2 + 200u_3) &= 0 + 800 &&\text{cancel $-200u_3$ and $+200u_3$} \\
600u_2 - 200u_2 &= 0 + 800 &&\text{subtract on the left} \\
400u_2 &= 0 + 800 &&\text{add on the right} \\
400u_2 &= 800 &&\text{divide both sides by $400$} \\
u_2 &= \mathbf{2 \text{ mm}}
\end{aligned}$$

This earns (2 marks). Row B gives $u_3$:

$$\begin{aligned}
-200u_2 + 200u_3 &= 800 &&\text{put $u_2 = 2$ in} \\
-200(2) + 200u_3 &= 800 &&\text{multiply} \\
-400 + 200u_3 &= 800 &&\text{add $400$ to both sides} \\
200u_3 &= 1200 &&\text{divide both sides by $200$} \\
u_3 &= \mathbf{6 \text{ mm}}
\end{aligned}$$

This earns (1 mark). Both side-by-side springs stretch by the 2 mm that node 2 moves:

$$\begin{aligned}
N_1 &= k_1(u_2 - u_1) &&\text{put the values in} \\
N_1 &= 150(2 - 0) &&\text{subtract in the bracket} \\
N_1 &= 150(2) &&\text{multiply} \\
N_1 &= \mathbf{300 \text{ N}}
\end{aligned}$$

$$\begin{aligned}
N_2 &= k_2(u_2 - u_1) &&\text{put the values in} \\
N_2 &= 250(2 - 0) &&\text{subtract in the bracket} \\
N_2 &= 250(2) &&\text{multiply} \\
N_2 &= \mathbf{500 \text{ N}}
\end{aligned}$$

This earns (2 marks). Together they pull with 800 N, which is the load ✓

**Revise:** [[finite-element-method/01-what-the-finite-element-method-is|What the Finite Element Method Is]].

</details>

### (b) Find the mistake
<!-- q: open id="638333a0" marks="4" -->

Spring 1 (300 N/mm) joins nodes 1 and 2. Spring 2 (100 N/mm) joins nodes 2 and 3. A student writes

$$K = \begin{bmatrix} 300 & -300 & 0 \\ -300 & 300 & -100 \\ 0 & -100 & 100 \end{bmatrix}$$

Which number is wrong? How could the student have noticed without knowing the answer? Write the right matrix, and say what the zeros mean. (4 marks)

<details><summary>Solution</summary>

The number in row 2, column 2 is wrong. Node 2 belongs to both springs, so their stiffnesses must be added (1 mark).

**What we know:** $k_1 = 300$ N/mm, $k_2 = 100$ N/mm. **What we want:** $K_{22} = ?$

$$\begin{aligned}
K_{22} &= k_1 + k_2 &&\text{put the values in} \\
K_{22} &= 300 + 100 &&\text{add} \\
K_{22} &= \mathbf{400 \text{ N/mm}}
\end{aligned}$$

$$K = \begin{bmatrix} 300 & -300 & 0 \\ -300 & 400 & -100 \\ 0 & -100 & 100 \end{bmatrix}$$

That earns (1 mark). Every row must add up to 0, because moving all the nodes by the same amount stretches nothing. The student's row 2 adds up to −100 (1 mark). The zeros say that no spring joins node 1 to node 3 (1 mark).

**Revise:** [[finite-element-method/01-what-the-finite-element-method-is|What the Finite Element Method Is]].

</details>

### (c) Four jobs, four methods
<!-- q: open id="45093a0e" marks="4" -->

Choose a numerical method for each job, with one reason: (i) the stress in a gear tooth; (ii) air flowing through a duct; (iii) the sound of a horn spreading into open air; (iv) a wave of water breaking against a wall. Choose from finite elements, finite volumes, boundary elements, and particles with no mesh. (4 marks)

<details><summary>Solution</summary>

1. Finite elements: the tooth is a solid with a complicated shape (1 mark).
2. Finite volumes: what flows into each small cell must flow out, and this method guarantees it (1 mark).
3. Boundary elements: only the surface of the horn is cut into pieces, so open air without an end is no problem (1 mark).
4. Particles with no mesh: the water splashes and breaks up, and a mesh would be torn apart (1 mark).

**Revise:** [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]].

</details>

## Question 2

A hoist hangs from two steel bars ($E = 200{,}000$ MPa) that meet at node 3. Node 1 (0, 0) and node 2 (0, −2000) are pinned to a wall, and node 3 is at (1500, 0). All positions are in millimetres. Bar 1 joins nodes 1 and 3, with $A = 225$ mm². Bar 2 joins nodes 2 and 3, with $A = 625$ mm². The hoist pulls node 3 straight down with 16,000 N.

![A flat bar 1500 mm long and a strut that starts 2000 mm lower on the wall meet at node 3. A load of 16,000 N pulls node 3 down.](../../finite-element-method/images/s533-m1-strut.svg)

### (a) Build the system
<!-- q: open id="62848e5a" marks="6" -->

Find the stiffness of each bar, and write the system of equations for $u_3$ and $v_3$. (6 marks)

<details><summary>Solution</summary>

**What we know:** the positions, $E = 200{,}000$ MPa, $A_1 = 225$ mm², $A_2 = 625$ mm². **What we want:** $k_1 = ?$, $k_2 = ?$, $K = ?$

Bar 1 is flat, so $L_1 = 1500$ mm, $c = 1$ and $s = 0$.

$$\begin{aligned}
k_1 &= \dfrac{EA_1}{L_1} &&\text{put the values in} \\
k_1 &= \dfrac{200{,}000 \times 225}{1500} &&\text{multiply on top} \\
k_1 &= \dfrac{45{,}000{,}000}{1500} &&\text{divide} \\
k_1 &= \mathbf{30{,}000 \text{ N/mm}}
\end{aligned}$$

This earns (1 mark). Bar 2, from node 2 to node 3, goes 1500 across and 2000 up:

$$\begin{aligned}
L_2 &= \sqrt{\text{across}^2 + \text{up}^2} &&\text{put the values in} \\
L_2 &= \sqrt{1500^2 + 2000^2} &&\text{square $1500$} \\
L_2 &= \sqrt{2{,}250{,}000 + 2000^2} &&\text{square $2000$} \\
L_2 &= \sqrt{2{,}250{,}000 + 4{,}000{,}000} &&\text{add} \\
L_2 &= \sqrt{6{,}250{,}000} &&\text{take the square root} \\
L_2 &= 2500 \text{ mm}
\end{aligned}$$

$$\begin{aligned}
k_2 &= \dfrac{EA_2}{L_2} &&\text{put the values in} \\
k_2 &= \dfrac{200{,}000 \times 625}{2500} &&\text{multiply on top} \\
k_2 &= \dfrac{125{,}000{,}000}{2500} &&\text{divide} \\
k_2 &= \mathbf{50{,}000 \text{ N/mm}}
\end{aligned}$$

$$\begin{aligned}
c &= \dfrac{\text{across}}{L_2} &&\text{put the values in} \\
c &= \dfrac{1500}{2500} &&\text{divide} \\
c &= 0.6
\end{aligned}$$

$$\begin{aligned}
s &= \dfrac{\text{up}}{L_2} &&\text{put the values in} \\
s &= \dfrac{2000}{2500} &&\text{divide} \\
s &= 0.8
\end{aligned}$$

This earns (2 marks). Add at node 3:

| N/mm | $kc^2$ | $kcs$ | $ks^2$ |
| :-- | --: | --: | --: |
| Bar 1 | 30,000 | 0 | 0 |
| Bar 2 | 18,000 | 24,000 | 32,000 |
| **Total** | **48,000** | **24,000** | **32,000** |

This earns (2 marks).

$$\begin{bmatrix} 48{,}000 & 24{,}000 \\ 24{,}000 & 32{,}000 \end{bmatrix}\begin{bmatrix} u_3 \\ v_3 \end{bmatrix} = \begin{bmatrix} 0 \\ -16{,}000 \end{bmatrix}$$

This earns (1 mark).

**Revise:** [[finite-element-method/02-truss-elements|Truss Elements]], [[finite-element-method/05-static-analysis-of-complex-structures|Static Analysis of Complex Structures]].

</details>

### (b) Movements and bar forces
<!-- q: open id="8e24a5e4" marks="6" -->

The system for node 3 is $48{,}000u_3 + 24{,}000v_3 = 0$ and $24{,}000u_3 + 32{,}000v_3 = -16{,}000$, in N and mm. Solve it. Then find the force in bar 1 ($k = 30{,}000$ N/mm, $c = 1$, $s = 0$) and in bar 2 ($k = 50{,}000$ N/mm, $c = 0.6$, $s = 0.8$). (6 marks)

<details><summary>Solution</summary>

**What we know:** the two equations, and nodes 1 and 2 don't move. **What we want:** $u_3 = ?$, $v_3 = ?$, $N_1 = ?$, $N_2 = ?$

Row A gives $v_3$ in terms of $u_3$:

$$\begin{aligned}
48{,}000u_3 + 24{,}000v_3 &= 0 &&\text{subtract $48{,}000u_3$ from both sides} \\
24{,}000v_3 &= -48{,}000u_3 &&\text{divide both sides by $24{,}000$} \\
v_3 &= -2u_3
\end{aligned}$$

Row B:

$$\begin{aligned}
24{,}000u_3 + 32{,}000v_3 &= -16{,}000 &&\text{put $v_3 = -2u_3$ in} \\
24{,}000u_3 + 32{,}000(-2u_3) &= -16{,}000 &&\text{multiply} \\
24{,}000u_3 - 64{,}000u_3 &= -16{,}000 &&\text{subtract on the left} \\
-40{,}000u_3 &= -16{,}000 &&\text{divide both sides by $-40{,}000$} \\
u_3 &= \mathbf{0.4 \text{ mm}}
\end{aligned}$$

$$\begin{aligned}
v_3 &= -2u_3 &&\text{put the value in} \\
v_3 &= -2(0.4) &&\text{multiply} \\
v_3 &= \mathbf{-0.8 \text{ mm}}
\end{aligned}$$

This earns (3 marks). The bar forces:

$$\begin{aligned}
N_1 &= k_1(c\,u_3 + s\,v_3) &&\text{put the values in} \\
N_1 &= 30{,}000(1(0.4) + 0(-0.8)) &&\text{multiply the first pair} \\
N_1 &= 30{,}000(0.4 + 0(-0.8)) &&\text{multiply the second pair} \\
N_1 &= 30{,}000(0.4 + 0) &&\text{add in the bracket} \\
N_1 &= 30{,}000(0.4) &&\text{multiply} \\
N_1 &= \mathbf{12{,}000 \text{ N}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
N_2 &= k_2(c\,u_3 + s\,v_3) &&\text{put the values in} \\
N_2 &= 50{,}000(0.6(0.4) + 0.8(-0.8)) &&\text{multiply the first pair} \\
N_2 &= 50{,}000(0.24 + 0.8(-0.8)) &&\text{multiply the second pair} \\
N_2 &= 50{,}000(0.24 - 0.64) &&\text{subtract in the bracket} \\
N_2 &= 50{,}000(-0.4) &&\text{multiply} \\
N_2 &= \mathbf{-20{,}000 \text{ N}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[finite-element-method/02-truss-elements|Truss Elements]], [[finite-element-method/05-static-analysis-of-complex-structures|Static Analysis of Complex Structures]].

</details>

### (c) Check, then worry
<!-- q: open id="9c166e45" marks="3" -->

A program says that the flat bar of this hoist is stretched with 12,000 N, and that the strut ($c = 0.6$, $s = 0.8$) is squashed with 20,000 N. Show that node 3 is in balance under the 16,000 N load. Which bar needs one more check that the program did not make? (3 marks)

<details><summary>Solution</summary>

**What we know:** strut 20,000 N squashed, flat bar 12,000 N stretched, load 16,000 N. **What we want:** the strut's push up $= ?$ and across $= ?$

$$\begin{aligned}
\text{up} &= s \times 20{,}000 &&\text{put the value in} \\
\text{up} &= 0.8 \times 20{,}000 &&\text{multiply} \\
\text{up} &= \mathbf{16{,}000 \text{ N}}
\end{aligned}$$

That is the load ✓ (1 mark).

$$\begin{aligned}
\text{across} &= c \times 20{,}000 &&\text{put the value in} \\
\text{across} &= 0.6 \times 20{,}000 &&\text{multiply} \\
\text{across} &= \mathbf{12{,}000 \text{ N}}
\end{aligned}$$

The strut pushes node 3 away from the wall with 12,000 N, and the flat bar pulls it back with 12,000 N ✓ (1 mark). The strut needs a check for **buckling**. It is long and squashed, so it can bow sideways while its stress is still low, and a truss element doesn't show this (1 mark).

**Revise:** [[finite-element-method/02-truss-elements|Truss Elements]].

</details>

## Question 3

### (a) A step on the side of a bus
<!-- q: open id="a831a856" marks="7" -->

An aluminium step ($E = 70{,}000$ MPa, $I = 600{,}000$ mm⁴) sticks out 1000 mm from a frame that holds it stiffly. A load of 252 N presses down on its free end. Use one beam element to find how far the free end moves and how much it turns. For a beam element, the rows of $v_2$ and $\theta_2$ are

$$k_b\begin{bmatrix} 12 & -6L \\ -6L & 4L^2 \end{bmatrix}\begin{bmatrix} v_2 \\ \theta_2 \end{bmatrix} = \begin{bmatrix} F_2 \\ M_2 \end{bmatrix}\qquad k_b = \dfrac{EI}{L^3}$$ (7 marks)

<details><summary>Solution</summary>

**What we know:** $E = 70{,}000$ MPa, $I = 600{,}000$ mm⁴, $L = 1000$ mm, $F_2 = -252$ N, $M_2 = 0$ N mm. **What we want:** $v_2 = ?$, $\theta_2 = ?$

$$\begin{aligned}
k_b &= \dfrac{EI}{L^3} &&\text{put the values in} \\
k_b &= \dfrac{70{,}000 \times 600{,}000}{1000^3} &&\text{multiply on top} \\
k_b &= \dfrac{42{,}000{,}000{,}000}{1000^3} &&\text{cube $1000$} \\
k_b &= \dfrac{42{,}000{,}000{,}000}{1{,}000{,}000{,}000} &&\text{divide} \\
k_b &= \mathbf{42 \text{ N/mm}}
\end{aligned}$$

This earns (2 marks). The entries are $12k_b = 504$, $6Lk_b = 252{,}000$ and $4L^2k_b = 168{,}000{,}000$ (1 mark). Row B gives the turn:

$$\begin{aligned}
-252{,}000v_2 + 168{,}000{,}000\theta_2 &= 0 &&\text{add $252{,}000v_2$ to both sides} \\
168{,}000{,}000\theta_2 &= 252{,}000v_2 &&\text{divide both sides by $168{,}000{,}000$} \\
\theta_2 &= 0.0015v_2
\end{aligned}$$

This earns (1 mark). Row A:

$$\begin{aligned}
504v_2 - 252{,}000\theta_2 &= -252 &&\text{put $\theta_2 = 0.0015v_2$ in} \\
504v_2 - 252{,}000(0.0015v_2) &= -252 &&\text{multiply} \\
504v_2 - 378v_2 &= -252 &&\text{subtract on the left} \\
126v_2 &= -252 &&\text{divide both sides by $126$} \\
v_2 &= \mathbf{-2 \text{ mm}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\theta_2 &= 0.0015v_2 &&\text{put the value in} \\
\theta_2 &= 0.0015(-2) &&\text{multiply} \\
\theta_2 &= \mathbf{-0.003 \text{ rad}}
\end{aligned}$$

The end goes 2 mm down, and turns clockwise by 0.003 rad (1 mark).

**Revise:** [[finite-element-method/03-beam-elements|Beam Elements]].

</details>

### (b) Draw the bent beam
<!-- q: sketch id="2b167bc5" marks="5" -->

A beam 2000 mm long is fixed stiffly into a wall at each end, and carries 1000 N in its middle. Use $M = \dfrac{FL}{8}$ to find the moment at each wall. Then sketch the bent beam, much exaggerated. Mark where it hogs and where it sags. (5 marks)

<details><summary>Solution</summary>

**What we know:** $F = 1000$ N, $L = 2000$ mm. **What we want:** $M = ?$

$$\begin{aligned}
M &= \dfrac{FL}{8} &&\text{put the values in} \\
M &= \dfrac{1000 \times 2000}{8} &&\text{multiply on top} \\
M &= \dfrac{2{,}000{,}000}{8} &&\text{divide} \\
M &= \mathbf{250{,}000 \text{ N mm}}
\end{aligned}$$

This earns (2 marks).

![A beam fixed at both walls, bent down by 1000 N in the middle. It leaves each wall level, hogs near the walls and sags in the middle.](../../finite-element-method/images/s533-m1-fixed.svg)

**What to check in your drawing:**

- The beam leaves each wall level, without a corner, because a fixed end can't turn (1 mark).
- It is lowest in the middle, and level there too (1 mark).
- It hogs near both walls, like a frown, and sags in the middle, like a smile (1 mark).

**Revise:** [[finite-element-method/03-beam-elements|Beam Elements]].

</details>

### (c) Truss or beam?
<!-- q: open id="075e90e2" marks="3" -->

Say which element you would use for each, truss or beam, with one reason: (i) a bar in a bridge, held by one pin at each end, with loads only at the pins; (ii) a wooden plank across a gutter, with a man standing in its middle; (iii) the legs and top of a steel gate, welded together at the corners. (3 marks)

<details><summary>Solution</summary>

1. Truss: a bar that is pinned and loaded only at its ends can just be stretched or squashed (1 mark).
2. Beam: the man presses between the ends, so the plank bends (1 mark).
3. Beam: a welded corner can't turn freely, so when one part turns it bends the other (1 mark).

**Revise:** [[finite-element-method/02-truss-elements|Truss Elements]], [[finite-element-method/03-beam-elements|Beam Elements]].

</details>

## Question 4

A generator weighing 9000 N stands on a rigid platform. The platform is 3000 mm long and rests on spring A at its left end, with $k_A = 500$ N/mm, and on spring B at its right end, with $k_B = 250$ N/mm.

### (a) The generator in the middle
<!-- q: open id="6c252f1a" marks="7" -->

The generator stands in the middle, 1500 mm from A. Find the force in each spring, how far each end sinks, and how much the platform tilts. (7 marks)

<details><summary>Solution</summary>

**What we know:** $W = 9000$ N at $b = 1500$ mm from A, spring B at $a = 3000$ mm from A, $k_A = 500$ N/mm, $k_B = 250$ N/mm. **What we want:** $F_A = ?$, $F_B = ?$, $\delta_A = ?$, $\delta_B = ?$, $\theta = ?$

Take moments about A:

$$\begin{aligned}
F_B \times a &= W \times b &&\text{put the values in} \\
F_B \times 3000 &= 9000 \times 1500 &&\text{multiply on the right} \\
F_B \times 3000 &= 13{,}500{,}000 &&\text{divide both sides by $3000$} \\
F_B &= \mathbf{4500 \text{ N}}
\end{aligned}$$

$$\begin{aligned}
F_A + F_B &= W &&\text{put the values in} \\
F_A + 4500 &= 9000 &&\text{subtract $4500$ from both sides} \\
F_A &= \mathbf{4500 \text{ N}}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
\delta_A &= \dfrac{F_A}{k_A} &&\text{put the values in} \\
\delta_A &= \dfrac{4500}{500} &&\text{divide} \\
\delta_A &= \mathbf{9 \text{ mm}}
\end{aligned}$$

$$\begin{aligned}
\delta_B &= \dfrac{F_B}{k_B} &&\text{put the values in} \\
\delta_B &= \dfrac{4500}{250} &&\text{divide} \\
\delta_B &= \mathbf{18 \text{ mm}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\theta &= \dfrac{\delta_B - \delta_A}{L} &&\text{put the values in} \\
\theta &= \dfrac{18 - 9}{3000} &&\text{subtract on top} \\
\theta &= \dfrac{9}{3000} &&\text{divide} \\
\theta &= \mathbf{0.003 \text{ rad}}
\end{aligned}$$

The right end is lower, because spring B is softer (2 marks).

**Revise:** [[finite-element-method/04-rigid-elements-in-an-elastic-environment|Rigid Elements in an Elastic Environment]].

</details>

### (b) Make it stand level
<!-- q: open id="3b63a094" marks="5" -->

How far from A must the 9000 N generator stand, so that the platform sinks without tilting? (5 marks)

<details><summary>Solution</summary>

**What we know:** $W = 9000$ N, $k_A = 500$ N/mm, $k_B = 250$ N/mm, $a = 3000$ mm, and both ends sink by the same $\delta$. **What we want:** $\delta = ?$, $F_B = ?$, $b = ?$

$$\begin{aligned}
k_A\,\delta + k_B\,\delta &= W &&\text{put the values in} \\
500\delta + 250\delta &= 9000 &&\text{add on the left} \\
750\delta &= 9000 &&\text{divide both sides by $750$} \\
\delta &= 12 \text{ mm}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
F_B &= k_B\,\delta &&\text{put the values in} \\
F_B &= 250 \times 12 &&\text{multiply} \\
F_B &= 3000 \text{ N}
\end{aligned}$$

This earns (1 mark). Moments about A:

$$\begin{aligned}
W \times b &= F_B \times a &&\text{put the values in} \\
9000 \times b &= 3000 \times 3000 &&\text{multiply on the right} \\
9000 \times b &= 9{,}000{,}000 &&\text{divide both sides by $9000$} \\
b &= \mathbf{1000 \text{ mm}}
\end{aligned}$$

It must stand nearer to the stiffer spring (2 marks).

**Revise:** [[finite-element-method/04-rigid-elements-in-an-elastic-environment|Rigid Elements in an Elastic Environment]].

</details>

### (c) What "rigid" means
<!-- q: open id="d6b9196c" marks="3" -->

What do we ignore when we call a part rigid? Why can't you find the force in a rigid element from stiffness × stretch? Name one platform that you should not call rigid. (3 marks)

<details><summary>Solution</summary>

We ignore its own bending and stretching. It moves as one piece (1 mark). Its stretch is taken as 0, so stiffness × stretch says nothing, and the force comes from equilibrium (1 mark). A long, thin wooden board is one example: it bends by more than its springs sink (1 mark).

**Revise:** [[finite-element-method/04-rigid-elements-in-an-elastic-environment|Rigid Elements in an Elastic Environment]].

</details>

## Question 5

Two trolleys stand in a row between two walls. Trolley 1 has a mass of 4 kg, and trolley 2 has a mass of 2 kg. A spring of 800 N/m joins the left wall to trolley 1, one of 400 N/m joins the two trolleys, and one of 200 N/m joins trolley 2 to the right wall. Forces $F_1$ and $F_2$ push the trolleys to the right.

### (a) Mass, stiffness and motion
<!-- q: open id="588ca7eb" marks="6" -->

Write the mass matrix, the stiffness matrix and the two equations of motion. (6 marks)

<details><summary>Solution</summary>

**What we know:** $m_1 = 4$ kg, $m_2 = 2$ kg, $k_1 = 800$ N/m, $k_2 = 400$ N/m, $k_3 = 200$ N/m. **What we want:** $M = ?$, $K = ?$, the two equations

$$M = \begin{bmatrix} 4 & 0 \\ 0 & 2 \end{bmatrix} \text{ kg}$$

This earns (1 mark). Each trolley touches two springs, so both numbers on the diagonal are sums:

$$\begin{aligned}
K &= \begin{bmatrix} k_1 + k_2 & -k_2 \\ -k_2 & k_2 + k_3 \end{bmatrix} &&\text{put the values in} \\
K &= \begin{bmatrix} 800 + 400 & -400 \\ -400 & 400 + 200 \end{bmatrix} &&\text{add} \\
K &= \begin{bmatrix} 1200 & -400 \\ -400 & 600 \end{bmatrix} \text{ N/m}
\end{aligned}$$

This earns (3 marks). Each row of $M\ddot u + Ku = F$ is one trolley:

$$4\ddot x_1 + 1200x_1 - 400x_2 = F_1$$

$$2\ddot x_2 - 400x_1 + 600x_2 = F_2$$

This earns (2 marks).

**Revise:** [[finite-element-method/06-odes-in-a-finite-element-formulation|Systems of Ordinary Differential Equations in a Finite Element Formulation]].

</details>

### (b) Ready for the computer
<!-- q: open id="684c6f82" marks="6" -->

Two trolleys obey $4\ddot x_1 + 1200x_1 - 400x_2 = F_1$ and $2\ddot x_2 - 400x_1 + 600x_2 = F_2$. Write this as a system of four first-order equations. (6 marks)

<details><summary>Solution</summary>

**What we know:** the two equations, and $v = \dot x$. **What we want:** $\dot x_1 = ?$, $\dot x_2 = ?$, $\dot v_1 = ?$, $\dot v_2 = ?$

The first two say what velocity is (2 marks):

$$\dot x_1 = v_1$$

$$\dot x_2 = v_2$$

For the others, write $\dot v$ in place of $\ddot x$ and get it alone:

$$\begin{aligned}
4\dot v_1 + 1200x_1 - 400x_2 &= F_1 &&\text{subtract $1200x_1$ from both sides} \\
4\dot v_1 - 400x_2 &= F_1 - 1200x_1 &&\text{add $400x_2$ to both sides} \\
4\dot v_1 &= F_1 - 1200x_1 + 400x_2 &&\text{divide both sides by $4$} \\
\dot v_1 &= \dfrac{F_1}{4} - 300x_1 + 100x_2
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
2\dot v_2 - 400x_1 + 600x_2 &= F_2 &&\text{add $400x_1$ to both sides} \\
2\dot v_2 + 600x_2 &= F_2 + 400x_1 &&\text{subtract $600x_2$ from both sides} \\
2\dot v_2 &= F_2 + 400x_1 - 600x_2 &&\text{divide both sides by $2$} \\
\dot v_2 &= \dfrac{F_2}{2} + 200x_1 - 300x_2
\end{aligned}$$

This earns (2 marks).

**Revise:** [[finite-element-method/06-odes-in-a-finite-element-formulation|Systems of Ordinary Differential Equations in a Finite Element Formulation]].

</details>

### (c) Read the equation
<!-- q: open id="e677bdad" marks="3" -->

In $M\ddot u + Ku = F$, say in words what $M\ddot u$ and $Ku$ stand for. What is left of the equation when the load has been steady for a long time and nothing moves any more? (3 marks)

<details><summary>Solution</summary>

$M\ddot u$ is mass times acceleration: the masses resist being sped up or slowed down (1 mark). $Ku$ is stiffness times movement: the springs or bars pull back (1 mark). When nothing moves, $\ddot u = 0$, and we are back to the static equation $Ku = F$ (1 mark).

**Revise:** [[finite-element-method/06-odes-in-a-finite-element-formulation|Systems of Ordinary Differential Equations in a Finite Element Formulation]].

</details>

## Question 6

### (a) Two natural frequencies
<!-- q: open id="ce23789f" marks="9" -->

Two machines on one frame have $M = \begin{bmatrix} 2 & 0 \\ 0 & 2 \end{bmatrix}$ kg and $K = \begin{bmatrix} 29 & -21 \\ -21 & 29 \end{bmatrix}$ N/m. Find both natural frequencies, both periods, and both mode shapes. (9 marks)

<details><summary>Solution</summary>

**What we know:** $M$ and $K$. **What we want:** $\omega_1 = ?$, $\omega_2 = ?$, $T_1 = ?$, $T_2 = ?$, $\phi_1 = ?$, $\phi_2 = ?$

$$\begin{aligned}
\det(K - \omega^2M) &= 0 &&\text{write the determinant} \\
(29 - 2\omega^2)^2 - (-21)^2 &= 0 &&\text{square $-21$} \\
(29 - 2\omega^2)^2 - 441 &= 0 &&\text{add $441$ to both sides} \\
(29 - 2\omega^2)^2 &= 441 &&\text{take the square root} \\
29 - 2\omega^2 &= \pm 21
\end{aligned}$$

This earns (2 marks). The plus sign gives the smaller root:

$$\begin{aligned}
29 - 2\omega_1^2 &= 21 &&\text{subtract $29$ from both sides} \\
-2\omega_1^2 &= -8 &&\text{divide both sides by $-2$} \\
\omega_1^2 &= 4 &&\text{take the square root} \\
\omega_1 &= \mathbf{2 \text{ rad/s}}
\end{aligned}$$

The minus sign gives the bigger one:

$$\begin{aligned}
29 - 2\omega_2^2 &= -21 &&\text{subtract $29$ from both sides} \\
-2\omega_2^2 &= -50 &&\text{divide both sides by $-2$} \\
\omega_2^2 &= 25 &&\text{take the square root} \\
\omega_2 &= \mathbf{5 \text{ rad/s}}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
T_1 &= \dfrac{2\pi}{\omega_1} &&\text{put the values in} \\
T_1 &= \dfrac{2 \times 3.142}{2} &&\text{multiply on top} \\
T_1 &= \dfrac{6.284}{2} &&\text{divide} \\
T_1 &= \mathbf{3.14 \text{ s}}
\end{aligned}$$

$$\begin{aligned}
T_2 &= \dfrac{2\pi}{\omega_2} &&\text{put the values in} \\
T_2 &= \dfrac{2 \times 3.142}{5} &&\text{multiply on top} \\
T_2 &= \dfrac{6.284}{5} &&\text{divide} \\
T_2 &= \mathbf{1.26 \text{ s}}
\end{aligned}$$

This earns (2 marks). For the shapes, write $\phi = (a, b)$. With $\omega^2 = 4$, take $2 \times 4 = 8$ from each number on the diagonal of $K$. Row 1:

$$\begin{aligned}
21a - 21b &= 0 &&\text{add $21b$ to both sides} \\
21a &= 21b &&\text{divide both sides by $21$} \\
a &= b
\end{aligned}$$

So $\phi_1 = \mathbf{(1, 1)}$ (1 mark). With $\omega^2 = 25$, take $2 \times 25 = 50$ from each. Row 1:

$$\begin{aligned}
-21a - 21b &= 0 &&\text{add $21a$ to both sides} \\
-21b &= 21a &&\text{divide both sides by $-21$} \\
b &= -a
\end{aligned}$$

So $\phi_2 = \mathbf{(1, -1)}$ (1 mark).

**Revise:** [[finite-element-method/07-dynamic-analysis-of-complex-structures|Dynamic Analysis of Complex Structures]].

</details>

### (b) Draw the two shapes
<!-- q: sketch id="80ce1adf" marks="3" -->

Two equal masses hang side by side on springs, and are joined by a third spring. Their mode shapes are (1, 1) and (1, −1). Draw both shapes, with an arrow on each mass. Which shape has the higher frequency? (3 marks)

<details><summary>Solution</summary>

![Two drawings. In the first, both masses move down together. In the second, mass 1 moves down while mass 2 moves up, and the spring between them is stretched.](../../finite-element-method/images/s533-m1-modes.svg)

**What to check in your drawing:**

- For (1, 1), both arrows point the same way and are equally long (1 mark).
- For (1, −1), the arrows are equally long and point opposite ways (1 mark).
- The second shape is marked as the faster one: only there does the joining spring work as well, so the pull back is stronger (1 mark).

**Revise:** [[finite-element-method/07-dynamic-analysis-of-complex-structures|Dynamic Analysis of Complex Structures]].

</details>

### (c) Two small mistakes?
<!-- q: open id="ea9a877b" marks="3" -->

A student solves $\det(K - \omega^2M) = 0$, gets 36, and writes "the natural frequency is 36 rad/s". Another student finds the mode shape (1, 1) where the book says (3, 3). Who is wrong, and why? (3 marks)

<details><summary>Solution</summary>

The first student is wrong. The equation gives $\omega^2$, not $\omega$ (1 mark). So the natural frequency is 6 rad/s, the square root of 36 (1 mark). The second student is right: only the ratio of the numbers matters in a mode shape, and (1, 1) and (3, 3) have the same ratio (1 mark).

**Revise:** [[finite-element-method/07-dynamic-analysis-of-complex-structures|Dynamic Analysis of Complex Structures]].

</details>

## About this mock exam

We hold no past paper for SSG 533, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three SSG 533 mocks together touch every topic on the course page. The structures, loads and sizes are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ssg533_mocks.py`.
