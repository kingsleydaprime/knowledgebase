---
id: ea4a7b22-d31f-416b-a1b9-b12a4563faec
---

# Euler, Heun and Runge–Kutta 4 by Hand

**Euler, Heun and Runge–Kutta 4 solve $y' = f(t, y)$ step by step: from a known point, estimate the slope, move a short step along it, and repeat.**

## Before you start
<!-- bite: a601eca3-11ce-4734-b93d-fa6c84212450 -->

You should have read [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-1|Ordinary Differential Equations 1]] and [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-2|16]].

After this lesson you will be able to:

1. set up an initial value problem $y' = f(t, y)$, $y(t_0) = y_0$ with step $h$;
2. march Euler's method and explain local and global error;
3. carry out Heun's predictor–corrector step;
4. compute $k_1$ to $k_4$ and one RK4 step;
5. say how the error changes when $h$ is halved for each method.

Most examples use $y' = t - y$, $y(0) = 1$, whose exact solution is $y = t - 1 + 2e^{-t}$.

## What Euler's method is
<!-- bite: dec0eb92-2f30-4c0f-b499-ee4182ad5d1d -->

[[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-1|Ordinary Differential Equations 1]] and [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-2|16]] explained adaptive steps and stiffness. When a differential equation has no formula for its solution, how do you get numbers out of it? Walk along it one short step at a time. The simplest walk is Euler's.

**Formula.** $y_{n+1} = y_n + h\,f(t_n, y_n)$, $t_{n+1} = t_n + h$: new value = old value + slope × step, with the slope taken at the **start** of the step.

**Where it comes from.** Taylor: $y(t + h) = y + h y' + \tfrac{h^2}{2}y'' + \dots$ Keeping only the first two terms gives Euler. The dropped $\tfrac{h^2}{2}y''$ is the **local truncation error**, $O(h^2)$ per step. Over a fixed interval there are about $1/h$ steps, and the errors carry forward (**propagated error**), so the **global error** is $O(h)$: Euler is a **first-order** method. Rounding error is separate and grows as $h$ shrinks and the number of steps rises.

## Think of it like this
<!-- bite: 1b3c9424-5208-48c9-9fc8-cb246464598c -->

Think of crossing a dark field with a compass that shows the right direction only where you stand. You read it, walk ten paces that way, and read it again. Short legs keep you near the path; long legs drift off it, because the right direction changes while you walk. Euler reads the compass once per leg, at the start. Heun reads it at both ends and averages. RK4 reads it four times and takes a weighted average.

Where it stops matching: a walker who drifts can look up and correct, but a numerical method cannot see the true path, so every error is carried into the steps after it.

## Worked example 1: Euler steps
<!-- bite: 282cdb47-8505-4c6e-a1ff-cd164c505459 -->

**Formula.** $y_{n+1} = y_n + h(t_n - y_n)$.

**What we know:** $y' = t - y$, $y(0) = 1$, $h = 0.1$. **What we want:** $y(0.3)$.

**Put in the values:**

| $n$ | $t_n$ | $y_n$ | $f = t_n - y_n$ | $y_{n+1}$ | exact $y(t_{n+1})$ |
|---|---|---|---|---|---|
| 0 | 0 | 1 | $-1$ | 0.9 | 0.909675 |
| 1 | 0.1 | 0.9 | $-0.8$ | 0.82 | 0.837462 |
| 2 | 0.2 | 0.82 | $-0.62$ | 0.758 | 0.781636 |

Euler gives $y(0.3) = 0.758$, error $-0.0236$. It falls below the true curve because the solution is concave up, so the slope at the start of each step is the steepest.

## Seeing worked example 1
<!-- bite: 0762a41f-db50-4051-9a28-b6196fc8b518 -->

