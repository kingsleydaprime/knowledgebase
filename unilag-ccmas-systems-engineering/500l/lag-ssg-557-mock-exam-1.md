---
id: e34df688-827e-4f30-9ce2-1b8a61c1f8e2
kind: exam
minutes: 120
choose: 4
---

# LAG-SSG 557 Mock Exam 1

This paper covers feedback and its use, digital control, LQR, the H2 and H-infinity norms, systems with two inputs, the Nyquist criterion and fuzzy control. Sit it closed book, on paper, in one go. You need a calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) When the voltage falls
<!-- q: open id="113ce38b" marks="6" -->

A fan is run by a controller, and the gain round the loop is 9. Its output, as a share of what is asked for, is $T = \dfrac{L}{1 + L}$. Then the supply voltage falls, and the loop gain drops to 4.5. By what percentage does the output change? What would the change be without feedback? (6 marks)

<details><summary>Solution</summary>

**What we know:** $L = 9$, then $L = 4.5$. **What we want:** both values of $T = ?$, change $= ?$

$$\begin{aligned}
T &= \dfrac{L}{1 + L} &&\text{put the first value in} \\
T &= \dfrac{9}{1 + 9} &&\text{add below} \\
T &= \dfrac{9}{10} &&\text{divide} \\
T &= \mathbf{0.9}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
T &= \dfrac{L}{1 + L} &&\text{put the second value in} \\
T &= \dfrac{4.5}{1 + 4.5} &&\text{add below} \\
T &= \dfrac{4.5}{5.5} &&\text{divide} \\
T &= \mathbf{0.818}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\text{change} &= \dfrac{\text{new} - \text{old}}{\text{old}} \times 100\% &&\text{put the values in} \\
\text{change} &= \dfrac{0.818 - 0.9}{0.9} \times 100\% &&\text{subtract on top} \\
\text{change} &= \dfrac{-0.082}{0.9} \times 100\% &&\text{divide} \\
\text{change} &= -0.091 \times 100\% &&\text{multiply} \\
\text{change} &= \mathbf{-9.1\%}
\end{aligned}$$

This earns (2 marks). Without feedback the output falls by half, which is 50% (1 mark).

**Revise:** [[control-theory/30-sensitivity-to-parameter-changes-1|Sensitivity to Parameter Changes 1]].

</details>

### (b) Draw the tank
<!-- q: sketch id="ca5eec41" marks="5" -->

A pump fills a tank on a roof. A sensor measures the level, and a controller switches the pump's speed so that the level stays where the owner wants it. People open taps and take water out. Draw the block diagram of the loop, and mark the reference, the error, the plant, the sensor and the disturbance. (5 marks)

<details><summary>Solution</summary>

![The loop of the roof tank. The wanted level goes into a comparator, the error goes to the controller, then to the pump and tank. Open taps act as a disturbance on the tank, and the sensor feeds the level back with a minus sign.](../../control-theory/images/ssg557-m1-tank.svg)

**What to check in your drawing:**

- The wanted level enters a comparator, and the measured level is taken away there (1 mark).
- The error is the arrow from the comparator to the controller (1 mark).
- The plant is the pump and tank, after the controller (1 mark).
- The open taps push on the plant from outside the loop (1 mark).
- The sensor is in the path that goes back (1 mark).

**Revise:** [[control-theory/01-what-control-theory-is-1|What Control Theory Is 1]].

</details>

### (c) What feedback buys
<!-- q: open id="54154b88" marks="4" -->

Give two things that a closed loop can do and an open loop can't. Then give two ways in which feedback can go wrong. (4 marks)

<details><summary>Solution</summary>

- It pushes back against a disturbance that nobody planned for (1 mark).
- It still gives nearly the right output when the plant is not what we thought, and it can hold an unstable plant steady (1 mark).
- With too much gain or delay, a loop can swing, or become unstable (1 mark).
- It believes its sensor. If the sensor reads wrongly, the loop holds the wrong value perfectly (1 mark).

