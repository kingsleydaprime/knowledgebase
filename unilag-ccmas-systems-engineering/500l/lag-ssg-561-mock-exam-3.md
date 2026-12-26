---
id: 7dcbdaea-ce2a-49e0-ac85-1713a24a9925
kind: exam
minutes: 120
choose: 4
---

# LAG-SSG 561 Mock Exam 3

This paper covers a map that must close, robots that search a forest, a robot that serves two shelves, a drone's four motors, two cameras and a moving picture, and a robot that corrects its own wheels. Sit it closed book, on paper, in one go. You need a calculator and a ruler.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

Take $g = 9.81$ m/s².

## Question 1

### (a) Draw a map that closes
<!-- q: sketch id="ca9ea5ed" marks="5" -->

A robot drives once round a square block of offices, and comes back to the door where it began. It draws its own path while it drives. Draw the path that it believes in before loop closure, and the path after it. Then say what the robot must notice for this to happen. (5 marks)

<details><summary>Solution</summary>

![Two drawings of a path round a square block. In the first the path has drifted, and its end misses the start. In the second the end meets the start, and the whole path is a square again.](../../robotics/images/c561-m3-loop.svg)

**What to check in your drawing:**

- Before: the path has bent a little at each side, so the end misses the start (1 mark).
- After: the end meets the start (1 mark).
- After: the error is spread over the whole path, so every side has moved a little, and not only the last one (1 mark).

The robot must recognise a place where it has been before, for example the door (1 mark). Then it adds one new rule to its map, "this place and that place are the same", and the whole path is worked out again (1 mark).

**Revise:** [[robotics/15-localisation-and-slam|Localisation and SLAM]].

</details>

### (b) Two corridors that look the same
<!-- q: open id="0e38e74a" marks="5" -->

The robot now maps a hostel where every floor has the same corridor. On the second floor it says, "I have been here before!", and joins this corridor to the one on the first floor. What is this mistake called, and what does it do to the map? Is it worse than not noticing a place that it really knows? Give two ways to prevent it. (5 marks)

<details><summary>Solution</summary>

It is called a **false loop closure** (1 mark). It tells the robot that two different places are one, so the map folds onto itself and is destroyed (1 mark). Yes, it is much worse. If the robot misses a true loop, the map is only less exact (1 mark). Two ways to prevent it:

1. After "it looks the same", also check that the shapes and distances fit (1 mark).
2. Give the places something that differs, such as a printed marker on each floor (1 mark).

**Revise:** [[robotics/15-localisation-and-slam|Localisation and SLAM]].

</details>

### (c) Why can't it just slide in?
<!-- q: open id="712dcf59" marks="5" -->

A delivery van without a driver must park between two cars beside the road. On the plan, the shortest way into the gap is a straight line to the side. Why can't the van use it? Can it get into the gap at all? Name the kind of constraint. What does the planner use in place of straight lines? (5 marks)

<details><summary>Solution</summary>

The wheels of a van roll forward and back, but they don't slide sideways, so the straight line to the side can't be driven (1 mark). It can still get in: it drives forward, steers, and comes back in an arc or two (1 mark). It has 3 freedoms on the road (two for its place, one for its direction) and only 2 commands (1 mark). A limit like this on the **movement**, and not on the places that can be reached, is called a **nonholonomic constraint** (1 mark). The planner uses short arcs that the van can really drive, such as Reeds–Shepp paths, which may also go backwards (1 mark).

**Revise:** [[robotics/13-motion-planning|Motion Planning]].

</details>

## Question 2

### (a) Searching a forest
<!-- q: open id="e6d18d67" marks="7" -->

A child is lost in a forest reserve of 540,000 m². Small drones search it side by side. Each one sees a strip 6 m wide and flies at 5 m/s. The search must be finished in 1,800 s, and the drones don't disturb each other. How many must be working? On such a day each drone fails with a chance of 0.2. How many should be sent, so that enough of them work on average? (7 marks)

