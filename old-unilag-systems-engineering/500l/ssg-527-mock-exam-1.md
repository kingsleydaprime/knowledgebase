---
id: a9318fbb-233e-4e01-a0f2-e61839fc0e96
kind: exam
minutes: 120
choose: 4
---

# SSG 527 Mock Exam 1

This paper covers kinematic calibration, steering through a delay, motors and gears, gravity and computed torque, finding friction and inertia, and force control. Sit it closed book, on paper, in one go. You need a calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

Take $g = 9.81$ m/s² and one radian as 57.3°.

## Question 1

### (a) Five holes in a board
<!-- q: open id="2c2318ef" marks="5" -->

A drilling robot is sent to $x = 800$ mm five times. It drills at 797, 798, 796, 797 and 797 mm. Find the accuracy error and the repeatability (the biggest distance from the mean). Which of the two can kinematic calibration remove? (5 marks)

<details><summary>Solution</summary>

**What we know:** target 800 mm, five results. **What we want:** error $= ?$, repeatability $= ?$

$$\begin{aligned}
\text{mean} &= \dfrac{\text{sum of the results}}{\text{number of results}} &&\text{put the values in} \\
\text{mean} &= \dfrac{797 + 798 + 796 + 797 + 797}{5} &&\text{add on top} \\
\text{mean} &= \dfrac{3985}{5} &&\text{divide} \\
\text{mean} &= \mathbf{797 \text{ mm}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\text{error} &= \text{mean} - \text{target} &&\text{put the values in} \\
\text{error} &= 797 - 800 &&\text{subtract} \\
\text{error} &= \mathbf{-3 \text{ mm}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\text{repeatability} &= \text{biggest distance from the mean} &&\text{put the values in} \\
\text{repeatability} &= 798 - 797 &&\text{subtract} \\
\text{repeatability} &= \mathbf{1 \text{ mm}}
\end{aligned}$$

This earns (1 mark). Calibration can remove the 3 mm, because it is the same every time. It can't remove the 1 mm (1 mark).

**Revise:** [[robotics/10-kinematic-calibration|Kinematic Calibration]].

</details>

### (b) Draw the pose, then find the links
<!-- q: sketch id="6c6fbc41" marks="6" -->

On its drawing, a flat two-link arm has $l_1 = 350$ mm and $l_2 = 250$ mm. Its shoulder is set to 90° and its elbow to $-90°$, measured from the first link. The hand is found at $(252,\ 348)$ mm. Sketch the arm in this pose. Then find the true lengths and the two corrections. (6 marks)

<details><summary>Solution</summary>

![The arm in the pose of the question. The upper link points straight up for 348 millimetres, and the forearm points to the right for 252.](../../robotics/images/ssg527-m1-pose.svg)

**What to check in your drawing:**

- The first link points straight up (1 mark).
- The second link is level and points to the right, because $90° - 90° = 0°$ (1 mark).

**What we know:** $\theta_1 = 90°$, $\theta_1 + \theta_2 = 0°$, $x = 252$ mm, $y = 348$ mm. **What we want:** $l_1 = ?$, $l_2 = ?$

$$\begin{aligned}
x &= l_1\cos\theta_1 + l_2\cos(\theta_1 + \theta_2) &&\text{put the angles in} \\
252 &= l_1\cos 90° + l_2\cos 0° &&\text{use cos 90° = 0 and cos 0° = 1} \\
\mathbf{252} &= l_2
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
y &= l_1\sin\theta_1 + l_2\sin(\theta_1 + \theta_2) &&\text{put the angles in} \\
348 &= l_1\sin 90° + l_2\sin 0° &&\text{use sin 90° = 1 and sin 0° = 0} \\
\mathbf{348} &= l_1
\end{aligned}$$

This earns (1 mark). Take the drawing away from each: $\Delta l_1$ is **−2 mm** and $\Delta l_2$ is **+2 mm** (2 marks).

**Revise:** [[robotics/10-kinematic-calibration|Kinematic Calibration]].

</details>

### (c) A lazy measurement
<!-- q: open id="78177979" marks="4" -->

A student calibrates the same arm with 50 measurements, all with the arm stretched out straight. Explain why the two lengths can't be found. Give two rules for choosing better poses. (4 marks)

<details><summary>Solution</summary>

- When the arm is straight, one more millimetre in either link moves the hand in exactly the same way, so only the sum $l_1 + l_2$ can be found (2 marks).
- Bend every joint through a wide range, and use many different poses and not copies of one (1 mark).
- Measure where the robot will work, and reach far when you look for joint offsets (1 mark).

**Revise:** [[robotics/10-kinematic-calibration|Kinematic Calibration]].

</details>

## Question 2

### (a) A crane on a screen
<!-- q: open id="07e4a9bb" marks="6" -->

An operator steers a crane with a crossover frequency of 2.5 rad/s and a reaction delay of 0.2 s. Use the crossover model to find the phase margin. Then the operator moves to an office, and the video and the command add 0.3 s together. Find the new margin, and say what the crane will do. (6 marks)

<details><summary>Solution</summary>

**What we know:** $\omega_c = 2.5$ rad/s; $\tau = 0.2$ s, then 0.5 s. **What we want:** $PM = ?$ for each

$$\begin{aligned}
PM &= 90° - \omega_c\,\tau \times 57.3° &&\text{put the values in} \\
PM &= 90° - 2.5 \times 0.2 \times 57.3° &&\text{multiply 2.5 by 0.2} \\
PM &= 90° - 0.5 \times 57.3° &&\text{multiply} \\
PM &= 90° - 28.7° &&\text{subtract} \\
PM &= \mathbf{61.3°}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
PM &= 90° - \omega_c\,\tau \times 57.3° &&\text{put the values in} \\
PM &= 90° - 2.5 \times 0.5 \times 57.3° &&\text{multiply 2.5 by 0.5} \\
PM &= 90° - 1.25 \times 57.3° &&\text{multiply} \\
PM &= 90° - 71.6° &&\text{subtract} \\
PM &= \mathbf{18.4°}
\end{aligned}$$

This earns (2 marks). The loop is still stable, but the margin is small, so the crane swings past its target several times before it settles (2 marks).

**Revise:** [[robotics/12-human-operator-dynamics|Human Operator Dynamics]].

</details>

### (b) How late may it be?
<!-- q: open id="c3914554" marks="5" -->

The operator doesn't want to steer more slowly than 2.5 rad/s, and wants a margin of 45°. What is the longest total delay? How much of it is left for the network, if the person takes 0.2 s? (5 marks)

<details><summary>Solution</summary>

**What we know:** $PM = 45°$, $\omega_c = 2.5$ rad/s. **What we want:** $\tau = ?$

$$\begin{aligned}
PM &= 90° - \omega_c\,\tau \times 57.3° &&\text{put the values in} \\
45° &= 90° - 2.5 \times \tau \times 57.3° &&\text{multiply 2.5 by 57.3°} \\
45° &= 90° - 143.25° \times \tau &&\text{add 143.25° × τ to both sides} \\
45° + 143.25° \times \tau &= 90° &&\text{take 45° from both sides} \\
143.25° \times \tau &= 45° &&\text{divide both sides by 143.25°} \\
\tau &= \mathbf{0.314 \text{ s}}
\end{aligned}$$

This earns (4 marks). The person uses 0.2 s of it, so **0.114 s** is left for the network, there and back (1 mark).

**Revise:** [[robotics/12-human-operator-dynamics|Human Operator Dynamics]].

</details>

### (c) Help for the operator
<!-- q: open id="fc6dbd47" marks="4" -->

The network can't be made faster. Describe two ways to help the operator, and say why each one works. (4 marks)

<details><summary>Solution</summary>

Any two of these, at 2 marks each (4 marks):

- **Move and wait.** Make a small move, stop, and look at the result before the next one. The delay is no longer inside a running loop, so nothing can build up.
- **A predictive display.** The screen draws where the crane will be when the command arrives, so the operator reacts to the future and not to an old picture.
- **Shared control.** A fast controller at the crane stops the swinging and keeps it away from walls, and the operator only says where to go.

**Revise:** [[robotics/12-human-operator-dynamics|Human Operator Dynamics]].

</details>

## Question 3

### (a) A motor behind a gearbox
<!-- q: open id="c0e31f9c" marks="5" -->

A motor gives 0.3 N·m at 3,000 rev/min. It drives a robot joint through a 100:1 gearbox with an efficiency of 80%. Find the torque and the speed at the joint. (5 marks)

<details><summary>Solution</summary>

**What we know:** $\tau_m = 0.3$ N·m, $N = 100$, $\eta = 0.8$, $\omega_m = 3{,}000$ rev/min. **What we want:** $\tau = ?$, $\omega = ?$

$$\begin{aligned}
\tau &= \tau_m N \eta &&\text{put the values in} \\
\tau &= 0.3 \times 100 \times 0.8 &&\text{multiply 0.3 by 100} \\
\tau &= 30 \times 0.8 &&\text{multiply} \\
\tau &= \mathbf{24 \text{ N·m}}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
\omega &= \dfrac{\omega_m}{N} &&\text{put the values in} \\
\omega &= \dfrac{3000}{100} &&\text{divide} \\
\omega &= \mathbf{30 \text{ rev/min}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[robotics/03-actuators-and-motion|Actuators and Motion]].

</details>

### (b) What the motor feels
<!-- q: open id="4a89c47f" marks="6" -->

The arm on that joint has an inertia of 2 kg·m², and the motor's own rotor has 0.0003 kg·m². Seen from the motor, the arm's inertia is divided by $N^2$. Find the total inertia at the motor. Then find the motor torque that gives the **joint** an acceleration of 5 rad/s², leaving out friction and gravity. (6 marks)

<details><summary>Solution</summary>

**What we know:** $J_L = 2$ kg·m², $J_m = 0.0003$ kg·m², $N = 100$, joint acceleration 5 rad/s². **What we want:** $J = ?$, $\tau_m = ?$

$$\begin{aligned}
J &= J_m + \dfrac{J_L}{N^2} &&\text{put the values in} \\
J &= 0.0003 + \dfrac{2}{100^2} &&\text{square 100} \\
J &= 0.0003 + \dfrac{2}{10{,}000} &&\text{divide} \\
J &= 0.0003 + 0.0002 &&\text{add} \\
J &= \mathbf{0.0005 \text{ kg·m}^2}
\end{aligned}$$

This earns (3 marks). The motor turns 100 times as fast as the joint, so its acceleration is 500 rad/s² (1 mark).

$$\begin{aligned}
\tau_m &= J\alpha_m &&\text{put the values in} \\
\tau_m &= 0.0005 \times 500 &&\text{multiply} \\
\tau_m &= \mathbf{0.25 \text{ N·m}}
\end{aligned}$$

This earns (2 marks). More than half of it only turns the motor's own rotor.

**Revise:** [[robotics/03-actuators-and-motion|Actuators and Motion]].

</details>

### (c) Which gearbox?
<!-- q: open id="b18768a6" marks="4" -->

An arm will work beside nurses, who must be able to push it away by hand. Would you choose a worm gear or a harmonic drive? Give two reasons, and one thing that the worm gear does better. (4 marks)

<details><summary>Solution</summary>

A harmonic drive (1 mark), because:

- A worm gear locks itself. The load can't turn the motor, so a nurse can't push the arm away (1 mark).
- A harmonic drive has almost no backlash, so the arm can be placed accurately and its loop doesn't hunt (1 mark).

The worm gear holds a load with no power at all, which is good for a lift (1 mark).

**Revise:** [[robotics/03-actuators-and-motion|Actuators and Motion]].

</details>

## Question 4

### (a) Holding a tray
<!-- q: open id="79c98666" marks="5" -->

A level arm turns at the shoulder. The arm has a mass of 4 kg, with its centre 0.25 m from the shoulder. It holds a 2 kg tray 0.5 m from the shoulder. Find the torque that the shoulder needs just to stay still. (5 marks)

<details><summary>Solution</summary>

![A level arm with its shoulder at the left. The arm's weight acts a quarter of a metre out, and the tray's weight acts half a metre out.](../../robotics/images/ssg527-m1-tray.svg)

**What we know:** $m_1 = 4$ kg at 0.25 m, $m_2 = 2$ kg at 0.5 m. **What we want:** $\tau = ?$

For the arm:

$$\begin{aligned}
\tau_1 &= m_1 g\,c_1 &&\text{put the values in} \\
\tau_1 &= 4 \times 9.81 \times 0.25 &&\text{multiply 4 by 9.81} \\
\tau_1 &= 39.24 \times 0.25 &&\text{multiply} \\
\tau_1 &= \mathbf{9.81 \text{ N·m}}
\end{aligned}$$

This earns (2 marks). For the tray:

$$\begin{aligned}
\tau_2 &= m_2 g\,c_2 &&\text{put the values in} \\
\tau_2 &= 2 \times 9.81 \times 0.5 &&\text{multiply 2 by 9.81} \\
\tau_2 &= 19.62 \times 0.5 &&\text{multiply} \\
\tau_2 &= \mathbf{9.81 \text{ N·m}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\tau &= \tau_1 + \tau_2 &&\text{put the values in} \\
\tau &= 9.81 + 9.81 &&\text{add} \\
\tau &= \mathbf{19.62 \text{ N·m}}
\end{aligned}$$

This earns (1 mark). The light tray pulls as hard as the whole arm, because it is twice as far out.

**Revise:** [[robotics/09-dynamics|Dynamics]].

</details>

### (b) The arm that hangs a little low
<!-- q: open id="3dd34a0e" marks="5" -->

The shoulder is held by a controller with only $K_p = 200$ N·m/rad and some damping. How far does the arm hang below its target, in degrees? What happens to this error when gravity compensation is added? (5 marks)

<details><summary>Solution</summary>

**What we know:** $\tau = 19.62$ N·m, $K_p = 200$ N·m/rad. **What we want:** $e = ?$

When the arm is still, the damping gives nothing, so $K_p e$ must carry the whole load.

$$\begin{aligned}
K_p e &= \tau &&\text{divide both sides by K_p} \\
e &= \dfrac{\tau}{K_p} &&\text{put the values in} \\
e &= \dfrac{19.62}{200} &&\text{divide} \\
e &= \mathbf{0.0981 \text{ rad}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
e &= \text{radians} \times 57.3° &&\text{put the value in} \\
e &= 0.0981 \times 57.3° &&\text{multiply} \\
e &= \mathbf{5.6°}
\end{aligned}$$

This earns (1 mark). With gravity compensation the 19.62 N·m is worked out from the model and added to the motor's command. The feedback has nothing left to carry, so the error goes to zero, apart from any mistake in the model (2 marks).

**Revise:** [[robotics/09-dynamics|Dynamics]].

</details>

### (c) Choosing the two gains
<!-- q: open id="f808cab4" marks="5" -->

After computed torque control, the error of a joint obeys $\ddot e + K_v\dot e + K_p e = 0$. Choose $K_p$ and $K_v$ so that $\omega_n = 10$ rad/s and $\zeta = 1$. Why do the same gains now work in every pose? (5 marks)

<details><summary>Solution</summary>

**What we know:** $\omega_n = 10$ rad/s, $\zeta = 1$. **What we want:** $K_p = ?$, $K_v = ?$

Compare it with the standard second-order form $\ddot e + 2\zeta\omega_n\dot e + \omega_n^2 e = 0$ (1 mark).

$$\begin{aligned}
K_p &= \omega_n^2 &&\text{put the value in} \\
K_p &= 10^2 &&\text{square} \\
K_p &= \mathbf{100 \text{ s}^{-2}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
K_v &= 2\zeta\omega_n &&\text{put the values in} \\
K_v &= 2 \times 1 \times 10 &&\text{multiply 2 by 1} \\
K_v &= 2 \times 10 &&\text{multiply} \\
K_v &= \mathbf{20 \text{ s}^{-1}}
\end{aligned}$$

This earns (1 mark). The controller multiplies by $M(\theta)$ and adds the gravity and speed terms, so everything that changes with the pose has been cancelled. What is left is the same simple equation everywhere (2 marks).

**Revise:** [[robotics/09-dynamics|Dynamics]].

</details>

## Question 5

### (a) Finding the friction
<!-- q: open id="bcaf92d3" marks="6" -->

A joint turns level, so gravity plays no part. Its friction is $\tau_f = \tau_c + b\omega$. At a steady 2 rad/s the motor needs 5 N·m, and at a steady 4 rad/s it needs 7 N·m. Find $b$ and $\tau_c$. Why must the speed be steady? (6 marks)

<details><summary>Solution</summary>

![Torque against speed. Two measured points lie on a straight line that meets the torque axis at 3.](../../robotics/images/ssg527-m1-friction.svg)

**What we know:** $(\omega, \tau) = (2, 5)$ and $(4, 7)$. **What we want:** $b = ?$, $\tau_c = ?$

$$\begin{aligned}
b &= \dfrac{\tau_2 - \tau_1}{\omega_2 - \omega_1} &&\text{put the values in} \\
b &= \dfrac{7 - 5}{4 - 2} &&\text{subtract on top} \\
b &= \dfrac{2}{4 - 2} &&\text{subtract below} \\
b &= \dfrac{2}{2} &&\text{divide} \\
b &= \mathbf{1 \text{ N·m·s/rad}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\tau_f &= \tau_c + b\omega &&\text{put the first point in} \\
5 &= \tau_c + 1 \times 2 &&\text{multiply} \\
5 &= \tau_c + 2 &&\text{take 2 from both sides} \\
\mathbf{3 \text{ N·m}} &= \tau_c
\end{aligned}$$

This earns (2 marks). At a steady speed the acceleration is zero, so the inertia needs no torque, and everything that we measure is friction (2 marks).

**Revise:** [[robotics/09-dynamics|Dynamics]].

</details>

### (b) Finding the inertia
<!-- q: open id="e679f191" marks="4" -->

The same joint passes 2 rad/s while it speeds up at 3 rad/s², and the motor gives 11 N·m. Find the inertia. (4 marks)

<details><summary>Solution</summary>

**What we know:** $\tau = 11$ N·m, $\tau_f = 5$ N·m at 2 rad/s, $\alpha = 3$ rad/s². **What we want:** $J = ?$

$$\begin{aligned}
\tau &= J\alpha + \tau_f &&\text{put the values in} \\
11 &= J \times 3 + 5 &&\text{take 5 from both sides} \\
6 &= J \times 3 &&\text{divide both sides by 3} \\
\mathbf{2 \text{ kg·m}^2} &= J
\end{aligned}$$

This earns 1 mark for the equation, 1 mark for the friction at 2 rad/s and 2 marks for the answer (4 marks).

**Revise:** [[robotics/09-dynamics|Dynamics]].

</details>

### (c) Why not read it from the drawing?
<!-- q: open id="a2047a39" marks="5" -->

A computer drawing already gives the mass and the inertia of every link. Give two reasons why we still measure them on the robot. Then say what an exciting trajectory is, and what goes wrong without one. (5 marks)

<details><summary>Solution</summary>

- The drawing leaves out cables, connectors and grease (1 mark).
- It doesn't know the friction, or how the mass is really spread inside the motors and gearboxes (1 mark).
- An exciting trajectory is a test movement that uses many poses, speeds and accelerations, so that every parameter shows itself in the torques (2 marks).
- Without one, some parameters hardly change the torque, and the least-squares fit gives them wild values (1 mark).

**Revise:** [[robotics/09-dynamics|Dynamics]].

</details>

## Question 6

### (a) Four millimetres too deep
<!-- q: open id="5109449a" marks="5" -->

A table stands 4 mm higher than the robot believes, so the hand is told to go 4 mm inside it. The arm behaves like a spring. Find the force on the table when the stiffness is 20,000 N/m, and when it is 500 N/m. What does this show? (5 marks)

<details><summary>Solution</summary>

**What we know:** $x = 0.004$ m; $K = 20{,}000$ N/m, then 500 N/m. **What we want:** $F = ?$ for each

$$\begin{aligned}
F &= Kx &&\text{put the values in} \\
F &= 20{,}000 \times 0.004 &&\text{multiply} \\
F &= \mathbf{80 \text{ N}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
F &= Kx &&\text{put the values in} \\
F &= 500 \times 0.004 &&\text{multiply} \\
F &= \mathbf{2 \text{ N}}
\end{aligned}$$

This earns (1 mark). A stiff arm turns a small mistake about the world into a big force, and a soft arm forgives it (2 marks).

**Revise:** [[robotics/09-dynamics|Dynamics]].

</details>

### (b) Cleaning a window
<!-- q: sketch id="837382fb" marks="5" -->

A robot wipes a flat, upright window with a sponge. Sketch it from the side. Mark the direction in which you would control the force, and the directions in which you would control the position. Name this kind of control. (5 marks)

<details><summary>Solution</summary>

![A sponge on an upright window, seen from the side. An arrow into the glass is marked force, and an arrow along the glass is marked position.](../../robotics/images/ssg527-m1-window.svg)

**What to check in your drawing:**

- Force is controlled straight into the glass (1 mark).
- Position is controlled along the glass, up and down (1 mark) and from side to side (1 mark).
- The two kinds of arrow are at right angles, and no direction has both (1 mark).

It is called hybrid force/position control (1 mark).

**Revise:** [[robotics/09-dynamics|Dynamics]].

</details>

### (c) Two ways to be soft
<!-- q: open id="ddd4ea6d" marks="5" -->

Compare impedance control and admittance control: what does each one measure, and what does it command? Which would you use on an old, stiff factory arm that has a force sensor on its wrist? (5 marks)

<details><summary>Solution</summary>

- Impedance control measures the motion and commands a force or torque (1 mark). It needs motors that can be commanded in torque, and joints that can be pushed back (1 mark).
- Admittance control measures the force and commands a motion (1 mark).
- For the old arm, use admittance control (1 mark). Its joints only take position commands, and the sensor on the wrist gives the force (1 mark).

**Revise:** [[robotics/09-dynamics|Dynamics]].

</details>

## About this mock exam

We hold no past paper for SSG 527, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three SSG 527 mocks together touch every topic on the course page. The robots and their numbers are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ssg527_mocks.py`.
