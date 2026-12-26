---
id: d4f470f4-c0f9-4185-929b-c66d56ecd0bc
kind: exam
minutes: 120
choose: 4
---

# SSG 532 Mock Exam 2

This paper covers vertex buffers and shaders, springs between walls, the programs round a solver, fluids and hard materials, choosing with limits, and the screen of a CAD package. Sit it closed book, on paper, in one go. You need a calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) The buffer of a roof sheet
<!-- q: open id="f268ccd8" marks="6" -->

A roof sheet has 4 vertices. Each vertex has a position in 3D (3 floats) and then a colour (3 floats). A float takes 4 bytes. Find the stride, the offset of the colour, and the size of the whole buffer. (6 marks)

<details><summary>Solution</summary>

**What we know:** 4 vertices, $3 + 3 = 6$ floats each, 4 bytes a float. **What we want:** stride $= ?$, offset $= ?$, size $= ?$

$$\begin{aligned}
\text{stride} &= \text{floats in one vertex} \times 4 &&\text{put the value in} \\
\text{stride} &= 6 \times 4 &&\text{multiply} \\
\text{stride} &= \mathbf{24 \text{ bytes}}
\end{aligned}$$

$$\begin{aligned}
\text{offset} &= \text{floats before it} \times 4 &&\text{put the value in} \\
\text{offset} &= 3 \times 4 &&\text{multiply} \\
\text{offset} &= \mathbf{12 \text{ bytes}}
\end{aligned}$$

$$\begin{aligned}
\text{size} &= \text{vertices} \times \text{stride} &&\text{put the values in} \\
\text{size} &= 4 \times 24 &&\text{multiply} \\
\text{size} &= \mathbf{96 \text{ bytes}}
\end{aligned}$$

Each answer with its formula earns 2, so (6 marks).

**Revise:** [[computer-graphics/48-graphics-api-programming|Graphics API Programming]].

</details>

### (b) Two shaders, one line
<!-- q: open id="ae63653c" marks="4" -->

What does the vertex shader do, and what does the fragment shader do? One end of an edge is blue, $(0, 0, 1)$, and the other end is red, $(1, 0, 0)$. What colour is its middle, and who worked it out? (4 marks)

<details><summary>Solution</summary>

- The vertex shader runs once for each corner, and places it (1 mark).
- The fragment shader runs once for each covered pixel, and gives it a colour (1 mark).
- The middle is $(0.5, 0, 0.5)$, a purple (1 mark). The graphics card mixed it from the two ends, before the fragment shader ran (1 mark).

**Revise:** [[computer-graphics/48-graphics-api-programming|Graphics API Programming]].

</details>

### (c) A slow laptop
<!-- q: open id="e90851da" marks="5" -->

A simulated fan turns 180° a second. A student sets the step for a laptop that shows 60 frames a second, and then writes that fixed step into the program. How far does the fan turn in one second on a laptop that shows 45 frames a second? What should the student have done? (5 marks)

<details><summary>Solution</summary>

**What we know:** speed 180° a second, 60 frames a second, then 45. **What we want:** step $= ?$, angle on the slow laptop $= ?$

$$\begin{aligned}
\text{step} &= \dfrac{\text{speed}}{\text{frames in a second}} &&\text{put the values in} \\
\text{step} &= \dfrac{180°}{60} &&\text{divide} \\
\text{step} &= \mathbf{3°}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\text{angle} &= \text{step} \times \text{frames} &&\text{put the values in} \\
\text{angle} &= 3° \times 45 &&\text{multiply} \\
\text{angle} &= \mathbf{135°}
\end{aligned}$$

This earns (2 marks). The student should work the angle out from the **time**, not from the number of frames (1 mark).

**Revise:** [[computer-graphics/48-graphics-api-programming|Graphics API Programming]].

</details>

## Question 2

### (a) Pushed between two walls
<!-- q: open id="9ac4fff7" marks="8" -->

Spring 1 ($k_1 = 250$ N/mm) joins the left wall to node 2. Spring 2 ($k_2 = 150$ N/mm) joins node 2 to the right wall. A force of 800 N pushes node 2 to the right. Find how far node 2 moves, and the reaction at each wall. (8 marks)

![Node 2 between two walls, held by springs of 250 and 150 newtons per millimetre, and pushed right with 800 newtons](../../computer-graphics/images/ssg532-m2-walls.svg)

