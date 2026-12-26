---
id: e5f9191c-ef77-46ce-a4fe-ca45055e7644
kind: exam
minutes: 120
choose: 4
---

# LAG-SSG 569 Mock Exam 2

This paper covers steam, a tank that fills, a tube that gets blocked, wind round a chimney, a Pelton wheel, and dots that run away on a screen. Sit it closed book, on paper, in one go. You need a calculator and a ruler.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

Take $g = 9.81$ m/s². Water has $\rho = 1000$ kg/m³ and $\rho g = 9810$ N/m³. Air has $\rho = 1.2$ kg/m³.

## Question 1

### (a) A turbine that leaks heat
<!-- q: open id="5599f9bf" marks="6" -->

Each second 4 kg of steam enters a turbine with 3,000 kJ/kg and leaves with 2,500 kJ/kg. 60 kW of heat leaks out. The speed and the height of the steam hardly change. Find the power at the shaft. (6 marks)

<details><summary>Solution</summary>

**What we know:** $\dot m = 4$ kg/s, $h_1 = 3000$ kJ/kg, $h_2 = 2500$ kJ/kg, $\dot Q = -60$ kW. **What we want:** $\dot W_s = ?$

$$\begin{aligned}
\dot Q - \dot W_s &= \dot m\,(h_2 - h_1) &&\text{take $\dot Q$ from both sides} \\
-\dot W_s &= \dot m\,(h_2 - h_1) - \dot Q &&\text{multiply both sides by $-1$} \\
\dot W_s &= \dot Q - \dot m\,(h_2 - h_1) &&\text{put the values in} \\
\dot W_s &= -60 - 4 \times (2500 - 3000) &&\text{subtract in the bracket} \\
\dot W_s &= -60 - 4 \times (-500) &&\text{multiply} \\
\dot W_s &= -60 + 2000 &&\text{add} \\
\dot W_s &= \mathbf{1940 \text{ kW}}
\end{aligned}$$

Two marks for the equation, one for the sign of $\dot Q$, two for the working and one for the answer (6 marks).

**Revise:** [[continuum-mechanics/20-conservation-laws-for-a-control-volume|Conservation Laws for a Control Volume]].

</details>

### (b) How long until it is full?
<!-- q: open id="231e9285" marks="5" -->

A water tank has a floor of 4 m². Water comes in at 0.010 m³/s, and 0.002 m³/s goes out to the houses. How fast does the level rise? How long does it take to rise by 1.5 m? (5 marks)

<details><summary>Solution</summary>

**What we know:** $A = 4$ m², $Q_{\text{in}} = 0.010$ m³/s, $Q_{\text{out}} = 0.002$ m³/s, rise 1.5 m. **What we want:** $\dfrac{dh}{dt} = ?$, $t = ?$

$$\begin{aligned}
\dfrac{dh}{dt} &= \dfrac{Q_{\text{in}} - Q_{\text{out}}}{A} &&\text{put the values in} \\
\dfrac{dh}{dt} &= \dfrac{0.010 - 0.002}{4} &&\text{subtract} \\
\dfrac{dh}{dt} &= \dfrac{0.008}{4} &&\text{divide} \\
\dfrac{dh}{dt} &= \mathbf{0.002 \text{ m/s}}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
t &= \dfrac{\text{rise}}{dh/dt} &&\text{put the values in} \\
t &= \dfrac{1.5}{0.002} &&\text{divide} \\
t &= \mathbf{750 \text{ s}}
\end{aligned}$$

This earns (2 marks). It is twelve and a half minutes.

**Revise:** [[continuum-mechanics/20-conservation-laws-for-a-control-volume|Conservation Laws for a Control Volume]].

</details>

### (c) One theorem, three laws
<!-- q: open id="72181afe" marks="4" -->

Write the Reynolds transport theorem in words. What do you put into it to get the balance of mass, and what for the balance of momentum? (4 marks)

<details><summary>Solution</summary>

The rate of change for the material that fills the box now, is the rate at which the amount grows inside the box, plus the net rate at which it flows out through the boundary (2 marks). For mass, put in the density $\rho$ (1 mark). For momentum, put in $\rho\mathbf{v}$, the momentum of each cubic metre (1 mark).

**Revise:** [[continuum-mechanics/20-conservation-laws-for-a-control-volume|Conservation Laws for a Control Volume]].

</details>

## Question 2

### (a) A tube that gets blocked
<!-- q: open id="f9effce3" marks="6" -->

A smooth flow of 16 mL/s goes through a thin tube. The flow follows $Q = \dfrac{\pi R^4 \Delta p}{8\mu L}$. Dirt then cuts the radius to a half, and the pressure stays the same. (i) Find the new flow. (ii) How many times bigger must the pressure be to bring the old flow back? (6 marks)

