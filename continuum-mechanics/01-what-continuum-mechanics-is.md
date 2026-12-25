---
id: 1a38f540-418b-4d7e-8847-3366388c5e90
---

# What Continuum Mechanics Is

**Continuum mechanics is the study of materials treated as continuously distributed, so every point has a density, a velocity and a stress that vary smoothly.**

## Before you start
<!-- bite: 1e1f0492-38b9-5237-a585-b7f2df53e9fc -->

You need partial derivatives, the gradient and the divergence → [[mathematics/06-calculus/04-calculus-3/01-partial-derivatives|Partial Derivatives]], and matrices and eigenvalues → [[mathematics/04-linear-algebra/index|Linear Algebra]]. No mechanics beyond force, mass and pressure.

After this lesson you will be able to:

1. say what the continuum assumption is and test whether it holds;
2. tell a solid from a fluid by how it responds;
3. name the three ingredients of every problem;
4. say why one arrow isn't enough to describe stress;
5. name the assumptions behind a formula before you use it.

## What continuum mechanics is
<!-- bite: 880763aa-f676-593d-9399-d0f0afa77c75 -->

A glass of water holds more molecules than there are grains of sand on every beach on Earth. How could anyone work out what the water does? By not looking at the molecules at all.

> **Continuum mechanics is the branch of mechanics that treats matter as a continuous medium, filling the space it occupies completely, so that density, velocity, temperature and stress are smooth functions of position and time.**

A material treated like this is called a **continuum**.

## Think of it like this
<!-- bite: bbebbe05-6582-5fa3-a4a3-422be2dfb5c0 -->

From a hill, a beach is a smooth yellow sheet. Standing on it, you see that it is rough. Under a lens it is separate grains with gaps.

![The same sand seen from three distances. From far away it is a smooth yellow sheet. Closer, it looks rough. Very close, it is separate grains with gaps between them](images/ce-zoom.svg)

To plan a path along the beach, the view from the hill is all you need. Where it stops matching: here you choose where to stand by eye. In mechanics there is a number that tells you if you are far enough away.

## What continuum mechanics assumes
<!-- bite: f9be4d69-086e-4601-873b-281492040fa3 -->

Matter is atoms with space between them. Continuum mechanics ignores that and says every point in a body has a density, a velocity and a stress. At a small enough scale that is plainly false. It is also the assumption that makes the whole field work.

The excuse is **separation of scales**. Take the density at a point to be the mass in a small volume around it, divided by that volume:

$$\rho(\mathbf{x}) = \lim_{\Delta V \to V^*} \frac{\Delta m}{\Delta V}$$

## The volume that counts as a point
<!-- bite: 5f2ccdd0-7b6b-5c19-a87e-eb2ef0ab4193 -->

Make $\Delta V$ smaller and smaller and you pass through three stages:

1. **Too large:** the density really does vary inside it, so you get a blurred average.
2. **Just right:** the answer stops changing. This is the **plateau**.
3. **Too small:** a few atoms, and the answer jumps about.

$V^*$ is a volume on the plateau, called the **representative elementary volume (REV)**. It is large enough to average over many molecules and small enough to count as a point. The theory works when that plateau exists.

![Density measured in boxes of growing size, from a computer experiment with 200 000 scattered points. In tiny boxes the answer jumps about wildly. In larger boxes it settles on one steady value: that is the plateau](images/ce-plateau.svg)

## Worked example 1: how many molecules is enough?
<!-- bite: b10c9db1-be8f-546f-a06f-71e04b71edfe -->

**What we know:** ordinary air has $n = 2.5 \times 10^{25}$ molecules in each cubic metre. The count in a box of $N$ molecules wobbles by a share of about $\dfrac{1}{\sqrt N}$. How steady is the density in a cube of side $a = 10^{-6}$ m (a thousandth of a millimetre)?

**What we want:** $w,\ \text{the wobble} = ?$

1. **The molecules inside:**

