---
id: 713c1f40-a8ef-489c-b2b6-93acf5485d19
---

# Strain Measures

**Strain is a measure of how much a material has been stretched, squashed or bent out of shape, compared with how it started.**

## Before you start
<!-- bite: 5c5fa4c9-8151-4d18-85fe-381c5b29af4e -->

You should have worked through [[continuum-mechanics/08-kinematics-of-deformation|08 — Kinematics of Deformation]], where $\mathbf{F}$ and its split into stretch and rotation come from.

After this lesson you will be able to:

1. say why a strain measure must give zero for a pure rotation;
2. write the Green–Lagrange and the small-strain tensors from $\mathbf{F}$ or from the displacement;
3. find small strains from a displacement field, and turn $\varepsilon_{12}$ into $\gamma_{12}$;
4. compare engineering, true and Green–Lagrange strain for the same stretch;
5. say when small strain gives a wrong answer.

## What strain is
<!-- bite: d20c40d4-be79-46de-a339-3e1b54dfa70a -->

How much has it really stretched?

Moving or turning an object must count as zero strain, and that simple rule is why there are several ways of measuring it.

## Think of it like this
<!-- bite: de9b900b-44ab-4223-aa7c-1d22a057c087 -->

Draw a small square on a balloon with a pen. Carry the balloon to another room, or turn it upside down, and the square is still the same square. Blow the balloon up and the square grows. Strain is what happened to the square, not where the balloon went.

Where it stops matching: a balloon's square changes a lot, and you can see it. In steel the change is about a thousandth of the length, so you need a gauge to notice it.

## The requirement
<!-- bite: cb821e46-669d-4cf3-956b-ed3ea5e465b6 -->

Strain must measure **deformation only**. Translate a body across the room and rotate it — nothing has deformed, and every strain measure must return zero.

That sounds obvious and it's exactly where the naive definition fails.

The natural building block is the change in length of a material fibre. Take $d\mathbf{X}$ in the reference configuration; it becomes $d\mathbf{x} = \mathbf{F}\,d\mathbf{X}$. Compare squared lengths:

$$|d\mathbf{x}|^2 = d\mathbf{X}^T\mathbf{F}^T\mathbf{F}\,d\mathbf{X}$$

**Squared lengths, because that avoids a square root and keeps everything polynomial in $\mathbf{F}$.**

## Seeing why small strain fails for rotation
<!-- bite: e1043a1c-a1e9-426d-99de-bf6298589a23 -->

![A unit square turned 30° as a rigid body, with no stretching at all. The Green–Lagrange strain E = ½(FᵀF − I) is exactly zero. The small-strain measure ε = ½(F + Fᵀ) − I gives ε₁₁ = ε₂₂ = cos 30° − 1 = −0.134, a false 13.4% shortening, because it is only valid for small rotations](images/cm-rigid-rotation.svg)

## The Cauchy–Green tensors
<!-- bite: f127d2e7-4484-4a54-ab98-6ae50a2f6e32 -->

$$\mathbf{C} = \mathbf{F}^T\mathbf{F} \qquad \text{right Cauchy–Green (material)}$$
$$\mathbf{b} = \mathbf{F}\mathbf{F}^T \qquad \text{left Cauchy–Green (spatial)}$$

From the [[continuum-mechanics/08-kinematics-of-deformation|polar decomposition]] $\mathbf{F} = \mathbf{R}\mathbf{U}$:

$$\mathbf{C} = \mathbf{U}^T\mathbf{R}^T\mathbf{R}\mathbf{U} = \mathbf{U}^2$$

> **The rotation cancels.** That single line is why every finite-strain measure is built from $\mathbf{C}$ or $\mathbf{b}$ rather than from $\mathbf{F}$ directly, and it's the mechanism that guarantees rigid rotation produces no strain — and therefore no stress.

$\mathbf{C} = \mathbf{I}$ exactly when there is no deformation.

## Green–Lagrange strain
<!-- bite: 0e3a0f97-5051-46e7-80ae-1e7691382529 -->

The standard finite-strain measure in solid mechanics:

$$\mathbf{E} = \tfrac{1}{2}(\mathbf{C} - \mathbf{I}) = \tfrac{1}{2}(\mathbf{F}^T\mathbf{F} - \mathbf{I})$$

The $\tfrac{1}{2}$ and the $-\mathbf{I}$ are chosen so that $\mathbf{E} = \mathbf{0}$ for no deformation and $\mathbf{E}$ reduces to the familiar engineering strain when deformations are small.

In terms of displacement:

$$E_{IJ} = \tfrac{1}{2}\left(\frac{\partial u_I}{\partial X_J} + \frac{\partial u_J}{\partial X_I} + \frac{\partial u_K}{\partial X_I}\frac{\partial u_K}{\partial X_J}\right)$$

**The third term is the nonlinear one**, and it's the entire difference between finite and small-strain theory. Drop it and you get the infinitesimal strain tensor.

## What Green–Lagrange strain is good for
<!-- bite: 281018d4-e2b4-4d1f-afe1-609fd5455680 -->

Green–Lagrange strain is referred to the reference configuration (material), symmetric, exactly zero under rigid rotation, and **energy-conjugate to the second Piola–Kirchhoff stress** — meaning $\mathbf{S}:\dot{\mathbf{E}}$ is the stress power, which is what makes the pair useful. → [[continuum-mechanics/11-stress|Stress]]

The spatial counterpart is the **Almansi–Euler strain** $\mathbf{e} = \tfrac{1}{2}(\mathbf{I} - \mathbf{b}^{-1})$, used when working in the current configuration.

## Infinitesimal strain
<!-- bite: 4b3bf253-c8cf-4b48-be3e-5c371f52bf47 -->

Drop the quadratic term:

$$\varepsilon_{ij} = \tfrac{1}{2}\left(\frac{\partial u_i}{\partial x_j} + \frac{\partial u_j}{\partial x_i}\right) = \tfrac{1}{2}(u_{i,j} + u_{j,i})$$

**This is "strain" in every undergraduate course**, and it's what you use unless something forces otherwise.

Written out:

$$\varepsilon_{11} = \frac{\partial u_1}{\partial x_1} \quad\text{(normal strain: fractional length change)}$$
$$\varepsilon_{12} = \tfrac{1}{2}\left(\frac{\partial u_1}{\partial x_2} + \frac{\partial u_2}{\partial x_1}\right) \quad\text{(shear strain: half the angle change)}$$

**Dimensionless.** Usually reported in microstrain ($\mu\varepsilon = 10^{-6}$), because real strains in metals are tiny — steel yields around 0.2%, i.e. 2000 $\mu\varepsilon$.

## The engineering shear strain trap
<!-- bite: cb95ffb2-e5e7-4972-9890-30000f3e9b9c -->

Two different numbers are both called shear strain:

$$\gamma_{12} = 2\varepsilon_{12}$$

**Engineering shear strain $\gamma$ is twice the tensor shear strain $\varepsilon_{12}$.**

$\gamma$ is the *total* angle change between two initially perpendicular fibres, which is the physically intuitive quantity and what the usual strain gauge rosette formulas give. $\varepsilon_{12}$ is the tensor component, which is half of it because the tensor splits the angle change symmetrically between the two directions.

> **This factor of two causes more errors than anything else in elasticity.** It's why Voigt notation (which packs the symmetric tensor into a 6-vector for matrix computation) uses $[\varepsilon_{11}, \varepsilon_{22}, \varepsilon_{33}, \gamma_{23}, \gamma_{13}, \gamma_{12}]$ with $\gamma$ not $\varepsilon$ in the shear slots — and why mixing the two conventions puts the shear entries of the stiffness matrix out by a factor of two. Check the convention of any formula, table, or FE code you use.

## Where infinitesimal strain breaks
<!-- bite: d9313ca0-0284-4cb7-8e3e-cc75f2d74ae3 -->

The important failure, and it's not where people expect. Consider a **pure rigid rotation** by angle $\theta$ about the 3-axis:

$$\mathbf{F} = \begin{bmatrix} \cos\theta & -\sin\theta & 0 \\ \sin\theta & \cos\theta & 0 \\ 0 & 0 & 1\end{bmatrix}$$

