---
id: 20d54538-ac84-49de-b11f-dab93ffac611
kind: exam
minutes: 120
choose: 4
---

# LAG-SSG 557 Mock Exam 3

This paper covers systems with many inputs and outputs, LQG and MPC, sensitivity and robust stability, the H2 and H-infinity norms, sampling, the Nyquist plot, and intelligent controllers. Sit it closed book, on paper, in one go. You need a calculator and squared paper.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Two taps in the shower
<!-- q: open id="5584a36e" marks="4" -->

A shower has a hot tap and a cold tap. You want one temperature and one flow. Why do two separate controllers, one that sets the temperature with the hot tap and one that sets the flow with the cold tap, fight each other? What is this called, and how does state feedback deal with it? (4 marks)

<details><summary>Solution</summary>

- Each tap changes both things: more hot water makes the shower warmer, and also makes the flow bigger (1 mark).
- So when one controller corrects its own output, it spoils the other's, which then corrects back (1 mark).
- This is called **coupling** (1 mark).
- In state feedback the gain $K$ is a matrix. Each input is worked out from all the states together, so the coupling is already in the sums (1 mark).

**Revise:** [[control-theory/56-state-space-1|State Space 1]].

</details>

### (b) Find the two inputs
<!-- q: open id="d0f1e9fd" marks="7" -->

In steady state, two outputs depend on two inputs as $y_1 = 2u_1 + u_2$ and $y_2 = u_1 + 3u_2$. Find the outputs for $u_1 = 3$ and $u_2 = 1$. Then find the inputs that give $y_1 = 5$ and $y_2 = 5$. (7 marks)

<details><summary>Solution</summary>

**What we know:** $u_1 = 3$, $u_2 = 1$; then $y_1 = 5$, $y_2 = 5$. **What we want:** $y_1 = ?$, $y_2 = ?$; then $u_1 = ?$, $u_2 = ?$

$$\begin{aligned}
y_1 &= 2u_1 + u_2 &&\text{put the values in} \\
y_1 &= 2(3) + 1 &&\text{multiply} \\
y_1 &= 6 + 1 &&\text{add} \\
y_1 &= \mathbf{7}
\end{aligned}$$

$$\begin{aligned}
y_2 &= u_1 + 3u_2 &&\text{put the values in} \\
y_2 &= 3 + 3(1) &&\text{multiply} \\
y_2 &= 3 + 3 &&\text{add} \\
y_2 &= \mathbf{6}
\end{aligned}$$

These earn (2 marks).

For the second part, make $u_1$ the subject of the second equation, then use it in the first:

$$\begin{aligned}
y_2 &= u_1 + 3u_2 &&\text{put 5 in} \\
5 &= u_1 + 3u_2 &&\text{take $3u_2$ from both sides} \\
5 - 3u_2 &= u_1
\end{aligned}$$

$$\begin{aligned}
y_1 &= 2u_1 + u_2 &&\text{put 5 in, and $5 - 3u_2$ for $u_1$} \\
5 &= 2(5 - 3u_2) + u_2 &&\text{open the bracket} \\
5 &= 10 - 6u_2 + u_2 &&\text{collect $u_2$} \\
5 &= 10 - 5u_2 &&\text{add $5u_2$ to both sides} \\
5u_2 + 5 &= 10 &&\text{take 5 from both sides} \\
5u_2 &= 5 &&\text{divide both sides by 5} \\
u_2 &= \mathbf{1}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
u_1 &= 5 - 3u_2 &&\text{put the value in} \\
u_1 &= 5 - 3(1) &&\text{multiply} \\
u_1 &= 5 - 3 &&\text{subtract} \\
u_1 &= \mathbf{2}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[control-theory/56-state-space-1|State Space 1]].

</details>

### (c) The size of a drone's matrices
<!-- q: open id="b6032257" marks="4" -->

A drone has 12 states, 4 motors and 6 sensors. In $\dot{\mathbf{x}} = A\mathbf{x} + B\mathbf{u}$, $\mathbf{y} = C\mathbf{x}$ and $\mathbf{u} = -K\mathbf{x}$, give the number of rows and columns of $A$, $B$, $C$ and $K$. (4 marks)

