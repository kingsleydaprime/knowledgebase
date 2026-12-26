---
id: 30b9f35c-2a54-4782-a311-9930ae1216aa
kind: exam
minutes: 120
choose: 4
---

# SSG 529 Mock Exam 2

A ridge of hills, a spinning turntable and a dropped ball. This paper covers midpoint displacement, turning smoothly, time-stepping, collisions, and finding a mistake in an animation. Sit it closed book, on paper, in one go.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Take $g = 9.81$ m/s². Start every calculation with the formula, and give the unit. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Growing a ridge
<!-- q: open id="e402005c" marks="6" -->

A ridge starts as two points: height 2 at $x = 0$ and height 6 at $x = 16$. Use midpoint displacement for two rounds. The offsets are $+4$ in round 1, then $-1$ (left) and $+2$ (right) in round 2. Find the three new heights. (6 marks)

<details><summary>Solution</summary>

**What we know:** $h_0 = 2$, $h_{16} = 6$, and the offsets. **What we want:** $h_8,\ h_4,\ h_{12} = ?$

$$\begin{aligned}
h_8 &= \dfrac{h_0 + h_{16}}{2} + \text{offset} &&\text{put the values in} \\
h_8 &= \dfrac{2 + 6}{2} + 4 &&\text{add on top} \\
h_8 &= \frac{8}{2} + 4 &&\text{divide} \\
h_8 &= 4 + 4 &&\text{add} \\
h_8 &= \mathbf{8}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
h_4 &= \dfrac{h_0 + h_8}{2} + \text{offset} &&\text{put the values in} \\
h_4 &= \dfrac{2 + 8}{2} + (-1) &&\text{add on top} \\
h_4 &= \frac{10}{2} + (-1) &&\text{divide} \\
h_4 &= 5 + (-1) &&\text{add} \\
h_4 &= \mathbf{4}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
h_{12} &= \dfrac{h_8 + h_{16}}{2} + \text{offset} &&\text{put the values in} \\
h_{12} &= \dfrac{8 + 6}{2} + 2 &&\text{add on top} \\
h_{12} &= \frac{14}{2} + 2 &&\text{divide} \\
h_{12} &= 7 + 2 &&\text{add} \\
h_{12} &= \mathbf{9}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[computer-graphics/27-procedural-modelling|Procedural Modelling]].

</details>

### (b) Draw the ridge
<!-- q: sketch id="a7b698e5" marks="5" -->

A ridge has heights 2, 8 and 6 at $x = 0, 8, 16$ after round 1. After round 2 it also has 4 at $x = 4$ and 9 at $x = 12$. Draw the ridge after each round on one set of axes. (5 marks)

<details><summary>Solution</summary>

![The ridge after round 1 has one peak at x equals 8. After round 2 it also bends down to 4 at x equals 4 and up to 9 at x equals 12](../../computer-graphics/images/ssg529-m2-ridge.svg)

**What to check in your drawing:**

- Round 1 has three points joined by two lines (1 mark).
- Round 2 has five points joined by four lines (2 marks).
- Round 2 goes through all three old points (1 mark).
- The highest point after round 2 is 9, at $x = 12$ (1 mark).

**Revise:** [[computer-graphics/27-procedural-modelling|Procedural Modelling]].

</details>

### (c) Smaller every time
<!-- q: open id="2f9bd87b" marks="4" -->

Why does the size of the offsets shrink with each round? What would the ridge look like if it didn't? (4 marks)

<details><summary>Solution</summary>

The first rounds make the big hills, so they need big offsets (1 mark). Later rounds add small bumps on the sides of the hills, so they need small ones (1 mark).

If every round used big offsets, points that are close together would have very different heights (1 mark). The ridge would be all spikes, not a hill (1 mark).

**Revise:** [[computer-graphics/27-procedural-modelling|Procedural Modelling]].

</details>

## Question 2

### (a) Halfway round
<!-- q: open id="6b4a4603" marks="8" -->

A turntable turns from 0° to 120° about the vertical axis. As quaternions, $q_0 = (1, 0, 0, 0)$ and $q_1 = (0.5, 0, 0, 0.866)$, and the angle between them is $\theta = 60°$. Use SLERP to find the quaternion at $t = 0.5$, and the angle it stands for. (8 marks)

<details><summary>Solution</summary>

**What we know:** $\theta = 60°$, $t = 0.5$. **What we want:** the weights $a,\ b = ?$, the first and last parts $w,\ z = ?$, the angle $\phi = ?$

$$\begin{aligned}
a &= \dfrac{\sin((1 - t)\theta)}{\sin\theta} &&\text{put the values in} \\
a &= \dfrac{\sin 30°}{\sin 60°} &&\text{find sin 30°} \\
a &= \frac{0.5}{\sin 60^\circ} &&\text{find sin 60°} \\
a &= \frac{0.5}{0.866025} &&\text{divide} \\
a &\approx \mathbf{0.5774}
\end{aligned}$$

