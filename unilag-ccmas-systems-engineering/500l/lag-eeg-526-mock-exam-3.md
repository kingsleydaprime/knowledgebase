---
id: 4bbe20b5-da9d-42e7-94cb-5a04f198e106
kind: exam
minutes: 120
choose: 4
---

# LAG-EEG 526 Mock Exam 3

This paper covers PD and PI control, lag-lead compensators, the transition matrix, uncontrollable systems, observer-based feedback, the Lyapunov equation and discrete design. Sit it closed book, on paper, in one go. You need a calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Tune a PD controller
<!-- q: open id="3a630f10" marks="6" -->

A cart on ice has the plant $G(s) = \dfrac{1}{s^2}$. With a PD controller, $K_p + K_ds$, its closed-loop characteristic equation is $s^2 + K_ds + K_p = 0$. Choose $K_p$ and $K_d$ for $\zeta = 0.5$ and $\omega_n = 6$ rad/s. What does the cart do if $K_d = 0$? (6 marks)

<details><summary>Solution</summary>

**What we know:** $\zeta = 0.5$, $\omega_n = 6$ rad/s. **What we want:** $K_p = ?$, $K_d = ?$

Compare with $s^2 + 2\zeta\omega_ns + \omega_n^2 = 0$ (1 mark):

$$\begin{aligned}
K_p &= \omega_n^2 &&\text{put the value in} \\
K_p &= 6^2 &&\text{square it} \\
K_p &= \mathbf{36}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
K_d &= 2\zeta\omega_n &&\text{put the values in} \\
K_d &= 2 \times 0.5 \times 6 &&\text{multiply the first two} \\
K_d &= 1 \times 6 &&\text{multiply} \\
K_d &= \mathbf{6}
\end{aligned}$$

This earns (2 marks). With $K_d = 0$ there is no damping, so the cart swings for ever (1 mark).

**Revise:** [[control-theory/33-pid-control-2|PID Control 2]].

</details>

### (b) Why the integral wins
<!-- q: open id="1b2bf0db" marks="4" -->

A pump under P control stops a little below the right level. Under PI control it reaches the right level exactly. Explain why, in plain words. What new danger does the integral bring? (4 marks)

<details><summary>Solution</summary>

- With P alone, the pump runs only while there is an error, and it needs some push to hold the level. So some error must stay (1 mark).
- The integral keeps adding up the error for as long as there is any (1 mark). It stops growing only when the error is zero, and then its stored value holds the pump (1 mark).
- It adds phase lag, so the loop can swing more. Naming windup is also right (1 mark).

**Revise:** [[control-theory/32-pid-control-1|PID Control 1]].

</details>

### (c) A small, fast noise
<!-- q: open id="8547f1f8" marks="5" -->

A sensor adds the noise $0.01\sin(100t)$ to the error. The derivative gain is $K_d = 2$. Find the size of the noise that comes out of the derivative term. Then name the usual cure. (5 marks)

<details><summary>Solution</summary>

**What we know:** size 0.01, $\omega = 100$ rad/s, $K_d = 2$. **What we want:** size out $= ?$

The slope of $\sin(100t)$ has a size of 100 (1 mark).

$$\begin{aligned}
\text{size out} &= K_d \times \omega \times \text{size in} &&\text{put the values in} \\
\text{size out} &= 2 \times 100 \times 0.01 &&\text{multiply the first two} \\
\text{size out} &= 200 \times 0.01 &&\text{multiply} \\
\text{size out} &= \mathbf{2}
\end{aligned}$$

This earns (3 marks). That is 200 times bigger than the noise that came in. The cure is a low-pass filter on the derivative term (1 mark).

**Revise:** [[control-theory/33-pid-control-2|PID Control 2]].

</details>

## Question 2

### (a) Sketch the lag-lead
<!-- q: sketch id="0923f359" marks="7" -->

Sketch the gain of $G_c(s) = \dfrac{(1 + s)(1 + s/4)}{(1 + s/0.1)(1 + s/40)}$ in dB against frequency, with straight lines. Mark the four corners and the gain of the flat part in the middle. (7 marks)

<details><summary>Solution</summary>

