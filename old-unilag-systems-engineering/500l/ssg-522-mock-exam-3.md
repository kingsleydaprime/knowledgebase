---
id: fa0293eb-f8a8-4ceb-b54b-fae29a064b04
kind: exam
minutes: 120
choose: 4
---

# SSG 522 Mock Exam 3

This paper covers circuits as systems, the assumptions of systems analysis, information, sampled signals, feedback, mechanical networks, turning motion, parallel blocks, positive feedback, step tests, free response and sensor errors. Sit it closed book, on paper, in one go. You need a calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Two lamps in one line
<!-- q: open id="31a6d203" marks="6" -->

A 12 V battery feeds two lamps in one loop. Their resistances are 2 Ω and 4 Ω. Use the postulates to find the current and the voltage across each lamp. Name the postulate that you use at each step. (6 marks)

<details><summary>Solution</summary>

**What we know:** $V = 12$ V, $R_1 = 2$ Ω, $R_2 = 4$ Ω. **What we want:** $I = ?$, $V_1 = ?$, $V_2 = ?$

**Continuity:** nothing splits, so the same current $I$ goes through both lamps (1 mark). **Compatibility:** the voltages around the loop add up to zero (1 mark). **Component:** each lamp obeys $V = IR$.

$$\begin{aligned}
V - R_1 I - R_2 I &= 0 &&\text{put the values in} \\
12 - 2I - 4I &= 0 &&\text{collect the } I \text{ terms} \\
12 - 6I &= 0 &&\text{add } 6I \text{ to both sides} \\
12 &= 6I &&\text{divide both sides by 6} \\
\mathbf{2 \text{ A}} &= I
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
V_1 &= R_1 \times I &&\text{put the values in} \\
V_1 &= 2 \times 2 &&\text{multiply} \\
V_1 &= \mathbf{4 \text{ V}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
V_2 &= R_2 \times I &&\text{put the values in} \\
V_2 &= 4 \times 2 &&\text{multiply} \\
V_2 &= \mathbf{8 \text{ V}}
\end{aligned}$$

This earns (1 mark). The two add up to 12 V.

**Revise:** [[systems-engineering/02-the-postulates-of-systems-analysis|The Postulates of Systems Analysis]].

</details>

### (b) Two lamps side by side
<!-- q: open id="dcacd490" marks="5" -->

Now a 12 V battery feeds a 6 Ω lamp and a 4 Ω lamp side by side. Find the current in each lamp and the current from the battery. (5 marks)

<details><summary>Solution</summary>

**What we know:** $V = 12$ V, $R_1 = 6$ Ω, $R_2 = 4$ Ω. **What we want:** $I_1 = ?$, $I_2 = ?$, $I = ?$

Each lamp makes its own loop with the battery, so each has the full 12 V (1 mark).

$$\begin{aligned}
I_1 &= \frac{V}{R_1} &&\text{put the values in} \\
I_1 &= \frac{12}{6} &&\text{divide} \\
I_1 &= \mathbf{2 \text{ A}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
I_2 &= \frac{V}{R_2} &&\text{put the values in} \\
I_2 &= \frac{12}{4} &&\text{divide} \\
I_2 &= \mathbf{3 \text{ A}}
\end{aligned}$$

This earns (1 mark). At the joint, continuity gives:

$$\begin{aligned}
I &= I_1 + I_2 &&\text{put the values in} \\
I &= 2 + 3 &&\text{add} \\
I &= \mathbf{5 \text{ A}}
\end{aligned}$$

This earns (2 marks).

![A battery of 12 volts with a 6 ohm lamp and a 4 ohm lamp side by side. The battery gives 5 amperes, which splits into 2 and 3](../../control-theory/images/ssg522-m3-lamps.svg)

**Revise:** [[systems-engineering/02-the-postulates-of-systems-analysis|The Postulates of Systems Analysis]].

</details>

### (c) Four assumptions
<!-- q: open id="cff0d77e" marks="4" -->

A model is called lumped, linear, time-invariant and causal. Say what each word means, in one line. (4 marks)

<details><summary>Solution</summary>

1. **Lumped** (1 mark): each component is treated as one small piece, with everything in it at one place.
2. **Linear** (1 mark): the response to several inputs together is the sum of the responses to each one alone.
3. **Time-invariant** (1 mark): it behaves the same today and tomorrow.
4. **Causal** (1 mark): the output depends only on present and past inputs, never on future ones.

**Revise:** [[systems-engineering/02-the-postulates-of-systems-analysis|The Postulates of Systems Analysis]], [[digital-signal-processing/01-signals-and-systems|Signals and Systems]].

</details>

## Question 2

### (a) A card and a digit
<!-- q: open id="f4bf3571" marks="5" -->

(i) One card is picked from 32 equally likely cards. How much information does the answer carry? (ii) How much does one digit from 0 to 9 carry, if all ten are equally likely? Take $\log_{10} 2 = 0.3010$. (5 marks)

<details><summary>Solution</summary>

**What we know:** $n = 32$, then $n = 10$. **What we want:** $I = ?$ each time.

For $n$ equally likely answers, $p = \dfrac{1}{n}$, so $I = \log_2 n$ (1 mark).

$$\begin{aligned}
I &= \log_2 n &&\text{put 32 in} \\
I &= \log_2 32 &&\text{write 32 as a power of 2} \\
I &= \log_2 2^5 &&\text{take the log} \\
I &= \mathbf{5 \text{ bits}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
I &= \frac{\log_{10} n}{\log_{10} 2} &&\text{put 10 in} \\
I &= \frac{\log_{10} 10}{\log_{10} 2} &&\text{write 1 for the log of 10} \\
I &= \frac{1}{\log_{10} 2} &&\text{put 0.3010 in} \\
I &= \frac{1}{0.3010} &&\text{divide} \\
I &= \mathbf{3.32 \text{ bits}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[information-theory/01-what-information-is|What Information Is]].

</details>

### (b) A switch, watched once a second
<!-- q: sketch id="6e693e42" marks="5" -->

A voltage is 0 until $t = 2$ s. Then it jumps to 3 V and stays there. Sketch the continuous signal $x(t)$ from 0 to 5 s. Beside it, sketch the discrete signal $x[n]$ that you get by reading it once a second, at $n = 0, 1, \ldots, 5$. At $t = 2$ s it already reads 3 V. (5 marks)

<details><summary>Solution</summary>

![Two graphs. On the left, a line at 0 jumps to 3 volts at 2 seconds and stays there. On the right, six separate dots: 0, 0, 3, 3, 3, 3](../../control-theory/images/ssg522-m3-signals.svg)

**What to check in your drawing:**

- $x(t)$ is a full line with a jump at 2 s, from 0 to 3 V (2 marks).
- $x[n]$ is only dots, with nothing drawn between them (1 mark).
- The six values are 0, 0, 3, 3, 3, 3 (2 marks).

This signal is a **step**.

**Revise:** [[digital-signal-processing/01-signals-and-systems|Signals and Systems]].

</details>

### (c) What feedback gives, and what it takes
<!-- q: open id="29881abd" marks="5" -->

Define feedback control. Then give two things that it gives you and two things that it costs. (5 marks)

<details><summary>Solution</summary>

**Feedback control** measures the output, compares it with the reference, and uses the error to correct it (1 mark).

**It gives you** (2 marks, 1 for each; any two): it rejects disturbances; it still works when the model is a little wrong; it can steady a plant that would fall over by itself; it can make a slow plant faster.

**It costs** (2 marks, 1 for each; any two): it needs a sensor; it can make a calm system unstable; it passes on the sensor's noise; more speed leaves less room for errors in the model.

**Revise:** [[control-theory/01-what-control-theory-is-1|What Control Theory Is 1]], [[control-theory/02-what-control-theory-is-2|What Control Theory Is 2]].

</details>

## Question 3

### (a) Two trolleys
<!-- q: sketch id="9fc472ae" marks="8" -->

Two trolleys, $M_1$ and $M_2$, roll on a floor without friction. A spring $K$ joins $M_1$ to the wall. A damper $f$ joins $M_1$ to $M_2$. A force $F$ pulls $M_2$ to the right. Draw the mechanical network, and write the equation of each trolley. (8 marks)

![A wall on the left, a spring K, a trolley M1, a damper f and a trolley M2 in a row. The force F pulls M2 to the right. The movements are x1 and x2](../../control-theory/images/ssg522-m3-trolleys.svg)

<details><summary>Solution</summary>

![A mechanical network with two nodes. At node x1, the mass M1 and the spring K go down to the reference. The damper f joins x1 to x2. At node x2, the mass M2 and the force F go to the reference](../../control-theory/images/ssg522-m3-network.svg)

**What to check in your drawing:**

- There is one node for each movement, $x_1$ and $x_2$, and one reference line (1 mark).
- Both masses go from their own node to the reference (1 mark).
- The spring goes from $x_1$ to the reference, because the wall doesn't move (1 mark).
- The damper is between $x_1$ and $x_2$, and the force is at $x_2$ (1 mark).

At each node, the forces through the elements add up to the force applied there.

**Node $x_1$** (2 marks):

$$M_1\ddot{x}_1 + Kx_1 + f(\dot{x}_1 - \dot{x}_2) = 0$$

**Node $x_2$** (2 marks):

$$M_2\ddot{x}_2 + f(\dot{x}_2 - \dot{x}_1) = F$$

**Revise:** [[mechatronics/14-translational-systems|Translational Systems]].

</details>

### (b) A turning drum
<!-- q: open id="7b97cfae" marks="4" -->

A drum with an inertia of 0.5 kg·m² turns in a bearing whose damping is 0.2 N·m·s/rad. At one moment, it turns at 10 rad/s and its speed grows by 6 rad/s each second. What torque is driving it? (4 marks)

<details><summary>Solution</summary>

**What we know:** $J = 0.5$, $\alpha = 6$, $f = 0.2$, $\omega = 10$. **What we want:** $T = ?$

$$\begin{aligned}
T &= J\alpha + f\omega &&\text{put the values in} \\
T &= 0.5 \times 6 + 0.2 \times 10 &&\text{multiply 0.5 by 6} \\
T &= 3 + 0.2 \times 10 &&\text{multiply 0.2 by 10} \\
T &= 3 + 2 &&\text{add} \\
T &= \mathbf{5 \text{ N·m}}
\end{aligned}$$

The equation earns (2 marks), and the working (2 marks).

**Revise:** [[mechatronics/13-mechanical-system-elements|Mechanical System Elements]].

</details>

### (c) From D to s
<!-- q: open id="d050e757" marks="3" -->

A machine obeys $3\ddot{x} + 6\dot{x} + 12x = F$. Write it with the D operator. Then give the transfer function $\dfrac{X(s)}{F(s)}$, for a start from rest. (3 marks)

<details><summary>Solution</summary>

$D$ stands for $\dfrac{d}{dt}$, so the equation is $(3D^2 + 6D + 12)x = F$ (1 mark).

From rest, $D$ becomes $s$. **What we want:** $\dfrac{X}{F} = ?$

$$\begin{aligned}
(3s^2 + 6s + 12)X &= F &&\text{divide by } 3s^2 + 6s + 12 \text{ on both sides} \\
X &= \frac{F}{3s^2 + 6s + 12} &&\text{divide by } F \text{ on both sides} \\
\frac{X}{F} &= \mathbf{\frac{1}{3s^2 + 6s + 12}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[mechatronics/13-mechanical-system-elements|Mechanical System Elements]], [[control-theory/03-modelling-1|Modelling 1]].

</details>

## Question 4

### (a) Side by side
<!-- q: open id="4ae1ede2" marks="5" -->

An input goes into two blocks at once, 2 and $\dfrac{6}{s + 3}$, and their outputs are added. Find the single block that does the same job, and its steady gain. (5 marks)

<details><summary>Solution</summary>

**What we know:** $G_1 = 2$, $G_2 = \dfrac{6}{s + 3}$. **What we want:** $G = ?$, steady gain $= ?$

$$\begin{aligned}
G &= G_1 + G_2 &&\text{put the blocks in} \\
G &= 2 + \frac{6}{s + 3} &&\text{write 2 over } s + 3 \text{ too} \\
G &= \frac{2(s + 3) + 6}{s + 3} &&\text{open the bracket} \\
G &= \frac{2s + 6 + 6}{s + 3} &&\text{add 6 and 6} \\
G &= \mathbf{\frac{2s + 12}{s + 3}}
\end{aligned}$$

This earns (3 marks). The steady gain uses $s = 0$:

$$\begin{aligned}
G(s) &= \frac{2s + 12}{s + 3} &&\text{put } s = 0 \text{ in} \\
G(0) &= \frac{2 \times 0 + 12}{0 + 3} &&\text{multiply 2 by 0} \\
G(0) &= \frac{0 + 12}{0 + 3} &&\text{add on top} \\
G(0) &= \frac{12}{0 + 3} &&\text{add at the bottom} \\
G(0) &= \frac{12}{3} &&\text{divide} \\
G(0) &= \mathbf{4}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[control-theory/13-block-diagrams-1|Block Diagrams 1]].

</details>

### (b) One sign, two fates
<!-- q: open id="e81be746" marks="6" -->

A plant $\dfrac{4}{s + 6}$ has a feedback block of 2. Find the closed-loop transfer function and the pole when the feedback is negative, and again when it is positive. Is each loop stable? (6 marks)

<details><summary>Solution</summary>

**What we know:** $G = \dfrac{4}{s + 6}$, $H = 2$. **What we want:** $\dfrac{C}{R} = ?$ and the pole $s = ?$, twice.

**Negative feedback:**

$$\begin{aligned}
\frac{C}{R} &= \frac{G}{1 + GH} &&\text{put } G \text{ and } H \text{ in} \\
\frac{C}{R} &= \frac{\frac{4}{s + 6}}{1 + \frac{4}{s + 6} \times 2} &&\text{multiply by } s + 6 \text{ at the top and bottom} \\
\frac{C}{R} &= \frac{4}{s + 6 + 4 \times 2} &&\text{multiply 4 by 2} \\
\frac{C}{R} &= \frac{4}{s + 6 + 8} &&\text{add 6 and 8} \\
\frac{C}{R} &= \mathbf{\frac{4}{s + 14}}
\end{aligned}$$

This earns (2 marks). The pole is $s = \mathbf{-14}$, so the loop is **stable** (1 mark).

**Positive feedback:**

$$\begin{aligned}
\frac{C}{R} &= \frac{G}{1 - GH} &&\text{put } G \text{ and } H \text{ in} \\
\frac{C}{R} &= \frac{\frac{4}{s + 6}}{1 - \frac{4}{s + 6} \times 2} &&\text{multiply by } s + 6 \text{ at the top and bottom} \\
\frac{C}{R} &= \frac{4}{s + 6 - 4 \times 2} &&\text{multiply 4 by 2} \\
\frac{C}{R} &= \frac{4}{s + 6 - 8} &&\text{subtract 8 from 6} \\
\frac{C}{R} &= \mathbf{\frac{4}{s - 2}}
\end{aligned}$$

This earns (2 marks). The pole is $s = \mathbf{+2}$, so the loop is **unstable** (1 mark).

**Revise:** [[control-theory/13-block-diagrams-1|Block Diagrams 1]].

</details>

### (c) Where the pole went
<!-- q: sketch id="b7754414" marks="4" -->

A plant has a pole at $-6$. Negative feedback moves it to $-14$, and positive feedback moves it to $+2$. Mark the three poles on an s-plane, shade the unstable side, and say what each move does to the speed or safety of the system. (4 marks)

<details><summary>Solution</summary>

![An s-plane with the right half shaded as unstable. The plant's pole is at minus 6. An arrow goes left to minus 14 for negative feedback, and another goes right to plus 2 for positive feedback](../../control-theory/images/ssg522-m3-poles.svg)

**What to check in your drawing:**

- The three crosses are on the real axis, at $-14$, $-6$ and $+2$ (1 mark).
- The **right** half is shaded (1 mark).

Moving left makes the system **faster**, because its movement dies away sooner (1 mark). Moving into the right half makes it **unstable**, so its output grows without end (1 mark).

**Revise:** [[control-theory/13-block-diagrams-1|Block Diagrams 1]], [[control-theory/04-modelling-2|Modelling 2]].

</details>

## Question 5

### (a) A step test on a motor
<!-- q: open id="800277b1" marks="8" -->

A motor at rest gets a sudden input of 2 V. The graph shows its speed. Find its gain, its time constant and its transfer function. Then find its speed at 6 s, and its settling time. Take $e^{-2} = 0.1353$. (8 marks)

![A speed curve that starts at 0 and settles at 8 radians per second. A dashed line marks 63.2 percent of the final value, 5.06, which is reached at 3 seconds](../../control-theory/images/ssg522-m3-step.svg)

<details><summary>Solution</summary>

**What we know:** step $u = 2$ V, final speed $= 8$ rad/s. **What we want:** $K = ?$, $\tau = ?$, $y(6) = ?$, $t_s = ?$

$$\begin{aligned}
K &= \frac{\text{final output}}{\text{input step}} &&\text{put the values in} \\
K &= \frac{8}{2} &&\text{divide} \\
K &= \mathbf{4 \text{ rad/s for each volt}}
\end{aligned}$$

This earns (2 marks). The curve reaches 63.2% of its final value at 3 s, so $\tau = \mathbf{3}$ **s** (1 mark). The model is $G(s) = \mathbf{\dfrac{4}{3s + 1}}$ (1 mark).

$$\begin{aligned}
y(t) &= 8\left(1 - e^{-t/\tau}\right) &&\text{put 6 and 3 in} \\
y(6) &= 8\left(1 - e^{-6/3}\right) &&\text{divide in the power} \\
y(6) &= 8\left(1 - e^{-2}\right) &&\text{put } e^{-2} \text{ in} \\
y(6) &= 8(1 - 0.1353) &&\text{subtract in the bracket} \\
y(6) &= 8 \times 0.8647 &&\text{multiply} \\
y(6) &= \mathbf{6.92 \text{ rad/s}}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
t_s &= 4\tau &&\text{put the value in} \\
t_s &= 4 \times 3 &&\text{multiply} \\
t_s &= \mathbf{12 \text{ s}}
\end{aligned}$$

This earns (1 mark).

**Revise:** [[control-theory/19-time-response-1|Time Response 1]].

</details>

### (b) A cup of tea
<!-- q: open id="19dc370e" marks="7" -->

A cup of tea is at 85 °C in a room at 25 °C. The difference between them falls like $60e^{-t/10}$, with $t$ in minutes. How hot is the tea after 10 minutes? When has the difference fallen to 30 °C? Why is this a free response? Take $e^{-1} = 0.3679$ and $\ln 0.5 = -0.6931$. (7 marks)

<details><summary>Solution</summary>

**What we know:** the difference is $d = 60e^{-t/10}$, and the room is at 25 °C. **What we want:** tea $= ?$ at $t = 10$, and $t = ?$ when $d = 30$.

$$\begin{aligned}
\text{Tea} &= 25 + 60e^{-t/10} &&\text{put } t = 10 \text{ in} \\
\text{Tea} &= 25 + 60e^{-10/10} &&\text{divide in the power} \\
\text{Tea} &= 25 + 60e^{-1} &&\text{put } e^{-1} \text{ in} \\
\text{Tea} &= 25 + 60 \times 0.3679 &&\text{multiply} \\
\text{Tea} &= 25 + 22.07 &&\text{add} \\
\text{Tea} &= \mathbf{47.1 \text{ °C}}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
d &= 60e^{-t/10} &&\text{put } d = 30 \text{ in} \\
30 &= 60e^{-t/10} &&\text{divide both sides by 60} \\
0.5 &= e^{-t/10} &&\text{take the natural log of both sides} \\
-0.6931 &= -\frac{t}{10} &&\text{multiply both sides by -10} \\
\mathbf{6.93 \text{ minutes}} &= t
\end{aligned}$$

This earns (3 marks). It is a **free response** because nothing heats the tea any more. It moves only because of how it started (1 mark).

![The temperature difference falling from 60 degrees. It is 30 at 6.93 minutes and 22 at 10 minutes](../../control-theory/images/ssg522-m3-tea.svg)

**Revise:** [[control-theory/19-time-response-1|Time Response 1]].

</details>

## Question 6

### (a) Choose the loop gain
<!-- q: open id="a538613e" marks="8" -->

An oven's loop has a perfect sensor. We want a steady sensitivity of 0.05. (i) What loop gain do we need? (ii) The heater ages, and the loop gain falls by 25%. By what percentage does the closed loop change? Compare it with an open loop. (8 marks)

<details><summary>Solution</summary>

**What we know:** $S = 0.05$, and then 25% less gain. **What we want:** $L = ?$, change $= ?$

$$\begin{aligned}
S &= \frac{1}{1 + L} &&\text{multiply by } 1 + L \text{ on both sides} \\
S(1 + L) &= 1 &&\text{put } S = 0.05 \text{ in} \\
0.05(1 + L) &= 1 &&\text{divide both sides by 0.05} \\
1 + L &= 20 &&\text{subtract 1 from both sides} \\
L &= \mathbf{19}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
L_\text{new} &= L \times 0.75 &&\text{put the value in} \\
L_\text{new} &= 19 \times 0.75 &&\text{multiply} \\
L_\text{new} &= 14.25
\end{aligned}$$

This earns (1 mark).

**Before:**

$$\begin{aligned}
T &= \frac{L}{1 + L} &&\text{put 19 in} \\
T &= \frac{19}{1 + 19} &&\text{add} \\
T &= \frac{19}{20} &&\text{divide} \\
T &= 0.95
\end{aligned}$$

**After:**

$$\begin{aligned}
T &= \frac{L}{1 + L} &&\text{put 14.25 in} \\
T &= \frac{14.25}{1 + 14.25} &&\text{add} \\
T &= \frac{14.25}{15.25} &&\text{divide} \\
T &= 0.9344
\end{aligned}$$

These earn (2 marks).

$$\begin{aligned}
\text{Change} &= \frac{\text{after} - \text{before}}{\text{before}} &&\text{put the values in} \\
\text{Change} &= \frac{0.9344 - 0.95}{0.95} &&\text{subtract on top} \\
\text{Change} &= \frac{-0.0156}{0.95} &&\text{divide} \\
\text{Change} &= -0.016 &&\text{write it as a percentage} \\
\text{Change} &= \mathbf{-1.6\%}
\end{aligned}$$

This earns (1 mark). An open loop would lose the full **25%** (1 mark).

**Revise:** [[control-theory/30-sensitivity-to-parameter-changes-1|Sensitivity to Parameter Changes 1]].

</details>

### (b) The thermometer that lies
<!-- q: open id="4615c755" marks="5" -->

A loop has a forward gain of 19. With a perfect sensor ($H = 1$), its steady closed-loop gain is 0.95. Now the sensor reads 5% too high, so $H = 1.05$. Find the new closed-loop gain and the percentage change. (5 marks)

<details><summary>Solution</summary>

**What we know:** $G = 19$, $H = 1.05$. **What we want:** $T = ?$, change $= ?$

$$\begin{aligned}
T &= \frac{G}{1 + GH} &&\text{put the values in} \\
T &= \frac{19}{1 + 19 \times 1.05} &&\text{multiply} \\
T &= \frac{19}{1 + 19.95} &&\text{add} \\
T &= \frac{19}{20.95} &&\text{divide} \\
T &= \mathbf{0.9069}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
\text{Change} &= \frac{\text{after} - \text{before}}{\text{before}} &&\text{put the values in} \\
\text{Change} &= \frac{0.9069 - 0.95}{0.95} &&\text{subtract on top} \\
\text{Change} &= \frac{-0.0431}{0.95} &&\text{divide} \\
\text{Change} &= -0.045 &&\text{write it as a percentage} \\
\text{Change} &= \mathbf{-4.5\%}
\end{aligned}$$

This earns (2 marks). The sensor was wrong by 5%, and almost all of it reached the output.

**Revise:** [[control-theory/30-sensitivity-to-parameter-changes-1|Sensitivity to Parameter Changes 1]].

</details>

### (c) Where to spend the money
<!-- q: open id="e38df08d" marks="2" -->

In a loop with a high gain, a 25% change in the heater moves the output by 1.6%, and a 5% error in the sensor moves it by 4.5%. You can buy a better heater or a better sensor. Which one do you buy, and why? (2 marks)

<details><summary>Solution</summary>

Buy the **better sensor** (1 mark). Feedback already corrects the heater, but it believes whatever the sensor says, so nothing corrects the sensor (1 mark).

**Revise:** [[control-theory/30-sensitivity-to-parameter-changes-1|Sensitivity to Parameter Changes 1]].

</details>

## About this mock exam

We hold no past paper for SSG 522, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three SSG 522 mocks together touch every topic on the course page. The systems and their numbers are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ssg522_mocks.py`.
