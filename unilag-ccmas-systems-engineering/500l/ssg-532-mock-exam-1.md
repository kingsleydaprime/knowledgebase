---
id: b88cc2dd-d3ec-4a32-a6a8-54e63186fd0d
kind: exam
minutes: 120
choose: 4
---

# SSG 532 Mock Exam 1

This paper covers interactive graphics, drawing with a graphics API, CAD packages, the finite element method, checking a simulation, NASTRAN and design optimisation. Sit it closed book, on paper, in one go. You need a calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Dragging a door
<!-- q: open id="df992892" marks="5" -->

A designer wants to move a door in a house plan. She can type `move door 30 cm right`, or she can drag the door with the mouse. Name the two ways of computing. Say which one suits her better, and why. (5 marks)

<details><summary>Solution</summary>

- Typing is **command based computing** (1 mark), and dragging is **interactive computing** (1 mark).
- Dragging suits her better (1 mark).
- With a command she types, waits, and only then sees the result, so each try costs a whole turn (1 mark). When she drags, the plan changes under her hand, so she can look, try and adjust without stopping (1 mark).

**Revise:** [[computer-graphics/01-introduction-to-computer-graphics|Introduction to Computer Graphics]].

</details>

### (b) Once, or every time?
<!-- q: open id="fde30fa0" marks="5" -->

A Python program uses OpenGL to show a spinning water pump. Say whether each job is done once or in every frame: (i) compile the shaders; (ii) clear the picture; (iii) send the corners of the pump to a buffer; (iv) make the draw call; (v) send the new angle. (5 marks)

<details><summary>Solution</summary>

- **(i)** Once (1 mark).
- **(ii)** Every frame (1 mark).
- **(iii)** Once (1 mark). The corners never change, because the shader turns them.
- **(iv)** Every frame (1 mark).
- **(v)** Every frame (1 mark). The angle is a uniform, one small number.

**Revise:** [[computer-graphics/48-graphics-api-programming|Graphics API Programming]].

</details>

### (c) Where is the valve?
<!-- q: open id="6bc4ab97" marks="5" -->

In OpenGL's normalised device coordinates, a valve is at $(-0.25, 0.6)$. The window is 1200 pixels wide and 800 pixels high. Find its pixel, counted from the bottom left. (5 marks)

<details><summary>Solution</summary>

**What we know:** $x_{\text{ndc}} = -0.25$, $y_{\text{ndc}} = 0.6$, $W = 1200$, $H = 800$ pixels. **What we want:** $x_{\text{px}} = ?$, $y_{\text{px}} = ?$

$$\begin{aligned}
x_{\text{px}} &= \dfrac{x_{\text{ndc}} + 1}{2} \times W &&\text{put the values in} \\
x_{\text{px}} &= \dfrac{-0.25 + 1}{2} \times 1200 &&\text{add on top} \\
x_{\text{px}} &= \dfrac{0.75}{2} \times 1200 &&\text{divide} \\
x_{\text{px}} &= 0.375 \times 1200 &&\text{multiply} \\
x_{\text{px}} &= \mathbf{450}
\end{aligned}$$

The formula earns (1 mark), and the answer earns (2 marks).

$$\begin{aligned}
y_{\text{px}} &= \dfrac{y_{\text{ndc}} + 1}{2} \times H &&\text{put the values in} \\
y_{\text{px}} &= \dfrac{0.6 + 1}{2} \times 800 &&\text{add on top} \\
y_{\text{px}} &= \dfrac{1.6}{2} \times 800 &&\text{divide} \\
y_{\text{px}} &= 0.8 \times 800 &&\text{multiply} \\
y_{\text{px}} &= \mathbf{640}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[computer-graphics/48-graphics-api-programming|Graphics API Programming]].

</details>

## Question 2

Two springs stand in a row from a wall. Spring 1 has $k_1 = 400$ N/mm and joins the wall (node 1) to node 2. Spring 2 has $k_2 = 100$ N/mm and joins node 2 to node 3. A force of 400 N pulls node 3 to the right.

![Two springs in a row from a wall, 400 and 100 newtons per millimetre, pulled at node 3 with 400 newtons](../../computer-graphics/images/ssg532-m1-springs.svg)