**Revise:** [[control-theory/01-what-control-theory-is-1|What Control Theory Is 1]], [[control-theory/30-sensitivity-to-parameter-changes-1|Sensitivity to Parameter Changes 1]].

</details>

## Question 2

### (a) The price of holding
<!-- q: open id="e7bc58e9" marks="6" -->

A drone's loop crosses over at 4 rad/s with a phase margin of 50°. Its computer updates the motors every 0.1 s and holds the value in between. The hold costs a phase of about $\dfrac{\omega_c T}{2}$ radians. How much margin is left? (6 marks)

<details><summary>Solution</summary>

**What we know:** $\omega_c = 4$ rad/s, $T = 0.1$ s, margin 50°. One radian is 57.3°. **What we want:** lag $= ?$, new $PM = ?$

$$\begin{aligned}
\text{lag} &= \dfrac{\omega_c T}{2} &&\text{put the values in} \\
\text{lag} &= \dfrac{4 \times 0.1}{2} &&\text{multiply on top} \\
\text{lag} &= \dfrac{0.4}{2} &&\text{divide} \\
\text{lag} &= \mathbf{0.2 \text{ rad}}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
\text{lag in degrees} &= \text{lag} \times 57.3° &&\text{put the value in} \\
\text{lag in degrees} &= 0.2 \times 57.3° &&\text{multiply} \\
\text{lag in degrees} &= \mathbf{11.5°}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
PM &= \text{old margin} - \text{lag} &&\text{put the values in} \\
PM &= 50° - 11.5° &&\text{subtract} \\
PM &= \mathbf{38.5°}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[control-theory/82-digital-control-1|Digital Control 1]].

</details>

### (b) A ghost in the sensor
<!-- q: open id="798968f9" marks="5" -->

A motor shakes at 95 Hz. A sensor on it is read 100 times a second. What frequency does the computer see? Name this effect, and say what must be added, and where. Why can't software remove it afterwards? (5 marks)

<details><summary>Solution</summary>

**What we know:** $f = 95$ Hz, $f_s = 100$ Hz. **What we want:** $f_\text{seen} = ?$

$$\begin{aligned}
f_\text{seen} &= |f_s - f| &&\text{put the values in} \\
f_\text{seen} &= |100 - 95| &&\text{subtract} \\
f_\text{seen} &= \mathbf{5 \text{ Hz}}
\end{aligned}$$

This earns (2 marks). The effect is **aliasing** (1 mark).

- Add a low-pass filter, called an anti-aliasing filter, **before** the converter that reads the sensor (1 mark).
- After sampling, the false 5 Hz wave gives exactly the same numbers as a true one, so no program can tell them apart (1 mark).

**Revise:** [[control-theory/82-digital-control-1|Digital Control 1]].

</details>

### (c) Steps in the reading
<!-- q: open id="fbe9c0ec" marks="4" -->

An 8-bit converter covers 0 to 5.12 V. A temperature sensor gives 0.01 V for each degree. How many volts is one step of the converter, and how many degrees? (4 marks)

<details><summary>Solution</summary>

**What we know:** 8 bits, so $2^8 = 256$ steps; range 5.12 V; 0.01 V a degree. **What we want:** one step in volts $= ?$, in degrees $= ?$