<details><summary>Solution</summary>

- $A$ is 12 by 12: from states to states (1 mark).
- $B$ is 12 by 4: one column for each motor (1 mark).
- $C$ is 6 by 12: one row for each sensor (1 mark).
- $K$ is 4 by 12: from the states to the motors (1 mark).

**Revise:** [[control-theory/56-state-space-1|State Space 1]].

</details>

## Question 2

### (a) What is inside LQG?
<!-- q: open id="4ff6ddad" marks="4" -->

What do the letters LQG stand for? Name its two parts, and say what each one does. Which result lets an engineer design the two parts separately? (4 marks)

<details><summary>Solution</summary>

- Linear quadratic Gaussian (1 mark).
- A **Kalman filter** estimates the states from noisy measurements (1 mark).
- An **LQR** gain turns those estimates into the input (1 mark).
- The separation principle (1 mark).

**Revise:** [[control-theory/80-lqg-and-mpc-1|LQG and MPC 1]].

</details>

### (b) A slow network
<!-- q: open id="7e04a2b5" marks="5" -->

A loop has a phase margin of 45° at its crossover of 3 rad/s. The delay margin is the phase margin in radians divided by the crossover frequency. Find it. The sensor is then moved to a wireless network that adds 0.1 s. Is the loop still stable? (5 marks)

<details><summary>Solution</summary>

**What we know:** $PM = 45°$, $\omega_c = 3$ rad/s, one radian is 57.3°. **What we want:** $PM$ in radians $= ?$, delay margin $= ?$

$$\begin{aligned}
PM_\text{rad} &= \dfrac{PM}{57.3°} &&\text{put the value in} \\
PM_\text{rad} &= \dfrac{45°}{57.3°} &&\text{divide} \\
PM_\text{rad} &= \mathbf{0.785}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\text{delay margin} &= \dfrac{PM_\text{rad}}{\omega_c} &&\text{put the values in} \\
\text{delay margin} &= \dfrac{0.785}{3} &&\text{divide} \\
\text{delay margin} &= \mathbf{0.26 \text{ s}}
\end{aligned}$$

This earns (3 marks). The new delay of 0.1 s is smaller, so the loop is still stable, with less margin than before (1 mark).

**Revise:** [[control-theory/52-nyquist-4|Nyquist 4]].

</details>

### (c) Chess with a cart
<!-- q: open id="f9a192ab" marks="6" -->

A cart moves as $x[k+1] = x[k] + u[k]$, and each push is limited to $|u| \le 2$. It starts at 7 and must reach 0 as fast as it can. Write the plan that MPC makes at the start, and the places the cart expects to pass. After the first push, a wind has added 0.5. Write the new plan. (6 marks)

<details><summary>Solution</summary>

**What we know:** start 7, limit 2, target 0. **What we want:** the first plan $= ?$, the new plan $= ?$

The first plan pushes as hard as it may, and only the last push is smaller:

| Step | 0 | 1 | 2 | 3 | 4 |
| :-- | --: | --: | --: | --: | --: |
| $x$ | 7 | 5 | 3 | 1 | 0 |
| $u$ | $-2$ | $-2$ | $-2$ | $-1$ | |

The pushes earn (2 marks), and the places earn (1 mark).

$$\begin{aligned}
x[1] &= x[0] + u[0] + \text{wind} &&\text{put the values in} \\
x[1] &= 7 - 2 + 0.5 &&\text{work it from the left} \\
x[1] &= \mathbf{5.5}
\end{aligned}$$

This earns (1 mark). From 5.5 the new plan is $-2$, $-2$, $-1.5$, through 3.5 and 1.5 to 0 (2 marks). The old plan is thrown away, because it began from 5.

**Revise:** [[control-theory/80-lqg-and-mpc-1|LQG and MPC 1]].

</details>

## Question 3

### (a) When feedback makes it worse
<!-- q: open id="9b97f6b0" marks="6" -->

