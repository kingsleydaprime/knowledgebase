---
id: d66724b4-0e57-418c-b944-596bfc6431f7
kind: exam
minutes: 120
choose: 4
---

# LAG-GET 103 Mock Exam 3

This mock covers all of LAG-GET 103: vectors and direction cosines, linear independence, scalar and vector products, vector functions, lines and circles, the conic sections, the kinematics of a particle, motion under gravity and through air, simple harmonic motion, the elastic string and the pendulum, and impact. Sit it closed book, on paper, in one go. You need a simple calculator. Take $g = 10$ m/s² unless a question says otherwise.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Inside a cube
<!-- q: open id="2d8b7861" marks="8" -->

(i) A line makes the same acute angle with all three axes. Find its direction cosines and that angle. (ii) Find the acute angle between the diagonals $(1, 1, 1)$ and $(1, 1, -1)$ of a cube. (iii) A force of 52 N acts along $(1, 1, 1)$. Find each of its components. (8 marks)

<details><summary>Solution</summary>

**(i)** $l = m = n$, so:

$$\begin{aligned}
l^2 + m^2 + n^2 &= 1 &&\text{all three are equal} \\
3l^2 &= 1 &&\text{divide both sides by 3, and take the positive root} \\
l &= \frac{1}{\sqrt3} &&\text{work it out} \\
&= 0.577
\end{aligned}$$

So the direction cosines are $\mathbf{(0.577, 0.577, 0.577)}$ (2 marks), and the angle is $\cos^{-1}0.577 = \mathbf{54.7°}$ (1 mark).

**(ii)** Both lengths are $\sqrt3$ (1 mark).

$$\begin{aligned}
\cos\theta &= l_1l_2 + m_1m_2 + n_1n_2 &&\text{put the values in} \\
&= \frac{1 + 1 - 1}{3} &&\text{add} \\
&= \tfrac13 &&\text{take } \cos^{-1} \\
\theta &= \mathbf{70.5°}
\end{aligned}$$

This earns (2 marks).

**(iii)** $52 \times 0.5774 = \mathbf{30.0 \text{ N}}$ along each axis (2 marks).

**Revise:** [[mathematics/04-linear-algebra/02-vectors/05-direction-cosines|Direction Cosines]].

</details>

### (b) Three directions of a robot
<!-- q: open id="c358fc13" marks="7" -->

A robot can move along $\mathbf a = (1, 1, 0)$, $\mathbf b = (0, 1, 1)$ and $\mathbf c = (1, 0, 1)$. (i) Show that these are linearly independent. (ii) How must it combine them to reach $(3, 5, 4)$? (7 marks)

<details><summary>Solution</summary>

**(i)** Put $p\mathbf a + q\mathbf b + r\mathbf c = \mathbf 0$ (1 mark). The three parts give $p + r = 0$, $p + q = 0$ and $q + r = 0$ (1 mark).

From the first two, $r = -p$ and $q = -p$. The third is then $-2p = 0$, so $p = 0$, and $q = r = 0$. **Only zeros work**, so they are independent (2 marks).

**(ii)** Now $p + r = 3$, $p + q = 5$ and $q + r = 4$ (1 mark).

$$\begin{aligned}
(p + r) + (p + q) + (q + r) &= 3 + 5 + 4 &&\text{collect like terms} \\
2(p + q + r) &= 12 &&\text{divide both sides by 2} \\
p + q + r &= 6
\end{aligned}$$

Take each equation away from this: $q = 6 - 3 = 3$, $r = 6 - 5 = 1$, $p = 6 - 4 = 2$. So $\mathbf{(3, 5, 4) = 2a + 3b + c}$ (2 marks).

**Revise:** [[mathematics/04-linear-algebra/04-vector-spaces/01-vector-spaces|Vector Spaces]].

</details>

## Question 2

### (a) Work and turning
<!-- q: open id="64e318cd" marks="8" -->

A force $\mathbf F = (2, 3, -1)$ N moves a box through $\mathbf d = (4, -1, 2)$ m. (i) Find the work done, $\mathbf F\cdot\mathbf d$. (ii) Find the angle between $\mathbf F$ and $\mathbf d$. (iii) The same force acts at the point $\mathbf r = (1, 2, 0)$. Find its moment $\mathbf r\times\mathbf F$, and the size of the moment. (8 marks)

