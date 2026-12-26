---
id: 137ed9fa-d6ed-492c-8dec-3620f366a733
kind: exam
minutes: 120
choose: 4
---

# SSG 523 Mock Exam 2

This paper covers choosing a simulation, a rod held at both ends, a chip that makes its own heat, falling droplets, the level set method, and the cost of small elements. Sit it closed book, on paper, in one go. You need a calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Which simulation?
<!-- q: open id="a9b58b2d" marks="6" -->

A team is designing a standing fan. Name the kind of simulation that answers each question: (i) Will the stand bend too much? (ii) Will the motor get too hot? (iii) How does the air move past the blades? (iv) Will the neck hit the stand as it turns? (v) Will the clip crack after thousands of uses? (vi) Will the fan shake badly at one speed? (6 marks)

<details><summary>Solution</summary>

One mark for each (6 marks):

- **(i)** structural analysis by finite elements;
- **(ii)** thermal analysis;
- **(iii)** computational fluid dynamics;
- **(iv)** motion simulation;
- **(v)** fatigue analysis;
- **(vi)** modal (frequency) analysis.

**Revise:** [[engineering-design-and-prototyping/20-cad-and-simulation|CAD and Simulation]].

</details>

### (b) Putting the parts together
<!-- q: open id="e3d14597" marks="4" -->

In a CAD assembly, what is a mate, and what is an interference check? Give an example of each from a standing fan. (4 marks)

<details><summary>Solution</summary>

A **mate** is a rule that fixes how two parts sit together (1 mark), such as the hole in the base lined up with the pole (1 mark). An **interference check** finds parts that take up the same space (1 mark), such as a blade that passes through the cage (1 mark).

**Revise:** [[engineering-design-and-prototyping/20-cad-and-simulation|CAD and Simulation]].

</details>

### (c) Is the stand strong enough?
<!-- q: open id="e8eda3c2" marks="5" -->

A simulation of the fan's stand gives a peak stress of 90 MPa. The steel yields at 270 MPa. Find the factor of safety. Then a heavier motor doubles every stress. Find the new factor of safety, and say whether it still passes a limit of 2. (5 marks)

<details><summary>Solution</summary>

**What we know:** yield $= 270$ MPa, peak $= 90$ MPa, then twice that. **What we want:** $FS = ?$ for each.

$$\begin{aligned}
FS &= \frac{\text{yield strength}}{\text{peak stress}} &&\text{put the values in} \\
FS &= \frac{270}{90} &&\text{divide} \\
FS &= \mathbf{3}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
FS &= \frac{\text{yield strength}}{\text{peak stress}} &&\text{put the values in} \\
FS &= \frac{270}{2 \times 90} &&\text{multiply below} \\
FS &= \frac{270}{180} &&\text{divide} \\
FS &= \mathbf{1.5}
\end{aligned}$$

This earns (2 marks). It is below 2, so the stand **fails** the limit and must be made stronger (1 mark).

**Revise:** [[engineering-design-and-prototyping/20-cad-and-simulation|CAD and Simulation]].

</details>

## Question 2

### (a) A rod held at both ends
<!-- q: open id="a97dd149" marks="8" -->

A steel rod ($E = 200{,}000$ MPa) is fixed between two walls. The left part is 500 mm long with an area of 150 mm², and the right part is 500 mm long with an area of 100 mm². A force of 20,000 N pushes the joint between them to the right. Use one element for each part. Find how far the joint moves, and the reaction at each wall. (8 marks)

<details><summary>Solution</summary>

**What we know:** $E = 200{,}000$ MPa, $L = 500$ mm, $A_1 = 150$ mm², $A_2 = 100$ mm², $F = 20{,}000$ N, both ends at 0. **What we want:** $u = ?$, $R_\text{left} = ?$, $R_\text{right} = ?$

$$\begin{aligned}
k_1 &= \frac{EA_1}{L} &&\text{put the values in} \\
k_1 &= \frac{200{,}000 \times 150}{500} &&\text{multiply on top} \\
k_1 &= \frac{30{,}000{,}000}{500} &&\text{divide} \\
k_1 &= 60{,}000 \text{ N/mm}
\end{aligned}$$

$$\begin{aligned}
k_2 &= \frac{EA_2}{L} &&\text{put the values in} \\
k_2 &= \frac{200{,}000 \times 100}{500} &&\text{multiply on top} \\
k_2 &= \frac{20{,}000{,}000}{500} &&\text{divide} \\
k_2 &= 40{,}000 \text{ N/mm}
\end{aligned}$$