<details><summary>Solution</summary>

**What we know:** $Q_1 = 16$ mL/s, $\dfrac{R_2}{R_1} = 0.5$. **What we want:** $Q_2 = ?$, $\dfrac{\Delta p_2}{\Delta p_1} = ?$

Only $R$ changes, so everything else cancels:

$$\begin{aligned}
Q_2 &= \left(\dfrac{R_2}{R_1}\right)^4 Q_1 &&\text{put the values in} \\
Q_2 &= 0.5^4 \times 16 &&\text{find the power} \\
Q_2 &= 0.0625 \times 16 &&\text{multiply} \\
Q_2 &= \mathbf{1 \text{ mL/s}}
\end{aligned}$$

This earns (4 marks). The flow goes with the pressure. It fell to $\tfrac{1}{16}$, so the pressure must be **16 times** bigger (2 marks).

**Revise:** [[continuum-mechanics/17-viscous-fluids-and-navier-stokes|Viscous Fluids and Navier–Stokes]].

</details>

### (b) Read the equation
<!-- q: open id="8ab1d421" marks="5" -->

Here is the Navier–Stokes equation for a fluid that you can't squeeze:

$$\rho\frac{\partial \mathbf{v}}{\partial t} + \rho(\mathbf{v}\cdot\nabla)\mathbf{v} = -\nabla p + \mu\nabla^2\mathbf{v} + \rho\mathbf{b}$$

Say in a few words what each of the five terms stands for. Which one makes the equation so hard? (5 marks)

<details><summary>Solution</summary>

1. $\rho\,\partial\mathbf{v}/\partial t$: the speed at a fixed place changes with time (1 mark).
2. $\rho(\mathbf{v}\cdot\nabla)\mathbf{v}$: the fluid moves to a place where the speed is different (1 mark).
3. $-\nabla p$: the push from high pressure to low pressure (1 mark).
4. $\mu\nabla^2\mathbf{v}$: the rubbing between layers; and $\rho\mathbf{b}$: the weight (1 mark).

The second one, because it has the unknown speed multiplied by itself (1 mark).

**Revise:** [[continuum-mechanics/17-viscous-fluids-and-navier-stokes|Viscous Fluids and Navier–Stokes]].

</details>

### (c) Can this air be squeezed?
<!-- q: open id="d597dfb2" marks="4" -->

Sound moves through air at 347 m/s. A small jet flies at 250 m/s, and a drone at 25 m/s. Find the Mach number of each. For which one must the density be allowed to change? (4 marks)

<details><summary>Solution</summary>

**What we know:** $c = 347$ m/s, $V = 250$ and $25$ m/s. **What we want:** $M = ?$ of each

$$\begin{aligned}
M &= \dfrac Vc &&\text{put the jet in} \\
M &= \dfrac{250}{347} &&\text{divide} \\
M &= \mathbf{0.72}
\end{aligned}$$

$$\begin{aligned}
M &= \dfrac Vc &&\text{put the drone in} \\
M &= \dfrac{25}{347} &&\text{divide} \\
M &= \mathbf{0.072}
\end{aligned}$$

Those earn (2 marks). The limit is about 0.3 (1 mark). So the density changes for the jet, and not for the drone (1 mark).

**Revise:** [[continuum-mechanics/17-viscous-fluids-and-navier-stokes|Viscous Fluids and Navier–Stokes]].

</details>

## Question 3

### (a) Read a stream function
<!-- q: open id="74ec1554" marks="6" -->

A flow has the stream function $\psi = 4xy$ (in m²/s). Find $u$, $v$ and the full speed at the point $(2, 1)$. How much passes between the lines $\psi = 4$ and $\psi = 12$, for each metre of depth? (6 marks)

<details><summary>Solution</summary>

**What we know:** $\psi = 4xy$, $x = 2$ m, $y = 1$ m. **What we want:** $u = ?$, $v = ?$, $V = ?$, $q = ?$

$$\begin{aligned}
u &= \dfrac{\partial\psi}{\partial y} &&\text{differentiate with $x$ held still} \\
u &= 4x &&\text{put $x = 2$ in} \\
u &= 4 \times 2 &&\text{multiply} \\
u &= \mathbf{8 \text{ m/s}}
\end{aligned}$$

$$\begin{aligned}
v &= -\dfrac{\partial\psi}{\partial x} &&\text{differentiate with $y$ held still} \\
v &= -4y &&\text{put $y = 1$ in} \\
v &= -4 \times 1 &&\text{multiply} \\
v &= \mathbf{-4 \text{ m/s}}
\end{aligned}$$

