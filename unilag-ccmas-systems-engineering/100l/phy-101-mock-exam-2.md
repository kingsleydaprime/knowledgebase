---
id: ba64a5ee-e950-43d8-b783-802e16f039e5
kind: exam
minutes: 120
choose: 4
---

# PHY 101 Mock Exam 2

This mock covers all of PHY 101: space, time, units and dimensions; vectors and the calculus of vectors; motion in a line, along a curve and seen from a moving body; Newton's laws and the equations of motion; energy, momentum and collisions; systems of particles and the centre of mass; torque, angular momentum and moments of inertia; gyroscopes; and gravitation, orbits and escape velocity. Sit it closed book, on paper, in one go. You need a simple calculator. Take $g = 10$ m/s² and $G = 6.67 \times 10^{-11}$ N m²/kg², unless a question says otherwise.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) A satellite at three radii
<!-- q: open id="00d36d25" marks="8" -->

A satellite goes round the Earth on a circle of radius $1.911 \times 10^7$ m. For the Earth, $GM = 3.982 \times 10^{14}$ N m²/kg. (i) Show that $v = \sqrt{\dfrac{GM}{r}}$. (ii) Find its speed. (iii) Find the time of one orbit, in hours. (iv) Does a heavier satellite need a different speed? (8 marks)

<details><summary>Solution</summary>

**(i)** Gravity is the force towards the centre:

$$\begin{aligned}
\frac{mv^2}{r} &= \frac{GMm}{r^2} &&\text{cancel m and one r, and take the root} \\
v &= \sqrt{\frac{GM}{r}}
\end{aligned}$$

This earns (2 marks).

**(ii)** $\sqrt{\dfrac{3.982 \times 10^{14}}{1.911 \times 10^7}} = \mathbf{4565 \text{ m/s}}$ (2 marks).

**(iii)**

$$\begin{aligned}
T &= \frac{2\pi r}{v} &&\text{put the values in} \\
&= \frac{2\pi \times 1.911 \times 10^7}{4565} &&\text{work it out} \\
&= 26\,300 \text{ s} &&\text{divide by 3600} \\
&= \mathbf{7.31 \text{ hours}}
\end{aligned}$$

This earns (3 marks).

**(iv)** **No**: the mass cancels (1 mark).

**Revise:** [[rigid-body-dynamics/23-gravitation-and-orbits|Gravitation and Orbits]].

</details>

### (b) A ship that resists
<!-- q: open id="1cd64e2b" marks="7" -->

(i) What is a gyrostat? (ii) A ship's flywheel has $I = 60$ kg m² and spins at 200 rad/s. The ship turns at 0.05 rad/s, at right angles to the axle. What torque must the bearings give? (iii) Give two uses of gyroscopes. (7 marks)

<details><summary>Solution</summary>

**(i)** A body that carries a **spinning wheel inside it**, fixed to its case (2 marks).

**(ii)**

$$\begin{aligned}
\tau &= I\omega\Omega &&\text{put the values in} \\
&= 60 \times 200 \times 0.05 &&\text{multiply} \\
&= \mathbf{600 \text{ N m}}
\end{aligned}$$

This earns (3 marks).

**(iii)** Any two: a **gyrocompass**, a boat **stabiliser**, turning a **spacecraft** (2 marks).

**Revise:** [[rigid-body-dynamics/15-spinning-tops-and-gyrostats|Spinning Tops and Gyrostats]].

</details>

## Question 2

### (a) A swinging sign
<!-- q: open id="7d8d00fe" marks="7" -->

