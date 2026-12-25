---
id: 88bfe986-6b8f-4775-b752-224d2ed13b9c
---

# Buoyancy and Archimedes' Principle

**A liquid pushes a body up with a force equal to the weight of the liquid that the body pushes aside.**

## Before you start
<!-- bite: 8330c381-cd98-485f-a396-265ec4c9d282 -->

- You know $p = \rho gh$: [[physics/09-pressure-and-hydrostatics|Pressure and Hydrostatics]].
- You know that weight is $mg$, and we take $g = 9.8$ m/s².

**What you will be able to do after this lesson:**

1. Explain where the upthrust comes from.
2. Find the upthrust and the apparent weight.
3. Find a density by weighing in water.
4. Work out how deep something floats.

## What buoyancy is
<!-- bite: 0cf4d739-1868-4e75-a599-c99d686618f5 -->

Lift a big stone under water in a stream, and you feel strong. Lift it out, and suddenly it is heavy again. The stone didn't change. The water was helping you.

> **Buoyancy is the upward push of a fluid on a body in it. The force is called the upthrust, $U$, also known as the buoyant force.**

![A stone held under water and in the air: the water carries part of the weight.](images/buo-stone.svg)

## Where the push comes from
<!-- bite: bb6b11aa-6c5f-43c7-9512-82fa3d0634c7 -->

Put a box in water. The pressure on its left and on its right is the same, so these cancel. But its bottom is **deeper** than its top, so the push up on the bottom is bigger than the push down on the top.

Let the box have a top of area $A$ and a height $h$. The pressure at the bottom is more by $\rho gh$.

$$\begin{aligned}
U &= \text{extra pressure} \times \text{area} &&\text{put the extra pressure in} \\
&= \rho gh \times A &&\text{A × h is the volume of the box} \\
&= \mathbf{\rho gV}
\end{aligned}$$

Look at what is left: $\rho V$ is the mass of the **water** that would fill that space. So $\rho gV$ is its weight.

![A box under water: a small push on the top and a bigger push from below.](images/buo-box.svg)

## Archimedes' principle
<!-- bite: 9d2a467c-c192-4101-8302-3c5b473a041b -->

> **Archimedes' principle: when a body is wholly or partly in a fluid, the upthrust on it equals the weight of the fluid that it displaces.**

*Displaces* means "pushes aside". Sit down in a full bath, and the water that runs over is the water you displaced.

$$U = \rho_f\,g\,V_d$$

- $\rho_f$ is the density of the **fluid**, not of the body.
- $V_d$ is the volume of the body **below the surface**.

![A stone goes into a full can, and the water that runs out weighs as much as the upthrust.](images/buo-can.svg)

## Apparent weight
<!-- bite: 9ccd2721-29ec-4b45-8be7-3bbd6dd45bb3 -->

A spring balance shows less when the body hangs in water.

> **The apparent weight of a body in a fluid is its true weight minus the upthrust.**

$$W_a = W - U$$

![A balance reads W in the air and W minus U in water.](images/buo-apparent.svg)

## Worked example 1: a stone in a stream
<!-- bite: fbdb050b-fa22-4e1e-9850-52fcc66bccbb -->

**A stone has a volume of 0.0030 m³ and a density of 2600 kg/m³. Find its weight, the upthrust in water and its apparent weight.**

$$\begin{aligned}
W &= \rho Vg &&\text{put the stone in} \\
&= 2600 \times 0.0030 \times 9.8 &&\text{multiply} \\
&= \mathbf{76.4 \text{ N}}
\end{aligned}$$

$$\begin{aligned}
U &= \rho_f\,g\,V_d &&\text{put the water in} \\
&= 1000 \times 9.8 \times 0.0030 &&\text{multiply} \\
&= \mathbf{29.4 \text{ N}}
\end{aligned}$$

$$\begin{aligned}
W_a &= W - U &&\text{put the values in} \\
&= 76.4 - 29.4 &&\text{subtract} \\
&= \mathbf{47.0 \text{ N}}
\end{aligned}$$

![The stone with 76.4 N down, 29.4 N up and 47.0 N on the string.](images/buo-ex1.svg)

## Density from two weighings
<!-- bite: bd4059af-5ae1-46dc-aa89-fb734ae31a2f -->

Divide the weight of the body by the upthrust in water. $g$ and $V$ cancel:

$$\begin{aligned}
\frac WU &= \frac{\rho gV}{\rho_wgV} &&\text{cancel g and V} \\
\frac WU &= \frac{\rho}{\rho_w} &&\text{multiply both sides by the density of water} \\
\rho &= \mathbf{\frac WU \times \rho_w}
\end{aligned}$$

