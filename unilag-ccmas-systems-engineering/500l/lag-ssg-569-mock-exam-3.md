---
id: c53cd957-e9cd-4f6d-a144-7ac304bba287
kind: exam
minutes: 120
choose: 4
---

# LAG-SSG 569 Mock Exam 3

This paper covers a bend in a pipe, a drop from a sneeze, a tower in a storm, the triangle of an impeller, a crash in 25,000 steps, and whirls in slow motion. Sit it closed book, on paper, in one go. You need a calculator and a ruler.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

Take $g = 9.81$ m/s². Water has $\rho = 1000$ kg/m³ and $\rho g = 9810$ N/m³. Air has $\rho = 1.2$ kg/m³.

## Question 1

### (a) Water in a bend
<!-- q: open id="53de4f56" marks="6" -->

Water flows at 5 m/s through a pipe with an area of 0.004 m². A bend turns it from the $x$ direction to the $y$ direction, and its speed stays the same. Leave out the pressure and the weight. Find the force of the water on the bend along $x$ and along $y$, and the size of the whole force. (6 marks)

<details><summary>Solution</summary>

**What we know:** $V = 5$ m/s, $A = 0.004$ m², $\rho = 1000$ kg/m³. **What we want:** $\dot m = ?$, $F_x = ?$, $F_y = ?$, $F = ?$

$$\begin{aligned}
\dot m &= \rho A V &&\text{put the values in} \\
\dot m &= 1000 \times 0.004 \times 5 &&\text{multiply the first two} \\
\dot m &= 4 \times 5 &&\text{multiply} \\
\dot m &= \mathbf{20 \text{ kg/s}}
\end{aligned}$$

This earns (1 mark). The force on the bend is minus the force on the water:

$$\begin{aligned}
F_x &= \dot m\,(v_{\text{in}} - v_{\text{out}}) &&\text{put the $x$ parts in} \\
F_x &= 20 \times (5 - 0) &&\text{subtract} \\
F_x &= 20 \times 5 &&\text{multiply} \\
F_x &= \mathbf{100 \text{ N}}
\end{aligned}$$

$$\begin{aligned}
F_y &= \dot m\,(v_{\text{in}} - v_{\text{out}}) &&\text{put the $y$ parts in} \\
F_y &= 20 \times (0 - 5) &&\text{subtract} \\
F_y &= 20 \times (-5) &&\text{multiply} \\
F_y &= \mathbf{-100 \text{ N}}
\end{aligned}$$

Those earn (3 marks).

$$\begin{aligned}
F &= \sqrt{F_x^2 + F_y^2} &&\text{put the values in} \\
F &= \sqrt{100^2 + (-100)^2} &&\text{square the first} \\
F &= \sqrt{10{,}000 + (-100)^2} &&\text{square the second} \\
F &= \sqrt{10{,}000 + 10{,}000} &&\text{add} \\
F &= \sqrt{20{,}000} &&\text{take the square root} \\
F &= \mathbf{141 \text{ N}}
\end{aligned}$$

This earns (2 marks). So the bend is pushed outwards, and the pipe needs a strong clamp there.

**Revise:** [[continuum-mechanics/20-conservation-laws-for-a-control-volume|Conservation Laws for a Control Volume]].

</details>

### (b) A pipe that splits
<!-- q: open id="cbfdf68c" marks="5" -->

Water comes through a pipe at 0.05 m³/s. The pipe splits in two. The first branch carries 0.02 m³/s, and the second has an area of 0.01 m². Find the flow and the speed in the second branch. (5 marks)

<details><summary>Solution</summary>

**What we know:** $Q = 0.05$ m³/s, $Q_1 = 0.02$ m³/s, $A_2 = 0.01$ m². **What we want:** $Q_2 = ?$, $V_2 = ?$