The stiffnesses earn (2 marks). Only the joint is free, and it belongs to both elements:

$$\begin{aligned}
(k_1 + k_2)u &= F &&\text{put the values in} \\
(60{,}000 + 40{,}000)u &= 20{,}000 &&\text{add in the bracket} \\
100{,}000u &= 20{,}000 &&\text{divide both sides by 100,000} \\
u &= \mathbf{0.2 \text{ mm}}
\end{aligned}$$

This earns (3 marks). The crossed-out rows give the reactions:

$$\begin{aligned}
R_\text{left} &= -k_1u &&\text{put the values in} \\
R_\text{left} &= -60{,}000 \times 0.2 &&\text{multiply} \\
R_\text{left} &= \mathbf{-12{,}000 \text{ N}}
\end{aligned}$$

$$\begin{aligned}
R_\text{right} &= -k_2u &&\text{put the values in} \\
R_\text{right} &= -40{,}000 \times 0.2 &&\text{multiply} \\
R_\text{right} &= \mathbf{-8000 \text{ N}}
\end{aligned}$$

These earn (2 marks). Check: 20,000 against 12,000 and 8000, so the forces balance (1 mark).

![The rod between two walls. The joint moves 0.2 millimetres to the right under 20,000 newtons. The left wall pulls back with 12,000 newtons and the right wall with 8000](../../finite-element-method/images/ssg523-m2-walls.svg)

**Revise:** [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]].

</details>

### (b) The order of the work
<!-- q: open id="31a1b1fb" marks="4" -->

Put these steps of a finite element analysis in order, and say why the last one must never be skipped: solve; mesh; check the results; geometry; material; loads and supports. (4 marks)

<details><summary>Solution</summary>

The order is: geometry, material, mesh, loads and supports, solve, check the results (3 marks, take 1 off for each step out of place). The program gives a smooth, colourful picture even for a wrong model, so only the checks can tell you whether to believe it (1 mark).

**Revise:** [[engineering-design-and-prototyping/20-cad-and-simulation|CAD and Simulation]].

</details>

### (c) The matrix that can't be solved
<!-- q: open id="3f711c04" marks="3" -->

A student removes both walls from a rod, keeps the force, and presses "solve". The program reports a singular matrix. What does this mean, and what is the cure? (3 marks)

<details><summary>Solution</summary>

A singular matrix can't be solved for one answer (1 mark). Nothing holds the rod, so it can slide any distance without stretching (1 mark). Put back at least enough supports to stop it moving as one piece (1 mark).

**Revise:** [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]].

</details>

## Question 3

A power chip gives off 16 W. The heat passes through a metal block with a conductance of 4 W/K, and leaves the fins through moving air with $hA = 0.8$ W/K. The air is at 26 °C. Node 1 is the chip, node 2 the fins, and node 3 the air.

### (a) Build the system
<!-- q: open id="9ba72ebc" marks="5" -->

Write the $3 \times 3$ system $KT = Q$ for the three nodes. Which node is known, and what do you do with its row and its column? (5 marks)

<details><summary>Solution</summary>

At node 2 the conductances add: $4 + 0.8 = 4.8$ (1 mark).

$$\begin{bmatrix} 4 & -4 & 0 \\ -4 & 4.8 & -0.8 \\ 0 & -0.8 & 0.8 \end{bmatrix} \begin{bmatrix} T_1 \\ T_2 \\ T_3 \end{bmatrix} = \begin{bmatrix} 16 \\ 0 \\ Q_3 \end{bmatrix}$$

The matrix earns (1 mark), and the 16 W in the row of node 1 earns (1 mark). Node 3 is known. Cross out its row (1 mark), put 26 into its column, and take the result to the right-hand side (1 mark).

**Revise:** [[finite-element-method/08-fea-of-heat-transfer|Finite Element Analysis of Heat Transfer]].

</details>

### (b) How hot is the chip?
<!-- q: open id="8242c100" marks="7" -->

The rows of the chip and the fins are $4T_1 - 4T_2 = 16$ and $-4T_1 + 4.8T_2 - 0.8T_3 = 0$, with $T_3 = 26$ °C. Find $T_1$ and $T_2$. (7 marks)

<details><summary>Solution</summary>

**What we want:** $T_1 = ?$, $T_2 = ?$ First take the known temperature to the right:

$$\begin{aligned}
-4T_1 + 4.8T_2 - 0.8T_3 &= 0 &&\text{put } T_3 = 26 \text{ in} \\
-4T_1 + 4.8T_2 - 0.8(26) &= 0 &&\text{multiply} \\
-4T_1 + 4.8T_2 - 20.8 &= 0 &&\text{add 20.8 to both sides} \\
-4T_1 + 4.8T_2 &= 20.8
\end{aligned}$$

This earns (2 marks). Call the first row A and this one B, and add them:

$$\begin{aligned}
\text{left A} + \text{left B} &= \text{right A} + \text{right B} &&\text{put the rows in} \\
(4T_1 - 4T_2) + (-4T_1 + 4.8T_2) &= 16 + 20.8 &&\text{cancel the } T_1 \text{ terms} \\
-4T_2 + 4.8T_2 &= 16 + 20.8 &&\text{add on the left} \\
0.8T_2 &= 16 + 20.8 &&\text{add on the right} \\
0.8T_2 &= 36.8 &&\text{divide both sides by 0.8} \\
T_2 &= \mathbf{46 \text{ °C}}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
4T_1 - 4T_2 &= 16 &&\text{put } T_2 = 46 \text{ in} \\
4T_1 - 4(46) &= 16 &&\text{multiply} \\
4T_1 - 184 &= 16 &&\text{add 184 to both sides} \\
4T_1 &= 200 &&\text{divide both sides by 4} \\
T_1 &= \mathbf{50 \text{ °C}}
\end{aligned}$$

This earns (2 marks).

![The path of the heat. 16 watts leave the chip at 50 degrees, pass the fins at 46 and go into the air at 26](../../finite-element-method/images/ssg523-m2-chip.svg)

**Revise:** [[finite-element-method/08-fea-of-heat-transfer|Finite Element Analysis of Heat Transfer]].

</details>

### (c) A better block, or a fan?
<!-- q: open id="825650fb" marks="3" -->

A chip at 50 °C sits on a block whose fins are at 46 °C, in air at 26 °C. You can buy either a block that conducts twice as well, or a fan that doubles $hA$. By how many degrees does each one cool the chip? (3 marks)

<details><summary>Solution</summary>

The heat stays the same, so twice the conductance needs half the difference.

- **The block** has a difference of 4 degrees, so it falls to 2. The chip gets **2 degrees** cooler (1 mark).
- **The fan** works on the difference of 20 degrees, so it falls to 10. The chip gets **10 degrees** cooler (1 mark).

Buy the fan. Work on the biggest difference first (1 mark).

**Revise:** [[finite-element-method/08-fea-of-heat-transfer|Finite Element Analysis of Heat Transfer]].

</details>

## Question 4

### (a) Read the equation
<!-- q: open id="c077868d" marks="5" -->

In the Navier–Stokes equations, say in words what each of these terms stands for: (i) $\rho\dfrac{\partial \mathbf{v}}{\partial t}$; (ii) $\rho(\mathbf{v}\cdot\nabla)\mathbf{v}$; (iii) $-\nabla p$; (iv) $\mu\nabla^2\mathbf{v}$; (v) $\rho\mathbf{b}$. (5 marks)

<details><summary>Solution</summary>

One mark for each (5 marks):

- **(i)** the unsteady term: the speed at one point changes with time;
- **(ii)** the convective term: the fluid moves to a place where the speed is different;
- **(iii)** the push from differences in pressure;
- **(iv)** the viscous term: the rubbing between layers of fluid;
- **(v)** the body force, such as gravity.

**Revise:** [[continuum-mechanics/17-viscous-fluids-and-navier-stokes|Viscous Fluids and Navier–Stokes]].

</details>

### (b) A droplet from a cough
<!-- q: open id="f2f5dbcd" marks="6" -->

A droplet of water ($\rho = 1000$ kg/m³) with a radius of $2 \times 10^{-5}$ m falls in still air ($\mu = 1.8 \times 10^{-5}$ Pa·s). Use $V = \dfrac{2R^2\rho g}{9\mu}$ with $g = 9.81$ m/s² to find its steady speed. How long does it take to fall 1.5 m? (6 marks)

<details><summary>Solution</summary>

**What we know:** $R = 2 \times 10^{-5}$ m, $\rho = 1000$ kg/m³, $g = 9.81$ m/s², $\mu = 1.8 \times 10^{-5}$ Pa·s. **What we want:** $V = ?$, $t = ?$