### (a) How far does each node move?
<!-- q: open id="66212025" marks="9" -->

Assemble the stiffness matrix, put in the support, and find the movements of nodes 2 and 3. (9 marks)

<details><summary>Solution</summary>

**What we know:** $k_1 = 400$, $k_2 = 100$ N/mm, $F_2 = 0$ N, $F_3 = 400$ N, $u_1 = 0$ mm. **What we want:** $u_2 = ?$, $u_3 = ?$

Node 2 belongs to both springs, so its place holds $400 + 100 = 500$:

$$\begin{bmatrix} 400 & -400 & 0 \\ -400 & 500 & -100 \\ 0 & -100 & 100 \end{bmatrix} \begin{bmatrix} u_1 \\ u_2 \\ u_3 \end{bmatrix} = \begin{bmatrix} R_1 \\ 0 \\ 400 \end{bmatrix}$$

The matrix earns (3 marks). Node 1 can't move, so cross out row 1 and column 1 (1 mark):

- Row A: $500u_2 - 100u_3 = 0$
- Row B: $-100u_2 + 100u_3 = 400$

$$\begin{aligned}
\text{left A} + \text{left B} &= \text{right A} + \text{right B} &&\text{put the rows in} \\
(500u_2 - 100u_3) + (-100u_2 + 100u_3) &= 0 + 400 &&\text{cancel $-100u_3$ and $+100u_3$} \\
500u_2 - 100u_2 &= 0 + 400 &&\text{subtract on the left} \\
400u_2 &= 0 + 400 &&\text{add on the right} \\
400u_2 &= 400 &&\text{divide both sides by $400$} \\
u_2 &= \mathbf{1 \text{ mm}}
\end{aligned}$$

This earns (3 marks). Now row B:

$$\begin{aligned}
-100u_2 + 100u_3 &= 400 &&\text{put $u_2 = 1$ in} \\
-100(1) + 100u_3 &= 400 &&\text{multiply} \\
-100 + 100u_3 &= 400 &&\text{add 100 to both sides} \\
100u_3 &= 500 &&\text{divide both sides by $100$} \\
u_3 &= \mathbf{5 \text{ mm}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[finite-element-method/01-what-the-finite-element-method-is|What the Finite Element Method Is]].

</details>

### (b) The force in spring 2
<!-- q: open id="6391538f" marks="3" -->

In a row of springs, node 2 moves 1 mm and node 3 moves 5 mm. The spring between them has $k = 100$ N/mm. Find its force, and say whether it is pulled or squashed. (3 marks)

<details><summary>Solution</summary>

**What we know:** $k = 100$ N/mm, $u_2 = 1$ mm, $u_3 = 5$ mm. **What we want:** $N = ?$

$$\begin{aligned}
N &= k(u_3 - u_2) &&\text{put the values in} \\
N &= 100(5 - 1) &&\text{subtract in the bracket} \\
N &= 100(4) &&\text{multiply} \\
N &= \mathbf{400 \text{ N}}
\end{aligned}$$

This earns (2 marks). It is positive, so the spring is **pulled** (1 mark).

**Revise:** [[finite-element-method/01-what-the-finite-element-method-is|What the Finite Element Method Is]].

</details>

### (c) No wall
<!-- q: open id="200c78eb" marks="3" -->

A student forgets to put in the support, and the program refuses to solve $Ku = F$. Explain why. (3 marks)

<details><summary>Solution</summary>

- With no support, the whole row of springs can slide by any amount (1 mark) without stretching anything (1 mark).
- So there is no single answer for the movements, and the matrix can't be solved (1 mark).

**Revise:** [[finite-element-method/01-what-the-finite-element-method-is|What the Finite Element Method Is]].

</details>

## Question 3

### (a) Three customers
<!-- q: open id="d455fda2" marks="6" -->

Choose a CAD package for each customer, and give one reason: (i) a firm draws wiring plans for hostels, with the walls and wires kept apart; (ii) a student designs a phone stand alone, tests it and 3D prints it, all in one program; (iii) a factory gets a STEP file and must pull one face outwards. (6 marks)

<details><summary>Solution</summary>

