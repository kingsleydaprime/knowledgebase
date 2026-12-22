---
id: e7410d4a-4abf-4df9-a4ae-28db59f070b0
---

# Phase Plane 5: Linearising Around an Equilibrium

**Zoom in close enough on a resting point, and most curved systems look like a straight-line one.**

## Before you start
<!-- bite: 7ea01b82-7634-470d-976a-e6d70c0648b9 -->

Read these first, in this order:

1. [[mathematics/06-calculus/02-calculus-1/07-derivative-rules/01-rules|Derivative Rules]], for differentiating powers, sine and products.
2. [[mathematics/06-calculus/04-calculus-3/01-partial-derivatives|Partial Derivatives]], for changing one input while the other stays still.
3. [[mathematics/04-linear-algebra/01-matrices-and-determinants/01-matrices-and-determinants|Matrices and Determinants]].
4. [[control-theory/86-nonlinear-systems|86 — Nonlinear Systems]], for finding equilibrium points.
5. [[control-theory/89-phase-plane-3|89 — Phase Plane 3: The Equilibria of Linear Systems]], for the six shapes and the eigenvalue formula.

By the end of this lesson you can:

1. find a nonlinear system's equilibria and work out the Jacobian at each one;
2. name each equilibrium as a node, focus or saddle from the eigenvalues;
3. explain why this works for those three, but not for a centre;
4. say what a bistable system and a separatrix are.

## What linearising around an equilibrium means
<!-- bite: b92d9eab-97ff-4955-8bb3-b66c643a93dd -->

[[control-theory/89-phase-plane-3|Lesson 89]] gave us six shapes, but only for linear systems. The pendulum has $\sin x_1$ in it, so it isn't linear, and it has two resting places. Are the six shapes now useless?

No. Take one resting point and zoom in on it, closer and closer. The curves in the rules begin to look like straight lines. So close to that point, we replace the real system with a linear one. That is **linearising**. Then we find its eigenvalues and read the name from [[control-theory/89-phase-plane-3|lesson 89]].

There are two ways to study a nonlinear two-state system:

1. let a computer draw the whole portrait;
2. linearise at each resting point and work out the shape near it, by hand.

This lesson teaches the second. It is also the one you can do in an exam hall.

## Think of it like this
<!-- bite: 3ce460d5-b522-4d16-95d9-c2203bde77dc -->

The Earth is round, but your street looks flat. If you draw a map of your street as if the Earth were flat, the map works fine. Linearising is drawing that small flat map around each resting point.

**Where the picture stops working.** The flat map of a street is always good enough. Around a resting point, there is one case where it isn't: a centre. There, the linear system goes round for ever, right on the edge between going in and going out. The tiny curve you ignored now decides which one really happens, and the flat map can't tell you.

## The definition, and what it means
<!-- bite: 6105bbd4-5c63-4b1a-8e41-2a6d8f9a124b -->

> **Linearisation is the approximation of a nonlinear system $\dot{x} = f(x)$ near an equilibrium $x_0$ by the linear system $\dot{y} = Ay$, where $y = x - x_0$ and $A$ is the Jacobian matrix of $f$ evaluated at $x_0$.**

I know, it looks like something they'd use to fail people. Look at the parts:

1. **Approximation**: This means not exact, but close enough to use.
2. **Equilibrium $x_0$**: This is the resting point we zoom in on.
3. **$y = x - x_0$**: This is how far you are from the resting point. When $y = 0$, you are exactly on it.
4. **Jacobian matrix**: This is a box of four slopes. They say how each rule changes when you move each state a little.
5. **Evaluated at $x_0$**: This means you put the resting point's numbers into the box.

This is also known as **Lyapunov's first method**, or his **indirect method**.

## Terms used in linearising around equilibria
<!-- bite: e8e09182-8acf-4453-a619-d0167d1e4bf8 -->

1. **Partial derivative**, $\frac{\partial f_1}{\partial x_2}$: This is the slope of $f_1$ when only $x_2$ moves and $x_1$ stays still.
2. **Jacobian matrix**: This is the matrix of all the partial derivatives, with the resting point's numbers put in.
3. **Separatrix**: This is a curve that divides the plane. Starts on one side end up in one place, and starts on the other side end up in another.
4. **Bistable**: "Bi" means two. This is a system with two stable resting points. It can remember one thing: which of the two it is in.

