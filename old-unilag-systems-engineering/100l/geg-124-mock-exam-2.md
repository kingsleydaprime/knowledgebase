---
id: 63cb4a7d-76ad-4849-9a70-1f6336b2d485
kind: exam
minutes: 120
choose: 4
---

# GEG 124 Mock Exam 2

This mock covers all of GEG 124: the kinematics and kinetics of a particle, equations of motion, energy and momentum methods, impulsive motion, systems of particles and rigid bodies, rotation about a fixed axis, and plane motion. Sit it closed book, on paper, in one go. You need a simple calculator. Take $g = 10$ m/s².

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Walking in the rain
<!-- q: open id="ea1c774a" marks="6" -->

Rain falls straight down at 8 m/s. A student walks at 6 m/s along a level road. With what speed, and at what angle to the vertical, does the rain seem to hit the student? Which way should the umbrella lean? (6 marks)

<details><summary>Solution</summary>

Take forwards as $x$ and up as $y$. The rain has $(0, -8)$ and the student has $(6, 0)$ (1 mark).

$$\begin{aligned}
\mathbf v_{R/S} &= \mathbf v_R - \mathbf v_S &&\text{put the values in} \\
&= (0, -8) - (6, 0) &&\text{subtract} \\
&= (-6, -8)
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\text{Speed} &= \sqrt{6^2 + 8^2} &&\text{add, and take the root} \\
&= \mathbf{10 \text{ m/s}}
\end{aligned}$$

This earns (1 mark). The angle to the vertical is $\tan^{-1}\dfrac68 = \mathbf{36.9°}$ (2 marks).

The rain seems to come from the front, so the umbrella should lean **forwards** (1 mark).

![The rain 8 down and the turned-round walking velocity 6 backwards add up to 10, at 36.9 degrees to the vertical.](../../rigid-body-dynamics/images/geg124-m2-rain.svg)

**Revise:** [[rigid-body-dynamics/01-kinematics-of-a-particle/02-kinematics-of-a-particle-2|Kinematics of a Particle 2]].

</details>

### (b) How sharp is the bend?
<!-- q: open id="edb4f3d2" marks="9" -->

A particle has the position $\mathbf r = 3t\,\mathbf i + t^2\,\mathbf j$ metres after $t$ seconds. At $t = 2$, find (i) its speed, (ii) its acceleration, (iii) the tangential and normal parts of the acceleration, (iv) the radius of curvature of the path. (9 marks)

<details><summary>Solution</summary>

**(i)** $\mathbf v = 3\mathbf i + 2t\,\mathbf j$ (1 mark). At $t = 2$, $\mathbf v = (3, 4)$, so the speed is $\sqrt{9 + 16} = \mathbf{5 \text{ m/s}}$ (1 mark).

**(ii)** $\mathbf a = 2\mathbf j$, so it is $\mathbf{2 \text{ m/s}^2}$ in the $y$ direction (1 mark).

**(iii)**

$$\begin{aligned}
a_t &= \frac{\mathbf v \cdot \mathbf a}{v} &&\text{put the values in} \\
&= \frac{3(0) + 4(2)}{5} &&\text{work it out} \\
&= \mathbf{1.6 \text{ m/s}^2}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
a_n &= \sqrt{a^2 - a_t^2} &&\text{put the values in} \\
&= \sqrt{4 - 2.56} &&\text{subtract, and take the root} \\
&= \mathbf{1.2 \text{ m/s}^2}
\end{aligned}$$

This earns (2 marks).

**(iv)**

$$\begin{aligned}
a_n &= \frac{v^2}{\rho} &&\text{multiply both sides by } \rho \text{, and divide by } a_n \\
\rho &= \frac{v^2}{a_n} &&\text{put the values in} \\
&= \frac{25}{1.2} &&\text{divide} \\
&= \mathbf{20.8 \text{ m}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[rigid-body-dynamics/01-kinematics-of-a-particle/02-kinematics-of-a-particle-2|Kinematics of a Particle 2]].

