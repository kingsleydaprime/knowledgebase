---
id: 053f4b57-6026-4289-af8c-fe837d5b270d
kind: exam
minutes: 120
choose: 4
---

# LAG-EEG 526 Mock Exam 2

This paper covers lag compensators, design by root locus, observability and observers, the differential Riccati equation, relays, sampling and digital control. Sit it closed book, on paper, in one go. You need a calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) A telescope that must not hurry
<!-- q: open id="1abc9a1d" marks="7" -->

With the gain that its error needs, the loop of a telescope has a gain of 10 and a phase of $-125°$ at 0.5 rad/s. You want a phase margin of 50°. Design a lag compensator that makes 0.5 rad/s the crossover. Put its zero ten times below the crossover, and allow 5° for its own lag. (7 marks)

<details><summary>Solution</summary>

**What we know:** gain 10 and phase $-125°$ at $\omega_c = 0.5$ rad/s. **What we want:** $\beta = ?$, $z_c = ?$, $p_c = ?$, new $PM = ?$

The lag must bring a gain of 10 down to 1, so $\beta = \mathbf{10}$ (1 mark).

$$\begin{aligned}
z_c &= \dfrac{\omega_c}{10} &&\text{put the value in} \\
z_c &= \dfrac{0.5}{10} &&\text{divide} \\
z_c &= \mathbf{0.05 \text{ rad/s}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
p_c &= \dfrac{z_c}{\beta} &&\text{put the values in} \\
p_c &= \dfrac{0.05}{10} &&\text{divide} \\
p_c &= \mathbf{0.005 \text{ rad/s}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
PM &= 180° + \text{phase} - \text{lag of } G_c &&\text{put the values in} \\
PM &= 180° - 125° - 5° &&\text{work it from the left} \\
PM &= \mathbf{50°}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[control-theory/117-compensator-design|Compensator Design]].

</details>

### (b) Slow gain, fast gain
<!-- q: open id="cb3c2476" marks="4" -->

A compensator is $G_c(s) = 4\,\dfrac{1 + s/0.2}{1 + s/0.05}$. Is it a lead or a lag? Find its gain for very slow signals and for very fast ones. (4 marks)

<details><summary>Solution</summary>

**What we know:** $K = 4$, $z_c = 0.2$, $p_c = 0.05$ rad/s. **What we want:** slow gain $= ?$, fast gain $= ?$

The pole comes first, so it is a **lag** (1 mark). At $s = 0$ only $K$ is left, so the slow gain is **4** (1 mark). When $s$ is very big, the ones don't count:

$$\begin{aligned}
\text{fast gain} &= K\dfrac{p_c}{z_c} &&\text{put the values in} \\
\text{fast gain} &= 4 \times \dfrac{0.05}{0.2} &&\text{divide} \\
\text{fast gain} &= 4 \times 0.25 &&\text{multiply} \\
\text{fast gain} &= \mathbf{1}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[control-theory/117-compensator-design|Compensator Design]].

</details>

### (c) The price of a lag
<!-- q: open id="f9de0a86" marks="4" -->

A lag compensator can win a good phase margin. Give two prices you pay for it, and say what goes wrong if its zero is placed right at the crossover. (4 marks)

<details><summary>Solution</summary>

- The crossover is lower, so the loop is slower (1 mark).
- The slow pole near zero leaves a long tail, so the last bit of error takes a long time to go (1 mark).
- At the crossover, a zero placed right there leaves the lag's own phase almost at its worst (1 mark), and that eats the margin we wanted to win (1 mark).

**Revise:** [[control-theory/117-compensator-design|Compensator Design]].

</details>

## Question 2

A lift has the plant $G(s) = \dfrac{1}{s(s + 2)}$ in a unity feedback loop.

### (a) Where must the pole be?
<!-- q: open id="ed0c3ccb" marks="4" -->

The lift must have $\zeta = 0.5$ and $\omega_n = 4$ rad/s. Find the closed-loop pole $s_d$ in the upper half of the plane. (4 marks)

<details><summary>Solution</summary>

**What we know:** $\zeta = 0.5$, $\omega_n = 4$ rad/s. **What we want:** $s_d = ?$