<details><summary>Solution</summary>

**What we know:** $A = 540{,}000$ m², $w = 6$ m, $v = 5$ m/s, $t = 1800$ s, $q = 0.2$. **What we want:** how many must work, $n = ?$, and how many to send, $N = ?$

$$\begin{aligned}
t &= \dfrac{A}{n\,w\,v} &&\text{put the values in} \\
1800 &= \dfrac{540{,}000}{n \times 6 \times 5} &&\text{multiply 6 by 5} \\
1800 &= \dfrac{540{,}000}{30n} &&\text{multiply both sides by 30n} \\
54{,}000n &= 540{,}000 &&\text{divide both sides by 54,000} \\
n &= \mathbf{10}
\end{aligned}$$

This earns (4 marks).

$$\begin{aligned}
\text{working} &= N\,(1 - q) &&\text{put the values in} \\
10 &= N \times (1 - 0.2) &&\text{subtract in the bracket} \\
10 &= N \times 0.8 &&\text{divide both sides by 0.8} \\
\mathbf{12.5} &= N
\end{aligned}$$

This earns (2 marks). Half a drone can't fly, so send **13** (1 mark). That is only the average. On a bad day more of them fail, so a careful team sends a few extra.

**Revise:** [[robotics/24-swarm-robotics|Swarm Robotics]].

</details>

### (b) How lazy is this robot?
<!-- q: open id="22df92c5" marks="5" -->

Robots in a hall decide by themselves when to sweep, with $P = \dfrac{s^2}{s^2 + \theta^2}$. When the dirt calls with $s = 4$, one of them starts with a chance of 0.2. Find its threshold $\theta$. How strongly must the dirt call for a chance of one half? (5 marks)

<details><summary>Solution</summary>

**What we know:** $s = 4$, $P = 0.2$. **What we want:** $\theta = ?$

$$\begin{aligned}
P &= \dfrac{s^2}{s^2 + \theta^2} &&\text{put the values in} \\
0.2 &= \dfrac{4^2}{4^2 + \theta^2} &&\text{square the 4 on top} \\
0.2 &= \dfrac{16}{4^2 + \theta^2} &&\text{square the 4 below} \\
0.2 &= \dfrac{16}{16 + \theta^2} &&\text{multiply both sides by the bottom} \\
0.2\,(16 + \theta^2) &= 16 &&\text{divide both sides by 0.2} \\
16 + \theta^2 &= 80 &&\text{take 16 from both sides} \\
\theta^2 &= 64 &&\text{take the square root of both sides} \\
\theta &= \mathbf{8}
\end{aligned}$$

This earns (4 marks). The chance is one half when $s$ is the same as $\theta$, so the dirt must call with $s = 8$ (1 mark).

**Revise:** [[robotics/24-swarm-robotics|Swarm Robotics]].

</details>

### (c) A message on the floor
<!-- q: open id="06965f59" marks="3" -->

The same robots never speak to each other. Yet they should not sweep a place that another one has just swept. Explain how ants would solve this. What is this way of working called, and how could the robots do it? (3 marks)

<details><summary>Solution</summary>

Ants leave a mark on the ground, a smell, and the others read it later. The ground carries the message (1 mark). This is called **stigmergy** (1 mark). Each robot could mark the squares that it has swept on a map that all of them share, and the others would keep away from marked squares until the marks fade (1 mark).

**Revise:** [[robotics/24-swarm-robotics|Swarm Robotics]].

</details>

## Question 3

A robot arm on wheels fills the shelves of a pharmacy. Its arm reaches 1.3 m from the shoulder, and the shoulder is 0.9 m above the floor.

### (a) One place for two shelves
<!-- q: open id="13fa4f56" marks="6" -->

The top shelf is 2.1 m high, and the bottom one is 0.4 m high. How far from each shelf may the shoulder stand, measured along the floor? Use $d_{\max} = \sqrt{R^2 - (h - h_s)^2}$. The robot wants to serve both shelves from one place, and use only 80% of the distance. How far away should it park? (6 marks)

