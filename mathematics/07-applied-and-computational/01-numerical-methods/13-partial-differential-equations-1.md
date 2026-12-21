---
id: 2544a86d-4d2e-4d44-afad-53de2348cf97
---

# Partial Differential Equations 1: Classifying and Finite Differences

**A partial differential equation relates a quantity's rates of change in several directions at once, such as in space and in time; a computer solves one by laying a grid over space and replacing each derivative with differences between neighbouring grid values.**

## Before you start
<!-- bite: acbf48ba-4991-4bf0-9838-69d7bae9654b -->

[[mathematics/07-applied-and-computational/01-numerical-methods/12-ordinary-differential-equations-2|Ordinary Differential Equations 2]] explained stability limits and why implicit methods win on stiff problems; both come back here. [[mathematics/07-applied-and-computational/01-numerical-methods/07-finite-difference-operators|Finite Difference Operators]] gave you forward, backward and central differences. You should know what a partial derivative such as $u_{xx}$ means.

After this part you will be able to:

1. classify a second-order PDE as elliptic, parabolic or hyperbolic, and say what that means for solving it;
2. approximate $u_{xx}$ with the three-point formula and estimate its error;
3. take one explicit step of the heat equation by hand;
4. apply the CFL condition and work out what refining the grid costs;
5. take one backward Euler step of the heat equation and say why it stays stable.

## What solving a PDE numerically is
<!-- bite: 23431439-21d4-49a4-911a-36e0a867bc60 -->

How does a weather service predict tomorrow's temperature everywhere in Nigeria, when the air at each place is affected by the air around it?

It solves partial differential equations on a grid. The atmosphere is cut into boxes, each box gets a temperature, wind and pressure, and the equations say how each box changes from its neighbours. Then the whole grid steps forward in time.

| Where | The PDE | What the grid holds |
|---|---|---|
| Weather and climate | Navier–Stokes and heat transport | wind, pressure, temperature |
| Cooling a hot casting | heat equation $u_t = \alpha u_{xx}$ | temperature |
| Stress in a bridge | elasticity equations | displacement |
| A phone's antenna | Maxwell's equations | electric and magnetic field |
| A guitar string | wave equation $u_{tt} = c^2 u_{xx}$ | displacement |

## Think of it like this
<!-- bite: 3579bf74-6fbb-45c0-9856-8fcdfa52d7f1 -->

Picture a row of people standing in a line on a cold morning, each holding a cup of hot tea of a different temperature. Every minute, each person's tea warms or cools a little towards the average of their two neighbours' cups. Nobody looks at the whole line; each only watches the two beside them.

That is the explicit heat equation on a grid: each point updates from its neighbours. If the "minute" is too long, someone over-corrects, ending hotter than both neighbours, and the line breaks into a hot-cold-hot pattern that grows. That is the stability limit in this part.

Where the picture stops working: real heat flows continuously, while the grid only knows the line of cups. Anything happening between two cups, closer together than the grid spacing, the grid cannot see.

## Terms used in this part
<!-- bite: 8e4037b4-302d-4376-816a-fa2a62cffddc -->

1. **Partial differential equation (PDE)**: A PDE is an equation involving partial derivatives of an unknown function of more than one variable.
2. **Grid**: A grid is the set of points $x_i = i\,\Delta x$ (and times $t_n = n\,\Delta t$) where the solution is computed.
3. **Stencil**: A stencil is the pattern of neighbouring grid points one update uses.
4. **Elliptic, parabolic, hyperbolic**: These are the three classes of second-order PDE, describing equilibrium, diffusion and waves.
5. **Diffusion number**: The diffusion number is $r = \dfrac{\alpha\,\Delta t}{\Delta x^2}$, which sets the stability of the explicit heat equation.
6. **Courant number**: The Courant number is $C = \dfrac{c\,\Delta t}{\Delta x}$, the number of grid cells a wave crosses in one time step.
7. **CFL condition**: The CFL (Courant–Friedrichs–Lewy) condition is the limit on $\Delta t$ that keeps an explicit scheme stable.

## Classification decides everything
<!-- bite: 6d050e43-99b9-40a5-9289-d054e16b0283 -->

