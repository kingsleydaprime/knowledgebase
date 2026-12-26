---
id: f234aca0-97e5-4b32-9b95-e2ffcb82381b
kind: exam
minutes: 120
choose: 4
---

# SSG 523 Mock Exam 3

This paper covers modelling features, a rod with two loads, a hot plate that is warming up, a small model of a car, charging a drop of ink, and elements that lock. Sit it closed book, on paper, in one go. You need a calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Name the operation
<!-- q: open id="638a75f7" marks="6" -->

Name the CAD operation that makes each of these: (i) a bottle, from half of its outline and an axis; (ii) a flat bar, from a rectangle; (iii) a soft rounded edge on a table; (iv) an open lunch box, from a solid block; (v) twenty equal holes in a row, from one hole; (vi) a slot through a plate. (6 marks)

<details><summary>Solution</summary>

One mark for each (6 marks): **(i)** revolve; **(ii)** extrude; **(iii)** fillet; **(iv)** shell; **(v)** pattern; **(vi)** cut.

**Revise:** [[engineering-design-and-prototyping/20-cad-and-simulation|CAD and Simulation]].

</details>

### (b) Draw the road from model to answer
<!-- q: sketch id="6c217a17" marks="5" -->

Draw a flowchart of a finite element analysis, from the CAD geometry to the checked result. Show where you go back to if the peak stress keeps changing. (5 marks)

<details><summary>Solution</summary>

![A flowchart. Geometry, then material, then mesh, then supports and loads, then solve, then check. If the stress still changes, an arrow goes back from check to mesh](../../finite-element-method/images/ssg523-m3-flow.svg)

**What to check in your drawing:**

- Geometry and material come before the mesh (1 mark).
- The supports and loads come before solving (1 mark).
- Solving comes after them, and leads to a check (1 mark).
- There is an arrow **back to the mesh**, to make it finer (1 mark).
- The way out is for a stress that has settled (1 mark).

**Revise:** [[engineering-design-and-prototyping/20-cad-and-simulation|CAD and Simulation]].

</details>

### (c) The pedal that broke
<!-- q: open id="d5e6a1f3" marks="4" -->

A simulation says that a bicycle pedal is safe, but it breaks in the first week. Give three possible reasons that lie in the model, and say what should have been done before selling it. (4 marks)

<details><summary>Solution</summary>

Any three, one mark for each (3 marks): the pedal was held in a way that isn't real; the load was too small, because riders stand and jump; the mesh was too coarse at the place that broke; repeated loading was never analysed; the material was weaker than the model said. It should have been **tested for real** (1 mark).

**Revise:** [[engineering-design-and-prototyping/20-cad-and-simulation|CAD and Simulation]].

</details>

## Question 2

A steel rod is fixed at its left end. Element 1 has a stiffness of 100,000 N/mm, and element 2, which follows it, has 40,000 N/mm. A force of 6000 N pulls node 1, where they meet, and a force of 4000 N pulls node 2, the free end. Both pull to the right.

### (a) Two loads, two movements
<!-- q: open id="fdbfcc05" marks="9" -->

Assemble the system for $u_1$ and $u_2$, and solve it. (9 marks)

<details><summary>Solution</summary>

**What we know:** $k_1 = 100{,}000$ N/mm, $k_2 = 40{,}000$ N/mm, $F_1 = 6000$ N, $F_2 = 4000$ N, $u_0 = 0$ mm. **What we want:** $u_1 = ?$, $u_2 = ?$

Node 1 gets both stiffnesses, $100{,}000 + 40{,}000 = 140{,}000$ (1 mark):

$$\begin{bmatrix} 140{,}000 & -40{,}000 \\ -40{,}000 & 40{,}000 \end{bmatrix} \begin{bmatrix} u_1 \\ u_2 \end{bmatrix} = \begin{bmatrix} 6000 \\ 4000 \end{bmatrix}$$

This earns (2 marks). Add the two rows, A and B:

$$\begin{aligned}
\text{left A} + \text{left B} &= \text{right A} + \text{right B} &&\text{put the rows in} \\
(140{,}000u_1 - 40{,}000u_2) + (-40{,}000u_1 + 40{,}000u_2) &= 6000 + 4000 &&\text{cancel the } u_2 \text{ terms} \\
140{,}000u_1 - 40{,}000u_1 &= 6000 + 4000 &&\text{subtract on the left} \\
100{,}000u_1 &= 6000 + 4000 &&\text{add on the right} \\
100{,}000u_1 &= 10{,}000 &&\text{divide both sides by 100,000} \\
u_1 &= \mathbf{0.1 \text{ mm}}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
-40{,}000u_1 + 40{,}000u_2 &= 4000 &&\text{put } u_1 = 0.1 \text{ in} \\
-40{,}000(0.1) + 40{,}000u_2 &= 4000 &&\text{multiply} \\
-4000 + 40{,}000u_2 &= 4000 &&\text{add 4000 to both sides} \\
40{,}000u_2 &= 8000 &&\text{divide both sides by 40,000} \\
u_2 &= \mathbf{0.2 \text{ mm}}
\end{aligned}$$

This earns (3 marks).

![The rod with two loads. 6000 newtons pull node 1, which moves 0.1 millimetres, and 4000 newtons pull node 2, which moves 0.2. The wall pulls back with 10,000 newtons](../../finite-element-method/images/ssg523-m3-loads.svg)

**Revise:** [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]].

</details>

### (b) What the wall feels
<!-- q: open id="cd38792e" marks="3" -->

Element 1, of 100,000 N/mm, joins the wall to a node that moves 0.1 mm away from it. The loads on the rod are 6000 N and 4000 N. Find the reaction at the wall, and use it to check the solution. (3 marks)

<details><summary>Solution</summary>

**What we want:** $R = ?$

$$\begin{aligned}
R &= -k_1u_1 &&\text{put the values in} \\
R &= -100{,}000 \times 0.1 &&\text{multiply} \\
R &= \mathbf{-10{,}000 \text{ N}}
\end{aligned}$$

This earns (2 marks). The loads add up to 10,000 N, so loads and reaction add up to zero (1 mark).

**Revise:** [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]].

</details>

### (c) Twice as many elements
<!-- q: open id="0a7e9c17" marks="3" -->

A rod that hangs under its own weight is solved with 4 simple elements. The error is 12.5% in the largest stress and 1.6% in the movement. About what will the errors be with 8 elements? Which one tells you more about whether the mesh is fine enough? (3 marks)

<details><summary>Solution</summary>

Twice the elements halves the stress error, so it is about **6.25%** (1 mark). It divides the error in the movement by 4, so that is about **0.4%** (1 mark). Watch the **stress**, because it settles more slowly (1 mark).

**Revise:** [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]].

</details>

## Question 3

### (a) A hot plate warms up
<!-- q: open id="58143808" marks="8" -->

An electric hot plate gets 600 W. Its heat capacity is 3000 J/K, and it loses heat to a kitchen at 30 °C with a conductance of 4 W/K. It is at 50 °C now. Use $T_\text{new} = T + \dfrac{\Delta t}{C}[Q - k(T - T_\text{air})]$ to take two steps of 30 s. (8 marks)

<details><summary>Solution</summary>

**What we know:** $Q = 600$ W, $C = 3000$ J/K, $k = 4$ W/K, $T_\text{air} = 30$ °C, $\Delta t = 30$ s, $T = 50$ °C. **What we want:** $T = ?$ after 30 s and after 60 s.

**Step 1:**

$$\begin{aligned}
T_\text{new} &= T + \frac{\Delta t}{C}[Q - k(T - T_\text{air})] &&\text{put the values in} \\
T_\text{new} &= 50 + \frac{30}{3000}[600 - 4(50 - 30)] &&\text{divide 30 by 3000} \\
T_\text{new} &= 50 + 0.01[600 - 4(50 - 30)] &&\text{subtract in the round bracket} \\
T_\text{new} &= 50 + 0.01[600 - 4(20)] &&\text{multiply 4 by 20} \\
T_\text{new} &= 50 + 0.01[600 - 80] &&\text{subtract} \\
T_\text{new} &= 50 + 0.01[520] &&\text{multiply} \\
T_\text{new} &= 50 + 5.2 &&\text{add} \\
T_\text{new} &= \mathbf{55.2 \text{ °C}}
\end{aligned}$$

