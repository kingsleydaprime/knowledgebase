---
id: e42af8ed-4271-4a1f-96b5-7c66ebbc9e81
kind: exam
minutes: 120
choose: 3
---

# SSG 435 Mock Exam 3

This is a full practice paper in the style of the older SSG 435 (Control Systems Analysis) papers, with new questions. It covers the topics the past papers and Mock 2 left out: Bode plots, Nyquist, polar and inverse Nyquist plots, state space, analogue computers, lag design and the linear quadratic regulator (LQR). Take it after Mocks 1 and 2. Sit it closed book, on paper, with a calculator, in one go.

**Instructions:** answer **any three** of the five questions. Each carries 20 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 40 minutes for each question. Worked answers open after you submit; mark your answers against them honestly.

## Question 1

### (a) Two crossovers and two margins
<!-- q: open id="0685ae7a" marks="4" -->

Explain gain crossover frequency, phase crossover frequency, gain margin and phase margin. (4 marks)

<details><summary>Solution</summary>

One mark each **(4 marks)**:

1. **Gain crossover frequency:** the frequency where the loop's gain is exactly 1, which is 0 dB.
2. **Phase crossover frequency:** the frequency where the loop's phase is exactly $-180°$.
3. **Gain margin:** how many times bigger the gain could get before the loop becomes unstable. It is $1/|L|$, read at the **phase** crossover.
4. **Phase margin:** how many more degrees of lag the loop could take before it becomes unstable. It is $180° + \angle L$, read at the **gain** crossover.

**Revise:** [[control-theory/45-frequency-response-3|Frequency Response 3]].

</details>

### (b) Sketch the Bode plot
<!-- q: sketch id="a701fd4a" marks="8" -->

Sketch the Bode plot of $L(s) = \dfrac{40}{s(s + 2)(s + 10)}$, using straight lines for the gain. Mark the slope of each part, and the gain at 1, 2 and 10 rad/s. (8 marks)

<details><summary>Solution</summary>

**Step 1: the corner form (2 marks).** Make every bracket start with 1, so the corners can be read off.

$$\begin{aligned}
L &= \frac{40}{s(s + 2)(s + 10)} &&\text{take } 2 \text{ and } 10 \text{ out of the brackets} \\
L &= \frac{40}{2 \times 10 \times s(1 + s/2)(1 + s/10)} &&\text{divide } 40 \text{ by } 20 \\
L &= \frac{2}{s(1 + s/2)(1 + s/10)}
\end{aligned}$$

The corners are at 2 and 10 rad/s.

**Step 2: the gains (3 marks).** Before the first corner, the line is $20\log_{10}(2/\omega)$.

- At $\omega = 1$: $20\log_{10} 2 = 6.02$, about $6$ dB.
- At $\omega = 2$: $20\log_{10} 1 = 0$ dB.
- From 2 to 10 the slope is $-40$ dB per decade, so the gain falls by $40\log_{10}(10/2)$:

$$\begin{aligned}
\text{gain at } 10 &= \text{gain at } 2 - 40\log_{10}\tfrac{10}{2} &&\text{put the values in} \\
\text{gain at } 10 &= 0 - 40(0.699) &&\text{multiply} \\
\text{gain at } 10 &= \mathbf{-28} \text{ dB}
\end{aligned}$$

**Step 3: the sketch (3 marks).**

![Bode plot: the gain falls at 20, then 40, then 60 dB per decade, through 6 dB at 1, 0 dB at 2 and -28 dB at 10. The phase falls from -90 towards -270 degrees](../../control-theory/images/ssg435-m3-bode.svg)

**What to check in your drawing:**

- The slope is $-20$ dB per decade up to 2 rad/s, because of the one integrator.
- It becomes $-40$ at the corner 2, and $-60$ at the corner 10.
- The line passes 6 dB, 0 dB and $-28$ dB at 1, 2 and 10 rad/s.
- The phase starts near $-90°$ and falls smoothly towards $-270°$.

**Revise:** [[control-theory/43-frequency-response-1|Frequency Response 1]].

</details>

### (c) The gain margin
<!-- q: open id="4c3164ac" marks="4" -->

Find the gain margin of $L(s) = \dfrac{40}{s(s + 2)(s + 10)}$, as a ratio and in dB. (4 marks)

<details><summary>Solution</summary>

