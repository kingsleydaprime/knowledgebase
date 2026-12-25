---
id: 4761e608-6ee5-40b1-b5cd-c88350658aaa
---

# Kinematics of Deformation

**Kinematics of deformation is describing how a body moves and changes shape, without asking yet what forces caused it.**

## Before you start
<!-- bite: 2ced0a95-78a7-43eb-95b0-c2d6dbb7ee93 -->

You should have worked through [[continuum-mechanics/07-field-identities-in-index-notation|07 — Field Identities in Index Notation]] and [[continuum-mechanics/02-index-notation-and-tensors-3|02 — Index Notation and Tensors 3]]. You need ordinary partial derivatives; nothing here asks what caused the motion.

After this lesson you will be able to:

1. write a motion $\mathbf{x} = \boldsymbol{\chi}(\mathbf{X}, t)$ and its displacement, and say what Lagrangian and Eulerian descriptions each are;
2. compute a material derivative and an acceleration from a velocity field;
3. compute $\mathbf{F}$, the Jacobian $J$ and stretched fibres $d\mathbf{x} = \mathbf{F}\,d\mathbf{X}$;
4. split $\mathbf{F} = \mathbf{R}\mathbf{U}$ and name the principal stretches;
5. split $\mathbf{L} = \mathbf{D} + \mathbf{W}$, find the vorticity, and say when the small-strain simplification holds.

## What kinematics of deformation is
<!-- bite: e6a05d25-70fc-4023-9d81-8dd7b01e5f1e -->

How do you describe a squeeze without asking what caused it? It is pure geometry: you compare the body before and after, like a sponge before and after you squeeze it.

## Think of it like this
<!-- bite: 125a4f81-3947-4b12-b9b2-34f5cbc2f12f -->

Two photographs of a stretching rubber band. Ink dots on the band keep their names in both photos — that is $\mathbf{X}$, the label that never changes. Where each dot sits in the second photo is $\mathbf{x}$. Kinematics is only measuring between the two photos; it never asks what pulled the band.

Where it stops matching: a river has no first photo worth keeping, because its dots swap places all the time. Fluids therefore describe the river at fixed places (Eulerian), not the dots.

## The two configurations
<!-- bite: 76b96e39-ee83-4698-a533-c4bce2357971 -->

A body occupies a region of space. It moves and deforms. To describe that, you need two pictures:

```text
   REFERENCE (undeformed)              CURRENT (deformed)
        t = 0                              t = t
    ┌─────────┐                          ╱────────╲
    │  •  X   │        χ(X, t)          ╱   • x    ╲
    │         │      ──────────→       │            │
    └─────────┘                         ╲__________╱

    material coordinates X              spatial coordinates x
```

## Labels, the motion and the displacement
<!-- bite: 912e15f5-6928-4350-b145-812b9ae5b07c -->

**$\mathbf{X}$** labels a material particle — its position in the reference configuration. It's a *name* for a bit of material, and it never changes.

**$\mathbf{x}$** is where that particle is *now*.

The **motion** is the map between them:

$$\mathbf{x} = \boldsymbol{\chi}(\mathbf{X}, t)$$

Everything in kinematics is a statement about this map.

**The displacement** is the difference:

$$\mathbf{u}(\mathbf{X}, t) = \mathbf{x} - \mathbf{X}$$

## Lagrangian vs Eulerian
<!-- bite: 718b0c5f-d2c4-4e9d-8e51-ca5154a37e80 -->

The same field can be written as a function of $\mathbf{X}$ or of $\mathbf{x}$, and the choice is the difference between two whole traditions.

**Lagrangian (material) description** — quantities as functions of $(\mathbf{X}, t)$. *"What is the temperature of this particular particle?"*

Natural for **solids**: you care about a specific piece of steel, the reference configuration is a real remembered state, and the material has a history.

**Eulerian (spatial) description** — quantities as functions of $(\mathbf{x}, t)$. *"What is the temperature at this location?"*

Natural for **fluids**: tracking individual water molecules is absurd, there's no meaningful reference configuration, and you care about the flow field.

> **Solid mechanics is Lagrangian. Fluid mechanics is Eulerian.** That single fact explains most of the notational difference between the two fields, and why they look like separate subjects despite sharing the same balance laws.

## The material derivative
<!-- bite: 14c094b4-52dc-434b-94d9-8a4ea5abb1e6 -->

