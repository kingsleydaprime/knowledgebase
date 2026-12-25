---
id: 82c20139-09ea-41c8-8ac5-15748a39ffa9
kind: exam
minutes: 120
choose: 3
---

# SSG 435 Mock Exam 2

This is a full practice paper in the style of the older SSG 435 (Control Systems Analysis) papers, with new questions. It covers modelling, signal flow graphs, stability, steady-state error, PID control, optimal control and adaptive control. Take it after Mock 1. Sit it closed book, on paper, with a calculator, in one go.

**Instructions:** answer **any three** of the five questions. Each carries 20 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 40 minutes for each question. Worked answers open after you submit; mark your answers against them honestly.

## Question 1

### (a) Three ways to connect a controller
<!-- q: open id="fba1e913" marks="5" -->

Compare open-loop control, negative-feedback control and positive-feedback control. Give an everyday example of each. (5 marks)

<details><summary>Solution</summary>

**Open-loop control (2 marks).** The controller acts without looking at the result. A pressing iron with no thermostat is an example: it heats at the same rate whether the cloth is cold or burning. It is cheap and can't become unstable because of feedback, but it can't correct a disturbance.

**Negative feedback (2 marks).** The output is measured and **subtracted** from the command, and the controller acts on the difference. An air conditioner is an example: it cools harder when the room is far from the set temperature and rests when it gets there. It corrects disturbances and changes in the plant. It costs a sensor, and too much gain can make it swing.

**Positive feedback (1 mark).** The output is **added** to the command, so a change makes itself bigger. A microphone held near its own loudspeaker is an example: a small sound goes round and round until it becomes a loud squeal. It is hardly ever used for control because it usually drives the output away.

**Revise:** [[control-theory/01-what-control-theory-is-1|What Control Theory Is 1]].

</details>

### (b) A mass on a spring
<!-- q: open id="a6e6c802" marks="8" -->

A 2 kg mass is tied to a wall by a spring of stiffness 50 N/m and a damper of 8 N s/m, side by side. A force $f$ pushes it. Find the transfer function $X(s)/F(s)$, then the natural frequency, the damping ratio, the overshoot, the settling time and the final position when $f$ is a steady 10 N. (8 marks)

<details><summary>Solution</summary>

**Step 1: the transfer function (3 marks).** The push must feed the mass, the damper and the spring.

$$\begin{aligned}
f &= m\ddot x + b\dot x + kx &&\text{put the values in} \\
f &= 2\ddot x + 8\dot x + 50x &&\text{take Laplace transforms, starting from rest} \\
F &= 2s^2X + 8sX + 50X &&\text{take out } X \\
F &= (2s^2 + 8s + 50)X &&\text{divide both sides by } F \text{ and by the bracket} \\
\frac{X}{F} &= \frac{1}{2s^2 + 8s + 50} &&\text{divide top and bottom by } 2 \\
\frac{X}{F} &= \frac{0.5}{s^2 + 4s + 25}
\end{aligned}$$

**Step 2: the natural frequency and the damping ratio (2 marks).** Compare the bottom with $s^2 + 2\zeta\omega_ns + \omega_n^2$.

$$\begin{aligned}
\omega_n^2 &= 25 &&\text{take the square root} \\
\omega_n &= \mathbf{5} \text{ rad/s}
\end{aligned}$$

$$\begin{aligned}
2\zeta\omega_n &= 4 &&\text{divide both sides by } 2\omega_n \\
\zeta &= \frac{4}{2\omega_n} &&\text{put } \omega_n = 5 \text{ in} \\
\zeta &= \frac{4}{10} &&\text{divide} \\
\zeta &= \mathbf{0.4}
\end{aligned}$$

**Step 3: the overshoot (1 mark).**

$$\begin{aligned}
M_p &= e^{-\pi\zeta/\sqrt{1 - \zeta^2}} &&\text{put } \zeta = 0.4 \text{ in} \\
M_p &= e^{-1.2566/0.9165} &&\text{divide} \\
M_p &= e^{-1.371} &&\text{work it out} \\
M_p &= 0.254 = \mathbf{25.4\%}
\end{aligned}$$

