---
id: 3684516f-47a3-4aeb-8465-bfce7c5481e6
kind: exam
minutes: 120
choose: 4
---

# SSG 526 Mock Exam 2

A nozzle on a hose, a wire that gets thinner and a stick of chalk. This paper covers products of vectors, principal stresses, the velocity gradient, stretch and turn, the three stress tensors, and equilibrium. Sit it closed book, on paper, in one go.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Take $g = 9.81$ m/s² and the density of water as 1,000 kg/m³. Start every calculation with the formula, and give the unit. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) The cross product with epsilon
<!-- q: open id="64fd18e0" marks="6" -->

Write component $i$ of $\mathbf{c} = \mathbf{a} \times \mathbf{b}$ in index form. Then find $\mathbf{c}$ for $\mathbf{a} = (1, 2, 3)$ and $\mathbf{b} = (4, 0, 1)$, and check that it is at right angles to $\mathbf{a}$. (6 marks)

<details><summary>Solution</summary>

$c_i = \epsilon_{ijk}a_jb_k$ (1 mark).

**What we know:** $\mathbf{a} = (1, 2, 3)$, $\mathbf{b} = (4, 0, 1)$. **What we want:** $c_1,\ c_2,\ c_3 = ?$

$$\begin{aligned}
c_1 &= a_2b_3 - a_3b_2 &&\text{put the values in} \\
c_1 &= 2 \times 1 - 3 \times 0 &&\text{multiply 2 by 1} \\
c_1 &= 2 - 3 \times 0 &&\text{multiply} \\
c_1 &= 2 - 0 &&\text{subtract} \\
c_1 &= \mathbf{2}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
c_2 &= a_3b_1 - a_1b_3 &&\text{put the values in} \\
c_2 &= 3 \times 4 - 1 \times 1 &&\text{multiply 3 by 4} \\
c_2 &= 12 - 1 \times 1 &&\text{multiply} \\
c_2 &= 12 - 1 &&\text{subtract} \\
c_2 &= \mathbf{11}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
c_3 &= a_1b_2 - a_2b_1 &&\text{put the values in} \\
c_3 &= 1 \times 0 - 2 \times 4 &&\text{multiply 1 by 0} \\
c_3 &= 0 - 2 \times 4 &&\text{multiply} \\
c_3 &= 0 - 8 &&\text{subtract} \\
c_3 &= \mathbf{-8}
\end{aligned}$$

This earns (1 mark).

**Check** with the dot product, where $\mathbf{a}\cdot\mathbf{c} = ?$

$$\begin{aligned}
\mathbf{a}\cdot\mathbf{c} &= a_1c_1 + a_2c_2 + a_3c_3 &&\text{put the values in} \\
\mathbf{a}\cdot\mathbf{c} &= 1 \times 2 + 2 \times 11 + 3 \times (-8) &&\text{multiply 1 by 2} \\
\mathbf{a}\cdot\mathbf{c} &= 2 + 2 \times 11 + 3 (-8) &&\text{multiply 2 by 11} \\
\mathbf{a}\cdot\mathbf{c} &= 2 + 22 + 3 (-8) &&\text{multiply 3 by -8} \\
\mathbf{a}\cdot\mathbf{c} &= 2 + 22 + (-24) &&\text{add 22} \\
\mathbf{a}\cdot\mathbf{c} &= 24 + (-24) &&\text{add} \\
\mathbf{a}\cdot\mathbf{c} &= \mathbf{0}
\end{aligned}$$

This earns (1 mark).

It is zero, so they are at right angles (1 mark).

**Revise:** [[continuum-mechanics/02-index-notation-and-tensors-2|Index Notation and Tensors 2]], [[continuum-mechanics/02-index-notation-and-tensors-1|Index Notation and Tensors 1]].

</details>

### (b) A table of products
<!-- q: open id="07f4cd9a" marks="5" -->

