---
id: 2b58de1c-9fdd-410c-97aa-48f02983ed2a
kind: exam
minutes: 120
choose: 4
---

# GEG 113 Mock Exam 2

This mock covers all of GEG 113: lines and planes in space, and spheres; vectors, resultants, the dot and cross products, direction cosines and vector functions; Newton's laws, coplanar forces, Lami's theorem and the polygon of forces; rigid bodies, distributed forces, centroids and moments of inertia; and trusses, beams, cables and friction. Sit it closed book, on paper, in one go. You need a simple calculator. Take $g = 10$ m/s².

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) A laser and a wall
<!-- q: open id="f4463e3f" marks="5" -->

A laser beam follows $\mathbf r = (1, 0, 2) + t(2, 1, -1)$. A wall is the plane $x + 2y + z = 12$. (i) Write the line in symmetric form. (ii) Find where the beam hits the wall. (5 marks)

<details><summary>Solution</summary>

**(i)** $\mathbf{\dfrac{x - 1}{2} = \dfrac{y}{1} = \dfrac{z - 2}{-1}}$ (1 mark).

**(ii)** On the line, $x = 1 + 2t$, $y = t$ and $z = 2 - t$ (1 mark).

$$\begin{aligned}
x + 2y + z &= 12 &&\text{put the line in} \\
1 + 2t + 2t + 2 - t &= 12 &&\text{collect like terms} \\
3 + 3t &= 12 &&\text{take 3 from both sides, then divide by 3} \\
t &= 3
\end{aligned}$$

This earns (2 marks). The point is $\mathbf{(7, 3, -1)}$ (1 mark).

**Revise:** [[mathematics/03-geometry-trigonometry/07-analytic-geometry-3d/01-lines-and-planes|Lines and Planes in Space]].

</details>

### (b) A ball that touches a floor
<!-- q: open id="c1174413" marks="5" -->

$A(0, 1, 2)$ and $B(4, 5, 4)$ are the ends of a diameter of a sphere. (i) Find its centre, its radius and its equation. (ii) Show that the plane $x + 2y + 2z = 5$ touches it. (5 marks)

<details><summary>Solution</summary>

**(i)** The centre is the midpoint, $\mathbf{(2, 3, 3)}$ (1 mark). The radius is the distance from there to $A$: $\sqrt{4 + 4 + 1} = \mathbf{3}$ (1 mark).

$\mathbf{(x - 2)^2 + (y - 3)^2 + (z - 3)^2 = 9}$ (1 mark).

**(ii)** The distance from the centre to the plane:

$$\begin{aligned}
p &= \frac{|\mathbf n\cdot C - 5|}{|\mathbf n|} &&\text{put the values in} \\
&= \frac{|2 + 6 + 6 - 5|}{\sqrt{1 + 4 + 4}} &&\text{add, and divide} \\
&= \mathbf{3}
\end{aligned}$$

This earns (1 mark). It **equals the radius**, so the plane is a tangent plane (1 mark).

**Revise:** [[mathematics/03-geometry-trigonometry/07-analytic-geometry-3d/03-spheres|Spheres]].

</details>

### (c) From acceleration back to position
<!-- q: open id="a7dbe30f" marks="5" -->

A toy rocket starts from rest at the origin. Its acceleration is $\mathbf a = 6t\,\mathbf i + 4\,\mathbf k$ m/s². Find its velocity and its position after 2 seconds. (5 marks)

<details><summary>Solution</summary>

Integrate each part. It starts from rest, so the constants are 0 (1 mark).