$$\begin{aligned}
N &= n\,a^3 &&\text{put the values in} \\
N &= 2.5 \times 10^{25} \times (10^{-6})^3 &&\text{cube} \\
N &= 2.5 \times 10^{25} \times 10^{-18} &&\text{multiply} \\
N &= 2.5 \times 10^{7}
\end{aligned}$$

2. **The wobble:**

$$\begin{aligned}
w &= \dfrac{1}{\sqrt N} &&\text{put the value in} \\
w &= \dfrac{1}{\sqrt{2.5 \times 10^{7}}} &&\text{take the root} \\
w &= \dfrac{1}{5000} &&\text{divide} \\
w &= \mathbf{0.0002}
\end{aligned}$$

That is 0.02 %, far too small to notice. In a cube a hundred times narrower there are only 25 molecules, and the wobble is $\dfrac{1}{5}$, or 20 %.

## The Knudsen number
<!-- bite: 00c01166-2f59-5fe5-b2ce-d9f6a56433d3 -->

For a gas there is a quick test. Compare the **mean free path** $\lambda$, how far a molecule goes between two collisions, with the size $L$ of the thing you care about:

$$Kn = \frac{\lambda}{L}$$

1. $Kn \lesssim 0.01$: treat it as a continuum.
2. Between 0.01 and 0.1: a continuum with a correction at the walls, where the gas slips.
3. Above about 0.1: you need **kinetic theory**, which follows the molecules.

## Worked example 2: a car and a satellite
<!-- bite: 87ce73ae-36d9-5f6e-9f9e-de921e8cdc5b -->

**What we know:** near the ground $\lambda = 6.8 \times 10^{-8}$ m, and a car is $L = 4$ m long. At a height of 120 km $\lambda$ is about 3 m, and a small satellite is 2 m across.

**What we want:** $Kn = ?$

1. **The car:**

$$\begin{aligned}
Kn &= \dfrac{\lambda}{L} &&\text{put the values in} \\
Kn &= \dfrac{6.8 \times 10^{-8}}{4} &&\text{divide} \\
Kn &= \mathbf{1.7 \times 10^{-8}}
\end{aligned}$$

2. **The satellite:**

$$\begin{aligned}
Kn &= \dfrac{\lambda}{L} &&\text{put the values in} \\
Kn &= \dfrac{3}{2} &&\text{divide} \\
Kn &= \mathbf{1.5}
\end{aligned}$$

The car moves through a smooth fluid. The satellite is hit by one molecule at a time, and the equations of this course don't apply to it.

![Knudsen numbers on a scale where each step is a hundred times bigger. A car in ordinary air is at 0.000000017, far inside the smooth zone. A satellite 120 km up is at 1.5, where air must be treated as separate molecules](images/ce-knudsen.svg)

## Where it breaks
<!-- bite: bda42ad0-7d0a-5789-b376-abec62ec051d -->

1. **Thin gases.** High up, the mean free path gets as big as the body.
2. **The nanoscale.** A film 5 nm thick is only tens of atoms deep. That is work for molecular dynamics.
3. **Grains.** Sand is a continuum at the scale of a beach and separate pieces at the scale of a grain.
4. **Cracks.** At the tip of a crack the theory gives an endless stress. That is the theory telling you it has gone too far. Fracture mechanics works round it → [[continuum-mechanics/18-failure-and-yield|Failure and Yield]]

**What you gain** is enormous: all of calculus. You get a few smooth fields and their equations, where otherwise you would have $10^{23}$ molecules, each with its own.

## Solids and fluids are the same theory
<!-- bite: 7d31451b-f199-4233-be47-153b6c39ee11 -->

Both obey the same conservation laws: mass, momentum, angular momentum and energy. Those relate stress to motion, and they are **the same equations for steel, water, air, blood and rock**. → [[continuum-mechanics/12-conservation-laws|Conservation Laws]]

