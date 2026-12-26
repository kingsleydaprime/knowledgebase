---
id: c03613b6-8291-4257-bd44-3315d50d2a15
kind: exam
minutes: 120
choose: 4
---

# LAG-SSG 556 Mock Exam 3

This paper covers the Lagrangian of an arm that turns and slides, an operator behind a network, an arm held out to the side, angles from motion capture, measuring with one camera, and arms that are soft to the touch. Sit it closed book, on paper, in one go. You need a calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

Take $g = 9.81$ m/s² and one radian as 57.3°.

## Question 1

### (a) An arm that turns and slides
<!-- q: open id="d0339ffb" marks="8" -->

A robot arm lies on a level table, so gravity plays no part. It turns by an angle $\theta$, and it also slides in and out, so that its hand of mass $m$ is at a distance $r$ from the joint. The kinetic energy is $T = \f12 m(\dot r^2 + r^2\dot\theta^2)$. Use the Euler–Lagrange equation to find the sliding force $F$ and the joint torque $\tau$. (8 marks)

<details><summary>Solution</summary>

![The arm seen from above. The hand is at a distance r from the joint and at an angle theta. The force F acts along the arm, and the torque tau turns it.](../../robotics/images/c556-m3-polar.svg)

**What we know:** $V = 0$, so $L = T$. **What we want:** $F = ?$, $\tau = ?$

**For the slide**, the coordinate is $r$. The derivatives are $\dfrac{\partial L}{\partial\dot r} = m\dot r$ and $\dfrac{\partial L}{\partial r} = m r\dot\theta^2$ (2 marks).

$$\begin{aligned}
F &= \dfrac{d}{dt}\dfrac{\partial L}{\partial\dot r} - \dfrac{\partial L}{\partial r} &&\text{put the two derivatives in} \\
F &= \dfrac{d}{dt}(m\dot r) - m r\dot\theta^2 &&\text{differentiate with time} \\
F &= \mathbf{m\ddot r - m r\dot\theta^2}
\end{aligned}$$

This earns (2 marks).

**For the turn**, the coordinate is $\theta$. The derivatives are $\dfrac{\partial L}{\partial\dot\theta} = m r^2\dot\theta$ and $\dfrac{\partial L}{\partial\theta} = 0$ (2 marks).

$$\begin{aligned}
\tau &= \dfrac{d}{dt}\dfrac{\partial L}{\partial\dot\theta} - \dfrac{\partial L}{\partial\theta} &&\text{put the two derivatives in} \\
\tau &= \dfrac{d}{dt}\left(m r^2\dot\theta\right) - 0 &&\text{differentiate the product: both r and the speed change} \\
\tau &= \mathbf{m r^2\ddot\theta + 2 m r\dot r\dot\theta}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[robotics/09-dynamics|Dynamics]].

</details>

### (b) Turning steadily while it slides
<!-- q: open id="8835302e" marks="4" -->

For the arm in this question, $\tau = m r^2\ddot\theta + 2 m r\dot r\dot\theta$. The hand has a mass of 2 kg. It turns at a steady 3 rad/s while it slides outwards at 0.4 m/s. Find the torque at the moment when $r = 0.5$ m. The turning is steady, so why is any torque needed? (4 marks)

<details><summary>Solution</summary>

**What we know:** $m = 2$ kg, $r = 0.5$ m, $\dot r = 0.4$ m/s, $\dot\theta = 3$ rad/s, $\ddot\theta = 0$. **What we want:** $\tau = ?$

$$\begin{aligned}
\tau &= m r^2\ddot\theta + 2 m r\dot r\dot\theta &&\text{leave out the first term, which is zero} \\
\tau &= 2 m r\dot r\dot\theta &&\text{put the values in} \\
\tau &= 2 \times 2 \times 0.5 \times 0.4 \times 3 &&\text{multiply 2 by 2} \\
\tau &= 4 \times 0.5 \times 0.4 \times 3 &&\text{multiply 4 by 0.5} \\
\tau &= 2 \times 0.4 \times 3 &&\text{multiply 2 by 0.4} \\
\tau &= 0.8 \times 3 &&\text{multiply} \\
\tau &= \mathbf{2.4 \text{ N·m}}
\end{aligned}$$

