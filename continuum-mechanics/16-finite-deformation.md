---
id: e3248860-64c9-4cb4-8b24-5446ddbff90c
---

# Finite Deformation

**Finite deformation is the theory you need when a material bends, stretches or turns too much for the simple small-change rules to work.**

## Before you start
<!-- bite: b6ae0583-14ea-5ee9-814b-61df6f66f835 -->

You should have worked through [[continuum-mechanics/13-constitutive-models|13 — Constitutive Models]], and remember the deformation gradient from [[continuum-mechanics/08-kinematics-of-deformation|lesson 08]] and Green–Lagrange strain from [[continuum-mechanics/09-strain-measures|lesson 09]].

After this lesson you will be able to:

1. decide when the small-change rules are no longer safe;
2. work out the false strain that a rotation creates;
3. find the force in a stretched rubber band;
4. explain why a stress rate must be chosen with care;
5. solve a small nonlinear problem with Newton's method.

## What finite deformation is
<!-- bite: 7309c4d8-3e00-4a7f-a1bd-f30c89a9976d -->

Beam theory and Hooke's law both assumed that the part hardly moves. What if it moves a lot? Then the shape we started with and the shape we have now are different, and we must always say which one we mean.

> **Finite deformation theory describes motions in which the strains, the rotations or both are too large for the difference between the undeformed and deformed shapes to be ignored.**

"Finite" here doesn't mean "it ends". It means "not tiny".

## Think of it like this
<!-- bite: f2e8363a-6cbf-5e1a-b6da-2ce6c13af457 -->

Stretch a rubber band to twice its length: that is a big stretch. Now bend a thin plastic ruler far over: it hardly stretches at all, but its end has turned a long way. The small-change rules get both of them wrong.

![Two shapes that small-change rules get wrong. Left, a rubber band stretched to twice its length, a big stretch. Right, a thin ruler bent far over: every bit of it is hardly stretched, but its end has turned a long way](images/ca-ruler.svg)

Where it stops matching: you can see these two. In a real part, a turn of a few degrees is easy to miss and is already enough to spoil the answer.

## When you need it
<!-- bite: bd33e34e-046a-4dfe-a87f-5b394127a41a -->

Four situations force finite-deformation theory, and only the first is obvious:

**1. Large strains.** Rubber, biological tissue, foams, metal forming. Strains of 100–700%, where the distinction between strain measures is enormous. → [[continuum-mechanics/09-strain-measures|Strain Measures]]

**2. Large rotations with small strains.** The one people miss. A fishing rod, a leaf spring, a deployable structure, a slender cantilever deflecting 20% of its length — strains under 1%, rotations of 0.3 rad, and **small-strain theory reports spurious strain from the rotation alone**. At 0.3 rad that's about $-45\,000\ \mu\varepsilon$, more than twenty times the strain at which steel yields, from a rotation that deformed nothing.

**3. Buckling and post-buckling.** Instability is inherently a geometric-nonlinearity problem — the structure's stiffness changes as it deforms. → [[continuum-mechanics/15-beams-and-structures|Beams and Structures]]

**4. Contact and follower loads.** Pressure that stays normal to a deforming surface, or contact areas that change with load, both depend on current geometry.

> **The criterion is small *rotations*, not small strains.** That's the correction most people need. If any part of your structure rotates more than a few degrees, switch on geometric nonlinearity — the "large displacement" toggle in every FE code — regardless of how small the strains are.

## Worked example 1: strain from turning
<!-- bite: e7eacc1c-04bf-5e91-83c8-fdb2edb839f8 -->

A steel bar along $x_1$ turns through 10° and doesn't stretch at all. What strain $\varepsilon_{11}$ does small-strain theory report? What does Green–Lagrange strain report?

**What we know:** for a rotation, $F_{11} = \cos\theta$ and $F_{21} = \sin\theta$.

1. **Small strain:**

$$\begin{aligned}
\varepsilon_{11} &= F_{11} - 1 &&\text{put the values in} \\
\varepsilon_{11} &= \cos 10^\circ - 1 &&\text{work out the cosine} \\
\varepsilon_{11} &= 0.98481 - 1 &&\text{subtract} \\
\varepsilon_{11} &= \mathbf{-0.01519}
\end{aligned}$$

