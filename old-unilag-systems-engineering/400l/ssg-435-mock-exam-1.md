---
id: 4e1f7adf-b5bd-4db3-bc26-788ad88d0faa
kind: exam
minutes: 120
---

# SSG 435 Mock Exam 1: The 2024/2025 Paper

This is the 2024/2025 SSG 435 (Control Systems Analysis) exam, set out as a timed paper. The questions keep the paper's order and its numbers. One block diagram and one plant could not be read on the paper, so those two are ours. Sit it closed book, on paper, with a calculator, in one go.

**Instructions:** answer **all three questions**. Each carries 20 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 40 minutes for each question. Worked answers open after you submit; mark your answers against them honestly.

## Question 1

### (a) What to think about before designing
<!-- q: open id="5835ec4a" marks="5" -->

State the basic things to consider when designing a control system for a linear time-invariant plant. (5 marks)

<details><summary>Solution</summary>

A linear time-invariant plant is one whose equations are linear and whose numbers (its mass, its resistance) don't change with time. Any five of these **(5 marks, 1 each)**:

1. **Stability.** Every closed-loop pole must be in the left half of the $s$-plane, or the output runs away.
2. **Transient response.** This is how the output behaves on its way to the final value: the overshoot, the rise time and the settling time.
3. **Steady-state accuracy.** This is how close the output ends to the command. The system type and the error constants decide it.
4. **Disturbances and noise.** The loop must push back against outside pushes, and must not react to a noisy sensor.
5. **Robustness.** It must still work when the real plant is a little different from the model.
6. **Limits of the actuator.** A motor can only push so hard, so the controller must not ask for more.
7. **Cost and simplicity.** A simple controller is cheaper to build and easier to repair.

**Revise:** [[control-theory/02-what-control-theory-is-2|What Control Theory Is 2]].

</details>

### (b) Reduce the diagram, then find the error
<!-- q: open id="384af213" marks="6" -->

Reduce this block diagram to a single transfer function $C(s)/R(s)$, then find the steady-state error when the input is a unit step. (6 marks)

![A block diagram: R enters a summing point, then block 4, then a second summing point, then 1/(s + 1), then 5/(s + 2), then C. Block 2 feeds the output of 1/(s + 1) back to the second summing point with a minus sign, and C is fed back to the first summing point with a minus sign](../../control-theory/images/ssg435-m1-blocks.svg)

<details><summary>Solution</summary>

![The reduction in three stages: the inner loop becomes 1/(s + 3), the series blocks become 20/((s + 2)(s + 3)), and the outer loop closes to 20/(s squared + 5s + 26)](../../control-theory/images/ssg435-m1-reduced.svg)

**Step 1: close the inner loop (2 marks).** A forward block $G$ with a block $H$ feeding back through a minus sign becomes $\dfrac{G}{1 + GH}$. Here $G = \dfrac{1}{s+1}$ and $H = 2$.

$$\begin{aligned}
G_{in} &= \frac{G}{1 + GH} &&\text{put } G \text{ and } H \text{ in} \\
G_{in} &= \frac{\frac{1}{s+1}}{1 + \frac{2}{s+1}} &&\text{multiply top and bottom by } (s + 1) \\
G_{in} &= \frac{1}{(s + 1) + 2} &&\text{add the numbers} \\
G_{in} &= \frac{1}{s + 3}
\end{aligned}$$

**Step 2: multiply the blocks in series (1 mark).**

$$\begin{aligned}
G(s) &= 4 \times \frac{1}{s+3} \times \frac{5}{s+2} &&\text{multiply} \\
G(s) &= \frac{20}{(s+2)(s+3)}
\end{aligned}$$

**Step 3: close the outer loop (1 mark).** Its feedback block is $1$.

$$\begin{aligned}
\frac{C}{R} &= \frac{G}{1 + G} &&\text{put } G \text{ in, then multiply top and bottom by } (s+2)(s+3) \\
\frac{C}{R} &= \frac{20}{(s+2)(s+3) + 20} &&\text{open the bracket} \\
\frac{C}{R} &= \frac{20}{s^2 + 5s + 6 + 20} &&\text{add} \\
\frac{C}{R} &= \frac{20}{s^2 + 5s + 26}
\end{aligned}$$

