---
id: 556d4a45-df1b-496e-9718-407541a68e2a
---

# Partial Differential Equations 2: Finite Volumes, Finite Elements and Checking

**The finite volume method splits space into cells and tracks what flows across each face, so whatever leaves one cell enters the next; the finite element method writes the solution as a sum of simple pieces on a mesh of any shape.**

## Before you start
<!-- bite: e7bc36d0-d376-4550-b2b3-2cc27c66a45a -->

[[mathematics/07-applied-and-computational/01-numerical-methods/13-partial-differential-equations-1|Partial Differential Equations 1]] gave you the PDE classes, finite differences and the CFL condition. Finite elements use [[mathematics/07-applied-and-computational/01-numerical-methods/11-numerical-integration/02-quadrature-rules-1|Gauss quadrature]] and [[mathematics/07-applied-and-computational/01-numerical-methods/05-linear-systems-2|sparse linear solvers]], and integration by parts from calculus.

After this part you will be able to:

1. take a finite-volume step by hand and show that it conserves the total;
2. solve a one-element-unknown finite-element problem by hand;
3. choose between finite differences, finite volumes and finite elements;
4. spot a pure-Neumann problem and fix it;
5. build a manufactured solution to test a PDE code.

## What finite volumes and finite elements are
<!-- bite: e9dcf95a-eef4-4947-ac5a-d7388d15b124 -->

Why does a CFD package for a car's airflow use finite volumes, while the package for the stress in its chassis uses finite elements?

Because they promise different things. Airflow is a conservation law: mass, momentum and energy must not appear or vanish, and finite volumes guarantee that exactly. A chassis has a complicated shape and needs a reliable error estimate, which is what finite elements give.

| Where | Usual method | Why |
|---|---|---|
| Aircraft and car airflow (CFD) | finite volume | exact conservation, handles shock waves |
| Bridges, chassis, bones | finite element | any shape, rigorous error control |
| Heat in a simple slab | finite difference | easiest to write |
| Turbulence research, weather | spectral | extremely accurate on smooth, simple domains |

## Think of it like this
<!-- bite: aeff48c0-7384-4799-ae19-913bff438a7a -->

Finite volumes are like keeping accounts for a row of shops in a market. Whatever money one shop pays the next is written once, as a minus in one book and a plus in the other. However the money moves, the market's total never changes by a kobo, because every payment is recorded on both sides.

Finite elements are like building a curved wall out of many short straight planks. Each plank is simple, but with enough of them, and shorter ones where the wall bends most, the whole wall takes on any shape you need.

Where the picture stops working: real market accounts are exact. Finite volumes conserve the total exactly, but the share each cell holds is still only an approximation of the true values.

## Terms used in this part
<!-- bite: 87eb8acf-f9ba-40df-b7d2-7f7bf155d69a -->

1. **Cell**: A cell is one small region of space in a finite-volume mesh.
2. **Flux**: A flux is the amount crossing a face between two cells per unit time.
3. **Conservative scheme**: A conservative scheme keeps the total of a conserved quantity exactly, apart from what crosses the outer boundary.
4. **Weak form**: The weak form of a PDE is the equation multiplied by a test function and integrated, with one derivative moved onto the test function by integration by parts.
5. **Hat function**: A hat function is a basis function that is $1$ at one node, falls linearly to $0$ at the next nodes, and is $0$ elsewhere.
6. **Stiffness matrix**: The stiffness matrix $K$ is the matrix of the finite-element system $K\mathbf u = \mathbf f$.
7. **Dirichlet, Neumann, Robin**: These are boundary conditions giving the value, the slope (flux), or a mix of the two.
8. **Manufactured solution**: A manufactured solution is an exact answer you choose in advance, used to test a solver.

## Finite volume
<!-- bite: a0087e7a-eb35-4d41-88af-d4642693fee4 -->

Integrate the PDE over each cell, and work with the fluxes across its faces:

$$\frac{d}{dt}\int_{V}u\,dV + \oint_{\partial V}\mathbf F \cdot \mathbf n\,dS = 0.$$

In words: the rate the amount inside a cell changes equals what flows in through its faces minus what flows out.

> **The key property: what leaves one cell enters the next, exactly.** Mass, momentum and energy are conserved to machine precision, by construction, whatever the mesh looks like. For a conservation law, a method that does not conserve gives physically meaningless answers however accurate it looks locally. This is why finite volume dominates CFD.

It handles unstructured meshes and complex shapes naturally, and gets shock waves right.

**The hard part is the flux function**: upwinding, Riemann solvers (Godunov, Roe, HLLC) and flux limiters to stop wiggles near jumps. **Godunov's theorem** says every linear scheme above first order wiggles near a jump, so all practical high-resolution schemes are nonlinear, which is what TVD and ENO/WENO schemes are for.

## Worked example 1: one finite-volume step
<!-- bite: f097bb60-44d0-40d9-ba27-29d2ef61f901 -->

Three cells hold $6$, $2$ and $1$ units, with closed outer ends. Each step, the flux across a face is $0.25$ times the difference between the two cells. Take one step.

What we know: $u = (6, 2, 1)$, flux $= 0.25 \times$ difference, no flow through the ends. What we want: the new amounts $= ?$ and the total.

$$\begin{aligned}
\text{flux}_{1 \to 2} &= 0.25 \times (6 - 2) = 1 \\
\text{flux}_{2 \to 3} &= 0.25 \times (2 - 1) = 0.25 \\
u_1 &= 6 - 1 = 5 &&\text{only pays out} \\
u_2 &= 2 + 1 - 0.25 = 2.75 &&\text{receives 1, pays 0.25} \\
u_3 &= 1 + 0.25 = 1.25 &&\text{only receives} \\
\text{total} &= 5 + 2.75 + 1.25 = 9 = 6 + 2 + 1
\end{aligned}$$

Each flux was subtracted from one cell and added to the next, so the total cannot change, whatever the numbers.

![One finite-volume step on three cells holding 6, 2, 1: flux 1 from cell 1 to cell 2 and 0.25 from cell 2 to cell 3 give 5, 2.75, 1.25; the total is 9 before and after](../../images/sweep-pde-fv-hand.svg)

## Seeing conservation
<!-- bite: 88ff1383-dd8b-49f1-b278-bd0d9425d1f1 -->

![Ten cells with closed ends, starting with 4 and 6 in cells 3 and 4; first fluxes 1.2 left and 1.8 right. After 5 steps the lump spreads; after 200 it is flat at 1 per cell; the total is 10.000000000000 every time](../../images/sweep-pde-finite-volume.svg)

Ten cells with closed ends, $4$ and $6$ in cells 3 and 4. Each step, the flux across a face ($0.3 \times$ the difference) is taken from one cell and added to the next: the first fluxes are $1.2$ out to the left and $1.8$ out to the right. The lump spreads and flattens to $1$ per cell, and the total stays $10$ to all 12 decimals.

## Finite elements
<!-- bite: 95b9ef66-43ef-4897-b858-e5b286c97a9e -->

Finite elements multiply the PDE by a test function $v$, integrate, and integrate by parts. For $-u'' = f$ on $[0, 1]$ with $u = 0$ at both ends, this gives the **weak form**

$$\int_0^1 u'\,v'\,dx = \int_0^1 f\,v\,dx \quad\text{for every allowed } v.$$

In words: the second derivative has become two first derivatives, so the solution can be built from simpler pieces, such as straight-line hat functions.

Write $u = \sum_j u_j\,\phi_j(x)$ with hat functions $\phi_j$, take $v = \phi_i$ for each node, and the weak form becomes a linear system $K\mathbf u = \mathbf f$, with

$$K_{ij} = \int \phi_i'\,\phi_j'\,dx, \qquad f_i = \int f\,\phi_i\,dx.$$

