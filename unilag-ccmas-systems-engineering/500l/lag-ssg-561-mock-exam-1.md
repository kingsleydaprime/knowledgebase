---
id: 5b408d6a-c121-4f82-a8c7-949071959f91
kind: exam
minutes: 120
choose: 4
---

# LAG-SSG 561 Mock Exam 1

This paper covers a drone that sprays beans, a robot that stacks towels, maps and lost robots, a ring of robots that must agree, driving on two wheels, and a camera over a tray. Sit it closed book, on paper, in one go. You need a calculator and a ruler.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

Take $g = 9.81$ m/s². One degree is 0.01745 radians.

## Question 1

### (a) How much spray can it carry?
<!-- q: open id="b17f1631" marks="5" -->

A drone sprays a bean farm near Gboko. Without spray it is 6 kg, and its tank holds 4 kg of spray. At full power its four rotors give 176.58 N together. How many times its own weight is that when the tank is full? The maker wants full power to be exactly twice the weight. How many kilograms of spray may it then carry? (5 marks)

<details><summary>Solution</summary>

**What we know:** $F = 176.58$ N, $g = 9.81$ m/s², and with a full tank $m = 10$ kg (6 kg and 4 kg). **What we want:** $\text{times} = ?$, and the spray for twice the weight $= ?$

$$\begin{aligned}
\text{times} &= \dfrac{F}{m g} &&\text{put the values in} \\
\text{times} &= \dfrac{176.58}{10 \times 9.81} &&\text{multiply below} \\
\text{times} &= \dfrac{176.58}{98.1} &&\text{divide} \\
\text{times} &= \mathbf{1.8}
\end{aligned}$$

This earns (2 marks). Now let full power be twice the weight, and find the mass:

$$\begin{aligned}
F &= 2 m g &&\text{put the values in} \\
176.58 &= 2 \times m \times 9.81 &&\text{multiply 2 by 9.81} \\
176.58 &= 19.62 m &&\text{divide both sides by 19.62} \\
\mathbf{9 \text{ kg}} &= m
\end{aligned}$$

This earns (2 marks). The drone itself is 6 kg of that:

$$\begin{aligned}
\text{spray} &= m - \text{drone} &&\text{put the values in} \\
\text{spray} &= 9 - 6 &&\text{subtract} \\
\text{spray} &= \mathbf{3 \text{ kg}}
\end{aligned}$$

This earns (1 mark). The missing kilogram is what it needs for climbing and for fighting the wind.

**Revise:** [[robotics/23-unmanned-aerial-vehicles|Unmanned Aerial Vehicles]].

</details>

### (b) How fast must the rotor turn?
<!-- q: open id="491c2256" marks="5" -->

On a test stand, one rotor gives 10 N when it turns at 400 rad/s. Use $T = k\,\omega^2$ to find $k$. Then find how fast it must turn to give 22.5 N. The thrust grew 2.25 times. By how much did the speed grow? (5 marks)

<details><summary>Solution</summary>

**What we know:** $T = 10$ N at $\omega = 400$ rad/s. **What we want:** $k = ?$, and $\omega = ?$ for $T = 22.5$ N

$$\begin{aligned}
T &= k\,\omega^2 &&\text{put the values in} \\
10 &= k \times 400^2 &&\text{square the 400} \\
10 &= k \times 160{,}000 &&\text{divide both sides by 160,000} \\
\mathbf{0.0000625} &= k
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
T &= k\,\omega^2 &&\text{put the values in} \\
22.5 &= 0.0000625\,\omega^2 &&\text{divide both sides by 0.0000625} \\
360{,}000 &= \omega^2 &&\text{take the square root of both sides} \\
\mathbf{600 \text{ rad/s}} &= \omega
\end{aligned}$$

This earns (2 marks). The speed grew only 1.5 times, because the thrust grows with the **square** of the speed, and 1.5 squared is 2.25 (1 mark).