At one frequency a loop has $L = -0.5 + 0.5j$. Find $|S|$ and $|T|$. What does this $|S|$ mean for a disturbance at that frequency? (6 marks)

<details><summary>Solution</summary>

**What we know:** $L = -0.5 + 0.5j$. **What we want:** $|S| = ?$, $|T| = ?$

First, how far is the curve from $-1$?

$$\begin{aligned}
|1 + L| &= |1 - 0.5 + 0.5j| &&\text{subtract} \\
|1 + L| &= |0.5 + 0.5j| &&\text{use Pythagoras} \\
|1 + L| &= \sqrt{0.5^2 + 0.5^2} &&\text{square the first} \\
|1 + L| &= \sqrt{0.25 + 0.5^2} &&\text{square the second} \\
|1 + L| &= \sqrt{0.25 + 0.25} &&\text{add} \\
|1 + L| &= \sqrt{0.5} &&\text{take the square root} \\
|1 + L| &= 0.707
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
|S| &= \dfrac{1}{|1 + L|} &&\text{put the value in} \\
|S| &= \dfrac{1}{0.707} &&\text{divide} \\
|S| &= \mathbf{1.41}
\end{aligned}$$

This earns (2 marks). $|L|$ has the same size, 0.707:

$$\begin{aligned}
|T| &= \dfrac{|L|}{|1 + L|} &&\text{put the values in} \\
|T| &= \dfrac{0.707}{0.707} &&\text{divide} \\
|T| &= \mathbf{1}
\end{aligned}$$

This earns (1 mark). The disturbance comes out 41% **bigger** than it would be without feedback (1 mark).

**Revise:** [[control-theory/30-sensitivity-to-parameter-changes-1|Sensitivity to Parameter Changes 1]].

</details>

### (b) Can we trust the model?
<!-- q: open id="4b9b9c44" marks="5" -->

The model of a robot arm may be wrong by the share $W$, and the loop has $|T|$ as shown:

| $\omega$ (rad/s) | 1 | 10 | 50 |
| :-- | --: | --: | --: |
| $W$ | 0.2 | 0.5 | 4 |
| $\lvert T\rvert$ | 1 | 0.6 | 0.3 |

Test robust stability, $W|T| < 1$, at the three frequencies. If a test fails, say what to do. (5 marks)

<details><summary>Solution</summary>

**What we know:** $W$ and $|T|$ at three frequencies. **What we want:** $W|T| = ?$ at each one

| $\omega$ (rad/s) | 1 | 10 | 50 |
| :-- | --: | --: | --: |
| $W\lvert T\rvert$ | 0.2 | 0.3 | 1.2 |

Each product earns 1, so that is (3 marks).

- At 50 rad/s, 1.2 is over 1, so robust stability is not guaranteed (1 mark).
- Roll the loop gain off faster, so that $|T|$ is under 0.25 at 50 rad/s, or get a better model of the fast movement (1 mark).

**Revise:** [[control-theory/52-nyquist-4|Nyquist 4]].

</details>

### (c) The bulge in the mattress
<!-- q: open id="57214b24" marks="4" -->

What is the waterbed effect? Why does it stop an engineer from making $|S|$ small at every frequency, and where should the bulge go? (4 marks)

<details><summary>Solution</summary>

- Pushing $|S|$ down at some frequencies pushes it up at others (1 mark).
- For a stable plant with at least two more poles than zeros, the area under $\ln|S|$ over all frequencies is zero, so every bit below must be paid for above (1 mark).
- So a small $|S|$ everywhere is impossible (1 mark).
- Put the bulge where there are few disturbances, and spread it out so that no peak is tall (1 mark).

**Revise:** [[control-theory/52-nyquist-4|Nyquist 4]].

</details>

## Question 4

### (a) Two designs, two judges
<!-- q: open id="f363ca7a" marks="8" -->

