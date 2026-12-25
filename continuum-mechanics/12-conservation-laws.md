---
id: 956a2a07-67ed-4e54-ab89-dcc7f860f5fc
---

# Conservation Laws

**Conservation laws say that mass, momentum and energy are never lost, only moved around or changed in form.**

## Before you start
<!-- bite: ef762b33-71ee-45a5-8f3a-36225390d30e -->

You should have worked through [[continuum-mechanics/11-stress|11 — Stress]], and remember the material derivative from [[continuum-mechanics/08-kinematics-of-deformation|lesson 08]].

After this lesson you will be able to:

1. write any balance law as "rate of change = in − out + made inside";
2. test whether a flow keeps its volume;
3. use the momentum balance, for example to find the pressure in still water;
4. work out how fast a sheared fluid heats up;
5. count unknowns and equations, and say what is missing;
6. choose boundary conditions that make a problem solvable.

## What a conservation law is
<!-- bite: 85d1e51c-dccb-4506-b953-be6f885d854b -->

How do you write one for a material that bends and flows? With one pattern every time: what changes inside a region equals what flows in across its boundary plus what is made inside it.

## Think of it like this
<!-- bite: ffc34a94-0e1d-4728-b2c6-f796048a8f0c -->

Water runs into a tank at 5 kg/s and out at 3 kg/s. Nobody has to look inside to know that the tank gains 2 kg every second.

![A tank with water coming in at 5 kg/s and going out at 3 kg/s. No water is made inside, so the amount in the tank grows by 5 − 3 + 0 = 2 kg/s. Every balance law has this shape.](images/cn-balance.svg)

Where it stops matching: a tank has walls and two pipes. In a material we draw the walls ourselves, anywhere we like, and things can cross them everywhere.

## The pattern
<!-- bite: a992e7b3-7cd7-40a7-a4d1-2c3397ed4cc3 -->

Every balance law here has the same shape:

> **rate of change of X inside a region = flux of X across its boundary + production of X inside**

And every one is derived the same way:

1. Write the statement as integrals over an arbitrary material volume
2. Convert surface integrals to volume integrals with the **divergence theorem**
3. Collect everything under one integral
4. Argue that since the volume is *arbitrary*, the integrand must vanish pointwise

Step 4 is the move that converts a global statement into a PDE. **Learn the pattern once and all four derivations are the same exercise.** → [[continuum-mechanics/02-index-notation-and-tensors-3|Index Notation and Tensors 3]]

## The pattern: two tools it needs
<!-- bite: a6fae32b-0da8-4f21-bed7-28e3751583ce -->

Two tools come back in every derivation.

**The divergence theorem:** $\displaystyle\int_S a_i n_i\,dS = \int_V a_{i,i}\,dV$

**Reynolds transport theorem** — how to differentiate an integral over a *moving* material volume:

$$\frac{D}{Dt}\int_V \phi\,dV = \int_V \left(\frac{\partial \phi}{\partial t} + (\phi v_i)_{,i}\right)dV$$

That's the material derivative from [[continuum-mechanics/08-kinematics-of-deformation|lesson 08]], applied to an integral. It's the bridge between "follow the material" and "watch a fixed region".

## 1. Conservation of mass
<!-- bite: 755a457c-063f-4cc6-9781-efb34705156f -->

Mass is neither created nor destroyed.

$$\frac{D}{Dt}\int_V \rho\,dV = 0$$

Apply the pattern:

1. **Reynolds transport theorem** with $\phi = \rho$: $\displaystyle\int_V \left(\frac{\partial\rho}{\partial t} + (\rho v_i)_{,i}\right)dV = 0$.
2. **The volume is arbitrary**, so what is inside the brackets must be zero everywhere:

$$\boxed{\frac{\partial \rho}{\partial t} + (\rho v_i)_{,i} = 0}$$

The **continuity equation**. Equivalently $\dfrac{D\rho}{Dt} + \rho\,v_{i,i} = 0$.

## 1. Conservation of mass: when the volume can't change
<!-- bite: 49e936d0-e079-42e5-85d7-01be8144b531 -->

**Incompressible flow** means $D\rho/Dt = 0$, which forces

$$v_{i,i} = \nabla \cdot \mathbf{v} = 0$$