**Step 1: the phase crossover (2 marks).** Put $s = j\omega$ in the bottom. $s(s+2)(s+10) = s^3 + 12s^2 + 20s$, which becomes $-12\omega^2 + j(20\omega - \omega^3)$. The phase is $-180°$ when the bottom is real and negative, so the imaginary part must be zero.

$$\begin{aligned}
20\omega - \omega^3 &= 0 &&\text{divide by } \omega\text{, then add } \omega^2 \text{ to both sides} \\
20 &= \omega^2 &&\text{take the square root} \\
\omega &= \mathbf{4.47} \text{ rad/s}
\end{aligned}$$

**Step 2: the gain there (1 mark).**

$$\begin{aligned}
L &= \frac{40}{-12\omega^2} &&\text{put } \omega^2 = 20 \text{ in} \\
L &= \frac{40}{-240} &&\text{divide} \\
L &= -\tfrac16
\end{aligned}$$

**Step 3: the margin (1 mark).**

$$\begin{aligned}
GM &= \frac{1}{|L|} &&\text{put the value in} \\
GM &= \frac{1}{1/6} &&\text{divide} \\
GM &= \mathbf{6}
\end{aligned}$$

In decibels, $20\log_{10} 6 = \mathbf{15.6}$ dB. The gain could be made 6 times bigger before the loop goes unstable.

**Revise:** [[control-theory/45-frequency-response-3|Frequency Response 3]] and [[control-theory/46-frequency-response-4|Frequency Response 4]].

</details>

### (d) The phase margin
<!-- q: open id="f2b347dd" marks="4" -->

The loop $L(s) = \dfrac{40}{s(s + 2)(s + 10)}$ has a gain of 1 at $\omega = 1.56$ rad/s. Find its phase margin, and say whether the closed loop is stable. (4 marks)

<details><summary>Solution</summary>

**Step 1: the phase (2 marks).** The integrator gives $-90°$, and each bracket takes away its own angle.

$$\begin{aligned}
\angle L &= -90° - \tan^{-1}\tfrac{\omega}{2} - \tan^{-1}\tfrac{\omega}{10} &&\text{put } \omega = 1.56 \text{ in} \\
\angle L &= -90° - \tan^{-1}(0.78) - \tan^{-1}(0.156) &&\text{find the angles} \\
\angle L &= -90° - 38.0° - 8.9° &&\text{subtract} \\
\angle L &= -136.9°
\end{aligned}$$

**Step 2: the margin (1 mark).**

$$\begin{aligned}
PM &= 180° + \angle L &&\text{put the value in} \\
PM &= 180° - 136.9° &&\text{subtract} \\
PM &= \mathbf{43°}
\end{aligned}$$

**Step 3: the verdict (1 mark).** The phase margin is positive and $L$ has no pole in the right half-plane, so the closed loop is **stable**. A margin of about 43° means a damping ratio near 0.43, so expect some overshoot.

**Revise:** [[control-theory/45-frequency-response-3|Frequency Response 3]].

</details>

## Question 2

### (a) The Nyquist criterion
<!-- q: open id="233cb1a2" marks="4" -->

State the Nyquist stability criterion and explain each letter in it. (4 marks)

<details><summary>Solution</summary>

**The criterion (1 mark):**

$$Z = N + P$$

**The letters (2 marks):**

1. **$P$** is the number of poles of the open loop $L(s)$ in the right half-plane.
2. **$N$** is the number of times the plot of $L(j\omega)$ goes **clockwise** round the point $-1$. An anticlockwise turn counts as $-1$.
3. **$Z$** is the number of closed-loop poles in the right half-plane.

**The verdict (1 mark).** The closed loop is stable only when $Z = 0$. If the open loop is already stable, then $P = 0$, and the plot must not go round $-1$ at all.

**Revise:** [[control-theory/49-nyquist-1|Nyquist 1]].

</details>

### (b) Sketch the polar plot
<!-- q: sketch id="cb290c4a" marks="8" -->

Sketch the polar plot of $L(s) = \dfrac{12}{(s + 1)(s + 2)(s + 3)}$ for $\omega$ from $0$ to $\infty$. Find where it starts, where it crosses each axis, and where it ends. (8 marks)

<details><summary>Solution</summary>

**Step 1: put $s = j\omega$ in (2 marks).** The bottom is $s^3 + 6s^2 + 11s + 6$. With $s^2 = -\omega^2$ and $s^3 = -j\omega^3$, it becomes