**Step 4: the settling time (1 mark).**

$$\begin{aligned}
t_s &= \frac{4}{\zeta\omega_n} &&\text{put the values in} \\
t_s &= \frac{4}{0.4 \times 5} &&\text{multiply, then divide} \\
t_s &= \mathbf{2} \text{ s}
\end{aligned}$$

**Step 5: the final position (1 mark).** At rest, only the spring pushes back.

$$\begin{aligned}
x &= \frac{f}{k} &&\text{put the values in} \\
x &= \frac{10}{50} &&\text{divide} \\
x &= \mathbf{0.2} \text{ m}
\end{aligned}$$

![Step response of the mass: it peaks at 0.251 m, 25.4 percent past the final 0.2 m, and settles by about 2 s](../../control-theory/images/ssg435-m2-mass-step.svg)

**Revise:** [[control-theory/07-modelling-5|Modelling 5]] and [[control-theory/20-time-response-2|Time Response 2]].

</details>

### (c) Its electrical twin
<!-- q: sketch id="3c1e380a" marks="7" -->

A 2 kg mass is held by a 50 N/m spring and an 8 N s/m damper, and pushed by a force $f$. Using the force–voltage analogy, draw the electrical circuit that obeys the same equation, and find the value of each part. (7 marks)

<details><summary>Solution</summary>

**The matching pairs (3 marks).** Write the two equations one above the other. In the circuit, $q$ is the charge.

$$\begin{aligned}
f &= m\ddot x + b\dot x + kx \\
v &= L\ddot q + R\dot q + \frac{1}{C}q
\end{aligned}$$

| Mechanical | Electrical |
| --- | --- |
| force $f$ | voltage $v$ |
| position $x$ | charge $q$ |
| velocity $\dot x$ | current $i$ |
| mass $m$ | inductance $L$ |
| damper $b$ | resistance $R$ |
| spring $k$ | $1/C$ |

**The values (2 marks).** $L = m = 2$ H and $R = b = 8$ Ω. The capacitor needs one more line:

$$\begin{aligned}
\frac{1}{C} &= k &&\text{turn both sides upside down} \\
C &= \frac{1}{k} &&\text{put the value in} \\
C &= \frac{1}{50} &&\text{divide} \\
C &= \mathbf{0.02} \text{ F}
\end{aligned}$$

**The circuit (2 marks).**

![Left: the mass, spring and damper. Right: a source in series with a 2 H inductor, an 8 ohm resistor and a 0.02 F capacitor](../../control-theory/images/ssg435-m2-analogy.svg)

**What to check in your drawing:**

- The source, the inductor, the resistor and the capacitor are all in **one loop**. The mass, spring and damper all move at the same velocity, so their twins all carry the same current.
- $L = 2$ H, $R = 8$ Ω and $C = 0.02$ F are marked.

**Revise:** [[control-theory/07-modelling-5|Modelling 5]].

</details>

## Question 2

### (a) The words of a signal flow graph
<!-- q: open id="2ada0d0e" marks="4" -->

Explain these terms used in signal flow graphs: node, forward path, loop, and non-touching loops. (4 marks)

<details><summary>Solution</summary>

One mark each **(4 marks)**:

1. **Node:** a point that stands for one signal. Its value is the sum of everything arriving on its incoming branches.
2. **Forward path:** a route from the input to the output that follows the arrows and passes each node at most once. Its gain is all its branch gains multiplied together.
3. **Loop:** a route that comes back to the node it started from, passing every other node at most once.
4. **Non-touching loops:** loops that share no node at all.

**Revise:** [[control-theory/16-signal-flow-graphs-1|Signal Flow Graphs 1]] and [[control-theory/17-signal-flow-graphs-2|Signal Flow Graphs 2]].

</details>

### (b) Draw the graph
<!-- q: sketch id="9263e02c" marks="5" -->

Draw the signal flow graph of these equations, with $x_1$ as the input and $x_5$ as the output. (5 marks)

