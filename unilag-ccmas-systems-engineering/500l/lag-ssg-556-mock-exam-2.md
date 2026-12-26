---
id: 8989d4b4-cb2f-4d74-a677-a7be030e5183
kind: exam
minutes: 120
choose: 4
---

# LAG-SSG 556 Mock Exam 2

This paper covers finding a link's true length and a load's mass, seeing and following a target, the force of a knock and of a wall that isn't there, the strength and reach of an arm, following a moving target, and planning a path. Sit it closed book, on paper, in one go. You need a calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

Take $g = 9.81$ m/s².

## Question 1

### (a) A forearm from another factory
<!-- q: open id="c8aea9ec" marks="7" -->

The forearm of a robot was replaced, and it isn't quite 320 mm long any more. The error of the hand is $e = a\,\Delta$, where $\Delta$ is the change in length and $a$ is the cosine of the forearm's angle. Find $\Delta$ by least squares, and the new length. (7 marks)

| Pose | $a$ | Error $e$ (mm) |
| :-- | --: | --: |
| 1 | 1.0 | 2.1 |
| 2 | 0.8 | 1.5 |
| 3 | 0.6 | 1.3 |

<details><summary>Solution</summary>

**What we know:** three values of $a$ and of $e$; drawing 320 mm. **What we want:** $\Delta = ?$

$$\begin{aligned}
\sum a\,e &= a_1 e_1 + a_2 e_2 + a_3 e_3 &&\text{put the values in} \\
\sum a\,e &= 1 \times 2.1 + 0.8 \times 1.5 + 0.6 \times 1.3 &&\text{multiply 1 by 2.1} \\
\sum a\,e &= 2.1 + 0.8 \times 1.5 + 0.6 \times 1.3 &&\text{multiply 0.8 by 1.5} \\
\sum a\,e &= 2.1 + 1.2 + 0.6 \times 1.3 &&\text{multiply 0.6 by 1.3} \\
\sum a\,e &= 2.1 + 1.2 + 0.78 &&\text{add 1.2} \\
\sum a\,e &= 3.3 + 0.78 &&\text{add} \\
\sum a\,e &= \mathbf{4.08}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\sum a^2 &= a_1^2 + a_2^2 + a_3^2 &&\text{put the values in} \\
\sum a^2 &= 1^2 + 0.8^2 + 0.6^2 &&\text{square 1} \\
\sum a^2 &= 1 + 0.8^2 + 0.6^2 &&\text{square 0.8} \\
\sum a^2 &= 1 + 0.64 + 0.6^2 &&\text{square 0.6} \\
\sum a^2 &= 1 + 0.64 + 0.36 &&\text{add 0.64} \\
\sum a^2 &= 1.64 + 0.36 &&\text{add} \\
\sum a^2 &= \mathbf{2}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\Delta &= \dfrac{\sum a\,e}{\sum a^2} &&\text{put the sums in} \\
\Delta &= \dfrac{4.08}{2} &&\text{divide} \\
\Delta &= \mathbf{2.04 \text{ mm}}
\end{aligned}$$

This earns (2 marks). The forearm is $320 + 2.04$, which is **322.04 mm** (1 mark).

**Revise:** [[robotics/10-kinematic-calibration|Kinematic Calibration]].

</details>

### (b) The wrong three poses
<!-- q: open id="ab32e209" marks="3" -->

A student measures the same error with the forearm pointing almost straight up in every pose, so $a$ is nearly 0 each time. Explain what goes wrong with the answer, and what to do instead. (3 marks)

<details><summary>Solution</summary>

- With $a$ near 0, the change in length hardly shows in the measurement (1 mark). $\sum a^2$ is almost zero, and dividing by it turns a little noise into a huge $\Delta$ (1 mark).
- Choose poses in which the forearm points along the direction that is measured, or measure the height as well (1 mark).

**Revise:** [[robotics/10-kinematic-calibration|Kinematic Calibration]].

</details>

### (c) Weighing with a motor
<!-- q: open id="f48e1522" marks="5" -->

