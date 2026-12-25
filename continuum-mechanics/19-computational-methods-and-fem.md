---
id: 7696431b-61fa-4057-af83-7f3efd8a7251
---

# Computational Methods and FEM

**The finite element method, or FEM, is a way of solving hard engineering equations on a computer by splitting an object into many small simple pieces and solving for each piece.**

## Before you start
<!-- bite: 06d4841b-c6b0-55a2-8605-ee5ef2539b75 -->

You should have worked through [[continuum-mechanics/14-linear-elasticity|14 — Linear Elasticity]] and [[continuum-mechanics/15-beams-and-structures|15 — Beams and Structures]], and be able to solve two equations with two unknowns. Lesson [[continuum-mechanics/16-finite-deformation|16]] helps with the nonlinear part.

After this lesson you will be able to:

1. solve a small finite element problem by hand;
2. choose an element, and recognise one that has locked;
3. tell whether a mesh is fine enough;
4. find the longest safe time step for a crash simulation;
5. list the checks to make before you believe a result.

## What the finite element method is
<!-- bite: 7263861b-e3e4-4a1a-a3c2-3326fe981820 -->

The formulas in the last lessons are for beams, tubes and plates. How do engineers check a car body, which is none of these, before building the car? They cut it up, on the computer, into thousands of simple pieces.

> **The finite element method is a numerical method that divides a body into small elements joined at nodes, approximates the unknown field in each element by simple functions, and assembles the elements into a system of algebraic equations.**

Long, isn't it? Cut it up, give each piece an easy rule, join the pieces, solve. The results can look right and still be wrong, so checking them is part of the method.

## Think of it like this
<!-- bite: a3cadf7e-2c29-5c99-bed7-dbcd0eee237f -->

You want the distance round a circle, but you can only measure straight lines. So you go round it with six straight pieces, then twelve, then twenty-four. Each time you get closer to the true answer.

![A circle covered by straight pieces. Six pieces give 3.000 for pi, twelve give 3.106 and twenty-four give 3.133. More, smaller pieces get closer to the true 3.142](images/ca-polygons.svg)

Where it stops matching: here you can see the true circle beside your pieces. In a real problem you can't see the true answer, so you have to judge by how much the result still changes.

## Why numerical methods
<!-- bite: 526eb15e-f3da-42bd-943d-b9bc6fb47300 -->