But there are more unknowns than equations. What fills the gap is a **constitutive model**, a statement of how *this* material responds. → [[continuum-mechanics/13-constitutive-models|Constitutive Models]]

| | Solid | Fluid |
|---|---|---|
| Responds to | **how much** you deform it (strain) | **how fast** you deform it (strain rate) |
| Law | $\boldsymbol{\sigma} = f(\boldsymbol{\varepsilon})$ | $\boldsymbol{\sigma} = f(\dot{\boldsymbol{\varepsilon}})$ |
| At rest under shear | holds a deformed shape | keeps flowing |
| Simplest model | Hooke's law | Newtonian viscosity |

**That is the whole difference.** A fluid can't resist shear at rest; a solid can. The balance laws, the stress and the geometry are shared, which is why one course covers both water in pipes and bending beams.

**Viscoelastic** materials (plastics, living tissue, asphalt) are awkward because they are both. Silly putty bounces if you drop it, and flows if you leave it.

## The three ingredients
<!-- bite: a5513a07-a1ec-4ae6-9ae1-cacf6df5492e -->

Every problem in this field is built from three parts. When you are stuck, ask which one is missing:

1. **Kinematics:** the geometry. How did it move, and how much did it deform? No physics yet. → [[continuum-mechanics/08-kinematics-of-deformation|08]], [[continuum-mechanics/09-strain-measures|09]]
2. **Balance laws:** the physics. Mass, momentum and energy must add up, whatever the material. → [[continuum-mechanics/12-conservation-laws|12]]
3. **Constitutive model:** the material. How does its stress depend on its deformation? This comes from measurements. → [[continuum-mechanics/13-constitutive-models|13]]

![Three boxes joined by plus signs. Kinematics is the geometry: how did it move? Balance laws are the physics: what must add up? The constitutive model is the material: how does this stuff respond? Together they make a problem you can solve](images/ce-ingredients.svg)

The balance laws are as close to certain as anything in engineering. **The modelling error lives in the constitutive model**, because it is chosen and not derived. When a simulation is wrong by a factor of three, look there first.

## Why tensors
<!-- bite: d8fa4cc6-c245-4df9-a3af-4da3eaee78f1 -->

Push on a table and one arrow describes your push. Why isn't one arrow enough inside a body?

Take a loaded bar and cut it with an imaginary plane. What force does one side put on the other, for each square millimetre? **The answer depends on which plane you chose.** Cut straight across a pulled bar and you see only pull. Cut the same bar at a slant and you see pull and sliding.

So stress is not a number and not a vector. It is something that **takes the direction of a plane and gives back a force per area**:

$$\mathbf{t}(\mathbf{n}) = \boldsymbol{\sigma}\,\mathbf{n}$$

Such a machine, turning one vector into another in a linear way, is a **second-order tensor**. In 3D it has nine components, and for stress only six are different. Strain and the deformation gradient are tensors too. → [[continuum-mechanics/02-index-notation-and-tensors-3|Index Notation and Tensors 3]]

## Worked example 3: one bar, two cuts
<!-- bite: 18419da3-4bd3-5e5e-8009-f21252b11489 -->

**What we know:** a bar is pulled along its length with $\sigma = 100$ MPa. Find the pull and the sliding stress on a cut whose normal $\mathbf{n}$ is turned 45° from the bar.

**What we want:** $t,\ t_n,\ t_s = ?$

1. **The force per area on the slanted cut.** The force is the same, but a slanted cut has a bigger area, by $\dfrac{1}{\cos 45°}$:

$$\begin{aligned}
t &= \sigma\cos 45° &&\text{put the values in} \\
t &= 100 \times 0.7071 &&\text{multiply} \\
t &= 70.71 \text{ MPa}
\end{aligned}$$

It still points along the bar.

2. **The part straight out of the cut**, the pull:

$$\begin{aligned}
t_n &= t\cos 45° &&\text{put the values in} \\
t_n &= 70.71 \times 0.7071 &&\text{multiply} \\
t_n &= \mathbf{50} \text{ MPa}
\end{aligned}$$

