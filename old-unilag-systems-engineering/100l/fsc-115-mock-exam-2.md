---
id: 9a1c42d6-288c-4c3d-916f-fb3a628300d4
kind: exam
minutes: 120
choose: 4
---

# FSC 115 Mock Exam 2

This mock covers all of FSC 115: space, time, units and dimensions; vectors and the calculus of vectors; motion in a line, along a curve and seen from a moving body; Newton's laws and the equations of motion; energy, momentum and collisions; systems of particles and the centre of mass; torque, angular momentum and moments of inertia; gyroscopes; and gravitation, orbits and escape velocity. Sit it closed book, on paper, in one go. You need a simple calculator. Take $g = 10$ m/s² and $G = 6.67 \times 10^{-11}$ N m²/kg², unless a question says otherwise.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) A pump and a bill
<!-- q: open id="8e243236" marks="7" -->

(i) A pump moves 36 m³ of water an hour. How many litres is that each second? (1 m³ is 1000 litres.) (ii) Electricity is sold in kilowatt-hours. Change 1 kWh into joules. (iii) Find the dimensions of power. (7 marks)

<details><summary>Solution</summary>

**(i)** $\dfrac{36 \times 1000}{3600} = \mathbf{10}$ **litres a second** (2 marks).

**(ii)** $1000 \text{ W} \times 3600 \text{ s} = \mathbf{3.6 \times 10^6 \text{ J}}$ (2 marks).

**(iii)**

$$\begin{aligned}
[P] &= \frac{[E]}{[t]} &&\text{put the dimensions in} \\
&= \frac{\text{ML}^2\text{T}^{-2}}{\text{T}} &&\text{subtract the powers of T} \\
&= \mathbf{ML^2T^{-3}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[physics/01-units-and-dimensions|Units and Dimensions]].

</details>

### (b) A windmill
<!-- q: open id="7d3cc340" marks="8" -->

The power $P$ of a windmill depends on the density $\rho$ of the air, the speed $v$ of the wind and the length $r$ of its blades. Find a formula for $P$. The wind becomes twice as fast. What happens to the power? (8 marks)

<details><summary>Solution</summary>

Let $P = k\rho^av^br^c$ (1 mark).

$$\begin{aligned}
\text{ML}^2\text{T}^{-3} &= (\text{ML}^{-3})^a(\text{LT}^{-1})^b\text{L}^c &&\text{collect the powers of each letter} \\
&= \text{M}^a\ \text{L}^{-3a+b+c}\ \text{T}^{-b}
\end{aligned}$$

This earns (2 marks).

- M: $a = 1$ (1 mark).
- T: $b = 3$ (1 mark).
- L: $-3 + 3 + c = 2$, so $c = 2$ (1 mark).

So $\boldsymbol{P = k\rho v^3r^2}$ (1 mark). Twice the wind gives $2^3 = \mathbf{8}$ times the power (1 mark).

**Revise:** [[physics/02-dimensional-analysis|Dimensional Analysis]].

</details>

## Question 2

### (a) Kepler and a satellite
<!-- q: open id="bc10f6cf" marks="8" -->

(i) State Kepler's three laws. (ii) A satellite goes round once in 2 hours. Another goes round the same planet at 4 times the distance from its centre. Find its time. (iii) $g$ at the surface of a planet is 10 m/s². What is it at a height equal to the planet's radius? (8 marks)

<details><summary>Solution</summary>

**(i)** One mark each (3 marks): planets move on **ellipses** with the Sun at one focus; the line to the Sun sweeps **equal areas in equal times**; $\mathbf{T^2 \propto a^3}$.

**(ii)**

$$\begin{aligned}
\left(\frac{T_2}{T_1}\right)^2 &= \left(\frac{r_2}{r_1}\right)^3 &&\text{put the ratio 4 in} \\
&= 64 &&\text{take the root} \\
T_2 &= 8T_1 &&\text{put T₁ in} \\
&= \mathbf{16 \text{ hours}}
\end{aligned}$$

This earns (3 marks).

**(iii)** The distance from the centre is $2R$, so $g$ is a quarter: $\mathbf{2.5 \text{ m/s}^2}$ (2 marks).

**Revise:** [[rigid-body-dynamics/23-gravitation-and-orbits|Gravitation and Orbits]].