- **(i)** **AutoCAD** (1 mark). It is made for flat plans, and layers keep the walls and wires apart (1 mark).
- **(ii)** **Fusion 360** (1 mark). It has design, simulation and manufacture in one program (1 mark).
- **(iii)** **Solid Edge** (1 mark). Its synchronous technology moves a face without needing the model's history (1 mark).

Another package earns the marks too if your reason is good.

**Revise:** [[engineering-design-and-prototyping/21-cad-packages|CAD Packages]].

</details>

### (b) A shop front on paper
<!-- q: open id="aca96911" marks="5" -->

A shop front is 4500 mm wide and 2400 mm high. How big is it on a sheet at a scale of 1:25? Does it fit on A4 paper, which is 297 by 210 mm? (5 marks)

<details><summary>Solution</summary>

**What we know:** 4500 mm by 2400 mm, scale number 25. **What we want:** width on paper $= ?$, height on paper $= ?$

$$\begin{aligned}
\text{width on paper} &= \dfrac{\text{real width}}{\text{scale number}} &&\text{put the values in} \\
\text{width on paper} &= \dfrac{4500}{25} &&\text{divide} \\
\text{width on paper} &= \mathbf{180 \text{ mm}}
\end{aligned}$$

$$\begin{aligned}
\text{height on paper} &= \dfrac{\text{real height}}{\text{scale number}} &&\text{put the values in} \\
\text{height on paper} &= \dfrac{2400}{25} &&\text{divide} \\
\text{height on paper} &= \mathbf{96 \text{ mm}}
\end{aligned}$$

The two sizes earn (4 marks). It fits, since 180 is less than 297 and 96 is less than 210 (1 mark).

**Revise:** [[engineering-design-and-prototyping/21-cad-packages|CAD Packages]].

</details>

### (c) STEP or STL?
<!-- q: open id="fa9b2a2d" marks="4" -->

Another engineer must change the size of a hole in your part. Should you send a STEP file or an STL file? Say what each file holds. (4 marks)

<details><summary>Solution</summary>

- Send **STEP** (1 mark). It holds the exact solid, and nearly every 3D package can open it (1 mark).
- STL holds only the outside skin, as small triangles (1 mark). That is good for a 3D printer, but the hole is no longer a circle that you can resize (1 mark).

**Revise:** [[engineering-design-and-prototyping/21-cad-packages|CAD Packages]].

</details>

## Question 4

### (a) Right equations, solved right
<!-- q: open id="0eedf6d7" marks="5" -->

What is the difference between verification and validation of a simulation? Give one check for each. (5 marks)

<details><summary>Solution</summary>

- **Verification** asks, "Am I solving the equations right?" (1 mark). For example, refine the mesh and see whether the answer still changes (1 mark).
- **Validation** asks, "Am I solving the right equations?" (1 mark). For example, compare the answer with a test on a real part (1 mark).
- You need both, because a well-solved wrong problem still gives a wrong answer (1 mark).

**Revise:** [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]].

</details>

### (b) How many elements are enough?
<!-- q: open id="13248e96" marks="5" -->

With 4 simple elements, the error in the largest stress of a rod is 12%. Each time the number of elements is doubled, that error is halved. How many elements bring it under 2%? (5 marks)

<details><summary>Solution</summary>

**What we know:** 12% with 4 elements, and doubling the elements halves the error. **What we want:** elements for an error under 2% $= ?$

$$\text{new error} = \dfrac{\text{old error}}{2}$$

| Elements | Error |
| --: | --: |
| 4 | 12% |
| 8 | 6% |
| 16 | 3% |
| 32 | **1.5%** |

The rule earns (1 mark), and each new row earns 1, so (3 marks). The first one under 2% is **32 elements** (1 mark).

**Revise:** [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]].

</details>

### (c) A gas bottle that falls
<!-- q: open id="a5919c93" marks="5" -->

A gas bottle falls and hits the floor. The impact lasts 0.02 s. The smallest element is 2 mm wide, and sound travels in the steel at 5000 m/s. Find the largest time step for an explicit solution, and the number of steps. (5 marks)

<details><summary>Solution</summary>

**What we know:** $L_{\min} = 2 \text{ mm} = 0.002$ m, $c = 5000$ m/s, time 0.02 s. **What we want:** $\Delta t = ?$, steps $= ?$