$$L(j\omega) = \frac{12}{(6 - 6\omega^2) + j(11\omega - \omega^3)}$$

**Step 2: the start and the end (1 mark).** At $\omega = 0$, $L = \tfrac{12}{6} = \mathbf{2}$, on the positive real axis. As $\omega \to \infty$ it goes to $0$, arriving at $-270°$ because there are three more poles than zeros.

**Step 3: the imaginary axis (1 mark).** The real part of the bottom is zero when $6 - 6\omega^2 = 0$, so $\omega = 1$ rad/s.

$$\begin{aligned}
L &= \frac{12}{j(11\omega - \omega^3)} &&\text{put } \omega = 1 \text{ in} \\
L &= \frac{12}{j10} &&\text{divide, using } \tfrac1j = -j \\
L &= \mathbf{-1.2j}
\end{aligned}$$

**Step 4: the negative real axis (2 marks).** The imaginary part of the bottom is zero when $11\omega - \omega^3 = 0$, so $\omega^2 = 11$ and $\omega = 3.32$ rad/s.

$$\begin{aligned}
L &= \frac{12}{6 - 6\omega^2} &&\text{put } \omega^2 = 11 \text{ in} \\
L &= \frac{12}{6 - 66} &&\text{subtract, then divide} \\
L &= \mathbf{-0.2}
\end{aligned}$$

**The sketch (2 marks).**

![Polar plot: it starts at 2, curves down through -1.2j, crosses the negative real axis at -0.2 and ends at the origin. The point -1 is outside it](../../control-theory/images/ssg435-m3-polar.svg)

**What to check in your drawing:**

- It starts at $2$ and moves **clockwise**, down into the fourth quarter.
- It crosses the imaginary axis at $-1.2j$ and the real axis at $-0.2$.
- It enters the origin from above.
- The point $-1$ is marked, and the curve passes to the **right** of it.

**Revise:** [[control-theory/51-nyquist-3|Nyquist 3]].

</details>

### (c) The verdict from the plot
<!-- q: open id="ac471c13" marks="3" -->

The polar plot of $L(s) = \dfrac{12}{(s + 1)(s + 2)(s + 3)}$ crosses the negative real axis at $-0.2$ and does not go round $-1$. Is the closed loop stable? Find the gain margin, and the number that must replace 12 to put the loop on the edge of instability. (3 marks)

<details><summary>Solution</summary>

**Stability (1 mark).** The open-loop poles are $-1$, $-2$ and $-3$, so $P = 0$. The plot doesn't go round $-1$, so $N = 0$. Then $Z = N + P = 0$, and the loop is **stable**.

**The gain margin (1 mark).**

$$\begin{aligned}
GM &= \frac{1}{|L|} &&\text{put the crossing in} \\
GM &= \frac{1}{0.2} &&\text{divide} \\
GM &= \mathbf{5}
\end{aligned}$$

**The edge (1 mark).** The gain can grow 5 times, so the number on top becomes $12 \times 5 = \mathbf{60}$. The crossing is then at $-1$ exactly.

**Revise:** [[control-theory/49-nyquist-1|Nyquist 1]].

</details>

### (d) The inverse plot
<!-- q: sketch id="1d68ae48" marks="5" -->

For $L(s) = \dfrac{12}{(s + 1)(s + 2)(s + 3)}$, sketch the inverse Nyquist plot, $1/L(j\omega)$, for $\omega \geq 0$. The values of $L$ are $2$ at $\omega = 0$, $-1.2j$ at $\omega = 1$ and $-0.2$ at $\omega = 3.32$. Show how to read the gain margin and the stability from it. (5 marks)

<details><summary>Solution</summary>

**The points (2 marks).** Turn each value upside down:

- $\dfrac{1}{2} = \mathbf{0.5}$ at $\omega = 0$.
- $\dfrac{1}{-1.2j} = \mathbf{0.833j}$ at $\omega = 1$, because $\dfrac{1}{-j} = j$.
- $\dfrac{1}{-0.2} = \mathbf{-5}$ at $\omega = 3.32$.

After that it goes off to infinity, because $L$ goes to zero.

**The sketch (2 marks).**

![Inverse plot: it starts at 0.5, rises through 0.833j, crosses the negative real axis at -5 and goes off to infinity. The point -1 is between the origin and the crossing](../../control-theory/images/ssg435-m3-inverse.svg)

**What to check in your drawing:**