Green–Lagrange gives $\mathbf{E} = \tfrac{1}{2}(\mathbf{F}^T\mathbf{F} - \mathbf{I}) = \mathbf{0}$ exactly. Correct — nothing deformed.

Infinitesimal strain gives $\varepsilon_{11} = \cos\theta - 1 \approx -\theta^2/2$.

**Spurious compressive strain, purely from rotating.** At $\theta = 0.1$ rad (5.7°) that's $-5000\ \mu\varepsilon$ — larger than the yield strain of steel, from a rotation that deformed nothing.

**So the criterion is small *rotations*, not just small strains.** A cantilever beam whose tip deflects 20% of its length has strains under 1% and a tip rotation of about 0.3 rad — small strain gets it visibly wrong. That's a common and genuinely surprising failure, and it's why FE codes have a "large displacement / nonlinear geometry" switch that you should turn on more often than you might think.

## Worked example: strain from a displacement field
<!-- bite: f2499213-7b8a-42cc-bdaf-0ec5afb44af4 -->

**What we know:** $u_1 = 0.002x_1$ and $u_2 = 0.001x_1$.

1. **Stretch along $x_1$:** $\varepsilon_{11} = \partial u_1/\partial x_1 = 0.002$.
2. **Stretch along $x_2$:** $\varepsilon_{22} = \partial u_2/\partial x_2 = 0$.
3. **Shear:** $\varepsilon_{12} = \tfrac12\left(\partial u_1/\partial x_2 + \partial u_2/\partial x_1\right)$
   - $= \tfrac12(0 + 0.001)$
   - $= 0.0005$.
4. **Engineering shear:** $\gamma_{12} = 2\varepsilon_{12} = 0.001$.
5. **What we left out:** $E_{11} = \varepsilon_{11} + \tfrac12\left[(\partial u_1/\partial x_1)^2 + (\partial u_2/\partial x_1)^2\right]$
   - $= 0.002 + \tfrac12(0.002^2 + 0.001^2)$
   - $= 0.0020025$.

The extra term changes the answer by about 0.1%, so small strain is good enough here.

## Seeing the small strain
<!-- bite: 1e03dbea-4e28-458d-9201-7666f0cc1de1 -->

![A unit square before (grey) and after (blue) the displacement u₁ = 0.002x₁, u₂ = 0.001x₁, drawn 100 times too big. The left edge stays put. The right edge moves right by 0.002 and up by 0.001, so the bottom edge gets longer and tilts. ε₁₁ = 0.002, ε₂₂ = 0 and ε₁₂ = 0.0005, half the tilt.](images/cn-small-strain.svg)

**Read it:** the bottom edge tilts by 0.001, which is $\gamma_{12}$. The tensor entry $\varepsilon_{12}$ is half of that.

## The other measures
<!-- bite: e855437c-e8cf-4afd-98c6-da64013d3bcb -->

Several exist because different problems make different ones natural:

| Measure | Definition | Used for |
|---|---|---|
| **Stretch ratio** | $\lambda = \ell/\ell_0$ | rubber, biomechanics — the raw quantity |
| **Engineering / nominal** | $\varepsilon_e = (\ell - \ell_0)/\ell_0 = \lambda - 1$ | tensile test reporting |
| **True / logarithmic (Hencky)** | $\varepsilon_t = \ln(\ell/\ell_0) = \ln\lambda$ | plasticity, metal forming |
| **Green–Lagrange** | $E = \tfrac{1}{2}(\lambda^2 - 1)$ | finite-strain solid mechanics |
| **Almansi** | $e = \tfrac{1}{2}(1 - \lambda^{-2})$ | spatial formulations |

All agree to first order for small strain. They diverge fast:

| $\lambda$ | eng. | true | Green |
|---|---|---|---|
| 1.01 | 0.010 | 0.010 | 0.010 |
| 1.1 | 0.100 | 0.095 | 0.105 |
| 1.5 | 0.500 | 0.405 | 0.625 |
| 2.0 | 1.000 | 0.693 | 1.500 |

## Why plasticity uses true strain
<!-- bite: 6a328031-8a8d-4d94-a504-2adfb183577c -->