$$\begin{aligned}
x_2 &= x_1 - 2x_3 \\
x_3 &= 3x_2 \\
x_4 &= 2x_3 + 5x_1 - x_5 \\
x_5 &= 4x_4
\end{aligned}$$

<details><summary>Solution</summary>

Draw one node for each $x$. Then every term on the right of an equation is one branch, **into** the node on the left **(1 mark for the five nodes, in a row)**.

![Signal flow graph: x1 to x2 gain 1, x2 to x3 gain 3, x3 to x4 gain 2, x4 to x5 gain 4, x3 back to x2 gain -2, x5 back to x4 gain -1, and x1 to x4 gain 5](../../control-theory/images/ssg435-m2-sfg.svg)

**What to check in your drawing (4 marks):**

- The chain $x_1 \to x_2 \to x_3 \to x_4 \to x_5$ has gains $1$, $3$, $2$ and $4$.
- A long branch goes from $x_1$ straight to $x_4$ with gain $5$.
- A branch goes back from $x_3$ to $x_2$ with gain $-2$.
- A branch goes back from $x_5$ to $x_4$ with gain $-1$.

**Revise:** [[control-theory/16-signal-flow-graphs-1|Signal Flow Graphs 1]].

</details>

### (c) Mason's formula
<!-- q: open id="1bf01ac0" marks="7" -->

A signal flow graph has the equations $x_2 = x_1 - 2x_3$, $x_3 = 3x_2$, $x_4 = 2x_3 + 5x_1 - x_5$ and $x_5 = 4x_4$. Use Mason's formula to find $T = x_5/x_1$. (7 marks)

<details><summary>Solution</summary>

**Step 1: the forward paths (2 marks).**

- $P_1$: $x_1 \to x_2 \to x_3 \to x_4 \to x_5$, gain $1 \times 3 \times 2 \times 4 = 24$.
- $P_2$: $x_1 \to x_4 \to x_5$, gain $5 \times 4 = 20$.

**Step 2: the loops (1 mark).**

- $L_1$: $x_2 \to x_3 \to x_2$, gain $3 \times (-2) = -6$.
- $L_2$: $x_4 \to x_5 \to x_4$, gain $4 \times (-1) = -4$.

They share no node, so they don't touch.

**Step 3: the determinant (2 marks).**

$$\begin{aligned}
\Delta &= 1 - (L_1 + L_2) + L_1L_2 &&\text{put the values in} \\
\Delta &= 1 - (-6 - 4) + (-6)(-4) &&\text{work out the brackets} \\
\Delta &= 1 + 10 + 24 &&\text{add} \\
\Delta &= \mathbf{35}
\end{aligned}$$

**Step 4: the cofactors (1 mark).** $\Delta_k$ is $\Delta$ again, using only the loops that path $k$ doesn't touch. $P_1$ touches both loops, so $\Delta_1 = 1$. $P_2$ doesn't touch $L_1$, so $\Delta_2 = 1 - (-6) = 7$.

**Step 5: the formula (1 mark).**

$$\begin{aligned}
T &= \frac{P_1\Delta_1 + P_2\Delta_2}{\Delta} &&\text{put the values in} \\
T &= \frac{24(1) + 20(7)}{35} &&\text{multiply} \\
T &= \frac{24 + 140}{35} &&\text{add} \\
T &= \frac{164}{35} &&\text{divide} \\
T &= \mathbf{4.686}
\end{aligned}$$

**Revise:** [[control-theory/17-signal-flow-graphs-2|Signal Flow Graphs 2]].

</details>

### (d) Check it without Mason
<!-- q: open id="010189bc" marks="4" -->

Take $x_1 = 1$ and solve $x_2 = x_1 - 2x_3$, $x_3 = 3x_2$, $x_4 = 2x_3 + 5x_1 - x_5$ and $x_5 = 4x_4$ directly, to find $x_5$. (4 marks)

<details><summary>Solution</summary>

**Step 1: the first loop (2 marks).**

$$\begin{aligned}
x_2 &= 1 - 2x_3 &&\text{put } x_3 = 3x_2 \text{ in} \\
x_2 &= 1 - 6x_2 &&\text{add } 6x_2 \text{ to both sides} \\
7x_2 &= 1 &&\text{divide both sides by } 7 \\
x_2 &= \tfrac{1}{7}
\end{aligned}$$