$$\begin{aligned}
V &= \frac{2R^2\rho g}{9\mu} &&\text{put the values in} \\
V &= \frac{2 \times (2 \times 10^{-5})^2 \times 1000 \times 9.81}{9 \times 1.8 \times 10^{-5}} &&\text{square the radius} \\
V &= \frac{2 \times 4 \times 10^{-10} \times 1000 \times 9.81}{9 \times 1.8 \times 10^{-5}} &&\text{multiply 2 by 4} \\
V &= \frac{8 \times 10^{-10} \times 1000 \times 9.81}{9 \times 1.8 \times 10^{-5}} &&\text{multiply by 1000} \\
V &= \frac{8 \times 10^{-7} \times 9.81}{9 \times 1.8 \times 10^{-5}} &&\text{multiply on top} \\
V &= \frac{7.848 \times 10^{-6}}{9 \times 1.8 \times 10^{-5}} &&\text{multiply below} \\
V &= \frac{7.848 \times 10^{-6}}{1.62 \times 10^{-4}} &&\text{divide} \\
V &= \mathbf{0.0484 \text{ m/s}}
\end{aligned}$$

This earns (4 marks).

$$\begin{aligned}
t &= \frac{\text{distance}}{V} &&\text{put the values in} \\
t &= \frac{1.5}{0.0484} &&\text{divide} \\
t &= \mathbf{31 \text{ s}}
\end{aligned}$$

This earns (2 marks). Half a minute in the air is why people cover their mouths.

**Revise:** [[continuum-mechanics/17-viscous-fluids-and-navier-stokes|Viscous Fluids and Navier–Stokes]].

</details>

### (c) Too many eddies
<!-- q: open id="b85d9925" marks="4" -->

Why do engineers not compute every eddy around an aeroplane? Say what RANS and LES each do instead. (4 marks)

<details><summary>Solution</summary>

Turbulence has eddies of every size, down to very small ones, and the number of cells needed is far too big for any computer (2 marks). **RANS** averages the flow over time and models **all** the turbulence, so it is cheap (1 mark). **LES** computes the **large** eddies and models only the small ones, so it costs more (1 mark).

**Revise:** [[continuum-mechanics/17-viscous-fluids-and-navier-stokes|Viscous Fluids and Navier–Stokes]].

</details>

## Question 5

### (a) Ink, air, and in between
<!-- q: open id="e1c12f3c" marks="5" -->

In a level set model, $\phi = 1$ in the ink and $\phi = 0$ in the air. The density is $\rho = \rho_\text{air} + (\rho_\text{ink} - \rho_\text{air})\phi$, with 1000 kg/m³ for the ink and 1.2 kg/m³ for the air. Where is the surface of the ink? Find the density where $\phi = 0.25$. (5 marks)

<details><summary>Solution</summary>

The surface is where $\phi = 0.5$ (1 mark).

**What we know:** $\rho_\text{ink} = 1000$ kg/m³, $\rho_\text{air} = 1.2$ kg/m³, $\phi = 0.25$. **What we want:** $\rho = ?$

$$\begin{aligned}
\rho &= \rho_\text{air} + (\rho_\text{ink} - \rho_\text{air})\phi &&\text{put the values in} \\
\rho &= 1.2 + (1000 - 1.2) \times 0.25 &&\text{subtract in the bracket} \\
\rho &= 1.2 + 998.8 \times 0.25 &&\text{multiply} \\
\rho &= 1.2 + 249.7 &&\text{add} \\
\rho &= \mathbf{250.9 \text{ kg/m}^3}
\end{aligned}$$

This earns (3 marks). The point is on the air side of the surface, inside the thin band where the program blends the two (1 mark).

**Revise:** [[computer-graphics/38-comsol-ink-jet-breakup|COMSOL: Modelling Ink Jet Breakup]].

</details>

### (b) Draw the model
<!-- q: sketch id="e2bb34ed" marks="6" -->

Draw the half-plane of a 2D axisymmetric model of an ink jet. Label the axis, the chamber, the nozzle, the region for the jet, the inlet pressure, and the fixed pressure outside. (6 marks)

<details><summary>Solution</summary>

![A half-plane beside a dashed axis. The chamber is at the top with a changing pressure at its inlet, then the narrow nozzle, then a long region where the jet breaks into drops. The outer boundary is held at a fixed pressure](../../finite-element-method/images/ssg523-m2-jet.svg)