This earns (3 marks). Further out, the hand must go sideways faster to keep the same turning speed, and something has to push it to that higher speed (1 mark).

**Revise:** [[robotics/09-dynamics|Dynamics]].

</details>

### (c) Name the terms
<!-- q: open id="0b9bae24" marks="3" -->

In $F = m\ddot r - m r\dot\theta^2$ and $\tau = m r^2\ddot\theta + 2 m r\dot r\dot\theta$, which term is the centrifugal one, and which is the Coriolis one? What happens to both when the arm moves at half the speed? (3 marks)

<details><summary>Solution</summary>

- $m r\dot\theta^2$ is centrifugal (1 mark), and $2 m r\dot r\dot\theta$ is Coriolis (1 mark).
- Each has two speeds multiplied together, so at half the speed they fall to a quarter (1 mark).

**Revise:** [[robotics/09-dynamics|Dynamics]].

</details>

## Question 2

### (a) How slow is this network?
<!-- q: open id="ab441272" marks="5" -->

An operator in Lagos steers a robot in Port Harcourt. A test shows a crossover frequency of 2.2 rad/s and a phase margin of 40°. The operator's own reaction takes 0.22 s. Use the crossover model to find the total delay, and how much of it comes from the network and the machines. (5 marks)

<details><summary>Solution</summary>

**What we know:** $PM = 40°$, $\omega_c = 2.2$ rad/s. **What we want:** $\tau = ?$

$$\begin{aligned}
PM &= 90° - \omega_c\,\tau \times 57.3° &&\text{put the values in} \\
40° &= 90° - 2.2 \times \tau \times 57.3° &&\text{multiply 2.2 by 57.3°} \\
40° &= 90° - 126.06° \times \tau &&\text{add 126.06° × τ to both sides} \\
40° + 126.06° \times \tau &= 90° &&\text{take 40° from both sides} \\
126.06° \times \tau &= 50° &&\text{divide both sides by 126.06°} \\
\tau &= \mathbf{0.397 \text{ s}}
\end{aligned}$$

This earns (4 marks). The operator uses 0.22 s of it, so **0.177 s** comes from the network and the machines (1 mark).

**Revise:** [[robotics/12-human-operator-dynamics|Human Operator Dynamics]].

</details>

### (b) How big must the stop button be?
<!-- q: open id="2334e419" marks="6" -->

On a control panel, a movement follows Fitts's law with $a = 0.1$ s and $b = 0.12$ s a bit. The stop button is 400 mm from the hand, and the operator must reach it within 0.7 s. How wide must it be? (6 marks)

<details><summary>Solution</summary>

**What we know:** $MT = 0.7$ s, $a = 0.1$ s, $b = 0.12$ s, $D = 400$ mm. **What we want:** $W = ?$

$$\begin{aligned}
MT &= a + b\,\log_2\left(\dfrac{2D}{W}\right) &&\text{put the values in} \\
0.7 &= 0.1 + 0.12\,\log_2\left(\dfrac{2 \times 400}{W}\right) &&\text{multiply on top} \\
0.7 &= 0.1 + 0.12\,\log_2\left(\dfrac{800}{W}\right) &&\text{take 0.1 from both sides} \\
0.6 &= 0.12\,\log_2\left(\dfrac{800}{W}\right) &&\text{divide both sides by 0.12} \\
5 &= \log_2\left(\dfrac{800}{W}\right) &&\text{write it as a power of 2} \\
2^5 &= \dfrac{800}{W} &&\text{work out the power} \\
32 &= \dfrac{800}{W} &&\text{multiply both sides by W} \\
32 W &= 800 &&\text{divide both sides by 32} \\
W &= \mathbf{25 \text{ mm}}
\end{aligned}$$

This earns 1 mark for the formula with the values, 2 marks for reaching 5 bits, 1 mark for the power of 2 and 2 marks for the answer. (6 marks)

**Revise:** [[robotics/12-human-operator-dynamics|Human Operator Dynamics]].

</details>

### (c) Late pictures and late forces
<!-- q: open id="fb80ad7f" marks="4" -->

A robot that is steered over a slow network sends back pictures and forces. Explain why a late force is more dangerous than a late picture. Then say what the robot itself can do, so that the operator needs less of both. (4 marks)