</details>

### (b) The walk of a top
<!-- q: open id="cb1a9702" marks="7" -->

(i) What are spin, precession and nutation? (ii) A top has $I = 1.2 \times 10^{-4}$ kg m² and $mgr = 0.06$ N m. It goes round at 4 rad/s. Find its spin. (7 marks)

<details><summary>Solution</summary>

**(i)** **Spin** is the fast turning about its own axle (1 mark). **Precession** is the slow turning of the axle round the vertical (1 mark). **Nutation** is the small nodding of the axle (1 mark).

![A leaning top with its spin, its precession and its nutation.](../../rigid-body-dynamics/images/top-motions.svg)

**(ii)**

$$\begin{aligned}
\Omega &= \frac{mgr}{I\omega} &&\text{make ω the subject} \\
\omega &= \frac{mgr}{I\Omega} &&\text{put the values in} \\
&= \frac{0.06}{1.2 \times 10^{-4} \times 4} &&\text{divide} \\
&= \mathbf{125 \text{ rad/s}}
\end{aligned}$$

This earns (4 marks).

**Revise:** [[rigid-body-dynamics/15-spinning-tops-and-gyrostats|Spinning Tops and Gyrostats]].

</details>

## Question 3

### (a) Across the river
<!-- q: open id="db149e19" marks="7" -->

A boat that can do 4 m/s points straight across a river 80 m wide. The water flows at 3 m/s. Find (i) the time to cross, (ii) how far down the river it lands, (iii) its speed as seen from the bank, and the angle with the bank. (7 marks)

<details><summary>Solution</summary>

**(i)** $\dfrac{80}{4} = \mathbf{20 \text{ s}}$ (2 marks). The flow doesn't help or hinder the crossing.

**(ii)** $3 \times 20 = \mathbf{60 \text{ m}}$ (1 mark).

**(iii)** Add the two velocities as vectors (1 mark):

$$\begin{aligned}
v &= \sqrt{4^2 + 3^2} &&\text{add, and take the root} \\
&= \mathbf{5 \text{ m/s}}
\end{aligned}$$

This earns (1 mark). $\tan\theta = \frac43$, so $\theta = \mathbf{53.1°}$ with the bank (2 marks).

![A boat that points straight across a river and drifts 60 m.](../../rigid-body-dynamics/images/phy-f2-river.svg)

**Revise:** [[rigid-body-dynamics/01-kinematics-of-a-particle/02-kinematics-of-a-particle-2|Kinematics of a Particle 2]] and [[mathematics/04-linear-algebra/02-vectors/01-vectors-1|Vectors 1]].

</details>

### (b) Round and round
<!-- q: open id="6e776c5d" marks="8" -->

A toy moves so that $\mathbf r = (2\cos 3t,\ 2\sin 3t)$ metres. (i) Find $\mathbf v$, and show that the speed is always 6 m/s. (ii) Show that $\mathbf v$ is at right angles to $\mathbf r$. (iii) Show that $\mathbf a = -9\mathbf r$, and say what the minus sign means. (8 marks)

<details><summary>Solution</summary>

**(i)** $\mathbf v = (-6\sin 3t,\ 6\cos 3t)$ (2 marks).

$$\begin{aligned}
|\mathbf v| &= \sqrt{36\sin^2 3t + 36\cos^2 3t} &&\text{use sin² + cos² = 1} \\
&= \mathbf{6 \text{ m/s}}
\end{aligned}$$

This earns (1 mark).

**(ii)** $\mathbf v \cdot \mathbf r = -12\sin 3t\cos 3t + 12\sin 3t\cos 3t = \mathbf 0$, so they are at right angles (2 marks).

**(iii)** $\mathbf a = (-18\cos 3t,\ -18\sin 3t) = \mathbf{-9r}$ (2 marks). It points **towards the centre** (1 mark).

**Revise:** [[mathematics/06-calculus/07-vector-calculus/01-vector-functions|Vector Functions]].

</details>

## Question 4

### (a) Over the pulley
<!-- q: open id="3fe1e174" marks="7" -->

Masses of 3 kg and 2 kg hang from the two ends of a light string over a smooth pulley. Find (i) the acceleration, (ii) the tension, (iii) the speed of each after 1.5 s from rest. (7 marks)

