---
id: fa82ce84-e63d-4abb-b8e7-2f7e5d53c7c0
kind: exam
minutes: 120
choose: 4
---

# LAG-SSG 557 Mock Exam 2

This paper covers disturbances and sensitivity, poles in the z-plane, LQR and MPC, designing for the H2 and H-infinity norms, the Nyquist criterion for an unstable plant, and fuzzy and neural control. Sit it closed book, on paper, in one go. You need a calculator and squared paper.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) A window left open
<!-- q: open id="40eb2011" marks="6" -->

A room heater has a proportional controller, and the gain round the loop is $K$. An open window would pull the room 12 °C down if nothing fought back. With the loop, the room falls by $\dfrac{d}{1 + K}$, where $d$ is the fall without control. Find the fall when $K = 5$, and the $K$ that keeps it to 1 °C. (6 marks)

<details><summary>Solution</summary>

**What we know:** $d = 12$ °C, $K = 5$; then a fall of 1 °C. **What we want:** fall $= ?$, $K = ?$

$$\begin{aligned}
\text{fall} &= \dfrac{d}{1 + K} &&\text{put the values in} \\
\text{fall} &= \dfrac{12}{1 + 5} &&\text{add below} \\
\text{fall} &= \dfrac{12}{6} &&\text{divide} \\
\text{fall} &= \mathbf{2 \text{ °C}}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
\text{fall} &= \dfrac{d}{1 + K} &&\text{put the values in} \\
1 &= \dfrac{12}{1 + K} &&\text{multiply both sides by $1 + K$} \\
1 + K &= 12 &&\text{take 1 from both sides} \\
K &= \mathbf{11}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[control-theory/01-what-control-theory-is-1|What Control Theory Is 1]].

</details>

### (b) Open or closed?
<!-- q: open id="db6ef0f2" marks="4" -->

Say whether each is open loop or closed loop, with a reason: (i) a traffic light that changes every 40 seconds; (ii) a fridge; (iii) a washing machine that stops after 30 minutes; (iv) a driver who keeps a car in its lane. (4 marks)

<details><summary>Solution</summary>

- (i) Open. It never looks at the cars (1 mark).
- (ii) Closed. It measures its own temperature, and starts the motor when it is too warm (1 mark).
- (iii) Open. It counts time, and never checks whether the clothes are clean (1 mark).
- (iv) Closed. The driver's eyes measure where the car is, and the hands correct it (1 mark).

**Revise:** [[control-theory/01-what-control-theory-is-1|What Control Theory Is 1]].

</details>

### (c) Sensitivity at one frequency
<!-- q: open id="881df22b" marks="5" -->

A loop has $L(s) = \dfrac{6}{s + 2}$. Show that $S(s) = \dfrac{s + 2}{s + 8}$, then find $|S|$ at 6 rad/s. (5 marks)

<details><summary>Solution</summary>

**What we know:** $L = \dfrac{6}{s + 2}$, $\omega = 6$ rad/s. **What we want:** $S(s) = ?$, $|S| = ?$

$$\begin{aligned}
S &= \dfrac{1}{1 + L} &&\text{put $L$ in} \\
S &= \dfrac{1}{1 + \dfrac{6}{s + 2}} &&\text{multiply top and bottom by $s + 2$} \\
S &= \dfrac{s + 2}{s + 2 + 6} &&\text{add below} \\
S &= \dfrac{s + 2}{s + 8}
\end{aligned}$$

This earns (2 marks).

Now the size of the top, the size of the bottom, and then the division:

$$\begin{aligned}
|j\omega + 2| &= \sqrt{\omega^2 + 2^2} &&\text{put the value in} \\
|j\omega + 2| &= \sqrt{6^2 + 2^2} &&\text{square 6} \\
|j\omega + 2| &= \sqrt{36 + 2^2} &&\text{square 2} \\
|j\omega + 2| &= \sqrt{36 + 4} &&\text{add} \\
|j\omega + 2| &= \sqrt{40} &&\text{take the square root} \\
|j\omega + 2| &= 6.32
\end{aligned}$$

$$\begin{aligned}
|j\omega + 8| &= \sqrt{\omega^2 + 8^2} &&\text{put the value in} \\
|j\omega + 8| &= \sqrt{6^2 + 8^2} &&\text{square 6} \\
|j\omega + 8| &= \sqrt{36 + 8^2} &&\text{square 8} \\
|j\omega + 8| &= \sqrt{36 + 64} &&\text{add} \\
|j\omega + 8| &= \sqrt{100} &&\text{take the square root} \\
|j\omega + 8| &= 10
\end{aligned}$$