- It starts at $0.5$ and goes **up**, because turning a number upside down also flips its angle.
- It crosses the imaginary axis at $0.833j$ and the negative real axis at $-5$.
- The point $-1$ lies between the origin and the crossing.

**Reading it (1 mark).** The gain margin is simply the distance from the origin to the crossing, $5$. The full curve, with its mirror image for negative $\omega$, makes no clockwise turn round $-1$, and $L$ has no zero in the right half-plane, so $Z = 0$ and the loop is stable.

**Revise:** [[control-theory/54-inverse-nyquist-plots-1|Inverse Nyquist Plots 1]].

</details>

## Question 3

### (a) What the state is
<!-- q: open id="e7ad7c78" marks="4" -->

What is the state of a system? Write the two state-space equations, and give two things state space can do that a transfer function can't. (4 marks)

<details><summary>Solution</summary>

**The state (1 mark)** is the smallest set of numbers you need now, together with the future input, to work out everything the system will do next. For a moving car these are its position and its speed.

**The equations (1 mark):**

$$\dot{\mathbf x} = A\mathbf x + B\mathbf u, \qquad \mathbf y = C\mathbf x + D\mathbf u$$

$A$ says how the state changes by itself, $B$ how the input pushes it, $C$ what the sensors see, and $D$ any part of the input that goes straight to the output.

**Two advantages (2 marks, 1 each).** Any two of these:

1. It handles many inputs and many outputs with the same two equations.
2. It includes the starting conditions. A transfer function assumes the system starts from rest.
3. It shows what is happening inside, including a part that the output never shows.
4. It works for nonlinear systems and systems that change with time, in the form $\dot{\mathbf x} = f(\mathbf x, \mathbf u, t)$.

**Revise:** [[control-theory/56-state-space-1|State Space 1]].

</details>

### (b) From an equation to matrices
<!-- q: open id="751dc7ed" marks="6" -->

A system obeys $\ddot y + 4\dot y + 3y = 2u$. Write it in state-space form with $x_1 = y$ and $x_2 = \dot y$. Then find its eigenvalues and say whether it is stable. (6 marks)

<details><summary>Solution</summary>

**Step 1: one equation for each state (2 marks).** From the definitions, $\dot x_1 = x_2$. For the second, make $\ddot y$ the subject:

$$\begin{aligned}
\ddot y + 4\dot y + 3y &= 2u &&\text{subtract } 4\dot y \text{ and } 3y \text{ from both sides} \\
\ddot y &= -3y - 4\dot y + 2u &&\text{use the names } x_1 \text{ and } x_2 \\
\dot x_2 &= -3x_1 - 4x_2 + 2u
\end{aligned}$$

**Step 2: the matrices (2 marks).**

$$\dot{\mathbf x} = \begin{bmatrix} 0 & 1 \\ -3 & -4 \end{bmatrix}\mathbf x + \begin{bmatrix} 0 \\ 2 \end{bmatrix}u, \qquad y = \begin{bmatrix} 1 & 0 \end{bmatrix}\mathbf x$$

**Step 3: the eigenvalues (2 marks).**

$$\begin{aligned}
\det(sI - A) &= 0 &&\text{put } A \text{ in} \\
\det\begin{bmatrix} s & -1 \\ 3 & s + 4 \end{bmatrix} &= 0 &&\text{multiply across and subtract} \\
s(s + 4) - (-1)(3) &= 0 &&\text{open the brackets} \\
s^2 + 4s + 3 &= 0 &&\text{factorise} \\
(s + 1)(s + 3) &= 0
\end{aligned}$$

The eigenvalues are $-1$ and $-3$. Both are negative, so the system is **stable**.

![The eigenvalues -1 and -3 are both in the left half of the s-plane](../../control-theory/images/ssg435-m3-eigen.svg)

**Revise:** [[control-theory/56-state-space-1|State Space 1]] and [[control-theory/57-state-space-2|State Space 2]].

</details>

### (c) Back to a transfer function
<!-- q: open id="ef675c9b" marks="5" -->

Find the transfer function $C(sI - A)^{-1}B$ of the system with $A = \begin{bmatrix} 0 & 1 \\ -3 & -4 \end{bmatrix}$, $B = \begin{bmatrix} 0 \\ 2 \end{bmatrix}$ and $C = \begin{bmatrix} 1 & 0 \end{bmatrix}$. (5 marks)

<details><summary>Solution</summary>

