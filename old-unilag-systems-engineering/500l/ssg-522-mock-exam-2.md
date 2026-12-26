---
id: c614f440-369a-491a-9530-e049ad32327e
kind: exam
minutes: 120
choose: 4
---

# SSG 522 Mock Exam 2

This paper covers linearity, through and across variables, entropy, feedforward, a tank as a dynamic model, poles, block diagram reduction, disturbances, free response and parameter variation. Sit it closed book, on paper, in one go. You need a calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Is the machine linear?
<!-- q: open id="acb4f59b" marks="6" -->

A machine turns an input $u$ into an output $y = 3u + 2$. Use the inputs 1, 4 and 5 to test whether it obeys superposition. Then say which part of the equation spoils it. (6 marks)

<details><summary>Solution</summary>

**What we want:** $y = ?$ for each input. If the machine is linear, the outputs for 1 and 4 add up to the output for 5.

$$\begin{aligned}
y &= 3u + 2 &&\text{put 1 in} \\
y &= 3 \times 1 + 2 &&\text{multiply} \\
y &= 3 + 2 &&\text{add} \\
y &= 5
\end{aligned}$$

$$\begin{aligned}
y &= 3u + 2 &&\text{put 4 in} \\
y &= 3 \times 4 + 2 &&\text{multiply} \\
y &= 12 + 2 &&\text{add} \\
y &= 14
\end{aligned}$$

$$\begin{aligned}
y &= 3u + 2 &&\text{put 5 in} \\
y &= 3 \times 5 + 2 &&\text{multiply} \\
y &= 15 + 2 &&\text{add} \\
y &= 17
\end{aligned}$$

The three outputs earn (3 marks).

$$\begin{aligned}
\text{Sum} &= y_\text{at 1} + y_\text{at 4} &&\text{put the values in} \\
\text{Sum} &= 5 + 14 &&\text{add} \\
\text{Sum} &= \mathbf{19}
\end{aligned}$$

This earns (1 mark). 19 is not 17, so the machine is **not linear** (1 mark). The **+ 2** spoils it, because it is counted twice when you add two outputs. The graph is a straight line, but it misses zero (1 mark).

**Revise:** [[systems-engineering/02-the-postulates-of-systems-analysis|The Postulates of Systems Analysis]], [[digital-signal-processing/01-signals-and-systems|Signals and Systems]].

</details>

### (b) Through or across?
<!-- q: open id="7945f7e4" marks="4" -->

Define a through variable and an across variable. Then give the through and the across variable of (i) a heater in a circuit, and (ii) a spring. (4 marks)

<details><summary>Solution</summary>

- A **through variable** passes through a component, and is measured at one point (1 mark).
- An **across variable** is measured between the two ends of a component (1 mark).
- **(i) Heater:** current is through, and voltage is across (1 mark).
- **(ii) Spring:** force is through, and the difference in the movement of its ends is across (1 mark).

**Revise:** [[systems-engineering/02-the-postulates-of-systems-analysis|The Postulates of Systems Analysis]].

</details>

### (c) A sign on two springs
<!-- q: open id="94683f45" marks="5" -->

An 80 N signboard hangs from two springs, side by side, and it stays level. Their stiffnesses are 400 N/m and 600 N/m. How far does the board go down, and what force does each spring carry? (5 marks)

<details><summary>Solution</summary>

**What we know:** $F = 80$ N, $K_1 = 400$ N/m, $K_2 = 600$ N/m. **What we want:** $x = ?$, $F_1 = ?$, $F_2 = ?$

By compatibility, both springs stretch by the same $x$. By continuity, the forces on the board add up to zero:

$$\begin{aligned}
F - K_1 x - K_2 x &= 0 &&\text{put the values in} \\
80 - 400x - 600x &= 0 &&\text{collect the } x \text{ terms} \\
80 - 1000x &= 0 &&\text{add } 1000x \text{ to both sides} \\
80 &= 1000x &&\text{divide both sides by 1000} \\
\mathbf{0.08 \text{ m}} &= x
\end{aligned}$$

