---
id: 563e3b78-3677-43a4-ba23-d4c9c3215f7e
---

# Ordinary Differential Equations 1: Euler, Runge–Kutta and Adaptive Steps

**Solving an ordinary differential equation numerically means starting from a known state and repeatedly taking small steps forward in time, each step using the equation's rule for how fast the state is changing.**

## Before you start
<!-- bite: 49d4eab7-ff42-4a5a-82e9-c8efdf2ababa -->

You should know what a derivative is and be able to check that $y = e^{-2t}$ solves $y' = -2y$ ([[mathematics/06-calculus/05-ode/01-what-differential-equations-are|What Differential Equations Are]]). [[mathematics/07-applied-and-computational/01-numerical-methods/11-numerical-integration/02-quadrature-rules-1|Quadrature Rules 1]] gave you Simpson's rule, which reappears inside RK4. A calculator helps.

After this part you will be able to:

1. write a higher-order ODE as a first-order system;
2. take Euler steps by hand and say why its error is first order;
3. take one RK4 step by hand;
4. explain why RK4 is the default for ordinary problems;
5. use the step-size rule that adaptive solvers follow.

## What solving an ODE numerically is
<!-- bite: e0dfca8a-f428-4cbc-98b6-ab853327df5d -->

How does a game know where a thrown ball will be one frame later, or SPICE know the voltage in a circuit a microsecond from now?

Both know the state now and a rule for how fast it changes, and they step forward. That is an initial value problem:

$$\frac{d\mathbf{y}}{dt} = \mathbf{f}(t, \mathbf{y}), \qquad \mathbf{y}(t_0) = \mathbf{y}_0.$$

In words: given the state $\mathbf y_0$ at time $t_0$, and the rule $\mathbf f$ that gives the rate of change, find the state later. This is what simulation is:

| Where | The equation |
|---|---|
| [[control-theory/55-state-space-1\|Control systems]] | $\dot{\mathbf x} = A\mathbf x + B\mathbf u$ |
| [[robotics/09-dynamics\|Robot dynamics]] | $M\ddot{\mathbf q} + C\dot{\mathbf q} + \mathbf g = \boldsymbol\tau$ |
| Circuit simulation | SPICE is an ODE solver |
| Epidemics, populations, chemical reactions | rates of change of each group or species |
| Orbits and molecular dynamics | Newton's second law for every body |

## Think of it like this
<!-- bite: 015b624a-b8df-4826-af3b-ced3ce0e4022 -->

You are driving at night in a car with no map, only a speedometer and a compass. Every minute you note your speed and direction, assume they stay the same for the next minute, and mark on paper where that puts you. That is Euler's method: read the rate now, follow it for one step.

If the road curves, your marks drift off it, because the direction changed during the minute and you assumed it didn't. Checking the compass halfway through each minute, and again at the end, and averaging, keeps you much closer to the road. That is Runge–Kutta.

Where the picture stops working: on a real road you can look out of the window to correct yourself. A solver never sees the true path; it only has its own previous marks, so errors carry forward from step to step.

## Terms used in this part
<!-- bite: 237709ce-e183-4a23-90f0-198d2e840e49 -->

1. **Initial value problem**: An initial value problem gives an ODE together with the state at the starting time.
2. **State**: The state is the list of numbers that fixes the system at one moment, such as a position and a velocity.
3. **Step size**: The step size $h$ is the length of time between one computed state and the next.
4. **Explicit method**: An explicit method computes the next state from known values only.
5. **Implicit method**: An implicit method has the unknown next state on both sides, so each step needs an equation solved.
6. **Local error**: The local error is the error one step adds, assuming the step started on the true solution.
7. **Global error**: The global error is the total error at the end, after many steps; for a method of order $p$ it is $O(h^p)$.
8. **Embedded pair**: An embedded pair is two methods of different order that share their slope evaluations, so the difference between them estimates the error almost for free.

## Higher-order ODEs as first-order systems
<!-- bite: c77f7913-0cbf-4a62-80d1-0d7e7de7fc17 -->

Every solver expects first-order equations. A second-order equation becomes two first-order ones by naming the derivative as a new variable:

$$\ddot x + c\dot x + kx = 0 \quad\Longrightarrow\quad \begin{cases}\dot y_1 = y_2\\ \dot y_2 = -cy_2 - ky_1\end{cases} \qquad y_1 = x,\ y_2 = \dot x.$$