$$\begin{aligned}
|S| &= \dfrac{|j\omega + 2|}{|j\omega + 8|} &&\text{put the values in} \\
|S| &= \dfrac{6.32}{10} &&\text{divide} \\
|S| &= \mathbf{0.632}
\end{aligned}$$

This earns (3 marks). A plant change of 10% moves the output by about 6% at this frequency.

**Revise:** [[control-theory/30-sensitivity-to-parameter-changes-1|Sensitivity to Parameter Changes 1]].

</details>

## Question 2

### (a) A running total
<!-- q: open id="141c9f92" marks="5" -->

A digital integral controller has $\dfrac{U(z)}{E(z)} = \dfrac{0.5}{1 - z^{-1}}$. Turn it into a rule for the computer. Then find $u[0]$ to $u[3]$ for the errors $e = 4, 2, 1, 0$, with $u[-1] = 0$. (5 marks)

<details><summary>Solution</summary>

**What we know:** $e[0]$ to $e[3]$ are 4, 2, 1 and 0. **What we want:** the rule $= ?$, $u[0]$ to $u[3] = ?$

$$\begin{aligned}
\dfrac{U}{E} &= \dfrac{0.5}{1 - z^{-1}} &&\text{cross-multiply} \\
U - z^{-1}U &= 0.5E &&\text{read $z^{-1}$ as "one sample ago"} \\
u[k] - u[k-1] &= 0.5\,e[k] &&\text{add $u[k-1]$ to both sides} \\
u[k] &= u[k-1] + 0.5\,e[k]
\end{aligned}$$

The rule earns (2 marks).

| $k$ | $e[k]$ | $u[k-1]$ | $0.5\,e[k]$ | $u[k]$ |
| --: | --: | --: | --: | --: |
| 0 | 4 | 0 | 2 | 2 |
| 1 | 2 | 2 | 1 | 3 |
| 2 | 1 | 3 | 0.5 | 3.5 |
| 3 | 0 | 3.5 | 0 | 3.5 |

The table earns (3 marks). The error is gone at the end, and the output stays at 3.5. That is how an integral holds a plant.

**Revise:** [[control-theory/82-digital-control-1|Digital Control 1]].

</details>

### (b) Four poles
<!-- q: open id="59dadb5c" marks="5" -->

A discrete system has one pole. Say whether it is stable, and how its output moves, when the pole is at (i) $0.9$, (ii) $1$, (iii) $-0.5$, (iv) $1.2$. State the test that you use. (5 marks)

<details><summary>Solution</summary>

- The test: stable when every pole is inside the unit circle, $|z| < 1$ (1 mark).
- (i) Stable. It dies away smoothly and slowly, because 0.9 is near 1 (1 mark).
- (ii) On the edge. It neither dies nor grows, like an integrator (1 mark).
- (iii) Stable. It dies away, and changes sign at each sample (1 mark).
- (iv) Unstable. It grows by a fifth at each sample (1 mark).

**Revise:** [[control-theory/82-digital-control-1|Digital Control 1]].

</details>

### (c) Draw the staircase
<!-- q: sketch id="c6cfa94e" marks="5" -->

A controller works out $u = 1, 3, 4, 2$ at $t = 0, 1, 2, 3$ s, and a zero-order hold sends it to the motor. Draw what the motor gets from $t = 0$ to $t = 4$ s. How late is it, on average, and what does that cost the loop? (5 marks)

<details><summary>Solution</summary>

![A staircase that is 1 from 0 to 1 second, 3 from 1 to 2, 4 from 2 to 3 and 2 from 3 to 4. A dot marks the start of each step.](../../control-theory/images/ssg557-m2-hold.svg)

**What to check in your drawing:**

- Each value is held flat until the next sample (2 marks).
- The jumps are at 1, 2 and 3 s, and they are upright (1 mark).
- The delay is half a sample on average, which is 0.5 s here (1 mark).
- That delay takes away phase margin, so the loop swings more (1 mark).

**Revise:** [[control-theory/82-digital-control-1|Digital Control 1]].

</details>

## Question 3

### (a) A weak motor
<!-- q: open id="d9489fda" marks="7" -->

