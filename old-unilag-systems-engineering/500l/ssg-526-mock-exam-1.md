---
id: f51c5fe5-dbf5-47e0-9486-7acfdfb62c76
kind: exam
minutes: 120
choose: 4
---

# SSG 526 Mock Exam 1

A thermometer in a river, a block of rubber and a borehole. This paper covers index notation, turning the axes, the two descriptions, the deformation gradient, traction and the balance laws. Sit it closed book, on paper, in one go.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Take $g = 9.81$ m/s² and the density of water as 1,000 kg/m³. Start every calculation with the formula, and give the unit. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Legal or not?
<!-- q: open id="2ea96bf3" marks="6" -->

Say whether each equation is allowed. For the legal one, name the free index and the dummy index. For the others, give the reason. (i) $c_i = A_{ij}b_j$, (ii) $d_i = A_{ij}b_i$, (iii) $e = a_ib_ic_i$. (6 marks)

<details><summary>Solution</summary>

1. (i) **Allowed.** $i$ is free, and it appears once on each side. $j$ is the dummy, because it appears twice and is summed (2 marks).
2. (ii) **Not allowed.** On the right, $i$ is summed and $j$ is free. On the left, $i$ is free. They don't match (2 marks).
3. (iii) **Not allowed.** $i$ appears three times in one term (2 marks).

**Revise:** [[continuum-mechanics/02-index-notation-and-tensors-1|Index Notation and Tensors 1]].

</details>

### (b) From letters to numbers
<!-- q: open id="9283ea3a" marks="5" -->

In the plane, $\mathbf{A} = \begin{bmatrix} 2 & 1 \\ 3 & 4 \end{bmatrix}$ and $\mathbf{b} = (5, 2)$. Find both components of $c_i = A_{ij}b_j$. (5 marks)

<details><summary>Solution</summary>

**What we know:** $A_{11} = 2$, $A_{12} = 1$, $A_{21} = 3$, $A_{22} = 4$, $b_1 = 5$, $b_2 = 2$. **What we want:** $c_1,\ c_2 = ?$

The index $j$ appears twice, so add over $j$ (1 mark).

$$\begin{aligned}
c_1 &= A_{11}b_1 + A_{12}b_2 &&\text{put the values in} \\
c_1 &= 2 \times 5 + 1 \times 2 &&\text{multiply 2 by 5} \\
c_1 &= 10 + 1 \times 2 &&\text{multiply} \\
c_1 &= 10 + 2 &&\text{add} \\
c_1 &= \mathbf{12}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
c_2 &= A_{21}b_1 + A_{22}b_2 &&\text{put the values in} \\
c_2 &= 3 \times 5 + 4 \times 2 &&\text{multiply 3 by 5} \\
c_2 &= 15 + 4 \times 2 &&\text{multiply} \\
c_2 &= 15 + 8 &&\text{add} \\
c_2 &= \mathbf{23}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[continuum-mechanics/02-index-notation-and-tensors-1|Index Notation and Tensors 1]].

</details>

### (c) Two special symbols
<!-- q: open id="36e038db" marks="4" -->

Give the value of (i) $\delta_{ii}$, (ii) $\epsilon_{213}$, (iii) $\epsilon_{112}$. Then simplify (iv) $\delta_{ij}a_j$. (4 marks)

<details><summary>Solution</summary>

1. (i) $\delta_{11} + \delta_{22} + \delta_{33} = \mathbf{3}$ (1 mark).
2. (ii) One swap away from 123, so $\mathbf{-1}$ (1 mark).
3. (iii) A repeated number, so $\mathbf{0}$ (1 mark).
4. (iv) $\mathbf{a_i}$. The delta renames $j$ to $i$ (1 mark).

**Revise:** [[continuum-mechanics/02-index-notation-and-tensors-1|Index Notation and Tensors 1]].

</details>

## Question 2

### (a) The same pull, seen at 30°
<!-- q: open id="8bbf2d6b" marks="7" -->

A sheet is pulled along $x_1$, so $\sigma_{11} = 80$ MPa and the other components are zero. The axes are turned by 30°, so $Q_{11} = 0.8660$, $Q_{12} = 0.5$, $Q_{21} = -0.5$ and $Q_{22} = 0.8660$. Find $\sigma'_{11}$ and $\sigma'_{12}$. (7 marks)

<details><summary>Solution</summary>