2. **Green–Lagrange:**

$$\begin{aligned}
E_{11} &= \tfrac12\left(F_{11}^2 + F_{21}^2 - 1\right) &&\text{put the values in} \\
E_{11} &= \tfrac12\left(\cos^2 10^\circ + \sin^2 10^\circ - 1\right) &&\text{$\cos^2 + \sin^2 = 1$} \\
E_{11} &= \tfrac12(1 - 1) &&\text{subtract} \\
E_{11} &= \mathbf{0}
\end{aligned}$$

The first answer is 1.5 % of squashing that never happened. Steel yields at about 0.2 %.

![The false strain that small-strain theory reports when a body only turns. At 3° it is −0.14 %, at 10° it is −1.52 % and at 20° about −6 %. Steel yields at about 0.2 %. The true strain is 0 all along](images/ca-spurious.svg)

## The three nonlinearities
<!-- bite: 81879a09-f3d7-41d3-993e-304260d14656 -->

Worth separating, because they have different causes and different fixes:

| | Source | Example |
|---|---|---|
| **Geometric** | equilibrium on the deformed shape | large rotation, buckling |
| **Material** | nonlinear constitutive law | plasticity, hyperelasticity |
| **Boundary** | contact, friction, follower loads | a seal, a press fit |

They're independent. Rubber under small rotation is materially nonlinear only. A steel cantilever bending elastically through 45° is geometrically nonlinear only. Metal forming is all three at once, which is why it's hard.

## Total vs updated Lagrangian
<!-- bite: a6e5b077-9ca5-42b6-8a12-cc76f619c596 -->

Two ways to organise the bookkeeping, and every FE code uses one or the other.

**Total Lagrangian** — everything referred to the **original** configuration. Uses $\mathbf{S}$ and $\mathbf{E}$ (the second Piola–Kirchhoff / Green–Lagrange pair), which are symmetric, material, and energy-conjugate. → [[continuum-mechanics/11-stress|Stress]]

Natural for **hyperelasticity**, where a stored-energy function is naturally written in terms of the reference configuration.

**Updated Lagrangian** — the reference is reset to the **last converged** configuration at each step. Uses Cauchy stress and rate quantities.

Natural for **plasticity**, where the material's state evolves and there's no meaningful "original" configuration to refer back to.

They're mathematically equivalent and differ in convenience and conditioning. **Total Lagrangian for rubber; updated Lagrangian for metal forming** is the usual split.

## Hyperelasticity
<!-- bite: b5d87873-0346-46aa-96e3-05f9c68bbbb5 -->

Rubber stretches to several times its length and still springs back. Hooke's law can't follow it that far, so we start from energy.

**Define a stored-energy function** $W$ per unit reference volume, and derive stress from it:

$$\mathbf{S} = 2\frac{\partial W}{\partial \mathbf{C}}$$

Deriving stress from a potential is what makes the material **path-independent and non-dissipative by construction** — load and unload along any path and you recover exactly the energy you put in. It satisfies the second law automatically. → [[continuum-mechanics/13-constitutive-models|Constitutive Models]]

For an **isotropic** material, $W$ can depend only on the invariants of $\mathbf{C}$ — that's forced by symmetry, not chosen:

$$W = W(I_1, I_2, I_3)$$

## Hyperelasticity: the simple models
<!-- bite: 2e7a2ec4-c2dc-5e3d-bb3f-79250b61caeb -->

These two are where most people start.

**Neo-Hookean** — one parameter, derived from Gaussian polymer chain statistics:

$$W = C_1(I_1 - 3)$$

Good to roughly 50% strain, and the right starting point. It's also what most computer-graphics soft-body simulators use, because it's cheap and stable.

For a rubber that keeps its volume, pulled in one direction to a stretch $\lambda$ (new length over old length), neo-Hookean gives this force per original area:

$$P = 2C_1\left(\lambda - \frac{1}{\lambda^2}\right)$$

Near $\lambda = 1$ this behaves like Hooke's law with $E = 6C_1$.

**Mooney–Rivlin** — two parameters:

$$W = C_1(I_1 - 3) + C_2(I_2 - 3)$$

Better range, still simple. The workhorse for moderate strains.

## Hyperelasticity: models for bigger stretch
<!-- bite: 7c836113-b420-5e0a-86de-c33cb8bea1a4 -->

Beyond that, more detail is needed.

**Ogden** — several parameters, written in principal stretches rather than invariants:

$$W = \sum_{i} \frac{\mu_i}{\alpha_i}\left(\lambda_1^{\alpha_i} + \lambda_2^{\alpha_i} + \lambda_3^{\alpha_i} - 3\right)$$

**Excellent fit for rubber to 700% strain**, and the standard for serious elastomer work. The cost is more parameters to fit and a greater risk of fitting nonsense.

**Arruda–Boyce (8-chain)** — physically motivated rather than phenomenological. Derived from the statistical mechanics of a network of polymer chains, so its parameters mean something (chain length, network density), and it extrapolates more honestly outside the fitted range.

**Yeoh, Gent, Fung** — Yeoh for filled rubbers, Gent for the limiting-chain-extensibility stiffening, **Fung for biological soft tissue**, which stiffens exponentially — that's why skin and arteries feel soft then suddenly firm.

## Hyperelasticity: keeping the volume
<!-- bite: ce77b69e-830d-5dfb-8fe9-360674dd563e -->

Rubber changes shape easily and volume hardly at all: its bulk modulus is hundreds to thousands of times its shear modulus.

That's not a detail; it changes the formulation. The energy function splits:

$$W = W_{\text{iso}}(\bar{I}_1, \bar{I}_2) + W_{\text{vol}}(J)$$

with $\bar{I}_1 = J^{-2/3}I_1$ the deviatoric (volume-preserving) invariant.

**Numerically, incompressibility causes volumetric locking** — standard displacement elements become artificially stiff and give badly wrong answers. The fixes are mixed **u–p formulations** (pressure as a separate unknown, i.e. a Lagrange multiplier), selective reduced integration, or F-bar methods.

**If a rubber FE model comes out far too stiff, locking is the first thing to check.** → [[continuum-mechanics/19-computational-methods-and-fem|FEM]]

## Worked example 2: a rubber band at twice its length
<!-- bite: 5a48fe67-8ce9-5d38-af2e-fa5ed710eb92 -->

A rubber band has $C_1 = 0.2$ MPa. It is pulled to $\lambda = 2$. Find the force per original area, and compare Hooke's law.

**Neo-Hookean:**

$$\begin{aligned}
P &= 2C_1\left(\lambda - \dfrac{1}{\lambda^2}\right) &&\text{put the values in} \\
P &= 2 \times 0.2\left(2 - \dfrac{1}{2^2}\right) &&\text{work out the fraction} \\
P &= 2 \times 0.2\,(2 - 0.25) &&\text{subtract} \\
P &= 2 \times 0.2 \times 1.75 &&\text{multiply} \\
P &= \mathbf{0.70} \text{ MPa}
\end{aligned}$$

**Hooke**, with $E = 6C_1 = 1.2$ MPa and strain $\lambda - 1$:

$$\begin{aligned}
P &= E(\lambda - 1) &&\text{put the values in} \\
P &= 1.2(2 - 1) &&\text{subtract} \\
P &= 1.2 \times 1 &&\text{multiply} \\
P &= \mathbf{1.20} \text{ MPa}
\end{aligned}$$

Hooke's law is about 70 % too high here. At a stretch of 1.1 the two give 0.109 and 0.120 MPa, which is much closer.

![Pulling force per original area for a neo-Hookean rubber with C₁ = 0.2 MPa. At small stretch it follows the straight line of Hooke’s law. At twice the length it is 0.70 MPa, while Hooke’s law says 1.20 MPa](images/ca-rubber.svg)

## Fitting hyperelastic parameters
<!-- bite: 990c2e2f-047c-4e2a-bf9a-4ae6d6560bfb -->

**Pulling in one direction does not pin down a hyperelastic model.** Multiple parameter sets fit a tension curve nearly identically and then diverge wildly in biaxial tension, planar shear, or compression.

