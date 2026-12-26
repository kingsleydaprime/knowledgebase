---
id: 1bfb918e-e757-4e2e-a06f-73ba9f5683d2
kind: exam
minutes: 120
choose: 4
---

# SSG 526 Mock Exam 3

A strip of rubber, a turning wheel and oil that heats itself. This paper covers reading index equations, invariants, motion, small strain, stress on a square, energy and boundary conditions. Sit it closed book, on paper, in one go.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Take $g = 9.81$ m/s² and the density of water as 1,000 kg/m³. Start every calculation with the formula, and give the unit. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Write it out in full
<!-- q: open id="9bea1f62" marks="5" -->

Write out in full: (i) $a_ib_i$, (ii) $t_i = \sigma_{ij}n_j$ for $i = 2$. (iii) How many equations does $\sigma_{ij} = C_{ijkl}\varepsilon_{kl}$ stand for, and how many terms are on the right of each? (5 marks)

<details><summary>Solution</summary>

1. (i) $a_1b_1 + a_2b_2 + a_3b_3$ (1 mark).
2. (ii) $t_2 = \sigma_{21}n_1 + \sigma_{22}n_2 + \sigma_{23}n_3$ (2 marks).
3. (iii) $i$ and $j$ are free, so there are $3 \times 3 = \mathbf{9}$ equations (1 mark). $k$ and $l$ are summed, so each has $3 \times 3 = \mathbf{9}$ terms (1 mark).

**Revise:** [[continuum-mechanics/02-index-notation-and-tensors-1|Index Notation and Tensors 1]].

</details>

### (b) The same arrow, new axes
<!-- q: open id="97f5117c" marks="6" -->

In the plane, $\mathbf{v} = (5, 10)$. The axes are turned, so that $Q_{11} = 0.8$, $Q_{12} = 0.6$, $Q_{21} = -0.6$ and $Q_{22} = 0.8$. Find $v'_1$ and $v'_2$, and check that the length is the same. (6 marks)

<details><summary>Solution</summary>

The rule for a vector is $v'_i = Q_{ij}v_j$ (1 mark).

**What we know:** $v_1 = 5$, $v_2 = 10$. **What we want:** $v'_1,\ v'_2 = ?$

$$\begin{aligned}
v'_1 &= Q_{11}v_1 + Q_{12}v_2 &&\text{put the values in} \\
v'_1 &= 0.8 \times 5 + 0.6 \times 10 &&\text{multiply 0.8 by 5} \\
v'_1 &= 4 + 0.6 \times 10 &&\text{multiply} \\
v'_1 &= 4 + 6 &&\text{add} \\
v'_1 &= \mathbf{10}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
v'_2 &= Q_{21}v_1 + Q_{22}v_2 &&\text{put the values in} \\
v'_2 &= (-0.6) \times 5 + 0.8 \times 10 &&\text{multiply -0.6 by 5} \\
v'_2 &= -3 + 0.8 \times 10 &&\text{multiply} \\
v'_2 &= -3 + 8 &&\text{add} \\
v'_2 &= \mathbf{5}
\end{aligned}$$

This earns (2 marks).

**Check:** the length squared is $25 + 100 = 125$ before, and $100 + 25 = 125$ after. It is the same arrow (1 mark).

**Revise:** [[continuum-mechanics/02-index-notation-and-tensors-2|Index Notation and Tensors 2]].

</details>

### (c) A comma means a slope
<!-- q: open id="5a27ce29" marks="4" -->

A velocity is $\mathbf{v} = (x_1^2,\ x_1x_2,\ 3x_3)$. Find the divergence $v_{i,i}$ at the point $(2, 1, 0)$. (4 marks)

<details><summary>Solution</summary>

A comma means "differentiate". The three slopes are $v_{1,1} = 2x_1$, $v_{2,2} = x_1$ and $v_{3,3} = 3$ (2 marks).

**What we know:** $x_1 = 2$. **What we want:** $v_{i,i} = ?$