For $\mathbf{a} = (1, 2)$ and $\mathbf{b} = (3, -1)$ in the plane, write the dyad $\mathbf{a} \otimes \mathbf{b}$ as a matrix. Find its trace, and say what else has that value. (5 marks)

<details><summary>Solution</summary>

Each entry is $a_ib_j$ (1 mark):

$$\mathbf{a} \otimes \mathbf{b} = \begin{bmatrix} 3 & -1 \\ 6 & -2 \end{bmatrix}$$

This earns (2 marks). The trace is the sum of the diagonal.

**What we want:** $\operatorname{tr}(\mathbf{a}\otimes\mathbf{b}) = ?$

$$\begin{aligned}
\operatorname{tr}(\mathbf{a}\otimes\mathbf{b}) &= a_1b_1 + a_2b_2 &&\text{put the values in} \\
\operatorname{tr}(\mathbf{a}\otimes\mathbf{b}) &= 3 + (-2) &&\text{add} \\
\operatorname{tr}(\mathbf{a}\otimes\mathbf{b}) &= \mathbf{1}
\end{aligned}$$

This earns (1 mark).

The dot product $\mathbf{a}\cdot\mathbf{b}$ is also 1 (1 mark).

**Revise:** [[continuum-mechanics/02-index-notation-and-tensors-2|Index Notation and Tensors 2]].

</details>

### (c) Two epsilons
<!-- q: open id="7262d98b" marks="4" -->

Complete the identity $\epsilon_{ijk}\,\epsilon_{imn} = \;?$ Then find $\epsilon_{ijk}\,\epsilon_{ijk}$. (4 marks)

<details><summary>Solution</summary>

$\epsilon_{ijk}\,\epsilon_{imn} = \delta_{jm}\delta_{kn} - \delta_{jn}\delta_{km}$ (2 marks).

For the second, count. $\epsilon_{ijk}$ is $+1$ in 3 places, $-1$ in 3 places, and 0 in the rest. Each one squared is 1, and there are 6 of them, so the sum is **6** (2 marks).

**Revise:** [[continuum-mechanics/02-index-notation-and-tensors-1|Index Notation and Tensors 1]].

</details>

## Question 2

The stress at a point in a plate is $\sigma_{11} = 70$, $\sigma_{22} = 50$ and $\sigma_{12} = 24$ MPa.

### (a) The principal stresses
<!-- q: open id="1d90f257" marks="7" -->

Find the two principal stresses in the plane. (7 marks)

<details><summary>Solution</summary>

**What we know:** $\sigma_{11} = 70$, $\sigma_{22} = 50$, $\sigma_{12} = 24$ MPa. **What we want:** the centre $c = ?$, the radius $r = ?$, $\sigma_1,\ \sigma_2 = ?$