![Euler's method on y′ = t − y from (0, 1) with h = 0.1: straight steps to 0.9, 0.82 and 0.758, each along the slope at its left end, drifting below the exact curve, which is 0.7816 at t = 0.3.](../../images/geg412-11a-euler.svg)

## Worked example 2: the effect of the step size
<!-- bite: 7a7541a2-6daf-4f4d-8913-68b5578f0cbe -->

**Formula.** $T_{n+1} = T_n + h\,(-0.1)(T_n - 20)$.

**What we know:** a pie at 180 °C cools in a 20 °C room, $dT/dt = -0.1(T - 20)$ ($t$ in minutes). Exact: $T = 20 + 160e^{-0.1t}$, so $T(10) = 78.86$ °C. **What we want:** $T(10)$ by Euler with $h = 5$, 2.5 and 1.25.

**Put in the values.** With $h = 5$: $T_1 = 180 + 5(-16) = 100$, $T_2 = 100 + 5(-8) = \mathbf{60.00}$. Repeating with smaller steps:

| $h$ | $T(10)$ | error |
|---|---|---|
| 5 | 60.00 | $-18.86$ |
| 2.5 | 70.63 | $-8.24$ |
| 1.25 | 74.98 | $-3.88$ |

Each halving of $h$ roughly halves the error: first order. A step comparable with the time constant (here 10 min) is far too coarse; with $h$ above 10 min, each Euler step would overshoot below room temperature, and above 20 min the overshoots would grow.

## Seeing worked example 2
<!-- bite: f7d00498-edce-4227-8c57-3acce0d69a65 -->

![Euler on the cooling pie from 180 °C. With h = 5 the polyline reaches 60.0 at t = 10, with h = 2.5 it reaches 70.6, with h = 1.25 it reaches 75.0, while the exact curve reaches 78.9. The errors 18.9, 8.2 and 3.9 roughly halve with each halving of h.](../../images/geg412-11a-steps.svg)

## Heun's method (improved Euler)
<!-- bite: e67b3c33-e9cb-4a3a-b8f2-2a7391fe9065 -->

**Formula.** Predict with Euler, then correct with the **average** of the slopes at the two ends:

1. predictor: $y^{*}_{n+1} = y_n + h\,f(t_n, y_n)$;
2. corrector: $y_{n+1} = y_n + \tfrac{h}{2}\big[f(t_n, y_n) + f(t_{n+1}, y^{*}_{n+1})\big]$.

It is the trapezium rule for $\int f\,dt$, with the unknown end value predicted. Local error $O(h^3)$, global error $O(h^2)$: **second order**, for two function evaluations per step. (Also called the Euler–Cauchy or modified Euler method; it is a second-order Runge–Kutta method.)

## Worked example 3: Heun steps
<!-- bite: 7937d789-bca0-4a0a-b813-78a9eb334073 -->

**Formula.** As above, with $f = t - y$.

**What we know:** $y(0) = 1$, $h = 0.1$. **What we want:** $y(0.3)$.

**Put in the values.** Step 1: $f(0, 1) = -1$; predictor $y^{*} = 0.9$; $f(0.1, 0.9) = -0.8$; corrector $y_1 = 1 + 0.05(-1 - 0.8) = \mathbf{0.91}$ (exact 0.909675).

| $n$ | $t_{n+1}$ | predictor $y^{*}$ | $y_{n+1}$ | exact |
|---|---|---|---|---|
| 0 | 0.1 | 0.9 | 0.91 | 0.909675 |
| 1 | 0.2 | 0.829 | 0.838050 | 0.837462 |
| 2 | 0.3 | 0.774245 | 0.782435 | 0.781636 |

Error at $t = 0.3$: $+0.0008$, thirty times smaller than Euler's.

## Seeing worked example 3
<!-- bite: 685f10ff-5dd2-437d-a361-c4916d9e7d5c -->

![One Heun step on y′ = t − y from (0, 1) with h = 0.1. The slope at the start is −1 and the Euler predictor lands at 0.9; the slope there is −0.8; stepping from the start with the average slope −0.9 lands at 0.91, close to the exact 0.909675.](../../images/geg412-11a-heun.svg)

## Classical Runge–Kutta (RK4)
<!-- bite: ba063a44-813d-4145-b9c5-12b24dc48a18 -->

**Formula.** Four slopes per step, then a weighted average:

- $k_1 = f(t_n, y_n)$ (start)
- $k_2 = f(t_n + \tfrac h2,\ y_n + \tfrac h2 k_1)$ (middle, using $k_1$)
- $k_3 = f(t_n + \tfrac h2,\ y_n + \tfrac h2 k_2)$ (middle again, using $k_2$)
- $k_4 = f(t_n + h,\ y_n + h k_3)$ (end, using $k_3$)
- $y_{n+1} = y_n + \tfrac h6 (k_1 + 2k_2 + 2k_3 + k_4)$

The weights 1, 2, 2, 1 are Simpson's rule. Global error $O(h^4)$: **fourth order**. Some books define $k_i$ with the $h$ already multiplied in ($k_1 = h f(t_n, y_n)$, and so on, then $y_{n+1} = y_n + \tfrac16(\dots)$); the answers are identical.

## Worked example 4: RK4 on y′ = t − y
<!-- bite: 9110cdee-a146-410d-b9e8-d180bfb66a87 -->

**Formula.** As above.

**What we know:** $y(0) = 1$, $h = 0.1$. **What we want:** $y(0.1)$ and $y(0.2)$.

**Put in the values.** Step 1:

- $k_1 = 0 - 1 = -1$
- $k_2 = 0.05 - (1 - 0.05) = -0.9$
- $k_3 = 0.05 - (1 - 0.045) = -0.905$
- $k_4 = 0.1 - (1 - 0.0905) = -0.8095$
- $y_1 = 1 + \tfrac{0.1}{6}(-1 - 1.8 - 1.81 - 0.8095) = \mathbf{0.909675}$

Step 2 ($k$'s $-0.809675$, $-0.719191$, $-0.723715$, $-0.637303$) gives $y_2 = \mathbf{0.837462}$. Both agree with the exact values to six decimals.

## Worked example 5: RK4 on a charging capacitor
<!-- bite: 2702d562-5d08-458a-8f5d-aedccc99e3c6 -->

**Formula.** As above, with $f = (12 - V)/2$.

**What we know:** an RC circuit with $RC = 2$ s charges from $V(0) = 0$ towards 12 V: $dV/dt = (12 - V)/2$. Exact: $V = 12(1 - e^{-t/2})$. **What we want:** $V(0.5)$ with $h = 0.5$, one step.

**Put in the values:** $k_1 = 6$; $k_2 = (12 - 1.5)/2 = 5.25$; $k_3 = (12 - 1.3125)/2 = 5.34375$; $k_4 = (12 - 2.671875)/2 = 4.6640625$.

$V(0.5) = 0 + \tfrac{0.5}{6}(6 + 10.5 + 10.6875 + 4.6640625) = \mathbf{2.654297}$ V, against the exact 2.654391 V. A second step gives $V(1) = 4.721486$ (exact 4.721632).

## Seeing worked example 5
<!-- bite: 2c47dfb0-a484-469e-8e1f-12f2f1aeccdb -->

![RK4 on the charging capacitor from V = 0 with h = 0.5. Short slope segments show k1 = 6 at the start, k2 = 5.25 at the midpoint (0.25, 1.5), k3 = 5.344 at the midpoint (0.25, 1.3125), and k4 = 4.664 at the end. Their weighted average gives V(0.5) = 2.654297 against the exact 2.654391.](../../images/geg412-11a-rk4.svg)

## Comparing the three
<!-- bite: 0f20261b-52e7-46cc-b32b-4337336fe579 -->

Error at $t = 0.3$ for $y' = t - y$:

| method | slopes per step | $h = 0.1$ | $h = 0.05$ | ratio | order |
|---|---|---|---|---|---|
| Euler | 1 | $-0.0236$ | $-0.0115$ | 2.1 | 1 |
| Heun | 2 | $8.0 \times 10^{-4}$ | $1.9 \times 10^{-4}$ | 4.2 | 2 |
| RK4 | 4 | $4.0 \times 10^{-7}$ | $2.4 \times 10^{-8}$ | 16.7 | 4 |

Halving $h$ divides the error by about $2^p$ for an order-$p$ method. That ratio is also how you check a method (or a program) is working.

## Seeing the comparison
<!-- bite: f20d18a3-01fc-4d99-8b01-3e3ed801959a -->

![Bars of the error at t = 0.3 on a log scale: Euler 0.0236 then 0.0115, Heun 0.00080 then 0.00019, RK4 4.0e-7 then 2.4e-8, for h = 0.1 then 0.05.](../../images/geg412-11a-orders.svg)

## Your turn: one Heun step
<!-- bite: f604ba0b-1c43-4a45-99a7-f59797ac4541 -->

For $y' = -2y$, $y(0) = 1$, take one Heun step with $h = 0.1$ and compare with the exact $e^{-0.2}$.

<details><summary>Check</summary>

$f(0, 1) = -2$; predictor $y^{*} = 0.8$; $f(0.1, 0.8) = -1.6$; $y_1 = 1 + 0.05(-2 - 1.6) = \mathbf{0.82}$. Exact $e^{-0.2} = 0.818731$, so the error is 0.0013 (Euler's 0.8 would be off by 0.019).

</details>

## Common pitfalls
<!-- bite: 103a0dc8-81d0-4a1c-a6d3-3420fcf740c2 -->

1. **Using the new $t$ with the old $y$** in Euler. The slope is $f(t_n, y_n)$, both at the start.
2. **Forgetting the half steps** in $k_2$ and $k_3$: $t_n + h/2$ and $y_n + \tfrac h2 k$.
3. **Mixing the two RK4 conventions**: if $k_i$ already include $h$, divide by 6 only, not $h/6$.
4. **Rounding the $k$'s early.** Keep six or more significant figures.
5. **Too large a step.** Compare $h$ with the problem's time constant; if a halving changes the answer a lot, $h$ is too big.

## Check your understanding
<!-- bite: 4865a301-3cb4-4a39-8d9c-543f150f5ca0 -->

Try each one before you open the answer.

1. <!-- q: exact id="74371616-b88c-413a-9687-c932628e397c" answer="0.9" sigfigs="2" -->
   One Euler step on $y' = t - y$, $y(0) = 1$, $h = 0.1$, gives what?

   <details><summary>Answer</summary>

   $1 + 0.1(0 - 1) = 0.9$.

   </details>

2. <!-- q: mcq id="a3deb117-cfbd-4700-862c-8b6256b432c8" -->
   A method's global error falls from 0.008 to 0.002 when $h$ is halved. What is its order?

   - [ ] 1
   - [x] 2
   - [ ] 3
   - [ ] 4

   <details><summary>Answer</summary>

   The error is divided by 4 = $2^2$: second order, like Heun.

   </details>

3. <!-- q: exact id="98359190-567c-426b-986a-65ff7f1296cb" answer="8.8911" sigfigs="5" -->
   A skydiver obeys $dv/dt = 9.81 - 0.2v$, $v(0) = 0$. One RK4 step with $h = 1$ s gives $v(1) = $?

   <details><summary>Answer</summary>

   $k_1 = 9.81$, $k_2 = 9.81 - 0.2(4.905) = 8.829$, $k_3 = 9.81 - 0.2(4.4145) = 8.9271$, $k_4 = 9.81 - 0.2(8.9271) = 8.02458$; $v_1 = (9.81 + 17.658 + 17.8542 + 8.02458)/6 = 8.8911$ m/s.

   </details>

4. <!-- q: mcq id="97dd0c60-2ea5-4d0b-b4af-af4b14579a63" -->
   Where is Euler's local truncation error from?

   - [x] Dropping the $\tfrac{h^2}{2}y''$ and higher terms of the Taylor series
   - [ ] Rounding numbers to a fixed number of digits
   - [ ] Using the wrong initial condition
   - [ ] Averaging two slopes

   <details><summary>Answer</summary>

   Euler keeps $y + hy'$ only; the first dropped term, $\tfrac{h^2}{2}y''$, is the local truncation error.

   </details>

5. <!-- q: open id="ba40c697-208a-4310-8b00-af01c5d0b4c6" -->
   Why is Heun's method called a predictor–corrector method?

   <details><summary>Answer</summary>

   It first predicts the end value with an Euler step, then uses the slope at that predicted point, averaged with the starting slope, to correct the step.

   </details>

## Before moving on
<!-- bite: cff32ca2-e6ee-4318-95cd-45adea7a1715 -->

You can march Euler, Heun and RK4 by hand and judge a method by how its error scales with $h$. **Next:** [[mathematics/07-applied-and-computational/01-numerical-methods/18-partial-differential-equations-1|18 — Partial Differential Equations]].

## Related
<!-- bite: d6abae9d-2ecc-4dc7-b73f-10b4621fa940 -->

- [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-1|Ordinary Differential Equations 1]]: systems and adaptive stepping
- [[mathematics/07-applied-and-computational/01-numerical-methods/16-ordinary-differential-equations-2|Ordinary Differential Equations 2]]: stiffness and energy-keeping methods
- [[mathematics/07-applied-and-computational/01-numerical-methods/geg-412-question-bank|GEG 412 question bank]]: the coffee, skydiver, improved-Euler and RK4 questions
- [[mathematics/07-applied-and-computational/01-numerical-methods/index|Numerical methods map]]

## About this lesson
<!-- bite: 11a188d1-a972-4af8-abae-c9f0b1dce75a -->

**Level:** Intermediate. **Covers:** Euler's method with local, propagated and global error, step-size effects, Heun's predictor–corrector, classical RK4, and comparing orders of accuracy. **Sources:** the GEG 412 ODE lecture slides and notes, and the course's past papers.