**What to check in your drawing:** each one earns a mark (6 marks).

- The dashed **axis** is on one side, and only half of the jet is drawn.
- The **chamber** is at the top, wider than the nozzle.
- The **nozzle** is narrow.
- The **jet region** is long enough to hold several drops.
- The **inlet pressure** at the top rises and falls with time.
- The **outer boundary** is held at a fixed pressure.

**Revise:** [[computer-graphics/38-comsol-ink-jet-breakup|COMSOL: Modelling Ink Jet Breakup]].

</details>

### (c) Teaching the model the truth
<!-- q: open id="38803910" marks="4" -->

What does it mean to calibrate an ink-jet model? Name two inputs that are fitted, and the measurements they are fitted to. (4 marks)

<details><summary>Solution</summary>

To calibrate is to adjust the inputs that nobody can measure until the model agrees with an experiment (1 mark). The **mean pressure drop** (1 mark) and the **slip coefficient** of the walls (1 mark) are fitted to the measured flow rate and jet speed (1 mark).

**Revise:** [[computer-graphics/38-comsol-ink-jet-breakup|COMSOL: Modelling Ink Jet Breakup]].

</details>

## Question 6

### (a) One tiny element
<!-- q: open id="b48d47e8" marks="7" -->

A crash that lasts 0.02 s is solved with explicit time steps. Sound travels through the metal at 5000 m/s, and the smallest element is 4 mm. Find the longest safe time step, and the number of steps. Then one element of 1 mm slips into the mesh. How many steps are needed now? (7 marks)

<details><summary>Solution</summary>

**What we know:** $L_{min} = 0.004$ m, $c = 5000$ m/s, crash $= 0.02$ s. **What we want:** $\Delta t = ?$, steps $= ?$, new steps $= ?$

$$\begin{aligned}
\Delta t &= \frac{L_{min}}{c} &&\text{put the values in} \\
\Delta t &= \frac{0.004}{5000} &&\text{divide} \\
\Delta t &= \mathbf{8 \times 10^{-7} \text{ s}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\text{steps} &= \frac{\text{crash time}}{\Delta t} &&\text{put the values in} \\
\text{steps} &= \frac{0.02}{8 \times 10^{-7}} &&\text{divide} \\
\text{steps} &= \mathbf{25{,}000}
\end{aligned}$$

This earns (2 marks). The new element is 4 times smaller, so the step is 4 times shorter, and there are 4 times as many:

$$\begin{aligned}
\text{new steps} &= 4 \times \text{steps} &&\text{put the value in} \\
\text{new steps} &= 4 \times 25{,}000 &&\text{multiply} \\
\text{new steps} &= \mathbf{100{,}000}
\end{aligned}$$

This earns (2 marks). One bad element makes the **whole** run four times as long (1 mark).

![Two bars. With a smallest element of 4 millimetres the crash needs 25,000 steps, and with one element of 1 millimetre it needs 100,000](../../finite-element-method/images/ssg523-m2-steps.svg)

**Revise:** [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]].

</details>

### (b) Implicit or explicit?
<!-- q: open id="dfb481d2" marks="4" -->

Compare the implicit and the explicit method in the cost of one step and the size of the step. Which one suits a car crash, and which one suits a tall building that sways for 40 seconds? (4 marks)

<details><summary>Solution</summary>

- **Implicit:** each step is expensive, because a system is solved, but the steps can be long (1 mark).
- **Explicit:** each step is cheap, but the steps must be very short (1 mark).

The **crash** suits explicit, because it is over in a moment (1 mark). The **building** suits implicit, because it moves slowly for a long time (1 mark).

**Revise:** [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]].

</details>

### (c) Pick the element
<!-- q: open id="e3417bea" marks="4" -->

Choose a suitable element for each job: (i) a car door made of thin sheet; (ii) a frame of long thin steel members; (iii) an engine block with a complicated shape that must be meshed automatically and will bend. For (iii), say which cheap element to avoid. (4 marks)

<details><summary>Solution</summary>

- **(i)** Shell elements (1 mark).
- **(ii)** Beam elements (1 mark).
- **(iii)** Quadratic tetrahedra, TET10 (1 mark). Avoid **linear tetrahedra**, TET4, which are far too stiff in bending (1 mark).

**Revise:** [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]].

</details>

## About this mock exam

We hold no past paper for SSG 523, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three SSG 523 mocks together touch every topic on the course page. The parts and their numbers are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ssg523_mocks.py`.
