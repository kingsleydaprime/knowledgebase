---
id: ac89b711-6837-4ca4-b1ea-43b4407e64ab
kind: exam
minutes: 120
choose: 4
---

# SSG 527 Mock Exam 3

This paper covers finding a link's weight from its torques, choosing a motor and a gearbox, how people suit themselves to a machine, two lengths by least squares, impedance control and long delays. Sit it closed book, on paper, in one go. You need a calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

Take $g = 9.81$ m/s² and one radian as 57.3°.

## Question 1

### (a) Weighing a link without a scale
<!-- q: open id="74a36abe" marks="6" -->

A link is held still at different angles above the level. The motor torque should be $\tau = p\cos\theta$, where $p = mgc$. At 0° the motor gives 12.2 N·m, and at 60° it gives 5.8 N·m. Find $p$ by least squares. (6 marks)

<details><summary>Solution</summary>

| $\theta$ | $a = \cos\theta$ | $\tau$ (N·m) | $a\,\tau$ | $a^2$ |
| --: | --: | --: | --: | --: |
| 0° | 1 | 12.2 | 12.2 | 1 |
| 60° | 0.5 | 5.8 | 2.9 | 0.25 |
| **Sum** | | | **15.1** | **1.25** |

The table earns (3 marks).

**What we know:** the two sums. **What we want:** $p = ?$

$$\begin{aligned}
p &= \dfrac{\sum a\,\tau}{\sum a^2} &&\text{put the sums in} \\
p &= \dfrac{15.1}{1.25} &&\text{divide} \\
p &= \mathbf{12.08 \text{ N·m}}
\end{aligned}$$

This earns 1 mark for the formula and 2 marks for the answer (3 marks).

**Revise:** [[robotics/09-dynamics|Dynamics]], [[robotics/10-kinematic-calibration|Kinematic Calibration]].

</details>

### (b) Where is the centre?
<!-- q: open id="6a08a5d0" marks="4" -->

The link's mass is 4 kg. How far from the joint is its centre of mass? (4 marks)

<details><summary>Solution</summary>

**What we know:** $p = 12.08$ N·m, $m = 4$ kg. **What we want:** $c = ?$

$$\begin{aligned}
p &= m g c &&\text{put the values in} \\
12.08 &= 4 \times 9.81 \times c &&\text{multiply 4 by 9.81} \\
12.08 &= 39.24 \times c &&\text{divide both sides by 39.24} \\
\mathbf{0.308 \text{ m}} &= c
\end{aligned}$$

This earns 1 mark for the formula, 1 mark for the values and 2 marks for the answer (4 marks).

**Revise:** [[robotics/09-dynamics|Dynamics]].

</details>

### (c) What the test can't tell
<!-- q: open id="dda0f1c5" marks="5" -->

Suppose that the mass was not known. Could this test give $m$ and $c$ separately? What are such combined numbers called? Which other test would you need to find the inertia, and why does this one say nothing about it? (5 marks)

<details><summary>Solution</summary>

- No. Only the product $mc$ appears in the torque, so many pairs of $m$ and $c$ fit equally well (2 marks).
- The combinations that can be found are called base parameters (1 mark).
- To find the inertia, the link must speed up and slow down (1 mark). In this test it stands still, so its acceleration is zero and the inertia needs no torque (1 mark).

**Revise:** [[robotics/09-dynamics|Dynamics]].

</details>

## Question 2

### (a) Choosing a gear ratio
<!-- q: open id="46d25bb2" marks="6" -->

A joint must carry a gravity torque of 30 N·m and also speed up an inertia of 1.5 kg·m² at 4 rad/s². Its motor gives 0.5 N·m, and the gearbox has an efficiency of 90%. Find the torque that the joint needs, and the smallest gear ratio. (6 marks)

<details><summary>Solution</summary>

**What we know:** $\tau_g = 30$ N·m, $J = 1.5$ kg·m², $\alpha = 4$ rad/s², $\tau_m = 0.5$ N·m, $\eta = 0.9$. **What we want:** $\tau = ?$, $N = ?$