![Straight lines. The gain is 0 decibels up to 0.1, falls to minus 20 at 1, stays flat until 4, and climbs back to 0 at 40 radians a second](../../control-theory/images/eeg526-m3-laglead.svg)

**What to check in your drawing:**

- 0 dB up to 0.1 rad/s (1 mark).
- A fall of 20 dB a decade from 0.1 to 1 rad/s (2 marks).
- Flat at $-20$ dB from 1 to 4 rad/s (2 marks).
- A climb of 20 dB a decade from 4 to 40 rad/s (1 mark).
- 0 dB again above 40 rad/s (1 mark).

**Revise:** [[control-theory/117-compensator-design|Compensator Design]].

</details>

### (b) Which half does what?
<!-- q: open id="eb17f966" marks="4" -->

In a lag-lead compensator with corners at 0.1, 1, 4 and 40 rad/s, which two corners make the lag, and which two make the lead? What does each half do for the loop? (4 marks)

<details><summary>Solution</summary>

- The lag has its pole at **0.1** and its zero at **1** (1 mark). It gives slow signals more gain, so the steady error is smaller (1 mark).
- The lead has its zero at **4** and its pole at **40** (1 mark). It adds phase near the crossover, so the loop swings less (1 mark).

**Revise:** [[control-theory/117-compensator-design|Compensator Design]].

</details>

### (c) Follow the sun more closely
<!-- q: open id="5c78dac3" marks="4" -->

A solar panel has $K_v = 10$. Its owner wants $K_v = 40$ without changing the crossover at 4.4 rad/s. Design a lag with its zero at 0.4 rad/s, and give the steady error to a unit ramp before and after. (4 marks)

<details><summary>Solution</summary>

**What we know:** $K_v$ from 10 to 40, $z_c = 0.4$ rad/s. **What we want:** $\beta = ?$, $p_c = ?$, errors $= ?$

The lag must give $\beta = 40/10 = \mathbf{4}$ (1 mark).

$$\begin{aligned}
p_c &= \dfrac{z_c}{\beta} &&\text{put the values in} \\
p_c &= \dfrac{0.4}{4} &&\text{divide} \\
p_c &= \mathbf{0.1 \text{ rad/s}}
\end{aligned}$$

This earns (1 mark). The error to a unit ramp is $\dfrac{1}{K_v}$, so it falls from **0.1** (1 mark) to **0.025** (1 mark).

**Revise:** [[control-theory/117-compensator-design|Compensator Design]].

</details>

## Question 3

### (a) An electric wheelchair rolls
<!-- q: open id="21e5ccf9" marks="5" -->

A wheelchair rolls with its motor off: $\dot x_1 = x_2$ and $\dot x_2 = 0$, so $A = \begin{bmatrix} 0 & 1 \\ 0 & 0 \end{bmatrix}$. Find $e^{At}$. Then find the state at $t = 4$ s from $\mathbf{x}(0) = \begin{bmatrix} 2 \\ 3 \end{bmatrix}$. (5 marks)

<details><summary>Solution</summary>

**What we know:** $A$, $\mathbf{x}(0)$, $t = 4$ s. **What we want:** $e^{At} = ?$, $\mathbf{x}(4) = ?$

Here $A^2 = 0$ (1 mark), so the series stops after two terms:

$$\begin{aligned}
e^{At} &= I + At + \dfrac{A^2t^2}{2} + \cdots &&\text{drop the zero terms} \\
e^{At} &= I + At &&\text{write the matrix out} \\
e^{At} &= \begin{bmatrix} 1 & t \\ 0 & 1 \end{bmatrix}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\mathbf{x}(4) &= e^{4A}\,\mathbf{x}(0) &&\text{put the values in} \\
\mathbf{x}(4) &= \begin{bmatrix} 1 & 4 \\ 0 & 1 \end{bmatrix}\begin{bmatrix} 2 \\ 3 \end{bmatrix} &&\text{multiply the rows by the column} \\
\mathbf{x}(4) &= \mathbf{\begin{bmatrix} 14 \\ 3 \end{bmatrix}}
\end{aligned}$$

This earns (2 marks). It has rolled from 2 m to 14 m, at a steady 3 m/s.