For hats on equal elements of width $h$: $K_{ii} = \frac{2}{h}$, $K_{i,i\pm1} = -\frac1h$, and with a constant $f$, $f_i = f\,h$.

## Why finite elements dominate structures
<!-- bite: 9333c53c-76de-4db4-84f5-b8f811cdd01e -->

Finite elements are harder to write than finite differences, and still win in structural mechanics.

**Why it dominates structural mechanics:** any shape, through unstructured meshes; Neumann conditions fall out of the integration by parts instead of being forced in; a rigorous error theory with estimates that drive automatic mesh refinement; and higher-order elements just use richer basis functions on the same mesh. The full treatment is [[continuum-mechanics/13-computational-methods-and-fem|Computational Methods and FEM]].

Every ingredient comes from earlier lessons: Gauss quadrature for the element integrals, sparse solvers for $K\mathbf u = \mathbf f$, [[mathematics/07-applied-and-computational/01-numerical-methods/06-eigenvalues-2|eigenvalue solvers]] for vibration modes, and [[mathematics/07-applied-and-computational/01-numerical-methods/12-ordinary-differential-equations-2|stiff ODE integrators]] for problems that change in time.

## Worked example 2: finite elements by hand
<!-- bite: 80a9ed2b-1704-4708-9985-aedf89c21326 -->

Solve $-u'' = 1$ on $[0, 1]$, $u(0) = u(1) = 0$, with two linear elements, and compare with the exact $u = \frac{x(1 - x)}{2}$.

What we know: $f = 1$, $h = 0.5$, one unknown $u_1$ at $x = 0.5$. What we want: $u_1 = ?$

$$\begin{aligned}
K_{11} &= \frac{2}{h} = \frac{2}{0.5} = 4 \\
f_1 &= f\,h = 1 \times 0.5 = 0.5 \\
4u_1 &= 0.5 \\
u_1 &= 0.125 \\
\text{exact at } 0.5 &= \frac{0.5 \times 0.5}{2} = 0.125
\end{aligned}$$

The node value is exact (in 1D, linear elements always hit the exact values at the nodes for this equation). Between the nodes the solution is a straight line: at $x = 0.25$ it gives $0.0625$, against the exact $0.09375$. More elements close that gap.

![Finite elements for −u″ = 1 with two straight-line elements: the node at x = 0.5 gives 0.125, exactly the true value; at x = 0.25 the elements give 0.0625 and the true parabola 0.09375](../../images/sweep-pde-fem-1d.svg)

## Choosing a method
<!-- bite: d667dba7-5885-44ba-a55f-a802803b9d5f -->

| | Finite difference | Finite volume | Finite element |
|---|---|---|---|
| Shapes | simple only | any | any |
| Conservation | not automatic | exact | not automatic |
| Shocks and jumps | poor | excellent | needs care |
| Error theory | Taylor series | moderate | rigorous |
| Typical use | simple domains, prototypes | CFD, shocks | structures, elliptic problems |
| Ease of writing | easiest | moderate | hardest |

**Spectral methods** represent the solution in a Fourier or Chebyshev basis. On smooth solutions in simple domains their error falls exponentially, far better than any of the above. They are useless at jumps (they wiggle, the Gibbs effect) and awkward on complex shapes, and are used heavily in turbulence research and weather models.

## Boundary conditions
<!-- bite: 8c4e84eb-b84e-4cb0-954f-baabcf2fa9e5 -->

Wrong boundary conditions are the most common cause of an answer that looks right and isn't.

1. **Dirichlet**: the value is given, $u = g$ on the boundary.
2. **Neumann**: the slope across the boundary (the flux) is given, $\partial u/\partial n = g$.
3. **Robin**: a mix of the two; heat lost to surrounding air is the standard example.
4. **Periodic**: the domain wraps round, so the right edge meets the left.

Two things catch people:

1. **Pure Neumann problems are singular.** With only fluxes given, the solution is fixed only up to an added constant, and the matrix has one zero eigenvalue. Pin one value or add a constraint (worked example 3).
2. **Artificial boundaries reflect.** Cutting an infinite domain short adds a boundary that is not physical, and a naive condition bounces waves back in. Absorbing conditions or perfectly matched layers (PML) fix it; they are standard in electromagnetics and acoustics.

## Worked example 3: a pure-Neumann matrix
<!-- bite: 38957649-b3a9-4a6a-b008-ef694698b95a -->

Assemble the stiffness matrix for three nodes and two elements of width $h = 1$ with no Dirichlet condition, and show it is singular. Then pin $u_0 = 0$.

What we know: each element adds $\frac1h\begin{pmatrix} 1 & -1 \\ -1 & 1 \end{pmatrix}$ to its two nodes. What we want: $K = ?$, $K(1, 1, 1)^T = ?$

$$\begin{aligned}
K &= \begin{pmatrix} 1 & -1 & 0 \\ -1 & 1 + 1 & -1 \\ 0 & -1 & 1 \end{pmatrix} = \begin{pmatrix} 1 & -1 & 0 \\ -1 & 2 & -1 \\ 0 & -1 & 1 \end{pmatrix} \\
K\begin{pmatrix}1\\1\\1\end{pmatrix} &= \begin{pmatrix} 1 - 1 + 0 \\ -1 + 2 - 1 \\ 0 - 1 + 1 \end{pmatrix} = \begin{pmatrix}0\\0\\0\end{pmatrix}
\end{aligned}$$

A nonzero vector goes to zero, so $K$ is singular: adding a constant to $u$ changes nothing. Pinning $u_0 = 0$ removes the first row and column, leaving $\begin{pmatrix} 2 & -1 \\ -1 & 1 \end{pmatrix}$, whose determinant is $2 - 1 = 1 \ne 0$, so the system can now be solved.

## Verifying a PDE solution
<!-- bite: 5a0015aa-4b7c-403c-9e0d-eea2225ced2f -->

A plausible picture is not a correct answer, and PDE solvers make beautiful wrong results easy.

1. **Check conservation.** Total mass or energy should be kept to the precision the method promises. The single best sanity check.
2. **Refine the mesh.** Halve $\Delta x$; the error should fall at the theoretical rate. If it does not, something is wrong: a boundary condition, a lost order of accuracy, or a bug.
3. **Compare with an exact case.** Most classical PDEs have exact solutions on simple shapes.
4. **Check the CFL number** for explicit schemes.
5. **Use a manufactured solution**, the most thorough check there is:

> **Choose the answer first**, say $u = \sin(\pi x)e^{-t}$. **Put it into the PDE** and work out the source term $f$ that would produce it. **Run the solver with that $f$** and compare with the answer you chose.
>
> This tests the whole code, discretisation, boundaries, solver and time stepping, against an exact answer, on any domain. It is the standard verification method in computational science.

## Worked example 4: manufacturing a solution
<!-- bite: 50385b16-e387-4098-afc8-36b552921df0 -->

Find the source $f$ that makes $u = \sin(\pi x)\,e^{-t}$ an exact solution of $u_t = u_{xx} + f$, and its value at $x = 0.5$, $t = 0$.

What we know: the chosen $u$. What we want: $f(x, t) = ?$

$$\begin{aligned}
u_t &= \sin(\pi x)\cdot(-e^{-t}) = -\sin(\pi x)\,e^{-t} \\
u_x &= \pi\cos(\pi x)\,e^{-t} \\
u_{xx} &= -\pi^2\sin(\pi x)\,e^{-t} \\
f &= u_t - u_{xx} &&\text{rearrange the PDE} \\
&= -\sin(\pi x)\,e^{-t} + \pi^2\sin(\pi x)\,e^{-t} \\
&= (\pi^2 - 1)\sin(\pi x)\,e^{-t} \\
f(0.5, 0) &= (9.8696 - 1) \times 1 \times 1 = 8.8696
\end{aligned}$$