$$\begin{aligned}
Q &= Q_1 + Q_2 &&\text{put the values in} \\
0.05 &= 0.02 + Q_2 &&\text{take 0.02 from both sides} \\
Q_2 &= \mathbf{0.03 \text{ m}^3\text{/s}}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
V_2 &= \dfrac{Q_2}{A_2} &&\text{put the values in} \\
V_2 &= \dfrac{0.03}{0.01} &&\text{divide} \\
V_2 &= \mathbf{3 \text{ m/s}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[continuum-mechanics/20-conservation-laws-for-a-control-volume|Conservation Laws for a Control Volume]].

</details>

### (c) Steady, but faster
<!-- q: open id="4002d366" marks="4" -->

"The flow in this nozzle is steady, so the water can't speed up." Correct this sentence. When must you keep the build-up term in the balance of mass? Give an example. (4 marks)

<details><summary>Solution</summary>

Steady means that nothing changes **at a fixed place** (1 mark). The water itself does speed up, because it moves to a place where the nozzle is narrower (1 mark). Keep the build-up term when the amount inside the box changes (1 mark), for example when a tank fills or empties (1 mark).

**Revise:** [[continuum-mechanics/20-conservation-laws-for-a-control-volume|Conservation Laws for a Control Volume]]; [[continuum-mechanics/17-viscous-fluids-and-navier-stokes|Viscous Fluids and Navier–Stokes]].

</details>

## Question 2

### (a) A drop from a sneeze
<!-- q: open id="9bd176be" marks="6" -->

A tiny drop of water has a radius of $2 \times 10^{-5}$ m. It falls in still air with $\mu = 1.8 \times 10^{-5}$ Pa·s, and $V = \dfrac{2R^2\rho g}{9\mu}$. Find its speed. How long does it stay in the air, if it starts 1.5 m above the floor? (6 marks)

<details><summary>Solution</summary>

**What we know:** $R = 2 \times 10^{-5}$ m, $\rho g = 9810$ N/m³, $\mu = 1.8 \times 10^{-5}$ Pa·s, height 1.5 m. **What we want:** $V = ?$, $t = ?$

$$\begin{aligned}
V &= \dfrac{2R^2\rho g}{9\mu} &&\text{put the values in} \\
V &= \dfrac{2 \times (2 \times 10^{-5})^2 \times 9810}{9 \times 1.8 \times 10^{-5}} &&\text{square} \\
V &= \dfrac{2 \times 4 \times 10^{-10} \times 9810}{9 \times 1.8 \times 10^{-5}} &&\text{multiply the first two} \\
V &= \dfrac{8 \times 10^{-10} \times 9810}{9 \times 1.8 \times 10^{-5}} &&\text{multiply on top} \\
V &= \dfrac{7.85 \times 10^{-6}}{9 \times 1.8 \times 10^{-5}} &&\text{multiply below} \\
V &= \dfrac{7.85 \times 10^{-6}}{1.62 \times 10^{-4}} &&\text{divide} \\
V &= \mathbf{0.0484 \text{ m/s}}
\end{aligned}$$

This earns (4 marks).

$$\begin{aligned}
t &= \dfrac{\text{height}}{V} &&\text{put the values in} \\
t &= \dfrac{1.5}{0.0484} &&\text{divide} \\
t &= \mathbf{31 \text{ s}}
\end{aligned}$$

This earns (2 marks). A smaller drop hangs far longer, because the speed goes with $R^2$.

**Revise:** [[continuum-mechanics/17-viscous-fluids-and-navier-stokes|Viscous Fluids and Navier–Stokes]].

</details>

### (b) Two pipes, two shapes
<!-- q: sketch id="796284ca" marks="5" -->

Draw a pipe with a smooth (laminar) flow, and show with arrows how fast the water goes from one wall to the other. Under it, draw the same for a turbulent flow. Say what the speed is **at** the wall, and what we call this rule. (5 marks)

<details><summary>Solution</summary>

![Two pipes. In the laminar pipe the ends of the arrows make a parabola. In the turbulent pipe the arrows are nearly equal in the middle and drop to zero close to the walls.](../../fluid-mechanics/images/c569-m3-profiles.svg)

**What to check in your drawing:**

- Laminar: a parabola, with the longest arrow in the middle (2 marks).
- Turbulent: flat in the middle, and a steep fall close to the walls (1 mark).
- In both pipes the arrows shrink to zero at the wall (1 mark).