**Revise:** [[control-theory/58-state-space-3|State Space 3]].

</details>

### (b) One mode is out of reach
<!-- q: open id="d413cbdb" marks="5" -->

A system has $A = \begin{bmatrix} -1 & 0 \\ 0 & 2 \end{bmatrix}$ and $B = \begin{bmatrix} 1 \\ 0 \end{bmatrix}$. Show that it is not controllable. Can state feedback make it stable? (5 marks)

<details><summary>Solution</summary>

**What we know:** $A$ and $B$. **What we want:** $\det\mathcal{C} = ?$

$$\begin{aligned}
\mathcal{C} &= \begin{bmatrix} B & AB \end{bmatrix} &&\text{put the columns in} \\
\mathcal{C} &= \begin{bmatrix} 1 & -1 \\ 0 & 0 \end{bmatrix} &&\text{take the determinant} \\
\det\mathcal{C} &= \mathbf{0}
\end{aligned}$$

This earns (3 marks), so it is **not controllable**. The input never reaches $x_2$, whose eigenvalue is $+2$ (1 mark). That mode grows whatever we do, so state feedback **can't** make it stable (1 mark).

**Revise:** [[control-theory/62-controllability-and-observability-1|Controllability and Observability 1]].

</details>

### (c) Back to a transfer function
<!-- q: open id="f26331cd" marks="5" -->

Find $C(sI - A)^{-1}B$ for $A = \begin{bmatrix} 0 & 1 \\ -4 & -5 \end{bmatrix}$, $B = \begin{bmatrix} 0 \\ 1 \end{bmatrix}$ and $C = \begin{bmatrix} 2 & 1 \end{bmatrix}$. Give its poles and its zero. (5 marks)

<details><summary>Solution</summary>

**What we know:** $A$, $B$ and $C$. **What we want:** the transfer function $= ?$

- $\det(sI - A) = s(s + 5) + 4 = s^2 + 5s + 4$ (1 mark).
- $(sI - A)^{-1}B = \dfrac{1}{s^2 + 5s + 4}\begin{bmatrix} 1 \\ s \end{bmatrix}$ (2 marks).

$$C(sI - A)^{-1}B = \mathbf{\dfrac{s + 2}{s^2 + 5s + 4}}$$

This earns (1 mark). The poles are $-1$ and $-4$, and the zero is $-2$ (1 mark).

**Revise:** [[control-theory/56-state-space-1|State Space 1]].

</details>

## Question 4

A chemical reactor is unstable: $\dot x = 3x + u$, and we measure $y = x$ with a poor sensor.

### (a) Two separate jobs
<!-- q: open id="c6d7fcbd" marks="4" -->

What does the separation principle say about a controller that uses state feedback with an observer? How fast do we usually make the observer, compared with the controller, and why? (4 marks)

<details><summary>Solution</summary>

- We can design the feedback gain $K$ and the observer gain $L$ separately (1 mark). The closed loop then has the poles of $A - BK$ and the poles of $A - LC$ together (1 mark).
- The observer is usually a few times faster (1 mark), so that the estimate is right before the controller leans on it (1 mark).

**Revise:** [[control-theory/66-observers-1|Observers 1]].

</details>

### (b) Both gains
<!-- q: open id="b0f9b26c" marks="6" -->

For $\dot x = 3x + u$ and $y = x$, find $K$ that puts the controller's pole at $-2$, and $L$ that puts the observer's pole at $-10$. List all the poles of the whole loop. (6 marks)

<details><summary>Solution</summary>

**What we know:** $a = 3$, $b = 1$, $c = 1$, poles at $-2$ and $-10$. **What we want:** $K = ?$, $L = ?$

$$\begin{aligned}
a - bK &= -2 &&\text{put the values in} \\
3 - K &= -2 &&\text{take K to the right and 2 to the left} \\
\mathbf{5} &= K
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
a - Lc &= -10 &&\text{put the values in} \\
3 - L &= -10 &&\text{take L to the right and 10 to the left} \\
\mathbf{13} &= L
\end{aligned}$$

This earns (2 marks). The whole loop has poles at **−2** and **−10** (2 marks).

**Revise:** [[control-theory/66-observers-1|Observers 1]].

