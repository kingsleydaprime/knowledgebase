---
id: 0e04473f-0d0a-4f36-b5a4-4bfe6ca5cf3f
kind: exam
minutes: 120
choose: 4
---

# SSG 529 Mock Exam 1

Bumpy ground, a sliding door and a barber with one chair. This paper covers noise, easing, skinning, the fixed time step, frames of a queue, and animation software. Sit it closed book, on paper, in one go.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Take $g = 9.81$ m/s². Start every calculation with the formula, and give the unit. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) The height of the ground
<!-- q: open id="57b585e4" marks="8" -->

A game makes bumpy ground with value noise. In one square, the stored heights are $v_{00} = 0.4$, $v_{10} = 0.8$, $v_{01} = 0.6$ and $v_{11} = 0.2$, where the first number is across and the second is up. Find the height at $t_x = 0.5$, $t_y = 0.25$. Ease both with $s = t^2(3 - 2t)$. (8 marks)

<details><summary>Solution</summary>

**What we know:** $v_{00} = 0.4$, $v_{10} = 0.8$, $v_{01} = 0.6$, $v_{11} = 0.2$, $t_x = 0.5$, $t_y = 0.25$. **What we want:** $s_x,\ s_y = ?$, the bottom $b = ?$, the top $c = ?$, the height $h = ?$

$$\begin{aligned}
s_x &= t_x^2(3 - 2t_x) &&\text{put the values in} \\
s_x &= 0.5^2 \times (3 - 2 \times 0.5) &&\text{square 0.5} \\
s_x &= 0.25 (3 - 2 \times 0.5) &&\text{multiply 2 by 0.5} \\
s_x &= 0.25 (3 - 1) &&\text{subtract in the bracket} \\
s_x &= 0.25 \times 2 &&\text{multiply} \\
s_x &= \mathbf{0.5}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
s_y &= t_y^2(3 - 2t_y) &&\text{put the values in} \\
s_y &= 0.25^2 \times (3 - 2 \times 0.25) &&\text{square 0.25} \\
s_y &= 0.0625 (3 - 2 \times 0.25) &&\text{multiply 2 by 0.25} \\
s_y &= 0.0625 (3 - 0.5) &&\text{subtract in the bracket} \\
s_y &= 0.0625 \times 2.5 &&\text{multiply} \\
s_y &= \mathbf{0.15625}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
b &= v_{00} + s_x(v_{10} - v_{00}) &&\text{put the values in} \\
b &= 0.4 + 0.5 \times (0.8 - 0.4) &&\text{subtract in the bracket} \\
b &= 0.4 + 0.5 \times 0.4 &&\text{multiply} \\
b &= 0.4 + 0.2 &&\text{add} \\
b &= \mathbf{0.6}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
c &= v_{01} + s_x(v_{11} - v_{01}) &&\text{put the values in} \\
c &= 0.6 + 0.5 \times (0.2 - 0.6) &&\text{subtract in the bracket} \\
c &= 0.6 + 0.5 \times (-0.4) &&\text{multiply} \\
c &= 0.6 + (-0.2) &&\text{add} \\
c &= \mathbf{0.4}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
h &= b + s_y(c - b) &&\text{put the values in} \\
h &= 0.6 + 0.15625 \times (0.4 - 0.6) &&\text{subtract in the bracket} \\
h &= 0.6 + 0.15625 \times (-0.2) &&\text{multiply} \\
h &= 0.6 + (-0.03125) &&\text{add} \\
h &= \mathbf{0.56875}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[computer-graphics/27-procedural-modelling|Procedural Modelling]].

</details>

### (b) Rules that build shapes
<!-- q: open id="cae1ff43" marks="4" -->

What is procedural modelling? What does the **seed** do, and why does a game studio care about it? (4 marks)

<details><summary>Solution</summary>

> **Procedural modelling makes a shape from a rule, instead of a person placing every point.**

That earns (2 marks). The seed is the starting number for the random values (1 mark). The same seed always builds the same world, so a studio can send one small number instead of a huge map (1 mark).

**Revise:** [[computer-graphics/27-procedural-modelling|Procedural Modelling]].

</details>

### (c) Why ease at all?
<!-- q: open id="8f1cd414" marks="3" -->

What would you see in the ground if the heights were joined by straight lines instead of being eased? Why does easing fix it? (3 marks)

<details><summary>Solution</summary>

You would see a **crease** at every stored point, like folded paper (1 mark). The slope jumps there (1 mark). The eased curve is flat at both ends, so neighbouring pieces meet with the same slope, which is zero (1 mark).

**Revise:** [[computer-graphics/27-procedural-modelling|Procedural Modelling]].

</details>

## Question 2

### (a) The sliding door
<!-- q: open id="458097ff" marks="7" -->