The rule for a second-order tensor is $\sigma'_{ij} = Q_{ik}Q_{jl}\,\sigma_{kl}$ (1 mark). Only $\sigma_{11}$ isn't zero, so only the term with $k = l = 1$ is left (1 mark).

**What we know:** $\sigma_{11} = 80$ MPa, $Q_{11} = 0.8660$, $Q_{21} = -0.5$. **What we want:** $\sigma'_{11},\ \sigma'_{12} = ?$

$$\begin{aligned}
\sigma'_{11} &= Q_{11}Q_{11}\,\sigma_{11} &&\text{put the values in} \\
\sigma'_{11} &= 0.8660 \times 0.8660 \times 80 &&\text{multiply 0.8660 by 0.8660} \\
\sigma'_{11} &= 0.749956 \times 80 &&\text{multiply} \\
\sigma'_{11} &\approx \mathbf{60.0 \text{ MPa}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\sigma'_{12} &= Q_{11}Q_{21}\,\sigma_{11} &&\text{put the values in} \\
\sigma'_{12} &= 0.8660 \times (-0.5) \times 80 &&\text{multiply 0.8660 by -0.5} \\
\sigma'_{12} &= (-0.433) \times 80 &&\text{multiply} \\
\sigma'_{12} &\approx \mathbf{-34.6 \text{ MPa}}
\end{aligned}$$

This earns (2 marks).

A shear has appeared, although the sheet hasn't changed. Only the axes have (1 mark).

**Revise:** [[continuum-mechanics/02-index-notation-and-tensors-3|Index Notation and Tensors 3]].

</details>

### (b) Is a table a tensor?
<!-- q: open id="73415619" marks="4" -->

What makes a table of numbers a tensor? Is a table of your marks in 3 subjects over 3 terms a tensor? (4 marks)

<details><summary>Solution</summary>

> **A tensor is a quantity whose components change by a fixed rule when the axes are turned.**

That earns (2 marks). The marks table is **not** a tensor (1 mark). Turning the axes means nothing to it, so there is no rule for it to follow (1 mark).

**Revise:** [[continuum-mechanics/02-index-notation-and-tensors-3|Index Notation and Tensors 3]].

</details>

### (c) Even and odd
<!-- q: open id="1c6ec5cb" marks="4" -->

Split $\mathbf{A} = \begin{bmatrix} 4 & 7 \\ 1 & 2 \end{bmatrix}$ into a symmetric part and an antisymmetric part. (4 marks)

<details><summary>Solution</summary>

**What we know:** $A_{12} = 7$, $A_{21} = 1$. **What we want:** $S_{12},\ W_{12} = ?$

$$\begin{aligned}
S_{12} &= \dfrac{A_{12} + A_{21}}{2} &&\text{put the values in} \\
S_{12} &= \dfrac{7 + 1}{2} &&\text{add on top} \\
S_{12} &= \frac{8}{2} &&\text{divide} \\
S_{12} &= \mathbf{4}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
W_{12} &= \dfrac{A_{12} - A_{21}}{2} &&\text{put the values in} \\
W_{12} &= \dfrac{7 - 1}{2} &&\text{subtract on top} \\
W_{12} &= \frac{6}{2} &&\text{divide} \\
W_{12} &= \mathbf{3}
\end{aligned}$$

This earns (1 mark).

The diagonal belongs to the symmetric part:

$$\mathbf{S} = \begin{bmatrix} 4 & 4 \\ 4 & 2 \end{bmatrix} \qquad \mathbf{W} = \begin{bmatrix} 0 & 3 \\ -3 & 0 \end{bmatrix}$$

The two matrices earn (2 marks). Added together, they give $\mathbf{A}$ back.

**Revise:** [[continuum-mechanics/02-index-notation-and-tensors-3|Index Notation and Tensors 3]].

</details>

## Question 3

### (a) Two ways to watch a river
<!-- q: sketch id="1994dc79" marks="6" -->

Draw one picture that shows the Lagrangian (material) way and the Eulerian (spatial) way of watching a river. Then say which one suits a solid, which one suits a fluid, and why. (6 marks)

<details><summary>Solution</summary>

![Two people watch a river. One rides in a canoe and follows the same water. The other stands on a bridge and watches one fixed place](../../continuum-mechanics/images/ssg526-m1-watch.svg)

**What to check in your drawing:**

- The Lagrangian watcher **moves with** one piece of water (2 marks).
- The Eulerian watcher **stays at** one place, and different water passes (2 marks).

**Lagrangian** suits a solid, because we can name each piece and remember where it started (1 mark). **Eulerian** suits a fluid, because we can't follow every drop, and we care about places (1 mark).

