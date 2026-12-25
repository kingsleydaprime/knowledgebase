---
id: c31f0508-437d-403f-a140-ceee5a27f5ee
kind: exam
minutes: 120
choose: 4
---

# PHY 101 Mock Exam 1

This mock covers all of PHY 101: space, time, units and dimensions; vectors and the calculus of vectors; motion in a line, along a curve and seen from a moving body; Newton's laws and the equations of motion; energy, momentum and collisions; systems of particles and the centre of mass; torque, angular momentum and moments of inertia; gyroscopes; and gravitation, orbits and escape velocity. Sit it closed book, on paper, in one go. You need a simple calculator. Take $g = 10$ m/s² and $G = 6.67 \times 10^{-11}$ N m²/kg², unless a question says otherwise.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Speed, air and a spring
<!-- q: open id="6335d549" marks="8" -->

(i) Change 54 km/h into m/s. (ii) Air has a density of 1.3 kg/m³. Change it into g/cm³. (iii) A spring pulls with $F = sx$, where $x$ is a length. Find the dimensions of the stiffness $s$. (iv) What is the difference between a unit and a dimension? (8 marks)

<details><summary>Solution</summary>

**(i)** $\dfrac{54}{3.6} = \mathbf{15 \text{ m/s}}$ (1 mark).

**(ii)** $1.3 \times \dfrac{10^3}{10^6} = \mathbf{1.3 \times 10^{-3} \text{ g/cm}^3}$ (2 marks).

**(iii)**

$$\begin{aligned}
s &= \frac Fx &&\text{put the dimensions in} \\
[s] &= \frac{\text{MLT}^{-2}}{\text{L}} &&\text{cancel L} \\
&= \mathbf{MT^{-2}}
\end{aligned}$$

This earns (3 marks).

**(iv)** A **dimension** says what kind of quantity it is, such as a length (1 mark). A **unit** is the fixed amount we measure it with, such as a metre or a foot (1 mark).

**Revise:** [[physics/01-units-and-dimensions|Units and Dimensions]].

</details>

### (b) A weight on a spring
<!-- q: open id="141414cb" marks="7" -->

A mass $m$ bounces on a spring of stiffness $s$, whose dimensions are MT⁻². (i) Find a formula for the time $T_p$ of one bounce, if it depends on $m$ and $s$ only. (ii) The mass is made 4 times as big. What happens to the time? (7 marks)

<details><summary>Solution</summary>

**(i)** Let $T_p = km^as^b$ (1 mark).

$$\begin{aligned}
\text{T} &= \text{M}^a(\text{MT}^{-2})^b &&\text{collect the powers} \\
&= \text{M}^{a+b}\ \text{T}^{-2b}
\end{aligned}$$

This earns (1 mark). T: $b = -\frac12$ (1 mark). M: $a = \frac12$ (1 mark). So $\boldsymbol{T_p = k\sqrt{\dfrac ms}}$ (1 mark).

**(ii)** $\sqrt4 = 2$, so it takes **twice** as long (2 marks).

**Revise:** [[physics/02-dimensional-analysis|Dimensional Analysis]].

</details>

## Question 2

### (a) A walk in two parts
<!-- q: open id="4111d231" marks="7" -->

A farmer walks 5 km east, and then 12 km north, in 4 hours. Find (i) the distance walked, (ii) the displacement, with its direction, (iii) the average speed and the size of the average velocity. (7 marks)

<details><summary>Solution</summary>

**(i)** $5 + 12 = \mathbf{17 \text{ km}}$ (1 mark).

**(ii)**

$$\begin{aligned}
d &= \sqrt{5^2 + 12^2} &&\text{add, and take the root} \\
&= \mathbf{13 \text{ km}}
\end{aligned}$$

This earns (2 marks). $\tan\theta = \frac{12}{5}$, so it is $\mathbf{67.4°}$ north of east (1 mark).

![A walk of 5 km east and 12 km north, with a displacement of 13 km.](../../rigid-body-dynamics/images/phy-p1-walk.svg)

**(iii)** Speed: $\dfrac{17}{4} = \mathbf{4.25 \text{ km/h}}$ (1 mark). Velocity: $\dfrac{13}{4} = \mathbf{3.25 \text{ km/h}}$ (1 mark). Speed uses the whole path; velocity uses only the straight line (1 mark).

**Revise:** [[mathematics/04-linear-algebra/02-vectors/01-vectors-1|Vectors 1]].

