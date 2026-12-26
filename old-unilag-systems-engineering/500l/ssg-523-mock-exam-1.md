---
id: 79218458-f667-4b26-a36a-3cb2a42e32e4
kind: exam
minutes: 120
choose: 4
---

# SSG 523 Mock Exam 1

This paper covers solid modelling, a stepped rod by finite elements, heat through a wall, flow in pipes, the ink-jet model, and how far to trust a result. Sit it closed book, on paper, in one go. You need a calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) From a blank screen to a bracket
<!-- q: open id="0f6f5f82" marks="6" -->

A flat steel bracket has one round hole. Describe the four steps of building it in a parametric, feature-based CAD program. Then say what happens to the model when you change its thickness later. (6 marks)

<details><summary>Solution</summary>

1. **Sketch** (1 mark): draw the outline of the bracket as a flat shape on a plane.
2. **Constrain** (1 mark): add the dimensions and rules, such as 80 mm wide, and two sides parallel.
3. **Feature** (1 mark): extrude the sketch to its thickness, and then cut the hole.
4. **History tree** (1 mark): the program keeps the features in the order you made them.

When you change the thickness in the tree, every later feature is worked out again (1 mark). So the hole still goes right through, and the drawing changes too (1 mark).

**Revise:** [[engineering-design-and-prototyping/20-cad-and-simulation|CAD and Simulation]].

</details>

### (b) A hole that should stay in the middle
<!-- q: open id="f1976a78" marks="4" -->

A plate is 100 mm wide. Its hole must be in the middle, and the designer placed it "50 mm from the left edge". The plate is then widened to 140 mm. How far is the hole from the new middle, and how should it have been placed? (4 marks)

<details><summary>Solution</summary>

**What we know:** new width $= 140$ mm, hole at 50 mm. **What we want:** new middle $= ?$, distance off $= ?$

$$\begin{aligned}
\text{middle} &= \frac{\text{width}}{2} &&\text{put the value in} \\
\text{middle} &= \frac{140}{2} &&\text{divide} \\
\text{middle} &= 70 \text{ mm}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\text{distance off} &= \text{middle} - \text{hole} &&\text{put the values in} \\
\text{distance off} &= 70 - 50 &&\text{subtract} \\
\text{distance off} &= \mathbf{20 \text{ mm}}
\end{aligned}$$

This earns (1 mark). The hole should have been constrained to the **centre** of the plate (1 mark). Building a model so that it changes the way you mean is called **design intent** (1 mark).

![Two plates. In the first, 100 millimetres wide, the hole is in the middle. In the second, 140 wide, the hole is still 50 from the left edge, which is 20 millimetres away from the middle](../../finite-element-method/images/ssg523-m1-plate.svg)

**Revise:** [[engineering-design-and-prototyping/20-cad-and-simulation|CAD and Simulation]].

</details>

### (c) One model, many uses
<!-- q: open id="1e805185" marks="5" -->

Name five things that a factory can get out of one finished CAD model. (5 marks)

<details><summary>Solution</summary>

One mark for each (5 marks):

1. engineering drawings;
2. STL files for 3D printing;
3. toolpaths for a CNC machine;
4. the mass, the centre of gravity and the bill of materials;
5. pictures for customers and design reviews.

**Revise:** [[engineering-design-and-prototyping/20-cad-and-simulation|CAD and Simulation]].

</details>

## Question 2

An aluminium rod ($E = 70{,}000$ MPa) is fixed at its left end. Its first 300 mm has an area of 300 mm², and its second 300 mm has an area of 150 mm². A force of 10,500 N pulls the right end. Use one element for each part. Node 0 is at the wall, node 1 is where the parts meet, and node 2 is the right end.

### (a) The two stiffnesses and the system
<!-- q: open id="1d69446b" marks="5" -->

Find the stiffness of each element, and write the system of equations for $u_1$ and $u_2$ as a matrix. (5 marks)

<details><summary>Solution</summary>

**What we know:** $E = 70{,}000$ MPa, $A_1 = 300$ mm², $A_2 = 150$ mm², $L = 300$ mm. **What we want:** $k_1 = ?$, $k_2 = ?$