**Step 4: the steady-state error (2 marks).** All the coefficients of $s^2 + 5s + 26$ are positive, so this second-order loop is stable and the error settles.

$$\begin{aligned}
K_p &= \lim_{s \to 0} G(s) &&\text{put } s = 0 \\
K_p &= \frac{20}{(2)(3)} &&\text{divide} \\
K_p &= 3.333
\end{aligned}$$

$$\begin{aligned}
e_{ss} &= \frac{1}{1 + K_p} &&\text{put the value in} \\
e_{ss} &= \frac{1}{1 + 3.333} &&\text{add} \\
e_{ss} &= \frac{1}{4.333} &&\text{divide} \\
e_{ss} &= \mathbf{0.231}
\end{aligned}$$

The output stops at $1 - 0.231 = 0.769$. Check: $C/R$ at $s = 0$ is $20/26 = 0.769$.

**Revise:** [[control-theory/14-block-diagrams-2|Block Diagrams 2]] and [[control-theory/26-steady-state-error-1|Steady-State Error 1]].

</details>

### (c) Three root loci
<!-- q: sketch id="4d65224a" marks="9" -->

The characteristic equation of a loop is $s^2(s + a) + K(s + 1) = 0$. Sketch the root locus as $K$ goes from $0$ to $\infty$ for $a = 10$, $a = 9$ and $a = 8$. Find the centroid and any break points of each one. (9 marks)

<details><summary>Solution</summary>

**Step 1: the poles, the zero and the asymptotes (3 marks).** Divide the equation by $s^2(s+a)$ to get $1 + K\dfrac{s+1}{s^2(s+a)} = 0$. The open-loop poles are $0$, $0$ and $-a$. The zero is $-1$. With 3 poles and 1 zero, 2 branches go to infinity, along lines at $\pm 90°$. The lines leave from the centroid $\sigma$:

$$\begin{aligned}
\sigma &= \frac{\text{sum of poles} - \text{sum of zeros}}{\text{poles} - \text{zeros}} &&\text{put the values in} \\
\sigma &= \frac{(0 + 0 - a) - (-1)}{3 - 1} &&\text{remove the brackets} \\
\sigma &= \frac{1 - a}{2}
\end{aligned}$$

So the centroid is $-4.5$ for $a = 10$, $-4$ for $a = 9$ and $-3.5$ for $a = 8$. On the real axis, the locus lies between $-a$ and $-1$.

**Step 2: the equation for the break points (2 marks).** Branches meet or part on the real axis where $\dfrac{dK}{ds} = 0$. Make $K$ the subject of the characteristic equation first.

$$\begin{aligned}
K &= -\frac{s^3 + as^2}{s + 1} &&\text{differentiate with the quotient rule} \\
\frac{dK}{ds} &= -\frac{(3s^2 + 2as)(s+1) - (s^3 + as^2)}{(s+1)^2} &&\text{set it to } 0\text{, so the top must be } 0 \\
0 &= (3s^2 + 2as)(s+1) - (s^3 + as^2) &&\text{open the brackets} \\
0 &= 3s^3 + 3s^2 + 2as^2 + 2as - s^3 - as^2 &&\text{collect like terms} \\
0 &= 2s^3 + (a+3)s^2 + 2as &&\text{take out } s \\
0 &= s\,[\,2s^2 + (a+3)s + 2a\,]
\end{aligned}$$

The root $s = 0$ is the double pole, where the two branches start. The others come from the quadratic, $s = \dfrac{-(a+3) \pm \sqrt{(a+3)^2 - 16a}}{4}$.

**Step 3: the break points for each $a$ (2 marks).** The gain at each one comes from $K = -\dfrac{s^2(s+a)}{s+1}$.

| $a$ | $(a+3)^2 - 16a$ | Break points | Gain $K$ there |
| --- | --- | --- | --- |
| 10 | $169 - 160 = 9$ | $s = \dfrac{-13 \pm 3}{4}$, so $-2.5$ and $-4$ | $31.25$ and $\mathbf{32}$ |
| 9 | $144 - 144 = 0$ | $s = -3$, twice | $\mathbf{27}$ |
| 8 | $121 - 128 = -7$ | none, because a negative number has no real square root | none |