Run the heat solver with this $f$, starting from $u = \sin(\pi x)$ with $u = 0$ at both ends, and at every time it must reproduce $\sin(\pi x)e^{-t}$. Refine the grid and the gap must shrink at the method's rate.

![A manufactured solution: the chosen u = sin(πx)e^(−t), a hump of height 1 at t = 0, and the source it needs, f = (π² − 1) sin(πx)e^(−t), a hump of height 8.87](../../images/sweep-pde-mms.svg)

## Common pitfalls with PDE solvers
<!-- bite: c86960ff-2a20-40bb-987f-cf3e3ef9acd4 -->

1. **Writing your own research-grade solver.** Use FEniCS or Firedrake (finite elements, written almost like the weak form), deal.II, OpenFOAM (finite-volume CFD), and PETSc or Trilinos for the linear algebra.
2. **Underestimating memory in 3D.** A $1000^3$ grid is $10^9$ cells, tens of gigabytes per stored field, and you will store several.
3. **Explicit time steps for slow diffusion.** Diffusion is stiff, so prefer implicit steps; waves have a CFL limit set by the physics anyway, so explicit steps suit them.
4. **Blaming the solver for a bad mesh.** Badly distorted or very stretched elements ruin accuracy and conditioning; check element quality first.
5. **Ignoring the dimensionless numbers.** Reynolds, Péclet and Courant numbers say which terms dominate, and the discretisation should follow them.
6. **A pure-Neumann problem with nothing pinned.** The matrix is singular; fix one value or add a constraint.

## Check your understanding
<!-- bite: a85f0c48-424c-4ea0-8a7e-5374b80e4618 -->

Try each one before you open the answer.

1. <!-- q: mcq id="8c00c170" -->
   Why does finite volume dominate CFD?

   - [ ] It is the most accurate method on smooth solutions
   - [x] It conserves mass, momentum and energy exactly, by construction, and handles shocks well
   - [ ] It needs no mesh
   - [ ] It is the easiest method to write

   <details><summary>Answer</summary>

   It conserves exactly: each flux is subtracted from one cell and added to the next. For a conservation law that is essential, and it also gets shock waves right.

   </details>

2. <!-- q: mcq id="dd92c8b4" -->
   What does integration by parts do in the finite-element weak form?

   - [ ] It removes the boundary conditions
   - [x] It moves one derivative onto the test function, so simpler basis functions such as hats can be used
   - [ ] It turns the PDE into an ODE in time
   - [ ] It makes the matrix diagonal

   <details><summary>Answer</summary>

   It moves one derivative onto the test function. $-u''$ becomes $\int u'v'$, which only needs first derivatives, so straight-line hats are enough.

   </details>

3. <!-- q: mcq id="342b8743" -->
   A heat-conduction model gives only heat fluxes on every boundary, and the linear solver reports a singular matrix. What is wrong?

   - [ ] The mesh is too coarse
   - [ ] The time step breaks the CFL condition
   - [x] With only fluxes given, the temperature is fixed only up to a constant; one value must be pinned
   - [ ] Finite elements cannot handle heat problems

   <details><summary>Answer</summary>

   A pure-Neumann problem fixes the solution only up to an added constant, so the matrix is singular. Pin one temperature, or add a constraint such as a known average.

   </details>

4. <!-- q: mcq id="8e75b7e1" -->
   What is the main strength of the method of manufactured solutions?

   - [ ] It finds the exact solution of any PDE
   - [ ] It removes the need for boundary conditions
   - [x] It tests the whole code against an exact answer you chose, on any domain
   - [ ] It makes explicit schemes stable

   <details><summary>Answer</summary>

   It tests the whole code against an exact answer. You choose $u$, work out the $f$ that produces it, and the solver must give $u$ back, with the error shrinking at the right rate as you refine.

   </details>