$$\begin{aligned}
k_1 &= \frac{EA_1}{L} &&\text{put the values in} \\
k_1 &= \frac{70{,}000 \times 300}{300} &&\text{multiply on top} \\
k_1 &= \frac{21{,}000{,}000}{300} &&\text{divide} \\
k_1 &= \mathbf{70{,}000 \text{ N/mm}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
k_2 &= \frac{EA_2}{L} &&\text{put the values in} \\
k_2 &= \frac{70{,}000 \times 150}{300} &&\text{multiply on top} \\
k_2 &= \frac{10{,}500{,}000}{300} &&\text{divide} \\
k_2 &= \mathbf{35{,}000 \text{ N/mm}}
\end{aligned}$$

This earns (1 mark). Node 1 belongs to both elements, so it gets $70{,}000 + 35{,}000 = 105{,}000$ (1 mark):

$$\begin{bmatrix} 105{,}000 & -35{,}000 \\ -35{,}000 & 35{,}000 \end{bmatrix} \begin{bmatrix} u_1 \\ u_2 \end{bmatrix} = \begin{bmatrix} 0 \\ 10{,}500 \end{bmatrix}$$

The matrix and the loads earn (2 marks).

**Revise:** [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]].

</details>

### (b) How far does each node move?
<!-- q: open id="2e016450" marks="6" -->

The system for the rod is $105{,}000u_1 - 35{,}000u_2 = 0$ and $-35{,}000u_1 + 35{,}000u_2 = 10{,}500$, in N and mm. Solve it. (6 marks)

<details><summary>Solution</summary>

**What we want:** $u_1 = ?$, $u_2 = ?$ Call the first equation A and the second B, and add them:

$$\begin{aligned}
\text{left A} + \text{left B} &= \text{right A} + \text{right B} &&\text{put the rows in} \\
(105{,}000u_1 - 35{,}000u_2) + (-35{,}000u_1 + 35{,}000u_2) &= 0 + 10{,}500 &&\text{cancel the } u_2 \text{ terms} \\
105{,}000u_1 - 35{,}000u_1 &= 0 + 10{,}500 &&\text{subtract on the left} \\
70{,}000u_1 &= 0 + 10{,}500 &&\text{add on the right} \\
70{,}000u_1 &= 10{,}500 &&\text{divide both sides by 70,000} \\
u_1 &= \mathbf{0.15 \text{ mm}}
\end{aligned}$$

This earns (3 marks). Put it into equation B:

$$\begin{aligned}
-35{,}000u_1 + 35{,}000u_2 &= 10{,}500 &&\text{put } u_1 = 0.15 \text{ in} \\
-35{,}000(0.15) + 35{,}000u_2 &= 10{,}500 &&\text{multiply} \\
-5250 + 35{,}000u_2 &= 10{,}500 &&\text{add 5250 to both sides} \\
35{,}000u_2 &= 15{,}750 &&\text{divide both sides by 35,000} \\
u_2 &= \mathbf{0.45 \text{ mm}}
\end{aligned}$$

This earns (3 marks).

![The stepped rod. The thick part is 300 millimetres long and its end moves 0.15 millimetres. The thin part is as long, and its end moves 0.45. A force of 10,500 newtons pulls it](../../finite-element-method/images/ssg523-m1-rod.svg)

**Revise:** [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]].

</details>

### (c) The stresses, and a check
<!-- q: open id="9c77b436" marks="4" -->

A rod carries the same 10,500 N through a part of 300 mm² and then a part of 150 mm². Find the stress in each part. The program's movements, 0.15 mm and 0.45 mm, are for parts 300 mm long with $E = 70{,}000$ MPa. Do they give the same stress in the first part? (4 marks)

<details><summary>Solution</summary>

**What we want:** $\sigma_1 = ?$, $\sigma_2 = ?$

$$\begin{aligned}
\sigma_1 &= \frac{F}{A_1} &&\text{put the values in} \\
\sigma_1 &= \frac{10{,}500}{300} &&\text{divide} \\
\sigma_1 &= \mathbf{35 \text{ MPa}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\sigma_2 &= \frac{F}{A_2} &&\text{put the values in} \\
\sigma_2 &= \frac{10{,}500}{150} &&\text{divide} \\
\sigma_2 &= \mathbf{70 \text{ MPa}}
\end{aligned}$$

This earns (1 mark). From the movements, the first part stretches by 0.15 mm:

$$\begin{aligned}
\sigma_1 &= E \times \frac{u_1}{L} &&\text{put the values in} \\
\sigma_1 &= 70{,}000 \times \frac{0.15}{300} &&\text{divide} \\
\sigma_1 &= 70{,}000 \times 0.0005 &&\text{multiply} \\
\sigma_1 &= 35 \text{ MPa}
\end{aligned}$$

They agree (2 marks).

**Revise:** [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]].

</details>

## Question 3

### (a) The wall of a fish-smoking oven
<!-- q: open id="4d712356" marks="8" -->