$$\begin{aligned}
\tau &= J\alpha + \tau_g &&\text{put the values in} \\
\tau &= 1.5 \times 4 + 30 &&\text{multiply} \\
\tau &= 6 + 30 &&\text{add} \\
\tau &= \mathbf{36 \text{ N·m}}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
\tau_m N \eta &= \tau &&\text{put the values in} \\
0.5 \times N \times 0.9 &= 36 &&\text{multiply 0.5 by 0.9} \\
0.45 \times N &= 36 &&\text{divide both sides by 0.45} \\
N &= \mathbf{80}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[robotics/03-actuators-and-motion|Actuators and Motion]].

</details>

### (b) Is it still fast enough?
<!-- q: open id="90d61bcb" marks="4" -->

The motor runs at 4,000 rev/min. The joint must be able to turn at 120° a second. Does the ratio of 80 allow it? (4 marks)

<details><summary>Solution</summary>

**What we know:** $\omega_m = 4{,}000$ rev/min, $N = 80$. **What we want:** $\omega = ?$

$$\begin{aligned}
\omega &= \dfrac{\omega_m}{N} &&\text{put the values in} \\
\omega &= \dfrac{4000}{80} &&\text{divide} \\
\omega &= 50 \text{ rev/min}
\end{aligned}$$

This earns (2 marks). One turn a minute is 6° a second.

$$\begin{aligned}
\text{degrees a second} &= 6 \times \text{rev/min} &&\text{put the value in} \\
\text{degrees a second} &= 6 \times 50 &&\text{multiply} \\
\text{degrees a second} &= \mathbf{300° \text{ a second}}
\end{aligned}$$

This earns (1 mark). Yes, it is more than twice what is needed (1 mark).

**Revise:** [[robotics/03-actuators-and-motion|Actuators and Motion]].

</details>

### (c) Stepper or servo?
<!-- q: open id="df8554b1" marks="5" -->

A student wants to drive this joint with a stepper motor and no encoder, because it is cheap. Explain what can go wrong. Then give two reasons to choose a brushless motor with an encoder. (5 marks)

<details><summary>Solution</summary>

- The stepper only counts the steps that it was sent. If the load is too heavy, it skips steps, and nothing notices. The arm is then in the wrong place while the controller believes that all is well (2 marks).
- A stepper is weak at high speed, and hot even when it stands still (1 mark).
- A brushless motor with an encoder closes the loop, so an error is seen and corrected (1 mark).
- It also gives smooth torque and more power for its weight, and its torque can be commanded for model-based control (1 mark).

**Revise:** [[robotics/03-actuators-and-motion|Actuators and Motion]].

</details>

## Question 3

### (a) Three machines, one person
<!-- q: open id="d0c12765" marks="6" -->

A joystick can set a machine's place, its speed or its push. For each one, write the machine's transfer function with a gain $K$, and say what the person must do to steer it well. (6 marks)

<details><summary>Solution</summary>

- **Place:** $G = K$ (1 mark). The person smooths, because the machine already jumps to where the stick points (1 mark).
- **Speed:** $G = \dfrac{K}{s}$ (1 mark). The person only reacts to the error, which is the easiest (1 mark).
- **Push:** $G = \dfrac{K}{s^2}$ (1 mark). The person must look ahead all the time and push back early, which is tiring (1 mark).

**Revise:** [[robotics/12-human-operator-dynamics|Human Operator Dynamics]].

</details>

### (b) The same person, a heavier load
<!-- q: open id="5f062d1e" marks="4" -->

With a machine $G = \dfrac{K}{s}$, an operator keeps the crossover frequency at 2.4 rad/s. The machine's gain is 6, and with a load it falls to 3. Find the operator's gain in each case. (4 marks)

<details><summary>Solution</summary>

**What we know:** $\omega_c = 2.4$ rad/s; $K = 6$, then 3. **What we want:** $K_h = ?$ for each