The bridge between the two descriptions, and the first genuinely subtle idea.

Suppose you want the rate of change of temperature **for a given particle**, but temperature is written as a spatial field $T(\mathbf{x}, t)$. The particle is moving, so it samples different locations:

$$\frac{D T}{D t} = \underbrace{\frac{\partial T}{\partial t}}_{\text{local}} + \underbrace{v_j \frac{\partial T}{\partial x_j}}_{\text{convective}}$$

**Local term** — the field is changing at this fixed location.
**Convective term** — the particle is moving into a region where the field differs.

The standard physical example: stand in a river with a thermometer. $\partial T/\partial t$ is the water at your position warming. $\mathbf{v}\cdot\nabla T$ is you drifting downstream into warmer water. The **material derivative** $DT/Dt$ is what the thermometer actually reads.

## Acceleration, and steady flow that still accelerates
<!-- bite: 627e4eca-b945-404d-a3b8-a236f2c5ec70 -->

**Acceleration is the case that matters:**

$$a_i = \frac{Dv_i}{Dt} = \frac{\partial v_i}{\partial t} + v_j\frac{\partial v_i}{\partial x_j}$$

That second term is **nonlinear in velocity**, and it is the reason fluid dynamics is hard. Navier–Stokes would be a manageable linear PDE without it; with it you get turbulence, and a Millennium Prize problem. → [[continuum-mechanics/17-viscous-fluids-and-navier-stokes|Navier–Stokes]]

**Steady flow does not mean zero acceleration.** In a converging nozzle at steady state, $\partial \mathbf{v}/\partial t = 0$ everywhere and fluid still accelerates, because it moves into a region of higher velocity. That's the convective term, and it catches people every time.

## Worked example: following a particle through a temperature field
<!-- bite: ec3e3d2d-4c05-4f80-95c2-8df50bc1364c -->

**What we know:** $\theta(x_1, t) = 20 + 2x_1 - t$, and the particle labelled $X_1 = 5$ moves with $v_1 = 1$, so its position is $x_1 = 5 + t$.

1. **Local term:** at the fixed point $x_1 = 5$, $\theta = 30 - t$, so $\partial\theta/\partial t = -1$: the field itself is cooling there.
2. **Convective term:** $v_1\,\partial\theta/\partial x_1 = 1 \times 2 = 2$: the particle moves into hotter space faster than the field cools.
3. **Material derivative:** $D\theta/Dt = -1 + 2 = 1$. Check by following the particle: $\theta = 20 + 2(5 + t) - t = 30 + t$, which gives 30, 31, 32, 33 at $t = 0, 1, 2, 3$.

## Seeing the material derivative
<!-- bite: 02bb9b5c-de74-4d11-8e99-d58b44e2bca2 -->

![Temperature θ = 20 + 2x₁ − t. Following one particle, X₁ = 5, whose position is x₁ = 5 + t, the temperature goes 30, 31, 32, 33: it rises at rate 1. Watching the same point in space, x₁ = 5, θ falls at rate 1, while the particle moving into hotter space adds v·grad θ = 2. Total: −1 + 2 = 1.](images/cn-material-deriv.svg)

**Read it:** the blue line climbs (following the particle) while the orange line falls (fixed in space). The material derivative is the blue one — the thermometer travelling with the particle reads that.

## The deformation gradient
<!-- bite: 010f0107-301a-4acf-949d-0e62e8b250e7 -->

**The central object of finite-deformation kinematics.** Everything else is built from it.

$$F_{iJ} = \frac{\partial x_i}{\partial X_J}$$

It maps an infinitesimal material line element from the reference configuration to the current one:

$$d\mathbf{x} = \mathbf{F}\,d\mathbf{X}$$

![One motion, x₁ = 1.5X₁ + 0.5X₂, x₂ = X₂, so F = ((1.5, 0.5), (0, 1)). Left, the reference configuration: a unit square with fibres dX = (1, 0) and (0, 1). Right, the current configuration: the square becomes a parallelogram. F sends (1, 0) to (1.5, 0), stretched by 1.5, and (0, 1) to (0.5, 1), stretched to length 1.118 and tilted 26.6°. The area grows by det F = 1.5](images/cm-configurations.svg)