The wall of an oven for smoking fish has two layers. The brick layer, on the hot side, has a conductance of 15 W/K. The clay layer has a conductance of 5 W/K. The inside face is at 120 °C and the outside face at 40 °C. Find the temperature between the layers, the heat that is lost, and check it. (8 marks)

<details><summary>Solution</summary>

**What we know:** $k_1 = 15$ W/K, $k_2 = 5$ W/K, $T_1 = 120$ °C, $T_3 = 40$ °C. **What we want:** $T_2 = ?$, $Q = ?$

The row of the middle node:

$$\begin{aligned}
-k_1T_1 + (k_1 + k_2)T_2 - k_2T_3 &= 0 &&\text{put the values in} \\
-15(120) + (15 + 5)T_2 - 5(40) &= 0 &&\text{add in the bracket} \\
-15(120) + 20T_2 - 5(40) &= 0 &&\text{multiply the first pair} \\
-1800 + 20T_2 - 5(40) &= 0 &&\text{multiply the last pair} \\
-1800 + 20T_2 - 200 &= 0 &&\text{put the two plain numbers together} \\
20T_2 - 2000 &= 0 &&\text{add 2000 to both sides} \\
20T_2 &= 2000 &&\text{divide both sides by 20} \\
T_2 &= \mathbf{100 \text{ °C}}
\end{aligned}$$

The row earns (2 marks), and the answer (2 marks).

$$\begin{aligned}
Q &= k_1(T_1 - T_2) &&\text{put the values in} \\
Q &= 15(120 - 100) &&\text{subtract in the bracket} \\
Q &= 15(20) &&\text{multiply} \\
Q &= \mathbf{300 \text{ W}}
\end{aligned}$$

This earns (2 marks). The clay must pass the same heat:

$$\begin{aligned}
Q &= k_2(T_2 - T_3) &&\text{put the values in} \\
Q &= 5(100 - 40) &&\text{subtract in the bracket} \\
Q &= 5(60) &&\text{multiply} \\
Q &= 300 \text{ W}
\end{aligned}$$

It does (2 marks).

**Revise:** [[finite-element-method/08-fea-of-heat-transfer|Finite Element Analysis of Heat Transfer]].

</details>

### (b) Draw the temperature
<!-- q: sketch id="c2315964" marks="4" -->

An oven wall has a brick layer from 120 °C to 100 °C, and then a clay layer from 100 °C to 40 °C. Sketch the temperature across the wall, and mark the three nodes. (4 marks)

<details><summary>Solution</summary>

![The temperature across the oven wall. It falls gently from 120 to 100 degrees through the brick, and then steeply to 40 through the clay](../../finite-element-method/images/ssg523-m1-oven.svg)

**What to check in your drawing:**

- The nodes are on the inside face, between the layers, and on the outside face (1 mark).
- The line is **straight** inside each layer (1 mark).
- It bends at the middle node, at 100 °C (1 mark).
- The clay has the bigger drop, because it has the smaller conductance (1 mark).

**Revise:** [[finite-element-method/08-fea-of-heat-transfer|Finite Element Analysis of Heat Transfer]].

</details>

### (c) A face held at 40 °C
<!-- q: open id="0133cb43" marks="3" -->

With springs, you cross out both the row and the column of a fixed node. Why can't you do that with a face held at 40 °C, and what do you do instead? (3 marks)

<details><summary>Solution</summary>

A fixed spring node has $u = 0$, so its column brings only zeros. Here the known value is 40, so its column brings real numbers (1 mark). Cross out the **row** (1 mark), but put 40 into the **column** and take the result to the right-hand side (1 mark).

**Revise:** [[finite-element-method/08-fea-of-heat-transfer|Finite Element Analysis of Heat Transfer]].

</details>

## Question 4

### (a) Palm oil and water
<!-- q: open id="741fbd60" marks="6" -->

Palm oil ($\rho = 900$ kg/m³, $\mu = 0.045$ Pa·s) and water ($\rho = 1000$ kg/m³, $\mu = 0.001$ Pa·s) each flow at 1 m/s through a pipe 0.04 m wide. Find both Reynolds numbers, and say which flow is smooth. (6 marks)

<details><summary>Solution</summary>

**What we know:** $V = 1$ m/s, $L = 0.04$ m, and each $\rho$ and $\mu$. **What we want:** $Re = ?$ for each one.

**Palm oil:**

$$\begin{aligned}
Re &= \frac{\rho V L}{\mu} &&\text{put the values in} \\
Re &= \frac{900 \times 1 \times 0.04}{0.045} &&\text{multiply 900 by 1} \\
Re &= \frac{900 \times 0.04}{0.045} &&\text{multiply on top} \\
Re &= \frac{36}{0.045} &&\text{divide} \\
Re &= \mathbf{800}
\end{aligned}$$

