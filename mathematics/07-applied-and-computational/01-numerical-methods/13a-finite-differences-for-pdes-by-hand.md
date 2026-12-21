---
id: ad15deda-316b-404b-aba3-83b93b2319ef
---

# Finite Differences for PDEs by Hand

**Finite differences for PDEs replace the derivatives in a partial differential equation with differences on a grid of points in space and time, turning it into arithmetic you can march step by step.**

## Before you start
<!-- bite: cdd1a2f2-955d-453a-a847-5dc4fc53c8b8 -->

You should have worked through [[mathematics/07-applied-and-computational/01-numerical-methods/07-finite-difference-operators|07 — Finite Difference Operators]] (the forward and central formulas and their errors) and [[mathematics/07-applied-and-computational/01-numerical-methods/05a-elimination-and-iterative-solvers|05a]] (for solving the small systems Crank–Nicolson gives).

After this lesson you will be able to:

1. classify $a u_{xx} + b u_{xy} + c u_{yy} + \dots = 0$ with $b^2 - 4ac$;
2. name Dirichlet, Neumann and Robin boundary conditions;
3. march the explicit (FTCS) scheme for the heat equation and test $r \le \tfrac12$;
4. compute Courant, diffusion and Peclet numbers and judge a grid with them;
5. set up and solve one Crank–Nicolson step.

## What a PDE's type tells you
<!-- bite: 07a48821-bb14-4680-818e-071a0913ddc9 -->

[[mathematics/07-applied-and-computational/01-numerical-methods/13-partial-differential-equations-1|Partial Differential Equations 1]] and [[mathematics/07-applied-and-computational/01-numerical-methods/13-partial-differential-equations-2|2]] surveyed the field. Before you choose a grid scheme, what sort of equation is it? A second-order PDE is one of three types, and the type decides how it behaves.

For $a u_{xx} + b u_{xy} + c u_{yy} + (\text{lower-order terms}) = 0$:

| $b^2 - 4ac$ | type | example | behaviour |
|---|---|---|---|
| $< 0$ | elliptic | Laplace $u_{xx} + u_{yy} = 0$, Poisson | steady state (equilibrium) set by the boundary |
| $= 0$ | parabolic | heat $u_t = \alpha u_{xx}$ | marches in time, smooths out |
| $> 0$ | hyperbolic | wave $u_{tt} = c^2 u_{xx}$ | carries waves at finite speed |

**Worked example 1.** $u_{xx} + 4u_{xy} + 3u_{yy} = 0$: $16 - 12 = 4 > 0$, **hyperbolic**. $u_{xx} + 2u_{xy} + u_{yy} = 0$: $4 - 4 = 0$, **parabolic**. $u_{xx} + u_{xy} + u_{yy} = 0$: $1 - 4 = -3 < 0$, **elliptic**. If $a$, $b$, $c$ depend on $x$ and $y$, the type can change from region to region (for $x u_{xx} + u_{yy} = 0$ it is elliptic for $x > 0$ and hyperbolic for $x < 0$).

## Seeing the three types
<!-- bite: c5cfc380-b3aa-4785-808a-ece5d394fb35 -->