**The sketches (2 marks).**

![Three root loci. For a = 10 the loop from the origin meets the axis at -2.5 and leaves again at -4. For a = 9 all the branches meet at -3. For a = 8 the curved branches never touch the axis again](../../control-theory/images/ssg435-m1-locus-a.svg)

**What to check in your drawing:**

- Each locus has a cross at $-a$, a double cross at $0$ and a ring at $-1$.
- Two branches leave $0$ straight up and straight down.
- $a = 10$: the branches curve round the zero, meet the axis at $-2.5$, part again at $-4$, then go up and down beside the line at $-4.5$.
- $a = 9$: everything meets at the one point $-3$.
- $a = 8$: the curved branches never come back to the axis. One branch runs along the axis from $-8$ to $-1$.

**Revise:** [[control-theory/36-root-locus-1|Root Locus 1]] and [[control-theory/37-root-locus-2|Root Locus 2]].

</details>

## Question 2

### (a) Robust adaptive control
<!-- q: open id="d53de7c2" marks="5" -->

Explain robust adaptive control. (5 marks)

<details><summary>Solution</summary>

**Adaptive control (1 mark).** An adaptive controller changes its own gains while it works, because the plant is unknown or keeps changing. An aeroplane gets lighter as it burns fuel, so the gain that was right at take-off is wrong later.

**Robust control (1 mark).** A robust controller keeps its gains fixed, but they are chosen so that the loop stays stable and acceptable for a whole range of plants.

**Why adaptation needs robustness (1 mark).** A simple adaptive rule moves the gain whenever it sees an error. Noise, a disturbance or a part of the plant the model left out also makes an error, so the rule keeps moving the gain for the wrong reason. The gain can drift until the loop becomes unstable.

**Robust adaptive control (2 marks).** This is adaptive control with protection added, so that it stays stable even with noise, disturbances and modelling errors. Common protections are:

1. **Dead zone:** stop adapting when the error is so small that it may only be noise.
2. **Projection:** keep each gain inside limits that are known to be safe.
3. **Leakage:** keep pulling the gain gently back towards a safe value, so that it can't drift away.
4. **Normalisation:** divide the update by the size of the signals, so that a big signal can't cause a big jump.

**Revise:** [[control-theory/42-robust-design-with-the-root-locus|Robust Design with the Root Locus]] and [[control-theory/115-adaptive-control-mrac-and-self-tuning-regulators|Adaptive Control]].

</details>

### (b) The aircraft autopilot
<!-- q: sketch id="b5cc3523" marks="8" -->

An aircraft autopilot has loop gain $GH = \dfrac{K(s + 1)}{s(s - 1)(s^2 + 4s + 16)}$. Sketch its root locus. Find the range of $K$ for stability, and the frequencies where the locus crosses the $j\omega$ axis. (8 marks)

<details><summary>Solution</summary>

**Step 1: the characteristic equation (1 mark).**

$$\begin{aligned}
1 + GH &= 0 &&\text{multiply through by } s(s-1)(s^2+4s+16) \\
s(s - 1)(s^2 + 4s + 16) + K(s + 1) &= 0 &&\text{open the brackets} \\
s^4 + 3s^3 + 12s^2 - 16s + Ks + K &= 0 &&\text{collect the } s \text{ terms} \\
s^4 + 3s^3 + 12s^2 + (K - 16)s + K &= 0
\end{aligned}$$

**Step 2: the Routh array (2 marks).**

| Row | | | |
| --- | --- | --- | --- |
| $s^4$ | $1$ | $12$ | $K$ |
| $s^3$ | $3$ | $K - 16$ | |
| $s^2$ | $\dfrac{3(12) - (K-16)}{3} = \dfrac{52 - K}{3}$ | $K$ | |
| $s^1$ | $(K - 16) - \dfrac{9K}{52 - K}$ | | |
| $s^0$ | $K$ | | |

**Step 3: the stable range (2 marks).** Every entry in the first column must be positive. The $s^2$ row needs $K < 52$ and the $s^0$ row needs $K > 0$. The $s^1$ row is the strict one:

$$\begin{aligned}
(K - 16) - \frac{9K}{52 - K} &> 0 &&\text{multiply by } (52 - K)\text{, which is positive} \\
(52 - K)(K - 16) - 9K &> 0 &&\text{open the brackets} \\
52K - 832 - K^2 + 16K - 9K &> 0 &&\text{collect like terms} \\
-K^2 + 59K - 832 &> 0 &&\text{multiply by } -1\text{ and turn the sign round} \\
K^2 - 59K + 832 &< 0
\end{aligned}$$

$$\begin{aligned}
K &= \frac{59 \pm \sqrt{59^2 - 4(832)}}{2} &&\text{square and multiply} \\
K &= \frac{59 \pm \sqrt{3481 - 3328}}{2} &&\text{subtract} \\
K &= \frac{59 \pm \sqrt{153}}{2} &&\text{take the square root} \\
K &= \frac{59 \pm 12.37}{2} &&\text{work out each one} \\
K &= \mathbf{23.3} \text{ and } \mathbf{35.7}
\end{aligned}$$

The loop is stable for $23.3 < K < 35.7$. Too little gain can't hold the unstable pole at $+1$, and too much gain sets up a swing.

**Step 4: the crossing frequencies (1 mark).** On the $j\omega$ axis, put $s = j\omega$ and look at the imaginary part, $-3\omega^3 + (K-16)\omega = 0$.

$$\begin{aligned}
3\omega^3 &= (K - 16)\omega &&\text{divide both sides by } 3\omega \\
\omega^2 &= \frac{K - 16}{3} &&\text{take the square root} \\
\omega &= \sqrt{\frac{K - 16}{3}}
\end{aligned}$$

For $K = 23.3$, $\omega = \mathbf{1.56}$ rad/s. For $K = 35.7$, $\omega = \mathbf{2.56}$ rad/s. (Keep the full values of $K$ in your calculator.)

**The sketch (2 marks).** The poles are $0$, $1$ and $-2 \pm j3.46$, and the zero is $-1$. Three branches go to infinity at $\pm 60°$ and $180°$ from the centroid $\dfrac{(0 + 1 - 4) - (-1)}{3} = -0.67$.

![Root locus of the autopilot. The branches from 0 and 1 meet at 0.45, go right then come back across the imaginary axis at 1.56 rad/s, and the branches cross again at 2.56 rad/s](../../control-theory/images/ssg435-m1-autopilot.svg)

**What to check in your drawing:**

- Crosses at $0$, $1$ and $-2 \pm j3.46$, and a ring at $-1$.
- The real axis is on the locus between $0$ and $1$, and everywhere left of $-1$.
- The branches from $0$ and $1$ meet near $0.45$ and leave the axis in the right half-plane.
- They cross into the left half-plane at $\omega = 1.56$ and out again at $\omega = 2.56$.
- The branches from the complex poles leave at about $-54.8°$ and meet the real axis near $-2.26$.

**Revise:** [[control-theory/24-stability-2|Stability 2]] and [[control-theory/38-root-locus-3|Root Locus 3]].

</details>

### (c) MATLAB and two special gains
<!-- q: open id="70acd1b0" marks="7" -->

The characteristic equation of a loop is $s^4 + 12s^3 + 64s^2 + 128s + K = 0$. Give the commands that draw its root locus in MATLAB. Then find the gain that makes the system critically stable and the gain that makes it critically damped. (7 marks)

<details><summary>Solution</summary>

**The commands (2 marks).** Divide the equation by everything without $K$ to get $1 + K\dfrac{1}{s^4 + 12s^3 + 64s^2 + 128s} = 0$. The top is $1$, and the bottom is typed as a list of its coefficients, with a $0$ at the end because it has no constant.

```matlab
num = 1;
den = [1 12 64 128 0];
sys = tf(num, den);
rlocus(sys)
[K, poles] = rlocfind(sys)
```

`rlocus` draws the locus. `rlocfind` lets you click a point on it and gives back the gain there.

**Critically stable (2 marks).** This is the gain where the loop is just about to become unstable: a row of the Routh array becomes zero.

| Row | | | |
| --- | --- | --- | --- |
| $s^4$ | $1$ | $64$ | $K$ |
| $s^3$ | $12$ | $128$ | |
| $s^2$ | $\dfrac{12(64) - 128}{12} = 53.33$ | $K$ | |
| $s^1$ | $128 - \dfrac{12K}{53.33}$ | | |