<details><summary>Solution</summary>

- A late picture only makes the operator's decision late. The operator can move and wait (1 mark).
- A late force pushes the hand directly, at once, with no decision. It can push the hand the wrong way, the leader sends that movement out again, and the two begin to shake each other (2 marks).
- With shared control, the robot does the quick part on its own side: it limits the contact force and keeps away from walls, and the operator only says where to go (1 mark).

**Revise:** [[robotics/12-human-operator-dynamics|Human Operator Dynamics]] and [[robotics/25-human-robot-interaction|Human-Robot Interaction]].

</details>

## Question 3

### (a) A drill held out to the side
<!-- q: open id="73602a81" marks="7" -->

A worker holds an electric drill with a straight, level arm. The arm weighs 32 N, with its centre 0.28 m from the shoulder. The drill weighs 15 N and is 0.55 m away. The deltoid is fixed to the bone 0.11 m from the shoulder and pulls at 20° to it. Find its lever arm and its force. ($\sin 20° = 0.342$) (7 marks)

<details><summary>Solution</summary>

**What we know:** $s = 0.11$ m, $\theta = 20°$; $W_1 = 32$ N at 0.28 m; $W_2 = 15$ N at 0.55 m. **What we want:** $d = ?$, $F = ?$

$$\begin{aligned}
d &= s\sin\theta &&\text{put the values in} \\
d &= 0.11 \times \sin 20° &&\text{use sin 20° = 0.342} \\
d &= 0.11 \times 0.342 &&\text{multiply} \\
d &= \mathbf{0.0376 \text{ m}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
F d &= W_1 a_1 + W_2 a_2 &&\text{put the values in} \\
F \times 0.0376 &= 32 \times 0.28 + 15 \times 0.55 &&\text{multiply the first pair} \\
F \times 0.0376 &= 8.96 + 15 \times 0.55 &&\text{multiply the second pair} \\
F \times 0.0376 &= 8.96 + 8.25 &&\text{add} \\
F \times 0.0376 &= 17.21 &&\text{divide both sides by 0.0376} \\
F &= \mathbf{458 \text{ N}}
\end{aligned}$$

This earns (5 marks).

**Revise:** [[biomechanics/08-the-human-arm|The Human Arm]].

</details>

### (b) Ready for a catch
<!-- q: sketch id="38a7d551" marks="4" -->

Draw an upper arm and a forearm with the biceps and the triceps. Show both muscles pulling, as when somebody gets ready to catch a heavy bag. What does the elbow do, and what changes? (4 marks)

<details><summary>Solution</summary>

![An elbow with the biceps in front and the triceps behind, both pulling with arrows towards the shoulder. The elbow does not turn.](../../robotics/images/c556-m3-pair.svg)

**What to check in your drawing:**

- The biceps is in front, from the shoulder to the forearm just past the elbow (1 mark).
- The triceps is behind, from the shoulder to the end of the forearm behind the elbow (1 mark).
- Both arrows point towards the shoulder, because both muscles pull (1 mark).

The elbow doesn't turn, but it becomes stiffer (1 mark).

**Revise:** [[biomechanics/08-the-human-arm|The Human Arm]].

</details>

### (c) A kinder way to drill
<!-- q: open id="5b0f38b5" marks="4" -->

The worker drills holes like this all day, and the shoulder hurts. Suggest two changes to the work, and explain each one with lever arms or weights. (4 marks)

<details><summary>Solution</summary>

Any two, at 2 marks each (4 marks):

- Stand nearer and bend the elbow. The drill and the forearm come closer to the shoulder, so their lever arms are shorter and the deltoid pulls less.
- Hang the drill on a spring from above. Its weight leaves the hand.
- Work at waist height, with the upper arm hanging down. Then the arm's own weight, which gives half of the load, has almost no lever arm.
- Wear a support with springs, which takes a part of the arm's weight.

**Revise:** [[biomechanics/08-the-human-arm|The Human Arm]].

</details>

## Question 4

### (a) An elbow on camera
<!-- q: open id="8eac2e20" marks="6" -->

Motion capture gives the shoulder at $(10, 150)$, the elbow at $(10, 125)$ and the wrist at $(30, 110)$, in centimetres. Find the angle between the upper arm and the forearm. By how much is the elbow bent from straight? (6 marks)

<details><summary>Solution</summary>

**What we know:** the three places. **What we want:** $\beta = ?$

Take the elbow away from each: $\mathbf{a} = (0, 25)$ to the shoulder, and $\mathbf{b} = (20, -15)$ to the wrist (1 mark). The first is 25 cm long.

$$\begin{aligned}
|\mathbf{b}| &= \sqrt{b_x^2 + b_y^2} &&\text{put the values in} \\
|\mathbf{b}| &= \sqrt{20^2 + 15^2} &&\text{square 20} \\
|\mathbf{b}| &= \sqrt{400 + 15^2} &&\text{square 15} \\
|\mathbf{b}| &= \sqrt{400 + 225} &&\text{add} \\
|\mathbf{b}| &= \sqrt{625} &&\text{take the square root} \\
|\mathbf{b}| &= \mathbf{25 \text{ cm}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\mathbf{a}\cdot\mathbf{b} &= a_x b_x + a_y b_y &&\text{put the values in} \\
\mathbf{a}\cdot\mathbf{b} &= 0 \times 20 + 25 \times (-15) &&\text{multiply the first pair} \\
\mathbf{a}\cdot\mathbf{b} &= 0 + 25 \times (-15) &&\text{multiply the second pair} \\
\mathbf{a}\cdot\mathbf{b} &= 0 - 375 &&\text{subtract} \\
\mathbf{a}\cdot\mathbf{b} &= \mathbf{-375}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\cos\beta &= \dfrac{\mathbf{a}\cdot\mathbf{b}}{|\mathbf{a}|\,|\mathbf{b}|} &&\text{put the values in} \\
\cos\beta &= \dfrac{-375}{25 \times 25} &&\text{multiply below} \\
\cos\beta &= \dfrac{-375}{625} &&\text{divide} \\
\cos\beta &= -0.6 &&\text{take the inverse cosine} \\
\beta &= \mathbf{126.9°}
\end{aligned}$$

This earns (2 marks). A straight arm has 180°, so the elbow is bent by **53.1°** (1 mark).

**Revise:** [[robotics/25-human-robot-interaction|Human-Robot Interaction]].

</details>

### (b) A smaller robot copies you
<!-- q: open id="10714e87" marks="4" -->

A teacher's arm is 0.64 m long, and the robot's is 0.48 m. At one moment the teacher's hand is at $(0.40, 0.24)$ m from the shoulder. Where should the robot's hand be? Name one more thing to check before the robot moves. (4 marks)

<details><summary>Solution</summary>

**What we know:** robot 0.48 m, teacher 0.64 m, hand at $(0.40, 0.24)$ m. **What we want:** scale $s = ?$, and the robot's place

$$\begin{aligned}
s &= \dfrac{\text{robot's arm}}{\text{teacher's arm}} &&\text{put the values in} \\
s &= \dfrac{0.48}{0.64} &&\text{divide} \\
s &= \mathbf{0.75}
\end{aligned}$$

This earns (1 mark). Multiply both numbers of the place by 0.75. The robot's hand goes to $(\mathbf{0.30}, \mathbf{0.18})$ m (2 marks). Check that its joints can turn that far and that fast, and that nothing is in the way (1 mark).

**Revise:** [[robotics/25-human-robot-interaction|Human-Robot Interaction]].

</details>

### (c) Which kind of motion capture?
<!-- q: open id="44954c18" marks="5" -->

Choose a kind of motion capture for each job, and give a reason: (i) measuring a patient's walk in a hospital room, to the millimetre, (ii) recording a farmer who weeds in an open field, (iii) a robot that must guess, with no equipment on anybody, when a visitor reaches out to shake hands. What do cameras do badly in all of these, and how do you protect yourself? (5 marks)

<details><summary>Solution</summary>

- (i) Shiny dots with many cameras, because they are the most exact, and the room can be fitted out (1 mark).
- (ii) Small motion sensors on the body, because they need no cameras and work outdoors (1 mark).
- (iii) A plain camera with a trained network, because nobody has to wear anything (1 mark).
- A camera loses a point when something hides it (1 mark). Use more cameras or more dots than you need, from different sides (1 mark).

**Revise:** [[robotics/25-human-robot-interaction|Human-Robot Interaction]].

</details>

## Question 5

### (a) A camera that nobody has calibrated
<!-- q: open id="fca734a5" marks="6" -->

A box is 0.15 m wide. When it stands 1.2 m in front of a camera, it is 100 pixels wide in the picture. Find the focal length in pixels. Later the same box is 250 pixels wide. How far away is it now? (6 marks)

<details><summary>Solution</summary>

**What we know:** real width $X = 0.15$ m; picture width $w = 100$ pixels at $Z = 1.2$ m. **What we want:** $f = ?$, then $Z = ?$ for $w = 250$

$$\begin{aligned}
w &= \dfrac{f X}{Z} &&\text{put the values in} \\
100 &= \dfrac{f \times 0.15}{1.2} &&\text{multiply both sides by 1.2} \\
120 &= f \times 0.15 &&\text{divide both sides by 0.15} \\
\mathbf{800 \text{ pixels}} &= f
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
w &= \dfrac{f X}{Z} &&\text{put the values in} \\
250 &= \dfrac{800 \times 0.15}{Z} &&\text{multiply on top} \\
250 &= \dfrac{120}{Z} &&\text{multiply both sides by Z} \\
250 Z &= 120 &&\text{divide both sides by 250} \\
Z &= \mathbf{0.48 \text{ m}}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[robotics/21-robot-vision-and-visual-servoing|Robot Vision and Visual Servoing]].

</details>

### (b) Right depth, wrong depth
<!-- q: open id="b07a3d4a" marks="5" -->

A robot looks once at a nut, 100 pixels to the right of the camera's middle line, with $f = 800$ pixels. It believes that the nut is 0.6 m away, but it is 0.5 m away. How far to the side does it go, and by how much does it miss? What would visual servoing do with the same wrong depth? (5 marks)

<details><summary>Solution</summary>

**What we know:** $u - u_0 = 100$ pixels, $f = 800$; $Z = 0.6$ m believed, 0.5 m true. **What we want:** $X = ?$ for each

$$\begin{aligned}
X &= \dfrac{(u - u_0)\,Z}{f} &&\text{put the believed depth in} \\
X &= \dfrac{100 \times 0.6}{800} &&\text{multiply on top} \\
X &= \dfrac{60}{800} &&\text{divide} \\
X &= \mathbf{0.075 \text{ m}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
X &= \dfrac{(u - u_0)\,Z}{f} &&\text{put the true depth in} \\
X &= \dfrac{100 \times 0.5}{800} &&\text{multiply on top} \\
X &= \dfrac{50}{800} &&\text{divide} \\
X &= \mathbf{0.0625 \text{ m}}
\end{aligned}$$

This earns (1 mark). It goes too far by **1.25 cm** (1 mark). In visual servoing the wrong depth only makes the hand 20% too quick. It keeps looking until the error in the picture is zero, so it still arrives (2 marks).

**Revise:** [[robotics/21-robot-vision-and-visual-servoing|Robot Vision and Visual Servoing]].

</details>

### (c) Good pepper, bad pepper
<!-- q: open id="33bfdcda" marks="4" -->

A robot must pick only the ripe peppers from a basket, under a market roof. Explain why a fixed rule on colour may fail. Describe how a machine learning detector would be made, and how you would test it honestly. (4 marks)

<details><summary>Solution</summary>

- Shade, sun and lamps change the colour in the picture, and some peppers are half ripe or half hidden. One fixed number can't cover all of this (1 mark).
- Collect many pictures from the real place, and let people mark every pepper as ripe or not (1 mark). The network learns the rule from these examples (1 mark).
- Test it on pictures that it never saw in training, from other days and other light, and count both kinds of mistake (1 mark).

**Revise:** [[robotics/21-robot-vision-and-visual-servoing|Robot Vision and Visual Servoing]].

</details>

## Question 6

### (a) A nurse leads the robot by the hand
<!-- q: open id="483267a7" marks="4" -->

A stiff robot arm has a force sensor at its wrist. Under admittance control it moves at $v = \dfrac{F}{B}$ when somebody pushes it. A nurse pushes with 18 N, and $B = 60$ N·s/m. How fast does it move? The nurse says that it feels like pushing a car. What do you change? (4 marks)

<details><summary>Solution</summary>

**What we know:** $F = 18$ N, $B = 60$ N·s/m. **What we want:** $v = ?$

$$\begin{aligned}
v &= \dfrac{F}{B} &&\text{put the values in} \\
v &= \dfrac{18}{60} &&\text{divide} \\
v &= \mathbf{0.3 \text{ m/s}}
\end{aligned}$$

This earns (3 marks). Make the virtual damping $B$ smaller, so that the same push gives a higher speed (1 mark).

**Revise:** [[robotics/09-dynamics|Dynamics]].

</details>

### (b) The door that was closed
<!-- q: open id="8831899b" marks="6" -->

A robot hand with a moving mass of 2.5 kg meets a closed door at 0.4 m/s. Its controller acts like a spring between the hand and its target, and the hand stops when all its energy is in the spring: $\f12 m v^2 = \f12 K x^2$. Find how far the spring gives, and the largest force, for a soft setting of 1,000 N/m and for a stiff one of 16,000 N/m. (6 marks)

<details><summary>Solution</summary>

**What we know:** $m = 2.5$ kg, $v = 0.4$ m/s; $K = 1{,}000$ N/m, then 16,000 N/m. **What we want:** $x = ?$ and $F = ?$ for each

Take the energy equation, multiply both sides by 2, divide by $K$, and take the square root. This gives $x = v\sqrt{\dfrac{m}{K}}$ (1 mark).

**Soft:**

$$\begin{aligned}
x &= v\sqrt{\dfrac{m}{K}} &&\text{put the values in} \\
x &= 0.4 \times \sqrt{\dfrac{2.5}{1000}} &&\text{divide under the root} \\
x &= 0.4 \times \sqrt{0.0025} &&\text{take the square root} \\
x &= 0.4 \times 0.05 &&\text{multiply} \\
x &= \mathbf{0.02 \text{ m}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
F &= K x &&\text{put the values in} \\
F &= 1000 \times 0.02 &&\text{multiply} \\
F &= \mathbf{20 \text{ N}}
\end{aligned}$$

This earns (1 mark).

**Stiff:**

$$\begin{aligned}
x &= v\sqrt{\dfrac{m}{K}} &&\text{put the values in} \\
x &= 0.4 \times \sqrt{\dfrac{2.5}{16{,}000}} &&\text{divide under the root} \\
x &= 0.4 \times \sqrt{0.00015625} &&\text{take the square root} \\
x &= 0.4 \times 0.0125 &&\text{multiply} \\
x &= \mathbf{0.005 \text{ m}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
F &= K x &&\text{put the values in} \\
F &= 16{,}000 \times 0.005 &&\text{multiply} \\
F &= \mathbf{80 \text{ N}}
\end{aligned}$$

This earns (1 mark). Sixteen times as stiff gives four times the force (1 mark).

**Revise:** [[robotics/09-dynamics|Dynamics]] and [[robotics/25-human-robot-interaction|Human-Robot Interaction]].

</details>

### (c) An arm that floats
<!-- q: open id="8fd9e632" marks="5" -->

A worker wants to teach a robot by taking its hand and moving it. Explain what gravity compensation does here, and why the feedback gains must be low. What kind of gearbox makes this impossible? What does the robot do with the ten movements that it has been shown? (5 marks)

<details><summary>Solution</summary>

- The controller works out the torque that carries the arm's own weight, and gives it all the time. The arm then feels as if it weighed nothing, and it stays where it is left (2 marks).
- High gains would hold the arm in its old place, and fight the worker (1 mark).
- A worm gear, because the arm can't turn the motor backwards (1 mark).
- It learns from them: where the ten agree, the place matters, and where they differ it is free (1 mark).

**Revise:** [[robotics/09-dynamics|Dynamics]] and [[robotics/25-human-robot-interaction|Human-Robot Interaction]].

</details>

## About this mock exam

We hold no past paper for LAG-SSG 556, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three LAG-SSG 556 mocks together touch every topic on the course page. The people, the robots and their numbers are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ccmas556_mocks.py`.