$$\begin{aligned}
\text{step} &= \dfrac{\text{range}}{2^n} &&\text{put the values in} \\
\text{step} &= \dfrac{5.12}{256} &&\text{divide} \\
\text{step} &= \mathbf{0.02 \text{ V}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\text{degrees} &= \dfrac{\text{step}}{\text{volts a degree}} &&\text{put the values in} \\
\text{degrees} &= \dfrac{0.02}{0.01} &&\text{divide} \\
\text{degrees} &= \mathbf{2 \text{ degrees}}
\end{aligned}$$

This earns (2 marks). A change smaller than 2 °C can pass without being seen.

**Revise:** [[control-theory/82-digital-control-1|Digital Control 1]].

</details>

## Question 3

### (a) What is too much?
<!-- q: open id="c25fb13e" marks="4" -->

A robot cart may be at most 0.5 m from its line, and its motor may push with at most 20 N. Use Bryson's rule to choose $q$ and $r$ for an LQR. (4 marks)

<details><summary>Solution</summary>

**What we know:** largest $x = 0.5$ m, largest $u = 20$ N. **What we want:** $q = ?$, $r = ?$

$$\begin{aligned}
q &= \dfrac{1}{x_{\max}^2} &&\text{put the value in} \\
q &= \dfrac{1}{0.5^2} &&\text{square} \\
q &= \dfrac{1}{0.25} &&\text{divide} \\
q &= \mathbf{4}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
r &= \dfrac{1}{u_{\max}^2} &&\text{put the value in} \\
r &= \dfrac{1}{20^2} &&\text{square} \\
r &= \dfrac{1}{400} &&\text{divide} \\
r &= \mathbf{0.0025}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[control-theory/78-lqr-1|LQR 1]].

</details>

### (b) A balloon that runs away
<!-- q: open id="f7dbde05" marks="7" -->

The height of a balloon near its target obeys $\dot x = 2x + u$. The cost is $J = \int_0^\infty (5x^2 + u^2)\,dt$. The Riccati equation for one state is $2aP - \dfrac{b^2P^2}{r} + q = 0$. Find $P$, the gain $K = \dfrac{bP}{r}$ and the closed-loop pole. Is the loop stable? (7 marks)

<details><summary>Solution</summary>

**What we know:** $a = 2$, $b = 1$, $q = 5$, $r = 1$. **What we want:** $P = ?$, $K = ?$, pole $= ?$

$$\begin{aligned}
2aP - \dfrac{b^2P^2}{r} + q &= 0 &&\text{put the values in} \\
4P - P^2 + 5 &= 0 &&\text{multiply every term by $-1$} \\
P^2 - 4P - 5 &= 0 &&\text{factorise} \\
(P - 5)(P + 1) &= 0 &&\text{take the positive root} \\
P &= \mathbf{5}
\end{aligned}$$

This earns (4 marks): one for the values, two for the roots, and one for choosing the positive one.

$$\begin{aligned}
K &= \dfrac{bP}{r} &&\text{put the values in} \\
K &= \dfrac{1 \times 5}{1} &&\text{multiply on top} \\
K &= \dfrac{5}{1} &&\text{divide} \\
K &= \mathbf{5}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\text{pole} &= a - bK &&\text{put the values in} \\
\text{pole} &= 2 - 1 \times 5 &&\text{multiply} \\
\text{pole} &= 2 - 5 &&\text{subtract} \\
\text{pole} &= \mathbf{-3}
\end{aligned}$$

The pole earns (1 mark). It is negative, so the loop is stable (1 mark), though the balloon alone was not.

**Revise:** [[control-theory/78-lqr-1|LQR 1]].

</details>

### (c) A promise that got lost
<!-- q: open id="fa8e5789" marks="4" -->

What gain margin and phase margin does every LQR design have? An engineer adds a Kalman filter, because only one state is measured. What is the new controller called, what happens to those margins, and what should the engineer do? (4 marks)

<details><summary>Solution</summary>

- LQR: the gain may grow without limit or fall to half, and the phase margin is at least 60° (1 mark).
- With a Kalman filter it is called **LQG** (1 mark).
- LQG has no guaranteed margins (1 mark).
- So work out the real margins, and if they are poor, use loop transfer recovery, which detunes the filter to win them back (1 mark).

**Revise:** [[control-theory/80-lqg-and-mpc-1|LQG and MPC 1]].

</details>

## Question 4

### (a) Two numbers for one box
<!-- q: open id="21e15b87" marks="6" -->

The heat of the sun reaches a battery box through $G(s) = \dfrac{4}{s + 8}$. Find $\|G\|_\infty$ and $\|G\|_2$. (6 marks)

<details><summary>Solution</summary>

