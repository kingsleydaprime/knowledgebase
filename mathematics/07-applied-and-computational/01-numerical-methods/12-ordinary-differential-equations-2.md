---
id: c6b1e61c-682c-458a-b064-f2581943d4de
---

# Ordinary Differential Equations 2: Stiffness, Energy and Boundary Values

**A stiff ODE has some parts that change far faster than others, so explicit methods must take tiny steps long after the fast parts have died away; implicit and structure-preserving methods are built for such problems.**

## Before you start
<!-- bite: d8fef3e8-eeca-4a50-995a-ef5a2c01ff07 -->

[[mathematics/07-applied-and-computational/01-numerical-methods/12-ordinary-differential-equations-1|Ordinary Differential Equations 1]] gave you forward and backward Euler, RK4 and adaptive steps. [[mathematics/07-applied-and-computational/01-numerical-methods/06-eigenvalues-1|Eigenvalues 1]] is needed to spot stiffness, and [[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-1|Root Finding 1]] for the shooting method.

After this part you will be able to:

1. find the largest stable step for explicit Euler and show what happens above it;
2. show why backward Euler stays stable, and spot a stiff problem from its eigenvalues;
3. name the solvers to use for stiff problems;
4. take a velocity Verlet step and explain why it keeps energy;
5. solve a linear boundary value problem by shooting.

## What stiffness is
<!-- bite: 836b1c12-c290-4221-8248-ef93a6b5a2c3 -->

Why does a chemistry simulation that should take one second of computer time sometimes run for an hour, or explode into nonsense?

Usually because the problem is stiff. A reaction has one species that decays in microseconds and another that changes over hours. After the first microsecond the fast species is gone, but an explicit solver must keep taking microsecond steps, or it goes unstable.

> **A problem is stiff when it has behaviour on very different timescales, and the fast behaviour, though already died out, still forces a tiny step.**

| Where | Fast part | Slow part |
|---|---|---|
| Chemical kinetics | short-lived radicals | the main reaction |
| Circuit simulation | parasitic capacitances | the signal |
| Heat conduction after discretising space | fine-grid modes | the overall temperature |
| Control with a fast actuator | the actuator | the plant |

## Think of it like this
<!-- bite: 3384c06c-62ad-4213-adc5-63b67e8c4d4d -->

A videographer films a flower opening over a whole day, but a hummingbird darts past once in the morning. If the camera's frame rate is set by the hummingbird, the whole day must be filmed at a thousand frames a second, long after the bird has flown off. That is an explicit solver on a stiff problem.

An implicit method is a camera that knows the bird has gone: it can drop to one frame a minute for the flower, because nothing it skips can come back to ruin the film.

Where the picture stops working: a camera filming too slowly just misses the bird. An explicit solver stepping too slowly does not miss the fast part; it amplifies it until the numbers blow up.

## Terms used in this part
<!-- bite: 435b8aba-7f72-4a65-98a3-9d38c3c14afc -->

1. **Stability region**: The stability region is the set of step sizes for which a method's errors shrink rather than grow.
2. **Stiffness ratio**: The stiffness ratio is the biggest size of eigenvalue of the Jacobian divided by the smallest.
3. **A-stable**: A method is A-stable when it stays stable on every decaying problem for any step size.
4. **Hamiltonian system**: A Hamiltonian system is one with a conserved energy, such as an orbit or a frictionless pendulum.
5. **Symplectic integrator**: A symplectic integrator is a method that keeps a Hamiltonian system's energy bounded for any number of steps.
6. **Boundary value problem**: A boundary value problem gives conditions at both ends of the interval instead of the whole state at the start.
7. **Shooting method**: The shooting method guesses the missing starting values, integrates, and corrects the guess until the far-end condition is met.

## Why explicit methods fail on stiff problems
<!-- bite: 899a563d-aa28-4d8f-b4f5-ed6d60ed0107 -->

Every explicit method has a bounded stability region. Euler on the test equation $y' = \lambda y$, with $\lambda < 0$, gives