A divergence-free velocity field. This is a **constraint, not an evolution equation** — nothing tells you how it evolves, it must simply hold at every instant. That's what makes incompressible Navier–Stokes awkward to solve numerically: pressure becomes a Lagrange multiplier enforcing the constraint rather than a thermodynamic variable, and you get a saddle-point problem. → [[continuum-mechanics/17-viscous-fluids-and-navier-stokes|Navier–Stokes]]

In Lagrangian (solid) form, mass conservation is simply

$$\rho_0 = J\rho$$

reference density equals Jacobian times current density. Cleaner, and it's one reason solid mechanics prefers the material description.

## Worked example 1: does this flow keep its volume?
<!-- bite: a586aa1a-1688-4c03-a430-924086e8ef41 -->

**What we know:** $\mathbf{v} = (2x_1,\ -2x_2,\ 0)$, in metres per second.

1. **Divergence:** $v_{i,i} = \dfrac{\partial v_1}{\partial x_1} + \dfrac{\partial v_2}{\partial x_2} + \dfrac{\partial v_3}{\partial x_3}$
   - $= 2 - 2 + 0$
   - $= 0$.
2. **Read it:** the volume is kept. The fluid stretches along $x_1$ exactly as fast as it is squashed along $x_2$.

![The flow v = (2x₁, −2x₂, 0). Arrows point away along x₁ and inwards along x₂. A grey unit square of fluid becomes, 0.2 s later, the blue rectangle 1.492 wide and 0.670 high. Its area is still 1, because div v = 2 − 2 = 0.](images/cn-no-volume-change.svg)

## 2. Balance of linear momentum
<!-- bite: 1b67baa0-d892-4808-bd50-9f5f0ca565cb -->

Newton's second law for a continuum. Forces come in two kinds:

- **Body forces** $\rho b_i$ — gravity, electromagnetic, acting throughout the volume
- **Surface tractions** $t_i = \sigma_{ij}n_j$ — contact forces on the boundary

$$\frac{D}{Dt}\int_V \rho v_i\,dV = \int_V \rho b_i\,dV + \int_S \sigma_{ij}n_j\,dS$$

The divergence theorem turns the surface integral into $\int_V \sigma_{ij,j}\,dV$. Mass is conserved, so the left side becomes $\int_V \rho\,\frac{Dv_i}{Dt}\,dV$. The volume is arbitrary, so:

$$\boxed{\sigma_{ij,j} + \rho b_i = \rho\,\frac{Dv_i}{Dt}}$$

**Cauchy's equation of motion**, and the single most important equation in the field.

## 2. Balance of linear momentum: what it turns into
<!-- bite: 145e9a53-0f3a-49fe-9130-d3e1b99798d2 -->

Cauchy's equation becomes a different famous equation for each choice you make:

| Set | Get |
|---|---|
| $\dfrac{Dv_i}{Dt} = 0$ | **static equilibrium** $\sigma_{ij,j} + \rho b_i = 0$ — most of solid mechanics |
| $\boldsymbol\sigma$ = Newtonian fluid | **Navier–Stokes** |
| $\boldsymbol\sigma$ = Hooke's law | **Navier's equations** of elastodynamics |
| $\boldsymbol\sigma = -p\mathbf{I}$ | **Euler's equations** — inviscid flow |

> **One equation, every material.** The balance law is universal; what changes is the constitutive model you substitute for $\boldsymbol\sigma$. That's the structural point of [[continuum-mechanics/01-what-continuum-mechanics-is|lesson 01]] made concrete.

Expanding the material derivative gives the nonlinear convective term:

$$\rho\left(\frac{\partial v_i}{\partial t} + v_j v_{i,j}\right) = \sigma_{ij,j} + \rho b_i$$

That $v_j v_{i,j}$ is why fluid dynamics is hard.

## Worked example 2: the pressure in still water
<!-- bite: 3a98f2b8-1d18-4885-ae30-7ac9affa4eb1 -->

**What we know:** the water is at rest, so $\boldsymbol\sigma = -p\mathbf{I}$ and $\frac{Dv_i}{Dt} = 0$. The $x_3$ axis points up, so $b_3 = -g$.

