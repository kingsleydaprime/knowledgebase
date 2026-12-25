---
id: cd935c38-ed68-4de0-9103-986f9342bbc1
kind: exam
minutes: 120
choose: 4
---

# GEG 113 Mock Exam 1

This mock covers all of GEG 113: lines and planes in space, and spheres; vectors, resultants, the dot and cross products, direction cosines and vector functions; Newton's laws, coplanar forces, Lami's theorem and the polygon of forces; rigid bodies, distributed forces, centroids and moments of inertia; and trusses, beams, cables and friction. Sit it closed book, on paper, in one go. You need a simple calculator. Take $g = 10$ m/s².

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) A plane through three points
<!-- q: open id="dc696b85" marks="5" -->

A plane passes through $A(1, 0, 0)$, $B(0, 2, 0)$ and $C(0, 0, 3)$. Find (i) a normal to it, (ii) its equation, (iii) its distance from the origin. (5 marks)

<details><summary>Solution</summary>

**(i)** $\overrightarrow{AB} = (-1, 2, 0)$ and $\overrightarrow{AC} = (-1, 0, 3)$ (1 mark). Both lie in the plane, so their cross product is a normal:

$$\begin{aligned}
\mathbf n &= \overrightarrow{AB} \times \overrightarrow{AC} &&\text{cover and cross, one part at a time} \\
&= (2 \times 3 - 0 \times 0,\ 0 \times (-1) - (-1) \times 3,\ (-1) \times 0 - 2 \times (-1)) &&\text{multiply, and subtract} \\
&= \mathbf{(6, 3, 2)}
\end{aligned}$$

This earns (2 marks).

**(ii)** $\mathbf n\cdot\mathbf r = \mathbf n\cdot A = 6$, so $\mathbf{6x + 3y + 2z = 6}$ (1 mark).

**(iii)** $\dfrac{|0 - 6|}{\sqrt{36 + 9 + 4}} = \dfrac67 = \mathbf{0.857}$ (1 mark).

**Revise:** [[mathematics/03-geometry-trigonometry/07-analytic-geometry-3d/01-lines-and-planes|Lines and Planes in Space]].

</details>

### (b) A sphere and its tangent plane
<!-- q: open id="db97611d" marks="5" -->

A sphere is $x^2 + y^2 + z^2 - 2x - 4y + 6z + 5 = 0$. Find (i) its centre and radius, (ii) its tangent plane at $P(3, 3, -1)$. (5 marks)

<details><summary>Solution</summary>

**(i)** $u = -1$, $v = -2$, $w = 3$ and $d = 5$, so the centre is $\mathbf{(1, 2, -3)}$ (1 mark).

$$\begin{aligned}
r &= \sqrt{u^2 + v^2 + w^2 - d} &&\text{put the values in} \\
&= \sqrt{1 + 4 + 9 - 5} &&\text{add, subtract, and take the root} \\
&= \mathbf{3}
\end{aligned}$$

This earns (1 mark).

**(ii)** The radius to $P$ is the normal: $\mathbf n = (3 - 1, 3 - 2, -1 + 3) = (2, 1, 2)$ (1 mark).

$$\begin{aligned}
\mathbf n\cdot\mathbf r &= \mathbf n\cdot P &&\text{put the values in} \\
2x + y + 2z &= 6 + 3 - 2 &&\text{add, and subtract} \\
\mathbf{2x + y + 2z} &= \mathbf{7}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[mathematics/03-geometry-trigonometry/07-analytic-geometry-3d/03-spheres|Spheres]].

</details>

### (c) A drone on a spiral
<!-- q: open id="90c4a537" marks="5" -->

A drone is at $\mathbf r = 3\cos2t\,\mathbf i + 3\sin2t\,\mathbf j + 8t\,\mathbf k$ metres after $t$ seconds. Find (i) its velocity, (ii) its speed, (iii) the size of its acceleration. (5 marks)

<details><summary>Solution</summary>

**(i)** Differentiate each part: $\mathbf v = \mathbf{-6\sin2t\,\mathbf i + 6\cos2t\,\mathbf j + 8\,\mathbf k}$ (2 marks).

**(ii)**

$$\begin{aligned}
|\mathbf v| &= \sqrt{36\sin^22t + 36\cos^22t + 64} &&\text{use sin² + cos² = 1} \\
&= \sqrt{36 + 64} &&\text{add, and take the root} \\
&= \mathbf{10 \text{ m/s}}
\end{aligned}$$

This earns (1 mark).