**Revise:** [[robotics/23-unmanned-aerial-vehicles|Unmanned Aerial Vehicles]].

</details>

### (c) Draw the four rotors
<!-- q: sketch id="ded31ba8" marks="5" -->

Draw a quadrotor from above, with one rotor at the front, one at the back, one at the left and one at the right. Show which way each rotor turns. Mark the rotors that speed up and slow down when it leans to the **left**. Then say in one sentence why the turning directions are chosen like this. (5 marks)

<details><summary>Solution</summary>

![A quadrotor from above. The front and back rotors turn one way, and the left and right rotors turn the other way. The right rotor is marked faster and the left rotor slower, so the drone leans to the left.](../../robotics/images/c561-m1-rotors.svg)

**What to check in your drawing:**

- The front and the back rotor turn the same way (1 mark).
- The left and the right rotor both turn the other way (1 mark).
- The right rotor is marked "faster" (1 mark).
- The left rotor is marked "slower" (1 mark).

Each rotor twists the body against its own turning, and with two each way the twists cancel, so the drone doesn't spin (1 mark).

**Revise:** [[robotics/23-unmanned-aerial-vehicles|Unmanned Aerial Vehicles]].

</details>

## Question 2

A robot arm on wheels stacks clean towels in the laundry of a hotel in Calabar.

### (a) Where must it stand?
<!-- q: open id="7b13cd84" marks="6" -->

The towel must be put at the point $(5.0, 3.0)$ on the map, in metres. The robot will face $90°$, straight up the map, so $\cos\theta = 0$ and $\sin\theta = 1$. In a comfortable pose its hand is 0.7 m in front of the base and 0.1 m to its left. Where must the base stand? Use $x = x_b + a\cos\theta - b\sin\theta$ and $y = y_b + a\sin\theta + b\cos\theta$. (6 marks)

<details><summary>Solution</summary>

**What we know:** $x = 5.0$ m, $y = 3.0$ m, $a = 0.7$ m, $b = 0.1$ m, $\cos\theta = 0$, $\sin\theta = 1$. **What we want:** $x_b = ?$, $y_b = ?$

$$\begin{aligned}
x &= x_b + a\cos\theta - b\sin\theta &&\text{put the values in} \\
5.0 &= x_b + 0.7 \times 0 - 0.1 \times 1 &&\text{multiply the first pair} \\
5.0 &= x_b + 0 - 0.1 \times 1 &&\text{multiply the second pair} \\
5.0 &= x_b + 0 - 0.1 &&\text{add 0.1 to both sides} \\
\mathbf{5.1 \text{ m}} &= x_b
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
y &= y_b + a\sin\theta + b\cos\theta &&\text{put the values in} \\
3.0 &= y_b + 0.7 \times 1 + 0.1 \times 0 &&\text{multiply the first pair} \\
3.0 &= y_b + 0.7 + 0.1 \times 0 &&\text{multiply the second pair} \\
3.0 &= y_b + 0.7 + 0 &&\text{take 0.7 from both sides} \\
\mathbf{2.3 \text{ m}} &= y_b
\end{aligned}$$

This earns (3 marks).

