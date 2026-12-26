---
id: af42196c-09a3-4752-b949-14b1cf4deb99
kind: exam
minutes: 120
choose: 4
---

# LAG-SSG 556 Mock Exam 1

This paper covers the forces in the human arm, depth and place from a camera, keeping people safe, the Lagrangian of one link, moving a joint smoothly, and the motor and mass of an arm. Sit it closed book, on paper, in one go. You need a calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

Take $g = 9.81$ m/s².

## Question 1

### (a) A mechanic and a car battery
<!-- q: open id="a7eb174e" marks="6" -->

A mechanic holds one side of a car battery with a level forearm. The load on the hand is 80 N, at 0.32 m from the elbow. The forearm and hand weigh 16 N, and their centre is 0.15 m from the elbow. The biceps pulls straight up at 0.04 m. Find the force in the biceps, and the force in the elbow joint. (6 marks)

<details><summary>Solution</summary>

**What we know:** $W_1 = 16$ N at 0.15 m, $W_2 = 80$ N at 0.32 m, $d = 0.04$ m. **What we want:** $F = ?$, $R = ?$

$$\begin{aligned}
F d &= W_1 a_1 + W_2 a_2 &&\text{put the values in} \\
F \times 0.04 &= 16 \times 0.15 + 80 \times 0.32 &&\text{multiply the first pair} \\
F \times 0.04 &= 2.4 + 80 \times 0.32 &&\text{multiply the second pair} \\
F \times 0.04 &= 2.4 + 25.6 &&\text{add} \\
F \times 0.04 &= 28 &&\text{divide both sides by 0.04} \\
F &= \mathbf{700 \text{ N}}
\end{aligned}$$

This earns (4 marks).

$$\begin{aligned}
F &= R + W_1 + W_2 &&\text{put the values in} \\
700 &= R + 16 + 80 &&\text{add the weights} \\
700 &= R + 96 &&\text{take 96 from both sides} \\
\mathbf{604 \text{ N}} &= R
\end{aligned}$$

This earns (2 marks).

**Revise:** [[biomechanics/08-the-human-arm|The Human Arm]].

</details>

### (b) Closing a tight box
<!-- q: sketch id="615a6bcf" marks="5" -->

He presses the lid of a box down with his hand, with the forearm level. Draw the forearm alone, with every force on it: the triceps, the weight of the forearm, the push of the lid and the force at the elbow. Say why the biceps can't do this job. (5 marks)

<details><summary>Solution</summary>