In words: the position's rate of change is the velocity, and the velocity's rate of change comes from the original equation. This is exactly the [[control-theory/55-state-space-1|state-space form]] of control theory.

## Worked example 1: a second-order ODE as a system
<!-- bite: 68d3b7d1-a874-4eb2-92ff-ba02e41ec277 -->

Write $\ddot x + 3\dot x + 2x = 0$, with $x(0) = 1$ and $\dot x(0) = 0$, as a first-order system, and find the rate of change of the state at $t = 0$.

What we know: $c = 3$, $k = 2$, $x(0) = 1$, $\dot x(0) = 0$. What we want: the system, $\mathbf y(0) = ?$ and $\mathbf f(\mathbf y(0)) = ?$

$$\begin{aligned}
y_1 &= x, \quad y_2 = \dot x \\
\dot y_1 &= y_2 \\
\ddot x &= -3\dot x - 2x &&\text{rearrange the ODE} \\
\dot y_2 &= -3y_2 - 2y_1 \\
\mathbf y(0) &= (y_1, y_2) = (1, 0) \\
\mathbf f(\mathbf y(0)) &= (y_2,\ -3y_2 - 2y_1) = (0,\ -3 \times 0 - 2 \times 1) = (0, -2)
\end{aligned}$$

At $t = 0$ the position is not yet changing ($\dot y_1 = 0$), and the velocity is starting to fall at $2$ per second: the spring is pulling the mass back.

## Seeing a second-order ODE as a state
<!-- bite: 9ebe89f6-c705-48cf-97dc-3dad07b7ec94 -->

![x″ + 0.5x′ + 4x = 0 from x = 1 at rest as y₁ = x and y₂ = x′. Left: both against time, a decaying wobble. Right: the point (y₁, y₂) spirals in to (0, 0)](../../images/sweep-ode-system.svg)

$\ddot x + 0.5\dot x + 4x = 0$ from $x = 1$ at rest, rewritten with $y_1 = x$ and $y_2 = \dot x$: $\dot y_1 = y_2$, $\dot y_2 = -0.5y_2 - 4y_1$. On the left, both are plotted against time. On the right, the same solution is one point $(y_1, y_2)$ spiralling in to rest. That point is the state every solver steps forward.

## Euler's method
<!-- bite: 19bb60d5-6cc0-40e9-b8fe-757551929c33 -->

The simplest method that works, and the baseline every other one is measured against:

$$y_{n+1} = y_n + h\,f(t_n, y_n).$$

In words: take the slope where you are, and follow it for one step.

Each step adds an error of $O(h^2)$, and over a fixed time there are $1/h$ steps, so the **global error is $O(h)$: first order.** Halving the step only halves the error. Don't use it for real work, but understand it: every method here is a smarter version of "estimate the slope, take a step".

**Backward (implicit) Euler** uses the slope at the end of the step instead:

$$y_{n+1} = y_n + h\,f(t_{n+1}, y_{n+1}).$$