The consequence: an Ogden model fitted only to a tension test can be **badly wrong** in a real multiaxial state — and it will produce smooth, plausible-looking contour plots while being wrong.

**You need at least:**

- Uniaxial tension
- **Equibiaxial tension** (a bulge or inflation test)
- **Planar shear** (a wide, short specimen — "pure shear")

Then fit all three simultaneously. Volumetric data too, if compressibility matters.

**And check stability.** The **Drucker stability** criterion requires the incremental work to be positive; a fitted model can be unstable at strains you'll actually reach, producing negative stiffness and a solver that diverges for no visible reason. Most FE codes will report this if asked — ask.

## Objective rates
<!-- bite: 2d7c7ec5-dce4-4f5f-ab11-e7b561a5550c -->

Plasticity laws are written step by step: this much more strain, this much more stress. So you need a stress *rate*. But $\dot{\boldsymbol\sigma}$ **is not objective** — under superposed rigid rotation it picks up spurious terms, so a law built on it would produce stress from pure rotation.

Several objective rates exist:

- **Jaumann rate** — corrects using the spin tensor $\mathbf{W}$. The most common
- **Green–Naghdi rate** — uses the rotation $\mathbf{R}$ from the polar decomposition
- **Truesdell / Oldroyd rates** — used in fluid mechanics and viscoelasticity

**They give different answers at large strain.** The classic demonstration: simple shear to large strain with the Jaumann rate produces **oscillating stress** — physically absurd, and a well-known artefact. Green–Naghdi doesn't.

The practical advice: for large-strain plasticity, know which rate your code uses, and be suspicious of results at shear strains above ~1. For most engineering problems the difference is negligible; where it isn't, it's dramatic.

## Worked example 3: the stress that turns back
<!-- bite: 812ffc59-88ee-50df-95fb-4795932982d2 -->

A block with shear modulus $G$ is sheared by $\gamma$. An elastic law built on the Jaumann rate gives $\sigma_{12} = G\sin\gamma$. One built on the Truesdell rate gives $\sigma_{12} = G\gamma$. Compare them at $\gamma = 0.5$ and $\gamma = 4$.

| $\gamma$ | Jaumann, $\sin\gamma$ | Truesdell, $\gamma$ |
|---|---|---|
| $0.5$ | $0.479$ | $0.5$ |
| $4$ | $-0.757$ | $4$ |

(In units of $G$; $\gamma$ is in radians inside the sine.)

At $\gamma = 0.5$ they are 4 % apart. At $\gamma = 4$ the Jaumann answer is **negative**: it says the block pushes back the wrong way because you sheared it further. No material does that. The law caused it.

![Shear stress in a block sheared further and further, divided by G. With the Jaumann rate it follows sin γ: up to 1, back to 0 at γ = 3.14, then negative. With the Truesdell rate it is a straight line. They agree only for small shear](images/ca-jaumann.svg)

## Numerical solution
<!-- bite: 713e5fb8-e7a2-4b73-870b-4e745a027fbb -->

Finite-deformation problems are **nonlinear**: twice the load does not give twice the movement. You can't solve them in one go, so you guess, check and improve.

**Newton–Raphson**, incrementally:

```text
for each load increment:
    predict displacement
    repeat:
        compute internal forces from current geometry and stress
        residual = external - internal
        if |residual| small: converged, next increment
        form the TANGENT stiffness at the current state
        solve for a correction
```

**The tangent stiffness changes every iteration** because it depends on the current geometry and stress state. It has two parts:

$$\mathbf{K}_T = \underbrace{\mathbf{K}_{\text{material}}}_{\text{constitutive}} + \underbrace{\mathbf{K}_{\text{geometric}}}_{\text{stress stiffening}}$$

**The geometric stiffness is what makes buckling emerge naturally** — compressive stress reduces effective stiffness, and when it drives an eigenvalue to zero, the structure buckles. It falls out of the formulation rather than being added.

## Numerical solution: when it won't converge
<!-- bite: 5fce0632-273b-50b1-81c7-52e01be949f7 -->

If the steps don't settle down, try these:

- **Smaller load increments** — the single most effective fix for a diverging nonlinear solve
- **Arc-length (Riks) methods** for post-buckling, where load *decreases* as displacement increases and a load-controlled solver cannot follow the path
- **Check the tangent is consistent** with the stress update; an inconsistent tangent still converges, just slowly and unreliably
- **Watch for negative Jacobians** — an inverted element, meaning the mesh or the increment is too aggressive → [[continuum-mechanics/08-kinematics-of-deformation|Kinematics]]

## Worked example 4: Newton's method by hand
<!-- bite: d6f9b830-e96a-5ce0-bdbd-7fb32d132f37 -->

A stiffening spring pushes back with force $f(u) = u + u^3$. The load is 10. Find $u$, starting from $u = 1$.

The tangent stiffness is the slope of the force: $K = 1 + 3u^2$. Each step is:

$$\begin{aligned}
u_{\text{new}} &= u + \dfrac{10 - f(u)}{K} &&\text{put $u = 1$ in: $f = 2$ and $K = 4$} \\
u_{\text{new}} &= 1 + \dfrac{10 - 2}{4} &&\text{subtract} \\
u_{\text{new}} &= 1 + \dfrac{8}{4} &&\text{divide} \\
u_{\text{new}} &= 1 + 2 &&\text{add} \\
u_{\text{new}} &= 3
\end{aligned}$$

Do the same again from each new value:

| Step | $u$ | $f(u)$ | $10 - f$ | $K$ | new $u$ |
|---|---|---|---|---|---|
| 1 | 1 | 2 | 8 | 4 | 3 |
| 2 | 3 | 30 | −20 | 28 | 2.286 |
| 3 | 2.286 | 14.227 | −4.227 | 16.673 | 2.032 |
| 4 | 2.032 | 10.425 | −0.425 | 13.389 | 2.001 |

The answer is $u = \mathbf{2}$, because $2 + 2^3 = 10$. The first step went too far, and the later ones closed in fast.

![Newton’s method on a stiffening spring with force u + u³ and a load of 10. From u = 1 the slope there leads to u = 3, then the slope at 3 leads back to 2.286, then 2.032, then 2.001. The answer is u = 2](images/ca-newton.svg)

## The honest summary
<!-- bite: be5fba8b-34cd-4d5c-aa1b-60ab5f8fb200 -->

Finite deformation gives up most of what made linear elasticity pleasant:

| | Linear | Finite |
|---|---|---|
| Superposition | yes | no |
| Unique solution | yes | no (buckling has several) |
| Closed-form results | many | very few |
| Solve | one linear system | incremental iteration |
| Geometry for equilibrium | undeformed | current (unknown) |

**Use small strain whenever you legitimately can.** Not laziness — the linear theory is better understood, faster, more reliable, and gives you superposition. Reach for finite deformation when rotations exceed a few degrees, strains exceed a few percent, or instability is the thing you're studying.

## Common pitfalls
<!-- bite: 6c534f91-1fb4-50de-ba47-7aca6a80caa0 -->

1. **Judging by strain alone.** Check the rotations too. A few degrees is already too much for small-strain theory.
2. **Mixing shapes.** Force over the original area ($P$) and force over the present area ($\sigma$) differ. At $\lambda = 2$ in rubber, $\sigma = 2P$.
3. **Adding load cases.** Superposition is gone. Run the combined load.
4. **Taking one big load step.** Newton's method needs a starting guess that isn't too far away.

## Check your understanding
<!-- bite: 3d79b4b7-b044-5317-a2c8-ddd452071f84 -->

1. <!-- q: exact id="ef20e0ce-7bac-5c56-be44-f2b9def97145" answer="-0.0038053" sigfigs="2" -->
   A rigid bar along $x_1$ turns through 5° without stretching. What strain $\varepsilon_{11}$ does small-strain theory report?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \varepsilon_{11} &= \cos\theta - 1 &&\text{put the values in} \\
   \varepsilon_{11} &= \cos 5^\circ - 1 &&\text{work out the cosine} \\
   \varepsilon_{11} &= 0.99619 - 1 &&\text{subtract} \\
   \varepsilon_{11} &= -0.0038
   \end{aligned}$$

   The true strain is 0.

   </details>

