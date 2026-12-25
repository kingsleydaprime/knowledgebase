---
id: 1a38f540-418b-4d7e-8847-3366388c5e90
---

# What Continuum Mechanics Is

**Continuum mechanics is the study of materials treated as continuously distributed, so every point has a density, a velocity and a stress that vary smoothly.**

## What continuum mechanics assumes
<!-- bite: f9be4d69-086e-4601-873b-281492040fa3 -->

Is matter really smooth?

Matter is atoms with space between them. Continuum mechanics ignores that entirely and treats material as **continuously distributed** — every point in a body has a density, a velocity, a stress, and these vary smoothly.

That's obviously false at small enough scale, and it's the assumption that makes the whole field work.

The justification is **separation of scales**. Define density at a point as the mass in a small volume around it, divided by that volume:

$$\rho(\mathbf{x}) = \lim_{\Delta V \to V^*} \frac{\Delta m}{\Delta V}$$

Shrink $\Delta V$ and you see three regimes:

```text
density
  │        ╱╲                              ← too small: individual atoms,
  │       ╱  ╲                                wild fluctuations
  │  ╲╱╲╱     ╲___________________         ← the plateau: the REV
  │                              ╲___      ← too large: real variation
  └──────────────────────────────────────→ ΔV
     atomic    representative     body
               elementary volume
```

The plateau is the **representative elementary volume (REV)** — large enough to average over many molecules, small enough to be "a point" relative to the body. The theory works when that plateau exists.

**Where it breaks:**

- **Rarefied gases** — at high altitude the mean free path approaches the body size. The **Knudsen number** $Kn = \lambda / L$ tells you: $Kn \lesssim 0.01$ and continuum is fine; above ~0.1 you need kinetic theory
- **Nanoscale** — a 5 nm film is tens of atoms thick. Molecular dynamics territory
- **Granular materials** — sand is a continuum at the scale of a beach and discrete at the scale of a grain
- **Cracks** — a crack tip has a stress singularity in continuum theory, which is the theory announcing it's outside its domain. Fracture mechanics works around this → [[continuum-mechanics/18-failure-and-yield|Failure and Yield]]

**What you gain** is enormous: the machinery of calculus. Fields, derivatives, integrals, and PDEs instead of $10^{23}$ coupled ODEs.

## Solids and fluids are the same theory
<!-- bite: 7d31451b-f199-4233-be47-153b6c39ee11 -->

The structural insight worth having early. Both obey the same conservation laws:

$$\text{mass} \quad \text{momentum} \quad \text{angular momentum} \quad \text{energy}$$

Those give you equations relating stress to motion, and they're **the same equations for steel, water, air, blood, and rock**. → [[continuum-mechanics/12-conservation-laws|Conservation Laws]]

The equations are also **underdetermined** — more unknowns than equations. What closes the system is a **constitutive model**: a statement about how _this particular material_ responds to deformation. → [[continuum-mechanics/13-constitutive-models|Constitutive Models]]

|                     | Solid                                               | Fluid                                                     |
| ------------------- | --------------------------------------------------- | --------------------------------------------------------- |
| Responds to         | **how much** you deform it (strain)                 | **how fast** you deform it (strain rate)                  |
| Constitutive law    | $\boldsymbol{\sigma} = f(\boldsymbol{\varepsilon})$ | $\boldsymbol{\sigma} = f(\dot{\boldsymbol{\varepsilon}})$ |
| At rest under shear | holds a deformed shape                              | keeps flowing                                             |
| Simplest model      | Hooke's law                                         | Newtonian viscosity                                       |

**That's the entire distinction.** A fluid is a material that cannot resist shear at rest; a solid can. Everything else — the balance laws, the stress tensor, the kinematics — is shared.

Which is why the same course covers Navier–Stokes and beam bending, and why **viscoelastic** materials (polymers, biological tissue, asphalt) are genuinely awkward: they're both, depending on timescale. Silly putty bounces and also flows.

## The three ingredients
<!-- bite: a5513a07-a1ec-4ae6-9ae1-cacf6df5492e -->

Every problem in this field is assembled from three parts, and knowing which one you're missing is most of getting unstuck:

**1. Kinematics** — the geometry of deformation. How do you describe motion and quantify "how much has this deformed"? No physics, just geometry. → [[continuum-mechanics/08-kinematics-of-deformation|08]], [[continuum-mechanics/09-strain-measures|09]]

**2. Balance laws** — conservation of mass, momentum, energy. Physics, and **material-independent**. → [[continuum-mechanics/12-conservation-laws|12]]

**3. Constitutive models** — how this material relates stress to deformation. Material-specific, and **empirical**. → [[continuum-mechanics/13-constitutive-models|13]]

```text
kinematics  +  balance laws  +  constitutive model  =  a solvable problem
 (geometry)      (physics)        (the material)
```

The balance laws are as close to certain as anything in engineering. **The constitutive model is where the modelling error lives**, and it's the part chosen rather than derived. When a simulation is wrong by a factor of three, look there first.

## Why tensors
<!-- bite: d8fa4cc6-c245-4df9-a3af-4da3eaee78f1 -->

You cannot avoid them, so it's worth knowing why.

Consider stress. At a point inside a loaded body, cut an imaginary plane and ask what force the material on one side exerts on the other. **The answer depends on which plane you chose.**

A horizontal cut through a beam under bending sees mostly shear. A vertical cut sees mostly normal stress. Same point, different answers.

So stress is not a number and not a vector — it's an object that **takes a plane orientation and returns a traction vector**. That's a linear map from vectors to vectors: a second-order tensor.

