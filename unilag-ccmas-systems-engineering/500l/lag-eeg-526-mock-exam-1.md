---
id: 60f1deb3-33e9-4e8c-98d0-366b48f45f47
kind: exam
minutes: 120
choose: 4
---

# LAG-EEG 526 Mock Exam 1

This paper covers three-term control, lead compensators, the state equations, pole placement, Lyapunov stability, digital simulation and nonlinearities. Sit it closed book, on paper, in one go. You need a calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) An oven that never gets there
<!-- q: open id="a987d2ee" marks="6" -->

An oven under proportional control has a loop with a constant gain of $2K_p$ for slow signals. The heat asked for is a step. The steady error, as a share of the step, is $e = \dfrac{1}{1 + 2K_p}$. Find the error when $K_p = 4.5$, and the $K_p$ that brings it down to 4%. (6 marks)

<details><summary>Solution</summary>

**What we know:** $K_p = 4.5$, then $e = 0.04$. **What we want:** $e = ?$, then $K_p = ?$

$$\begin{aligned}
e &= \dfrac{1}{1 + 2K_p} &&\text{put the value in} \\
e &= \dfrac{1}{1 + 2 \times 4.5} &&\text{multiply below} \\
e &= \dfrac{1}{1 + 9} &&\text{add below} \\
e &= \dfrac{1}{10} &&\text{divide} \\
e &= \mathbf{0.1}
\end{aligned}$$

That is 10% (2 marks).

$$\begin{aligned}
e &= \dfrac{1}{1 + 2K_p} &&\text{turn both sides upside down} \\
\dfrac{1}{e} &= 1 + 2K_p &&\text{put the value in} \\
\dfrac{1}{0.04} &= 1 + 2K_p &&\text{divide} \\
25 &= 1 + 2K_p &&\text{take 1 from both sides} \\
24 &= 2K_p &&\text{divide both sides by 2} \\
\mathbf{12} &= K_p
\end{aligned}$$

This earns (3 marks). The error gets smaller, but it is never zero. For that, you need the integral term (1 mark).

**Revise:** [[control-theory/32-pid-control-1|PID Control 1]].

</details>

### (b) Which terms?
<!-- q: open id="06126f61" marks="4" -->

Choose P, PI, PD or PID for each case: (i) a water level must be exactly right, and speed doesn't matter; (ii) a cart on a rail swings about its target, and its steady error is already zero; (iii) a room heater may be a little off, and must be cheap and simple; (iv) a drone must stop swinging **and** hold its exact height against the wind. (4 marks)

<details><summary>Solution</summary>

- **(i)** **PI** (1 mark). The integral removes the steady error.
- **(ii)** **PD** (1 mark). The derivative adds damping.
- **(iii)** **P** (1 mark).
- **(iv)** **PID** (1 mark). It needs both.

**Revise:** [[control-theory/33-pid-control-2|PID Control 2]].

</details>

### (c) Which compensator?
<!-- q: open id="b35b0ead" marks="5" -->

Say what a lead and a lag compensator each do to the crossover frequency and to the speed of the loop. Then choose one for a loop that is fast enough, has a noisy sensor, and needs a smaller error to a ramp. (5 marks)

<details><summary>Solution</summary>

- A **lead** adds phase near the crossover and moves it up, so the loop is faster (2 marks).
- A **lag** makes the high-frequency gain smaller than the low-frequency gain. If it is used to win phase margin, the crossover moves down and the loop is slower (2 marks).
- Choose the **lag** (1 mark). It raises the gain only for slow signals, and doesn't make the noise louder.

**Revise:** [[control-theory/117-compensator-design|Compensator Design]].

</details>

## Question 2

### (a) Read the lead
<!-- q: open id="46437bde" marks="6" -->

A lead compensator is $G_c(s) = \dfrac{1 + s/3}{1 + s/27}$. Find the frequency where its phase lead is biggest, the size of that lead, and the extra gain there. (6 marks)

<details><summary>Solution</summary>

**What we know:** $z_c = 3$, $p_c = 27$ rad/s. **What we want:** $\omega_m = ?$, $\phi_m = ?$, extra gain $= ?$