$$y_{n+1} = (1 + h\lambda)\,y_n,$$

which shrinks only if $|1 + h\lambda| < 1$, that is

$$h < \frac{2}{|\lambda|}.$$

In words: the step is limited by the fastest mode, whether or not that mode is still doing anything.

Backward Euler on the same equation gives $y_{n+1} = y_n + h\lambda\,y_{n+1}$, so

$$y_{n+1} = \frac{y_n}{1 - h\lambda},$$

and with $\lambda < 0$ the bottom is always bigger than $1$. It shrinks for every $h$: backward Euler is **A-stable**.

```text
 explicit: h limited by the FASTEST timescale
           → millions of steps for a slow simulation

 implicit: h limited by ACCURACY only
           → step at the timescale you care about
```

## Worked example 1: Euler above its limit
<!-- bite: 090a818b-81b6-4856-974d-b8d9fff54101 -->

Apply forward Euler to $y' = -1000y$, $y(0) = 1$, with $h = 0.0025$. The true solution decays to almost $0$ within a hundredth of a second.

What we know: $\lambda = -1000$, $h = 0.0025$. What we want: the stability limit, and $y_1, \dots, y_4$.

$$\begin{aligned}
h_{\max} &= \frac{2}{|\lambda|} = \frac{2}{1000} = 0.002 \\
1 + h\lambda &= 1 + 0.0025 \times (-1000) = 1 - 2.5 = -1.5 \\
y_1 &= -1.5 \times 1 = -1.5 \\
y_2 &= -1.5 \times (-1.5) = 2.25 \\
y_3 &= -1.5 \times 2.25 = -3.375 \\
y_4 &= -1.5 \times (-3.375) = 5.0625
\end{aligned}$$

The step is only a quarter above the limit, and the answer swings in sign and grows by half each step. After 50 steps it would be about $6 \times 10^8$.

## Worked example 2: backward Euler on the same problem
<!-- bite: 4c261dea-32b3-46f3-aac6-44ffa2a0e4f8 -->

Apply backward Euler to $y' = -1000y$, $y(0) = 1$, with the same $h = 0.0025$.

What we know: $\lambda = -1000$, $h = 0.0025$. What we want: $y_1, \dots, y_4$.

$$\begin{aligned}
1 - h\lambda &= 1 - 0.0025 \times (-1000) = 1 + 2.5 = 3.5 \\
y_1 &= \frac{1}{3.5} = 0.2857 \\
y_2 &= \frac{0.2857}{3.5} = 0.0816 \\
y_3 &= \frac{0.0816}{3.5} = 0.0233 \\
y_4 &= \frac{0.0233}{3.5} = 0.0067
\end{aligned}$$

It decays, as the true solution does. It is not very accurate in the first steps, but it is stable, and for a mode that has already died out, stable is what matters.

![y′ = −1000y with h = 0.0025: forward Euler multiplies by −1.5 each step, 1, −1.5, 2.25, −3.375, 5.06, swinging and growing; backward Euler divides by 3.5, 1, 0.286, 0.082, 0.023, 0.007, decaying](../../images/sweep-ode-stability.svg)

## Spotting stiffness
<!-- bite: 22d5f034-584c-41b3-bed0-d17a52436fea -->

You can test for stiffness before running anything. Find the eigenvalues of the Jacobian $\partial \mathbf f/\partial \mathbf y$ ([[mathematics/07-applied-and-computational/01-numerical-methods/06-eigenvalues-1|Eigenvalues 1]]). The **stiffness ratio** is

$$\frac{|\lambda_{\max}|}{|\lambda_{\min}|}.$$

In words: how many times faster the fastest mode is than the slowest. Above about $10^3$, treat the problem as stiff, and the explicit step limit is $h < 2/|\lambda_{\max}|$.

## Worked example 3: spotting stiffness
<!-- bite: 3aadedfe-dff2-4ea5-8113-bcc152e46343 -->