1. **Balance along $x_3$:** $\sigma_{33,3} + \rho b_3 = 0$.
2. **Put in the stress and the weight:** $-\dfrac{\partial p}{\partial x_3} - \rho g = 0$.
3. **Rearrange:** $\dfrac{\partial p}{\partial x_3} = -\rho g$, so the pressure drops as you go up.
4. **At a depth $h$ below the surface:** $p = \rho g h$, on top of the air pressure.
5. **At 3 m:** $p = 1000 \times 9.81 \times 3$
   - $= 29\,430$ Pa, about $29.4$ kPa.

![Extra pressure in still water against depth: 0 at the surface, 9.8 kPa at 1 m, 19.6 kPa at 2 m and 29.4 kPa at 3 m. The line is straight because each metre of water adds the same weight.](images/cn-water-pressure.svg)

## 3. Balance of angular momentum
<!-- bite: 5154019b-5154-4a80-949c-ea40bc1b3daa -->

Moments balance too. Running the same derivation on $\displaystyle\frac{D}{Dt}\int_V \rho\,\epsilon_{ijk}x_j v_k\,dV$ and subtracting the linear-momentum result leaves:

$$\epsilon_{ijk}\,\sigma_{jk} = 0 \quad\Longrightarrow\quad \boxed{\sigma_{ij} = \sigma_{ji}}$$

**Angular momentum balance is exactly the statement that the stress tensor is symmetric.** It contributes no new differential equation — it constrains the stress tensor instead, cutting nine components to six.

That's a genuinely elegant result: a conservation law that shows up as an algebraic symmetry rather than a PDE. → [[continuum-mechanics/11-stress|Stress]]

(In micropolar continua with distributed couples it *does* give an extra equation and $\boldsymbol\sigma$ is non-symmetric — relevant to granular media, out of scope here.)

## 4. Conservation of energy
<!-- bite: e70aaed2-e911-41e2-8d75-c494076e2799 -->

The first law of thermodynamics for a continuum:

$$\boxed{\rho\,\frac{De}{Dt} = \sigma_{ij}D_{ij} - q_{i,i} + \rho r}$$

where $e$ is internal energy per unit mass, $q_i$ the heat flux, $r$ a heat source, and $D_{ij}$ the rate of deformation.

**The term $\sigma_{ij}D_{ij}$ is the stress power** — the rate at which the stresses do work on the material, for each cubic metre. It's the reason:

- Repeatedly bending a paperclip heats it — plastic work becomes heat
- Viscous fluids dissipate energy and warm up
- High-speed metal forming needs thermal coupling in the simulation
- Damping in a vibrating structure is energy leaving mechanically and arriving thermally

## 4. Conservation of energy: when you need it
<!-- bite: b6f64c67-9785-4a1e-ae05-6163075cc953 -->

**Where energy balance matters:** thermo-mechanical coupling (thermal stress, forming, welding), compressible flow (where pressure, density and temperature are linked), and anything where dissipation is significant.

**Where it doesn't:** isothermal small-strain elasticity — which is most of undergraduate solid mechanics, and why the energy equation often goes unmentioned.

## Worked example 3: oil that heats itself
<!-- bite: 336be779-d8ce-4fa8-bcbc-0056e6e4d65f -->

**What we know:** oil 1 mm thick lies between a fixed plate and a plate moving at 1 m/s. Viscosity $\mu = 0.1$ Pa·s, density $\rho = 900$ kg/m³, specific heat $c = 2000$ J/(kg·K). No heat escapes, so $q_{i,i} = 0$ and $r = 0$.

1. **Shear rate:** $\dfrac{\partial v_1}{\partial x_2} = \dfrac{1}{0.001} = 1000$ per second, so $D_{12} = \tfrac12(1000) = 500$ per second.
2. **Shear stress:** $\sigma_{12} = \mu\,\dfrac{\partial v_1}{\partial x_2} = 0.1 \times 1000 = 100$ Pa.
3. **Stress power:** $\sigma_{ij}D_{ij} = \sigma_{12}D_{12} + \sigma_{21}D_{21}$
   - $= 2 \times 100 \times 500$
   - $= 100\,000$ W/m³.
