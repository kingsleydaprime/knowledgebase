---
id: 2396758b-415b-4b8a-9c99-9f25c7c238b9
kind: exam
minutes: 120
choose: 4
---

# FSC 115 Mock Exam 1

This mock covers all of FSC 115: space, time, units and dimensions; vectors and the calculus of vectors; motion in a line, along a curve and seen from a moving body; Newton's laws and the equations of motion; energy, momentum and collisions; systems of particles and the centre of mass; torque, angular momentum and moments of inertia; gyroscopes; and gravitation, orbits and escape velocity. Sit it closed book, on paper, in one go. You need a simple calculator. Take $g = 10$ m/s² and $G = 6.67 \times 10^{-11}$ N m²/kg², unless a question says otherwise.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Changing units
<!-- q: open id="01342af2" marks="7" -->

(i) Change 72 km/h into m/s. (ii) Copper has a density of 8.9 g/cm³. Change it into kg/m³. (iii) Find the dimensions of pressure, and name its SI unit. (7 marks)

<details><summary>Solution</summary>

**(i)** $72 \times \dfrac{1000}{3600} = \mathbf{20 \text{ m/s}}$ (2 marks).

**(ii)** 1 m³ is $10^6$ cm³, and 1 kg is $10^3$ g (1 mark). So $8.9 \times \dfrac{10^6}{10^3} = \mathbf{8900 \text{ kg/m}^3}$ (1 mark).

**(iii)**

$$\begin{aligned}
[p] &= \frac{[F]}{[A]} &&\text{put the dimensions in} \\
&= \frac{\text{MLT}^{-2}}{\text{L}^2} &&\text{subtract the powers of L} \\
&= \mathbf{ML^{-1}T^{-2}}
\end{aligned}$$

This earns (2 marks). The unit is the **pascal** (1 mark).

**Revise:** [[physics/01-units-and-dimensions|Units and Dimensions]].

</details>

### (b) A drop that trembles
<!-- q: open id="a72dd1d3" marks="8" -->

A small drop of water trembles. The time $t$ of one tremble depends on its density $\rho$, its radius $r$ and the surface tension $S$, whose dimensions are MT⁻². Find a formula for $t$. By what factor does $t$ change if the radius is 4 times as big? (8 marks)

<details><summary>Solution</summary>

Let $t = k\rho^a r^b S^c$ (1 mark).

$$\begin{aligned}
\text{T} &= (\text{ML}^{-3})^a\ \text{L}^b\ (\text{MT}^{-2})^c &&\text{collect the powers of each letter} \\
&= \text{M}^{a+c}\ \text{L}^{-3a+b}\ \text{T}^{-2c}
\end{aligned}$$

This earns (2 marks).

- T: $-2c = 1$, so $c = -\frac12$ (1 mark).
- M: $a + c = 0$, so $a = \frac12$ (1 mark).
- L: $b = 3a = \frac32$ (1 mark).

So $\boldsymbol{t = k\sqrt{\dfrac{\rho r^3}{S}}}$ (1 mark). With 4 times the radius, $t$ grows by $4^{3/2} = \mathbf{8}$ (1 mark).

**Revise:** [[physics/02-dimensional-analysis|Dimensional Analysis]].

</details>

## Question 2

### (a) Two pulls
<!-- q: open id="4b1f6eeb" marks="7" -->

(i) How does a vector differ from a scalar? Give one example of each. (ii) A box is pulled with 6 N to the east and 8 N to the north. Find the size and direction of the resultant. (iii) What third force would keep the box still? (7 marks)

<details><summary>Solution</summary>

**(i)** A **vector** has a size and a direction, such as a force; a **scalar** has a size only, such as a mass (2 marks).

**(ii)** The two pulls are at right angles:

$$\begin{aligned}
R &= \sqrt{6^2 + 8^2} &&\text{square, add, take the root} \\
&= \mathbf{10 \text{ N}}
\end{aligned}$$

This earns (2 marks). $\tan\theta = \frac86$, so $\theta = \mathbf{53.1°}$ north of east (1 mark).

![Pulls of 6 N and 8 N at right angles, with a resultant of 10 N.](../../physics/images/phy-f1-pulls.svg)