$$\begin{aligned}
s_d &= -\zeta\omega_n + j\omega_n\sqrt{1 - \zeta^2} &&\text{put the values in} \\
s_d &= -0.5 \times 4 + j4\sqrt{1 - 0.25} &&\text{work out each part} \\
s_d &= \mathbf{-2 + j3.46}
\end{aligned}$$

The real part earns (2 marks) and the imaginary part (2 marks).

**Revise:** [[control-theory/40-root-locus-design-1|Design by Root Locus 1]].

</details>

### (b) How many degrees are missing?
<!-- q: open id="4ca782a7" marks="5" -->

The plant is $G(s) = \dfrac{1}{s(s + 2)}$, and the pole we want is $s_d = -2 + j3.46$. Find the angle from each plant pole to $s_d$, and the angle that a lead compensator must add. (5 marks)

<details><summary>Solution</summary>

**What we know:** poles at $0$ and $-2$, $s_d = -2 + j3.46$. **What we want:** $\theta_c = ?$

- From $0$: $s_d$ is 2 to the left and 3.46 up, which is $180° - 60° = \mathbf{120°}$ (1 mark).
- From $-2$: $s_d$ is straight above, which is $\mathbf{90°}$ (1 mark).

$$\begin{aligned}
\theta_c &= \text{sum of the pole angles} - 180° &&\text{put the values in} \\
\theta_c &= 120° + 90° - 180° &&\text{work it from the left} \\
\theta_c &= \mathbf{30°}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[control-theory/40-root-locus-design-1|Design by Root Locus 1]].

</details>

### (c) Place the zero and the pole
<!-- q: open id="98aa5a53" marks="6" -->

A lead must add 30° at $s_d = -2 + j3.46$. Its zero is at $-4$. Find the angle of the zero, then the place of the pole. (6 marks)

<details><summary>Solution</summary>

**What we know:** $s_d = -2 + j3.46$, zero at $-4$, $\theta_c = 30°$. **What we want:** angle of the zero $= ?$, pole $= ?$

From $-4$, $s_d$ is 2 to the right and 3.46 up:

$$\begin{aligned}
\tan\theta_z &= \dfrac{\text{up}}{\text{across}} &&\text{put the values in} \\
\tan\theta_z &= \dfrac{3.46}{2} &&\text{divide} \\
\tan\theta_z &= 1.73 &&\text{take the inverse tangent} \\
\theta_z &= \mathbf{60°}
\end{aligned}$$

This earns (2 marks). The pole takes its own angle away, so it must have $60° - 30° = \mathbf{30°}$ (1 mark).

$$\begin{aligned}
\text{across} &= \dfrac{\text{up}}{\tan 30°} &&\text{put the values in} \\
\text{across} &= \dfrac{3.46}{0.577} &&\text{divide} \\
\text{across} &= 6
\end{aligned}$$

This earns (2 marks). So the pole stands 6 to the left of $-2$, at $\mathbf{-8}$ (1 mark).

![The s-plane with s d at minus 2 plus 3.46 j. The line from the zero at minus 4 rises at 60 degrees, and the line from the pole at minus 8 at 30 degrees](../../control-theory/images/eeg526-m2-angles.svg)

**Revise:** [[control-theory/40-root-locus-design-1|Design by Root Locus 1]].

</details>

## Question 3

A fish pond is modelled by $A = \begin{bmatrix} 0 & 1 \\ -2 & -3 \end{bmatrix}$ and $C = \begin{bmatrix} 1 & 0 \end{bmatrix}$. Only the first state, the water temperature, is measured.

### (a) Can we see everything?
<!-- q: open id="17d72dcc" marks="4" -->

Test whether the system with $A = \begin{bmatrix} 0 & 1 \\ -2 & -3 \end{bmatrix}$ and $C = \begin{bmatrix} 1 & 0 \end{bmatrix}$ is observable. What does the answer mean in plain words? (4 marks)

<details><summary>Solution</summary>

**What we know:** $A$ and $C$. **What we want:** $\det\mathcal{O} = ?$

$$\begin{aligned}
\mathcal{O} &= \begin{bmatrix} C \\ CA \end{bmatrix} &&\text{put the rows in} \\
\mathcal{O} &= \begin{bmatrix} 1 & 0 \\ 0 & 1 \end{bmatrix} &&\text{take the determinant} \\
\det\mathcal{O} &= \mathbf{1}
\end{aligned}$$