4. **Heating:** $\rho c\,\dfrac{DT}{Dt} = \sigma_{ij}D_{ij}$, so $\dfrac{DT}{Dt} = \dfrac{100\,000}{900 \times 2000} = 0.056$ °C per second.

In a minute that is more than 3 °C, which is why bearings need cooling.

![Oil 1 mm thick between a fixed plate and a plate moving at 1 m/s. The speed grows from 0 to 1 m/s across the gap, the shear stress is 100 Pa, and the work done on the oil heats it by 0.056 °C each second.](images/cn-shear-heating.svg)

## The second law
<!-- bite: 3231a304-0347-451b-95ef-59ec7d847379 -->

The **Clausius–Duhem inequality** — entropy production is non-negative:

$$\rho\,\frac{D\eta}{Dt} + \left(\frac{q_i}{T}\right)_{,i} - \frac{\rho r}{T} \geq 0$$

This is *not* a balance law you solve. It's a **restriction on admissible constitutive models.**

Any material law you propose must satisfy it for every conceivable deformation, and that's a genuinely strong filter:

- Viscosity can't be **negative** — such a fluid would turn its own heat back into motion, for free
- Thermal conductivity can't be negative — heat cannot spontaneously flow up a gradient
- Elastic materials must get their stress from a **stored energy potential** — which is what makes them path-independent and non-dissipative

The **Coleman–Noll procedure** is the systematic way to extract these restrictions, and it's why constitutive modelling is a discipline rather than curve-fitting. (That a stiffness must be positive is a separate rule: it keeps the material stable.) → [[continuum-mechanics/13-constitutive-models|Constitutive Models]]

## Counting: why the system is underdetermined
<!-- bite: 82669cdd-412b-4331-9731-f3df6813f0c2 -->

The crucial bookkeeping.

**Unknowns** (isothermal, 3D):

| | count |
|---|---|
| density $\rho$ | 1 |
| velocity $v_i$ | 3 |
| stress $\sigma_{ij}$ (symmetric) | 6 |
| **total** | **10** |

**Equations:**

| | count |
|---|---|
| mass | 1 |
| linear momentum | 3 |
| angular momentum | 0 (used up as symmetry) |
| **total** | **4** |

**Six equations short.**

## Counting: the six missing equations
<!-- bite: afedf513-982f-4cff-ad5f-6688e292327b -->

Why do the balance laws leave us short?

> **The balance laws are universal and therefore incomplete.** They apply equally to steel and water precisely because they say nothing about what the material *is*. The missing six equations are the **constitutive model**, and they are material-specific, empirical, and where every modelling decision lives.

That deficit is not a flaw in the theory — it's the theory correctly separating what is certain (conservation) from what is chosen (material response).