![The level forearm pressing on a lid. The triceps pulls up behind the elbow, the lid pushes the hand up, the forearm's weight acts down in the middle, and the humerus presses down at the elbow.](../../robotics/images/c556-m1-lid.svg)

**What to check in your drawing:**

- The triceps pulls **up**, a little behind the elbow (1 mark).
- The lid pushes the hand **up**, at the far end (1 mark).
- The weight acts down, between the elbow and the hand (1 mark).
- The humerus presses **down** at the elbow (1 mark).

The biceps is in front of the elbow and can only pull, so it can only turn the hand up. A muscle can't push (1 mark).

**Revise:** [[biomechanics/08-the-human-arm|The Human Arm]].

</details>

### (c) Counting freedoms
<!-- q: open id="c785efc1" marks="4" -->

List the degrees of freedom of the human arm, joint by joint, without the fingers. What does the spare one let you do, and why would an engineer pay for it in a robot? (4 marks)

<details><summary>Solution</summary>

- Shoulder 3, elbow 1, forearm 1 and wrist 2, which makes 7 (2 marks).
- The hand needs only 6 to be anywhere, turned in any way. The spare one lets the elbow move while the hand stays still (1 mark).
- A robot with a spare joint can reach round an obstacle, or keep away from a person or from a bad pose, without stopping its work (1 mark).

**Revise:** [[biomechanics/08-the-human-arm|The Human Arm]].

</details>

## Question 2

### (a) A tomato on a tray
<!-- q: open id="b2210a0e" marks="5" -->

A camera looks straight down at a tray 0.4 m below it. Its focal length is 900 pixels, and its middle pixel is $u_0 = 640$. A tomato appears at $u = 820$. How far is it from the camera's middle line, in centimetres, and to which side? Why must the depth be known? (5 marks)

<details><summary>Solution</summary>

**What we know:** $f = 900$, $u_0 = 640$, $u = 820$, $Z = 0.4$ m. **What we want:** $X = ?$

$$\begin{aligned}
u &= u_0 + \dfrac{f X}{Z} &&\text{put the values in} \\
820 &= 640 + \dfrac{900 X}{0.4} &&\text{take 640 from both sides} \\
180 &= \dfrac{900 X}{0.4} &&\text{multiply both sides by 0.4} \\
72 &= 900 X &&\text{divide both sides by 900} \\
\mathbf{0.08 \text{ m}} &= X
\end{aligned}$$

This earns (3 marks). It is **8 cm to the right** (1 mark). One pixel gives only a direction. A thing twice as far away, and twice as far to the side, falls on the same pixel (1 mark).

**Revise:** [[robotics/21-robot-vision-and-visual-servoing|Robot Vision and Visual Servoing]].

</details>

### (b) Two eyes on a drone
<!-- q: open id="7be1a9d8" marks="5" -->

A drone has two cameras 0.12 m apart, each with a focal length of 700 pixels. A mast is at $u = 512$ in the left picture and at $u = 498$ in the right one. How far away is the mast? If the jump were read one pixel too small, what distance would the drone believe? (5 marks)

<details><summary>Solution</summary>

**What we know:** $f = 700$, $B = 0.12$ m, $u_{\text{left}} = 512$, $u_{\text{right}} = 498$. **What we want:** $Z = ?$, and $Z$ for a jump one pixel smaller $= ?$

$$\begin{aligned}
d &= u_{\text{left}} - u_{\text{right}} &&\text{put the values in} \\
d &= 512 - 498 &&\text{subtract} \\
d &= \mathbf{14 \text{ pixels}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
Z &= \dfrac{f B}{d} &&\text{put the values in} \\
Z &= \dfrac{700 \times 0.12}{14} &&\text{multiply on top} \\
Z &= \dfrac{84}{14} &&\text{divide} \\
Z &= \mathbf{6 \text{ m}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
Z &= \dfrac{f B}{d} &&\text{put 13 in for the jump} \\
Z &= \dfrac{84}{13} &&\text{divide} \\
Z &= \mathbf{6.46 \text{ m}}
\end{aligned}$$

This earns (1 mark). One pixel costs almost half a metre at this distance, so the drone should keep a good margin (1 mark).

**Revise:** [[robotics/21-robot-vision-and-visual-servoing|Robot Vision and Visual Servoing]].

</details>

### (c) Two kinds of error
<!-- q: open id="09e66ae8" marks="5" -->

Compare position-based and image-based visual servoing: what each one makes zero, one strength of each and one weakness of each. (5 marks)

<details><summary>Solution</summary>

- Position-based servoing makes an error in metres zero, and image-based servoing makes an error in pixels zero (1 mark).
- Position-based: the hand moves in a straight and predictable way (1 mark), but a bad calibration puts it in a wrong place (1 mark).
- Image-based: it arrives even with a poor calibration (1 mark), but the hand can take a strange path, or lose the target from the picture (1 mark).

**Revise:** [[robotics/21-robot-vision-and-visual-servoing|Robot Vision and Visual Servoing]].

</details>

## Question 3

### (a) A robot in a hospital corridor
<!-- q: open id="095bec4c" marks="6" -->

A robot arm on a trolley works in a corridor. People walk at 1.6 m/s. The scanner needs 0.2 s to notice someone, and the arm needs 0.25 s to stop. The arm moves at 0.6 m/s, brakes over 0.09 m, and 0.15 m is added as extra. Find the protective separation distance. Which part is the biggest, and what would you improve first? (6 marks)

<details><summary>Solution</summary>

**What we know:** $v_h = 1.6$ m/s, $T_r = 0.2$ s, $T_s = 0.25$ s, $v_r = 0.6$ m/s, $B = 0.09$ m, $C = 0.15$ m. **What we want:** $S = ?$

$$\begin{aligned}
S &= v_h\,(T_r + T_s) + v_r T_r + B + C &&\text{put the values in} \\
S &= 1.6 \times (0.2 + 0.25) + 0.6 \times 0.2 + 0.09 + 0.15 &&\text{add in the bracket} \\
S &= 1.6 \times 0.45 + 0.6 \times 0.2 + 0.09 + 0.15 &&\text{multiply the first pair} \\
S &= 0.72 + 0.6 \times 0.2 + 0.09 + 0.15 &&\text{multiply the second pair} \\
S &= 0.72 + 0.12 + 0.09 + 0.15 &&\text{add} \\
S &= \mathbf{1.08 \text{ m}}
\end{aligned}$$

This earns (4 marks). The walk of the person, 0.72 m, is the biggest (1 mark). We can't slow people down, so shorten the time: a scanner that notices sooner helps twice, because $T_r$ is in two of the parts (1 mark).

**Revise:** [[robotics/25-human-robot-interaction|Human-Robot Interaction]].

</details>

### (b) Two hands on one forklift
<!-- q: open id="be855272" marks="5" -->

A forklift driver steers 15° to the right, and the safety computer wants 35° to the right, to miss a rack. The driver's share is 0.7. Find the steering angle. Another time the driver steers 25° to the left and the computer 25° to the right, round the same post, with equal shares. What happens, and what should the computer do instead? (5 marks)

<details><summary>Solution</summary>

**What we know:** $\alpha = 0.7$, $u_h = 15°$, $u_r = 35°$, with right as positive. **What we want:** $u = ?$

$$\begin{aligned}
u &= \alpha\,u_h + (1 - \alpha)\,u_r &&\text{put the values in} \\
u &= 0.7 \times 15° + (1 - 0.7) \times 35° &&\text{subtract in the bracket} \\
u &= 0.7 \times 15° + 0.3 \times 35° &&\text{multiply the first pair} \\
u &= 10.5° + 0.3 \times 35° &&\text{multiply the second pair} \\
u &= 10.5° + 10.5° &&\text{add} \\
u &= \mathbf{21°}
\end{aligned}$$

This earns (3 marks). In the second case the two cancel, and the forklift drives straight into the post (1 mark). The computer must first see that the driver is going left, and then plan its help on that side (1 mark).

**Revise:** [[robotics/25-human-robot-interaction|Human-Robot Interaction]].

</details>

### (c) How close should they work?
<!-- q: open id="d02c79ef" marks="4" -->

Name the level of working together in each case: (i) a robot carries boxes past people who are typing, (ii) a robot holds a door panel while a worker screws it on, (iii) a robot lays a tile and a worker picks it up afterwards. Which one needs the most from the robot, and why? (4 marks)

<details><summary>Solution</summary>

- (i) Coexistence (1 mark). (ii) Collaboration (1 mark). (iii) Cooperation (1 mark).
- Case (ii), because they touch the same piece at the same time. The robot must limit its force and follow what the worker does (1 mark).

**Revise:** [[robotics/25-human-robot-interaction|Human-Robot Interaction]].

</details>

## Question 4

### (a) The Lagrangian of one link
<!-- q: open id="5cc1388e" marks="7" -->

A robot link is a light rod of length $l$ with a mass $m$ at its end. It turns in an upright plane, and $\theta$ is measured up from the level. Write its kinetic and potential energy. Then use the Euler–Lagrange equation to find the joint torque $\tau$. (7 marks)

<details><summary>Solution</summary>

![A light rod at an angle theta above the level, with a mass m at its end at a height of l sine theta. The motor torque turns it about the joint.](../../robotics/images/c556-m1-link.svg)

**What we know:** the mass moves on a circle at a speed $l\dot\theta$, and its height is $l\sin\theta$. **What we want:** $\tau = ?$

The energies are $T = \f12 m l^2\dot\theta^2$ and $V = m g l\sin\theta$ (2 marks). The Lagrangian is their difference:

$$\begin{aligned}
L &= T - V &&\text{put the energies in} \\
L &= \f12 m l^2\dot\theta^2 - m g l\sin\theta
\end{aligned}$$

This earns (1 mark). The two derivatives that we need are

$$\dfrac{\partial L}{\partial\dot\theta} = m l^2\dot\theta, \qquad \dfrac{\partial L}{\partial\theta} = -m g l\cos\theta$$

This earns (2 marks).

$$\begin{aligned}
\tau &= \dfrac{d}{dt}\dfrac{\partial L}{\partial\dot\theta} - \dfrac{\partial L}{\partial\theta} &&\text{put the two derivatives in} \\
\tau &= \dfrac{d}{dt}\left(m l^2\dot\theta\right) - (-m g l\cos\theta) &&\text{differentiate with time} \\
\tau &= m l^2\ddot\theta - (-m g l\cos\theta) &&\text{open the bracket} \\
\tau &= \mathbf{m l^2\ddot\theta + m g l\cos\theta}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[robotics/09-dynamics|Dynamics]].

</details>

### (b) The torque at one moment
<!-- q: open id="81120d71" marks="4" -->

For that link, $m = 2$ kg and $l = 0.5$ m. At 60° above the level it speeds up at 4 rad/s². Find the torque from $\tau = m l^2\ddot\theta + m g l\cos\theta$. (4 marks)

<details><summary>Solution</summary>

**What we know:** $m = 2$ kg, $l = 0.5$ m, $\theta = 60°$, $\ddot\theta = 4$ rad/s². **What we want:** $\tau = ?$

$$\begin{aligned}
\tau &= m l^2\ddot\theta + m g l\cos\theta &&\text{put the values in} \\
\tau &= 2 \times 0.5^2 \times 4 + 2 \times 9.81 \times 0.5 \times \cos 60° &&\text{use cos 60° = 0.5} \\
\tau &= 2 \times 0.5^2 \times 4 + 2 \times 9.81 \times 0.5 \times 0.5 &&\text{square 0.5} \\
\tau &= 2 \times 0.25 \times 4 + 2 \times 9.81 \times 0.5 \times 0.5 &&\text{multiply 2 by 0.25} \\
\tau &= 0.5 \times 4 + 2 \times 9.81 \times 0.5 \times 0.5 &&\text{multiply 0.5 by 4} \\
\tau &= 2 + 2 \times 9.81 \times 0.5 \times 0.5 &&\text{multiply 2 by 9.81} \\
\tau &= 2 + 19.62 \times 0.5 \times 0.5 &&\text{multiply 19.62 by 0.5} \\
\tau &= 2 + 9.81 \times 0.5 &&\text{multiply 9.81 by 0.5} \\
\tau &= 2 + 4.905 &&\text{add} \\
\tau &= \mathbf{6.9 \text{ N·m}}
\end{aligned}$$

This earns 1 mark for the inertia term, 1 mark for the gravity term and 2 marks for the answer with its unit (4 marks).

**Revise:** [[robotics/09-dynamics|Dynamics]].

</details>

### (c) Which method, and when?
<!-- q: open id="c4acdf96" marks="4" -->

There are two ways to get the equation of motion of a robot: Lagrange and Newton–Euler. Describe each one in a sentence. Which would you put inside a controller that runs 1,000 times a second, and which would you use to study the robot on paper? (4 marks)

<details><summary>Solution</summary>

- Lagrange: write the kinetic and the potential energy of the whole arm, and differentiate (1 mark).
- Newton–Euler: go link by link, passing the motion outwards and then the forces inwards (1 mark).
- In the controller, use Newton–Euler, because its work grows only in step with the number of joints (1 mark).
- On paper, use Lagrange, because it needs no forces inside the joints, and the inertia, speed and gravity terms come out clearly (1 mark).

**Revise:** [[robotics/09-dynamics|Dynamics]].

</details>

## Question 5

### (a) Speed up, cruise, slow down
<!-- q: open id="1971f78d" marks="6" -->

A joint must turn 90°. It may reach 60° a second, and it speeds up and slows down at 120° a second, every second. How long does the whole move take? (6 marks)

<details><summary>Solution</summary>

**What we know:** angle 90°, $\omega = 60$ °/s, $\alpha = 120$ °/s². **What we want:** total time $t = ?$

**Speeding up:**

$$\begin{aligned}
t_a &= \dfrac{\omega}{\alpha} &&\text{put the values in} \\
t_a &= \dfrac{60}{120} &&\text{divide} \\
t_a &= \mathbf{0.5 \text{ s}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\theta_a &= \f12\omega t_a &&\text{put the values in} \\
\theta_a &= \f12 \times 60 \times 0.5 &&\text{multiply 60 by 0.5} \\
\theta_a &= \f12 \times 30 &&\text{multiply} \\
\theta_a &= \mathbf{15°}
\end{aligned}$$

This earns (1 mark). Slowing down takes the same time and the same angle.

**Cruising:**

$$\begin{aligned}
\theta_c &= \text{whole} - 2\theta_a &&\text{put the values in} \\
\theta_c &= 90° - 2 \times 15° &&\text{multiply} \\
\theta_c &= 90° - 30° &&\text{subtract} \\
\theta_c &= \mathbf{60°}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
t_c &= \dfrac{\theta_c}{\omega} &&\text{put the values in} \\
t_c &= \dfrac{60}{60} &&\text{divide} \\
t_c &= \mathbf{1 \text{ s}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
t &= t_a + t_c + t_a &&\text{put the values in} \\
t &= 0.5 + 1 + 0.5 &&\text{add} \\
t &= \mathbf{2 \text{ s}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[robotics/11-robot-control|Robot Control]].

</details>

### (b) Draw the speed
<!-- q: sketch id="62c63dfb" marks="4" -->

A joint speeds up for 0.5 s to 60° a second, cruises for 1 s, and slows down for 0.5 s. Sketch its speed against time, with the numbers on both axes. What does the area under the graph give? (4 marks)

<details><summary>Solution</summary>

![Speed against time. It rises in a straight line to 60 degrees a second at 0.5 seconds, stays level until 1.5 seconds, and falls to zero at 2 seconds.](../../robotics/images/c556-m1-speed.svg)

**What to check in your drawing:**

- It rises in a straight line from 0 to 60 °/s at 0.5 s (1 mark).
- It is level from 0.5 s to 1.5 s (1 mark).
- It falls to 0 at 2 s, as steeply as it rose (1 mark).

The area is the angle that the joint has turned, 90° (1 mark).

**Revise:** [[robotics/11-robot-control|Robot Control]].

</details>

### (c) A path is not a trajectory
<!-- q: open id="10a07929" marks="5" -->

What is the difference between a path and a trajectory? A student sends a joint straight from 0° to 90° as one step. Say what is wrong with that. Then explain what feedforward adds when the joint follows a smooth trajectory. (5 marks)

<details><summary>Solution</summary>

- A path is only the places that the robot passes through. A trajectory also says when it is at each one (2 marks).
- A step asks for an endless speed. The motor gives all it has, and the movement is not what anybody planned; it can also shake the arm (1 mark).
- Feedback waits for an error before it acts, so the joint is always a little behind (1 mark).
- Feedforward uses the planned speed and acceleration to work out the motor's torque before any error appears, and the feedback only corrects what is left (1 mark).

**Revise:** [[robotics/11-robot-control|Robot Control]] and [[robotics/13-motion-planning|Motion Planning]].

</details>

## Question 6

### (a) The centre and the inertia of an arm
<!-- q: open id="b171ee34" marks="6" -->

A straight, level arm can be seen as three small masses: 3 kg at 0.1 m from the shoulder, 2 kg at 0.4 m, and a 1 kg gripper at 0.7 m. Find the distance of the centre of mass from the shoulder, and the inertia about the shoulder. Which mass gives most of the inertia? (6 marks)

<details><summary>Solution</summary>

**What we know:** masses 3, 2 and 1 kg at 0.1, 0.4 and 0.7 m. **What we want:** $c = ?$, $J = ?$

$$\begin{aligned}
c &= \dfrac{\sum m r}{\sum m} &&\text{put the values in} \\
c &= \dfrac{3 \times 0.1 + 2 \times 0.4 + 1 \times 0.7}{3 + 2 + 1} &&\text{multiply 3 by 0.1} \\
c &= \dfrac{0.3 + 2 \times 0.4 + 1 \times 0.7}{3 + 2 + 1} &&\text{multiply 2 by 0.4} \\
c &= \dfrac{0.3 + 0.8 + 1 \times 0.7}{3 + 2 + 1} &&\text{multiply 1 by 0.7} \\
c &= \dfrac{0.3 + 0.8 + 0.7}{3 + 2 + 1} &&\text{add 0.8} \\
c &= \dfrac{1.1 + 0.7}{3 + 2 + 1} &&\text{add} \\
c &= \dfrac{1.8}{3 + 2 + 1} &&\text{add 2} \\
c &= \dfrac{1.8}{5 + 1} &&\text{add} \\
c &= \dfrac{1.8}{6} &&\text{divide} \\
c &= \mathbf{0.3 \text{ m}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
J &= \sum m r^2 &&\text{put the values in} \\
J &= 3 \times 0.1^2 + 2 \times 0.4^2 + 1 \times 0.7^2 &&\text{square 0.1} \\
J &= 3 \times 0.01 + 2 \times 0.4^2 + 1 \times 0.7^2 &&\text{square 0.4} \\
J &= 3 \times 0.01 + 2 \times 0.16 + 1 \times 0.7^2 &&\text{square 0.7} \\
J &= 3 \times 0.01 + 2 \times 0.16 + 1 \times 0.49 &&\text{multiply 3 by 0.01} \\
J &= 0.03 + 2 \times 0.16 + 1 \times 0.49 &&\text{multiply 2 by 0.16} \\
J &= 0.03 + 0.32 + 1 \times 0.49 &&\text{multiply 1 by 0.49} \\
J &= 0.03 + 0.32 + 0.49 &&\text{add 0.32} \\
J &= 0.35 + 0.49 &&\text{add} \\
J &= \mathbf{0.84 \text{ kg·m}^2}
\end{aligned}$$

This earns (3 marks). The gripper gives 0.49, more than half, though it is the lightest. The distance is squared, so designers keep the hand light and put heavy motors near the shoulder (1 mark).

**Revise:** [[robotics/09-dynamics|Dynamics]].

</details>

### (b) How much current?
<!-- q: open id="1ac443e4" marks="5" -->

At rest, the shoulder of an arm must hold 17.7 N·m. Its motor has a torque constant of $K_t = 0.06$ N·m/A and works through a 100:1 gearbox with an efficiency of 75%. Find the torque at the motor and the current. (5 marks)

<details><summary>Solution</summary>

**What we know:** $\tau = 17.7$ N·m, $N = 100$, $\eta = 0.75$, $K_t = 0.06$ N·m/A. **What we want:** $\tau_m = ?$, $i = ?$

$$\begin{aligned}
\tau &= \tau_m N \eta &&\text{put the values in} \\
17.7 &= \tau_m \times 100 \times 0.75 &&\text{multiply 100 by 0.75} \\
17.7 &= \tau_m \times 75 &&\text{divide both sides by 75} \\
\mathbf{0.236 \text{ N·m}} &= \tau_m
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
\tau_m &= K_t i &&\text{put the values in} \\
0.236 &= 0.06 \times i &&\text{divide both sides by 0.06} \\
\mathbf{3.93 \text{ A}} &= i
\end{aligned}$$

This earns (2 marks).

**Revise:** [[robotics/03-actuators-and-motion|Actuators and Motion]].

</details>

### (c) One arm or many legs?
<!-- q: open id="1902eb09" marks="4" -->

A hospital wants two robots. One hands tools to a surgeon across a wide table. The other holds a patient's head still to a tenth of a millimetre during an operation. Choose a serial or a parallel build for each, with two reasons for each choice. (4 marks)

<details><summary>Solution</summary>

- Tools: serial. It reaches far and over things (1 mark), and it folds away when it isn't needed or can be given a new job with a new gripper (1 mark).
- Head: parallel. Its legs share the load, so it is very stiff (1 mark), and the errors of its joints don't add up along a chain (1 mark).

**Revise:** [[mechatronics/29-serial-and-parallel-manipulators|Serial and Parallel Manipulators]].

</details>

## About this mock exam

We hold no past paper for LAG-SSG 556, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three LAG-SSG 556 mocks together touch every topic on the course page. The people, the robots and their numbers are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ccmas556_mocks.py`.