This earns (4 marks).

**Step 2**, from 55.2 °C:

$$\begin{aligned}
T_\text{new} &= T + \frac{\Delta t}{C}[Q - k(T - T_\text{air})] &&\text{put the values in} \\
T_\text{new} &= 55.2 + 0.01[600 - 4(55.2 - 30)] &&\text{subtract in the round bracket} \\
T_\text{new} &= 55.2 + 0.01[600 - 4(25.2)] &&\text{multiply 4 by 25.2} \\
T_\text{new} &= 55.2 + 0.01[600 - 100.8] &&\text{subtract} \\
T_\text{new} &= 55.2 + 0.01[499.2] &&\text{multiply} \\
T_\text{new} &= 55.2 + 4.992 &&\text{add} \\
T_\text{new} &= \mathbf{60.2 \text{ °C}}
\end{aligned}$$

This earns (4 marks).

![The temperature of the hot plate against time. It starts at 50 degrees, passes 55.2 at 30 seconds and 60.2 at 60 seconds, and bends towards 180](../../finite-element-method/images/ssg523-m3-plate.svg)

**Revise:** [[finite-element-method/08-fea-of-heat-transfer|Finite Element Analysis of Heat Transfer]].

</details>

### (b) Where does it stop?
<!-- q: open id="68513030" marks="3" -->

A hot plate gets 600 W and loses heat to a room at 30 °C with a conductance of 4 W/K. Find the temperature at which it stops rising. (3 marks)

<details><summary>Solution</summary>

**What we know:** $Q = 600$ W, $k = 4$ W/K, $T_\text{air} = 30$ °C. **What we want:** $T = ?$

It stops when the heat out equals the heat in (1 mark):

$$\begin{aligned}
k(T - T_\text{air}) &= Q &&\text{put the values in} \\
4(T - 30) &= 600 &&\text{divide both sides by 4} \\
T - 30 &= 150 &&\text{add 30 to both sides} \\
T &= \mathbf{180 \text{ °C}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[finite-element-method/08-fea-of-heat-transfer|Finite Element Analysis of Heat Transfer]].

</details>

### (c) The step that was too long
<!-- q: open id="94f60086" marks="4" -->

A body has $C = 3000$ J/K and loses heat with $k = 4$ W/K. A student chooses a time step of 2000 s to finish early, and the temperature swings up and down more and more wildly. Find the limit for the time step, and say what the student should do. (4 marks)

<details><summary>Solution</summary>

**What we know:** $C = 3000$ J/K, $k = 4$ W/K. **What we want:** the limit $\Delta t = ?$

$$\begin{aligned}
\Delta t &= \frac{2C}{k} &&\text{put the values in} \\
\Delta t &= \frac{2 \times 3000}{4} &&\text{multiply on top} \\
\Delta t &= \frac{6000}{4} &&\text{divide} \\
\Delta t &= \mathbf{1500 \text{ s}}
\end{aligned}$$

This earns (2 marks). 2000 s is over the limit, so each step jumps past the answer and lands further away on the other side (1 mark). Take steps far below 1500 s (1 mark).

**Revise:** [[finite-element-method/08-fea-of-heat-transfer|Finite Element Analysis of Heat Transfer]].

</details>

## Question 4

### (a) A small car in a wind tunnel
<!-- q: open id="e3236358" marks="6" -->

A car travels at 25 m/s. A model of it, 20 times smaller, is tested in the same kind of air. What speed gives the model the same Reynolds number? The speed of sound is 340 m/s. Find the Mach number of the model, and say why the test is a problem. (6 marks)

<details><summary>Solution</summary>

