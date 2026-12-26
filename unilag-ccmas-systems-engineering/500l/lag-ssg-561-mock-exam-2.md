---
id: 48ed9ef4-ce2a-4442-9f36-4857188a6dde
kind: exam
minutes: 120
choose: 4
---

# LAG-SSG 561 Mock Exam 2

This paper covers choosing a planner, a drone over a pipeline, a robot that learns to pour, a robot that may fall over, a tilt sensor, and boats that keep together. Sit it closed book, on paper, in one go. You need a calculator and a ruler.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

Take $g = 9.81$ m/s².

## Question 1

### (a) Too many squares
<!-- q: open id="cd4ad182" marks="5" -->

A cart on a floor is planned on a grid: 100 squares one way, 80 the other way, and 36 directions. How many cells does the planner have? An arm has 6 joints, and each joint is cut into 36 steps. How many cells is that? Then say why arms are planned in another way, and what that way does. (5 marks)

<details><summary>Solution</summary>

**What we know:** the cart has 100, 80 and 36 steps; the arm has 36 steps in each of $d = 6$ joints. **What we want:** the cells of each $= ?$

$$\begin{aligned}
\text{cart} &= \text{one way} \times \text{other way} \times \text{directions} &&\text{put the values in} \\
\text{cart} &= 100 \times 80 \times 36 &&\text{multiply 100 by 80} \\
\text{cart} &= 8000 \times 36 &&\text{multiply} \\
\text{cart} &= \mathbf{288{,}000}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\text{arm} &= \text{steps}^d &&\text{put the values in} \\
\text{arm} &= 36^6 &&\text{multiply 36 by itself, six of them} \\
\text{arm} &= \mathbf{2{,}176{,}782{,}336}
\end{aligned}$$

This earns (1 mark). That is more than two thousand million cells, and every one would need a collision check (1 mark). So for arms we don't build the whole space. We **sample** it: try random configurations, keep the free ones, and join them (1 mark).

**Revise:** [[robotics/13-motion-planning|Motion Planning]].

</details>

### (b) Draw a roadmap
<!-- q: sketch id="0afc3c8a" marks="5" -->

Draw a flat room with a start, a goal and two obstacles. Sketch how a probabilistic roadmap (PRM) covers it, and mark the path from start to goal. Under the drawing, write which part of the work is done once, and which part is done for every new trip. (5 marks)

<details><summary>Solution</summary>

![A room with two obstacles. Many dots in the free space are joined by lines that miss the obstacles. A thick line runs from the start over some of the dots to the goal.](../../robotics/images/c561-m2-prm.svg)

**What to check in your drawing:**

- Dots lie all over the free space, and none lies inside an obstacle (1 mark).
- Nearby dots are joined by straight lines, and no line crosses an obstacle (1 mark).
- The start and the goal are joined to dots near them, and the marked path follows the lines (1 mark).

Done once: the dots and the lines (1 mark). Done for every trip: joining the new start and goal, and searching for the best way along the lines (1 mark).

**Revise:** [[robotics/13-motion-planning|Motion Planning]].

</details>

### (c) Which planner?
<!-- q: open id="8377667a" marks="5" -->

Choose a planner for each job, with one reason: PRM, RRT-Connect, D* Lite or Hybrid A*. (i) An arm in a factory cell that never changes makes thousands of different moves a day. (ii) An arm meets a new heap of parts, and needs one path through it. (iii) A delivery robot drives through a market, where people keep stepping in its way. (iv) A tanker lorry must be parked at a loading point. Then: a planner comes back with "failed". Does this prove that there is no path? (5 marks)

<details><summary>Solution</summary>

1. PRM: the roadmap is built once and used again and again (1 mark).
2. RRT-Connect: it is quick for a single question, because trees grow from both ends (1 mark).
3. D* Lite: when the map changes, it repairs the old path and doesn't start again (1 mark).
4. Hybrid A*: it only uses movements that a lorry can really drive (1 mark).

