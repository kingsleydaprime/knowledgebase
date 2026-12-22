---
id: 06454a9a-b829-48c3-ba0d-4445d7e04251
kind: checkpoint
minutes: 60
---

# Control Theory Checkpoint 2: Stability Design, PID, Root Locus and Frequency Response

A 1-hour test on [[control-theory/01-what-control-theory-is-1|lesson 01]] to [[control-theory/56-state-space-1|lesson 56]], leaning on the newest stretch: Routh's special cases, steady-state error, sensitivity, PID control, the root locus, frequency response, Nyquist, and the first state-space lesson. Take it when you have finished [[control-theory/56-state-space-1|lesson 56]], before [[control-theory/57-state-space-2|lesson 57]].

**Instructions:** answer **all 20 questions**. The paper is out of 60 marks. Time allowed: **1 hour**; you can pause it. Have paper, a pen and a calculator ready. The short questions are marked for you; for the longer ones, write your answer on paper, then mark yourself against the worked answer after you submit. All the questions use fresh examples, so you apply what you learned rather than remember the lessons' own examples.

## Question 1
<!-- q: exact id="139c7a5a" marks="3" answer="4" tolerance="0.1" -->

A Routh auxiliary equation is $s^2 + 16 = 0$. What is the magnitude of the imaginary part of its roots? (3 marks)

<details><summary>Solution</summary>

$s^2 = -16$ gives $s = \pm 4j$: magnitude $\mathbf{4}$ — imaginary-axis poles, the signature of the auxiliary-equation case (marginally stable, oscillatory).

