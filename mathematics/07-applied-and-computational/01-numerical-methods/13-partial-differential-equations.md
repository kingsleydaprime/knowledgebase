---
id: 2544a86d-4d2e-4d44-afad-53de2348cf97
---

# Partial Differential Equations

A partial differential equation describes how something changes over both space and time, like heat spreading through a metal rod or waves moving across water. Computers solve them by splitting space into a grid as well as stepping through time, and weather forecasts are built this way.

## Classification decides everything
<!-- bite: 6d050e43-99b9-40a5-9289-d054e16b0283 -->

**Second-order PDEs in two variables classify by the discriminant $B^2-4AC$**, and **the class determines which methods work.** This is not taxonomy for its own sake.

| Type | Example | Character |
|---|---|---|
| **Elliptic** ($<0$) | Laplace $\nabla^2u=0$ | **equilibrium** — no time. Information travels everywhere instantly |
| **Parabolic** ($=0$) | heat $u_t = \alpha u_{xx}$ | **diffusion** — smooths out, infinite propagation speed |
| **Hyperbolic** ($>0$) | wave $u_{tt}=c^2u_{xx}$ | **propagation** — finite speed, sharp features **persist** |

**What follows practically:**

**Elliptic** — no marching in time. **Solve one big linear system** for the whole domain at once. → [[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-2|Linear Systems]]

**Parabolic** — march in time, and **diffusion smooths everything**, so solutions are nice. Implicit methods pay off because of stiffness.

**Hyperbolic** — march in time, **shocks and discontinuities survive and can form spontaneously**. Needs special care to avoid spurious oscillations.

> **Navier–Stokes is mixed** — the viscous term is parabolic, the convective term hyperbolic, and the pressure equation elliptic. **That's most of why CFD is hard**, and why solvers are built around operator splitting. → [[continuum-mechanics/11-viscous-fluids-and-navier-stokes|Navier–Stokes]]

## Finite differences
<!-- bite: d4e554a2-22d7-4c8d-aeb3-8947324a813d -->

**Replace derivatives with difference quotients on a grid.**

$$u_{xx} \approx \frac{u_{i+1} - 2u_i + u_{i-1}}{\Delta x^2}$$

**The heat equation, explicitly:**

$$u_i^{n+1} = u_i^n + \frac{\alpha\Delta t}{\Delta x^2}\left(u_{i+1}^n - 2u_i^n + u_{i-1}^n\right)$$

**Simple to write, easy to reason about, and restricted to structured grids** — which means simple geometry.

### The CFL condition

**The stability constraint that governs explicit time-stepping**, and the single most important practical fact about solving PDEs.

**For the explicit heat equation:**

$$\frac{\alpha\Delta t}{\Delta x^2} \leq \frac{1}{2}$$

**For the explicit wave/advection equation:**

$$C = \frac{c\,\Delta t}{\Delta x} \leq 1$$

> **The physical reading of CFL: information must not travel more than one grid cell per time step.** If it does, the numerical scheme cannot see where the information came from, and the solution blows up — not gradually, but exponentially.
>
> **The heat equation's $\Delta x^2$ is brutal.** Halving the grid spacing requires **quartering** the time step, so refining the mesh by 10× costs 10× the cells and **100× the steps — 1000× the work.** This is exactly the [[mathematics/07-applied-and-computational/01-numerical-methods/12-ordinary-differential-equations|stiffness]] problem, and it's why implicit methods dominate diffusion problems.

**Implicit schemes remove the constraint.** Backward Euler in time is unconditionally stable — you solve a linear system each step and can take $\Delta t$ as large as accuracy permits.

**Crank–Nicolson** (average of forward and backward) is **second-order in time and unconditionally stable** — the standard choice for diffusion. Its one flaw: it can produce oscillations for very large steps with sharp initial data, since it's only *A*-stable, not *L*-stable.

## Seeing the stencil
<!-- bite: 264bb468-bd37-48da-8bd3-b9ca275a0e48 -->

![Left: the second derivative of sin x at 1 from three points 0.5 apart with weights 1, −2, 1 gives −0.824 against −0.841. Right: one explicit heat step, old values 0.2, 1.0, 0.4 with weights r, 1 − 2r, r and r = 0.25 give the new value 0.65](../../images/sweep-pde-stencil.svg)

Left: $u_{xx}$ for $u = \sin x$ at $x = 1$ with $\Delta x = 0.5$ is $\frac{\sin 1.5 - 2\sin 1 + \sin 0.5}{0.25} = -0.824$, against the true $-\sin 1 = -0.841$. Right: the heat update with $r = \frac{\alpha\Delta t}{\Delta x^2} = 0.25$ and old values $0.2, 1.0, 0.4$ gives $1.0 + 0.25\,(0.4 - 2 + 0.2) = 0.65$.

