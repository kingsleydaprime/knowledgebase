---
id: e088efad-f192-4750-988b-20bb7b13f513
kind: exam
minutes: 120
choose: 4
---

# LAG-GET 103 Mock Exam 1

This mock covers all of LAG-GET 103: vectors and direction cosines, linear independence, scalar and vector products, vector functions, lines and circles, the conic sections, the kinematics of a particle, motion under gravity and through air, simple harmonic motion, the elastic string and the pendulum, and impact. Sit it closed book, on paper, in one go. You need a simple calculator. Take $g = 10$ m/s² unless a question says otherwise.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) A pipe across a room
<!-- q: open id="e8d3b11b" marks="8" -->

A straight pipe runs from $A(1, 0, 2)$ to $B(3, 6, 5)$, in metres, with $z$ upwards. Find (i) its length, (ii) its direction cosines, (iii) its angle with the vertical, (iv) the components of a force of 210 N along it, from $A$ to $B$. (8 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
\overrightarrow{AB} &= B - A &&\text{put the values in} \\
&= (3 - 1,\ 6 - 0,\ 5 - 2) &&\text{subtract} \\
&= (2, 6, 3) &&\text{find the length, } \sqrt{4 + 36 + 9} \\
|\overrightarrow{AB}| &= \mathbf{7 \text{ m}}
\end{aligned}$$

This earns (3 marks).

**(ii)** Divide each component by 7: $\mathbf{\left(\frac27, \frac67, \frac37\right)}$ (2 marks).

**(iii)** $\cos\gamma = \frac37$, so $\gamma = \mathbf{64.6°}$ (1 mark).

**(iv)** $210\left(\frac27, \frac67, \frac37\right) = \mathbf{(60, 180, 90) \text{ N}}$ (2 marks).

**Revise:** [[mathematics/04-linear-algebra/02-vectors/05-direction-cosines|Direction Cosines]].

</details>

### (b) A new direction, or not?
<!-- q: open id="121dd4c4" marks="7" -->

Let $\mathbf u = (1, 2, 1)$, $\mathbf v = (2, 1, 3)$ and $\mathbf w = (4, 5, 5)$. (i) What does "linearly independent" mean? (ii) Show that $\mathbf u$, $\mathbf v$ and $\mathbf w$ are dependent. (iii) Show that $\mathbf u$, $\mathbf v$ and $\mathbf k = (0, 0, 1)$ are independent. (7 marks)

<details><summary>Solution</summary>

**(i)** The only way to make $c_1\mathbf u + c_2\mathbf v + c_3\mathbf w = \mathbf 0$ is with **all the numbers equal to 0** (2 marks). So none of the vectors is a mix of the others.

**(ii)** Try $\mathbf w = a\mathbf u + b\mathbf v$. The first two parts give $a + 2b = 4$ and $2a + b = 5$, so $a = 2$ and $b = 1$ (1 mark). The third part agrees: $2(1) + 1(3) = 5$. So $\mathbf{w = 2u + v}$, and they are dependent (1 mark).

**(iii)** Put $c_1\mathbf u + c_2\mathbf v + c_3\mathbf k = \mathbf 0$. The first two parts give $c_1 + 2c_2 = 0$ and $2c_1 + c_2 = 0$ (1 mark). Take twice the first from the second: $-3c_2 = 0$, so $c_2 = 0$ and $c_1 = 0$ (1 mark). The third part is then $c_3 = 0$. **All three are 0**, so they are independent (1 mark).

**Revise:** [[mathematics/04-linear-algebra/04-vector-spaces/01-vector-spaces|Vector Spaces]].

</details>

## Question 2

### (a) Two products
<!-- q: open id="ae97a7cc" marks="8" -->

Let $\mathbf a = (1, 2, 2)$ and $\mathbf b = (3, 0, 4)$. Find (i) $\mathbf a\cdot\mathbf b$, (ii) the angle between them, (iii) $\mathbf a\times\mathbf b$, (iv) the area of the triangle with sides $\mathbf a$ and $\mathbf b$. (8 marks)

<details><summary>Solution</summary>

**(i)** $\mathbf a\cdot\mathbf b = 1(3) + 2(0) + 2(4) = \mathbf{11}$ (1 mark).

**(ii)** The lengths are $|\mathbf a| = 3$ and $|\mathbf b| = 5$ (1 mark).

$$\begin{aligned}
\cos\theta &= \frac{\mathbf a\cdot\mathbf b}{|\mathbf a||\mathbf b|} &&\text{put the values in} \\
&= \frac{11}{15} &&\text{take } \cos^{-1} \\
\theta &= \mathbf{42.8°}
\end{aligned}$$

This earns (2 marks).

**(iii)**

$$\begin{aligned}
\mathbf a\times\mathbf b &= (a_yb_z - a_zb_y,\ a_zb_x - a_xb_z,\ a_xb_y - a_yb_x) &&\text{put the values in} \\
&= (8 - 0,\ 6 - 4,\ 0 - 6) &&\text{subtract} \\
&= \mathbf{(8, 2, -6)}
\end{aligned}$$

This earns (2 marks).

**(iv)** Area $= \frac12|\mathbf a\times\mathbf b| = \frac12\sqrt{64 + 4 + 36} = \mathbf{5.10}$ (2 marks).

**Revise:** [[mathematics/04-linear-algebra/02-vectors/03-vectors-3|Vectors 3]].

</details>

### (b) A bee
<!-- q: open id="d72e8043" marks="7" -->

A bee is at $\mathbf r = t^2\,\mathbf i + 2t\,\mathbf j + t\,\mathbf k$ metres after $t$ seconds. Find (i) its velocity and speed at $t = 1$, (ii) the unit tangent there, (iii) its acceleration, (iv) when its speed is 5 m/s. (7 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
\mathbf v &= \frac{d\mathbf r}{dt} &&\text{differentiate each component} \\
&= (2t, 2, 1) &&\text{put } t = 1 \text{ in} \\
&= \mathbf{(2, 2, 1) \text{ m/s}}
\end{aligned}$$

This earns (2 marks). The speed is $\sqrt{4 + 4 + 1} = \mathbf{3 \text{ m/s}}$ (1 mark).

**(ii)** $\hat{\mathbf T} = \dfrac{\mathbf v}{|\mathbf v|} = \mathbf{\left(\frac23, \frac23, \frac13\right)}$ (1 mark).

**(iii)** $\mathbf a = \mathbf{(2, 0, 0) \text{ m/s}^2}$, the same at all times (1 mark).

**(iv)**

$$\begin{aligned}
|\mathbf v| &= \sqrt{4t^2 + 5} &&\text{put 5 in, and square both sides} \\
25 &= 4t^2 + 5 &&\text{take 5 from both sides, then divide by 4} \\
t^2 &= 5 &&\text{take the positive root} \\
t &= \mathbf{2.24 \text{ s}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[mathematics/06-calculus/07-vector-calculus/01-vector-functions|Vector Functions]].

</details>

## Question 3

### (a) A line that touches a circle
<!-- q: open id="cadfb282" marks="7" -->

A circle has the equation $x^2 + y^2 - 6x + 4y - 12 = 0$. (i) Find its centre and radius. (ii) Show that $(6, 2)$ is on it. (iii) Find the tangent there. (7 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
x^2 - 6x + y^2 + 4y &= 12 &&\text{complete both squares: add 9 and 4 to both sides} \\
(x - 3)^2 + (y + 2)^2 &= 25
\end{aligned}$$

This earns (2 marks). The centre is $\mathbf{(3, -2)}$ and the radius is $\mathbf{5}$ (1 mark).

**(ii)** $(6 - 3)^2 + (2 + 2)^2 = 9 + 16 = 25$, so $\mathbf{(6, 2)}$ **is on it** (1 mark).

**(iii)** The radius to $(6, 2)$ has gradient $\dfrac{2 + 2}{6 - 3} = \dfrac43$. The tangent is at right angles to it, so its gradient is $-\dfrac34$ (1 mark).

$$\begin{aligned}
y - y_1 &= m(x - x_1) &&\text{put the values in} \\
y - 2 &= -\tfrac34(x - 6) &&\text{multiply both sides by 4, and rearrange} \\
3x + 4y &= \mathbf{26}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[mathematics/03-geometry-trigonometry/03-coordinate-geometry/01-coordinate-geometry|Coordinate Geometry]].

</details>

### (b) A dish, and a parabola
<!-- q: open id="2617bf5f" marks="8" -->

(i) A dish with the shape of a parabola is 3 m wide and 0.45 m deep. How far is its focus from the bottom? (ii) Find the tangent and the normal to $y^2 = 12x$ at $(3, 6)$, and the other point where the normal meets the curve. (8 marks)

<details><summary>Solution</summary>

**(i)** With the bottom at the origin, the rim is at $(1.5, 0.45)$ (1 mark).

$$\begin{aligned}
x^2 &= 4ay &&\text{put the values in} \\
2.25 &= 1.8a &&\text{divide both sides by 1.8} \\
a &= \mathbf{1.25 \text{ m}}
\end{aligned}$$

This earns (1 mark).

**(ii)** $4a = 12$, so $a = 3$, and the gradient is $\dfrac{2a}{y_1} = \dfrac66 = 1$ (1 mark).

Tangent: $y - 6 = x - 3$, so $\mathbf{y = x + 3}$ (1 mark). Normal, gradient $-1$: $\mathbf{y = -x + 9}$ (1 mark).

$$\begin{aligned}
y^2 &= 12x &&\text{put } y = 9 - x \text{ in} \\
(9 - x)^2 &= 12x &&\text{open the bracket, and collect everything on the left} \\
x^2 - 30x + 81 &= 0 &&\text{factorise} \\
(x - 3)(x - 27) &= 0
\end{aligned}$$

This earns (2 marks). The other point has $x = 27$ and $y = 9 - 27$: $\mathbf{(27, -18)}$ (1 mark).

![The parabola, with the tangent and the normal at (3, 6). The normal meets the curve again at (27, −18).](../../mathematics/images/lg103-m1-parabola.svg)

**Revise:** [[mathematics/03-geometry-trigonometry/03-coordinate-geometry/02-conic-sections/01-conic-sections-1|Conic Sections 1]].

</details>

## Question 4

### (a) One sign changes
<!-- q: open id="52041e61" marks="7" -->

Name each curve, and find its foci and its eccentricity: (i) $9x^2 + 25y^2 = 225$, (ii) $9x^2 - 25y^2 = 225$. (iii) Find the asymptotes of the second. (7 marks)

<details><summary>Solution</summary>

Divide each by 225: $\dfrac{x^2}{25} \pm \dfrac{y^2}{9} = 1$, so $a = 5$ and $b = 3$ in both (1 mark).

**(i)** The signs are the same, so it is an **ellipse** (1 mark). $c = \sqrt{25 - 9} = 4$: foci $\mathbf{(\pm4, 0)}$ and $e = \frac45 = \mathbf{0.8}$ (2 marks).

**(ii)** The signs are opposite, so it is a **hyperbola**. $c = \sqrt{25 + 9} = 5.83$: foci $\mathbf{(\pm5.83, 0)}$ and $e = \dfrac{5.83}{5} = \mathbf{1.17}$ (2 marks).

**(iii)** $\mathbf{y = \pm\frac35x}$ (1 mark).

**Revise:** [[mathematics/03-geometry-trigonometry/03-coordinate-geometry/02-conic-sections/02-conic-sections-2|Conic Sections 2]], [[mathematics/03-geometry-trigonometry/03-coordinate-geometry/02-conic-sections/03-conic-sections-3|Conic Sections 3]].

</details>

### (b) A motorbike between two junctions
<!-- q: open id="57bf3233" marks="8" -->

A motorbike starts from rest at one junction, and its acceleration is $a = 6 - 2t$ m/s² after $t$ seconds. It stops at the next junction. Find (i) its velocity at time $t$, (ii) its greatest speed, (iii) how long the trip takes, (iv) how far apart the junctions are. (8 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
v &= \int a\,dt &&\text{put } a \text{ in, and integrate} \\
&= 6t - t^2 + C &&v = 0 \text{ at } t = 0 \text{, so } C = 0 \\
&= \mathbf{6t - t^2}
\end{aligned}$$

This earns (2 marks).

**(ii)** It is fastest when $a = 0$, at $t = 3$ (1 mark): $v = 18 - 9 = \mathbf{9 \text{ m/s}}$ (1 mark).

**(iii)** $6t - t^2 = t(6 - t) = 0$, so it stops at $\mathbf{t = 6 \text{ s}}$ (1 mark).

**(iv)**

$$\begin{aligned}
s &= \int_0^6 v\,dt &&\text{put } v \text{ in, and integrate} \\
&= \left[3t^2 - \tfrac13t^3\right]_0^6 &&\text{put the limits in} \\
&= 108 - 72 &&\text{subtract} \\
&= \mathbf{36 \text{ m}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[rigid-body-dynamics/01-kinematics-of-a-particle/01-kinematics-of-a-particle-1|Kinematics of a Particle 1]].

</details>

## Question 5

### (a) Up against the air
<!-- q: open id="1c39901c" marks="8" -->

A stone is thrown straight up at 20 m/s. The air resists it with a force $mkv^2$, with $k = 0.025$. (i) Write its equation of motion on the way up. (ii) Find how high it goes. (iii) How high would it go without air? (8 marks)

<details><summary>Solution</summary>

**(i)** Up is positive. The weight and the resistance both act down:

$$\mathbf{v\frac{dv}{dx} = -(10 + 0.025v^2)}$$

This earns (2 marks).

**(ii)**

$$\begin{aligned}
v\frac{dv}{dx} &= -(10 + 0.025v^2) &&\text{separate the variables} \\
\int_{20}^0\frac{v\,dv}{10 + 0.025v^2} &= -\int_0^H dx &&\text{integrate both sides} \\
\left[\frac{1}{0.05}\ln(10 + 0.025v^2)\right]_{20}^0 &= -H &&\text{put the limits in} \\
20(\ln10 - \ln20) &= -H &&\text{change both signs} \\
H &= 20\ln2 &&\text{work it out} \\
&= \mathbf{13.9 \text{ m}}
\end{aligned}$$

Separating earns (1 mark), integrating (2 marks), and the answer (1 mark).

**(iii)** $v^2 = u^2 - 2gH$ with $v = 0$ gives $H = \dfrac{400}{20} = \mathbf{20 \text{ m}}$ (2 marks).

**Revise:** [[rigid-body-dynamics/02-kinetics-of-a-particle/02-kinetics-of-a-particle-2|Kinetics of a Particle 2]].

</details>

### (b) The needle
<!-- q: open id="902118c1" marks="7" -->

The needle of a sewing machine moves up and down in simple harmonic motion, 10 times each second. From its lowest to its highest point is 4 cm. Find (i) $\omega$, (ii) its greatest speed, (iii) its greatest acceleration, (iv) its speed 1 cm from the centre. (7 marks)

<details><summary>Solution</summary>

The amplitude is half of 4 cm: $A = 0.02$ m (1 mark).

**(i)** $T = 0.1$ s, so $\omega = \dfrac{2\pi}{0.1} = \mathbf{62.8 \text{ rad/s}}$ (1 mark).

**(ii)** $\omega A = 62.83 \times 0.02 = \mathbf{1.26 \text{ m/s}}$ (1 mark).

**(iii)** $\omega^2A = 3948 \times 0.02 = \mathbf{79.0 \text{ m/s}^2}$, nearly 8 times $g$ (2 marks).

**(iv)**

$$\begin{aligned}
v^2 &= \omega^2(A^2 - x^2) &&\text{put the values in} \\
&= 3948(0.0004 - 0.0001) &&\text{work it out, and take the positive root} \\
v &= \mathbf{1.09 \text{ m/s}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[physics/13-simple-harmonic-motion|Simple Harmonic Motion]].

</details>

## Question 6

### (a) A bag on a stretchy cord
<!-- q: open id="7226b134" marks="8" -->

A 2 kg bag hangs from an elastic cord with natural length 1 m and modulus 50 N. (i) Find the extension at rest. (ii) The bag is pulled down 0.3 m more and let go. Show that it moves in simple harmonic motion, and find the period and the greatest speed. (iii) Why would the motion change if it were pulled down 0.5 m? (8 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
\frac{\lambda d}{l} &= mg &&\text{put the values in} \\
50d &= 20 &&\text{divide both sides by 50} \\
d &= \mathbf{0.4 \text{ m}}
\end{aligned}$$

This earns (2 marks).

**(ii)** At $x$ below the place of rest, with down as positive:

$$\begin{aligned}
ma &= mg - \frac{\lambda(d + x)}{l} &&\text{put the values in} \\
2a &= 20 - 50(0.4 + x) &&\text{open the bracket: the 20s cancel} \\
2a &= -50x &&\text{divide both sides by 2} \\
a &= -25x
\end{aligned}$$

This has the form $a = -\omega^2x$, so it is **SHM** with $\omega = 5$ (2 marks). So $T = \dfrac{2\pi}{5} = \mathbf{1.26 \text{ s}}$ (1 mark), and the greatest speed is $\omega A = 5 \times 0.3 = \mathbf{1.5 \text{ m/s}}$ (1 mark).

**(iii)** 0.5 m is more than the extension at rest, 0.4 m. Near the top the cord would go **slack** (1 mark), and then only gravity acts, so that part is not SHM (1 mark).

**Revise:** [[rigid-body-dynamics/17-the-elastic-string-and-the-simple-pendulum|The Elastic String and the Simple Pendulum]].

</details>

### (b) Two balls
<!-- q: open id="84767afe" marks="7" -->

A smooth 2 kg ball moving at 4 m/s hits a smooth 1 kg ball at rest, head-on, with $e = 0.5$. Find (i) both velocities after, (ii) the impulse on the 1 kg ball, (iii) the energy lost. (7 marks)

<details><summary>Solution</summary>

**(i)**

- Momentum: $8 = 2v_1 + v_2$ (1 mark).
- Restitution: $v_2 - v_1 = 0.5 \times 4 = 2$ (1 mark).

$$\begin{aligned}
2v_1 + v_2 &= 8 &&\text{put } v_2 = v_1 + 2 \text{ in} \\
3v_1 + 2 &= 8 &&\text{take 2 from both sides, then divide by 3} \\
v_1 &= \mathbf{2 \text{ m/s}}
\end{aligned}$$

And $v_2 = 2 + 2 = \mathbf{4 \text{ m/s}}$ (2 marks).

**(ii)** $J = mv - mu = 1(4) - 0 = \mathbf{4 \text{ N s}}$ (1 mark).

**(iii)** Before: $\frac12(2)(16) = 16$ J. After: $\frac12(2)(4) + \frac12(1)(16) = 12$ J. Lost: $\mathbf{4 \text{ J}}$ (2 marks).

**Revise:** [[rigid-body-dynamics/04-impulsive-motion|Impulsive Motion]].

</details>

## About this mock exam

We hold no past paper for LAG-GET 103, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Every number is checked, and every picture drawn, by `scripts/diagrams/lagget103_mocks.py`.