An arm is held level, and its shoulder motor gives 14.2 N·m. It picks up a parcel at 0.4 m from the shoulder, and then it needs 20.1 N·m to stay level. Find the mass of the parcel. Why does the arm's own weight not matter? (5 marks)

<details><summary>Solution</summary>

**What we know:** $\tau_1 = 14.2$ N·m, $\tau_2 = 20.1$ N·m, $r = 0.4$ m. **What we want:** $m = ?$

$$\begin{aligned}
\tau_2 - \tau_1 &= m g r &&\text{put the values in} \\
20.1 - 14.2 &= m \times 9.81 \times 0.4 &&\text{subtract on the left} \\
5.9 &= m \times 9.81 \times 0.4 &&\text{multiply 9.81 by 0.4} \\
5.9 &= m \times 3.924 &&\text{divide both sides by 3.924} \\
\mathbf{1.5 \text{ kg}} &= m
\end{aligned}$$

This earns (4 marks). The arm's weight gives the same torque before and after, so it goes away when we subtract (1 mark).

**Revise:** [[robotics/09-dynamics|Dynamics]].

</details>

## Question 2

### (a) The middle of a bottle cap
<!-- q: open id="9c65122e" marks="6" -->

![A grid of pixels, 8 columns by 5 rows, numbered from 0. Lit pixels: row 1 has columns 2 and 3, row 2 has 2, 3 and 4, row 3 has 3, 4 and 5, and one pixel stands alone at row 0, column 7.](../../robotics/images/c556-m2-blob.svg)

After thresholding, the lit pixels are: in row 1, columns 2 and 3; in row 2, columns 2, 3 and 4; in row 3, columns 3, 4 and 5; and in row 0, column 7. What would you do with the last one, and why? Then find the middle of the cap. (6 marks)

<details><summary>Solution</summary>

The pixel at column 7 touches no other. It is a group of one, so it is noise. Throw it away (2 marks).

**What we know:** 8 lit pixels in one group. **What we want:** $\bar u = ?$, $\bar v = ?$

$$\begin{aligned}
\bar u &= \dfrac{\sum u}{n} &&\text{put the values in} \\
\bar u &= \dfrac{2 + 3 + 2 + 3 + 4 + 3 + 4 + 5}{8} &&\text{add on top} \\
\bar u &= \dfrac{26}{8} &&\text{divide} \\
\bar u &= \mathbf{3.25}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\bar v &= \dfrac{\sum v}{n} &&\text{put the values in} \\
\bar v &= \dfrac{1 + 1 + 2 + 2 + 2 + 3 + 3 + 3}{8} &&\text{add on top} \\
\bar v &= \dfrac{17}{8} &&\text{divide} \\
\bar v &= \mathbf{2.125}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[robotics/21-robot-vision-and-visual-servoing|Robot Vision and Visual Servoing]].

</details>

### (b) Following the cap
<!-- q: open id="44fc8b13" marks="5" -->

A camera on a robot's hand has $f = 600$ pixels and is 0.8 m above the belt. The cap is at $u = 150$, and it should be at $u^* = 300$. With $\lambda = 1.5$ per second, find the speed of the hand, and say which way it goes. A new picture comes every 0.2 s. What is the error after two pictures? (5 marks)

<details><summary>Solution</summary>

**What we know:** $u = 150$, $u^* = 300$, $f = 600$, $Z = 0.8$ m, $\lambda = 1.5$ per second, $T = 0.2$ s. **What we want:** $v_x = ?$, $e_2 = ?$

$$\begin{aligned}
e &= u - u^* &&\text{put the values in} \\
e &= 150 - 300 &&\text{subtract} \\
e &= -150 \text{ pixels}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
v_x &= \lambda\,\dfrac{Z}{f}\,e &&\text{put the values in} \\
v_x &= 1.5 \times \dfrac{0.8}{600} \times (-150) &&\text{multiply 1.5 by 0.8} \\
v_x &= \dfrac{1.2}{600} \times (-150) &&\text{divide} \\
v_x &= 0.002 \times (-150) &&\text{multiply} \\
v_x &= \mathbf{-0.3 \text{ m/s}}
\end{aligned}$$