</details>

### (b) Rain on a walker
<!-- q: open id="570c0333" marks="8" -->

(i) Rain falls straight down at 4 m/s. You walk at 3 m/s. How fast does the rain come at you, and at which angle to the vertical? (ii) A stone is thrown straight up at 20 m/s. Find the greatest height, and the time until it is back in the hand. (8 marks)

<details><summary>Solution</summary>

**(i)** Seen by you, the rain has your velocity **taken away**: 4 m/s down and 3 m/s towards you (1 mark).

$$\begin{aligned}
v &= \sqrt{4^2 + 3^2} &&\text{add, and take the root} \\
&= \mathbf{5 \text{ m/s}}
\end{aligned}$$

This earns (1 mark). $\tan\theta = \frac34$, so $\theta = \mathbf{36.9°}$ to the vertical (2 marks). Tilt the umbrella forwards.

**(ii)**

$$\begin{aligned}
v^2 &= u^2 - 2gh &&\text{at the top v = 0} \\
h &= \frac{u^2}{2g} &&\text{put the values in} \\
&= \frac{400}{20} &&\text{divide} \\
&= \mathbf{20 \text{ m}}
\end{aligned}$$

This earns (2 marks). Up takes $\dfrac{20}{10} = 2$ s, and down the same: $\mathbf{4 \text{ s}}$ (2 marks).

**Revise:** [[rigid-body-dynamics/01-kinematics-of-a-particle/02-kinematics-of-a-particle-2|Kinematics of a Particle 2]] and [[rigid-body-dynamics/01-kinematics-of-a-particle/01-kinematics-of-a-particle-1|Kinematics of a Particle 1]].

</details>

## Question 3

### (a) A fly in three dimensions
<!-- q: open id="30d68f91" marks="8" -->

A fly is at $\mathbf r = (t^2,\ 2t,\ \frac13t^3)$ metres. At $t = 2$ s find (i) its velocity, (ii) its speed, (iii) its acceleration and its size. (iv) Is the speed growing or falling at that moment? Use $\mathbf v \cdot \mathbf a$. (8 marks)

<details><summary>Solution</summary>

**(i)** $\mathbf v = (2t,\ 2,\ t^2)$ (1 mark), so at $t = 2$ it is $\mathbf{(4, 2, 4) \text{ m/s}}$ (1 mark).

**(ii)** $\sqrt{16 + 4 + 16} = \mathbf{6 \text{ m/s}}$ (1 mark).

**(iii)** $\mathbf a = (2,\ 0,\ 2t) = \mathbf{(2, 0, 4) \text{ m/s}^2}$ (2 marks), with a size of $\sqrt{20} = \mathbf{4.47 \text{ m/s}^2}$ (1 mark).

**(iv)** $\mathbf v \cdot \mathbf a = 8 + 0 + 16 = 24$ (1 mark). It is plus, so the speed is **growing** (1 mark).

**Revise:** [[mathematics/06-calculus/07-vector-calculus/01-vector-functions|Vector Functions]].

</details>

### (b) A car and its trailer
<!-- q: open id="e50c0b49" marks="7" -->

(i) State Newton's second law. (ii) A 1200 kg car pulls an 800 kg trailer. The engine drives the car forwards with 5000 N. Leave out resistance. Find the acceleration, and the pull of the tow bar on the trailer. (iii) With what force does the trailer pull the car? Which law says so? (7 marks)

<details><summary>Solution</summary>

**(i)** The resultant force on a body equals the **rate of change of its momentum**; for a fixed mass, $\mathbf{F = ma}$ (1 mark).

**(ii)**

$$\begin{aligned}
a &= \frac Fm &&\text{use the whole mass} \\
&= \frac{5000}{2000} &&\text{divide} \\
&= \mathbf{2.5 \text{ m/s}^2}
\end{aligned}$$

This earns (2 marks). Only the bar pulls the trailer: $800 \times 2.5 = \mathbf{2000 \text{ N}}$ (2 marks).

**(iii)** $\mathbf{2000 \text{ N}}$ backwards (1 mark), by the **third law** (1 mark).