So $x_3 = 3x_2 = \tfrac{3}{7}$.

**Step 2: the second loop (2 marks).**

$$\begin{aligned}
x_4 &= 2x_3 + 5 - x_5 &&\text{put } x_3 = \tfrac37 \text{ and } x_5 = 4x_4 \text{ in} \\
x_4 &= \tfrac{6}{7} + 5 - 4x_4 &&\text{add } 4x_4 \text{ to both sides} \\
5x_4 &= \tfrac{41}{7} &&\text{divide both sides by } 5 \\
x_4 &= \tfrac{41}{35} = 1.171
\end{aligned}$$

$$\begin{aligned}
x_5 &= 4x_4 &&\text{put the value in} \\
x_5 &= 4 \times \tfrac{41}{35} &&\text{multiply} \\
x_5 &= \tfrac{164}{35} = \mathbf{4.686}
\end{aligned}$$

With $x_1 = 1$, $x_5$ is the same as $x_5/x_1$, so this is also what Mason's formula gives for this graph.

**Revise:** [[control-theory/18-signal-flow-graphs-3|Signal Flow Graphs 3]].

</details>

## Question 3

### (a) Stable, unstable or in between
<!-- q: open id="2a067225" marks="4" -->

What is a stable system? Describe the three cases a system can be in, and say where the poles are in each. (4 marks)

<details><summary>Solution</summary>

**A stable system (1 mark)** is one whose output stays within limits whenever its input stays within limits. After a small push, it comes back to rest.

**The three cases (3 marks, 1 each):**

1. **Stable:** every pole is in the left half of the $s$-plane. The response to a push dies away.
2. **Marginally stable:** at least one single pole (or pair) is on the $j\omega$ axis and none is to the right. The response neither dies nor grows. It keeps swinging, or stays where it was pushed.
3. **Unstable:** at least one pole is in the right half-plane, or a repeated pole is on the $j\omega$ axis. The response grows until something stops it.

**Revise:** [[control-theory/23-stability-1|Stability 1]].

</details>

### (b) How far can the gain go?
<!-- q: open id="5007f694" marks="7" -->

A unity feedback loop has $G(s) = \dfrac{K}{s(s + 3)(s + 6)}$. Use the Routh array to find the range of $K$ for stability, and the frequency at which it swings at the upper limit. (7 marks)

<details><summary>Solution</summary>

**Step 1: the characteristic equation (2 marks).**

$$\begin{aligned}
1 + G &= 0 &&\text{multiply through by } s(s+3)(s+6) \\
s(s + 3)(s + 6) + K &= 0 &&\text{open the brackets} \\
s^3 + 9s^2 + 18s + K &= 0
\end{aligned}$$

**Step 2: the Routh array (2 marks).**

| Row | | |
| --- | --- | --- |
| $s^3$ | $1$ | $18$ |
| $s^2$ | $9$ | $K$ |
| $s^1$ | $\dfrac{9(18) - K}{9}$ | |
| $s^0$ | $K$ | |

**Step 3: the range (2 marks).** The $s^0$ row needs $K > 0$. The $s^1$ row needs:

$$\begin{aligned}
\frac{162 - K}{9} &> 0 &&\text{multiply both sides by } 9 \\
162 - K &> 0 &&\text{add } K \text{ to both sides} \\
K &< \mathbf{162}
\end{aligned}$$

So the loop is stable for $0 < K < 162$.

**Step 4: the frequency (1 mark).** At $K = 162$ the $s^1$ row is zero, so use the $s^2$ row.

$$\begin{aligned}
9s^2 + 162 &= 0 &&\text{subtract } 162\text{, then divide by } 9 \\
s^2 &= -18 &&\text{take the square root} \\
s &= \pm j4.24
\end{aligned}$$

It swings at $\omega = \mathbf{4.24}$ rad/s.

![Step responses: K = 54 settles, K = 162 keeps swinging by the same amount, K = 200 grows](../../control-theory/images/ssg435-m2-gains.svg)