Adding temperature adds one unknown ($T$) and one equation (energy), plus a constitutive law for heat flux (Fourier's law) — the same structure repeats.

## Boundary and initial conditions
<!-- bite: f3866abd-4976-4e8e-87b1-a8481d129dce -->

A PDE system needs them, and the classification matters:

**Dirichlet (essential)** — prescribed displacement or velocity on part of the boundary. A fixed support.

**Neumann (natural)** — prescribed traction. An applied pressure, or a free surface where $\mathbf{t} = \mathbf{0}$.

**Mixed / Robin** — a relation between them. An elastic foundation, or convective heat transfer.

**Every point of the boundary needs exactly one condition per direction** — you cannot prescribe both displacement and traction in the same direction at the same point, and you must not leave a direction unspecified. Under-constraining is the classic FE error: a model with a rigid-body mode has a singular stiffness matrix, and the solver reports it as "insufficient boundary conditions" or simply fails to converge.

The "essential/natural" naming comes from the variational formulation, where essential conditions must be built into the trial space while natural ones fall out of the weak form automatically. → [[continuum-mechanics/19-computational-methods-and-fem|FEM]]

## Common pitfalls
<!-- bite: 0a5d3010-fc5c-4d3d-9a77-bf0a6b68bf7f -->

1. **Reading "steady" as "no acceleration".** Cauchy's equation has $Dv_i/Dt$, not $\partial v_i/\partial t$. The two differ by the convective term.
2. **Forgetting that both shear terms count.** In $\sigma_{ij}D_{ij}$ the pairs 12 and 21 both appear, so a simple shear gives $2\sigma_{12}D_{12}$.
3. **Looking for the answer in the balance laws alone.** They can't tell steel from water. You also need a constitutive model.
4. **Setting displacement and traction together** at one point in the same direction. Choose one of them.

## Check your understanding
<!-- bite: 5a92a514-a983-473a-a7d3-0b100c5c49c5 -->

1. <!-- q: mcq id="e4f9a0bc-d205-44f5-8a94-7672eba616fb" -->
   Which flow keeps its volume?

   - [ ] $\mathbf{v} = (x_1,\ x_2,\ 0)$
   - [ ] $\mathbf{v} = (3x_1,\ -x_2,\ -x_3)$
   - [x] $\mathbf{v} = (3x_1,\ -x_2,\ -2x_3)$
   - [ ] $\mathbf{v} = (x_1,\ 0,\ 0)$

   <details><summary>Answer</summary>

   $v_{i,i} = 3 - 1 - 2 = 0$. The others give 2, 1 and 1, so their volume grows.

   </details>

2. <!-- q: mcq id="ad942700-3947-474b-8e7e-09c8d98c2dcb" -->
   What is the extra pressure 5 m down in oil of density 900 kg/m³? Take $g = 9.81$ m/s².

   - [ ] $4.5$ kPa
   - [ ] $8.8$ kPa
   - [x] $44.1$ kPa
   - [ ] $49.1$ kPa

   <details><summary>Answer</summary>

   $p = \rho g h = 900 \times 9.81 \times 5 = 44\,145$ Pa, about 44.1 kPa. The answer 49.1 kPa is for water.

   </details>

3. <!-- q: mcq id="477a2614-9272-4f79-8a74-d4065cbf2878" -->
   What does the balance of angular momentum give us?

   - [x] The stress tensor is symmetric
   - [ ] A third equation for the pressure
   - [ ] The density stays constant
   - [ ] The temperature of the material

   <details><summary>Answer</summary>

   It gives $\sigma_{ij} = \sigma_{ji}$, which cuts the stress from nine components to six. It adds no new differential equation.

   </details>

4. <!-- q: mcq id="811af404-0de2-42d2-b963-5a8819806fb6" -->
   In a simple shear, $\sigma_{12} = 50$ Pa and $D_{12} = 200$ per second, and nothing else is non-zero except the symmetric partners. What is the stress power?

   - [ ] $5\,000$ W/m³
   - [ ] $10\,000$ W/m³
   - [x] $20\,000$ W/m³
   - [ ] $40\,000$ W/m³

   <details><summary>Answer</summary>

   $\sigma_{12}D_{12} + \sigma_{21}D_{21} = 2 \times 50 \times 200 = 20\,000$ W/m³.

   </details>

5. <!-- q: open id="06c84777-84ef-4a1c-928a-f97c8534b7ce" -->
   Without heat, there are ten unknowns and four equations. Name them, and say where the other six equations come from.

   <details><summary>Answer</summary>

   Unknowns: density (1), velocity (3) and the symmetric stress (6). Equations: mass (1) and linear momentum (3). Angular momentum was already used to make the stress symmetric. The other six are the constitutive model, which says how this particular material's stress depends on its deformation.

   </details>

## Before moving on
<!-- bite: bdb8a0b2-588a-4b09-8ff4-30eab54b2a74 -->

You can write the balance laws, use them on simple flows, and say why they aren't enough on their own. **Next:** [[continuum-mechanics/13-constitutive-models|13 — Constitutive Models]]: the six missing equations, which say what the material is.

## Related
<!-- bite: d01e9e52-d44f-4164-9c8e-8a99ff3e88a3 -->
- [[continuum-mechanics/11-stress|Stress]] — what the momentum balance is written in
- [[continuum-mechanics/13-constitutive-models|Constitutive Models]] — the six missing equations
- [[continuum-mechanics/17-viscous-fluids-and-navier-stokes|Navier–Stokes]] — the fluid specialisation
- [[continuum-mechanics/index|Continuum mechanics map]]

## About this lesson
<!-- bite: 8c43d1b3-b506-41bb-b5c4-c3cd951922ac -->

**Level:** Advanced. **Covers:** The four balance principles, one derivation pattern used four times, and why the resulting system is deliberately underdetermined.
