---
id: d405a86c-8cc0-45d6-a5ae-3cb81d44996d
kind: exam
minutes: 120
choose: 4
---

# LAG-GET 103 Mock Exam 2

This mock covers all of LAG-GET 103: vectors and direction cosines, linear independence, scalar and vector products, vector functions, lines and circles, the conic sections, the kinematics of a particle, motion under gravity and through air, simple harmonic motion, the elastic string and the pendulum, and impact. Sit it closed book, on paper, in one go. You need a simple calculator. Take $g = 10$ m/s² unless a question says otherwise.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) A zip line
<!-- q: open id="c9c0c0cd" marks="8" -->

A zip line runs straight from the top of a tower, $A(0, 0, 15)$, to a post on the ground, $B(12, 16, 0)$, in metres, with $z$ upwards. Find (i) its length, (ii) its direction cosines from $A$ to $B$, (iii) its angle with the upward vertical, and so its slope below the level, (iv) the components of a pull of 400 N along it, from $A$ to $B$. (8 marks)

<details><summary>Solution</summary>

![The zip line falls from the top of the tower to the ground, 20 m away and 15 m down.](../../mathematics/images/lg103-m2-zip.svg)

**(i)** $\overrightarrow{AB} = (12, 16, -15)$ (1 mark).

$$\begin{aligned}
|\overrightarrow{AB}| &= \sqrt{12^2 + 16^2 + (-15)^2} &&\text{add, and take the root} \\
&= \mathbf{25 \text{ m}}
\end{aligned}$$

This earns (1 mark).

**(ii)** $\left(\frac{12}{25}, \frac{16}{25}, -\frac{15}{25}\right) = \mathbf{(0.48, 0.64, -0.6)}$ (2 marks).

**(iii)** $\cos^{-1}(-0.6) = \mathbf{126.9°}$ (1 mark). That is $126.9 - 90 = \mathbf{36.9°}$ below the level (1 mark).

**(iv)** $400(0.48, 0.64, -0.6) = \mathbf{(192, 256, -240) \text{ N}}$ (2 marks).

**Revise:** [[mathematics/04-linear-algebra/02-vectors/05-direction-cosines|Direction Cosines]].

</details>

### (b) The value that spoils it
<!-- q: open id="b72058a4" marks="7" -->

Let $\mathbf a = (1, 0, 2)$, $\mathbf b = (0, 1, 1)$ and $\mathbf c = (2, 3, k)$. (i) For which value of $k$ are the three vectors linearly dependent? (ii) For that $k$, write $\mathbf c$ as a mix of $\mathbf a$ and $\mathbf b$. (iii) Can four vectors in three dimensions ever be independent? Say why. (7 marks)

<details><summary>Solution</summary>

**(i)** and **(ii)** $\mathbf a$ and $\mathbf b$ are not multiples of each other, so the three are dependent only if $\mathbf c = p\mathbf a + q\mathbf b$ (1 mark).

- First parts: $p = 2$ (1 mark).
- Second parts: $q = 3$ (1 mark).
- Third parts: $k = 2p + q = 4 + 3$, so $\mathbf{k = 7}$ (1 mark).

So $\mathbf{c = 2a + 3b}$ (1 mark).

**(iii)** **No** (1 mark). Three independent vectors already reach every place in three dimensions, so a fourth is always a mix of them (1 mark).

**Revise:** [[mathematics/04-linear-algebra/04-vector-spaces/01-vector-spaces|Vector Spaces]].

</details>

## Question 2

### (a) A triangular sail
<!-- q: open id="32efa859" marks="8" -->

A sail has its corners at $A(1, 0, 0)$, $B(0, 2, 0)$ and $C(0, 0, 3)$, in metres. Find (i) $\overrightarrow{AB}$ and $\overrightarrow{AC}$, (ii) the angle of the sail at $A$, (iii) a vector at right angles to the sail, (iv) its area. (8 marks)

<details><summary>Solution</summary>

**(i)** $\overrightarrow{AB} = \mathbf{(-1, 2, 0)}$ and $\overrightarrow{AC} = \mathbf{(-1, 0, 3)}$ (1 mark).

