---
id: fb32f03c-4aae-418f-a46f-bfc2dc9348ab
---

# Viscosity

**Viscosity is friction inside a fluid: honey has a lot of it, water has little.**

## Before you start
<!-- bite: 875e15a9-836e-4eaa-9738-92662ba51e7b -->

- You know upthrust: [[physics/10-buoyancy-and-archimedes-principle|Buoyancy and Archimedes' Principle]].
- You know streamline flow: [[physics/11-bernoulli-s-equation|Bernoulli's Equation]].
- You know that stress is force divided by area: [[physics/29-elasticity|Elasticity]].

**What you will be able to do after this lesson:**

1. Use Newton's law of viscosity.
2. Find the drag and the terminal velocity of a small ball.
3. Find the flow through a thin tube.
4. Say if a flow is smooth or turbulent.

## What viscosity is
<!-- bite: 0b76c22a-e221-4665-9028-c6850eb7340c -->

Tip a bottle of water and a bottle of honey. The water is out before you count to three. The honey is still thinking about it. Gravity pulls both. But inside the honey, each layer holds on to the next one.

> **Viscosity is the resistance of a fluid to flow, caused by the friction between its layers as they slide over one another.**

> **The coefficient of viscosity, $\eta$, says how big this friction is. Its unit is the pascal second (Pa s), which is the same as N s/m².**

The symbol is "eta". Rough values at room temperature:

| Air | Water | Engine oil | Honey |
| --- | --- | --- | --- |
| $1.8 \times 10^{-5}$ | $1.0 \times 10^{-3}$ | 0.2 to 0.5 | about 10 |

![Water runs out of a bottle, and honey comes slowly.](images/vis-honey.svg)

## Layers
<!-- bite: 68ffeb44-940b-4a24-97b4-aa1fd6b94baa -->

Put a flat plate on a film of oil and drag it along. The oil that touches the plate sticks to it and moves **with** it. The oil that touches the table stays still. In between, each layer moves a little slower than the one above, like a pack of cards that you push from the top.

> **The velocity gradient is the change of speed from layer to layer, divided by the distance between them: $\frac vd$. Its unit is 1/s.**

![A plate moves over a film of oil: long arrows at the top, none at the bottom.](images/vis-layers.svg)

## Newton's law of viscosity
<!-- bite: 6cc886b9-59f6-4961-af2d-fd0f9f14b458 -->

> **Newton's law of viscosity: the friction between the layers is proportional to their area and to the velocity gradient.**

$$\begin{aligned}
F &= \eta A\,\frac vd
\end{aligned}$$

- $A$ is the area of the plate, and $v$ is its speed.
- $d$ is the thickness of the film.

A fluid that obeys this is called **Newtonian**: water, oil and air do. Ketchup doesn't. It gets thinner when you shake it.

![F, A, v and d on the plate and the film.](images/vis-newton.svg)

## Worked example 1: a plate on oil
<!-- bite: 736f3e2d-3390-4b51-9b86-1aa4d746f156 -->

**A plate of area 0.10 m² slides at 0.20 m/s on a film of oil 2.0 mm thick. The oil has $\eta = 0.50$ Pa s. What force keeps it moving?**

$$\begin{aligned}
F &= \eta A\,\frac vd &&\text{put the values in, with d in metres} \\
&= 0.50 \times 0.10 \times \frac{0.20}{0.0020} &&\text{work out the fraction} \\
&= 0.050 \times 100 &&\text{multiply} \\
&= \mathbf{5.0 \text{ N}}
\end{aligned}$$

![The plate with 5.0 N, 0.20 m/s and a film of 2.0 mm.](images/vis-ex1.svg)

## Worked example 2: which oil is it?
<!-- bite: 0c4683aa-3520-4efb-9b75-39f98dec9c01 -->

**A plate of 0.050 m² needs 2.0 N to slide at 0.30 m/s on a film 1.5 mm thick. Find $\eta$.**

$$\begin{aligned}
F &= \eta A\,\frac vd &&\text{multiply both sides by d, and divide by Av} \\
\eta &= \frac{Fd}{Av} &&\text{put the values in} \\
&= \frac{2.0 \times 0.0015}{0.050 \times 0.30} &&\text{work out top and bottom} \\
&= \frac{0.0030}{0.015} &&\text{divide} \\
&= \mathbf{0.20 \text{ Pa s}}
\end{aligned}$$

![The plate with 2.0 N and a film of 1.5 mm.](images/vis-ex2.svg)

## Hot and cold
<!-- bite: 04b273df-1a04-4f5d-a28f-1d1efbd92c4e -->

- **Liquids get thinner when hot.** The molecules move more, and can't hold on so well. Palm oil in the harmattan is almost solid, and in the pan it runs like water. This is why engine oil is worst on a cold morning.
- **Gases get thicker when hot.** Their friction comes from molecules that jump from layer to layer, and hot molecules jump more.

![Viscosity against temperature: down for a liquid, and up for a gas.](images/vis-heat.svg)

## Stokes' law
<!-- bite: 6c6ad76a-8181-416a-ac6d-ce91536c9bb1 -->

A small ball that moves slowly through a fluid drags the layers next to it along. The fluid holds it back:

> **Stokes' law: the viscous drag on a small ball that moves slowly through a fluid is $F = 6\pi\eta rv$.**

- $r$ is the radius of the ball, and $v$ is its speed.

Twice the speed, twice the drag. So a ball that falls gets faster and faster until the drag and the upthrust together carry its weight. From then on its speed stays the same: the **terminal velocity**.

$$\begin{aligned}
\text{weight} &= \text{upthrust} + \text{drag} &&\text{put the three in} \\
\frac43\pi r^3\rho_sg &= \frac43\pi r^3\rho_fg + 6\pi\eta rv &&\text{take the upthrust from both sides} \\
\frac43\pi r^3(\rho_s - \rho_f)g &= 6\pi\eta rv &&\text{divide both sides by 6πηr} \\
v &= \mathbf{\frac{2r^2(\rho_s - \rho_f)g}{9\eta}}
\end{aligned}$$

![A ball with its weight down and its upthrust and drag up; the speed levels off.](images/vis-stokes.svg)

[[physics/27-lab-work-4-light-and-viscosity|Lab Work 4]] uses this to measure $\eta$.

## Worked example 3: why fog hangs in the air
<!-- bite: 6bc7767b-82a4-4075-a96a-bdd812c8aff8 -->

**A fog droplet has a radius of $1.0 \times 10^{-5}$ m. Find its terminal velocity in air. ($\eta = 1.8 \times 10^{-5}$ Pa s; water 1000 kg/m³; the density of the air is so small that we leave it out.)**

$$\begin{aligned}
v &= \frac{2r^2\rho_sg}{9\eta} &&\text{put the values in} \\
&= \frac{2 \times (1.0 \times 10^{-5})^2 \times 1000 \times 9.8}{9 \times 1.8 \times 10^{-5}} &&\text{work out top and bottom} \\
&= \frac{1.96 \times 10^{-6}}{1.62 \times 10^{-4}} &&\text{divide} \\
&= \mathbf{0.012 \text{ m/s}}
\end{aligned}$$

It falls 1.2 cm in a second. The lightest wind is enough to hold it up.

![The droplet with its small weight and an equal drag.](images/vis-ex3.svg)

## Flow through a thin tube
<!-- bite: be4bbdd8-4e9e-4cad-acc8-7b3429d2dda6 -->

In a tube, the fluid sticks to the wall and is fastest in the middle. The flow is

$$Q = \frac{\pi r^4\,\Delta p}{8\eta L}$$

> **Poiseuille's law: the volume that flows each second through a thin tube is proportional to the pressure difference and to the fourth power of the radius.**

- $\Delta p$ is the pressure difference between the ends, and $L$ is the length of the tube.

Look at the $r^4$. Half the radius gives $\left(\frac12\right)^4 = \frac1{16}$ of the flow. So a little fat inside a blood vessel is a big problem for the heart.

![The speed across a tube: zero at the wall, and highest in the middle.](images/vis-tube.svg)

## Worked example 4: a drip in hospital
<!-- bite: 8b550036-4c27-4eff-b37d-997e83c309b9 -->

**A needle has a radius of 0.20 mm and a length of 4.0 cm. The pressure difference is 8000 Pa, and the fluid has $\eta = 1.0 \times 10^{-3}$ Pa s. Find the flow.**

$$\begin{aligned}
Q &= \frac{\pi r^4\,\Delta p}{8\eta L} &&\text{put the values in} \\
&= \frac{\pi \times (2.0 \times 10^{-4})^4 \times 8000}{8 \times 1.0 \times 10^{-3} \times 0.040} &&\text{work out top and bottom} \\
&= \frac{4.02 \times 10^{-11}}{3.2 \times 10^{-4}} &&\text{divide} \\
&= \mathbf{1.26 \times 10^{-7} \text{ m}^3\text{/s}}
\end{aligned}$$

That is 0.126 cm³ each second, so half a litre takes a little over an hour.

![The bag, the thin needle and the flow.](images/vis-ex4.svg)

## Smooth or turbulent?
<!-- bite: b7309c73-80cf-4074-96ee-7f64217f5e7f -->

Open a tap a little, and the water is like glass. Open it wide, and it is wild and white. **Reynolds number** tells which one you get:

$$Re = \frac{\rho vd}{\eta}$$

- $d$ is the diameter of the pipe. $Re$ has no unit.

| $Re$ in a pipe | Flow |
| --- | --- |
| below about 2000 | **streamline** (also: laminar) |
| above about 4000 | **turbulent**, full of whirls |
| in between | it may be either |

It compares the push of the moving fluid (top) with its inner friction (bottom).

![A smooth flow with straight lines, and a turbulent one with whirls.](images/vis-re.svg)

## Worked example 5: water and honey
<!-- bite: 2f59f931-fc32-4d18-b1d3-6598ff34dd5b -->

**Find $Re$ (a) for water at 0.50 m/s, and (b) for honey (1400 kg/m³, 10 Pa s) at 0.10 m/s. Both flow in a pipe 2.0 cm across.**

(a)

$$\begin{aligned}
Re &= \frac{\rho vd}{\eta} &&\text{put the water in} \\
&= \frac{1000 \times 0.50 \times 0.020}{1.0 \times 10^{-3}} &&\text{work it out} \\
&= \mathbf{10\,000}
\end{aligned}$$

(b)

$$\begin{aligned}
Re &= \frac{\rho vd}{\eta} &&\text{put the honey in} \\
&= \frac{1400 \times 0.10 \times 0.020}{10} &&\text{work it out} \\
&= \mathbf{0.28}
\end{aligned}$$

The water is turbulent, and the honey is as calm as can be.

![10,000 for water and 0.28 for honey, on each side of the limit.](images/vis-ex5.svg)

## Common pitfalls
<!-- bite: c4f1058e-885a-42bd-b54f-c9acbf2c1a64 -->

- **"Thick means dense."** Engine oil is more viscous than water, but it floats on it.
- **Leaving the film in mm.** Use metres.
- **Using the diameter in Stokes' law or in Poiseuille's law.** Both want the **radius**. Only $Re$ wants the diameter.
- **Using $\eta A\frac vd$ for a falling ball.** Use Stokes' law.
- **Thinking that all fluids get thinner when hot.** Gases do the opposite.

## Check your understanding
<!-- bite: 3590e57a-1b1b-4d54-9bb1-d8bf69da8fe2 -->

1. <!-- q: mcq id="57ac967c" -->
   The unit of the coefficient of viscosity is

   - [ ] N/m
   - [x] Pa s
   - [ ] Pa/s
   - [ ] J/m²

   <details><summary>Answer</summary>

   From $\eta = \frac{Fd}{Av}$ you get N s/m², which is Pa s.

   </details>

2. <!-- q: mcq id="69d69fe0" -->
   A cook heats palm oil. Its viscosity

   - [x] falls
   - [ ] rises
   - [ ] stays the same
   - [ ] becomes zero

   <details><summary>Answer</summary>

   Hot molecules of a liquid can't hold on to one another so well.

   </details>

3. <!-- q: mcq id="e2217c96" -->
   A ball falls at its terminal velocity. The total force on it is

   - [ ] its weight
   - [ ] the drag
   - [x] zero
   - [ ] the upthrust

   <details><summary>Answer</summary>

   Its speed doesn't change, so the forces balance.

   </details>

4. <!-- q: mcq id="b9066e6d" -->
   The radius of a thin tube is doubled, and nothing else changes. The flow becomes

   - [ ] 2 times as big
   - [ ] 4 times as big
   - [ ] 8 times as big
   - [x] 16 times as big

   <details><summary>Answer</summary>

   $2^4 = 16$.

   </details>

5. <!-- q: open id="dea09441" -->
   Why does fluid move fastest in the middle of a pipe?

   <details><summary>Answer</summary>

   The layer that touches the wall sticks to it and stands still. It holds back the next layer by friction, and that one holds back the next. The middle is furthest from the wall, so it is held back least.

   </details>

## Check your understanding: worked problems
<!-- bite: c6ad642f-e3e5-44c5-ba25-e4b1c76de2a8 -->

1. <!-- q: exact id="d3a159fa" answer="1.6" -->
   A plate of 0.020 m² slides at 0.10 m/s on a film 1.0 mm thick with $\eta = 0.80$ Pa s. Find the force in newtons.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   F &= \eta A\,\frac vd &&\text{put the values in} \\
   &= 0.80 \times 0.020 \times \frac{0.10}{0.0010} &&\text{work it out} \\
   &= \mathbf{1.6 \text{ N}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="64bff909" answer="200" -->
   The top of an oil film 3.0 mm thick moves at 0.60 m/s, and its bottom is still. Find the velocity gradient in 1/s.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{gradient} &= \frac vd &&\text{put the values in} \\
   &= \frac{0.60}{0.0030} &&\text{divide} \\
   &= \mathbf{200 \text{ 1/s}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="de6a9c55" answer="0.00283" sigfigs="3" -->
   A ball of radius 2.0 mm moves at 0.050 m/s in glycerine with $\eta = 1.5$ Pa s. Find the drag in newtons.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   F &= 6\pi\eta rv &&\text{put the values in} \\
   &= 6\pi \times 1.5 \times 0.0020 \times 0.050 &&\text{multiply} \\
   &= \mathbf{2.83 \times 10^{-3} \text{ N}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="725e4146" answer="1000" -->
   Water ($\eta = 1.0 \times 10^{-3}$ Pa s) flows at 0.10 m/s in a pipe 1.0 cm across. Find its Reynolds number.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   Re &= \frac{\rho vd}{\eta} &&\text{put the values in} \\
   &= \frac{1000 \times 0.10 \times 0.010}{1.0 \times 10^{-3}} &&\text{work it out} \\
   &= \mathbf{1000}
   \end{aligned}$$

   It is below 2000, so the flow is streamline.

   </details>

## Flashcards
<!-- bite: 9bbedbd8-6c0b-48c1-a39e-4f0636e1f553 -->

1. <!-- card: id="6cb7ca66" --> What is viscosity?

   <details><summary>Answer</summary>

   The resistance of a fluid to flow, caused by friction between its layers.

   </details>

2. <!-- card: id="8f75b4f5" --> State Newton's law of viscosity.

   <details><summary>Answer</summary>

   $F = \eta A\frac vd$: the friction goes with the area and the velocity gradient.

   </details>

3. <!-- card: id="a8461b83" --> What is the unit of $\eta$?

   <details><summary>Answer</summary>

   The pascal second, Pa s (N s/m²).

   </details>

4. <!-- card: id="c5877ede" --> State Stokes' law.

   <details><summary>Answer</summary>

   $F = 6\pi\eta rv$ for a small ball that moves slowly.

   </details>

5. <!-- card: id="080b3d8e" --> What is terminal velocity?

   <details><summary>Answer</summary>

   The steady speed of a falling body when upthrust and drag together equal its weight.

   </details>

6. <!-- card: id="f797325b" --> State Poiseuille's law.

   <details><summary>Answer</summary>

   $Q = \frac{\pi r^4\Delta p}{8\eta L}$. The flow goes with the fourth power of the radius.

   </details>

7. <!-- card: id="6b3142e7" --> What does the Reynolds number tell?

   <details><summary>Answer</summary>

   If a flow is smooth (below about 2000 in a pipe) or turbulent (above about 4000). $Re = \frac{\rho vd}{\eta}$.

   </details>

8. <!-- card: id="9e02bf1c" --> What does heat do to viscosity?

   <details><summary>Answer</summary>

   It lowers it in liquids and raises it in gases.

   </details>

## Before moving on
<!-- bite: b563f1ef-6308-4229-aec1-94ba47d92d2d -->

You are done when you can, with the lesson closed:

- [ ] Derive the terminal velocity from three forces.
- [ ] Say what happens to the flow when a tube gets half as wide.
- [ ] Explain why an engine is hard to start on a cold morning.

That closes heat, solids and fluids at rest and in motion. The next part of physics is about things that go back and forth, and it starts with the spring you met in [[physics/29-elasticity|Elasticity]]. **Next:** [[physics/13-simple-harmonic-motion|Simple Harmonic Motion]].

## Related
<!-- bite: 79b9d1a1-b9d2-447c-bf83-2b44cf32ce3f -->

- [[physics/27-lab-work-4-light-and-viscosity|Lab Work 4: Light and Viscosity]]: measure $\eta$ with falling balls
- [[continuum-mechanics/17-viscous-fluids-and-navier-stokes|Viscous Fluids and Navier–Stokes]]: the same friction in three dimensions

## About this lesson
<!-- bite: 438bc163-09b8-4546-ad90-50d44e5e2723 -->

**Level:** Foundation. **Covers:** viscosity, velocity gradient, Newton's law of viscosity, the effect of temperature, Stokes' law, terminal velocity, Poiseuille's law and the Reynolds number. We take $g = 9.8$ m/s². Every answer is checked, and every picture drawn, by `scripts/diagrams/physics_102.py`.