A door slides from 20 cm to 80 cm in 4 seconds. The animator eases it with $s = t^2(3 - 2t)$, where $t$ is the fraction of the time that has passed. Find where the door is after 1 second, and compare it with a move at constant speed. (7 marks)

<details><summary>Solution</summary>

**What we know:** $A = 20$ cm, $B = 80$ cm, 1 s out of 4 s. **What we want:** $t = ?$, $s = ?$, $x = ?$

$$\begin{aligned}
t &= \dfrac{\text{time passed}}{\text{whole time}} &&\text{put the values in} \\
t &= \dfrac{1}{4} &&\text{divide} \\
t &= \mathbf{0.25}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
s &= t^2(3 - 2t) &&\text{put the values in} \\
s &= 0.25^2 \times (3 - 2 \times 0.25) &&\text{square 0.25} \\
s &= 0.0625 (3 - 2 \times 0.25) &&\text{multiply 2 by 0.25} \\
s &= 0.0625 (3 - 0.5) &&\text{subtract in the bracket} \\
s &= 0.0625 \times 2.5 &&\text{multiply} \\
s &= \mathbf{0.15625}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
x &= A + s(B - A) &&\text{put the values in} \\
x &= 20 + 0.15625 \times (80 - 20) &&\text{subtract in the bracket} \\
x &= 20 + 0.15625 \times 60 &&\text{multiply} \\
x &= 20 + 9.375 &&\text{add} \\
x &= \mathbf{29.375 \text{ cm}}
\end{aligned}$$

This earns (2 marks).

At constant speed, $x = ?$

$$\begin{aligned}
x &= A + t(B - A) &&\text{put the values in} \\
x &= 20 + 0.25 \times (80 - 20) &&\text{subtract in the bracket} \\
x &= 20 + 0.25 \times 60 &&\text{multiply} \\
x &= 20 + 15 &&\text{add} \\
x &= \mathbf{35 \text{ cm}}
\end{aligned}$$

This earns (1 mark).

The eased door is behind, because it starts slowly (1 mark).

**Revise:** [[computer-graphics/34-animation-and-simulation|Animation and Simulation]].

</details>

### (b) Two ways to get there
<!-- q: sketch id="1711571c" marks="5" -->

Draw a graph of position against time for the door, once at constant speed and once eased. (5 marks)

<details><summary>Solution</summary>