A second-order PDE $Au_{xx} + Bu_{xy} + Cu_{yy} + \dots = 0$ is classified by the discriminant $B^2 - 4AC$, and the class decides which methods work.

| Type | $B^2 - 4AC$ | Example | Behaviour |
|---|---|---|---|
| Elliptic | $< 0$ | Laplace, $u_{xx} + u_{yy} = 0$ | equilibrium: no time, every point affects every other |
| Parabolic | $= 0$ | heat, $u_t = \alpha u_{xx}$ | diffusion: smooths everything out |
| Hyperbolic | $> 0$ | wave, $u_{tt} = c^2 u_{xx}$ | propagation at finite speed: sharp features survive |

What follows in practice:

1. **Elliptic**: there is no time to march in. Solve one big linear system for the whole domain at once ([[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-2|Linear Systems 2]]).
2. **Parabolic**: march in time; diffusion smooths everything, so solutions are well behaved. Implicit methods pay off, because diffusion is stiff.
3. **Hyperbolic**: march in time; shocks and jumps survive and can even form on their own, so schemes need care to avoid false wiggles.

> **Navier–Stokes is mixed**: the viscous term is parabolic, the flow term hyperbolic, and the pressure equation elliptic. That is most of why fluid simulation is hard ([[continuum-mechanics/11-viscous-fluids-and-navier-stokes|Navier–Stokes]]).

## Worked example 1: classifying three PDEs
<!-- bite: 8e053817-93ad-40b2-979a-91ef33d4d01c -->

Classify $u_{xx} + 4u_{xy} + 3u_{yy} = 0$, $2u_{xx} + 2u_{xy} + u_{yy} = 0$ and $u_{xx} + 2u_{xy} + u_{yy} = 0$.

What we know: the coefficients $A$, $B$, $C$ of each. What we want: $B^2 - 4AC = ?$ and the class.

$$\begin{aligned}
\text{first}: \quad A, B, C &= 1, 4, 3 \\
B^2 - 4AC &= 16 - 4 \times 1 \times 3 = 16 - 12 = 4 > 0 &&\text{hyperbolic} \\
\text{second}: \quad A, B, C &= 2, 2, 1 \\
B^2 - 4AC &= 4 - 4 \times 2 \times 1 = 4 - 8 = -4 < 0 &&\text{elliptic} \\
\text{third}: \quad A, B, C &= 1, 2, 1 \\
B^2 - 4AC &= 4 - 4 \times 1 \times 1 = 0 &&\text{parabolic}
\end{aligned}$$

So the first needs a time-marching scheme that respects wave speeds, the second needs one linear solve for the whole domain, and the third behaves like diffusion.

## Finite differences
<!-- bite: d4e554a2-22d7-4c8d-aeb3-8947324a813d -->

Finite differences replace each derivative with a difference quotient on the grid. The second derivative uses three neighbouring points:

$$u_{xx} \approx \frac{u_{i+1} - 2u_i + u_{i-1}}{\Delta x^2}, \qquad \text{error} \approx \frac{\Delta x^2}{12}u_{xxxx}.$$

Put that into the heat equation $u_t = \alpha u_{xx}$, with a forward step in time, and every point updates from its two neighbours:

$$u_i^{n+1} = u_i^n + r\left(u_{i+1}^n - 2u_i^n + u_{i-1}^n\right), \qquad r = \frac{\alpha\,\Delta t}{\Delta x^2}.$$

In words: the new value is the old value plus $r$ times how much the neighbours' average sits above it. Heat flows from hotter neighbours in.

Finite differences are simple to write and easy to reason about, but they need a structured grid, which means simple shapes.

## Worked example 2: the three-point second derivative
<!-- bite: b9c40bcf-d1ff-499f-a1d6-f4cff6de72c2 -->

Estimate $u_{xx}$ for $u = e^x$ at $x = 0$ with $\Delta x = 0.1$. The exact value is $e^0 = 1$.

What we know: $u = e^x$, $x = 0$, $\Delta x = 0.1$. What we want: the estimate $= ?$ and its error.

