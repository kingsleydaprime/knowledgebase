---
id: bd3439b4-03a1-48bc-b932-2d4a1e534179
kind: exam
minutes: 120
choose: 4
---

# GEG 113 Mock Exam 3

This mock covers all of GEG 113: lines and planes in space, and spheres; vectors, resultants, the dot and cross products, direction cosines and vector functions; Newton's laws, coplanar forces, Lami's theorem and the polygon of forces; rigid bodies, distributed forces, centroids and moments of inertia; and trusses, beams, cables and friction. Sit it closed book, on paper, in one go. You need a simple calculator, with the keys $\sinh$ and $\cosh$. Take $g = 10$ m/s².

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Two pipes that never meet
<!-- q: open id="5b4ee0ed" marks="5" -->

Two straight pipes follow $\mathbf r = (1, 0, 0) + s(0, 1, 1)$ and $\mathbf r = (0, 2, 1) + t(1, 1, 0)$, in metres. Show that they are skew, and find the shortest distance between them. (5 marks)

<details><summary>Solution</summary>

**Not parallel:** $\mathbf d_1\times\mathbf d_2 = (1 \times 0 - 1 \times 1,\ 1 \times 1 - 0 \times 0,\ 0 \times 1 - 1 \times 1) = \mathbf{(-1, 1, -1)}$, which is not zero (2 marks).

**They don't meet:** $\mathbf a_2 - \mathbf a_1 = (-1, 2, 1)$, and $(-1, 2, 1)\cdot(-1, 1, -1) = 1 + 2 - 1 = \mathbf{2}$, which is not zero (1 mark). So they are **skew** (1 mark).

$$\text{distance} = \frac{|(\mathbf a_2 - \mathbf a_1)\cdot(\mathbf d_1\times\mathbf d_2)|}{|\mathbf d_1\times\mathbf d_2|} = \frac{2}{\sqrt3} = \mathbf{1.15 \text{ m}}$$

This earns (1 mark).

**Revise:** [[mathematics/03-geometry-trigonometry/07-analytic-geometry-3d/01-lines-and-planes|Lines and Planes in Space]].

</details>

### (b) A sphere through four corners
<!-- q: open id="41dcda93" marks="5" -->

A sphere passes through $(0, 0, 0)$, $(2, 0, 0)$, $(0, 4, 0)$ and $(0, 0, 6)$. Find its equation, its centre and its radius. (5 marks)

<details><summary>Solution</summary>

Start with $x^2 + y^2 + z^2 + 2ux + 2vy + 2wz + d = 0$ (1 mark). The point $(0, 0, 0)$ gives $d = 0$ (1 mark). Then $(2, 0, 0)$:

$$\begin{aligned}
4 + 4u &= 0 &&\text{take 4 from both sides, then divide by 4} \\
u &= -1
\end{aligned}$$

In the same way, $16 + 8v = 0$ gives $v = -2$, and $36 + 12w = 0$ gives $w = -3$ (1 mark).

The sphere is $\mathbf{x^2 + y^2 + z^2 - 2x - 4y - 6z = 0}$ (1 mark). Its centre is $\mathbf{(1, 2, 3)}$ and its radius is $\sqrt{1 + 4 + 9} = \mathbf{3.74}$ (1 mark).

**Revise:** [[mathematics/03-geometry-trigonometry/07-analytic-geometry-3d/03-spheres|Spheres]].

</details>

### (c) The derivative of a dot product
<!-- q: open id="4f3a95f1" marks="5" -->

$\mathbf u = t\,\mathbf i + t^2\,\mathbf j + \mathbf k$ and $\mathbf v = 2\,\mathbf i + t\,\mathbf j + 3t\,\mathbf k$. Find $\frac{d}{dt}(\mathbf u\cdot\mathbf v)$ (i) with the product rule, (ii) by finding $\mathbf u\cdot\mathbf v$ first. (5 marks)

<details><summary>Solution</summary>

**(i)** $\mathbf u' = (1, 2t, 0)$ and $\mathbf v' = (0, 1, 3)$ (1 mark).

$$\begin{aligned}
\frac{d}{dt}(\mathbf u\cdot\mathbf v) &= \mathbf u'\cdot\mathbf v + \mathbf u\cdot\mathbf v' &&\text{put the vectors in} \\
&= (2 + 2t^2) + (t^2 + 3) &&\text{collect like terms} \\
&= \mathbf{3t^2 + 5}
\end{aligned}$$

This earns (2 marks).