</details>

### (c) Reach the right level
<!-- q: open id="b598bb79" marks="5" -->

The loop $\dot x = 3x + u$ uses $u = -5x + Nr$, where $r$ is the level we want. Find $N$ so that $x$ settles exactly at $r$. What happens if the real plant is a little different from the model? (5 marks)

<details><summary>Solution</summary>

**What we know:** $\dot x = 3x + u$, $u = -5x + Nr$. **What we want:** $N = ?$

$$\begin{aligned}
\dot x &= 3x - 5x + Nr &&\text{collect the x terms} \\
\dot x &= -2x + Nr &&\text{at rest, the left side is 0} \\
0 &= -2x + Nr &&\text{we want x to be r} \\
0 &= -2r + Nr &&\text{divide both sides by r} \\
0 &= -2 + N &&\text{add 2 to both sides} \\
\mathbf{2} &= N
\end{aligned}$$

This earns (4 marks). If the plant is different, $N$ is slightly wrong and a steady error stays. An integral term cures it (1 mark).

**Revise:** [[control-theory/64-pole-placement-1|Pole Placement 1]].

</details>

## Question 5

A ship's roll is modelled by $\dot{\mathbf{x}} = A\mathbf{x}$ with $A = \begin{bmatrix} 0 & 1 \\ -2 & -3 \end{bmatrix}$.

### (a) Solve the Lyapunov equation
<!-- q: open id="85621080" marks="8" -->

Solve $PA + A^TP = -I$ for $A = \begin{bmatrix} 0 & 1 \\ -2 & -3 \end{bmatrix}$ and $P = \begin{bmatrix} p_1 & p_2 \\ p_2 & p_3 \end{bmatrix}$. (8 marks)

<details><summary>Solution</summary>

**What we know:** $A$, and $Q = I$. **What we want:** $p_1 = ?$, $p_2 = ?$, $p_3 = ?$

Multiply out, and match the entries one by one. Setting them up earns (3 marks):

- Top left: $-4p_2 = -1$.
- Top right: $p_1 - 3p_2 - 2p_3 = 0$.
- Bottom right: $2p_2 - 6p_3 = -1$.

The first gives $p_2 = \mathbf{0.25}$ (1 mark).

$$\begin{aligned}
2p_2 - 6p_3 &= -1 &&\text{put the value in} \\
0.5 - 6p_3 &= -1 &&\text{take 0.5 from both sides} \\
-6p_3 &= -1.5 &&\text{divide both sides by −6} \\
p_3 &= \mathbf{0.25}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
p_1 - 3p_2 - 2p_3 &= 0 &&\text{put the values in} \\
p_1 - 0.75 - 0.5 &= 0 &&\text{take the numbers to the right} \\
p_1 &= \mathbf{1.25}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[control-theory/105-lyapunov-stability-7|Lyapunov Stability 7]].

</details>

### (b) Read the verdict
<!-- q: open id="daf9c6ea" marks="3" -->

The Lyapunov equation with $Q = I$ gives $P = \begin{bmatrix} 1.25 & 0.25 \\ 0.25 & 0.25 \end{bmatrix}$. Is $P$ positive definite? What does that prove about $\dot{\mathbf{x}} = A\mathbf{x}$? (3 marks)

<details><summary>Solution</summary>

The first entry, 1.25, is positive (1 mark). **What we want next:** $\det P = ?$

$$\begin{aligned}
\det P &= p_1p_3 - p_2^2 &&\text{put the values in} \\
\det P &= 1.25 \times 0.25 - 0.25^2 &&\text{multiply the first pair} \\
\det P &= 0.3125 - 0.25^2 &&\text{square} \\
\det P &= 0.3125 - 0.0625 &&\text{subtract} \\
\det P &= \mathbf{0.25}
\end{aligned}$$

That is positive too, so $P$ is positive definite (1 mark). The system is **asymptotically stable** (1 mark).

**Revise:** [[control-theory/105-lyapunov-stability-7|Lyapunov Stability 7]].

</details>

### (c) Where the straight line fails
<!-- q: open id="1117127e" marks="4" -->