$$\begin{aligned}
\omega_c &= K_h K &&\text{put the values in} \\
2.4 &= K_h \times 6 &&\text{divide both sides by 6} \\
\mathbf{0.4} &= K_h
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\omega_c &= K_h K &&\text{put the values in} \\
2.4 &= K_h \times 3 &&\text{divide both sides by 3} \\
\mathbf{0.8} &= K_h
\end{aligned}$$

This earns (2 marks). The machine became half as strong, so the person pushes twice as hard.

**Revise:** [[robotics/12-human-operator-dynamics|Human Operator Dynamics]].

</details>

### (c) An underwater robot that nobody can drive
<!-- q: open id="9eef9690" marks="5" -->

The joystick of a small underwater robot sets the push of its propellers. Beginners crash it into the wall of a dam. Explain why it is hard to steer. Suggest one change to the control system, and say what the operator then feels. (5 marks)

<details><summary>Solution</summary>

- The push sets the acceleration. When the stick goes back to the middle, the robot goes on moving, so the operator must push backwards early to stop it (2 marks).
- Measure the robot's speed and close a fast speed loop around it (1 mark). The stick now sets the wanted speed (1 mark).
- The operator then steers a machine like $\dfrac{K}{s}$. If they let go of the stick, the robot stops by itself (1 mark).

**Revise:** [[robotics/12-human-operator-dynamics|Human Operator Dynamics]], [[robotics/11-robot-control|Robot Control]].

</details>

## Question 4

### (a) Two lengths from three measurements
<!-- q: open id="4116fdd7" marks="8" -->

An arm has $l_1 = 500$ mm and $l_2 = 400$ mm on its drawing. Stretched out along $x$, the hand is 1.0 mm too far. With the elbow at 90° and the shoulder at 0°, it is 1.8 mm too far along $x$ and 0.5 mm too short along $y$. Find the two corrections by least squares. (8 marks)

<details><summary>Solution</summary>

**What we know:** the three errors are $e_1 = 1.0$, $e_2 = 1.8$ and $e_3 = -0.5$ mm. **What we want:** $\Delta l_1 = ?$, $\Delta l_2 = ?$

The three measurements say:

$$\Delta l_1 + \Delta l_2 = e_1, \qquad \Delta l_1 = e_2, \qquad \Delta l_2 = e_3$$

This earns (2 marks). Add the rows that contain $\Delta l_1$, and then the rows that contain $\Delta l_2$:

$$\begin{aligned}
2\Delta l_1 + \Delta l_2 &= e_1 + e_2 &&\text{put the values in} \\
2\Delta l_1 + \Delta l_2 &= 1.0 + 1.8 &&\text{add} \\
2\Delta l_1 + \Delta l_2 &= 2.8
\end{aligned}$$

$$\begin{aligned}
\Delta l_1 + 2\Delta l_2 &= e_1 + e_3 &&\text{put the values in} \\
\Delta l_1 + 2\Delta l_2 &= 1.0 - 0.5 &&\text{subtract} \\
\Delta l_1 + 2\Delta l_2 &= 0.5
\end{aligned}$$

This earns (2 marks). Double the first one, then take the second one away from it:

$$\begin{aligned}
2\Delta l_1 + \Delta l_2 &= 2.8 &&\text{double every term} \\
4\Delta l_1 + 2\Delta l_2 &= 5.6 &&\text{take the second equation away} \\
3\Delta l_1 &= 5.6 - 0.5 &&\text{subtract} \\
3\Delta l_1 &= 5.1 &&\text{divide both sides by 3} \\
\Delta l_1 &= \mathbf{1.7 \text{ mm}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
2\Delta l_1 + \Delta l_2 &= 2.8 &&\text{put 1.7 in} \\
2(1.7) + \Delta l_2 &= 2.8 &&\text{multiply} \\
3.4 + \Delta l_2 &= 2.8 &&\text{take 3.4 from both sides} \\
\Delta l_2 &= \mathbf{-0.6 \text{ mm}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[robotics/10-kinematic-calibration|Kinematic Calibration]].

</details>

### (b) The new model
<!-- q: open id="c1b15619" marks="3" -->

Write the corrected lengths. Where does the new model put the hand when the arm is stretched out, and how far is that from the measured place? (3 marks)

<details><summary>Solution</summary>

**What we know:** the drawing and the corrections. **What we want:** $l_1 = ?$, $l_2 = ?$, reach $= ?$

The lengths are $l_1 =$ **501.7 mm** and $l_2 =$ **399.4 mm** (1 mark).

$$\begin{aligned}
x &= l_1 + l_2 &&\text{put the values in} \\
x &= 501.7 + 399.4 &&\text{add} \\
x &= \mathbf{901.1 \text{ mm}}
\end{aligned}$$

This earns (1 mark). The measured place was 901.0 mm, so the model is **0.1 mm** away (1 mark).

**Revise:** [[robotics/10-kinematic-calibration|Kinematic Calibration]].

</details>

### (c) What no parameter can fix
<!-- q: open id="9e0d76ed" marks="4" -->

After this calibration the arm is still sometimes 0.8 mm wrong. Name two causes that a better length or offset can't remove, and say what you would do about each. (4 marks)

<details><summary>Solution</summary>

Any two of these, at 2 marks each (4 marks):

- **Backlash.** The hand stops in a different place when it arrives from the other side. Tighten or change the gears, or always arrive from the same side.
- **Bending under a load.** A heavy tool pulls the arm down. Make the arm stiffer, or add the bending to the model.
- **Heat.** The links grow as the motors get warm. Warm the robot up before it works, or measure the temperature and correct for it.

**Revise:** [[robotics/10-kinematic-calibration|Kinematic Calibration]].

</details>

## Question 5

### (a) How deep to aim
<!-- q: open id="821c551e" marks="4" -->

A robot must press a polishing pad on a table top with 15 N. It uses impedance control with a virtual spring of 1,500 N/m. How far below the surface must its target be? (4 marks)

<details><summary>Solution</summary>

**What we know:** $F = 15$ N, $K = 1{,}500$ N/m. **What we want:** $x = ?$

$$\begin{aligned}
F &= K x &&\text{put the values in} \\
15 &= 1500 \times x &&\text{divide both sides by 1500} \\
0.01 \text{ m} &= x
\end{aligned}$$

This earns (3 marks). The target is **10 mm** below the surface. The pad never gets there, and that is how the force is made (1 mark).

![A pad on a table. The target lies ten millimetres below the surface, and a virtual spring pulls the pad towards it.](../../robotics/images/ssg527-m3-pad.svg)

**Revise:** [[robotics/09-dynamics|Dynamics]].

</details>

### (b) Choosing the damper
<!-- q: open id="0cc5eaf5" marks="6" -->

The virtual mass is 15 kg. Find the natural frequency. Then find the virtual damping that brings the pad down without any bounce ($\zeta = 1$). (6 marks)

<details><summary>Solution</summary>

**What we know:** $M = 15$ kg, $K = 1{,}500$ N/m, $\zeta = 1$. **What we want:** $\omega_n = ?$, $B = ?$

$$\begin{aligned}
\omega_n &= \sqrt{\dfrac{K}{M}} &&\text{put the values in} \\
\omega_n &= \sqrt{\dfrac{1500}{15}} &&\text{divide} \\
\omega_n &= \sqrt{100} &&\text{take the square root} \\
\omega_n &= \mathbf{10 \text{ rad/s}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
B &= 2\zeta\sqrt{KM} &&\text{put the values in} \\
B &= 2 \times 1 \times \sqrt{1500 \times 15} &&\text{multiply under the root} \\
B &= 2 \times 1 \times \sqrt{22{,}500} &&\text{take the square root} \\
B &= 2 \times 1 \times 150 &&\text{multiply 2 by 1} \\
B &= 2 \times 150 &&\text{multiply} \\
B &= \mathbf{300 \text{ N·s/m}}
\end{aligned}$$

This earns (4 marks).

**Revise:** [[robotics/09-dynamics|Dynamics]].

</details>

### (c) The arm that can't be soft
<!-- q: open id="4127e9e4" marks="5" -->

A workshop wants the same soft touch from an arm with worm gears and no force sensor. Explain why software alone can't give it. What could they add, and which kind of control would they then use? (5 marks)

<details><summary>Solution</summary>

- A worm gear can't be turned from the outside, so the table can't push the joint back, whatever the software says (2 marks).
- Without a sensor the controller doesn't even know that it is touching something (1 mark).
- They could add a force sensor at the wrist (1 mark) and use admittance control: measure the force, and move the target away when it is too big (1 mark).

**Revise:** [[robotics/09-dynamics|Dynamics]], [[robotics/11-robot-control|Robot Control]].

</details>

## Question 6

### (a) Three margins
<!-- q: sketch id="f8da8331" marks="5" -->

An operator moves a far robot to a new place. Sketch the robot's place against time for a phase margin of 60°, of about 5°, and of about −5°. Label each curve. (5 marks)

<details><summary>Solution</summary>

![Three curves going to the same target. With 60 degrees the robot settles after a small overshoot. With 5 degrees it swings for a long time. With minus 5 degrees each swing is bigger than the last.](../../robotics/images/ssg527-m3-margins.svg)

**What to check in your drawing:**

- All three start at the old place and go towards the same target (1 mark).
- With 60° the robot passes the target a little and settles soon (1 mark).
- With 5° it swings round the target, and the swings die away slowly (1 mark).
- With −5° every swing is bigger than the one before (1 mark).
- The curves are labelled (1 mark).

**Revise:** [[robotics/12-human-operator-dynamics|Human Operator Dynamics]].

</details>

### (b) How gently?
<!-- q: open id="b1a974a8" marks="5" -->

A robot on a ship is steered over a satellite, and the total delay is 0.6 s. What is the highest crossover frequency that still leaves a margin of 30°? (5 marks)

<details><summary>Solution</summary>

**What we know:** $PM = 30°$, $\tau = 0.6$ s. **What we want:** $\omega_c = ?$

$$\begin{aligned}
PM &= 90° - \omega_c\,\tau \times 57.3° &&\text{put the values in} \\
30° &= 90° - \omega_c \times 0.6 \times 57.3° &&\text{multiply 0.6 by 57.3°} \\
30° &= 90° - \omega_c \times 34.38° &&\text{add ω_c × 34.38° to both sides} \\
30° + \omega_c \times 34.38° &= 90° &&\text{take 30° from both sides} \\
\omega_c \times 34.38° &= 60° &&\text{divide both sides by 34.38°} \\
\omega_c &= \mathbf{1.75 \text{ rad/s}}
\end{aligned}$$

This earns 1 mark for the formula, 2 marks for the working and 2 marks for the answer (5 marks).

**Revise:** [[robotics/12-human-operator-dynamics|Human Operator Dynamics]].

</details>

### (c) Feeling the far side
<!-- q: open id="631cd47c" marks="5" -->

The ship's owner wants the operator to feel the forces on the robot's hand. Give two good reasons for it. Then explain what a delay can do to such a system, and suggest one way to keep it safe. (5 marks)

<details><summary>Solution</summary>

- The operator can feel a contact that the camera can't show (1 mark).
- They push less hard, so fewer things are broken (1 mark).
- The force comes back late, so it can push the hand at the wrong moment. The hand and the robot then feed each other, and both begin to shake (2 marks).
- Add damping, turn the force down, or show it on the screen instead of sending it to the hand (1 mark).

**Revise:** [[robotics/12-human-operator-dynamics|Human Operator Dynamics]].

</details>

## About this mock exam

We hold no past paper for SSG 527, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three SSG 527 mocks together touch every topic on the course page. The robots and their numbers are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ssg527_mocks.py`.