**What we know:** $b = 4$, $a = 8$. **What we want:** $\|G\|_\infty = ?$, $\|G\|_2 = ?$

$$\begin{aligned}
\|G\|_\infty &= \dfrac{b}{a} &&\text{put the values in} \\
\|G\|_\infty &= \dfrac{4}{8} &&\text{divide} \\
\|G\|_\infty &= \mathbf{0.5}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\|G\|_2 &= \dfrac{b}{\sqrt{2a}} &&\text{put the values in} \\
\|G\|_2 &= \dfrac{4}{\sqrt{2 \times 8}} &&\text{multiply below} \\
\|G\|_2 &= \dfrac{4}{\sqrt{16}} &&\text{take the square root} \\
\|G\|_2 &= \dfrac{4}{4} &&\text{divide} \\
\|G\|_2 &= \mathbf{1}
\end{aligned}$$

The formula earns 2 and the answer earns 2, so that is (4 marks).

**Revise:** [[control-theory/118-h2-and-h-infinity-control|H2 and H-Infinity Control]].

</details>

### (b) Choose the norm
<!-- q: open id="72948aa9" marks="4" -->

Say which norm to make small, with a reason: (i) a crane swings loads over a busy road; (ii) a camera on a pole takes thousands of pictures, and small random shaking blurs them a little. (4 marks)

<details><summary>Solution</summary>

- (i) The H-infinity norm (1 mark). One big swing can kill somebody, so the worst case decides (1 mark).
- (ii) The H2 norm (1 mark). The shaking is random and goes on all day, so the usual size matters, not one bad moment (1 mark).

**Revise:** [[control-theory/118-h2-and-h-infinity-control|H2 and H-Infinity Control]].

</details>

### (c) Good enough?
<!-- q: open id="bffd3486" marks="5" -->

At one frequency, a loop has $|S| = 0.7$ and $|T| = 0.5$. The weights are $W_1 = 0.8$ for performance and $W_2 = 0.6$ for the model error. Test robust performance. Then the model error grows, and $W_2$ becomes 1. Which of the three tests still pass? (5 marks)

<details><summary>Solution</summary>

**What we know:** $|S| = 0.7$, $|T| = 0.5$, $W_1 = 0.8$, $W_2 = 0.6$. **What we want:** $|W_1S| + |W_2T| = ?$

$$\begin{aligned}
|W_1S| + |W_2T| &= W_1|S| + W_2|T| &&\text{put the values in} \\
|W_1S| + |W_2T| &= 0.8 \times 0.7 + 0.6 \times 0.5 &&\text{multiply the first pair} \\
|W_1S| + |W_2T| &= 0.56 + 0.6 \times 0.5 &&\text{multiply the second pair} \\
|W_1S| + |W_2T| &= 0.56 + 0.3 &&\text{add} \\
|W_1S| + |W_2T| &= \mathbf{0.86}
\end{aligned}$$

It is under 1, so it passes (2 marks). With $W_2 = 1$, $|W_2T|$ is 0.5:

- Nominal performance passes: 0.56 is under 1 (1 mark).
- Robust stability passes: 0.5 is under 1 (1 mark).
- Robust performance fails: 0.56 and 0.5 add up to 1.06 (1 mark).

**Revise:** [[control-theory/118-h2-and-h-infinity-control|H2 and H-Infinity Control]].

</details>

## Question 5

Two tanks stand one above the other. Pump 1 fills the upper tank, which drains into the lower one. Pump 2 fills the lower tank. Their levels obey $\dot x_1 = -2x_1 + u_1$ and $\dot x_2 = 2x_1 - x_2 + u_2$. Only the lower level is measured.

### (a) Into matrices
<!-- q: open id="9d094a93" marks="5" -->

Write $\dot x_1 = -2x_1 + u_1$ and $\dot x_2 = 2x_1 - x_2 + u_2$, with $y = x_2$, in the form $\dot{\mathbf{x}} = A\mathbf{x} + B\mathbf{u}$, $y = C\mathbf{x}$. How many inputs, outputs and states are there? (5 marks)