**(iii)** **10 N in the opposite direction**, 53.1° south of west (2 marks).

**Revise:** [[mathematics/04-linear-algebra/02-vectors/01-vectors-1|Vectors 1]].

</details>

### (b) A bee in the room
<!-- q: open id="1968c911" marks="8" -->

A bee is at $\mathbf r = (t^3 - 3t,\ 2t^2)$ metres after $t$ seconds. (i) Find its velocity and speed at $t = 2$. (ii) Find its acceleration at $t = 2$. (iii) When does it move exactly along the $y$ direction? (8 marks)

<details><summary>Solution</summary>

**(i)** Differentiate each part: $\mathbf v = (3t^2 - 3,\ 4t)$ (2 marks). At $t = 2$, $\mathbf v = \mathbf{(9, 8) \text{ m/s}}$ (1 mark).

$$\begin{aligned}
|\mathbf v| &= \sqrt{9^2 + 8^2} &&\text{add, and take the root} \\
&= \mathbf{12.0 \text{ m/s}}
\end{aligned}$$

This earns (1 mark).

**(ii)** $\mathbf a = (6t,\ 4)$ (1 mark), so at $t = 2$ it is $\mathbf{(12, 4) \text{ m/s}^2}$ (1 mark).

**(iii)** The $x$ part of $\mathbf v$ is zero: $3t^2 - 3 = 0$, so $t = \mathbf{1 \text{ s}}$ (2 marks).

**Revise:** [[mathematics/06-calculus/07-vector-calculus/01-vector-functions|Vector Functions]].

</details>

## Question 3

### (a) A long kick
<!-- q: open id="2ec27bad" marks="8" -->

A ball is kicked from level ground at 25 m/s, at an angle whose sine is 0.6 and cosine 0.8. Find (i) the two parts of its velocity, (ii) the time in the air, (iii) the range, (iv) the greatest height. (8 marks)

<details><summary>Solution</summary>

**(i)** Across: $25 \times 0.8 = \mathbf{20}$ m/s. Up: $25 \times 0.6 = \mathbf{15}$ m/s (2 marks).

**(ii)** It lands when its height is zero again:

$$\begin{aligned}
0 &= 15t - \frac12(10)t^2 &&\text{divide by t} \\
t &= \frac{15}{5} &&\text{divide} \\
&= \mathbf{3 \text{ s}}
\end{aligned}$$

This earns (2 marks).

**(iii)** $20 \times 3 = \mathbf{60 \text{ m}}$ (2 marks).

**(iv)** $\dfrac{15^2}{2 \times 10} = \mathbf{11.25 \text{ m}}$ (2 marks).

![The path of the ball, 60 m long and 11.25 m high.](../../rigid-body-dynamics/images/phy-f1-kick.svg)

**Revise:** [[rigid-body-dynamics/01-kinematics-of-a-particle/02-kinematics-of-a-particle-2|Kinematics of a Particle 2]] and [[rigid-body-dynamics/01-kinematics-of-a-particle/01-kinematics-of-a-particle-1|Kinematics of a Particle 1]].

</details>

### (b) In the lift
<!-- q: open id="f86ee469" marks="7" -->

(i) State Newton's three laws of motion. (ii) A 60 kg person stands in a lift that accelerates upwards at 2 m/s². Find the push of the floor on them. (iii) What is it when the lift moves up at a steady 3 m/s? (7 marks)

<details><summary>Solution</summary>

**(i)** One mark each (3 marks):

1. A body stays at rest, or moves steadily in a straight line, unless a **resultant force** acts on it.
2. The resultant force equals the rate of change of momentum; for a fixed mass, $\mathbf{F = ma}$.
3. When one body pushes a second, the second pushes back on the first with an **equal and opposite** force.

**(ii)**

$$\begin{aligned}
N - mg &= ma &&\text{make N the subject} \\
N &= m(g + a) &&\text{put the values in} \\
&= 60 \times 12 &&\text{multiply} \\
&= \mathbf{720 \text{ N}}
\end{aligned}$$

This earns (3 marks).

**(iii)** No acceleration, so $N = 60 \times 10 = \mathbf{600 \text{ N}}$ (1 mark).