This earns (2 marks). It is not zero, so the pond is **observable** (1 mark). By watching only the temperature for a while, we can work out the other state too (1 mark).

**Revise:** [[control-theory/62-controllability-and-observability-1|Controllability and Observability 1]].

</details>

### (b) Design the observer
<!-- q: open id="41e25d49" marks="7" -->

For $A = \begin{bmatrix} 0 & 1 \\ -2 & -3 \end{bmatrix}$ and $C = \begin{bmatrix} 1 & 0 \end{bmatrix}$, find $L = \begin{bmatrix} l_1 \\ l_2 \end{bmatrix}$ so that the poles of $A - LC$ are at $-5$ and $-6$. (7 marks)

<details><summary>Solution</summary>

**What we know:** $A$, $C$, and poles at $-5$ and $-6$. **What we want:** $l_1 = ?$, $l_2 = ?$

$$\begin{aligned}
A - LC &= \begin{bmatrix} 0 & 1 \\ -2 & -3 \end{bmatrix} - \begin{bmatrix} l_1 \\ l_2 \end{bmatrix}\begin{bmatrix} 1 & 0 \end{bmatrix} &&\text{multiply, then subtract} \\
A - LC &= \begin{bmatrix} -l_1 & 1 \\ -2 - l_2 & -3 \end{bmatrix}
\end{aligned}$$

This earns (2 marks). Its characteristic equation is $(s + l_1)(s + 3) + 2 + l_2 = 0$, or

$$s^2 + (3 + l_1)s + (3l_1 + 2 + l_2) = 0$$

This earns (2 marks). We want $(s + 5)(s + 6) = s^2 + 11s + 30$ (1 mark). Match them:

- $3 + l_1 = 11$, so $l_1 = \mathbf{8}$ (1 mark).
- $3(8) + 2 + l_2 = 30$, so $l_2 = \mathbf{4}$ (1 mark).

**Revise:** [[control-theory/66-observers-1|Observers 1]].

</details>

### (c) Draw the observer
<!-- q: sketch id="469ceec7" marks="4" -->

Draw a block diagram of a plant with an observer. Show the input $u$, the output $y$, the estimate $\hat y$ and the gain $L$. (4 marks)

<details><summary>Solution</summary>

![The input u goes to the plant and to a copy of the model. The outputs y and y-hat are compared, and the difference goes through L back into the model](../../control-theory/images/eeg526-m2-observer.svg)

**What to check in your drawing:**

- The same $u$ goes into the plant and into the model (1 mark).
- The two outputs $y$ and $\hat y$ are compared (1 mark).
- The difference goes through $L$ (1 mark), and back into the **model**, not into the plant (1 mark).

**Revise:** [[control-theory/66-observers-1|Observers 1]].

</details>

## Question 4

### (a) A gain that changes with time
<!-- q: open id="bf193511" marks="7" -->

A plant is $\dot x = u$, and the cost is $J = \tfrac12\int_0^T (x^2 + u^2)\,dt$. The differential Riccati equation is $-\dot P = 1 - P^2$ with $P(T) = 0$. Show that $P(t) = \tanh(T - t)$ is its solution. Then find the gain $K = P$ at $t = 0$ when $T = 2$. What happens to the gain near the end? (7 marks)

<details><summary>Solution</summary>

**What we know:** the equation, $T = 2$. The slope of $\tanh v$ is $1 - \tanh^2 v$. **What we want:** $P(0) = ?$

At $t = T$, $\tanh 0 = 0$, so the end condition holds (1 mark). Then

$$\begin{aligned}
\dot P &= -(1 - \tanh^2(T - t)) &&\text{change the sign of both sides} \\
-\dot P &= 1 - \tanh^2(T - t) &&\text{write P for the tanh} \\
-\dot P &= 1 - P^2
\end{aligned}$$

which is the equation we were given (3 marks).

$$\begin{aligned}
P(0) &= \tanh(T - t) &&\text{put the values in} \\
P(0) &= \tanh 2 &&\text{find the value} \\
P(0) &= \mathbf{0.964}
\end{aligned}$$

This earns (2 marks). Near the end the gain falls to **0** (1 mark). There is no time left to be paid back for any effort.

![The gain stays near 1 for most of the two seconds, then falls to 0 at the end](../../control-theory/images/eeg526-m2-riccati.svg)

**Revise:** [[control-theory/78-lqr-1|LQR 1]].

