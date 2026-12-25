---
id: 7698eb44-21ff-4bf9-8403-724031523cfd
---

# Constitutive Models

**A constitutive model is a rule that says how a particular material responds when you push or stretch it, for example how far steel stretches under a load compared with rubber.**

## Before you start
<!-- bite: c02ebe76-138f-534e-8398-9a29d984808e -->

You should have worked through [[continuum-mechanics/12-conservation-laws|12 — Conservation Laws]], and remember what [[continuum-mechanics/09-strain-measures|strain]] and [[continuum-mechanics/11-stress|stress]] are.

After this lesson you will be able to:

1. say why the balance laws need a material model, and test whether a proposed model is allowed;
2. tell elastic, viscous, viscoelastic and plastic materials apart by what their stress depends on;
3. work out the viscosity of a shear-thinning fluid at any shear rate;
4. find how much a yielded bar springs back and how much stays;
5. follow the stress in a stretched plastic as it relaxes.

## What a constitutive model is
<!-- bite: 7a6bc259-8815-439c-ae61-e621c79c5198 -->

The conservation laws left us six equations short. Where do the six come from? From the material itself. Steel and water obey the same conservation laws, so something else has to say which one you are holding.

> **A constitutive model is an equation, or a set of equations, that relates the stress in a particular material to its deformation, its rate of deformation or its history.**

Easy, it only looks heavy! "Constitutive" just means "about what the thing is made of". You choose this part, and it is where most modelling mistakes come from.

## Think of it like this
<!-- bite: dce153ab-efc7-5116-8af4-7302a22b6d1d -->

Pull a steel rod and a rubber rod of the same size with the same 100 N. The force is the same and the laws are the same, but one hardly moves and the other grows by the width of your hand.

![The same 100 N pull on a steel rod and on a rubber rod of the same size. The steel rod stretches by 0.005 mm, too little to see. The rubber rod stretches by 100 mm. The balance laws are the same for both; the material is not](images/ca-same-push.svg)

Where it stops matching: here one number, how far it stretched, is enough. A real material can also care how fast you pull, how hot it is and what was done to it before.

## The closure problem
<!-- bite: 5090e738-9b8c-4a6d-89ec-5555515c6c7a -->

[[continuum-mechanics/12-conservation-laws|The balance laws]] give four equations for ten unknowns. The gap is closed by a **constitutive equation** — a relation between stress and deformation that describes *this particular material*.

$$\boldsymbol{\sigma} = \mathcal{F}(\text{deformation, rate, history, temperature, } \dots)$$

**This is the only part of the theory that is chosen rather than derived.** Conservation of momentum is as close to certain as engineering gets. Whether steel obeys $\boldsymbol\sigma = \mathbf{C}:\boldsymbol\varepsilon$ is an empirical claim with a limited domain of validity.

> When a simulation is wrong by a factor of three, look here first. Not at the mesh, not at the solver — at whether the material model was ever valid for what you asked it to do.

## The rules a model must obey
<!-- bite: 2b465246-96fd-47da-93af-71ce0d15830e -->

Not anything goes. Four restrictions, and they eliminate most proposals.

### 1. Objectivity, also called material frame indifference

**The response cannot depend on the observer.** Rotate the whole experiment — or watch it from a rotating frame — and the material must behave identically.

Written out, under an extra rigid motion $\mathbf{x}^* = \mathbf{Q}(t)\mathbf{x} + \mathbf{c}(t)$, the stress must transform as $\boldsymbol\sigma^* = \mathbf{Q}\boldsymbol\sigma\mathbf{Q}^T$.

![A bar stretched and then turned by 40° carries the same pull along its own length. The stress turns with the bar. No new stress appears because of the turning](images/ca-objectivity.svg)

## The rules: what objectivity forbids
<!-- bite: 28cb8e39-5669-5d3a-952c-00929d444253 -->

Rotation must not create stress. So:

- **A law cannot depend on $\mathbf{F}$ directly** — it must go through $\mathbf{C} = \mathbf{F}^T\mathbf{F}$ or $\mathbf{b} = \mathbf{F}\mathbf{F}^T$, where the rotation cancels. → [[continuum-mechanics/09-strain-measures|Strain Measures]]
- **A law cannot depend on velocity $\mathbf{v}$**, only on the rate of deformation $\mathbf{D}$ — never the spin $\mathbf{W}$. A fluid in rigid rotation must feel no viscous stress
- **Ordinary time derivatives of stress are not objective.** $\dot{\boldsymbol\sigma}$ picks up spurious terms under rotation, which is why finite-strain plasticity needs **objective rates** — Jaumann, Green–Naghdi, Truesdell. Using the wrong one produces oscillating stress under simple shear, a famous and confusing failure

## The rules: the second law, and local action
<!-- bite: 69d26b2f-27f2-5b3a-a174-8be9abc6b621 -->

### 2. The second law of thermodynamics

The Clausius–Duhem inequality must hold for **every** conceivable deformation path. → [[continuum-mechanics/12-conservation-laws|Conservation Laws]]

This says viscosity and heat conductivity can never be negative, and that elastic stress must come from a stored energy. (That stiffness is positive is a separate rule: it keeps the material stable.) The **Coleman–Noll procedure** extracts these systematically.

### 3. Determinism and local action

Stress at a point depends on the history of deformation *at that point* (and its immediate neighbourhood), not on what's happening across the body. **Non-local** models exist — they're needed for strain-softening and damage, where local models produce mesh-dependent nonsense — but they're a deliberate departure.

## The rules: symmetry
<!-- bite: 6df3f540-e35d-5127-a320-632fd7500394 -->

### 4. Material symmetry

If the material has symmetries, the model must respect them. **Isotropy** — no preferred direction — is the strongest and most useful:

> An isotropic material's response can depend only on the **invariants** of the deformation.

That's not a convenience, it's forced. And it's remarkably restrictive: it takes the 81 components of a general fourth-order stiffness tensor down to **two independent constants**. → [[continuum-mechanics/14-linear-elasticity|Linear Elasticity]]

| Symmetry | Independent elastic constants |
|---|---|
| Fully anisotropic (triclinic) | 21 |
| Orthotropic (3 orthogonal planes) | **9** — wood, rolled sheet, unidirectional composite |
| Transversely isotropic | **5** — fibre composites, muscle, bone |
| **Isotropic** | **2** — most metals, glass, unfilled polymers |

## The classification
<!-- bite: 4b2b7013-ea43-497a-ae6b-67d835411fba -->

There are hundreds of models. To sort them, ask one question: **what does the stress depend on?**

| Class | Depends on | Examples |
|---|---|---|
| **Elastic** | current strain only | steel below yield, rubber |
| **Viscous** | strain *rate* only | water, air, oil |
| **Viscoelastic** | strain and rate, with memory | polymers, tissue, asphalt |
| **Plastic** | strain **history** — irreversible | metals past yield |
| **Viscoplastic** | history and rate | creep, high-rate forming |

**Elastic ⟹ reversible and path-independent.** Load and unload and you return along the same curve, with no energy lost. That's the defining property, and it's what fails for everything else.

## Elasticity
<!-- bite: e709112a-b1e5-48ca-bad0-a5e31d6de61f -->

**Linear (Hooke):**

$$\sigma_{ij} = C_{ijkl}\,\varepsilon_{kl}$$

Valid for small strain, and enormously useful precisely because it's linear — superposition works, and you can solve one load case and add. → [[continuum-mechanics/14-linear-elasticity|Linear Elasticity]]

**Hyperelastic** — for large elastic strain, defined by a stored-energy function $W$:

$$\mathbf{S} = 2\frac{\partial W}{\partial \mathbf{C}}$$

Deriving stress from a potential is what makes the material **path-independent and non-dissipative by construction** — it satisfies the second law automatically. → [[continuum-mechanics/16-finite-deformation|Finite Deformation]]

The common forms, in increasing sophistication: **neo-Hookean** (one parameter, good to ~50% strain), **Mooney–Rivlin** (two, better range), **Ogden** (several, excellent fit for rubber to 700%), **Arruda–Boyce** (physically motivated, based on polymer chain statistics rather than curve-fitting).

## Viscosity
<!-- bite: 4dba02f3-a442-40a4-ac2b-ab8a494acb5f -->

**Newtonian:**