**What we know:** $V_\text{car} = 25$ m/s, $\dfrac{L_\text{car}}{L_\text{model}} = 20$, $c = 340$ m/s. **What we want:** $V_\text{model} = ?$, $M = ?$

The Reynolds numbers must be equal, and $\rho$ and $\mu$ are the same for both:

$$\begin{aligned}
\frac{\rho V_\text{model} L_\text{model}}{\mu} &= \frac{\rho V_\text{car} L_\text{car}}{\mu} &&\text{cancel what is the same on both sides} \\
V_\text{model} L_\text{model} &= V_\text{car} L_\text{car} &&\text{divide both sides by the model's length} \\
V_\text{model} &= V_\text{car} \times \frac{L_\text{car}}{L_\text{model}} &&\text{put the values in} \\
V_\text{model} &= 25 \times 20 &&\text{multiply} \\
V_\text{model} &= \mathbf{500 \text{ m/s}}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
M &= \frac{V}{c} &&\text{put the values in} \\
M &= \frac{500}{340} &&\text{divide} \\
M &= \mathbf{1.47}
\end{aligned}$$

This earns (2 marks). The model would be faster than sound, with shock waves that the real car never has. So it isn't the same flow at all (1 mark).

**Revise:** [[continuum-mechanics/17-viscous-fluids-and-navier-stokes|Viscous Fluids and Navier–Stokes]].

</details>

### (b) Stirring backwards
<!-- q: open id="ad4d782b" marks="5" -->

What is Stokes flow? A drop of dye is stirred slowly into thick syrup, and then stirred back by the same amount. What happens, and why? Why would it fail in water? (5 marks)

<details><summary>Solution</summary>

Stokes flow is flow with a Reynolds number far **below 1**, where viscosity rules (1 mark). The dye comes back **together** in one drop (1 mark). The convective term is too small to matter (1 mark), so the equation is linear, and reversing the push reverses every path (1 mark). Water has a much higher Reynolds number, so the convective term matters and the flow can't be undone (1 mark).

**Revise:** [[continuum-mechanics/17-viscous-fluids-and-navier-stokes|Viscous Fluids and Navier–Stokes]].

</details>

### (c) The other method for fluids
<!-- q: open id="32280af0" marks="4" -->

Finite elements rule in solids. Which method rules in fluid programs, and what is its big advantage? Name two things that make a fluid result less certain than a result for a solid. (4 marks)

<details><summary>Solution</summary>

The **finite volume method** (1 mark). It balances what goes in and out of every cell, so nothing is lost or created by the method itself (1 mark). Any two of these (2 marks): the model of the turbulence; the mesh near the walls; where the outer boundaries are placed.

**Revise:** [[continuum-mechanics/17-viscous-fluids-and-navier-stokes|Viscous Fluids and Navier–Stokes]].

</details>

## Question 5

### (a) Charging one drop
<!-- q: open id="8a7faffa" marks="6" -->

A flow model has already given the shape of a drop of ink just before it breaks off. Describe how you would find the electric charge on that drop with the same software. (6 marks)

<details><summary>Solution</summary>

One mark for each step (6 marks):

1. Take a **snapshot** of the drop from the flow model.
2. Add the **Electric Currents** physics.
3. Let the ink conduct, and give the air a tiny conductivity that isn't zero, so that the problem can be solved.
4. Put the drop at **0 V**, and the electrode near it at a fixed voltage, such as 150 V.
5. Solve a **stationary** study.
6. Add up the electric displacement over the **surface** of the drop. That total is its charge.

**Revise:** [[computer-graphics/38-comsol-ink-jet-breakup|COMSOL: Modelling Ink Jet Breakup]].

</details>

### (b) Two sets of equations
<!-- q: open id="296d0bf3" marks="5" -->

An ink-jet model solves the Navier–Stokes equations and the level set equation together. What does each one find? Why does each one need the other? (5 marks)

<details><summary>Solution</summary>

The **Navier–Stokes** equations find the velocity and the pressure (1 mark). The **level set** equation finds where the ink is and where the air is (1 mark). The level set needs the velocity, because the flow carries the surface along (1 mark). The Navier–Stokes equations need the level set for the density and viscosity at each point (1 mark), and for the surface tension, which acts only at the surface (1 mark).

**Revise:** [[computer-graphics/38-comsol-ink-jet-breakup|COMSOL: Modelling Ink Jet Breakup]].

</details>

### (c) What the model can't tell
<!-- q: open id="bffa8305" marks="4" -->

Give two limits of the ink-jet model. Then say why the thickness of the level set surface must match the size of the elements. (4 marks)

<details><summary>Solution</summary>

Any two (2 marks): the shaking membrane isn't modelled, so the model must be calibrated; the roughness of the walls is hidden inside one slip coefficient; the run takes very long.

If the surface is **thinner** than the elements, the mesh can't show it (1 mark). If it is much **thicker**, the surface is smeared, and the drops break off at the wrong time (1 mark).

**Revise:** [[computer-graphics/38-comsol-ink-jet-breakup|COMSOL: Modelling Ink Jet Breakup]].

</details>

## Question 6

### (a) Three kinds of locking
<!-- q: open id="9d7a399f" marks="6" -->

What does it mean when an element locks? Name three kinds of locking, and say where each one appears. (6 marks)

<details><summary>Solution</summary>

A locked element is **far too stiff**, so the part hardly moves in the model (1 mark).

1. **Volumetric locking** (1 mark), in materials that keep their volume, such as rubber (1 mark).
2. **Shear locking** (1 mark), in thin elements that bend (1 mark).
3. **Membrane locking**, in curved shells (1 mark).

**Revise:** [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]].

