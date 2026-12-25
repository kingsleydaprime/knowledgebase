---
id: d828c42f-ba59-427a-a838-0e92006b9bfb
kind: exam
minutes: 120
choose: 4
---

# PHY 101 Mock Exam 3

This mock covers all of PHY 101: space, time, units and dimensions; vectors and the calculus of vectors; motion in a line, along a curve and seen from a moving body; Newton's laws and the equations of motion; energy, momentum and collisions; systems of particles and the centre of mass; torque, angular momentum and moments of inertia; gyroscopes; and gravitation, orbits and escape velocity. Sit it closed book, on paper, in one go. You need a simple calculator. Take $g = 10$ m/s² and $G = 6.67 \times 10^{-11}$ N m²/kg², unless a question says otherwise.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) The scale in the lift
<!-- q: open id="c8f4e78d" marks="8" -->

(i) State Newton's third law. (ii) A 60 kg person stands on a scale in a lift. The scale shows 500 N. Find the acceleration of the lift, with its direction. (iii) A student says, "The table pushes the book up and the weight pulls it down, so these are a third-law pair." Correct the student. (8 marks)

<details><summary>Solution</summary>

**(i)** When one body pushes a second, the second pushes back on the first with an **equal and opposite** force of the same kind (2 marks).

**(ii)** Take down as plus:

$$\begin{aligned}
mg - N &= ma &&\text{make a the subject} \\
a &= \frac{mg - N}{m} &&\text{put the values in} \\
&= \frac{600 - 500}{60} &&\text{divide} \\
&= \mathbf{1.67 \text{ m/s}^2}
\end{aligned}$$

This earns (3 marks), **downwards** (1 mark).

**(iii)** Both forces act on the **same** body, the book, so they are not a pair (1 mark). The partner of the weight is the book's pull **on the Earth** (1 mark).