## Seeing the CFL limit
<!-- bite: 78d190f4-82fc-4a8b-81ca-9b135f6536e6 -->

![Explicit heat equation on 21 points from a tent shape. At r = 0.4 the tent smooths, peak 0.77 after 10 steps and 0.50 after 50. At r = 0.6 a saw-tooth grows, largest value 19.5 after 25 steps and 60,730 after 50](../../images/sweep-pde-cfl.svg)

The same update on a rod of 21 points, starting from a tent. At $r = 0.4$, inside the $\tfrac12$ limit, the tent smooths and sinks: its peak goes $1 \to 0.77 \to 0.50$ over 50 steps. At $r = 0.6$, just over, a saw-tooth grows: the largest value is $19.5$ after 25 steps and $60{,}730$ after 50. It doesn't grow gradually; it multiplies.

## Finite volume
<!-- bite: a0087e7a-eb35-4d41-88af-d4642693fee4 -->

**Integrate the PDE over each cell, and work with fluxes across faces.**

$$\frac{d}{dt}\int_{V}u\,dV + \oint_{\partial V}\mathbf{F}\cdot\mathbf{n}\,dS = 0$$

> **The key property: what leaves one cell enters the next, exactly.** Mass, momentum and energy are conserved **to machine precision, by construction** — not approximately, and not dependent on mesh quality.
>
> **This is why finite volume dominates CFD.** For a conservation law, a method that doesn't conserve is producing physically meaningless answers however accurate its local truncation error looks.

**Handles unstructured meshes and complex geometry naturally**, and shocks correctly (Rankine–Hugoniot conditions are satisfied automatically).

**The difficulty is the flux function.** Upwinding, Riemann solvers (Godunov, Roe, HLLC), and flux limiters to avoid oscillations near discontinuities. **Godunov's theorem** says any linear scheme above first order will oscillate near a discontinuity — **so all practical high-resolution schemes are nonlinear**, which is what TVD and ENO/WENO schemes are for.

## Seeing conservation
<!-- bite: 88ff1383-dd8b-49f1-b278-bd0d9425d1f1 -->

![Ten cells with closed ends, starting with 4 and 6 in cells 3 and 4; first fluxes 1.2 left and 1.8 right. After 5 steps the lump spreads; after 200 it is flat at 1 per cell; the total is 10.000000000000 every time](../../images/sweep-pde-finite-volume.svg)

Ten cells with closed ends, $4$ and $6$ in cells 3 and 4. Each step, the flux across a face (here $0.3 \times$ the difference) is taken from one cell and added to the next: the first fluxes are $1.2$ out to the left and $1.8$ out to the right. The lump spreads and flattens to $1$ per cell, and the total stays $10$ to all 12 decimals.

## Finite elements
<!-- bite: 95b9ef66-43ef-4897-b858-e5b286c97a9e -->

**Multiply by a test function, integrate by parts, and solve in a finite-dimensional function space.**

**The weak form** reduces the derivative order — a second-order PDE becomes first-order requirements on the solution, so **you can use simpler basis functions.**

**Assemble** element contributions into a global system $Ku = f$, then solve.

**Why it dominates structural mechanics:**

**Arbitrary geometry** via unstructured meshes.

**Natural boundary conditions** — Neumann conditions fall out of the integration by parts rather than being imposed.

**A rigorous error theory**, with provable convergence rates and a posteriori estimators driving adaptive refinement.

**Higher-order elements** are straightforward — just richer basis functions on the same mesh (*p*-refinement).

**Full treatment in [[continuum-mechanics/13-computational-methods-and-fem|Computational Methods and FEM]]** — this lesson is the numerical-methods view of where it sits.

**The numerical ingredients FEM needs**, all from earlier notes: **[[mathematics/07-applied-and-computational/01-numerical-methods/11-numerical-integration/index|Gauss quadrature]]** for element integrals, **[[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-2|sparse linear solvers]]** for $Ku=f$, **[[mathematics/07-applied-and-computational/01-numerical-methods/06-eigenvalues-2|eigenvalue solvers]]** for modal analysis, and **[[mathematics/07-applied-and-computational/01-numerical-methods/12-ordinary-differential-equations|ODE integrators]]** for transient problems.

## Choosing
<!-- bite: d667dba7-5885-44ba-a55f-a802803b9d5f -->

| | Finite difference | Finite volume | Finite element |
|---|---|---|---|
| Geometry | **simple only** | arbitrary | **arbitrary** |
| Conservation | not automatic | **exact** | not automatic |
| Discontinuities | poor | **excellent** | needs care |
| Error theory | Taylor-based | moderate | **rigorous** |
| Typical use | simple domains, prototyping | **CFD, shocks** | **structures, elliptic** |
| Ease of implementation | **easiest** | moderate | hardest |