A cart obeys $\dot x = 0.5u$, and the cost is $J = \int_0^\infty (x^2 + 4u^2)\,dt$. The Riccati equation for one state is $2aP - \dfrac{b^2P^2}{r} + q = 0$. Find $P$, the gain $K = \dfrac{bP}{r}$ and the closed-loop pole. (7 marks)

<details><summary>Solution</summary>

**What we know:** $a = 0$, $b = 0.5$, $q = 1$, $r = 4$. **What we want:** $P = ?$, $K = ?$, pole $= ?$

$$\begin{aligned}
2aP - \dfrac{b^2P^2}{r} + q &= 0 &&\text{put $a = 0$ in} \\
-\dfrac{b^2P^2}{r} + q &= 0 &&\text{take the first term to the right} \\
q &= \dfrac{b^2P^2}{r} &&\text{put the values in} \\
1 &= \dfrac{0.5^2P^2}{4} &&\text{square 0.5} \\
1 &= \dfrac{0.25P^2}{4} &&\text{multiply both sides by 4} \\
4 &= 0.25P^2 &&\text{divide both sides by 0.25} \\
16 &= P^2 &&\text{take the positive root} \\
\mathbf{4} &= P
\end{aligned}$$

This earns (4 marks).

$$\begin{aligned}
K &= \dfrac{bP}{r} &&\text{put the values in} \\
K &= \dfrac{0.5 \times 4}{4} &&\text{multiply on top} \\
K &= \dfrac{2}{4} &&\text{divide} \\
K &= \mathbf{0.5}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\text{pole} &= a - bK &&\text{put the values in} \\
\text{pole} &= 0 - 0.5 \times 0.5 &&\text{multiply} \\
\text{pole} &= 0 - 0.25 &&\text{subtract} \\
\text{pole} &= \mathbf{-0.25}
\end{aligned}$$

This earns (1 mark).

**Revise:** [[control-theory/78-lqr-1|LQR 1]].

</details>

### (b) What does it cost?
<!-- q: open id="f404bb2e" marks="3" -->

For the cost $J = \int_0^\infty (qx^2 + ru^2)\,dt$, the smallest possible cost from $x_0$ is $J = Px_0^2$. Find it for $P = 4$ and $x_0 = 3$. Can another controller do better? (3 marks)

<details><summary>Solution</summary>

**What we know:** $P = 4$, $x_0 = 3$. **What we want:** $J = ?$

$$\begin{aligned}
J &= Px_0^2 &&\text{put the values in} \\
J &= 4 \times 3^2 &&\text{square} \\
J &= 4 \times 9 &&\text{multiply} \\
J &= \mathbf{36}
\end{aligned}$$

This earns (2 marks). No other controller does better for this cost (1 mark).

**Revise:** [[control-theory/78-lqr-1|LQR 1]].

</details>

### (c) Plan, move, plan again
<!-- q: open id="448e20a3" marks="5" -->

List what model predictive control (MPC) does at every sample. Then say what it can do that LQR can't, and what it costs. (5 marks)

<details><summary>Solution</summary>

- It measures or estimates the state (1 mark).
- It finds the best inputs over the next few steps, inside the limits (1 mark).
- It applies only the first one, and starts again at the next sample (1 mark).
- It respects hard limits, such as a motor that stops at 20 N. LQR knows nothing about them (1 mark).
- It must solve an optimisation problem at every sample, so it needs a good model and a fast computer (1 mark).

**Revise:** [[control-theory/80-lqg-and-mpc-1|LQG and MPC 1]].

</details>

## Question 4

### (a) A footbridge in the wind
<!-- q: open id="5067729f" marks="7" -->

The wind moves a footbridge through $G(s) = \dfrac{1}{s^2 + 2s + 17}$. Its curve has a hill. Find $\|G\|_\infty$ with $\dfrac{b}{a_1\sqrt{a_0 - a_1^2/4}}$, and $\|G\|_2$ with $\dfrac{b}{\sqrt{2a_1a_0}}$. A steady wind gives a gain of $\dfrac{1}{17}$, or 0.0588. How many times worse is the worst gust? (7 marks)

<details><summary>Solution</summary>

**What we know:** $b = 1$, $a_1 = 2$, $a_0 = 17$. **What we want:** $\|G\|_\infty = ?$, $\|G\|_2 = ?$, the ratio $= ?$