$$\begin{aligned}
\Delta t &= \dfrac{L_{\min}}{c} &&\text{put the values in} \\
\Delta t &= \dfrac{0.002}{5000} &&\text{divide} \\
\Delta t &= \mathbf{0.0000004 \text{ s}}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
\text{steps} &= \dfrac{\text{time}}{\Delta t} &&\text{put the values in} \\
\text{steps} &= \dfrac{0.02}{0.0000004} &&\text{divide} \\
\text{steps} &= \mathbf{50{,}000}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]].

</details>

## Question 5

A student gives NASTRAN this deck. The units are mm, N and MPa.

```text
SOL 101
CEND
  SPC = 1
  LOAD = 2
  DISPLACEMENT = ALL
BEGIN BULK
GRID,1,,0.0,0.0,0.0
GRID,2,,800.0,0.0,0.0
CROD,1,10,1,2
PROD,10,1,150.0
MAT1,1,200000.0,,0.3
SPC1,1,123456,1
SPC1,1,23456,2
FORCE,2,2,,6000.0,1.0,0.0,0.0
ENDDATA
```

### (a) Read it aloud
<!-- q: open id="70ea54ca" marks="6" -->

Say in plain words what each line means: (i) `SOL 101`; (ii) `GRID,2,,800.0,0.0,0.0`; (iii) `CROD,1,10,1,2`; (iv) `PROD,10,1,150.0`; (v) `SPC1,1,123456,1`; (vi) `FORCE,2,2,,6000.0,1.0,0.0,0.0`. (6 marks)

<details><summary>Solution</summary>

- **(i)** Solve for movements and stresses under steady loads (1 mark).
- **(ii)** Node 2 is at $x = 800$ mm, $y = 0$, $z = 0$ (1 mark).
- **(iii)** Bar 1 uses property 10 and joins nodes 1 and 2 (1 mark).
- **(iv)** Property 10 uses material 1, and its area is 150 mm² (1 mark).
- **(v)** In support set 1, node 1 can't move or turn in any direction (1 mark).
- **(vi)** In load set 2, 6000 N acts on node 2 in the direction of plus $x$ (1 mark).

**Revise:** [[finite-element-method/09-nastran|NASTRAN]].

</details>

### (b) What should it answer?
<!-- q: open id="f114eb75" marks="6" -->

A steel bar is 800 mm long, has an area of 150 mm² and $E = 200{,}000$ MPa. One end is fixed, and 6000 N pulls the other. Find the stress in the bar and the movement of the pulled end. (6 marks)

<details><summary>Solution</summary>

**What we know:** $F = 6000$ N, $A = 150$ mm², $L = 800$ mm, $E = 200{,}000$ MPa. **What we want:** $\sigma = ?$, $u = ?$

$$\begin{aligned}
\sigma &= \dfrac{F}{A} &&\text{put the values in} \\
\sigma &= \dfrac{6000}{150} &&\text{divide} \\
\sigma &= \mathbf{40 \text{ MPa}}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
u &= \dfrac{\sigma L}{E} &&\text{put the values in} \\
u &= \dfrac{40 \times 800}{200{,}000} &&\text{multiply on top} \\
u &= \dfrac{32{,}000}{200{,}000} &&\text{divide} \\
u &= \mathbf{0.16 \text{ mm}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[finite-element-method/09-nastran|NASTRAN]].

</details>

### (c) A thousand times too far
<!-- q: open id="a0e558a7" marks="3" -->

A classmate runs the same bar, and gets a movement of 160 mm instead of 0.16 mm. The stress is right. Which card is most likely wrong, and what was the mistake? (3 marks)

<details><summary>Solution</summary>

- The `MAT1` card (1 mark).
- The answer is 1000 times too big, which smells like units. The value of $E$ was given in GPa, as `200.0` (1 mark), but with mm and N it must be in MPa, as `200000.0` (1 mark).

**Revise:** [[finite-element-method/09-nastran|NASTRAN]].

</details>

## Question 6

Five stands for a water tank were simulated. The owner wants a low cost and a small sway in the wind.