**(ii)** The dot product is $1 + 0 + 0 = 1$, and the lengths are $\sqrt5$ and $\sqrt{10}$ (1 mark).

$$\begin{aligned}
\cos A &= \frac{\overrightarrow{AB}\cdot\overrightarrow{AC}}{|\overrightarrow{AB}||\overrightarrow{AC}|} &&\text{put the values in} \\
&= \frac{1}{\sqrt{50}} &&\text{take } \cos^{-1} \\
A &= \mathbf{81.9°}
\end{aligned}$$

This earns (2 marks).

**(iii)**

$$\begin{aligned}
\overrightarrow{AB}\times\overrightarrow{AC} &= (2 \times 3 - 0,\ 0 \times (-1) - (-1) \times 3,\ 0 - 2 \times (-1)) &&\text{work it out} \\
&= \mathbf{(6, 3, 2)}
\end{aligned}$$

This earns (2 marks).

**(iv)** Its length is $\sqrt{36 + 9 + 4} = 7$, so the area is $\frac12 \times 7 = \mathbf{3.5 \text{ m}^2}$ (2 marks).

**Revise:** [[mathematics/04-linear-algebra/02-vectors/03-vectors-3|Vectors 3]].

</details>

### (b) From acceleration to place
<!-- q: open id="796d7315" marks="7" -->