</details>

### (b) A regulator with no end
<!-- q: open id="ccd0b1b6" marks="5" -->

A plant is $\dot x = -x + u$, and the cost is $J = \tfrac12\int_0^\infty (8x^2 + u^2)\,dt$. The steady Riccati equation is $2aP - \dfrac{P^2}{r} + q = 0$. Find $P$, the gain $K = \dfrac{P}{r}$, and the closed-loop pole. (5 marks)

<details><summary>Solution</summary>

**What we know:** $a = -1$, $q = 8$, $r = 1$. **What we want:** $P = ?$, $K = ?$, pole $= ?$

$$\begin{aligned}
2aP - \dfrac{P^2}{r} + q &= 0 &&\text{put the values in} \\
-2P - P^2 + 8 &= 0 &&\text{change all the signs} \\
P^2 + 2P - 8 &= 0 &&\text{factorise} \\
(P - 2)(P + 4) &= 0 &&\text{keep the positive root} \\
P &= \mathbf{2}
\end{aligned}$$

This earns (3 marks). Then $K = \mathbf{2}$ (1 mark), and the pole is $a - K$, which is **−3** (1 mark).

**Revise:** [[control-theory/78-lqr-1|LQR 1]].

</details>

### (c) Expensive effort
<!-- q: open id="dab2f9f7" marks="3" -->

In the cost $J = \tfrac12\int (qx^2 + ru^2)\,dt$, what happens to the gain, the speed and the effort when $r$ is made very big? Take a plant that is already stable. (3 marks)

<details><summary>Solution</summary>

Effort is now expensive, so the gain falls towards zero (1 mark). The response becomes slower, close to that of the plant alone (1 mark), and the motor does very little (1 mark).

**Revise:** [[control-theory/78-lqr-1|LQR 1]].

</details>

## Question 5

### (a) A relay that hums
<!-- q: open id="362f951f" marks="8" -->

A relay with levels $\pm 1.5$ drives the plant $G(s) = \dfrac{10}{s(s + 2)(s + 3)}$ in a unity feedback loop. The phase of $G$ is $-180°$ at $\omega = \sqrt{6}$ rad/s, and there $|G| = \dfrac{1}{3}$. Use $N(A) = \dfrac{4M}{\pi A}$ to predict the size and the frequency of the oscillation. (8 marks)

<details><summary>Solution</summary>

**What we know:** $M = 1.5$, $|G| = \dfrac{1}{3}$ at $\omega = \sqrt{6}$ rad/s. **What we want:** $A = ?$, $\omega = ?$

The loop swings by itself when $G(j\omega) = -\dfrac{1}{N(A)}$ (1 mark). A relay's $N(A)$ has no phase, so the swing is where the phase of $G$ is $-180°$ (1 mark):

$\omega$ is the square root of 6, which is **2.45 rad/s** (1 mark). The sizes must match too:

$$\begin{aligned}
|G|\,N(A) &= 1 &&\text{put the size of G in} \\
\dfrac{1}{3}N(A) &= 1 &&\text{multiply both sides by 3} \\
N(A) &= 3
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
N(A) &= \dfrac{4M}{\pi A} &&\text{swap N and A} \\
A &= \dfrac{4M}{\pi N} &&\text{put the values in} \\
A &= \dfrac{4 \times 1.5}{3\pi} &&\text{multiply on top} \\
A &= \dfrac{6}{3\pi} &&\text{cancel the 3} \\
A &= \dfrac{2}{\pi} &&\text{divide} \\
A &= \mathbf{0.64}
\end{aligned}$$

This earns (3 marks).

**Revise:** [[control-theory/111-nonlinear-design-1|Nonlinear Design 1]].

</details>

### (b) Name the nonlinearity
<!-- q: open id="064b25ec" marks="4" -->

Name the nonlinearity in each: (i) a valve that is fully open and can't open more; (ii) worn gears that must turn a little before they push back the other way; (iii) a room thermostat that is either on or off; (iv) a motor that doesn't move until its voltage passes 2 V. (4 marks)

<details><summary>Solution</summary>

- **(i)** **Saturation** (1 mark).
- **(ii)** **Backlash** (1 mark).
- **(iii)** **A relay** (1 mark).
- **(iv)** **A dead zone** (1 mark).