$$\begin{aligned}
\|G\|_\infty &= \dfrac{b}{a_1\sqrt{a_0 - a_1^2/4}} &&\text{put the values in} \\
\|G\|_\infty &= \dfrac{1}{2\sqrt{17 - 2^2/4}} &&\text{square} \\
\|G\|_\infty &= \dfrac{1}{2\sqrt{17 - 4/4}} &&\text{divide by 4} \\
\|G\|_\infty &= \dfrac{1}{2\sqrt{17 - 1}} &&\text{subtract} \\
\|G\|_\infty &= \dfrac{1}{2\sqrt{16}} &&\text{take the square root} \\
\|G\|_\infty &= \dfrac{1}{2 \times 4} &&\text{multiply below} \\
\|G\|_\infty &= \dfrac{1}{8} &&\text{divide} \\
\|G\|_\infty &= \mathbf{0.125}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
\|G\|_2 &= \dfrac{b}{\sqrt{2a_1a_0}} &&\text{put the values in} \\
\|G\|_2 &= \dfrac{1}{\sqrt{2 \times 2 \times 17}} &&\text{multiply 2 by 2} \\
\|G\|_2 &= \dfrac{1}{\sqrt{4 \times 17}} &&\text{multiply below} \\
\|G\|_2 &= \dfrac{1}{\sqrt{68}} &&\text{take the square root} \\
\|G\|_2 &= \dfrac{1}{8.25} &&\text{divide} \\
\|G\|_2 &= \mathbf{0.121}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\text{ratio} &= \dfrac{\|G\|_\infty}{\text{steady gain}} &&\text{put the values in} \\
\text{ratio} &= \dfrac{0.125}{0.0588} &&\text{divide} \\
\text{ratio} &= \mathbf{2.1}
\end{aligned}$$

This earns (2 marks). The worst gust moves the bridge about twice as far as a steady wind of the same strength.

![The gain curve of the footbridge. It starts at 0.059, climbs to a hill of 0.125 near 3.9 radians a second, and falls.](../../control-theory/images/ssg557-m2-bridge.svg)

**Revise:** [[control-theory/118-h2-and-h-infinity-control|H2 and H-Infinity Control]].

</details>

### (b) Two best answers
<!-- q: open id="b9e50303" marks="5" -->

A plant is $\dot x = -x + u + w$ with $u = -Kx$, and we pay for $q = 24$ and $r = 1$. The best gain for the H2 norm is $K = a + \sqrt{a^2 + \dfrac{q}{r}}$, and for the H-infinity norm it is $K = \dfrac{q}{r|a|}$. Find both. Which one makes the actuator work harder? (5 marks)

<details><summary>Solution</summary>

**What we know:** $a = -1$, $q = 24$, $r = 1$. **What we want:** both values of $K = ?$

$$\begin{aligned}
K &= a + \sqrt{a^2 + \dfrac{q}{r}} &&\text{put the values in} \\
K &= -1 + \sqrt{(-1)^2 + \dfrac{24}{1}} &&\text{square} \\
K &= -1 + \sqrt{1 + \dfrac{24}{1}} &&\text{divide} \\
K &= -1 + \sqrt{1 + 24} &&\text{add under the root} \\
K &= -1 + \sqrt{25} &&\text{take the square root} \\
K &= -1 + 5 &&\text{add} \\
K &= \mathbf{4}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
K &= \dfrac{q}{r|a|} &&\text{put the values in} \\
K &= \dfrac{24}{1 \times 1} &&\text{multiply below} \\
K &= \dfrac{24}{1} &&\text{divide} \\
K &= \mathbf{24}
\end{aligned}$$

This earns (1 mark). The H-infinity design works much harder, six times as hard for the same error (1 mark).

**Revise:** [[control-theory/118-h2-and-h-infinity-control|H2 and H-Infinity Control]].

</details>

### (c) Three commands
<!-- q: open id="4fd92d2f" marks="3" -->

In MATLAB, what do you get from `norm(G, 2)`, from `norm(G, inf)`, and from `hinfsyn`? (3 marks)

<details><summary>Solution</summary>

- `norm(G, 2)` gives the H2 norm of the system $G$ (1 mark).
- `norm(G, inf)` gives its H-infinity norm, the peak of its gain (1 mark).
- `hinfsyn` designs a controller that makes the peak of the closed loop as small as it can (1 mark).

**Revise:** [[control-theory/118-h2-and-h-infinity-control|H2 and H-Infinity Control]].

</details>

## Question 5

