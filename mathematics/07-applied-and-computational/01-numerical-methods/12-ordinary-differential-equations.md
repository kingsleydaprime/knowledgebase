---
id: 563e3b78-3677-43a4-ba23-d4c9c3215f7e
---

# Ordinary Differential Equations

An ordinary differential equation describes how something changes over time based on where it is now, like how a ball falls or how a population grows. Computers solve them by taking many small steps forward in time, which is how games and simulations move objects realistically.

## The problem
<!-- bite: e0dfca8a-f428-4cbc-98b6-ab853327df5d -->

$$\frac{d\mathbf{y}}{dt} = \mathbf{f}(t, \mathbf{y}), \qquad \mathbf{y}(t_0) = \mathbf{y}_0$$

**An initial value problem.** Given the state now and a rule for how it changes, find the state later.

**This is what simulation *is*:**

- **[[control-theory/55-state-space-1|Control systems]]** — $\dot{x} = Ax + Bu$
- **[[robotics/09-dynamics|Robot dynamics]]** — $M\ddot{q} + C\dot{q} + g = \tau$
- **Orbital mechanics, molecular dynamics, chemical kinetics**
- **Circuit simulation** — SPICE is an ODE solver
- **Epidemic models, population dynamics**
- **Neural ODEs**, and the training dynamics of gradient flow

**Higher-order ODEs become first-order systems** by introducing variables:

$$\ddot{x} + c\dot{x} + kx = 0 \quad\Longrightarrow\quad \begin{cases}\dot{y}_1 = y_2\\ \dot{y}_2 = -cy_2 - ky_1\end{cases}$$

**Which is exactly the [[control-theory/55-state-space-1|state-space form]]** — same conversion, and every solver assumes it.

## Seeing a second-order ODE as a state
<!-- bite: 9ebe89f6-c705-48cf-97dc-3dad07b7ec94 -->

![x″ + 0.5x′ + 4x = 0 from x = 1 at rest as y₁ = x and y₂ = x′. Left: both against time, a decaying wobble. Right: the point (y₁, y₂) spirals in to (0, 0)](../../images/sweep-ode-system.svg)

$\ddot x + 0.5\dot x + 4x = 0$ from $x = 1$ at rest, rewritten with $y_1 = x$ and $y_2 = \dot x$: $\dot y_1 = y_2$, $\dot y_2 = -0.5y_2 - 4y_1$. On the left, both are plotted against time. On the right, the same solution is one point $(y_1, y_2)$ spiralling in to rest. That point is the state every solver steps forward.

## Euler's method
<!-- bite: 19bb60d5-6cc0-40e9-b8fe-757551929c33 -->

**The simplest thing that works, and the baseline everything is measured against.**

$$y_{n+1} = y_n + h\,f(t_n, y_n)$$

**Take the slope where you are and follow it for a step.**

**Local error $O(h^2)$ per step; global error $O(h)$** over a fixed interval — **first order.** Halving the step halves the error, which is poor.

**Don't use it in production**, but understand it: **every method here is a smarter version of "estimate the slope, take a step".**

**Backward (implicit) Euler:**

$$y_{n+1} = y_n + h\,f(t_{n+1}, y_{n+1})$$