**Revise:** [[control-theory/24-stability-2|Stability 2]].

</details>

### (c) Three inputs, three errors
<!-- q: open id="e0d6c977" marks="5" -->

A stable unity feedback loop has $G(s) = \dfrac{54}{s(s + 3)(s + 6)}$. Find its type, its velocity constant $K_v$, and its steady-state error for the inputs $5$, $2t$ and $t^2$. (5 marks)

<details><summary>Solution</summary>

**The type (1 mark).** There is one free $s$ on the bottom of $G$, which is one integrator, so it is **type 1**.

**The velocity constant (1 mark).**

$$\begin{aligned}
K_v &= \lim_{s \to 0} sG(s) &&\text{cancel the } s \text{ and put } s = 0 \\
K_v &= \frac{54}{3 \times 6} &&\text{multiply, then divide} \\
K_v &= \mathbf{3}
\end{aligned}$$

**The errors (3 marks, 1 each).**

1. **Input $5$, a step:** a type 1 loop follows a step with **zero** error.
2. **Input $2t$, a ramp of slope 2:** the error is constant.

$$\begin{aligned}
e_{ss} &= \frac{\text{slope}}{K_v} &&\text{put the values in} \\
e_{ss} &= \frac{2}{3} &&\text{divide} \\
e_{ss} &= \mathbf{0.667}
\end{aligned}$$

3. **Input $t^2$, a parabola:** the error grows without limit, so $e_{ss} = \infty$. One integrator isn't enough to follow something that keeps speeding up.

![Following the ramp 2t: the output runs beside the ramp, 0.667 behind it](../../control-theory/images/ssg435-m2-ramp.svg)

**Revise:** [[control-theory/26-steady-state-error-1|Steady-State Error 1]] and [[control-theory/27-steady-state-error-2|Steady-State Error 2]].

</details>

### (d) A gain for a given error
<!-- q: open id="15dcdda6" marks="4" -->

A unity feedback loop has $G(s) = \dfrac{K}{s(s + 3)(s + 6)}$, and it is stable for $0 < K < 162$. Find the smallest $K$ that keeps the error to a unit ramp at $0.2$ or less, and its gain margin as a ratio. (4 marks)

<details><summary>Solution</summary>

**Step 1: the gain (3 marks).** Here $K_v = \dfrac{K}{3 \times 6} = \dfrac{K}{18}$.

$$\begin{aligned}
e_{ss} &= \frac{1}{K_v} &&\text{put } K_v = \tfrac{K}{18} \text{ in} \\
e_{ss} &= \frac{18}{K} &&\text{swap } e_{ss} \text{ and } K \\
K &= \frac{18}{e_{ss}} &&\text{put } e_{ss} = 0.2 \text{ in} \\
K &= \frac{18}{0.2} &&\text{divide} \\
K &= \mathbf{90}
\end{aligned}$$

**Step 2: the gain margin (1 mark).** This is how many times bigger the gain could get before the loop goes unstable.

$$\begin{aligned}
GM &= \frac{K_{max}}{K} &&\text{put the values in} \\
GM &= \frac{162}{90} &&\text{divide} \\
GM &= \mathbf{1.8}
\end{aligned}$$

$K = 90$ is below 162, so it is allowed. But engineers usually want a margin of 2 or more, so this loop will swing a lot. A smaller error has been paid for with a smaller margin.

**Revise:** [[control-theory/27-steady-state-error-2|Steady-State Error 2]].

</details>

## Question 4

### (a) The table of P, I and D
<!-- q: open id="4852e102" marks="6" -->

Make a table of what happens to the rise time, the overshoot, the settling time and the steady-state error when $K_p$, $K_i$ and $K_d$ are each raised. Give the reason for each row. (6 marks)

<details><summary>Solution</summary>

One mark for each correct row, and one for its reason **(6 marks)**:

| Raise | Rise time | Overshoot | Settling time | Steady-state error |
| --- | --- | --- | --- | --- |
| $K_p$ | falls | rises | changes little | falls, but not to zero |
| $K_i$ | falls | rises | rises | becomes zero |
| $K_d$ | changes little | falls | falls | no change |