## Indices, displacement form and the Jacobian
<!-- bite: b0c02d91-2897-41a1-9faa-0566be9a0bf9 -->

Note the mixed indices — lowercase $i$ for current, uppercase $J$ for reference. **$\mathbf{F}$ is a two-point tensor**, with one foot in each configuration. That's unusual and it's why it doesn't behave like the tensors in note 02 under a single rotation.

In terms of displacement:

$$\mathbf{F} = \mathbf{I} + \frac{\partial \mathbf{u}}{\partial \mathbf{X}} = \mathbf{I} + \nabla_0\mathbf{u}$$

**The Jacobian** is its determinant:

$$J = \det \mathbf{F} = \frac{dV}{dV_0}$$

the ratio of deformed to undeformed volume. Two facts follow immediately:

- **$J > 0$ always.** $J = 0$ means a volume collapsed to nothing; $J < 0$ means the material turned inside out. Both are physically impossible, and a finite-element solver reporting a negative Jacobian is telling you an element has inverted — usually a sign the mesh or the load step is wrong
- **Incompressible ⟺ $J = 1$.** That's the exact statement of incompressibility, and it becomes a constraint you enforce

## Polar decomposition
<!-- bite: fa29a407-fe3c-477f-897f-4b2658e3af28 -->

$\mathbf{F}$ contains both stretch and rotation, mixed together. Separating them is essential, because **rotation must not produce stress** — spinning a body doesn't deform it.

Every $\mathbf{F}$ with $J > 0$ decomposes uniquely:

$$\mathbf{F} = \mathbf{R}\,\mathbf{U} = \mathbf{V}\,\mathbf{R}$$

- $\mathbf{R}$ is a **rotation** (orthogonal, $\det = 1$)
- $\mathbf{U}$ is the **right stretch tensor** (symmetric, positive definite) — stretch first, then rotate
- $\mathbf{V}$ is the **left stretch tensor** — rotate first, then stretch

```text
      U (stretch)          R (rotate)
 □ ──────────────→ ▭ ──────────────→ ◊
        or
      R (rotate)           V (stretch)
 □ ──────────────→ ◇ ──────────────→ ◊
```

Same final state, different order.

## Why strain measures drop the rotation
<!-- bite: 4329aa32-3c8d-4efc-923b-0d60327b5d45 -->

> **This decomposition is why strain measures are built from $\mathbf{F}^T\mathbf{F}$ rather than $\mathbf{F}$.** Since $\mathbf{F}^T\mathbf{F} = \mathbf{U}^T\mathbf{R}^T\mathbf{R}\mathbf{U} = \mathbf{U}^2$, the rotation cancels — leaving pure stretch. A constitutive law written in terms of $\mathbf{C} = \mathbf{F}^T\mathbf{F}$ automatically produces no stress under rigid rotation, which is the requirement of **material frame indifference**. → [[continuum-mechanics/09-strain-measures|Strain Measures]]

The eigenvalues of $\mathbf{U}$ are the **principal stretches** $\lambda_1, \lambda_2, \lambda_3$ — the stretch ratios along three orthogonal material directions. A stretch of 1 means unchanged; 1.5 means 50% longer.

Computing $\mathbf{R}$ and $\mathbf{U}$ requires a matrix square root, which is why in practice you work with $\mathbf{C} = \mathbf{U}^2$ directly and avoid the decomposition.

## Seeing the polar decomposition
<!-- bite: cc5a1af5-777c-42b8-b9b5-d3e238150c80 -->

![Polar decomposition F = RU: the unit square is first stretched by U = diag(2, 1), doubling its width with no rotation, then turned 90° by R. The stretch carries all the strain; the rotation carries none.](images/ssg431-polar.svg)

## The velocity gradient
<!-- bite: c4a3a48f-6f3a-448b-bf30-1b65c08e3094 -->

The rate-based counterpart, and the one fluids need:

$$L_{ij} = \frac{\partial v_i}{\partial x_j} = \dot{\mathbf{F}}\mathbf{F}^{-1}$$

Split it, using the symmetric/antisymmetric decomposition from [[continuum-mechanics/02-index-notation-and-tensors-3|Index Notation and Tensors 3]]:

$$\mathbf{L} = \underbrace{\mathbf{D}}_{\text{rate of deformation}} + \underbrace{\mathbf{W}}_{\text{spin}}$$