<details><summary>Solution</summary>

$$A = \begin{bmatrix} -2 & 0 \\ 2 & -1 \end{bmatrix}, \qquad B = \begin{bmatrix} 1 & 0 \\ 0 & 1 \end{bmatrix}, \qquad C = \begin{bmatrix} 0 & 1 \end{bmatrix}$$

- $A$ is right (2 marks), $B$ is right (1 mark), and $C$ is right (1 mark).
- Two inputs, one output, two states (1 mark).

**Revise:** [[control-theory/56-state-space-1|State Space 1]].

</details>

### (b) Where do the levels settle?
<!-- q: open id="b5034ad6" marks="4" -->

For $\dot x_1 = -2x_1 + u_1$ and $\dot x_2 = 2x_1 - x_2 + u_2$, the pumps are held at $u_1 = 4$ and $u_2 = 1$. Find the two steady levels. (4 marks)

<details><summary>Solution</summary>

**What we know:** $u_1 = 4$, $u_2 = 1$. When nothing changes, both rates are 0. **What we want:** $x_1 = ?$, $x_2 = ?$

$$\begin{aligned}
0 &= -2x_1 + u_1 &&\text{put the value in} \\
0 &= -2x_1 + 4 &&\text{add $2x_1$ to both sides} \\
2x_1 &= 4 &&\text{divide both sides by 2} \\
x_1 &= \mathbf{2}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
0 &= 2x_1 - x_2 + u_2 &&\text{put the values in} \\
0 &= 2(2) - x_2 + 1 &&\text{multiply} \\
0 &= 4 - x_2 + 1 &&\text{add the numbers} \\
0 &= 5 - x_2 &&\text{add $x_2$ to both sides} \\
x_2 &= \mathbf{5}
\end{aligned}$$

This earns (2 marks). Pump 1 moved both levels. That is **coupling**.

**Revise:** [[control-theory/56-state-space-1|State Space 1]].

</details>

### (c) How much more gain?
<!-- q: open id="91de2bbc" marks="6" -->

A stable plant is in a loop with the gain $K = 2$. Its Nyquist plot crosses the negative real axis once, at $-0.4$. Is the closed loop stable? Find the gain margin and the biggest $K$ allowed. How many unstable poles does the closed loop have when $K = 8$? (6 marks)

<details><summary>Solution</summary>

**What we know:** $P = 0$, crossing at $-0.4$ when $K = 2$. **What we want:** $Z = ?$, $GM = ?$, $K_{\max} = ?$

The crossing is to the right of $-1$, so the curve doesn't go round $-1$ and $N = 0$. Then $Z = N + P = 0$, and the loop is stable (1 mark).

$$\begin{aligned}
GM &= \dfrac{1}{\text{size of the crossing}} &&\text{put the value in} \\
GM &= \dfrac{1}{0.4} &&\text{divide} \\
GM &= \mathbf{2.5}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
K_{\max} &= K \times GM &&\text{put the values in} \\
K_{\max} &= 2 \times 2.5 &&\text{multiply} \\
K_{\max} &= \mathbf{5}
\end{aligned}$$

This earns (1 mark). At $K = 8$ the crossing is four times as far, at $-1.6$. The point $-1$ is now inside, and with the mirror half the curve goes round it twice, so $N = 2$ (1 mark) and $Z = 2$ unstable poles (1 mark).

**Revise:** [[control-theory/49-nyquist-1|Nyquist 1]].

</details>

## Question 6

### (a) A fan that understands "warm"
<!-- q: open id="8ae66305" marks="7" -->

A room has these fuzzy sets: "warm" rises from 0 at 22 °C to 1 at 26 °C and falls to 0 at 30 °C; "hot" rises from 0 at 26 °C to 1 at 30 °C. The rules are: if warm, run the fan at 60%; if hot, run it at 100%. The room is at 27 °C. Find both memberships, and the speed of the fan by the weighted average. (7 marks)

<details><summary>Solution</summary>