**Revise:** [[control-theory/86-nonlinear-systems|Nonlinear Systems]].

</details>

### (c) A test for linear
<!-- q: open id="0083ee00" marks="3" -->

A device gives $y = 3u + 2$. Test it with $u = 1$ and $u = 2$. Is it linear? What could you do to make it linear? (3 marks)

<details><summary>Solution</summary>

At $u = 1$, $y = 5$. At $u = 2$, $y = 8$ (1 mark). Doubling the input should double the output to 10, so it is **not linear** (1 mark). Measure from the resting value instead: with $w = y - 2$, $w = 3u$, which is linear (1 mark).

**Revise:** [[control-theory/86-nonlinear-systems|Nonlinear Systems]].

</details>

## Question 6

### (a) How big may the gain be?
<!-- q: open id="4f417441" marks="6" -->

A tank is sampled every $T$ seconds, and obeys $x[k+1] = x[k] + T\,u[k]$. The controller is $u[k] = -Kx[k]$. Find the closed-loop pole, and the range of $K$ for stability when $T = 0.2$ s. (6 marks)

<details><summary>Solution</summary>

**What we know:** the two rules, $T = 0.2$ s. **What we want:** pole $= ?$, range of $K = ?$

$$\begin{aligned}
x[k+1] &= x[k] + T\,u[k] &&\text{put the controller in} \\
x[k+1] &= x[k] - TKx[k] &&\text{take x[k] out} \\
x[k+1] &= (1 - KT)\,x[k]
\end{aligned}$$

So the pole is $z = \mathbf{1 - KT}$ (2 marks). It must lie inside the unit circle:

$$\begin{aligned}
-1 &< 1 - KT < 1 &&\text{take 1 away everywhere} \\
-2 &< -KT < 0 &&\text{change all the signs, and turn the signs of order round} \\
0 &< KT < 2 &&\text{put the value of T in} \\
0 &< 0.2K < 2 &&\text{divide everywhere by 0.2} \\
0 &< K < \mathbf{10}
\end{aligned}$$

This earns (3 marks). The same tank without sampling would be stable for every positive $K$ (1 mark).

**Revise:** [[control-theory/82-digital-control-1|Digital Control 1]].

</details>

### (b) From $s$ to $z$
<!-- q: open id="9e2f5766" marks="4" -->

A continuous pole is at $s = -5$. The sample time is $T = 0.1$ s. Find its place in the $z$-plane, and say whether it is stable. (4 marks)

<details><summary>Solution</summary>

**What we know:** $s = -5$, $T = 0.1$ s. **What we want:** $z = ?$

$$\begin{aligned}
z &= e^{sT} &&\text{put the values in} \\
z &= e^{-5 \times 0.1} &&\text{multiply} \\
z &= e^{-0.5} &&\text{find the power} \\
z &= \mathbf{0.607}
\end{aligned}$$

This earns (3 marks). It is inside the unit circle, so it is **stable** (1 mark).

**Revise:** [[control-theory/82-digital-control-1|Digital Control 1]].

</details>

### (c) How often should we look?
<!-- q: open id="6504b185" marks="5" -->

A loop has a closed-loop bandwidth of 3 Hz. A good rule is to sample 20 to 40 times faster. Find the range of sampling rates. Then find the delay that holding each sample adds, about $\dfrac{T}{2}$, at the slowest of these rates. (5 marks)

<details><summary>Solution</summary>

**What we know:** $f_b = 3$ Hz. **What we want:** $f_s = ?$, delay $= ?$

The rates run from $20 \times 3 = \mathbf{60}$ Hz to $40 \times 3 = \mathbf{120}$ Hz (2 marks). At 60 Hz:

$$\begin{aligned}
T &= \dfrac{1}{f_s} &&\text{put the value in} \\
T &= \dfrac{1}{60} &&\text{divide} \\
T &= 0.0167 \text{ s}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\text{delay} &= \dfrac{T}{2} &&\text{put the value in} \\
\text{delay} &= \dfrac{0.0167}{2} &&\text{divide} \\
\text{delay} &= \mathbf{0.0083 \text{ s}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[control-theory/82-digital-control-1|Digital Control 1]].

</details>

## About this mock exam

We hold no past paper for LAG-EEG 526, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three LAG-EEG 526 mocks together touch every topic on the course page. The machines and their numbers are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ccmas526_mocks.py`.