**(ii)** $\mathbf u\cdot\mathbf v = 2t + t^3 + 3t = t^3 + 5t$ (1 mark). Its derivative is $\mathbf{3t^2 + 5}$, the same (1 mark).

**Revise:** [[mathematics/06-calculus/07-vector-calculus/01-vector-functions|Vector Functions]].

</details>

## Question 2

### (a) Pulling along a line
<!-- q: open id="c478b5fb" marks="5" -->

A boat at $A(2, 5)$ is pulled toward $B(8, -3)$ with 20 N, and along the direction $(3, 4)$ with 25 N. Find (i) $\overrightarrow{AB}$ and its length, (ii) both pulls as vectors, (iii) the size of the resultant. (5 marks)

<details><summary>Solution</summary>

**(i)** $\overrightarrow{AB} = (8 - 2, -3 - 5) = \mathbf{(6, -8)}$ (1 mark), with length $\mathbf{10}$ (1 mark).

**(ii)** $20(0.6, -0.8) = \mathbf{(12, -16) \text{ N}}$ (1 mark), and $25(0.6, 0.8) = \mathbf{(15, 20) \text{ N}}$ (1 mark).

**(iii)** The sum is $(27, 4)$, and $\sqrt{729 + 16} = \mathbf{27.3 \text{ N}}$ (1 mark).

**Revise:** [[mathematics/04-linear-algebra/02-vectors/01-vectors-1|Vectors 1]].

</details>

### (b) A shadow and a normal
<!-- q: open id="67501a1f" marks="5" -->

A force is $\mathbf F = (6, 2, 3)$ N, and a rail runs along $\mathbf d = (1, 2, 2)$. Find (i) the part of the force along the rail, (ii) a vector at right angles to both, and check it. (5 marks)

<details><summary>Solution</summary>

**(i)** The rail's length is 3.

$$\begin{aligned}
\text{part along the rail} &= \frac{\mathbf F\cdot\mathbf d}{|\mathbf d|} &&\text{put the values in} \\
&= \frac{6 + 4 + 6}{3} &&\text{add, and divide} \\
&= \mathbf{5.33 \text{ N}}
\end{aligned}$$

This earns (2 marks).

**(ii)** $\mathbf F\times\mathbf d = (2 \times 2 - 3 \times 2,\ 3 \times 1 - 6 \times 2,\ 6 \times 2 - 2 \times 1) = \mathbf{(-2, -9, 10)}$ (2 marks).

**Check:** with $\mathbf F$, $-12 - 18 + 30 = 0$. With $\mathbf d$, $-2 - 18 + 20 = 0$. **Both are zero** ✓ (1 mark).

**Revise:** [[mathematics/04-linear-algebra/02-vectors/03-vectors-3|Vectors 3]].

</details>

### (c) Angles from ratios
<!-- q: open id="fff32c3c" marks="5" -->

The direction ratios of a wire are $1 : 4 : 8$. Find (i) its direction cosines, (ii) the angles it makes with the three axes. (iii) Check that the squares of the cosines add up to 1. (5 marks)

<details><summary>Solution</summary>

**(i)** The length of $(1, 4, 8)$ is $\sqrt{1 + 16 + 64} = 9$ (1 mark). The cosines are $\mathbf{\left(\frac19, \frac49, \frac89\right)}$ (1 mark).

**(ii)** Take the inverse cosine of each: $\mathbf{83.6°}$, $\mathbf{63.6°}$ and $\mathbf{27.3°}$ (2 marks).

**(iii)** $\frac{1 + 16 + 64}{81} = \frac{81}{81} = \mathbf{1}$ (1 mark).

**Revise:** [[mathematics/04-linear-algebra/02-vectors/05-direction-cosines|Direction Cosines]].

</details>

## Question 3

### (a) A small train
<!-- q: open id="daa9b667" marks="5" -->

(i) State Newton's first law. (ii) An engine pulls three trucks in a line on a smooth track with 50 N. The trucks are 5 kg, 3 kg and 2 kg, with the 5 kg one in front. Find the acceleration, and the pull in each of the two joints between the trucks. (5 marks)

<details><summary>Solution</summary>

![The three trucks, pulled with 50 N, with 25 N and 10 N in the joints.](../../statics/images/g113-m3-train.svg)

**(i)** A body stays at rest, or keeps moving at a **steady speed in a straight line**, unless a **resultant force** acts on it (1 mark).

**(ii)** All three together: $50 = 10a$, so $a = \mathbf{5 \text{ m/s}^2}$ (2 marks).