**Revise:** [[continuum-mechanics/08-kinematics-of-deformation|Kinematics of Deformation]].

</details>

### (b) The drifting thermometer
<!-- q: open id="06cc8894" marks="9" -->

The temperature of a river is $\theta = 25 + 3x_1 - 2t$, in °C, with $x_1$ in kilometres and $t$ in hours. A thermometer drifts with the water at $v_1 = 4$ km/h. Find how fast its reading changes, and say what each part means. (9 marks)

<details><summary>Solution</summary>

The rate for a moving piece of water is the **material derivative**.

**What we know:** $\theta = 25 + 3x_1 - 2t$, $v_1 = 4$ km/h. **What we want:** $\dfrac{D\theta}{Dt} = ?$

1. **Local part:** hold $x_1$ still. $\dfrac{\partial\theta}{\partial t} = -2$ °C per hour (2 marks).
2. **Slope:** hold $t$ still. $\dfrac{\partial\theta}{\partial x_1} = 3$ °C per km (2 marks).
3. **Put them together:**

$$\begin{aligned}
\dfrac{D\theta}{Dt} &= \dfrac{\partial\theta}{\partial t} + v_1\dfrac{\partial\theta}{\partial x_1} &&\text{put the values in} \\
\dfrac{D\theta}{Dt} &= -2 + 4 \times 3 &&\text{multiply} \\
\dfrac{D\theta}{Dt} &= -2 + 12 &&\text{add} \\
\dfrac{D\theta}{Dt} &= \mathbf{10 \text{ °C per hour}}
\end{aligned}$$

This earns (3 marks).

The water at each place is cooling by 2 °C an hour (1 mark). But the thermometer drifts into warmer water, which adds 12 °C an hour, so its reading goes **up** (1 mark).

**Revise:** [[continuum-mechanics/08-kinematics-of-deformation|Kinematics of Deformation]].

</details>

## Question 4

A block of rubber is deformed so that $x_1 = 1.2X_1 + 0.5X_2$, $x_2 = 0.9X_2$ and $x_3 = X_3$.

### (a) What happens to a square?
<!-- q: sketch id="4f8cb3ad" marks="9" -->

Find $\mathbf{F}$ and $J$. Then draw what happens to the unit square with corners $(0,0)$, $(1,0)$, $(1,1)$ and $(0,1)$ in the $X_1$–$X_2$ plane. (9 marks)

<details><summary>Solution</summary>

Each entry is $F_{iJ} = \dfrac{\partial x_i}{\partial X_J}$ (1 mark):

$$\mathbf{F} = \begin{bmatrix} 1.2 & 0.5 & 0 \\ 0 & 0.9 & 0 \\ 0 & 0 & 1 \end{bmatrix}$$

This earns (2 marks). Every entry below the diagonal is zero, so the determinant is the product of the diagonal.

**What we want:** $J = ?$

$$\begin{aligned}
J &= F_{11}F_{22}F_{33} &&\text{put the values in} \\
J &= 1.2 \times 0.9 \times 1 &&\text{multiply 1.2 by 0.9} \\
J &= 1.08 \times 1 &&\text{multiply} \\
J &= \mathbf{1.08}
\end{aligned}$$

This earns (2 marks).

![The unit square and the slanted shape it becomes. The corners move to 1.2 and 0, then 1.7 and 0.9, then 0.5 and 0.9](../../continuum-mechanics/images/ssg526-m1-square.svg)

**What to check in your drawing:**

- $(1,0)$ goes to $(1.2, 0)$ (1 mark), and $(0,1)$ goes to $(0.5, 0.9)$ (1 mark).
- $(1,1)$ goes to $(1.7, 0.9)$ (1 mark).
- Straight sides stay straight, and opposite sides stay parallel (1 mark).

**Revise:** [[continuum-mechanics/08-kinematics-of-deformation|Kinematics of Deformation]].

</details>

### (b) How dense is it now?
<!-- q: open id="74547a4a" marks="3" -->

Before the change, the rubber block (with $J = 1.08$) had a density of 1,350 kg/m³. Find the density after it. (3 marks)

<details><summary>Solution</summary>

**What we know:** $\rho_0 = 1{,}350$ kg/m³, $J = 1.08$. **What we want:** $\rho = ?$

The mass doesn't change, so $\rho_0 = J\rho$ (1 mark).