The system $\mathbf y' = A\mathbf y$ has $A = \begin{pmatrix} -500.5 & 499.5 \\ 499.5 & -500.5 \end{pmatrix}$. Is it stiff, and how many steps does explicit Euler need to reach $t = 10$?

What we know: $A$, which is the Jacobian. What we want: the eigenvalues, the ratio, and the step count.

For a matrix $\begin{pmatrix} a & b \\ b & a \end{pmatrix}$ the eigenvalues are $a + b$ and $a - b$:

$$\begin{aligned}
\lambda_1 &= -500.5 + 499.5 = -1 \\
\lambda_2 &= -500.5 - 499.5 = -1000 \\
\text{ratio} &= \frac{1000}{1} = 1000 &&\text{stiff} \\
h_{\max} &= \frac{2}{1000} = 0.002 \\
\text{explicit steps} &= \frac{10}{0.002} = 5000
\end{aligned}$$

The fast mode, $e^{-1000t}$, is gone by $t = 0.01$, but it still fixes the step for the whole run. The slow mode, $e^{-t}$, could be followed accurately with $h = 0.1$, so an implicit method needs about $100$ steps: fifty times fewer.

## The stiff solvers
<!-- bite: a1354fd5-e9cf-457f-a03b-e04b3d111455 -->

Implicit methods pay for a nonlinear solve each step, and on stiff problems it is overwhelmingly worth it.

1. **BDF** (backward differentiation formulas): implicit multistep methods of orders 1 to 5. Used in LSODA, CVODE and SciPy's `BDF`.
2. **Radau IIA**: an implicit Runge–Kutta method of order 5, excellent for very stiff problems.
3. **Rosenbrock methods**: one linear solve per step instead of a full Newton iteration; cheaper, and good for moderate stiffness.
4. **LSODA** switches between stiff and non-stiff methods automatically as it runs. `scipy.integrate.solve_ivp(method='LSODA')` is the right call when you don't know.

> **The practical sign of a stiff problem:** the simulation takes absurdly small steps, or blows up, on a system you know is physically stable and slow. Switch to an implicit method before you optimise anything else.

## Structure-preserving methods
<!-- bite: c1abeeb1-7a50-49e5-9129-e359c13f0f2c -->

Sometimes accuracy per step is not what you need: you need a conserved quantity to stay conserved.

For **Hamiltonian systems** (orbits, molecular dynamics, frictionless pendulums), a general-purpose solver drifts in energy over long runs. RK4 on a planet's orbit slowly spirals in or out: each step is accurate, but the shape of the motion decays.

**Symplectic integrators** keep the energy bounded, oscillating around the true value, for any number of steps. **Velocity Verlet** is the standard, and it is simple:

```text
v(t + h/2) = v(t) + (h/2)·a(t)
x(t + h)   = x(t) + h·v(t + h/2)
a(t + h)   = f(x(t + h))
v(t + h)   = v(t + h/2) + (h/2)·a(t + h)
```

It is second order, time-reversible, symplectic, and needs one force evaluation per step.

> **This is why molecular dynamics and orbital mechanics use Verlet rather than RK4**, even though RK4 is higher order. Over millions of steps, getting the long-run behaviour right beats short-run accuracy. Game physics engines use it for the same reason.

Symplectic methods need a fixed step; adaptive stepping destroys the property.

## Worked example 4: one Verlet step, and the energy
<!-- bite: 9a3894bc-55e5-4e52-8d07-0a8e35933c0b -->

For the oscillator $\ddot x = -x$ (so $a = -x$), with $x = 1$, $v = 0$, take one step of $h = 0.1$ with velocity Verlet and one with forward Euler. Compare the energy $E = \frac12(x^2 + v^2)$, which starts at $0.5$.

What we know: $x_0 = 1$, $v_0 = 0$, $h = 0.1$, $a = -x$. What we want: both new states and their energies.

Velocity Verlet:

$$\begin{aligned}
a_0 &= -x_0 = -1 \\
v_{1/2} &= 0 + 0.05 \times (-1) = -0.05 \\
x_1 &= 1 + 0.1 \times (-0.05) = 0.995 \\
a_1 &= -0.995 \\
v_1 &= -0.05 + 0.05 \times (-0.995) = -0.09975 \\
E_1 &= \tfrac12\left(0.995^2 + 0.09975^2\right) = \tfrac12(0.990025 + 0.009950) = 0.4999875
\end{aligned}$$

Forward Euler:

$$\begin{aligned}
x_1 &= x_0 + h\,v_0 = 1 + 0 = 1 \\
v_1 &= v_0 + h\,a_0 = 0 - 0.1 = -0.1 \\
E_1 &= \tfrac12\left(1^2 + 0.1^2\right) = 0.505
\end{aligned}$$

Euler's energy grows by exactly $1\%$ every step ($E_{n+1} = (1 + h^2)E_n$), so after 500 steps it is $0.5 \times 1.01^{500} = 72.4$: the mass flies off. Verlet's energy wobbles by about $0.001$ and never drifts.

![Energy of x″ = −x over 500 steps of h = 0.1: forward Euler gains 1% a step and reaches 72.4; zoomed in, RK4 slowly loses energy, ending at 0.4999965, while Verlet wobbles within 0.0013 of 0.5 and never drifts](../../images/sweep-ode-energy.svg)

## Boundary value problems
<!-- bite: decbe471-d496-4cb3-9527-5995fb3681a5 -->

A different kind of problem gives conditions at both ends instead of the whole state at the start:

$$y'' = f(x, y, y'), \qquad y(a) = \alpha,\ \ y(b) = \beta.$$

Beam deflection, steady heat flow and optimal control trajectories are all like this.

1. **Shooting**: guess the missing $y'(a)$, integrate as an initial value problem, and use [[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-1|root finding]] on the miss at $b$. Simple, and it reuses your IVP solver, but it can be unstable for sensitive problems.
2. **Finite differences or collocation**: discretise the whole interval and solve one system for all the values at once. More robust, and what `scipy.integrate.solve_bvp` does ([[mathematics/07-applied-and-computational/01-numerical-methods/13-partial-differential-equations-1|PDEs 1]]).

For a linear ODE the miss is a straight-line function of the guess, so two shots and one secant step land exactly.

## Worked example 5: shooting by hand
<!-- bite: 775ac683-600a-4742-a50c-a0eb6614cc9f -->

Solve $y'' = 2$, $y(0) = 0$, $y(1) = 3$ by shooting.

What we know: $y'' = 2$, $y(0) = 0$, target $y(1) = 3$. What we want: the starting slope $s = y'(0) = ?$

With slope $s$, integrating twice gives $y = x^2 + sx$, so $y(1) = 1 + s$.

$$\begin{aligned}
s_0 = 0: \quad y(1) &= 1 + 0 = 1 &&\text{miss } 1 - 3 = -2 \\
s_1 = 4: \quad y(1) &= 1 + 4 = 5 &&\text{miss } 5 - 3 = +2 \\
s_2 &= s_1 - \text{miss}_1 \times \frac{s_1 - s_0}{\text{miss}_1 - \text{miss}_0} \\
&= 4 - 2 \times \frac{4 - 0}{2 - (-2)} = 4 - 2 \times 1 = 2 \\
y(1) &= 1 + 2 = 3 &&\text{on target}
\end{aligned}$$

The starting slope is $2$, and the solution is $y = x^2 + 2x$.

## Seeing the shooting method
<!-- bite: f2801792-e7bd-481a-a710-b2659cc89eec -->

![y″ = 6x, y(0) = 0, y(1) = 2: starting slope 0 ends at 1, slope 2 ends at 3, and the secant correction slope 1 ends exactly at 2, along y = x³ + x](../../images/sweep-ode-shooting.svg)

$y'' = 6x$ with $y(0) = 0$ and $y(1) = 2$. Guess $y'(0) = 0$, integrate, and you land at $1$, too low. Guess $2$ and you land at $3$, too high. One secant step on the miss gives $2 - (3 - 2)\cdot\tfrac{2 - 0}{3 - 1} = 1$, which lands exactly on $2$. The path is $y = x^3 + x$.

## Common pitfalls with ODE solvers
<!-- bite: 83898ea7-31c7-413c-afba-66eeb5036b75 -->

1. **Writing your own solver.** Use `scipy.integrate.solve_ivp`, SUNDIALS (CVODE, IDA) or DifferentialEquations.jl; they handle adaptivity, stiffness, events and dense output, all easy to get subtly wrong.
2. **Not switching when the solver crawls.** Default to `RK45`; switch to `BDF` or `LSODA` when it takes tiny steps. That one decision covers most cases.
3. **Leaving tolerances at their defaults.** Set both `rtol` and `atol`; defaults are often looser than you want.
4. **Mixing wildly different units.** A system in seconds and nanoseconds is stiff by construction; scaling to sensible units can remove the stiffness.
5. **Checking a condition after each step.** Use event detection (`solve_ivp`'s `events`), which finds the exact time a bounce or threshold happens.
6. **Never checking a conserved quantity.** Energy, momentum or mass drifting is the cheapest sign that the step or the method is wrong. Also halve the tolerance; if the answer changes by more than the tolerance, don't trust it.
7. **Integrating straight through a jump.** A force that switches abruptly (contact, friction reversing, a saturating controller) breaks the smoothness every high-order method assumes. Detect the event, stop and restart; this is a common cause of mysterious errors in [[robotics/11-robot-control|robot simulation]].

## Check your understanding
<!-- bite: b97054bc-18e2-4809-8be6-acf5c48bb697 -->

Try each one before you open the answer.

1. <!-- q: mcq id="293ef11b" -->
   A system's Jacobian has eigenvalues $-0.5$ and $-2000$. What limits explicit Euler's step size?

   - [ ] The slow eigenvalue, $-0.5$
   - [x] The fast eigenvalue, $-2000$, even after that mode has died out
   - [ ] The accuracy you ask for, only
   - [ ] Nothing; Euler is stable for any step

   <details><summary>Answer</summary>

   The fast eigenvalue. Stability needs $h < 2/2000 = 0.001$ for the whole run, even though the $e^{-2000t}$ mode is gone after a few thousandths of a second.

   </details>

2. <!-- q: mcq id="b72a67ff" -->
   Why do implicit methods win on stiff problems despite costing more per step?

   - [ ] They are higher order
   - [ ] They need no function evaluations
   - [x] They stay stable with large steps, so the step is set by accuracy on the slow behaviour, not by the fast one
   - [ ] They skip the fast eigenvalue entirely

   <details><summary>Answer</summary>

   They stay stable with large steps. The step can match the slow behaviour you care about, so far fewer steps are needed, more than paying for the solve in each.

   </details>

3. <!-- q: mcq id="00a4c590" -->
   A molecular dynamics code runs for $10^8$ steps. Why does it use velocity Verlet instead of RK4?

   - [ ] Verlet is higher order than RK4
   - [ ] Verlet adapts its step size automatically
   - [x] Verlet keeps the energy bounded for any number of steps, while RK4's energy slowly drifts
   - [ ] RK4 cannot handle more than one particle

   <details><summary>Answer</summary>

   Verlet is symplectic, so its energy wobbles around the true value but never drifts. RK4 is more accurate per step, but over $10^8$ steps its small drift adds up.

   </details>

4. <!-- q: mcq id="697bc5e9" -->
   In the shooting method, what is the unknown that root finding solves for?

   - [ ] The step size
   - [x] The missing starting value, such as $y'(a)$
   - [ ] The value $y(b)$, which is given
   - [ ] The number of steps

   <details><summary>Answer</summary>

   The missing starting value, such as $y'(a)$. Each guess is integrated to $b$, and root finding drives the miss at $b$ to zero.

   </details>

## Check your understanding: worked problems
<!-- bite: 3506271b-a4ff-40ab-b1a1-9c32c9951e4a -->

1. <!-- q: exact id="74c9c27b" answer="0.0004" tolerance="0.000001" -->
   What is the largest stable step for forward Euler on $y' = -5000y$?

   <details><summary>Answer</summary>

   What we know: $\lambda = -5000$. What we want: $h_{\max} = ?$

   $$h_{\max} = \frac{2}{|\lambda|} = \frac{2}{5000} = 0.0004$$

   So $h$ must stay below $0.0004$.

   </details>

2. <!-- q: exact id="3167f830" answer="0.25" tolerance="0.0001" -->
   Take one backward Euler step on $y' = -30y$, $y(0) = 1$, with $h = 0.1$. What is $y_1$?

   <details><summary>Answer</summary>

   What we know: $\lambda = -30$, $h = 0.1$. What we want: $y_1 = ?$

   $$\begin{aligned}
   1 - h\lambda &= 1 - 0.1 \times (-30) = 1 + 3 = 4 \\
   y_1 &= \frac{1}{4} = 0.25
   \end{aligned}$$

   So $y_1 = 0.25$. Forward Euler would give $1 + 0.1 \times (-30) = -2$, unstable, since $h$ is above $2/30 = 0.067$.

   </details>

3. <!-- q: exact id="6ec7f3f6" answer="1" tolerance="0.0001" -->
   Solve $y'' = 6$, $y(0) = 0$, $y(1) = 4$ by shooting, using the guesses $s = 0$ and $s = 2$. What starting slope $y'(0)$ does the secant step give?

   <details><summary>Answer</summary>

   What we know: with slope $s$, $y = 3x^2 + sx$, so $y(1) = 3 + s$. What we want: $s = ?$

   $$\begin{aligned}
   s_0 = 0: \quad y(1) &= 3, \quad \text{miss} = 3 - 4 = -1 \\
   s_1 = 2: \quad y(1) &= 5, \quad \text{miss} = 5 - 4 = +1 \\
   s_2 &= 2 - 1 \times \frac{2 - 0}{1 - (-1)} = 2 - 1 = 1
   \end{aligned}$$

   So $y'(0) = 1$, and $y(1) = 3 + 1 = 4$, on target.

   </details>

## Before moving on
<!-- bite: e59543a8-a10d-4bf3-8508-5ada6509c58d -->

You can find explicit Euler's step limit, show why backward Euler stays stable, spot stiffness from the Jacobian's eigenvalues, explain why Verlet keeps energy, and solve a linear boundary value problem by shooting. The next lesson works Euler, Heun and RK4 by hand on exam-style problems, step table by step table.

**Next:** [[mathematics/07-applied-and-computational/01-numerical-methods/12a-euler-heun-and-rk4-by-hand|12a — Euler, Heun and Runge–Kutta 4 by Hand]]: the three one-step methods worked by hand on one problem.

---

## Related
<!-- bite: 6b820259-00de-4ba9-a02f-89ec121d259c -->

- [[mathematics/07-applied-and-computational/01-numerical-methods/13-partial-differential-equations-1|Partial Differential Equations 1]]: the same ideas, with space as well as time
- [[game-development/04-the-fixed-timestep|The Fixed Timestep]]: Verlet and fixed steps in game physics
- [[mathematics/07-applied-and-computational/01-numerical-methods/index|Numerical methods map]]

## About this lesson
<!-- bite: 4aedfc54-b2b5-4f2c-bc83-280383b9378e -->

**Level:** Advanced. **Covers:** stability limits, stiffness and the stiff solvers, symplectic integrators and velocity Verlet, and boundary value problems by shooting. Part 2 of 2 on ordinary differential equations. **Sources:** Hairer and Wanner, *Solving Ordinary Differential Equations II*; Hairer, Lubich and Wanner, *Geometric Numerical Integration*. Every number in the pictures is computed and checked by `scripts/diagrams/maths_sweep7.py`.