Look at $\dot x = -x^3$. What does its linear model at $x = 0$ say about stability? Then use $V = \tfrac12x^2$. (4 marks)

<details><summary>Solution</summary>

The slope of $-x^3$ at $0$ is $0$, so the linear model has its pole at 0 and **can't decide** (1 mark). **What we want next:** $\dot V = ?$

$$\begin{aligned}
\dot V &= x\dot x &&\text{put the equation in} \\
\dot V &= x(-x^3) &&\text{multiply} \\
\dot V &= \mathbf{-x^4}
\end{aligned}$$

This earns (2 marks). It is negative everywhere except at $0$, so the origin is **asymptotically stable** (1 mark).

**Revise:** [[control-theory/101-lyapunov-stability-3|Lyapunov Stability 3]].

</details>

## Question 6

### (a) Halve it at every step
<!-- q: open id="d295c5f3" marks="6" -->

A plant obeys $x[k+1] = 2x[k] + u[k]$. Find $K$ in $u[k] = -Kx[k]$ that puts the closed-loop pole at $0.5$. Then give $x[1]$, $x[2]$ and $x[3]$ from $x[0] = 8$. Is the plant stable without control? (6 marks)

<details><summary>Solution</summary>

**What we know:** pole wanted 0.5, $x[0] = 8$. **What we want:** $K = ?$, $x[1]$ to $x[3] = ?$

$$\begin{aligned}
2 - K &= 0.5 &&\text{take K to the right and 0.5 to the left} \\
\mathbf{1.5} &= K
\end{aligned}$$

This earns (2 marks). Each step now halves $x$, so it goes **4**, **2**, **1** (3 marks). Without control the pole is 2, outside the unit circle, so the plant is unstable (1 mark).

![Two sets of dots. Without control x doubles at each step and leaves the picture. With control it goes 8, 4, 2, 1](../../control-theory/images/eeg526-m3-halve.svg)

**Revise:** [[control-theory/82-digital-control-1|Digital Control 1]].

</details>

### (b) A lead for a computer
<!-- q: open id="b07c25f1" marks="6" -->

A lead compensator is $\dfrac{U(s)}{E(s)} = \dfrac{s + 2}{s + 10}$. Turn it into a rule for a computer with $T = 0.1$ s. Replace each derivative by (new value − old value) ÷ $T$. (6 marks)

<details><summary>Solution</summary>

**What we know:** $T = 0.1$ s, so $\dfrac{1}{T} = 10$. **What we want:** $u[k] = ?$

$$\begin{aligned}
(s + 10)U &= (s + 2)E &&\text{write it with derivatives} \\
\dot u + 10u &= \dot e + 2e &&\text{replace the derivatives} \\
10(u[k] - u[k-1]) + 10u[k] &= 10(e[k] - e[k-1]) + 2e[k] &&\text{collect the terms} \\
20u[k] - 10u[k-1] &= 12e[k] - 10e[k-1] &&\text{take the old u to the right} \\
20u[k] &= 10u[k-1] + 12e[k] - 10e[k-1] &&\text{divide both sides by 20} \\
u[k] &= \mathbf{0.5u[k-1] + 0.6e[k] - 0.5e[k-1]}
\end{aligned}$$

Each of the first three lines earns 1 mark (3 marks), collecting the terms earns (1 mark), and the rule earns (2 marks).

**Revise:** [[control-theory/84-digital-control-3|Digital Control 3]].

</details>

### (c) Two kinds of swinging
<!-- q: open id="22f5c1c3" marks="3" -->

A spring with no friction swings for ever, and so does a relay loop in a limit cycle. Push each one harder at the start. What happens to the size of the swing in each case? (3 marks)

<details><summary>Solution</summary>

The spring swings **bigger** for ever, because its size depends on the push (1 mark). The limit cycle goes back to **its own size** after a while (1 mark), since the nonlinearity sets it. Only a nonlinear system can have a limit cycle (1 mark).

**Revise:** [[control-theory/86-nonlinear-systems|Nonlinear Systems]].

</details>

## About this mock exam

We hold no past paper for LAG-EEG 526, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three LAG-EEG 526 mocks together touch every topic on the course page. The machines and their numbers are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ccmas526_mocks.py`.