$$D_{ij} = \tfrac{1}{2}(v_{i,j} + v_{j,i}) \qquad\qquad W_{ij} = \tfrac{1}{2}(v_{i,j} - v_{j,i})$$

**$\mathbf{D}$ is actual deformation rate** — stretching and shearing. **$\mathbf{W}$ is rigid rotation rate** and causes no deformation at all.

**This is the split that makes Newtonian fluids work.** Viscous stress depends on $\mathbf{D}$ and not on $\mathbf{W}$ — a fluid in solid-body rotation (a bucket of water spun up to steady state) has $\mathbf{D} = 0$ and experiences no viscous stress, despite $\mathbf{L} \neq 0$. If viscous stress depended on $\mathbf{L}$, rotating a bucket would heat the water, which it doesn't.

## Vorticity
<!-- bite: e013b14a-7dbc-4c01-a210-b0623813e400 -->

The **vorticity** is the axial vector of $\mathbf{W}$:

$$\boldsymbol{\omega} = \nabla \times \mathbf{v}$$

and $\boldsymbol{\omega} = 2 \times$ the local angular velocity. Vorticity is the central object of much of fluid dynamics — it's what tornadoes, wingtip vortices and turbulent eddies are made of.

## Compatibility
<!-- bite: 12e64b79-7f86-4a1f-8062-31c1dadf10b2 -->

A subtlety worth knowing exists.

If you're given a displacement field $\mathbf{u}$, you can always compute a strain field. **The reverse is not true** — an arbitrary symmetric tensor field is not necessarily the strain of any continuous displacement field.

Six strain components come from three displacement components, so they're over-determined: there are constraints. The **compatibility conditions** (in small strain, $\varepsilon_{ij,kl} + \varepsilon_{kl,ij} - \varepsilon_{ik,jl} - \varepsilon_{jl,ik} = 0$) are what a strain field must satisfy to correspond to a real, gap-free, overlap-free deformation.

**Physically:** an incompatible strain field would tear the material or make it overlap itself.

This matters when you solve in terms of stress rather than displacement, and it's the reason **displacement-based finite elements are the default** — assume a continuous displacement field, and compatibility is satisfied automatically. → [[continuum-mechanics/19-computational-methods-and-fem|FEM]]

## The small-strain simplification
<!-- bite: 18cd7793-01f8-43cb-ad5a-c084fd5d60f1 -->

Almost everything above collapses when displacement gradients are small ($|\nabla \mathbf{u}| \ll 1$, in practice under ~1%):

- The reference and current configurations become interchangeable — you can write equilibrium on the undeformed geometry
- $\mathbf{F} \approx \mathbf{I}$, and all strain measures coincide
- The material derivative's convective term becomes negligible for solids
- Everything becomes **linear**, so superposition works

**That last point is why linear elasticity is tractable at all** — you can solve for one load case and add. → [[continuum-mechanics/14-linear-elasticity|Linear Elasticity]]

**When it fails:** rubber, biological tissue, metal forming, buckling, and anything with large rotations. A cantilever tip deflecting 30% of its length has small *strains* and large *rotations*, and the small-strain tensor gets it wrong — a rigid rotation registers as spurious strain. That's the case for finite deformation. → [[continuum-mechanics/16-finite-deformation|Finite Deformation]]

## Common pitfalls
<!-- bite: 6774b0d8-c033-4c85-99d8-733387d310fb -->

1. **Steady flow with accelerating fluid.** $\partial\mathbf{v}/\partial t = \mathbf{0}$ only says the field at a fixed point is not changing. The particles still accelerate through the convective term.
2. **A negative Jacobian blamed on the material.** $J < 0$ means the motion turned the material inside out — in a solver it means an inverted element, a bad mesh or too big a load step, never a real deformation.
3. **Rotation read as strain.** $\mathbf{F}$ contains the rotation $\mathbf{R}$. Only $\mathbf{F}^\mathsf{T}\mathbf{F} = \mathbf{U}^2$ is strain-like; that is why [[continuum-mechanics/09-strain-measures|09]] builds every strain measure from it.
4. **Swapping $\mathbf{X}$ and $\mathbf{x}$.** $\mathbf{X}$ is a particle's permanent name; $\mathbf{x}$ moves. Writing a material law in $\mathbf{x}$ mixes the two descriptions [[continuum-mechanics/10-kinematics-and-strain-by-hand|lesson 10]] works through by hand.