2. <!-- q: exact id="45c6aa75-2f71-5b25-946b-00fb8f27fcda" answer="1.75" -->
   A neo-Hookean rubber has $C_1 = 0.5$ MPa and is stretched to $\lambda = 2$. What is the force per original area in MPa? Use $P = 2C_1\left(\lambda - \dfrac{1}{\lambda^2}\right)$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   P &= 2C_1\left(\lambda - \dfrac{1}{\lambda^2}\right) &&\text{put the values in} \\
   P &= 2 \times 0.5\,(2 - 0.25) &&\text{subtract} \\
   P &= 2 \times 0.5 \times 1.75 &&\text{multiply} \\
   P &= 1.75 \text{ MPa}
   \end{aligned}$$

   </details>

3. <!-- q: mcq id="667448bd-042d-5b3a-a702-b679aac7a47d" -->
   A thin steel strip bends elastically through 45°, with strains under 0.1 %. Which nonlinearity is present?

   - [ ] material only
   - [x] geometric only
   - [ ] boundary only
   - [ ] none

   <details><summary>Answer</summary>

   The strains are tiny, so the steel still follows Hooke's law. But the rotation is large, so equilibrium must be written on the bent shape.

   </details>

4. <!-- q: mcq id="a459b15a-7db1-5fc7-9fb1-a99356378f59" -->
   What makes an elastic law hyperelastic?

   - [ ] it only works for rubber
   - [ ] it uses the Jaumann rate
   - [x] its stress comes from a stored energy
   - [ ] it has one parameter

   <details><summary>Answer</summary>

   Hyperelastic means the stress is the slope of a stored-energy function, so no energy is lost in a load and unload loop.

   </details>

5. <!-- q: exact id="9a9a6e49-9a47-562c-9a49-99d13f74a151" answer="1.8" -->
   A spring has force $f(u) = u + u^2$ and tangent stiffness $K = 1 + 2u$. The load is 5. Starting from $u = 2$, what does one Newton step give?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   u_{\text{new}} &= u + \dfrac{5 - f(u)}{K} &&\text{put $u = 2$ in: $f = 6$ and $K = 5$} \\
   u_{\text{new}} &= 2 + \dfrac{5 - 6}{5} &&\text{subtract} \\
   u_{\text{new}} &= 2 + \dfrac{-1}{5} &&\text{divide} \\
   u_{\text{new}} &= 2 - 0.2 &&\text{subtract} \\
   u_{\text{new}} &= 1.8
   \end{aligned}$$

   </details>

6. <!-- q: open id="96298ba6-27e1-5cac-a7b2-c933266a945b" -->
   A model of a rubber seal comes out ten times too stiff. The mesh is fine and the parameters are right. What would you suspect first, and what would you change?

   <details><summary>Answer</summary>

   Volumetric locking. Rubber keeps its volume, and simple displacement elements can't change shape without changing volume a little, so they refuse to move. Switch to elements made for this: mixed displacement and pressure elements, or selectively reduced integration.

   </details>

## Before moving on
<!-- bite: 26011546-08af-5760-b0ac-5c339ca174d2 -->

You know when the simple rules fail and what replaces them. So far every material has pushed back against being deformed. **Next:** [[continuum-mechanics/17-viscous-fluids-and-navier-stokes|17 — Viscous Fluids and Navier–Stokes]]: materials that only push back while they are moving.

## Related
<!-- bite: 82e161bf-bd7d-4cc5-921a-49bf80461891 -->
- [[continuum-mechanics/09-strain-measures|Strain Measures]] — why small strain fails under rotation
- [[continuum-mechanics/11-stress|Stress]] — the three stress tensors this needs
- [[continuum-mechanics/13-constitutive-models|Constitutive Models]] — hyperelasticity in context
- [[continuum-mechanics/19-computational-methods-and-fem|FEM]] — solving these
- [[continuum-mechanics/index|Continuum mechanics map]]

## About this lesson
<!-- bite: 9517f716-5a6c-4cb6-b53f-9e00d5b5395c -->

**Level:** Advanced. **Covers:** What happens when small strain fails, why the failure is usually about rotation rather than strain, and how rubber is modelled.