3. **The part along the cut**, the sliding:

$$\begin{aligned}
t_s &= t\sin 45° &&\text{put the values in} \\
t_s &= 70.71 \times 0.7071 &&\text{multiply} \\
t_s &= \mathbf{50} \text{ MPa}
\end{aligned}$$

Cut straight across, the same point gives a pull of 100 and no sliding.

![One bar pulled with 100 MPa and cut in two ways. Straight across, the cut feels a pull of 100 MPa and no sliding. At 45°, the cut feels a pull of 50 MPa and a sliding stress of 50 MPa. Same point, different answers](images/ce-cuts.svg)

## The two viewpoints
<!-- bite: edd04215-4397-4cb2-9f93-c49876db7385 -->

You can watch a material in two ways. People mix them up all the time, so learn the names now.

1. **Lagrangian (material):** follow a particle. "Where is *this bit of material* now?" Natural for solids, where you care about one piece of steel.
2. **Eulerian (spatial):** watch one place. "How fast is it moving *here*, now?" Natural for fluids, where following each bit of water makes no sense.

![A river seen in two ways. A person in a boat follows one bit of water as it moves: the material view. A person on a bridge watches one place while different water passes: the spatial view](images/ce-bridge.svg)

Both describe the same physics. A lot of the notation in this subject comes from **translating between them**: the material derivative, the two measures of stress, the several measures of strain. → [[continuum-mechanics/08-kinematics-of-deformation|Kinematics]]

## The simplifying assumptions
<!-- bite: 7ccce2d5-b446-4ef0-aedc-a53c3be695e8 -->

Most engineering is continuum mechanics plus a few assumptions that make it easy enough to do. The skill is knowing which ones you are using:

1. **Small strain:** it deforms by less than about 1 %. You can ignore the difference between its shape before and after. **This one removes most of the difficulty.** → [[continuum-mechanics/16-finite-deformation|Finite Deformation]] does without it.
2. **Linear elasticity:** stress is proportional to strain and everything springs back. True for metals below yield. False for rubber, soil and anything bent for good.
3. **Isotropy:** the same in every direction. True for most metals. False for wood, bone, composites and rolled sheet.
4. **Homogeneity:** the same at every place.
5. **Incompressibility:** the density stays constant. Excellent for liquids, and good for gases below about 0.3 of the speed of sound.

Every formula in a textbook carries some of these. When it gives a bad answer, the formula is usually fine and **one of its assumptions was false**.

## Where this is used
<!-- bite: 45f73b2d-2963-441d-8104-6aede4d77613 -->

1. **Structures:** will it hold? Beams, plates and finite elements.
2. **Flow:** aircraft, pipes, weather, blood.
3. **Making things:** forging, casting, moulding, printing.
4. **The ground:** soil, rock and earthquakes.
5. **The body:** tissue, implants, the heart.
6. **Computer graphics:** cloth, hair and water in films and games. The same equations, solved fast and roughly.
7. **Robots:** [[robotics/index|soft robots]] are continuum problems from end to end.

## Common pitfalls
<!-- bite: d7935eac-0976-5206-a122-fb7942cc0e63 -->

1. **Thinking a small body can't be a continuum.** What counts is its size next to the molecules, not next to you.
2. **Calling glass or cold honey a solid because it moves slowly.** Honey flows under any shear, however small, so it is a fluid.
3. **Speaking of "the stress at a point" as one number.** It depends on the plane, until you use the whole tensor.
4. **Blaming the balance laws** when a result is wrong. Look at the material model and the assumptions first.

## Check your understanding
<!-- bite: 07e07397-30c5-4cc9-9d73-1cfdd7b4a662 -->

1. <!-- q: open id="3c60bd15-7f4c-4cee-b7e6-dedf7600c204" -->
   Why does the calculated density jump about wildly when the sampling volume $\Delta V$ is smaller than the representative elementary volume (REV)?

   <details><summary>Answer</summary>

   So small a volume holds only a few molecules, so one molecule moving in or out changes the mass inside by a large share. An REV holds enough molecules for the average to stay steady.

   </details>