**(iii)** $\mathbf a = -12\cos2t\,\mathbf i - 12\sin2t\,\mathbf j$ (1 mark), so its size is $\mathbf{12 \text{ m/s}^2}$ (1 mark).

**Revise:** [[mathematics/06-calculus/07-vector-calculus/01-vector-functions|Vector Functions]].

</details>

## Question 2

### (a) Two pulls on a post
<!-- q: open id="a469755d" marks="5" -->

A post at $A(2, 1)$ is pulled toward $B(8, 9)$ with 50 N. A second rope pulls it with 26 N along the direction $(-5, -12)$. Find (i) the unit vector from $A$ to $B$, (ii) both pulls as vectors, (iii) the size of the resultant. (5 marks)

<details><summary>Solution</summary>

**(i)** $\overrightarrow{AB} = (6, 8)$, and its length is $\sqrt{36 + 64} = 10$ (1 mark). The unit vector is $\mathbf{(0.6, 0.8)}$ (1 mark).

**(ii)** $50(0.6, 0.8) = \mathbf{(30, 40)}$ N (1 mark). The direction $(-5, -12)$ has length 13, so the second pull is $2(-5, -12) = \mathbf{(-10, -24)}$ N (1 mark).

**(iii)** They add up to $(20, 16)$, and $\sqrt{400 + 256} = \mathbf{25.6 \text{ N}}$ (1 mark).

![The two pulls as arrows, and their resultant (20, 16).](../../statics/images/g113-m1-pulls.svg)

**Revise:** [[mathematics/04-linear-algebra/02-vectors/01-vectors-1|Vectors 1]].

</details>

### (b) Two edges of a panel
<!-- q: open id="d751aaa8" marks="5" -->

A panel has edges $\mathbf a = (1, 2, 2)$ and $\mathbf b = (2, -1, 2)$, in metres. Find (i) $\mathbf a\cdot\mathbf b$, (ii) the angle between the edges, (iii) $\mathbf a\times\mathbf b$, (iv) the area of the panel, which is a parallelogram. (5 marks)

<details><summary>Solution</summary>

**(i)** $\mathbf a\cdot\mathbf b = 2 - 2 + 4 = \mathbf{4}$ (1 mark).

**(ii)** Both edges have length 3.

$$\begin{aligned}
\cos\theta &= \frac{\mathbf a\cdot\mathbf b}{|\mathbf a||\mathbf b|} &&\text{put the values in} \\
&= \frac49 &&\text{take the inverse cosine} \\
\theta &= \mathbf{63.6°}
\end{aligned}$$

This earns (1 mark).

**(iii)** $(2 \times 2 - 2 \times (-1),\ 2 \times 2 - 1 \times 2,\ 1 \times (-1) - 2 \times 2) = \mathbf{(6, 2, -5)}$ (2 marks).

**(iv)** The area is the length of the cross product: $\sqrt{36 + 4 + 25} = \mathbf{8.06 \text{ m}^2}$ (1 mark).

**Revise:** [[mathematics/04-linear-algebra/02-vectors/03-vectors-3|Vectors 3]].

</details>

### (c) A cable in space
<!-- q: open id="094affa0" marks="5" -->

A cable runs from $A(1, 1, 0)$ to $B(3, 4, 6)$, in metres. Find (i) its direction cosines, (ii) the angle it makes with the $z$ axis, (iii) the components of a pull of 140 N along it, from $A$ to $B$. (5 marks)

<details><summary>Solution</summary>

**(i)** $\overrightarrow{AB} = (2, 3, 6)$ (1 mark), and its length is $\sqrt{4 + 9 + 36} = 7$ (1 mark). The direction cosines are $\mathbf{\left(\frac27, \frac37, \frac67\right)}$ (1 mark).

**(ii)** $\cos\gamma = \frac67$, so $\gamma = \mathbf{31.0°}$ (1 mark).

**(iii)** Multiply each cosine by 140: $\mathbf{(40, 60, 120) \text{ N}}$ (1 mark).

**Revise:** [[mathematics/04-linear-algebra/02-vectors/05-direction-cosines|Direction Cosines]].

</details>

## Question 3

### (a) Two boxes on a string
<!-- q: open id="2f46869c" marks="5" -->

(i) State Newton's third law. (ii) A 6 kg box and a 4 kg box stand on a smooth floor, joined by a light string. The 6 kg box is pulled forward with 40 N. Find the acceleration, and the tension in the string. (5 marks)

<details><summary>Solution</summary>

**(i)** When one body pushes or pulls a second, the second pushes or pulls the first with a force **equal in size and opposite in direction** (1 mark).