This earns (2 marks).

At halfway the two weights are the same, so $b = 0.5774$ (1 mark).

$$\begin{aligned}
w &= a \times 1 + b \times 0.5 &&\text{put the values in} \\
w &= 0.5774 \times 1 + 0.5774 \times 0.5 &&\text{multiply 0.5774 by 1} \\
w &= 0.5774 + 0.5774 \times 0.5 &&\text{multiply} \\
w &= 0.5774 + 0.2887 &&\text{add} \\
w &\approx \mathbf{0.866}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
z &= a \times 0 + b \times 0.866 &&\text{put the values in} \\
z &= 0.5774 \times 0 + 0.5774 \times 0.866 &&\text{multiply 0.5774 by 0} \\
z &= 0 + 0.5774 \times 0.866 &&\text{multiply} \\
z &= 0 + 0.500028 &&\text{add} \\
z &\approx \mathbf{0.500}
\end{aligned}$$

This earns (1 mark).

A turn of $\phi$ about this axis has $w = \cos(\phi/2)$ and $z = \sin(\phi/2)$ (1 mark). Since $\cos 30° = 0.866$ and $\sin 30° = 0.5$, half the angle is 30°, so $\phi = \mathbf{60°}$ (1 mark). That is exactly halfway to 120° (1 mark).

**Revise:** [[computer-graphics/34-animation-and-simulation|Animation and Simulation]].

</details>

### (b) The long way round
<!-- q: open id="c96f8ba4" marks="4" -->

A head should turn by 10°, but it spins almost all the way round instead. What was forgotten before the SLERP, and what is the fix? (4 marks)

<details><summary>Solution</summary>

$q$ and $-q$ are the **same** turn (1 mark). If $q_0 \cdot q_1$ is **negative**, SLERP takes the long way between them (2 marks). The fix is to check the sign first, and to change the sign of one of them when it is negative (1 mark).

**Revise:** [[computer-graphics/34-animation-and-simulation|Animation and Simulation]].

</details>

### (c) Why not just average?
<!-- q: open id="aca410c7" marks="3" -->

Give one problem with each: (i) interpolating the three Euler angles, (ii) averaging two rotation matrices entry by entry. Which of the two gives something that isn't a rotation at all? (3 marks)

<details><summary>Solution</summary>

1. (i) The path wobbles, and it can lock up (gimbal lock) (1 mark).
2. (ii) The shape gets squashed on the way (1 mark).

Number **(ii)** isn't a rotation at all (1 mark).

**Revise:** [[computer-graphics/34-animation-and-simulation|Animation and Simulation]].

</details>

## Question 3

### (a) Drop a ball in two ways
<!-- q: open id="a7d0d3ef" marks="8" -->

A ball is dropped from rest at a height of 20 m. The step is $h = 0.2$ s. Find its height after 2 steps with semi-implicit Euler, and then with explicit Euler. (8 marks)

<details><summary>Solution</summary>

**What we know:** $y_0 = 20$ m, $v_0 = 0$, $a = -9.81$ m/s², $h = 0.2$ s. **What we want:** $v_1,\ y_1,\ v_2,\ y_2 = ?$

**Semi-implicit:** the speed first, then the height with the **new** speed (1 mark).