A plant is $\dot x = -2x + u + w$ with $u = -Kx$, $q = 12$ and $r = 1$. The two norms are $\|G\|_2^2 = \dfrac{q + rK^2}{2(K - a)}$ and $\|G\|_\infty = \dfrac{\sqrt{q + rK^2}}{K - a}$. Find both for $K = 2$ and for $K = 6$. Which design wins by each norm? (8 marks)

<details><summary>Solution</summary>

**What we know:** $a = -2$, $q = 12$, $r = 1$. **What we want:** $\|G\|_2^2 = ?$ and $\|G\|_\infty = ?$, for each $K$

**With $K = 2$**, $K - a$ is 4 and $q + rK^2$ is 16:

$$\begin{aligned}
\|G\|_2^2 &= \dfrac{q + rK^2}{2(K - a)} &&\text{put the values in} \\
\|G\|_2^2 &= \dfrac{16}{2 \times 4} &&\text{multiply below} \\
\|G\|_2^2 &= \dfrac{16}{8} &&\text{divide} \\
\|G\|_2^2 &= \mathbf{2}
\end{aligned}$$

$$\begin{aligned}
\|G\|_\infty &= \dfrac{\sqrt{q + rK^2}}{K - a} &&\text{put the values in} \\
\|G\|_\infty &= \dfrac{\sqrt{16}}{4} &&\text{take the square root} \\
\|G\|_\infty &= \dfrac{4}{4} &&\text{divide} \\
\|G\|_\infty &= \mathbf{1}
\end{aligned}$$

This earns (3 marks).

**With $K = 6$**, $K - a$ is 8 and $q + rK^2$ is 48:

$$\begin{aligned}
\|G\|_2^2 &= \dfrac{q + rK^2}{2(K - a)} &&\text{put the values in} \\
\|G\|_2^2 &= \dfrac{48}{2 \times 8} &&\text{multiply below} \\
\|G\|_2^2 &= \dfrac{48}{16} &&\text{divide} \\
\|G\|_2^2 &= \mathbf{3}
\end{aligned}$$

$$\begin{aligned}
\|G\|_\infty &= \dfrac{\sqrt{q + rK^2}}{K - a} &&\text{put the values in} \\
\|G\|_\infty &= \dfrac{\sqrt{48}}{8} &&\text{take the square root} \\
\|G\|_\infty &= \dfrac{6.93}{8} &&\text{divide} \\
\|G\|_\infty &= \mathbf{0.87}
\end{aligned}$$

This earns (3 marks). $K = 2$ wins by the H2 norm (1 mark), and $K = 6$ wins by the H-infinity norm (1 mark).

**Revise:** [[control-theory/118-h2-and-h-infinity-control|H2 and H-Infinity Control]].

</details>

### (b) Higher or lower
<!-- q: open id="ad108146" marks="3" -->

The smallest peak that a loop can have is 1.3, but the software doesn't know that. Gamma iteration starts between 0 and 4, and tries the middle each time. List the first four values it tries, and the answer to each. Between which two values is the best one after that? (3 marks)

<details><summary>Solution</summary>

- 2 is possible, and 1 is not (1 mark).
- 1.5 is possible, and 1.25 is not (1 mark).
- So the best is between 1.25 and 1.5 (1 mark).

**Revise:** [[control-theory/118-h2-and-h-infinity-control|H2 and H-Infinity Control]].

</details>

### (c) From words to weights
<!-- q: open id="9114090c" marks="4" -->

A specification says: "at low frequencies, let no more than a quarter of a disturbance through. The model may be 40% wrong at high frequencies." Find the weight $W_1$ at low frequencies and $W_2$ at high frequencies. How big may $|T|$ be at the high frequencies, if the loop must stay stable? (4 marks)

<details><summary>Solution</summary>

**What we know:** largest $|S| = 0.25$, model error 40%. **What we want:** $W_1 = ?$, $W_2 = ?$, largest $|T| = ?$

$$\begin{aligned}
W_1 &= \dfrac{1}{|S|_{\max}} &&\text{put the value in} \\
W_1 &= \dfrac{1}{0.25} &&\text{divide} \\
W_1 &= \mathbf{4}
\end{aligned}$$

