---
id: 03b47559-1035-440c-8fe8-e8fde62c9aa6
kind: exam
minutes: 120
choose: 4
---

# LAG-SSG 569 Mock Exam 1

This paper covers control volumes, oil and water in a pipe, ideal flow, a pump for an estate, finite elements, and smoke in a wind that turns. Sit it closed book, on paper, in one go. You need a calculator and a ruler.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

Take $g = 9.81$ m/s². Water has $\rho = 1000$ kg/m³ and $\rho g = 9810$ N/m³. Air has $\rho = 1.2$ kg/m³.

## Question 1

### (a) The pipe gets narrow
<!-- q: open id="38592d9d" marks="6" -->

Water flows steadily at 1.2 m/s in a pipe that is 0.2 m wide. The pipe then narrows to 0.1 m. Find the speed in the narrow part, and the mass that passes each second. (6 marks)

<details><summary>Solution</summary>

**What we know:** $d_1 = 0.2$ m, $d_2 = 0.1$ m, $V_1 = 1.2$ m/s, $\rho = 1000$ kg/m³. **What we want:** $V_2 = ?$, $\dot m = ?$

$$\begin{aligned}
V_2 &= \left(\dfrac{d_1}{d_2}\right)^2 V_1 &&\text{put the values in} \\
V_2 &= \left(\dfrac{0.2}{0.1}\right)^2 \times 1.2 &&\text{divide} \\
V_2 &= 2^2 \times 1.2 &&\text{square} \\
V_2 &= 4 \times 1.2 &&\text{multiply} \\
V_2 &= \mathbf{4.8 \text{ m/s}}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
A_1 &= \dfrac{\pi d_1^2}{4} &&\text{put the value in} \\
A_1 &= \dfrac{\pi \times 0.2^2}{4} &&\text{square} \\
A_1 &= \dfrac{\pi \times 0.04}{4} &&\text{multiply on top} \\
A_1 &= \dfrac{0.1257}{4} &&\text{divide} \\
A_1 &= 0.0314 \text{ m}^2
\end{aligned}$$

$$\begin{aligned}
\dot m &= \rho A_1 V_1 &&\text{put the values in} \\
\dot m &= 1000 \times 0.0314 \times 1.2 &&\text{multiply the first two} \\
\dot m &= 31.4 \times 1.2 &&\text{multiply} \\
\dot m &= \mathbf{37.7 \text{ kg/s}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[continuum-mechanics/20-conservation-laws-for-a-control-volume|Conservation Laws for a Control Volume]].

</details>

### (b) A fire hose against a wall
<!-- q: open id="028d072e" marks="5" -->

The jet of a fire hose has an area of 0.0012 m² and moves at 25 m/s. It hits a flat wall straight on, and the water spreads sideways. Find the force on the wall. (5 marks)

<details><summary>Solution</summary>

**What we know:** $A = 0.0012$ m², $V = 25$ m/s, $\rho = 1000$ kg/m³. **What we want:** $\dot m = ?$, $F = ?$