**Revise:** [[statics/01-forces-and-newtons-laws|Forces and Newton's Laws]] and [[rigid-body-dynamics/02-kinetics-of-a-particle/01-kinetics-of-a-particle-1|Kinetics of a Particle 1]].

</details>

### (b) The skid marks
<!-- q: open id="4cdd5546" marks="7" -->

A car leaves skid marks 45 m long before it stops. The coefficient of friction is 0.4. (i) Use energy to find its speed when it began to skid. (ii) Was it over a limit of 60 km/h? (7 marks)

<details><summary>Solution</summary>

**(i)** Friction takes all the moving energy:

$$\begin{aligned}
\frac12mv^2 &= \mu mgd &&\text{cancel m, and make v the subject} \\
v &= \sqrt{2\mu gd} &&\text{put the values in} \\
&= \sqrt{2 \times 0.4 \times 10 \times 45} &&\text{multiply, and take the root} \\
&= \mathbf{19.0 \text{ m/s}}
\end{aligned}$$

This earns (4 marks).

**(ii)** $18.97 \times 3.6 = \mathbf{68.3 \text{ km/h}}$ (2 marks), so **yes** (1 mark).

**Revise:** [[rigid-body-dynamics/03-energy-and-momentum-methods/01-energy-and-momentum-methods-1|Energy and Momentum Methods 1]].

</details>

## Question 2

### (a) Arrows in space
<!-- q: open id="c16273c8" marks="7" -->

$\mathbf p = (3, -2, 6)$ and $\mathbf q = (-3, 4, 2)$. Find (i) the length of $\mathbf p$, (ii) a unit vector along $\mathbf p$, (iii) $\mathbf p + \mathbf q$ and its length, (iv) $\mathbf p - \mathbf q$. (7 marks)

<details><summary>Solution</summary>

**(i)** $\sqrt{9 + 4 + 36} = \mathbf{7}$ (2 marks).

**(ii)** $\mathbf{\frac17(3, -2, 6)}$ (1 mark).

**(iii)** $\mathbf{(0, 2, 8)}$ (1 mark), with a length of $\sqrt{68} = \mathbf{8.25}$ (1 mark).

**(iv)** $\mathbf{(6, -6, 4)}$ (2 marks).

**Revise:** [[mathematics/04-linear-algebra/02-vectors/01-vectors-1|Vectors 1]].

</details>

### (b) A push that grows
<!-- q: open id="7af407d2" marks="8" -->

A particle has the acceleration $\mathbf a = (6t,\ 2)$ m/s². At $t = 0$ it is at $(0, 3)$ m with velocity $(1, 0)$ m/s. Find (i) $\mathbf v$ after $t$ seconds, (ii) $\mathbf r$ after $t$ seconds, (iii) both at $t = 2$. (8 marks)

<details><summary>Solution</summary>

**(i)** Integrate, and add the starting velocity: $\mathbf v = \mathbf{(3t^2 + 1,\ 2t)}$ (3 marks).

**(ii)** Integrate again, and add the starting place: $\mathbf r = \mathbf{(t^3 + t,\ t^2 + 3)}$ (3 marks).

**(iii)** $\mathbf v = \mathbf{(13, 4) \text{ m/s}}$ (1 mark) and $\mathbf r = \mathbf{(10, 7) \text{ m}}$ (1 mark).

**Revise:** [[mathematics/06-calculus/07-vector-calculus/01-vector-functions|Vector Functions]].

</details>

## Question 3

### (a) Waves on deep water
<!-- q: open id="48d46da9" marks="8" -->

The speed $v$ of a wave on deep water may depend on $g$, the wavelength $\lambda$ (a length) and the density $\rho$ of the water. (i) Find a formula for $v$. (ii) What does it say about salt water and fresh water? (iii) A wave of wavelength 9 m is how many times as fast as one of 1 m? (8 marks)

<details><summary>Solution</summary>

**(i)** Let $v = kg^a\lambda^b\rho^c$ (1 mark).

$$\begin{aligned}
\text{LT}^{-1} &= (\text{LT}^{-2})^a\ \text{L}^b\ (\text{ML}^{-3})^c &&\text{collect the powers of each letter} \\
&= \text{M}^c\ \text{L}^{a+b-3c}\ \text{T}^{-2a}
\end{aligned}$$

This earns (1 mark). M: $c = 0$ (1 mark). T: $a = \frac12$ (1 mark). L: $b = \frac12$ (1 mark). So $\boldsymbol{v = k\sqrt{g\lambda}}$ (1 mark).

**(ii)** The density doesn't matter, so the speeds are **the same** (1 mark).

**(iii)** $\sqrt9 = \mathbf{3}$ times (1 mark).

**Revise:** [[physics/02-dimensional-analysis|Dimensional Analysis]].

</details>

### (b) A very long unit
<!-- q: open id="0b11ad6d" marks="7" -->

(i) A light-year is the distance that light goes in one year. Light moves at $3.00 \times 10^8$ m/s, and a year has $3.156 \times 10^7$ s. Find a light-year in metres and in kilometres. (ii) Find the dimensions of angular momentum. (iii) A wire has an area of 0.5 mm². Write it in m². (7 marks)

<details><summary>Solution</summary>

**(i)** $3.00 \times 10^8 \times 3.156 \times 10^7 = \mathbf{9.47 \times 10^{15} \text{ m}}$ (2 marks), which is $\mathbf{9.47 \times 10^{12} \text{ km}}$ (1 mark).

**(ii)** $[r][m][v] = \text{L} \times \text{M} \times \text{LT}^{-1} = \mathbf{ML^2T^{-1}}$ (2 marks).

**(iii)** 1 mm² is $10^{-6}$ m², so $\mathbf{5 \times 10^{-7} \text{ m}^2}$ (2 marks).

**Revise:** [[physics/01-units-and-dimensions|Units and Dimensions]].

</details>

## Question 4

### (a) A well and a crossroads
<!-- q: open id="f45c6557" marks="7" -->

(i) A stone dropped into a dry well takes 2.5 s to hit the bottom. Find the depth, and its speed at the bottom. (ii) Car $A$ drives east at 20 m/s and car $B$ north at 15 m/s. Find the velocity of $A$ as seen from $B$. (7 marks)

<details><summary>Solution</summary>

**(i)** $h = \frac12gt^2 = 5 \times 6.25 = \mathbf{31.25 \text{ m}}$ (2 marks). $v = gt = \mathbf{25 \text{ m/s}}$ (1 mark).

**(ii)**

$$\begin{aligned}
\mathbf v &= \mathbf v_A - \mathbf v_B &&\text{put the values in} \\
&= (20, 0) - (0, 15) &&\text{subtract} \\
&= \mathbf{(20, -15) \text{ m/s}}
\end{aligned}$$

This earns (2 marks). Its size is $\sqrt{400 + 225} = \mathbf{25 \text{ m/s}}$ (1 mark), at $\mathbf{36.9°}$ **south of east** (1 mark).

![The velocities of A and B, and the velocity of A seen from B.](../../rigid-body-dynamics/images/phy-p3-cross.svg)

**Revise:** [[rigid-body-dynamics/01-kinematics-of-a-particle/01-kinematics-of-a-particle-1|Kinematics of a Particle 1]] and [[rigid-body-dynamics/01-kinematics-of-a-particle/02-kinematics-of-a-particle-2|Kinematics of a Particle 2]].

</details>

### (b) Banked roads and turntables
<!-- q: open id="36553531" marks="8" -->

(i) A road bends with a radius of 80 m. At which angle must it lean so that a car at 20 m/s needs no friction? (ii) A coin lies 0.3 m from the centre of a turntable, with a coefficient of friction of 0.3. At which angular velocity does it begin to slide? (8 marks)

<details><summary>Solution</summary>

**(i)** Only the road's push $N$ and the weight act (1 mark): $N\sin\theta = \dfrac{mv^2}{r}$ and $N\cos\theta = mg$ (1 mark). Divide them:

$$\begin{aligned}
\tan\theta &= \frac{v^2}{rg} &&\text{put the values in} \\
&= \frac{400}{800} &&\text{divide} \\
&= 0.5 &&\text{use tan⁻¹} \\
\theta &= \mathbf{26.6°}
\end{aligned}$$

This earns (2 marks).

![A car on a banked road with the push of the road and the weight.](../../rigid-body-dynamics/images/phy-p3-bank.svg)

**(ii)**

$$\begin{aligned}
mr\omega^2 &= \mu mg &&\text{cancel m, and make ω the subject} \\
\omega &= \sqrt{\frac{\mu g}{r}} &&\text{put the values in} \\
&= \sqrt{\frac{3}{0.3}} &&\text{take the root} \\
&= \mathbf{3.16 \text{ rad/s}}
\end{aligned}$$

This earns (4 marks).

**Revise:** [[rigid-body-dynamics/02-kinetics-of-a-particle/02-kinetics-of-a-particle-2|Kinetics of a Particle 2]].

</details>

## Question 5

### (a) A kick, and a walk in a canoe
<!-- q: open id="471c47b7" marks="7" -->

(i) The force on a ball rises evenly from 0 to 200 N and falls evenly back to 0, in 0.06 s in all. Find the impulse. (ii) The ball has a mass of 0.5 kg and was at rest. Find its speed. (iii) A 60 kg person walks 3 m along a 120 kg canoe that is at rest on still water. How far does the canoe move over the water? (7 marks)

<details><summary>Solution</summary>

**(i)** The area of a triangle: $\frac12 \times 0.06 \times 200 = \mathbf{6 \text{ N s}}$ (2 marks).

**(ii)** $\dfrac{6}{0.5} = \mathbf{12 \text{ m/s}}$ (1 mark).

**(iii)** No outside force acts along the water, so the centre of mass stays still (1 mark). If the canoe moves back $x$, the person moves forward $3 - x$ over the water:

$$\begin{aligned}
60(3 - x) &= 120x &&\text{open the bracket, and collect x} \\
180 &= 180x &&\text{divide} \\
x &= \mathbf{1 \text{ m}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[rigid-body-dynamics/03-energy-and-momentum-methods/02-energy-and-momentum-methods-2|Energy and Momentum Methods 2]] and [[rigid-body-dynamics/11-systems-of-particles-and-rigid-bodies|Systems of Particles and Rigid Bodies]].

</details>

### (b) A ball hits a door
<!-- q: open id="37c292bb" marks="8" -->

A 24 kg door is 0.8 m wide, and turns freely on its hinges like a rod about its end. A 0.5 kg ball of clay at 16 m/s hits it at right angles, 0.7 m from the hinges, and sticks. Find (i) the moment of inertia of the door, (ii) the angular momentum of the clay about the hinges, (iii) the angular velocity of the door after. (8 marks)

<details><summary>Solution</summary>

**(i)** $I = \frac13ml^2 = \frac13 \times 24 \times 0.64 = \mathbf{5.12 \text{ kg m}^2}$ (2 marks).

**(ii)** $L = rmv = 0.7 \times 0.5 \times 16 = \mathbf{5.6 \text{ kg m}^2\text{/s}}$ (2 marks).

**(iii)** With the clay, $I = 5.12 + 0.5 \times 0.49 = 5.365$ (1 mark). The hinges have no torque about themselves, so $L$ is conserved (1 mark):

$$\begin{aligned}
\omega &= \frac LI &&\text{put the values in} \\
&= \frac{5.6}{5.365} &&\text{divide} \\
&= \mathbf{1.04 \text{ rad/s}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[rigid-body-dynamics/08-moments-and-products-of-inertia|Moments and Products of Inertia]] and [[rigid-body-dynamics/10-angular-velocity-and-angular-momentum|Angular Velocity and Angular Momentum]].

</details>

## Question 6

### (a) A toy gyroscope
<!-- q: open id="252e7b1d" marks="8" -->

A gyroscope is a 0.4 kg disc of radius 0.05 m. It spins at 240 rad/s, with its centre 0.06 m from the support. Find (i) its moment of inertia, (ii) the rate of precession, (iii) the time of one trip round. (iv) What changes if it leans more? (v) What changes if a small weight is hung on its free end? (8 marks)

<details><summary>Solution</summary>

**(i)** $\frac12 \times 0.4 \times 0.0025 = \mathbf{5 \times 10^{-4} \text{ kg m}^2}$ (2 marks).

**(ii)**

$$\begin{aligned}
\Omega &= \frac{mgr}{I\omega} &&\text{put the values in} \\
&= \frac{0.4 \times 10 \times 0.06}{5 \times 10^{-4} \times 240} &&\text{work out above and below} \\
&= \frac{0.24}{0.12} &&\text{divide} \\
&= \mathbf{2 \text{ rad/s}}
\end{aligned}$$

This earns (2 marks).

**(iii)** $\dfrac{2\pi}{2} = \mathbf{3.14 \text{ s}}$ (1 mark).

**(iv)** **Nothing**, for a fast spin: the angle cancels (1 mark).

**(v)** The torque is bigger, so it precesses **faster** (2 marks).

**Revise:** [[rigid-body-dynamics/15-spinning-tops-and-gyrostats|Spinning Tops and Gyrostats]].

</details>

### (b) The long way round
<!-- q: open id="a7893483" marks="7" -->

A comet is 0.5 times the Earth's distance from the Sun at its nearest, and 30 times at its farthest. (i) Find its average distance $a$ (half the length of its ellipse). (ii) How long is its year? (iii) At its nearest it moves at 60 km/s. How fast is it at its farthest? (iv) Which of Kepler's laws did you use in (iii)? (7 marks)

<details><summary>Solution</summary>

**(i)** $a = \dfrac{0.5 + 30}{2} = \mathbf{15.25}$ times the Earth's (1 mark).

**(ii)** $T^2 = a^3 = 15.25^3 = 3547$, so $T = \mathbf{59.6}$ **years** (3 marks).

**(iii)** $r_1v_1 = r_2v_2$, so $v_2 = \dfrac{0.5 \times 60}{30} = \mathbf{1 \text{ km/s}}$ (2 marks).

**(iv)** The **second** law, equal areas in equal times (1 mark).

**Revise:** [[rigid-body-dynamics/23-gravitation-and-orbits|Gravitation and Orbits]].

</details>

## About this mock exam

We hold no past paper for PHY 101, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Every number is checked, and every picture drawn, by `scripts/diagrams/physics_101_mocks.py`.