**$y_{n+1}$ appears on both sides** — you must solve an equation each step, usually with [[mathematics/07-applied-and-computational/01-numerical-methods/04-root-finding-1|Newton's method]]. **Much more expensive per step, and unconditionally stable**, which turns out to matter enormously.

## Seeing Euler's two directions
<!-- bite: 7183bc05-952c-4ca9-979d-186ffe04a748 -->

![y′ = y, y(0) = 1, h = 0.25: forward Euler 1, 1.25, 1.5625, 1.953, 2.441 runs under eᵗ; backward Euler 1.333, 1.778, 2.370, 3.160 runs over; at t = 1 the true value is 2.718. Forward error 0.277 at h = 0.25, 0.152 at h = 0.125](../../images/sweep-ode-euler.svg)

$y' = y$ from $y = 1$ with $h = 0.25$. Forward Euler multiplies by $1 + h = 1.25$ each step and ends at $2.441$, under $e = 2.718$. Backward Euler solves $y_{n+1} = y_n + h\,y_{n+1}$, so it divides by $1 - h$, and ends at $3.160$, over. Halving $h$ takes forward Euler's error from $0.277$ to $0.152$, about half: first order.

## Runge–Kutta
<!-- bite: cdc8481a-d239-49b0-a6c0-7cfc9d3fb196 -->

**Evaluate the slope at several points within the step and combine.**

**RK4** — the classic, and the default for non-stiff problems:

$$\begin{aligned}
k_1 &= f(t_n, y_n)\\
k_2 &= f(t_n + h/2,\ y_n + hk_1/2)\\
k_3 &= f(t_n + h/2,\ y_n + hk_2/2)\\
k_4 &= f(t_n + h,\ y_n + hk_3)\\
y_{n+1} &= y_n + \tfrac{h}{6}(k_1 + 2k_2 + 2k_3 + k_4)
\end{aligned}$$

**Fourth-order: global error $O(h^4)$.**

> **Halving the step reduces error by 16×, at 2× the cost.** That's the trade that makes high-order methods win, and it's why RK4 has been the workhorse since 1901. **Four function evaluations per step for four orders of accuracy** — the sweet spot; above order 4 you need more evaluations than orders.

**The weights $(1,2,2,1)/6$ are Simpson's rule.** RK4 is [[mathematics/07-applied-and-computational/01-numerical-methods/11-numerical-integration/index|Simpson's quadrature]] applied to the integral form of the ODE — the connection is exact, not an analogy.

## Seeing RK4's four slopes
<!-- bite: 57c37f66-f57e-4e9e-ac88-9e55bd057311 -->

![One RK4 step on y′ = y from 1 with h = 0.5: slopes k₁ = 1 at the start, k₂ = 1.25 and k₃ = 1.3125 at the middle, k₄ = 1.65625 at the end; the weighted average lands at 1.6484 against the true 1.6487. Over [0, 1] at h = 0.1, Euler is off by 0.12 and RK4 by 2.1 × 10⁻⁶](../../images/sweep-ode-rk4.svg)

One step of $y' = y$ from $1$ with $h = 0.5$: $k_1 = 1$, $k_2 = 1 + 0.25 \cdot 1 = 1.25$, $k_3 = 1 + 0.25 \cdot 1.25 = 1.3125$, $k_4 = 1 + 0.5 \cdot 1.3125 = 1.65625$. Then $y_1 = 1 + \tfrac{0.5}{6}(1 + 2.5 + 2.625 + 1.65625) = 1.6484$, against $e^{0.5} = 1.6487$. Over $[0, 1]$ at $h = 0.1$: Euler is off by $0.12$, RK4 by $2.1 \times 10^{-6}$.

## Adaptive step size
<!-- bite: 118023d8-2b21-4f97-a4a6-50bcbe3f04ae -->

**What production solvers actually do.**

**Compute the step two ways at different orders, compare, and adjust:**

$$\text{err} = |y_{n+1}^{(p)} - y_{n+1}^{(p+1)}| \quad\Longrightarrow\quad h_{new} = h\left(\frac{\text{tol}}{\text{err}}\right)^{1/(p+1)}$$

**Embedded pairs** get the second estimate almost free by reusing the same $k_i$ with different weights:

- **RKF45** (Fehlberg) — the classic
- **Dormand–Prince (DOPRI5)** — **`ode45` in MATLAB, `RK45` in SciPy.** The default everywhere

> **Adaptive stepping is not an optimisation, it's a correctness feature.** A fixed step small enough for the fastest transient wastes enormous effort during the smooth parts; a step sized for the smooth parts misses the transient entirely. **Let the solver choose.**

**Always set both `rtol` and `atol`.** Relative tolerance handles large values, absolute handles components passing through zero — **a pure relative tolerance is meaningless when a state variable is 0.**

## Seeing the steps adapt
<!-- bite: 6fb15d8f-9f9c-4825-986a-9a6e2ebb238e -->

![y′ = 50e^(−200(t − 1)²): the solution is flat, rises sharply near t = 1, then is flat again. The solver took 444 steps, 429 of them between 0.8 and 1.2; the step size drops from 0.4 to about 0.0005 at the pulse and grows back](../../images/sweep-ode-adaptive.svg)

