---
id: 4d4f31cc-8bb0-48d9-8e3e-8a592aaf3704
kind: exam
minutes: 120
choose: 4
---

# GEG 124 Mock Exam 3

This mock covers all of GEG 124: the kinematics and kinetics of a particle, equations of motion, energy and momentum methods, impulsive motion, systems of particles and rigid bodies, rotation about a fixed axis, and plane motion. Sit it closed book, on paper, in one go. You need a simple calculator. Take $g = 10$ m/s².

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) From stop to stop
<!-- q: open id="dd6bba36" marks="9" -->

A keke starts from rest, and $t$ seconds later its acceleration is $a = 12 - 6t$ m/s². Find (i) its velocity at time $t$, (ii) its greatest speed, (iii) when it stops again, (iv) how far it has gone by then. (9 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
v &= \int a\,dt &&\text{put } a \text{ in, and integrate} \\
&= 12t - 3t^2 + C &&v = 0 \text{ at } t = 0 \text{, so } C = 0 \\
&= \mathbf{12t - 3t^2}
\end{aligned}$$

This earns (2 marks).

**(ii)** The speed is greatest when $a = 0$, so $12 = 6t$ and $t = 2$ s (1 mark). Then $v = 24 - 12 = \mathbf{12 \text{ m/s}}$ (1 mark).

**(iii)**

$$\begin{aligned}
12t - 3t^2 &= 0 &&\text{take out } 3t \\
3t(4 - t) &= 0
\end{aligned}$$

So it stops at $\mathbf{t = 4 \text{ s}}$ (2 marks).

**(iv)**

$$\begin{aligned}
s &= \int_0^4 v\,dt &&\text{put } v \text{ in, and integrate} \\
&= \left[6t^2 - t^3\right]_0^4 &&\text{put the limits in} \\
&= 96 - 64 &&\text{subtract} \\
&= \mathbf{32 \text{ m}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[rigid-body-dynamics/01-kinematics-of-a-particle/01-kinematics-of-a-particle-1|Kinematics of a Particle 1]].

</details>

### (b) Braking on a bend
<!-- q: open id="ac883b8f" marks="6" -->

A car goes round a bend of radius 100 m. At one moment its speed is 30 m/s, and the brakes are taking 4 m/s off it every second. Find the size of its acceleration, and the angle that the acceleration makes with the path. (6 marks)

<details><summary>Solution</summary>

Along the path, $a_t = 4$ m/s², backwards (1 mark).

$$\begin{aligned}
a_n &= \frac{v^2}{\rho} &&\text{put the values in} \\
&= \frac{900}{100} &&\text{divide} \\
&= 9 \text{ m/s}^2
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
a &= \sqrt{a_t^2 + a_n^2} &&\text{put the values in} \\
&= \sqrt{16 + 81} &&\text{add, and take the root} \\
&= \mathbf{9.85 \text{ m/s}^2}
\end{aligned}$$

This earns (2 marks). The angle with the path is $\tan^{-1}\dfrac94 = \mathbf{66.0°}$, measured from the backward direction towards the centre (1 mark).

**Revise:** [[rigid-body-dynamics/01-kinematics-of-a-particle/02-kinematics-of-a-particle-2|Kinematics of a Particle 2]].

</details>

## Question 2

### (a) Up the ramp
<!-- q: open id="fc37222f" marks="9" -->

A 10 kg box is pulled up a rough ramp by a rope along the ramp with a tension of 100 N. $\sin\theta = 0.6$, $\cos\theta = 0.8$ and $\mu = 0.25$. (i) Draw all the forces on the box. (ii) Find its acceleration. (iii) The rope breaks when the box is moving up at 4 m/s. How much farther up does it go? (9 marks)

<details><summary>Solution</summary>

**(i)**

![A box on a ramp. The rope pulls 100 N up the ramp. Friction 20 N and the part of the weight 60 N point down it. N is 80 N.](../../rigid-body-dynamics/images/geg124-m3-ramp.svg)

**What to check in your drawing** (3 marks): the rope's 100 N up the ramp; the weight of 100 N straight down; $N$ at right angles to the ramp; friction **down** the ramp, because the box moves up.

**(ii)** $N = mg\cos\theta = 80$ N, so the friction is $0.25 \times 80 = 20$ N (1 mark).

$$\begin{aligned}
T - mg\sin\theta - F_r &= ma &&\text{put the values in} \\
100 - 60 - 20 &= 10a &&\text{subtract, then divide both sides by 10} \\
a &= \mathbf{2 \text{ m/s}^2}
\end{aligned}$$

This earns (2 marks).

**(iii)** Without the rope, $-60 - 20 = 10a$, so $a = -8$ m/s² (1 mark).

$$\begin{aligned}
v^2 &= u^2 + 2as &&\text{put the values in} \\
0 &= 16 - 16s &&\text{add } 16s \text{ to both sides, then divide by 16} \\
s &= \mathbf{1 \text{ m}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[rigid-body-dynamics/02-kinetics-of-a-particle/01-kinetics-of-a-particle-1|Kinetics of a Particle 1]].

</details>

### (b) Round on a string
<!-- q: open id="189d7520" marks="6" -->

A 0.3 kg ball on a string 1 m long moves in a level circle. The string makes an angle $\theta$ with the vertical, with $\sin\theta = 0.6$ and $\cos\theta = 0.8$. Find the tension, the speed, and the time for one turn. (6 marks)

<details><summary>Solution</summary>

$$\begin{aligned}
T\cos\theta &= mg &&\text{put the values in} \\
0.8T &= 3 &&\text{divide both sides by 0.8} \\
T &= \mathbf{3.75 \text{ N}}
\end{aligned}$$

This earns (2 marks). The radius is $1 \times 0.6 = 0.6$ m.

$$\begin{aligned}
T\sin\theta &= \frac{mv^2}{r} &&\text{put the values in} \\
2.25 &= \frac{0.3v^2}{0.6} &&\text{multiply both sides by 2} \\
4.5 &= v^2 &&\text{take the positive square root} \\
v &= \mathbf{2.12 \text{ m/s}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\text{Time} &= \frac{2\pi r}{v} &&\text{put the values in} \\
&= \frac{2\pi(0.6)}{2.121} &&\text{work it out} \\
&= \mathbf{1.78 \text{ s}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[rigid-body-dynamics/02-kinetics-of-a-particle/02-kinetics-of-a-particle-2|Kinetics of a Particle 2]].

</details>

## Question 3

### (a) Down smooth, along rough
<!-- q: open id="31f381ca" marks="7" -->

A 2 kg box slides from rest down a smooth curved chute, dropping 1.8 m. It then slides along a level rough floor with $\mu = 0.5$ until it stops. Find (i) its speed at the bottom of the chute, (ii) how far it slides on the floor. Would a heavier box slide farther? (7 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
mgh &= \tfrac12mv^2 &&\text{divide by } m \text{, and multiply by 2} \\
v^2 &= 2gh &&\text{put the values in} \\
&= 36 &&\text{take the positive square root} \\
v &= \mathbf{6 \text{ m/s}}
\end{aligned}$$

This earns (3 marks).

**(ii)** The friction is $\mu mg = 0.5 \times 20 = 10$ N (1 mark).

$$\begin{aligned}
F_rs &= \tfrac12mv^2 &&\text{put the values in} \\
10s &= 36 &&\text{divide both sides by 10} \\
s &= \mathbf{3.6 \text{ m}}
\end{aligned}$$

This earns (2 marks). **No**, a heavier box slides the same distance: $\mu mgs = mgh$, and $m$ cancels (1 mark).

**Revise:** [[rigid-body-dynamics/03-energy-and-momentum-methods/01-energy-and-momentum-methods-1|Energy and Momentum Methods 1]].

</details>

### (b) Recoil and a jet
<!-- q: open id="3c2f6cbc" marks="8" -->

(i) A 4 kg gun fires a 0.02 kg bullet at 400 m/s. Find the speed of recoil, and the average force on the shoulder that stops the gun in 0.1 s. (ii) A hose sends 40 kg of water every second at 20 m/s straight at a wall, and the water does not bounce back. Find the force on the wall. (8 marks)

<details><summary>Solution</summary>

**(i)** The total momentum is 0 before, so it is 0 after.

$$\begin{aligned}
0 &= m_1v_1 + m_2v_2 &&\text{put the values in} \\
0 &= 0.02(400) + 4v_2 &&\text{multiply, and take 8 from both sides} \\
-8 &= 4v_2 &&\text{divide both sides by 4} \\
v_2 &= -2 \text{ m/s}
\end{aligned}$$

So the gun recoils at $\mathbf{2 \text{ m/s}}$ (3 marks).

$$\begin{aligned}
Ft &= mv - mu &&\text{put the values in} \\
0.1F &= 0 - 4(-2) &&\text{multiply, then divide both sides by 0.1} \\
F &= \mathbf{80 \text{ N}}
\end{aligned}$$

This earns (2 marks).

**(ii)** Look at one second. 40 kg goes from 20 m/s to 0 (1 mark).

$$\begin{aligned}
Ft &= mv - mu &&\text{put the values in, with } t = 1 \\
F &= 0 - 40(20) &&\text{multiply} \\
&= -800 \text{ N}
\end{aligned}$$

That is the force on the water. The force on the wall is $\mathbf{800 \text{ N}}$, forwards (2 marks).

**Revise:** [[rigid-body-dynamics/03-energy-and-momentum-methods/02-energy-and-momentum-methods-2|Energy and Momentum Methods 2]].

</details>

## Question 4

### (a) Hit, bounce, hit again
<!-- q: open id="ff988505" marks="9" -->

A 1 kg sphere $A$ moves at 6 m/s and hits a 2 kg sphere $B$ at rest, with $e = 0.5$. $B$ then goes on to hit a wall at right angles, and comes straight back with $\frac23$ of its speed. Find (i) both velocities after the first hit, (ii) both velocities after $B$ hits $A$ again. (9 marks)

<details><summary>Solution</summary>

**(i)** Towards the wall is positive.

- Momentum: $6 = v_A + 2v_B$ (1 mark).
- Restitution: $v_B - v_A = 0.5 \times 6 = 3$ (1 mark).

$$\begin{aligned}
(v_A + 2v_B) + (v_B - v_A) &= 6 + 3 &&\text{collect like terms} \\
3v_B &= 9 &&\text{divide both sides by 3} \\
v_B &= \mathbf{3 \text{ m/s}}
\end{aligned}$$

This earns (1 mark). Then $v_A = 3 - 3 = \mathbf{0}$, so $A$ stops (1 mark).

**(ii)** $B$ comes back with $\frac23 \times 3 = 2$ m/s, so its velocity is $-2$ (1 mark). $A$ is at rest.

- Momentum: $2(-2) = v_A + 2v_B$, so $v_A + 2v_B = -4$ (1 mark).
- Restitution: the speed of approach is 2, so they separate at $0.5 \times 2 = 1$. $A$ is in front on the way back, so $v_B - v_A = 1$ (1 mark).

$$\begin{aligned}
(v_A + 2v_B) + (v_B - v_A) &= -4 + 1 &&\text{collect like terms} \\
3v_B &= -3 &&\text{divide both sides by 3} \\
v_B &= \mathbf{-1 \text{ m/s}}
\end{aligned}$$

Then $v_A = -1 - 1 = \mathbf{-2 \text{ m/s}}$ (2 marks). Both now move away from the wall, and $A$ is faster, so there is no third hit.

![Four stages in a row: A moves at 6, then B moves at 3, then B comes back at 2, then A at 2 and B at 1, both away from the wall.](../../rigid-body-dynamics/images/geg124-m3-wall.svg)

**Revise:** [[rigid-body-dynamics/04-impulsive-motion|Impulsive Motion]].

</details>

### (b) A low bounce
<!-- q: open id="5ee0c073" marks="6" -->

A 0.2 kg ball hits a smooth level floor with a velocity of 12 m/s along the floor and 5 m/s down. The coefficient of restitution is 0.6. Find its speed after the bounce, the angle that it leaves at, and the energy lost. (6 marks)

<details><summary>Solution</summary>

Along the floor, 12 doesn't change. Upwards, $0.6 \times 5 = 3$ m/s (2 marks).

$$\begin{aligned}
v &= \sqrt{12^2 + 3^2} &&\text{add, and take the root} \\
&= \mathbf{12.4 \text{ m/s}}
\end{aligned}$$

This earns (1 mark). The angle is $\tan^{-1}\dfrac{3}{12} = \mathbf{14.0°}$ with the floor (1 mark).

$$\begin{aligned}
\text{Lost} &= \tfrac12mu^2 - \tfrac12mv^2 &&\text{put the values in} \\
&= \tfrac12(0.2)(169 - 153) &&\text{subtract, and multiply} \\
&= \mathbf{1.6 \text{ J}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[rigid-body-dynamics/04-impulsive-motion|Impulsive Motion]].

</details>

## Question 5

### (a) Walking on a boat
<!-- q: open id="267772ba" marks="7" -->

An 80 kg man stands at one end of a 160 kg boat, at rest on still water. He walks 3 m along the boat, towards the other end. How far does the boat move, and why? Ignore the friction of the water. (7 marks)

<details><summary>Solution</summary>

There is no outside force along the water, so the centre of mass **doesn't move** (2 marks).

Let the boat go back by $x$. Then the man moves forward by $3 - x$ over the water (2 marks). The two changes in $\sum mx$ must cancel:

$$\begin{aligned}
80(3 - x) &= 160x &&\text{open the bracket} \\
240 - 80x &= 160x &&\text{add } 80x \text{ to both sides} \\
240 &= 240x &&\text{divide both sides by 240} \\
x &= \mathbf{1 \text{ m}}
\end{aligned}$$

So the boat moves 1 m the other way (3 marks).

![Before and after: the man walks 3 m along the boat, the boat moves back 1 m, and G stays in place.](../../rigid-body-dynamics/images/geg124-m3-boat.svg)

**Revise:** [[rigid-body-dynamics/11-systems-of-particles-and-rigid-bodies|Systems of Particles and Rigid Bodies]].

</details>

### (b) Pushed off-centre
<!-- q: open id="02969da3" marks="8" -->

(i) State the two laws that rule the motion of a rigid body in a plane. (ii) A 10 kg plank lies at rest on smooth ice, with $I_G = 2.5$ kg m². A force of 20 N acts at right angles to the plank, 0.5 m from $G$. Find the acceleration of $G$, the angular acceleration, and the acceleration of the point where the force acts. (8 marks)

<details><summary>Solution</summary>

**(i)** $\sum\mathbf F = M\mathbf a_G$: the outside forces move the **centre of mass** (1 mark). $\sum M_G = I_G\alpha$: the outside moments about $G$ **turn** the body (1 mark).

**(ii)**

$$\begin{aligned}
F &= Ma_G &&\text{put the values in} \\
20 &= 10a_G &&\text{divide both sides by 10} \\
a_G &= \mathbf{2 \text{ m/s}^2}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
Fd &= I_G\alpha &&\text{put the values in} \\
20(0.5) &= 2.5\alpha &&\text{multiply, then divide both sides by 2.5} \\
\alpha &= \mathbf{4 \text{ rad/s}^2}
\end{aligned}$$

This earns (2 marks). The plank is at rest, so $\omega = 0$. The point has the acceleration of $G$ plus the part from turning, both in the direction of the force:

$$\begin{aligned}
a_P &= a_G + \alpha d &&\text{put the values in} \\
&= 2 + 4(0.5) &&\text{multiply, and add} \\
&= \mathbf{4 \text{ m/s}^2}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[rigid-body-dynamics/11-systems-of-particles-and-rigid-bodies|Systems of Particles and Rigid Bodies]], [[rigid-body-dynamics/12-rotation-about-a-fixed-axis-and-plane-motion/02-plane-motion-of-a-rigid-body|Plane Motion of a Rigid Body]].

</details>

## Question 6

### (a) A pulley that has weight
<!-- q: open id="f849bd93" marks="8" -->

Masses of 5 kg and 3 kg hang from a light rope over a pulley. The pulley is a disc of mass 4 kg and radius 0.2 m, and the rope doesn't slip on it. Find the acceleration of the masses and the tension on each side. Why are the two tensions different? (8 marks)

<details><summary>Solution</summary>

- 5 kg, going down: $50 - T_1 = 5a$ (1 mark)
- 3 kg, going up: $T_2 - 30 = 3a$ (1 mark)
- Pulley, with $I = \frac12(4)(0.04) = 0.08$ and $\alpha = \dfrac ar$: $(T_1 - T_2)r = I\dfrac ar$, so $T_1 - T_2 = \dfrac{0.08}{0.04}a = 2a$ (2 marks)

Add all three, and the tensions go away:

$$\begin{aligned}
(50 - T_1) + (T_2 - 30) + (T_1 - T_2) &= 5a + 3a + 2a &&\text{collect like terms} \\
20 &= 10a &&\text{divide both sides by 10} \\
a &= \mathbf{2 \text{ m/s}^2}
\end{aligned}$$

This earns (2 marks). So $T_1 = 50 - 10 = \mathbf{40 \text{ N}}$ and $T_2 = 30 + 6 = \mathbf{36 \text{ N}}$ (1 mark). The difference is what **turns the pulley** (1 mark).

**Revise:** [[rigid-body-dynamics/12-rotation-about-a-fixed-axis-and-plane-motion/01-rotation-about-a-fixed-axis|Rotation About a Fixed Axis]].

</details>

### (b) A ball rolls up a hill
<!-- q: open id="b7ad06a3" marks="7" -->

A solid 2 kg ball rolls without slipping at 7 m/s towards a hill. $I = \frac25mr^2$. Find (i) its total kinetic energy, (ii) how high up it goes. (iii) A smooth block slides at the same speed. Which one goes higher, and why? (7 marks)

<details><summary>Solution</summary>

**(i)** Rolling means $\omega = \dfrac vr$, so $\frac12I\omega^2 = \frac12 \times \frac25mv^2 = \frac15mv^2$ (1 mark).

$$\begin{aligned}
\text{KE} &= \tfrac12mv^2 + \tfrac15mv^2 &&\text{put the values in} \\
&= 49 + 19.6 &&\text{add} \\
&= \mathbf{68.6 \text{ J}}
\end{aligned}$$

This earns (2 marks).

**(ii)**

$$\begin{aligned}
mgh &= \text{KE} &&\text{put the values in} \\
20h &= 68.6 &&\text{divide both sides by 20} \\
h &= \mathbf{3.43 \text{ m}}
\end{aligned}$$

This earns (2 marks).

**(iii)** The block has only 49 J, so it reaches $\dfrac{49}{20} = \mathbf{2.45 \text{ m}}$. **The ball goes higher**, because it also has the energy of its turning to spend (2 marks).

**Revise:** [[rigid-body-dynamics/12-rotation-about-a-fixed-axis-and-plane-motion/02-plane-motion-of-a-rigid-body|Plane Motion of a Rigid Body]].

</details>

## About this mock exam

We hold no past paper for GEG 124, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Every number is checked, and every picture drawn, by `scripts/diagrams/geg124_mocks.py`.