$$\begin{aligned}
128 - \frac{12K}{53.33} &= 0 &&\text{add } \tfrac{12K}{53.33} \text{ to both sides} \\
128 &= \frac{12K}{53.33} &&\text{multiply both sides by } 53.33 \\
6826.7 &= 12K &&\text{divide both sides by } 12 \\
K &= \mathbf{568.9}
\end{aligned}$$

It then swings at a frequency found from the $s^2$ row, $53.33s^2 + 568.9 = 0$. This gives $\omega^2 = 10.67$, so $\omega = \mathbf{3.27}$ rad/s.

**Critically damped (3 marks).** This is the gain where the two slowest poles are equal, so the output is as fast as it can be without overshooting. On the locus it is the breakaway point.

$$\begin{aligned}
K &= -(s^4 + 12s^3 + 64s^2 + 128s) &&\text{differentiate} \\
\frac{dK}{ds} &= -(4s^3 + 36s^2 + 128s + 128) &&\text{set it to } 0 \text{ and divide by } -4 \\
0 &= s^3 + 9s^2 + 32s + 32
\end{aligned}$$

Try values between the poles $0$ and $-4$. At $s = -1.5$ the right side is $0.875$, and at $s = -1.6$ it is $-0.256$, so the root is between them. Closing in gives $s = \mathbf{-1.577}$. Now put it into $K$:

$$\begin{aligned}
K &= -(s^4 + 12s^3 + 64s^2 + 128s) &&\text{put } s = -1.577 \text{ in} \\
K &= -(6.18 - 47.06 + 159.16 - 201.86) &&\text{add up the bracket} \\
K &= -(-83.6) &&\text{two minuses make a plus} \\
K &= \mathbf{83.6}
\end{aligned}$$

![Root locus with branches from 0 and -4 meeting at -1.577 where K is 83.6, then turning right and crossing the imaginary axis at 3.27 rad/s where K is 568.9](../../control-theory/images/ssg435-m1-fourth.svg)

**Revise:** [[control-theory/25-stability-3|Stability 3]] and [[control-theory/37-root-locus-2|Root Locus 2]], [[control-theory/37-root-locus-2|Root Locus 2]].

</details>

## Question 3

### (a) What P, I and D do to the poles
<!-- q: open id="00f89e53" marks="5" -->

A plant $G(s) = \dfrac{1}{s^2 + as + b}$, with $a$ and $b$ positive, is in a unity feedback loop. Using the closed-loop characteristic equation, show how proportional, integral and derivative action change the transient response and the steady-state error. (5 marks)

<details><summary>Solution</summary>

The characteristic equation is $1 + G_cG = 0$. Compare it with $s^2 + 2\zeta\omega_n s + \omega_n^2 = 0$, where $\omega_n$ sets the speed and $\zeta$ sets how little it swings.

**Proportional, $G_c = K_p$ (1 mark).** The equation is $s^2 + as + (b + K_p) = 0$. So $\omega_n = \sqrt{b + K_p}$ rises and the response gets faster. But $2\zeta\omega_n = a$ hasn't changed, so $\zeta$ falls and the output overshoots more. The step error is $\dfrac{b}{b + K_p}$: smaller, but never zero.

**Adding derivative, $G_c = K_p + K_ds$ (1 mark).** The equation is $s^2 + (a + K_d)s + (b + K_p) = 0$. Only the middle term grows, so $\zeta$ rises and the swinging dies. The error is still $\dfrac{b}{b + K_p}$, because derivative action is zero when nothing is moving.

**Adding integral, $G_c = K_p + K_ds + \dfrac{K_i}{s}$ (2 marks).** The equation is $s^3 + (a + K_d)s^2 + (b + K_p)s + K_i = 0$. The loop now has an integrator, so its type goes up by 1 and the step error becomes **zero**. The price is a third pole, which makes the loop less stable. Routh gives the limit: $(a + K_d)(b + K_p) > K_i$.

**The picture (1 mark for a sketch or table that shows the three effects).** Here $a = 2$, $b = 4$, $K_p = 12$, $K_d = 4$ and $K_i = 20$.