<details><summary>Solution</summary>

**What we know:** $k_1 = 250$, $k_2 = 150$ N/mm, $F_2 = 800$ N, $u_1 = u_3 = 0$ mm. **What we want:** $u_2 = ?$, $R_1 = ?$, $R_3 = ?$

Nodes 1 and 3 can't move, so only row 2 is left. Its stiffness is $250 + 150 = 400$ (2 marks).

$$\begin{aligned}
400u_2 &= 800 &&\text{divide both sides by $400$} \\
u_2 &= \mathbf{2 \text{ mm}}
\end{aligned}$$

This earns (2 marks). Rows 1 and 3 give the reactions:

$$\begin{aligned}
R_1 &= -k_1u_2 &&\text{put the values in} \\
R_1 &= -250(2) &&\text{multiply} \\
R_1 &= \mathbf{-500 \text{ N}}
\end{aligned}$$

$$\begin{aligned}
R_3 &= -k_2u_2 &&\text{put the values in} \\
R_3 &= -150(2) &&\text{multiply} \\
R_3 &= \mathbf{-300 \text{ N}}
\end{aligned}$$

These earn (3 marks). Check: $800 - 500 - 300 = 0$ ✓ (1 mark).

**Revise:** [[finite-element-method/01-what-the-finite-element-method-is|What the Finite Element Method Is]].

</details>

### (b) Four nodes, one matrix
<!-- q: open id="11e99e18" marks="4" -->

Three springs stand in a row: 100, 200 and 300 N/mm. They join nodes 1–2, 2–3 and 3–4. Write the assembled 4 × 4 stiffness matrix. (4 marks)

<details><summary>Solution</summary>

Each spring puts plus on the diagonal and minus off it. Where two springs share a node, add: $100 + 200 = 300$ and $200 + 300 = 500$ (2 marks).

$$K = \begin{bmatrix} 100 & -100 & 0 & 0 \\ -100 & 300 & -200 & 0 \\ 0 & -200 & 500 & -300 \\ 0 & 0 & -300 & 300 \end{bmatrix}$$

The minus numbers and the zeros in the right places earn (2 marks).

**Revise:** [[finite-element-method/01-what-the-finite-element-method-is|What the Finite Element Method Is]].

</details>

### (c) One number is wrong
<!-- q: open id="2a280ed6" marks="3" -->

A classmate assembled two springs in a row, and copied one number wrongly. Which one is it, and how do you know? (3 marks)

$$K = \begin{bmatrix} 200 & -200 & 0 \\ -200 & 550 & -300 \\ 0 & -300 & 300 \end{bmatrix}$$

<details><summary>Solution</summary>

- Every row of the matrix must add up to 0 (1 mark).
- Row 2 gives $-200 + 550 - 300 = 50$, so it is wrong (1 mark).
- The 550 must be $200 + 300 = \mathbf{500}$ (1 mark).

**Revise:** [[finite-element-method/01-what-the-finite-element-method-is|What the Finite Element Method Is]].

</details>

## Question 3

### (a) Before and after the solver
<!-- q: sketch id="5bd4b8f4" marks="6" -->

Draw the three programs that an engineer uses in a finite element job, from the drawing of the part to the coloured picture. Write on each arrow what passes along it, and say where NASTRAN stands. (6 marks)

<details><summary>Solution</summary>

![Three boxes in a row. The pre-processor sends the input deck to the solver, NASTRAN, and the solver sends tables of results to the post-processor](../../computer-graphics/images/ssg532-m2-flow.svg)

**What to check in your drawing:**

- Three boxes in this order: pre-processor, solver, post-processor (3 marks).
- The first arrow carries the input file, or deck (1 mark).
- The second arrow carries the results: movements, forces and stresses (1 mark).
- NASTRAN is the solver in the middle (1 mark).

**Revise:** [[finite-element-method/09-nastran|NASTRAN]].

</details>

### (b) Holding a flat truss
<!-- q: open id="04018553" marks="5" -->

In NASTRAN, what do the directions 1, 2, 3 and 4, 5, 6 mean? A flat truss lies in the $x$–$y$ plane, and joint 7 is free. Write the `SPC1` card that this joint still needs in support set 1, and say why. (5 marks)

<details><summary>Solution</summary>