$$\begin{aligned}
u_{i+1} &= e^{0.1} = 1.105171 \\
u_i &= e^{0} = 1 \\
u_{i-1} &= e^{-0.1} = 0.904837 \\
u_{i+1} - 2u_i + u_{i-1} &= 1.105171 - 2 + 0.904837 = 0.010008 \\
u_{xx} &\approx \frac{0.010008}{0.1^2} = \frac{0.010008}{0.01} = 1.000834 \\
\text{error} &= 1.000834 - 1 = 0.000834 \\
\frac{\Delta x^2}{12}u_{xxxx} &= \frac{0.01}{12} \times 1 = 0.000833 &&\text{the predicted error}
\end{aligned}$$

The error formula predicts the actual error almost exactly. Halving $\Delta x$ would cut it to a quarter.

## Seeing the stencil
<!-- bite: 264bb468-bd37-48da-8bd3-b9ca275a0e48 -->

![Left: the second derivative of sin x at 1 from three points 0.5 apart with weights 1, −2, 1 gives −0.824 against −0.841. Right: one explicit heat step, old values 0.2, 1.0, 0.4 with weights r, 1 − 2r, r and r = 0.25 give the new value 0.65](../../images/sweep-pde-stencil.svg)

Left: $u_{xx}$ for $u = \sin x$ at $x = 1$ with $\Delta x = 0.5$ is $\frac{\sin 1.5 - 2\sin 1 + \sin 0.5}{0.25} = -0.824$, against the true $-\sin 1 = -0.841$. Right: the heat update with $r = 0.25$ and old values $0.2, 1.0, 0.4$ gives $1.0 + 0.25\,(0.4 - 2 + 0.2) = 0.65$.

## Worked example 3: one explicit heat step
<!-- bite: b28e1c22-0795-4216-b548-8c2070d1a018 -->

A rod has five grid points with temperatures $0, 0.5, 1, 0.5, 0$, and its ends are held at $0$. Take one explicit step with $r = 0.25$.

What we know: $u^n = (0, 0.5, 1, 0.5, 0)$, $r = 0.25$, ends fixed. What we want: $u^{n+1} = ?$

$$\begin{aligned}
u_1^{n+1} &= 0.5 + 0.25\,(1 - 2 \times 0.5 + 0) = 0.5 + 0.25 \times 0 = 0.5 \\
u_2^{n+1} &= 1 + 0.25\,(0.5 - 2 \times 1 + 0.5) = 1 + 0.25 \times (-1) = 0.75 \\
u_3^{n+1} &= 0.5 + 0.25\,(0 - 2 \times 0.5 + 1) = 0.5 + 0.25 \times 0 = 0.5
\end{aligned}$$

So $u^{n+1} = (0, 0.5, 0.75, 0.5, 0)$. The peak sank by $0.25$; the points beside it lie exactly on the straight line between their neighbours, so they did not change this step. The heat lost, $0.25$, went out through the cold ends.

![One explicit heat step with r = 0.25 on a five-point rod: before 0, 0.5, 1, 0.5, 0 (dashed), after 0, 0.5, 0.75, 0.5, 0; the peak drops from 1 to 0.75](../../images/sweep-pde-heat-step.svg)

## The CFL condition
<!-- bite: 4ac3cc76-3af7-4dce-9676-c4a2967ec7c5 -->

Explicit time stepping has a stability limit, and it is the most important practical fact about solving PDEs.

$$\text{heat:}\quad r = \frac{\alpha\,\Delta t}{\Delta x^2} \le \frac12, \qquad \text{waves and advection:}\quad C = \frac{c\,\Delta t}{\Delta x} \le 1.$$

> **The physical reading: information must not travel more than one grid cell per time step.** If it does, the scheme cannot see where the information came from, and the solution blows up, not gradually but exponentially.

**The heat equation's $\Delta x^2$ is brutal.** Halving the grid spacing forces a quarter of the time step. This is the [[mathematics/07-applied-and-computational/01-numerical-methods/12-ordinary-differential-equations-2|stiffness]] problem again, and it is why implicit methods dominate diffusion.

## Seeing the CFL limit
<!-- bite: 78d190f4-82fc-4a8b-81ca-9b135f6536e6 -->

![Explicit heat equation on 21 points from a tent shape. At r = 0.4 the tent smooths, peak 0.77 after 10 steps and 0.50 after 50. At r = 0.6 a saw-tooth grows, largest value 19.5 after 25 steps and 60,730 after 50](../../images/sweep-pde-cfl.svg)