$$\begin{aligned}
v_{i,i} &= 2x_1 + x_1 + 3 &&\text{put the values in} \\
v_{i,i} &= 2 \times 2 + 2 + 3 &&\text{multiply 2 by 2} \\
v_{i,i} &= 4 + 2 + 3 &&\text{add 2} \\
v_{i,i} &= 6 + 3 &&\text{add} \\
v_{i,i} &= \mathbf{9}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[continuum-mechanics/02-index-notation-and-tensors-3|Index Notation and Tensors 3]].

</details>

## Question 2

### (a) Numbers that don't change
<!-- q: open id="4d0393a7" marks="7" -->

For $\mathbf{T} = \begin{bmatrix} 5 & 2 \\ 2 & 2 \end{bmatrix}$ in the plane, find the trace and the determinant. Then use them to find the two eigenvalues. (7 marks)

<details><summary>Solution</summary>

**What we know:** $T_{11} = 5$, $T_{12} = T_{21} = 2$, $T_{22} = 2$. **What we want:** $\operatorname{tr}\mathbf{T},\ \det\mathbf{T},\ \lambda = ?$

$$\begin{aligned}
\operatorname{tr}\mathbf{T} &= T_{11} + T_{22} &&\text{put the values in} \\
\operatorname{tr}\mathbf{T} &= 5 + 2 &&\text{add} \\
\operatorname{tr}\mathbf{T} &= \mathbf{7}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\det\mathbf{T} &= T_{11}T_{22} - T_{12}T_{21} &&\text{put the values in} \\
\det\mathbf{T} &= 5 \times 2 - 2 \times 2 &&\text{multiply 5 by 2} \\
\det\mathbf{T} &= 10 - 2 \times 2 &&\text{multiply} \\
\det\mathbf{T} &= 10 - 4 &&\text{subtract} \\
\det\mathbf{T} &= \mathbf{6}
\end{aligned}$$

This earns (2 marks).

The eigenvalues solve this equation (1 mark):

$$\begin{aligned}
\lambda^2 - (\operatorname{tr}\mathbf{T})\lambda + \det\mathbf{T} &= 0 &&\text{put the values in} \\
\lambda^2 - 7\lambda + 6 &= 0 &&\text{factorise} \\
(\lambda - 6)(\lambda - 1) &= 0 &&\text{set each bracket to zero} \\
\lambda &= \mathbf{6 \text{ or } 1}
\end{aligned}$$

This earns (3 marks). Check: $6 + 1 = 7$, the trace.

**Revise:** [[continuum-mechanics/02-index-notation-and-tensors-3|Index Notation and Tensors 3]].

</details>

### (b) How many numbers?
<!-- q: open id="0eb7df2a" marks="4" -->

Give the order, and the number of components in three dimensions, of (i) temperature, (ii) velocity, (iii) stress, (iv) the stiffness of a material. (4 marks)

<details><summary>Solution</summary>

1. (i) Order 0, **1** component (1 mark).
2. (ii) Order 1, **3** components (1 mark).
3. (iii) Order 2, **9** components (1 mark).
4. (iv) Order 4, **81** components (1 mark).

Each order multiplies the count by 3.

**Revise:** [[continuum-mechanics/02-index-notation-and-tensors-3|Index Notation and Tensors 3]].

</details>

### (c) Counting what is left
<!-- q: open id="658f3fb3" marks="4" -->

Say what kind of thing each one is, by counting its free indices: (i) $a_ib_j$, (ii) $\sigma_{ij}n_j$, (iii) $\sigma_{ij}\varepsilon_{ij}$, (iv) $\sigma_{ii}$. (4 marks)

<details><summary>Solution</summary>

1. (i) Two free indices: a **second-order tensor** (1 mark).
2. (ii) One free index, $i$: a **vector** (1 mark).
3. (iii) None: a **scalar**, one number (1 mark).
4. (iv) None: a **scalar**, the trace (1 mark).