**Step 1: the inverse (3 marks).** For a $2 \times 2$ matrix, swap the two numbers on the main diagonal, change the sign of the other two, and divide by the determinant. Here $sI - A = \begin{bmatrix} s & -1 \\ 3 & s + 4 \end{bmatrix}$, and its determinant is $s^2 + 4s + 3$.

$$(sI - A)^{-1} = \frac{1}{s^2 + 4s + 3}\begin{bmatrix} s + 4 & 1 \\ -3 & s \end{bmatrix}$$

**Step 2: multiply by $B$, then by $C$ (2 marks).**

$$\begin{aligned}
T &= C(sI - A)^{-1}B &&\text{put the matrices in} \\
T &= \frac{1}{s^2 + 4s + 3}\begin{bmatrix} 1 & 0 \end{bmatrix}\begin{bmatrix} s + 4 & 1 \\ -3 & s \end{bmatrix}\begin{bmatrix} 0 \\ 2 \end{bmatrix} &&\text{multiply the last two} \\
T &= \frac{1}{s^2 + 4s + 3}\begin{bmatrix} 1 & 0 \end{bmatrix}\begin{bmatrix} 2 \\ 2s \end{bmatrix} &&\text{multiply again} \\
T &= \frac{2}{s^2 + 4s + 3}
\end{aligned}$$

The bottom is the same $s^2 + 4s + 3$ whose roots are the eigenvalues. That is why the eigenvalues of $A$ are the poles.

**Revise:** [[control-theory/57-state-space-2|State Space 2]].

</details>

### (d) Can we steer it, and can we see it?
<!-- q: open id="29d091ed" marks="5" -->

Explain controllability and observability. Then test the system with $A = \begin{bmatrix} 0 & 1 \\ -3 & -4 \end{bmatrix}$, $B = \begin{bmatrix} 0 \\ 2 \end{bmatrix}$ and $C = \begin{bmatrix} 1 & 0 \end{bmatrix}$ for both. (5 marks)

<details><summary>Solution</summary>

**The meanings (2 marks, 1 each).** A system is **controllable** when the input can move the state from any point to any other point in a finite time. It is **observable** when watching the output for a while is enough to work out the whole state.

**Controllable? (2 marks)** First $AB$, then the matrix $[B \;\; AB]$:

$$\begin{aligned}
AB &= \begin{bmatrix} 0 & 1 \\ -3 & -4 \end{bmatrix}\begin{bmatrix} 0 \\ 2 \end{bmatrix} &&\text{multiply} \\
AB &= \begin{bmatrix} 2 \\ -8 \end{bmatrix}
\end{aligned}$$

$$\begin{aligned}
\det[B \;\; AB] &= \det\begin{bmatrix} 0 & 2 \\ 2 & -8 \end{bmatrix} &&\text{multiply across and subtract} \\
\det[B \;\; AB] &= 0 - 4 = -4
\end{aligned}$$

It isn't zero, so the matrix has full rank and the system is **controllable**.

**Observable? (1 mark)** $CA = \begin{bmatrix} 0 & 1 \end{bmatrix}$, so $\begin{bmatrix} C \\ CA \end{bmatrix} = \begin{bmatrix} 1 & 0 \\ 0 & 1 \end{bmatrix}$. Its determinant is $1$, not zero, so the system is **observable**.

**Revise:** [[control-theory/62-controllability-and-observability-1|Controllability and Observability 1]].

</details>

## Question 4

### (a) The blocks of an analogue computer
<!-- q: open id="a76545ef" marks="3" -->

What is an analogue computer? Name its three basic blocks and say what each one does. (3 marks)

<details><summary>Solution</summary>

An analogue computer is a set of electronic blocks wired together so that their voltages obey the same equations as the system being studied. You read the answer by measuring the voltages. One mark for each block **(3 marks)**:

1. **Integrator:** its output is the running total of its input. Feed it $\dot x$ and it gives $x$. Its starting voltage is set to $x(0)$.
2. **Summer:** it adds and subtracts its inputs.
3. **Coefficient potentiometer:** it multiplies a voltage by a fixed number.

**Revise:** [[control-theory/61-analogue-computer-simulation|Analogue Computer Simulation]].

</details>

### (b) Patch a second-order system
<!-- q: sketch id="28f881b2" marks="6" -->

Draw the analogue computer patch diagram for $\ddot x + 2\dot x + 5x = 10u$. What value does $x$ settle at when $u = 1$? (6 marks)