1. **$K_p$** pushes in proportion to the error now. A bigger push gets there faster but arrives with more speed, so it goes past. When the error gets small the push gets small too, so a little error remains.
2. **$K_i$** pushes in proportion to the error added up over time. It keeps growing until the error is exactly zero. But the sum is still large when the output arrives, so it goes past and takes time to come back.
3. **$K_d$** pushes against how fast the error is changing. It acts like a brake, so it cuts the overshoot. When nothing is moving it does nothing, so it can't change the final error.

These are the usual directions. The three gains affect each other, so always check by simulating.

**Revise:** [[control-theory/32-pid-control-1|PID Control 1]] and [[control-theory/34-pid-control-3|PID Control 3]].

</details>

### (b) Design a PI controller
<!-- q: open id="8d282f85" marks="8" -->

The plant $G(s) = \dfrac{4}{s + 2}$ is in a unity feedback loop with the controller $G_c(s) = K_p + \dfrac{K_i}{s}$. Choose $K_p$ and $K_i$ so that the closed loop has $\zeta = 0.7$ and $\omega_n = 5$ rad/s. What is the steady-state error to a unit step, and what would it be with the same $K_p$ but no integral? (8 marks)

<details><summary>Solution</summary>

**Step 1: the characteristic equation (3 marks).**

$$\begin{aligned}
1 + G_cG &= 0 &&\text{put them in, with } G_c = \tfrac{K_ps + K_i}{s} \\
1 + \frac{K_ps + K_i}{s}\cdot\frac{4}{s + 2} &= 0 &&\text{multiply through by } s(s + 2) \\
s(s + 2) + 4(K_ps + K_i) &= 0 &&\text{open the brackets} \\
s^2 + 2s + 4K_ps + 4K_i &= 0 &&\text{collect the } s \text{ terms} \\
s^2 + (2 + 4K_p)s + 4K_i &= 0
\end{aligned}$$

**Step 2: match the last term (1 mark).** We want $s^2 + 2\zeta\omega_ns + \omega_n^2 = 0$.

$$\begin{aligned}
4K_i &= \omega_n^2 &&\text{put } \omega_n = 5 \text{ in and square} \\
4K_i &= 25 &&\text{divide both sides by } 4 \\
K_i &= \mathbf{6.25}
\end{aligned}$$

**Step 3: match the middle term (2 marks).**

$$\begin{aligned}
2 + 4K_p &= 2\zeta\omega_n &&\text{put the values in} \\
2 + 4K_p &= 2(0.7)(5) &&\text{multiply} \\
2 + 4K_p &= 7 &&\text{subtract } 2 \text{ from both sides} \\
4K_p &= 5 &&\text{divide both sides by } 4 \\
K_p &= \mathbf{1.25}
\end{aligned}$$

**Step 4: the errors (2 marks).** With the integral, the loop is type 1, so the step error is **zero**. Without it, the position constant is $K_pG(0) = 1.25 \times \tfrac{4}{2} = 2.5$, so the error is $\dfrac{1}{1 + 2.5} = 0.286$ and the output stops at $0.714$.

![Step responses: proportional control alone stops at 0.714, and the PI controller reaches 1](../../control-theory/images/ssg435-m2-pi.svg)

**Revise:** [[control-theory/32-pid-control-1|PID Control 1]] and [[control-theory/20-time-response-2|Time Response 2]].

</details>

### (c) Lead against lag
<!-- q: open id="8d0c7f28" marks="6" -->

Compare lead and lag compensators. What does adding a pole, and adding a zero, do to the root locus? (6 marks)

<details><summary>Solution</summary>

**The comparison (4 marks, 1 for each row):**

| | Lead | Lag |
| --- | --- | --- |
| Where they sit | the zero is nearer the origin than the pole | the pole is nearer the origin than the zero, and both are close to it |
| What it improves | the transient: faster, with less swing | the steady-state error |
| What it does to the locus | bends it to the left, through a point you choose | hardly moves it near the main poles |
| What it costs | more high-frequency gain, so more noise gets through | a slow tail, because its pole is very near the origin |