![Step responses. P alone swings and settles at 0.75. P with D stops swinging but still settles at 0.75. With I as well it reaches 1](../../control-theory/images/ssg435-m1-pid.svg)

**Revise:** [[control-theory/32-pid-control-1|PID Control 1]] and [[control-theory/33-pid-control-2|PID Control 2]].

</details>

### (b) Cancelling a pole with a zero
<!-- q: open id="f8d10fa6" marks="4" -->

Explain pole-zero cancellation, and say when it is safe. (4 marks)

<details><summary>Solution</summary>

**What it is (2 marks).** Pole-zero cancellation is putting a zero of the controller exactly on top of a pole of the plant, so that the two factors divide out. For example, $\dfrac{s + 2}{s + 9} \times \dfrac{5}{s(s + 2)} = \dfrac{5}{s(s + 9)}$. The slow pole at $-2$ is gone from the loop, and a faster one at $-9$ has taken its place.

**When it is safe (1 mark).** It is safe when the cancelled pole is well inside the **left** half-plane. The match is never perfect, because the plant's real numbers are only known roughly. A small leftover response remains, but it dies away by itself.

**When it is not safe (1 mark).** Never cancel a pole in the right half-plane or on the $j\omega$ axis. The pole has only been hidden from the transfer function. The part of the plant that grows is still there, so a small disturbance makes it grow inside the plant until something breaks.

**Revise:** [[control-theory/36-root-locus-1|Root Locus 1]] and [[control-theory/41-root-locus-design-2|Root Locus Design 2]].

</details>

### (c) Design a lead compensator
<!-- q: open id="0d61973a" marks="7" -->

The plant $G(s) = \dfrac{0.02}{s(s + 0.1)}$ is in a unity feedback loop. Design a lead compensator so that the overshoot is 16% and the rise time is 10 s. Use $t_r = \dfrac{1.8}{\omega_n}$. (7 marks)

<details><summary>Solution</summary>

**Step 1: the damping ratio from the overshoot (2 marks).** What we know: $M_p = 0.16$. What we want: $\zeta = ?$

$$\begin{aligned}
M_p &= e^{-\pi\zeta/\sqrt{1 - \zeta^2}} &&\text{put the value in and take } \ln \text{ of both sides} \\
-1.833 &= \frac{-\pi\zeta}{\sqrt{1 - \zeta^2}} &&\text{divide both sides by } -\pi \\
0.5833 &= \frac{\zeta}{\sqrt{1 - \zeta^2}} &&\text{square both sides} \\
0.3403 &= \frac{\zeta^2}{1 - \zeta^2} &&\text{multiply both sides by } (1 - \zeta^2) \\
0.3403 - 0.3403\zeta^2 &= \zeta^2 &&\text{add } 0.3403\zeta^2 \text{ to both sides} \\
0.3403 &= 1.3403\zeta^2 &&\text{divide both sides by } 1.3403 \\
0.2539 &= \zeta^2 &&\text{take the square root} \\
\zeta &= \mathbf{0.504}
\end{aligned}$$

**Step 2: the natural frequency from the rise time (1 mark).**

$$\begin{aligned}
t_r &= \frac{1.8}{\omega_n} &&\text{swap } t_r \text{ and } \omega_n \\
\omega_n &= \frac{1.8}{t_r} &&\text{put the value in} \\
\omega_n &= \frac{1.8}{10} &&\text{divide} \\
\omega_n &= \mathbf{0.18} \text{ rad/s}
\end{aligned}$$

**Step 3: put the zero on the slow pole (1 mark).** Take $G_c = K_c\dfrac{s + 0.1}{s + p}$. The zero cancels the plant's pole at $-0.1$, which is safe because that pole is stable. What is left is

$$G_cG = \frac{0.02K_c}{s(s + p)}$$

**Step 4: match the characteristic equation (2 marks).** The loop gives $s^2 + ps + 0.02K_c = 0$. We want $s^2 + 2\zeta\omega_ns + \omega_n^2 = 0$. The terms must be the same, one by one.

$$\begin{aligned}
p &= 2\zeta\omega_n &&\text{put the values in} \\
p &= 2(0.504)(0.18) &&\text{multiply} \\
p &= \mathbf{0.1814}
\end{aligned}$$