This earns (2 marks). The minus sign means that the hand goes to the left.

$$\begin{aligned}
e_{\text{next}} &= (1 - \lambda T)\,e &&\text{put the values in} \\
e_1 &= (1 - 1.5 \times 0.2) \times (-150) &&\text{multiply in the bracket} \\
e_1 &= (1 - 0.3) \times (-150) &&\text{subtract in the bracket} \\
e_1 &= 0.7 \times (-150) &&\text{multiply} \\
e_1 &= -105 &&\text{multiply by 0.7 again} \\
e_2 &= \mathbf{-73.5 \text{ pixels}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[robotics/21-robot-vision-and-visual-servoing|Robot Vision and Visual Servoing]].

</details>

### (c) A bigger picture, a worse robot
<!-- q: open id="d5392f31" marks="4" -->

The engineer buys a camera with nine times as many pixels. Each picture is sharper, but now it takes 0.4 s to work through. The hand starts to swing from side to side. Explain why, and give two cures. (4 marks)

<details><summary>Solution</summary>

- The robot now acts on an old picture. It goes on moving after it has already arrived, because the picture hasn't told it yet (2 marks).
- Lower the gain $\lambda$ (1 mark).
- Make the picture arrive earlier: use fewer pixels, look only at the part near the cap, or use a faster computer (1 mark).

**Revise:** [[robotics/21-robot-vision-and-visual-servoing|Robot Vision and Visual Servoing]].

</details>

## Question 3

### (a) A bump on the forearm
<!-- q: open id="2521d49f" marks="6" -->

The moving part of a robot has a mass of 4 kg. It may bump a worker's forearm, which has a mass of 2 kg and a stiffness of 40,000 N/m. The force must stay under 160 N. Find the reduced mass. Then find the force of a bump at 0.5 m/s, and say if it is allowed. (6 marks)

<details><summary>Solution</summary>

**What we know:** $m_r = 4$ kg, $m_h = 2$ kg, $k = 40{,}000$ N/m, $v = 0.5$ m/s. **What we want:** $\mu = ?$, $F = ?$