A flat sign is 0.6 m by 0.8 m and has a mass of 12 kg. (i) Find its moment of inertia about an axis through its centre, at right angles to it. (ii) It hangs from a nail at one corner. Find its moment of inertia about the nail. (iii) State the theorem that you used in (ii). (7 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
I &= \frac{1}{12}m(a^2 + b^2) &&\text{put the values in} \\
&= \frac{1}{12} \times 12 \times (0.36 + 0.64) &&\text{multiply} \\
&= \mathbf{1 \text{ kg m}^2}
\end{aligned}$$

This earns (2 marks).

**(ii)** The corner is half a diagonal away: $d = 0.5$ m (1 mark).

$$\begin{aligned}
I &= I_G + md^2 &&\text{put the values in} \\
&= 1 + 12 \times 0.25 &&\text{multiply, and add} \\
&= \mathbf{4 \text{ kg m}^2}
\end{aligned}$$

This earns (2 marks).

**(iii)** The **parallel axis theorem**: $I$ about any axis is $I_G$, about a parallel axis through the centre of mass, plus $md^2$ (2 marks).

**Revise:** [[rigid-body-dynamics/08-moments-and-products-of-inertia|Moments and Products of Inertia]].

</details>

### (b) Two discs meet
<!-- q: open id="67f66bb5" marks="8" -->

Two discs turn on one axle. The first has $I = 2$ kg m² and turns at 30 rad/s. The second has $I = 3$ kg m² and turns at 10 rad/s the **other** way. They are pressed together until they turn as one. Find (i) the final angular velocity, (ii) the energy lost, (iii) the angular momentum that the first disc gave to the second. (8 marks)

<details><summary>Solution</summary>

**(i)** Take the first direction as plus.

$$\begin{aligned}
I_1\omega_1 + I_2\omega_2 &= (I_1 + I_2)\omega &&\text{put the values in} \\
2(30) + 3(-10) &= 5\omega &&\text{add, and divide} \\
\omega &= \mathbf{6 \text{ rad/s}}
\end{aligned}$$

This earns (3 marks), the way the first one turned.

**(ii)** Before: $\frac12(2)(900) + \frac12(3)(100) = 1050$ J (1 mark). After: $\frac12(5)(36) = 90$ J (1 mark). Lost: $\mathbf{960 \text{ J}}$ (1 mark).

**(iii)** The second went from $-30$ to $3 \times 6 = 18$, so it gained $\mathbf{48 \text{ kg m}^2\text{/s}}$ (2 marks).

**Revise:** [[rigid-body-dynamics/10-angular-velocity-and-angular-momentum|Angular Velocity and Angular Momentum]].

</details>

## Question 3

### (a) A tap and an oil
<!-- q: open id="250bc194" marks="7" -->

(i) A tap gives 500 cm³ each second. How many cubic metres is that in an hour? (ii) The drag between two plates with oil between them is $F = \dfrac{\eta Av}{d}$, where $A$ is an area, $v$ a speed and $d$ a gap. Find the dimensions of $\eta$. (7 marks)

<details><summary>Solution</summary>

**(i)** $500 \times 10^{-6} \times 3600 = \mathbf{1.8 \text{ m}^3}$ (3 marks).

**(ii)**

$$\begin{aligned}
\eta &= \frac{Fd}{Av} &&\text{put the dimensions in} \\
[\eta] &= \frac{\text{MLT}^{-2} \times \text{L}}{\text{L}^2 \times \text{LT}^{-1}} &&\text{add the powers above and below} \\
&= \frac{\text{ML}^2\text{T}^{-2}}{\text{L}^3\text{T}^{-1}} &&\text{subtract the powers} \\
&= \mathbf{ML^{-1}T^{-1}}
\end{aligned}$$

This earns (4 marks).

**Revise:** [[physics/01-units-and-dimensions|Units and Dimensions]].

</details>

### (b) How fast a blast spreads
<!-- q: open id="b65b2397" marks="8" -->

The radius $R$ of a blast depends on its energy $E$, the density $\rho$ of the air and the time $t$. Find a formula for $R$. How much bigger is the radius after 32 times as long? (8 marks)

<details><summary>Solution</summary>

Let $R = kE^a\rho^bt^c$ (1 mark).

$$\begin{aligned}
\text{L} &= (\text{ML}^2\text{T}^{-2})^a(\text{ML}^{-3})^b\ \text{T}^c &&\text{collect the powers of each letter} \\
&= \text{M}^{a+b}\ \text{L}^{2a-3b}\ \text{T}^{-2a+c}
\end{aligned}$$

This earns (2 marks).

- M: $b = -a$. L: $2a + 3a = 1$, so $a = \frac15$ and $b = -\frac15$ (2 marks).
- T: $c = 2a = \frac25$ (1 mark).

So $\boldsymbol{R = k\left(\dfrac{Et^2}{\rho}\right)^{1/5}}$ (1 mark). After 32 times as long, $32^{2/5} = \mathbf{4}$ times (1 mark).

**Revise:** [[physics/02-dimensional-analysis|Dimensional Analysis]].

</details>

## Question 4

### (a) The chase
<!-- q: open id="452747b8" marks="8" -->

A bus at a steady 15 m/s passes a car at rest. At that moment the car starts, with an acceleration of 3 m/s². Find (i) when the car catches the bus, (ii) how far they have gone, (iii) the speed of the car then, (iv) when the gap between them was greatest. (8 marks)

<details><summary>Solution</summary>

**(i)** They have gone equally far:

$$\begin{aligned}
\frac12(3)t^2 &= 15t &&\text{divide by t} \\
1.5t &= 15 &&\text{divide} \\
t &= \mathbf{10 \text{ s}}
\end{aligned}$$

This earns (3 marks).

**(ii)** $15 \times 10 = \mathbf{150 \text{ m}}$ (1 mark).

**(iii)** $3 \times 10 = \mathbf{30 \text{ m/s}}$ (2 marks).

**(iv)** When their speeds were equal: $3t = 15$, so $t = \mathbf{5 \text{ s}}$ (2 marks).

![Distance against time: a straight line for the bus and a curve for the car, meeting at 10 s.](../../rigid-body-dynamics/images/phy-p2-chase.svg)

**Revise:** [[rigid-body-dynamics/01-kinematics-of-a-particle/01-kinematics-of-a-particle-1|Kinematics of a Particle 1]].

</details>

### (b) An arrow as a vector
<!-- q: open id="fbccfe83" marks="7" -->

An arrow leaves the ground at 40 m/s, at 30° above the level. (i) Write its velocity after $t$ seconds as a vector. (ii) Integrate to get its place. (iii) Find when and where it lands. ($\cos 30° = 0.866$.) (7 marks)

<details><summary>Solution</summary>

**(i)** Across $40\cos 30° = 34.64$ and up $40\sin 30° = 20$ (1 mark), so $\mathbf v = \mathbf{(34.64,\ 20 - 10t)}$ (1 mark).

**(ii)** $\mathbf r = \mathbf{(34.64t,\ 20t - 5t^2)}$ (2 marks).

**(iii)** $20t - 5t^2 = 0$, so $t = \mathbf{4 \text{ s}}$ (1 mark). Then $x = 34.64 \times 4 = \mathbf{138.6 \text{ m}}$ (2 marks).

**Revise:** [[mathematics/04-linear-algebra/02-vectors/01-vectors-1|Vectors 1]] and [[mathematics/06-calculus/07-vector-calculus/01-vector-functions|Vector Functions]] and [[rigid-body-dynamics/01-kinematics-of-a-particle/02-kinematics-of-a-particle-2|Kinematics of a Particle 2]].

</details>

## Question 5

### (a) Over the edge of the table
<!-- q: open id="0cfb9617" marks="7" -->

A 4 kg block on a table is joined by a light string, over a smooth pulley at the edge, to a 6 kg block that hangs. The coefficient of friction of the table is 0.25. Find (i) the friction, (ii) the acceleration, (iii) the tension. (iv) Which law tells you that a block at rest stays at rest until the string pulls it? (7 marks)

<details><summary>Solution</summary>

**(i)** $0.25 \times 40 = \mathbf{10 \text{ N}}$ (1 mark).

**(ii)** Hanging: $60 - T = 6a$. On the table: $T - 10 = 4a$ (2 marks). Add them:

$$\begin{aligned}
50 &= 10a &&\text{divide} \\
a &= \mathbf{5 \text{ m/s}^2}
\end{aligned}$$

This earns (1 mark).

**(iii)** $T = 60 - 6 \times 5 = \mathbf{30 \text{ N}}$ (2 marks).

**(iv)** Newton's **first** law (1 mark).

![A block on a table joined over a pulley to a hanging block.](../../rigid-body-dynamics/images/phy-p2-table.svg)

**Revise:** [[rigid-body-dynamics/02-kinetics-of-a-particle/01-kinetics-of-a-particle-1|Kinetics of a Particle 1]] and [[statics/01-forces-and-newtons-laws|Forces and Newton's Laws]].

</details>

### (b) The parachute
<!-- q: open id="36959067" marks="8" -->

The drag on an 80 kg parachutist is $cv^2$. Before the parachute opens $c = 0.32$, and after it opens $c = 32$ (in SI units). Find (i) the steady speed before, (ii) the acceleration when they fall at 25 m/s before it opens, (iii) the steady speed after. (iv) What happens just after it opens? (8 marks)

<details><summary>Solution</summary>

**(i)** At a steady speed the drag balances the weight (1 mark):

$$\begin{aligned}
cv^2 &= mg &&\text{make v the subject} \\
v &= \sqrt{\frac{mg}{c}} &&\text{put the values in} \\
&= \sqrt{\frac{800}{0.32}} &&\text{divide, and take the root} \\
&= \mathbf{50 \text{ m/s}}
\end{aligned}$$

This earns (2 marks).

**(ii)** $\dfrac{800 - 0.32 \times 625}{80} = \dfrac{600}{80} = \mathbf{7.5 \text{ m/s}^2}$ (2 marks).

**(iii)** $\sqrt{\dfrac{800}{32}} = \mathbf{5 \text{ m/s}}$ (1 mark).

**(iv)** The drag is much bigger than the weight, so they **slow down quickly** (1 mark), until the two are equal again at 5 m/s (1 mark).

**Revise:** [[rigid-body-dynamics/02-kinetics-of-a-particle/02-kinetics-of-a-particle-2|Kinetics of a Particle 2]].

</details>

## Question 6

### (a) Water for the tank
<!-- q: open id="71933d50" marks="7" -->

A pump lifts 600 kg of water by 10 m in 2 minutes. (i) Find the work done on the water. (ii) Find the useful power. (iii) The pump is 80% efficient. What power does it take in? (iv) What would the speed of the water be if it fell back 10 m? (7 marks)

<details><summary>Solution</summary>

**(i)** $mgh = 600 \times 10 \times 10 = \mathbf{60\,000 \text{ J}}$ (1 mark).

**(ii)** $\dfrac{60\,000}{120} = \mathbf{500 \text{ W}}$ (2 marks).

**(iii)** $\dfrac{500}{0.8} = \mathbf{625 \text{ W}}$ (2 marks).

**(iv)** $\sqrt{2gh} = \sqrt{200} = \mathbf{14.1 \text{ m/s}}$ (2 marks).

**Revise:** [[rigid-body-dynamics/03-energy-and-momentum-methods/01-energy-and-momentum-methods-1|Energy and Momentum Methods 1]].

</details>

### (b) Head on
<!-- q: open id="995b91c1" marks="8" -->

A 2 kg trolley at 4 m/s meets a 1 kg trolley coming at 2 m/s the other way. They stick. Find (i) the velocity of the centre of mass before they meet, (ii) their velocity after, (iii) the energy before and after. (iv) Show that the energy left is the energy of the centre of mass. (8 marks)

<details><summary>Solution</summary>

**(i)** $\dfrac{2(4) + 1(-2)}{3} = \mathbf{2 \text{ m/s}}$ (2 marks).

**(ii)** Momentum is conserved: $6 = 3v$, so $v = \mathbf{2 \text{ m/s}}$ (2 marks).

**(iii)** Before: $\frac12(2)(16) + \frac12(1)(4) = \mathbf{18 \text{ J}}$ (1 mark). After: $\frac12(3)(4) = \mathbf{6 \text{ J}}$ (1 mark).

**(iv)** $\frac12Mv_G^2 = \frac12 \times 3 \times 2^2 = \mathbf{6 \text{ J}}$ (1 mark). The other 12 J was motion **about** the centre of mass, and the crash can take only that (1 mark).

**Revise:** [[rigid-body-dynamics/03-energy-and-momentum-methods/02-energy-and-momentum-methods-2|Energy and Momentum Methods 2]] and [[rigid-body-dynamics/11-systems-of-particles-and-rigid-bodies|Systems of Particles and Rigid Bodies]].

</details>

## About this mock exam

We hold no past paper for PHY 101, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Every number is checked, and every picture drawn, by `scripts/diagrams/physics_101_mocks.py`.