$$\mathbf{t}(\mathbf{n}) = \boldsymbol{\sigma}\,\mathbf{n}$$

Nine components in 3D (six independent, by symmetry). Not because someone wanted it complicated — because the physical quantity genuinely has that many degrees of freedom. → [[continuum-mechanics/02-index-notation-and-tensors|Index Notation and Tensors]]

Same for strain, and for the deformation gradient.

## The two viewpoints
<!-- bite: edd04215-4397-4cb2-9f93-c49876db7385 -->

A recurring source of confusion, so it's worth naming now.

**Lagrangian (material)** — follow a particle. "Where is _this bit of material_ now?" Natural for solids, where you care about a specific piece of steel.

**Eulerian (spatial)** — watch a fixed point in space. "What's the velocity _at this location_ right now?" Natural for fluids, where tracking individual water molecules is absurd.

Both describe the same physics. Solid mechanics is usually Lagrangian, fluid mechanics usually Eulerian, and **the translation between them is where a lot of the notation comes from** — the material derivative, the two stress measures, the several strain measures. → [[continuum-mechanics/08-kinematics-of-deformation|Kinematics]]

## The simplifying assumptions
<!-- bite: 7ccce2d5-b446-4ef0-aedc-a53c3be695e8 -->

Most engineering practice is continuum mechanics plus assumptions that make it tractable. Knowing which are active is the skill:

**Small strain** — deformations under ~1%. Lets you use the linearised strain tensor and ignore the difference between deformed and undeformed geometry. **This one assumption removes most of the difficulty**, and it's why undergraduate solid mechanics is manageable. → [[continuum-mechanics/16-finite-deformation|Finite Deformation]] is what happens without it.

**Linear elasticity** — stress proportional to strain, fully reversible. True for metals below yield, false for rubber, soil, and anything plastic.

**Isotropy** — same properties in every direction. True for most metals, false for wood, composites, bone, and rolled sheet.

**Homogeneity** — same properties everywhere.

**Incompressibility** — density constant. Excellent for liquids and for gases below Mach 0.3.

Every textbook formula you've used carries some subset of these. **The formula isn't wrong; the assumptions are.** Being able to name them is the difference between using a result and understanding it.

## Where this is used
<!-- bite: 45f73b2d-2963-441d-8104-6aede4d77613 -->

- **Structural analysis** — will this hold? → beams, plates, FEM
- **Fluid dynamics** — aerodynamics, pipe flow, weather, blood flow
- **Manufacturing** — forming, casting, injection moulding, additive
- **Geomechanics** — soil, rock, earthquakes
- **Biomechanics** — tissue, implants, cardiovascular
- **Computer graphics** — cloth, hair, fluid and soft-body simulation are all this, with speed prioritised over accuracy
- **Robotics** — [[robotics/index|soft robotics]] and compliant mechanisms are continuum problems

## Reading this track
<!-- bite: 072554bd-1d32-4255-bec2-1e80e8a5db95 -->

The order is deliberate: **kinematics before stress before balance laws before constitutive models**, because each genuinely needs the previous. The lessons up to [[continuum-mechanics/13-constitutive-models|Constitutive Models]] are the foundation and can't be skipped. The ones after it are applications, and you can take what you need.

**The prerequisite is multivariable calculus and linear algebra** — partial derivatives, divergence, gradient, matrices, eigenvalues. [[machine-learning/07-linear-algebra-calculus-and-optimisation/index|The vault's maths notes]] cover these at the level ML needs, which is a floor rather than enough; tensor calculus and PDEs are a genuine gap.

## Check your understanding
<!-- bite: 07e07397-30c5-4cc9-9d73-1cfdd7b4a662 -->

1. <!-- q: open id="3c60bd15-7f4c-4cee-b7e6-dedf7600c204" -->
   Why does the calculated density jump about wildly when the sampling volume $\Delta V$ is smaller than the representative elementary volume (REV)?

   <details><summary>Answer</summary>

   So small a volume holds only a few molecules, so one molecule moving in or out changes the mass inside by a large share. An REV holds enough molecules for the average to stay steady.

   </details>

2. <!-- q: open id="213ff420-7ddd-406d-a826-5f7cd99be2ee" -->
   What is the difference between how a solid and a fluid respond to a shear stress?

   <details><summary>Answer</summary>

   A solid resists how much it is deformed (strain), so it can hold a deformed shape at rest. A fluid resists how fast it is deformed (strain rate), so it keeps flowing for as long as the shear acts.

   </details>

3. <!-- q: open id="b6e9b57c-166a-45d8-878f-8116f2297a0a" -->
   A simulation is wrong by a factor of three. Of kinematics, the balance laws and the constitutive model, which do you suspect first, and why?

   <details><summary>Answer</summary>

   The constitutive model. Kinematics is geometry and the balance laws hold for every material, but the constitutive model is chosen to fit one material from measurements, so that is where most modelling error enters.

   </details>

---

## Related
<!-- bite: c531c512-7625-4a61-8ee3-efa92d966987 -->

- [[continuum-mechanics/02-index-notation-and-tensors|Index Notation and Tensors]] — the language
- [[continuum-mechanics/13-constitutive-models|Constitutive Models]] — where the modelling error lives
- [[hardware/01-electricity|Hardware: Electricity]] — the other physical domain here
- [[continuum-mechanics/index|Continuum mechanics map]]

## About this lesson
<!-- bite: edc668ec-4217-4a45-8d78-c968b0520a6e -->

**Level:** Intermediate. **Covers:** The one modelling assumption the whole field rests on, when it holds, and why solids and fluids turn out to be the same theory with different closures.