- 1, 2 and 3 are slides along $x$, $y$ and $z$ (1 mark). 4, 5 and 6 are turns about $x$, $y$ and $z$ (1 mark).
- The card is `SPC1,1,3456,7` (2 marks).
- The flat bars can't stop the joint from moving out of the page or from spinning. If nothing holds it, the matrix can't be solved (1 mark).

**Revise:** [[finite-element-method/09-nastran|NASTRAN]].

</details>

### (c) Too good to believe
<!-- q: open id="27a2cb1c" marks="4" -->

A program gives a smooth, colourful picture of the stress in a crane hook. Name four things to check before you believe it. (4 marks)

<details><summary>Solution</summary>

Any four earn (4 marks):

- Do the reactions balance the loads?
- Does the hook move in the direction you expect?
- Is the size of the answer sensible, and are the units right?
- Does the answer stay the same with a finer mesh?
- Does it agree with a quick calculation by hand?

**Revise:** [[finite-element-method/09-nastran|NASTRAN]] and [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]].

</details>

## Question 4

### (a) Solids and fluids
<!-- q: open id="89375903" marks="4" -->

Engineers usually choose the finite element method for solids and the finite volume method for fluids. What does the finite volume method do, and why does it suit a flow of water? (4 marks)

<details><summary>Solution</summary>

- It cuts the space into small cells, called control volumes (1 mark), and balances what enters and leaves each cell (1 mark).
- What leaves one cell enters the next, so no mass is lost anywhere (1 mark).
- The equations of flow are laws of conservation, so this suits them very well (1 mark).

**Revise:** [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]].

</details>

### (b) A stress that can't be
<!-- q: open id="e12dc3aa" marks="5" -->

A student uses a linear elastic model for mild steel, with $E = 200{,}000$ MPa. At one place the strain is 0.0016. The steel starts to yield at 250 MPa. What stress does the model give? Why must it not be reported, and what kind of model is needed? (5 marks)

<details><summary>Solution</summary>

**What we know:** $E = 200{,}000$ MPa, $\varepsilon = 0.0016$, yield at 250 MPa. **What we want:** $\sigma = ?$

$$\begin{aligned}
\sigma &= E\varepsilon &&\text{put the values in} \\
\sigma &= 200{,}000 \times 0.0016 &&\text{multiply} \\
\sigma &= \mathbf{320 \text{ MPa}}
\end{aligned}$$

This earns (2 marks). It is above 250 MPa, and by then the real steel has yielded, so the straight-line rule is no longer true (2 marks). The part needs a **non-linear** material model that includes yielding (1 mark).

**Revise:** [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]].

</details>

### (c) Which tool?
<!-- q: open id="43effe4f" marks="6" -->

(i) Match each job with ANSYS, OpenFOAM or COMSOL, and give one reason: air round a car; heat, current and stress in one electric iron; the strength of a bridge joint. (ii) Say whether you need an explicit or an implicit solution for a car crash, and for a building that sways slowly for a minute. Give one reason for each. (6 marks)

<details><summary>Solution</summary>

**(i)** Each match with its reason earns 1, so (3 marks):

- Air round a car: **OpenFOAM**, which is made for flow.
- The electric iron: **COMSOL**, which joins several kinds of physics in one model.
- The bridge joint: **ANSYS**, which covers general stress analysis.

**(ii)** The crash needs an **explicit** solution (1 mark). The building needs an **implicit** one (1 mark). Explicit steps are cheap but must be tiny, which is fine only for a short event; implicit steps may be long (1 mark).

**Revise:** [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]].

</details>

## Question 5

### (a) A gate for the estate
<!-- q: open id="072c18f5" marks="6" -->

An estate says, "The gate may cost at most ₦400,000 and must open in 12 seconds or less. After that, give us the quietest one."

| Gate | Cost (₦) | Opens in (s) | Noise (dB) |
| :-- | --: | --: | --: |
| A | 350,000 | 14 | 48 |
| B | 380,000 | 11 | 62 |
| C | 390,000 | 12 | 57 |
| D | 450,000 | 9 | 50 |

Which gate do they buy? Show how each of the others went out. (6 marks)

<details><summary>Solution</summary>

- **A** is out, because 14 s is more than 12 s (1 mark).
- **D** is out, because ₦450,000 is more than ₦400,000 (1 mark).
- **B** keeps both limits (1 mark), and so does **C**, because exactly 12 s is allowed (1 mark).
- C makes 57 dB and B makes 62 dB (1 mark), so they buy **gate C** (1 mark).