This earns (1 mark). $W_2$ is the model error itself, **0.4** (1 mark).

$$\begin{aligned}
|T|_{\max} &= \dfrac{1}{W_2} &&\text{put the value in} \\
|T|_{\max} &= \dfrac{1}{0.4} &&\text{divide} \\
|T|_{\max} &= \mathbf{2.5}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[control-theory/118-h2-and-h-infinity-control|H2 and H-Infinity Control]].

</details>

## Question 5

### (a) Where do the poles land?
<!-- q: open id="7340d10a" marks="5" -->

A system is sampled every 0.5 s. Use $z = e^{sT}$ to find where the poles $s = -2$ and $s = 1$ land in the $z$-plane. Which one is stable, and which picture in the $z$-plane tells you? (5 marks)

<details><summary>Solution</summary>

**What we know:** $T = 0.5$ s, $s = -2$ and $s = 1$. **What we want:** $z = ?$ for each

$$\begin{aligned}
z &= e^{sT} &&\text{put the values in} \\
z &= e^{-2 \times 0.5} &&\text{multiply in the power} \\
z &= e^{-1} &&\text{find the value} \\
z &= \mathbf{0.37}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
z &= e^{sT} &&\text{put the values in} \\
z &= e^{1 \times 0.5} &&\text{multiply in the power} \\
z &= e^{0.5} &&\text{find the value} \\
z &= \mathbf{1.65}
\end{aligned}$$

This earns (1 mark). 0.37 is inside the unit circle, so it is stable (1 mark). 1.65 is outside, so it is unstable (1 mark).

**Revise:** [[control-theory/82-digital-control-1|Digital Control 1]].

</details>

### (b) Two gains, two curves
<!-- q: sketch id="4a96218b" marks="7" -->

A loop is $L(s) = \dfrac{K}{s(s + 1)(s + 3)}$. Its phase is $-180°$ at $\omega = \sqrt{3}$ rad/s, and there $|L| = \dfrac{K}{12}$. Sketch the Nyquist plot near $-1$, for positive frequencies, with $K = 6$ and with $K = 24$. Say how many unstable closed-loop poles each one has, and find the biggest $K$ that is allowed. (7 marks)

<details><summary>Solution</summary>

**What we know:** $P = 0$, $|L| = \dfrac{K}{12}$ at the crossing. **What we want:** the crossings $= ?$, $Z = ?$ for each $K$, $K_{\max} = ?$

$$\begin{aligned}
\text{crossing} &= -\dfrac{K}{12} &&\text{put $K = 6$ in} \\
\text{crossing} &= -\dfrac{6}{12} &&\text{divide} \\
\text{crossing} &= \mathbf{-0.5}
\end{aligned}$$

$$\begin{aligned}
\text{crossing} &= -\dfrac{K}{12} &&\text{put $K = 24$ in} \\
\text{crossing} &= -\dfrac{24}{12} &&\text{divide} \\
\text{crossing} &= \mathbf{-2}
\end{aligned}$$

The crossings earn (2 marks).

![Two Nyquist curves that come up from below. With K = 6 the curve crosses the real axis at minus 0.5, to the right of minus 1. With K = 24 it crosses at minus 2, to the left.](../../control-theory/images/ssg557-m3-nyquist.svg)

**What to check in your drawing:**

- Both curves come up from far below and end at the origin (1 mark).
- With $K = 6$, the curve crosses between $-1$ and 0. With $K = 24$, it crosses beyond $-1$ (1 mark).

With $K = 6$, $N = 0$, so $Z = 0$: stable. With $K = 24$, the curve and its mirror go round $-1$ twice, so $Z = 2$ (2 marks). The crossing reaches $-1$ when $K = \mathbf{12}$, so $K$ must stay under 12 (1 mark).

**Revise:** [[control-theory/49-nyquist-1|Nyquist 1]].

</details>

### (c) Why that point?
<!-- q: open id="93f6c8d4" marks="3" -->

Why is $-1$ the special point of a Nyquist plot? What does the loop do when its curve passes exactly through it? (3 marks)

<details><summary>Solution</summary>