**(ii)** Both boxes together:

$$\begin{aligned}
F &= ma &&\text{put the values in} \\
40 &= (6 + 4)a &&\text{add, then divide both sides by 10} \\
a &= \mathbf{4 \text{ m/s}^2}
\end{aligned}$$

This earns (2 marks). The string alone moves the 4 kg box:

$$\begin{aligned}
T &= ma &&\text{put the values in} \\
&= 4 \times 4 &&\text{multiply} \\
&= \mathbf{16 \text{ N}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[statics/01-forces-and-newtons-laws|Forces and Newton's Laws]].

</details>

### (b) The force that balances
<!-- q: open id="0597f7fc" marks="5" -->

(i) State the three conditions for coplanar forces to be in equilibrium. (ii) A ring is pulled by 24 N to the right and 7 N up. Find the size and the direction of the one force that keeps it still. (5 marks)

<details><summary>Solution</summary>

**(i)** $\mathbf{\sum F_x = 0}$, $\mathbf{\sum F_y = 0}$, and $\mathbf{\sum M = 0}$ about any one point (2 marks).

**(ii)** The force must have parts of 24 N to the left and 7 N down (1 mark).

$$\begin{aligned}
R &= \sqrt{R_x^2 + R_y^2} &&\text{put the values in} \\
&= \sqrt{576 + 49} &&\text{add, and take the root} \\
&= \mathbf{25 \text{ N}}
\end{aligned}$$

This earns (1 mark). It points left and down, at $\tan^{-1}\frac{7}{24} = \mathbf{16.3°}$ below the level (1 mark).

**Revise:** [[statics/02-equilibrium-of-coplanar-forces|Equilibrium of Coplanar Forces]].

</details>

### (c) A lamp on two ropes
<!-- q: open id="66c3b21d" marks="5" -->

A 120 N lamp hangs from two ropes. Rope 1 rises to the left at 45° to the level, and rope 2 rises to the right at 60° to the level. (i) State Lami's theorem. (ii) Find both tensions. (5 marks)

<details><summary>Solution</summary>

**(i)** If three forces at a point are in equilibrium, each one is **proportional to the sine of the angle between the other two** (1 mark).

**(ii)** The angle between the ropes is $180° - 45° - 60° = 75°$. The angle between rope 2 and the weight is $90° + 60° = 150°$, and between rope 1 and the weight it is $90° + 45° = 135°$ (2 marks).

$$\begin{aligned}
\frac{T_1}{\sin150°} &= \frac{T_2}{\sin135°} = \frac{120}{\sin75°} &&\text{divide 120 by sin 75°} \\
\frac{T_1}{\sin150°} &= \frac{T_2}{\sin135°} = 124.2 &&\text{multiply by each sine} \\
T_1 &= \mathbf{62.1 \text{ N}}, \quad T_2 = \mathbf{87.8 \text{ N}}
\end{aligned}$$

This earns (2 marks).

![The lamp with its two ropes, at 45° and 60° to the level.](../../statics/images/g113-m1-lamp.svg)

**Revise:** [[statics/03-lamis-theorem-and-the-polygon-of-forces|Lami's Theorem and the Polygon of Forces]].

</details>

## Question 4

### (a) Four pulls, tip to tail
<!-- q: open id="64f67494" marks="4" -->

Forces of 9 N to the right, 15 N up, 4 N to the left and 3 N down act at a point. Sketch the polygon of forces, and find the resultant and its direction. (4 marks)

<details><summary>Solution</summary>

![The four forces drawn tip to tail, with the resultant of 13 N from start to end.](../../statics/images/g113-m1-polygon.svg)

Arrows drawn **tip to tail, in any order** (1 mark). They end 5 to the right and 12 up (1 mark). So $R = \sqrt{25 + 144} = \mathbf{13 \text{ N}}$ (1 mark), at $\tan^{-1}\frac{12}{5} = \mathbf{67.4°}$ above the level (1 mark).

**Revise:** [[statics/03-lamis-theorem-and-the-polygon-of-forces|Lami's Theorem and the Polygon of Forces]].

</details>

### (b) A canopy bar
<!-- q: open id="fbc37b5a" marks="6" -->

A level bar 3 m long weighs 60 N and is hinged to a wall. A 120 N load hangs from its free end. A cable from that end pulls at 30° above the bar, back to the wall. Find the tension, and the two parts of the force at the hinge. (6 marks)

<details><summary>Solution</summary>

![The bar with its cable at 30°, the loads 60 N and 120 N, and the forces at the hinge.](../../statics/images/g113-m1-canopy.svg)

**Moments about the hinge** (1 mark):

$$\begin{aligned}
T\sin30° \times 3 &= 60 \times 1.5 + 120 \times 3 &&\text{multiply, and add} \\
1.5\,T &= 450 &&\text{divide both sides by 1.5} \\
T &= \mathbf{300 \text{ N}}
\end{aligned}$$

This earns (2 marks).

**Across:** $H = T\cos30° = 300 \times 0.8660 = \mathbf{260 \text{ N}}$ (1 mark), away from the wall (1 mark).

**Up:** $V = 60 + 120 - 300 \times 0.5 = \mathbf{30 \text{ N}}$ (1 mark).

**Revise:** [[statics/04-equilibrium-of-rigid-bodies|Equilibrium of Rigid Bodies]].

</details>

### (c) A growing load
<!-- q: open id="e5089112" marks="5" -->

A light beam 9 m long rests on supports $A$ and $B$ at its ends. A load on it grows evenly from 0 at $A$ to 400 N/m at $B$. Find (i) the resultant load and where it acts, (ii) both support forces. (5 marks)

<details><summary>Solution</summary>

**(i)** The load diagram is a triangle, so its area is $\frac12 \times 9 \times 400 = \mathbf{1800 \text{ N}}$ (1 mark). It acts two thirds of the way from $A$: $\mathbf{6 \text{ m}}$ (1 mark).

**(ii)** Moments about $A$:

$$\begin{aligned}
9R_B &= 1800 \times 6 &&\text{multiply, then divide both sides by 9} \\
R_B &= \mathbf{1200 \text{ N}}
\end{aligned}$$

This earns (2 marks). Up = down: $R_A = 1800 - 1200 = \mathbf{600 \text{ N}}$ (1 mark).

**Revise:** [[statics/05-distributed-forces|Distributed Forces]].

</details>

## Question 5

### (a) A T-shape
<!-- q: open id="8cefaf41" marks="5" -->

A T-shaped section has a top bar 8 cm wide and 2 cm deep, on a stem 2 cm wide and 6 cm tall. Find the height of its centroid above the bottom. (5 marks)

<details><summary>Solution</summary>

![The T-shape, with its two parts and the centroid 5.29 cm up.](../../statics/images/g113-m1-tee.svg)

| Part | $A$ | $y$ | $Ay$ |
| :--- | ---: | ---: | ---: |
| stem, 2 by 6 | 12 | 3 | 36 |
| top bar, 8 by 2 | 16 | 7 | 112 |
| **total** | 28 | | 148 |

The areas earn (1 mark), the heights (1 mark) and the last column (1 mark).

$$\begin{aligned}
\bar y &= \frac{\sum Ay}{\sum A} &&\text{put the totals in} \\
&= \frac{148}{28} &&\text{divide} \\
&= \mathbf{5.29 \text{ cm}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[statics/06-centroids-and-centres-of-gravity|Centroids and Centres of Gravity]].

</details>

### (b) A standing plank
<!-- q: open id="7f897df3" marks="5" -->

A beam has a rectangular section 6 cm wide and 12 cm deep. Find (i) its second moment of area about the level line through its centre, (ii) the same about its bottom edge, (iii) its radius of gyration about the line through its centre. (5 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
I &= \frac{bh^3}{12} &&\text{put the values in} \\
&= \frac{6 \times 1728}{12} &&\text{multiply, and divide} \\
&= \mathbf{864 \text{ cm}^4}
\end{aligned}$$

This earns (2 marks).

**(ii)** The parallel-axis theorem, with $A = 72$ cm² and a shift of 6 cm:

$$\begin{aligned}
I_{\text{edge}} &= I_c + Ad^2 &&\text{put the values in} \\
&= 864 + 72 \times 36 &&\text{multiply, and add} \\
&= \mathbf{3456 \text{ cm}^4}
\end{aligned}$$

This earns (2 marks).

**(iii)** $k = \sqrt{\dfrac{I}{A}} = \sqrt{\dfrac{864}{72}} = \mathbf{3.46 \text{ cm}}$ (1 mark).

**Revise:** [[statics/07-moments-of-inertia|Moments of Inertia]].

</details>

### (c) A tall roof frame
<!-- q: open id="fc5b7ddd" marks="5" -->

A triangular truss $ABC$ is 10 m wide and 12 m high, with $C$ over the middle. It rests on supports at $A$ and $B$, and carries 2400 N at $C$. Find the force in every bar, and say whether it is tension or compression. (5 marks)

<details><summary>Solution</summary>

By symmetry each support gives 1200 N (1 mark). $AC$ is $\sqrt{5^2 + 12^2} = 13$ m long, so $\sin\theta = \frac{12}{13}$ and $\cos\theta = \frac{5}{13}$ (1 mark). At joint $A$:

$$\begin{aligned}
F_{AC}\sin\theta &= R_A &&\text{put the values in} \\
\tfrac{12}{13}F_{AC} &= 1200 &&\text{multiply both sides by 13/12} \\
F_{AC} &= \mathbf{1300 \text{ N, compression}}
\end{aligned}$$

This earns (1 mark). $F_{AB} = 1300 \times \frac{5}{13} = \mathbf{500 \text{ N, tension}}$ (1 mark). By symmetry, $F_{BC} = \mathbf{1300 \text{ N, compression}}$ (1 mark).

**Revise:** [[statics/08-trusses-and-structures|Trusses and Structures]].

</details>

## Question 6

### (a) Where will it break?
<!-- q: open id="3b6a1434" marks="6" -->

A light beam 10 m long rests on supports $A$ and $B$ at its ends. A 500 N load hangs 4 m from $A$. Find the support forces, draw the shear force and bending moment diagrams, and give the greatest bending moment. (6 marks)

<details><summary>Solution</summary>

Moments about $A$: $10R_B = 500 \times 4$, so $R_B = \mathbf{200 \text{ N}}$ (1 mark), and $R_A = \mathbf{300 \text{ N}}$ (1 mark).

**Shear:** $\mathbf{300 \text{ N}}$ from $A$ to the load, then $300 - 500 = \mathbf{-200 \text{ N}}$ to $B$ (1 mark).

**Bending:** the shear changes sign at the load, so the greatest moment is there:

$$\begin{aligned}
M &= R_A x &&\text{put the values in} \\
&= 300 \times 4 &&\text{multiply} \\
&= \mathbf{1200 \text{ N m}}
\end{aligned}$$

This earns (1 mark).

![The shear diagram, 300 N then −200 N, and the bending diagram, a triangle with its top at 1200 N m.](../../statics/images/g113-m1-beam.svg)

Each diagram, with its values marked, earns (2 marks) in total: one for the two steps, one for the triangle.

**Revise:** [[statics/09-beams-and-cables/01-shear-force-and-bending-moment|Shear Force and Bending Moment]].

</details>

### (b) A hanging bridge
<!-- q: open id="89b49c27" marks="4" -->

A light cable has a span of 24 m and a sag of 3 m. It carries a level path that weighs 50 N per metre. Find the horizontal pull and the greatest tension. (4 marks)

<details><summary>Solution</summary>

$$\begin{aligned}
H &= \frac{wL^2}{8h} &&\text{put the values in} \\
&= \frac{50 \times 576}{8 \times 3} &&\text{multiply, and divide} \\
&= \mathbf{1200 \text{ N}}
\end{aligned}$$

This earns (2 marks). At a support, $V = \frac{wL}{2} = 600$ N (1 mark).

$T = \sqrt{H^2 + V^2} = \sqrt{1200^2 + 600^2} = \mathbf{1340 \text{ N}}$ (1 mark).

**Revise:** [[statics/09-beams-and-cables/02-cables|Cables]].

</details>

### (c) Will it slide?
<!-- q: open id="fd0790b6" marks="5" -->

A 250 N box rests on a slope with $\sin\theta = 0.28$ and $\cos\theta = 0.96$. The coefficient of static friction is 0.5. (i) Show that the box stays still, and give the friction on it. (ii) Find the least force along the slope that starts it moving up. (5 marks)

<details><summary>Solution</summary>

**(i)** $N = W\cos\theta = 250 \times 0.96 = 240$ N, so the limit is $\mu_s N = 0.5 \times 240 = 120$ N (1 mark). Down the slope, the weight pulls with $250 \times 0.28 = 70$ N (1 mark). 70 is less than 120, so it **stays**, and the friction is only what is needed: $\mathbf{70 \text{ N}}$ (1 mark).

**(ii)** Now friction acts down the slope, at its limit (1 mark):

$P = 70 + 120 = \mathbf{190 \text{ N}}$ (1 mark).

**Revise:** [[statics/10-friction|Friction]].

</details>

## About this mock exam

We hold no past paper for GEG 113, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Every number is checked, and every picture drawn, by `scripts/diagrams/geg113_mocks.py`.