The same update on a rod of 21 points, starting from a tent. At $r = 0.4$, inside the $\tfrac12$ limit, the tent smooths and sinks: its peak goes $1 \to 0.77 \to 0.50$ over 50 steps. At $r = 0.6$, just over, a saw-tooth grows: the largest value is $19.5$ after 25 steps and $60{,}730$ after 50.

## Worked example 4: what refining the grid costs
<!-- bite: 8891f8cd-9bef-4f84-8a1b-eed99f75c01e -->

A 1 m rod has $\alpha = 10^{-4}$ m²/s. You simulate 100 s with the explicit scheme, first with $\Delta x = 0.01$ m, then with $\Delta x = 0.005$ m. Find the largest stable $\Delta t$ and the work each time.

What we know: $\alpha = 10^{-4}$, $r \le \frac12$, run time $100$ s, rod $1$ m. What we want: $\Delta t_{\max} = ?$ and the work.

Rearrange $r = \frac{\alpha\,\Delta t}{\Delta x^2} \le \frac12$ for $\Delta t$:

$$\begin{aligned}
\Delta t_{\max} &= \frac{\Delta x^2}{2\alpha} \\
\Delta x = 0.01: \quad \Delta t_{\max} &= \frac{0.0001}{2 \times 10^{-4}} = 0.5 \text{ s} \\
\text{steps} &= \frac{100}{0.5} = 200, \quad \text{points} = \frac{1}{0.01} = 100 \\
\text{work} &= 200 \times 100 = 20{,}000 \text{ updates} \\
\Delta x = 0.005: \quad \Delta t_{\max} &= \frac{0.000025}{2 \times 10^{-4}} = 0.125 \text{ s} \\
\text{steps} &= \frac{100}{0.125} = 800, \quad \text{points} = \frac{1}{0.005} = 200 \\
\text{work} &= 800 \times 200 = 160{,}000 \text{ updates}
\end{aligned}$$

Halving $\Delta x$ made the job $8$ times bigger: twice the points and four times the steps. In 3D it would be $2^3 \times 4 = 32$ times.

## Implicit schemes and Crank–Nicolson
<!-- bite: 05ff51b1-b09e-4a2d-8e65-09c637d52ebc -->

Implicit schemes remove the limit. **Backward Euler in time** evaluates the right-hand side at the new time:

$$u_i^{n+1} - r\left(u_{i+1}^{n+1} - 2u_i^{n+1} + u_{i-1}^{n+1}\right) = u_i^n,$$

which rearranges to $(1 + 2r)\,u_i^{n+1} - r\,u_{i-1}^{n+1} - r\,u_{i+1}^{n+1} = u_i^n$. Every point's new value depends on its neighbours' new values, so each step solves a tridiagonal linear system ($O(n)$ work, as in [[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-1|Linear Systems 1]]). In return it is stable for any $\Delta t$, and the step can be as large as accuracy allows.

**Crank–Nicolson** averages the forward and backward steps. It is second order in time and unconditionally stable, the standard choice for diffusion. Its one flaw: with very large steps and sharp starting data it can produce slowly dying wiggles, because it is only A-stable, not L-stable. [[mathematics/07-applied-and-computational/01-numerical-methods/13a-finite-differences-for-pdes-by-hand|Finite Differences for PDEs by Hand]] works a Crank–Nicolson step.

## Worked example 5: one backward Euler step at r = 1
<!-- bite: 62096fbe-1e76-453f-b252-ae3a3b7e83f7 -->

Take the rod of worked example 3, $(0, 0.5, 1, 0.5, 0)$ with ends at $0$, and step it with $r = 1$, twice the explicit limit: first explicitly, then by backward Euler.

What we know: $u^n$, $r = 1$. What we want: both $u^{n+1} = ?$

Explicit:

$$\begin{aligned}
u_1 &= 0.5 + 1 \times (1 - 1 + 0) = 0.5 \\
u_2 &= 1 + 1 \times (0.5 - 2 + 0.5) = 0 \\
u_3 &= 0.5 + 1 \times (0 - 1 + 1) = 0.5
\end{aligned}$$

The peak became a dip: the first step of a growing saw-tooth.