No, if the planner works by random samples. It only ran out of time, and with more samples it might still find a path (1 mark).

**Revise:** [[robotics/13-motion-planning|Motion Planning]].

</details>

## Question 2

### (a) Will it get home?
<!-- q: open id="099f78f1" marks="7" -->

A drone inspects an oil pipeline. It flies 3,600 m out **with** the wind, and the same way back against it. Through the air it flies at 15 m/s, and the wind blows at 5 m/s. Its motors need 400 W. The battery has 20 V and 5 Ah, and only 80% may be used. How long is the trip? How much energy does it need, and is the battery enough? (7 marks)

<details><summary>Solution</summary>

**What we know:** $D = 3600$ m, $s = 15$ m/s, $w = 5$ m/s, $P = 400$ W, 20 V, 5 Ah, part allowed 0.8. **What we want:** $t = ?$, the energy needed $= ?$, the energy allowed $= ?$

$$\begin{aligned}
t &= \dfrac{D}{s + w} + \dfrac{D}{s - w} &&\text{put the values in} \\
t &= \dfrac{3600}{15 + 5} + \dfrac{3600}{15 - 5} &&\text{add in the first} \\
t &= \dfrac{3600}{20} + \dfrac{3600}{15 - 5} &&\text{subtract in the second} \\
t &= \dfrac{3600}{20} + \dfrac{3600}{10} &&\text{divide the first} \\
t &= 180 + \dfrac{3600}{10} &&\text{divide the second} \\
t &= 180 + 360 &&\text{add} \\
t &= \mathbf{540 \text{ s}}
\end{aligned}$$

This earns (3 marks). The energy is in watt-hours, so write the time in hours:

$$\begin{aligned}
t &= \dfrac{\text{seconds}}{3600} &&\text{put the value in} \\
t &= \dfrac{540}{3600} &&\text{divide} \\
t &= 0.15 \text{ h}
\end{aligned}$$