$$\sigma_{ij} = -p\,\delta_{ij} + 2\mu D_{ij} \quad (\text{incompressible})$$

Stress proportional to **rate** of deformation. Water, air, thin oils, and most gases. → [[continuum-mechanics/17-viscous-fluids-and-navier-stokes|Navier–Stokes]]

**Non-Newtonian** — apparent viscosity varies with shear rate, and the everyday examples are worth knowing because they make the concept concrete:

- **Shear-thinning (pseudoplastic)** — viscosity drops with shear rate. Paint (brushes easily, doesn't run), blood, ketchup, polymer melts. The most common non-Newtonian behaviour by far
- **Shear-thickening (dilatant)** — viscosity rises. Cornstarch in water, which you can run across
- **Bingham plastic** — behaves as a solid below a yield stress, flows above. Toothpaste, drilling mud, mayonnaise

The **power law** $\mu_{\text{eff}} = K\dot\gamma^{n-1}$ covers thinning ($n<1$) and thickening ($n>1$) with two parameters, and it's the workhorse model.

## Worked example 1: paint on a brush
<!-- bite: dfaff998-eb56-5859-bc95-971ad8fd7f94 -->

A paint follows the power law with $K = 10$ and $n = 0.5$. How thick is it when it drips slowly ($\dot\gamma = 1$ per second) and under the brush ($\dot\gamma = 100$ per second)?

**What we want:** $\mu_{\text{eff}} = ?$

**Dripping:**

$$\begin{aligned}
\mu_{\text{eff}} &= K\dot\gamma^{\,n-1} &&\text{put the values in} \\
\mu_{\text{eff}} &= 10 \times 1^{\,0.5-1} &&\text{subtract} \\
\mu_{\text{eff}} &= 10 \times 1^{-0.5} &&\text{1 to any power is 1} \\
\mu_{\text{eff}} &= 10 \times 1 &&\text{multiply} \\
\mu_{\text{eff}} &= \mathbf{10} \text{ Pa·s}
\end{aligned}$$

**Under the brush:**

$$\begin{aligned}
\mu_{\text{eff}} &= K\dot\gamma^{\,n-1} &&\text{put the values in} \\
\mu_{\text{eff}} &= 10 \times 100^{\,0.5-1} &&\text{subtract} \\
\mu_{\text{eff}} &= 10 \times 100^{-0.5} &&\text{a power of $-0.5$ is 1 over the square root} \\
\mu_{\text{eff}} &= 10 \times \dfrac{1}{10} &&\text{multiply} \\
\mu_{\text{eff}} &= \mathbf{1} \text{ Pa·s}
\end{aligned}$$

Ten times thinner under the brush, so it spreads; thick again on the wall, so it doesn't run.

![Viscosity of a paint with K = 10 and n = 0.5 against shear rate. It falls from 10 Pa·s at a rate of 1 per second, dripping slowly, to 1 Pa·s at 100 per second, under the brush. A Newtonian liquid would be a flat line](images/ca-power-law.svg)

## Plasticity
<!-- bite: a6cb6865-454e-44d9-a81f-2faaa1d65cf6 -->

Bend a spoon too far and it stays bent. That is **plasticity**, and it is hard to model because **stress depends on history**: the strain alone doesn't tell you the stress.

A plastic model needs three things. **1. A yield criterion** — when does plastic flow start?

$$f(\boldsymbol\sigma) = 0$$

**von Mises** is the standard for metals, built on the second deviatoric invariant. → [[continuum-mechanics/18-failure-and-yield|Failure and Yield]]

**2. A flow rule** — in what direction does plastic strain develop?

$$\dot{\varepsilon}^p_{ij} = \dot{\lambda}\frac{\partial g}{\partial \sigma_{ij}}$$

**Associated flow** takes $g = f$, so plastic strain is normal to the yield surface. Correct for metals; wrong for soils and concrete, where dilatancy requires a separate plastic potential.

## Plasticity: hardening
<!-- bite: 2244598a-18c8-5afa-9bb9-fdf0b1a941c9 -->

**3. A hardening law** — how does the yield limit change once the metal has yielded?

- **Isotropic hardening** — the surface expands uniformly. Fine for monotonic loading
- **Kinematic hardening** — the surface translates. **Necessary for cyclic loading**, because it captures the **Bauschinger effect**: a metal yielded in tension yields *earlier* in subsequent compression. Isotropic hardening cannot represent that, and using it for fatigue gives wrong answers

![Two ways a yield limit can move after steel is pulled from 250 to 300 MPa. Isotropic: the safe range grows both ways, −300 to 300. Kinematic: the range keeps its width of 500 and slides, −200 to 300, so the steel now yields early in compression, at −200](images/ca-hardening.svg)

## Plasticity: the part that stays
<!-- bite: ac4da8b6-47e7-50b6-857f-664608c3a44a -->

For small strains, the strain is an elastic part, which springs back, plus a plastic part, which stays:

$$\varepsilon_{ij} = \varepsilon^e_{ij} + \varepsilon^p_{ij}$$

with only the elastic part generating stress. Numerically, plasticity is solved by **return mapping**: take an elastic trial step, and if it lands outside the yield surface, project back onto it.

**Path dependence is the practical consequence.** You cannot jump to the answer — you must integrate the loading history in increments, which is why plastic FE analysis is so much more expensive than elastic.

## Worked example 2: what springs back and what stays
<!-- bite: c086e327-a735-5da2-8a6f-a0b1769640ee -->

A 1 m steel bar has $E = 200\,000$ MPa and yields at $\sigma_y = 250$ MPa, with no hardening. It is stretched to a strain of $0.005$ and let go. How much longer does it stay?

**What we want:** $\varepsilon^p = ?$

1. **The elastic part**, from Hooke's law:

$$\begin{aligned}
\varepsilon^e &= \dfrac{\sigma}{E} &&\text{put the values in} \\
\varepsilon^e &= \dfrac{250}{200\,000} &&\text{divide} \\
\varepsilon^e &= 0.00125
\end{aligned}$$

2. **The plastic part:**

$$\begin{aligned}
\varepsilon &= \varepsilon^e + \varepsilon^p &&\text{subtract $\varepsilon^e$ from both sides} \\
\varepsilon - \varepsilon^e &= \varepsilon^p &&\text{put the values in} \\
0.005 - 0.00125 &= \varepsilon^p &&\text{subtract} \\
0.00375 &= \varepsilon^p
\end{aligned}$$

3. **In millimetres:** $0.00375 \times 1000 = \mathbf{3.75}$ **mm** stays for good, and $0.00125 \times 1000 = 1.25$ mm springs back.

![Stress against strain for steel stretched to 0.5 %. It rises straight to 250 MPa at 0.125 %, then stays level. When the load is removed it comes down along a line as steep as the first one, and ends at 0.375 %, not at 0. That strain is permanent](images/ca-unload.svg)

## Viscoelasticity
<!-- bite: f1ca691c-651c-4afe-af5f-6df63508b390 -->

Stretch a plastic bag handle and hold it: the pull in your hand slowly fades. A **viscoelastic** material is both elastic and viscous, with **memory**. Polymers, biological tissue, asphalt, and the reason silly putty both bounces and flows.

The models are built from springs, which store the pull, and dashpots, which are leaky pistons that slowly give way:

- **Maxwell** (spring + dashpot in series) — models **stress relaxation**: hold strain constant, stress decays
- **Kelvin–Voigt** (parallel) — models **creep**: hold stress constant, strain grows
- **Standard linear solid** (three elements) — captures both, and is the minimum useful model
- **Prony series** — many Maxwell elements in parallel, fitted to data. What FE codes actually use

The general form is a **hereditary integral** — stress depends on the entire strain history, weighted by a decaying relaxation function:

$$\sigma(t) = \int_{-\infty}^{t} E(t-\tau)\,\frac{d\varepsilon}{d\tau}\,d\tau$$

**Time–temperature superposition** is the practically important trick: for many polymers, raising temperature is equivalent to slowing the test. The Williams–Landel–Ferry equation says how much, and it's how a short high-temperature test predicts decades of room-temperature creep.

## Worked example 3: stress that fades
<!-- bite: b4c35393-4461-500d-84cc-0765f54730f1 -->

A plastic strap acts like a Maxwell material with $E = 1000$ MPa and $\eta = 100\,000$ MPa·s. It is stretched to a strain of $0.01$ at once and held. What is the stress after 100 s?

**What we want:** $\sigma(100) = ?$

1. **The relaxation time:**

$$\begin{aligned}
\tau &= \dfrac{\eta}{E} &&\text{put the values in} \\
\tau &= \dfrac{100\,000}{1000} &&\text{divide} \\
\tau &= 100 \text{ s}
\end{aligned}$$

2. **The stress**, which starts at $E\varepsilon_0$ and decays:

$$\begin{aligned}
\sigma(t) &= E\,\varepsilon_0\,e^{-t/\tau} &&\text{put the values in} \\
\sigma(100) &= 1000 \times 0.01 \times e^{-100/100} &&\text{multiply} \\
\sigma(100) &= 10 \times e^{-100/100} &&\text{divide in the power} \\
\sigma(100) &= 10 \times e^{-1} &&\text{work out $e^{-1}$} \\
\sigma(100) &= 10 \times 0.368 &&\text{multiply} \\
\sigma(100) &= \mathbf{3.68} \text{ MPa}
\end{aligned}$$

Every 100 s the stress falls to 0.368 of what it was, so after 200 s it is 1.35 MPa.

![A Maxwell material, a spring and a dashpot in a line, held at a strain of 1 %. The stress starts at 10 MPa, falls to 3.68 MPa after 100 s and to 1.35 MPa after 200 s](images/ca-maxwell.svg)

## Getting the parameters
<!-- bite: a2dd3431-d1cf-4b8c-992f-ca006ec30d45 -->

Every model has constants, and they come from experiments:

| Test | Gives |
|---|---|
| Uniaxial tension | $E$, yield stress, hardening curve, breaking strength |
| Compression | asymmetry (concrete, soils, and some polymers differ in tension) |
| Torsion | $G$ directly, and large shear strains without necking |
| Biaxial / bulge | essential for **rubber** — uniaxial data alone badly under-determines hyperelastic parameters |
| Creep and relaxation | viscoelastic constants |
| Split-Hopkinson bar | high strain-rate response |
| Nanoindentation | local properties, thin films |

**Two warnings:**

**Fitting uniaxial data does not determine a multiaxial model.** This is the classic rubber mistake — an Ogden model fitted only to a tension test can be wildly wrong in biaxial or shear states, and it will still produce smooth, plausible-looking results.

**Parameters have a validity range.** Fitted to 0–5% strain, at 20 °C, at 0.001/s. Used at 40% strain, 200 °C, and 100/s, they are extrapolation dressed as data.

## The practical advice
<!-- bite: 19507077-6d8e-425d-aee1-700893acfb42 -->

1. **Start with the simplest model that could work.** Linear elastic isotropic answers more questions than people expect
2. **Know which assumption you're leaning on**, and check whether the result violates it. If a linear-elastic run predicts stress above yield, the answer is not "the part yields a bit" — it's "this analysis is invalid, rerun it plastic"
3. **Match the model to the loading.** Cyclic loading needs kinematic hardening. Long duration needs creep. High rate needs rate dependence
4. **Rubber needs multiaxial data.** Non-negotiable
5. **Sanity-check against a hand calculation.** A beam formula, an equilibrium check, an energy balance
6. **Report the model and its parameters** alongside any result. A stress number without its constitutive assumptions isn't a result, it's a number

> **The balance laws are physics. The constitutive model is a hypothesis.** Keeping those categories separate is the single most useful habit in this field.

## Check your understanding
<!-- bite: 3e463804-c11b-5c85-8b69-c94c0a438843 -->

1. <!-- q: mcq id="1e3d1b3c-f292-56c0-84ac-a1100d1dae8e" -->
   Which quantity may the viscous stress in a fluid depend on?

   - [ ] the velocity $\mathbf{v}$
   - [ ] the spin $\mathbf{W}$
   - [x] the rate of deformation $\mathbf{D}$
   - [ ] the position in the room

   <details><summary>Answer</summary>

   Only $\mathbf{D}$. A moving or spinning fluid that isn't changing shape feels no viscous stress.

   </details>

2. <!-- q: mcq id="b5ccfdee-0f2c-56e2-b630-180cc1cb5a8b" -->
   You hold a rubber-like plastic at a fixed stretch and the force slowly falls. What is this called?

   - [ ] creep
   - [x] stress relaxation
   - [ ] hardening
   - [ ] yielding

   <details><summary>Answer</summary>

   Stress relaxation: the strain is held and the stress decays. Creep is the other way round: the stress is held and the strain grows.

   </details>

3. <!-- q: exact id="feddb118-2ae8-5f0a-9145-229680fb59fd" answer="0.5" -->
   A fluid follows $\mu_{\text{eff}} = K\dot\gamma^{\,n-1}$ with $K = 10$ and $n = 0.5$. What is its viscosity in Pa·s at $\dot\gamma = 400$ per second?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \mu_{\text{eff}} &= K\dot\gamma^{\,n-1} &&\text{put the values in} \\
   \mu_{\text{eff}} &= 10 \times 400^{-0.5} &&\text{take the square root} \\
   \mu_{\text{eff}} &= 10 \times \dfrac{1}{20} &&\text{multiply} \\
   \mu_{\text{eff}} &= 0.5 \text{ Pa·s}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="bda850ab-1e41-54f3-8a14-c86cedfc30e8" answer="0.0065" -->
   A steel bar ($E = 200\,000$ MPa) yields at 300 MPa with no hardening. It is stretched to a strain of 0.008 and let go. What plastic strain stays?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \varepsilon^p &= \varepsilon - \dfrac{\sigma_y}{E} &&\text{put the values in} \\
   \varepsilon^p &= 0.008 - \dfrac{300}{200\,000} &&\text{divide} \\
   \varepsilon^p &= 0.008 - 0.0015 &&\text{subtract} \\
   \varepsilon^p &= 0.0065
   \end{aligned}$$

   </details>

5. <!-- q: exact id="fa6fc266-0948-5ada-9e78-2bab2288f18d" answer="2.943036" sigfigs="2" -->
   A Maxwell material is held at a fixed strain. The stress starts at 8 MPa and the relaxation time is 50 s. What is the stress in MPa after 50 s?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \sigma(t) &= \sigma_0\,e^{-t/\tau} &&\text{put the values in} \\
   \sigma(50) &= 8 \times e^{-50/50} &&\text{divide in the power} \\
   \sigma(50) &= 8 \times e^{-1} &&\text{work out $e^{-1}$} \\
   \sigma(50) &= 8 \times 0.3679 &&\text{multiply} \\
   \sigma(50) &= 2.94 \text{ MPa}
   \end{aligned}$$

   </details>

6. <!-- q: open id="0cd79d59-a41f-5c29-8bf7-8316e836f56e" -->
   A steel part will be pulled and pushed thousands of times past its yield point. Would you use isotropic or kinematic hardening, and why?

   <details><summary>Answer</summary>

   Kinematic. A metal pulled past yield then yields earlier when pushed (the Bauschinger effect), because the yield range slides rather than grows. Isotropic hardening makes the range grow both ways, so it predicts the metal stays elastic when it is really yielding.

   </details>

## Before moving on
<!-- bite: 31f1c42a-0a7e-5fe8-b11d-820a68b1a837 -->

You can say what a material model is, rule out the ones that aren't allowed, and do sums with three simple ones. **Next:** [[continuum-mechanics/14-linear-elasticity|14 — Linear Elasticity]]: the simplest solid model of all, which most of engineering runs on.

## Related
<!-- bite: 543ea739-52ae-4ea5-b6e1-91916f7a11c9 -->
- [[continuum-mechanics/12-conservation-laws|Conservation Laws]] — the equations this closes
- [[continuum-mechanics/14-linear-elasticity|Linear Elasticity]] — the simplest case, in full
- [[continuum-mechanics/18-failure-and-yield|Failure and Yield]] — yield criteria in depth
- [[continuum-mechanics/index|Continuum mechanics map]]

## About this lesson
<!-- bite: 39a9c508-9cd8-4753-9a0e-b719758947cb -->

**Level:** Advanced. **Covers:** The six missing equations. Where the physics stops being universal, where the modelling error lives, and the rules that separate a model from a curve fit.