This earns (2 marks).

**Water:**

$$\begin{aligned}
Re &= \frac{\rho V L}{\mu} &&\text{put the values in} \\
Re &= \frac{1000 \times 1 \times 0.04}{0.001} &&\text{multiply 1000 by 1} \\
Re &= \frac{1000 \times 0.04}{0.001} &&\text{multiply on top} \\
Re &= \frac{40}{0.001} &&\text{divide} \\
Re &= \mathbf{40{,}000}
\end{aligned}$$

This earns (2 marks). A pipe flow changes over at about 2300. So the oil is **smooth** (laminar) and the water is **turbulent** (2 marks).

**Revise:** [[continuum-mechanics/17-viscous-fluids-and-navier-stokes|Viscous Fluids and Navier–Stokes]].

</details>

### (b) A pipe that is getting blocked
<!-- q: open id="9aceb0fa" marks="5" -->

A thin tube carries 32 mL of water each second in smooth flow. Dirt cuts its radius to half, and the pressure stays the same. What is the new flow? What does this say about a pipe that "still looks half open"? (5 marks)

<details><summary>Solution</summary>

**What we know:** old $Q = 32$ mL/s, new radius $= \frac{1}{2}$ of the old one. **What we want:** new $Q = ?$

In smooth flow, $Q$ grows with $R^4$ (1 mark).

$$\begin{aligned}
Q_\text{new} &= Q_\text{old} \times \left(\frac{R_\text{new}}{R_\text{old}}\right)^4 &&\text{put the values in} \\
Q_\text{new} &= 32 \times \left(\frac{1}{2}\right)^4 &&\text{work out the power} \\
Q_\text{new} &= 32 \times \frac{1}{16} &&\text{write it as one fraction} \\
Q_\text{new} &= \frac{32}{16} &&\text{divide} \\
Q_\text{new} &= \mathbf{2 \text{ mL/s}}
\end{aligned}$$

This earns (3 marks). It looks half open, but it carries only one sixteenth of the water (1 mark).

![Two bars. The tube with its full radius carries 32 millilitres a second, and the one with half the radius carries 2](../../finite-element-method/images/ssg523-m1-tube.svg)

**Revise:** [[continuum-mechanics/17-viscous-fluids-and-navier-stokes|Viscous Fluids and Navier–Stokes]].

</details>

### (c) The dusty fan
<!-- q: open id="a15b76c7" marks="4" -->

A fan turns all day, and its blades are still covered with dust. Explain why, and name the thin region of air near the blade. Why must the elements be small there? (4 marks)

<details><summary>Solution</summary>

The air that touches a surface moves with it. This is the **no-slip condition** (1 mark). So the air at the blade doesn't blow over the dust at all (1 mark). The thin region where the speed climbs to that of the free air is the **boundary layer** (1 mark). The speed changes a lot over a very small distance there, so only small elements can follow it (1 mark).

**Revise:** [[continuum-mechanics/17-viscous-fluids-and-navier-stokes|Viscous Fluids and Navier–Stokes]].

</details>

## Question 5

### (a) Build the ink-jet model
<!-- q: open id="1d75f74b" marks="8" -->

You must model a jet of ink that breaks into drops, in a finite element program such as COMSOL. List the main steps, from choosing the kind of model to comparing with an experiment. (8 marks)

<details><summary>Solution</summary>

One mark for each step (8 marks):

1. **Component:** choose 2D axisymmetric, because the nozzle and the jet are round.
2. **Geometry:** draw the ink chamber, the nozzle, and a long region for the jet.
3. **Physics:** couple laminar flow with the level set method.
4. **Materials:** give the density and viscosity of ink and air, and the surface tension.
5. **Boundary conditions:** a pressure that rises and falls at the inlet, a fixed pressure outside, and the walls.
6. **Mesh:** use small elements where the surface of the ink moves.
7. **Study:** solve over time, with small time steps, until the drops come regularly.
8. **Results:** read the breakup length and the shape of the jet, and compare them with the experiment.

**Revise:** [[computer-graphics/38-comsol-ink-jet-breakup|COMSOL: Modelling Ink Jet Breakup]].

</details>

### (b) Why does a jet break at all?
<!-- q: open id="29bc0ad1" marks="4" -->

Name the instability that breaks a thin jet of liquid into drops, and say what drives it. How does a printer make every drop come off at the same place? (4 marks)

<details><summary>Solution</summary>