## The Jacobian
<!-- bite: 503967ef-4734-44e1-ba1c-f13f2abb6617 -->

For $\dot{x}_1 = f_1(x_1, x_2)$ and $\dot{x}_2 = f_2(x_1, x_2)$, the Jacobian is:

$$A = \begin{bmatrix}\dfrac{\partial f_1}{\partial x_1} & \dfrac{\partial f_1}{\partial x_2} \\[2ex] \dfrac{\partial f_2}{\partial x_1} & \dfrac{\partial f_2}{\partial x_2}\end{bmatrix}_{x_0}$$

The top row is for the first rule, and the bottom row for the second. The left column is for moving $x_1$, and the right column for moving $x_2$. The small $x_0$ means "put the resting point in".

Now the rule that makes it useful:

**If the linear system's origin is a node, a focus or a saddle, then the nonlinear system looks the same close to that resting point.**

Stable stays stable, and unstable stays unstable. A centre is not on that list, and the end of this lesson shows why.

## Seeing the Jacobian as a slope
<!-- bite: 28650c66-4f43-4add-8f9f-81d3b6cd7e42 -->

One of the four numbers for the pendulum is the slope of $-10\sin x_1$, the pull of gravity.

![The curve minus 10 sin x1. At the bottom, x1 = 0, the green line touching it has slope minus 10: pulled back, stable. At the top, x1 = pi, the red line touching it has slope plus 10: pushed away, unstable.](images/sweep-jacobian-slopes.svg)

At the bottom (green), the slope is $-10$: move a little and gravity pulls you back. At the top (red), the slope is $+10$: move a little and gravity pushes you further away.

Close to each dot, the curve and the line almost agree. Linearising uses the line in place of the curve.

## Where the Jacobian comes from
<!-- bite: 23fe0166-1dcb-44da-8885-686adaffe962 -->

Call the resting point $(x_{10}, x_{20})$ and move a little away from it: $x_1 = x_{10} + y_1$ and $x_2 = x_{20} + y_2$. Taylor's idea says: new value = old value + slope × distance, for each state, plus a small leftover.