**True strain is additive and symmetric**, which is why plasticity uses it. Stretch from 1 to 2 then back to 1: true strain gives $+0.693$ then $-0.693$, summing to zero. Engineering strain gives $+1.0$ then $-0.5$, which doesn't. For a process with many increments — rolling, drawing, forging — that additivity is essential.

It's also why a **true stress–true strain** curve keeps rising past the ultimate tensile strength while the engineering curve turns over: the engineering curve divides by the original area while the specimen is necking down.

## Seeing the measures side by side
<!-- bite: 11340044-45be-42a2-bdc8-65843c17b0e6 -->

![Three strain measures for a bar stretched to λ times its length, from λ = 0.5 to 2. Near λ = 1 they agree: at λ = 1.1 engineering strain is 0.100, Green–Lagrange 0.105 and log strain 0.095. At λ = 2 they are 1, 1.5 and 0.693; at λ = 0.5 they are −0.5, −0.375 and −0.693. Only the log strain treats doubling and halving symmetrically](images/cm-strain-compare.svg)

## Reading a strain state
<!-- bite: 4b2d4a06-0dad-4647-8da2-52c53990bba9 -->

The same tools as any symmetric tensor. → [[continuum-mechanics/02-index-notation-and-tensors-3|Index Notation and Tensors 3]]

**Principal strains** — eigenvalues of $\boldsymbol{\varepsilon}$. In principal directions there is **no shear**, only stretching. Brittle materials crack perpendicular to the maximum principal strain, so those directions predict crack orientation.

**Volumetric strain** — the trace:

$$\varepsilon_v = \varepsilon_{kk} = \frac{\Delta V}{V_0}$$

**Incompressible ⟺ $\varepsilon_{kk} = 0$**, which is the small-strain version of $J = 1$.

**The deviatoric split:**

$$\varepsilon_{ij} = \tfrac{1}{3}\varepsilon_{kk}\delta_{ij} + e_{ij}$$

Volume change plus shape change. **Metals yield on $e_{ij}$ alone** — hydrostatic compression doesn't cause plastic flow, which is why a solid steel ball is unharmed at the bottom of the ocean while a hollow one implodes. → [[continuum-mechanics/18-failure-and-yield|Failure and Yield]]

## Measuring it
<!-- bite: 714bce0d-5451-443c-b6a3-e362708f1c5a -->

Strain is one of the few quantities here you measure directly.

**Strain gauges** — a foil resistor bonded to the surface; stretching it changes resistance. Reports strain in one direction, so a **rosette** (three gauges at 0°/45°/90°) is needed to reconstruct the in-plane state. Each gauge reads a normal strain, and the shear is worked out from the three readings. The usual formula gives $\gamma_{12}$, not $\varepsilon_{12}$: the factor-of-two trap again. → [[hardware/01-electricity|Hardware: Electricity]] for the Wheatstone bridge that makes the tiny resistance change measurable.

**Digital image correlation (DIC)** — spray a speckle pattern, photograph before and after, and track the pattern computationally. Gives a **full field** rather than points, and it's become the standard experimental method.

**Extensometers** — direct length measurement across a gauge length. What a tensile test uses.

## Stress is worked out from strain
<!-- bite: d6f428c1-2619-468b-bf46-86b49777ec7d -->

**You cannot measure stress.** You measure strain (or force and area) and *infer* stress through a constitutive model. That inference is where the modelling assumption enters, and it's worth being conscious of — a "measured stress" is always a computed one. → [[continuum-mechanics/13-constitutive-models|Constitutive Models]]

## Common pitfalls
<!-- bite: c207dbb9-0069-4303-83f7-8091d72ebc9b -->

1. **Mixing up $\gamma_{12}$ and $\varepsilon_{12}$.** $\gamma_{12} = 2\varepsilon_{12}$. Check which one a formula wants.
2. **Using small strain when the body turns a lot.** The strains can be tiny and the answer still wrong, because the rotation shows up as false strain.
3. **Comparing strains of different kinds.** At $\lambda = 2$ the same bar has strain 1, 0.693 or 1.5, depending on the measure. Always say which one it is.
4. **Forgetting the $-\mathbf{I}$.** $\mathbf{C} = \mathbf{I}$ means no deformation, so $\mathbf{E} = \tfrac12(\mathbf{C} - \mathbf{I})$, not $\tfrac12\mathbf{C}$.