Those earn (3 marks).

$$\begin{aligned}
V &= \sqrt{u^2 + v^2} &&\text{put the values in} \\
V &= \sqrt{8^2 + (-4)^2} &&\text{square the first} \\
V &= \sqrt{64 + (-4)^2} &&\text{square the second} \\
V &= \sqrt{64 + 16} &&\text{add} \\
V &= \sqrt{80} &&\text{take the square root} \\
V &= \mathbf{8.94 \text{ m/s}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
q &= \psi_2 - \psi_1 &&\text{put the values in} \\
q &= 12 - 4 &&\text{subtract} \\
q &= \mathbf{8 \text{ m}^2\text{/s}}
\end{aligned}$$

This earns (1 mark).

**Revise:** [[fluid-mechanics/11-ideal-and-two-dimensional-flow|Ideal and Two-Dimensional Flow]].

</details>

### (b) Wind round a chimney
<!-- q: sketch id="c15671ca" marks="5" -->

Draw a tall round chimney from above in an ideal wind that comes from the left. Show at least two streamlines on each side, the two still points, and the two places where the air is fastest. Write how fast it is there, if the wind is $U$. (5 marks)

<details><summary>Solution</summary>

![Streamlines pass a circle on both sides and close behind it. The still points are at the front and at the back. At the top and the bottom the speed is 2U.](../../fluid-mechanics/images/c569-m2-chimney.svg)

**What to check in your drawing:**

- The streamlines go round and close again behind the chimney, the same as in front (1 mark).
- They come closer together at the two sides (1 mark).
- A still point at the very front **and** one at the very back (2 marks).
- The fastest places are at the two sides, with the speed $2U$ (1 mark).

**Revise:** [[fluid-mechanics/11-ideal-and-two-dimensional-flow|Ideal and Two-Dimensional Flow]].

</details>

### (c) The free kick that bends
<!-- q: open id="7c250909" marks="4" -->

A footballer kicks the ball so that it spins, and it bends round the wall. Explain why, with the words circulation, speed and pressure. What is this effect called? Which formula gives the sideways force for each metre of a long spinning cylinder? (4 marks)

<details><summary>Solution</summary>

The spinning ball drags the air round with it, which is a circulation (1 mark). On one side this helps the wind, so the air is fast and the pressure low. On the other side it works against the wind, so the pressure is higher. The ball is pushed towards the fast side (1 mark). It is the **Magnus effect** (1 mark). The formula is $L' = \rho U\Gamma$ (1 mark).

**Revise:** [[fluid-mechanics/11-ideal-and-two-dimensional-flow|Ideal and Two-Dimensional Flow]].

</details>

## Question 4

### (a) A stream in the hills
<!-- q: open id="7a12a5f8" marks="7" -->

A stream gives 0.1 m³/s with a head of 45 m. A Pelton wheel turns the jet right back. Find the speed of the jet, the best speed of the cups, and the power at that speed. (7 marks)

<details><summary>Solution</summary>

**What we know:** $H = 45$ m, $Q = 0.1$ m³/s, $\rho = 1000$ kg/m³. **What we want:** $V = ?$, $U = ?$, $P = ?$

$$\begin{aligned}
V &= \sqrt{2gH} &&\text{put the values in} \\
V &= \sqrt{2 \times 9.81 \times 45} &&\text{multiply the first two} \\
V &= \sqrt{19.62 \times 45} &&\text{multiply} \\
V &= \sqrt{882.9} &&\text{take the square root} \\
V &= \mathbf{29.7 \text{ m/s}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
U &= \dfrac V2 &&\text{put the value in} \\
U &= \dfrac{29.7}{2} &&\text{divide} \\
U &= \mathbf{14.85 \text{ m/s}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
P &= 2\rho Q\,(V - U)\,U &&\text{put the values in} \\
P &= 2 \times 1000 \times 0.1 \times (29.7 - 14.85) \times 14.85 &&\text{subtract in the bracket} \\
P &= 2 \times 1000 \times 0.1 \times 14.85 \times 14.85 &&\text{multiply the first two} \\
P &= 2000 \times 0.1 \times 14.85 \times 14.85 &&\text{multiply the first two} \\
P &= 200 \times 14.85 \times 14.85 &&\text{multiply the first two} \\
P &= 2970 \times 14.85 &&\text{multiply} \\
P &= \mathbf{44{,}105 \text{ W}}
\end{aligned}$$

This earns (3 marks). It is nearly $\rho g Q H = 44{,}145$ W, so the wheel takes everything.

**Revise:** [[fluid-mechanics/14-pumps-and-turbines|Pumps and Turbines]].

</details>

### (b) Three rivers
<!-- q: open id="3ee8d492" marks="4" -->

Choose a turbine for each place, and give a reason: (i) a dam with a head of 100 m, (ii) a wide, slow river with a head of 6 m, (iii) a small stream that falls 500 m. Which one of the three is an impulse turbine? (4 marks)

<details><summary>Solution</summary>

1. Francis: a middle head (1 mark).
2. Kaplan: a low head and a very large flow (1 mark).
3. Pelton: a very high head and a small flow (1 mark).

The Pelton wheel is the impulse turbine. Only the speed of the jet pushes it (1 mark).

**Revise:** [[fluid-mechanics/14-pumps-and-turbines|Pumps and Turbines]].

</details>

### (c) Slower at night
<!-- q: open id="48b533c2" marks="4" -->

A fan takes 6 kW at full speed. At night it runs at 0.7 of that speed. Find the power at night. What part of the power is saved? (4 marks)

<details><summary>Solution</summary>

**What we know:** $P_1 = 6$ kW, $k = 0.7$. **What we want:** $P_2 = ?$, saved $= ?$

$$\begin{aligned}
P_2 &= k^3 P_1 &&\text{put the values in} \\
P_2 &= 0.7^3 \times 6 &&\text{cube} \\
P_2 &= 0.343 \times 6 &&\text{multiply} \\
P_2 &= \mathbf{2.06 \text{ kW}}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
\text{saved} &= 1 - k^3 &&\text{put the cube in} \\
\text{saved} &= 1 - 0.343 &&\text{subtract} \\
\text{saved} &= \mathbf{0.657}
\end{aligned}$$

So about 66% is saved (1 mark).

**Revise:** [[fluid-mechanics/14-pumps-and-turbines|Pumps and Turbines]].

</details>

## Question 5

### (a) How the error falls
<!-- q: open id="f3d5ab5f" marks="5" -->

A program solves the same flow with cells of 4 mm, 2 mm and 1 mm. The error in the speed is 8%, 2% and 0.5%. By what does the error divide when the cells are halved? What error do you expect at 0.5 mm? Is this verification or validation, and why? (5 marks)

<details><summary>Solution</summary>

**What we know:** errors 8, 2 and 0.5%. **What we want:** the factor $f = ?$, the next error $e = ?$

$$\begin{aligned}
f &= \dfrac{e_{\text{coarse}}}{e_{\text{fine}}} &&\text{put the values in} \\
f &= \dfrac{8}{2} &&\text{divide} \\
f &= \mathbf{4}
\end{aligned}$$

This earns (1 mark). The next step, $2 \to 0.5$, gives 4 too.

$$\begin{aligned}
e &= \dfrac{0.5}{f} &&\text{put the factor in} \\
e &= \dfrac{0.5}{4} &&\text{divide} \\
e &= \mathbf{0.125\%}
\end{aligned}$$

This earns (2 marks). It is **verification** (1 mark): it asks whether the equations are solved correctly, and says nothing yet about the real flow (1 mark).

**Revise:** [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]].

</details>

### (b) The price of a finer grid
<!-- q: open id="200e7b8c" marks="6" -->

A 3D flow has 200,000 cells, and one run takes 2 hours. An engineer makes every cell half as wide in all three directions. (i) How many cells are there now? (ii) The time step must be halved too, so that nothing jumps over a cell. How many hours does the new run take, if the time goes with cells times steps? (6 marks)

<details><summary>Solution</summary>

**What we know:** 200,000 cells, 2 h, half the width in 3 directions, half the step. **What we want:** cells $N = ?$, time $t = ?$

$$\begin{aligned}
N &= 2^3 \times \text{old cells} &&\text{put the value in} \\
N &= 2^3 \times 200{,}000 &&\text{cube} \\
N &= 8 \times 200{,}000 &&\text{multiply} \\
N &= \mathbf{1{,}600{,}000}
\end{aligned}$$

This earns (3 marks). There are twice as many steps, so

$$\begin{aligned}
t &= (\text{more cells}) \times (\text{more steps}) \times \text{old time} &&\text{put the values in} \\
t &= 8 \times 2 \times 2 &&\text{multiply the first two} \\
t &= 16 \times 2 &&\text{multiply} \\
t &= \mathbf{32 \text{ h}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]]; [[fluid-mechanics/16-seeing-flow|Seeing Flow]].

</details>

### (c) Before you press "solve"
<!-- q: open id="891bb6e6" marks="4" -->

Give four things that you should decide or check before you believe a result from a flow program. (4 marks)

<details><summary>Solution</summary>

Any four (4 marks): the conditions at the inlet, the outlet and the walls; the size of the cells, above all near the walls; whether the flow is laminar or turbulent, and which turbulence model fits; the units; an estimate by hand; whether the answer changes with a finer grid; a comparison with a measurement.

**Revise:** [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]]; [[continuum-mechanics/17-viscous-fluids-and-navier-stokes|Viscous Fluids and Navier–Stokes]].