At the wall the speed is zero. This is the **no-slip condition** (1 mark).

**Revise:** [[continuum-mechanics/17-viscous-fluids-and-navier-stokes|Viscous Fluids and Navier–Stokes]].

</details>

### (c) Which turbulence model?
<!-- q: open id="f24d66a9" marks="4" -->

Explain in one sentence each what RANS, LES and DNS do with the eddies. Which one would a car company use every day, and why? (4 marks)

<details><summary>Solution</summary>

- **RANS**: it calculates only the average flow, and models all the eddies (1 mark).
- **LES**: it calculates the large eddies, and models the small ones (1 mark).
- **DNS**: it calculates every eddy, down to the smallest (1 mark).

Every day: RANS, because it is by far the cheapest, and good enough to compare two shapes (1 mark).

**Revise:** [[continuum-mechanics/17-viscous-fluids-and-navier-stokes|Viscous Fluids and Navier–Stokes]].

</details>

## Question 3

### (a) A storm and a round tower
<!-- q: open id="ff99dce9" marks="6" -->

Wind blows at 15 m/s past a tall round tower. Use ideal flow. Find the speed of the air at the side of the tower ($\theta = 90°$), the pressure there compared with the free air, and the force that pulls on a window of 3 m² at that place. (6 marks)

<details><summary>Solution</summary>

**What we know:** $U = 15$ m/s, $\rho = 1.2$ kg/m³, $\theta = 90°$, $A = 3$ m². **What we want:** $v = ?$, $p - p_\infty = ?$, $F = ?$

