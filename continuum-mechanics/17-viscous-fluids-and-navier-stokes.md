---
id: 822d7d11-373c-4d9f-ba30-e26f7d6a18da
---

# Viscous Fluids and Navier–Stokes

**A viscous fluid is a liquid or gas that resists flowing, like honey resists more than water, and the Navier–Stokes equations describe how such fluids move.**

## Before you start
<!-- bite: 642fa23c-6a31-5432-a42d-f2c18c026459 -->

You should have worked through [[continuum-mechanics/12-conservation-laws|12 — Conservation Laws]] and [[continuum-mechanics/13-constitutive-models|13 — Constitutive Models]], and remember the rate of deformation $\mathbf{D}$ from [[continuum-mechanics/08-kinematics-of-deformation|lesson 08]].

After this lesson you will be able to:

1. say what each term in the Navier–Stokes equations does;
2. work out a Reynolds number and predict whether a flow is smooth or turbulent;
3. find the flow through a thin pipe, and say what narrowing it does;
4. find how fast a tiny droplet falls;
5. explain boundary layers, separation and why turbulence has to be modelled.

## What a viscous fluid is
<!-- bite: 9d6cba91-893d-4774-8a2a-9ae756011929 -->

A solid resists how far you deform it. What about honey? Push it slowly and it hardly resists; push it fast and it fights you. It resists how **fast** you deform it, and that resistance is called viscosity.

> **Viscosity is a measure of a fluid's resistance to flow: the ratio of the shear stress in the fluid to its rate of shear.**

Put that into the momentum balance and you get the Navier–Stokes equations. They are used to design aeroplanes and forecast the weather, yet nobody has proved that they always have a smooth solution.

## Think of it like this
<!-- bite: c581e9e8-ddeb-598f-b7e1-12f04c25c4d7 -->

Put a pack of cards on a table and push the top card sideways. Each card drags the one below it a little, and the bottom card stays on the table. A fluid flows in layers in the same way, and the rubbing between layers is viscosity.

![A pack of cards pushed from the top. Each card slides a little over the one below, and the bottom card stays on the table. Layers of a fluid slide over each other the same way, and rubbing between layers is viscosity](images/ca-pack.svg)

Where it stops matching: a fluid has no real cards, and when it moves fast enough the neat layers break up into eddies.

## Newtonian fluids
<!-- bite: 18ee4ff1-03ba-44d6-920e-b861fe1c2236 -->

A fluid cannot sustain shear at rest. So stress depends on the **rate** of deformation, not the amount:

$$\boxed{\sigma_{ij} = -p\,\delta_{ij} + 2\mu D_{ij} + \lambda' D_{kk}\delta_{ij}}$$

where $D_{ij} = \tfrac{1}{2}(v_{i,j} + v_{j,i})$ is the rate of deformation. For incompressible flow, $D_{kk}=0$ and the last term drops:

$$\sigma_{ij} = -p\,\delta_{ij} + 2\mu D_{ij}$$

Compare with [[continuum-mechanics/14-linear-elasticity|Hooke's law]] — identical structure, with strain replaced by strain *rate*. That's the entire solid/fluid distinction. → [[continuum-mechanics/01-what-continuum-mechanics-is|What Continuum Mechanics Is]]

**It depends on $\mathbf{D}$, never on the spin $\mathbf{W}$.** A bucket of water in steady solid-body rotation has $\mathbf{D} = \mathbf{0}$ and experiences no viscous stress — correct, since it isn't deforming. If viscous stress depended on the full velocity gradient, spinning a bucket would heat the water. → [[continuum-mechanics/08-kinematics-of-deformation|Kinematics]]

**Viscosity** $\mu$ in Pa·s. Air ≈ $1.8\times10^{-5}$, water ≈ $10^{-3}$, olive oil ≈ 0.08, honey ≈ 10, pitch ≈ $2\times10^8$. **Kinematic viscosity** $\nu = \mu/\rho$ (m²/s) is what actually appears in the equations — and note air's $\nu$ is about **15× water's**, despite being far less viscous, because it's so much less dense.

## The Navier–Stokes equations
<!-- bite: 23d60820-73aa-47dd-a154-be92cd14dbba -->

Substitute the Newtonian model into [[continuum-mechanics/12-conservation-laws|the momentum balance]]:

$$\boxed{\rho\left(\frac{\partial v_i}{\partial t} + v_j\frac{\partial v_i}{\partial x_j}\right) = -\frac{\partial p}{\partial x_i} + \mu\frac{\partial^2 v_i}{\partial x_j \partial x_j} + \rho b_i}$$

with incompressibility as a constraint:

$$\frac{\partial v_i}{\partial x_i} = 0$$

Reading the terms:

$$\underbrace{\rho\frac{\partial \mathbf{v}}{\partial t}}_{\text{unsteady}} + \underbrace{\rho(\mathbf{v}\cdot\nabla)\mathbf{v}}_{\textbf{convective — the problem}} = \underbrace{-\nabla p}_{\text{pressure}} + \underbrace{\mu\nabla^2\mathbf{v}}_{\text{viscous}} + \underbrace{\rho\mathbf{b}}_{\text{body force}}$$

**Four equations** (three momentum + continuity), **four unknowns** ($v_1, v_2, v_3, p$). Closed — and unsolved in general.

## The convective term
<!-- bite: bea976d3-b78d-4519-9ebf-80fb3f9175e9 -->

$(\mathbf{v}\cdot\nabla)\mathbf{v}$ is **quadratic in the unknown**, and it is the source of essentially every difficulty in fluid dynamics.

Without it, Navier–Stokes is a linear PDE with well-understood solutions. With it:

- **No general analytical solution exists.** A handful of exact solutions are known for highly symmetric cases
- **Turbulence.** Energy cascades from large eddies to small, chaotically
- **Sensitivity to initial conditions** — the origin of the "butterfly effect"
- **The Clay Millennium Prize** asks whether smooth solutions exist for all time in 3D. Unsolved

**It also explains steady acceleration.** In a converging nozzle at steady state, $\partial\mathbf{v}/\partial t = 0$ everywhere and fluid still speeds up, because it moves into a region of higher velocity. That's convection, and it catches people constantly. → [[continuum-mechanics/08-kinematics-of-deformation|material derivative]]

## The Reynolds number
<!-- bite: 4ee6f6cb-e049-43ab-8299-08b3c1a23663 -->

Will a flow be smooth or full of eddies? One number tells you. $V$ is a typical speed and $L$ a typical size, such as the diameter of a pipe:

$$\boxed{Re = \frac{\rho V L}{\mu} = \frac{VL}{\nu} = \frac{\text{inertial forces}}{\text{viscous forces}}}$$

**The single most important number in fluid mechanics.**

| $Re$ | Regime |
|---|---|
| $\ll 1$ | **Stokes flow** — viscosity dominates, inertia negligible |
| $\sim 1$–$10^3$ | laminar, both matter |
| $\sim 2300$ | **transition** in a pipe |
| $> 10^4$ | **turbulent** — inertia dominates |

Typical values: bacteria swimming $10^{-5}$ · blood in capillaries $10^{-3}$ · a fish $10^4$ · a car $10^7$ · an airliner $10^8$.

## The Reynolds number: what it lets you do
<!-- bite: 1ebae6da-3468-5477-9624-67c03356393b -->

**Dynamic similarity** lets engineers test small models: two flows with the same $Re$ and the same geometry are the *same flow*, scaled. A 1:50 scale model in a wind tunnel at matched $Re$ predicts the full-size behaviour. (Matching it is hard: 50 times smaller needs 50 times faster, or denser air.) Every wind tunnel, tow tank and pipe-flow correlation depends on it.

**Very low Reynolds numbers feel strange.** At $Re \ll 1$ the convective term vanishes and Stokes flow is **linear and time-reversible** — reverse the forcing and the fluid retraces its path exactly. That's why bacteria can't swim with a reciprocating motion (Purcell's "scallop theorem") and why they use rotating flagella instead. It's also why stirring dye into glycerine can be un-stirred by reversing the rotation, which is a startling demonstration.

## Worked example 1: water and honey in the same pipe
<!-- bite: ffecb9bb-3455-5c94-80ef-fd608b306d54 -->

Water ($\rho = 1000$ kg/m³, $\mu = 0.001$ Pa·s) and honey ($\rho = 1400$ kg/m³, $\mu = 10$ Pa·s) each flow at 0.5 m/s in a pipe 0.02 m wide. Which flow is turbulent?

**Water:**

$$\begin{aligned}
Re &= \dfrac{\rho V L}{\mu} &&\text{put the values in} \\
Re &= \dfrac{1000 \times 0.5 \times 0.02}{0.001} &&\text{multiply} \\
Re &= \dfrac{10}{0.001} &&\text{divide} \\
Re &= \mathbf{10\,000}
\end{aligned}$$

**Honey:**

$$\begin{aligned}
Re &= \dfrac{\rho V L}{\mu} &&\text{put the values in} \\
Re &= \dfrac{1400 \times 0.5 \times 0.02}{10} &&\text{multiply} \\
Re &= \dfrac{14}{10} &&\text{divide} \\
Re &= \mathbf{1.4}
\end{aligned}$$

A pipe flow changes over at about 2300. The water is turbulent, and the honey slides along in smooth layers.

![Reynolds numbers on a scale where each step is ten times bigger. Honey in a pipe is at 1.4, the change to turbulence in a pipe is at 2300, water in the same pipe is at 10 000, a car at 10⁷ and an airliner at 10⁸](images/ca-reynolds.svg)

## Boundary conditions
<!-- bite: c6a80bf6-18d4-4e74-97e2-744485228812 -->

**The no-slip condition** — fluid velocity at a solid wall equals the wall's velocity:

$$\mathbf{v}_{\text{fluid}} = \mathbf{v}_{\text{wall}} \quad\text{at the surface}$$

Experimentally verified, and it's the origin of viscous drag, boundary layers, and why a fan blade gathers dust rather than blowing it off — the air right at the surface isn't moving.

(It fails for rarefied gases where the Knudsen number is significant, and for some engineered superhydrophobic surfaces, where slip is real and useful.)

**Free surface** — traction continuity, plus surface tension where curvature matters.

**Inlet/outlet** — prescribed velocity or pressure. Outlet conditions are a persistent practical headache in CFD: place the boundary too close to a body and it contaminates the solution.

## Boundary layers
<!-- bite: 828759c4-1ca4-42a5-96fc-62dbc3c375ee -->

Prandtl's 1904 insight, which created modern aerodynamics.

At high $Re$, viscosity is negligible almost everywhere — **except in a thin layer near a wall**, where no-slip forces the velocity from zero to the free-stream value.

![Air at 10 m/s over a flat plate. At the plate the air does not move. The speed climbs to 10 m/s inside a thin layer that gets thicker along the plate and is only 6 mm thick after 1 m. The height is drawn far too big](images/ca-boundary-layer.svg)

The thickness $\delta$ after a length $L$ of wall follows:

$$\frac{\delta}{L} \sim \frac{1}{\sqrt{Re}}$$

The sign $\sim$ means "grows like". On a smooth flat plate the number in front is about 5.

## Boundary layers: drag and separation
<!-- bite: 93c11e09-bcdc-5439-9b8e-e87716da3a33 -->

How can such a thin layer matter?

**It resolves d'Alembert's paradox** — inviscid theory predicts zero drag on any body, which is obviously wrong. The resolution: viscosity matters in a vanishingly thin layer, and that layer determines the drag on the entire body.

**Separation** is the consequence that matters. Against an adverse pressure gradient (pressure rising downstream), the boundary layer can reverse and detach:

- **Attached flow** → low drag, high lift
- **Separated flow** → wake, high pressure drag, **stall**

Nearly all aerodynamic design is about controlling separation. Golf-ball dimples work by **tripping the boundary layer turbulent** — a turbulent layer has more momentum near the wall, resists separation longer, gives a narrower wake, and roughly halves the drag. A dimpled ball flies about twice as far as a smooth one.

## Exact solutions
<!-- bite: cbafb65e-2de1-4359-bce0-78b9de1d5439 -->

Very few exist, and they're worth knowing because they anchor intuition.

**Couette flow** — between parallel plates, one moving. The speed grows in a straight line across the gap, as in [[continuum-mechanics/12-conservation-laws|the heated oil of lesson 12]].

**Poiseuille flow** — pressure-driven in a pipe. **Parabolic** profile, giving the Hagen–Poiseuille law:

$$Q = \frac{\pi R^4 \Delta p}{8\mu L}$$

**Flow rate goes as $R^4$.** Halving a pipe's radius cuts flow by a factor of 16 at fixed pressure. That's why arterial narrowing is so dangerous, why a partially blocked pipe is dramatically worse than it looks, and why needle gauge matters so much clinically.

**Stokes flow past a sphere** — drag $F = 6\pi\mu R V$, valid for $Re \ll 1$. This is what terminal velocity for dust, mist and sedimenting particles is computed from.

## Worked example 2: a narrowed pipe
<!-- bite: 2361c3af-cb14-5578-8907-056c32e7b48d -->

Water ($\mu = 0.001$ Pa·s) is pushed through a tube 1 m long and $R = 0.001$ m in radius by a pressure drop of 1000 Pa. What is the flow? What is it if the radius halves?

1. **The flow:**

$$\begin{aligned}
Q &= \dfrac{\pi R^4\,\Delta p}{8\mu L} &&\text{put the values in} \\
Q &= \dfrac{\pi \times 0.001^4 \times 1000}{8 \times 0.001 \times 1} &&\text{work out the top and the bottom} \\
Q &= \dfrac{3.14 \times 10^{-9}}{0.008} &&\text{divide} \\
Q &= 3.93 \times 10^{-7} \text{ m}^3\text{/s}
\end{aligned}$$

   That is **0.393 mL** each second.
2. **Is it smooth?** The mean speed is $Q$ over the area, 0.125 m/s, so $Re = \dfrac{1000 \times 0.125 \times 0.002}{0.001} = 250$. Yes, so the formula holds.
3. **Half the radius:** $\left(\tfrac12\right)^4 = \tfrac{1}{16}$, so $0.393 \div 16 = \mathbf{0.0245}$ **mL** each second.

![Speed across two pipes under the same pressure. Both profiles are parabolas, fastest in the middle and 0 at the wall. The pipe with half the radius has a quarter of the top speed and a quarter of the area, so it carries 16 times less](images/ca-pipe-flow.svg)

## Worked example 3: a droplet of mist
<!-- bite: 515d0052-331e-5b23-8bf7-ee186c172732 -->

A water droplet of radius $R = 10^{-5}$ m falls in still air, $\mu = 1.8 \times 10^{-5}$ Pa·s. How fast? (Air is so light that its push upwards can be left out.)

The speed is steady when the drag equals the weight:

$$\begin{aligned}
6\pi\mu R V &= \tfrac43 \pi R^3 \rho g &&\text{divide both sides by $6\pi\mu R$} \\
V &= \dfrac{4\pi R^3 \rho g}{3 \times 6\pi\mu R} &&\text{cancel $\pi$ and one $R$} \\
V &= \dfrac{4 R^2 \rho g}{18\mu} &&\text{halve the top and the bottom} \\
V &= \dfrac{2 R^2 \rho g}{9\mu} &&\text{put the values in} \\
V &= \dfrac{2 \times 10^{-10} \times 1000 \times 9.81}{9 \times 1.8 \times 10^{-5}} &&\text{multiply} \\
V &= \dfrac{1.962 \times 10^{-6}}{1.62 \times 10^{-4}} &&\text{divide} \\
V &= \mathbf{0.0121} \text{ m/s}
\end{aligned}$$

About 12 mm each second, which is why mist seems to hang in the air. Check: $Re = \dfrac{1.2 \times 0.0121 \times 0.00002}{0.000018} = 0.016$, far below 1, so Stokes' formula was allowed.

![Falling speed of a water droplet in air against its radius. It grows with the square of the radius: 3 mm/s for 5 micrometres, 12 mm/s for 10 and 48 mm/s for 20. Beside it, a droplet with its weight down and an equal drag up](images/ca-droplet.svg)

## Turbulence
<!-- bite: 69f6d73f-9fc1-458d-8432-586f7119890d -->

Above a critical $Re$, flow becomes chaotic — three-dimensional, unsteady, with a wide range of eddy sizes.

**The energy cascade** (Kolmogorov): energy enters at large scales, transfers to progressively smaller eddies, and dissipates as heat at the smallest — the **Kolmogorov microscale** $\eta \sim L\,Re^{-3/4}$.

**Why direct simulation is infeasible:** resolving every scale requires roughly $Re^{9/4}$ grid points. For an airliner at $Re = 10^8$, that's around $10^{18}$ cells. Direct simulation is a research tool for low $Re$, not an engineering method.

## Turbulence: modelling it
<!-- bite: 65434da2-a047-572b-a346-aec7118db0f8 -->

So engineers model the eddies instead of computing them all:

| Method | Approach | Cost |
|---|---|---|
| **RANS** (Reynolds-averaged) | time-average; model *all* turbulence ($k$–$\varepsilon$, $k$–$\omega$) | cheap — the industry workhorse |
| **LES** (large eddy) | resolve large eddies, model the small | expensive |
| **Hybrid** | RANS near walls, LES elsewhere | in between |
| **DNS** (direct) | resolve everything | research only |

**The closure problem:** time-averaging Navier–Stokes produces the **Reynolds stresses** $-\rho\overline{v_i'v_j'}$ — six new unknowns with no new equations. Every turbulence model is a hypothesis about those terms, and **there is no universally correct one.**

That's the same structural situation as [[continuum-mechanics/13-constitutive-models|constitutive modelling]] in solids: the balance laws are certain, the closure is chosen, and that's where the error lives. Turbulence modelling is arguably the largest single source of uncertainty in engineering CFD.

## Compressible flow
<!-- bite: a7eaea12-9250-4974-b6df-6507b1081712 -->

When density varies — above roughly Mach 0.3.

$$M = \frac{V}{c}, \qquad c = \sqrt{\gamma R T}$$

Now the [[continuum-mechanics/12-conservation-laws|energy equation]] couples in, and the mathematics changes character:

- **Subsonic ($M<1$)** — elliptic; disturbances propagate upstream, so the flow "knows" about a body before reaching it
- **Supersonic ($M>1$)** — hyperbolic; **nothing propagates upstream**, and you get shock waves
- **Transonic ($M \approx 1$)** — mixed, and the hardest regime to compute

**Shock waves** are near-discontinuities — a few mean free paths thick, across which pressure, density and temperature jump. They're where the continuum hypothesis is stretched thinnest, and they cause **wave drag**, which is the barrier that made supersonic flight hard.

## Computational fluid dynamics
<!-- bite: 26375783-1f60-430e-bccc-c91d585ae57f -->

Practically, you solve numerically. The characteristic difficulty is **pressure–velocity coupling**: for incompressible flow, [[continuum-mechanics/12-conservation-laws|continuity is a constraint, not an evolution equation]], and pressure has no equation of its own — it acts as a Lagrange multiplier enforcing $\nabla\cdot\mathbf{v}=0$.

The best-known method, called **SIMPLE**, guesses a pressure, finds the velocity, and corrects both until the volume balance holds. Most CFD codes have something like it at their core.

**Practical realities:**

- **Finite volume** dominates CFD (conservative by construction), where **finite element** dominates solid mechanics → [[continuum-mechanics/19-computational-methods-and-fem|FEM]]
- **Mesh quality near walls is critical.** The $y^+$ value determines whether your turbulence model's wall treatment is valid, and getting it wrong invalidates the result regardless of how fine the rest of the mesh is
- **CFD results are more uncertain than structural FE results**, and it's worth being blunt about that. Turbulence modelling, mesh dependence, and boundary placement all contribute. Validate against experiment where the answer matters

## Common pitfalls
<!-- bite: ae33bc64-6dbe-587f-91db-7b69e0385dfb -->

1. **Reading "steady" as "no acceleration".** A steady flow still speeds up where the pipe narrows.
2. **Using the pipe formula in turbulent flow.** $R^4$ holds only for smooth flow. Check $Re$ first.
3. **Picking the wrong length in $Re$.** In a pipe it is the diameter, not the radius or the pipe's length.
4. **Leaving viscosity out because $Re$ is large.** It still rules the layer at the wall, and that layer sets the drag.

## Check your understanding
<!-- bite: 7fdeb1fd-f26c-5aff-aa50-63b4da5383c4 -->

1. <!-- q: exact id="6d82cc9d-d26e-54c7-91a7-47d2c31bc587" answer="1000" -->
   Oil of density 900 kg/m³ and viscosity 0.09 Pa·s flows at 2 m/s in a pipe 0.05 m wide. What is the Reynolds number?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   Re &= \dfrac{\rho V L}{\mu} &&\text{put the values in} \\
   Re &= \dfrac{900 \times 2 \times 0.05}{0.09} &&\text{multiply} \\
   Re &= \dfrac{90}{0.09} &&\text{divide} \\
   Re &= 1000
   \end{aligned}$$

   Below 2300, so the flow is smooth.

   </details>

2. <!-- q: exact id="5b0b323d-0b92-5a23-9ef7-831679a5959c" answer="4.096" sigfigs="2" -->
   A thin pipe carries 10 mL of water each second. Deposits cut its radius to 0.8 of what it was, and the pressure stays the same. What is the new flow in mL each second? (Smooth flow.)

   <details><summary>Answer</summary>

   The flow goes as $R^4$: $0.8^4 = 0.4096$, so $10 \times 0.4096 = 4.1$ mL each second. A fifth off the radius takes away more than half the flow.

   </details>

3. <!-- q: exact id="c7f0e25e-4289-5c62-bf78-f2aba9539652" answer="108" -->
   A droplet of radius 10 millionths of a metre falls at 12 mm/s in air. How fast, in mm/s, does a droplet of three times the radius fall, if Stokes' formula still holds?

   <details><summary>Answer</summary>

   $V$ goes as $R^2$, so three times the radius falls $3^2 = 9$ times faster: $12 \times 9 = 108$ mm/s.

   </details>

4. <!-- q: mcq id="7ec30282-3879-5fb3-998a-ea13ae5edf67" -->
   Steady flow speeds up through a narrowing nozzle. Which term in the Navier–Stokes equations describes that speeding up?

   - [ ] $\rho\,\partial\mathbf{v}/\partial t$
   - [x] $\rho(\mathbf{v}\cdot\nabla)\mathbf{v}$
   - [ ] $\mu\nabla^2\mathbf{v}$
   - [ ] $\rho\mathbf{b}$

   <details><summary>Answer</summary>

   Steady means nothing changes at a fixed point, so the first term is zero. The fluid speeds up because it moves to a place where the flow is faster, and that is the convective term.

   </details>

5. <!-- q: mcq id="14fb53fa-c7e8-543e-b48a-c37fd91fef61" -->
   What is the speed of the air touching the surface of a spinning fan blade, measured from the blade?

   - [x] zero
   - [ ] half the blade speed
   - [ ] the blade speed
   - [ ] the speed of sound

   <details><summary>Answer</summary>

   Zero. This is the no-slip condition: the fluid at a wall moves with the wall. It is why dust stays on a fan blade.

   </details>

6. <!-- q: open id="4de937f7-646f-5e8c-b663-cf465a3d5f7c" -->
   Why do golf balls have dimples?

   <details><summary>Answer</summary>

   The dimples make the thin layer of air next to the ball turbulent. A turbulent layer has faster air near the surface, so it stays attached further round the back of the ball. The wake behind the ball is then narrower, the pressure drag falls by about half, and the ball flies further.

   </details>

## Before moving on
<!-- bite: d8a1d3c9-4c40-50d2-8f75-9a56d3838b47 -->

You can read the Navier–Stokes equations, sort flows by one number and solve three simple cases. **Next:** [[continuum-mechanics/18-failure-and-yield|18 — Failure and Yield]]: back to solids, to ask when they give way.

## Related
<!-- bite: 17cc337e-39e5-495c-9b66-0fdd95bb9494 -->
- [[continuum-mechanics/12-conservation-laws|Conservation Laws]] — where these equations come from
- [[continuum-mechanics/13-constitutive-models|Constitutive Models]] — non-Newtonian fluids
- [[continuum-mechanics/08-kinematics-of-deformation|Kinematics]] — the rate of deformation tensor
- [[continuum-mechanics/index|Continuum mechanics map]]

## About this lesson
<!-- bite: 2e3ea9f5-2867-47af-a4a1-80a0790362f1 -->

**Level:** Advanced. **Covers:** The same balance laws with a rate-dependent constitutive model, one nonlinear term, and a Millennium Prize problem.