$$\begin{aligned}
\dot m &= \rho A V &&\text{put the values in} \\
\dot m &= 1000 \times 0.0012 \times 25 &&\text{multiply the first two} \\
\dot m &= 1.2 \times 25 &&\text{multiply} \\
\dot m &= \mathbf{30 \text{ kg/s}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
F &= \dot m\,(v_{\text{in}} - v_{\text{out}}) &&\text{put the values in} \\
F &= 30 \times (25 - 0) &&\text{subtract} \\
F &= 30 \times 25 &&\text{multiply} \\
F &= \mathbf{750 \text{ N}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[continuum-mechanics/20-conservation-laws-for-a-control-volume|Conservation Laws for a Control Volume]].

</details>

### (c) A box or a lump
<!-- q: open id="d4e654df" marks="4" -->

What is the difference between a system and a control volume? Which one would you use for a pump, and why? (4 marks)

<details><summary>Solution</summary>

- A **system** is a fixed lot of matter. Nothing enters or leaves it (1 mark).
- A **control volume** is a chosen region of space. Mass, momentum and energy may cross its boundary (1 mark).

Use a control volume for the pump (1 mark). The water keeps changing, and nobody can follow one lot of it. It is easier to stand still and count what crosses the openings (1 mark).

**Revise:** [[continuum-mechanics/20-conservation-laws-for-a-control-volume|Conservation Laws for a Control Volume]].

</details>

## Question 2

### (a) Oil, then water
<!-- q: open id="ba380896" marks="5" -->

Oil ($\rho = 900$ kg/m³, $\mu = 0.3$ Pa·s) flows at 2 m/s in a pipe 0.1 m wide. Then the pipe is washed with water ($\mu = 0.001$ Pa·s) at the same speed. Find the Reynolds number of each. Which flow is smooth? (5 marks)

<details><summary>Solution</summary>

**What we know:** $V = 2$ m/s, $L = 0.1$ m, and $\rho$ and $\mu$ of each. **What we want:** $Re = ?$ of each

Oil:

$$\begin{aligned}
Re &= \dfrac{\rho V L}{\mu} &&\text{put the values in} \\
Re &= \dfrac{900 \times 2 \times 0.1}{0.3} &&\text{multiply the first two} \\
Re &= \dfrac{1800 \times 0.1}{0.3} &&\text{multiply on top} \\
Re &= \dfrac{180}{0.3} &&\text{divide} \\
Re &= \mathbf{600}
\end{aligned}$$

This earns (2 marks). Water:

$$\begin{aligned}
Re &= \dfrac{\rho V L}{\mu} &&\text{put the values in} \\
Re &= \dfrac{1000 \times 2 \times 0.1}{0.001} &&\text{multiply the first two} \\
Re &= \dfrac{2000 \times 0.1}{0.001} &&\text{multiply on top} \\
Re &= \dfrac{200}{0.001} &&\text{divide} \\
Re &= \mathbf{200{,}000}
\end{aligned}$$

This earns (2 marks). A pipe changes over at about 2,300, so the oil is smooth (laminar) and the water is turbulent (1 mark).

**Revise:** [[continuum-mechanics/17-viscous-fluids-and-navier-stokes|Viscous Fluids and Navier–Stokes]].

</details>

### (b) The paint that thins
<!-- q: open id="e9892440" marks="5" -->

A paint follows the power law $\mu_{\text{eff}} = K\dot\gamma^{\,n-1}$ with $K = 12$ and $n = 0.5$. How thick is it on a wall, where $\dot\gamma = 1$ per second, and under the roller, where $\dot\gamma = 16$ per second? What kind of fluid is it, and why is that good for a paint? (5 marks)

<details><summary>Solution</summary>

**What we know:** $K = 12$, $n = 0.5$, $\dot\gamma = 1$ and $16$ per second. **What we want:** $\mu_{\text{eff}} = ?$ at each

$$\begin{aligned}
\mu_{\text{eff}} &= K\dot\gamma^{\,n-1} &&\text{put the wall in} \\
\mu_{\text{eff}} &= 12 \times 1^{-0.5} &&\text{find the power} \\
\mu_{\text{eff}} &= 12 \times 1 &&\text{multiply} \\
\mu_{\text{eff}} &= \mathbf{12 \text{ Pa·s}}
\end{aligned}$$

$$\begin{aligned}
\mu_{\text{eff}} &= K\dot\gamma^{\,n-1} &&\text{put the roller in} \\
\mu_{\text{eff}} &= 12 \times 16^{-0.5} &&\text{find the power} \\
\mu_{\text{eff}} &= 12 \times 0.25 &&\text{multiply} \\
\mu_{\text{eff}} &= \mathbf{3 \text{ Pa·s}}
\end{aligned}$$

Those earn (3 marks). It is a **shear-thinning** fluid, so it is non-Newtonian (1 mark). Under the roller it is thin and spreads easily. On the wall it is thick again, so it doesn't run down (1 mark).

**Revise:** [[continuum-mechanics/13-constitutive-models|Constitutive Models]]; [[continuum-mechanics/17-viscous-fluids-and-navier-stokes|Viscous Fluids and Navier–Stokes]].

</details>

### (c) The thin layer at the wall
<!-- q: open id="d967c6af" marks="5" -->

What is a boundary layer? What is separation? Explain with these two ideas why the back of a lorry feels so much drag. (5 marks)

<details><summary>Solution</summary>

- A **boundary layer** is the thin layer near a surface in which the speed grows from zero at the wall to the speed of the stream (2 marks).
- **Separation**: where the pressure rises along the flow, the slow air in this layer can't go on, and the flow lets go of the surface (1 mark).

At the square back of a lorry the air lets go at the edges (1 mark). Behind it there is a wide wake with low pressure, so the high pressure in front isn't balanced, and the lorry is held back (1 mark).

**Revise:** [[continuum-mechanics/17-viscous-fluids-and-navier-stokes|Viscous Fluids and Navier–Stokes]]; [[fluid-mechanics/11-ideal-and-two-dimensional-flow|Ideal and Two-Dimensional Flow]].

</details>

## Question 3

### (a) Two tests for one flow
<!-- q: open id="631931e1" marks="5" -->

A flow has $u = 2x + y$ and $v = 3x - 2y$. Is it isochoric? Is it irrotational? Show your working. (5 marks)

<details><summary>Solution</summary>

**What we know:** $u = 2x + y$, $v = 3x - 2y$. **What we want:** the divergence $D = ?$, the vorticity $\zeta = ?$

$$\begin{aligned}
D &= \dfrac{\partial u}{\partial x} + \dfrac{\partial v}{\partial y} &&\text{differentiate $u$} \\
D &= 2 + \dfrac{\partial v}{\partial y} &&\text{differentiate $v$} \\
D &= 2 + (-2) &&\text{add} \\
D &= \mathbf{0}
\end{aligned}$$

So it is isochoric (2 marks).

$$\begin{aligned}
\zeta &= \dfrac{\partial v}{\partial x} - \dfrac{\partial u}{\partial y} &&\text{differentiate $v$} \\
\zeta &= 3 - \dfrac{\partial u}{\partial y} &&\text{differentiate $u$} \\
\zeta &= 3 - 1 &&\text{subtract} \\
\zeta &= \mathbf{2 \text{ rad/s}}
\end{aligned}$$

It isn't zero, so the flow is **not** irrotational: small pieces turn at 1 rad/s (3 marks).

**Revise:** [[fluid-mechanics/11-ideal-and-two-dimensional-flow|Ideal and Two-Dimensional Flow]].

</details>

### (b) Whose water is it?
<!-- q: open id="b6c0d7bc" marks="6" -->

Groundwater moves at 0.04 m a day past a farm. A well takes 48 m³ a day from a layer that is 12 m thick. Find how wide the strip is, far upstream, that ends in the well, and how far behind the well the water stands still. A petrol station lies far upstream, 60 m to the side. Is the well in danger? (6 marks)

<details><summary>Solution</summary>

**What we know:** 48 m³ a day, 12 m thick, $U = 0.04$ m a day. **What we want:** $m = ?$, $w = ?$, $r = ?$

$$\begin{aligned}
m &= \dfrac{\text{pumped}}{\text{thickness}} &&\text{put the values in} \\
m &= \dfrac{48}{12} &&\text{divide} \\
m &= \mathbf{4 \text{ m}^2 \text{ a day}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
w &= \dfrac{m}{U} &&\text{put the values in} \\
w &= \dfrac{4}{0.04} &&\text{divide} \\
w &= \mathbf{100 \text{ m}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
r &= \dfrac{m}{2\pi U} &&\text{put the values in} \\
r &= \dfrac{4}{2\pi \times 0.04} &&\text{double $\pi$} \\
r &= \dfrac{4}{6.283 \times 0.04} &&\text{multiply below} \\
r &= \dfrac{4}{0.2513} &&\text{divide} \\
r &= \mathbf{15.9 \text{ m}}
\end{aligned}$$

This earns (2 marks). The strip reaches 50 m to each side. The station is 60 m to the side, so its water passes by, but only just: a little more pumping, and it won't (1 mark).

**Revise:** [[fluid-mechanics/11-ideal-and-two-dimensional-flow|Ideal and Two-Dimensional Flow]].

</details>

### (c) A theory that says zero
<!-- q: open id="aa75a3a8" marks="4" -->

Ideal flow says that a bridge pillar in a river feels no drag. What is this called? Which part of the picture is wrong, and where may you still use ideal flow? (4 marks)

<details><summary>Solution</summary>

It is **d'Alembert's paradox** (1 mark). In the ideal picture the flow closes behind the pillar, and the pressure there is as high as in front. A real flow lets go and leaves a wake with low pressure (2 marks). You may use ideal flow away from the walls and at the front of the pillar, for example for the pressure there, or for waves and groundwater (1 mark).

**Revise:** [[fluid-mechanics/11-ideal-and-two-dimensional-flow|Ideal and Two-Dimensional Flow]].

</details>

## Question 4

### (a) Water for an estate
<!-- q: open id="1d727c21" marks="5" -->

A pump must lift 0.03 m³ of water a second through a total head of 30 m. Its efficiency is 75%. Find the water power and the power at its shaft. (5 marks)

<details><summary>Solution</summary>

**What we know:** $Q = 0.03$ m³/s, $H = 30$ m, $\eta = 0.75$. **What we want:** $P_w = ?$, $P_{\text{shaft}} = ?$

$$\begin{aligned}
P_w &= \rho g Q H &&\text{put the values in} \\
P_w &= 9810 \times 0.03 \times 30 &&\text{multiply the first two} \\
P_w &= 294.3 \times 30 &&\text{multiply} \\
P_w &= \mathbf{8829 \text{ W}}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
P_{\text{shaft}} &= \dfrac{P_w}{\eta} &&\text{put the values in} \\
P_{\text{shaft}} &= \dfrac{8829}{0.75} &&\text{divide} \\
P_{\text{shaft}} &= \mathbf{11{,}772 \text{ W}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[fluid-mechanics/14-pumps-and-turbines|Pumps and Turbines]].

</details>

### (b) Somebody closes the valve halfway
<!-- q: sketch id="190947b5" marks="6" -->

Draw the head of a pump against its flow, and in the same picture the curve of the pipe to a tank on a roof. Mark the operating point. Then draw the curve of the pipe after somebody closes a valve halfway, and mark the new point. Say what happens to the flow and to the head of the pump. (6 marks)

<details><summary>Solution</summary>

![A pump curve that falls and two pipe curves that start at the same height. The steeper one, with the valve half closed, meets the pump curve further left and higher.](../../fluid-mechanics/images/c569-m1-valve.svg)

**What to check in your drawing:**

- The axes: flow to the right, head upwards (1 mark).
- The pump curve falls (1 mark). The pipe curve begins at the height of the tank, **not** at zero, and rises (1 mark).
- The operating point lies where the two cross (1 mark).
- With the valve half closed, the pipe curve begins at the same height and is steeper (1 mark).

The new point is further left and higher: the flow falls, and the pump's head grows (1 mark).

**Revise:** [[fluid-mechanics/14-pumps-and-turbines|Pumps and Turbines]].

</details>

### (c) Gravel in the pump
<!-- q: open id="b7c1e155" marks="4" -->

A new pump on a roof rattles as if it were full of gravel, but it is clean. What is happening inside? Give two ways to stop it. (4 marks)

<details><summary>Solution</summary>

It is **cavitation** (1 mark). At the eye the pressure falls below the vapour pressure, so bubbles form. They collapse where the pressure is high again, with a noise and with damage to the blades (1 mark).

Any two (2 marks): put the pump lower, or below the tank; use a wider or shorter suction pipe; open the suction valve fully; run it slower; keep the water cool.

**Revise:** [[fluid-mechanics/14-pumps-and-turbines|Pumps and Turbines]].

</details>

## Question 5

### (a) A rod in two pieces
<!-- q: open id="b2566e7f" marks="7" -->

A steel rod ($E = 200{,}000$ N/mm²) is fixed at the left. Its first 300 mm has an area of 90 mm², and its second 300 mm has 45 mm². It is pulled at the right end with 6,000 N. Model it with two elements. Find both stiffnesses, write the two equations as a matrix, and find how far each node moves. (7 marks)

<details><summary>Solution</summary>

**What we know:** $E = 200{,}000$ N/mm², $L = 300$ mm, $A_1 = 90$ mm², $A_2 = 45$ mm², $F = 6000$ N. **What we want:** $k_1 = ?$, $k_2 = ?$, $u_1 = ?$, $u_2 = ?$

$$\begin{aligned}
k_1 &= \dfrac{E A_1}{L} &&\text{put the values in} \\
k_1 &= \dfrac{200{,}000 \times 90}{300} &&\text{multiply on top} \\
k_1 &= \dfrac{18{,}000{,}000}{300} &&\text{divide} \\
k_1 &= \mathbf{60{,}000 \text{ N/mm}}
\end{aligned}$$

The second element has half the area, so $k_2 = \mathbf{30{,}000}$ **N/mm** (2 marks).

Node 1 belongs to both elements, so it gets both stiffnesses:

$$\begin{bmatrix} 90{,}000 & -30{,}000 \\ -30{,}000 & 30{,}000 \end{bmatrix}\begin{bmatrix} u_1 \\ u_2 \end{bmatrix} = \begin{bmatrix} 0 \\ 6000 \end{bmatrix}$$

This earns (2 marks). Add the two rows, and $u_2$ disappears:

$$\begin{aligned}
60{,}000\,u_1 &= 6000 &&\text{divide both sides by $60{,}000$} \\
u_1 &= \mathbf{0.1 \text{ mm}}
\end{aligned}$$

$$\begin{aligned}
-30{,}000\,u_1 + 30{,}000\,u_2 &= 6000 &&\text{put $u_1 = 0.1$ in} \\
-30{,}000 \times 0.1 + 30{,}000\,u_2 &= 6000 &&\text{multiply} \\
-3000 + 30{,}000\,u_2 &= 6000 &&\text{add 3000 to both sides} \\
30{,}000\,u_2 &= 9000 &&\text{divide both sides by $30{,}000$} \\
u_2 &= \mathbf{0.3 \text{ mm}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]].

</details>

### (b) Is the mesh good enough?
<!-- q: open id="455eda39" marks="4" -->

An engineer finds the largest stress in a bracket with three meshes: 182 MPa, then 196 MPa, then 197 MPa. In a second bracket the numbers are 150, 230 and 340 MPa. What do you say about each? What would you do with the second? (4 marks)

<details><summary>Solution</summary>

- First bracket: the last step changed it by less than 1%, so the answer has settled at about 197 MPa (1 mark).
- Second bracket: it grows each time and doesn't settle (1 mark). There is probably a perfectly sharp inside corner or a load at one point, where the calculated stress has no limit (1 mark).
- Draw the real rounded corner, or read the stress a little way from the corner (1 mark).

**Revise:** [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]].

</details>

### (c) Pieces, boxes or a grid
<!-- q: open id="2b2dc607" marks="4" -->

Name the three usual ways of turning the equations of a flow into numbers. Which one do most flow programs use, and why? (4 marks)

<details><summary>Solution</summary>

Finite differences, finite elements and finite volumes (2 marks). Most flow programs use **finite volumes** (1 mark). What leaves one small box enters the next, so mass, momentum and energy are kept exactly, cell by cell (1 mark).

**Revise:** [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]]; [[continuum-mechanics/17-viscous-fluids-and-navier-stokes|Viscous Fluids and Navier–Stokes]].