$$\begin{aligned}
E_{\text{needed}} &= P t &&\text{put the values in} \\
E_{\text{needed}} &= 400 \times 0.15 &&\text{multiply} \\
E_{\text{needed}} &= \mathbf{60 \text{ Wh}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
E_{\text{allowed}} &= \text{volts} \times \text{amp-hours} \times \text{part allowed} &&\text{put the values in} \\
E_{\text{allowed}} &= 20 \times 5 \times 0.8 &&\text{multiply 20 by 5} \\
E_{\text{allowed}} &= 100 \times 0.8 &&\text{multiply} \\
E_{\text{allowed}} &= \mathbf{80 \text{ Wh}}
\end{aligned}$$

This earns (1 mark). Yes, 80 Wh is more than 60 Wh. But notice that the way home takes twice as long as the way out, so at the far end only a third of the energy has gone (1 mark).

**Revise:** [[robotics/23-unmanned-aerial-vehicles|Unmanned Aerial Vehicles]].

</details>

### (b) How far must it lean?
<!-- q: open id="e8b943e2" marks="4" -->

To get away from a power line, the drone must speed up sideways at 2.943 m/s² and keep its height. Use $a = g\tan\varphi$ to find the angle of its lean. Would a heavier drone need a bigger lean? (4 marks)

<details><summary>Solution</summary>

**What we know:** $a = 2.943$ m/s², $g = 9.81$ m/s². **What we want:** $\varphi = ?$

$$\begin{aligned}
a &= g\tan\varphi &&\text{put the values in} \\
2.943 &= 9.81\tan\varphi &&\text{divide both sides by 9.81} \\
0.3 &= \tan\varphi &&\text{use the inverse tangent} \\
\mathbf{16.7°} &= \varphi
\end{aligned}$$

This earns (3 marks). No. There is no mass in the formula, so a heavy drone leans just as much. It only needs more thrust (1 mark).

**Revise:** [[robotics/23-unmanned-aerial-vehicles|Unmanned Aerial Vehicles]].

</details>

### (c) Four things go wrong
<!-- q: open id="4fd4544e" marks="4" -->

Say what happens to a quadrotor, or what it should do, in each case: (i) the radio link is lost, (ii) GPS is lost, (iii) the gyroscope stops, (iv) the battery is low. (4 marks)

<details><summary>Solution</summary>

1. It should follow the plan that was made before the flight: hover, then climb, then come home by itself (1 mark).
2. It stays up, but it drifts, because only its position loop is blind. It should land slowly, or use a camera (1 mark).
3. It falls at once, because the gyroscope feeds the fastest loop, the one that stops it from turning over (1 mark).
4. It must come home or land while it still has energy for that, and not when the battery is empty (1 mark).

**Revise:** [[robotics/23-unmanned-aerial-vehicles|Unmanned Aerial Vehicles]].

</details>

## Question 3

### (a) Two more cups
<!-- q: open id="badde7e5" marks="5" -->

A robot learns to pour palm oil. One way of holding the bottle has worked in 2 of its 5 tries, so its average is $Q = 0.4$. The 6th try works, and the 7th fails. Find the average after each of these tries from $Q_{\text{new}} = Q + \dfrac{r - Q}{n}$. Check the last answer by counting. (5 marks)

<details><summary>Solution</summary>

**What we know:** $Q = 0.4$ after 5 tries; $r = 1$ for $n = 6$, then $r = 0$ for $n = 7$. **What we want:** $Q_6 = ?$, $Q_7 = ?$

$$\begin{aligned}
Q_6 &= Q + \dfrac{r - Q}{n} &&\text{put the values in} \\
Q_6 &= 0.4 + \dfrac{1 - 0.4}{6} &&\text{subtract on top} \\
Q_6 &= 0.4 + \dfrac{0.6}{6} &&\text{divide} \\
Q_6 &= 0.4 + 0.1 &&\text{add} \\
Q_6 &= \mathbf{0.5}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
Q_7 &= Q_6 + \dfrac{r - Q_6}{n} &&\text{put the values in} \\
Q_7 &= 0.5 + \dfrac{0 - 0.5}{7} &&\text{subtract on top} \\
Q_7 &= 0.5 + \dfrac{-0.5}{7} &&\text{divide} \\
Q_7 &= 0.5 - 0.071 &&\text{subtract} \\
Q_7 &= \mathbf{0.429}
\end{aligned}$$

This earns (2 marks). Counting: 3 of the 7 tries worked, and 3 divided by 7 is 0.429 ✓ (1 mark). The robot only had to remember one number and how many tries there were.

**Revise:** [[robotics/26-machine-learning-in-robotics|Machine Learning in Robotics]].

</details>

### (b) What must a spill cost?
<!-- q: open id="1e7c57db" marks="5" -->

The robot's reward is $R = 12\,g - t - p\,s$. Here $g$ is 1 when the cup is full, $t$ is the time in seconds, $s$ is the number of spills, and $p$ is the price of one spill. The quick way takes 3 s and spills twice. The careful way takes 9 s and spills nothing. Both fill the cup. At which price $p$ are the two ways worth the same? What must you choose to get a careful robot? (5 marks)

<details><summary>Solution</summary>

**What we know:** quick: $g = 1$, $t = 3$, $s = 2$; careful: $g = 1$, $t = 9$, $s = 0$. **What we want:** $R_{\text{careful}} = ?$, $p = ?$

$$\begin{aligned}
R_{\text{careful}} &= 12\,g - t - p\,s &&\text{put the values in} \\
R_{\text{careful}} &= 12 \times 1 - 9 - p \times 0 &&\text{multiply the first pair} \\
R_{\text{careful}} &= 12 - 9 - p \times 0 &&\text{multiply the second pair} \\
R_{\text{careful}} &= 12 - 9 - 0 &&\text{subtract} \\
R_{\text{careful}} &= \mathbf{3}
\end{aligned}$$

This earns (2 marks). Let the quick way earn the same 3:

$$\begin{aligned}
R_{\text{quick}} &= 12\,g - t - p\,s &&\text{put the values in} \\
3 &= 12 \times 1 - 3 - p \times 2 &&\text{multiply 12 by 1} \\
3 &= 12 - 3 - 2p &&\text{subtract the 3} \\
3 &= 9 - 2p &&\text{add 2p to both sides} \\
3 + 2p &= 9 &&\text{take 3 from both sides} \\
2p &= 6 &&\text{divide both sides by 2} \\
p &= \mathbf{3}
\end{aligned}$$

This earns (2 marks). Choose a price above 3, for example 5. Below 3 the robot earns more by spilling (1 mark).

**Revise:** [[robotics/26-machine-learning-in-robotics|Machine Learning in Robotics]].

</details>

### (c) Perfect in the computer, wet in the kitchen
<!-- q: open id="fc05c66c" marks="5" -->

In simulation the robot pours 99 cups out of 100 without a spill. In a real kitchen it spills every second cup. What is this difference called, and where does it come from? Describe three things that make it smaller. (5 marks)

<details><summary>Solution</summary>

It is called the **sim-to-real gap** (1 mark). The simulated kitchen is too perfect: the bottle is never greasy, the light never changes, and the camera is never crooked (1 mark). Three things help:

1. Change the simulation every time, with other weights, other friction and other light, so that the real kitchen is only one more. This is called **domain randomisation** (1 mark).
2. Measure the real robot and the real oil, and make the simulation more like them (1 mark).
3. Finish with a few careful tries on the real robot (1 mark).

**Revise:** [[robotics/26-machine-learning-in-robotics|Machine Learning in Robotics]].

</details>

## Question 4

### (a) A robot that needs a heavier back
<!-- q: open id="5ac5aed6" marks="6" -->

A robot lifts crates of eggs in a store at Owerri. Its base is 30 kg, with its centre 0.25 m behind the front wheels. Its arm is 10 kg, with its centre 0.3 m in front of them. It must hold a crate of 8 kg, 0.9 m in front of the wheels. Show that it falls over. Then find the smallest extra battery, fixed 0.45 m behind the front wheels, that just keeps it up.

![A robot seen from the side. The base of 30 kilograms acts 0.25 metres behind the front wheel, an extra battery 0.45 metres behind it, the arm of 10 kilograms 0.3 metres in front, and the crate of 8 kilograms 0.9 metres in front.](../../robotics/images/c561-m2-tip.svg)

(6 marks)

<details><summary>Solution</summary>

**What we know:** $m_b = 30$ kg, $d_b = 0.25$ m, $m_a = 10$ kg, $d_a = 0.3$ m, $m = 8$ kg, $d = 0.9$ m, and the battery sits at $d_e = 0.45$ m. **What we want:** $\text{back} = ?$, $\text{front} = ?$, $m_e = ?$

$$\begin{aligned}
\text{back} &= m_b\,d_b &&\text{put the values in} \\
\text{back} &= 30 \times 0.25 &&\text{multiply} \\
\text{back} &= \mathbf{7.5 \text{ kg m}}
\end{aligned}$$

$$\begin{aligned}
\text{front} &= m_a\,d_a + m\,d &&\text{put the values in} \\
\text{front} &= 10 \times 0.3 + 8 \times 0.9 &&\text{multiply the first pair} \\
\text{front} &= 3 + 8 \times 0.9 &&\text{multiply the second pair} \\
\text{front} &= 3 + 7.2 &&\text{add} \\
\text{front} &= \mathbf{10.2 \text{ kg m}}
\end{aligned}$$

This earns (3 marks). The front is stronger than the back, so it falls forward (1 mark). The battery must make the two sides equal:

$$\begin{aligned}
\text{back} + m_e\,d_e &= \text{front} &&\text{put the values in} \\
7.5 + m_e \times 0.45 &= 10.2 &&\text{take 7.5 from both sides} \\
m_e \times 0.45 &= 2.7 &&\text{divide both sides by 0.45} \\
m_e &= \mathbf{6 \text{ kg}}
\end{aligned}$$

This earns (2 marks). With 6 kg it is only just in balance. A real robot needs clearly more, because it also brakes and rolls over bumps.

**Revise:** [[robotics/22-mobile-manipulation|Mobile Manipulation]].

</details>

### (b) Choosing the gain
<!-- q: open id="db8671c9" marks="5" -->

The camera on the robot's hand takes a new picture every 0.1 s, with no delay. After each picture 0.7 of the error should be left. Find the gain $\lambda$ from $\text{left} = 1 - \lambda T$. The crate is 60 pixels from its place in the picture, $f = 600$ pixels, and it is 0.4 m away. How fast does the hand move at first? Use $v_x = \lambda\,\dfrac{Z}{f}\,e$. (5 marks)

<details><summary>Solution</summary>

**What we know:** $T = 0.1$ s, $\text{left} = 0.7$, $e = 60$ pixels, $f = 600$ pixels, $Z = 0.4$ m. **What we want:** $\lambda = ?$, $v_x = ?$

$$\begin{aligned}
\text{left} &= 1 - \lambda T &&\text{put the values in} \\
0.7 &= 1 - \lambda \times 0.1 &&\text{add 0.1λ to both sides} \\
0.7 + 0.1\lambda &= 1 &&\text{take 0.7 from both sides} \\
0.1\lambda &= 0.3 &&\text{divide both sides by 0.1} \\
\lambda &= \mathbf{3 \text{ per second}}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
v_x &= \lambda\,\dfrac{Z}{f}\,e &&\text{put the values in} \\
v_x &= 3 \times \dfrac{0.4}{600} \times 60 &&\text{multiply 3 by 0.4} \\
v_x &= \dfrac{1.2}{600} \times 60 &&\text{divide} \\
v_x &= 0.002 \times 60 &&\text{multiply} \\
v_x &= \mathbf{0.12 \text{ m/s}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[robotics/21-robot-vision-and-visual-servoing|Robot Vision and Visual Servoing]].

</details>

### (c) Through the door with an open arm
<!-- q: open id="7ae49dc5" marks="4" -->

The robot drives to the next room with its arm still stretched out in front, because "it saves time". Near the door it brakes hard. Give two things that can go wrong. Then write the two rules that this robot has broken. (4 marks)

<details><summary>Solution</summary>

What can go wrong:

1. The arm hits the door frame, because the robot is now longer and wider than its planned path allows for (1 mark).
2. It tips forward, because the arm's weight is far in front of the wheels, and braking pushes it the same way (1 mark).

The rules:

1. Stow the arm, folded close to the body, before you drive (1 mark).
2. Reach only when the base stands still, and move slowly with a load (1 mark).

**Revise:** [[robotics/22-mobile-manipulation|Mobile Manipulation]].

</details>

## Question 5

### (a) Two sensors for one tilt
<!-- q: open id="15a250cf" marks="6" -->

A balancing robot mixes two sensors: $\theta_k = \alpha(\theta_{k-1} + \omega\,\Delta t) + (1 - \alpha)\,\theta_{\text{accel}}$. Its last tilt was 10°. The gyroscope says 20° a second, the step is 0.01 s, the accelerometer says 12°, and $\alpha = 0.98$. Find the new tilt. Then say what each sensor is good at, and why neither is enough alone. (6 marks)

<details><summary>Solution</summary>

**What we know:** $\theta_{k-1} = 10°$, $\omega = 20°$ a second, $\Delta t = 0.01$ s, $\theta_{\text{accel}} = 12°$, $\alpha = 0.98$. **What we want:** $\theta_k = ?$

$$\begin{aligned}
\theta_k &= \alpha(\theta_{k-1} + \omega\,\Delta t) + (1 - \alpha)\,\theta_{\text{accel}} &&\text{put the values in} \\
\theta_k &= 0.98 \times (10 + 20 \times 0.01) + (1 - 0.98) \times 12 &&\text{multiply in the first bracket} \\
\theta_k &= 0.98 \times (10 + 0.2) + (1 - 0.98) \times 12 &&\text{add in the first bracket} \\
\theta_k &= 0.98 \times 10.2 + (1 - 0.98) \times 12 &&\text{subtract in the second bracket} \\
\theta_k &= 0.98 \times 10.2 + 0.02 \times 12 &&\text{multiply the first pair} \\
\theta_k &= 9.996 + 0.02 \times 12 &&\text{multiply the second pair} \\
\theta_k &= 9.996 + 0.24 &&\text{add} \\
\theta_k &= \mathbf{10.24°}
\end{aligned}$$

This earns (4 marks). The gyroscope is very good for a short time, but it drifts away slowly (1 mark). The accelerometer never drifts, because gravity always points down, but it shakes when the robot moves. So the mix takes the quick changes from the first and the long run from the second (1 mark).

**Revise:** [[robotics/02-sensors-and-perception|Sensors and Perception]].

</details>

### (b) Good when folded, shaking when stretched
<!-- q: open id="a505e66b" marks="5" -->

A technician tunes a robot arm while it is folded, and it moves well. When it is stretched out, it swings and shakes. Explain why. Give two cures. The technician had also tuned the position loop first and the current loop last. What is the right order, and why? (5 marks)

<details><summary>Solution</summary>

A stretched arm is much harder to turn than a folded one, because its mass is further from the joint. The gains that fitted the folded arm no longer fit (1 mark). Two cures:

1. Use a table of gains, one set for each pose, or choose gains that are safe for the worst pose (1 mark).
2. Work out the torque from a model of the arm (computed torque), so that the change of inertia is cancelled (1 mark).

The right order is from the inside out: current, then speed, then position (1 mark). Each outer loop trusts the one inside it. If you change the inner one afterwards, the outer gains are wrong again (1 mark).

**Revise:** [[robotics/11-robot-control|Robot Control]].

</details>

### (c) One sensor for each job
<!-- q: open id="7fab5207" marks="4" -->

Choose a sensor for each job, with one reason: (i) seeing cars ahead in heavy rain and fog, (ii) drawing the floor plan of a dark warehouse, (iii) keeping a tractor on its row to a few centimetres in an open field, (iv) pushing a plug into a socket until it presses with 5 N. (4 marks)

<details><summary>Solution</summary>

1. Radar: it works through rain and fog, where a laser doesn't (1 mark).
2. A 2D lidar: it measures distances all round, and needs no light (1 mark).
3. RTK satellite positioning: with a base station it is right to a few centimetres, and the sky is open (1 mark).
4. A force and torque sensor at the wrist: the job is about a push, and not about a place (1 mark).

**Revise:** [[robotics/02-sensors-and-perception|Sensors and Perception]].

</details>

## Question 6

### (a) One boat and three neighbours
<!-- q: open id="880d5e99" marks="6" -->

Small boats look for plastic on a lagoon, and keep together like a flock. Our boat is at $(0, 0)$ and moves at $(1, 0)$ m/s. Its neighbours are at $(4, 0)$, $(2, 6)$ and $(6, 6)$, in metres, and they move at $(0, 1)$, $(1, 1)$ and $(2, 1)$ m/s. Nobody is too near. With $w_c = 0.1$ and $w_a = 0.5$, find its new velocity from $\mathbf{v}_{\text{new}} = \mathbf{v} + w_c\,\mathbf{c} + w_a\,\mathbf{a}$.

![Our boat at 0, 0 and its three neighbours at 4, 0 and 2, 6 and 6, 6, each with an arrow for its velocity.](../../robotics/images/c561-m2-boats.svg)

(6 marks)

<details><summary>Solution</summary>

**What we know:** the places and velocities above, $w_c = 0.1$, $w_a = 0.5$. **What we want:** $\mathbf{c} = ?$, $\mathbf{a} = ?$, $\mathbf{v}_{\text{new}} = ?$

| Arrow | how | $x$ | $y$ |
| :-- | :-- | --: | --: |
| middle of the three | average of the places | 4 | 4 |
| $\mathbf{c}$ | middle − me | 4 | 4 |
| average velocity | average of the three | 1 | 1 |
| $\mathbf{a}$ | average − mine | 0 | 1 |

This earns (2 marks).

$$\begin{aligned}
v_{x,\text{new}} &= v_x + w_c c_x + w_a a_x &&\text{put the values in} \\
v_{x,\text{new}} &= 1 + 0.1 \times 4 + 0.5 \times 0 &&\text{multiply the first pair} \\
v_{x,\text{new}} &= 1 + 0.4 + 0.5 \times 0 &&\text{multiply the second pair} \\
v_{x,\text{new}} &= 1 + 0.4 + 0 &&\text{add} \\
v_{x,\text{new}} &= \mathbf{1.4 \text{ m/s}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
v_{y,\text{new}} &= v_y + w_c c_y + w_a a_y &&\text{put the values in} \\
v_{y,\text{new}} &= 0 + 0.1 \times 4 + 0.5 \times 1 &&\text{multiply the first pair} \\
v_{y,\text{new}} &= 0 + 0.4 + 0.5 \times 1 &&\text{multiply the second pair} \\
v_{y,\text{new}} &= 0 + 0.4 + 0.5 &&\text{add} \\
v_{y,\text{new}} &= \mathbf{0.9 \text{ m/s}}
\end{aligned}$$

This earns (2 marks). It turns up towards the others.

**Revise:** [[robotics/24-swarm-robotics|Swarm Robotics]].

</details>

### (b) Draw a robot's guesses
<!-- q: sketch id="c04d23cb" marks="5" -->

A robot is in a long corridor with three doors that look the same. It has the map, but it doesn't know where it is. It uses Monte Carlo localisation. Draw the corridor three times, with its particles as dots: (i) at the start, (ii) after its sensor says "I am beside a door", (iii) after it drives on and sees a fire extinguisher, which hangs only a little to the right of the second door. Then name the three steps that it repeats. (5 marks)

<details><summary>Solution</summary>

![Three drawings of a corridor with three doors. First the dots are spread everywhere. Then they sit in three groups, one at each door. At last they are in one group at the fire extinguisher, a little to the right of the second door.](../../robotics/images/c561-m2-particles.svg)

**What to check in your drawing:**

- (i) The dots are spread over the whole corridor (1 mark).
- (ii) The dots sit in three groups of about the same size, one at each door (1 mark).
- (iii) One group is left, beside the fire extinguisher, to the right of the second door (1 mark).

The three steps are: **predict**, which moves every particle as the robot moved; **weight**, which scores how well each one fits what the sensor sees; and **resample**, which draws a new set, mostly from the good ones (2 marks).

**Revise:** [[robotics/15-localisation-and-slam|Localisation and SLAM]].

</details>

### (c) The robot that was carried upstairs
<!-- q: open id="ee224ea6" marks="4" -->

A cleaner carries a working robot from the ground floor to another part of the building. The robot goes on driving as if nothing had happened, and hits a wall. What is this problem called? Why is it harder than being switched on without knowing the place? Give two ways to help the robot. (4 marks)

<details><summary>Solution</summary>

It is called the **kidnapped robot problem** (1 mark). A robot that has just been switched on knows that it is lost. This one is sure of its place, and wrong, so it doesn't believe what its sensors say (1 mark). Two ways to help:

1. Watch how well the sensors fit the map. If they stop fitting for a while, say "I am lost", and start again (1 mark).
2. Always keep a few random particles all over the map, so that one of them may be near the new place (1 mark).

**Revise:** [[robotics/15-localisation-and-slam|Localisation and SLAM]].

</details>

## About this mock exam

We hold no past paper for LAG-SSG 561, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three LAG-SSG 561 mocks together touch every topic on the course page. The people, the robots and their numbers are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ccmas561_mocks.py`.