$$\begin{aligned}
0.02K_c &= \omega_n^2 &&\text{put the value in and square} \\
0.02K_c &= \mathbf{0.0324} &&\text{divide both sides by } 0.02 \\
K_c &= \mathbf{1.62}
\end{aligned}$$

**The compensator (1 mark):**

$$G_c(s) = 1.62\,\frac{s + 0.1}{s + 0.1814}$$

The zero is nearer the origin than the pole, so it is a lead. Without it, the loop $s^2 + 0.1s + 0.02 = 0$ has $\zeta = 0.354$ and overshoots by 30.5%.

![Left: with the lead, the locus rises straight up through the target -0.0907 + 0.1555j. Right: the overshoot drops from 30.5 percent to 16 percent](../../control-theory/images/ssg435-m1-lead.svg)

The formula $1.8/\omega_n$ is only a rule of thumb. The real rise time here is about 9.2 s, a little better than asked.

**Revise:** [[control-theory/20-time-response-2|Time Response 2]] and [[control-theory/40-root-locus-design-1|Root Locus Design 1]].

</details>

### (d) The lead compensator as a circuit
<!-- q: sketch id="d55440e3" marks="4" -->

Draw an op-amp circuit that realises a lead compensator. Choose its parts for $G_c(s) = 3\,\dfrac{s + 2}{s + 8}$, using 1 μF for both capacitors. (4 marks)

<details><summary>Solution</summary>

**The circuit (2 marks).**

![An op-amp lead compensator: R1 in parallel with C1 at the input, R2 in parallel with C2 as feedback, then a second op-amp with R3 and R4 that turns the sign back](../../control-theory/images/ssg435-m1-opamp-lead.svg)

**What to check in your drawing:**

- $R_1$ and $C_1$ are side by side (in parallel) between the input and the minus terminal of the first op-amp.
- $R_2$ and $C_2$ are side by side from its output back to its minus terminal.
- Both plus terminals go to ground.
- A second op-amp with $R_3$ in and $R_4$ in feedback turns the sign back to positive.

**The parts (2 marks).** The gain of the first op-amp is $-Z_2/Z_1$, and the second multiplies by $-R_4/R_3$. Together:

$$G_c(s) = \frac{R_4}{R_3}\cdot\frac{C_1}{C_2}\cdot\frac{s + \dfrac{1}{R_1C_1}}{s + \dfrac{1}{R_2C_2}}$$

The zero must be $2$ and the pole must be $8$:

$$\begin{aligned}
\frac{1}{R_1C_1} &= 2 &&\text{swap } R_1 \text{ and } 2 \\
R_1 &= \frac{1}{2C_1} &&\text{put } C_1 = 10^{-6} \text{ in} \\
R_1 &= 500{,}000 \ \Omega
\end{aligned}$$

$$\begin{aligned}
\frac{1}{R_2C_2} &= 8 &&\text{swap } R_2 \text{ and } 8 \\
R_2 &= \frac{1}{8C_2} &&\text{put } C_2 = 10^{-6} \text{ in} \\
R_2 &= 125{,}000 \ \Omega
\end{aligned}$$

The capacitors are equal, so $C_1/C_2 = 1$ and the gain of 3 comes from the inverter: $R_4/R_3 = 3$, for example $R_4 = 30$ kΩ and $R_3 = 10$ kΩ.

**Revise:** [[control-theory/05-modelling-3|Modelling 3]] and [[control-theory/40-root-locus-design-1|Root Locus Design 1]], [[control-theory/41-root-locus-design-2|Root Locus Design 2]].

</details>

## About this mock exam

These are the three questions of the 2024/2025 paper, in its order and with its "answer all" rule, taken from the [[control-theory/ssg-435-question-bank|SSG 435 question bank]]. Four things are ours, because we don't have them from the paper: the block diagram in 1(b), the plant in 3(c), the marks, and the 2 hours. The plant $1/(s^2 + as + b)$ in 3(a) and the values asked for in 3(d) are also ours, so that those parts can be marked. The MATLAB commands have not been run. Every number is checked in `scripts/diagrams/ssg435_mocks.py`, which also draws the pictures.