<details><summary>Solution</summary>

**What we know:** $R = 1.3$ m, $h_s = 0.9$ m, $h = 2.1$ m for the top and $0.4$ m for the bottom. **What we want:** $d_{\text{top}} = ?$, $d_{\text{bottom}} = ?$, $d = ?$

$$\begin{aligned}
d_{\text{top}} &= \sqrt{R^2 - (h - h_s)^2} &&\text{put the values in} \\
d_{\text{top}} &= \sqrt{1.3^2 - (2.1 - 0.9)^2} &&\text{subtract in the bracket} \\
d_{\text{top}} &= \sqrt{1.3^2 - 1.2^2} &&\text{square the first} \\
d_{\text{top}} &= \sqrt{1.69 - 1.2^2} &&\text{square the second} \\
d_{\text{top}} &= \sqrt{1.69 - 1.44} &&\text{subtract} \\
d_{\text{top}} &= \sqrt{0.25} &&\text{take the square root} \\
d_{\text{top}} &= \mathbf{0.5 \text{ m}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
d_{\text{bottom}} &= \sqrt{R^2 - (h - h_s)^2} &&\text{put the values in} \\
d_{\text{bottom}} &= \sqrt{1.3^2 - (0.4 - 0.9)^2} &&\text{subtract in the bracket} \\
d_{\text{bottom}} &= \sqrt{1.3^2 - (-0.5)^2} &&\text{square the first} \\
d_{\text{bottom}} &= \sqrt{1.69 - (-0.5)^2} &&\text{square the second} \\
d_{\text{bottom}} &= \sqrt{1.69 - 0.25} &&\text{subtract} \\
d_{\text{bottom}} &= \sqrt{1.44} &&\text{take the square root} \\
d_{\text{bottom}} &= \mathbf{1.2 \text{ m}}
\end{aligned}$$

This earns (2 marks).

![A robot shoulder 0.9 metres high and a shelf wall. The top shelf at 2.1 metres can be reached from 0.5 metres, and the bottom shelf at 0.4 metres from 1.2 metres.](../../robotics/images/c561-m3-shelves.svg)

The top shelf is the strict one, so the place must suit it:

$$\begin{aligned}
d &= 0.8\,d_{\text{top}} &&\text{put the value in} \\
d &= 0.8 \times 0.5 &&\text{multiply} \\
d &= \mathbf{0.4 \text{ m}}
\end{aligned}$$

This earns (2 marks). From there the bottom shelf is easy too.

**Revise:** [[robotics/22-mobile-manipulation|Mobile Manipulation]].

</details>

### (b) An arm that can't keep up
<!-- q: open id="959f11c2" marks="5" -->

The hand must follow a moving belt at 0.6 m/s. Moving the base costs 5, and moving the arm costs 1. Share the speed with $v_b = v\,\dfrac{w_a}{w_b + w_a}$ and $v = v_b + v_a$. Then the engineer reads that this arm can give only 0.35 m/s. What must the base do now? (5 marks)

<details><summary>Solution</summary>

**What we know:** $v = 0.6$ m/s, $w_b = 5$, $w_a = 1$, and the arm gives at most 0.35 m/s. **What we want:** $v_b = ?$, $v_a = ?$, and the new $v_b = ?$

$$\begin{aligned}
v_b &= v\,\dfrac{w_a}{w_b + w_a} &&\text{put the values in} \\
v_b &= 0.6 \times \dfrac{1}{5 + 1} &&\text{add below} \\
v_b &= 0.6 \times \dfrac{1}{6} &&\text{multiply on top} \\
v_b &= \dfrac{0.6}{6} &&\text{divide} \\
v_b &= \mathbf{0.1 \text{ m/s}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
v &= v_b + v_a &&\text{put the values in} \\
0.6 &= 0.1 + v_a &&\text{take 0.1 from both sides} \\
\mathbf{0.5 \text{ m/s}} &= v_a
\end{aligned}$$

This earns (1 mark). The arm can't do 0.5 m/s. It gives its 0.35 m/s, and the base must do the rest:

$$\begin{aligned}
v &= v_b + v_a &&\text{put the values in} \\
0.6 &= v_b + 0.35 &&\text{take 0.35 from both sides} \\
\mathbf{0.25 \text{ m/s}} &= v_b
\end{aligned}$$

This earns (2 marks). This is what redundancy is good for: when one part is at its limit, the other one helps.

**Revise:** [[robotics/22-mobile-manipulation|Mobile Manipulation]].

</details>

### (c) The joint that went the long way
<!-- q: open id="78710da4" marks="4" -->

A joint stands at 175°, and its target is −170°. It should make a small move, but it swings nearly all the way round at full speed. Find the error that the simple program worked out, and the right error. What must be added to the program? (4 marks)

<details><summary>Solution</summary>

**What we know:** target $-170°$, angle $175°$. **What we want:** $e = ?$, and the short way $= ?$

$$\begin{aligned}
e &= \text{target} - \text{angle} &&\text{put the values in} \\
e &= -170 - 175 &&\text{subtract} \\
e &= \mathbf{-345°}
\end{aligned}$$

This earns (1 mark). A full turn changes nothing, so add 360° to find the short way:

$$\begin{aligned}
e_{\text{short}} &= e + 360 &&\text{put the value in} \\
e_{\text{short}} &= -345 + 360 &&\text{add} \\
e_{\text{short}} &= \mathbf{15°}
\end{aligned}$$

This earns (2 marks). The program must **wrap** the error: whenever it is outside −180° to 180°, add or take away 360° (1 mark).

**Revise:** [[robotics/11-robot-control|Robot Control]].

</details>

## Question 4

### (a) Share it among four motors
<!-- q: open id="b8d99693" marks="7" -->

The controller of a quadrotor asks for a lift of 24 N, a pitch twist of $\tau_p = -0.4$ N·m (nose down), a roll twist of $\tau_r = 0.4$ N·m (to the right), and no yaw. The arms are 0.2 m long. The front rotor gives $\dfrac{F}{4} + \dfrac{\tau_p}{2l}$ and the back one $\dfrac{F}{4} - \dfrac{\tau_p}{2l}$. The left one gives $\dfrac{F}{4} + \dfrac{\tau_r}{2l}$ and the right one $\dfrac{F}{4} - \dfrac{\tau_r}{2l}$. Find all four thrusts, and check them. Which way does the drone begin to move? (7 marks)

<details><summary>Solution</summary>

**What we know:** $F = 24$ N, $\tau_p = -0.4$ N·m, $\tau_r = 0.4$ N·m, $l = 0.2$ m. **What we want:** the three parts $= ?$, and the four thrusts $= ?$

$$\begin{aligned}
\text{lift part} &= \dfrac{F}{4} &&\text{put the value in} \\
\text{lift part} &= \dfrac{24}{4} &&\text{divide} \\
\text{lift part} &= \mathbf{6 \text{ N}}
\end{aligned}$$

$$\begin{aligned}
\text{pitch part} &= \dfrac{\tau_p}{2l} &&\text{put the values in} \\
\text{pitch part} &= \dfrac{-0.4}{2 \times 0.2} &&\text{multiply below} \\
\text{pitch part} &= \dfrac{-0.4}{0.4} &&\text{divide} \\
\text{pitch part} &= \mathbf{-1 \text{ N}}
\end{aligned}$$

$$\begin{aligned}
\text{roll part} &= \dfrac{\tau_r}{2l} &&\text{put the values in} \\
\text{roll part} &= \dfrac{0.4}{2 \times 0.2} &&\text{multiply below} \\
\text{roll part} &= \dfrac{0.4}{0.4} &&\text{divide} \\
\text{roll part} &= \mathbf{1 \text{ N}}
\end{aligned}$$

This earns (3 marks).

| Rotor | lift | pitch | roll | thrust |
| :-- | --: | --: | --: | --: |
| front | 6 | −1 | 0 | **5 N** |
| back | 6 | +1 | 0 | **7 N** |
| left | 6 | 0 | +1 | **7 N** |
| right | 6 | 0 | −1 | **5 N** |

This earns (2 marks). The check: 5 + 7 + 7 + 5 = 24 N ✓ (1 mark).

![A quadrotor from above. The front and right rotors give 5 newtons, the back and left rotors 7 newtons, and a wide arrow points forward and to the right.](../../robotics/images/c561-m3-mix.svg)

It leans forward and to the right, so it begins to move that way (1 mark).

**Revise:** [[robotics/23-unmanned-aerial-vehicles|Unmanned Aerial Vehicles]].

</details>

### (b) A drone that hangs too low
<!-- q: open id="5f92dd21" marks="4" -->

A student writes the height rule as $F = m\,k_p\,e$, and forgets the weight. Her drone stops climbing and hovers below its target. With $k_p = 3.27$ per second squared, how far below? Does a heavier drone hang lower? What must she add? (4 marks)

<details><summary>Solution</summary>

**What we know:** $k_p = 3.27$, $g = 9.81$ m/s², and in a hover $F = m g$. **What we want:** $e = ?$

$$\begin{aligned}
m\,k_p\,e &= m g &&\text{divide both sides by m} \\
k_p\,e &= g &&\text{put the values in} \\
3.27\,e &= 9.81 &&\text{divide both sides by 3.27} \\
e &= \mathbf{3 \text{ m}}
\end{aligned}$$

This earns (2 marks). No. The mass went out of the equation, so every drone with this rule hangs 3 m too low (1 mark). She must add the weight: $F = m\,(g + k_p e)$, and a part that slows the climb. Then the error can go to zero (1 mark).

**Revise:** [[robotics/23-unmanned-aerial-vehicles|Unmanned Aerial Vehicles]].

</details>

### (c) A picture from the past
<!-- q: open id="d13e9618" marks="4" -->

A drone flies at 12 m/s towards a mast. Each picture from its camera takes 0.08 s to arrive and be understood. How far has the drone flown since the picture was taken? The computer stamps each picture with the time at which it **arrives**. What is wrong with that, and what should it do? (4 marks)

<details><summary>Solution</summary>

**What we know:** $v = 12$ m/s, $t = 0.08$ s. **What we want:** $d = ?$

$$\begin{aligned}
d &= v t &&\text{put the values in} \\
d &= 12 \times 0.08 &&\text{multiply} \\
d &= \mathbf{0.96 \text{ m}}
\end{aligned}$$

This earns (2 marks). With the arrival time, the computer believes that the mast is almost a metre further away than it is (1 mark). It should stamp the picture when it is **taken**. Then it knows how old the picture is, and can work out where the drone is now (1 mark).

**Revise:** [[robotics/02-sensors-and-perception|Sensors and Perception]].

</details>

## Question 5

### (a) How far apart should the two eyes be?
<!-- q: open id="e83fc9c1" marks="5" -->

Two cameras with $f = 700$ pixels stand side by side on a cart. An object 4 m away should jump by 35 pixels from one picture to the other. How far apart must the cameras be? The smallest jump that the program can trust is 2 pixels. Up to which distance can this pair measure? (5 marks)

<details><summary>Solution</summary>

**What we know:** $f = 700$ pixels, $Z = 4$ m, $d = 35$ pixels; then $d = 2$ pixels. **What we want:** $B = ?$, and the greatest $Z = ?$

$$\begin{aligned}
Z &= \dfrac{f B}{d} &&\text{put the values in} \\
4 &= \dfrac{700 B}{35} &&\text{divide 700 by 35} \\
4 &= 20 B &&\text{divide both sides by 20} \\
\mathbf{0.2 \text{ m}} &= B
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
Z &= \dfrac{f B}{d} &&\text{put the values in} \\
Z &= \dfrac{700 \times 0.2}{2} &&\text{multiply on top} \\
Z &= \dfrac{140}{2} &&\text{divide} \\
Z &= \mathbf{70 \text{ m}}
\end{aligned}$$

This earns (2 marks). Close to 70 m it is only a rough guess, because one pixel more or less changes the answer very much.

**Revise:** [[robotics/21-robot-vision-and-visual-servoing|Robot Vision and Visual Servoing]].

</details>

### (b) Draw what the camera sees
<!-- q: sketch id="80a4b127" marks="6" -->

A camera on a robot's hand looks straight down at a tin, and the tin is in the middle of the picture. Then the hand slides to the right at 0.1 m/s. With $f = 600$ pixels and $Z = 0.5$ m, find how fast the tin moves in the picture, from $\dot u = -\dfrac{f}{Z}\,v_x$. Draw the picture at the start and half a second later, and write on each one where the tin is, counted from the middle. (6 marks)

<details><summary>Solution</summary>

**What we know:** $f = 600$ pixels, $Z = 0.5$ m, $v_x = 0.1$ m/s, half a second. **What we want:** $\dot u = ?$, and the move in half a second $= ?$

$$\begin{aligned}
\dot u &= -\dfrac{f}{Z}\,v_x &&\text{put the values in} \\
\dot u &= -\dfrac{600}{0.5} \times 0.1 &&\text{divide} \\
\dot u &= -1200 \times 0.1 &&\text{multiply} \\
\dot u &= \mathbf{-120 \text{ pixels a second}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\text{move} &= \dot u \times \text{time} &&\text{put the values in} \\
\text{move} &= -120 \times 0.5 &&\text{multiply} \\
\text{move} &= \mathbf{-60 \text{ pixels}}
\end{aligned}$$

This earns (1 mark).

![Two pictures from the camera. In the first the tin is in the middle. In the second, half a second later, it is 60 pixels to the left of the middle.](../../robotics/images/c561-m3-view.svg)

**What to check in your drawing:**

- At the start the tin is in the middle, at 0 (1 mark).
- Later it is to the **left** of the middle, although the hand went to the right (1 mark).
- The distance is marked as 60 pixels, and the tin is still the same size (1 mark).

**Revise:** [[robotics/21-robot-vision-and-visual-servoing|Robot Vision and Visual Servoing]].

</details>

### (c) When the tin can't be seen
<!-- q: open id="d3b77f68" marks="4" -->

The robot steers its hand by the camera. Give one cure for each trouble: (i) in the last three centimetres the fingers cover the tin, (ii) the tin slips out of the picture, (iii) the evening sun shines into the lens, (iv) the program follows only one point, and the hand must also be turned the right way. (4 marks)

<details><summary>Solution</summary>

1. Finish with touch, or with a blind move of a known, short length (1 mark).
2. Stop, move back until the tin is seen again, and start once more (1 mark).
3. Give the robot its own lamp, and shade the sun (1 mark).
4. Follow at least four points on the tin. One point fixes only right-left and up-down (1 mark).

**Revise:** [[robotics/21-robot-vision-and-visual-servoing|Robot Vision and Visual Servoing]].

</details>

## Question 6

### (a) Wheels that slip a little
<!-- q: open id="89e97640" marks="6" -->

A cart always stops a little too early, because its wheels slip on the tiles. The table shows how far it was sent, and how much was missing. Fit $y = a x$ with $a = \dfrac{\sum x y}{\sum x^2}$. How much should be added to a trip of 3 m? Would you use the same line for a trip of 50 m on sand?

| Sent $x$ (m) | Missing $y$ (cm) |
| --: | --: |
| 1 | 3 |
| 2 | 8 |
| 4 | 11 |

(6 marks)

<details><summary>Solution</summary>

**What we know:** the three trips. **What we want:** $a = ?$, and $y = ?$ for $x = 3$ m

| $x$ | $y$ | $x y$ | $x^2$ |
| --: | --: | --: | --: |
| 1 | 3 | 3 | 1 |
| 2 | 8 | 16 | 4 |
| 4 | 11 | 44 | 16 |
| **sum** | | **63** | **21** |

This earns (2 marks).

$$\begin{aligned}
a &= \dfrac{\sum x y}{\sum x^2} &&\text{put the sums in} \\
a &= \dfrac{63}{21} &&\text{divide} \\
a &= \mathbf{3 \text{ cm per metre}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
y &= a x &&\text{put the values in} \\
y &= 3 \times 3 &&\text{multiply} \\
y &= \mathbf{9 \text{ cm}}
\end{aligned}$$

This earns (1 mark). No. The cart has only learned short trips on tiles. On sand and at 50 m the line would still give an answer, but nothing supports it (1 mark).

**Revise:** [[robotics/26-machine-learning-in-robotics|Machine Learning in Robotics]].

</details>

### (b) A step that costs something
<!-- q: open id="d05fa81b" marks="5" -->

A robot learns the way to its charger. Its value for "go through the hall" is $Q = 3$. The step costs battery, so $r = -1$. The best value in the next room is 10. With $\gamma = 0.8$ and $\alpha = 0.5$, find the new value from $Q_{\text{new}} = Q + \alpha\,(r + \gamma\,Q_{\text{next}} - Q)$. The step earned less than nothing. Why did its value grow? (5 marks)

<details><summary>Solution</summary>

**What we know:** $Q = 3$, $r = -1$, $Q_{\text{next}} = 10$, $\gamma = 0.8$, $\alpha = 0.5$. **What we want:** $Q_{\text{new}} = ?$

$$\begin{aligned}
Q_{\text{new}} &= Q + \alpha\,(r + \gamma\,Q_{\text{next}} - Q) &&\text{put the values in} \\
Q_{\text{new}} &= 3 + 0.5 \times (-1 + 0.8 \times 10 - 3) &&\text{multiply in the bracket} \\
Q_{\text{new}} &= 3 + 0.5 \times (-1 + 8 - 3) &&\text{add in the bracket} \\
Q_{\text{new}} &= 3 + 0.5 \times (7 - 3) &&\text{subtract in the bracket} \\
Q_{\text{new}} &= 3 + 0.5 \times 4 &&\text{multiply} \\
Q_{\text{new}} &= 3 + 2 &&\text{add} \\
Q_{\text{new}} &= \mathbf{5}
\end{aligned}$$

This earns (4 marks). The step itself costs 1, but it leads to a room that is worth 10. The value of a step counts what comes after it too (1 mark).

**Revise:** [[robotics/26-machine-learning-in-robotics|Machine Learning in Robotics]].

</details>

### (c) The robot that stopped looking
<!-- q: open id="aa64311b" marks="4" -->

A robot waiter has three ways to carry a tray. The first way that it tried worked, and now it never tries another one. It drops 4 trays out of 10. Explain what it is missing. How does the $\varepsilon$-greedy rule cure this, and what does the cure cost? (4 marks)

<details><summary>Solution</summary>

It doesn't know whether another way is better, because it has never tried the others (1 mark). With $\varepsilon$-greedy it mostly uses the best way so far, but in a small share $\varepsilon$ of the tries, such as 1 in 10, it picks a way by chance (1 mark). So sooner or later the average of the best way shows itself, and the robot changes to it (1 mark). The cost: some of the tries by chance use a bad way, and a few more trays are dropped while it learns (1 mark).

**Revise:** [[robotics/26-machine-learning-in-robotics|Machine Learning in Robotics]].

</details>

## About this mock exam

We hold no past paper for LAG-SSG 561, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three LAG-SSG 561 mocks together touch every topic on the course page. The people, the robots and their numbers are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ccmas561_mocks.py`.