The fraction $\frac{\rho}{\rho_w}$ is the **relative density**: how many times as dense as water. It has no unit. The story goes that Archimedes caught a cheating goldsmith in this way.

![Weigh in air, weigh in water, and divide.](images/buo-density.svg)

## Worked example 2: is it real gold?
<!-- bite: acab3288-6e98-479c-83cd-92203e7b8312 -->

**A "gold" ring weighs 0.50 N in the air and 0.45 N in water. Gold has a density of 19 300 kg/m³. Is it gold?**

$$\begin{aligned}
U &= W - W_a &&\text{put the values in} \\
&= 0.50 - 0.45 &&\text{subtract} \\
&= \mathbf{0.05 \text{ N}}
\end{aligned}$$

$$\begin{aligned}
\rho &= \frac WU \times \rho_w &&\text{put the values in} \\
&= \frac{0.50}{0.05} \times 1000 &&\text{divide, and multiply} \\
&= \mathbf{10\,000 \text{ kg/m}^3}
\end{aligned}$$

It isn't. That is close to silver, with a thin coat of gold at best.

![10,000 against 19,300 kg/m³.](images/buo-ex2.svg)

## Floating
<!-- bite: e2787942-8278-488e-83e5-84c7f1d4a995 -->

A body that floats is at rest, so the forces balance.

> **The law of flotation: a floating body displaces its own weight of the fluid in which it floats.**

| Compare | Result |
| --- | --- |
| body denser than the fluid | sinks |
| same density | stays where you put it |
| body less dense | floats, and part of it sticks out |

For a body with the same density all through:

$$\begin{aligned}
W &= U &&\text{put both in} \\
\rho gV &= \rho_fgV_d &&\text{divide both sides by ρ_f gV} \\
\frac{V_d}{V} &= \mathbf{\frac{\rho}{\rho_f}}
\end{aligned}$$

So the fraction under water is the density of the body divided by the density of the fluid.

![Three blocks: one floats, one stays in the middle, one sinks.](images/buo-float.svg)

## Worked example 3: a block of wood
<!-- bite: 3a517c47-0596-452c-8391-a004426d5c31 -->

**A cube of wood has sides of 0.20 m and a density of 600 kg/m³. How deep does it sink in water?**

$$\begin{aligned}
\frac{V_d}{V} &= \frac{\rho}{\rho_f} &&\text{put the values in} \\
&= \frac{600}{1000} &&\text{divide} \\
&= \mathbf{0.60}
\end{aligned}$$

It is a cube, so 0.60 of its **height** is under water:

$$\begin{aligned}
h &= 0.60 \times 0.20 &&\text{multiply} \\
&= \mathbf{0.12 \text{ m}}
\end{aligned}$$

![The cube with 12 cm under water and 8 cm above it.](images/buo-ex3.svg)

## But ships are made of steel
<!-- bite: 59513ffc-a47d-4f39-bf87-76cd6312ce90 -->

Steel is almost 8 times as dense as water. A steel ball sinks. But a ship is mostly **air** inside a thin steel shell. Its average density, steel and air together, is less than that of water. It sinks only until it has displaced its own weight. Make a hole, let water take the place of the air, and it goes down.

![A lump of steel sinks, and the same steel as a bowl floats.](images/buo-ship.svg)

## Worked example 4: a canoe at Epe
<!-- bite: 9401b1fd-db18-4d62-b8f3-30e7166ac911 -->

**A canoe has upright sides, and its flat bottom is 4.0 m by 0.80 m. It has a mass of 80 kg. Three people of 70 kg each get in. How deep is its bottom under the water?**

The total mass is $80 + 3 \times 70 = 290$ kg.

$$\begin{aligned}
W &= U &&\text{put both in, with V_d = area × depth} \\
mg &= \rho_fgAd &&\text{divide both sides by ρ_f gA} \\
d &= \frac{m}{\rho_fA} &&\text{put the values in} \\
&= \frac{290}{1000 \times 4.0 \times 0.80} &&\text{divide} \\
&= \mathbf{0.091 \text{ m}}
\end{aligned}$$

About 9 cm. If its sides are 40 cm high, there is plenty left. That is, until someone brings twenty bags of rice.

![The canoe with 9.1 cm under water.](images/buo-ex4.svg)

## Worked example 5: which liquid is it?
<!-- bite: 3e5738a0-69ba-4d73-90d9-1307b3aa97c7 -->

**A stone weighs 5.0 N in the air, 3.0 N in water and 3.4 N in an oil. Find the density of the oil.**