$$\begin{aligned}
\omega_m &= \sqrt{z_c\,p_c} &&\text{put the values in} \\
\omega_m &= \sqrt{3 \times 27} &&\text{multiply} \\
\omega_m &= \sqrt{81} &&\text{take the square root} \\
\omega_m &= \mathbf{9 \text{ rad/s}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\sin\phi_m &= \dfrac{p_c - z_c}{p_c + z_c} &&\text{put the values in} \\
\sin\phi_m &= \dfrac{27 - 3}{27 + 3} &&\text{subtract on top} \\
\sin\phi_m &= \dfrac{24}{27 + 3} &&\text{add below} \\
\sin\phi_m &= \dfrac{24}{30} &&\text{divide} \\
\sin\phi_m &= 0.8 &&\text{take the inverse sine} \\
\phi_m &= \mathbf{53.1°}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\text{extra gain} &= \sqrt{\dfrac{p_c}{z_c}} &&\text{put the values in} \\
\text{extra gain} &= \sqrt{\dfrac{27}{3}} &&\text{divide} \\
\text{extra gain} &= \sqrt{9} &&\text{take the square root} \\
\text{extra gain} &= \mathbf{3}
\end{aligned}$$

This earns (2 marks).

![The Bode plot of the lead. The phase makes a hill with its top at 9 radians a second](../../control-theory/images/eeg526-m1-lead.svg)

**Revise:** [[control-theory/117-compensator-design|Compensator Design]].

</details>

### (b) A camera arm that shakes
<!-- q: open id="e557562a" marks="6" -->

The loop of a camera arm has a phase margin of 25°. You want 50°, and you allow 5° extra. The gain of the loop falls to $\dfrac{1}{\sqrt{3}}$ at 12 rad/s. Design the lead: find $\phi_m$, $\alpha$, $z_c$ and $p_c$. (6 marks)

<details><summary>Solution</summary>

**What we know:** present 25°, wanted 50°, extra 5°, $\omega_m = 12$ rad/s. **What we want:** $\phi_m = ?$, $\alpha = ?$, $z_c = ?$, $p_c = ?$

$$\begin{aligned}
\phi_m &= \text{wanted} - \text{present} + \text{extra} &&\text{put the values in} \\
\phi_m &= 50° - 25° + 5° &&\text{work it from the left} \\
\phi_m &= \mathbf{30°}
\end{aligned}$$

This earns (1 mark). The sine of 30° is 0.5.

$$\begin{aligned}
\alpha &= \dfrac{1 + \sin\phi_m}{1 - \sin\phi_m} &&\text{put the value in} \\
\alpha &= \dfrac{1 + 0.5}{1 - 0.5} &&\text{add on top} \\
\alpha &= \dfrac{1.5}{1 - 0.5} &&\text{subtract below} \\
\alpha &= \dfrac{1.5}{0.5} &&\text{divide} \\
\alpha &= \mathbf{3}
\end{aligned}$$

This earns (2 marks). The lead lifts the gain by $\sqrt{3}$, so 12 rad/s becomes the new crossover (1 mark).

$$\begin{aligned}
z_c &= \dfrac{\omega_m}{\sqrt{\alpha}} &&\text{put the values in} \\
z_c &= \dfrac{12}{1.732} &&\text{divide} \\
z_c &= \mathbf{6.93 \text{ rad/s}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
p_c &= \omega_m\sqrt{\alpha} &&\text{put the values in} \\
p_c &= 12 \times 1.732 &&\text{multiply} \\
p_c &= \mathbf{20.8 \text{ rad/s}}
\end{aligned}$$

This earns (1 mark).

**Revise:** [[control-theory/117-compensator-design|Compensator Design]].

</details>

### (c) Why a few degrees more?
<!-- q: open id="e656fb17" marks="3" -->

When we design a lead, we ask for about 5° more than the sum says. Why? What will happen if we ask for 40° more? (3 marks)

<details><summary>Solution</summary>

The lead also raises the gain, so the crossover moves up (1 mark), and there the plant itself has less phase left (1 mark). With 40° more, the two corners stand very far apart, so fast noise becomes much louder and works the motor for nothing (1 mark).

**Revise:** [[control-theory/117-compensator-design|Compensator Design]].

</details>

## Question 3

A drone hangs in the air and is pushed. Its tilt obeys $\dot{\mathbf{x}} = A\mathbf{x}$ with $A = \begin{bmatrix} 0 & 1 \\ -6 & -5 \end{bmatrix}$ and $\mathbf{x}(0) = \begin{bmatrix} 1 \\ 0 \end{bmatrix}$. Here $x_1$ is the tilt and $x_2 = \dot x_1$.

### (a) Solve the state equation
<!-- q: open id="5cea1390" marks="7" -->

For $A = \begin{bmatrix} 0 & 1 \\ -6 & -5 \end{bmatrix}$ and $\mathbf{x}(0) = \begin{bmatrix} 1 \\ 0 \end{bmatrix}$, find the eigenvalues, then $x_1(t)$. (7 marks)

<details><summary>Solution</summary>

**What we know:** $A$ and $\mathbf{x}(0)$. **What we want:** the eigenvalues $= ?$, $x_1(t) = ?$

$$\begin{aligned}
\det(sI - A) &= 0 &&\text{write the determinant out} \\
s(s + 5) + 6 &= 0 &&\text{open the bracket} \\
s^2 + 5s + 6 &= 0 &&\text{factorise} \\
(s + 2)(s + 3) &= 0 &&\text{read the roots} \\
s &= \mathbf{-2,\ -3}
\end{aligned}$$

This earns (3 marks). So $x_1(t) = ae^{-2t} + be^{-3t}$ (1 mark). Now use the start:

- $x_1(0) = 1$ gives $a + b = 1$.
- $x_2(0) = 0$ gives $-2a - 3b = 0$.

The two equations earn (1 mark). From the second, $a = -1.5b$, and then the first gives $b = -2$ and $a = 3$ (1 mark).

$$x_1(t) = \mathbf{3e^{-2t} - 2e^{-3t}}$$

This earns (1 mark).

![The tilt starts at 1 and falls smoothly towards 0, with 0.66 at half a second](../../control-theory/images/eeg526-m1-tilt.svg)

**Revise:** [[control-theory/58-state-space-3|State Space 3]].

</details>

### (b) Half a second later
<!-- q: exact id="cf94f9b1" marks="3" answer="0.66" -->

A drone's tilt is $x_1(t) = 3e^{-2t} - 2e^{-3t}$. Find $x_1$ at $t = 0.5$ s, to two decimal places. (3 marks)

<details><summary>Solution</summary>

**What we know:** $t = 0.5$ s, so the powers are $-1$ and $-1.5$. From a calculator, $3e^{-1}$ is 1.1036 and $2e^{-1.5}$ is 0.4463. **What we want:** $x_1 = ?$

$$\begin{aligned}
x_1 &= 3e^{-2t} - 2e^{-3t} &&\text{put the value in} \\
x_1 &= 1.1036 - 0.4463 &&\text{subtract} \\
x_1 &= \mathbf{0.66}
\end{aligned}$$

**Revise:** [[control-theory/58-state-space-3|State Space 3]].

</details>

### (c) Is it safe, and how slow is it?
<!-- q: open id="7927dc03" marks="5" -->

A system has eigenvalues $-2$ and $-3$. Is it stable? Which eigenvalue decides how long it takes to settle? Estimate the settling time as four time constants. (5 marks)

<details><summary>Solution</summary>

It is **stable**, since both eigenvalues are negative (1 mark). The one nearest zero, $-2$, dies most slowly, so it decides (1 mark).

**What we know:** $s = -2$. **What we want:** $\tau = ?$, settling time $= ?$

$$\begin{aligned}
\tau &= \dfrac{1}{|s|} &&\text{put the value in} \\
\tau &= \dfrac{1}{2} &&\text{divide} \\
\tau &= 0.5 \text{ s}
\end{aligned}$$

This earns (1 mark). Four time constants are $4 \times 0.5 = \mathbf{2}$ s (2 marks).

**Revise:** [[control-theory/57-state-space-2|State Space 2]].

</details>

## Question 4

A self-balancing robot falls over if nobody helps it. Near upright, $\dot{\mathbf{x}} = A\mathbf{x} + Bu$ with $A = \begin{bmatrix} 0 & 1 \\ 2 & -1 \end{bmatrix}$ and $B = \begin{bmatrix} 0 \\ 1 \end{bmatrix}$.

### (a) Can the motor save it?
<!-- q: open id="f1fa65fe" marks="5" -->

For $A = \begin{bmatrix} 0 & 1 \\ 2 & -1 \end{bmatrix}$ and $B = \begin{bmatrix} 0 \\ 1 \end{bmatrix}$, show that the system is unstable, and test whether it is controllable. (5 marks)

<details><summary>Solution</summary>

The characteristic equation is $s^2 + s - 2 = (s + 2)(s - 1) = 0$. The root $s = +1$ is positive, so it is **unstable** (2 marks).

**What we know:** $A$ and $B$. **What we want:** $\det\mathcal{C} = ?$

$$\begin{aligned}
\mathcal{C} &= \begin{bmatrix} B & AB \end{bmatrix} &&\text{put the columns in} \\
\mathcal{C} &= \begin{bmatrix} 0 & 1 \\ 1 & -1 \end{bmatrix} &&\text{take the determinant} \\
\det\mathcal{C} &= \mathbf{-1}
\end{aligned}$$

This earns (2 marks). It is not zero, so the robot is **controllable** (1 mark).

**Revise:** [[control-theory/62-controllability-and-observability-1|Controllability and Observability 1]].

</details>

### (b) Place the poles
<!-- q: open id="a3525d88" marks="7" -->

For $A = \begin{bmatrix} 0 & 1 \\ 2 & -1 \end{bmatrix}$ and $B = \begin{bmatrix} 0 \\ 1 \end{bmatrix}$, find $K = \begin{bmatrix} k_1 & k_2 \end{bmatrix}$ in $u = -K\mathbf{x}$ that puts the closed-loop poles at $-3$ and $-4$. (7 marks)

<details><summary>Solution</summary>

**What we know:** $A$, $B$, and poles at $-3$ and $-4$. **What we want:** $k_1 = ?$, $k_2 = ?$

$$\begin{aligned}
A - BK &= \begin{bmatrix} 0 & 1 \\ 2 & -1 \end{bmatrix} - \begin{bmatrix} 0 \\ 1 \end{bmatrix}\begin{bmatrix} k_1 & k_2 \end{bmatrix} &&\text{multiply, then subtract} \\
A - BK &= \begin{bmatrix} 0 & 1 \\ 2 - k_1 & -1 - k_2 \end{bmatrix}
\end{aligned}$$

This earns (2 marks). Its characteristic equation is

$$s^2 + (1 + k_2)s + (k_1 - 2) = 0$$

This earns (2 marks). We want

$$(s + 3)(s + 4) = s^2 + 7s + 12$$

This earns (1 mark). Match them term by term:

- $1 + k_2 = 7$, so $k_2 = \mathbf{6}$ (1 mark).
- $k_1 - 2 = 12$, so $k_1 = \mathbf{14}$ (1 mark).

**Revise:** [[control-theory/64-pole-placement-1|Pole Placement 1]].

</details>

### (c) Why not at $-300$?
<!-- q: open id="43d6fa86" marks="3" -->

State feedback can put the poles of a controllable system anywhere. Give two reasons why an engineer doesn't put them very far to the left. What must be true of the states before $u = -K\mathbf{x}$ can be used at all? (3 marks)

<details><summary>Solution</summary>

- Very fast poles need huge gains, so the motor reaches its limit (1 mark).
- Huge gains also make sensor noise huge (1 mark).
- Every state must be measured, or estimated with an observer (1 mark).

**Revise:** [[control-theory/64-pole-placement-1|Pole Placement 1]].

</details>

## Question 5

### (a) What makes a Lyapunov function?
<!-- q: open id="778d0c7a" marks="4" -->

State the two things that $V(\mathbf{x})$ must obey before it can prove asymptotic stability. Say which of these is positive definite: (i) $x_1^2 + 3x_2^2$; (ii) $x_1^2$, for a system with two states. (4 marks)

<details><summary>Solution</summary>

- $V$ must be positive definite: zero at the origin, and positive everywhere else (1 mark).
- $\dot V$ must be negative definite: negative everywhere except at the origin (1 mark).
- **(i)** is positive definite (1 mark).
- **(ii)** is not (1 mark). It is zero at $(0, 5)$, which is not the origin.

**Revise:** [[control-theory/99-lyapunov-stability-1|Lyapunov Stability 1]].

</details>

### (b) Prove it
<!-- q: open id="8e4a4ea2" marks="7" -->

A system obeys $\dot x_1 = -x_1 - 2x_2$ and $\dot x_2 = x_1 - x_2$. Use $V = \tfrac12x_1^2 + x_2^2$ to find out whether the origin is asymptotically stable. (7 marks)

<details><summary>Solution</summary>

**What we know:** the two equations and $V$. **What we want:** $\dot V = ?$

$V$ is positive definite, since both squares have plus signs (1 mark).

$$\begin{aligned}
\dot V &= \dfrac{\partial V}{\partial x_1}\dot x_1 + \dfrac{\partial V}{\partial x_2}\dot x_2 &&\text{find the two slopes} \\
\dot V &= x_1\dot x_1 + 2x_2\dot x_2 &&\text{put the equations in} \\
\dot V &= x_1(-x_1 - 2x_2) + 2x_2(x_1 - x_2) &&\text{open the brackets} \\
\dot V &= -x_1^2 - 2x_1x_2 + 2x_1x_2 - 2x_2^2 &&\text{cancel the middle terms} \\
\dot V &= \mathbf{-x_1^2 - 2x_2^2}
\end{aligned}$$

The working earns (4 marks). This is negative everywhere except at the origin (1 mark), so the origin is **asymptotically stable** (1 mark).

![Ovals of constant V around the origin, and a path that starts outside and crosses each oval inwards until it reaches the origin](../../control-theory/images/eeg526-m1-ovals.svg)

**Revise:** [[control-theory/101-lyapunov-stability-3|Lyapunov Stability 3]].

</details>

### (c) When the slope is only "not positive"
<!-- q: open id="70087ecc" marks="4" -->

A mass on a spring with a damper has $V$ equal to its energy, and $\dot V = -cx_2^2$, where $x_2$ is the speed. Why is this not negative definite? What does it prove on its own, and which idea finishes the proof? (4 marks)

<details><summary>Solution</summary>

- At $x_2 = 0$ it is zero, whatever the position is (1 mark).
- On its own it proves only that the origin is **stable** (1 mark).
- **LaSalle's** idea finishes it (1 mark). The mass can't stay at zero speed anywhere except at the origin, because the spring pulls it away. So it must come to rest there (1 mark).

**Revise:** [[control-theory/103-lyapunov-stability-5|Lyapunov Stability 5]].

</details>

## Question 6

### (a) Four steps by hand
<!-- q: open id="520f951c" marks="6" -->

A digital filter obeys $y[k] = 0.5\,y[k-1] + u[k]$, with $y[-1] = 0$ and $u[k] = 1$ for $k \ge 0$. Find $y[0]$ to $y[3]$, and the value that $y$ settles at. (6 marks)

<details><summary>Solution</summary>

**What we know:** the rule, $y[-1] = 0$, $u = 1$. **What we want:** $y[0]$ to $y[3] = ?$, final $y = ?$

Each step takes half of the last value and adds 1:

| $k$ | half of the last value | $y[k]$ |
| --: | --: | --: |
| 0 | 0 | **1** |
| 1 | 0.5 | **1.5** |
| 2 | 0.75 | **1.75** |
| 3 | 0.875 | **1.875** |

One mark for each row (4 marks).

When it has settled, $y[k]$ and $y[k-1]$ are the same number:

$$\begin{aligned}
y &= 0.5y + 1 &&\text{take 0.5y from both sides} \\
0.5y &= 1 &&\text{divide both sides by 0.5} \\
y &= \mathbf{2}
\end{aligned}$$

This earns (2 marks).

![Dots at 1, 1.5, 1.75 and 1.875, climbing towards a dashed line at 2](../../control-theory/images/eeg526-m1-filter.svg)

**Revise:** [[control-theory/83-digital-control-2|Digital Control 2]].

</details>

### (b) Its transfer function
<!-- q: open id="0c903577" marks="5" -->

Find $\dfrac{Y(z)}{U(z)}$ for $y[k] = 0.5\,y[k-1] + u[k]$. Find its pole, and say whether it is stable. (5 marks)

<details><summary>Solution</summary>

**What we know:** the rule. A delay of one step multiplies by $z^{-1}$. **What we want:** $\dfrac{Y}{U} = ?$, pole $= ?$

$$\begin{aligned}
Y &= 0.5z^{-1}Y + U &&\text{collect the Y terms on the left} \\
Y(1 - 0.5z^{-1}) &= U &&\text{divide both sides by U and by the bracket} \\
\dfrac{Y}{U} &= \dfrac{1}{1 - 0.5z^{-1}} &&\text{multiply top and bottom by z} \\
\dfrac{Y}{U} &= \mathbf{\dfrac{z}{z - 0.5}}
\end{aligned}$$

This earns (3 marks). The pole is $z = \mathbf{0.5}$ (1 mark). It lies inside the unit circle, so the filter is **stable** (1 mark).

**Revise:** [[control-theory/83-digital-control-2|Digital Control 2]].

</details>

### (c) Four troublemakers
<!-- q: sketch id="bc2f8769" marks="4" -->

Sketch the output against the input for each of these nonlinearities: saturation, dead zone, relay and backlash. (4 marks)

<details><summary>Solution</summary>

![Four small graphs. Saturation is a slope that goes flat at both ends. The dead zone is flat in the middle. The relay jumps from low to high. Backlash makes a loop with a different path up and down](../../control-theory/images/eeg526-m1-nonlinear.svg)

**What to check in your drawing:**

- Saturation: a straight slope that goes flat at both ends (1 mark).
- Dead zone: no output for small inputs, then a slope on each side (1 mark).
- Relay: only two levels, with a jump at zero (1 mark).
- Backlash: one path going up and another coming down, with arrows (1 mark).

**Revise:** [[control-theory/86-nonlinear-systems|Nonlinear Systems]].

</details>

## About this mock exam

We hold no past paper for LAG-EEG 526, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three LAG-EEG 526 mocks together touch every topic on the course page. The machines and their numbers are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ccmas526_mocks.py`.