[[continuum-mechanics/14-linear-elasticity|Navier's equations]] and [[continuum-mechanics/17-viscous-fluids-and-navier-stokes|Navier–Stokes]] have closed-form solutions only for simple geometries and simple loads. Real parts have holes, fillets, contacts, and mixed materials.

So you discretise: replace a continuous field with a finite set of unknowns, and the PDE with a large algebraic system.

## The finite element method
<!-- bite: 6b60ea90-521a-4074-8475-ea7afbf9ca27 -->

It takes three steps. **1. Weak form.** Multiply the governing equation by a test function and integrate by parts. This lowers the required continuity — the strong form needs second derivatives, the weak form needs only first — so you can use simple piecewise-polynomial approximations.

For elasticity, the weak form *is* the **principle of virtual work**:

$$\int_V \sigma_{ij}\,\delta\varepsilon_{ij}\,dV = \int_V \rho b_i\,\delta u_i\,dV + \int_S t_i\,\delta u_i\,dS$$

Internal virtual work = external virtual work, for any admissible virtual displacement.

## The finite element method: pieces, then one big system
<!-- bite: 34d5eb9d-5a75-5f65-8d75-8d1f848f33d7 -->

**2. Discretise.** Divide the body into elements. Within each, approximate displacement by **shape functions** interpolating nodal values:

$$u_i(\mathbf{x}) = \sum_a N^a(\mathbf{x})\,u_i^a$$

**3. Assemble and solve.** Substituting gives the element stiffness matrix, assembled into a global system:

$$\mathbf{K}\mathbf{u} = \mathbf{f}$$

Two things to notice. Because you assume a continuous displacement field, the pieces always fit together with no gaps (**compatibility**, from [[continuum-mechanics/08-kinematics-of-deformation|lesson 08]]). That's the main reason displacement-based elements are the default.

And the solution minimises total potential energy over the space of possible nodal displacements. It's the [[continuum-mechanics/14-linear-elasticity|principle of minimum potential energy]] restricted to a finite-dimensional space — which is why the method converges to the true solution as elements shrink.

## Worked example 1: two elements by hand
<!-- bite: cfe32cb4-5652-5d65-9880-0cf08912ed22 -->

A steel rod ($E = 200\,000$ MPa) is fixed at the left. Its first 500 mm has an area of 100 mm² and its second 500 mm has 50 mm². It is pulled with 8000 N at the right end. Find how far each node moves, and the stresses.

1. **Stiffness of each element:**

$$\begin{aligned}
k_1 &= \dfrac{EA}{L} &&\text{put the values in} \\
k_1 &= \dfrac{200\,000 \times 100}{500} &&\text{multiply and divide} \\
k_1 &= 40\,000 \text{ N/mm}
\end{aligned}$$

   Element 2 has half the area, so $k_2 = 20\,000$ N/mm.
2. **Assemble.** Node 1 belongs to both elements, so it gets both stiffnesses:

$$\begin{bmatrix} 60\,000 & -20\,000 \\ -20\,000 & 20\,000 \end{bmatrix}\begin{bmatrix} u_1 \\ u_2 \end{bmatrix} = \begin{bmatrix} 0 \\ 8000 \end{bmatrix}$$

3. **Solve.** Add the two rows, and $u_2$ disappears:

$$\begin{aligned}
40\,000\,u_1 &= 8000 &&\text{divide both sides by $40\,000$} \\
u_1 &= \mathbf{0.2} \text{ mm}
\end{aligned}$$

   Put it into the second row:

$$\begin{aligned}
-20\,000 \times 0.2 + 20\,000\,u_2 &= 8000 &&\text{multiply} \\
-4000 + 20\,000\,u_2 &= 8000 &&\text{add $4000$ to both sides} \\
20\,000\,u_2 &= 12\,000 &&\text{divide both sides by $20\,000$} \\
u_2 &= \mathbf{0.6} \text{ mm}
\end{aligned}$$

4. **Stresses**, from strain × $E$: $\dfrac{0.2}{500} \times 200\,000 = \mathbf{80}$ **MPa**, and $\dfrac{0.6 - 0.2}{500} \times 200\,000 = \mathbf{160}$ **MPa**.
5. **Check:** $80 \times 100 = 8000$ N and $160 \times 50 = 8000$ N. Both match the pull.

![A stepped steel rod as two finite elements. Node 0 is fixed. Element 1, 100 mm² in area, has stiffness 40 000 N/mm and element 2, 50 mm², has 20 000 N/mm. A pull of 8 kN moves node 1 by 0.2 mm and node 2 by 0.6 mm](images/ca-two-bars.svg)

## Elements
<!-- bite: c3c6d417-306f-44d8-904c-887a40321aaa -->

| | Character |
|---|---|
| **Linear tet (TET4)** | fills any geometry automatically; **overly stiff in bending** |
| **Quadratic tet (TET10)** | mid-side nodes; much better, and the practical default for complex geometry |
| **Linear hex (HEX8)** | superior accuracy per DOF; hard to mesh automatically |
| **Quadratic hex (HEX20)** | best accuracy; expensive to generate |
| **Shell** | thin structures — bending without meshing through thickness |
| **Beam** | 1D members → [[continuum-mechanics/15-beams-and-structures\|Beams]] |

> **Linear tetrahedra are too stiff in bending, and it's a real error, not a subtlety.** A cantilever meshed with a few layers of TET4 can come out far too stiff, because a constant-strain element cannot represent the linear strain variation bending requires. **Use TET10 or hexahedra for anything where bending matters.** This is one of the most common sources of wrong FE answers, and it's silent.

**Integration** is done numerically at Gauss points. **Full integration** is exact for the polynomial order and can lock. **Reduced integration** is cheaper and fixes locking, at the risk of **hourglassing** — spurious zero-energy deformation modes that look like a wavy mesh pattern in the results. If you see an hourglass pattern, the answer is meaningless.

## The locking family
<!-- bite: 06df6dcb-2035-42e2-a197-aa9576fa2695 -->

Three related failures, all producing an artificially stiff result:

**Volumetric locking** — nearly incompressible materials ($\nu \to 0.5$: rubber, plastic metal flow). Elements cannot deform without changing volume, so they lock up. **Fix:** mixed u–p formulations, selective reduced integration, F-bar. → [[continuum-mechanics/16-finite-deformation|Finite Deformation]]

**Shear locking** — thin elements in bending develop spurious shear strain. **Fix:** reduced integration, incompatible modes, or use shell elements.

**Membrane locking** — curved shells, similar mechanism.

**The symptom is always the same: results far stiffer than reality.** If your rubber seal model is inexplicably rigid, or your thin plate deflects a tenth of what hand calculation says, suspect locking before suspecting the physics.

## Verification and validation
<!-- bite: b609f183-f8c7-4dc4-8244-97f53456e3fa -->

The distinction that matters, and the one people most often skip.

**Verification — "am I solving the equations right?"**

- **Mesh convergence.** Refine and re-solve. If the answer changes significantly, you haven't converged. **This is non-negotiable and routinely skipped.** A single-mesh result is an opinion
- Check against analytical solutions for simplified cases
- Check equilibrium: do reaction forces sum to the applied load?
- Check energy balance

**Validation — "am I solving the right equations?"**

- Compare against experiment
- Is the constitutive model valid in the regime you reached?
- Are the boundary conditions physically real?

**A converged solution to the wrong problem is still wrong**, and it will have smooth, professional-looking contours.

## Verification and validation: is the mesh fine enough?
<!-- bite: becae8f5-97d2-5506-8572-0fe221df9b77 -->

Solve, refine the mesh, and solve again. Refine until the quantity you care about changes by less than a few percent. **Note that displacement converges much faster than stress** — a mesh that gives good deflection can still be badly wrong on peak stress, because stress is a derivative of the displacement field and derivatives converge more slowly.

## Verification and validation: stress that never settles
<!-- bite: d4df73af-2051-519b-be44-cc078ec86e29 -->

**Stress singularities never converge.** At a re-entrant corner or a point load, refining the mesh makes the peak stress climb indefinitely — the continuum solution is infinite there. Reporting "maximum stress" from such a location is meaningless. Either model the real fillet radius, or use [[continuum-mechanics/18-failure-and-yield|fracture mechanics]], or evaluate stress away from the singularity per [[continuum-mechanics/14-linear-elasticity|Saint-Venant]].

## Worked example 2: refining a hanging rod
<!-- bite: 2027faea-2503-5f87-b4c8-a4f5d3de3218 -->

A rod hangs from a ceiling and stretches under its own weight. We know the exact answer, so we can see the errors. It is solved with 1, 2, 4 and 8 simple elements:

| Elements | Error in the largest stress | Largest error in displacement |
|---|---|---|
| 1 | 50 % | 25 % |
| 2 | 25 % | 6.25 % |
| 4 | 12.5 % | 1.56 % |
| 8 | 6.25 % | 0.39 % |

**What do 16 elements give?** Doubling the elements halves the stress error, so $6.25 \div 2 = \mathbf{3.1}$ **%**. It divides the displacement error by 4, so $0.39 \div 4 = \mathbf{0.1}$ **%**.

So a mesh can be good enough for movement and still be poor for stress. (Displacement errors are shares of the movement at the bottom end.)

![Error of the finite element answer for a hanging rod with 1, 2, 4 and 8 elements. The error in the largest stress is 50, 25, 12.5 and 6.25 %. The error in displacement is 25, 6.25, 1.56 and 0.39 %, so it falls much faster](images/ca-convergence.svg)

## The other methods
<!-- bite: 3f5afe36-8474-4f43-ba77-9e1f8a807c70 -->

**Finite difference (FDM)** — approximate derivatives on a structured grid. Simple, fast, and poor with complex geometry. Common in wave propagation and some CFD.

**Finite volume (FVM)** — integrate over control volumes, enforcing conservation cell by cell. **Conservative by construction**, which is why it dominates CFD.

**Boundary element (BEM)** — discretise only the boundary. Excellent for infinite domains (acoustics, soil–structure interaction), and it produces dense matrices, so it scales badly.

**Meshfree / SPH** — no mesh, just particles. Suited to extreme deformation, free surfaces, fragmentation. Less accurate, harder to impose boundary conditions.

**Isogeometric analysis** — use the CAD NURBS basis directly as shape functions. Removes the meshing step and the geometry approximation error. Promising, not yet mainstream.

**The split worth remembering: FEM for solids, FVM for fluids.** Both solve continuum equations; the difference is that conservation is structurally guaranteed in FVM, which matters more when the equations are conservation laws in the first place.

## Nonlinear and dynamic solution
<!-- bite: 1fb21bf6-1635-48cb-aadd-45a2a8006709 -->

**Nonlinear** — Newton–Raphson with load increments, as in [[continuum-mechanics/16-finite-deformation|Finite Deformation]]. The tangent stiffness is reformed each iteration.

## Nonlinear and dynamic solution: moving problems
<!-- bite: 6e5c22c2-785b-599b-b11a-0f34c7803d8e -->

When things move, there are two ways to step through time.

**Implicit** (Newmark, HHT) — solve a system each step. **Unconditionally stable**, so large time steps are allowed; each step is expensive. Use for structural dynamics, earthquake response, anything where the response is smooth and the duration is long.

**Explicit** (central difference) — no system solve; each step is cheap. **Conditionally stable** — the step must satisfy the Courant (CFL) condition:

$$\Delta t < \frac{L_{min}}{c}$$

the time for a wave to cross the smallest element. That's typically microseconds, so it's only viable for short events.

**Use explicit for:** impact, crash, blast, explosive forming, high-rate metal forming.
**Use implicit for:** everything slower.

**The practical consequence of CFL:** one tiny element anywhere in your mesh sets the global time step and can make an explicit analysis a hundred times more expensive. Mesh quality isn't just about accuracy — **in explicit dynamics, one bad element costs hours**. The usual way round it is mass scaling: making the smallest elements heavier than they really are.

## Worked example 3: the cost of one small element
<!-- bite: 3d86dce6-1258-5fe0-a567-21236ff2687b -->

A crash lasts 0.01 s. Sound travels through steel at about 5000 m/s. How many explicit steps are needed if the smallest element is 5 mm? And if one element is only 0.5 mm?

**Smallest element 5 mm:**

$$\begin{aligned}
\Delta t &= \dfrac{L_{min}}{c} &&\text{put the values in} \\
\Delta t &= \dfrac{0.005}{5000} &&\text{divide} \\
\Delta t &= 0.000001 \text{ s}
\end{aligned}$$

Steps: $0.01 \div 0.000001 = \mathbf{10\,000}$.

**One element of 0.5 mm:**

$$\begin{aligned}
\Delta t &= \dfrac{L_{min}}{c} &&\text{put the values in} \\
\Delta t &= \dfrac{0.0005}{5000} &&\text{divide} \\
\Delta t &= 0.0000001 \text{ s}
\end{aligned}$$

Steps: $0.01 \div 0.0000001 = \mathbf{100\,000}$. One small element made the whole run ten times longer.

![Two meshes of the same strip of steel. All elements 5 mm wide: a time step of 1 microsecond and 10 000 steps for a crash of 10 ms. With a single element 0.5 mm wide: 0.1 microseconds and 100 000 steps](images/ca-time-step.svg)

## Where results go wrong
<!-- bite: 1d6fb07f-9979-46ab-bece-9f6043c1d8af -->

In rough order of frequency:

1. **Wrong boundary conditions.** Over-constraining creates artificial stiffness and phantom reaction forces; under-constraining gives a singular stiffness matrix. **The most common error by a wide margin**
2. **No mesh convergence study.** A single mesh is an opinion
3. **Reading stress at a singularity.** Point loads, sharp corners, and constraint edges — all meaningless
4. **Wrong element type.** TET4 in bending
5. **Locking**, unrecognised
6. **Material model outside its valid range.** Linear elastic run predicting stress above yield, reported as though it means something
7. **Units.** Especially the mm–N–MPa vs m–N–Pa mix, and mass density in consistent units. A factor of $10^9$ is entirely achievable
8. **Ignoring geometric nonlinearity** where rotations exceed a few degrees → [[continuum-mechanics/16-finite-deformation|Finite Deformation]]

> **The habit that catches most of these: do a hand calculation first.** Estimate the deflection with $PL^3/3EI$ and the stress with $My/I$. If FE disagrees by a factor of ten, one of you is wrong — and it's usually the model. **A hand calculation is still the quickest independent check you have.** → [[continuum-mechanics/15-beams-and-structures|Beams and Structures]]

## Tools
<!-- bite: 65ff1496-75d4-4c47-9cc5-9027920bbf7e -->

**Commercial:** Abaqus (nonlinear, research-grade), ANSYS (broad), LS-DYNA (crashes), COMSOL (multiphysics), Nastran (aerospace heritage).

**Open source:** **CalculiX** (Abaqus-compatible input syntax), **Code_Aster**, **FEniCS** and **deal.II** (write the weak form directly — excellent for learning), **Elmer**, **OpenFOAM** (the CFD standard).

**To learn with:** **FEniCS** lets you write the weak form in near-mathematical notation and get a solution, so the code looks like the theory. Or write a small 2D linear-elastic FE solver yourself — element stiffness, assembly, boundary conditions, solve. It's a few hundred lines, and after it the software is no longer a mystery. [[finite-element-method/index|The Finite Element Method]] goes further into it.

## The honest note
<!-- bite: 3a0f8e1d-1277-4226-8083-bfe6c6c019f3 -->

Modern FE software will produce a smooth, colourful, professional-looking result for almost any input, including nonsense. There is no warning for a wrong material model, an unconverged mesh, or a boundary condition that doesn't exist in reality.

**The software solves the equations. Deciding whether they were the right equations is still your job**, and that is what the earlier lessons were for.

## Check your understanding
<!-- bite: e9042fb9-f227-5fde-a08a-616a4aece69f -->

1. <!-- q: exact id="d4450d60-6a21-507e-8f2c-32fdf5adcf78" answer="40000" -->
   A rod element has $E = 200\,000$ MPa, area 60 mm² and length 300 mm. What is its stiffness in N/mm?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   k &= \dfrac{EA}{L} &&\text{put the values in} \\
   k &= \dfrac{200\,000 \times 60}{300} &&\text{multiply} \\
   k &= \dfrac{12\,000\,000}{300} &&\text{divide} \\
   k &= 40\,000 \text{ N/mm}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="bf28989f-432f-5441-88b3-fdbb23f767f6" answer="6" -->
   Two springs in a line, 30 N/mm and 60 N/mm, are fixed at the left and pulled with 120 N at the right end. How far does the right end move, in mm?

   <details><summary>Answer</summary>

   Each spring carries the full 120 N. The first stretches $120 \div 30 = 4$ mm and the second $120 \div 60 = 2$ mm. The end moves $4 + 2 = 6$ mm.

   </details>

3. <!-- q: mcq id="8a621d0e-de35-50bf-805d-2e5b599d6eb6" -->
   You refine the mesh three times and the peak stress at a sharp inside corner goes 200, 290, 410 MPa. What should you conclude?

   - [ ] 410 MPa is the answer
   - [ ] refine once more and use that
   - [x] the stress there is singular, so the number means nothing
   - [ ] the material is too weak

   <details><summary>Answer</summary>

   At a perfectly sharp corner the exact stress is infinite, so it climbs for ever as the mesh gets finer. Model the real rounded corner, or read the stress a little way off.

   </details>

4. <!-- q: mcq id="adac2b4a-7717-5d63-b641-92ae6e08be2d" -->
   A rubber seal modelled with ordinary elements hardly moves, ten times less than in the test. What is the likely cause?

   - [x] volumetric locking
   - [ ] hourglassing
   - [ ] a time step that is too long
   - [ ] too many elements

   <details><summary>Answer</summary>

   Rubber keeps its volume, and ordinary elements can't change shape without a small change of volume, so they lock. Hourglassing does the opposite: it makes the mesh too floppy.

   </details>

5. <!-- q: exact id="31d88d83-ce09-5aa1-b906-08d7ffe0bedd" answer="0.4" -->
   The smallest element in a steel mesh is 2 mm, and waves travel at 5000 m/s. What is the longest stable explicit time step in microseconds (millionths of a second)?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \Delta t &= \dfrac{L_{min}}{c} &&\text{put the values in} \\
   \Delta t &= \dfrac{0.002}{5000} &&\text{divide} \\
   \Delta t &= 0.0000004 \text{ s}
   \end{aligned}$$

   That is 0.4 microseconds.

   </details>

6. <!-- q: open id="480eef4c-0bf4-5a0d-83c9-92e359ff9037" -->
   What is the difference between verification and validation? Give one check for each.

   <details><summary>Answer</summary>

   Verification asks whether the equations were solved correctly: refine the mesh and see whether the answer still changes, or check that the reactions add up to the load. Validation asks whether they were the right equations: compare with a real test, or check that the material model holds at the stress reached. A result can pass the first and fail the second.

   </details>

## Before moving on
<!-- bite: bda22fbb-5feb-5692-91c6-3cb2570fe374 -->

You can solve a small finite element problem by hand, and you know what to check before you trust a big one. **Next:** [[continuum-mechanics/20-conservation-laws-for-a-control-volume|20 — Conservation Laws for a Control Volume]]: the balance laws again, this time for a fixed region that material flows through.

## Related
<!-- bite: 4d270692-ed7d-455c-8d03-ab2fbf5462fe -->
- [[continuum-mechanics/14-linear-elasticity|Linear Elasticity]] — the energy principle FEM implements
- [[continuum-mechanics/16-finite-deformation|Finite Deformation]] — nonlinear solution
- [[continuum-mechanics/15-beams-and-structures|Beams and Structures]] — the hand calculations that check FE
- [[mathematics/07-applied-and-computational/01-numerical-methods/07-linear-systems-1|Linear Systems 1]] — the solvers underneath
- [[finite-element-method/index|The Finite Element Method]] — a whole subject on it
- [[continuum-mechanics/index|Continuum mechanics map]]

## About this lesson
<!-- bite: 6443ced2-e7c0-4c8a-8bef-f5a63eb0710c -->

**Level:** Advanced. **Covers:** How the PDEs actually get solved, and the failure modes that make a plausible-looking result wrong.