### (a) A plant that needs gain
<!-- q: sketch id="1f009837" marks="7" -->

A magnet holds up a small ball, and the loop is $L(s) = \dfrac{3}{s - 1}$. The plant is unstable. Sketch the Nyquist plot for all frequencies, count $N$ and $P$, and decide whether the closed loop is stable. Then check your answer with the closed-loop pole. (7 marks)

<details><summary>Solution</summary>

**What we know:** $L = \dfrac{3}{s - 1}$, with one pole at $+1$, so $P = 1$. **What we want:** $N = ?$, $Z = ?$, the pole $= ?$

![A circle from minus 3 to 0. The solid lower half is for positive frequencies, and the dashed upper half is for negative ones. The arrows go anticlockwise round minus 1.](../../control-theory/images/ssg557-m2-nyquist.svg)

**What to check in your drawing:**

- The curve is a circle that crosses the real axis at $-3$, where $\omega = 0$, and at $0$, where $\omega$ is very big (2 marks).
- The arrows go anticlockwise round $-1$, once (1 mark).

Anticlockwise trips count as negative, so $N = -1$ (1 mark).

$$\begin{aligned}
N &= Z - P &&\text{put the values in} \\
-1 &= Z - 1 &&\text{add 1 to both sides} \\
\mathbf{0} &= Z
\end{aligned}$$

There are no unstable closed-loop poles, so the loop is stable (1 mark).

The check, from $1 + L = 0$:

$$\begin{aligned}
1 + \dfrac{3}{s - 1} &= 0 &&\text{multiply every term by $s - 1$} \\
s - 1 + 3 &= 0 &&\text{add the numbers} \\
s + 2 &= 0 &&\text{take 2 from both sides} \\
s &= \mathbf{-2}
\end{aligned}$$

This earns (2 marks). A gain under 1 would not reach round $-1$, and the ball would fall.

**Revise:** [[control-theory/49-nyquist-1|Nyquist 1]].

</details>

### (b) How close did it get?
<!-- q: open id="bab76f24" marks="5" -->

The Nyquist plot of a loop comes no closer to $-1$ than 0.625. Find $M_s$. Then find the gain margin and the phase margin that it guarantees, with $GM \ge \dfrac{M_s}{M_s - 1}$ and $PM \ge 2\sin^{-1}\dfrac{1}{2M_s}$. (5 marks)

<details><summary>Solution</summary>

**What we know:** shortest distance 0.625. **What we want:** $M_s = ?$, smallest $GM = ?$, smallest $PM = ?$

$$\begin{aligned}
M_s &= \dfrac{1}{\text{shortest distance}} &&\text{put the value in} \\
M_s &= \dfrac{1}{0.625} &&\text{divide} \\
M_s &= \mathbf{1.6}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
GM &= \dfrac{M_s}{M_s - 1} &&\text{put the values in} \\
GM &= \dfrac{1.6}{1.6 - 1} &&\text{subtract below} \\
GM &= \dfrac{1.6}{0.6} &&\text{divide} \\
GM &= \mathbf{2.67}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
PM &= 2\sin^{-1}\dfrac{1}{2M_s} &&\text{put the value in} \\
PM &= 2\sin^{-1}\dfrac{1}{2 \times 1.6} &&\text{multiply below} \\
PM &= 2\sin^{-1}\dfrac{1}{3.2} &&\text{divide} \\
PM &= 2\sin^{-1}0.3125 &&\text{find the angle} \\
PM &= 2 \times 18.2° &&\text{multiply} \\
PM &= \mathbf{36.4°}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[control-theory/49-nyquist-1|Nyquist 1]].

</details>

### (c) Margins that lie
<!-- q: open id="95ccd813" marks="3" -->

A loop has a gain margin of 10 dB and a phase margin of 60°, and a small change in the plant still makes it unstable. How can that be, and what should have been checked? (3 marks)

<details><summary>Solution</summary>

- The two margins look at only two places on the Nyquist curve, one on the negative real axis and one on the unit circle (1 mark).
- Between them, the curve can swing in very close to $-1$ (1 mark).
- The peak of the sensitivity, $M_s$, should have been checked. It sees the shortest distance in every direction (1 mark).

**Revise:** [[control-theory/49-nyquist-1|Nyquist 1]].

</details>

## Question 6

### (a) Water for the farm
<!-- q: open id="989fd224" marks="8" -->