| Stand | Cost (₦1,000s) | Sway (mm) |
| :-- | --: | --: |
| P | 200 | 18 |
| Q | 240 | 12 |
| R | 260 | 14 |
| S | 300 | 8 |
| T | 340 | 8 |

### (a) Which stands are still in the race?
<!-- q: open id="fccc4294" marks="6" -->

Find the Pareto front. For each stand that is out, say which stand beats it and why. (6 marks)

<details><summary>Solution</summary>

They stand from cheapest to dearest. Keep a stand only if it sways less than every stand above it.

- **P** stays, because nothing is cheaper (1 mark).
- **Q** stays, since 12 is less than 18 (1 mark).
- **R** is out. Q costs less and sways less (1 mark).
- **S** stays, since 8 is less than 12 (1 mark).
- **T** is out. S sways the same and costs less (1 mark).

The front is **P, Q and S** (1 mark).

![Five stands with cost across and sway up. P, Q and S are joined along the bottom left, and R and T stand behind them](../../computer-graphics/images/ssg532-m1-front.svg)

**Revise:** [[engineering-design-and-prototyping/22-multi-objective-design-optimisation|Multi-Objective Design Optimisation]].

</details>

### (b) Cost matters more
<!-- q: open id="5e1f65d7" marks="6" -->

Only three stands are left: P (₦200,000, 18 mm), Q (₦240,000, 12 mm) and S (₦300,000, 8 mm). Scale each goal from 0 (best) to 1 (worst), and use weights of 0.7 for cost and 0.3 for sway. Which stand wins? (6 marks)

<details><summary>Solution</summary>

**What we know:** cost from 200 to 300, sway from 8 to 18, weights 0.7 and 0.3. **What we want:** the totals of P, Q and S $= ?$

P is best on cost and worst on sway, so it scales to 0 and 1. S is the other way round, 1 and 0. Only Q needs working:

$$\begin{aligned}
\text{scaled cost} &= \dfrac{\text{value} - \text{best}}{\text{worst} - \text{best}} &&\text{put the values in} \\
\text{scaled cost} &= \dfrac{240 - 200}{300 - 200} &&\text{subtract on top} \\
\text{scaled cost} &= \dfrac{40}{300 - 200} &&\text{subtract below} \\
\text{scaled cost} &= \dfrac{40}{100} &&\text{divide} \\
\text{scaled cost} &= \mathbf{0.4}
\end{aligned}$$

$$\begin{aligned}
\text{scaled sway} &= \dfrac{\text{value} - \text{best}}{\text{worst} - \text{best}} &&\text{put the values in} \\
\text{scaled sway} &= \dfrac{12 - 8}{18 - 8} &&\text{subtract on top} \\
\text{scaled sway} &= \dfrac{4}{18 - 8} &&\text{subtract below} \\
\text{scaled sway} &= \dfrac{4}{10} &&\text{divide} \\
\text{scaled sway} &= \mathbf{0.4}
\end{aligned}$$

The scaling earns (3 marks). Now $\text{total} = 0.7 \times \text{cost} + 0.3 \times \text{sway}$:

| Stand | Cost part | Sway part | Total |
| :-- | --: | --: | --: |
| P | 0 | 0.3 | **0.3** |
| Q | 0.28 | 0.12 | **0.4** |
| S | 0.7 | 0 | **0.7** |

The totals earn (2 marks). The lowest total is best, so **stand P** wins (1 mark). It sways the most, but this owner cares most about the money.

**Revise:** [[engineering-design-and-prototyping/22-multi-objective-design-optimisation|Multi-Objective Design Optimisation]].

</details>

### (c) Goal or rule?
<!-- q: open id="aae9ab09" marks="3" -->

"The stand must not sway more than 15 mm." Is this an objective or a constraint? Explain the difference. (3 marks)

<details><summary>Solution</summary>

- It is a **constraint** (1 mark). It is a line that the design may not cross, and a design that crosses it is out (1 mark).
- An objective is something we want as low or as high as possible, such as the cost (1 mark).

**Revise:** [[engineering-design-and-prototyping/22-multi-objective-design-optimisation|Multi-Objective Design Optimisation]].

</details>

## About this mock exam

We hold no past paper for SSG 532, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three SSG 532 mocks together touch every topic on the course page. The designs and their numbers are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ccmas532_mocks.py`.