![A map. The base stands at 5.1, 2.3 and faces up. The hand is 0.7 metres in front and 0.1 metres to the left, at the towel's place 5.0, 3.0.](../../robotics/images/c561-m1-towels.svg)

Check it with your body: the hand is to the left of the base, so the base must stand a little to the right of the towel ✓

**Revise:** [[robotics/22-mobile-manipulation|Mobile Manipulation]].

</details>

### (b) How straight must it stand?
<!-- q: open id="b977b872" marks="5" -->

The towel may land at most 0.03 m from its place. The base can be wrong by 0.01 m in its place, and the hand is 0.8 m from the middle of the base. How big may the error in direction be, in radians and in degrees? Which is easier to improve here, the wheels or the last look with the camera? (5 marks)

<details><summary>Solution</summary>

**What we know:** $E = 0.03$ m, $e = 0.01$ m, $r = 0.8$ m. **What we want:** $\delta = ?$

$$\begin{aligned}
E &= e + r\,\delta &&\text{put the values in} \\
0.03 &= 0.01 + 0.8\,\delta &&\text{take 0.01 from both sides} \\
0.02 &= 0.8\,\delta &&\text{divide both sides by 0.8} \\
\mathbf{0.025 \text{ rad}} &= \delta
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\delta &= \text{degrees} \times 0.01745 &&\text{put the value in} \\
0.025 &= \text{degrees} \times 0.01745 &&\text{divide both sides by 0.01745} \\
\mathbf{1.43°} &= \text{degrees}
\end{aligned}$$

This earns (2 marks). The last look is easier. A base is often wrong by a degree or two, but a camera on the hand sees the shelf and takes the error away just before the hand lets go (1 mark).

**Revise:** [[robotics/22-mobile-manipulation|Mobile Manipulation]].

</details>

### (c) Stop first, or do both at once?
<!-- q: open id="f08260a4" marks="4" -->

One hotel robot drives, stops, and only then stretches out its arm. Another one moves its wheels and its arm at the same time. Name both ways of working. Give one strength of each, and say which one you would start with. (4 marks)

<details><summary>Solution</summary>

1. The first is called **drive, then reach**. It is simple, and the arm can correct the mistakes of the wheels, because they have stopped (1 mark).
2. The second is called **whole-body control** (1 mark). It is quicker, because the wheels and the arm share the movement (1 mark).
3. Start with drive, then reach. In whole-body control every mistake of the wheels goes straight to the hand (1 mark).

**Revise:** [[robotics/22-mobile-manipulation|Mobile Manipulation]].

</details>

## Question 3

### (a) Three robots, three problems
<!-- q: open id="e9de088a" marks="5" -->

Say which problem each robot has: localisation, mapping, or SLAM (simultaneous localisation and mapping). (i) A cart in a hospital has a good map, and must find out where it is after it was switched on. (ii) A survey trolley knows its place to the centimetre from a base station, and draws the building site. (iii) A rescue robot rolls into a collapsed school that nobody has a plan of. Then explain why the third problem is the hardest. (5 marks)

<details><summary>Solution</summary>

1. Localisation: it has a map, and looks for its place (1 mark).
2. Mapping: it knows its place, and looks for the map (1 mark).
3. SLAM: it has neither, and must find both (1 mark).

SLAM is a circle. The robot needs the map to know where it is, and it needs to know where it is to draw the map (1 mark). So a small error in its place spoils the map, and the spoiled map makes the next place worse (1 mark).

**Revise:** [[robotics/15-localisation-and-slam|Localisation and SLAM]].

</details>

### (b) How many squares are in the map?
<!-- q: open id="347dec1c" marks="5" -->

A robot keeps the map of a hall as an occupancy grid. The hall is 40 m long and 25 m wide, and each square of the grid is 0.05 m wide. How many squares does the map have? How many are there if each square is only 0.025 m wide? What does each square hold? (5 marks)

<details><summary>Solution</summary>

**What we know:** length 40 m, width 25 m, square $c = 0.05$ m, then $0.025$ m. **What we want:** $n = ?$ for each

$$\begin{aligned}
n &= \dfrac{\text{length} \times \text{width}}{c^2} &&\text{put the values in} \\
n &= \dfrac{40 \times 25}{0.05^2} &&\text{multiply on top} \\
n &= \dfrac{1000}{0.05^2} &&\text{square the 0.05} \\
n &= \dfrac{1000}{0.0025} &&\text{divide} \\
n &= \mathbf{400{,}000}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
n &= \dfrac{\text{length} \times \text{width}}{c^2} &&\text{put the values in} \\
n &= \dfrac{40 \times 25}{0.025^2} &&\text{multiply on top} \\
n &= \dfrac{1000}{0.025^2} &&\text{square the 0.025} \\
n &= \dfrac{1000}{0.000625} &&\text{divide} \\
n &= \mathbf{1{,}600{,}000}
\end{aligned}$$

This earns (2 marks). Half the width means four times as many squares. Each square holds one number: the chance that something stands there (1 mark).

**Revise:** [[robotics/15-localisation-and-slam|Localisation and SLAM]].

</details>

### (c) The robot that turns while it stands
<!-- q: open id="cde3d0ce" marks="5" -->

A robot stands still in a hall for 3 minutes. Its gyroscope has a constant error, called a bias, of 0.2° a second. By how many degrees does the robot believe that it has turned? The accelerometer can't correct this. Why not? Name two things that could. (5 marks)

<details><summary>Solution</summary>

**What we know:** $\text{bias} = 0.2°$ a second, 3 minutes is 180 s. **What we want:** $\text{angle} = ?$

$$\begin{aligned}
\text{angle} &= \text{bias} \times \text{time} &&\text{put the values in} \\
\text{angle} &= 0.2 \times 180 &&\text{multiply} \\
\text{angle} &= \mathbf{36°}
\end{aligned}$$

This earns (2 marks). An accelerometer at rest feels only gravity, and gravity points down. Turning like a person who looks round (yaw) doesn't change which way is down, so it notices nothing (1 mark). Two things that could correct it:

1. A magnetometer, which feels the earth's field. Indoors it is easily disturbed by steel and motors (1 mark).
2. A camera or a lidar that recognises something on the map (1 mark).

**Revise:** [[robotics/02-sensors-and-perception|Sensors and Perception]].

</details>

## Question 4

### (a) Four robots agree on a temperature
<!-- q: open id="0e0f6e3e" marks="6" -->

Four robots stand in a ring in a grain store: A, B, C and D. Each one hears only the two beside it. They have measured 20, 28, 40 and 32 °C. With a step of $\varepsilon = 0.25$, find the new numbers of A and of C after one round of consensus. At which number will all four end, and how do you know?

![Four robots in a ring. A measured 20, B 28, C 40 and D 32. A hears B and D, and C hears B and D.](../../robotics/images/c561-m1-ring.svg)

(6 marks)

<details><summary>Solution</summary>

**What we know:** $x_A = 20$, $x_B = 28$, $x_C = 40$, $x_D = 32$, $\varepsilon = 0.25$. **What we want:** $x_A^{\text{new}} = ?$, $x_C^{\text{new}} = ?$, and the last number $= ?$

$$\begin{aligned}
x_A^{\text{new}} &= x_A + \varepsilon\,[(x_B - x_A) + (x_D - x_A)] &&\text{put the values in} \\
x_A^{\text{new}} &= 20 + 0.25 \times [(28 - 20) + (32 - 20)] &&\text{subtract in the first bracket} \\
x_A^{\text{new}} &= 20 + 0.25 \times [8 + (32 - 20)] &&\text{subtract in the second bracket} \\
x_A^{\text{new}} &= 20 + 0.25 \times [8 + 12] &&\text{add in the bracket} \\
x_A^{\text{new}} &= 20 + 0.25 \times 20 &&\text{multiply} \\
x_A^{\text{new}} &= 20 + 5 &&\text{add} \\
x_A^{\text{new}} &= \mathbf{25 \text{ °C}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
x_C^{\text{new}} &= x_C + \varepsilon\,[(x_B - x_C) + (x_D - x_C)] &&\text{put the values in} \\
x_C^{\text{new}} &= 40 + 0.25 \times [(28 - 40) + (32 - 40)] &&\text{subtract in the first bracket} \\
x_C^{\text{new}} &= 40 + 0.25 \times [-12 + (32 - 40)] &&\text{subtract in the second bracket} \\
x_C^{\text{new}} &= 40 + 0.25 \times [-12 - 8] &&\text{subtract in the bracket} \\
x_C^{\text{new}} &= 40 + 0.25 \times (-20) &&\text{multiply} \\
x_C^{\text{new}} &= 40 - 5 &&\text{subtract} \\
x_C^{\text{new}} &= \mathbf{35 \text{ °C}}
\end{aligned}$$

This earns (2 marks). Hearing goes both ways, so what one robot gains another loses, and the sum never changes. They end at the average (1 mark):

$$\begin{aligned}
\text{average} &= \dfrac{x_A + x_B + x_C + x_D}{4} &&\text{put the values in} \\
\text{average} &= \dfrac{20 + 28 + 40 + 32}{4} &&\text{add on top} \\
\text{average} &= \dfrac{120}{4} &&\text{divide} \\
\text{average} &= \mathbf{30 \text{ °C}}
\end{aligned}$$

This earns (1 mark).

**Revise:** [[robotics/24-swarm-robotics|Swarm Robotics]].

</details>

### (b) How many are too many?
<!-- q: open id="51e71e1f" marks="5" -->

Robots carry sacks in a store. Every other robot steals 1% of a robot's time, so $c = 0.01$. The most useful number is near $n = \dfrac{1 + c}{2c}$. Find it. Then find the useful work of 50 robots from $W = n\,(1 - c\,(n - 1))$. The manager wants to buy 100 robots. What do you tell him? (5 marks)

<details><summary>Solution</summary>

**What we know:** $c = 0.01$. **What we want:** the best $n = ?$, and $W = ?$ for $n = 50$

$$\begin{aligned}
n &= \dfrac{1 + c}{2c} &&\text{put the values in} \\
n &= \dfrac{1 + 0.01}{2 \times 0.01} &&\text{add on top} \\
n &= \dfrac{1.01}{2 \times 0.01} &&\text{multiply below} \\
n &= \dfrac{1.01}{0.02} &&\text{divide} \\
n &= \mathbf{50.5}
\end{aligned}$$

This earns (2 marks). So 50 or 51 robots.

$$\begin{aligned}
W &= n\,(1 - c\,(n - 1)) &&\text{put the values in} \\
W &= 50 \times (1 - 0.01 \times (50 - 1)) &&\text{subtract in the inner bracket} \\
W &= 50 \times (1 - 0.01 \times 49) &&\text{multiply in the bracket} \\
W &= 50 \times (1 - 0.49) &&\text{subtract in the bracket} \\
W &= 50 \times 0.51 &&\text{multiply} \\
W &= \mathbf{25.5}
\end{aligned}$$

This earns (2 marks). Tell him not to. Past about 50 robots each new one takes away more work than it adds, and 100 robots would do almost nothing except stand in each other's way (1 mark).

**Revise:** [[robotics/24-swarm-robotics|Swarm Robotics]].

</details>

### (c) A swarm, a fleet or one robot?
<!-- q: open id="9b12a12b" marks="4" -->

Choose one big robot, a fleet with a central computer, or a swarm for each job, with one reason: (i) watching for spilled oil in hundreds of creeks at the same time, (ii) setting one heavy transformer on its bolts, (iii) bringing 60 orders to packing tables in a warehouse, each before its own deadline. Then say which safety device every swarm needs, and why it is harder to build there. (4 marks)

<details><summary>Solution</summary>

1. A swarm: many cheap boats cover many creeks, and losing one doesn't matter (1 mark).
2. One big robot: the job is heavy and exact, and a swarm is poor at exact work (1 mark).
3. A fleet: somebody must know all the orders and deadlines to share them out well (1 mark).

Every swarm needs a **stop** that reaches every robot. No robot is in charge, so there is no single one that you can switch off (1 mark).

**Revise:** [[robotics/24-swarm-robotics|Swarm Robotics]].

</details>

## Question 5

### (a) Two wheels, two speeds
<!-- q: open id="09e1eef3" marks="6" -->

A robot has two driven wheels with a radius of 0.1 m, and they are 0.5 m apart. The right wheel turns at 8 rad/s and the left one at 6 rad/s. Find how fast the robot drives and how fast it turns. To which side does it turn? Use $v = \dfrac{r(\omega_R + \omega_L)}{2}$ and $\omega = \dfrac{r(\omega_R - \omega_L)}{L}$. (6 marks)

<details><summary>Solution</summary>

**What we know:** $r = 0.1$ m, $L = 0.5$ m, $\omega_R = 8$ rad/s, $\omega_L = 6$ rad/s. **What we want:** $v = ?$, $\omega = ?$

$$\begin{aligned}
v &= \dfrac{r(\omega_R + \omega_L)}{2} &&\text{put the values in} \\
v &= \dfrac{0.1 \times (8 + 6)}{2} &&\text{add in the bracket} \\
v &= \dfrac{0.1 \times 14}{2} &&\text{multiply on top} \\
v &= \dfrac{1.4}{2} &&\text{divide} \\
v &= \mathbf{0.7 \text{ m/s}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\omega &= \dfrac{r(\omega_R - \omega_L)}{L} &&\text{put the values in} \\
\omega &= \dfrac{0.1 \times (8 - 6)}{0.5} &&\text{subtract in the bracket} \\
\omega &= \dfrac{0.1 \times 2}{0.5} &&\text{multiply on top} \\
\omega &= \dfrac{0.2}{0.5} &&\text{divide} \\
\omega &= \mathbf{0.4 \text{ rad/s}}
\end{aligned}$$

This earns (2 marks). It turns to the **left**. The right wheel goes further in the same time, so it swings round the left one (2 marks).

**Revise:** [[robotics/11-robot-control|Robot Control]].

</details>

### (b) Draw the room as the planner sees it
<!-- q: sketch id="e37db5db" marks="5" -->

A round robot has a radius of 0.3 m. In its room stands a square post, 0.4 m wide, with its nearest side 0.5 m from the wall. Draw the room twice: first as it is, with the robot as a circle, and then in configuration space, with the robot as a point. Can the robot pass between the post and the wall? (5 marks)

<details><summary>Solution</summary>

![Two drawings. On the left a round robot, a wall and a square post with a gap of 0.5 metres. On the right the robot is a point, and the wall and the post have each grown by 0.3 metres, so that they overlap and the gap is gone.](../../robotics/images/c561-m1-cspace.svg)

**What to check in your drawing:**

- In the second drawing the robot is only a point (1 mark).
- The post has grown by 0.3 m on every side, with round corners (1 mark).
- The wall has grown by 0.3 m into the room too (1 mark).
- The two grown shapes overlap (1 mark).

No, it can't pass. The robot is 0.6 m wide, and the gap is only 0.5 m. In configuration space you see it at once: there is no free place left for the point (1 mark).

**Revise:** [[robotics/13-motion-planning|Motion Planning]].

</details>

### (c) One robot snakes, the other cuts corners
<!-- q: open id="816e48e4" marks="4" -->

Two garden robots follow the same path with pure pursuit. The first one swings from side to side on a straight path. The second one drives smoothly, but it goes through the flowers at every corner. What does each robot have wrong, and what would you change? (4 marks)

<details><summary>Solution</summary>

In pure pursuit the robot steers towards a point on the path that is a fixed distance ahead, the **lookahead distance** (1 mark).

1. For the first robot this distance is too short. It corrects every small error too hard, and goes past the path (1 mark).
2. For the second robot it is too long. It already steers at a point behind the corner (1 mark).

Make the distance longer for the first and shorter for the second, and test until the robot neither swings nor cuts (1 mark).

**Revise:** [[robotics/11-robot-control|Robot Control]].

</details>

## Question 6

### (a) How high must the camera hang?
<!-- q: open id="e9bfeb04" marks="5" -->

A tray is 0.8 m wide, and it must just fill a picture that is 640 pixels wide. The focal length is 480 pixels. The width in the picture is $w = \dfrac{f X}{Z}$, where $X$ is the real width. How high above the tray must the camera hang? How many millimetres of tray does one pixel then show? (5 marks)

<details><summary>Solution</summary>

**What we know:** $X = 0.8$ m, $w = 640$ pixels, $f = 480$ pixels. **What we want:** $Z = ?$, and the size of one pixel $= ?$

$$\begin{aligned}
w &= \dfrac{f X}{Z} &&\text{put the values in} \\
640 &= \dfrac{480 \times 0.8}{Z} &&\text{multiply on top} \\
640 &= \dfrac{384}{Z} &&\text{multiply both sides by Z} \\
640 Z &= 384 &&\text{divide both sides by 640} \\
Z &= \mathbf{0.6 \text{ m}}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
\text{one pixel} &= \dfrac{X}{w} &&\text{put the values in, with 0.8 m as 800 mm} \\
\text{one pixel} &= \dfrac{800}{640} &&\text{divide} \\
\text{one pixel} &= \mathbf{1.25 \text{ mm}}
\end{aligned}$$

This earns (2 marks). If you hang it higher, more fits in, but each pixel shows a bigger piece, and small things disappear.

**Revise:** [[robotics/21-robot-vision-and-visual-servoing|Robot Vision and Visual Servoing]].

</details>

### (b) How sure can we be?
<!-- q: open id="0acca5d4" marks="5" -->

A robot closes jars. In a test of 100 jars it closed 80 well. Find the margin from $\text{margin} = 2\sqrt{\dfrac{p\,(1 - p)}{n}}$, and say between which two numbers the true share probably lies. How many jars must be tested to make the margin half as big, if the share stays the same? (5 marks)

<details><summary>Solution</summary>

**What we know:** 80 of 100 jars, so $p = 0.8$ and $n = 100$. **What we want:** $\text{margin} = ?$

$$\begin{aligned}
\text{margin} &= 2\sqrt{\dfrac{p\,(1 - p)}{n}} &&\text{put the values in} \\
\text{margin} &= 2\sqrt{\dfrac{0.8 \times (1 - 0.8)}{100}} &&\text{subtract in the bracket} \\
\text{margin} &= 2\sqrt{\dfrac{0.8 \times 0.2}{100}} &&\text{multiply on top} \\
\text{margin} &= 2\sqrt{\dfrac{0.16}{100}} &&\text{divide} \\
\text{margin} &= 2\sqrt{0.0016} &&\text{take the square root} \\
\text{margin} &= 2 \times 0.04 &&\text{multiply} \\
\text{margin} &= \mathbf{0.08}
\end{aligned}$$

This earns (3 marks). So the true share is probably between 72% and 88% (1 mark). For half the margin, what is under the root must be four times smaller. So test four times as many: **400 jars** (1 mark).

**Revise:** [[robotics/26-machine-learning-in-robotics|Machine Learning in Robotics]].

</details>

### (c) Learn it, or write it?
<!-- q: open id="4990f318" marks="5" -->

A robot sells fruit at a bus stop in Ibadan. For each job, say whether it should be learned from data or written as a fixed rule or formula, with one reason: (i) telling a ripe plantain from an unripe one, (ii) finding the two wheel speeds from the wanted speed and turn, (iii) stopping when the bumper is touched, (iv) choosing how hard to hold a pawpaw. Then name one fence that you would put round the learned parts. (5 marks)

<details><summary>Solution</summary>

1. Learn it: nobody can write a rule for every colour, spot and light (1 mark).
2. Formula: the geometry of the wheels gives it exactly (1 mark).
3. Fixed rule, never learned: it must work every single time (1 mark).
4. Learn it: every pawpaw is different, and a few tries teach more than a formula (1 mark).

One fence: a small fixed program that cuts off any grip force above a safe limit, whatever the learned part asks for (1 mark).

**Revise:** [[robotics/26-machine-learning-in-robotics|Machine Learning in Robotics]].

</details>

## About this mock exam

We hold no past paper for LAG-SSG 561, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three LAG-SSG 561 mocks together touch every topic on the course page. The people, the robots and their numbers are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ccmas561_mocks.py`.