Backward Euler, $(1 + 2r)u_i - r\,u_{i-1} - r\,u_{i+1} = u_i^n$ with $r = 1$; by symmetry $u_3 = u_1$:

$$\begin{aligned}
3u_1 - u_2 &= 0.5 &&\text{node 1 } (u_0 = 0) \\
-u_1 + 3u_2 - u_3 &= 1 \;\Rightarrow\; -2u_1 + 3u_2 = 1 &&\text{node 2} \\
u_2 &= 3u_1 - 0.5 &&\text{from node 1} \\
-2u_1 + 3(3u_1 - 0.5) &= 1 \\
7u_1 - 1.5 &= 1 \;\Rightarrow\; u_1 = \frac{2.5}{7} = 0.357143 \\
u_2 &= 3 \times 0.357143 - 0.5 = 0.571429
\end{aligned}$$

So backward Euler gives $(0, 0.357, 0.571, 0.357, 0)$: a smooth, lower hump, the way heat really spreads, at a step the explicit scheme cannot survive.

![One heat step at r = 1 from 0, 0.5, 1, 0.5, 0: explicit gives 0, 0.5, 0, 0.5, 0, the peak turned into a dip; backward Euler gives 0, 0.357, 0.571, 0.357, 0, a smooth lower hump](../../images/sweep-pde-implicit.svg)

## Common pitfalls with finite differences
<!-- bite: 29badee7-e672-4730-a353-6602c52ca9a9 -->

1. **Ignoring the CFL limit.** Instability that looks like "the physics blew up" is usually a violated CFL condition. Check $r$ or $C$ before anything else.
2. **Refining only $\Delta x$ in an explicit heat code.** The time step must shrink with $\Delta x^2$, or the run blows up.
3. **Using an explicit scheme for slow diffusion.** It is stiff; backward Euler or Crank–Nicolson let you step at the speed you care about.
4. **Treating every PDE the same way.** Elliptic problems have no time to march in; hyperbolic ones keep sharp features that need special schemes.
5. **Starting in 3D.** Debug the method on a 1D problem you can check by hand first.

## Check your understanding
<!-- bite: bb4f048e-7640-40fb-8698-7debc6d17339 -->

Try each one before you open the answer.

1. <!-- q: mcq id="e8f1c49c" -->
   Laplace's equation $u_{xx} + u_{yy} = 0$ describes a steady temperature in a plate. How is it solved numerically?

   - [ ] By marching forward in time with an explicit scheme
   - [x] By solving one large linear system for every grid point at once
   - [ ] By shooting from one edge
   - [ ] It cannot be solved on a grid

   <details><summary>Answer</summary>

   By one large linear system. It is elliptic: there is no time to march in, and every point depends on every other, so all the grid values are found together.

   </details>

2. <!-- q: mcq id="13a6ad32" -->
   An explicit heat simulation is stable with $\Delta x = 0.02$ and $\Delta t = 0.1$. You change to $\Delta x = 0.01$. What is the largest time step that is still sure to be stable?

   - [ ] 0.1
   - [ ] 0.05
   - [x] 0.025
   - [ ] 0.0125

   <details><summary>Answer</summary>

   $0.025$. The limit $\Delta t \le \Delta x^2/(2\alpha)$ scales with $\Delta x^2$, so halving $\Delta x$ quarters the allowed step: $0.1 / 4 = 0.025$.

   </details>

3. <!-- q: mcq id="a3fd4bc3" -->
   What does the CFL condition $c\,\Delta t/\Delta x \le 1$ say in words?

   - [ ] The grid must have at least one point per wavelength
   - [x] In one time step, information must not travel further than one grid cell
   - [ ] The time step must be smaller than the grid spacing
   - [ ] The wave speed must be less than 1

   <details><summary>Answer</summary>

   In one time step, information must not travel further than one grid cell, or the scheme cannot see where it came from.

   </details>

4. <!-- q: mcq id="8e540e5d" -->
   Why is backward Euler worth a linear solve every step for the heat equation?

   - [ ] It is fourth order in time
   - [ ] It needs no grid
   - [x] It is stable for any time step, so the step is set by accuracy, not by the grid spacing squared
   - [ ] It conserves energy exactly

   <details><summary>Answer</summary>

   It is stable for any $\Delta t$. The solve is a cheap tridiagonal system, and the step no longer has to shrink with $\Delta x^2$.

   </details>