2. <!-- q: exact id="dc7657da-6a1f-550d-977d-236bd8b4f1a1" answer="0.068" -->
   Air ($\lambda = 6.8 \times 10^{-8}$ m) flows through a channel in a chip that is $10^{-6}$ m wide. What is the Knudsen number?

   <details><summary>Answer</summary>

   **What we want:** $Kn = ?$

   $$\begin{aligned}
   Kn &= \dfrac{\lambda}{L} &&\text{put the values in} \\
   Kn &= \dfrac{6.8 \times 10^{-8}}{10^{-6}} &&\text{divide} \\
   Kn &= 0.068
   \end{aligned}$$

   It lies between 0.01 and 0.1, so a continuum still works if you let the gas slip at the walls.

   </details>

3. <!-- q: exact id="d1658915-c0e6-5ff4-b49b-f20c27dc5f61" answer="1" accept="1%" -->
   A box holds 10 000 molecules. By about what percentage does the count in it wobble?

   <details><summary>Answer</summary>

   **What we want:** $w = ?$

   $$\begin{aligned}
   w &= \dfrac{1}{\sqrt N} &&\text{put the value in} \\
   w &= \dfrac{1}{\sqrt{10\,000}} &&\text{take the root} \\
   w &= \dfrac{1}{100} &&\text{divide} \\
   w &= 0.01
   \end{aligned}$$

   That is 1 %.

   </details>

4. <!-- q: open id="213ff420-7ddd-406d-a826-5f7cd99be2ee" -->
   What is the difference between how a solid and a fluid respond to a shear stress?

   <details><summary>Answer</summary>

   A solid resists how much it is deformed (strain), so it can hold a deformed shape at rest. A fluid resists how fast it is deformed (strain rate), so it keeps flowing for as long as the shear acts.

   </details>

5. <!-- q: mcq id="6b6f3dad-e555-57f1-9a5e-c39a76f75370" -->
   You measure the temperature of a river with a thermometer fixed to a bridge. Which view is that?

   - [ ] Lagrangian, because the water moves
   - [x] Eulerian, because the place is fixed
   - [ ] Lagrangian, because the bridge is a solid
   - [ ] neither

   <details><summary>Answer</summary>

   You watch one place while different water passes it. A thermometer in a drifting boat would give the Lagrangian view.

   </details>

6. <!-- q: open id="b6e9b57c-166a-45d8-878f-8116f2297a0a" -->
   A simulation is wrong by a factor of three. Of kinematics, the balance laws and the constitutive model, which do you suspect first, and why?

   <details><summary>Answer</summary>

   The constitutive model. Kinematics is geometry and the balance laws hold for every material, but the constitutive model is chosen to fit one material from measurements, so that is where most modelling error enters.

   </details>

## Before moving on
<!-- bite: d6344e0f-3034-559c-8c5a-7b39eeff0172 -->

You know what the theory assumes and what its three parts are. **Next:** [[continuum-mechanics/02-index-notation-and-tensors-1|02 — Index Notation and Tensors 1]]: the shorthand that every later lesson is written in.

## Related
<!-- bite: c531c512-7625-4a61-8ee3-efa92d966987 -->

- [[continuum-mechanics/02-index-notation-and-tensors-1|Index Notation and Tensors 1]] — the language
- [[continuum-mechanics/13-constitutive-models|Constitutive Models]] — where the modelling error lives
- [[hardware/01-electricity|Hardware: Electricity]] — the other physical domain here
- [[continuum-mechanics/index|Continuum mechanics map]]

## About this lesson
<!-- bite: edc668ec-4217-4a45-8d78-c968b0520a6e -->

**Level:** Intermediate. **Covers:** the assumption the whole field rests on, when it holds, and why solids and fluids share one theory.