**Spectral methods** deserve a mention: represent the solution in a Fourier or Chebyshev basis. **Exponential ("spectral") accuracy for smooth solutions on simple domains** — dramatically better than any of the above. **Useless for discontinuities** (Gibbs oscillations) and awkward for complex geometry. Used heavily in turbulence research and weather modelling.

## Boundary conditions
<!-- bite: 8c4e84eb-b84e-4cb0-954f-baabcf2fa9e5 -->

**Getting these wrong is the most common source of a wrong-but-plausible answer.**

**Dirichlet** — the value is specified. $u = g$ on the boundary.

**Neumann** — the flux/derivative is specified. $\partial u/\partial n = g$.

**Robin** — a combination. Convective heat transfer is the standard example.

**Periodic** — the domain wraps.

**Two things that catch people:**

**Pure Neumann problems are singular.** If you specify only fluxes, the solution is determined **only up to an additive constant** — the linear system is rank-deficient by one. **You must pin one value or add a constraint**, and forgetting to produces a solver failure that looks mysterious.

**Artificial boundaries need care.** Truncating an infinite domain introduces a boundary that isn't physical. **A naive condition reflects waves back into the domain** and corrupts the solution. Absorbing/non-reflecting boundary conditions or perfectly matched layers (PML) are the fix — standard in electromagnetics and acoustics.

## Verifying a PDE solution
<!-- bite: 5a0015aa-4b7c-403c-9e0d-eea2225ced2f -->

**A plausible picture is not a correct answer**, and numerical PDE solvers make it easy to produce beautiful wrong results.

**Check conservation.** Total mass/energy should be conserved to the precision your method promises. **The single best sanity check.**

**Mesh refinement study.** Halve $\Delta x$; the error should fall at the theoretical rate. **If it doesn't, something is wrong** — a boundary condition, an order-of-accuracy loss, or a bug.

**Method of manufactured solutions** — the most rigorous practical technique available:

> **Pick a solution you want** — say $u = \sin(\pi x)e^{-t}$. **Substitute it into your PDE** to compute the source term $f$ that would produce it. **Now run your solver with that $f$ and compare against the exact answer you chose.**
>
> **This tests the whole code — discretisation, boundaries, solver, time stepping — against an exact reference, on an arbitrary domain.** It's the standard verification method in computational science and it's underused outside it.

**Compare against an analytic case.** Most classical PDEs have exact solutions for simple geometries.

**Check the CFL number** if explicit. Instability that looks like "the physics blew up" is usually a violated CFL.

## Practical notes
<!-- bite: c86960ff-2a20-40bb-987f-cf3e3ef9acd4 -->

**Use an established solver.** FEniCS/Firedrake (FEM, and remarkably close to writing the weak form directly), deal.II, OpenFOAM (finite volume CFD), PETSc/Trilinos for the linear algebra underneath. **Writing a research-grade PDE solver is a career, not a project.**

**Start in 1D.** Debug the method on a problem you can solve by hand before going to 3D.

**Watch memory in 3D.** A $1000^3$ grid is $10^9$ cells — that's tens of gigabytes per stored field, and you'll have several.

**Prefer implicit for diffusion**, explicit for wave propagation. Diffusion is stiff; hyperbolic problems have a CFL limit set by physics anyway, so explicit is natural.

**Mesh quality matters enormously** in FEM and FV. Highly distorted or high-aspect-ratio elements degrade accuracy and conditioning. **Check element quality metrics before blaming the solver.**

**Non-dimensionalise.** Reynolds number, Péclet number, Courant number — **the dimensionless groups tell you which regime you're in and which terms dominate**, and the discretisation should follow.

**Next:** [[mathematics/07-applied-and-computational/01-numerical-methods/13a-finite-differences-for-pdes-by-hand|13a — Finite Differences for PDEs by Hand]]: classifying a PDE and marching the heat equation by hand.

---

## Related
<!-- bite: 43096497-a288-4f5a-9e5d-1ad5a92fb77c -->
- [[continuum-mechanics/13-computational-methods-and-fem|FEM]] — the applied treatment, and the domain that asked for this
- [[mathematics/07-applied-and-computational/01-numerical-methods/12-ordinary-differential-equations|ODEs]] — time stepping, which PDEs reuse
- [[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-2|Linear Systems]] — the huge sparse solves these produce
- [[mathematics/07-applied-and-computational/01-numerical-methods/13a-finite-differences-for-pdes-by-hand|Finite Differences for PDEs by Hand]] — explicit and Crank–Nicolson steps worked by hand
- [[mathematics/07-applied-and-computational/01-numerical-methods/index|Numerical methods map]]

## About this lesson
<!-- bite: 9f8f5f09-7aef-4763-95f2-7b99e0ed5858 -->

**Level:** Advanced. **Covers:** Discretising space as well as time. The CFL condition, and the three method families.