<details><summary>Solution</summary>

**(i)** $\mathbf F\cdot\mathbf d = 2(4) + 3(-1) + (-1)(2) = 8 - 3 - 2 = \mathbf{3 \text{ J}}$ (2 marks).

**(ii)** The lengths are $\sqrt{14}$ and $\sqrt{21}$ (1 mark).

$$\begin{aligned}
\cos\theta &= \frac{\mathbf F\cdot\mathbf d}{|\mathbf F||\mathbf d|} &&\text{put the values in} \\
&= \frac{3}{\sqrt{294}} &&\text{take } \cos^{-1} \\
\theta &= \mathbf{79.9°}
\end{aligned}$$

This earns (2 marks).

**(iii)**

$$\begin{aligned}
\mathbf r\times\mathbf F &= (r_yF_z - r_zF_y,\ r_zF_x - r_xF_z,\ r_xF_y - r_yF_x) &&\text{put the values in} \\
&= (-2 - 0,\ 0 + 1,\ 3 - 4) &&\text{work it out} \\
&= \mathbf{(-2, 1, -1) \text{ N m}}
\end{aligned}$$

This earns (2 marks). Its size is $\sqrt{4 + 1 + 1} = \mathbf{2.45 \text{ N m}}$ (1 mark).

**Revise:** [[mathematics/04-linear-algebra/02-vectors/03-vectors-3|Vectors 3]].

</details>

### (b) A drone goes up in circles
<!-- q: open id="a23a7e6e" marks="7" -->