It is the **Rayleigh–Plateau instability** (1 mark). **Surface tension** drives it: long disturbances on a thin cylinder of liquid grow until it pinches off (1 mark). The printer shakes the ink at a steady frequency with a piezoelectric membrane (1 mark). That disturbance grows along the jet, so the breaks come at a regular spacing (1 mark).

**Revise:** [[computer-graphics/38-comsol-ink-jet-breakup|COMSOL: Modelling Ink Jet Breakup]].

</details>

### (c) Two dimensions for a round jet
<!-- q: open id="13db1153" marks="3" -->

Why is a 2D axisymmetric model enough for a jet that is really three-dimensional? When would it stop being enough? (3 marks)

<details><summary>Solution</summary>

The jet is the same all the way round its axis, so one half-plane, spun round the axis, describes all of it (1 mark). It needs far fewer elements than a 3D model (1 mark). It stops being enough when the jet bends to one side, such as when an electric field pulls the drops (1 mark).

**Revise:** [[computer-graphics/38-comsol-ink-jet-breakup|COMSOL: Modelling Ink Jet Breakup]].

</details>

## Question 6

An engineer solves one part with four meshes, each finer than the one before.

| Mesh | Elements | Largest stress at the round hole (MPa) | Largest stress at the sharp inside corner (MPa) |
| --- | --- | --- | --- |
| 1 | 500 | 80 | 150 |
| 2 | 2000 | 100 | 210 |
| 3 | 8000 | 104 | 300 |
| 4 | 32,000 | 105 | 430 |

### (a) Has the hole settled?
<!-- q: open id="ebbaaec9" marks="6" -->

Find the percentage change of the stress at the hole from mesh 1 to 2, and from mesh 3 to 4. Has it converged? Use a limit of 2%. (6 marks)

<details><summary>Solution</summary>

**What we want:** change from 1 to 2 $= ?$, change from 3 to 4 $= ?$

$$\begin{aligned}
\text{Change} &= \frac{\text{new} - \text{old}}{\text{old}} \times 100\% &&\text{put the values in} \\
\text{Change} &= \frac{100 - 80}{80} \times 100\% &&\text{subtract on top} \\
\text{Change} &= \frac{20}{80} \times 100\% &&\text{divide} \\
\text{Change} &= 0.25 \times 100\% &&\text{multiply} \\
\text{Change} &= \mathbf{25\%}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\text{Change} &= \frac{\text{new} - \text{old}}{\text{old}} \times 100\% &&\text{put the values in} \\
\text{Change} &= \frac{105 - 104}{104} \times 100\% &&\text{subtract on top} \\
\text{Change} &= \frac{1}{104} \times 100\% &&\text{divide} \\
\text{Change} &= 0.0096 \times 100\% &&\text{multiply} \\
\text{Change} &= \mathbf{0.96\%}
\end{aligned}$$

This earns (2 marks). It is below 2%, so the stress at the hole **has converged**, at about 105 MPa (2 marks).

![Two curves of the largest stress against the mesh number. At the round hole it settles near 105 megapascals. At the sharp corner it climbs from 150 to 430 and never settles](../../finite-element-method/images/ssg523-m1-mesh.svg)

**Revise:** [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]].

</details>

### (b) The corner that never settles
<!-- q: open id="330e0dda" marks="4" -->

At the sharp inside corner, the stress in the table goes 150, 210, 300, 430 MPa. A colleague wants to report 430 MPa. What do you say, and what should be done? (4 marks)

<details><summary>Solution</summary>

At a perfectly sharp inside corner, the exact stress is infinite. This is a **stress singularity** (1 mark). So a finer mesh only gives a bigger number, and 430 MPa means nothing (1 mark). Model the **real rounded corner** (1 mark), or read the stress **a little way from the corner** (1 mark).

**Revise:** [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]].

</details>

### (c) Two different questions
<!-- q: open id="87215429" marks="5" -->

What question does verification ask, and what question does validation ask? Give one check for each. Can a model pass one and fail the other? (5 marks)

<details><summary>Solution</summary>

- **Verification:** am I solving the equations right? (1 mark) For example, make the mesh finer and see whether the answer changes (1 mark).
- **Validation:** am I solving the right equations? (1 mark) For example, compare with a test on the real part (1 mark).

Yes. A model can be solved perfectly with the wrong supports, so it passes verification and fails validation (1 mark).

**Revise:** [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]].

</details>

## About this mock exam

We hold no past paper for SSG 523, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three SSG 523 mocks together touch every topic on the course page. The parts and their numbers are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ssg523_mocks.py`.