**Revise:** [[continuum-mechanics/02-index-notation-and-tensors-3|Index Notation and Tensors 3]], [[continuum-mechanics/02-index-notation-and-tensors-2|Index Notation and Tensors 2]].

</details>

## Question 3

A strip of rubber lies along the $X_1$ axis, with one end held at $X_1 = 0$. It is pulled so that $x_1 = X_1(1 + 0.5t)$, with lengths in centimetres and $t$ in seconds.

### (a) Before and after
<!-- q: sketch id="20db708c" marks="5" -->

Draw the reference configuration, and the current configuration at $t = 2$ s, of a strip with $X_1$ from 0 to 6 cm. Mark the particle $X_1 = 4$ in both, and show its displacement. (5 marks)

<details><summary>Solution</summary>

At $t = 2$, $1 + 0.5t = 2$, so every distance from the held end is doubled (1 mark).

![The strip before, from 0 to 6 centimetres, and after, from 0 to 12. The particle at 4 moves to 8, so its displacement is 4](../../continuum-mechanics/images/ssg526-m3-strip.svg)

**What to check in your drawing:**

- The strip goes from 6 cm to 12 cm, and the held end doesn't move (2 marks).
- The particle goes from 4 to 8 cm (1 mark), so its displacement is $u_1 = 4$ cm (1 mark).

**Revise:** [[continuum-mechanics/08-kinematics-of-deformation|Kinematics of Deformation]].

</details>

### (b) One speed, two descriptions
<!-- q: open id="c5e40701" marks="6" -->

For the motion $x_1 = X_1(1 + 0.5t)$, find the velocity in the material (Lagrangian) form, and then in the spatial (Eulerian) form. Show that both give the same answer for $X_1 = 4$ cm at $t = 2$ s. (6 marks)

<details><summary>Solution</summary>

**Material:** keep the particle $X_1$, and differentiate with respect to $t$: $v_1 = 0.5X_1$ (1 mark).

**Spatial:** from the motion, $X_1 = \dfrac{x_1}{1 + 0.5t}$. Put that in: $v_1 = \dfrac{0.5x_1}{1 + 0.5t}$ (2 marks).

**What we know:** $X_1 = 4$ cm, $t = 2$ s. **What we want:** $v_1 = ?$ in both ways.

$$\begin{aligned}
v_1 &= 0.5X_1 &&\text{put the values in} \\
v_1 &= 0.5 \times 4 &&\text{multiply} \\
v_1 &= \mathbf{2 \text{ cm/s}}
\end{aligned}$$

This earns (1 mark).

At $t = 2$ the particle is at $x_1 = 8$ cm.

$$\begin{aligned}
v_1 &= \dfrac{0.5x_1}{1 + 0.5t} &&\text{put the values in} \\
v_1 &= \dfrac{0.5 \times 8}{1 + 0.5 \times 2} &&\text{multiply 0.5 by 8} \\
v_1 &= \frac{4}{1 + 0.5 \times 2} &&\text{multiply 0.5 by 2} \\
v_1 &= \frac{4}{1 + 1} &&\text{add below} \\
v_1 &= \frac{4}{2} &&\text{divide} \\
v_1 &= \mathbf{2 \text{ cm/s}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[continuum-mechanics/08-kinematics-of-deformation|Kinematics of Deformation]].

</details>

### (c) Solids and fluids
<!-- q: open id="c749f83c" marks="4" -->

An engineer follows a bolt in a bridge. Another watches the wind at one weather mast. Which description does each use? In which one is the "convective" term needed, and why? (4 marks)

<details><summary>Solution</summary>

The bolt is **Lagrangian** (1 mark). The mast is **Eulerian** (1 mark). The convective term is needed in the **Eulerian** description (1 mark), because the air passing the mast is always new air, and it brings the values of the place it came from (1 mark).

**Revise:** [[continuum-mechanics/08-kinematics-of-deformation|Kinematics of Deformation]].

</details>

## Question 4