A drone is at $\mathbf r = 5\cos t\,\mathbf i + 5\sin t\,\mathbf j + 12t\,\mathbf k$ metres after $t$ seconds. (i) Show that its speed is constant. (ii) How long is its path in the first 10 s? (iii) Show that its acceleration is always at right angles to its velocity. (7 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
\mathbf v &= \frac{d\mathbf r}{dt} &&\text{differentiate each component} \\
&= (-5\sin t,\ 5\cos t,\ 12)
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
|\mathbf v| &= \sqrt{25\sin^2t + 25\cos^2t + 144} &&\sin^2 + \cos^2 = 1 \\
&= \sqrt{169} &&\text{take the root} \\
&= \mathbf{13 \text{ m/s}}
\end{aligned}$$

There is no $t$ in it, so it is constant (2 marks).

**(ii)** $13 \times 10 = \mathbf{130 \text{ m}}$ (1 mark).

**(iii)** $\mathbf a = (-5\cos t, -5\sin t, 0)$ (1 mark).

$$\begin{aligned}
\mathbf a\cdot\mathbf v &= 25\sin t\cos t - 25\sin t\cos t + 0 &&\text{subtract} \\
&= \mathbf{0}
\end{aligned}$$

The dot product is 0, so they are at right angles (2 marks).

**Revise:** [[mathematics/06-calculus/07-vector-calculus/01-vector-functions|Vector Functions]].

</details>

## Question 3

### (a) A circle that must touch a road
<!-- q: open id="0e22bf91" marks="7" -->

A round pond has its centre at $(2, 1)$ and just touches the straight road $3x + 4y = 35$. Find (i) its radius, (ii) its equation, (iii) the point where it touches the road. (7 marks)

<details><summary>Solution</summary>

**(i)** The radius is the shortest distance from the centre to the road (1 mark).

$$\begin{aligned}
d &= \frac{|ax_0 + by_0 + c|}{\sqrt{a^2 + b^2}} &&\text{put the values in} \\
&= \frac{|6 + 4 - 35|}{5} &&\text{work it out} \\
&= \mathbf{5}
\end{aligned}$$

This earns (2 marks).

**(ii)** $\mathbf{(x - 2)^2 + (y - 1)^2 = 25}$ (1 mark).

**(iii)** The radius to that point is at right angles to the road. The road has gradient $-\frac34$, so the radius has gradient $\frac43$: 3 across and 4 up, which is exactly 5 long (2 marks). So the point is $(2 + 3, 1 + 4) = \mathbf{(5, 5)}$ (1 mark). Check: $15 + 20 = 35$. ✓

**Revise:** [[mathematics/03-geometry-trigonometry/03-coordinate-geometry/01-coordinate-geometry|Coordinate Geometry]].

</details>

### (b) A bang at night
<!-- q: open id="54b8daca" marks="8" -->

(i) Two guards stand 2000 m apart. One hears a bang 4 s before the other. Sound travels at 340 m/s. Find the equation of the hyperbola that the bang lies on. (ii) Find the tangent and the normal to $\dfrac{x^2}{3} - \dfrac{y^2}{2} = 1$ at $(3, 2)$. (8 marks)

<details><summary>Solution</summary>

**(i)** The difference of the distances is $4 \times 340 = 1360$ m, so $2a = 1360$ and $a = 680$ (1 mark). Also $2c = 2000$, so $c = 1000$ (1 mark).

$$\begin{aligned}
b^2 &= c^2 - a^2 &&\text{put the values in} \\
&= 1\,000\,000 - 462\,400 &&\text{subtract} \\
&= 537\,600
\end{aligned}$$

So it is $\mathbf{\dfrac{x^2}{462\,400} - \dfrac{y^2}{537\,600} = 1}$ (2 marks), on the branch nearer to the guard who heard it first.

**(ii)**

$$\begin{aligned}
m &= \frac{b^2x_1}{a^2y_1} &&\text{put the values in} \\
&= \frac{2 \times 3}{3 \times 2} &&\text{work it out} \\
&= 1
\end{aligned}$$

This earns (2 marks). Tangent: $\mathbf{y = x - 1}$ (1 mark). Normal: $\mathbf{y = -x + 5}$ (1 mark).

![The right branch of the hyperbola, with the tangent y = x − 1 and the normal y = −x + 5 at (3, 2).](../../mathematics/images/lg103-m3-hyperbola.svg)

**Revise:** [[mathematics/03-geometry-trigonometry/03-coordinate-geometry/02-conic-sections/03-conic-sections-3|Conic Sections 3]].

</details>

## Question 4

### (a) Find the centre
<!-- q: open id="18648c14" marks="7" -->

(i) Show that $4x^2 + y^2 - 8x + 6y - 3 = 0$ is an ellipse, and find its centre, its semi-axes and its foci. (ii) Find the focus and the directrix of $y^2 = 20x$. (7 marks)

<details><summary>Solution</summary>

**(i)** 4 and 1 have the same sign and are not equal, so it is an ellipse (1 mark).

$$\begin{aligned}
4(x^2 - 2x) + (y^2 + 6y) &= 3 &&\text{complete both squares: add 4 and 9 to both sides} \\
4(x - 1)^2 + (y + 3)^2 &= 16 &&\text{divide both sides by 16} \\
\frac{(x - 1)^2}{4} + \frac{(y + 3)^2}{16} &= 1
\end{aligned}$$

This earns (2 marks). The centre is $\mathbf{(1, -3)}$, and the semi-axes are $\mathbf{4}$, upright, and $\mathbf{2}$ (1 mark). $c = \sqrt{16 - 4} = 3.46$, so the foci are $\mathbf{(1, 0.46)}$ and $\mathbf{(1, -6.46)}$ (1 mark).

**(ii)** $4a = 20$, so $a = 5$: focus $\mathbf{(5, 0)}$ (1 mark), directrix $\mathbf{x = -5}$ (1 mark).

**Revise:** [[mathematics/03-geometry-trigonometry/03-coordinate-geometry/02-conic-sections/02-conic-sections-2|Conic Sections 2]], [[mathematics/03-geometry-trigonometry/03-coordinate-geometry/02-conic-sections/01-conic-sections-1|Conic Sections 1]].

</details>

### (b) Across the river
<!-- q: open id="d10fee7f" marks="8" -->

A river is 60 m wide and flows at 3 m/s. A boat moves at 4 m/s through the water. (i) The boat points straight across. Find how long it takes, how far downstream it lands, and its speed over the ground. (ii) At what angle must it point to go straight across, and how long does that take? (8 marks)

<details><summary>Solution</summary>

![Left: pointing across, 4 and 3 add up to 5 at a slant. Right: pointing upstream, the boat goes straight across at 2.65 m/s.](../../mathematics/images/lg103-m3-river.svg)

**(i)** Only the 4 m/s takes it across: $t = \frac{60}{4} = \mathbf{15 \text{ s}}$ (1 mark). In that time the river carries it $3 \times 15 = \mathbf{45 \text{ m}}$ (1 mark). Its speed over the ground is $\sqrt{4^2 + 3^2} = \mathbf{5 \text{ m/s}}$ (2 marks).

**(ii)** The upstream part of the 4 m/s must cancel the river:

$$\begin{aligned}
4\sin\theta &= 3 &&\text{divide both sides by 4, and take } \sin^{-1} \\
\theta &= \mathbf{48.6°} \text{ upstream of straight across}
\end{aligned}$$

This earns (2 marks). Across the river it now has $\sqrt{4^2 - 3^2} = 2.65$ m/s (1 mark), so it takes $\dfrac{60}{2.646} = \mathbf{22.7 \text{ s}}$ (1 mark).

**Revise:** [[rigid-body-dynamics/01-kinematics-of-a-particle/02-kinematics-of-a-particle-2|Kinematics of a Particle 2]].

</details>

## Question 5

### (a) Dropped from a tall tower
<!-- q: open id="a6fd5b7c" marks="8" -->

A ball falls from rest. The air resists it with a force $mkv$, with $k = 0.2$. Find (i) its terminal velocity, (ii) its speed after 5 s, (iii) how far it has fallen by then. (iv) How far would it have fallen without air? (8 marks)

<details><summary>Solution</summary>

**(i)** $\dfrac{dv}{dt} = 10 - 0.2v$ (1 mark). It is 0 when $v = \dfrac{10}{0.2} = \mathbf{50 \text{ m/s}}$ (1 mark).

**(ii)**

$$\begin{aligned}
\frac{dv}{dt} &= 0.2(50 - v) &&\text{separate the variables, and integrate} \\
-\ln(50 - v) &= 0.2t + C &&v = 0 \text{ at } t = 0 \text{, so } C = -\ln50 \text{. Rearrange} \\
v &= 50\left(1 - e^{-0.2t}\right) &&\text{put } t = 5 \text{ in} \\
&= 50(1 - e^{-1}) &&\text{work it out} \\
&= \mathbf{31.6 \text{ m/s}}
\end{aligned}$$

This earns (3 marks).

**(iii)**

$$\begin{aligned}
x &= \int_0^5 50\left(1 - e^{-0.2t}\right)dt &&\text{integrate} \\
&= \left[50t + 250e^{-0.2t}\right]_0^5 &&\text{put the limits in} \\
&= 250 + 91.97 - 250 &&\text{work it out} \\
&= \mathbf{92.0 \text{ m}}
\end{aligned}$$

This earns (2 marks).

**(iv)** $\frac12gt^2 = 5 \times 25 = \mathbf{125 \text{ m}}$ (1 mark).

**Revise:** [[rigid-body-dynamics/02-kinetics-of-a-particle/02-kinetics-of-a-particle-2|Kinetics of a Particle 2]].

</details>

### (b) A block on a spring
<!-- q: open id="8024f7f8" marks="7" -->

A 0.4 kg block is on a spring with $k = 160$ N/m, on a smooth table. It is pulled out 0.05 m and let go. Find (i) $\omega$ and the period, (ii) the total energy, (iii) the speed when it is 0.03 m out, (iv) how far out it is when its kinetic and potential energies are equal. (7 marks)

<details><summary>Solution</summary>

**(i)** $\omega^2 = \dfrac km = \dfrac{160}{0.4} = 400$, so $\omega = \mathbf{20 \text{ rad/s}}$ (1 mark) and $T = \dfrac{2\pi}{20} = \mathbf{0.314 \text{ s}}$ (1 mark).

**(ii)** $E = \frac12kA^2 = \frac12(160)(0.0025) = \mathbf{0.2 \text{ J}}$ (1 mark).

**(iii)**

$$\begin{aligned}
v^2 &= \omega^2(A^2 - x^2) &&\text{put the values in} \\
&= 400(0.0025 - 0.0009) &&\text{work it out, and take the positive root} \\
v &= \mathbf{0.8 \text{ m/s}}
\end{aligned}$$

This earns (2 marks).

**(iv)** The spring then holds half of the energy: $x^2 = \frac12A^2$, so $x = \dfrac{0.05}{\sqrt2} = \mathbf{0.0354 \text{ m}}$ (2 marks).

**Revise:** [[physics/13-simple-harmonic-motion|Simple Harmonic Motion]].

</details>

## Question 6

### (a) The jump
<!-- q: open id="f641360a" marks="8" -->

A 50 kg jumper steps off a platform, tied to it by an elastic rope with natural length 12 m and modulus 2000 N. Find (i) how far below the platform they stop, (ii) their acceleration at that moment, (iii) their greatest speed. (8 marks)

<details><summary>Solution</summary>

**(i)** Let $x$ be the greatest extension. All the height lost has become energy in the rope.

$$\begin{aligned}
mg(l + x) &= \frac{\lambda x^2}{2l} &&\text{put the values in} \\
500(12 + x) &= \frac{2000x^2}{24} &&\text{multiply both sides by 24, and divide by 500} \\
24(12 + x) &= 4x^2 &&\text{divide both sides by 4, and collect on the right} \\
0 &= x^2 - 6x - 72 &&\text{factorise} \\
0 &= (x - 12)(x + 6)
\end{aligned}$$

This earns (2 marks). So $x = 12$, and they stop $12 + 12 = \mathbf{24 \text{ m}}$ below (1 mark).

**(ii)** The tension is $\dfrac{2000 \times 12}{12} = 2000$ N (1 mark). So $a = \dfrac{2000 - 500}{50} = \mathbf{30 \text{ m/s}^2}$, upwards (1 mark).

**(iii)** They are fastest when the tension equals the weight: $\dfrac{2000x}{12} = 500$, so $x = 3$ m (1 mark).

$$\begin{aligned}
\tfrac12mv^2 &= mg(l + x) - \frac{\lambda x^2}{2l} &&\text{put the values in} \\
25v^2 &= 7500 - 750 &&\text{subtract, then divide both sides by 25} \\
v^2 &= 270 &&\text{take the positive root} \\
v &= \mathbf{16.4 \text{ m/s}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[rigid-body-dynamics/17-the-elastic-string-and-the-simple-pendulum|The Elastic String and the Simple Pendulum]].

</details>

### (b) Bumper cars
<!-- q: open id="b8db9be9" marks="7" -->

Treat two bumper cars as smooth spheres that meet head-on. One has a mass of 300 kg and moves at 4 m/s. The other has a mass of 100 kg and comes the other way at 8 m/s. $e = 0.5$. Find (i) both velocities after, (ii) the impulse on the lighter car, (iii) the energy lost. (7 marks)

<details><summary>Solution</summary>

The way that the heavy car goes is positive.

**(i)**

- Momentum: $300(4) + 100(-8) = 300v_1 + 100v_2$, so $3v_1 + v_2 = 4$ (1 mark).
- Restitution: $v_2 - v_1 = 0.5(4 + 8) = 6$ (1 mark).

$$\begin{aligned}
3v_1 + v_2 &= 4 &&\text{put } v_2 = v_1 + 6 \text{ in} \\
4v_1 + 6 &= 4 &&\text{take 6 from both sides, then divide by 4} \\
v_1 &= \mathbf{-0.5 \text{ m/s}}
\end{aligned}$$

So the heavy car goes slowly backwards, and $v_2 = -0.5 + 6 = \mathbf{5.5 \text{ m/s}}$ (2 marks).

**(ii)** $J = mv - mu = 100(5.5) - 100(-8) = \mathbf{1350 \text{ N s}}$ (1 mark).

**(iii)** Before: $\frac12(300)(16) + \frac12(100)(64) = 5600$ J. After: $\frac12(300)(0.25) + \frac12(100)(30.25) = 1550$ J. Lost: $\mathbf{4050 \text{ J}}$ (2 marks).

**Revise:** [[rigid-body-dynamics/04-impulsive-motion|Impulsive Motion]].

</details>

## About this mock exam

We hold no past paper for LAG-GET 103, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Every number is checked, and every picture drawn, by `scripts/diagrams/lagget103_mocks.py`.
