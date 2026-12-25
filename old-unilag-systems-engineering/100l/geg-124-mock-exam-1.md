---
id: a822562a-e14c-4393-8b79-69a7ba8a360e
kind: exam
minutes: 120
choose: 4
---

# GEG 124 Mock Exam 1

This mock covers all of GEG 124: the kinematics and kinetics of a particle, equations of motion, energy and momentum methods, impulsive motion, systems of particles and rigid bodies, rotation about a fixed axis, and plane motion. Sit it closed book, on paper, in one go. You need a simple calculator. Take $g = 10$ m/s².

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) There and back again
<!-- q: open id="9181e230" marks="7" -->

A particle moves on a straight line. After $t$ seconds it is at $s = t^3 - 6t^2 + 9t$ metres. Find (i) when it is at rest, (ii) the distance that it travels in the first 4 seconds. (7 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
v &= \frac{ds}{dt} &&\text{differentiate } s \\
&= 3t^2 - 12t + 9 &&\text{take out 3} \\
&= 3(t^2 - 4t + 3) &&\text{factorise} \\
&= 3(t - 1)(t - 3)
\end{aligned}$$

This earns (2 marks). So it is at rest at $\mathbf{t = 1 \text{ s}}$ and $\mathbf{t = 3 \text{ s}}$ (1 mark).

**(ii)** It turns round at those times. The positions (2 marks):

| $t$ | 0 | 1 | 3 | 4 |
| :--- | :-: | :-: | :-: | :-: |
| $s$ | 0 | 4 | 0 | 4 |

It moves 4 forward, 4 back and 4 forward, so the distance is $4 + 4 + 4 = \mathbf{12 \text{ m}}$ (2 marks).

**Revise:** [[rigid-body-dynamics/01-kinematics-of-a-particle/01-kinematics-of-a-particle-1|Kinematics of a Particle 1]].

</details>

### (b) A flat kick
<!-- q: open id="bd500e38" marks="8" -->

A ball is kicked from level ground at 26 m/s, at an angle $\theta$ with $\sin\theta = \frac{5}{13}$ and $\cos\theta = \frac{12}{13}$. Find (i) the time in the air, (ii) the range, (iii) the greatest height, (iv) the speed 1.5 s after the kick. (8 marks)

<details><summary>Solution</summary>

$u_x = 26 \times \frac{12}{13} = 24$ m/s and $u_y = 26 \times \frac{5}{13} = 10$ m/s (1 mark).

**(i)** It lands when $y = 0$:

$$\begin{aligned}
y &= u_yt - \tfrac12gt^2 &&\text{put the values in} \\
0 &= 10t - 5t^2 &&\text{take out } 5t \\
0 &= 5t(2 - t)
\end{aligned}$$

So $\mathbf{t = 2 \text{ s}}$ (2 marks).

**(ii)** $x = u_xt = 24 \times 2 = \mathbf{48 \text{ m}}$ (1 mark).

**(iii)** At the top, $v_y = 0$:

$$\begin{aligned}
v_y^2 &= u_y^2 - 2gy &&\text{put the values in} \\
0 &= 100 - 20y &&\text{add } 20y \text{, then divide by 20} \\
y &= \mathbf{5 \text{ m}}
\end{aligned}$$

This earns (2 marks).

**(iv)** $v_x = 24$, and $v_y = 10 - 10(1.5) = -5$.

$$\begin{aligned}
v &= \sqrt{v_x^2 + v_y^2} &&\text{put the values in} \\
&= \sqrt{576 + 25} &&\text{add, and take the root} \\
&= \mathbf{24.5 \text{ m/s}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[rigid-body-dynamics/01-kinematics-of-a-particle/02-kinematics-of-a-particle-2|Kinematics of a Particle 2]].

</details>

## Question 2

### (a) A block pulled across a table
<!-- q: open id="eaafcef4" marks="8" -->

A 6 kg block rests on a rough table with $\mu = 0.25$. A light string runs from it over a smooth pulley at the edge to a 4 kg block that hangs freely. The system is let go. Draw the forces on each block, and find the acceleration and the tension. (8 marks)

<details><summary>Solution</summary>

![The 6 kg block on the table has its weight 60 N, N, the tension and friction. The 4 kg block has its weight 40 N and the tension.](../../rigid-body-dynamics/images/geg124-m1-table.svg)

**What to check in your drawing** (2 marks): on the 6 kg block, weight 60 N down, $N$ up, $T$ towards the pulley and friction the other way; on the 4 kg block, 40 N down and $T$ up. The two tensions are equal.

The table is level, so $N = 60$ N and the friction is $0.25 \times 60 = 15$ N (1 mark).

- 6 kg block: $T - 15 = 6a$ (1 mark)
- 4 kg block: $40 - T = 4a$ (1 mark)

$$\begin{aligned}
(T - 15) + (40 - T) &= 6a + 4a &&\text{add the two equations} \\
25 &= 10a &&\text{divide both sides by 10} \\
a &= \mathbf{2.5 \text{ m/s}^2}
\end{aligned}$$

This earns (2 marks). Then $T = 15 + 6(2.5) = \mathbf{30 \text{ N}}$ (1 mark).

**Revise:** [[rigid-body-dynamics/02-kinetics-of-a-particle/01-kinetics-of-a-particle-1|Kinetics of a Particle 1]].

</details>

### (b) A bend with and without a tilt
<!-- q: open id="ae5781e9" marks="7" -->

A road bend has a radius of 90 m. (i) At what angle must it be tilted so that a car at 15 m/s needs no friction? (ii) If it is left flat, what coefficient of friction does the car need at the same speed? (7 marks)

<details><summary>Solution</summary>

**(i)** $N$ leans towards the centre. Up and down: $N\cos\theta = mg$ (1 mark). To the centre: $N\sin\theta = \dfrac{mv^2}{r}$ (1 mark).

$$\begin{aligned}
\tan\theta &= \frac{v^2}{rg} &&\text{divide the second by the first. Put the values in} \\
&= \frac{225}{900} &&\text{divide} \\
&= 0.25 &&\text{take } \tan^{-1} \\
\theta &= \mathbf{14.0°}
\end{aligned}$$

This earns (2 marks).

**(ii)** Now friction does the turning, and $N = mg$.

$$\begin{aligned}
\mu mg &= \frac{mv^2}{r} &&\text{divide both sides by } mg \\
\mu &= \frac{v^2}{rg} &&\text{put the values in} \\
&= \mathbf{0.25}
\end{aligned}$$

This earns (3 marks). It is the same number as $\tan\theta$.

**Revise:** [[rigid-body-dynamics/02-kinetics-of-a-particle/02-kinetics-of-a-particle-2|Kinetics of a Particle 2]].

</details>

## Question 3

### (a) What did the slope take?
<!-- q: open id="0033978c" marks="8" -->

A 2 kg block slides from rest down a rough slope 5 m long. It drops 3 m in height, and it is moving at 5 m/s at the bottom. Find (i) the energy lost, (ii) the average friction, (iii) the speed it would have without friction. (8 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
\text{Lost} &= mgh - \tfrac12mv^2 &&\text{put the values in} \\
&= 2(10)(3) - \tfrac12(2)(25) &&\text{multiply} \\
&= 60 - 25 &&\text{subtract} \\
&= \mathbf{35 \text{ J}}
\end{aligned}$$

This earns (3 marks).

**(ii)** This is the work done against friction, over 5 m:

$$\begin{aligned}
F_r \times s &= \text{Lost} &&\text{put the values in} \\
5F_r &= 35 &&\text{divide both sides by 5} \\
F_r &= \mathbf{7 \text{ N}}
\end{aligned}$$

This earns (2 marks).

**(iii)**

$$\begin{aligned}
mgh &= \tfrac12mv^2 &&\text{divide by } m \text{, and multiply by 2} \\
v^2 &= 2gh &&\text{put the values in} \\
&= 60 &&\text{take the positive square root} \\
v &= \mathbf{7.75 \text{ m/s}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[rigid-body-dynamics/03-energy-and-momentum-methods/01-energy-and-momentum-methods-1|Energy and Momentum Methods 1]].

</details>

### (b) How fast can it go?
<!-- q: open id="c36d4d17" marks="7" -->

A 900 kg car has an engine power of 30 kW. The resistance is 600 N at every speed. Find (i) its greatest speed on a level road, (ii) its acceleration when it is moving at 20 m/s. (7 marks)

<details><summary>Solution</summary>

**(i)** At the greatest speed, the driving force equals the resistance (1 mark).

$$\begin{aligned}
P &= Fv &&\text{put the values in} \\
30\,000 &= 600v &&\text{divide both sides by 600} \\
v &= \mathbf{50 \text{ m/s}}
\end{aligned}$$

This earns (2 marks).

**(ii)** The driving force is $\dfrac Pv = \dfrac{30\,000}{20} = 1500$ N (2 marks).

$$\begin{aligned}
F - \text{resistance} &= ma &&\text{put the values in} \\
1500 - 600 &= 900a &&\text{subtract, then divide both sides by 900} \\
a &= \mathbf{1 \text{ m/s}^2}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[rigid-body-dynamics/03-energy-and-momentum-methods/01-energy-and-momentum-methods-1|Energy and Momentum Methods 1]].

</details>

## Question 4

### (a) Two spheres, head-on
<!-- q: open id="79dc3f45" marks="8" -->

A 3 kg sphere moving at 5 m/s meets a 2 kg sphere coming the other way at 5 m/s. The coefficient of restitution is 0.5. Find the velocity of each sphere after the hit, and the energy lost. (8 marks)

<details><summary>Solution</summary>

Take the way that the 3 kg sphere goes as positive, so $u_1 = 5$ and $u_2 = -5$.

- Momentum: $3(5) + 2(-5) = 3v_1 + 2v_2$, so $3v_1 + 2v_2 = 5$ (1 mark).
- Restitution: $v_2 - v_1 = 0.5(5 - (-5))$, so $v_2 = v_1 + 5$ (2 marks).

$$\begin{aligned}
3v_1 + 2v_2 &= 5 &&\text{put } v_2 = v_1 + 5 \text{ in} \\
3v_1 + 2v_1 + 10 &= 5 &&\text{take 10 from both sides, and add} \\
5v_1 &= -5 &&\text{divide both sides by 5} \\
v_1 &= \mathbf{-1 \text{ m/s}}
\end{aligned}$$

This earns (2 marks). The 3 kg sphere bounces back. Then $v_2 = -1 + 5 = \mathbf{4 \text{ m/s}}$, the other way from before (1 mark).

$$\begin{aligned}
\text{Lost} &= \text{energy before} - \text{energy after} &&\tfrac12mv^2 \text{ for each sphere} \\
&= \left[\tfrac12(3)(25) + \tfrac12(2)(25)\right] - \left[\tfrac12(3)(1) + \tfrac12(2)(16)\right] &&\text{work out each bracket} \\
&= 62.5 - 17.5 &&\text{subtract} \\
&= \mathbf{45 \text{ J}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[rigid-body-dynamics/04-impulsive-motion|Impulsive Motion]].

</details>

### (b) A bounce and its force
<!-- q: open id="226a4620" marks="7" -->

A 0.5 kg ball is dropped from 3.2 m onto a hard floor and rises to 1.8 m. Find (i) the coefficient of restitution, (ii) the impulse of the floor on the ball, (iii) the average force, if the ball touches the floor for 0.02 s. Ignore the weight during the hit. (7 marks)

<details><summary>Solution</summary>

**(i)** Speed at the floor: $\sqrt{2gh} = \sqrt{64} = 8$ m/s down (1 mark). Speed after: $\sqrt{2 \times 10 \times 1.8} = 6$ m/s up (1 mark).

$$\begin{aligned}
e &= \frac{\text{speed of separation}}{\text{speed of approach}} &&\text{put the values in} \\
&= \frac68 &&\text{divide} \\
&= \mathbf{0.75}
\end{aligned}$$

This earns (1 mark).

**(ii)** Up is positive, so $u = -8$ and $v = 6$.

$$\begin{aligned}
J &= mv - mu &&\text{put the values in} \\
&= 0.5(6) - 0.5(-8) &&\text{multiply, and add} \\
&= \mathbf{7 \text{ N s}}
\end{aligned}$$

This earns (2 marks).

**(iii)**

$$\begin{aligned}
J &= Ft &&\text{put the values in} \\
7 &= 0.02F &&\text{divide both sides by 0.02} \\
F &= \mathbf{350 \text{ N}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[rigid-body-dynamics/04-impulsive-motion|Impulsive Motion]], [[rigid-body-dynamics/03-energy-and-momentum-methods/02-energy-and-momentum-methods-2|Energy and Momentum Methods 2]].

</details>

## Question 5

### (a) The centre of three masses
<!-- q: open id="d5b6f84c" marks="7" -->

Masses of 2 kg, 3 kg and 5 kg are at the points $(0, 5)$, $(0, 0)$ and $(4, 0)$, in metres. (i) Find the centre of mass. (ii) The masses are free to move, and one outside force of 30 N acts on the 3 kg mass. What is the acceleration of the centre of mass? Why don't the forces between the masses matter? (7 marks)

<details><summary>Solution</summary>

**(i)** The total mass is 10 kg.

$$\begin{aligned}
\bar x &= \frac{\sum mx}{\sum m} &&\text{put the values in} \\
&= \frac{0 + 0 + 20}{10} &&\text{divide} \\
&= 2
\end{aligned}$$

$$\begin{aligned}
\bar y &= \frac{\sum my}{\sum m} &&\text{put the values in} \\
&= \frac{10 + 0 + 0}{10} &&\text{divide} \\
&= 1
\end{aligned}$$

So $G$ is at $\mathbf{(2, 1)}$ (4 marks).

**(ii)**

$$\begin{aligned}
\sum F &= Ma_G &&\text{put the values in} \\
30 &= 10a_G &&\text{divide both sides by 10} \\
a_G &= \mathbf{3 \text{ m/s}^2}
\end{aligned}$$

This earns (2 marks). The forces between the masses come in **equal and opposite pairs** (Newton's third law), so they cancel (1 mark).

**Revise:** [[rigid-body-dynamics/11-systems-of-particles-and-rigid-bodies|Systems of Particles and Rigid Bodies]].

</details>

### (b) Closer to the axis
<!-- q: open id="8278dfe2" marks="8" -->

Two 3 kg masses turn at 2 rad/s on a light frame, each 1 m from the axis. A string pulls both in to 0.5 m. Find (i) the new angular velocity, (ii) the kinetic energy before and after, (iii) where the extra energy came from. (8 marks)

<details><summary>Solution</summary>

**(i)** The string pulls straight towards the axis, so it has no moment, and the angular momentum is kept (1 mark).

$$\begin{aligned}
2mr_1^2\omega_1 &= 2mr_2^2\omega_2 &&\text{divide both sides by } 2m \\
r_1^2\omega_1 &= r_2^2\omega_2 &&\text{put the values in} \\
1(2) &= 0.25\,\omega_2 &&\text{divide both sides by 0.25} \\
\omega_2 &= \mathbf{8 \text{ rad/s}}
\end{aligned}$$

This earns (3 marks).

**(ii)** Before, $I = 2(3)(1)^2 = 6$ kg m², so the energy is $\frac12(6)(4) = \mathbf{12 \text{ J}}$ (1 mark). After, $I = 2(3)(0.25) = 1.5$ kg m², so it is $\frac12(1.5)(64) = \mathbf{48 \text{ J}}$ (2 marks).

**(iii)** The string did **36 J of work** when it pulled the masses inwards (1 mark).

**Revise:** [[rigid-body-dynamics/11-systems-of-particles-and-rigid-bodies|Systems of Particles and Rigid Bodies]], [[rigid-body-dynamics/12-rotation-about-a-fixed-axis-and-plane-motion/01-rotation-about-a-fixed-axis|Rotation About a Fixed Axis]].

</details>

## Question 6

### (a) A flywheel
<!-- q: open id="fe0b08d3" marks="8" -->

A flywheel is a disc of mass 50 kg and radius 0.4 m. A motor takes it steadily from rest to 600 rpm in 10 s. Find (i) its angular acceleration, (ii) the moment that the motor gives, (iii) the energy stored at 600 rpm. (8 marks)

<details><summary>Solution</summary>

$\omega = 600 \times \dfrac{2\pi}{60} = 62.83$ rad/s (1 mark), and $I = \frac12mr^2 = \frac12(50)(0.16) = 4$ kg m² (1 mark).

**(i)**

$$\begin{aligned}
\omega &= \omega_0 + \alpha t &&\text{put the values in} \\
62.83 &= 0 + 10\alpha &&\text{divide both sides by 10} \\
\alpha &= \mathbf{6.28 \text{ rad/s}^2}
\end{aligned}$$

This earns (2 marks).

**(ii)**

$$\begin{aligned}
M &= I\alpha &&\text{put the values in} \\
&= 4 \times 6.283 &&\text{multiply} \\
&= \mathbf{25.1 \text{ N m}}
\end{aligned}$$

This earns (2 marks).

**(iii)**

$$\begin{aligned}
E &= \tfrac12I\omega^2 &&\text{put the values in} \\
&= \tfrac12(4)(62.83)^2 &&\text{square, and multiply} \\
&= \mathbf{7896 \text{ J}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[rigid-body-dynamics/12-rotation-about-a-fixed-axis-and-plane-motion/01-rotation-about-a-fixed-axis|Rotation About a Fixed Axis]].

</details>

### (b) A tin rolls down
<!-- q: open id="14eb57bb" marks="7" -->

A solid cylinder rolls from rest, without slipping, down a slope at 30° to the level. Show that its acceleration is $\frac23g\sin\theta$, and find how long it takes to roll 6 m. (7 marks)

<details><summary>Solution</summary>

![A cylinder on a slope. The weight acts at G, N at right angles to the slope, and friction F up the slope at the point of contact.](../../rigid-body-dynamics/images/geg124-m1-roll.svg)

Along the slope: $mg\sin\theta - F = ma$ (1 mark). About $G$: $Fr = \frac12mr^2\alpha$, with $\alpha = \dfrac ar$ (1 mark).

$$\begin{aligned}
Fr &= \tfrac12mr^2 \times \frac ar &&\text{divide both sides by } r \\
F &= \tfrac12ma &&\text{put this in the first equation} \\
mg\sin\theta - \tfrac12ma &= ma &&\text{divide by } m \text{, and add } \tfrac12a \text{ to both sides} \\
g\sin\theta &= \tfrac32a &&\text{multiply both sides by } \tfrac23 \\
a &= \mathbf{\tfrac23g\sin\theta}
\end{aligned}$$

This earns (2 marks). Here $a = \frac23(10)(0.5) = 3.33$ m/s² (1 mark).

$$\begin{aligned}
s &= \tfrac12at^2 &&\text{put the values in} \\
6 &= \tfrac12(3.333)t^2 &&\text{divide both sides by 1.667} \\
3.6 &= t^2 &&\text{take the positive square root} \\
t &= \mathbf{1.90 \text{ s}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[rigid-body-dynamics/12-rotation-about-a-fixed-axis-and-plane-motion/02-plane-motion-of-a-rigid-body|Plane Motion of a Rigid Body]].

</details>

## About this mock exam

We hold no past paper for GEG 124, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Every number is checked, and every picture drawn, by `scripts/diagrams/geg124_mocks.py`.