</details>

## Question 6

### (a) A wind that turns
<!-- q: sketch id="dd87538d" marks="6" -->

A chimney at $(0, 0)$ gives a puff each second, from $t = 0$ to $t = 4$ s. For the first 2 seconds the wind blows east at 3 m/s. After that it blows north at 2 m/s. Draw, for $t = 4$ s, (i) the pathline of the first puff, (ii) the streakline with all five puffs, and (iii) two arrows of the wind. (6 marks)

<details><summary>Solution</summary>

![The chimney at the origin. The pathline goes 6 metres east and then 4 metres north. The streakline goes 4 metres north and then 6 metres east, with puffs at (6, 4), (3, 4), (0, 4), (0, 2) and (0, 0).](../../fluid-mechanics/images/c569-m1-puffs.svg)

**What to check in your drawing:**

- The pathline goes 6 m east, then 4 m north (2 marks).
- The streakline goes 4 m north, then 6 m east (2 marks).
- The puffs are at $(6, 4)$, $(3, 4)$, $(0, 4)$, $(0, 2)$ and $(0, 0)$ (1 mark).
- The arrows of the wind point north everywhere (1 mark).

**Revise:** [[fluid-mechanics/16-seeing-flow|Seeing Flow]].

</details>

### (b) Two flashes of a laser
<!-- q: open id="c66e08f7" marks="4" -->