A lead behaves much like a PD controller, and a lag much like a PI controller.

**Adding a pole (1 mark)** pushes the locus to the **right**. The loop becomes slower and less stable.

**Adding a zero (1 mark)** pulls the locus to the **left**. The loop becomes faster and more stable.

**Revise:** [[control-theory/40-root-locus-design-1|Root Locus Design 1]] and [[control-theory/41-root-locus-design-2|Root Locus Design 2]].

</details>

## Question 5

### (a) What an optimal control problem needs
<!-- q: open id="e4e4cb09" marks="5" -->

What is optimal control? For a plant $\dot x = f(x, u)$ and a cost $J = \int_0^T L(x, u)\,dt$, write the Hamiltonian and the three equations the best control must obey. (5 marks)

<details><summary>Solution</summary>

**Optimal control (1 mark)** is choosing the input that makes a chosen cost as small as possible while the plant still obeys its own equation. The cost could be fuel, time, or the size of the error.

**The Hamiltonian (1 mark)** joins the cost and the plant into one expression, using a helper variable $\lambda$ called the **costate**:

$$H = L(x, u) + \lambda f(x, u)$$

**The three equations (3 marks, 1 each):**

1. **State equation:** $\dot x = \dfrac{\partial H}{\partial \lambda}$. This is the plant itself, run forwards from $x(0)$.
2. **Costate equation:** $-\dot\lambda = \dfrac{\partial H}{\partial x}$. Notice the minus sign.
3. **Stationarity:** $0 = \dfrac{\partial H}{\partial u}$. At the best input, a tiny change in $u$ no longer helps.

**Revise:** [[control-theory/76-optimal-control-7|Optimal Control 7]].

</details>

### (b) The cheapest way to 3
<!-- q: open id="d53f7448" marks="8" -->

A plant obeys $\dot x = -2x + u$ and starts from $x(0) = 0$. Find the input $u(t)$ that takes it to $x(1) = 3$ with the smallest $J = \int_0^1 \tfrac12u^2\,dt$, and the value of $J$. (8 marks)

<details><summary>Solution</summary>

**Step 1: the Hamiltonian and the costate (2 marks).** $H = \tfrac12u^2 + \lambda(-2x + u)$.

$$\begin{aligned}
-\dot\lambda &= \frac{\partial H}{\partial x} &&\text{differentiate } H \text{ with respect to } x \\
-\dot\lambda &= -2\lambda &&\text{multiply both sides by } -1 \\
\dot\lambda &= 2\lambda &&\text{solve: a rate that is 2 times itself} \\
\lambda &= \lambda_0e^{2t}
\end{aligned}$$

**Step 2: the shape of the input (1 mark).**

$$\begin{aligned}
0 &= \frac{\partial H}{\partial u} &&\text{differentiate } H \text{ with respect to } u \\
0 &= u + \lambda &&\text{subtract } \lambda \text{ from both sides} \\
u &= -\lambda &&\text{put } \lambda \text{ in, and call } -\lambda_0 \text{ by the name } c \\
u &= ce^{2t}
\end{aligned}$$

**Step 3: solve the plant with this input (2 marks).**

$$\begin{aligned}
\dot x + 2x &= ce^{2t} &&\text{multiply both sides by } e^{2t} \\
\frac{d}{dt}\left(xe^{2t}\right) &= ce^{4t} &&\text{integrate from } 0 \text{ to } t\text{, with } x(0) = 0 \\
xe^{2t} &= \frac{c}{4}\left(e^{4t} - 1\right) &&\text{divide both sides by } e^{2t} \\
x &= \frac{c}{4}\left(e^{2t} - e^{-2t}\right) &&\text{use } e^{2t} - e^{-2t} = 2\sinh 2t \\
x &= \frac{c}{2}\sinh 2t
\end{aligned}$$

**Step 4: use the end condition (1 mark).**