$$\begin{aligned}
\mathbf v &= \int \mathbf a\,dt &&\text{integrate each part} \\
&= 3t^2\,\mathbf i + 4t\,\mathbf k &&\text{put t = 2 in} \\
&= \mathbf{(12, 0, 8) \text{ m/s}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\mathbf r &= \int \mathbf v\,dt &&\text{integrate each part} \\
&= t^3\,\mathbf i + 2t^2\,\mathbf k &&\text{put t = 2 in} \\
&= \mathbf{(8, 0, 8) \text{ m}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[mathematics/06-calculus/07-vector-calculus/01-vector-functions|Vector Functions]].

</details>

## Question 2

### (a) A walk through a market
<!-- q: open id="d169b232" marks="5" -->

A girl walks in a straight line from $A(1, 2)$ to $B(4, 6)$, then in a straight line to $C(9, -6)$, in metres. Find (i) $\overrightarrow{AB}$ and $\overrightarrow{BC}$, (ii) the total distance she walks, (iii) her displacement from $A$ and its size. (5 marks)

<details><summary>Solution</summary>

![The walk from A to B to C, and the straight arrow from A to C.](../../statics/images/g113-m2-walk.svg)

**(i)** $\overrightarrow{AB} = \mathbf{(3, 4)}$ (1 mark) and $\overrightarrow{BC} = \mathbf{(5, -12)}$ (1 mark).

**(ii)** The lengths are 5 and 13, so she walks $\mathbf{18 \text{ m}}$ (1 mark).

**(iii)** Add the vectors: $\overrightarrow{AC} = \mathbf{(8, -8)}$ (1 mark), and its size is $\sqrt{64 + 64} = \mathbf{11.3 \text{ m}}$ (1 mark).

**Revise:** [[mathematics/04-linear-algebra/02-vectors/01-vectors-1|Vectors 1]].

</details>

### (b) Right angles and areas
<!-- q: open id="77ba3b61" marks="5" -->

(i) Find $k$ so that $(2, k, 1)$ and $(3, -2, 4)$ are at right angles. (ii) Two sides of a triangle are $\mathbf a = (1, 0, 2)$ and $\mathbf b = (0, 3, 1)$. Find its area. (5 marks)

<details><summary>Solution</summary>

**(i)** The dot product must be zero:

$$\begin{aligned}
6 - 2k + 4 &= 0 &&\text{add 2k to both sides, then divide by 2} \\
k &= \mathbf{5}
\end{aligned}$$

This earns (2 marks).

**(ii)** $\mathbf a\times\mathbf b = (0 \times 1 - 2 \times 3,\ 2 \times 0 - 1 \times 1,\ 1 \times 3 - 0 \times 0) = \mathbf{(-6, -1, 3)}$ (2 marks).

The triangle is half the parallelogram: $\frac12\sqrt{36 + 1 + 9} = \mathbf{3.39}$ (1 mark).

**Revise:** [[mathematics/04-linear-algebra/02-vectors/03-vectors-3|Vectors 3]].

</details>

### (c) The third angle
<!-- q: open id="802de8d4" marks="5" -->

A pole makes 60° with the $x$ axis and 45° with the $y$ axis, and leans upward. Find (i) the angle it makes with the $z$ axis, (ii) the components of a push of 80 N along it. (5 marks)

<details><summary>Solution</summary>

**(i)** The squares of the direction cosines add up to 1 (1 mark):

$$\begin{aligned}
\cos^2\gamma &= 1 - \cos^260° - \cos^245° &&\text{put the values in} \\
&= 1 - 0.25 - 0.5 &&\text{subtract} \\
&= 0.25 &&\text{take the root, plus because it leans upward} \\
\cos\gamma &= 0.5
\end{aligned}$$

This earns (1 mark), so $\gamma = \mathbf{60°}$ (1 mark).

**(ii)** $80(0.5, 0.7071, 0.5) = \mathbf{(40, 56.6, 40) \text{ N}}$ (2 marks).

**Revise:** [[mathematics/04-linear-algebra/02-vectors/05-direction-cosines|Direction Cosines]].

</details>

## Question 3

### (a) Up and down in a lift
<!-- q: open id="3ef8e591" marks="5" -->

A 75 kg man stands in a lift that is going up. Find the push of the floor on him when the lift (i) speeds up at 1.2 m/s², (ii) moves at a steady speed, (iii) slows down at 1.2 m/s². (5 marks)

<details><summary>Solution</summary>

Take up as positive. The forces are $N$ up and 750 N down.

**(i)**

$$\begin{aligned}
N - mg &= ma &&\text{put the values in} \\
N - 750 &= 75 \times 1.2 &&\text{multiply, then add 750 to both sides} \\
N &= \mathbf{840 \text{ N}}
\end{aligned}$$

This earns (2 marks).

**(ii)** No acceleration, so by the first law $N = \mathbf{750 \text{ N}}$ (1 mark).

**(iii)** Slowing down while going up means $a = -1.2$ m/s² (1 mark). $N = 750 - 90 = \mathbf{660 \text{ N}}$ (1 mark).

**Revise:** [[statics/01-forces-and-newtons-laws|Forces and Newton's Laws]].

</details>

### (b) How far along the plank?
<!-- q: open id="9c602673" marks="5" -->

A plank 5 m long weighs 160 N. It rests on supports at $A$ (the left end) and at $C$, 3.5 m from $A$. A boy of 320 N walks past $C$ toward the free end. (i) How far past $C$ can he go before the plank tips? (ii) What is the push at $C$ then? (5 marks)

<details><summary>Solution</summary>

![The plank about to tip, with 160 N acting 1 m left of C and the boy 0.5 m to its right.](../../statics/images/g113-m2-plank.svg)

**(i)** When it is about to tip, $R_A = 0$ (1 mark). The weight acts 2.5 m from $A$, which is 1 m to the left of $C$ (1 mark). Moments about $C$:

$$\begin{aligned}
320d &= 160 \times 1 &&\text{divide both sides by 320} \\
d &= \mathbf{0.5 \text{ m}}
\end{aligned}$$

This earns (2 marks).

**(ii)** Up = down: $R_C = 160 + 320 = \mathbf{480 \text{ N}}$ (1 mark).

**Revise:** [[statics/02-equilibrium-of-coplanar-forces|Equilibrium of Coplanar Forces]].

</details>

### (c) Three strings on a knot
<!-- q: open id="096370bf" marks="5" -->

Three strings pull on a knot, which stays still. The pull in the third is 50 N. The angle between strings 1 and 2 is 120°, between 2 and 3 it is 105°, and between 3 and 1 it is 135°. Find the pulls $P$ and $Q$ in strings 1 and 2. (5 marks)

<details><summary>Solution</summary>

$P$ is opposite the angle between the other two, 105° (1 mark). $Q$ is opposite 135°, and 50 N is opposite 120° (1 mark).

$$\begin{aligned}
\frac{P}{\sin105°} &= \frac{Q}{\sin135°} = \frac{50}{\sin120°} &&\text{divide 50 by sin 120°} \\
\frac{P}{\sin105°} &= \frac{Q}{\sin135°} = 57.74 &&\text{multiply by each sine} \\
P &= \mathbf{55.8 \text{ N}}, \quad Q = \mathbf{40.8 \text{ N}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[statics/03-lamis-theorem-and-the-polygon-of-forces|Lami's Theorem and the Polygon of Forces]].

</details>

## Question 4

### (a) A polygon that must close
<!-- q: open id="1628aaf4" marks="5" -->

Forces of 30 N to the right, 20 N at 60° above the right, and 10 N to the left act at a point. (i) Sketch the polygon of forces and find the resultant and its direction. (ii) What fourth force would close the polygon? (5 marks)

<details><summary>Solution</summary>

![The three forces tip to tail, and the resultant of 34.6 N at 30°. ](../../statics/images/g113-m2-polygon.svg)

**(i)** Arrows drawn tip to tail (1 mark).

$R_x = 30 + 20\cos60° - 10 = 30$ N, and $R_y = 20\sin60° = 17.32$ N (1 mark).

$$\begin{aligned}
R &= \sqrt{R_x^2 + R_y^2} &&\text{put the values in} \\
&= \sqrt{900 + 300} &&\text{add, and take the root} \\
&= \mathbf{34.6 \text{ N}}
\end{aligned}$$

This earns (1 mark). Its direction is $\tan^{-1}\frac{17.32}{30} = \mathbf{30°}$ above the right (1 mark).

**(ii)** $\mathbf{34.6 \text{ N}}$ in the opposite direction, from the end back to the start (1 mark).

**Revise:** [[statics/03-lamis-theorem-and-the-polygon-of-forces|Lami's Theorem and the Polygon of Forces]].

</details>

### (b) A signboard arm
<!-- q: open id="fcfaf47b" marks="5" -->

A level arm 3 m long is built into a wall. It weighs 90 N. Signs of 200 N and 100 N hang from it, 2.5 m and 3 m from the wall. (i) Name the kind of support, and say what it can give. (ii) Find the force and the moment at the wall. (5 marks)

<details><summary>Solution</summary>

**(i)** A **fixed (built-in) end**. It can give a force up, a force across and a **moment** (1 mark).

**(ii)** Up: $90 + 200 + 100 = \mathbf{390 \text{ N}}$ (1 mark). Moments about the wall, with the weight at 1.5 m (1 mark):

$$\begin{aligned}
M &= 90 \times 1.5 + 200 \times 2.5 + 100 \times 3 &&\text{multiply} \\
&= 135 + 500 + 300 &&\text{add} \\
&= \mathbf{935 \text{ N m}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[statics/04-equilibrium-of-rigid-bodies|Equilibrium of Rigid Bodies]].

</details>

### (c) A beam, its weight and some sand
<!-- q: open id="13346035" marks="5" -->

A beam 10 m long rests on supports $A$ and $B$ at its ends. Its own weight is 40 N/m. Sand presses with 120 N/m on the 5 m next to $B$. Find both support forces. (5 marks)

<details><summary>Solution</summary>

Its own weight is $40 \times 10 = 400$ N, at 5 m from $A$ (1 mark). The sand is $120 \times 5 = 600$ N, at 7.5 m from $A$ (1 mark). Moments about $A$:

$$\begin{aligned}
10R_B &= 400 \times 5 + 600 \times 7.5 &&\text{multiply, and add} \\
10R_B &= 6500 &&\text{divide both sides by 10} \\
R_B &= \mathbf{650 \text{ N}}
\end{aligned}$$

This earns (2 marks). Up = down: $R_A = 1000 - 650 = \mathbf{350 \text{ N}}$ (1 mark).

**Revise:** [[statics/05-distributed-forces|Distributed Forces]].

</details>

## Question 5

### (a) A plate with a slot
<!-- q: open id="db50cfdb" marks="5" -->

A plate is 10 cm long and 6 cm high. A slot 2 cm wide and 5 cm high is cut out of it, with its middle 8 cm from the left edge and at half the height. Find the centroid of what is left, measured from the bottom left corner. (5 marks)

<details><summary>Solution</summary>

![The plate with its slot, and the centroid at (4.4, 3).](../../statics/images/g113-m2-slot.svg)

The plate and the slot both balance at half the height, so $\bar y = \mathbf{3 \text{ cm}}$ (1 mark). Count the slot as a **minus** area (1 mark):

$$\begin{aligned}
\bar x &= \frac{\sum Ax}{\sum A} &&\text{put the two parts in} \\
&= \frac{60 \times 5 - 10 \times 8}{60 - 10} &&\text{multiply, and subtract} \\
&= \frac{220}{50} &&\text{divide} \\
&= \mathbf{4.4 \text{ cm}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[statics/06-centroids-and-centres-of-gravity|Centroids and Centres of Gravity]].

</details>

### (b) A steel tube
<!-- q: open id="72998ce2" marks="5" -->

A tube has an outside radius of 5 cm and an inside radius of 3 cm. Find (i) its second moment of area about a line through its centre, across a diameter, (ii) its radius of gyration about that line. ($I = \frac{\pi r^4}{4}$ for a full circle.) (5 marks)

<details><summary>Solution</summary>

**(i)** Take the hole away from the full circle (1 mark):

$$\begin{aligned}
I &= \frac{\pi R^4}{4} - \frac{\pi r^4}{4} &&\text{put the values in} \\
&= \frac{\pi(625 - 81)}{4} &&\text{subtract, multiply, and divide} \\
&= \mathbf{427 \text{ cm}^4}
\end{aligned}$$

This earns (2 marks).

**(ii)** The area is $\pi(25 - 9) = 50.27$ cm² (1 mark), so $k = \sqrt{\dfrac{I}{A}} = \sqrt{\dfrac{427.3}{50.27}} = \mathbf{2.92 \text{ cm}}$ (1 mark).

**Revise:** [[statics/07-moments-of-inertia|Moments of Inertia]].

</details>

### (c) One cut
<!-- q: open id="a45255d8" marks="5" -->

A bridge truss has bottom joints every 4 m and top joints 3 m above them. Its left support gives 800 N. A 300 N load hangs at the first bottom joint, 4 m along. Cut the second panel. Its slanted bar runs from the top at 4 m down to the bottom at 8 m. Find the force in (i) the slanted bar, (ii) the top bar. (5 marks)

<details><summary>Solution</summary>

![The left piece of the bridge, with its three cut bars.](../../statics/images/g113-m2-cut.svg)

**(i)** The slanted bar is 5 m long, so $\sin\theta = 0.6$ (1 mark). Up = down on the left piece:

$$\begin{aligned}
F\sin\theta + 300 &= 800 &&\text{put 0.6 in, and take 300 from both sides} \\
0.6F &= 500 &&\text{divide both sides by 0.6} \\
F &= \mathbf{833 \text{ N, tension}}
\end{aligned}$$

This earns (2 marks).

**(ii)** Moments about the bottom joint at 8 m, where the other two bars meet:

$$\begin{aligned}
3F_{top} &= 800 \times 8 - 300 \times 4 &&\text{multiply, and subtract} \\
3F_{top} &= 5200 &&\text{divide both sides by 3} \\
F_{top} &= \mathbf{1730 \text{ N, compression}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[statics/08-trusses-and-structures|Trusses and Structures]].

</details>

## Question 6

### (a) An evenly loaded floor beam
<!-- q: open id="4a6838c3" marks="5" -->

A beam 8 m long on end supports carries 150 N/m all along. Find (i) the support forces, (ii) the shear force and the bending moment 2 m from the left end, (iii) the greatest bending moment. (5 marks)

<details><summary>Solution</summary>

**(i)** The total is 1200 N, so each support gives $\mathbf{600 \text{ N}}$ (1 mark).

**(ii)** $V = 600 - 150 \times 2 = \mathbf{300 \text{ N}}$ (1 mark). The 300 N on the left piece acts 1 m from the cut:

$$\begin{aligned}
M &= 600 \times 2 - 300 \times 1 &&\text{multiply, and subtract} \\
&= \mathbf{900 \text{ N m}}
\end{aligned}$$

This earns (1 mark).

**(iii)** $V = 0$ at the middle (1 mark), where $M = \dfrac{wL^2}{8} = \dfrac{150 \times 64}{8} = \mathbf{1200 \text{ N m}}$ (1 mark).

**Revise:** [[statics/09-beams-and-cables/01-shear-force-and-bending-moment|Shear Force and Bending Moment]].

</details>

### (b) A tightrope
<!-- q: open id="123d64fc" marks="5" -->

A 400 N acrobat stands at the middle of a light rope with a span of 6 m. Find the tension when the rope sags by (i) 1.25 m, (ii) 0.5 m. (iii) What does this say about a rope that is pulled tighter and tighter? (5 marks)

<details><summary>Solution</summary>

**(i)** Each half carries $V = 200$ N. Moments about the acrobat for one half:

$$\begin{aligned}
H \times 1.25 &= 200 \times 3 &&\text{multiply, then divide both sides by 1.25} \\
H &= 480 \text{ N}
\end{aligned}$$

This earns (1 mark). $T = \sqrt{480^2 + 200^2} = \mathbf{520 \text{ N}}$ (1 mark).

**(ii)** $H = \frac{600}{0.5} = 1200$ N (1 mark), so $T = \sqrt{1200^2 + 200^2} = \mathbf{1220 \text{ N}}$ (1 mark).

**(iii)** The **smaller the sag, the bigger the tension**, with no limit (1 mark).

**Revise:** [[statics/09-beams-and-cables/02-cables|Cables]].

</details>

### (c) A rope round a post
<!-- q: open id="482b4638" marks="5" -->

(i) State two laws of dry friction. (ii) A rope goes twice round a post, with $\mu = 0.25$. A man holds one end with 40 N. What is the greatest pull that he can hold on the other end? (5 marks)

<details><summary>Solution</summary>

**(i)** Any two (2 marks): limiting friction is **proportional to the normal reaction**; it does **not depend on the area** of contact; it depends on the two materials; it acts against the sliding.

**(ii)** Two turns are $\theta = 4\pi = 12.57$ radians (1 mark).

$$\begin{aligned}
T_1 &= T_2\,e^{\mu\theta} &&\text{put the values in} \\
&= 40 \times e^{3.142} &&\text{use the calculator} \\
&= 40 \times 23.14 &&\text{multiply} \\
&= \mathbf{926 \text{ N}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[statics/10-friction|Friction]].

</details>

## About this mock exam

We hold no past paper for GEG 113, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Every number is checked, and every picture drawn, by `scripts/diagrams/geg113_mocks.py`.