The equation earns (2 marks), and $x$ earns (1 mark).

$$\begin{aligned}
F_1 &= K_1 \times x &&\text{put the values in} \\
F_1 &= 400 \times 0.08 &&\text{multiply} \\
F_1 &= \mathbf{32 \text{ N}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
F_2 &= K_2 \times x &&\text{put the values in} \\
F_2 &= 600 \times 0.08 &&\text{multiply} \\
F_2 &= \mathbf{48 \text{ N}}
\end{aligned}$$

This earns (1 mark). The two add up to 80 N.

**Revise:** [[systems-engineering/02-the-postulates-of-systems-analysis|The Postulates of Systems Analysis]].

</details>

## Question 2

### (a) The lamp in the corridor
<!-- q: open id="b0fdcc2b" marks="6" -->

Each evening, a corridor lamp works with probability 0.75 and fails with probability 0.25. Find the entropy of "does it work tonight?". Is it more or less than the entropy of a fair coin? Take $\log_2 0.75 = -0.4150$ and $\log_2 0.25 = -2$. (6 marks)

<details><summary>Solution</summary>

**What we know:** $p_1 = 0.75$, $p_2 = 0.25$. **What we want:** $H = ?$

$$\begin{aligned}
H &= -p_1\log_2 p_1 - p_2\log_2 p_2 &&\text{put the values in} \\
H &= -0.75 \times (-0.4150) - 0.25 \times (-2) &&\text{multiply 0.75 by 0.4150} \\
H &= 0.3113 - 0.25 \times (-2) &&\text{multiply 0.25 by 2} \\
H &= 0.3113 + 0.5 &&\text{add} \\
H &= \mathbf{0.811 \text{ bits}}
\end{aligned}$$

The formula earns (2 marks), and the working (3 marks). A fair coin has 1 bit. The lamp has **less**, because you can already guess that it will probably work (1 mark).

![The binary entropy curve. It is 0 at p = 0 and p = 1, highest at 1 bit when p is 0.5, and 0.811 bits at p = 0.75](../../control-theory/images/ssg522-m2-entropy.svg)

**Revise:** [[information-theory/01-what-information-is|What Information Is]].

</details>

### (b) Two surprises on one day
<!-- q: open id="66c4355a" marks="4" -->

The chance of rain in a dry month is 1/8 each day. The chance that the power fails is 1/4 each day. The two are independent. How much information do you get when you hear that both happened today? (4 marks)

<details><summary>Solution</summary>

**What we know:** $p_1 = \tfrac{1}{8}$, $p_2 = \tfrac{1}{4}$, independent. **What we want:** $I = ?$

For independent events, the information adds:

$$\begin{aligned}
I &= -\log_2 p_1 - \log_2 p_2 &&\text{put the values in} \\
I &= -\log_2 \tfrac{1}{8} - \log_2 \tfrac{1}{4} &&\text{take the log of 1/8} \\
I &= -(-3) - \log_2 \tfrac{1}{4} &&\text{take the log of 1/4} \\
I &= -(-3) - (-2) &&\text{open the brackets} \\
I &= 3 + 2 &&\text{add} \\
I &= \mathbf{5 \text{ bits}}
\end{aligned}$$

Each event earns (2 marks, 1 for each), and the sum (1 mark). Check: both together have a chance of 1/32, and $32 = 2^5$, so that is 5 bits too (1 mark).

**Revise:** [[information-theory/01-what-information-is|What Information Is]].

</details>

### (c) The cold room door
<!-- q: open id="758d79d9" marks="5" -->

A cold room warms up each time its door opens. Explain feedback and feedforward, say how each one would deal with the door, and say why a good design uses both. (5 marks)

<details><summary>Solution</summary>

1. **Feedback** measures the output, compares it with what we want, and corrects the error (1 mark). Here a thermometer notices that the room is warmer, and the cooler works harder (1 mark).
2. **Feedforward** acts on something that is known or measured **before** an error appears (1 mark). Here a switch on the door starts the cooler as soon as the door opens (1 mark).
3. **Both:** feedforward is quick, but it only knows about the door. Feedback is later, but it corrects everything else too (1 mark).

**Revise:** [[control-theory/02-what-control-theory-is-2|What Control Theory Is 2]].

</details>

## Question 3

### (a) A tank with an outlet
<!-- q: open id="ea10179b" marks="8" -->

Water flows into a tank at a rate $q$, and out through a pipe with a resistance $R$. The level $h$ obeys

$$A\frac{dh}{dt} = q - \frac{h}{R}$$

with $A = 2$ m² and $R = 5$ min/m². The tank starts empty. Find the transfer function $\dfrac{H(s)}{Q(s)}$, the time constant, the pole, and the final level when $q$ is a steady 0.4 m³/min. (8 marks)

<details><summary>Solution</summary>

**What we know:** $A = 2$, $R = 5$, $q = 0.4$. **What we want:** $\dfrac{H}{Q} = ?$, $\tau = ?$, pole $s = ?$, final $h = ?$

The tank starts empty, so $\dfrac{dh}{dt}$ becomes $sH$. The value of $\tfrac{1}{R}$ is 0.2:

$$\begin{aligned}
AsH &= Q - \frac{1}{R}H &&\text{put the values in} \\
2sH &= Q - 0.2H &&\text{add } 0.2H \text{ to both sides} \\
2sH + 0.2H &= Q &&\text{take } H \text{ out as a factor} \\
(2s + 0.2)H &= Q &&\text{divide by } 2s + 0.2 \text{ on both sides} \\
H &= \frac{Q}{2s + 0.2} &&\text{divide by } Q \text{ on both sides} \\
\frac{H}{Q} &= \frac{1}{2s + 0.2} &&\text{multiply top and bottom by 5} \\
\frac{H}{Q} &= \mathbf{\frac{5}{10s + 1}}
\end{aligned}$$

This earns (4 marks). Compare it with $\dfrac{K}{\tau s + 1}$: the gain is $K = 5$, and the time constant is $\tau = \mathbf{10}$ **minutes** (1 mark).

$$\begin{aligned}
10s + 1 &= 0 &&\text{subtract 1 from both sides} \\
10s &= -1 &&\text{divide both sides by 10} \\
s &= \mathbf{-0.1}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
h_\text{final} &= K \times q &&\text{put the values in} \\
h_\text{final} &= 5 \times 0.4 &&\text{multiply} \\
h_\text{final} &= \mathbf{2 \text{ m}}
\end{aligned}$$

This earns (2 marks).

![A tank with an inflow q at the top and an outlet at the bottom, beside a curve of the level rising to 2 metres, with 63 percent of the rise done at 10 minutes](../../control-theory/images/ssg522-m2-tank.svg)

**Revise:** [[control-theory/03-modelling-1|Modelling 1]], [[control-theory/04-modelling-2|Modelling 2]].

</details>

### (b) Three systems on one plane
<!-- q: sketch id="bb00a2fe" marks="7" -->

System A has poles at $-2$ and $-5$. System B has a pole at $+1$. System C has poles at $+3j$ and $-3j$. Mark them all on an s-plane. Say what each system does after a small push, and whether it is stable. (7 marks)

<details><summary>Solution</summary>

![An s-plane. System A has crosses at minus 2 and minus 5 on the left, system B has one at plus 1 on the right, and system C has two on the vertical axis at plus and minus 3j](../../control-theory/images/ssg522-m2-splane.svg)

**What to check in your drawing** (3 marks, 1 for each system): the real part goes across, the imaginary part goes up, and each pole is a cross in the right place.

- **A is stable** (1 mark). Both poles are in the left half, so its movement dies away.
- **B is unstable** (1 mark). Its pole is in the right half, so its movement grows.
- **C is on the edge**, or marginally stable (1 mark). It swings for ever at the same size.

The rule: a system is stable only when **every** pole is in the left half of the plane (1 mark).

**Revise:** [[control-theory/04-modelling-2|Modelling 2]].

</details>

## Question 4

### (a) A loop inside a loop
<!-- q: open id="bc42eca7" marks="9" -->

Reduce this diagram to one block. Then give its pole, and its steady output for a reference step of 1. (9 marks)

![Two loops, one inside the other. R goes to a summing point, then a block of 4, then a second summing point, then the block 3 over s plus 1, to C. An inner loop takes C back through a block of 2 to the second summing point with a minus sign. An outer line takes C back to the first summing point with a minus sign](../../control-theory/images/ssg522-m2-nested.svg)

<details><summary>Solution</summary>

**What we want:** $\dfrac{C}{R} = ?$, pole $s = ?$, steady $C = ?$ Start with the **inner** loop.

**Inner loop**, with $G = \dfrac{3}{s + 1}$ and $H = 2$:

$$\begin{aligned}
G_\text{in} &= \frac{G}{1 + GH} &&\text{put } G \text{ and } H \text{ in} \\
G_\text{in} &= \frac{\frac{3}{s + 1}}{1 + \frac{3}{s + 1} \times 2} &&\text{multiply by } s + 1 \text{ at the top and bottom} \\
G_\text{in} &= \frac{3}{s + 1 + 3 \times 2} &&\text{multiply 3 by 2} \\
G_\text{in} &= \frac{3}{s + 1 + 6} &&\text{add 1 and 6} \\
G_\text{in} &= \frac{3}{s + 7}
\end{aligned}$$

This earns (3 marks).

**In series with the 4:**

$$\begin{aligned}
G_\text{f} &= 4 \times G_\text{in} &&\text{put the inner loop in} \\
G_\text{f} &= 4 \times \frac{3}{s + 7} &&\text{multiply} \\
G_\text{f} &= \frac{12}{s + 7}
\end{aligned}$$

This earns (1 mark).

**Outer loop**, with a perfect sensor:

$$\begin{aligned}
\frac{C}{R} &= \frac{G_\text{f}}{1 + G_\text{f}} &&\text{put } G_\text{f} \text{ in} \\
\frac{C}{R} &= \frac{\frac{12}{s + 7}}{1 + \frac{12}{s + 7}} &&\text{multiply by } s + 7 \text{ at the top and bottom} \\
\frac{C}{R} &= \frac{12}{s + 7 + 12} &&\text{add 7 and 12} \\
\frac{C}{R} &= \mathbf{\frac{12}{s + 19}}
\end{aligned}$$

This earns (3 marks).

The bottom is zero at $s = \mathbf{-19}$, which is the pole (1 mark).

$$\begin{aligned}
C &= \frac{12}{s + 19} \times R &&\text{put 0 and 1 in} \\
C &= \frac{12}{0 + 19} \times 1 &&\text{add} \\
C &= \frac{12}{19} \times 1 &&\text{multiply by 1} \\
C &= \frac{12}{19} &&\text{divide} \\
C &= \mathbf{0.632}
\end{aligned}$$

This earns (1 mark).

**Revise:** [[control-theory/14-block-diagrams-2|Block Diagrams 2]].

</details>

### (b) A headwind
<!-- q: open id="17597bc2" marks="6" -->

In a loop, the reference $R$ goes to a summing point and then a controller $G_1$. A disturbance $D$ is added after the controller, and the sum goes through a plant $G_2$ to the output $C$. The output is fed back with a minus sign. The steady gains are $G_1 = 10$ and $G_2 = 0.9$. With $R = 20$ and $D = -10$, find the steady output, and the part of it that the disturbance caused. (6 marks)

<details><summary>Solution</summary>

**What we know:** $G_1 = 10$, $G_2 = 0.9$, $R = 20$, $D = -10$. **What we want:** $C = ?$, $C_D = ?$

$$\begin{aligned}
C &= \frac{G_2}{1 + G_1G_2}(G_1R + D) &&\text{put the values in} \\
C &= \frac{0.9}{1 + 10 \times 0.9}(10 \times 20 - 10) &&\text{multiply 10 by 0.9} \\
C &= \frac{0.9}{1 + 9}(10 \times 20 - 10) &&\text{add 1 and 9} \\
C &= \frac{0.9}{10}(10 \times 20 - 10) &&\text{divide 0.9 by 10} \\
C &= 0.09(10 \times 20 - 10) &&\text{multiply 10 by 20} \\
C &= 0.09(200 - 10) &&\text{subtract} \\
C &= 0.09 \times 190 &&\text{multiply} \\
C &= \mathbf{17.1}
\end{aligned}$$

The formula earns (2 marks), and the answer (2 marks).

For the disturbance alone, put $R = 0$:

$$\begin{aligned}
C_D &= \frac{G_2}{1 + G_1G_2} \times D &&\text{put the 0.09 from above and } D \text{ in} \\
C_D &= 0.09 \times (-10) &&\text{multiply} \\
C_D &= \mathbf{-0.9}
\end{aligned}$$

This earns (2 marks). Without the loop, it would have been $0.9 \times (-10)$, which is ten times bigger.

**Revise:** [[control-theory/15-block-diagrams-3|Block Diagrams 3]].

</details>

## Question 5

### (a) Pulled and let go
<!-- q: open id="e937395c" marks="8" -->

A 1 kg mass is held by a spring of 6 N/m and a damper of 5 N·s/m. It is pulled 1 cm from rest and let go, with no speed. Nothing else pushes it. Find $x(t)$, in centimetres. (8 marks)

<details><summary>Solution</summary>

**What we know:** $M = 1$, $f = 5$, $K = 6$, $x(0) = 1$, $\dot{x}(0) = 0$. **What we want:** $x(t) = ?$

No force acts, so this is the **free response** of $M\ddot{x} + f\dot{x} + Kx = 0$. Try $x = Ae^{st}$:

$$\begin{aligned}
Ms^2 + fs + K &= 0 &&\text{put the values in} \\
s^2 + 5s + 6 &= 0 &&\text{factorise} \\
(s + 2)(s + 3) &= 0
\end{aligned}$$

So $s = -2$ or $s = -3$. This earns (3 marks).

The solution is $x = Ae^{-2t} + Be^{-3t}$ (1 mark).

At $t = 0$ the position gives $A + B = 1$, so $B = 1 - A$. The speed is $\dot{x} = -2Ae^{-2t} - 3Be^{-3t}$, and at $t = 0$ it is 0:

$$\begin{aligned}
-2A - 3B &= 0 &&\text{put } B = 1 - A \text{ in} \\
-2A - 3(1 - A) &= 0 &&\text{open the bracket} \\
-2A - 3 + 3A &= 0 &&\text{collect the } A \text{ terms} \\
A - 3 &= 0 &&\text{add 3 to both sides} \\
A &= \mathbf{3}
\end{aligned}$$

$$\begin{aligned}
B &= 1 - A &&\text{put the value in} \\
B &= 1 - 3 &&\text{subtract} \\
B &= \mathbf{-2}
\end{aligned}$$

The two numbers earn (3 marks), and the answer earns (1 mark):

$$x(t) = \mathbf{3e^{-2t} - 2e^{-3t}} \text{ cm}$$

![The free response 3 e to the minus 2t minus 2 e to the minus 3t. It starts at 1 centimetre and creeps back to 0 without crossing it](../../control-theory/images/ssg522-m2-free.svg)

It comes back without swinging, because both poles are real.

**Revise:** [[control-theory/19-time-response-1|Time Response 1]], [[control-theory/20-time-response-2|Time Response 2]].

</details>

### (b) Will it swing?
<!-- q: open id="c756d412" marks="7" -->

Another system has a mass of 2 kg, a damper of 8 N·s/m and a spring of 50 N/m. Find its natural frequency, its damping ratio and its settling time. Which kind of response does it have? (7 marks)

<details><summary>Solution</summary>

**What we know:** $M = 2$, $f = 8$, $K = 50$. **What we want:** $\omega_n = ?$, $\zeta = ?$, $t_s = ?$

$$\begin{aligned}
\omega_n &= \sqrt{\frac{K}{M}} &&\text{put the values in} \\
\omega_n &= \sqrt{\frac{50}{2}} &&\text{divide} \\
\omega_n &= \sqrt{25} &&\text{take the square root} \\
\omega_n &= \mathbf{5 \text{ rad/s}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\zeta &= \frac{f}{2\sqrt{KM}} &&\text{put the values in} \\
\zeta &= \frac{8}{2\sqrt{50 \times 2}} &&\text{multiply under the root} \\
\zeta &= \frac{8}{2\sqrt{100}} &&\text{take the square root} \\
\zeta &= \frac{8}{2 \times 10} &&\text{multiply} \\
\zeta &= \frac{8}{20} &&\text{divide} \\
\zeta &= \mathbf{0.4}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
t_s &= \frac{4}{\zeta\omega_n} &&\text{put the values in} \\
t_s &= \frac{4}{0.4 \times 5} &&\text{multiply} \\
t_s &= \frac{4}{2} &&\text{divide} \\
t_s &= \mathbf{2 \text{ s}}
\end{aligned}$$

This earns (2 marks). The damping ratio is between 0 and 1, so the system is **underdamped**: it overshoots, swings, and then settles (1 mark).

**Revise:** [[control-theory/20-time-response-2|Time Response 2]].

</details>

## Question 6

### (a) A boat in the weeds
<!-- q: open id="e016b977" marks="8" -->

A boat's speed settles where its push equals its drag. The drag is 40 N for each m/s. When weeds stick to the boat, it rises to 60 N for each m/s. The boat should go at 6 m/s.

- **Open loop:** the engine always pushes with 240 N.
- **Closed loop:** the engine pushes with 560 N for each m/s of error, so the steady speed is $v = \dfrac{560 \times 6}{560 + b}$, where $b$ is the drag for each m/s.

Find the speed before and after the weeds in both cases, and the percentage change in each. What did the feedback do? (8 marks)

<details><summary>Solution</summary>

**What we know:** $b = 40$, then $b = 60$. **What we want:** $v = ?$ four times, and two changes $= ?$

**Open loop, before:**

$$\begin{aligned}
v &= \frac{F}{b} &&\text{put 240 and 40 in} \\
v &= \frac{240}{40} &&\text{divide} \\
v &= \mathbf{6 \text{ m/s}}
\end{aligned}$$

**Open loop, after:**

$$\begin{aligned}
v &= \frac{F}{b} &&\text{put 240 and 60 in} \\
v &= \frac{240}{60} &&\text{divide} \\
v &= \mathbf{4 \text{ m/s}}
\end{aligned}$$

These earn (2 marks).

$$\begin{aligned}
\text{Change} &= \frac{\text{after} - \text{before}}{\text{before}} &&\text{put the values in} \\
\text{Change} &= \frac{4 - 6}{6} &&\text{subtract on top} \\
\text{Change} &= \frac{-2}{6} &&\text{divide} \\
\text{Change} &= -0.333 &&\text{write it as a percentage} \\
\text{Change} &= \mathbf{-33.3\%}
\end{aligned}$$

This earns (1 mark).

**Closed loop, before:**

$$\begin{aligned}
v &= \frac{560 \times 6}{560 + b} &&\text{put 40 in} \\
v &= \frac{560 \times 6}{560 + 40} &&\text{multiply on top} \\
v &= \frac{3360}{560 + 40} &&\text{add at the bottom} \\
v &= \frac{3360}{600} &&\text{divide} \\
v &= \mathbf{5.6 \text{ m/s}}
\end{aligned}$$

**Closed loop, after:**

$$\begin{aligned}
v &= \frac{560 \times 6}{560 + b} &&\text{put 60 in} \\
v &= \frac{560 \times 6}{560 + 60} &&\text{multiply on top} \\
v &= \frac{3360}{560 + 60} &&\text{add at the bottom} \\
v &= \frac{3360}{620} &&\text{divide} \\
v &= \mathbf{5.42 \text{ m/s}}
\end{aligned}$$

These earn (3 marks).

$$\begin{aligned}
\text{Change} &= \frac{\text{after} - \text{before}}{\text{before}} &&\text{put the values in} \\
\text{Change} &= \frac{5.42 - 5.6}{5.6} &&\text{subtract on top} \\
\text{Change} &= \frac{-0.18}{5.6} &&\text{divide} \\
\text{Change} &= -0.032 &&\text{write it as a percentage} \\
\text{Change} &= \mathbf{-3.2\%}
\end{aligned}$$

This earns (1 mark). The weeds took a third of the speed without feedback, and only about 3% with it. The price is that the closed loop never quite reaches 6 m/s (1 mark).

![Two pairs of bars. In the open loop the speed falls from 6 to 4 metres a second. In the closed loop it falls from 5.6 to 5.42](../../control-theory/images/ssg522-m2-boat.svg)

**Revise:** [[control-theory/30-sensitivity-to-parameter-changes-1|Sensitivity to Parameter Changes 1]].

</details>

### (b) Nothing is free
<!-- q: open id="5876008a" marks="3" -->

Feedback made the boat better. Give three things that feedback costs. (3 marks)

<details><summary>Solution</summary>

Any three (3 marks, 1 for each):

1. It can make a calm system **unstable**.
2. It needs a **sensor**, which costs money and can fail.
3. It passes the sensor's **noise** on to the engine.
4. A faster loop allows less error in the model.

**Revise:** [[control-theory/02-what-control-theory-is-2|What Control Theory Is 2]].

</details>

### (c) Slow changes and fast ones
<!-- q: open id="9bc9d072" marks="4" -->

A loop has a gain of 4 for slow changes, but only 0.25 at a high frequency. Taking the gain as a plain positive number each time, find $S$ in both cases. Where does feedback protect the output? (4 marks)

<details><summary>Solution</summary>

**What we know:** $L = 4$, then $L = 0.25$. **What we want:** $S = ?$ each time.

$$\begin{aligned}
S &= \frac{1}{1 + L} &&\text{put 4 in} \\
S &= \frac{1}{1 + 4} &&\text{add} \\
S &= \frac{1}{5} &&\text{divide} \\
S &= \mathbf{0.2}
\end{aligned}$$

$$\begin{aligned}
S &= \frac{1}{1 + L} &&\text{put 0.25 in} \\
S &= \frac{1}{1 + 0.25} &&\text{add} \\
S &= \frac{1}{1.25} &&\text{divide} \\
S &= \mathbf{0.8}
\end{aligned}$$

The two values earn (2 marks). For slow changes, only a fifth of the disturbance gets through. For fast ones, 80% does (1 mark). So feedback protects the output **where the loop gain is high**, which is usually at low frequencies (1 mark).

**Revise:** [[control-theory/30-sensitivity-to-parameter-changes-1|Sensitivity to Parameter Changes 1]].

</details>

## About this mock exam

We hold no past paper for SSG 522, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three SSG 522 mocks together touch every topic on the course page. The systems and their numbers are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ssg522_mocks.py`.