![A graph of the door's position. The constant speed line is straight. The eased curve starts flat, crosses the line halfway at 50 centimetres, and ends flat](../../computer-graphics/images/ssg529-m1-ease.svg)

**What to check in your drawing:**

- Both start at 20 cm and end at 80 cm (1 mark).
- Constant speed is a straight line (1 mark).
- The eased curve is flat at the start and at the end (2 marks).
- They cross at halfway: 2 s and 50 cm (1 mark).

**Revise:** [[computer-graphics/34-animation-and-simulation|Animation and Simulation]].

</details>

### (c) Keyframes
<!-- q: open id="705a3120" marks="3" -->

What is keyframe animation? What does the animator give, and what does the computer do? (3 marks)

<details><summary>Solution</summary>

> **In keyframe animation, important poses are stored at chosen times, and the frames between them are worked out.**

That earns (1 mark). The animator gives the key poses and their times (1 mark). The computer fills in the frames between them (1 mark).

**Revise:** [[computer-graphics/34-animation-and-simulation|Animation and Simulation]].

</details>

## Question 3

### (a) Skin on two bones
<!-- q: open id="3a635fbb" marks="6" -->

A point on a character's elbow follows two bones. Bone 1 alone would put it at $(6, 2)$, and bone 2 alone at $(4, 5)$. The weights are 0.6 and 0.4. Find where the point goes. (6 marks)

<details><summary>Solution</summary>

**What we know:** $w_1 = 0.6$, $w_2 = 0.4$, $\mathbf{v}_1 = (6, 2)$, $\mathbf{v}_2 = (4, 5)$. **What we want:** $x,\ y = ?$

The weights add up to 1, as they must (1 mark).

$$\begin{aligned}
x &= w_1x_1 + w_2x_2 &&\text{put the values in} \\
x &= 0.6 \times 6 + 0.4 \times 4 &&\text{multiply 0.6 by 6} \\
x &= 3.6 + 0.4 \times 4 &&\text{multiply} \\
x &= 3.6 + 1.6 &&\text{add} \\
x &= \mathbf{5.2}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
y &= w_1y_1 + w_2y_2 &&\text{put the values in} \\
y &= 0.6 \times 2 + 0.4 \times 5 &&\text{multiply 0.6 by 2} \\
y &= 1.2 + 0.4 \times 5 &&\text{multiply} \\
y &= 1.2 + 2 &&\text{add} \\
y &= \mathbf{3.2}
\end{aligned}$$

This earns (2 marks).

The point goes to **(5.2, 3.2)**, on the line between the two places, and nearer to bone 1's (1 mark).

**Revise:** [[computer-graphics/34-animation-and-simulation|Animation and Simulation]].

</details>

### (b) The sweet wrapper
<!-- q: open id="6adfbad3" marks="5" -->

A character twists a wrist by 180°, and the skin pinches to nothing, like the twisted end of a sweet wrapper. Why does this happen, and what method fixes it? Is the fix perfect? (5 marks)

<details><summary>Solution</summary>

At the twist, a point has half its weight on each bone (1 mark). One bone sends it to $(x, y)$, and the other, turned by 180°, sends it to $(-x, -y)$ (1 mark). The average is $(0, 0)$, so every point lands on the axis of the bone (1 mark).

**Dual quaternion skinning** blends the turns themselves, so the result is still a turn (1 mark). It isn't perfect: the skin bulges a little at the joint (1 mark).

**Revise:** [[computer-graphics/34-animation-and-simulation|Animation and Simulation]].

</details>

### (c) Put the foot on the step
<!-- q: open id="931f0157" marks="4" -->

What is inverse kinematics? Give two things that a game uses it for. (4 marks)

<details><summary>Solution</summary>

You say **where the hand or foot must be**, and the computer works out the **joint angles** that put it there (2 marks).

Two uses: feet that stand properly on stairs or rough ground, and hands that reach a door handle (2 marks).

**Revise:** [[computer-graphics/34-animation-and-simulation|Animation and Simulation]].

</details>

## Question 4

### (a) Steps and leftovers
<!-- q: open id="41783a4e" marks="8" -->

A game does its physics in fixed steps of 0.02 s, with an accumulator that starts at 0. Four frames take 0.05, 0.01, 0.03 and 0.025 s. For each frame, find how many physics steps run and what is left. Then find the final alpha. (8 marks)

<details><summary>Solution</summary>

In each frame, add the frame time. Then take away 0.02 as many times as you can (1 mark).

| Frame time (s) | In the accumulator | Steps | Left over |
| --- | --- | --- | --- |
| 0.05 | 0.05 | **2** | 0.01 |
| 0.01 | 0.02 | **1** | 0 |
| 0.03 | 0.03 | **1** | 0.01 |
| 0.025 | 0.035 | **1** | 0.015 |

Each row earns 1 (4 marks). The total is **5** steps (1 mark).

**What we know:** the leftover is 0.015 s, and the step is $h = 0.02$ s. **What we want:** $\alpha = ?$

$$\begin{aligned}
\alpha &= \dfrac{\text{leftover}}{h} &&\text{put the values in} \\
\alpha &= \dfrac{0.015}{0.02} &&\text{divide} \\
\alpha &= \mathbf{0.75}
\end{aligned}$$

This earns (1 mark).

So draw the picture three quarters of the way from the last physics state to the next (1 mark).

**Revise:** [[computer-graphics/34-animation-and-simulation|Animation and Simulation]].

</details>

### (b) Why a fixed step?
<!-- q: open id="95c5cfe0" marks="4" -->

Give two reasons why physics should use a fixed time step, instead of the time of each frame. (4 marks)

<details><summary>Solution</summary>

1. **It stays stable.** A long frame would make one huge step, and things could fly apart (2 marks).
2. **It gives the same result everywhere.** A slow phone and a fast laptop take the same steps, so the same jump lands in the same place (2 marks).

**Revise:** [[computer-graphics/34-animation-and-simulation|Animation and Simulation]].

</details>

### (c) Straight through the wall
<!-- q: open id="aa532858" marks="3" -->

A fast bullet passes through a thin wall in a game, with no hit. What is this called, why does it happen, and how is it fixed? (3 marks)

<details><summary>Solution</summary>

It is **tunnelling** (1 mark). In one frame the bullet is before the wall, and in the next it is already past it, so no frame sees them touch (1 mark). **Continuous collision detection** fixes it, by testing the whole path between the frames (1 mark).

**Revise:** [[computer-graphics/34-animation-and-simulation|Animation and Simulation]].

</details>

## Question 5

A barber has one chair. Customers arrive at 0, 2 and 6 minutes, and each haircut takes 4 minutes.

### (a) Three frames of the shop
<!-- q: sketch id="e9da8b7f" marks="8" -->

Work out when each haircut starts and ends. Then draw the shop at 3, 7 and 10 minutes. (8 marks)

<details><summary>Solution</summary>

Start $= \max(\text{arrival, last customer's end})$, and end = start + 4 (1 mark).

| Customer | Arrives | Starts | Ends | Waits |
| --- | --- | --- | --- | --- |
| 1 | 0 | 0 | 4 | 0 |
| 2 | 2 | 4 | 8 | 2 |
| 3 | 6 | 8 | 12 | 2 |

The table earns (3 marks).

![Three frames of the shop. At 3 minutes customer 1 is in the chair and 2 waits. At 7 minutes 2 is in the chair and 3 waits. At 10 minutes 3 is in the chair and nobody waits](../../computer-graphics/images/ssg529-m1-frames.svg)

**What to check in your drawing:**

- 3 minutes: customer 1 in the chair, customer 2 waiting (2 marks).
- 7 minutes: customer 2 in the chair, customer 3 waiting (1 mark).
- 10 minutes: customer 3 in the chair, nobody waiting (1 mark).

**Revise:** [[systems-simulation/44-animating-simulation-models|Animating Simulation Models]], [[systems-simulation/46-proof-animation|Proof Animation]].

</details>

### (b) Two good reasons
<!-- q: open id="8a4b4dec" marks="4" -->

Give the two jobs that an animation of a simulation model does, with an example of each from the barber's shop. (4 marks)

<details><summary>Solution</summary>

1. **Checking the model** (verification): you may see customer 2 sitting in the chair while customer 1 is still in it. That is a mistake in the logic (2 marks).
2. **Explaining the model** (communication): the owner watches the queue grow, and understands why a second chair may help, without reading a table (2 marks).

**Revise:** [[systems-simulation/44-animating-simulation-models|Animating Simulation Models]].

</details>

### (c) A quiet minute
<!-- q: open id="d909ceac" marks="3" -->

Haircuts end at 4, 8 and 12 minutes, and customers arrive at 0, 2 and 6. Does the picture change at 5 minutes? Explain. (3 marks)

<details><summary>Solution</summary>

**No** (1 mark). The picture changes only when an **event** happens: an arrival, a start or an end (1 mark). There is no event at 5 minutes, so everyone stays where they were at 4 minutes (1 mark).

**Revise:** [[systems-simulation/46-proof-animation|Proof Animation]], [[systems-simulation/44-animating-simulation-models|Animating Simulation Models]].

</details>

## Question 6

### (a) Three ways to connect
<!-- q: open id="eeae6f33" marks="6" -->

Simulation software can be joined to its animation in three ways. Name them, and say what each one is good for. (6 marks)

<details><summary>Solution</summary>

1. **Integrated:** the pictures run inside the simulator, on the same event calendar. Good for finding mistakes while you build (2 marks).
2. **Standalone (after the run):** another program replays a log of the events. Good for a client who doesn't have the simulator (2 marks).
3. **Reports only:** no pictures, just numbers. Good for a decision that needs averages and intervals (2 marks).

**Revise:** [[systems-simulation/45-animation-software|Animation Software]].

</details>

### (b) A working day in minutes
<!-- q: open id="d288f363" marks="5" -->

A simulated day lasts 480 minutes. It is replayed so that 4 simulated minutes pass in each second. (i) How long does the replay take? (ii) A client gives you only 60 seconds. How many simulated minutes must pass in each second? (5 marks)

<details><summary>Solution</summary>

**What we know:** $T = 480$ simulated minutes, and the rate is 4 simulated minutes per second. **What we want:** the replay time $w = ?$

$$\begin{aligned}
w &= \dfrac{T}{\text{rate}} &&\text{put the values in} \\
w &= \dfrac{480}{4} &&\text{divide} \\
w &= \mathbf{120 \text{ seconds}}
\end{aligned}$$

This earns (2 marks).

**(ii) What we want:** $\text{rate} = ?$ for $w = 60$ seconds.

$$\begin{aligned}
\text{rate} &= \dfrac{T}{w} &&\text{put the values in} \\
\text{rate} &= \dfrac{480}{60} &&\text{divide} \\
\text{rate} &= \mathbf{8 \text{ minutes per second}}
\end{aligned}$$

This earns (2 marks).

Always tell the audience the rate, or they will misjudge the waiting (1 mark).

**Revise:** [[systems-simulation/45-animation-software|Animation Software]], [[systems-simulation/44-animating-simulation-models|Animating Simulation Models]].

</details>

### (c) Shapes and events
<!-- q: open id="60e1daa2" marks="4" -->

In Proof Animation, what decides **when** a shape moves, and what decides **where** it goes? What happens between two events, and what does the playback speed change? (4 marks)

<details><summary>Solution</summary>

- **When:** the event times worked out by the model (1 mark).
- **Where:** the state of the thing, such as waiting or being served (1 mark).
- **Between events:** nothing moves (1 mark).
- **Playback speed:** only how quickly you watch. It never changes an event time (1 mark).

**Revise:** [[systems-simulation/46-proof-animation|Proof Animation]].

</details>

## About this mock exam

We hold no past paper for SSG 529, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three SSG 529 mocks together touch every topic on the course page. Every number is worked out, and every picture drawn, by `scripts/diagrams/ssg529_mocks.py`.