$y' = 50e^{-200(t-1)^2}$ is flat except for a sharp pulse at $t = 1$. An embedded first/second-order pair resizes $h$ with the formula above to keep each step's error under $10^{-4}$. It takes 444 steps, and 429 of them fall between $t = 0.8$ and $1.2$. $h$ shrinks from $0.4$ to $0.0005$ and grows back. A fixed $h$ of $0.0005$ would need 3,870 steps.

## Stiffness
<!-- bite: 836b1c12-c290-4221-8248-ef93a6b5a2c3 -->

**The concept that determines which solver you need**, and it's poorly explained almost everywhere.

> **A problem is stiff when it contains dynamics on very different timescales, and the fast ones have already died out but still force a tiny step size.**

**The classic example** — a chemical reaction where one species decays in microseconds and another in hours. **After the first microsecond the fast mode is gone**, but an explicit solver must keep taking microsecond steps or it goes unstable.

**The test:** look at the eigenvalues of the Jacobian $\partial f/\partial y$. **The stiffness ratio is $|\lambda_{max}|/|\lambda_{min}|$.** Above ~$10^3$, treat it as stiff. → [[mathematics/07-applied-and-computational/01-numerical-methods/06-eigenvalues-1|Eigenvalues 1]]

**Why explicit methods fail:**

**Explicit methods have a bounded stability region.** For Euler on $\dot y = \lambda y$, stability requires $|1 + h\lambda| < 1$ — so **$h < 2/|\lambda|$**, set by the *fastest* mode regardless of whether it's still active.

```text
 explicit: h limited by the FASTEST timescale
           → millions of steps for a slow simulation

 implicit: h limited by ACCURACY only
           → step at the timescale you care about
```

**Implicit methods are unconditionally stable** (A-stable) — backward Euler is stable for any $h$ on any decaying mode. **You pay a nonlinear solve per step and it's overwhelmingly worth it.**

**The stiff solvers:**

**BDF** (backward differentiation formulae) — multistep, implicit, orders 1–5. **LSODA, CVODE, `scipy`'s `BDF`.**

**Radau IIA** — implicit Runge–Kutta, order 5, **excellent for very stiff problems.**

**Rosenbrock** — linearly implicit; one linear solve per step rather than a full Newton iteration. **Cheaper, good for moderate stiffness.**

**LSODA switches automatically** between stiff and non-stiff modes by detecting stiffness at runtime — **`scipy.integrate.solve_ivp(method='LSODA')` is the right call when you don't know.**

> **The practical tell that you have a stiff problem:** your simulation is taking absurdly small steps, or blowing up, for a system you know is physically stable and slow. **Switch to an implicit method before you optimise anything else.**

## Structure-preserving methods
<!-- bite: c1abeeb1-7a50-49e5-9129-e359c13f0f2c -->

**Sometimes accuracy per step isn't what you want — you want a conserved quantity to stay conserved.**

**For Hamiltonian systems** (orbits, molecular dynamics, ideal pendulums), a general-purpose solver **drifts in energy** over long integrations. RK4 on a planetary orbit slowly spirals in or out — the *shape* of the solution decays even though each step is accurate.

**Symplectic integrators** preserve phase-space volume and keep energy bounded (oscillating around the true value) **for arbitrarily long integrations.**

**Velocity Verlet** is the standard, and it's remarkably simple:

```text
v(t + h/2) = v(t) + (h/2)·a(t)
x(t + h)   = x(t) + h·v(t + h/2)
a(t + h)   = f(x(t + h))
v(t + h)   = v(t + h/2) + (h/2)·a(t + h)
```

**Second-order, time-reversible, symplectic, and one force evaluation per step.**

> **This is why molecular dynamics and orbital mechanics use Verlet rather than RK4** despite RK4 being higher-order. **Long-term qualitative correctness beats short-term accuracy** when you're integrating for millions of steps. Game physics engines use it for the same reason.

**Note symplectic methods require a fixed step** — adaptive stepping destroys the symplectic property.