</details>

## Question 2

### (a) In the lift
<!-- q: open id="b56fc70f" marks="7" -->

A 50 kg woman stands in a lift of mass 450 kg. Find (i) the push of the floor on her when the lift speeds up upwards at 2 m/s², (ii) the push when it is still going up but slowing down at 2 m/s², (iii) the tension in the cable in case (i). (7 marks)

<details><summary>Solution</summary>

**(i)** Up is positive.

$$\begin{aligned}
N - mg &= ma &&\text{put the values in} \\
N - 500 &= 50(2) &&\text{multiply, then add 500 to both sides} \\
N &= \mathbf{600 \text{ N}}
\end{aligned}$$

This earns (3 marks).

**(ii)** Slowing down while going up means that the acceleration is downwards, $a = -2$ (1 mark). So $N = 500 + 50(-2) = \mathbf{400 \text{ N}}$ (1 mark).

**(iii)** Take the lift and the woman as one body of 500 kg.

$$\begin{aligned}
T - Mg &= Ma &&\text{put the values in} \\
T - 5000 &= 500(2) &&\text{multiply, then add 5000 to both sides} \\
T &= \mathbf{6000 \text{ N}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[rigid-body-dynamics/02-kinetics-of-a-particle/01-kinetics-of-a-particle-1|Kinetics of a Particle 1]].

</details>

### (b) Falling through air
<!-- q: open id="a882d9de" marks="8" -->

A parcel falls from rest. The resistance of the air is $mkv$, with $k = 0.25$. (i) Write its equation of motion. (ii) Find its terminal velocity. (iii) Find its speed after 4 s. (8 marks)

<details><summary>Solution</summary>

**(i)** Down is positive: $mg - mkv = m\dfrac{dv}{dt}$, so $\mathbf{\dfrac{dv}{dt} = 10 - 0.25v}$ (2 marks).

**(ii)** At terminal velocity, $\dfrac{dv}{dt} = 0$, so $v = \dfrac{10}{0.25} = \mathbf{40 \text{ m/s}}$ (2 marks).

**(iii)**

$$\begin{aligned}
\frac{dv}{dt} &= 0.25(40 - v) &&\text{separate the variables} \\
\int\frac{dv}{40 - v} &= \int 0.25\,dt &&\text{integrate both sides} \\
-\ln(40 - v) &= 0.25t + C &&v = 0 \text{ at } t = 0 \text{, so } C = -\ln 40 \\
\ln\frac{40}{40 - v} &= 0.25t &&\text{raise } e \text{ to both sides, and rearrange} \\
v &= 40\left(1 - e^{-0.25t}\right) &&\text{put } t = 4 \text{ in} \\
&= 40(1 - e^{-1}) &&\text{work it out} \\
&= \mathbf{25.3 \text{ m/s}}
\end{aligned}$$

Separating and integrating earns (2 marks), and the answer earns (2 marks).

**Revise:** [[rigid-body-dynamics/02-kinetics-of-a-particle/02-kinetics-of-a-particle-2|Kinetics of a Particle 2]].

</details>

## Question 3

### (a) A spring gun
<!-- q: open id="120589b1" marks="8" -->