<details><summary>Solution</summary>

**Step 1: make the highest derivative the subject (1 mark).**

$$\begin{aligned}
\ddot x + 2\dot x + 5x &= 10u &&\text{subtract } 2\dot x \text{ and } 5x \text{ from both sides} \\
\ddot x &= 10u - 2\dot x - 5x
\end{aligned}$$

The summer makes the right-hand side. One integrator turns $\ddot x$ into $\dot x$, and a second turns $\dot x$ into $x$.

**Step 2: the patch (4 marks).**

![Patch diagram: u times 10 enters a summer, whose output x double dot goes through two integrators to give x dot then x. A coefficient 2 feeds x dot back and a coefficient 5 feeds x back, both with minus signs](../../control-theory/images/ssg435-m3-patch.svg)

**What to check in your drawing:**

- The summer has three inputs: $+10u$, $-2\dot x$ and $-5x$.
- Its output, $\ddot x$, goes into the first integrator.
- There are two integrators in a row, giving $\dot x$ and then $x$.
- $\dot x$ goes back through a coefficient of 2, and $x$ goes back through a coefficient of 5.

**Step 3: the final value (1 mark).** At rest, $\ddot x$ and $\dot x$ are both zero.

$$\begin{aligned}
5x &= 10u &&\text{put } u = 1 \text{ in, then divide both sides by } 5 \\
x &= \mathbf{2}
\end{aligned}$$

The roots of $s^2 + 2s + 5$ are $-1 \pm 2j$, in the left half-plane, so it does settle.

**Revise:** [[control-theory/61-analogue-computer-simulation|Analogue Computer Simulation]].

</details>

### (c) Keep the voltages in range
<!-- q: open id="4bf74487" marks="3" -->

The amplifiers of an analogue computer go flat above 10 V. In a run, the position $x$ will reach 25 m and the speed $\dot x$ will reach 40 m/s. Choose the smallest amplitude scale for each, and say what happens if you don't scale. (3 marks)

<details><summary>Solution</summary>

**The scales (2 marks, 1 each).** The scale is how much of the real quantity one volt stands for.

$$\begin{aligned}
\text{scale of } x &= \frac{\text{largest value}}{\text{largest voltage}} &&\text{put the values in} \\
\text{scale of } x &= \frac{25}{10} &&\text{divide} \\
\text{scale of } x &= \mathbf{2.5} \text{ m per volt}
\end{aligned}$$

$$\begin{aligned}
\text{scale of } \dot x &= \frac{\text{largest value}}{\text{largest voltage}} &&\text{put the values in} \\
\text{scale of } \dot x &= \frac{40}{10} &&\text{divide} \\
\text{scale of } \dot x &= \mathbf{4} \text{ m/s per volt}
\end{aligned}$$

**Without scaling (1 mark).** The voltages would have to reach 25 V and 40 V. The amplifiers can't, so they stay flat at 10 V. This is called **saturation**, and the trace is then wrong. When you read a scaled trace, multiply the voltage by its scale to get the real value.

**Revise:** [[control-theory/61-analogue-computer-simulation|Analogue Computer Simulation]].

</details>

### (d) Design a lag compensator
<!-- q: open id="24e77824" marks="8" -->

A unity feedback loop has $G(s) = \dfrac{4}{s(s + 2)}$. Its closed-loop poles, $-1 \pm j1.732$, are good enough. Design a lag compensator that raises $K_v$ to 10 without moving them much. Put the zero at $-0.1$, and check the angle it adds. What happens to the error to a unit ramp? (8 marks)

<details><summary>Solution</summary>

**Step 1: the velocity constant now (1 mark).**

$$\begin{aligned}
K_v &= \lim_{s \to 0} sG(s) &&\text{cancel the } s \text{ and put } s = 0 \\
K_v &= \frac{4}{2} &&\text{divide} \\
K_v &= \mathbf{2}
\end{aligned}$$

**Step 2: how much bigger it must be (1 mark).**

$$\begin{aligned}
\beta &= \frac{K_v \text{ wanted}}{K_v \text{ now}} &&\text{put the values in} \\
\beta &= \frac{10}{2} &&\text{divide} \\
\beta &= \mathbf{5}
\end{aligned}$$

**Step 3: the pole (1 mark).** The pole is $\beta$ times nearer the origin than the zero.

