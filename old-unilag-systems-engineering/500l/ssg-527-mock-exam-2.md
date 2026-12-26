---
id: c7d660b2-acb8-415e-967c-aee741276c41
kind: exam
minutes: 120
choose: 4
---

# SSG 527 Mock Exam 2

This paper covers arm design, Fitts's law and the human arm, a motor found from a test, joint offsets by least squares, computed torque control and teleoperation. Sit it closed book, on paper, in one go. You need a calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

Take $g = 9.81$ m/s² and one radian as 57.3°.

## Question 1

### (a) Errors at the tip
<!-- q: open id="52175c84" marks="5" -->

A straight two-link arm has links of 0.5 m and 0.4 m. Each joint can be wrong by 0.002 rad. Find how far each joint can move the tip, and the worst total. Which joint deserves the better sensor? (5 marks)

<details><summary>Solution</summary>

**What we know:** the tip is 0.9 m from the shoulder and 0.4 m from the elbow; $\delta = 0.002$ rad. **What we want:** $e_1 = ?$, $e_2 = ?$, total $= ?$

$$\begin{aligned}
e_1 &= a_1\delta &&\text{put the values in} \\
e_1 &= 900 \text{ mm} \times 0.002 &&\text{multiply} \\
e_1 &= \mathbf{1.8 \text{ mm}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
e_2 &= a_2\delta &&\text{put the values in} \\
e_2 &= 400 \text{ mm} \times 0.002 &&\text{multiply} \\
e_2 &= \mathbf{0.8 \text{ mm}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
e &= e_1 + e_2 &&\text{put the values in} \\
e &= 1.8 + 0.8 &&\text{add} \\
e &= \mathbf{2.6 \text{ mm}}
\end{aligned}$$

This earns (1 mark). The shoulder, because its error is multiplied by the whole arm (1 mark).

**Revise:** [[mechatronics/29-serial-and-parallel-manipulators|Serial and Parallel Manipulators]].

</details>

### (b) Serial or parallel?
<!-- q: open id="bbbf0d41" marks="6" -->

Choose a serial or a parallel robot for each job, and give a reason: painting the inside of a bus, moving a flight simulator with three people inside, and putting biscuits into boxes at 150 a minute. (6 marks)

<details><summary>Solution</summary>

- **The bus: serial** (1 mark). It has a wide workspace and can reach round the seats (1 mark).
- **The simulator: parallel** (1 mark). Several legs share the heavy load, and the platform is stiff (1 mark).
- **The biscuits: parallel** (1 mark). The motors stay on the base, so the moving parts are light and very fast (1 mark).

**Revise:** [[mechatronics/29-serial-and-parallel-manipulators|Serial and Parallel Manipulators]].

</details>

### (c) Nothing is free
<!-- q: open id="e2974234" marks="4" -->

Give two problems of parallel robots. Then explain why their errors don't pile up as they do in a serial arm. (4 marks)

<details><summary>Solution</summary>

- The workspace is small, because every leg must be able to reach (1 mark).
- It is hard to work out where the platform is from the legs, so the control is harder (1 mark).
- In a serial arm each joint carries all the later ones, so its error is added to theirs. In a parallel robot each leg holds the platform directly, and the legs partly average each other out (2 marks).

**Revise:** [[mechatronics/29-serial-and-parallel-manipulators|Serial and Parallel Manipulators]].

</details>

## Question 2

### (a) A bigger button
<!-- q: open id="98ffd8dc" marks="6" -->

For an operator and a joystick, Fitts's law has $a = 0.2$ s and $b = 0.1$ s a bit. A button is 240 mm away and 30 mm wide. How long does it take to reach it? How much time is saved if the button is made 60 mm wide? (6 marks)

<details><summary>Solution</summary>

**What we know:** $a = 0.2$ s, $b = 0.1$ s, $D = 240$ mm; $W = 30$ mm, then 60 mm. **What we want:** $MT = ?$ for each

$$\begin{aligned}
MT &= a + b\,\log_2\left(\dfrac{2D}{W}\right) &&\text{put the values in} \\
MT &= 0.2 + 0.1\,\log_2\left(\dfrac{2 \times 240}{30}\right) &&\text{multiply on top} \\
MT &= 0.2 + 0.1\,\log_2\left(\dfrac{480}{30}\right) &&\text{divide} \\
MT &= 0.2 + 0.1\,\log_2 16 &&\text{find the power of 2} \\
MT &= 0.2 + 0.1 \times 4 &&\text{multiply} \\
MT &= 0.2 + 0.4 &&\text{add} \\
MT &= \mathbf{0.6 \text{ s}}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
MT &= a + b\,\log_2\left(\dfrac{2D}{W}\right) &&\text{put the values in} \\
MT &= 0.2 + 0.1\,\log_2\left(\dfrac{2 \times 240}{60}\right) &&\text{multiply on top} \\
MT &= 0.2 + 0.1\,\log_2\left(\dfrac{480}{60}\right) &&\text{divide} \\
MT &= 0.2 + 0.1\,\log_2 8 &&\text{find the power of 2} \\
MT &= 0.2 + 0.1 \times 3 &&\text{multiply} \\
MT &= 0.2 + 0.3 &&\text{add} \\
MT &= \mathbf{0.5 \text{ s}}
\end{aligned}$$

This earns (2 marks). The wider button saves **0.1 s**, one bit (1 mark).

**Revise:** [[robotics/12-human-operator-dynamics|Human Operator Dynamics]].

</details>

### (b) An arm on a joystick
<!-- q: open id="e1e0bc9f" marks="5" -->

An operator's arm moves like a mass of 2 kg on a spring of 200 N/m with a damping of 16 N·s/m. Find its natural frequency and its damping ratio. Will the hand swing after a push? (5 marks)

<details><summary>Solution</summary>

**What we know:** $M = 2$ kg, $K = 200$ N/m, $B = 16$ N·s/m. **What we want:** $\omega_n = ?$, $\zeta = ?$

$$\begin{aligned}
\omega_n &= \sqrt{\dfrac{K}{M}} &&\text{put the values in} \\
\omega_n &= \sqrt{\dfrac{200}{2}} &&\text{divide} \\
\omega_n &= \sqrt{100} &&\text{take the square root} \\
\omega_n &= \mathbf{10 \text{ rad/s}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\zeta &= \dfrac{B}{2\sqrt{KM}} &&\text{put the values in} \\
\zeta &= \dfrac{16}{2\sqrt{200 \times 2}} &&\text{multiply under the root} \\
\zeta &= \dfrac{16}{2\sqrt{400}} &&\text{take the square root} \\
\zeta &= \dfrac{16}{2 \times 20} &&\text{multiply below} \\
\zeta &= \dfrac{16}{40} &&\text{divide} \\
\zeta &= \mathbf{0.4}
\end{aligned}$$

This earns (2 marks). It is less than 1, so the hand swings a little before it rests (1 mark).

**Revise:** [[robotics/12-human-operator-dynamics|Human Operator Dynamics]].

</details>

### (c) Small hands for a surgeon
<!-- q: open id="b23986ae" marks="4" -->

A surgical robot moves its tool one fifth as far as the surgeon's hand. The hand moves 15 mm, and it also trembles by 0.5 mm. How far do the tool and the tremble move? How can the tremble be made smaller still without slowing the surgeon down? (4 marks)

<details><summary>Solution</summary>

**What we know:** scale $\dfrac{1}{5}$, hand 15 mm, tremble 0.5 mm. **What we want:** both movements at the tool $= ?$

$$\begin{aligned}
\text{tool} &= \dfrac{\text{hand}}{5} &&\text{put the value in} \\
\text{tool} &= \dfrac{15}{5} &&\text{divide} \\
\text{tool} &= \mathbf{3 \text{ mm}}
\end{aligned}$$

This earns (1 mark). The tremble becomes **0.1 mm** in the same way (1 mark).

A hand trembles about 8 to 12 times a second, and the surgeon moves on purpose much more slowly. So a low-pass filter can take out the tremble and let the real movement through (2 marks).

**Revise:** [[robotics/12-human-operator-dynamics|Human Operator Dynamics]].

</details>

## Question 3

### (a) Reading a motor from its step
<!-- q: open id="1c015e1c" marks="5" -->

A motor at rest is given 12 V. Its speed rises smoothly and ends at 60 rad/s. After 0.1 s it has reached 63% of that. Find its gain and its time constant, and write the transfer function from voltage to speed. (5 marks)

<details><summary>Solution</summary>

![The speed of the motor against time. It rises quickly at first and levels off at 60 radians a second, and at 0.1 seconds it has reached about 38.](../../robotics/images/ssg527-m2-step.svg)

**What we know:** 12 V in, 60 rad/s at the end, 63% after 0.1 s. **What we want:** $K = ?$, $T = ?$

$$\begin{aligned}
K &= \dfrac{\text{final speed}}{\text{voltage}} &&\text{put the values in} \\
K &= \dfrac{60}{12} &&\text{divide} \\
K &= \mathbf{5 \text{ rad/s for each volt}}
\end{aligned}$$

This earns (2 marks). A first-order system reaches 63% of its final value after one time constant, so $T$ is **0.1 s** (1 mark).

$$G(s) = \dfrac{5}{0.1s + 1}$$

This earns (2 marks).

**Revise:** [[robotics/09-dynamics|Dynamics]], [[control-theory/19-time-response-1|Time Response 1]].

</details>

### (b) Closing the position loop
<!-- q: open id="f3209f19" marks="6" -->

The motor's angle is the integral of its speed. A controller with gain $K_p$ (volts for each radian of error) holds the angle. Show that the closed loop obeys $s^2 + 10s + 50K_p = 0$. Then find the $K_p$ that gives $\zeta = 1$. (6 marks)

<details><summary>Solution</summary>

**What we know:** from voltage to angle, $G(s) = \dfrac{5}{s(0.1s + 1)}$. **What we want:** $K_p = ?$

$$\begin{aligned}
1 + K_p G(s) &= 0 &&\text{put G(s) in} \\
1 + \dfrac{5K_p}{s(0.1s + 1)} &= 0 &&\text{multiply every term by s(0.1s + 1)} \\
s(0.1s + 1) + 5K_p &= 0 &&\text{open the bracket} \\
0.1s^2 + s + 5K_p &= 0 &&\text{multiply every term by 10} \\
s^2 + 10s + 50K_p &= 0
\end{aligned}$$

This earns (3 marks). Compare it with $s^2 + 2\zeta\omega_n s + \omega_n^2 = 0$. The middle terms give:

$$\begin{aligned}
2\zeta\omega_n &= 10 &&\text{put ζ = 1 in} \\
2 \times 1 \times \omega_n &= 10 &&\text{divide both sides by 2} \\
\omega_n &= 5 \text{ rad/s}
\end{aligned}$$

This earns (1 mark). The last terms give:

$$\begin{aligned}
\omega_n^2 &= 50K_p &&\text{put the value in} \\
5^2 &= 50K_p &&\text{square} \\
25 &= 50K_p &&\text{divide both sides by 50} \\
\mathbf{0.5 \text{ V/rad}} &= K_p
\end{aligned}$$

This earns (2 marks).

**Revise:** [[robotics/11-robot-control|Robot Control]].

</details>

### (c) Loops inside loops
<!-- q: open id="835224bb" marks="4" -->

A robot joint has a current loop, a speed loop and a position loop. Put them in order from the fastest to the slowest. In which order do you tune them, and why? (4 marks)

<details><summary>Solution</summary>

- Fastest to slowest: current, speed, position (1 mark).
- Tune from the inside out: current first, then speed, then position (1 mark).
- The outer loop treats the inner one as a finished machine that does what it is told. If the inner loop changes later, the outer gains are no longer right (2 marks).

**Revise:** [[robotics/11-robot-control|Robot Control]].

</details>

## Question 4

### (a) A shoulder that starts too high
<!-- q: open id="6f980170" marks="7" -->

The hand of an arm is always a little too high. At reaches of 0.2, 0.4 and 0.6 m the errors in height are 1.1, 1.9 and 3.1 mm. Assume $e = a\,\delta$, and find the joint offset $\delta$ by least squares, in mm per metre and in degrees. (7 marks)

<details><summary>Solution</summary>

| $a$ (m) | $e$ (mm) | $a \times e$ | $a^2$ |
| --: | --: | --: | --: |
| 0.2 | 1.1 | 0.22 | 0.04 |
| 0.4 | 1.9 | 0.76 | 0.16 |
| 0.6 | 3.1 | 1.86 | 0.36 |
| **Sum** | | **2.84** | **0.56** |

The table earns (3 marks).

**What we know:** the two sums. **What we want:** $\delta = ?$

$$\begin{aligned}
\delta &= \dfrac{\sum a\,e}{\sum a^2} &&\text{put the sums in} \\
\delta &= \dfrac{2.84}{0.56} &&\text{divide} \\
\delta &= \mathbf{5.07 \text{ mm per m}}
\end{aligned}$$

This earns (2 marks). A millimetre in a metre is a thousandth of a radian, so this is 0.00507 rad.

$$\begin{aligned}
\delta &= \text{radians} \times 57.3° &&\text{put the value in} \\
\delta &= 0.00507 \times 57.3° &&\text{multiply} \\
\delta &= \mathbf{0.29°}
\end{aligned}$$

This earns (2 marks).

![The three errors against the reach, with the best line through zero.](../../robotics/images/ssg527-m2-fit.svg)

**Revise:** [[robotics/10-kinematic-calibration|Kinematic Calibration]].

</details>

### (b) Using the answer
<!-- q: open id="42ceee2c" marks="4" -->

The shoulder should now go to a true angle of 60°. What must the controller ask for? How would you check that the calibration really helped? (4 marks)

<details><summary>Solution</summary>

**What we know:** the joint really sits 0.29° above what its sensor says. **What we want:** command $= ?$

$$\begin{aligned}
\text{command} &= \text{true angle} - \delta &&\text{put the values in} \\
\text{command} &= 60° - 0.29° &&\text{subtract} \\
\text{command} &= \mathbf{59.71°}
\end{aligned}$$

This earns (2 marks). Then measure the hand in new poses that weren't used for the fit, and compare the error before and after (2 marks).

**Revise:** [[robotics/10-kinematic-calibration|Kinematic Calibration]].

</details>

### (c) Calibration without a laser
<!-- q: open id="d97626f7" marks="4" -->

A small workshop can't buy a laser tracker. Explain how to calibrate the arm with only one fixed hole in the table. (4 marks)

<details><summary>Solution</summary>

- Put the hand into the same hole from many different poses, and write down the joint angles each time (2 marks).
- We may not know where the hole is, but every pose must give the same place. Choose the parameters that make the model's answers agree best (1 mark).
- This is closed-loop calibration (1 mark).

**Revise:** [[robotics/10-kinematic-calibration|Kinematic Calibration]].

</details>

## Question 5

### (a) Reading the equation of motion
<!-- q: open id="71740d74" marks="5" -->

A robot obeys $M(\theta)\ddot\theta + C(\theta, \dot\theta)\dot\theta + g(\theta) + f(\dot\theta) = \tau$. Name the four terms on the left. Which one is left when the arm stands still in the air? (5 marks)

<details><summary>Solution</summary>

- $M\ddot\theta$ is the inertia term (1 mark).
- $C\dot\theta$ is the Coriolis and centrifugal term (1 mark).
- $g$ is gravity (1 mark).
- $f$ is friction (1 mark).
- When the arm stands still, only gravity is left for the motors to carry (1 mark). Friction that sticks may help to hold it.

**Revise:** [[robotics/09-dynamics|Dynamics]].

</details>

### (b) One moment of computed torque
<!-- q: open id="4d360cd2" marks="6" -->

A level joint has $M = 2$ kg·m² and a gravity torque of 10 N·m. The wanted acceleration is 1 rad/s². At this moment the error is 0.05 rad and its rate is 0.1 rad/s, with $K_p = 100$ and $K_v = 20$. Find the motor torque from $\tau = M(\ddot\theta_d + K_v\dot e + K_p e) + g$. (6 marks)

<details><summary>Solution</summary>

**What we know:** $M = 2$, $\ddot\theta_d = 1$, $K_v = 20$, $\dot e = 0.1$, $K_p = 100$, $e = 0.05$, $g = 10$ N·m. **What we want:** $\tau = ?$

$$\begin{aligned}
\tau &= M(\ddot\theta_d + K_v\dot e + K_p e) + g &&\text{put the values in} \\
\tau &= 2(1 + 20 \times 0.1 + 100 \times 0.05) + 10 &&\text{multiply 20 by 0.1} \\
\tau &= 2(1 + 2 + 100 \times 0.05) + 10 &&\text{multiply 100 by 0.05} \\
\tau &= 2(1 + 2 + 5) + 10 &&\text{add 1 and 2} \\
\tau &= 2(3 + 5) + 10 &&\text{add inside the bracket} \\
\tau &= 2 \times 8 + 10 &&\text{multiply} \\
\tau &= 16 + 10 &&\text{add} \\
\tau &= \mathbf{26 \text{ N·m}}
\end{aligned}$$

This earns 2 marks for the values, 2 marks for the bracket and 2 marks for the answer (6 marks).

**Revise:** [[robotics/09-dynamics|Dynamics]].

</details>

### (c) Nobody told the controller
<!-- q: open id="96a51c50" marks="4" -->

The same arm picks up a 3 kg box at 0.6 m from the joint, and nobody updates the model. When the arm is still and level, the feedback gives $M K_p e$. Find the error that is left. (4 marks)

<details><summary>Solution</summary>

**What we know:** $m = 3$ kg, $a = 0.6$ m, $M K_p = 200$ N·m/rad. **What we want:** $e = ?$

$$\begin{aligned}
\tau_{box} &= m g a &&\text{put the values in} \\
\tau_{box} &= 3 \times 9.81 \times 0.6 &&\text{multiply 3 by 9.81} \\
\tau_{box} &= 29.43 \times 0.6 &&\text{multiply} \\
\tau_{box} &= \mathbf{17.66 \text{ N·m}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
M K_p e &= \tau_{box} &&\text{put the values in} \\
200 \times e &= 17.66 &&\text{divide both sides by 200} \\
e &= \mathbf{0.088 \text{ rad}}
\end{aligned}$$

This earns (2 marks). That is about 5°, all from one wrong mass.

**Revise:** [[robotics/09-dynamics|Dynamics]].

</details>

## Question 6

### (a) Adding up the delays
<!-- q: open id="05c93998" marks="6" -->

A robot in a mine is steered from the surface. The camera takes 40 ms, the network takes 60 ms each way, the computer takes 20 ms and the operator takes 200 ms. Find the total delay, and the phase margin when the operator steers at 2 rad/s. Is it comfortable? (6 marks)

<details><summary>Solution</summary>

**What we know:** the delays, and $\omega_c = 2$ rad/s. **What we want:** $\tau = ?$, $PM = ?$

$$\begin{aligned}
\tau &= \text{camera} + \text{network, twice} + \text{computer} + \text{operator} &&\text{put the values in} \\
\tau &= 40 + 120 + 20 + 200 &&\text{add} \\
\tau &= 380 \text{ ms}
\end{aligned}$$

This earns (2 marks). In seconds it is **0.38 s**.

$$\begin{aligned}
PM &= 90° - \omega_c\,\tau \times 57.3° &&\text{put the values in} \\
PM &= 90° - 2 \times 0.38 \times 57.3° &&\text{multiply 2 by 0.38} \\
PM &= 90° - 0.76 \times 57.3° &&\text{multiply} \\
PM &= 90° - 43.5° &&\text{subtract} \\
PM &= \mathbf{46.5°}
\end{aligned}$$

This earns (3 marks). It is just above 45°, so it is comfortable, but there is nothing to spare (1 mark).

**Revise:** [[robotics/12-human-operator-dynamics|Human Operator Dynamics]].

</details>

### (b) Draw the two robots
<!-- q: sketch id="4e8aff1a" marks="5" -->

An operator moves a leader arm, and a follower robot far away copies it and feels the contact. Draw the system as blocks. Show the operator, the leader, the network, the follower and the environment, and label what goes each way. (5 marks)

<details><summary>Solution</summary>

![Five blocks in a row: operator, leader, network, follower and environment. Motion goes from left to right, and force and pictures go back from right to left.](../../robotics/images/ssg527-m2-leader.svg)

**What to check in your drawing:**

- The operator holds the leader (1 mark).
- The network stands between the leader and the follower (1 mark).
- The follower touches the environment (1 mark).
- Motion goes out from the operator to the follower (1 mark).
- Force and pictures come back (1 mark).

**Revise:** [[robotics/12-human-operator-dynamics|Human Operator Dynamics]].

</details>

### (c) Move and wait
<!-- q: open id="3bf1da69" marks="4" -->

An operator must bring the robot 60 cm forward with the total delay of 0.38 s. Each small move is 5 cm and takes 0.5 s, and after it the operator waits for the whole delay. How long does the job take? Why is this slow way still a good one? (4 marks)

<details><summary>Solution</summary>

**What we know:** 60 cm in moves of 5 cm, which is 12 moves; 0.5 s for a move and 0.38 s of waiting. **What we want:** time $= ?$

$$\begin{aligned}
\text{time} &= \text{moves} \times (\text{move} + \text{wait}) &&\text{put the values in} \\
\text{time} &= 12 \times (0.5 + 0.38) &&\text{add} \\
\text{time} &= 12 \times 0.88 &&\text{multiply} \\
\text{time} &= \mathbf{10.6 \text{ s}}
\end{aligned}$$

This earns (3 marks). The operator always acts on a finished result, so the swinging that a delay causes can't begin (1 mark).

**Revise:** [[robotics/12-human-operator-dynamics|Human Operator Dynamics]].

</details>

## About this mock exam

We hold no past paper for SSG 527, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three SSG 527 mocks together touch every topic on the course page. The robots and their numbers are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ssg527_mocks.py`.