![Three boxes: elliptic when b squared − 4ac is below zero, with Laplace's equation, for steady states; parabolic when it equals zero, with the heat equation, which marches in time and smooths out; hyperbolic when it is above zero, with the wave equation, which carries waves at finite speed.](../../images/geg412-12a-classify.svg)

## Boundary and initial conditions
<!-- bite: b72a0b88-0e15-48bf-8dae-b182a5d9a90a -->

A time-marching problem such as $u_t = \alpha u_{xx}$ on $0 \le x \le L$ needs an **initial condition** $u(x, 0)$ and a condition at each end:

- **Dirichlet:** the value is given, e.g. $u(0, t) = 0$ (an end held in ice).
- **Neumann:** the normal derivative is given, e.g. $u_x(L, t) = 0$ (an insulated end, zero flux).
- **Robin (mixed):** a combination, e.g. $u_x = -\beta u$ (heat lost by convection). In a finite-difference scheme, derivative conditions use a central difference and a **fictitious node** outside the domain.

**Non-dimensionalising** ($x' = x/L$, $t' = \alpha t/L^2$, $u' = u/u_0$) turns any such problem into $u_t = u_{xx}$ on $0 \le x \le 1$, which is why textbook examples look so tidy.

## Think of it like this
<!-- bite: 6f6ebe79-aadb-4ec4-b35d-c6f0b715c32e -->

Think of a row of people on a cold night, each warming the neighbours either side. Every minute, each person's temperature moves part of the way towards the average of the two beside them. That is the explicit scheme: one new value from three old ones. If the minute is too long, people overshoot: the cold one ends up hotter than both neighbours, and the next minute colder, and the row starts to swing. That swing is what happens when $r > \tfrac12$.

Where it stops matching: real heat flows all the time, but the grid updates only at ticks of $k$; that gap is the source of both the error and the stability limit.

## The explicit scheme (FTCS)
<!-- bite: a665f578-7e5f-46c9-8341-15d7d51d31fd -->

Lay a grid $x_i = ih$, $t_j = jk$ and write $u_{i,j} \approx u(x_i, t_j)$. Use a **forward** difference in time and a **central** difference in space (FTCS):

$\dfrac{u_{i,j+1} - u_{i,j}}{k} = \alpha\,\dfrac{u_{i-1,j} - 2u_{i,j} + u_{i+1,j}}{h^2}$,

so with the **diffusion number** $r = \alpha k/h^2$:

$u_{i,j+1} = r\,u_{i-1,j} + (1 - 2r)\,u_{i,j} + r\,u_{i+1,j}$.

Three known values on level $j$ give one new value on level $j + 1$: no equations to solve. The truncation error is $O(k) + O(h^2)$. **Stability:** the scheme is stable only if $r \le \tfrac12$; otherwise the middle weight $1 - 2r$ is negative and errors flip sign and grow each step.

## Seeing the computational molecules
<!-- bite: 5e163eec-b021-43d6-b928-95205eb48d1d -->

![Two computational molecules. Explicit FTCS: three known points at i − 1, i, i + 1 on level j feed one unknown point at i on level j + 1, with weights r, 1 − 2r, r. Crank–Nicolson: three unknown points on level j + 1 are linked to three known points on level j, with weights −r, 2 + 2r, −r on the new level and r, 2 − 2r, r on the old.](../../images/geg412-12a-stencils.svg)

## Worked example 2: marching the heat equation
<!-- bite: 635cecaf-e951-47d6-afdd-c78d556d718a -->

**Formula.** $u_{i,j+1} = r u_{i-1,j} + (1 - 2r)u_{i,j} + r u_{i+1,j}$.

**What we know:** $u_t = u_{xx}$, $u(x, 0) = \sin \pi x$, $u(0, t) = u(1, t) = 0$; $h = 0.25$, $k = 0.02$. The exact solution is $e^{-\pi^2 t}\sin \pi x$. **What we want:** $u$ at $t = 0.02$ and 0.04.

**Put in the values.** $r = 0.02/0.0625 = 0.32 \le \tfrac12$: stable. Weights $0.32, 0.36, 0.32$. Start: $u_{1,0} = u_{3,0} = 0.7071$, $u_{2,0} = 1$. By symmetry $u_1 = u_3$.

- $t = 0.02$: $u_1 = 0.32(0) + 0.36(0.7071) + 0.32(1) = \mathbf{0.5746}$; $u_2 = 0.32(0.7071) + 0.36(1) + 0.32(0.7071) = \mathbf{0.8125}$.
- $t = 0.04$: $u_1 = 0.36(0.5746) + 0.32(0.8125) = \mathbf{0.4669}$; $u_2 = 0.64(0.5746) + 0.36(0.8125) = \mathbf{0.6602}$.

Exact: 0.5804 and 0.8209, then 0.4765 and 0.6738. The scheme is within 0.014 on this very coarse grid.

## Worked example 3: breaking the stability limit
<!-- bite: de0d9dba-1e99-47a5-860c-54be611ce650 -->

**Formula.** The same scheme; stable only for $r \le \tfrac12$.

**What we know:** $u_t = u_{xx}$ on $h = 0.1$, starting from the hat $u(x, 0) = 2x$ for $x \le \tfrac12$, $2(1 - x)$ after, ends at 0. **What we want:** the centre value $u(0.5)$ over six steps with $r = 0.4$ and $r = 0.6$.

**Put in the values.** First step at the centre with $r = 0.6$: $0.6(0.8) + (1 - 1.2)(1) + 0.6(0.8) = 0.76$. Continuing:

| step | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| $r = 0.4$ | 1 | 0.84 | 0.808 | 0.7504 | 0.7184 | 0.6813 | 0.6526 |
| $r = 0.6$ | 1 | 0.76 | 0.808 | 0.6256 | 0.7312 | 0.5027 | 0.7032 |

With $r = 0.4$ the peak decays smoothly. With $r = 0.6$ it zig-zags with growing swings: the start of instability, which soon gives nonsense.

## Seeing worked example 3
<!-- bite: 166a3912-3e01-4ca0-baca-e8528f4732b2 -->

![The centre value over six explicit steps. With r = 0.4 it falls smoothly from 1 to 0.65. With r = 0.6 it zig-zags 1, 0.76, 0.81, 0.63, 0.73, 0.50, 0.70, the swings growing.](../../images/geg412-12a-stability.svg)

## Advection–diffusion and the dimensionless numbers
<!-- bite: b700f54c-44a0-40f1-9a9e-108e8c0693cf -->

For $u_t + v u_x = D u_{xx}$ (a pollutant carried by a stream at speed $v$ while it spreads with diffusivity $D$), three numbers judge a grid:

- **Courant number** $C = v k/h$: cells the flow crosses per step. Need $C \le 1$, so the numerical scheme can "see" where information comes from (tracking).
- **Diffusion number** $r = D k/h^2$: need $r \le \tfrac12$ for the explicit scheme (containment).
- **Cell Peclet number** $Pe = v h/D$: advection against diffusion across one cell. With central differences for $u_x$, need $Pe \le 2$ or the solution wiggles; otherwise use **upwind** differences, $u_x \approx (u_i - u_{i-1})/h$ for $v > 0$.

A reaction term $-\kappa u$ adds a **reaction number** $\kappa k$, which should also be small. For two coupled species, each species and equation has its own Courant number, and equal Courant numbers keep the scheme fair between them.

## Worked example 4: judging three grids
<!-- bite: 2edbd591-7eed-4793-b0bc-734f289b5233 -->

**Formula.** $C = vk/h$, $r = Dk/h^2$, $Pe = vh/D$.

**What we know:** $v = 0.5$, $D = 0.01$. **What we want:** to judge three grids, then take one step on grid A with upwind advection.

**Put in the values.**

| grid | $h$ | $k$ | $C$ | $r$ | $Pe$ |
|---|---|---|---|---|---|
| A | 0.05 | 0.04 | 0.4 | 0.16 | 2.5 |
| B | 0.02 | 0.04 | 1.0 | 1.0 | 1.0 |
| C | 0.02 | 0.02 | 0.5 | 0.5 | 1.0 |

A is stable but $Pe > 2$, so use upwind advection. B breaks $r \le \tfrac12$. C passes all three. On grid A, with $u_i^{\text{new}} = u_i - C(u_i - u_{i-1}) + r(u_{i+1} - 2u_i + u_{i-1})$ and the profile $u = 0, 0.2, 0.6, 1.0, 0.6, 0.2, 0$ at nodes 0 to 6: $u_3 = 1 - 0.4(1.0 - 0.6) + 0.16(0.6 - 2 + 0.6) = 1 - 0.16 - 0.128 = 0.712$, and $u_4 = 0.6 - 0.4(0.6 - 1.0) + 0.16(0.2 - 1.2 + 1.0) = 0.6 + 0.16 + 0 = 0.76$. The peak drops and moves downstream.

## Seeing worked example 4
<!-- bite: 3848b58c-1b35-4992-ac50-27bdd99b606f -->

![A table of the three grids with v = 0.5 and D = 0.01. Grid A (h = 0.05, k = 0.04): C = 0.4, r = 0.16, Pe = 2.5, so stable but central advection wiggles. Grid B (h = 0.02, k = 0.04): C = 1, r = 1, Pe = 1, unstable because r is above one half. Grid C (h = 0.02, k = 0.02): C = 0.5, r = 0.5, Pe = 1, all three pass.](../../images/geg412-12a-numbers.svg)

## Crank–Nicolson
<!-- bite: 89d50ad3-4cd7-456d-8b84-3f1cb9d94570 -->

Average the space difference over the old and new time levels (central in time, $O(k^2) + O(h^2)$):

$-r\,u_{i-1,j+1} + (2 + 2r)\,u_{i,j+1} - r\,u_{i+1,j+1} = r\,u_{i-1,j} + (2 - 2r)\,u_{i,j} + r\,u_{i+1,j}$.

Every interior node gives one such equation, so each time level is a **tridiagonal system** (solve by elimination; the Thomas algorithm is elimination specialised to three diagonals). In return the scheme is **unconditionally stable**: any $r$ works, so larger time steps are allowed. Very large $r$ can still give slowly decaying wiggles near sharp corners.

## Worked example 5: one Crank–Nicolson step
<!-- bite: 8f3070b4-cc5b-4f97-9930-92a5a68fc66a -->

**Formula.** As above.

**What we know:** the problem of worked example 2 ($h = 0.25$) with a much bigger step $k = 0.0625$, so $r = 1$ (FTCS would be unstable). **What we want:** $u$ at $t = 0.0625$.

**Put in the values.** With $r = 1$ the equations are $-u_{i-1}' + 4u_i' - u_{i+1}' = u_{i-1} + 0 \cdot u_i + u_{i+1}$. Using $u_0' = u_4' = 0$ and symmetry $u_3' = u_1'$:

- $i = 1$: $4u_1' - u_2' = 0 + 1 = 1$
- $i = 2$: $-2u_1' + 4u_2' = 0.7071 + 0.7071 = 1.4142$

From the first, $u_2' = 4u_1' - 1$; substituting, $14u_1' = 5.4142$, so $u_1' = \mathbf{0.3867}$ and $u_2' = \mathbf{0.5469}$. Exact: 0.3816 and 0.5396. A second step gives 0.2115 and 0.2991 (exact 0.2059 and 0.2912).

## Seeing worked examples 2 and 5
<!-- bite: 9ba54414-3d1f-424e-bb5d-b1d1b5cf5780 -->

![Temperature profiles in the rod with u(x, 0) = sin πx. The explicit scheme with r = 0.32 gives centre values 0.8125 at t = 0.02 and 0.6602 at t = 0.04, close to the exact 0.8209 and 0.6738. Crank–Nicolson with r = 1 gives 0.5469 at t = 0.0625, against the exact 0.5396.](../../images/geg412-12a-heat.svg)

## Your turn: the largest stable step
<!-- bite: 7ebfa04a-db94-4a7a-89dc-e31386dd878e -->

A steel rod has $\alpha = 1.0 \times 10^{-4}$ m²/s. With $h = 0.01$ m, what is the largest time step the explicit scheme allows? What happens to it if $h$ is halved?

<details><summary>Check</summary>

$r = \alpha k/h^2 \le \tfrac12$ gives $k \le h^2/(2\alpha) = 10^{-4}/(2 \times 10^{-4}) = \mathbf{0.5}$ s. Halving $h$ quarters the limit to 0.125 s, so four times as many steps on twice as many nodes: eight times the work. That cost is why implicit schemes such as Crank–Nicolson exist.

</details>

## Common pitfalls
<!-- bite: a385aebc-b78f-461b-9f83-eff6607d662e -->

1. **Using $k/h$ instead of $k/h^2$** for the diffusion number.
2. **Updating in place** in the explicit scheme, so new values leak into the same step. Keep the old level until the new one is complete.
3. **Forgetting the boundary values** on the right-hand side of Crank–Nicolson, on both levels.
4. **Calling Crank–Nicolson exact** because it is stable: stability is not accuracy.
5. **Mixing forward differences in time with backward on one equation and forward on another** in a coupled system without a reason; it biases one species over the other.

## Check your understanding
<!-- bite: 84f98ee4-f355-4d94-b1b2-cd485b005ece -->

Try each one before you open the answer.

1. <!-- q: mcq id="6c399f98-0878-4804-a128-c5af3addd573" -->
   What type is $3u_{xx} + 2u_{xy} + u_{yy} = 0$?

   - [x] Elliptic
   - [ ] Parabolic
   - [ ] Hyperbolic
   - [ ] It changes type

   <details><summary>Answer</summary>

   $b^2 - 4ac = 4 - 12 = -8 < 0$: elliptic.

   </details>

2. <!-- q: exact id="89397b6c-d3ae-49a4-844c-15084b54f648" answer="0.32" sigfigs="2" -->
   For $u_t = u_{xx}$ with $h = 0.25$ and $k = 0.02$, what is $r$?

   <details><summary>Answer</summary>

   $r = k/h^2 = 0.02/0.0625 = 0.32$.

   </details>

3. <!-- q: mcq id="fb30cff0-94de-4499-b464-8ecbd3287c48" -->
   Which condition keeps a central-difference advection–diffusion scheme free of wiggles?

   - [ ] $C \ge 1$
   - [ ] $r \ge \tfrac12$
   - [x] Cell Peclet number $Pe = vh/D \le 2$
   - [ ] $k > h$

   <details><summary>Answer</summary>

   When advection dominates diffusion across a cell ($Pe > 2$), central differences oscillate; upwinding cures it.

   </details>

4. <!-- q: exact id="54e78836-16a2-46d3-875b-e8a439a42940" answer="0.8125" sigfigs="4" -->
   In worked example 2, what is the centre value after the first explicit step?

   <details><summary>Answer</summary>

   $0.32(0.7071) + 0.36(1) + 0.32(0.7071) = 0.8125$.

   </details>

5. <!-- q: open id="17e59a46-5d1c-4b94-9192-f78702ccf78c" -->
   Crank–Nicolson needs a linear solve every step, but the explicit scheme does not. Why use it?

   <details><summary>Answer</summary>

   It is unconditionally stable and second-order accurate in time, so it can take far larger time steps than the explicit limit $k \le h^2/(2\alpha)$ allows; on fine grids that saves much more work than the tridiagonal solves cost.

   </details>

## Before moving on
<!-- bite: 89bbd536-e5c3-4714-b06c-e6cb46b2aaf4 -->

You can classify a PDE, march the explicit scheme within its limit, judge a grid by $C$, $r$ and $Pe$, and take a Crank–Nicolson step. **Next:** [[mathematics/07-applied-and-computational/01-numerical-methods/14-numerical-optimisation-1|14 — Numerical Optimisation]].

## Related
<!-- bite: 5e7787b3-c13c-4797-b3ed-9ad85f42fbff -->

- [[mathematics/07-applied-and-computational/01-numerical-methods/13-partial-differential-equations-1|Partial Differential Equations 1]]: classification and the CFL condition
- [[mathematics/07-applied-and-computational/01-numerical-methods/13-partial-differential-equations-2|Partial Differential Equations 2]]: finite volumes and finite elements
- [[finite-element-method/00-introduction|The finite element method]]: the other way to discretise a PDE
- [[mathematics/07-applied-and-computational/01-numerical-methods/geg-412-question-bank|GEG 412 question bank]]: the explicit, coupled-species and Crank–Nicolson questions
- [[mathematics/07-applied-and-computational/01-numerical-methods/index|Numerical methods map]]

## About this lesson
<!-- bite: 7ad85e67-8429-4d52-909c-f86924ca7510 -->

**Level:** Intermediate. **Covers:** classifying second-order PDEs, boundary conditions, the explicit FTCS scheme and its stability limit, Courant, diffusion and Peclet numbers, upwinding, and Crank–Nicolson. **Sources:** the GEG 412 (formerly GEG 402 and SSG 401) lecture notes on PDEs and the course's past papers.