$y_{n+1}$ appears on both sides, so each step needs an equation solved, usually by [[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-1|Newton's method]]. That is more work per step, but it never blows up on a decaying problem, which [[mathematics/07-applied-and-computational/01-numerical-methods/12-ordinary-differential-equations-2|part 2]] shows matters enormously.

## Worked example 2: three Euler steps
<!-- bite: 6c3b301d-6500-466a-9b0c-69f881f282a9 -->

Solve $y' = -2y$, $y(0) = 1$, to $t = 0.3$ with Euler and $h = 0.1$. The exact solution is $y = e^{-2t}$.

What we know: $f(t, y) = -2y$, $y_0 = 1$, $h = 0.1$. What we want: $y_3 = ?$ and its error.

$$\begin{aligned}
y_{n+1} &= y_n + h(-2y_n) = y_n(1 - 2h) = 0.8\,y_n \\
y_1 &= 0.8 \times 1 = 0.8 \\
y_2 &= 0.8 \times 0.8 = 0.64 \\
y_3 &= 0.8 \times 0.64 = 0.512 \\
y(0.3) &= e^{-0.6} = 0.548812 \\
\text{error} &= 0.512 - 0.548812 = -0.036812
\end{aligned}$$

Euler comes out low, because the slope it uses at the start of each step is steeper than the average slope over the step: the curve flattens as it falls.

## Worked example 3: halving Euler's step
<!-- bite: 32e94675-0195-4a5b-8da8-c65121fdb85d -->

Repeat worked example 2 with $h = 0.05$, so six steps.

What we know: $y_{n+1} = y_n(1 - 2h)$, $h = 0.05$. What we want: $y_6 = ?$ and the error ratio.

$$\begin{aligned}
1 - 2h &= 1 - 0.1 = 0.9 \\
y_6 &= 0.9^6 = 0.531441 \\
\text{error} &= 0.531441 - 0.548812 = -0.017371 \\
\frac{\text{error at } h = 0.1}{\text{error at } h = 0.05} &= \frac{0.036812}{0.017371} = 2.12
\end{aligned}$$

Halving the step about halves the error: first order. To gain one more correct digit, Euler needs ten times as many steps.

![Euler on y′ = −2y from 1: with h = 0.1 it goes 1, 0.8, 0.64, 0.512, under the true 0.5488 at t = 0.3 by 0.037; with h = 0.05 it ends at 0.5314, under by 0.017](../../images/sweep-ode-euler-decay.svg)

## Seeing Euler's two directions
<!-- bite: 7183bc05-952c-4ca9-979d-186ffe04a748 -->

![y′ = y, y(0) = 1, h = 0.25: forward Euler 1, 1.25, 1.5625, 1.953, 2.441 runs under eᵗ; backward Euler 1.333, 1.778, 2.370, 3.160 runs over; at t = 1 the true value is 2.718. Forward error 0.277 at h = 0.25, 0.152 at h = 0.125](../../images/sweep-ode-euler.svg)

$y' = y$ from $y = 1$ with $h = 0.25$. Forward Euler multiplies by $1 + h = 1.25$ each step and ends at $2.441$, under $e = 2.718$. Backward Euler solves $y_{n+1} = y_n + h\,y_{n+1}$, so it divides by $1 - h$, and ends at $3.160$, over. Halving $h$ takes forward Euler's error from $0.277$ to $0.152$, about half: first order.

## Runge–Kutta
<!-- bite: cdc8481a-d239-49b0-a6c0-7cfc9d3fb196 -->

Runge–Kutta methods sample the slope at several points inside the step and combine them. **RK4** is the classic, and the default for ordinary (non-stiff) problems:

$$\begin{aligned}
k_1 &= f(t_n,\ y_n) \\
k_2 &= f(t_n + \tfrac h2,\ y_n + \tfrac h2 k_1) \\
k_3 &= f(t_n + \tfrac h2,\ y_n + \tfrac h2 k_2) \\
k_4 &= f(t_n + h,\ y_n + h k_3) \\
y_{n+1} &= y_n + \tfrac{h}{6}(k_1 + 2k_2 + 2k_3 + k_4)
\end{aligned}$$

In words: the slope at the start, two estimates of the slope at the middle, and one at the end, averaged with weights $1, 2, 2, 1$.

**It is fourth order: global error $O(h^4)$.** Halving the step costs twice the work and cuts the error 16 times. Four slope evaluations for four orders is the sweet spot; above order 4 a method needs more evaluations than orders.

The weights $\tfrac16(1, 2, 2, 1)$ are [[mathematics/07-applied-and-computational/01-numerical-methods/11-numerical-integration/02-quadrature-rules-1|Simpson's rule]], with the middle value counted twice. When $f$ depends only on $t$, RK4 is exactly Simpson's rule applied to $\int f\,dt$.

## Worked example 4: one RK4 step
<!-- bite: 81075d22-81db-414d-869d-87e57c08bb24 -->

Take one RK4 step on $y' = -2y$, $y(0) = 1$, with $h = 0.1$, and compare with $e^{-0.2}$.

What we know: $f(t, y) = -2y$, $y_0 = 1$, $h = 0.1$, so $\frac h2 = 0.05$. What we want: $y_1 = ?$

$$\begin{aligned}
k_1 &= -2 \times 1 = -2 \\
k_2 &= -2\left(1 + 0.05 \times (-2)\right) = -2 \times 0.9 = -1.8 \\
k_3 &= -2\left(1 + 0.05 \times (-1.8)\right) = -2 \times 0.91 = -1.82 \\
k_4 &= -2\left(1 + 0.1 \times (-1.82)\right) = -2 \times 0.818 = -1.636 \\
k_1 + 2k_2 + 2k_3 + k_4 &= -2 - 3.6 - 3.64 - 1.636 = -10.876 \\
y_1 &= 1 + \frac{0.1}{6} \times (-10.876) = 1 - 0.181267 = 0.818733 \\
e^{-0.2} &= 0.818731
\end{aligned}$$

One RK4 step is off by about $0.000003$. One Euler step with the same $h$ gives $0.8$, off by $0.019$: four slope evaluations bought about seven thousand times less error.

## Seeing RK4's four slopes
<!-- bite: 57c37f66-f57e-4e9e-ac88-9e55bd057311 -->

![One RK4 step on y′ = y from 1 with h = 0.5: slopes k₁ = 1 at the start, k₂ = 1.25 and k₃ = 1.3125 at the middle, k₄ = 1.65625 at the end; the weighted average lands at 1.6484 against the true 1.6487. Over [0, 1] at h = 0.1, Euler is off by 0.12 and RK4 by 2.1 × 10⁻⁶](../../images/sweep-ode-rk4.svg)

One step of $y' = y$ from $1$ with $h = 0.5$: $k_1 = 1$, $k_2 = 1 + 0.25 \cdot 1 = 1.25$, $k_3 = 1 + 0.25 \cdot 1.25 = 1.3125$, $k_4 = 1 + 0.5 \cdot 1.3125 = 1.65625$. Then $y_1 = 1 + \tfrac{0.5}{6}(1 + 2.5 + 2.625 + 1.65625) = 1.6484$, against $e^{0.5} = 1.6487$. Over $[0, 1]$ at $h = 0.1$: Euler is off by $0.12$, RK4 by $2.1 \times 10^{-6}$.

## Adaptive step size
<!-- bite: 118023d8-2b21-4f97-a4a6-50bcbe3f04ae -->

Production solvers do not use a fixed $h$. They compute each step two ways, at orders $p$ and $p + 1$, compare, and resize:

$$\text{err} = \left|y_{n+1}^{(p)} - y_{n+1}^{(p+1)}\right|, \qquad h_{\text{new}} = h\left(\frac{\text{tol}}{\text{err}}\right)^{1/(p+1)}.$$

In words: if the error is bigger than the tolerance, the step is rejected and retried smaller; if it is smaller, the next step can be bigger. The power $1/(p + 1)$ comes from the local error growing like $h^{p+1}$. Real solvers also multiply by a safety factor of about $0.9$ and limit how fast $h$ can grow.

**Embedded pairs** get the second estimate almost free by reusing the same $k_i$ with different weights: **RKF45** (Fehlberg) is the classic, and **Dormand–Prince** is `ode45` in MATLAB and `RK45` in SciPy, the default almost everywhere.

> **Adaptive stepping is a correctness feature, not an optimisation.** A fixed step small enough for the fastest moment wastes huge effort in the smooth parts; a step sized for the smooth parts misses the fast moment entirely.

**Always set both `rtol` and `atol`.** The relative tolerance handles large values and the absolute one handles components passing through zero, where a purely relative tolerance means nothing.

## Worked example 5: resizing the step
<!-- bite: 032f13cd-580e-4d86-8777-6b284d18b2fa -->

A first/second-order pair ($p = 1$) takes a step with $h = 0.1$ and tolerance $0.001$. Find the new step when the error estimate is $0.004$, and when it is $0.00025$.

What we know: $h = 0.1$, tol $= 0.001$, $p = 1$. What we want: $h_{\text{new}} = ?$ for each error.

$$\begin{aligned}
h_{\text{new}} &= h\left(\frac{\text{tol}}{\text{err}}\right)^{1/(p+1)} = 0.1\left(\frac{0.001}{\text{err}}\right)^{1/2} \\
\text{err} = 0.004:\quad h_{\text{new}} &= 0.1 \times (0.25)^{1/2} = 0.1 \times 0.5 = 0.05 \\
\text{err} = 0.00025:\quad h_{\text{new}} &= 0.1 \times (4)^{1/2} = 0.1 \times 2 = 0.2
\end{aligned}$$

The first error is too big, so the step is rejected and redone with $h = 0.05$. The second has accuracy to spare, so it is accepted and the next step grows to $0.2$.

![The step-size rule with h = 0.1 and tol = 0.001: an error of 0.004 gives a new step of 0.05 (rejected), an error equal to tol keeps 0.1, an error of 0.00025 lets the step grow to 0.2](../../images/sweep-ode-step-control.svg)

## Seeing the steps adapt
<!-- bite: 6fb15d8f-9f9c-4825-986a-9a6e2ebb238e -->

![y′ = 50e^(−200(t − 1)²): the solution is flat, rises sharply near t = 1, then is flat again. The solver took 444 steps, 429 of them between 0.8 and 1.2; the step size drops from 0.4 to about 0.0005 at the pulse and grows back](../../images/sweep-ode-adaptive.svg)

$y' = 50e^{-200(t-1)^2}$ is flat except for a sharp pulse at $t = 1$. An embedded first/second-order pair resizes $h$ with the formula above to keep each step's error under $10^{-4}$. It takes 444 steps, and 429 of them fall between $t = 0.8$ and $1.2$. $h$ shrinks from $0.4$ to $0.0005$ and grows back. A fixed $h$ of $0.0005$ would need 3,870 steps.

## Common pitfalls when stepping an ODE
<!-- bite: d7932794-6e52-43fb-a4ec-77dfa23209d5 -->

1. **Feeding a second-order equation to a solver directly.** Rewrite it as a first-order system first.
2. **Using Euler for real work.** It is first order; RK4 or an adaptive pair gets far more accuracy for the same effort.
3. **Using a fixed step for a problem with fast and slow parts.** Let an adaptive solver choose $h$.
4. **Setting only a relative tolerance.** A state variable passing through zero then has no meaningful tolerance; set `atol` too.
5. **Getting RK4's $k_2$ wrong.** It uses $y_n + \frac h2 k_1$, half a step along the first slope, not a full step.

## Check your understanding
<!-- bite: 35723b41-cf93-4ccc-9c9a-a64660629196 -->

Try each one before you open the answer.

1. <!-- q: mcq id="3bb78ada" -->
   Euler's method gives an error of $0.04$ at $t = 1$ with $h = 0.1$. About what error do you expect with $h = 0.05$?

   - [ ] 0.01
   - [x] 0.02
   - [ ] 0.0025
   - [ ] 0.04

   <details><summary>Answer</summary>

   About $0.02$. Euler is first order, so halving $h$ about halves the global error.

   </details>

2. <!-- q: mcq id="35c7bcad" -->
   RK4 gives an error of $0.0016$ with $h = 0.2$. About what error do you expect with $h = 0.1$?

   - [ ] 0.0008
   - [ ] 0.0004
   - [x] 0.0001
   - [ ] 0.00001

   <details><summary>Answer</summary>

   About $0.0001$. RK4 is fourth order, so halving $h$ divides the error by $2^4 = 16$: $0.0016 / 16 = 0.0001$.

   </details>

3. <!-- q: mcq id="aac9cac2" -->
   Why does an adaptive solver compute each step with two methods of different order?

   - [ ] To average them for a better answer
   - [x] Their difference estimates the error, which decides whether to accept the step and how big the next one should be
   - [ ] One method is for stiff parts and the other for smooth parts
   - [ ] To check that the computer's arithmetic is correct

   <details><summary>Answer</summary>

   Their difference estimates the step's error. With an embedded pair the second estimate is almost free, and it drives the step-size rule.

   </details>

4. <!-- q: mcq id="8e1d2fc4" -->
   What is the main practical difference between forward and backward Euler?

   - [ ] Backward Euler is fourth order
   - [ ] Forward Euler needs an equation solved each step
   - [x] Backward Euler needs an equation solved each step, but stays stable on decaying problems at any step size
   - [ ] There is no difference for linear equations

   <details><summary>Answer</summary>

   Backward Euler has the unknown on both sides, so each step needs an equation solved, but it stays stable on decaying problems for any $h$. Both are first order.

   </details>

## Check your understanding: worked problems
<!-- bite: bd4c86c7-f765-4ddf-8148-e6481af2a857 -->

1. <!-- q: exact id="42598711" answer="1.21" tolerance="0.0001" -->
   Use Euler with $h = 0.1$ for two steps on $y' = y$, $y(0) = 1$. What is $y_2$?

   <details><summary>Answer</summary>

   What we know: $f = y$, $y_0 = 1$, $h = 0.1$. What we want: $y_2 = ?$

   $$\begin{aligned}
   y_{n+1} &= y_n + 0.1\,y_n = 1.1\,y_n \\
   y_1 &= 1.1 \times 1 = 1.1 \\
   y_2 &= 1.1 \times 1.1 = 1.21
   \end{aligned}$$

   So $y_2 = 1.21$, under the true $e^{0.2} = 1.2214$.

   </details>

2. <!-- q: exact id="438eac0e" answer="1.10517" tolerance="0.00001" -->
   Take one RK4 step on $y' = y$, $y(0) = 1$, with $h = 0.1$. Give $y_1$ to 5 decimal places.

   <details><summary>Answer</summary>

   What we know: $f = y$, $y_0 = 1$, $h = 0.1$. What we want: $y_1 = ?$

   $$\begin{aligned}
   k_1 &= 1 \\
   k_2 &= 1 + 0.05 \times 1 = 1.05 \\
   k_3 &= 1 + 0.05 \times 1.05 = 1.0525 \\
   k_4 &= 1 + 0.1 \times 1.0525 = 1.10525 \\
   k_1 + 2k_2 + 2k_3 + k_4 &= 1 + 2.1 + 2.105 + 1.10525 = 6.31025 \\
   y_1 &= 1 + \frac{0.1}{6} \times 6.31025 = 1 + 0.105171 = 1.105171
   \end{aligned}$$

   So $y_1 = 1.10517$, matching $e^{0.1} = 1.105171$ to six decimal places.

   </details>

3. <!-- q: exact id="1564b8a3" answer="0.025" tolerance="0.0001" -->
   A second/third-order pair ($p = 2$) used $h = 0.05$, tolerance $10^{-6}$, and estimated an error of $8 \times 10^{-6}$. What new step does the rule give?

   <details><summary>Answer</summary>

   What we know: $h = 0.05$, tol $= 10^{-6}$, err $= 8 \times 10^{-6}$, $p = 2$. What we want: $h_{\text{new}} = ?$

   $$\begin{aligned}
   \frac{\text{tol}}{\text{err}} &= \frac{10^{-6}}{8 \times 10^{-6}} = \frac18 \\
   \left(\tfrac18\right)^{1/3} &= \tfrac12 \\
   h_{\text{new}} &= 0.05 \times \tfrac12 = 0.025
   \end{aligned}$$

   So the step is rejected and retried with $h = 0.025$.

   </details>

## Before moving on
<!-- bite: 0112e68c-00e4-437f-97a6-d665aa3c1e4b -->

You can turn a higher-order ODE into a system, take Euler and RK4 steps by hand, explain their orders, and resize a step the way adaptive solvers do. Some problems make every explicit method crawl or blow up however accurate it is, some need a quantity conserved for millions of steps, and some give conditions at both ends. The next part handles all three.

**Next:** [[mathematics/07-applied-and-computational/01-numerical-methods/12-ordinary-differential-equations-2|12 — Ordinary Differential Equations 2: Stiffness, Energy and Boundary Values]]: stiff problems and implicit solvers, symplectic integrators, and the shooting method.

---

## Related
<!-- bite: aca0c144-4fea-4ed4-b891-c4913e9eb9fe -->

- [[mathematics/07-applied-and-computational/01-numerical-methods/12a-euler-heun-and-rk4-by-hand|Euler, Heun and RK4 by Hand]]: step tables and error orders worked by hand
- [[control-theory/81-digital-control-1|Digital Control]]: discretisation from the control side
- [[robotics/09-dynamics|Robot Dynamics]]: what gets integrated
- [[mathematics/07-applied-and-computational/01-numerical-methods/index|Numerical methods map]]

## About this lesson
<!-- bite: 56a20fb6-2d2a-4c83-9e44-990935c599b0 -->

**Level:** Intermediate. **Covers:** initial value problems, first-order systems, forward and backward Euler, RK4 and its link to Simpson's rule, and adaptive step-size control with embedded pairs. Part 1 of 2 on ordinary differential equations. **Sources:** Hairer, Nørsett and Wanner, *Solving Ordinary Differential Equations I*; Burden and Faires, *Numerical Analysis*. Every number in the pictures is computed and checked by `scripts/diagrams/maths_sweep7.py`.