The same stone displaces the same volume, so the two upthrusts are in the ratio of the densities.

$$\begin{aligned}
\frac{\rho_o}{\rho_w} &= \frac{U_o}{U_w} &&\text{put the upthrusts in} \\
&= \frac{5.0 - 3.4}{5.0 - 3.0} &&\text{subtract} \\
&= \frac{1.6}{2.0} &&\text{divide} \\
&= 0.80 &&\text{multiply by 1000 kg/m³} \\
\rho_o &= \mathbf{800 \text{ kg/m}^3}
\end{aligned}$$

![Upthrusts of 2.0 N in water and 1.6 N in oil.](images/buo-ex5.svg)

## Balloons and hydrometers
<!-- bite: fbdfb8a8-b4f2-424c-8949-fc1a6211958f -->

Air is a fluid too. A balloon rises when the air it displaces weighs more than the balloon with its gas.

A **hydrometer** measures the density of a liquid. It is a closed glass tube with a heavy end. In a thin liquid it sinks deep, and in a dense one it floats high. You read the density where the surface cuts the scale. Mechanics use one to test the acid in a car battery.

![A balloon in the air, and a hydrometer in two liquids.](images/buo-hydro.svg)

## Worked example 6: a helium balloon
<!-- bite: 68cc451f-a154-401c-8432-bca3d15ff1bc -->

**A balloon holds 4.0 m³ of helium (0.18 kg/m³). Its skin has a mass of 0.90 kg. The air has a density of 1.2 kg/m³. What load can it just lift?**

The upthrust must carry the helium, the skin and the load. Divide every weight by $g$, and work in masses:

$$\begin{aligned}
\text{load} &= \rho_{\text{air}}V - \rho_{\text{He}}V - m_{\text{skin}} &&\text{put the values in} \\
&= 1.2 \times 4.0 - 0.18 \times 4.0 - 0.90 &&\text{multiply} \\
&= 4.80 - 0.72 - 0.90 &&\text{subtract} \\
&= \mathbf{3.18 \text{ kg}}
\end{aligned}$$

![4.80 kg of air pushed aside: 0.72 helium, 0.90 skin, 3.18 load.](images/buo-ex6.svg)

## Common pitfalls
<!-- bite: 4416b50d-9cc7-4afb-b4f6-c62ce73866a3 -->

- **Using the density of the body in the upthrust.** Use the density of the **fluid**.
- **Using the whole volume of a floating body.** Only the part under the surface displaces fluid.
- **Thinking that deeper water pushes a sunken stone up more.** The upthrust stays the same, because only the **difference** between top and bottom counts.
- **"Heavy things sink."** Dense things sink. A log of 500 kg floats, and a nail of 5 g sinks.

## Check your understanding
<!-- bite: 661ea11a-50e3-4488-88d6-519a78442259 -->

1. <!-- q: mcq id="35aabd53" -->
   A stone is under water, and you lower it another 5 m. The upthrust on it

   - [ ] grows
   - [ ] shrinks
   - [x] stays the same
   - [ ] becomes zero

   <details><summary>Answer</summary>

   The pressure on its top and on its bottom grow by the same amount.

   </details>

2. <!-- q: mcq id="cf588231" -->
   A ship sails from a river into the salty sea. Sea water is denser. The ship

   - [x] rises a little
   - [ ] sinks a little
   - [ ] stays at the same depth
   - [ ] turns over

   <details><summary>Answer</summary>

   It still displaces its own weight, but less volume of the denser water is needed.

   </details>

3. <!-- q: mcq id="4477b1e7" -->
   An iron ball and a wooden ball have the same volume. Both are held fully under water. The upthrust is

   - [ ] bigger on the iron
   - [ ] bigger on the wood
   - [x] the same on both
   - [ ] zero on the iron

   <details><summary>Answer</summary>

   They displace the same volume of the same fluid.

   </details>

4. <!-- q: gap id="720a8b61" answers="displaces;weight" -->
   A floating body ___ its own ___ of the fluid.

   <details><summary>Answer</summary>

   This is the law of flotation: "displaces its own weight" of the fluid.

   </details>

5. <!-- q: open id="20e5ea12" -->
   Steel is denser than water. Why does a steel ship float?

   <details><summary>Answer</summary>

   The ship is a hollow shell full of air. Its average density, steel and air together, is less than that of water, so it can displace its own weight before it is fully under.

   </details>

## Check your understanding: worked problems
<!-- bite: 3bf8fa3c-38bb-4b8b-96fe-5d468ba6a15e -->