**Revise:** [[statics/01-forces-and-newtons-laws|Forces and Newton's Laws]] and [[rigid-body-dynamics/02-kinetics-of-a-particle/01-kinetics-of-a-particle-1|Kinetics of a Particle 1]].

</details>

## Question 4

### (a) A box on a slope
<!-- q: open id="d36b84d9" marks="7" -->

A slope has $\sin\theta = 0.6$ and $\cos\theta = 0.8$. A box slides down it. Find its acceleration (i) if the slope is smooth, (ii) if the coefficient of friction is 0.5. (iii) In case (ii), find its speed after 4 m from rest. (7 marks)

<details><summary>Solution</summary>

**(i)** $a = g\sin\theta = 10 \times 0.6 = \mathbf{6 \text{ m/s}^2}$ (2 marks).

**(ii)** $N = mg\cos\theta$, so the friction is $\mu mg\cos\theta$ (1 mark).

$$\begin{aligned}
a &= g\sin\theta - \mu g\cos\theta &&\text{put the values in} \\
&= 6 - 0.5 \times 8 &&\text{subtract} \\
&= \mathbf{2 \text{ m/s}^2}
\end{aligned}$$

This earns (2 marks).

**(iii)** $v^2 = 2as = 2 \times 2 \times 4 = 16$, so $v = \mathbf{4 \text{ m/s}}$ (2 marks).

**Revise:** [[rigid-body-dynamics/02-kinetics-of-a-particle/01-kinetics-of-a-particle-1|Kinetics of a Particle 1]].

</details>

### (b) A ball that sweeps a cone
<!-- q: open id="ffc2dd79" marks="8" -->

A 0.3 kg ball hangs on a string 1 m long, and goes round a level circle of radius 0.6 m. The string makes an angle $\theta$ with the vertical, with $\sin\theta = 0.6$ and $\cos\theta = 0.8$. Find (i) the tension, (ii) the speed, (iii) the time of one trip round. (8 marks)

<details><summary>Solution</summary>

**(i)** Up and down it balances:

$$\begin{aligned}
T\cos\theta &= mg &&\text{make T the subject} \\
T &= \frac{mg}{\cos\theta} &&\text{put the values in} \\
&= \frac{3}{0.8} &&\text{divide} \\
&= \mathbf{3.75 \text{ N}}
\end{aligned}$$

This earns (3 marks).

**(ii)** The level part of $T$ points to the centre:

$$\begin{aligned}
\frac{mv^2}{r} &= T\sin\theta &&\text{make v² the subject} \\
v^2 &= \frac{rT\sin\theta}{m} &&\text{put the values in} \\
&= \frac{0.6 \times 3.75 \times 0.6}{0.3} &&\text{work it out} \\
&= 4.5 &&\text{take the root} \\
v &= \mathbf{2.12 \text{ m/s}}
\end{aligned}$$

This earns (3 marks).

**(iii)** $\dfrac{2\pi r}{v} = \dfrac{3.770}{2.121} = \mathbf{1.78 \text{ s}}$ (2 marks).

![A ball on a string that sweeps out a cone.](../../rigid-body-dynamics/images/phy-p1-cone.svg)

**Revise:** [[rigid-body-dynamics/02-kinetics-of-a-particle/02-kinetics-of-a-particle-2|Kinetics of a Particle 2]].

</details>

## Question 5

### (a) A wagon on a track
<!-- q: open id="f4504367" marks="7" -->

A wagon passes a point 4 m above the ground at 3 m/s and rolls down a smooth track. Find its speed (i) on the ground, (ii) at a height of 2 m. (iii) What is the highest point it can reach? (7 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
\frac12mv^2 &= \frac12mu^2 + mgh &&\text{cancel m, and multiply by 2} \\
v^2 &= u^2 + 2gh &&\text{put the values in} \\
&= 9 + 80 &&\text{add, and take the root} \\
v &= \mathbf{9.43 \text{ m/s}}
\end{aligned}$$

This earns (3 marks).

**(ii)** It has come down 2 m: $v^2 = 9 + 40 = 49$, so $v = \mathbf{7 \text{ m/s}}$ (2 marks).

**(iii)** $\dfrac{u^2}{2g} = 0.45$ m above the start, so $\mathbf{4.45 \text{ m}}$ (2 marks).

**Revise:** [[rigid-body-dynamics/03-energy-and-momentum-methods/01-energy-and-momentum-methods-1|Energy and Momentum Methods 1]].

</details>

### (b) A bullet in a block
<!-- q: open id="ef8dd0b3" marks="8" -->

A 0.02 kg bullet at 300 m/s sticks in a 1.98 kg block that hangs at rest on long strings. Find (i) the speed just after, (ii) how high the block swings, (iii) the energy turned into heat. (iv) Why can't you use energy for part (i)? (8 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
mu &= (m + M)v &&\text{make v the subject} \\
v &= \frac{mu}{m + M} &&\text{put the values in} \\
&= \frac{0.02 \times 300}{2} &&\text{divide} \\
&= \mathbf{3 \text{ m/s}}
\end{aligned}$$

This earns (3 marks).

**(ii)** $h = \dfrac{v^2}{2g} = \dfrac{9}{20} = \mathbf{0.45 \text{ m}}$ (2 marks).

**(iii)** Before: $\frac12 \times 0.02 \times 90\,000 = 900$ J. After: $\frac12 \times 2 \times 9 = 9$ J. So $\mathbf{891 \text{ J}}$ (2 marks).

**(iv)** Most of the energy becomes **heat** as the bullet digs in, so the moving energy isn't conserved (1 mark).

**Revise:** [[rigid-body-dynamics/03-energy-and-momentum-methods/02-energy-and-momentum-methods-2|Energy and Momentum Methods 2]].

</details>

## Question 6

### (a) Three masses on a plate
<!-- q: open id="2f6a874d" marks="8" -->

Masses of 2 kg, 3 kg and 5 kg are fixed to a light plate at $(0, 0)$, $(4, 0)$ and $(2, 6)$ metres. Find (i) the centre of mass, (ii) the moment of inertia about an axis through the origin, at right angles to the plate, (iii) the angular momentum when it turns at 2 rad/s about that axis, (iv) the torque that stops it in 4 s. (8 marks)

<details><summary>Solution</summary>

**(i)** $\bar x = \dfrac{0 + 12 + 10}{10} = 2.2$ and $\bar y = \dfrac{0 + 0 + 30}{10} = 3$, so $\mathbf{(2.2, 3)}$ (2 marks).

**(ii)** The squares of the distances are 0, 16 and 40 (1 mark).

$$\begin{aligned}
I &= \sum mr^2 &&\text{put the values in} \\
&= 0 + 3 \times 16 + 5 \times 40 &&\text{add} \\
&= \mathbf{248 \text{ kg m}^2}
\end{aligned}$$

This earns (2 marks).

**(iii)** $L = I\omega = 248 \times 2 = \mathbf{496 \text{ kg m}^2\text{/s}}$ (1 mark).

**(iv)** $\dfrac{496}{4} = \mathbf{124 \text{ N m}}$ against the spin (2 marks).

**Revise:** [[rigid-body-dynamics/11-systems-of-particles-and-rigid-bodies|Systems of Particles and Rigid Bodies]] and [[rigid-body-dynamics/08-moments-and-products-of-inertia|Moments and Products of Inertia]] and [[rigid-body-dynamics/10-angular-velocity-and-angular-momentum|Angular Velocity and Angular Momentum]].

</details>

### (b) Mars, and a wheel that won't fall
<!-- q: open id="0c8b2cc8" marks="7" -->

(i) Mars has a mass of $6.42 \times 10^{23}$ kg and a radius of $3.39 \times 10^6$ m. Find $g$ there. (ii) A spinning wheel hangs by one end of its axle and doesn't fall. Explain, with a drawing of $\mathbf L$ and the torque. (7 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
g &= \frac{GM}{R^2} &&\text{put the values in} \\
&= \frac{6.67 \times 10^{-11} \times 6.42 \times 10^{23}}{(3.39 \times 10^6)^2} &&\text{work it out} \\
&= \mathbf{3.73 \text{ m/s}^2}
\end{aligned}$$

This earns (3 marks).

**(ii)** The wheel has a large $\mathbf L$ **along its axle** (1 mark). The weight's torque is **level and at right angles** to $\mathbf L$ (1 mark). It adds a small sideways arrow, so $\mathbf L$ **turns** without getting longer, and the axle goes slowly round: **precession** (1 mark). One mark for the drawing (1 mark).

![The arrow L with a small sideways arrow across its tip.](../../rigid-body-dynamics/images/top-why.svg)

**Revise:** [[rigid-body-dynamics/23-gravitation-and-orbits|Gravitation and Orbits]] and [[rigid-body-dynamics/15-spinning-tops-and-gyrostats|Spinning Tops and Gyrostats]].

</details>

## About this mock exam

We hold no past paper for PHY 101, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Every number is checked, and every picture drawn, by `scripts/diagrams/physics_101_mocks.py`.