$$\begin{aligned}
p &= \frac{z}{\beta} &&\text{put the values in} \\
p &= \frac{0.1}{5} &&\text{divide} \\
p &= 0.02
\end{aligned}$$

**The compensator (1 mark):** $G_c(s) = \dfrac{s + 0.1}{s + 0.02}$. At $s = 0$ it is $0.1/0.02 = 5$, which is the extra gain we want.

**Step 4: check the angle at $s = -1 + j1.732$ (2 marks).**

- From the zero at $-0.1$, the arrow is $-0.9 + j1.732$, at $117.5°$.
- From the pole at $-0.02$, the arrow is $-0.98 + j1.732$, at $119.5°$.

$$\begin{aligned}
\text{angle added} &= \text{zero's angle} - \text{pole's angle} &&\text{put the values in} \\
\text{angle added} &= 117.5° - 119.5° &&\text{subtract} \\
\text{angle added} &= \mathbf{-2°}
\end{aligned}$$

That is less than 5°, so the locus hardly moves. The natural frequency goes from 2 to 1.96 rad/s, and the damping ratio from 0.5 to 0.49.

**Step 5: the ramp error (2 marks).** The error is $1/K_v$, so it falls from $\tfrac12 = 0.5$ to $\tfrac{1}{10} = 0.1$, five times smaller.

![The ramp error settles at 0.5 without the lag. With the lag it falls slowly to 0.1](../../control-theory/images/ssg435-m3-lag.svg)

The last part of the fall is slow, because the closed loop now has a slow pole near $-0.1$. That is the price of a lag.

**Revise:** [[control-theory/40-root-locus-design-1|Root Locus Design 1]] and [[control-theory/41-root-locus-design-2|Root Locus Design 2]].

</details>

## Question 5

### (a) What Q and R do
<!-- q: open id="b96741d3" marks="4" -->

The linear quadratic regulator (LQR) makes $J = \tfrac12\int_0^\infty (\mathbf x^TQ\mathbf x + \mathbf u^TR\mathbf u)\,dt$ as small as possible. Explain what $Q$ and $R$ do, and give Bryson's rule for choosing them. (4 marks)

<details><summary>Solution</summary>

**$Q$ (1 mark)** is the price of being away from zero. A bigger $Q$ makes the controller bring the state back faster.

**$R$ (1 mark)** is the price of using the input. A bigger $R$ makes the controller gentler, so it saves fuel but is slower. Only the size of $Q$ compared with $R$ matters: doubling both changes nothing about the controller.

**Bryson's rule (2 marks).** Decide the largest value you can accept for each state and each input. Then each weight is 1 divided by the square of that value:

$$Q_{ii} = \frac{1}{(\text{largest acceptable } x_i)^2}, \qquad R_{jj} = \frac{1}{(\text{largest acceptable } u_j)^2}$$

It puts metres, degrees and volts on the same scale. After that, simulate and adjust.

**Revise:** [[control-theory/78-lqr-1|LQR 1]].

</details>

### (b) LQR on an unstable plant
<!-- q: open id="c1191e09" marks="8" -->

The plant $\dot x = x + u$ is unstable. Find the control law $u = -Kx$ that makes $J = \tfrac12\int_0^\infty (3x^2 + u^2)\,dt$ as small as possible. Find the closed-loop pole, and the cost from $x(0) = 2$. (8 marks)

<details><summary>Solution</summary>

**What we know (1 mark):** $A = 1$, $B = 1$, $Q = 3$ and $R = 1$. **What we want:** $P = ?$, then $K = ?$

**Step 1: the Riccati equation (3 marks).** With one state, it is an ordinary quadratic.

$$\begin{aligned}
2AP - \frac{P^2B^2}{R} + Q &= 0 &&\text{put the values in} \\
2P - P^2 + 3 &= 0 &&\text{multiply both sides by } -1 \\
P^2 - 2P - 3 &= 0 &&\text{factorise} \\
(P - 3)(P + 1) &= 0
\end{aligned}$$

So $P = 3$ or $P = -1$. The cost can't be negative, so $P = 3$.

**Step 2: the gain (1 mark).**

$$\begin{aligned}
K &= \frac{BP}{R} &&\text{put the values in} \\
K &= \frac{1 \times 3}{1} &&\text{multiply, then divide} \\
K &= 3
\end{aligned}$$

The law is $u = -3x$.