$$\begin{aligned}
v_1 &= v_0 + ah &&\text{put the values in} \\
v_1 &= 0 + (-9.81) \times 0.2 &&\text{multiply} \\
v_1 &= 0 + (-1.962) &&\text{add} \\
v_1 &= \mathbf{-1.962 \text{ m/s}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
y_1 &= y_0 + v_1h &&\text{put the values in} \\
y_1 &= 20 + (-1.962) \times 0.2 &&\text{multiply} \\
y_1 &= 20 + (-0.3924) &&\text{add} \\
y_1 &= \mathbf{19.6076 \text{ m}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
v_2 &= v_1 + ah &&\text{put the values in} \\
v_2 &= -1.962 + (-9.81) \times 0.2 &&\text{multiply} \\
v_2 &= -1.962 + (-1.962) &&\text{add} \\
v_2 &= \mathbf{-3.924 \text{ m/s}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
y_2 &= y_1 + v_2h &&\text{put the values in} \\
y_2 &= 19.6076 + (-3.924) \times 0.2 &&\text{multiply} \\
y_2 &= 19.6076 + (-0.7848) &&\text{add} \\
y_2 &\approx \mathbf{18.82 \text{ m}}
\end{aligned}$$

This earns (1 mark).

**Explicit:** the height moves with the **old** speed (1 mark). In step 1 the old speed is 0, so $y_1 = 20$ m (1 mark).

$$\begin{aligned}
y_2 &= y_1 + v_1h &&\text{put the values in} \\
y_2 &= 20 + (-1.962) \times 0.2 &&\text{multiply} \\
y_2 &= 20 + (-0.3924) &&\text{add} \\
y_2 &\approx \mathbf{19.61 \text{ m}}
\end{aligned}$$

This earns (1 mark).

**Revise:** [[computer-graphics/34-animation-and-simulation|Animation and Simulation]].

</details>

### (b) The spring that won't calm down
<!-- q: open id="dba59eb2" marks="4" -->

A mass on a spring, with no friction, swings wider and wider in a game until it flies off the screen. Which method was probably used, and why does it happen? Name two better ones. (4 marks)

<details><summary>Solution</summary>

**Explicit Euler** (1 mark). It adds a little energy in every step, and the extra energy grows (1 mark). **Semi-implicit Euler** (1 mark) and **velocity Verlet** (1 mark) keep the energy within limits.

**Revise:** [[computer-graphics/34-animation-and-simulation|Animation and Simulation]].

</details>

### (c) Boxes that jitter
<!-- q: open id="db4104d9" marks="3" -->

A stack of ten boxes in a game shakes slightly and never rests. Why? Give two things you can do about it. (3 marks)

<details><summary>Solution</summary>

The solver fixes the contacts one after another, a few times in each step, and never quite finishes (1 mark). Any two of these, 1 each (2 marks): run more solver iterations; put resting boxes to sleep; avoid a very heavy box on a very light one.

**Revise:** [[computer-graphics/34-animation-and-simulation|Animation and Simulation]].

</details>

## Question 4

Five objects lie along the $x$-axis of a game. Each one covers a range: A from 0 to 3, B from 2 to 5, C from 6 to 9, D from 8 to 10, and E from 4.5 to 7.

### (a) Which pairs could touch?
<!-- q: open id="2b047b0b" marks="7" -->

How many pairs are there in all? Use sweep and prune along $x$ to find which pairs need a closer test. Draw the ranges. (7 marks)

<details><summary>Solution</summary>

**What we know:** $n = 5$ objects. **What we want:** the number of pairs $N = ?$

$$\begin{aligned}
N &= \dfrac{n(n - 1)}{2} &&\text{put the values in} \\
N &= \dfrac{5 \times (5 - 1)}{2} &&\text{subtract on top} \\
N &= \frac{5 \times 4}{2} &&\text{multiply on top} \\
N &= \frac{20}{2} &&\text{divide} \\
N &= \mathbf{10}
\end{aligned}$$

This earns (2 marks).

![The five ranges drawn as bars on one line. A overlaps B, B overlaps E, E overlaps C, and C overlaps D](../../computer-graphics/images/ssg529-m2-sweep.svg)

Sort by the left end: A, B, E, C, D (1 mark). Then keep only the ranges that overlap: **A–B, B–E, E–C and C–D** (4 marks, 1 for each pair). The other 6 pairs can't touch, so they need no more work.

**Revise:** [[computer-graphics/34-animation-and-simulation|Animation and Simulation]].

</details>

### (b) Broad, then narrow
<!-- q: open id="7471cd2a" marks="4" -->

What are the broad phase and the narrow phase? Why use both? (4 marks)

<details><summary>Solution</summary>

- **Broad phase:** a quick, rough test that throws away pairs that are far apart (1 mark).
- **Narrow phase:** an exact test on the pairs that are left (1 mark).

The exact test is slow, and the number of pairs grows like the square of the number of objects (1 mark). So we use it only where it matters (1 mark).

**Revise:** [[computer-graphics/34-animation-and-simulation|Animation and Simulation]].

</details>

### (c) How far in one frame?
<!-- q: open id="5bd55018" marks="4" -->

A ball moves at 60 m/s. The game tests for collisions 50 times a second. A wall is 0.3 m thick. Find how far the ball moves between two tests, and say what can go wrong. (4 marks)

<details><summary>Solution</summary>

**What we know:** $v = 60$ m/s, $f = 50$ tests per second. **What we want:** $d = ?$

$$\begin{aligned}
d &= \dfrac{v}{f} &&\text{put the values in} \\
d &= \dfrac{60}{50} &&\text{divide} \\
d &= \mathbf{1.2 \text{ m}}
\end{aligned}$$

This earns (2 marks).

It moves 1.2 m, and the wall is only 0.3 m thick (1 mark). So it can jump right over the wall between two tests, and no hit is seen (1 mark).

**Revise:** [[computer-graphics/34-animation-and-simulation|Animation and Simulation]].

</details>

## Question 5

At a bus ticket window, customers arrive at 0, 1 and 5 minutes. Each one takes 3 minutes to serve, and there is one window.

### (a) One of these frames is lying
<!-- q: open id="6385dc01" marks="6" -->

An animation shows: at 2 minutes, customer 2 is at the window; at 4 minutes, customer 2 is at the window; at 5.5 minutes, customer 3 is waiting. Which frame is wrong? What is the likely mistake in the animation? (6 marks)

<details><summary>Solution</summary>

The service times are:

- Customer 1: 0 to 3 (1 mark).
- Customer 2: arrives at 1, served from 3 to 6 (1 mark).
- Customer 3: arrives at 5, served from 6 to 9 (1 mark).

The frame at **2 minutes** is wrong (1 mark). Customer 1 is at the window until 3, so customer 2 should be waiting (1 mark). The animation probably moves a customer to the window when they **arrive**, not when the window becomes **free** (1 mark).

**Revise:** [[systems-simulation/44-animating-simulation-models|Animating Simulation Models]].

</details>

### (b) Customer 2, step by step
<!-- q: sketch id="5bf9952b" marks="5" -->

Customer 2 arrives at 1 minute, is served from 3 to 6 minutes, and leaves. Draw a graph of where customer 2 is against time: 0 outside, 1 queue, 2 window, 3 gone. (5 marks)

<details><summary>Solution</summary>

![A step graph of customer 2. Outside until 1 minute, in the queue from 1 to 3, at the window from 3 to 6, then gone](../../computer-graphics/images/ssg529-m2-steps.svg)

**What to check in your drawing:**

- It is flat between events, with a jump at each event (2 marks).
- The jumps are at 1, 3 and 6 minutes (2 marks).
- There is no slanted line (1 mark).

**Revise:** [[systems-simulation/46-proof-animation|Proof Animation]].

</details>

### (c) It looks right
<!-- q: open id="6603dfcb" marks="4" -->

"The animation looks smooth and natural, so the model is right." What is wrong with this? What should be checked instead? (4 marks)

<details><summary>Solution</summary>

A model with the wrong numbers in it moves just as smoothly as a right one (2 marks). Check the results: compare them with a hand calculation or a formula (1 mark), and with data from the real ticket office (1 mark).

**Revise:** [[systems-simulation/44-animating-simulation-models|Animating Simulation Models]].

</details>

## Question 6

### (a) Three layers
<!-- q: open id="9db17fe6" marks="6" -->

Any animated simulation has three layers. Name each one, and say what it holds. (6 marks)

<details><summary>Solution</summary>

1. **Model logic:** the events, the states and the statistics (2 marks).
2. **Animation layer:** which picture goes with which state (2 marks).
3. **Playback:** the speed, the pause and the frame-by-frame buttons (2 marks).

**Revise:** [[systems-simulation/45-animation-software|Animation Software]].

</details>

### (b) Pick the right way
<!-- q: open id="31635d5d" marks="5" -->

Choose integrated animation, standalone replay or reports only for each job, and give the reason. (i) You are still building the model, and something looks odd. (ii) A client without the simulator wants to see last week's run. For (iii) a manager must choose between 3 and 4 cashiers, only name the choice. (5 marks)

<details><summary>Solution</summary>

1. (i) **Integrated** (1 mark). The pictures use the same calendar as the model, so you see exactly what the model does (1 mark).
2. (ii) **Standalone replay** (1 mark). It needs only the log of the events (1 mark).
3. (iii) **Reports only** (1 mark). The choice needs average waits with intervals, not one run on a screen.

**Revise:** [[systems-simulation/45-animation-software|Animation Software]].

</details>

### (c) How long does the wait look?
<!-- q: open id="6601ea94" marks="4" -->

A replay shows 90 simulated minutes in 30 seconds. Find how many simulated minutes pass in each second. Then find for how long the viewer sees a wait of 12 minutes. (4 marks)

<details><summary>Solution</summary>

**What we know:** $T = 90$ minutes, $w = 30$ seconds. **What we want:** $\text{rate} = ?$, the time on screen $d = ?$

$$\begin{aligned}
\text{rate} &= \dfrac{T}{w} &&\text{put the values in} \\
\text{rate} &= \dfrac{90}{30} &&\text{divide} \\
\text{rate} &= \mathbf{3 \text{ minutes per second}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
d &= \dfrac{\text{wait}}{\text{rate}} &&\text{put the values in} \\
d &= \dfrac{12}{3} &&\text{divide} \\
d &= \mathbf{4 \text{ seconds}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[systems-simulation/44-animating-simulation-models|Animating Simulation Models]], [[systems-simulation/46-proof-animation|Proof Animation]].

</details>

## About this mock exam

We hold no past paper for SSG 529, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three SSG 529 mocks together touch every topic on the course page. Every number is worked out, and every picture drawn, by `scripts/diagrams/ssg529_mocks.py`.