$$\begin{aligned}
\mu &= \dfrac{m_h m_r}{m_h + m_r} &&\text{put the values in} \\
\mu &= \dfrac{2 \times 4}{2 + 4} &&\text{multiply} \\
\mu &= \dfrac{8}{2 + 4} &&\text{add} \\
\mu &= \dfrac{8}{6} &&\text{divide} \\
\mu &= \mathbf{1.333 \text{ kg}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
F &= v\sqrt{k\mu} &&\text{put the values in} \\
F &= 0.5 \times \sqrt{40{,}000 \times 1.333} &&\text{multiply} \\
F &= 0.5 \times \sqrt{53{,}320} &&\text{take the square root} \\
F &= 0.5 \times 230.9 &&\text{multiply} \\
F &= \mathbf{115 \text{ N}}
\end{aligned}$$

This earns (3 marks). It is under 160 N, so the bump is allowed (1 mark).

**Revise:** [[robotics/25-human-robot-interaction|Human-Robot Interaction]].

</details>

### (b) A wall for a trainee surgeon
<!-- q: open id="8465660e" marks="5" -->

A training device has a damping of 0.8 N·s/m, and its loop runs 500 times a second. What is the stiffest virtual wall that it can show without buzzing? The teacher wants bone, at 2,000 N/m. How many times a second must the loop run? (5 marks)

<details><summary>Solution</summary>

**What we know:** $b = 0.8$ N·s/m; the loop runs every $T = 0.002$ s. **What we want:** $K_{\max} = ?$, then $T = ?$ for 2,000 N/m

$$\begin{aligned}
K_{\max} &= \dfrac{2b}{T} &&\text{put the values in} \\
K_{\max} &= \dfrac{2 \times 0.8}{0.002} &&\text{multiply on top} \\
K_{\max} &= \dfrac{1.6}{0.002} &&\text{divide} \\
K_{\max} &= \mathbf{800 \text{ N/m}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
K_{\max} &= \dfrac{2b}{T} &&\text{multiply both sides by T} \\
K_{\max}\,T &= 2b &&\text{divide both sides by K} \\
T &= \dfrac{2b}{K_{\max}} &&\text{put the values in} \\
T &= \dfrac{2 \times 0.8}{2000} &&\text{multiply on top} \\
T &= \dfrac{1.6}{2000} &&\text{divide} \\
T &= \mathbf{0.0008 \text{ s}}
\end{aligned}$$

This earns (2 marks). One second divided by 0.0008 s is **1,250 times a second** (1 mark).

**Revise:** [[robotics/25-human-robot-interaction|Human-Robot Interaction]].

</details>

### (c) "It is a cobot, so it is safe"
<!-- q: open id="2030c8aa" marks="4" -->

A bakery buys a collaborative robot to cut bread beside the workers. The manager says that it needs no other protection, because it is a cobot. Do you agree? Give two reasons, and two things that you would do. (4 marks)

<details><summary>Solution</summary>

- No. The limits on force are for smooth, blunt parts. A knife cuts at a tiny force (1 mark).
- What must be safe is the whole job, with the tool and the bread, and not only the arm (1 mark).
- Any two at 1 mark each (2 marks): put a guard round the blade; let it cut only when a scanner sees nobody within the protective distance; let the robot do the lifting and keep the knife in a closed machine.

**Revise:** [[robotics/25-human-robot-interaction|Human-Robot Interaction]] and [[robotics/17-safety-and-real-time|Safety and Real-Time]].

</details>

## Question 4

### (a) A porter's limit
<!-- q: open id="f7a26de7" marks="6" -->

The elbow-bending muscles of a porter have a total area of 36 cm² and give 30 N for each square centimetre. Their lever arm is 0.04 m. The forearm and hand weigh 14 N at 0.16 m. Find the heaviest load, in newtons and in kilograms, that this arm can hold at 0.33 m with the forearm level. (6 marks)

<details><summary>Solution</summary>

**What we know:** $\sigma = 30$ N/cm², $A = 36$ cm², $d = 0.04$ m, $W_1 = 14$ N at 0.16 m, $a_2 = 0.33$ m. **What we want:** $W_2 = ?$, $m = ?$

$$\begin{aligned}
F_{\max} &= \sigma A &&\text{put the values in} \\
F_{\max} &= 30 \times 36 &&\text{multiply} \\
F_{\max} &= \mathbf{1080 \text{ N}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
F d &= W_1 a_1 + W_2 a_2 &&\text{put the values in} \\
1080 \times 0.04 &= 14 \times 0.16 + W_2 \times 0.33 &&\text{multiply on the left} \\
43.2 &= 14 \times 0.16 + W_2 \times 0.33 &&\text{multiply 14 by 0.16} \\
43.2 &= 2.24 + W_2 \times 0.33 &&\text{take 2.24 from both sides} \\
40.96 &= W_2 \times 0.33 &&\text{divide both sides by 0.33} \\
\mathbf{124 \text{ N}} &= W_2
\end{aligned}$$

This earns (4 marks).

$$\begin{aligned}
W_2 &= m g &&\text{put the values in} \\
124 &= m \times 9.81 &&\text{divide both sides by 9.81} \\
\mathbf{12.6 \text{ kg}} &= m
\end{aligned}$$

This earns (1 mark).

**Revise:** [[biomechanics/08-the-human-arm|The Human Arm]].

</details>

### (b) The top shelf of a pharmacy
<!-- q: open id="c42a8fa6" marks="4" -->

A shoulder stands at 0.818 of a person's height, and the arm is 0.44 of it. The shortest worker is 1.50 m tall. How high may the top shelf be? Why don't we use the average worker? (4 marks)

<details><summary>Solution</summary>

**What we know:** $H = 1.50$ m. **What we want:** $h = ?$

$$\begin{aligned}
h &= 0.818H + 0.44H &&\text{put the value in} \\
h &= 0.818 \times 1.5 + 0.44 \times 1.5 &&\text{multiply 0.818 by 1.5} \\
h &= 1.227 + 0.44 \times 1.5 &&\text{multiply 0.44 by 1.5} \\
h &= 1.227 + 0.66 &&\text{add} \\
h &= \mathbf{1.89 \text{ m}}
\end{aligned}$$

This earns (3 marks). If the shelf suited the average worker, then about half of the workers couldn't reach it (1 mark).

**Revise:** [[biomechanics/08-the-human-arm|The Human Arm]].

</details>

### (c) A muscle against a motor
<!-- q: open id="2b76dd87" marks="5" -->

Compare a human muscle with an electric motor and gearbox in a robot joint. Give one way in which they work differently, two things that the muscle does better and two that the motor does better. (5 marks)

<details><summary>Solution</summary>

- A muscle can only pull, so it needs a partner on the other side of the joint. A motor turns both ways (1 mark).
- The muscle does better, any two (2 marks): it can be soft or stiff as needed; it is light and quiet; it repairs itself and grows with use.
- The motor does better, any two (2 marks): it doesn't tire; it is exact, and repeats the same movement all day; it answers in about a thousandth of a second, not in a fifth of a second.

**Revise:** [[biomechanics/08-the-human-arm|The Human Arm]] and [[robotics/03-actuators-and-motion|Actuators and Motion]].

</details>

## Question 5

### (a) Always a little behind
<!-- q: open id="4554683b" marks="5" -->

A joint's position loop asks for a speed of $\omega = K_p e$, and the speed loop inside it is almost perfect. The target turns steadily at 30° a second. How far behind is the joint when $K_p = 15$ per second? What $K_p$ would bring the error down to 0.5°? Name a better way than a bigger gain. (5 marks)

<details><summary>Solution</summary>

**What we know:** the joint must turn at $\omega = 30$ °/s to keep up. **What we want:** $e = ?$ at $K_p = 15$; $K_p = ?$ for 0.5°

$$\begin{aligned}
\omega &= K_p e &&\text{put the values in} \\
30 &= 15 \times e &&\text{divide both sides by 15} \\
\mathbf{2°} &= e
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\omega &= K_p e &&\text{put the values in} \\
30 &= K_p \times 0.5 &&\text{divide both sides by 0.5} \\
\mathbf{60 \text{ per second}} &= K_p
\end{aligned}$$

This earns (2 marks). It is better to add feedforward: send the target's own speed, 30° a second, straight to the speed loop. Then no error is needed to make the joint move (1 mark).

**Revise:** [[robotics/11-robot-control|Robot Control]].

</details>

### (b) Draw the three loops
<!-- q: sketch id="7ce54900" marks="6" -->

Draw the control system of one robot joint as blocks: three loops inside each other, the motor and the sensor. Write on each loop what it controls and about how many times a second it runs. (6 marks)

<details><summary>Solution</summary>

![Three controllers in a row, for position, speed and current, then the motor. Lines go back from the motor to each of the three: the current, the speed and the angle.](../../robotics/images/c556-m2-cascade.svg)

**What to check in your drawing:**

- The order from left to right is position, speed, current, motor (2 marks).
- Each loop has its own line back: the angle to the first, the speed to the second and the current to the third (2 marks).
- The inside is the fastest: position about 100 to 1,000 times a second, speed 1,000 to 5,000, and current 10,000 or more (2 marks).

**Revise:** [[robotics/11-robot-control|Robot Control]].

</details>

### (c) A straight line of glue
<!-- q: open id="95d6eb85" marks="4" -->

A robot must lay glue in a straight line on a shoe. The programmer gives only the first and the last set of joint angles. What will the line look like, and why? How would you get a straight one? (4 marks)

<details><summary>Solution</summary>

- It will be curved (1 mark). Each joint moves evenly between its two angles, and turning joints carry the hand along curves (1 mark).
- Plan the line in Cartesian space, as many points close together on the shoe (1 mark). Turn each point into joint angles, and let the joints run through them (1 mark).

**Revise:** [[robotics/11-robot-control|Robot Control]].

</details>

## Question 6

### (a) Three joints that must finish together
<!-- q: open id="0b95b816" marks="5" -->

For one move, joint 1 must turn 80°, joint 2 must turn 30° and joint 3 must turn 45°. Their greatest speeds are 40, 60 and 30° a second. Leave out the time for speeding up. How long does the move take, and at what speed does each joint turn if they all start and stop together? (5 marks)

<details><summary>Solution</summary>

**What we know:** angles 80°, 30° and 45°; greatest speeds 40, 60 and 30 °/s. **What we want:** $t = ?$, and the three speeds

$$\begin{aligned}
t &= \dfrac{\text{angle}}{\text{speed}} &&\text{put joint 1 in} \\
t_1 &= \dfrac{80}{40} &&\text{divide, then do joints 2 and 3} \\
t_1 &= \mathbf{2 \text{ s}}
\end{aligned}$$

In the same way, joint 2 needs $\dfrac{30}{60}$, which is 0.5 s, and joint 3 needs $\dfrac{45}{30}$, which is 1.5 s (2 marks). The slowest one decides, so $t = 2$ s (1 mark).

$$\begin{aligned}
\text{speed} &= \dfrac{\text{angle}}{t} &&\text{put joint 2 in} \\
\text{speed}_2 &= \dfrac{30}{2} &&\text{divide} \\
\text{speed}_2 &= \mathbf{15 \text{ °/s}}
\end{aligned}$$

Joint 3 turns at $\dfrac{45}{2}$, which is **22.5 °/s**, and joint 1 at its full **40 °/s** (2 marks).

**Revise:** [[robotics/11-robot-control|Robot Control]].

</details>

### (b) A tree that looks for a way
<!-- q: sketch id="61318c6a" marks="6" -->

Draw a flat room with a start, a goal and one wall between them that leaves a gap at the top. Sketch how a rapidly-exploring random tree (RRT) finds a path, and mark the path. Then write its steps in order. (6 marks)

<details><summary>Solution</summary>

![A room with a wall that leaves a gap at the top. A tree of short branches grows from the start in all directions, passes through the gap and reaches the goal. The path from start to goal is thick.](../../robotics/images/c556-m2-rrt.svg)

**What to check in your drawing:**

- One tree with many short branches grows from the start (1 mark).
- No branch crosses the wall (1 mark).
- One chain of branches goes through the gap to the goal, and it is marked (1 mark).

**The steps** (3 marks):

1. Pick a random point in the room.
2. Find the nearest point of the tree, and take one short step from it towards the random point.
3. If the step hits nothing, add it. Repeat until the tree is close to the goal.

**Revise:** [[robotics/13-motion-planning|Motion Planning]].

</details>

### (c) The path that went through a pole
<!-- q: open id="4a39c1c9" marks="4" -->

A planner tests its path for collisions every 5 cm. In the room there is a pole 3 cm thick. The planner says that the path is free, and the robot hits the pole. Explain how, and give two ways to prevent it. What should also be done to a raw RRT path before it is used? (4 marks)

<details><summary>Solution</summary>

- One test point fell just before the pole, and the next one just after it (1 mark).
- Any two at 1 mark each (2 marks): test in steps smaller than the thinnest thing in the room; test the whole swept movement and not only points; make the robot a little fatter in the model.
- Smooth it: replace the zigzags by straight shortcuts that are also free (1 mark).

**Revise:** [[robotics/13-motion-planning|Motion Planning]].

</details>

## About this mock exam

We hold no past paper for LAG-SSG 556, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three LAG-SSG 556 mocks together touch every topic on the course page. The people, the robots and their numbers are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ccmas556_mocks.py`.