A is the quietest of all, but it broke a rule, so its noise doesn't matter.

**Revise:** [[engineering-design-and-prototyping/22-multi-objective-design-optimisation|Multi-Objective Design Optimisation]].

</details>

### (b) Pulling both ways
<!-- q: sketch id="51ba8d0f" marks="5" -->

A steel plate can be made thin or thick. Draw one graph with the thickness along the bottom, one line for the mass and one for the sag. Then say what a trade-off is. (5 marks)

<details><summary>Solution</summary>

![A graph with thickness along the bottom. The line of the mass rises steadily, and the curve of the sag falls, steeply at first and then slowly](../../computer-graphics/images/ssg532-m2-trade.svg)

**What to check in your drawing:**

- The thickness is along the bottom (1 mark).
- The mass goes up in a straight line (1 mark).
- The sag comes down (1 mark), steeply at first and then slowly (1 mark).

A **trade-off** is giving up some of one goal to gain some of another (1 mark).

**Revise:** [[engineering-design-and-prototyping/22-multi-objective-design-optimisation|Multi-Objective Design Optimisation]].

</details>

### (c) What does "dominated" mean?
<!-- q: open id="78670a2b" marks="4" -->

When does design X dominate design Y? Pump X costs ₦80,000 and gives 60 litres a minute. Pump Y costs ₦80,000 and gives 45. Does X dominate Y? (4 marks)

<details><summary>Solution</summary>

- X is at least as good as Y on every goal (1 mark), and better on at least one (1 mark).
- Yes (1 mark). They cost the same, and X gives more water (1 mark).

**Revise:** [[engineering-design-and-prototyping/22-multi-objective-design-optimisation|Multi-Objective Design Optimisation]].

</details>

## Question 6

### (a) Draw the screen
<!-- q: sketch id="3ce45123" marks="6" -->

Draw the screen of a 3D CAD package, and label its six main parts. (6 marks)

<details><summary>Solution</summary>

![A CAD screen. The ribbon is along the top, the browser on the left, the graphics window in the middle, the view cube in the top right corner, the property panel on the right, and the status bar along the bottom](../../computer-graphics/images/ssg532-m2-screen.svg)

**What to check in your drawing:** each part, with its name, earns 1, so (6 marks).

- The ribbon, a strip of tools
- The browser, also known as the model tree
- The graphics window, with the model in it
- The view cube
- The property panel
- The status bar

Yours may stand in other places, because each package has its own layout.

**Revise:** [[engineering-design-and-prototyping/21-cad-packages|CAD Packages]].

</details>

### (b) The right workspace
<!-- q: open id="0b7ddfa2" marks="5" -->

You have one model of a door hinge. Which workspace do you open for each job? (i) see where it will break; (ii) plan the path of the cutting tool; (iii) make flat views with sizes; (iv) make a picture that looks like a photo; (v) show how the parts come apart. (5 marks)

<details><summary>Solution</summary>

- **(i)** Simulation (1 mark).
- **(ii)** Manufacture (1 mark).
- **(iii)** Drawing (1 mark).
- **(iv)** Render (1 mark).
- **(v)** Animation (1 mark).

**Revise:** [[engineering-design-and-prototyping/21-cad-packages|CAD Packages]].

</details>

### (c) Letters for a big plan
<!-- q: open id="d1efbecd" marks="4" -->

Notes must be 2.5 mm high on paper. The viewport is at 1:40. How high must the letters be in the full-size model? (4 marks)

<details><summary>Solution</summary>

**What we know:** 2.5 mm on paper, scale number 40. **What we want:** real length $= ?$

$$\begin{aligned}
\text{length on paper} &= \dfrac{\text{real length}}{\text{scale number}} &&\text{multiply both sides by the scale number} \\
\text{real length} &= \text{length on paper} \times \text{scale number} &&\text{put the values in} \\
\text{real length} &= 2.5 \times 40 &&\text{multiply} \\
\text{real length} &= \mathbf{100 \text{ mm}}
\end{aligned}$$

The formula earns (1 mark), turning it round (1 mark), and the answer (2 marks).

**Revise:** [[engineering-design-and-prototyping/21-cad-packages|CAD Packages]].

</details>

## About this mock exam

We hold no past paper for SSG 532, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three SSG 532 mocks together touch every topic on the course page. The designs and their numbers are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ccmas532_mocks.py`.