A pump waters a farm. The soil is "dry" to 0.5 and "moist" to 0.5. The sun is "strong" to 0.8 and "weak" to 0.2. The rules are:

| | Strong sun | Weak sun |
| :-- | --: | --: |
| Dry soil | 100% | 60% |
| Moist soil | 40% | 0% |

Use the smaller membership for "and". Find the strength of each rule, then the setting of the pump by the weighted average. (8 marks)

<details><summary>Solution</summary>

**What we know:** the memberships and the settings. **What we want:** four strengths $= ?$, $u = ?$

| Rule | Strength $s$ | Setting $u$ | $s \times u$ |
| :-- | :-- | --: | --: |
| dry, strong | $\min(0.5,\ 0.8) = 0.5$ | 100 | 50 |
| dry, weak | $\min(0.5,\ 0.2) = 0.2$ | 60 | 12 |
| moist, strong | $\min(0.5,\ 0.8) = 0.5$ | 40 | 20 |
| moist, weak | $\min(0.5,\ 0.2) = 0.2$ | 0 | 0 |
| Sum | 1.4 | | 82 |

The strengths earn (4 marks), and the two sums earn (2 marks).

$$\begin{aligned}
u &= \dfrac{\sum s_i\,u_i}{\sum s_i} &&\text{put the sums in} \\
u &= \dfrac{82}{1.4} &&\text{divide} \\
u &= \mathbf{58.6\%}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[control-theory/119-intelligent-controllers|Intelligent Controllers]].

</details>

### (b) One lesson for a neuron
<!-- q: open id="fa501b94" marks="5" -->

A neuron gives $u = w_1x_1 + w_2x_2 + b$, with $w_1 = 4$, $w_2 = 2$ and $b = 10$. It sees $x_1 = 3$ and $x_2 = -1$, and the expert chose 24. The learning rate is $\eta = 0.05$. Find $u$, the error, and the new $w_1$ and $w_2$. (5 marks)

<details><summary>Solution</summary>

**What we know:** $w_1 = 4$, $w_2 = 2$, $b = 10$, $x_1 = 3$, $x_2 = -1$, $\eta = 0.05$. **What we want:** $u = ?$, $e = ?$, the new weights $= ?$

$$\begin{aligned}
u &= w_1x_1 + w_2x_2 + b &&\text{put the values in} \\
u &= 4(3) + 2(-1) + 10 &&\text{multiply the first pair} \\
u &= 12 + 2(-1) + 10 &&\text{multiply the second pair} \\
u &= 12 - 2 + 10 &&\text{work it from the left} \\
u &= \mathbf{20}
\end{aligned}$$

This earns (1 mark). The error is the expert's 24 less 20, which is **4** (1 mark).

$$\begin{aligned}
w_{1,new} &= w_1 + \eta\,e\,x_1 &&\text{put the values in} \\
w_{1,new} &= 4 + 0.05 \times 4 \times 3 &&\text{multiply 0.05 by 4} \\
w_{1,new} &= 4 + 0.2 \times 3 &&\text{multiply} \\
w_{1,new} &= 4 + 0.6 &&\text{add} \\
w_{1,new} &= \mathbf{4.6}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
w_{2,new} &= w_2 + \eta\,e\,x_2 &&\text{put the values in} \\
w_{2,new} &= 2 + 0.05 \times 4 \times (-1) &&\text{multiply 0.05 by 4} \\
w_{2,new} &= 2 + 0.2 \times (-1) &&\text{multiply} \\
w_{2,new} &= 2 - 0.2 &&\text{subtract} \\
w_{2,new} &= \mathbf{1.8}
\end{aligned}$$

This earns (1 mark). The second weight went down, because its input was negative.

**Revise:** [[control-theory/119-intelligent-controllers|Intelligent Controllers]].

</details>

### (c) Not a chance
<!-- q: open id="318dc273" marks="2" -->

A student says, "Dry = 0.5 means there is a 50% chance that the soil is dry." Correct the student. (2 marks)

<details><summary>Solution</summary>

- Membership is not a chance (1 mark).
- The soil is known, and it is half-way between "not dry" and "fully dry" (1 mark).

**Revise:** [[control-theory/119-intelligent-controllers|Intelligent Controllers]].

</details>

## About this mock exam

We hold no past paper for LAG-SSG 557, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three LAG-SSG 557 mocks together touch every topic on the course page. The plants and their numbers are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ccmas557_mocks.py`.