The first joint pulls the last two trucks: $T_1 = ma = 5 \times 5 = \mathbf{25 \text{ N}}$ (1 mark). The second pulls only the last one: $T_2 = 2 \times 5 = \mathbf{10 \text{ N}}$ (1 mark).

**Revise:** [[statics/01-forces-and-newtons-laws|Forces and Newton's Laws]].

</details>

### (b) A crate on a smooth ramp
<!-- q: open id="1bb6ad25" marks="5" -->

A 12 kg crate is held on a smooth ramp by a rope along the ramp, with $\sin\theta = \frac{5}{13}$ and $\cos\theta = \frac{12}{13}$. (i) Draw the free-body diagram. (ii) Find the tension and the push of the ramp. (5 marks)

<details><summary>Solution</summary>

**(i)** Three forces: the **weight** of 120 N straight down, the **tension** up the ramp, and the **normal reaction** at right angles to the ramp (2 marks).

**(ii)** Split the weight along the ramp and across it (1 mark).

Along: $T = W\sin\theta = 120 \times \frac{5}{13} = \mathbf{46.2 \text{ N}}$ (1 mark).

Across: $N = W\cos\theta = 120 \times \frac{12}{13} = \mathbf{111 \text{ N}}$ (1 mark).

**Revise:** [[statics/02-equilibrium-of-coplanar-forces|Equilibrium of Coplanar Forces]].

</details>

### (c) A ball against a wall
<!-- q: open id="ab363894" marks="5" -->

A smooth ball of weight 60 N hangs against a smooth wall by a string that makes 25° with the wall. Use Lami's theorem to find the tension $T$ and the push $N$ of the wall. (5 marks)

<details><summary>Solution</summary>

Three forces act through the ball's middle: $T$, $N$ and 60 N (1 mark). The angle between $N$ and the weight is 90°. Between $T$ and the weight it is $180° - 25° = 155°$, and between $T$ and $N$ it is $90° + 25° = 115°$ (1 mark).

$$\begin{aligned}
\frac{T}{\sin90°} &= \frac{N}{\sin155°} = \frac{60}{\sin115°} &&\text{divide 60 by sin 115°} \\
\frac{T}{\sin90°} &= \frac{N}{\sin155°} = 66.2 &&\text{multiply by each sine} \\
T &= \mathbf{66.2 \text{ N}}, \quad N = \mathbf{28.0 \text{ N}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[statics/03-lamis-theorem-and-the-polygon-of-forces|Lami's Theorem and the Polygon of Forces]].

</details>

## Question 4

### (a) The missing side
<!-- q: open id="644e312f" marks="5" -->

A body is kept still by four forces: 15 N to the right, 8 N up, 4 N to the left, and a fourth force $X$. Sketch the polygon of forces, and find $X$ and its direction. (5 marks)

<details><summary>Solution</summary>

![Three forces tip to tail, with X closing the polygon back to the start.](../../statics/images/g113-m3-polygon.svg)

The body is still, so the polygon must **close** (1 mark). The first three arrows, drawn tip to tail (1 mark), end 11 to the right and 8 up (1 mark). So $X$ goes 11 to the left and 8 down:

$X = \sqrt{121 + 64} = \mathbf{13.6 \text{ N}}$ (1 mark), at $\tan^{-1}\frac{8}{11} = \mathbf{36.0°}$ below the left (1 mark).

**Revise:** [[statics/03-lamis-theorem-and-the-polygon-of-forces|Lami's Theorem and the Polygon of Forces]].

</details>

### (b) A long ladder
<!-- q: open id="998f45c5" marks="5" -->

A ladder 10 m long weighs 300 N. It leans on a smooth wall with its foot 6 m from the wall, on rough ground. A 500 N woman stands at its middle. Find the push of the wall, and the push and the friction of the ground. (5 marks)

<details><summary>Solution</summary>

The top is $\sqrt{100 - 36} = 8$ m up (1 mark). Both weights act 3 m across from the foot. Moments about the foot:

$$\begin{aligned}
8S &= 300 \times 3 + 500 \times 3 &&\text{multiply, and add} \\
8S &= 2400 &&\text{divide both sides by 8} \\
S &= \mathbf{300 \text{ N}}
\end{aligned}$$

This earns (2 marks). Up: $N = 300 + 500 = \mathbf{800 \text{ N}}$ (1 mark). Across: $F = S = \mathbf{300 \text{ N}}$, toward the wall (1 mark).

**Revise:** [[statics/04-equilibrium-of-rigid-bodies|Equilibrium of Rigid Bodies]].

</details>

### (c) Water behind a gate
<!-- q: open id="0e5daea2" marks="5" -->

A gate 2 m wide holds back water 3 m deep. Water weighs 10 000 N/m³. (i) Find the load per metre of depth at the bottom. (ii) Find the resultant push, and how high above the bottom it acts. (iii) Why is the gate made thickest at the bottom? (5 marks)

<details><summary>Solution</summary>

**(i)** The pressure at the bottom is $10\,000 \times 3 = 30\,000$ N/m². Over a width of 2 m, that is $\mathbf{60\,000 \text{ N/m}}$ (1 mark).

**(ii)** The load diagram is a triangle, 0 at the top and 60 000 N/m at the bottom:

$$\begin{aligned}
\text{push} &= \tfrac12 \times \text{depth} \times \text{greatest load} &&\text{put the values in} \\
&= \tfrac12 \times 3 \times 60\,000 &&\text{multiply} \\
&= \mathbf{90\,000 \text{ N}}
\end{aligned}$$

This earns (2 marks). It acts a third of the way up: $\mathbf{1 \text{ m}}$ above the bottom (1 mark).

**(iii)** The pressure **grows with depth**, so the bottom is pushed hardest (1 mark).

**Revise:** [[statics/05-distributed-forces|Distributed Forces]].

</details>

## Question 5

### (a) Under a root curve
<!-- q: open id="8dce5ecb" marks="5" -->

Find the centroid of the area under $y = \sqrt x$ from $x = 0$ to $x = 4$. (5 marks)

<details><summary>Solution</summary>

![The area under y = √x, with its centroid at (2.4, 0.75).](../../statics/images/g113-m3-root.svg)

$A = \int_0^4 \sqrt x\,dx = \left[\frac23x^{3/2}\right]_0^4 = \frac{16}{3}$ (1 mark).

$$\begin{aligned}
\bar x &= \frac{1}{A}\int_0^4 xy\,dx &&\text{put the curve in} \\
&= \frac{3}{16}\left[\tfrac25x^{5/2}\right]_0^4 &&\text{put the limits in} \\
&= \frac{3}{16} \times \frac{64}{5} &&\text{multiply} \\
&= \mathbf{2.4}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\bar y &= \frac{1}{A}\int_0^4 \tfrac12y^2\,dx &&\text{put the curve in} \\
&= \frac{3}{16}\left[\tfrac14x^2\right]_0^4 &&\text{put the limits in} \\
&= \frac{3}{16} \times 4 &&\text{multiply} \\
&= \mathbf{0.75}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[statics/06-centroids-and-centres-of-gravity|Centroids and Centres of Gravity]].

</details>

### (b) An I-beam
<!-- q: open id="17bba0ec" marks="5" -->

An I-shaped section is 10 cm wide and 20 cm deep. Its top and bottom bars are 2 cm thick, and the upright web between them is 2 cm wide. Find (i) its second moment of area about the level line through its centre, (ii) its radius of gyration about that line. (5 marks)

<details><summary>Solution</summary>

**(i)** Take the full rectangle, and take away the two gaps beside the web. Together the gaps are 8 cm wide and 16 cm deep (1 mark).

$$\begin{aligned}
I &= \frac{bh^3}{12} - \frac{b_1h_1^3}{12} &&\text{put the values in} \\
&= \frac{10 \times 8000}{12} - \frac{8 \times 4096}{12} &&\text{multiply, and divide} \\
&= 6667 - 2731 &&\text{subtract} \\
&= \mathbf{3936 \text{ cm}^4}
\end{aligned}$$

This earns (2 marks).

**(ii)** $A = 200 - 128 = 72$ cm² (1 mark), so $k = \sqrt{\dfrac{3936}{72}} = \mathbf{7.39 \text{ cm}}$ (1 mark).

**Revise:** [[statics/07-moments-of-inertia|Moments of Inertia]].

</details>

### (c) A bracket, and a count
<!-- q: open id="c0c63214" marks="5" -->

(i) A plane truss has 9 members, 3 support forces and 6 joints. Is it statically determinate? (ii) Two bars hold a 500 N load at $C$, 2.4 m from a wall. The bar $AC$ is level, and the bar $BC$ rises to the wall, 1 m above $A$. Find both forces, and say which bar could be a cable. (5 marks)

<details><summary>Solution</summary>

**(i)** $m + r = 9 + 3 = 12$ and $2j = 12$. They are equal, so **yes** (1 mark).

**(ii)** $BC$ is $\sqrt{2.4^2 + 1^2} = 2.6$ m long, so $\sin\theta = \frac{5}{13}$ and $\cos\theta = \frac{12}{13}$ (1 mark). At $C$:

$$\begin{aligned}
F_{BC}\sin\theta &= W &&\text{put the values in} \\
\tfrac{5}{13}F_{BC} &= 500 &&\text{multiply both sides by 13/5} \\
F_{BC} &= \mathbf{1300 \text{ N, tension}}
\end{aligned}$$

This earns (1 mark). $F_{AC} = 1300 \times \frac{12}{13} = \mathbf{1200 \text{ N, compression}}$ (1 mark). Only **$BC$** could be a cable, because a cable can't push (1 mark).

**Revise:** [[statics/08-trusses-and-structures|Trusses and Structures]].

</details>

## Question 6

### (a) A diving board
<!-- q: open id="a73f3418" marks="5" -->

A diving board sticks out 4 m from its fixed end. It weighs 80 N/m, and a 150 N child stands at the free end. Find the shear force and the bending moment at the fixed end, and sketch both diagrams. (5 marks)

<details><summary>Solution</summary>

![The shear diagram, falling from 470 N to 150 N, and the bending diagram, from −1240 N m at the fixed end to 0.](../../statics/images/g113-m3-board.svg)

$V = 80 \times 4 + 150 = \mathbf{470 \text{ N}}$ (1 mark). The board's 320 N acts 2 m from the fixed end, and the board bends like a frown:

$$\begin{aligned}
M &= -(320 \times 2 + 150 \times 4) &&\text{multiply} \\
&= -(640 + 600) &&\text{add} \\
&= \mathbf{-1240 \text{ N m}}
\end{aligned}$$

This earns (2 marks). The shear is a **straight line** from 470 N down to 150 N (1 mark). The bending is a **curve** from −1240 N m to 0 at the free end (1 mark).

**Revise:** [[statics/09-beams-and-cables/01-shear-force-and-bending-moment|Shear Force and Bending Moment]].

</details>

### (b) A heavy chain
<!-- q: open id="aae29736" marks="5" -->

A chain weighs 10 N/m and hangs between two level points 60 m apart. The pull at its lowest point is 300 N. Find its sag, its length and its greatest tension. (5 marks)

<details><summary>Solution</summary>

$c = \dfrac{H}{w} = \dfrac{300}{10} = 30$ m, and $x = 30$ m at a support (1 mark).

$$\begin{aligned}
y &= c\cosh\frac{x}{c} &&\text{put the values in} \\
&= 30\cosh1 &&\text{use the calculator} \\
&= 46.29 \text{ m}
\end{aligned}$$

This earns (1 mark). **Sag:** $46.29 - 30 = \mathbf{16.3 \text{ m}}$ (1 mark).

**Length:** $2c\sinh\dfrac{x}{c} = 60\sinh1 = \mathbf{70.5 \text{ m}}$ (1 mark).

**Greatest tension:** $T = wy = 10 \times 46.29 = \mathbf{463 \text{ N}}$ (1 mark).

**Revise:** [[statics/09-beams-and-cables/02-cables|Cables]].

</details>

### (c) Push it or pull it?
<!-- q: open id="a43415c1" marks="5" -->

A 300 N box is on a level floor with $\mu_s = 0.4$. (i) What level push starts it moving? (ii) What pull starts it moving, on a rope that slopes upward with $\sin\theta = 0.6$ and $\cos\theta = 0.8$? (iii) Why are they different? (5 marks)

<details><summary>Solution</summary>

**(i)** $P = \mu_sN = 0.4 \times 300 = \mathbf{120 \text{ N}}$ (1 mark).

**(ii)** The rope lifts too, so $N = 300 - 0.6T$ (1 mark).

$$\begin{aligned}
0.8T &= 0.4(300 - 0.6T) &&\text{open the bracket} \\
0.8T &= 120 - 0.24T &&\text{add 0.24T to both sides} \\
1.04T &= 120 &&\text{divide both sides by 1.04} \\
T &= \mathbf{115 \text{ N}}
\end{aligned}$$

This earns (2 marks).

**(iii)** The slanted rope **takes some weight off the floor**, so $N$ and the friction are smaller (1 mark).

**Revise:** [[statics/10-friction|Friction]].

</details>

## About this mock exam

We hold no past paper for GEG 113, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Every number is checked, and every picture drawn, by `scripts/diagrams/geg113_mocks.py`.