## Check your understanding: worked problems
<!-- bite: d94e5bae-8788-4a9d-886e-5a837d6df8f1 -->

1. <!-- q: exact id="f47ebc4b" answer="-32" tolerance="0.001" -->
   For $3u_{xx} + 2u_{xy} + 3u_{yy} = 0$, what is $B^2 - 4AC$? (Then say which class it is.)

   <details><summary>Answer</summary>

   What we know: $A = 3$, $B = 2$, $C = 3$. What we want: $B^2 - 4AC = ?$

   $$B^2 - 4AC = 4 - 4 \times 3 \times 3 = 4 - 36 = -32$$

   So $B^2 - 4AC = -32$. Negative, so elliptic.

   </details>

2. <!-- q: exact id="71528167" answer="0.65" tolerance="0.0001" -->
   A grid point has temperature $0.8$, and its neighbours have $0.4$ and $0.6$. Take one explicit heat step with $r = 0.25$. What is the new temperature?

   <details><summary>Answer</summary>

   What we know: $u_{i-1}, u_i, u_{i+1} = 0.4, 0.8, 0.6$; $r = 0.25$. What we want: $u_i^{n+1} = ?$

   $$\begin{aligned}
   u_{i+1} - 2u_i + u_{i-1} &= 0.6 - 1.6 + 0.4 = -0.6 \\
   u_i^{n+1} &= 0.8 + 0.25 \times (-0.6) = 0.8 - 0.15 = 0.65
   \end{aligned}$$

   So the new temperature is $0.65$.

   </details>

3. <!-- q: exact id="e41afbc3" answer="4" tolerance="0.0001" -->
   For the heat equation with $\alpha = 0.5$ and $\Delta x = 2$, what is the largest stable explicit time step?

   <details><summary>Answer</summary>

   What we know: $\alpha = 0.5$, $\Delta x = 2$, $r \le \frac12$. What we want: $\Delta t_{\max} = ?$

   $$\Delta t_{\max} = \frac{\Delta x^2}{2\alpha} = \frac{4}{2 \times 0.5} = \frac{4}{1} = 4$$

   So $\Delta t_{\max} = 4$.

   </details>

## Before moving on
<!-- bite: 825625e4-866c-4d7e-973d-2ad81db8e3b0 -->

You can classify a second-order PDE and say what each class needs, approximate $u_{xx}$ and predict its error, take explicit and backward Euler heat steps by hand, and use the CFL condition to find the time step and the cost of refining. Finite differences need simple shapes and do not guarantee conservation. The next part covers finite volumes, which conserve exactly, finite elements, which handle any shape, and how to check that a PDE solution is right.

**Next:** [[mathematics/07-applied-and-computational/01-numerical-methods/13-partial-differential-equations-2|13 — Partial Differential Equations 2: Finite Volumes, Finite Elements and Checking]]: conservation, the weak form, boundary conditions and manufactured solutions.

---

## Related
<!-- bite: 43096497-a288-4f5a-9e5d-1ad5a92fb77c -->

- [[mathematics/07-applied-and-computational/01-numerical-methods/13a-finite-differences-for-pdes-by-hand|Finite Differences for PDEs by Hand]]: explicit and Crank–Nicolson steps worked by hand
- [[mathematics/07-applied-and-computational/01-numerical-methods/12-ordinary-differential-equations-2|Ordinary Differential Equations 2]]: stiffness, which diffusion has
- [[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-2|Linear Systems 2]]: the large sparse solves these produce
- [[mathematics/07-applied-and-computational/01-numerical-methods/index|Numerical methods map]]

## About this lesson
<!-- bite: 9f8f5f09-7aef-4763-95f2-7b99e0ed5858 -->

**Level:** Advanced. **Covers:** classifying second-order PDEs, the three-point second difference, the explicit heat scheme, the CFL condition and its cost, backward Euler and Crank–Nicolson in space and time. Part 1 of 2 on partial differential equations. **Sources:** LeVeque, *Finite Difference Methods for Ordinary and Partial Differential Equations*; Morton and Mayers, *Numerical Solution of Partial Differential Equations*. Every number in the pictures is computed and checked by `scripts/diagrams/maths_sweep7.py`.