## Check your understanding
<!-- bite: 44ba91fb-c2a0-421e-a211-1a53372b8816 -->

1. <!-- q: mcq id="4d382b27-3727-4127-8960-bb4fe003d0a7" -->
   A displacement field is $u_1 = 0.004x_2$, $u_2 = 0$. What is $\varepsilon_{12}$?

   - [ ] $0.004$
   - [x] $0.002$
   - [ ] $0.008$
   - [ ] $0$

   <details><summary>Answer</summary>

   $\varepsilon_{12} = \tfrac12(0.004 + 0) = 0.002$. The engineering shear strain is twice that, $\gamma_{12} = 0.004$.

   </details>

2. <!-- q: mcq id="0590cf30-66ad-4277-b0f3-6cbe08596162" -->
   A bar is stretched to 1.5 times its length. What is its Green–Lagrange strain along the bar?

   - [ ] $0.5$
   - [ ] $0.405$
   - [x] $0.625$
   - [ ] $1.25$

   <details><summary>Answer</summary>

   $E = \tfrac12(\lambda^2 - 1) = \tfrac12(2.25 - 1) = 0.625$. The engineering strain is 0.5 and the true strain is $\ln 1.5 = 0.405$.

   </details>

3. <!-- q: mcq id="b375d643-fd0c-42af-bbb5-81373945c18f" -->
   A steel ruler is turned through 90° without bending. Which strain measure wrongly says that it has deformed?

   - [ ] Green–Lagrange strain
   - [ ] true strain
   - [ ] all of them
   - [x] infinitesimal strain

   <details><summary>Answer</summary>

   Infinitesimal strain gives $\varepsilon_{11} = \cos 90° - 1 = -1$. Green–Lagrange uses $\mathbf{F}^\mathsf{T}\mathbf{F} = \mathbf{I}$ and gives zero. The length hasn't changed, so $\lambda = 1$ and the true strain is zero too.

   </details>

4. <!-- q: open id="aba4e08d-ecb2-48ab-b327-ad3503b307c4" -->
   A bar is stretched to twice its length and then pushed back to its first length. Show that true strain adds up to zero over the two steps and engineering strain doesn't.

   <details><summary>Answer</summary>

   True strain: $\ln 2 = 0.693$ on the way out, $\ln\tfrac12 = -0.693$ on the way back, total 0. Engineering strain: $(2 - 1)/1 = 1$ on the way out, $(1 - 2)/2 = -0.5$ on the way back, total 0.5, although the bar is back where it started.

   </details>

## Before moving on
<!-- bite: e1b55c09-3fcd-4933-9d57-c91dbabe8a34 -->

You can turn $\mathbf{F}$ or a displacement field into a strain, and you know which measure to trust. **Next:** [[continuum-mechanics/10-kinematics-and-strain-by-hand|10 — Kinematics and Strain by Hand]]: the deformation gradient and strain worked through with numbers.

## Related
<!-- bite: 10b34a9d-aae4-456a-955f-babc212a2dc8 -->
- [[continuum-mechanics/08-kinematics-of-deformation|Kinematics of Deformation]] — where $\mathbf{F}$ comes from
- [[continuum-mechanics/11-stress|Stress]] — the conjugate quantity
- [[continuum-mechanics/14-linear-elasticity|Linear Elasticity]] — strain's first real use
- [[continuum-mechanics/16-finite-deformation|Finite Deformation]] — when small strain fails
- [[continuum-mechanics/10-kinematics-and-strain-by-hand|Kinematics and Strain by Hand]] — $\mathbf{C}$ and $\mathbf{E}$ worked by hand
- [[continuum-mechanics/index|Continuum mechanics map]]

## About this lesson
<!-- bite: 17c75ef9-1ff8-4491-9b8c-0d539171cb3a -->

**Level:** Intermediate → Advanced. **Covers:** Why there are several definitions of "how much has this deformed", which to use when, and the one that quietly breaks under rotation.