**Step 3: the closed-loop pole (1 mark).** $A - BK = 1 - 3 = -2$. The pole has moved from $+1$ to $-2$, so the loop is stable.

**Step 4: the cost (2 marks).**

$$\begin{aligned}
J &= \tfrac12Px(0)^2 &&\text{put the values in} \\
J &= \tfrac12(3)(2)^2 &&\text{square, then multiply} \\
J &= \mathbf{6}
\end{aligned}$$

![From x = 2, the state grows without control and decays with u = -3x](../../control-theory/images/ssg435-m3-lqr.svg)

**Revise:** [[control-theory/78-lqr-1|LQR 1]].

</details>

### (c) The best plan in two steps
<!-- q: open id="541ff101" marks="8" -->

A plant moves in steps: $x_{k+1} = 2x_k + u_k$, from $x_0 = 4$. Find the inputs $u_0$ and $u_1$ that make $J = \tfrac12x_2^2 + \tfrac12\sum_{k=0}^{1}(x_k^2 + u_k^2)$ as small as possible, and the value of $J$. (8 marks)

<details><summary>Solution</summary>

**What we know:** $A = 2$, $B = 1$, $Q = 1$, $R = 1$, and the price of the final state is $S_2 = 1$. Work **backwards** from the end for the gains, then **forwards** from $x_0$ for the inputs.

The two formulas, for one state:

$$K_k = \frac{ABS_{k+1}}{R + B^2S_{k+1}}, \qquad S_k = Q + \frac{A^2S_{k+1}R}{R + B^2S_{k+1}}$$

**Step 1: backwards, stage 1 (2 marks).**

$$\begin{aligned}
K_1 &= \frac{ABS_2}{R + B^2S_2} &&\text{put the values in} \\
K_1 &= \frac{2 \times 1 \times 1}{1 + 1} &&\text{divide} \\
K_1 &= 1
\end{aligned}$$

$$\begin{aligned}
S_1 &= Q + \frac{A^2S_2R}{R + B^2S_2} &&\text{put the values in} \\
S_1 &= 1 + \frac{4 \times 1 \times 1}{1 + 1} &&\text{divide, then add} \\
S_1 &= 3
\end{aligned}$$

**Step 2: backwards, stage 0 (2 marks).**

$$\begin{aligned}
K_0 &= \frac{ABS_1}{R + B^2S_1} &&\text{put the values in} \\
K_0 &= \frac{2 \times 1 \times 3}{1 + 3} &&\text{divide} \\
K_0 &= 1.5
\end{aligned}$$

$$\begin{aligned}
S_0 &= Q + \frac{A^2S_1R}{R + B^2S_1} &&\text{put the values in} \\
S_0 &= 1 + \frac{4 \times 3 \times 1}{1 + 3} &&\text{divide, then add} \\
S_0 &= 4
\end{aligned}$$

**Step 3: forwards (2 marks).** Use $u_k = -K_kx_k$, then the plant.

| $k$ | $x_k$ | $u_k = -K_kx_k$ | $x_{k+1} = 2x_k + u_k$ |
| --- | --- | --- | --- |
| 0 | 4 | $-1.5 \times 4 = \mathbf{-6}$ | $8 - 6 = 2$ |
| 1 | 2 | $-1 \times 2 = \mathbf{-2}$ | $4 - 2 = 2$ |

**Step 4: the cost (2 marks).**

$$\begin{aligned}
J &= \tfrac12S_0x_0^2 &&\text{put the values in} \\
J &= \tfrac12(4)(4)^2 &&\text{square, then multiply} \\
J &= \mathbf{32}
\end{aligned}$$

Check by adding up the real costs: $\tfrac12(2^2) + \tfrac12(4^2 + 6^2) + \tfrac12(2^2 + 2^2) = 2 + 26 + 4 = 32$.

![The Riccati numbers 1, 3, 4 are worked backwards, then the state runs forwards 4, 2, 2 with inputs -6 and -2](../../control-theory/images/ssg435-m3-stages.svg)

Planning stage by stage, from the last stage back to the first, is also called **multi-stage optimal control**.

**Revise:** [[control-theory/74-optimal-control-5|Optimal Control 5]].

</details>

## About this mock exam

The questions are new. The "answer any three" rule comes from the 2021/22 and 2023/24 papers. Five questions, 20 marks each and 2 hours are our choice, because we don't have those papers in full. Every number is checked in `scripts/diagrams/ssg435_mocks.py`, which also draws the pictures.