In a PIV test the two flashes are 5 ms apart. In one window the grains moved 12 pixels, and one pixel shows 0.05 mm. How fast is the water? (4 marks)

<details><summary>Solution</summary>

**What we know:** $n = 12$, $s = 0.05$ mm $= 0.00005$ m, $\Delta t = 5$ ms $= 0.005$ s. **What we want:** $v = ?$

$$\begin{aligned}
v &= \dfrac{n\,s}{\Delta t} &&\text{put the values in} \\
v &= \dfrac{12 \times 0.00005}{0.005} &&\text{multiply on top} \\
v &= \dfrac{0.0006}{0.005} &&\text{divide} \\
v &= \mathbf{0.12 \text{ m/s}}
\end{aligned}$$

One mark for the formula, one for the units, one for the working and one for the answer (4 marks).

**Revise:** [[fluid-mechanics/16-seeing-flow|Seeing Flow]].

</details>

### (c) A dam breaks, on a screen
<!-- q: open id="e24733ab" marks="5" -->

Your department wants a virtual laboratory in which students let a dam break. Name three things that it must have besides beautiful pictures. Give one thing that it does better than a real laboratory, and one that it can't do. (5 marks)

<details><summary>Solution</summary>

Any three (3 marks): a real model behind it, with the equations of the flow; knobs, such as the height of the water; instruments that the student reads; a clear task; a comparison with a real measurement.

Better: nobody gets hurt, and it can be repeated a hundred times (1 mark). It can't show what its makers left out, and it doesn't train the hands (1 mark).

**Revise:** [[fluid-mechanics/16-seeing-flow|Seeing Flow]].

</details>

## About this mock exam

We hold no past paper for LAG-SSG 569, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three LAG-SSG 569 mocks together touch every topic on the course page. The places, the machines and the readings are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ccmas569_mocks.py`.