$$\begin{aligned}
x(1) &= \frac{c}{2}\sinh 2 &&\text{put } x(1) = 3 \text{ and } \sinh 2 = 3.627 \text{ in} \\
3 &= \frac{3.627c}{2} &&\text{multiply both sides by } 2\text{, then divide by } 3.627 \\
c &= \mathbf{1.654}
\end{aligned}$$

So the best input is $u(t) = 1.654e^{2t}$.

**Step 5: the cost (2 marks).**

$$\begin{aligned}
J &= \int_0^1 \tfrac12u^2\,dt &&\text{put } u = ce^{2t} \text{ in} \\
J &= \frac{c^2}{2}\int_0^1 e^{4t}\,dt &&\text{integrate} \\
J &= \frac{c^2}{2}\cdot\frac{e^4 - 1}{4} &&\text{put the values in} \\
J &= \frac{2.737}{2}\times 13.40 &&\text{multiply} \\
J &= \mathbf{18.3}
\end{aligned}$$

![The input rises from 1.654 to 12.22 while the state climbs from 0 to 3](../../control-theory/images/ssg435-m2-optimal.svg)

It pushes hardest at the end. Anything pushed in early leaks away through the $-2x$ before the time is up.

**Revise:** [[control-theory/76-optimal-control-7|Optimal Control 7]].

</details>

### (c) Model-reference adaptive control
<!-- q: sketch id="6f93e368" marks="4" -->

Draw the block diagram of a model-reference adaptive control system and explain how it works. (4 marks)

<details><summary>Solution</summary>

**The diagram (2 marks).**

![The command goes to a reference model and to the controller with gain theta, which drives the plant. The error e = y - ym enters an adjustment rule that changes theta](../../control-theory/images/ssg435-m2-mrac.svg)

**What to check in your drawing:**

- The command goes to **both** the reference model and the controller.
- The plant's output $y$ and the model's output $y_m$ meet at a summing point, giving $e = y - y_m$.
- The error goes into an adjustment rule, and an arrow from that rule goes **into the controller**.

**How it works (2 marks).** The reference model is a small calculation that shows how the plant *should* behave. If the plant doesn't match it, there is an error, and the adjustment rule changes the controller's gain $\theta$ to make the error smaller. When the error reaches zero, the plant behaves like the model and the gain stops changing. If the plant changes later, the error comes back and the gain moves again.

**Revise:** [[control-theory/115-adaptive-control-mrac-and-self-tuning-regulators|Adaptive Control]].

</details>

### (d) One step of the MIT rule
<!-- q: open id="870b6902" marks="3" -->

A plant has gain $k = 1.5$ and its reference model has gain $k_0 = 3$. Find the ideal controller gain. Then find the change in $\theta$ in one step of the MIT rule, $\Delta\theta = -\gamma e y_m \Delta t$, when $\gamma = 0.2$, $e = -0.4$, $y_m = 2.5$ and $\Delta t = 0.1$ s. (3 marks)

<details><summary>Solution</summary>

**The ideal gain (1 mark).**

$$\begin{aligned}
\theta^* &= \frac{k_0}{k} &&\text{put the values in} \\
\theta^* &= \frac{3}{1.5} &&\text{divide} \\
\theta^* &= \mathbf{2}
\end{aligned}$$

**The step (2 marks).**

$$\begin{aligned}
\Delta\theta &= -\gamma\,e\,y_m\,\Delta t &&\text{put the values in} \\
\Delta\theta &= -(0.2)(-0.4)(2.5)(0.1) &&\text{multiply} \\
\Delta\theta &= \mathbf{+0.02}
\end{aligned}$$

The error is negative, which means the plant's output is too small. So the gain goes up, as it should.

**Revise:** [[control-theory/115-adaptive-control-mrac-and-self-tuning-regulators|Adaptive Control]].

</details>

## About this mock exam

The questions are new. The "answer any three" rule comes from the 2021/22 and 2023/24 papers. Five questions, 20 marks each and 2 hours are our choice, because we don't have those papers in full. Questions 1(a), 4(a), 4(c) and 5(c) are on topics those papers asked. Every number is checked in `scripts/diagrams/ssg435_mocks.py`, which also draws the pictures.