### (a) A very small change of shape
<!-- q: open id="5eb2e020" marks="6" -->

A plate has $u_1 = 0.002x_1 + 0.004x_2$ and $u_2 = 0.001x_1 - 0.003x_2$. Find the small strains $\varepsilon_{11}$, $\varepsilon_{22}$ and $\varepsilon_{12}$. (6 marks)

<details><summary>Solution</summary>

The formula is $\varepsilon_{ij} = \tfrac12(u_{i,j} + u_{j,i})$ (1 mark).

The slopes are $u_{1,1} = 0.002$, $u_{1,2} = 0.004$, $u_{2,1} = 0.001$ and $u_{2,2} = -0.003$ (1 mark).

On the diagonal the two slopes are the same, so $\varepsilon_{11} = \mathbf{0.002}$ and $\varepsilon_{22} = \mathbf{-0.003}$ (2 marks).

**What we want:** $\varepsilon_{12} = ?$

$$\begin{aligned}
\varepsilon_{12} &= \dfrac{u_{1,2} + u_{2,1}}{2} &&\text{put the values in} \\
\varepsilon_{12} &= \dfrac{0.004 + 0.001}{2} &&\text{add on top} \\
\varepsilon_{12} &= \frac{0.005}{2} &&\text{divide} \\
\varepsilon_{12} &= \mathbf{0.0025}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[continuum-mechanics/09-strain-measures|Strain Measures]], [[continuum-mechanics/08-kinematics-of-deformation|Kinematics of Deformation]].

</details>

### (b) A turning wheel
<!-- q: open id="f19440fc" marks="5" -->

The points of a wheel move with $v_1 = -2x_2$ and $v_2 = 2x_1$. Find the vorticity $\omega_3$, the wheel's angular velocity $\Omega$, and $D_{12}$. (5 marks)

<details><summary>Solution</summary>

**What we know:** $\dfrac{\partial v_2}{\partial x_1} = 2$ and $\dfrac{\partial v_1}{\partial x_2} = -2$ per second (1 mark). **What we want:** $\omega_3,\ \Omega,\ D_{12} = ?$