$$\begin{aligned}
\dot{x}_1 &= f_1(x_1, x_2) &&\text{the first rule} \\
\dot{y}_1 &= f_1(x_1, x_2) &&x_{10} \text{ is fixed, so } \dot{x}_1 = \dot{y}_1 \\
\dot{y}_1 &= f_1(x_{10}, x_{20}) + \frac{\partial f_1}{\partial x_1}y_1 + \frac{\partial f_1}{\partial x_2}y_2 + \text{leftover} &&\text{Taylor's idea} \\
\dot{y}_1 &= 0 + \frac{\partial f_1}{\partial x_1}y_1 + \frac{\partial f_1}{\partial x_2}y_2 + \text{leftover} &&\text{at a resting point } f_1 = 0 \\
\dot{y}_1 &\approx \frac{\partial f_1}{\partial x_1}y_1 + \frac{\partial f_1}{\partial x_2}y_2 &&\text{drop the leftover}
\end{aligned}$$

Why can we drop the leftover? It is made of terms like $y_1^2$ and $y_1y_2$, called **higher-order terms**. If $y_1 = 0.01$, then $y_1^2 = 0.0001$. Close in, they are tiny.

The second rule goes the same way:

$$\dot{y}_2 \approx \frac{\partial f_2}{\partial x_1}y_1 + \frac{\partial f_2}{\partial x_2}y_2$$

Write the two lines as one matrix and you have $\dot{y} = Ay$, with $A$ the Jacobian.

## The pendulum's two equilibria
<!-- bite: a16039e5-bc6f-4dcf-ba14-5e764eb9c52f -->

Take the pendulum with friction: $f_1 = x_2$ and $f_2 = -10\sin x_1 - 0.5x_2$. Find the four slopes, one at a time:

- $\frac{\partial f_1}{\partial x_1} = 0$, because there is no $x_1$ in $f_1$.
- $\frac{\partial f_1}{\partial x_2} = 1$, because $x_2$ has slope 1.
- $\frac{\partial f_2}{\partial x_1} = -10\cos x_1$, because the derivative of $\sin$ is $\cos$.
- $\frac{\partial f_2}{\partial x_2} = -0.5$, because only $-0.5x_2$ has $x_2$ in it.

$$A = \begin{bmatrix}0 & 1 \\ -10\cos x_1 & -0.5\end{bmatrix}$$

It rests at the bottom, $(0, 0)$, and upright, $(\pi, 0)$. Before you go on, guess the name of each one.

## Worked example 1: the pendulum hanging down
<!-- bite: 20e6d894-d662-47fb-b0f4-6e2bea41f8f5 -->

**The formula** ([[control-theory/89-phase-plane-3|lesson 89]]). $\lambda^2 - (a + d)\lambda + (ad - bc) = 0$

**What we know:** at $(0, 0)$, $\cos 0 = 1$, so $A = \begin{bmatrix}0 & 1 \\ -10 & -0.5\end{bmatrix}$. **What we want:** $\lambda = \ ?$

$$\begin{aligned}
a + d &= 0 + (-0.5) &&\text{put } a \text{ and } d \text{ in} \\
a + d &= -0.5 &&\text{add} \\
ad - bc &= (0)(-0.5) - (1)(-10) &&\text{put the four numbers in} \\
ad - bc &= 0 - (1)(-10) &&\text{multiply the first pair} \\
ad - bc &= 0 - (-10) &&\text{multiply the second pair} \\
ad - bc &= 10 &&\text{minus a minus is plus} \\
\lambda^2 + 0.5\lambda + 10 &= 0 &&\text{put both in the formula} \\
\lambda &= \frac{-0.5 \pm \sqrt{0.5^2 - 4(10)}}{2} &&\text{the quadratic formula} \\
\lambda &= \frac{-0.5 \pm \sqrt{0.25 - 4(10)}}{2} &&\text{square} \\
\lambda &= \frac{-0.5 \pm \sqrt{0.25 - 40}}{2} &&\text{multiply} \\
\lambda &= \frac{-0.5 \pm \sqrt{-39.75}}{2} &&\text{subtract} \\
\lambda &= \frac{-0.5 \pm 6.305j}{2} &&\text{square root of a negative gives } j \\
\lambda &= \mathbf{-0.25 \pm 3.15j} &&\text{divide by 2}
\end{aligned}$$

Complex, with a negative real part: a **stable focus**. The pendulum swings and settles.

![The pendulum with friction let go from 0.5 radians. It swings once every 2 seconds, and each swing is smaller than the last.](images/ssg531-pendulum-settles.svg)

Each part has a job. The $-0.25$ makes the swings die away, and the $3.15$ sets how fast it swings.

## Worked example 2: the pendulum upright
<!-- bite: 98e93522-c05f-421f-8771-c46cdb13f1bb -->

**The formula.** $\lambda^2 - (a + d)\lambda + (ad - bc) = 0$

**What we know:** at $(\pi, 0)$, $\cos\pi = -1$, so $-10\cos\pi = +10$ and $A = \begin{bmatrix}0 & 1 \\ 10 & -0.5\end{bmatrix}$. **What we want:** $\lambda = \ ?$

$$\begin{aligned}
a + d &= 0 + (-0.5) &&\text{put } a \text{ and } d \text{ in} \\
a + d &= -0.5 &&\text{add} \\
ad - bc &= (0)(-0.5) - (1)(10) &&\text{put the four numbers in} \\
ad - bc &= 0 - (1)(10) &&\text{multiply the first pair} \\
ad - bc &= 0 - 10 &&\text{multiply the second pair} \\
ad - bc &= -10 &&\text{subtract} \\
\lambda^2 + 0.5\lambda - 10 &= 0 &&\text{put both in the formula} \\
\lambda &= \frac{-0.5 \pm \sqrt{0.5^2 - 4(-10)}}{2} &&\text{the quadratic formula} \\
\lambda &= \frac{-0.5 \pm \sqrt{0.25 - 4(-10)}}{2} &&\text{square} \\
\lambda &= \frac{-0.5 \pm \sqrt{0.25 + 40}}{2} &&\text{multiply} \\
\lambda &= \frac{-0.5 \pm \sqrt{40.25}}{2} &&\text{add} \\
\lambda &= \frac{-0.5 \pm 6.344}{2} &&\text{take the square root} \\
\lambda = \frac{5.844}{2} \ &\text{ or }\ \lambda = \frac{-6.844}{2} &&\text{add, or subtract} \\
\lambda = \mathbf{2.92} \ &\text{ or }\ \lambda = \mathbf{-3.42} &&\text{divide by 2}
\end{aligned}$$

Real, with opposite signs: a **saddle**. It is unstable. One sign changed in the matrix, and the whole behaviour changed.

## Seeing the two equilibria
<!-- bite: b2f49071-f79e-4a40-afe7-cf00d55f89de -->

These paths come from the real pendulum's equations, not the linear ones. Did our two answers get it right?

![The pendulum with friction near its two resting points. At the bottom, on the left, every path spirals in: a stable focus. At the top, on the right, paths come in along the green line, slope minus 3.42, and are thrown out along the red line, slope 2.92: a saddle.](images/sweep-pendulum-two-eq.svg)

Yes. At the bottom, every path spirals in. At the top, paths come close and are thrown away along the red line.

Very near the top, only the paths that come in along the green line end up balanced there. So you *can* swing a pendulum up to stand on its head, but the smallest error makes it fall.

## The tunnel-diode circuit: the model
<!-- bite: 0140814d-df52-409d-947c-83ef125368fd -->

In a **tunnel diode**, as the voltage goes up, the current rises, then *falls*, then rises again.

![The circuit: a 1.2 V supply u, a 1.5 kilo-ohm resistor R and a 5 microhenry inductor L in a line, carrying current x2. They feed a 2 picofarad capacitor C and a tunnel diode side by side, with voltage x1 across both. The diode takes current h(x1).](images/ssg531-tunnel-circuit.svg)

$x_1$ is the capacitor's voltage and $x_2$ is the inductor's current. The capacitor gets the current the diode doesn't take. The inductor gets the voltage left over:

$$\dot{x}_1 = \frac{1}{C}\big[-h(x_1) + x_2\big], \qquad \dot{x}_2 = \frac{1}{L}\big[-x_1 - Rx_2 + u\big]$$

## The tunnel-diode circuit: with the numbers in
<!-- bite: 4da61ba4-cc4d-418e-8980-59efba3edf83 -->

Measure time in nanoseconds (billionths of a second) and current in milliamps. Then $\frac{1}{C} = \frac{1}{2} = 0.5$ and $\frac{1}{L} = \frac{1}{5} = 0.2$, so:

$$\dot{x}_1 = 0.5\big[-h(x_1) + x_2\big], \qquad \dot{x}_2 = 0.2\big[-x_1 - 1.5x_2 + 1.2\big]$$

The diode's curve was measured, and this formula fits it:

$$h(x_1) = 17.76x_1 - 103.79x_1^2 + 229.62x_1^3 - 226.31x_1^4 + 83.72x_1^5$$

At a resting point, both speeds are 0. That gives two conditions:

- $\dot{x}_1 = 0$ means $x_2 = h(x_1)$.
- $\dot{x}_2 = 0$ means $x_2 = \frac{1.2 - x_1}{1.5}$.

A computer finds three points that satisfy both: $Q_1 = (0.063, 0.758)$, $Q_2 = (0.285, 0.610)$ and $Q_3 = (0.884, 0.210)$.

## Seeing the three equilibria
<!-- bite: 73ba1c25-4b27-4e68-b457-b9a1e7339951 -->

Draw the two conditions on one graph. The resting points are where they cross.

![The purple curve is the diode's current h(x1), rising, falling and rising again. The orange line is x2 = (1.2 - x1)/1.5. They cross three times, at Q1 = (0.063, 0.758), Q2 = (0.285, 0.610) and Q3 = (0.884, 0.210).](images/sweep-tunnel-load.svg)

The purple curve rises, falls and rises again, so the straight orange line cuts it three times. With an ordinary resistor in place of the diode, the purple curve would be a straight line too, and two straight lines like these cross only once.

So which of the three will the circuit settle at? The Jacobian will tell us.

## Worked example 3: the tunnel diode at Q1
<!-- bite: 63e45ad7-9afc-4587-9d38-8ff99133846f -->

**The slopes.** $\frac{\partial f_1}{\partial x_1} = -0.5h'(x_1)$, $\frac{\partial f_1}{\partial x_2} = 0.5$, $\frac{\partial f_2}{\partial x_1} = -0.2$, and $\frac{\partial f_2}{\partial x_2} = 0.2 \times (-1.5) = -0.3$. Here $h'$ is the slope of $h$:

$$A = \begin{bmatrix}-0.5h'(x_1) & 0.5 \\ -0.2 & -0.3\end{bmatrix}$$

$$h'(x_1) = 17.76 - 207.58x_1 + 688.86x_1^2 - 905.24x_1^3 + 418.6x_1^4$$

**What we know:** at $Q_1$, $x_1 = 0.0626$ (one more digit, because $h'$ changes fast here). **What we want:** $\lambda = \ ?$

Put $x_1$ in: $h' = 17.76 - 12.99 + 2.70 - 0.22 + 0.01 = 7.26$. A computer that keeps every digit gives $7.245$, so we use that.

$$\begin{aligned}
a &= -0.5(7.245) &&\text{the top-left slope} \\
a &= -3.62 &&\text{multiply} \\
a + d &= -3.62 + (-0.3) &&\text{put } a \text{ and } d \text{ in} \\
a + d &= -3.92 &&\text{add} \\
ad - bc &= (-3.62)(-0.3) - (0.5)(-0.2) &&\text{put the four numbers in} \\
ad - bc &= 1.086 - (0.5)(-0.2) &&\text{multiply the first pair} \\
ad - bc &= 1.086 - (-0.1) &&\text{multiply the second pair} \\
ad - bc &= 1.186 &&\text{minus a minus is plus} \\
\lambda^2 + 3.92\lambda + 1.186 &= 0 &&\text{put both in the formula} \\
\lambda &= \frac{-3.92 \pm \sqrt{3.92^2 - 4(1.186)}}{2} &&\text{the quadratic formula} \\
\lambda &= \frac{-3.92 \pm \sqrt{15.3664 - 4(1.186)}}{2} &&\text{square} \\
\lambda &= \frac{-3.92 \pm \sqrt{15.3664 - 4.744}}{2} &&\text{multiply} \\
\lambda &= \frac{-3.92 \pm \sqrt{10.6224}}{2} &&\text{subtract} \\
\lambda &= \frac{-3.92 \pm 3.26}{2} &&\text{take the square root} \\
\lambda = \frac{-0.66}{2} \ &\text{ or }\ \lambda = \frac{-7.18}{2} &&\text{add, or subtract} \\
\lambda = \mathbf{-0.33} \ &\text{ or }\ \lambda = \mathbf{-3.59} &&\text{divide by 2}
\end{aligned}$$

Both real, both negative: $Q_1$ is a **stable node**.

## The tunnel-diode circuit: classifying
<!-- bite: 8dc3ac4e-e63d-4476-b515-016bba1d18dc -->

Do the same at the other two points. Only the top-left number changes, because it is the only one with $x_1$ in it.

| Equilibrium | Top-left number | Eigenvalues | Name |
| --- | --- | --- | --- |
| $Q_1 = (0.063, 0.758)$ | −3.62 | −3.59, −0.33 | stable node |
| $Q_2 = (0.285, 0.610)$ | 1.82 | 1.77, −0.25 | saddle |
| $Q_3 = (0.884, 0.210)$ | −1.44 | −1.34, −0.40 | stable node |

(If you use the rounded points in the table, your second decimal place may differ a little.)

Watch the sign. Some notes print the top-left number as $0.5h'$. It must be $-0.5h'$, because the rule has $-h(x_1)$ in it.

$Q_2$ is where the diode's curve is *falling*, so $h'$ is negative there. That is what turns it into a saddle.

## The global picture: a bistable circuit
<!-- bite: bafbe312-bb14-43c9-a9bb-639315361a06 -->

Now let the computer draw everything, and check our three names.

![The whole portrait of the tunnel-diode circuit. Blue paths flow to the stable nodes Q1 and Q3. The saddle Q2 sits between them. The orange curve through Q2 is the separatrix: starts on its left end at Q1, and starts on its right end at Q3.](images/ct-pp-tunnel-diode.svg)

The orange curve is the **separatrix**. Start on its left and you end at $Q_1$. Start on its right and you end at $Q_3$.

You will never see the circuit resting at $Q_2$. There is always a little electrical noise, and that pushes it off.

So the circuit has two places to settle: it is **bistable**. A short change in the supply can move it from one to the other, and it stays there. That is one bit of computer memory.

## When linearisation fails: the centre
<!-- bite: aa826944-3644-451a-a466-55680eabe772 -->

The small leftover terms we dropped act like a tiny nudge to the eigenvalues.

- If the real part is $-0.25$, a tiny nudge leaves it negative. Nodes, foci and saddles survive.
- If the real part is exactly **0**, a tiny nudge can make it positive or negative. A centre does not survive.

Look at this system, where $\mu$ (read "mew") is a number we can choose:

$$\dot{x}_1 = -x_2 - \mu x_1(x_1^2 + x_2^2), \qquad \dot{x}_2 = x_1 - \mu x_2(x_1^2 + x_2^2)$$

At the origin, the $\mu$ terms add nothing to the slopes, so $A = \begin{bmatrix}0 & -1 \\ 1 & 0\end{bmatrix}$ for *every* $\mu$. Its equation is $\lambda^2 + 1 = 0$, so $\lambda = \pm j$: a centre.

**When a real part is 0 and none is positive, linearisation tells you nothing about stability.** [[control-theory/105-lyapunov-stability-7|Lesson 105]] meets this rule again.

## When linearisation fails: what really happens
<!-- bite: c1159085-0af7-43ba-a3d5-698bb818d0ca -->

Use the distance $r$ from [[control-theory/89-phase-plane-3|lesson 89]], with $r^2 = x_1^2 + x_2^2$ and $r\dot{r} = x_1\dot{x}_1 + x_2\dot{x}_2$. The rules become $\dot{x}_1 = -x_2 - \mu x_1r^2$ and $\dot{x}_2 = x_1 - \mu x_2r^2$.

$$\begin{aligned}
r\dot{r} &= x_1(-x_2 - \mu x_1r^2) + x_2(x_1 - \mu x_2r^2) &&\text{put the rules in} \\
r\dot{r} &= -x_1x_2 - \mu x_1^2r^2 + x_2(x_1 - \mu x_2r^2) &&\text{open the first bracket} \\
r\dot{r} &= -x_1x_2 - \mu x_1^2r^2 + x_1x_2 - \mu x_2^2r^2 &&\text{open the second bracket} \\
r\dot{r} &= -\mu x_1^2r^2 - \mu x_2^2r^2 &&\text{the } x_1x_2 \text{ terms cancel} \\
r\dot{r} &= -\mu r^2(x_1^2 + x_2^2) &&\text{take out } -\mu r^2 \\
r\dot{r} &= -\mu r^4 &&\text{since } x_1^2 + x_2^2 = r^2 \\
\dot{r} &= -\mu r^3 &&\text{divide by } r
\end{aligned}$$

The angle works out the same way to $\dot\theta = 1$: it always turns steadily.

![Three portraits with the same Jacobian at the origin. With mu = 1 the path spirals in. With mu = 0 it circles for ever. With mu = minus 1 it spirals out.](images/ssg531-centre-tips.svg)

So if $\mu > 0$, $r$ shrinks: **stable**. If $\mu < 0$, $r$ grows: **unstable**. The Jacobian was the same both times, so it could never have told us.

## Check your understanding
<!-- bite: f596b26f-b758-4d0d-b3e8-7be687801e41 -->

Try each one before you open the answer.

1. <!-- q: mcq id="8b0c2f47" -->
   For $\dot{x}_1 = x_2$, $\dot{x}_2 = x_1 - x_1^3$, what type is the equilibrium at $(1, 0)$? (The Jacobian there is $\begin{bmatrix}0 & 1 \\ -2 & 0\end{bmatrix}$.)

   - [ ] Stable node
   - [ ] Saddle
   - [x] A centre for the linearisation, so the linearisation can't decide
   - [ ] Unstable focus

   <details><summary>Answer</summary>

   The formula: $\lambda^2 - (a + d)\lambda + (ad - bc) = 0$, with $a + d = 0$ and $ad - bc = 0 - (1)(-2) = 2$.

   $$\begin{aligned}
   \lambda^2 + 2 &= 0 &&\text{put them in} \\
   \lambda^2 &= -2 &&\text{subtract 2 from both sides} \\
   \lambda &= \pm j\sqrt{2} &&\text{take the square root}
   \end{aligned}$$

   The real part is 0: a centre for the linear system, so linearisation can't decide. (This system keeps its energy, so its real paths do close.)

   </details>

2. <!-- q: mcq id="2e7a9d15" -->
   For $\dot{x}_1 = x_2$, $\dot{x}_2 = x_1 - x_1^3$, what type is the equilibrium at $(0, 0)$?

   - [ ] Stable node
   - [x] Saddle
   - [ ] Centre
   - [ ] Stable focus

   <details><summary>Answer</summary>

   The slope of $x_1 - x_1^3$ is $1 - 3x_1^2$, which is 1 at $x_1 = 0$. So $A = \begin{bmatrix}0 & 1 \\ 1 & 0\end{bmatrix}$, with $a + d = 0$ and $ad - bc = -1$.

   $$\begin{aligned}
   \lambda^2 - 1 &= 0 &&\text{put them in} \\
   \lambda^2 &= 1 &&\text{add 1 to both sides} \\
   \lambda &= \pm 1 &&\text{take the square root}
   \end{aligned}$$

   Real, with opposite signs: a saddle. The real parts aren't 0, so the nonlinear system has a saddle there too.

   </details>

3. <!-- q: exact id="f1c48a03" answer="-0.25" accept="−0.25" -->
   The damped pendulum $\dot{x}_1 = x_2$, $\dot{x}_2 = -10\sin x_1 - 0.5x_2$ is linearised at $(0, 0)$. What is the real part of its eigenvalues?

   <details><summary>Answer</summary>

   The Jacobian is $\begin{bmatrix}0 & 1 \\ -10 & -0.5\end{bmatrix}$, so $\lambda^2 + 0.5\lambda + 10 = 0$. In the quadratic formula, the part outside the square root is $\frac{-0.5}{2} = -0.25$. The part inside is negative, so it only gives the $j$ part. The real part is $-0.25$: a stable focus.

   </details>

4. <!-- q: gap id="0d9e5b26" answers="separatrix;bistable" -->
   The curve that divides a portrait into regions flowing to different equilibria is a ___, and a circuit with two stable operating points is called ___.

   <details><summary>Answer</summary>

   Separatrix; bistable.

   </details>

5. <!-- q: open id="7c3f1a88" -->
   The system $\dot{x}_1 = -x_2 - \mu x_1(x_1^2 + x_2^2)$, $\dot{x}_2 = x_1 - \mu x_2(x_1^2 + x_2^2)$ has the same linearisation for every $\mu$. Why can't linearisation decide its stability, and what decides it?

   <details><summary>Answer</summary>

   Model answer: The linearisation has eigenvalues $\pm j$, whose real part is 0. There, any small extra term can tip the system either way. The cubic terms that linearising dropped are what decide it. In polar form $\dot{r} = -\mu r^3$, so it is stable for $\mu > 0$ and unstable for $\mu < 0$.

   </details>

## Before moving on
<!-- bite: d53bbd18-911b-437b-82fd-93cff5d3ed2c -->

Find the resting points, put each one in the Jacobian, find the eigenvalues, and read the name. If the real part is 0, stop: this method can't answer.

**Done when** you can do all of that for a pendulum without looking, and explain why a centre is the exception.

**Next:** [[control-theory/92-phase-plane-6|92 — Phase Plane 6: Linearising, Worked]], where you practise on three new systems, including one that linearisation can't judge.

## Related
<!-- bite: 229ebaf9-10fa-4c8a-bc95-fadefe9b6e35 -->

- Previous: [[control-theory/90-phase-plane-4|90 — Phase Plane 4: Linear Equilibria, Worked]], where you practised naming the six shapes.
- [[control-theory/10-modelling-8|10 — Modelling 8: Linearisation and System Identification]], where linearising is first used to build a model.
- [[control-theory/105-lyapunov-stability-7|105 — Lyapunov Stability 7: The Lyapunov Equation and the Indirect Method]], where the same idea is stated in full.
- [[control-theory/index|Control theory map]]

## About this lesson
<!-- bite: d213d2e1-ed23-4b2a-b7fb-d05a3e9a73b6 -->

**Level:** Advanced, written for a beginner who has read the lessons listed at the top. **Covers:** naming a nonlinear system's equilibria from its linearisation, and when that fails.

**Where it sits:** lesson 91 of 122, part 5 of 6 on the phase plane. More worked examples are in part 6.

**Source:** F. Abdollahi, *Nonlinear Control*, lecture 2, slides 26 to 34, with the sign of the Jacobian's first entry corrected. Pictures and numbers are checked in `scripts/diagrams/control_theory.py`, `control_sweep.py` and `control_ssg531.py`.