**What we know:** $T = 27$ °C, slopes 4 °C wide, settings 60% and 100%. **What we want:** $\mu_\text{warm} = ?$, $\mu_\text{hot} = ?$, $u = ?$

$$\begin{aligned}
\mu_\text{warm} &= \dfrac{|T - \text{foot}|}{\text{width}} &&\text{put the values in} \\
\mu_\text{warm} &= \dfrac{|27 - 30|}{4} &&\text{subtract on top} \\
\mu_\text{warm} &= \dfrac{3}{4} &&\text{divide} \\
\mu_\text{warm} &= \mathbf{0.75}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\mu_\text{hot} &= \dfrac{|T - \text{foot}|}{\text{width}} &&\text{put the values in} \\
\mu_\text{hot} &= \dfrac{|27 - 26|}{4} &&\text{subtract on top} \\
\mu_\text{hot} &= \dfrac{1}{4} &&\text{divide} \\
\mu_\text{hot} &= \mathbf{0.25}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
u &= \dfrac{s_1u_1 + s_2u_2}{s_1 + s_2} &&\text{put the values in} \\
u &= \dfrac{0.75 \times 60 + 0.25 \times 100}{0.75 + 0.25} &&\text{multiply the first pair} \\
u &= \dfrac{45 + 0.25 \times 100}{0.75 + 0.25} &&\text{multiply the second pair} \\
u &= \dfrac{45 + 25}{0.75 + 0.25} &&\text{add on top} \\
u &= \dfrac{70}{0.75 + 0.25} &&\text{add below} \\
u &= \dfrac{70}{1} &&\text{divide} \\
u &= \mathbf{70\%}
\end{aligned}$$

This earns (3 marks).

![Warm and hot as two overlapping slopes. At 27 degrees, warm is 0.75 and hot is 0.25.](../../control-theory/images/ssg557-m1-fan.svg)

**Revise:** [[control-theory/119-intelligent-controllers|Intelligent Controllers]].

</details>

### (b) Rules or examples?
<!-- q: open id="66c072ac" marks="4" -->

Compare a fuzzy controller with a neural controller: say where each one gets its knowledge, and give one weakness of each. (4 marks)

<details><summary>Solution</summary>

- Fuzzy: from the rules of a person who knows the job (1 mark). If nobody can state the rules, there is nothing to write (1 mark).
- Neural: from examples, by training (1 mark). You can't read what it knows, and it needs a lot of data (1 mark).

**Revise:** [[control-theory/119-intelligent-controllers|Intelligent Controllers]].

</details>

### (c) Three sets of gains
<!-- q: open id="0a5b21b6" marks="4" -->

A genetic algorithm has three candidates with the costs $J = 2$, $5$ and $10$. The fitness is $F = \dfrac{1}{J}$. Find the chance that each one is picked as a parent. (4 marks)

<details><summary>Solution</summary>

**What we know:** $F$ is 0.5, 0.2 and 0.1. **What we want:** the three chances $= ?$

The fitnesses earn (1 mark).

$$\begin{aligned}
\text{chance of 1} &= \dfrac{F_1}{F_1 + F_2 + F_3} &&\text{put the values in} \\
\text{chance of 1} &= \dfrac{0.5}{0.5 + 0.2 + 0.1} &&\text{add 0.5 and 0.2} \\
\text{chance of 1} &= \dfrac{0.5}{0.7 + 0.1} &&\text{add below} \\
\text{chance of 1} &= \dfrac{0.5}{0.8} &&\text{divide} \\
\text{chance of 1} &= \mathbf{0.625}
\end{aligned}$$

This earns (2 marks). In the same way the others have **0.25** and **0.125** (1 mark). The three add up to 1.

**Revise:** [[control-theory/119-intelligent-controllers|Intelligent Controllers]].

</details>

## About this mock exam

We hold no past paper for LAG-SSG 557, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three LAG-SSG 557 mocks together touch every topic on the course page. The plants and their numbers are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ccmas557_mocks.py`.