**Revise:** [[statics/01-forces-and-newtons-laws|Forces and Newton's Laws]] and [[rigid-body-dynamics/02-kinetics-of-a-particle/01-kinetics-of-a-particle-1|Kinetics of a Particle 1]].

</details>

## Question 4

### (a) Pull the crate
<!-- q: open id="7f61fd05" marks="7" -->

A 4 kg crate rests on a level floor with a coefficient of friction of 0.25. A level pull of 30 N acts on it. Find (i) the friction, (ii) the acceleration, (iii) the speed after 3 s. (7 marks)

<details><summary>Solution</summary>

**(i)** $N = 4 \times 10 = 40$ N (1 mark), so $F = \mu N = 0.25 \times 40 = \mathbf{10 \text{ N}}$ (1 mark).

**(ii)**

$$\begin{aligned}
P - F &= ma &&\text{make a the subject} \\
a &= \frac{P - F}{m} &&\text{put the values in} \\
&= \frac{30 - 10}{4} &&\text{divide} \\
&= \mathbf{5 \text{ m/s}^2}
\end{aligned}$$

This earns (3 marks).

**(iii)** $v = u + at = 0 + 5 \times 3 = \mathbf{15 \text{ m/s}}$ (2 marks).

**Revise:** [[rigid-body-dynamics/02-kinetics-of-a-particle/01-kinetics-of-a-particle-1|Kinetics of a Particle 1]].

</details>

### (b) Round the bend
<!-- q: open id="a243a051" marks="8" -->

(i) A 900 kg car goes round a level bend of radius 50 m. The coefficient of friction is 0.5. Find the greatest safe speed. (ii) Does a loaded car, of 1200 kg, have a different limit? (iii) What does the car do if it goes faster? (8 marks)

<details><summary>Solution</summary>

**(i)** Friction is the only force towards the centre (1 mark).

$$\begin{aligned}
\frac{mv^2}{r} &= \mu mg &&\text{cancel m, and make v the subject} \\
v &= \sqrt{\mu gr} &&\text{put the values in} \\
&= \sqrt{0.5 \times 10 \times 50} &&\text{multiply, and take the root} \\
&= \mathbf{15.8 \text{ m/s}}
\end{aligned}$$

This earns (4 marks).

**(ii)** **No** (1 mark): the mass cancels (1 mark).

**(iii)** Friction can't hold it on the circle, so it slides **outwards**, onto a wider path (1 mark).

**Revise:** [[rigid-body-dynamics/02-kinetics-of-a-particle/02-kinetics-of-a-particle-2|Kinetics of a Particle 2]].

</details>

## Question 5

### (a) Down the slide
<!-- q: open id="18933eeb" marks="7" -->

A 2 kg box slides from rest down a smooth slide 5 m high, and then along a rough level floor with a coefficient of friction of 0.4. Find (i) its speed at the bottom, (ii) how far it goes along the floor. (7 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
\frac12mv^2 &= mgh &&\text{cancel m, and make v the subject} \\
v &= \sqrt{2gh} &&\text{put the values in} \\
&= \sqrt{2 \times 10 \times 5} &&\text{take the root} \\
&= \mathbf{10 \text{ m/s}}
\end{aligned}$$

This earns (3 marks).

**(ii)** Friction turns all the energy into heat:

$$\begin{aligned}
\mu mgd &= mgh &&\text{cancel mg, and make d the subject} \\
d &= \frac h\mu &&\text{put the values in} \\
&= \frac{5}{0.4} &&\text{divide} \\
&= \mathbf{12.5 \text{ m}}
\end{aligned}$$

This earns (4 marks).

![A slide 5 m high, and a floor on which the box stops after 12.5 m.](../../rigid-body-dynamics/images/phy-f1-slide.svg)

**Revise:** [[rigid-body-dynamics/03-energy-and-momentum-methods/01-energy-and-momentum-methods-1|Energy and Momentum Methods 1]].

</details>

### (b) Trolleys that lock
<!-- q: open id="8c3d5461" marks="8" -->

A 3 kg trolley at 6 m/s hits a 1 kg trolley at rest, and they lock together. Find (i) their speed, (ii) the energy lost, (iii) the speed of the centre of mass before the crash. Say why (iii) equals (i). (8 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
m_1u_1 + m_2u_2 &= (m_1 + m_2)v &&\text{make v the subject} \\
v &= \frac{m_1u_1 + m_2u_2}{m_1 + m_2} &&\text{put the values in} \\
&= \frac{3 \times 6 + 0}{4} &&\text{divide} \\
&= \mathbf{4.5 \text{ m/s}}
\end{aligned}$$

This earns (3 marks).

**(ii)** Before: $\frac12 \times 3 \times 36 = 54$ J. After: $\frac12 \times 4 \times 4.5^2 = 40.5$ J. Lost: $\mathbf{13.5 \text{ J}}$ (2 marks).

**(iii)** $\dfrac{\sum mv}{\sum m} = \dfrac{18}{4} = \mathbf{4.5 \text{ m/s}}$ (2 marks). Only **inside** forces act in the crash, and they can't change the motion of the centre of mass (1 mark).

**Revise:** [[rigid-body-dynamics/03-energy-and-momentum-methods/02-energy-and-momentum-methods-2|Energy and Momentum Methods 2]] and [[rigid-body-dynamics/11-systems-of-particles-and-rigid-bodies|Systems of Particles and Rigid Bodies]].

</details>

## Question 6

### (a) Start the grindstone
<!-- q: open id="0c205528" marks="7" -->

A grindstone is an 8 kg disc of radius 0.5 m, at rest. A steady torque of 4 N m acts for 5 s. Find (i) its moment of inertia, (ii) its angular momentum at the end, (iii) its angular velocity, (iv) its energy. (7 marks)

<details><summary>Solution</summary>

**(i)** $I = \frac12mR^2 = \frac12 \times 8 \times 0.25 = \mathbf{1 \text{ kg m}^2}$ (2 marks).

**(ii)** $L = \tau t = 4 \times 5 = \mathbf{20 \text{ kg m}^2\text{/s}}$ (2 marks).

**(iii)** $\omega = \dfrac LI = \dfrac{20}{1} = \mathbf{20 \text{ rad/s}}$ (1 mark).

**(iv)** $\frac12I\omega^2 = \frac12 \times 1 \times 400 = \mathbf{200 \text{ J}}$ (2 marks).

**Revise:** [[rigid-body-dynamics/08-moments-and-products-of-inertia|Moments and Products of Inertia]] and [[rigid-body-dynamics/10-angular-velocity-and-angular-momentum|Angular Velocity and Angular Momentum]].

</details>

### (b) Spinning, and leaving
<!-- q: open id="8d23fc52" marks="8" -->

(i) A gyroscope of mass 1 kg has $I = 0.02$ kg m² and spins at 100 rad/s. Its centre is 0.1 m from the support. Find the rate of precession. (ii) What happens to this rate as the spin dies? (iii) Mars has a mass of $6.42 \times 10^{23}$ kg and a radius of $3.39 \times 10^6$ m. Find the escape velocity. (8 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
\Omega &= \frac{mgr}{I\omega} &&\text{put the values in} \\
&= \frac{1 \times 10 \times 0.1}{0.02 \times 100} &&\text{divide} \\
&= \mathbf{0.5 \text{ rad/s}}
\end{aligned}$$

This earns (3 marks).

**(ii)** It **grows**, because $\omega$ is below the line (1 mark).

**(iii)**

$$\begin{aligned}
v &= \sqrt{\frac{2GM}{R}} &&\text{put the values in} \\
&= \sqrt{\frac{2 \times 6.67 \times 10^{-11} \times 6.42 \times 10^{23}}{3.39 \times 10^6}} &&\text{divide, and take the root} \\
&= \mathbf{5030 \text{ m/s}}
\end{aligned}$$

This earns (4 marks).

**Revise:** [[rigid-body-dynamics/15-spinning-tops-and-gyrostats|Spinning Tops and Gyrostats]] and [[rigid-body-dynamics/23-gravitation-and-orbits|Gravitation and Orbits]].

</details>

## About this mock exam

We hold no past paper for FSC 115, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Every number is checked, and every picture drawn, by `scripts/diagrams/physics_101_mocks.py`.