## Check your understanding: worked problems
<!-- bite: 764bc561-7a0e-4925-979e-c345801879b5 -->

1. <!-- q: exact id="540cef12" answer="6" tolerance="0.0001" -->
   Two cells hold $8$ and $4$ units, with closed outer ends. The flux across their shared face is $0.5$ times the difference. After one step, how much does the first cell hold?

   <details><summary>Answer</summary>

   What we know: $u = (8, 4)$, flux $= 0.5 \times$ difference. What we want: $u_1 = ?$

   $$\begin{aligned}
   \text{flux}_{1 \to 2} &= 0.5 \times (8 - 4) = 2 \\
   u_1 &= 8 - 2 = 6, \qquad u_2 = 4 + 2 = 6
   \end{aligned}$$

   So the first cell holds $6$, and the total is still $12$.

   </details>

2. <!-- q: exact id="5d5363eb" answer="0.25" tolerance="0.0001" -->
   Solve $-u'' = 2$ on $[0, 1]$, $u(0) = u(1) = 0$, with two linear elements. What is $u$ at $x = 0.5$?

   <details><summary>Answer</summary>

   What we know: $f = 2$, $h = 0.5$. What we want: $u_1 = ?$

   $$\begin{aligned}
   K_{11} &= \frac{2}{h} = 4 \\
   f_1 &= f\,h = 2 \times 0.5 = 1 \\
   u_1 &= \frac{1}{4} = 0.25
   \end{aligned}$$

   So $u(0.5) = 0.25$, matching the exact $u = x(1 - x)$ at $x = 0.5$.

   </details>

3. <!-- q: exact id="12a12fd8" answer="-1" tolerance="0.0001" -->
   You choose $u = x^2 + t$ as a manufactured solution of $u_t = u_{xx} + f$. What source $f$ do you need?

   <details><summary>Answer</summary>

   What we know: $u = x^2 + t$. What we want: $f = ?$

   $$\begin{aligned}
   u_t &= 1, \qquad u_{xx} = 2 \\
   f &= u_t - u_{xx} = 1 - 2 = -1
   \end{aligned}$$

   So $f = -1$, a constant.

   </details>

## Before moving on
<!-- bite: 42e1d77a-777b-4d87-8931-9cde5c95f495 -->

You can take a finite-volume step and show the total is kept, solve a small finite-element problem by hand, choose between the three method families, fix a pure-Neumann matrix, and build a manufactured solution to test a code. The next lesson works classification, explicit steps and Crank–Nicolson by hand on exam-style problems.

**Next:** [[mathematics/07-applied-and-computational/01-numerical-methods/13a-finite-differences-for-pdes-by-hand|13a — Finite Differences for PDEs by Hand]]: classifying a PDE and marching the heat equation by hand.

---

## Related
<!-- bite: 96ebd898-08aa-4121-9ee6-f01b4defac7f -->

- [[continuum-mechanics/13-computational-methods-and-fem|Computational Methods and FEM]]: the applied treatment
- [[mathematics/07-applied-and-computational/01-numerical-methods/11-numerical-integration/02-quadrature-rules-1|Quadrature Rules 1]]: the Gauss points finite elements integrate with
- [[mathematics/07-applied-and-computational/01-numerical-methods/index|Numerical methods map]]

## About this lesson
<!-- bite: ad52ff84-3eac-4317-a89b-759b88d0d0dd -->

**Level:** Advanced. **Covers:** finite volumes and conservation, the finite-element weak form and stiffness matrix, choosing a method, boundary conditions and pure-Neumann problems, and verifying a solver with manufactured solutions. Part 2 of 2 on partial differential equations. **Sources:** LeVeque, *Finite Volume Methods for Hyperbolic Problems*; Johnson, *Numerical Solution of Partial Differential Equations by the Finite Element Method*; Roache, *Verification and Validation in Computational Science and Engineering*. Every number in the pictures is computed and checked by `scripts/diagrams/maths_sweep7.py`.