$$\begin{aligned}
c &= \dfrac{\sigma_{11} + \sigma_{22}}{2} &&\text{put the values in} \\
c &= \dfrac{70 + 50}{2} &&\text{add on top} \\
c &= \frac{120}{2} &&\text{divide} \\
c &= \mathbf{60 \text{ MPa}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
r &= \sqrt{\left(\dfrac{\sigma_{11} - \sigma_{22}}{2}\right)^2 + \sigma_{12}^2} &&\text{put the values in} \\
r &= \sqrt{(\dfrac{70 - 50}{2})^2 + 24^2} &&\text{subtract on top} \\
r &= \sqrt{\left(\frac{20}{2}\right)^{2} + 24^{2}} &&\text{divide 20 by 2} \\
r &= \sqrt{10^{2} + 24^{2}} &&\text{square 10} \\
r &= \sqrt{100 + 24^{2}} &&\text{square 24} \\
r &= \sqrt{100 + 576} &&\text{add under the root} \\
r &= \sqrt{676} &&\text{take the square root} \\
r &= \mathbf{26 \text{ MPa}}
\end{aligned}$$

This earns (4 marks).

$$\begin{aligned}
\sigma_1 &= c + r &&\text{put the values in} \\
\sigma_1 &= 60 + 26 &&\text{add} \\
\sigma_1 &= \mathbf{86 \text{ MPa}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\sigma_2 &= c - r &&\text{put the values in} \\
\sigma_2 &= 60 - 26 &&\text{subtract} \\
\sigma_2 &= \mathbf{34 \text{ MPa}}
\end{aligned}$$

This earns (1 mark).

**Revise:** [[continuum-mechanics/02-index-notation-and-tensors-3|Index Notation and Tensors 3]], [[continuum-mechanics/11-stress|Stress]].

</details>

### (b) Mohr's circle
<!-- q: sketch id="27a6979f" marks="5" -->

Draw Mohr's circle for the plate ($\sigma_{11} = 70$, $\sigma_{22} = 50$, $\sigma_{12} = 24$ MPa). Mark the centre and the two principal stresses. (5 marks)

<details><summary>Solution</summary>

![Mohr's circle with its centre at 60 and a radius of 26. It crosses the normal stress axis at 34 and 86, and passes through the points 70, 24 and 50, minus 24](../../continuum-mechanics/images/ssg526-m2-mohr.svg)

**What to check in your drawing:**

- Normal stress goes across, and shear stress goes up (1 mark).
- The points $(70, 24)$ and $(50, -24)$ are at the two ends of a diameter (2 marks).
- The centre is at 60 (1 mark), and the circle crosses the axis at 34 and 86 (1 mark).

**Revise:** [[continuum-mechanics/11-stress|Stress]].

</details>

### (c) Twist a piece of chalk
<!-- q: open id="f2893f18" marks="3" -->

Twist a stick of chalk, and it breaks along a slanted 45° line. Twist a mild steel rod, and it breaks straight across. Why? (3 marks)

<details><summary>Solution</summary>

Chalk is **brittle**: it breaks where the largest **pull** is, and in twisting that is at 45° (2 marks). Mild steel is **ductile**: it fails where the largest **shear** is, and that is straight across the rod (1 mark).

**Revise:** [[continuum-mechanics/11-stress|Stress]].

</details>

## Question 3

### (a) Stretching and spinning
<!-- q: open id="d26a06bb" marks="7" -->

Oil between two plates moves with $\mathbf{v} = (6x_2,\ 0,\ 0)$, in metres per second. Find $L_{12}$ and $L_{21}$. Then find $D_{12}$ and $W_{12}$, and say what each measures. (7 marks)

<details><summary>Solution</summary>

**What we know:** $v_1 = 6x_2$ and $v_2 = 0$. Each entry of the velocity gradient is $L_{ij} = \dfrac{\partial v_i}{\partial x_j}$, so $L_{12} = 6$ and $L_{21} = 0$ per second (2 marks). **What we want:** $D_{12},\ W_{12} = ?$

$$\begin{aligned}
D_{12} &= \dfrac{L_{12} + L_{21}}{2} &&\text{put the values in} \\
D_{12} &= \dfrac{6 + 0}{2} &&\text{add on top} \\
D_{12} &= \frac{6}{2} &&\text{divide} \\
D_{12} &= \mathbf{3 \text{ per second}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
W_{12} &= \dfrac{L_{12} - L_{21}}{2} &&\text{put the values in} \\
W_{12} &= \dfrac{6 - 0}{2} &&\text{subtract on top} \\
W_{12} &= \frac{6}{2} &&\text{divide} \\
W_{12} &= \mathbf{3 \text{ per second}}
\end{aligned}$$

This earns (1 mark).

$\mathbf{D}$ is how fast the oil changes shape (1 mark). $\mathbf{W}$ is how fast it turns, with no change of shape (1 mark).

![Oil between two plates. The arrows of speed grow from zero at the bottom plate to the top. A small square becomes slanted: part stretch and part turn](../../continuum-mechanics/images/ssg526-m2-shear.svg)

**Revise:** [[continuum-mechanics/08-kinematics-of-deformation|Kinematics of Deformation]], [[continuum-mechanics/02-index-notation-and-tensors-3|Index Notation and Tensors 3]].

</details>

### (b) Steady, but speeding up
<!-- q: open id="592b6148" marks="5" -->

Water moves along a nozzle with $v_1 = 2 + 3x_1$ m/s, with $x_1$ in metres. The flow is steady. Find the acceleration at $x_1 = 1$ m. (5 marks)

<details><summary>Solution</summary>

Steady means that $\dfrac{\partial v_1}{\partial t} = 0$ (1 mark).

**What we know:** the slope is $\dfrac{\partial v_1}{\partial x_1} = 3$ per second, and $x_1 = 1$ m. **What we want:** $v_1,\ a_1 = ?$

$$\begin{aligned}
v_1 &= 2 + 3x_1 &&\text{put the values in} \\
v_1 &= 2 + 3 \times 1 &&\text{multiply} \\
v_1 &= 2 + 3 &&\text{add} \\
v_1 &= \mathbf{5 \text{ m/s}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
a_1 &= \dfrac{\partial v_1}{\partial t} + v_1\dfrac{\partial v_1}{\partial x_1} &&\text{put the values in} \\
a_1 &= 0 + 5 \times 3 &&\text{multiply} \\
a_1 &= 0 + 15 &&\text{add} \\
a_1 &= \mathbf{15 \text{ m/s²}}
\end{aligned}$$

This earns (2 marks).

The picture at each place never changes, but the water moves into places where it goes faster (1 mark).

**Revise:** [[continuum-mechanics/08-kinematics-of-deformation|Kinematics of Deformation]].

</details>

### (c) A spinning bucket
<!-- q: open id="f397fa6d" marks="3" -->

A bucket of water spins on a turntable until all the water turns with it, like one solid piece. Is there any viscous (sticky) stress in the water? Why? (3 marks)

<details><summary>Solution</summary>

**No** (1 mark). All the water turns together, so no layer slides over another: $\mathbf{D} = 0$ (1 mark). Viscous stress depends on $\mathbf{D}$, not on the spin $\mathbf{W}$ (1 mark).

**Revise:** [[continuum-mechanics/08-kinematics-of-deformation|Kinematics of Deformation]].

</details>

## Question 4

### (a) Stretch, then turn
<!-- q: sketch id="d7c4eeb8" marks="5" -->

Every deformation is a stretch and a turn: $\mathbf{F} = \mathbf{R}\mathbf{U}$. Draw a square that is stretched to twice its width and half its height, and then turned by 90°. (5 marks)

<details><summary>Solution</summary>

![A square is stretched into a wide flat box, and then turned through 90 degrees so that it stands up](../../continuum-mechanics/images/ssg526-m2-polar.svg)

**What to check in your drawing:**

- Three shapes: the square, the wide box, and the standing box (2 marks).
- The first arrow is $\mathbf{U}$, the stretch (1 mark). The second is $\mathbf{R}$, the turn (1 mark).
- The turn doesn't change the size of the box (1 mark).

**Revise:** [[continuum-mechanics/08-kinematics-of-deformation|Kinematics of Deformation]].

</details>

### (b) Take the turn away
<!-- q: open id="32768b16" marks="6" -->

A deformation in the plane has $\mathbf{F} = \begin{bmatrix} 0 & -0.5 \\ 2 & 0 \end{bmatrix}$. Find $\mathbf{C} = \mathbf{F}^T\mathbf{F}$, the two principal stretches, and $J$. (6 marks)

<details><summary>Solution</summary>

Row of $\mathbf{F}^T$ times column of $\mathbf{F}$. **What we want:** $C_{11},\ C_{22} = ?$

$$\begin{aligned}
C_{11} &= F_{11}F_{11} + F_{21}F_{21} &&\text{put the values in} \\
C_{11} &= 0 \times 0 + 2 \times 2 &&\text{multiply 0 by 0} \\
C_{11} &= 0 + 2 \times 2 &&\text{multiply} \\
C_{11} &= 0 + 4 &&\text{add} \\
C_{11} &= \mathbf{4}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
C_{22} &= F_{12}F_{12} + F_{22}F_{22} &&\text{put the values in} \\
C_{22} &= (-0.5) \times (-0.5) + 0 \times 0 &&\text{multiply -0.5 by -0.5} \\
C_{22} &= 0.25 + 0 \times 0 &&\text{multiply} \\
C_{22} &= 0.25 + 0 &&\text{add} \\
C_{22} &= \mathbf{0.25}
\end{aligned}$$

This earns (1 mark).

Each product in $C_{12}$ has a zero in it, so $C_{12} = 0$ (1 mark).

$\mathbf{C} = \mathbf{U}^2$, so each stretch is a square root (1 mark). The stretches are $\sqrt{4} = \mathbf{2}$ and $\sqrt{0.25} = \mathbf{0.5}$ (1 mark).

**What we want:** $J = ?$

$$\begin{aligned}
J &= F_{11}F_{22} - F_{12}F_{21} &&\text{put the values in} \\
J &= 0 \times 0 - (-0.5) \times 2 &&\text{multiply 0 by 0} \\
J &= 0 - (-0.5) \times 2 &&\text{multiply} \\
J &= 0 - (-1) &&\text{subtract} \\
J &= \mathbf{1}
\end{aligned}$$

This earns (1 mark).

The area is kept.

**Revise:** [[continuum-mechanics/08-kinematics-of-deformation|Kinematics of Deformation]].

</details>

### (c) Pieces that don't fit
<!-- q: open id="9d81810f" marks="4" -->

From a displacement you can always find the strain. Can you always go the other way? Explain with a picture in words. (4 marks)

<details><summary>Solution</summary>

**No** (1 mark). There are 6 strain components but only 3 displacements, so the 6 are not free to be anything (1 mark). They must obey the **compatibility conditions** (1 mark).

Picture cutting a tile floor into squares and changing each square by its own amount. If the changes don't agree, gaps open or tiles overlap when you put the floor back (1 mark).

**Revise:** [[continuum-mechanics/08-kinematics-of-deformation|Kinematics of Deformation]].

</details>

## Question 5

### (a) Three stresses
<!-- q: open id="c752fcda" marks="6" -->

Name the three stress tensors used when the shape changes a lot. Say which force and which area each one uses. (6 marks)

<details><summary>Solution</summary>

1. **Cauchy stress** $\boldsymbol\sigma$: the force now, over the area **now**. It is the "true" stress (2 marks).
2. **First Piola–Kirchhoff stress** $\mathbf{P}$: the force now, over the area **at the start**. A testing machine gives this one (2 marks).
3. **Second Piola–Kirchhoff stress** $\mathbf{S}$: the force **and** the area are both taken back to the start. It is symmetric, but you can't measure it (2 marks).

**Revise:** [[continuum-mechanics/11-stress|Stress]].

</details>

### (b) The wire gets thinner
<!-- q: open id="64932de9" marks="5" -->

A wire has an area of 20 mm² at the start. Under a pull of 6,000 N, its area is 16 mm². Find the nominal stress and the true stress. (5 marks)

<details><summary>Solution</summary>

**What we know:** $F = 6{,}000$ N, $A_0 = 20$ mm², $A = 16$ mm². **What we want:** $P,\ \sigma = ?$

$$\begin{aligned}
P &= \dfrac{F}{A_0} &&\text{put the values in} \\
P &= \dfrac{6000}{20} &&\text{divide} \\
P &= \mathbf{300 \text{ MPa}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\sigma &= \dfrac{F}{A} &&\text{put the values in} \\
\sigma &= \dfrac{6000}{16} &&\text{divide} \\
\sigma &= \mathbf{375 \text{ MPa}}
\end{aligned}$$

This earns (2 marks).

The true stress is larger, because the real area is smaller (1 mark).

**Revise:** [[continuum-mechanics/11-stress|Stress]].

</details>

### (c) Why the shears must match
<!-- q: open id="f23471a5" marks="4" -->

Explain why $\sigma_{12} = \sigma_{21}$. Then say how many different numbers are left in the stress tensor. (4 marks)

<details><summary>Solution</summary>

Think of a tiny cube. If $\sigma_{12}$ and $\sigma_{21}$ were different, they would turn it (1 mark). As the cube gets smaller, the turning effect shrinks more slowly than the cube's resistance to turning, so a tiny cube would spin without limit (1 mark). That can't happen, so they are equal (1 mark). Nine components become **6** (1 mark).

**Revise:** [[continuum-mechanics/11-stress|Stress]], [[continuum-mechanics/12-conservation-laws|Conservation Laws]].

</details>

## Question 6

### (a) What must pull on it?
<!-- q: open id="722e2e55" marks="7" -->

In a body at rest, $\sigma_{11} = 40x_1$, $\sigma_{12} = \sigma_{21} = -10x_2$ and $\sigma_{22} = 5x_2$, in kPa with lengths in metres. The rest are zero. Find the body force for each cubic metre, $f_1 = \rho b_1$ and $f_2 = \rho b_2$. (7 marks)

<details><summary>Solution</summary>

Balance at rest is $\sigma_{ij,j} + \rho b_i = 0$ (1 mark).

**What we know:** $\sigma_{11,1} = 40$, $\sigma_{12,2} = -10$, $\sigma_{21,1} = 0$, $\sigma_{22,2} = 5$ kN/m³ (2 marks). **What we want:** $f_1,\ f_2 = ?$

$$\begin{aligned}
\sigma_{11,1} + \sigma_{12,2} + f_1 &= 0 &&\text{put the slopes in} \\
40 - 10 + f_1 &= 0 &&\text{subtract} \\
30 + f_1 &= 0 &&\text{take $30$ from both sides} \\
f_1 &= \mathbf{-30 \text{ kN/m³}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\sigma_{21,1} + \sigma_{22,2} + f_2 &= 0 &&\text{put the slopes in} \\
0 + 5 + f_2 &= 0 &&\text{add} \\
5 + f_2 &= 0 &&\text{take $5$ from both sides} \\
f_2 &= \mathbf{-5 \text{ kN/m³}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[continuum-mechanics/11-stress|Stress]], [[continuum-mechanics/12-conservation-laws|Conservation Laws]].

</details>

### (b) Not enough equations
<!-- q: open id="7a381db5" marks="4" -->

Without temperature, count the unknowns and the balance equations of a moving continuum. What fills the gap? (4 marks)

<details><summary>Solution</summary>

**Unknowns:** density 1, velocity 3, stress 6. That is **10** (1 mark).

**Equations:** mass 1, linear momentum 3. That is **4** (1 mark). Angular momentum was already used to make the stress symmetric.

We are **6** short (1 mark). The **constitutive model** fills the gap: the law of the material itself, such as Hooke's law (1 mark).

**Revise:** [[continuum-mechanics/12-conservation-laws|Conservation Laws]].

</details>

### (c) A law that says "you can't"
<!-- q: open id="305657d6" marks="4" -->

A student invents a fluid with negative viscosity, and a metal in which heat flows from cold to hot. Which law forbids both, and what is that law used for in continuum mechanics? (4 marks)

<details><summary>Solution</summary>

The **second law of thermodynamics**, written as the Clausius–Duhem inequality (1 mark). A fluid with negative viscosity would turn its own heat into motion for free (1 mark), and heat doesn't flow from cold to hot by itself (1 mark). The law is not solved for anything. It is a **test** that every material model must pass (1 mark).

**Revise:** [[continuum-mechanics/12-conservation-laws|Conservation Laws]].

</details>

## About this mock exam

We hold no past paper for SSG 526, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three SSG 526 mocks together touch every topic on the course page. Every number is worked out, and every picture drawn, by `scripts/diagrams/ssg526_mocks.py`.