$$\begin{aligned}
\rho &= \dfrac{\rho_0}{J} &&\text{put the values in} \\
\rho &= \dfrac{1350}{1.08} &&\text{divide} \\
\rho &= \mathbf{1{,}250 \text{ kg/m³}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[continuum-mechanics/12-conservation-laws|Conservation Laws]], [[continuum-mechanics/08-kinematics-of-deformation|Kinematics of Deformation]].

</details>

### (c) Below zero
<!-- q: open id="a6e2e834" marks="3" -->

A computer program reports $J = -0.3$ for one piece of a body. What would that mean, and why is it impossible? (3 marks)

<details><summary>Solution</summary>

$J$ is the new volume divided by the old one (1 mark). A negative $J$ means that the material has been turned inside out (1 mark). Real material can't pass through itself, so $J$ must be **greater than 0**, and the calculation has gone wrong (1 mark).

**Revise:** [[continuum-mechanics/08-kinematics-of-deformation|Kinematics of Deformation]].

</details>

## Question 5

### (a) Pull and slide on a cut
<!-- q: open id="c0b54ab7" marks="8" -->

At a point, $\boldsymbol\sigma = \begin{bmatrix} 60 & 20 \\ 20 & 30 \end{bmatrix}$ MPa. A cut has the unit normal $\mathbf{n} = (0.8, 0.6)$. Find the traction, its normal part and its shear part. (8 marks)

<details><summary>Solution</summary>

**What we know:** $\sigma_{11} = 60$, $\sigma_{12} = \sigma_{21} = 20$, $\sigma_{22} = 30$ MPa, $n_1 = 0.8$, $n_2 = 0.6$. **What we want:** $t_1,\ t_2,\ t_n,\ t_s = ?$