</details>

## Question 6

### (a) Between four corners
<!-- q: open id="564ed720" marks="6" -->

At the bottom corners of a cell the speeds are 6 m/s (left) and 10 m/s (right). At the top corners they are 2 m/s (left) and 4 m/s (right). Find the speed at a point that is half of the way across, and a quarter of the way up. (6 marks)

<details><summary>Solution</summary>

**What we know:** bottom 6 and 10, top 2 and 4, $f_x = 0.5$, $f_y = 0.25$. **What we want:** $v = ?$

$$\begin{aligned}
v_{\text{bottom}} &= v_{\text{left}} + f_x\,(v_{\text{right}} - v_{\text{left}}) &&\text{put the values in} \\
v_{\text{bottom}} &= 6 + 0.5 \times (10 - 6) &&\text{subtract} \\
v_{\text{bottom}} &= 6 + 0.5 \times 4 &&\text{multiply} \\
v_{\text{bottom}} &= 6 + 2 &&\text{add} \\
v_{\text{bottom}} &= \mathbf{8 \text{ m/s}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
v_{\text{top}} &= v_{\text{left}} + f_x\,(v_{\text{right}} - v_{\text{left}}) &&\text{put the values in} \\
v_{\text{top}} &= 2 + 0.5 \times (4 - 2) &&\text{subtract} \\
v_{\text{top}} &= 2 + 0.5 \times 2 &&\text{multiply} \\
v_{\text{top}} &= 2 + 1 &&\text{add} \\
v_{\text{top}} &= \mathbf{3 \text{ m/s}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
v &= v_{\text{bottom}} + f_y\,(v_{\text{top}} - v_{\text{bottom}}) &&\text{put the values in} \\
v &= 8 + 0.25 \times (3 - 8) &&\text{subtract} \\
v &= 8 + 0.25 \times (-5) &&\text{multiply} \\
v &= 8 - 1.25 &&\text{subtract} \\
v &= \mathbf{6.75 \text{ m/s}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[fluid-mechanics/16-seeing-flow|Seeing Flow]].

</details>

### (b) The dot that runs away
<!-- q: sketch id="fa5e137f" marks="5" -->

Water turns like a wheel, with $u = -y$ and $v = x$. A dot starts at $(1, 0)$. Draw the circle on which it should stay, and then two steps of Euler's method with $\Delta t = 1$ s. Mark where the dot is after each step. What is wrong, and what is the cure? (5 marks)

<details><summary>Solution</summary>

![A circle of radius 1 and two straight steps. The first goes from (1, 0) to (1, 1), and the second from (1, 1) to (0, 2). Both ends lie outside the circle.](../../fluid-mechanics/images/c569-m2-euler.svg)

**What to check in your drawing:**

- The circle with radius 1 (1 mark).
- The first step goes to $(1, 1)$, because there $u = 0$ and $v = 1$ (1 mark).
- The second step goes to $(0, 2)$, because at $(1, 1)$ we have $u = -1$ and $v = 1$ (1 mark).

Each step goes straight on, so the dot moves further and further out (1 mark). Take small steps, and use the midpoint method: read the speed halfway, and use it for the whole step (1 mark).

**Revise:** [[fluid-mechanics/16-seeing-flow|Seeing Flow]].

</details>

### (c) Colours that lie
<!-- q: open id="ce207bd9" marks="4" -->

Two students draw the pressure round the same wing. One uses the rainbow. The other uses colours from dark to light. Give two faults of the first picture, and two things that must stand beside **every** colour map. (4 marks)

<details><summary>Solution</summary>

The rainbow shows sharp edges where the numbers change smoothly (1 mark). Its brightness goes up and down, so it can't be read in a black-and-white print or by somebody who is colour-blind (1 mark). Beside every map: a colour bar with its numbers (1 mark), and the name and unit of what is drawn (1 mark).

**Revise:** [[fluid-mechanics/16-seeing-flow|Seeing Flow]].

</details>

## About this mock exam

We hold no past paper for LAG-SSG 569, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three LAG-SSG 569 mocks together touch every topic on the course page. The places, the machines and the readings are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ccmas569_mocks.py`.
