---
id: 636aba16-abc6-4879-8d8c-e871a57a9824
---

# Linear Elasticity

**Linear elasticity describes a material that stretches a little under a load, twice as much under twice the load, and springs fully back.**

## Before you start
<!-- bite: fb80bc66-c5b2-5319-a247-d62ae630bf11 -->

You should have worked through [[continuum-mechanics/13-constitutive-models|13 — Constitutive Models]], and remember [[continuum-mechanics/09-strain-measures|the small strain tensor]] and [[continuum-mechanics/11-stress|the stress tensor]].

After this lesson you will be able to:

1. use Hooke's law both ways, from stress to strain and from strain to stress;
2. change between $E$, $\nu$, $G$, $K$, $\lambda$ and $\mu$;
3. choose between plane stress and plane strain, and find the stress or strain in the third direction;
4. work out the peak stress beside a hole or a slot.

## What linear elasticity is
<!-- bite: 75ef9b11-5f04-465d-8e9e-59d06bab991e -->

We need a model for steel, concrete and glass in everyday use. What is the simplest one that works? This one. Most structural engineering, from buildings to bridges, rests on it.

> **A linear elastic material is one whose stress is directly proportional to its strain, and which returns to its original shape when the load is removed.**

"Directly proportional" means that if one doubles, the other doubles too. That's all!

## Think of it like this
<!-- bite: f345d0ca-50a2-5fa8-a135-e93d0b005658 -->

Hang a 1 kg bag on a spring and it stretches 2 cm. Hang two and it stretches 4 cm. Take them off and it goes back to where it was.

![A spring with no load, with 1 kg and with 2 kg. The first weight stretches it by 2 cm and two weights stretch it by 4 cm. Take the weights off and it goes back to where it began](images/ca-twice-the-pull.svg)

Where it stops matching: a spring has one stiffness, along its length. A solid also gets thinner when you pull it, so it needs two numbers.

## The assumptions
<!-- bite: 9934d283-b9bc-466a-842a-e60c18dd4e86 -->

Linear elasticity stacks four simplifications, and knowing which one you're violating is the skill:

1. **Small strain** — under ~1%, so the linearised strain tensor applies
2. **Small rotation** — reference and deformed geometry are interchangeable
3. **Linear stress–strain** — Hooke's law, fully reversible
4. Usually **isotropic and homogeneous**

What you get in return is enormous: **superposition works**. Solve one load case, solve another, add them. Every closed-form result in structural engineering depends on that.

## Hooke's law
<!-- bite: 1f8d47bb-8604-4cf4-a816-94c5c8664c8c -->

The general anisotropic form:

$$\sigma_{ij} = C_{ijkl}\,\varepsilon_{kl}$$

$C_{ijkl}$ has $3^4 = 81$ components, reduced by symmetries:

- $\sigma_{ij} = \sigma_{ji}$ and $\varepsilon_{ij} = \varepsilon_{ji}$ → 36
- Existence of a strain-energy function ($C_{ijkl} = C_{klij}$) → **21**
- **Isotropy → 2**

That collapse from 21 to 2 is the payoff of [[continuum-mechanics/13-constitutive-models|material symmetry]], and it's why undergraduate mechanics is tractable.

For isotropic materials, the same in every direction:

$$\boxed{\sigma_{ij} = \lambda\,\varepsilon_{kk}\,\delta_{ij} + 2\mu\,\varepsilon_{ij}}$$

$\lambda$ and $\mu$ are the **Lamé parameters**; $\mu = G$ is the shear modulus. Turned round, to give strain from stress:

$$\varepsilon_{ij} = \frac{1+\nu}{E}\sigma_{ij} - \frac{\nu}{E}\sigma_{kk}\delta_{ij}$$

## The engineering constants
<!-- bite: 2bc6f4eb-69d1-4bb3-99da-780167c13ba0 -->

Two independent, but five in common use, and converting between them is a constant chore:

| | Meaning | Steel | Aluminium | Concrete | Rubber |
|---|---|---|---|---|---|
| **$E$** (Young's) | axial stress / axial strain | 200 GPa | 70 GPa | 30 GPa | ~0.01 GPa |
| **$\nu$** (Poisson) | −lateral / axial strain | 0.30 | 0.33 | 0.20 | ~0.499 |
| **$G$** (shear) | shear stress / shear strain | 77 GPa | 26 GPa | 12.5 GPa | ~0.003 GPa |
| **$K$** (bulk) | pressure / volume change | 167 GPa | 69 GPa | 17 GPa | ~2 GPa |

The relations:

$$G = \frac{E}{2(1+\nu)} \qquad K = \frac{E}{3(1-2\nu)} \qquad \lambda = \frac{E\nu}{(1+\nu)(1-2\nu)}$$

## The engineering constants: what they tell you
<!-- bite: 6383e250-f622-571f-adc5-039b023d2731 -->

Three facts to keep.

**$E$ for steel is ~200 GPa regardless of alloy or heat treatment.** Stiffness comes from atomic bonding, which alloying barely changes. Strength varies by a factor of ten across steels; stiffness doesn't. So **if a part is too flexible, changing steel grade will not help** — you must change geometry. This surprises people constantly.

**$\nu \to 0.5$ means incompressible.** Look at $K = E/3(1-2\nu)$: as $\nu \to 0.5$, $K \to \infty$. Rubber at $\nu \approx 0.499$ hardly changes volume at all, and that causes **volumetric locking** in finite elements — standard displacement elements go artificially stiff and give nonsense. The fix is mixed or reduced-integration elements, and it's a routine practical problem. → [[continuum-mechanics/19-computational-methods-and-fem|FEM]]

**A stable material has** $-1 < \nu < 0.5$. Most materials sit at 0.25–0.35. Cork is ≈0, which is why a cork doesn't bulge when you push it into a bottle. **Auxetic** materials have $\nu < 0$ — they get fatter when stretched, which sounds impossible and is achieved with re-entrant microstructures.

## Worked example 1: a steel rod in tension
<!-- bite: ac2eca78-4f43-5c5b-a52a-f565083c53b7 -->

A steel rod is 2 m long and 20 mm thick, with $E = 200\,000$ MPa and $\nu = 0.3$. It is pulled with $\sigma_{11} = 100$ MPa. How much longer and how much thinner does it get?

1. **Along the pull**, where only $\sigma_{11}$ is not zero:

$$\begin{aligned}
\varepsilon_{11} &= \dfrac{\sigma_{11}}{E} &&\text{put the values in} \\
\varepsilon_{11} &= \dfrac{100}{200\,000} &&\text{divide} \\
\varepsilon_{11} &= 0.0005
\end{aligned}$$

2. **Across it:**

$$\begin{aligned}
\varepsilon_{22} &= -\nu\,\varepsilon_{11} &&\text{put the values in} \\
\varepsilon_{22} &= -0.3 \times 0.0005 &&\text{multiply} \\
\varepsilon_{22} &= -0.00015
\end{aligned}$$

3. **In millimetres:** longer by $0.0005 \times 2000 = \mathbf{1}$ **mm**, and thinner by $0.00015 \times 20 = \mathbf{0.003}$ **mm**.

![A steel rod 2 m long and 20 mm thick under 100 MPa. It gets 1 mm longer, a strain of 0.0005, and 0.003 mm thinner, a strain of −0.00015. The dashed outline is the rod before, and the change is drawn far too big](images/ca-rod.svg)

## Worked example 2: the same stretch, with the sides held
<!-- bite: 8cb216a1-3d23-5644-baad-c5a042957885 -->

A block of the same steel is stretched by $\varepsilon_{11} = 0.001$ while its sides are held, so $\varepsilon_{22} = \varepsilon_{33} = 0$. Find the stresses. Use $\lambda = 115.4$ GPa and $\mu = 76.9$ GPa.

1. **The volume strain:** $\varepsilon_{kk} = 0.001 + 0 + 0 = 0.001$.
2. **Along the pull:**

$$\begin{aligned}
\sigma_{11} &= \lambda\,\varepsilon_{kk} + 2\mu\,\varepsilon_{11} &&\text{put the values in, in MPa} \\
\sigma_{11} &= 115\,400 \times 0.001 + 2 \times 76\,900 \times 0.001 &&\text{multiply} \\
\sigma_{11} &= 115.4 + 153.8 &&\text{add} \\
\sigma_{11} &= \mathbf{269.2} \text{ MPa}
\end{aligned}$$

3. **Across it**, where $\varepsilon_{22} = 0$:

$$\begin{aligned}
\sigma_{22} &= \lambda\,\varepsilon_{kk} + 2\mu\,\varepsilon_{22} &&\text{put the values in} \\
\sigma_{22} &= 115\,400 \times 0.001 + 0 &&\text{multiply} \\
\sigma_{22} &= \mathbf{115.4} \text{ MPa}
\end{aligned}$$

$E\varepsilon_{11}$ would say 200 MPa. That is only right when the sides are free to shrink.

![The same strain ε₁₁ = 0.001 in steel in two cases. Free sides: the stress is 200 MPa along the pull and 0 across. Sides held so they cannot shrink: 269.2 MPa along the pull and 115.4 MPa across](images/ca-held-plate.svg)

## Navier's equations
<!-- bite: 81d7aeb1-aea7-4329-b540-ec47645105f9 -->

Substitute Hooke's law into [[continuum-mechanics/12-conservation-laws|the momentum balance]] and express everything in displacement:

$$\boxed{(\lambda + \mu)\,u_{j,ji} + \mu\,u_{i,jj} + \rho b_i = \rho\,\ddot{u}_i}$$

Three coupled second-order PDEs in three unknowns. **This is the complete statement of linear elastodynamics** — everything else is a special case or a solution technique.

Statically, with no body force, it reduces to a form whose solutions are **biharmonic** ($\nabla^4\phi = 0$), which is why classical elasticity solutions involve Airy stress functions and complex-variable methods.

**Elastic waves** come straight out of it, at two different speeds:

$$c_p = \sqrt{\frac{\lambda + 2\mu}{\rho}} \qquad\qquad c_s = \sqrt{\frac{\mu}{\rho}}$$

In steel ($\rho = 7850$ kg/m³) they are about 5860 m/s and 3130 m/s. **P-waves** (pressure, longitudinal) are faster; **S-waves** (shear, transverse) are slower and **cannot travel through fluids**, since fluids have $\mu = 0$.

That last fact is how we know Earth has a liquid outer core: S-waves from earthquakes leave a shadow zone on the far side. A continuum-mechanics result that maps the planet's interior. → [[hardware/index|hardware]] uses the same wave physics for ultrasonic sensing.

## The two-dimensional simplifications
<!-- bite: 62956fdd-bb1f-4cf2-98b8-f62bb2d8e532 -->

You rarely need all three dimensions. Two shortcuts cover most practical work, and **people often mix them up**.

**Plane stress** — a thin plate loaded in its plane. The out-of-plane surfaces are free, so:

$$\sigma_{33} = \sigma_{13} = \sigma_{23} = 0, \qquad \varepsilon_{33} = -\frac{\nu}{E}(\sigma_{11} + \sigma_{22}) \neq 0$$

The plate is free to thin. **Use for:** sheet metal, thin panels, membranes.

**Plane strain** — a long prismatic body, loaded uniformly along its length. The material is constrained axially:

$$\varepsilon_{33} = \varepsilon_{13} = \varepsilon_{23} = 0, \qquad \sigma_{33} = \nu(\sigma_{11} + \sigma_{22}) \neq 0$$

**Use for:** dams, tunnels, retaining walls, a long pipe, a rolling contact line.

## The two-dimensional simplifications: which one?
<!-- bite: 77c40a90-321e-5ff4-872a-7ef6d624d778 -->

> **Thin ⟹ plane stress. Thick or long ⟹ plane strain.** Pick the wrong one and stiffness is off by roughly $1/(1-\nu^2)$ — about 10% for metals, and more importantly the out-of-plane stress is either present or absent, which changes the failure prediction.

The convenient part: the governing equations are identical in form, so **one solution serves both** by substituting $E' = E/(1-\nu^2)$ and $\nu' = \nu/(1-\nu)$ to convert plane stress to plane strain.

**Axisymmetry** is the third reduction — a body of revolution under axisymmetric loading becomes 2D in $(r,z)$. Pressure vessels, pipes, and shafts.

## Worked example 3: thin plate or long dam
<!-- bite: 80828886-a04a-518f-a3d0-e2c0e64b2d96 -->

A steel part has $\sigma_{11} = 100$ MPa and $\sigma_{22} = 50$ MPa in its plane, with $\nu = 0.3$ and $E = 200\,000$ MPa. What happens in the third direction if it is a thin plate? And if it is a slice of a very long part?

**A thin plate (plane stress).** $\sigma_{33} = 0$, so we want the strain:

$$\begin{aligned}
\varepsilon_{33} &= -\dfrac{\nu}{E}(\sigma_{11} + \sigma_{22}) &&\text{put the values in} \\
\varepsilon_{33} &= -\dfrac{0.3}{200\,000}(100 + 50) &&\text{add} \\
\varepsilon_{33} &= -\dfrac{0.3}{200\,000} \times 150 &&\text{multiply} \\
\varepsilon_{33} &= -\dfrac{45}{200\,000} &&\text{divide} \\
\varepsilon_{33} &= \mathbf{-0.000225}
\end{aligned}$$

**A long part (plane strain).** $\varepsilon_{33} = 0$, so we want the stress:

$$\begin{aligned}
\sigma_{33} &= \nu(\sigma_{11} + \sigma_{22}) &&\text{put the values in} \\
\sigma_{33} &= 0.3(100 + 50) &&\text{add} \\
\sigma_{33} &= 0.3 \times 150 &&\text{multiply} \\
\sigma_{33} &= \mathbf{45} \text{ MPa}
\end{aligned}$$

![Left, a thin plate: its faces are free, so σ₃₃ = 0 and it gets thinner, ε₃₃ = −0.000225. Right, a long dam: a slice in the middle cannot move along the length, so ε₃₃ = 0 and a stress σ₃₃ = 45 MPa appears](images/ca-plane-cases.svg)

## Saint-Venant's principle
<!-- bite: a32fafff-4878-403a-ab19-ece54edcd8f6 -->

The result that makes engineering practical:

> **Far from the point of load application, the stress distribution depends only on the resultant force and moment, not on the details of how the load was applied.**

Bolt, weld, or clamp a bar — beyond roughly one characteristic dimension from the attachment, the stress field is the same.

**This is why beam theory works.** You don't model the bolt pattern; you apply a resultant and trust that the interesting region is far enough away. It's also why **you must not trust FE stresses at a point load or a fixed constraint** — those are exactly the regions where the principle doesn't apply, and the singular stresses there are artefacts of the idealisation, not predictions.

A point load in a continuum gives infinite stress. Real loads are distributed; the model isn't.

## Stress concentration
<!-- bite: 774bb598-004b-4b86-b13c-67f0f745911f -->

Cut a small nick in a plastic wrapper and it tears from there. Shape makes stress pile up. Take a very wide plate pulled with $\sigma_0$, with an elliptical hole in it: $a$ is half its width **across** the pull and $b$ half its width **along** the pull. The largest stress, at the edge of the hole, is:

$$\sigma_{max} = \sigma_0\left(1 + \frac{2a}{b}\right)$$

For a **circular hole** ($a = b$), $K_t = 3$. **Three times the nominal stress**, regardless of hole size.

## Stress concentration: what it means for design
<!-- bite: 96a06ad7-5ee5-56e7-8ac8-1458f6ea002e -->

**Size doesn't reduce concentration.** A tiny hole concentrates stress as much as a large one — it's the *shape*, not the scale. (Size matters for fatigue and fracture through other mechanisms, but not for $K_t$.)

**As $b \to 0$ the ellipse becomes a crack and $\sigma_{max} \to \infty$.** Continuum elasticity predicts infinite stress at a crack tip, which is the theory announcing its own limit. Fracture mechanics replaces the stress with the **stress intensity factor** $K$, which is finite and measurable. → [[continuum-mechanics/18-failure-and-yield|Failure and Yield]]

**Design implication:** sharp internal corners are where parts crack. Generous fillets are not cosmetic — going from a sharp corner to a radius can halve the peak stress, and it's the cheapest fix available. Peterson's charts tabulate $K_t$ for standard geometries and are still used daily.

## Worked example 4: a hole and a slot
<!-- bite: 5fe274bd-524d-50c4-93f7-54f550acb33a -->

A wide plate is pulled with $\sigma_0 = 60$ MPa. Find the peak stress for a round hole, for a slot across the pull ($a = 10$ mm, $b = 2$ mm), and for the same slot along the pull ($a = 2$ mm, $b = 10$ mm).

**Round hole**, $a = b$:

$$\begin{aligned}
\sigma_{max} &= \sigma_0\left(1 + \dfrac{2a}{b}\right) &&\text{$a/b = 1$} \\
\sigma_{max} &= 60(1 + 2) &&\text{add} \\
\sigma_{max} &= 60 \times 3 &&\text{multiply} \\
\sigma_{max} &= \mathbf{180} \text{ MPa}
\end{aligned}$$

**Slot across the pull:**

$$\begin{aligned}
\sigma_{max} &= \sigma_0\left(1 + \dfrac{2a}{b}\right) &&\text{put the values in} \\
\sigma_{max} &= 60\left(1 + \dfrac{2 \times 10}{2}\right) &&\text{work out the fraction} \\
\sigma_{max} &= 60(1 + 10) &&\text{add} \\
\sigma_{max} &= 60 \times 11 &&\text{multiply} \\
\sigma_{max} &= \mathbf{660} \text{ MPa}
\end{aligned}$$

**Slot along the pull:**

$$\begin{aligned}
\sigma_{max} &= \sigma_0\left(1 + \dfrac{2a}{b}\right) &&\text{put the values in} \\
\sigma_{max} &= 60\left(1 + \dfrac{2 \times 2}{10}\right) &&\text{work out the fraction} \\
\sigma_{max} &= 60(1 + 0.4) &&\text{add} \\
\sigma_{max} &= 60 \times 1.4 &&\text{multiply} \\
\sigma_{max} &= \mathbf{84} \text{ MPa}
\end{aligned}$$

The same slot, turned, is almost eight times less dangerous. (660 MPa is past yield for ordinary steel, so there the metal would yield first.)

![Stress beside a round hole in a wide plate pulled with 60 MPa. At the edge of the hole it is 180 MPa, three times as much. One radius further out it is 73 MPa, and soon it is back to 60 MPa](images/ca-hole.svg)

## Strain energy
<!-- bite: cb2c8b9d-a10b-448d-9e30-90a9cf10330e -->

A stretched material stores energy, like a drawn catapult:

$$U = \frac{1}{2}\int_V \sigma_{ij}\varepsilon_{ij}\,dV$$

![Stress against strain for steel up to 100 MPa and a strain of 0.0005. The shaded triangle under the line is the stored energy: half × 100 MPa × 0.0005 = 25 000 joules in each cubic metre](images/ca-energy.svg)

Energy gives you a second way into every problem, and often a faster one:

**Castigliano's theorem** — deflection at a load point is $\partial U/\partial P$. The quickest way to get a deflection in a frame or truss by hand.

**The principle of minimum potential energy** — the true displacement field minimises total potential energy among all compatible fields. **This is the foundation of the finite element method**, which searches a finite-dimensional space of trial functions for the minimiser. → [[continuum-mechanics/19-computational-methods-and-fem|FEM]]

**Virtual work** — the workhorse for deriving element formulations and for hand analysis of frames.

## Uniqueness
<!-- bite: 1be655ac-1c72-4a05-99d4-9a2a5c06d62a -->

For a well-posed problem — a positive-definite stiffness tensor and adequate boundary conditions — **the linear elastic solution is unique** (Kirchhoff's theorem).

That's a strong guarantee and it's why linear elastic FE is reliable: there is one answer, and a converged solution has found it. Nonlinear problems lose this — buckling has multiple equilibria, plasticity is path-dependent, and contact problems can have several solutions. The certainty you get in linear analysis is special, and it's worth noticing when you leave it behind.

**"Adequate boundary conditions"** means enough to eliminate rigid-body motion. Six constraints in 3D (three translations, three rotations). Fewer, and the stiffness matrix is singular — the most common beginner FE failure, reported as "insufficient boundary conditions" or a solver that simply won't converge.

## Common pitfalls
<!-- bite: 2dd45004-cef9-5ac4-a76a-b5e75c832201 -->

1. **Using $\sigma = E\varepsilon$ when more than one stress acts.** It only holds for a pull in one direction with the sides free.
2. **Mixing up $\varepsilon_{12}$ and $\gamma_{12}$.** $\sigma_{12} = 2\mu\varepsilon_{12} = G\gamma_{12}$. Use one of them, not half of each.
3. **Thinking plane stress means no strain through the plate.** The plate gets thinner. It is the stress that is zero.
4. **Swapping $a$ and $b$ in the hole formula.** $a$ is the half-width across the pull.

## Check your understanding
<!-- bite: 587b4226-2072-5e7e-b168-aa1da454e68e -->

1. <!-- q: exact id="de09b8e8-b91c-5029-8a02-2c52ef572d90" answer="0.002" -->
   An aluminium bar ($E = 70\,000$ MPa) carries 140 MPa along its length. What is the strain along it?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \varepsilon_{11} &= \dfrac{\sigma_{11}}{E} &&\text{put the values in} \\
   \varepsilon_{11} &= \dfrac{140}{70\,000} &&\text{divide} \\
   \varepsilon_{11} &= 0.002
   \end{aligned}$$

   </details>

2. <!-- q: exact id="535f1a4c-1690-5892-9c8a-3afb44dc9752" answer="40" -->
   A material has $E = 100$ GPa and $\nu = 0.25$. What is its shear modulus $G$ in GPa?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   G &= \dfrac{E}{2(1+\nu)} &&\text{put the values in} \\
   G &= \dfrac{100}{2(1 + 0.25)} &&\text{add} \\
   G &= \dfrac{100}{2 \times 1.25} &&\text{multiply} \\
   G &= \dfrac{100}{2.5} &&\text{divide} \\
   G &= 40 \text{ GPa}
   \end{aligned}$$

   </details>

3. <!-- q: mcq id="f59cc848-a287-57ca-855b-408201f39a72" -->
   A steel shelf bracket bends too much. Which change will help?

   - [ ] a stronger grade of steel
   - [ ] heat treatment
   - [x] a deeper section
   - [ ] a shinier finish

   <details><summary>Answer</summary>

   Every steel has about the same $E$, so a stronger grade bends just as much. The shape has to change.

   </details>

4. <!-- q: exact id="0785ad98-a3ba-5568-9383-1ec667504881" answer="-1" -->
   A long concrete dam ($\nu = 0.2$) has $\sigma_{11} = -3$ MPa and $\sigma_{22} = -2$ MPa in its cross-section. What is $\sigma_{33}$ in MPa, along the dam?

   <details><summary>Answer</summary>

   A long body is plane strain.

   $$\begin{aligned}
   \sigma_{33} &= \nu(\sigma_{11} + \sigma_{22}) &&\text{put the values in} \\
   \sigma_{33} &= 0.2(-3 - 2) &&\text{add} \\
   \sigma_{33} &= 0.2 \times (-5) &&\text{multiply} \\
   \sigma_{33} &= -1 \text{ MPa}
   \end{aligned}$$

   </details>

5. <!-- q: exact id="999a73c9-4b18-53ca-89d6-2e41cf8229a3" answer="200" -->
   A wide plate is pulled with 40 MPa. It has an elliptical hole, 6 mm half-width across the pull and 3 mm along it. What is the peak stress in MPa?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \sigma_{max} &= \sigma_0\left(1 + \dfrac{2a}{b}\right) &&\text{put the values in} \\
   \sigma_{max} &= 40\left(1 + \dfrac{2 \times 6}{3}\right) &&\text{work out the fraction} \\
   \sigma_{max} &= 40(1 + 4) &&\text{add} \\
   \sigma_{max} &= 40 \times 5 &&\text{multiply} \\
   \sigma_{max} &= 200 \text{ MPa}
   \end{aligned}$$

   </details>

6. <!-- q: open id="fc10e96a-f781-5ee8-961c-d865a6ab78d0" -->
   A computer model shows a huge stress right where a point load is applied. Should you redesign the part? Say why.

   <details><summary>Answer</summary>

   Not because of that number. A point load on a continuum gives infinite stress, so the value there is made by the idealisation. Real loads are spread over an area. By Saint-Venant's principle, the stress about one part-width away depends only on the total force and moment, so read it there, or model the real contact area.

   </details>

## Before moving on
<!-- bite: b0398c12-647e-57f0-9c9f-59e5fc1952e8 -->

You can go between stress and strain, choose the right two-dimensional shortcut, and say where stress will pile up. **Next:** [[continuum-mechanics/15-beams-and-structures|15 — Beams and Structures]]: what Hooke's law becomes for long thin parts, which is where the useful formulas live.

## Related
<!-- bite: 53652ff0-f817-4628-8a31-77c5b436c24c -->
- [[continuum-mechanics/13-constitutive-models|Constitutive Models]] — where Hooke's law sits among alternatives
- [[continuum-mechanics/15-beams-and-structures|Beams and Structures]] — the engineering specialisations
- [[continuum-mechanics/19-computational-methods-and-fem|FEM]] — solving this numerically
- [[continuum-mechanics/index|Continuum mechanics map]]

## About this lesson
<!-- bite: 9eaa1a79-18bb-4db4-8b31-43bde07164c8 -->

**Level:** Intermediate → Advanced. **Covers:** Two constants, one linear PDE, and most of structural engineering. The special case that carries the field.