A toy gun points straight up. Its spring has a stiffness of 500 N/m and is squeezed by 0.2 m, with a 0.1 kg ball on it. Find (i) the energy stored, (ii) the speed of the ball when the spring is back at its natural length, (iii) how high the ball rises above its starting point. (8 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
E &= \tfrac12kx^2 &&\text{put the values in} \\
&= \tfrac12(500)(0.04) &&\text{multiply} \\
&= \mathbf{10 \text{ J}}
\end{aligned}$$

This earns (2 marks).

**(ii)** The ball has risen 0.2 m, so some of the energy is already potential (1 mark).

$$\begin{aligned}
E &= \tfrac12mv^2 + mgh &&\text{put the values in} \\
10 &= \tfrac12(0.1)v^2 + 0.1(10)(0.2) &&\text{multiply} \\
10 &= 0.05v^2 + 0.2 &&\text{take 0.2 from both sides} \\
9.8 &= 0.05v^2 &&\text{divide both sides by 0.05} \\
196 &= v^2 &&\text{take the positive square root} \\
v &= \mathbf{14 \text{ m/s}}
\end{aligned}$$

This earns (3 marks).

**(iii)** At the top all of it is potential.

$$\begin{aligned}
mgh &= E &&\text{put the values in} \\
0.1(10)h &= 10 &&\text{multiply} \\
h &= \mathbf{10 \text{ m}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[rigid-body-dynamics/03-energy-and-momentum-methods/01-energy-and-momentum-methods-1|Energy and Momentum Methods 1]].

</details>

### (b) The borehole
<!-- q: open id="4dd3797b" marks="7" -->

A pump raises 1200 kg of water from a depth of 15 m every 5 minutes. (i) Find its useful power. (ii) It is 75% efficient. What power does it take in? (iii) What happens to the rest? (7 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
P_{\text{out}} &= \frac{mgh}{t} &&\text{put the values in, with 5 minutes as 300 s} \\
&= \frac{1200 \times 10 \times 15}{300} &&\text{work it out} \\
&= \mathbf{600 \text{ W}}
\end{aligned}$$

This earns (3 marks).

**(ii)**

$$\begin{aligned}
\text{efficiency} &= \frac{P_{\text{out}}}{P_{\text{in}}} &&\text{put the values in} \\
0.75 &= \frac{600}{P_{\text{in}}} &&\text{multiply both sides by } P_{\text{in}} \text{, then divide by 0.75} \\
P_{\text{in}} &= \mathbf{800 \text{ W}}
\end{aligned}$$

This earns (3 marks).

**(iii)** 200 W is lost, mostly as **heat** in the motor and the pump, and by friction in the pipe (1 mark).

**Revise:** [[rigid-body-dynamics/03-energy-and-momentum-methods/01-energy-and-momentum-methods-1|Energy and Momentum Methods 1]].

</details>

## Question 4

### (a) A bullet and a rough floor
<!-- q: open id="0a9147c6" marks="8" -->

A 0.05 kg bullet moving at 320 m/s sticks in a 3.95 kg block at rest on a rough floor with $\mu = 0.4$. Find (i) the speed just after, (ii) the energy lost in the hit, (iii) how far they slide. (8 marks)

<details><summary>Solution</summary>

**(i)** Momentum is kept in the hit.

$$\begin{aligned}
m_1u_1 + m_2u_2 &= (m_1 + m_2)v &&\text{put the values in} \\
0.05(320) + 0 &= 4v &&\text{multiply, then divide both sides by 4} \\
v &= \mathbf{4 \text{ m/s}}
\end{aligned}$$

This earns (3 marks).

**(ii)** Before: $\frac12(0.05)(320)^2 = 2560$ J. After: $\frac12(4)(16) = 32$ J. Lost: $\mathbf{2528 \text{ J}}$ (2 marks).

**(iii)** The friction is $\mu mg = 0.4 \times 40 = 16$ N (1 mark).

$$\begin{aligned}
F_rs &= \tfrac12mv^2 &&\text{put the values in} \\
16s &= 32 &&\text{divide both sides by 16} \\
s &= \mathbf{2 \text{ m}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[rigid-body-dynamics/03-energy-and-momentum-methods/02-energy-and-momentum-methods-2|Energy and Momentum Methods 2]], [[rigid-body-dynamics/03-energy-and-momentum-methods/01-energy-and-momentum-methods-1|Energy and Momentum Methods 1]].

</details>

### (b) A slanted hit
<!-- q: open id="735f31c7" marks="7" -->

Two smooth spheres have the same mass. Sphere $A$ has a velocity of $(6, 4)$ m/s when it hits sphere $B$, which is at rest. The line of centres is the $x$ direction, and $e = \frac23$. Find the velocity of each sphere after, and the angle that $A$'s path makes with the line of centres. (7 marks)

<details><summary>Solution</summary>

Across the line of centres nothing changes: $A$ keeps 4 and $B$ keeps 0 (1 mark).

Along it:

- Momentum, with $m$ cancelled: $6 = v_1 + v_2$ (1 mark).
- Restitution: $v_2 - v_1 = \frac23 \times 6 = 4$ (1 mark).

$$\begin{aligned}
(v_1 + v_2) + (v_2 - v_1) &= 6 + 4 &&\text{collect like terms} \\
2v_2 &= 10 &&\text{divide both sides by 2} \\
v_2 &= 5
\end{aligned}$$

So $v_1 = 6 - 5 = 1$ (1 mark). After the hit, $A$ has $\mathbf{(1, 4) \text{ m/s}}$ and $B$ has $\mathbf{(5, 0) \text{ m/s}}$ (2 marks).

The angle for $A$ is $\tan^{-1}\dfrac41 = \mathbf{76.0°}$ (1 mark).

![A comes in at (6, 4). After the hit, A leaves at (1, 4) and B leaves along the line of centres at (5, 0).](../../rigid-body-dynamics/images/geg124-m2-oblique.svg)

**Revise:** [[rigid-body-dynamics/04-impulsive-motion|Impulsive Motion]].

</details>

## Question 5

### (a) Two parts of the energy
<!-- q: open id="928fb20b" marks="7" -->

A 3 kg particle moves east at 5 m/s, and a 2 kg particle moves west at 5 m/s, towards each other. (i) Find the velocity of the centre of mass. (ii) Split the total kinetic energy into the part that moves with $G$ and the part relative to $G$. (iii) They collide. What is the most energy that can be lost, and when does that happen? (7 marks)

<details><summary>Solution</summary>

**(i)** East is positive.

$$\begin{aligned}
v_G &= \frac{\sum mv}{\sum m} &&\text{put the values in} \\
&= \frac{3(5) + 2(-5)}{5} &&\text{work it out} \\
&= \mathbf{1 \text{ m/s}} \text{, east}
\end{aligned}$$

This earns (2 marks).

**(ii)** The total is $\frac12(3)(25) + \frac12(2)(25) = 62.5$ J (1 mark). With $G$: $\frac12(5)(1) = \mathbf{2.5 \text{ J}}$ (1 mark). Relative to $G$: $62.5 - 2.5 = \mathbf{60 \text{ J}}$ (1 mark).

**(iii)** $v_G$ can't change, so at most $\mathbf{60 \text{ J}}$ is lost, when they **stick together** (2 marks).

**Revise:** [[rigid-body-dynamics/11-systems-of-particles-and-rigid-bodies|Systems of Particles and Rigid Bodies]].

</details>

### (b) Turning a light rod
<!-- q: open id="2834fdb3" marks="8" -->

(i) What is a rigid body? (ii) A light rod carries a 2 kg mass 1 m from the axis on one side and a 4 kg mass 0.5 m from it on the other side. A moment of 9 N m turns it from rest, with the axis upright. Find the angular acceleration, and the angular velocity and the angular momentum after 2 s. (8 marks)

<details><summary>Solution</summary>

**(i)** A system of particles in which the **distance between any two particles never changes** (2 marks).

**(ii)**

$$\begin{aligned}
I &= \sum mr^2 &&\text{put the values in} \\
&= 2(1)^2 + 4(0.5)^2 &&\text{multiply, and add} \\
&= 3 \text{ kg m}^2
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
M &= I\alpha &&\text{put the values in} \\
9 &= 3\alpha &&\text{divide both sides by 3} \\
\alpha &= \mathbf{3 \text{ rad/s}^2}
\end{aligned}$$

This earns (2 marks). After 2 s, $\omega = \alpha t = 3 \times 2 = \mathbf{6 \text{ rad/s}}$ (1 mark), and $L = I\omega = 3 \times 6 = \mathbf{18 \text{ kg m}^2/\text{s}}$ (1 mark).

**Revise:** [[rigid-body-dynamics/11-systems-of-particles-and-rigid-bodies|Systems of Particles and Rigid Bodies]], [[rigid-body-dynamics/12-rotation-about-a-fixed-axis-and-plane-motion/01-rotation-about-a-fixed-axis|Rotation About a Fixed Axis]].

</details>

## Question 6

### (a) A rod falls about its hinge
<!-- q: open id="e425e4c8" marks="8" -->

A uniform 2 kg rod, 0.3 m long, is hinged at one end. It is held level and let go. When it hangs straight down, find (i) its angular velocity, (ii) the speed of its free end, (iii) the force of the hinge on it. For a rod about its end, $I = \frac13ml^2$. (8 marks)

<details><summary>Solution</summary>

**(i)** $G$ drops $\dfrac l2 = 0.15$ m, and $I = \frac13(2)(0.09) = 0.06$ kg m² (1 mark).

$$\begin{aligned}
mg\frac l2 &= \tfrac12I\omega^2 &&\text{put the values in} \\
2(10)(0.15) &= \tfrac12(0.06)\omega^2 &&\text{multiply} \\
3 &= 0.03\omega^2 &&\text{divide both sides by 0.03} \\
100 &= \omega^2 &&\text{take the positive square root} \\
\omega &= \mathbf{10 \text{ rad/s}}
\end{aligned}$$

This earns (3 marks).

**(ii)** $v = l\omega = 0.3 \times 10 = \mathbf{3 \text{ m/s}}$ (1 mark).

**(iii)** $G$ moves on a circle of radius 0.15 m, and the centre is up at the hinge.

$$\begin{aligned}
&= 2(100)(0.15) + 20 &&\text{multiply, and add} \\
&= \mathbf{50 \text{ N}} \text{, upwards}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[rigid-body-dynamics/12-rotation-about-a-fixed-axis-and-plane-motion/01-rotation-about-a-fixed-axis|Rotation About a Fixed Axis]].

</details>

### (b) The ladder slips
<!-- q: open id="4cc3a692" marks="7" -->

A ladder 6.5 m long leans on a wall. Its foot is 2.5 m from the wall and slides away at 1.2 m/s. Draw the ladder and mark its instantaneous centre. Find its angular velocity and the speed of its top. (7 marks)

<details><summary>Solution</summary>

![The ladder against the wall. The instantaneous centre is above the foot and level with the top: 6 m from the foot and 2.5 m from the top.](../../rigid-body-dynamics/images/geg124-m2-ladder.svg)

**What to check in your drawing** (2 marks): the line up from the foot, at right angles to the floor, and the line across from the top, at right angles to the wall, meet at $C$.

The top is $\sqrt{6.5^2 - 2.5^2} = 6$ m up (1 mark). So $C$ is 6 m from the foot and 2.5 m from the top.

$$\begin{aligned}
v_{\text{foot}} &= \omega \times 6 &&\text{put 1.2 in} \\
1.2 &= 6\omega &&\text{divide both sides by 6} \\
\omega &= \mathbf{0.2 \text{ rad/s}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
v_{\text{top}} &= \omega \times 2.5 &&\text{put } \omega = 0.2 \text{ in} \\
&= \mathbf{0.5 \text{ m/s}} \text{, downwards}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[rigid-body-dynamics/12-rotation-about-a-fixed-axis-and-plane-motion/02-plane-motion-of-a-rigid-body|Plane Motion of a Rigid Body]].

</details>

## About this mock exam

We hold no past paper for GEG 124, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Every number is checked, and every picture drawn, by `scripts/diagrams/geg124_mocks.py`.