## Check your understanding
<!-- bite: 5489a30d-b7ad-4c6b-90bf-0cd314fb308d -->

1. <!-- q: mcq id="a10d1599-76b0-4793-bd44-984af8095d2f" -->
   A motion has $\mathbf{F} = \operatorname{diag}(2, \tfrac12, 1)$. What is $J$, and is the motion volume-preserving?

   - [x] $J = 1$: yes, incompressible
   - [ ] $J = 2$: the volume doubled
   - [ ] $J = 0$: the volume collapsed
   - [ ] $J = \tfrac52$: the lengths added up

   <details><summary>Answer</summary>

   $J = \det\mathbf{F} = 2 \times \tfrac12 \times 1 = 1$, so $dV = dV_0$: every volume is preserved while lengths trade places.

   </details>

2. <!-- q: mcq id="80f9aaa8-bfd3-494a-9072-7f63f6323fe6" -->
   A flow is steady: $\partial\mathbf{v}/\partial t = \mathbf{0}$ everywhere. A particle in a converging nozzle still accelerates. Why?

   - [ ] It cannot; steady means no acceleration
   - [x] The convective term $v_j\,\partial v_i/\partial x_j$ is not zero: the particle moves into faster fluid
   - [ ] The material derivative is undefined for steady flow
   - [ ] Gravity acts only on unsteady flow

   <details><summary>Answer</summary>

   $a_i = \partial v_i/\partial t + v_j v_{i,j}$. The first term vanishes, the second does not: following the particle, its speed rises as the nozzle narrows.

   </details>

3. <!-- q: open id="7d3d2e8d-2ae5-40a4-a710-b4be4aed4fe6" -->
   For $\theta(x_1,t) = 20 + 2x_1 - t$ and the particle $x_1 = 5 + t$, compute $D\theta/Dt$ two ways: from the formula, and by following the particle. Say what each term means.

   <details><summary>Answer</summary>

   Formula: $\partial\theta/\partial t = -1$ (the field cools at a fixed point) and $v_1\partial\theta/\partial x_1 = 2$ (the particle moves into hotter space), giving $D\theta/Dt = 1$. Following the particle: $\theta = 30 + t$, whose rate is also 1.

   </details>

4. <!-- q: open id="8780c138-ebd7-41cd-b16c-974cdf1c493c" -->
   Why is no strain measure built directly from $\mathbf{F}$, and what quantity is used instead?

   <details><summary>Answer</summary>

   $\mathbf{F} = \mathbf{R}\mathbf{U}$ mixes rotation with stretch, and pure rotation must give no strain. $\mathbf{F}^\mathsf{T}\mathbf{F} = \mathbf{U}^2$ cancels $\mathbf{R}$, leaving stretch only — so every measure in [[continuum-mechanics/09-strain-measures|09]] starts from $\mathbf{C} = \mathbf{F}^\mathsf{T}\mathbf{F}$.

   </details>

## Before moving on
<!-- bite: b9d5110b-5610-461f-9c66-cdbb7ba59889 -->

You can describe a motion, follow a particle through a field, and take the rotation out of $\mathbf{F}$. **Next:** [[continuum-mechanics/09-strain-measures|09 — Strain Measures]]: turning the deformation gradient into a number for how much the material is stretched.

## Related
<!-- bite: 83196133-b793-4f6d-8107-72ec12688f71 -->
- [[continuum-mechanics/09-strain-measures|Strain Measures]] — quantifying what $\mathbf{F}$ describes
- [[continuum-mechanics/12-conservation-laws|Conservation Laws]] — where the material derivative earns its keep
- [[continuum-mechanics/17-viscous-fluids-and-navier-stokes|Navier–Stokes]] — $\mathbf{D}$ in action
- [[continuum-mechanics/10-kinematics-and-strain-by-hand|Kinematics and Strain by Hand]] — inverting a motion, $\mathbf{F}$ and polar decomposition with numbers
- [[continuum-mechanics/index|Continuum mechanics map]]

## About this lesson
<!-- bite: f5abf060-2417-427d-ac81-0d498e5fb24d -->

**Level:** Intermediate → Advanced. **Covers:** Describing motion without any physics. Pure geometry, and the source of most of the field's notational baggage.