A particle starts at the origin with a velocity of $\mathbf i + 4\mathbf j$ m/s. Its acceleration is $\mathbf a = 6t\,\mathbf i - 2\,\mathbf j$ m/s². Find (i) its velocity at time $t$, (ii) when it moves parallel to the $x$ axis, (iii) where it is then. (7 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
\mathbf v &= \int\mathbf a\,dt &&\text{put } \mathbf a \text{ in, and integrate} \\
&= 3t^2\,\mathbf i - 2t\,\mathbf j + \mathbf C &&\mathbf v = (1, 4) \text{ at } t = 0 \text{, so } \mathbf C = (1, 4) \\
&= \mathbf{(3t^2 + 1)\,\mathbf i + (4 - 2t)\,\mathbf j}
\end{aligned}$$

This earns (3 marks).

**(ii)** The $\mathbf j$ part must be 0: $4 - 2t = 0$, so $\mathbf{t = 2 \text{ s}}$ (1 mark).

**(iii)**

$$\begin{aligned}
\mathbf r &= \int\mathbf v\,dt &&\text{put } \mathbf v \text{ in, and integrate} \\
&= (t^3 + t)\,\mathbf i + (4t - t^2)\,\mathbf j &&\text{it starts at the origin, so the constant is 0. Put } t = 2 \text{ in} \\
&= \mathbf{10\,\mathbf i + 4\,\mathbf j \text{ m}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[mathematics/06-calculus/07-vector-calculus/01-vector-functions|Vector Functions]].

</details>

## Question 3

### (a) A circle on a diameter
<!-- q: open id="dfd4ea47" marks="7" -->

$A(1, 2)$ and $B(7, 10)$ are the ends of a diameter of a circle. Find (i) the equation of the circle, (ii) the line through its centre at right angles to $AB$. (iii) Is the point $(9, 6)$ inside, on, or outside the circle? (7 marks)

<details><summary>Solution</summary>

**(i)** The centre is the midpoint, $\left(\frac{1 + 7}{2}, \frac{2 + 10}{2}\right) = (4, 6)$ (1 mark). The diameter is $\sqrt{6^2 + 8^2} = 10$, so the radius is 5 (1 mark).

$$\mathbf{(x - 4)^2 + (y - 6)^2 = 25}$$

This earns (1 mark).

**(ii)** $AB$ has gradient $\frac86 = \frac43$, so the line has gradient $-\frac34$ (1 mark).

$$\begin{aligned}
y - 6 &= -\tfrac34(x - 4) &&\text{multiply both sides by 4, and rearrange} \\
3x + 4y &= \mathbf{36}
\end{aligned}$$

This earns (1 mark).

**(iii)** $(9 - 4)^2 + (6 - 6)^2 = 25$, which is $r^2$, so it is **on** the circle (2 marks).

**Revise:** [[mathematics/03-geometry-trigonometry/03-coordinate-geometry/01-coordinate-geometry|Coordinate Geometry]].

</details>

### (b) The whispering room
<!-- q: open id="93b695bb" marks="8" -->

A room has the shape of an ellipse, 20 m long and 16 m wide. A whisper at one focus is heard clearly at the other. (i) Find the equation of the wall, with the centre as the origin. (ii) How far from the centre must each person stand? (iii) How far does each sound that bounces once travel? (iv) Find the tangent to the wall at $(6, 6.4)$. (8 marks)

<details><summary>Solution</summary>

![The elliptical room with the two people at the foci, 6 m from the centre, and three paths of sound that bounce off the wall.](../../mathematics/images/lg103-m2-room.svg)

**(i)** $a = 10$ and $b = 8$: $\mathbf{\dfrac{x^2}{100} + \dfrac{y^2}{64} = 1}$ (2 marks).

**(ii)**

$$\begin{aligned}
c^2 &= a^2 - b^2 &&\text{put the values in} \\
&= 100 - 64 &&\text{subtract, and take the positive root} \\
c &= \mathbf{6 \text{ m}}
\end{aligned}$$

This earns (2 marks).

**(iii)** The two distances from any point of the wall to the foci add up to $2a = \mathbf{20 \text{ m}}$ (1 mark). Every path is the same length, so all the sound arrives together.

**(iv)**

$$\begin{aligned}
m &= -\frac{b^2x_1}{a^2y_1} &&\text{put the values in} \\
&= -\frac{64 \times 6}{100 \times 6.4} &&\text{work it out} \\
&= -0.6
\end{aligned}$$

So $y - 6.4 = -0.6(x - 6)$, which is $\mathbf{y = -0.6x + 10}$ (3 marks).

**Revise:** [[mathematics/03-geometry-trigonometry/03-coordinate-geometry/02-conic-sections/02-conic-sections-2|Conic Sections 2]].

</details>

## Question 4

### (a) A moved parabola, and its cousin
<!-- q: open id="e19dcaec" marks="7" -->

(i) Find the vertex, the focus and the directrix of $y^2 - 6y - 8x + 1 = 0$. (ii) Name the curve $x^2 - y^2 = 9$, and find its asymptotes and its eccentricity. (7 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
y^2 - 6y &= 8x - 1 &&\text{add 9 to both sides, to complete the square} \\
(y - 3)^2 &= 8x + 8 &&\text{take out 8} \\
(y - 3)^2 &= 8(x + 1)
\end{aligned}$$

This earns (2 marks). The vertex is $\mathbf{(-1, 3)}$ (1 mark). $4a = 8$, so $a = 2$: the focus is $\mathbf{(1, 3)}$ and the directrix is $\mathbf{x = -3}$ (1 mark).

**(ii)** It is a **rectangular hyperbola** with $a = b = 3$ (1 mark). The asymptotes are $\mathbf{y = \pm x}$ (1 mark). $c = \sqrt{9 + 9} = 3\sqrt2$, so $e = \sqrt2 = \mathbf{1.41}$ (1 mark).

**Revise:** [[mathematics/03-geometry-trigonometry/03-coordinate-geometry/02-conic-sections/01-conic-sections-1|Conic Sections 1]], [[mathematics/03-geometry-trigonometry/03-coordinate-geometry/02-conic-sections/03-conic-sections-3|Conic Sections 3]].

</details>

### (b) A train between two stations
<!-- q: open id="79e02baf" marks="8" -->

A train starts from rest and speeds up at 0.5 m/s² for 40 s. It then keeps a steady speed, and finally slows down at 1 m/s² until it stops, 2 km from the start. Find (i) its greatest speed, (ii) the distance in each stage, (iii) the whole time, (iv) the average speed. (8 marks)

<details><summary>Solution</summary>

![Speed against time: up to 20 m/s in 40 s, steady for 70 s, and down to 0 in 20 s.](../../mathematics/images/lg103-m2-train.svg)

**(i)** $v = u + at = 0 + 0.5(40) = \mathbf{20 \text{ m/s}}$ (1 mark).

**(ii)** Speeding up: $\frac12(40)(20) = \mathbf{400 \text{ m}}$ (1 mark). Slowing down:

$$\begin{aligned}
v^2 &= u^2 + 2as &&\text{put the values in} \\
0 &= 400 - 2s &&\text{add } 2s \text{ to both sides, then divide by 2} \\
s &= \mathbf{200 \text{ m}}
\end{aligned}$$

This earns (2 marks). So the steady stage is $2000 - 400 - 200 = \mathbf{1400 \text{ m}}$ (1 mark).

**(iii)** The steady stage takes $\frac{1400}{20} = 70$ s and the last takes $\frac{20}{1} = 20$ s. In all, $40 + 70 + 20 = \mathbf{130 \text{ s}}$ (2 marks).

**(iv)** $\dfrac{2000}{130} = \mathbf{15.4 \text{ m/s}}$ (1 mark).

**Revise:** [[rigid-body-dynamics/01-kinematics-of-a-particle/01-kinematics-of-a-particle-1|Kinematics of a Particle 1]].

</details>

## Question 5

### (a) Over the wall, and down through the air
<!-- q: open id="1281c549" marks="8" -->

(i) A ball is kicked from level ground at 20 m/s, at an angle $\theta$ with $\sin\theta = 0.6$ and $\cos\theta = 0.8$. By how much does it clear a wall 6 m high that is 16 m away? (ii) How far away does it land? (iii) An 80 kg parachutist feels a resistance of $32v^2$ newtons. Find the terminal velocity. (8 marks)

<details><summary>Solution</summary>

$u_x = 20 \times 0.8 = 16$ m/s and $u_y = 20 \times 0.6 = 12$ m/s (1 mark).

**(i)** It reaches the wall after $\frac{16}{16} = 1$ s (1 mark).

$$\begin{aligned}
y &= u_yt - \tfrac12gt^2 &&\text{put } t = 1 \text{ in} \\
&= 12 - 5 &&\text{subtract} \\
&= 7 \text{ m}
\end{aligned}$$

So it clears the wall by $\mathbf{1 \text{ m}}$ (2 marks).

**(ii)** It lands when $12t - 5t^2 = 0$, so $t = 2.4$ s, and $x = 16 \times 2.4 = \mathbf{38.4 \text{ m}}$ (2 marks).

**(iii)** At terminal velocity the resistance equals the weight:

$$\begin{aligned}
32v^2 &= mg &&\text{put the values in} \\
32v^2 &= 800 &&\text{divide both sides by 32} \\
v^2 &= 25 &&\text{take the positive root} \\
v &= \mathbf{5 \text{ m/s}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[rigid-body-dynamics/02-kinetics-of-a-particle/02-kinetics-of-a-particle-2|Kinetics of a Particle 2]], [[rigid-body-dynamics/01-kinematics-of-a-particle/02-kinematics-of-a-particle-2|Kinematics of a Particle 2]].

</details>

### (b) A float on the water
<!-- q: open id="bdbef726" marks="7" -->

A float bobs up and down in simple harmonic motion. It moves at 24 cm/s when it is 5 cm from the centre, and at 10 cm/s when it is 12 cm from the centre. Find (i) $\omega$, (ii) the amplitude, (iii) the period, (iv) the time to go from the centre to 6.5 cm. (7 marks)

<details><summary>Solution</summary>

**(i)** Use $v^2 = \omega^2(A^2 - x^2)$ twice: $576 = \omega^2(A^2 - 25)$ and $100 = \omega^2(A^2 - 144)$ (1 mark).

$$\begin{aligned}
576 - 100 &= \omega^2(144 - 25) &&\text{subtract} \\
476 &= 119\omega^2 &&\text{divide both sides by 119, and take the positive root} \\
\omega &= \mathbf{2 \text{ rad/s}}
\end{aligned}$$

This earns (2 marks).

**(ii)** $576 = 4(A^2 - 25)$, so $A^2 = 169$ and $A = \mathbf{13 \text{ cm}}$ (1 mark).

**(iii)** $T = \dfrac{2\pi}{2} = \mathbf{3.14 \text{ s}}$ (1 mark).

**(iv)**

$$\begin{aligned}
x &= A\sin\omega t &&\text{put the values in} \\
6.5 &= 13\sin2t &&\text{divide both sides by 13, and take } \sin^{-1} \text{ in radians} \\
\frac\pi6 &= 2t &&\text{divide both sides by 2} \\
t &= \mathbf{0.262 \text{ s}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[physics/13-simple-harmonic-motion|Simple Harmonic Motion]].

</details>

## Question 6

### (a) A clock on the Moon
<!-- q: open id="335ff861" marks="8" -->

(i) Show that a simple pendulum moves in simple harmonic motion for small swings, with period $2\pi\sqrt{\frac lg}$. (ii) A clock's pendulum has a period of 2 s on Earth. Find its period on the Moon, where $g = 1.6$ m/s². (iii) How long does the clock then take to show one hour? (iv) An elastic string with natural length 0.5 m and modulus 20 N is stretched to 0.8 m. Find its tension and its energy. (8 marks)

<details><summary>Solution</summary>

**(i)** Along the path, with $s = l\theta$:

$$\begin{aligned}
ma &= -mg\sin\theta &&\text{divide both sides by } m \text{. For small angles, } \sin\theta \approx \theta \\
a &\approx -g\theta &&\theta = \frac sl \\
a &\approx -\frac gls
\end{aligned}$$

This is $a = -\omega^2s$ with $\omega^2 = \dfrac gl$ (2 marks), so $\mathbf{T = \dfrac{2\pi}{\omega} = 2\pi\sqrt{\dfrac lg}}$ (1 mark).

**(ii)** $T$ goes with $\dfrac{1}{\sqrt g}$, so $T = 2\sqrt{\dfrac{10}{1.6}} = 2 \times 2.5 = \mathbf{5 \text{ s}}$ (2 marks).

**(iii)** It runs 2.5 times too slowly, so $\mathbf{2.5 \text{ hours}}$ (1 mark).

**(iv)** $x = 0.3$ m. $T = \dfrac{\lambda x}{l} = \dfrac{20 \times 0.3}{0.5} = \mathbf{12 \text{ N}}$ (1 mark), and $E = \dfrac{\lambda x^2}{2l} = \dfrac{20 \times 0.09}{1} = \mathbf{1.8 \text{ J}}$ (1 mark).

**Revise:** [[rigid-body-dynamics/17-the-elastic-string-and-the-simple-pendulum|The Elastic String and the Simple Pendulum]].

</details>

### (b) A slanted hit
<!-- q: open id="74006f33" marks="7" -->

A smooth 0.5 kg sphere hits a smooth wall. Just before, its velocity is 6 m/s along the wall and 8 m/s into it. $e = 0.5$. Find (i) its speed after, and the angle that it makes with the wall, (ii) the impulse of the wall, (iii) the energy lost. (7 marks)

<details><summary>Solution</summary>

**(i)** Along the wall, 6 doesn't change. Away from the wall, $0.5 \times 8 = 4$ m/s (2 marks).

$$\begin{aligned}
v &= \sqrt{6^2 + 4^2} &&\text{add, and take the root} \\
&= \mathbf{7.21 \text{ m/s}}
\end{aligned}$$

This earns (1 mark). The angle with the wall is $\tan^{-1}\dfrac46 = \mathbf{33.7°}$ (1 mark).

**(ii)** Away from the wall is positive: $J = 0.5(4) - 0.5(-8) = \mathbf{6 \text{ N s}}$ (2 marks).

**(iii)** Only the part into the wall changes: $\frac12(0.5)(64 - 16) = \mathbf{12 \text{ J}}$ (1 mark).

**Revise:** [[rigid-body-dynamics/04-impulsive-motion|Impulsive Motion]].

</details>

## About this mock exam

We hold no past paper for LAG-GET 103, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Every number is checked, and every picture drawn, by `scripts/diagrams/lagget103_mocks.py`.