<details><summary>Solution</summary>

**(i)** For the 3 kg: $30 - T = 3a$. For the 2 kg: $T - 20 = 2a$ (2 marks). Add them:

$$\begin{aligned}
10 &= 5a &&\text{divide} \\
a &= \mathbf{2 \text{ m/s}^2}
\end{aligned}$$

This earns (2 marks).

**(ii)** $T = 20 + 2 \times 2 = \mathbf{24 \text{ N}}$ (1 mark).

**(iii)** $v = at = 2 \times 1.5 = \mathbf{3 \text{ m/s}}$ (2 marks).

![Masses of 3 kg and 2 kg over a pulley.](../../rigid-body-dynamics/images/phy-f2-pulley.svg)

**Revise:** [[rigid-body-dynamics/02-kinetics-of-a-particle/01-kinetics-of-a-particle-1|Kinetics of a Particle 1]] and [[rigid-body-dynamics/01-kinematics-of-a-particle/01-kinematics-of-a-particle-1|Kinematics of a Particle 1]].

</details>

### (b) A ball on a string
<!-- q: open id="e70b0105" marks="8" -->

(i) State Newton's third law, and name the partner of the pull of a string on a ball. (ii) A 0.5 kg ball goes round a vertical circle on a string 0.8 m long. Find the least speed at the top. (iii) At the bottom it moves at 6 m/s. Find the tension. (8 marks)

<details><summary>Solution</summary>

**(i)** When one body pushes or pulls a second, the second pushes or pulls back on the first with an **equal and opposite force** (1 mark). The partner is the pull of the **ball on the string** (1 mark).

**(ii)** At the least speed the string is slack at the top, so the weight alone points to the centre (1 mark).

$$\begin{aligned}
\frac{mv^2}{r} &= mg &&\text{cancel m, and make v the subject} \\
v &= \sqrt{gr} &&\text{put the values in} \\
&= \sqrt{10 \times 0.8} &&\text{take the root} \\
&= \mathbf{2.83 \text{ m/s}}
\end{aligned}$$

This earns (2 marks).

**(iii)**