**Revise:** [[control-theory/25-stability-3|25 — Stability 3: Routh's Special Cases and Stability Design]].

</details>

## Question 2
<!-- q: exact id="9991f48f" marks="3" answer="0" tolerance="0.01" -->

A type 2 loop tracks a ramp input. What is its steady-state error for that ramp input? (3 marks)

<details><summary>Solution</summary>

Two integrators in the loop track a ramp with $\mathbf{0}$ steady-state error (the velocity constant is infinite; only a parabola leaves a residual).

**Revise:** [[control-theory/26-steady-state-error-1|26 — Steady-State Error 1: Test Inputs and Error Constants]].

</details>

## Question 3
<!-- q: exact id="af85378b" marks="3" answer="2" tolerance="0.05" -->

A unity-feedback type 0 loop has position constant $K_p = 9$. An output disturbance of $20$ units acts. What steady-state error does it cause? (3 marks)

<details><summary>Solution</summary>

Disturbance error $= D/(1+K_p) = 20/10 = \mathbf{2}$ units — the loop gain divides the disturbance just as in [[control-theory/01-what-control-theory-is-1|lesson 01]].

**Revise:** [[control-theory/28-steady-state-error-3|28 — Steady-State Error 3: Non-Unity Feedback]].

</details>

## Question 4
<!-- q: exact id="81b9860f" marks="3" answer="0.04" tolerance="0.005" -->

A loop has open-loop gain $L = 24$ at steady state. What is the sensitivity $S = 1/(1+L)$ there? (3 marks)

<details><summary>Solution</summary>

$S = 1/(1+24) = \mathbf{0.04}$: plant changes at this frequency appear in the closed loop scaled to four hundredths.

**Revise:** [[control-theory/30-sensitivity-to-parameter-changes-1|30 — Sensitivity to Parameter Changes 1: How Feedback Shrinks Drift]].

</details>

## Question 5
<!-- q: exact id="11db2df7" marks="3" answer="8.75" tolerance="0.05" -->

A PID controller with $K_p = 4$, $K_i = 0.5$, $K_d = 0.25$ sees error $1.5$, integral of error $4$, and error rate $3$. What is its output? (3 marks)

<details><summary>Solution</summary>

$u = 4(1.5) + 0.5(4) + 0.25(3) = 6 + 2 + 0.75 = \mathbf{8.75}$.

**Revise:** [[control-theory/32-pid-control-1|32 — PID Control 1: Proportional and Integral]].

</details>

## Question 6
<!-- q: exact id="bfd3f822" marks="3" answer="18" tolerance="0.5" -->

Ziegler–Nichols tuning gives an ultimate gain $K_u = 30$. What proportional gain does the recipe prescribe? (3 marks)

<details><summary>Solution</summary>

$K_p = 0.6K_u = 0.6 \times 30 = \mathbf{18}$ (the other two gains follow from the ultimate period the same way).

**Revise:** [[control-theory/34-pid-control-3|34 — PID Control 3: Tuning by Hand, Ziegler–Nichols and Lambda]].

</details>

## Question 7
<!-- q: exact id="dd5583d7" marks="3" answer="-3.5" tolerance="0.05" -->

A root locus has poles at $-1, -3, -5$ and one zero at $-2$. Where is its centroid on the real axis? (3 marks)

<details><summary>Solution</summary>

Centroid $= (\text{poles} - \text{zeros})/(n-m) = ((-1-3-5) - (-2))/2 = -7/2 = \mathbf{-3.5}$.

**Revise:** [[control-theory/36-root-locus-1|36 — Root Locus 1: Sketching the Locus]].

</details>

## Question 8
<!-- q: exact id="7bd40a9e" marks="3" answer="9" tolerance="0.1" -->

For poles at $0, -2, -6$ and a zero at $-4$, find the gain $K$ at the test point $s = -3$. (3 marks)

<details><summary>Solution</summary>

Distances from $s=-3$: to poles $3, 1, 3$; to the zero $1$. So $K = (3 \times 1 \times 3)/1 = \mathbf{9}$.

**Revise:** [[control-theory/38-root-locus-3|38 — Root Locus 3: Test Points, Departure Angles and Positive Feedback]].

</details>

## Question 9
<!-- q: mcq id="bb0c75ea" marks="3" -->

The main purpose of a lag compensator is to:

- [ ] Move the root locus sharply left at crossover
- [x] Improve steady-state accuracy with little phase change at crossover
- [ ] Add phase margin at the gain crossover frequency
- [ ] Cancel an unstable plant pole

<details><summary>Solution</summary>

A lag compensator's zero and pole sit close together near the origin: their phases nearly cancel at crossover, while the low-frequency gain (and so the error constants) rises. Adding phase at crossover is lead's job; cancelling an unstable pole hides it rather than fixing it.

**Revise:** [[control-theory/40-root-locus-design-1|40 — Design by Root Locus 1: Lead and Lag Compensators]].

</details>

## Question 10
<!-- q: exact id="86731317" marks="3" answer="2.83" tolerance="0.05" -->

For $G(s) = 20/(s+5)$, what is $|G(j\omega)|$ at the corner frequency $\omega = 5\ \text{rad/s}$? (3 marks)

<details><summary>Solution</summary>

$|G| = 20/\sqrt{5^2 + 5^2} = 20/(5\sqrt2) \approx \mathbf{2.83}$ — the steady gain $4$ divided by $\sqrt2$, the corner's $-3\ \text{dB}$ point.

**Revise:** [[control-theory/43-frequency-response-1|43 — Frequency Response 1: Bode Plots]].

</details>

## Question 11
<!-- q: exact id="a6576fe7" marks="3" answer="30" tolerance="0.5" -->

At the gain crossover frequency a loop's phase is $-150^\circ$. What is its phase margin, in degrees? (3 marks)

<details><summary>Solution</summary>

PM $= 180^\circ + (-150^\circ) = \mathbf{30^\circ}$.

**Revise:** [[control-theory/45-frequency-response-3|45 — Frequency Response 3: Loop Shaping, Bandwidth and Margins]].

</details>

## Question 12
<!-- q: exact id="6bf8243c" marks="3" answer="2" tolerance="0.1" -->

A Bode magnitude plot falls from the start at $-40\ \text{dB/decade}$. What type is the system? (Give the number.) (3 marks)

<details><summary>Solution</summary>

Each integrator contributes $-20\ \text{dB/decade}$ from the start, so $-40$ at low frequency means $\mathbf{2}$ integrators: a type 2 system.

**Revise:** [[control-theory/47-frequency-response-5|47 — Frequency Response 5: Reading Bode Plots and Design by Gain Adjustment]].

</details>

## Question 13
<!-- q: exact id="c8e1971f" marks="3" answer="2" tolerance="0.1" -->

A loop with no unstable open-loop poles ($P = 0$) has a Nyquist curve encircling $-1$ twice clockwise ($N = 2$). How many unstable closed-loop poles are there? (3 marks)

<details><summary>Solution</summary>

$Z = N + P = 2 + 0 = \mathbf{2}$: unstable. (Clockwise counts positive in $N$; stability with $P=0$ needs $N=0$.)

**Revise:** [[control-theory/49-nyquist-1|49 — Nyquist 1: The Nyquist Criterion]].

</details>

## Question 14
<!-- q: exact id="b738943a" marks="3" answer="-1" tolerance="0.05" -->

For $G(s) = 8/(s+4)$, find the imaginary part of $G(j\omega)$ at $\omega = 4$. (3 marks)

<details><summary>Solution</summary>

$G(4j) = 8/(4+4j) = 1 - j$, so the imaginary part is $\mathbf{-1}$.

**Revise:** [[control-theory/51-nyquist-3|51 — Nyquist 3: Sketching Polar and Nyquist Plots]].

</details>

## Question 15
<!-- q: exact id="f1562813" marks="3" answer="0.85" tolerance="0.01" -->

At a frequency where the (real) sensitivity is $S = 0.15$, what is the complementary sensitivity $T$? (3 marks)

<details><summary>Solution</summary>

$S + T = 1$ at every frequency, so $T = 1 - 0.15 = \mathbf{0.85}$: where disturbances are rejected, sensor noise is passed almost whole.

**Revise:** [[control-theory/52-nyquist-4|52 — Nyquist 4: Uncertainty and Fundamental Limits]].

</details>

## Question 16
<!-- q: exact id="58ac3fcf" marks="3" answer="0.4" tolerance="0.01" -->

At one frequency $|G(j\omega)| = 2.5$. What is $|1/G(j\omega)|$ there? (3 marks)

<details><summary>Solution</summary>

The inverse plot draws the reciprocal: $|1/G| = 1/2.5 = \mathbf{0.4}$ (and the angle flips sign).

**Revise:** [[control-theory/54-inverse-nyquist-plots-1|54 — Inverse Nyquist Plots 1: Reading the Inverse Plot]].

</details>

## Question 17
<!-- q: exact id="52e45570" marks="3" answer="-26" tolerance="0.5" -->

A system has $A = \begin{bmatrix}0 & 1 \\ -6 & -5\end{bmatrix}$, $B = [0, 1]^T$, state $x = [2, 3]$ and input $u = 1$. Find the second component of $\dot{x}$. (3 marks)

<details><summary>Solution</summary>

$\dot{x}_2 = -6x_1 - 5x_2 + u = -6(2) - 5(3) + 1 = -12 - 15 + 1 = \mathbf{-26}$.

**Revise:** [[control-theory/56-state-space-1|56 — State Space 1: States and the State Equation]].

</details>

## Question 18
<!-- q: sketch id="08cd76f7" marks="3" -->

Sketch the root locus for $G(s)H(s) = K(s+2)/(s(s+1)(s+3))$ with $K \ge 0$. Mark the poles, the zero, the centroid and the asymptotes, and shade (or describe) the locus segments on the real axis. (3 marks)

<details><summary>Solution</summary>

![Root locus for K times s plus 2 over s times s plus 1 times s plus 3: poles at 0, minus 1 and minus 3, zero at minus 2, centroid at minus 1, vertical asymptotes and red real-axis segments.](images/ct-test-cp2-locus.svg)

What to check:
- crosses for poles at $0, -1, -3$ and a circle for the zero at $-2$;
- centroid marked at $s = -1$ (poles sum $-4$, zero $-2$, two asymptotes) with vertical dashed asymptotes there;
- red locus on the real axis over $[-3, -2]$ and $[-1, 0]$ only (odd count of poles and zeros to the right), with branches leaving the real axis elsewhere toward the asymptotes.

**Revise:** [[control-theory/36-root-locus-1|36 — Root Locus 1: Sketching the Locus]].

</details>

## Question 19
<!-- q: open id="00a3cd1c" marks="3" -->

A loop has phase margin $30^\circ$ at a gain crossover of $3\ \text{rad/s}$. A sensor change adds $0.2\ \text{s}$ of delay. Using the delay margin $= \text{PM (radians)}/\omega_c$, decide whether the loop survives it. (3 marks)

<details><summary>Solution</summary>

Delay margin $= (30\pi/180)/3 = 0.524/3 \approx \mathbf{0.175\ s}$ (2 marks). The added $0.2\ \text{s}$ exceeds it, so the phase margin is spent and the loop is driven unstable (1 mark for the verdict). Delay is priced by the crossover you chose: at a slower crossover the same delay would cost far less phase.

**Revise:** [[control-theory/45-frequency-response-3|45 — Frequency Response 3: Loop Shaping, Bandwidth and Margins]].

</details>

## Question 20
<!-- q: open id="ec5ff0c7" marks="3" -->

A loop's forward gain at steady state is $15$ and its sensor gain is $H = 0.4$. (a) Find the closed-loop steady gain and the sensitivity. (b) The plant gain rises 20% to $18$. Find the new closed-loop gain and the percentage change, and comment. (3 marks)

<details><summary>Solution</summary>

(a) Closed-loop gain $= 15/(1+6) = 15/7 \approx \mathbf{2.14}$; sensitivity $S = 1/7 \approx \mathbf{0.143}$ (1 mark for each). (b) New gain $= 18/(1+7.2) = 18/8.2 \approx \mathbf{2.20}$, a rise of about $\mathbf{2.4\%}$ from $2.14$ (1 mark) — feedback shrank a 20% plant change to roughly a fortieth, as $S$ promised.

**Revise:** [[control-theory/28-steady-state-error-3|28 — Steady-State Error 3: Non-Unity Feedback]] and [[control-theory/30-sensitivity-to-parameter-changes-1|30 — Sensitivity to Parameter Changes 1: How Feedback Shrinks Drift]].

</details>

## About this checkpoint

Where the questions came from: fresh examples written from [[control-theory/01-what-control-theory-is-1|lesson 01]]–[[control-theory/56-state-space-1|lesson 56]], leaning on the newest stretch with at least one question on every lesson from 17 to 33 (Q1–Q17 map one-to-one onto [[control-theory/25-stability-3|lesson 25]]–[[control-theory/56-state-space-1|lesson 56]]; Q18–Q20 reinforce [[control-theory/28-steady-state-error-3|lesson 28]], [[control-theory/30-sensitivity-to-parameter-changes-1|lesson 30]], [[control-theory/36-root-locus-1|lesson 36]] and [[control-theory/45-frequency-response-3|lesson 45]]). Every number is asserted in `scripts/diagrams/control_testing.py` (`checks_cp`) before use; the root-locus picture comes from the same script run on the sketch question's own data. No real SSG 531, SSG 435 or SSG 522 paper is held in this vault, so this is a standard-format checkpoint written from the lessons, and says so.