</details>

### (b) Check it by hand
<!-- q: open id="f5fae6f6" marks="6" -->

A cantilever is 1000 mm long, with $E = 200{,}000$ MPa and $I = 45{,}000$ mm⁴. A force of 270 N bends its free end. A program with linear tetrahedra says that the end moves 1.1 mm. Use $\delta = \dfrac{PL^3}{3EI}$ to check it. What is the likely cause? (6 marks)

<details><summary>Solution</summary>

**What we know:** $P = 270$ N, $L = 1000$ mm, $E = 200{,}000$ MPa, $I = 45{,}000$ mm⁴. So $L^3 = 10^9$ mm³. **What we want:** $\delta = ?$

$$\begin{aligned}
\delta &= \frac{PL^3}{3EI} &&\text{put the values in} \\
\delta &= \frac{270 \times 10^9}{3 \times 200{,}000 \times 45{,}000} &&\text{multiply 3 by 200,000} \\
\delta &= \frac{270 \times 10^9}{600{,}000 \times 45{,}000} &&\text{multiply below} \\
\delta &= \frac{270 \times 10^9}{27 \times 10^9} &&\text{divide} \\
\delta &= \mathbf{10 \text{ mm}}
\end{aligned}$$

This earns (4 marks). The program's answer is about nine times too small, so the model is far too stiff (1 mark). Linear tetrahedra can't bend properly. Use quadratic ones, or hexahedra (1 mark).

![A cantilever bent by 270 newtons. The hand calculation gives 10 millimetres at the end, and the program with linear tetrahedra gives 1.1](../../finite-element-method/images/ssg523-m3-beam.svg)

**Revise:** [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]].

</details>

### (c) A wavy mesh
<!-- q: open id="25363f82" marks="3" -->

A result shows the mesh bent into a regular zigzag pattern, although nothing in the real part looks like that. Name the fault, say what causes it, and say what the numbers are worth. (3 marks)

<details><summary>Solution</summary>

It is **hourglassing** (1 mark). Reduced integration lets some shapes appear without any energy (1 mark). The numbers are **meaningless** until it is cured (1 mark).

**Revise:** [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]].

</details>

## About this mock exam

We hold no past paper for SSG 523, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three SSG 523 mocks together touch every topic on the course page. The parts and their numbers are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ssg523_mocks.py`.