$$\begin{aligned}
T - mg &= \frac{mv^2}{r} &&\text{make T the subject} \\
T &= mg + \frac{mv^2}{r} &&\text{put the values in} \\
&= 5 + \frac{0.5 \times 36}{0.8} &&\text{work it out} \\
&= \mathbf{27.5 \text{ N}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[statics/01-forces-and-newtons-laws|Forces and Newton's Laws]] and [[rigid-body-dynamics/02-kinetics-of-a-particle/02-kinetics-of-a-particle-2|Kinetics of a Particle 2]].

</details>

## Question 5

### (a) A spring gun
<!-- q: open id="a8b143e3" marks="8" -->

A spring of stiffness 800 N/m is pressed in by 0.1 m. It shoots a 0.5 kg ball straight up. Leave out the small rise while the spring opens. Find (i) the energy in the spring, (ii) the speed of the ball as it leaves, (iii) the height it reaches. (iv) In real life it rises only 0.7 m. How much energy was lost? (8 marks)

<details><summary>Solution</summary>

**(i)** $\frac12kx^2 = \frac12 \times 800 \times 0.01 = \mathbf{4 \text{ J}}$ (2 marks).

**(ii)**

$$\begin{aligned}
\frac12mv^2 &= 4 &&\text{make v the subject} \\
v &= \sqrt{\frac{2 \times 4}{0.5}} &&\text{divide, and take the root} \\
&= \mathbf{4 \text{ m/s}}
\end{aligned}$$

This earns (2 marks).

**(iii)** $mgh = 4$, so $h = \dfrac{4}{0.5 \times 10} = \mathbf{0.8 \text{ m}}$ (2 marks).

**(iv)** $4 - 0.5 \times 10 \times 0.7 = \mathbf{0.5 \text{ J}}$ (2 marks).

**Revise:** [[rigid-body-dynamics/03-energy-and-momentum-methods/01-energy-and-momentum-methods-1|Energy and Momentum Methods 1]].

</details>

### (b) Hit it back
<!-- q: open id="af1a5237" marks="7" -->

(i) A 0.4 kg ball comes at 15 m/s and is hit straight back at 10 m/s. The bat touches it for 0.02 s. Find the impulse and the average force. (ii) Two skaters, of 50 kg and 70 kg, stand still and push each other. The 50 kg skater leaves at 2.8 m/s. Find the speed of the other, and of their centre of mass. (7 marks)

<details><summary>Solution</summary>

**(i)** Take the way back as plus:

$$\begin{aligned}
J &= mv - mu &&\text{put the values in} \\
&= 0.4(10) - 0.4(-15) &&\text{work it out} \\
&= \mathbf{10 \text{ N s}}
\end{aligned}$$

This earns (2 marks). $F = \dfrac Jt = \dfrac{10}{0.02} = \mathbf{500 \text{ N}}$ (1 mark).

**(ii)**

$$\begin{aligned}
50 \times 2.8 &= 70v &&\text{divide by 70} \\
v &= \mathbf{2 \text{ m/s}}
\end{aligned}$$

This earns (2 marks), the opposite way. The centre of mass was at rest and no outside force acts along the ice (1 mark), so its speed is still **0** (1 mark).

**Revise:** [[rigid-body-dynamics/03-energy-and-momentum-methods/02-energy-and-momentum-methods-2|Energy and Momentum Methods 2]] and [[rigid-body-dynamics/11-systems-of-particles-and-rigid-bodies|Systems of Particles and Rigid Bodies]].

</details>

## Question 6

### (a) A rod with a ball
<!-- q: open id="ff8a2d8e" marks="8" -->

A 3 kg rod is 1.2 m long, with a small 2 kg ball at one end. It turns about its other end. Find (i) the moment of inertia of the rod about that end, using the parallel axis theorem, (ii) the moment of inertia of the whole, (iii) its radius of gyration. (8 marks)

<details><summary>Solution</summary>

**(i)** About its middle the rod has $\frac{1}{12}ml^2 = \frac{1}{12} \times 3 \times 1.44 = 0.36$ (1 mark).

$$\begin{aligned}
I &= I_G + md^2 &&\text{put d = 0.6 in} \\
&= 0.36 + 3 \times 0.36 &&\text{multiply, and add} \\
&= \mathbf{1.44 \text{ kg m}^2}
\end{aligned}$$

This earns (2 marks).

**(ii)** The ball gives $2 \times 1.2^2 = 2.88$ (1 mark). Together: $1.44 + 2.88 = \mathbf{4.32 \text{ kg m}^2}$ (1 mark).

**(iii)**

$$\begin{aligned}
k &= \sqrt{\frac Im} &&\text{the whole mass is 5 kg} \\
&= \sqrt{\frac{4.32}{5}} &&\text{divide, and take the root} \\
&= \mathbf{0.93 \text{ m}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[rigid-body-dynamics/08-moments-and-products-of-inertia|Moments and Products of Inertia]].

</details>

### (b) Jump onto the roundabout
<!-- q: open id="95f55e86" marks="7" -->

A roundabout with $I = 300$ kg m² turns freely at 1.2 rad/s. A 60 kg person drops straight onto it, 1 m from the axle. Find (i) the angular momentum before, (ii) the new angular velocity, (iii) the energy lost. (iv) Why is the angular momentum conserved? (7 marks)

<details><summary>Solution</summary>

**(i)** $L = I\omega = 300 \times 1.2 = \mathbf{360 \text{ kg m}^2\text{/s}}$ (1 mark).

**(ii)** The person adds $60 \times 1^2 = 60$ kg m² (1 mark).

$$\begin{aligned}
\omega &= \frac LI &&\text{put the values in} \\
&= \frac{360}{360} &&\text{divide} \\
&= \mathbf{1 \text{ rad/s}}
\end{aligned}$$

This earns (2 marks).

**(iii)** $\frac12 \times 300 \times 1.44 - \frac12 \times 360 \times 1 = 216 - 180 = \mathbf{36 \text{ J}}$ (2 marks).

**(iv)** No **outside torque** acts about the axle (1 mark).

**Revise:** [[rigid-body-dynamics/10-angular-velocity-and-angular-momentum|Angular Velocity and Angular Momentum]].

</details>

## About this mock exam

We hold no past paper for FSC 115, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Every number is checked, and every picture drawn, by `scripts/diagrams/physics_101_mocks.py`.