## Boundary value problems
<!-- bite: decbe471-d496-4cb3-9527-5995fb3681a5 -->

**Different problem: conditions at both ends rather than an initial state.**

$$y'' = f(x,y,y'), \qquad y(a)=\alpha,\ y(b)=\beta$$

**Beam deflection, steady-state heat, optimal control trajectories.**

**Shooting method** — guess $y'(a)$, integrate as an IVP, and root-find on the mismatch at $b$. **Simple, reuses your IVP solver**, and it can be unstable for sensitive problems.

**Finite differences / collocation** — discretise the whole domain and solve the resulting system simultaneously. **More robust**, and it's what `scipy.integrate.solve_bvp` does. → [[mathematics/07-applied-and-computational/01-numerical-methods/13-partial-differential-equations|PDEs]]

## Seeing the shooting method
<!-- bite: f2801792-e7bd-481a-a710-b2659cc89eec -->

![y″ = 6x, y(0) = 0, y(1) = 2: starting slope 0 ends at 1, slope 2 ends at 3, and the secant correction slope 1 ends exactly at 2, along y = x³ + x](../../images/sweep-ode-shooting.svg)

$y'' = 6x$ with $y(0) = 0$ and $y(1) = 2$. Guess $y'(0) = 0$, integrate, and you land at $1$, too low. Guess $2$ and you land at $3$, too high. One secant step on the miss gives $2 - (3 - 2)\cdot\tfrac{2 - 0}{3 - 1} = 1$, which lands exactly on $2$. The path is $y = x^3 + x$.

## Practical notes
<!-- bite: 83898ea7-31c7-413c-afba-66eeb5036b75 -->

**Use a library.** `scipy.integrate.solve_ivp`, SUNDIALS (CVODE/IDA), DifferentialEquations.jl. **They handle adaptivity, stiffness detection, event location and dense output** — all things you'd get subtly wrong.

**Default to `RK45`. Switch to `BDF` or `LSODA` when it crawls.** That single decision covers most cases.

**Set tolerances explicitly**, both relative and absolute. Defaults are often looser than you want.

**Non-dimensionalise.** A system mixing seconds and nanoseconds is stiff by construction; scaling can remove artificial stiffness entirely.

**Use event detection** rather than checking after each step — solvers can find the exact time a condition is met (a bounce, a threshold crossing) by root-finding on the dense output. `solve_ivp`'s `events` parameter.

**Verify with a conserved quantity.** Energy, momentum, mass. **If it drifts, your step is too large or your method is inappropriate** — and this is the cheapest correctness check available for a simulation.

**Check convergence.** Halve the tolerance; the answer should change by less than the tolerance. **If it doesn't, don't trust it.**

**Beware discontinuities.** A force that switches abruptly (contact, friction reversal, a control saturating) breaks the smoothness every high-order method assumes. **Detect the event, stop, restart** — don't integrate through it. This is a common source of mysterious inaccuracy in [[robotics/11-robot-control|robot simulation]].

**Next:** [[mathematics/07-applied-and-computational/01-numerical-methods/12a-euler-heun-and-rk4-by-hand|12a — Euler, Heun and Runge–Kutta 4 by Hand]]: the three one-step methods worked by hand on one problem.

---

## Related
<!-- bite: aca0c144-4fea-4ed4-b891-c4913e9eb9fe -->
- [[mathematics/07-applied-and-computational/01-numerical-methods/13-partial-differential-equations|PDEs]] — the same, with space as well as time
- [[control-theory/81-digital-control-1|Digital Control]] — discretisation from the control side
- [[robotics/09-dynamics|Robot Dynamics]] — what gets integrated
- [[mathematics/07-applied-and-computational/01-numerical-methods/12a-euler-heun-and-rk4-by-hand|Euler, Heun and RK4 by Hand]] — step tables and error orders worked by hand
- [[mathematics/07-applied-and-computational/01-numerical-methods/index|Numerical methods map]]

## About this lesson
<!-- bite: 56a20fb6-2d2a-4c83-9e44-990935c599b0 -->

**Level:** Intermediate → Advanced. **Covers:** Stepping a system forward in time, why RK4 is the default, and what stiffness is.