1. <!-- q: exact id="3ef9fa0d" answer="19.6" -->
   A bottle of volume 0.0020 m³ is held under water. Find the upthrust in newtons.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   U &= \rho_f\,g\,V_d &&\text{put the values in} \\
   &= 1000 \times 9.8 \times 0.0020 &&\text{multiply} \\
   &= \mathbf{19.6 \text{ N}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="29d9bd77" answer="2700" -->
   A metal weighs 8.1 N in the air and 5.1 N in water. Find its density in kg/m³.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \rho &= \frac{W}{W - W_a} \times \rho_w &&\text{put the values in} \\
   &= \frac{8.1}{8.1 - 5.1} \times 1000 &&\text{divide, and multiply} \\
   &= \mathbf{2700 \text{ kg/m}^3}
   \end{aligned}$$

   It could be aluminium.

   </details>

3. <!-- q: exact id="028fb4bb" answer="90" sigfigs="2" -->
   Ice has a density of 920 kg/m³, and sea water 1025 kg/m³. What percentage of an iceberg is under water?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \frac{V_d}{V} &= \frac{\rho}{\rho_f} &&\text{put the values in} \\
   &= \frac{920}{1025} &&\text{divide} \\
   &= 0.898 &&\text{times 100} \\
   &= \mathbf{90\%}
   \end{aligned}$$

   Only the tip shows.

   </details>

4. <!-- q: exact id="4f10c2e9" answer="0.05" -->
   A raft is 2.0 m by 1.5 m and has a mass of 150 kg with its load. How deep does it sink in water, in metres?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   d &= \frac{m}{\rho_fA} &&\text{put the values in} \\
   &= \frac{150}{1000 \times 3.0} &&\text{divide} \\
   &= \mathbf{0.050 \text{ m}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 52dde0e8-6a00-49d5-8acb-04f390a1abc8 -->

1. <!-- card: id="a4328492" --> State Archimedes' principle.

   <details><summary>Answer</summary>

   When a body is wholly or partly in a fluid, the upthrust on it equals the weight of the fluid that it displaces.

   </details>

2. <!-- card: id="6a7f14e8" --> Give the upthrust.

   <details><summary>Answer</summary>

   $U = \rho_f\,g\,V_d$: fluid density, $g$, and the volume below the surface.

   </details>

3. <!-- card: id="5da98f9a" --> Where does the upthrust come from?

   <details><summary>Answer</summary>

   The pressure on the bottom is bigger than on the top, because the bottom is deeper.

   </details>

4. <!-- card: id="b2d8f4bd" --> What is apparent weight?

   <details><summary>Answer</summary>

   True weight minus upthrust.

   </details>

5. <!-- card: id="1885fbeb" --> State the law of flotation.

   <details><summary>Answer</summary>

   A floating body displaces its own weight of the fluid in which it floats.

   </details>

6. <!-- card: id="fe74c97b" --> Which fraction of a floating body is under water?

   <details><summary>Answer</summary>

   Its density divided by the density of the fluid.

   </details>

7. <!-- card: id="72ada1c6" --> What is relative density?

   <details><summary>Answer</summary>

   The density divided by the density of water: $\frac{W}{W - W_a}$ from two weighings.

   </details>

8. <!-- card: id="2f8a203d" --> What is a hydrometer?

   <details><summary>Answer</summary>

   A floating glass tube that shows the density of a liquid.

   </details>

## Before moving on
<!-- bite: 9d9fd640-b048-4938-a07d-6ba1307f81cd -->

You are done when you can, with the lesson closed:

- [ ] Get $U = \rho gV$ from the pressures on a box.
- [ ] Find the density of a stone with a balance and a bucket of water.
- [ ] Explain to a friend why a ship floats and a nail sinks.

So far the water stood still. Now open the tap. When water moves, its pressure does something that nobody expects. **Next:** [[physics/11-bernoulli-s-equation|Bernoulli's Equation]].

## Related
<!-- bite: fabb4093-a778-41e4-8e6c-2dbc1c9ef7fa -->

- [[physics/27-lab-work-4-light-and-viscosity|Lab Work 4]]: a ball that falls through a liquid, with upthrust and drag
- [[fluid-mechanics/index|Fluid Mechanics]]: when a floating body turns over

## About this lesson
<!-- bite: 0da9717d-944c-4d6e-bd0a-a799dfe259cb -->

**Level:** Foundation. **Covers:** the origin of upthrust, Archimedes' principle, apparent weight, relative density, the law of flotation, balloons and hydrometers. The weights in the examples are made up. Every answer is checked, and every picture drawn, by `scripts/diagrams/physics_102.py`.