- The closed-loop poles solve $1 + L = 0$, which is $L = -1$ (1 mark).
- There, a signal goes round the loop and comes back with the same size, exactly upside down, and the minus sign turns it up again, so it feeds itself (1 mark).
- The loop swings for ever with a steady size, on the edge of being unstable (1 mark).

**Revise:** [[control-theory/49-nyquist-1|Nyquist 1]].

</details>

## Question 6

### (a) The balance point
<!-- q: open id="b93e269d" marks="7" -->

A fuzzy controller for a heater has two output sets, and we read them at five settings:

| Setting $u$ (%) | 0 | 25 | 50 | 75 | 100 |
| :-- | --: | --: | --: | --: | --: |
| Low | 1 | 0.5 | 0 | 0 | 0 |
| Medium | 0 | 0.5 | 1 | 0.5 | 0 |

The rule for Low fires at 0.3, and the rule for Medium fires at 0.7. Cut the sets, join them, and find the centroid. (7 marks)

<details><summary>Solution</summary>

**What we know:** cuts at 0.3 and 0.7. **What we want:** the joined $\mu = ?$, $u = ?$

| Setting $u$ (%) | 0 | 25 | 50 | 75 | 100 | Sum |
| :-- | --: | --: | --: | --: | --: | --: |
| Low, cut at 0.3 | 0.3 | 0.3 | 0 | 0 | 0 | |
| Medium, cut at 0.7 | 0 | 0.5 | 0.7 | 0.5 | 0 | |
| Bigger, $\mu$ | 0.3 | 0.5 | 0.7 | 0.5 | 0 | 2 |
| $\mu \times u$ | 0 | 12.5 | 35 | 37.5 | 0 | 85 |

The two cut rows earn (2 marks), the joined row earns (1 mark), and the last row earns (2 marks).

$$\begin{aligned}
u &= \dfrac{\sum \mu_i\,u_i}{\sum \mu_i} &&\text{put the sums in} \\
u &= \dfrac{85}{2} &&\text{divide} \\
u &= \mathbf{42.5\%}
\end{aligned}$$

This earns (2 marks).

![The low set cut at 0.3 and the medium set cut at 0.7, joined into one shape, with the balance point at 42.5 percent.](../../control-theory/images/ssg557-m3-centroid.svg)

**Revise:** [[control-theory/119-intelligent-controllers|Intelligent Controllers]].

</details>

### (b) Breeding gains
<!-- q: open id="c5436a31" marks="4" -->

A genetic algorithm tunes $(K_p, K_i)$. The parents are $(8, 2)$ and $(5, 6)$. Give one child made by crossing over. Then say what mutation does, and why a genetic algorithm needs it. What does the algorithm need from you, in place of an equation? (4 marks)

<details><summary>Solution</summary>

- One child is $(8, 6)$. $(5, 2)$ is also right (1 mark).
- Mutation changes a gain a little, at random (1 mark).
- Without it, the children can only mix the numbers that the first parents had, and nothing new appears (1 mark).
- It needs a way to test each candidate and give it a cost, such as a simulation (1 mark).

**Revise:** [[control-theory/119-intelligent-controllers|Intelligent Controllers]].

</details>

### (c) Before you switch it on
<!-- q: open id="3b233987" marks="4" -->

A neural controller will run the pumps of a water station. Give four things that an engineer can do to keep it safe. (4 marks)

<details><summary>Solution</summary>

Any four of these, 1 mark each (4 marks):

- Limit its output, so that no answer can burst a pipe.
- Keep a simple controller, such as a PID, ready to take over.
- Test it with inputs outside its training examples.
- Let the PID hold the plant, and let the network only change its gains slowly.
- Run it beside the old controller for some weeks, and compare, before it touches the pumps.

**Revise:** [[control-theory/119-intelligent-controllers|Intelligent Controllers]].

</details>

## About this mock exam

We hold no past paper for LAG-SSG 557, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three LAG-SSG 557 mocks together touch every topic on the course page. The plants and their numbers are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ccmas557_mocks.py`.