$$\begin{aligned}
t_1 &= \sigma_{11}n_1 + \sigma_{12}n_2 &&\text{put the values in} \\
t_1 &= 60 \times 0.8 + 20 \times 0.6 &&\text{multiply 60 by 0.8} \\
t_1 &= 48 + 20 \times 0.6 &&\text{multiply} \\
t_1 &= 48 + 12 &&\text{add} \\
t_1 &= \mathbf{60 \text{ MPa}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
t_2 &= \sigma_{21}n_1 + \sigma_{22}n_2 &&\text{put the values in} \\
t_2 &= 20 \times 0.8 + 30 \times 0.6 &&\text{multiply 20 by 0.8} \\
t_2 &= 16 + 30 \times 0.6 &&\text{multiply} \\
t_2 &= 16 + 18 &&\text{add} \\
t_2 &= \mathbf{34 \text{ MPa}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
t_n &= t_1n_1 + t_2n_2 &&\text{put the values in} \\
t_n &= 60 \times 0.8 + 34 \times 0.6 &&\text{multiply 60 by 0.8} \\
t_n &= 48 + 34 \times 0.6 &&\text{multiply} \\
t_n &= 48 + 20.4 &&\text{add} \\
t_n &= \mathbf{68.4 \text{ MPa}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
t_s &= \sqrt{t_1^2 + t_2^2 - t_n^2} &&\text{put the values in} \\
t_s &= \sqrt{60^2 + 34^2 - 68.4^2} &&\text{square 60} \\
t_s &= \sqrt{3600 + 34^{2} - 68.4^{2}} &&\text{square 34} \\
t_s &= \sqrt{3600 + 1156 - 68.4^{2}} &&\text{square 68.4} \\
t_s &= \sqrt{3600 + 1156 - 4678.56} &&\text{add 1156 under the root} \\
t_s &= \sqrt{4756 - 4678.56} &&\text{subtract under the root} \\
t_s &= \sqrt{77.44} &&\text{take the square root} \\
t_s &= \mathbf{8.8 \text{ MPa}}
\end{aligned}$$

This earns (2 marks).

![The traction on the cut. The normal part is 68.4 and the shear part along the cut is 8.8 megapascals](../../continuum-mechanics/images/ssg526-m1-traction.svg)

**Revise:** [[continuum-mechanics/11-stress|Stress]].

</details>

### (b) Size and shape
<!-- q: open id="904b3355" marks="4" -->

The stresses along the three axes are 110, 50 and −10 MPa, with no shear. Find the mean stress, and the deviator. (4 marks)

<details><summary>Solution</summary>

**What we know:** $\sigma_{11} = 110$, $\sigma_{22} = 50$, $\sigma_{33} = -10$ MPa. **What we want:** $\sigma_m,\ s_{11},\ s_{22},\ s_{33} = ?$

$$\begin{aligned}
\sigma_m &= \dfrac{\sigma_{11} + \sigma_{22} + \sigma_{33}}{3} &&\text{put the values in} \\
\sigma_m &= \dfrac{110 + 50 + (-10)}{3} &&\text{add 50 on top} \\
\sigma_m &= \frac{160 + (-10)}{3} &&\text{add on top} \\
\sigma_m &= \frac{150}{3} &&\text{divide} \\
\sigma_m &= \mathbf{50 \text{ MPa}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
s_{11} &= \sigma_{11} - \sigma_m &&\text{put the values in} \\
s_{11} &= 110 - 50 &&\text{subtract} \\
s_{11} &= \mathbf{60 \text{ MPa}}
\end{aligned}$$

This earns (1 mark).

In the same way, $s_{22} = \mathbf{0}$ and $s_{33} = \mathbf{-60}$ MPa (1 mark). Check: they add up to 0.

**Revise:** [[continuum-mechanics/11-stress|Stress]], [[continuum-mechanics/02-index-notation-and-tensors-3|Index Notation and Tensors 3]].

</details>

### (c) No such thing as a stress meter
<!-- q: open id="0bf81ae2" marks="3" -->

"We measured a stress of 210 MPa." What was really measured, and what was assumed? (3 marks)

<details><summary>Solution</summary>

What was measured is a **force** or a **strain** (1 mark). The stress was worked out from it, with a model of the material, such as Hooke's law (1 mark). If the model is wrong, for example because the metal has already yielded, the stress is wrong too (1 mark).

**Revise:** [[continuum-mechanics/11-stress|Stress]].

</details>

## Question 6

### (a) The balance laws
<!-- q: open id="1da26b5e" marks="6" -->

Name the four balance laws of a continuum. For each one, say in a few words what it gives us. Which one tells us that $\sigma_{12} = \sigma_{21}$? (6 marks)

<details><summary>Solution</summary>

1. **Mass:** the continuity equation. Mass is not made or lost (1 mark).
2. **Linear momentum:** Cauchy's equation of motion, which is Newton's second law for a continuum (1 mark).
3. **Angular momentum:** the stress tensor is symmetric (1 mark).
4. **Energy:** how work and heat change the temperature (1 mark).

$\sigma_{12} = \sigma_{21}$ comes from **angular momentum** (2 marks).

**Revise:** [[continuum-mechanics/12-conservation-laws|Conservation Laws]].

</details>

### (b) Keep the volume the same
<!-- q: open id="8fffc26a" marks="5" -->

A fluid moves with $\mathbf{v} = (3x_1,\ -x_2,\ cx_3)$. Find $c$ so that its volume doesn't change. (5 marks)

<details><summary>Solution</summary>

The volume is kept when the divergence is zero: $v_{i,i} = 0$ (1 mark).

**What we know:** the three slopes are $3$, $-1$ and $c$ (1 mark). **What we want:** $c = ?$

$$\begin{aligned}
v_{1,1} + v_{2,2} + v_{3,3} &= 0 &&\text{put the slopes in} \\
3 - 1 + c &= 0 &&\text{subtract} \\
2 + c &= 0 &&\text{take $2$ from both sides} \\
c &= \mathbf{-2}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[continuum-mechanics/12-conservation-laws|Conservation Laws]].

</details>

### (c) Down the borehole
<!-- q: open id="f42b1b92" marks="4" -->

Find the pressure that the water adds at 12 m below the surface of the water in a borehole. Give it in kilopascals. (4 marks)

<details><summary>Solution</summary>

**What we know:** $\rho = 1{,}000$ kg/m³, $g = 9.81$ m/s², $h = 12$ m. **What we want:** $p = ?$

$$\begin{aligned}
p &= \rho gh &&\text{put the values in} \\
p &= 1000 \times 9.81 \times 12 &&\text{multiply 1000 by 9.81} \\
p &= 9810 \times 12 &&\text{multiply} \\
p &= \mathbf{117{,}720 \text{ Pa}}
\end{aligned}$$

This earns (3 marks).

Divide by 1,000: this is about **118 kPa** (1 mark).

**Revise:** [[continuum-mechanics/12-conservation-laws|Conservation Laws]].

</details>

## About this mock exam

We hold no past paper for SSG 526, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three SSG 526 mocks together touch every topic on the course page. Every number is worked out, and every picture drawn, by `scripts/diagrams/ssg526_mocks.py`.