$$\begin{aligned}
\omega_3 &= \dfrac{\partial v_2}{\partial x_1} - \dfrac{\partial v_1}{\partial x_2} &&\text{put the values in} \\
\omega_3 &= 2 - (-2) &&\text{subtract} \\
\omega_3 &= \mathbf{4 \text{ per second}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\Omega &= \dfrac{\omega_3}{2} &&\text{put the values in} \\
\Omega &= \dfrac{4}{2} &&\text{divide} \\
\Omega &= \mathbf{2 \text{ per second}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
D_{12} &= \dfrac{v_{1,2} + v_{2,1}}{2} &&\text{put the values in} \\
D_{12} &= \dfrac{-2 + 2}{2} &&\text{add on top} \\
D_{12} &= \frac{0}{2} &&\text{divide} \\
D_{12} &= \mathbf{0}
\end{aligned}$$

This earns (1 mark).

The wheel turns, and doesn't change shape.

**Revise:** [[continuum-mechanics/08-kinematics-of-deformation|Kinematics of Deformation]].

</details>

### (c) Possible or impossible?
<!-- q: open id="0c4be713" marks="4" -->

Which of these can be the deformation gradient of a real piece of material? (i) $\begin{bmatrix} 1.5 & 0 \\ 0 & 0.8 \end{bmatrix}$, (ii) $\begin{bmatrix} 1 & 0 \\ 0 & -1 \end{bmatrix}$, (iii) $\begin{bmatrix} 1 & 2 \\ 0.5 & 1 \end{bmatrix}$. (4 marks)

<details><summary>Solution</summary>

The determinant $J$ must be greater than 0 (1 mark).

1. (i) $J = 1.2$: **possible** (1 mark).
2. (ii) $J = -1$: **impossible**. It is turned inside out (1 mark).
3. (iii) $1 \times 1$ and $2 \times 0.5$ are equal, so $J = 0$: **impossible**. It is crushed flat (1 mark).

**Revise:** [[continuum-mechanics/08-kinematics-of-deformation|Kinematics of Deformation]].

</details>

## Question 5

### (a) Arrows on a small square
<!-- q: sketch id="d9b27a98" marks="6" -->

Draw a small square of material in the $x_1$–$x_2$ plane, and show $\sigma_{11}$, $\sigma_{22}$, $\sigma_{12}$ and $\sigma_{21}$, all positive, on the right face and the top face. Say what each subscript means. (6 marks)

<details><summary>Solution</summary>

![A small square with arrows. On the right face sigma 11 points right and sigma 21 points up. On the top face sigma 22 points up and sigma 12 points right](../../continuum-mechanics/images/ssg526-m3-element.svg)

**What to check in your drawing:**

- Right face: $\sigma_{11}$ points straight out, and $\sigma_{21}$ points up along the face (2 marks).
- Top face: $\sigma_{22}$ points straight out, and $\sigma_{12}$ points right along the face (2 marks).

In $\sigma_{ij}$, $i$ is the **direction of the force** (1 mark), and $j$ is the **face**, named by its normal (1 mark).

**Revise:** [[continuum-mechanics/11-stress|Stress]].

</details>

### (b) Soil under a building
<!-- q: open id="9951e6c9" marks="5" -->

Under a building, the stresses in the soil are $-20$, $-50$ and $-80$ kPa along the axes, with tension positive and no shear. Find the pressure $p$ and the deviator. (5 marks)

<details><summary>Solution</summary>

**What we know:** $\sigma_{11} = -20$, $\sigma_{22} = -50$, $\sigma_{33} = -80$ kPa. **What we want:** $p,\ s_{11} = ?$

$$\begin{aligned}
p &= -\dfrac{\sigma_{11} + \sigma_{22} + \sigma_{33}}{3} &&\text{put the values in} \\
p &= -\dfrac{(-20) + (-50) + (-80)}{3} &&\text{add -50 on top} \\
p &= -\frac{-70 + (-80)}{3} &&\text{add on top} \\
p &= -\frac{-150}{3} &&\text{divide} \\
p &= \mathbf{50 \text{ kPa}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
s_{11} &= \sigma_{11} + p &&\text{put the values in} \\
s_{11} &= -20 + 50 &&\text{add} \\
s_{11} &= \mathbf{30 \text{ kPa}}
\end{aligned}$$

This earns (1 mark).

In the same way, $s_{22} = \mathbf{0}$ and $s_{33} = \mathbf{-30}$ kPa (1 mark). The pressure squeezes the soil smaller, and the deviator changes its shape (1 mark).

**Revise:** [[continuum-mechanics/11-stress|Stress]].

</details>

### (c) When will it fail?
<!-- q: open id="6c023cf9" marks="4" -->

The principal stresses at a point are 90, 30 and −50 MPa. Find the largest shear stress. Which number matters for cast iron, and which for mild steel? (4 marks)

<details><summary>Solution</summary>

**What we know:** $\sigma_1 = 90$, $\sigma_3 = -50$ MPa. **What we want:** $\tau_{max} = ?$

$$\begin{aligned}
\tau_{max} &= \dfrac{\sigma_1 - \sigma_3}{2} &&\text{put the values in} \\
\tau_{max} &= \dfrac{90 - (-50)}{2} &&\text{subtract on top} \\
\tau_{max} &= \frac{140}{2} &&\text{divide} \\
\tau_{max} &= \mathbf{70 \text{ MPa}}
\end{aligned}$$

This earns (2 marks).

Cast iron is brittle, so the largest pull, **90 MPa**, matters (1 mark). Mild steel is ductile, so the largest shear, **70 MPa**, matters (1 mark).

**Revise:** [[continuum-mechanics/11-stress|Stress]].

</details>

## Question 6

### (a) Oil that heats itself
<!-- q: open id="d4ac7c62" marks="8" -->

Oil 2 mm thick lies between a fixed plate and a plate that moves at 3 m/s. Its viscosity is 0.2 Pa·s, its density is 800 kg/m³ and its specific heat is 2,000 J/(kg·K). No heat escapes. Find how fast the oil warms up. (8 marks)

<details><summary>Solution</summary>

**What we know:** $U = 3$ m/s, $h = 0.002$ m, $\mu = 0.2$ Pa·s, $\rho = 800$ kg/m³, $c = 2{,}000$ J/(kg·K). **What we want:** the shear rate $\dot\gamma = ?$, the shear stress $\sigma_{12} = ?$, the power $w = ?$, the warming rate $\dot T = ?$

$$\begin{aligned}
\dot\gamma &= \dfrac{U}{h} &&\text{put the values in} \\
\dot\gamma &= \dfrac{3}{0.002} &&\text{divide} \\
\dot\gamma &= \mathbf{1{,}500 \text{ per second}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\sigma_{12} &= \mu\dot\gamma &&\text{put the values in} \\
\sigma_{12} &= 0.2 \times 1500 &&\text{multiply} \\
\sigma_{12} &= \mathbf{300 \text{ Pa}}
\end{aligned}$$

This earns (2 marks).

The stresses do work $w = \sigma_{ij}D_{ij}$. The terms 12 and 21 are equal, and each $D$ is half of $\dot\gamma$, so together:

$$\begin{aligned}
w &= \sigma_{12}\dot\gamma &&\text{put the values in} \\
w &= 300 \times 1500 &&\text{multiply} \\
w &= \mathbf{450{,}000 \text{ W/m³}}
\end{aligned}$$

This earns (2 marks).

All of that work becomes heat, so $\rho c\dot T = w$:

$$\begin{aligned}
\dot T &= \dfrac{w}{\rho c} &&\text{put the values in} \\
\dot T &= \dfrac{450000}{800 \times 2000} &&\text{multiply below} \\
\dot T &= \frac{450000}{1{,}600{,}000} &&\text{divide} \\
\dot T &\approx \mathbf{0.28 \text{ °C per second}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[continuum-mechanics/12-conservation-laws|Conservation Laws]].

</details>

### (b) One equation, many materials
<!-- q: open id="7ae17eaf" marks="3" -->

In $\sigma_{ij,j} + \rho b_i = \rho\dfrac{Dv_i}{Dt}$, what famous equations do you get when (i) nothing accelerates, (ii) $\boldsymbol\sigma$ is that of a Newtonian fluid, (iii) $\boldsymbol\sigma = -p\mathbf{I}$? (3 marks)

<details><summary>Solution</summary>

1. (i) The equations of **static equilibrium** (1 mark).
2. (ii) The **Navier–Stokes** equations (1 mark).
3. (iii) **Euler's** equations, for a fluid with no viscosity (1 mark).

**Revise:** [[continuum-mechanics/12-conservation-laws|Conservation Laws]].

</details>

### (c) What happens at the edges?
<!-- q: open id="05d6b1ae" marks="4" -->

A shelf is fixed to a wall at one end, and books press down on its top. Name the kind of boundary condition at each place, and say what is known there. What more do you need if the shelf shakes? (4 marks)

<details><summary>Solution</summary>

- At the wall, the **displacement** is known: it is zero. This is a **Dirichlet** (essential) condition (1 mark).
- On top, the **traction** is known: the weight of the books on each square metre. This is a **Neumann** (natural) condition (1 mark).

If it shakes, time matters. You also need the **initial conditions**: where every point is, and how fast it moves, at the start (2 marks).

**Revise:** [[continuum-mechanics/12-conservation-laws|Conservation Laws]].

</details>

## About this mock exam

We hold no past paper for SSG 526, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three SSG 526 mocks together touch every topic on the course page. Every number is worked out, and every picture drawn, by `scripts/diagrams/ssg526_mocks.py`.