$$\begin{aligned}
v &= 2U\sin\theta &&\text{put the values in} \\
v &= 2 \times 15 \times \sin 90° &&\text{find the sine} \\
v &= 2 \times 15 \times 1 &&\text{multiply the first two} \\
v &= 30 \times 1 &&\text{multiply} \\
v &= \mathbf{30 \text{ m/s}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
p - p_\infty &= \tfrac12\rho\,(U^2 - v^2) &&\text{put the values in} \\
p - p_\infty &= 0.5 \times 1.2 \times (15^2 - 30^2) &&\text{square the first} \\
p - p_\infty &= 0.5 \times 1.2 \times (225 - 30^2) &&\text{square the second} \\
p - p_\infty &= 0.5 \times 1.2 \times (225 - 900) &&\text{subtract in the bracket} \\
p - p_\infty &= 0.5 \times 1.2 \times (-675) &&\text{multiply the first two} \\
p - p_\infty &= 0.6 \times (-675) &&\text{multiply} \\
p - p_\infty &= \mathbf{-405 \text{ Pa}}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
F &= (p_\infty - p)\,A &&\text{put the values in} \\
F &= 405 \times 3 &&\text{multiply} \\
F &= \mathbf{1215 \text{ N}}
\end{aligned}$$

It pulls outwards (1 mark).

**Revise:** [[fluid-mechanics/11-ideal-and-two-dimensional-flow|Ideal and Two-Dimensional Flow]].

</details>

### (b) Find what is missing
<!-- q: open id="c26b273d" marks="5" -->

A flow of water has $u = 5x$ and $v = ky$. Find $k$, so that no piece of water changes its volume. Then show that $\psi = 5xy$ is the stream function of this flow. (5 marks)

<details><summary>Solution</summary>

**What we know:** $u = 5x$, $v = ky$, the divergence is 0. **What we want:** $k = ?$

$$\begin{aligned}
\dfrac{\partial u}{\partial x} + \dfrac{\partial v}{\partial y} &= 0 &&\text{differentiate $5x$} \\
5 + \dfrac{\partial v}{\partial y} &= 0 &&\text{differentiate $ky$} \\
5 + k &= 0 &&\text{take 5 from both sides} \\
k &= \mathbf{-5}
\end{aligned}$$

This earns (3 marks). Now test $\psi = 5xy$. Differentiate with $x$ held still: $\dfrac{\partial\psi}{\partial y} = 5x$, which is $u$ (1 mark). Differentiate with $y$ held still, and put a minus: $-\dfrac{\partial\psi}{\partial x} = -5y$, which is $v$ (1 mark).

**Revise:** [[fluid-mechanics/11-ideal-and-two-dimensional-flow|Ideal and Two-Dimensional Flow]].

</details>

### (c) The net under a dam
<!-- q: open id="7a8878f3" marks="4" -->

What is a flow net? At which angle do its lines cross? What do small cells tell you? Why can engineers use ideal flow under a dam, where the water creeps through sand full of friction? (4 marks)

<details><summary>Solution</summary>

A flow net is a drawing of the streamlines together with the lines of equal potential (1 mark). They cross at right angles (1 mark). Where the cells are small, the water is fast (1 mark). In sand the friction makes the water run straight down the slope of the water level, so that slope plays the part of the potential, and the same equation holds (1 mark).

**Revise:** [[fluid-mechanics/11-ideal-and-two-dimensional-flow|Ideal and Two-Dimensional Flow]].

</details>

## Question 4

### (a) The head of an impeller
<!-- q: open id="3192fe04" marks="6" -->

An impeller with a radius of 0.09 m turns at 200 rad/s. The water leaves outwards at 4 m/s, and the blade angle is 45°. It comes in without turning. Find $U$, the part of the speed along the turning, and the ideal head. ($\tan 45° = 1$) (6 marks)

<details><summary>Solution</summary>

**What we know:** $r = 0.09$ m, $\omega = 200$ rad/s, $V_r = 4$ m/s, $\beta = 45°$. **What we want:** $U = ?$, $V_t = ?$, $H = ?$

$$\begin{aligned}
U &= \omega r &&\text{put the values in} \\
U &= 200 \times 0.09 &&\text{multiply} \\
U &= \mathbf{18 \text{ m/s}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
V_t &= U - \dfrac{V_r}{\tan\beta} &&\text{put the values in} \\
V_t &= 18 - \dfrac{4}{1} &&\text{divide} \\
V_t &= 18 - 4 &&\text{subtract} \\
V_t &= \mathbf{14 \text{ m/s}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
H &= \dfrac{U V_t}{g} &&\text{put the values in} \\
H &= \dfrac{18 \times 14}{9.81} &&\text{multiply on top} \\
H &= \dfrac{252}{9.81} &&\text{divide} \\
H &= \mathbf{25.7 \text{ m}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[fluid-mechanics/14-pumps-and-turbines|Pumps and Turbines]].

</details>

### (b) The three arrows
<!-- q: sketch id="0096dae5" marks="5" -->

Draw the velocity triangle for the outlet of part (a), and label $U$, $W$ and $V$. Mark the 45°, the 4 m/s and the 14 m/s. Say in words what each of the three speeds is. (5 marks)

<details><summary>Solution</summary>

![A triangle with U = 18 along the bottom, W going back from its tip at 45 degrees, and V from the start of U to the end of W. The height is 4 and the part along the turning is 14.](../../fluid-mechanics/images/c569-m3-triangle.svg)

**What to check in your drawing:**

- $U$ and $W$ join tip to tail, and $V$ closes the triangle (1 mark).
- The 45° stands between $W$ and $U$, and $W$ points backwards (1 mark).
- The height is 4, and the part of $V$ along $U$ is 14 (1 mark).

$U$ is the speed of the blade, and $W$ is the speed of the water along the blade (1 mark). $V$ is the speed of the water that you see from outside (1 mark).

**Revise:** [[fluid-mechanics/14-pumps-and-turbines|Pumps and Turbines]].

</details>

### (c) May the pump stand there?
<!-- q: open id="e95633ce" marks="4" -->

The air can push water up by 9.9 m, after the vapour pressure is taken away. A pump stands 3 m above a pond, and friction in the suction pipe takes 1.2 m. The maker says that the pump needs 4 m. Find the NPSH that the place gives. Is it enough? (4 marks)

<details><summary>Solution</summary>

**What we know:** 9.9 m to use, $z = 3$ m, $h_f = 1.2$ m, needed 4 m. **What we want:** $\text{NPSH} = ?$

$$\begin{aligned}
\text{NPSH} &= \dfrac{p_{\text{atm}} - p_v}{\rho g} - z - h_f &&\text{put the values in} \\
\text{NPSH} &= 9.9 - 3 - 1.2 &&\text{take away 3} \\
\text{NPSH} &= 6.9 - 1.2 &&\text{subtract} \\
\text{NPSH} &= \mathbf{5.7 \text{ m}}
\end{aligned}$$

This earns (3 marks). It is more than 4 m, with 1.7 m to spare, so the pump may stand there (1 mark).

**Revise:** [[fluid-mechanics/14-pumps-and-turbines|Pumps and Turbines]].

</details>

## Question 5

### (a) Two springs in a row
<!-- q: open id="bc02ac79" marks="6" -->

Two elements in a row have the stiffnesses 300 N/mm and 600 N/mm. The left end is fixed, and the right end is pulled with 180 N. Write the matrix equation for the two nodes that can move. Solve it. (6 marks)

<details><summary>Solution</summary>

**What we know:** $k_1 = 300$ N/mm, $k_2 = 600$ N/mm, $F = 180$ N. **What we want:** $u_1 = ?$, $u_2 = ?$

$$\begin{bmatrix} 900 & -600 \\ -600 & 600 \end{bmatrix}\begin{bmatrix} u_1 \\ u_2 \end{bmatrix} = \begin{bmatrix} 0 \\ 180 \end{bmatrix}$$

This earns (2 marks). Add the two rows:

$$\begin{aligned}
300\,u_1 &= 180 &&\text{divide both sides by 300} \\
u_1 &= \mathbf{0.6 \text{ mm}}
\end{aligned}$$

This earns (2 marks). Put it into the second row:

$$\begin{aligned}
-600\,u_1 + 600\,u_2 &= 180 &&\text{put $u_1 = 0.6$ in} \\
-600 \times 0.6 + 600\,u_2 &= 180 &&\text{multiply} \\
-360 + 600\,u_2 &= 180 &&\text{add 360 to both sides} \\
600\,u_2 &= 540 &&\text{divide both sides by 600} \\
u_2 &= \mathbf{0.9 \text{ mm}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]].

</details>

### (b) How many steps for a crash?
<!-- q: open id="a58ab9eb" marks="5" -->

A crash lasts 0.02 s. Waves run through the steel at 5,000 m/s, and the smallest element is 4 mm wide. Find the longest safe time step, and the number of steps. A colleague then adds one element of 1 mm. What happens to the number of steps? (5 marks)

<details><summary>Solution</summary>

**What we know:** 0.02 s, $c = 5000$ m/s, $L_{\min} = 0.004$ m. **What we want:** $\Delta t = ?$, steps $n = ?$

$$\begin{aligned}
\Delta t &= \dfrac{L_{\min}}{c} &&\text{put the values in} \\
\Delta t &= \dfrac{0.004}{5000} &&\text{divide} \\
\Delta t &= \mathbf{0.0000008 \text{ s}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
n &= \dfrac{\text{time}}{\Delta t} &&\text{put the values in} \\
n &= \dfrac{0.02}{0.0000008} &&\text{divide} \\
n &= \mathbf{25{,}000}
\end{aligned}$$

This earns (2 marks). The smallest element is now four times narrower, so the step is four times shorter, and the run needs 100,000 steps (1 mark).

**Revise:** [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]].

</details>

### (c) The prettiest picture in the meeting
<!-- q: open id="e2a1eb24" marks="4" -->

A salesman shows a colourful flow picture and says: "It converged, so it is right." What does "converged" prove, and what doesn't it prove? What would you ask to see? (4 marks)

<details><summary>Solution</summary>

It shows that the program found a steady answer to **its** equations on **its** grid (1 mark). It doesn't show that the grid is fine enough (1 mark), nor that the equations, the turbulence model and the conditions at the walls fit the real flow (1 mark). Ask for a run on a finer grid, and for a comparison with a measurement (1 mark).

**Revise:** [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]]; [[fluid-mechanics/16-seeing-flow|Seeing Flow]].

</details>

## Question 6

### (a) Whirls in slow motion
<!-- q: open id="06564f56" marks="6" -->

Whirls leave a bridge pillar, one pair every 0.4 s. A film must show this ten times slower, at 25 pictures a second. The cells are 0.02 m wide, and the fastest water moves at 10 m/s. For one pair of whirls, find the number of pictures, the real time between two pictures, the longest time step, and the steps for each picture. (6 marks)

<details><summary>Solution</summary>

**What we know:** 0.4 s, 10 times slower, 25 pictures/s, $\Delta x = 0.02$ m, $u_{\max} = 10$ m/s. **What we want:** $n = ?$, $T = ?$, $\Delta t = ?$, $k = ?$

$$\begin{aligned}
n &= \text{real time} \times \text{slowing} \times \text{pictures a second} &&\text{put the values in} \\
n &= 0.4 \times 10 \times 25 &&\text{multiply the first two} \\
n &= 4 \times 25 &&\text{multiply} \\
n &= \mathbf{100}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
T &= \dfrac{\text{real time}}{n} &&\text{put the values in} \\
T &= \dfrac{0.4}{100} &&\text{divide} \\
T &= \mathbf{0.004 \text{ s}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\Delta t &= \dfrac{\Delta x}{u_{\max}} &&\text{put the values in} \\
\Delta t &= \dfrac{0.02}{10} &&\text{divide} \\
\Delta t &= \mathbf{0.002 \text{ s}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
k &= \dfrac{T}{\Delta t} &&\text{put the values in} \\
k &= \dfrac{0.004}{0.002} &&\text{divide} \\
k &= \mathbf{2}
\end{aligned}$$

This earns (1 mark).

**Revise:** [[fluid-mechanics/16-seeing-flow|Seeing Flow]]; [[continuum-mechanics/19-computational-methods-and-fem|Computational Methods and FEM]].

</details>

### (b) What does this picture show?
<!-- q: open id="1ef8cdd6" marks="5" -->

Name the line that each picture shows: (i) dye from a fixed needle, (ii) one floating lamp on a river at night, photographed with the camera left open, (iii) a row of small bubbles that a wire let go all at once, (iv) a line drawn along the arrows of a computer picture. When are three of these lines the same? (5 marks)

<details><summary>Solution</summary>

1. A streakline (1 mark).
2. A pathline (1 mark).
3. A timeline (1 mark).
4. A streamline (1 mark).

The first, the second and the fourth are the same when the flow is steady (1 mark).

**Revise:** [[fluid-mechanics/16-seeing-flow|Seeing Flow]].

</details>

### (c) Trust it or not?
<!-- q: open id="e018192b" marks="4" -->

A virtual wind tunnel gives a force of 1.26 N on a model. The real wind tunnel gives 1.20 N. Find the error in per cent. The class accepts 8%. Is this a verification or a validation? (4 marks)

<details><summary>Solution</summary>

**What we know:** model 1.26 N, real 1.20 N. **What we want:** $e = ?$

$$\begin{aligned}
e &= \dfrac{\text{model} - \text{real}}{\text{real}} \times 100 &&\text{put the values in} \\
e &= \dfrac{1.26 - 1.20}{1.20} \times 100 &&\text{subtract} \\
e &= \dfrac{0.06}{1.20} \times 100 &&\text{divide} \\
e &= 0.05 \times 100 &&\text{multiply} \\
e &= \mathbf{5\%}
\end{aligned}$$

This earns (2 marks). It is less than 8%, so the class accepts it (1 mark). It is a **validation**, because it compares with the real thing (1 mark).

**Revise:** [[fluid-mechanics/16-seeing-flow|Seeing Flow]].

</details>

## About this mock exam

We hold no past paper for LAG-SSG 569, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three LAG-SSG 569 mocks together touch every topic on the course page. The places, the machines and the readings are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ccmas569_mocks.py`.
