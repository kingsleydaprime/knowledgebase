---
id: 1eafd558-1620-444c-8d55-79442dccf03b
---

# Bernoulli's Equation

**Where a fluid speeds up at the same height, its pressure drops.**

## Before you start
<!-- bite: 8b4768a0-071d-4553-86e3-dbae6460493c -->

- You know $p = \rho gh$: [[physics/09-pressure-and-hydrostatics|Pressure and Hydrostatics]].
- You know kinetic energy, $\frac12mv^2$, and potential energy, $mgh$.

**What you will be able to do after this lesson:**

1. Find how fast a fluid goes in a narrow pipe.
2. Use Bernoulli's equation.
3. Find the speed of water from a hole in a tank.
4. Explain a flying roof and a Venturi meter.

## What Bernoulli's equation is about
<!-- bite: f31bfd61-faf6-4834-945c-9e4361c1f74b -->

Take two sheets of paper. Hold them side by side, a finger apart, and blow **between** them. You expect them to fly apart. They come **together**. Try it now, before you read on.

The air between them moves fast, and fast air presses less. The still air outside presses more, so it pushes the sheets together.

> **Bernoulli's principle: in a steady flow at one height, the pressure is low where the speed is high, and high where the speed is low.**

![Air blown between two sheets of paper, which move together.](images/ber-paper.svg)

## The ideal fluid
<!-- bite: ebc879c1-ff5d-46fc-b642-a843235e435a -->

The flow of real water is messy. So we begin with a simple one, which is

1. **incompressible**: its density stays the same everywhere;
2. **non-viscous**: it has no friction inside;
3. in **steady flow**: at each point the speed never changes with time;
4. in **streamline flow**: the paths don't cross and don't whirl.

> **A streamline is the path that a small bit of fluid follows in a steady flow.**

Water and slow air come close to this.

![Smooth streamlines through a pipe, and a whirling, turbulent flow.](images/ber-ideal.svg)

## The equation of continuity
<!-- bite: a3cae723-cef0-4657-9ee1-2e9f180ae0b5 -->

Press your thumb on the end of a hose, and the water shoots out. Why? What enters one end of a pipe must leave at the other end. None gets lost. So where the pipe is narrow, the fluid must hurry.

> **The volume flow rate, $Q$, is the volume that passes in each second.**

In one second, the water in a pipe of area $A$ moves on by $v$ metres. So $Q = Av$.

> **The equation of continuity: for an incompressible fluid in steady flow, $A_1v_1 = A_2v_2$.**

![A wide pipe that becomes narrow: the same volume, a longer and thinner piece.](images/ber-cont.svg)

## Worked example 1: a hose
<!-- bite: 78220338-dfaf-43e4-9415-c5a7f449b7f5 -->

**Water goes through a hose 2.0 cm across at 1.5 m/s. The nozzle at its end is 1.0 cm across. How fast does it come out?**

The area goes with the **square** of the diameter.

$$\begin{aligned}
A_1v_1 &= A_2v_2 &&\text{divide both sides by A₂} \\
v_2 &= v_1 \times \frac{A_1}{A_2} &&\text{the ratio of the areas is the square of the ratio of the diameters} \\
&= v_1 \times \left(\frac{d_1}{d_2}\right)^2 &&\text{put the values in} \\
&= 1.5 \times \left(\frac{2.0}{1.0}\right)^2 &&\text{work it out} \\
&= \mathbf{6.0 \text{ m/s}}
\end{aligned}$$

Half the width gives 4 times the speed.

![The hose at 1.5 m/s and the nozzle at 6.0 m/s.](images/ber-ex1.svg)

## Worked example 2: filling a bucket
<!-- bite: f97c9002-f201-4d8f-8556-ab3e0474ecc5 -->

**A tap fills a 10-litre bucket in 20 s. Its opening has an area of $2.5 \times 10^{-4}$ m². How fast does the water leave the tap?**

$$\begin{aligned}
Q &= \frac{\text{volume}}{\text{time}} &&\text{put the values in, with 10 litres = 0.010 m³} \\
&= \frac{0.010}{20} &&\text{divide} \\
&= \mathbf{5.0 \times 10^{-4} \text{ m}^3\text{/s}}
\end{aligned}$$

$$\begin{aligned}
Q &= Av &&\text{divide both sides by A} \\
v &= \frac QA &&\text{put the values in} \\
&= \frac{5.0 \times 10^{-4}}{2.5 \times 10^{-4}} &&\text{divide} \\
&= \mathbf{2.0 \text{ m/s}}
\end{aligned}$$

![The tap, the bucket and the flow rate.](images/ber-ex2.svg)

## Bernoulli's equation
<!-- bite: d18d391c-4d3b-4d9b-9125-0b922b1e221a -->

A fluid can carry energy in three ways. For each cubic metre:

- $p$ is the **pressure energy**;
- $\frac12\rho v^2$ is the **kinetic energy**;
- $\rho gh$ is the **potential energy**.

> **Bernoulli's equation: along a streamline of an ideal fluid, the pressure, the kinetic energy per unit volume and the potential energy per unit volume add up to a constant.**

$$p_1 + \frac12\rho v_1^2 + \rho gh_1 = p_2 + \frac12\rho v_2^2 + \rho gh_2$$

It is conservation of energy for something that flows. If one part grows, another must shrink.

![Three bars, for pressure, speed and height, that share one total at two places in a pipe.](images/ber-energy.svg)

## Where it comes from
<!-- bite: 3ca4b947-f5a0-4918-a5c6-60cddf4e73b8 -->

Follow a small volume $V$ of fluid from place 1 to place 2.

1. The fluid behind pushes it forward, and does work $p_1V$.
2. The fluid ahead pushes back, and takes work $p_2V$.
3. What is left over goes into kinetic and potential energy.

$$\begin{aligned}
p_1V - p_2V &= \left(\frac12mv_2^2 - \frac12mv_1^2\right) + (mgh_2 - mgh_1) &&\text{divide every part by V, with m/V = ρ} \\
p_1 - p_2 &= \frac12\rho v_2^2 - \frac12\rho v_1^2 + \rho gh_2 - \rho gh_1 &&\text{bring everything with 1 to the left, and everything with 2 to the right} \\
p_1 + \frac12\rho v_1^2 + \rho gh_1 &= \mathbf{p_2 + \frac12\rho v_2^2 + \rho gh_2}
\end{aligned}$$

![A plug of fluid is pushed from behind by p1 and held back by p2.](images/ber-derive.svg)

## Worked example 3: a pipe gets narrow
<!-- bite: 984c4bfc-3547-449b-b582-a8c119ec3ccd -->

**Water flows in a level pipe at 2.0 m/s, and its pressure is 150 000 Pa. The pipe gets narrow, and the speed rises to 6.0 m/s. Find the pressure there.**

The pipe is level, so $\rho gh$ cancels.

$$\begin{aligned}
p_1 + \frac12\rho v_1^2 &= p_2 + \frac12\rho v_2^2 &&\text{take ½ρv₂² from both sides} \\
p_2 &= p_1 + \frac12\rho(v_1^2 - v_2^2) &&\text{put the values in} \\
&= 150\,000 + 500 \times (2.0^2 - 6.0^2) &&\text{work out the bracket} \\
&= 150\,000 - 16\,000 &&\text{subtract} \\
&= \mathbf{134\,000 \text{ Pa}}
\end{aligned}$$

![Two gauges on the pipe: 150,000 Pa where it is wide and 134,000 Pa where it is narrow.](images/ber-ex3.svg)

## Worked example 4: water to the second floor
<!-- bite: 9285eda8-c40b-4fe8-9afd-421d7e62f87d -->

**Water enters a house at 2.0 m/s and 200 000 Pa. It leaves a narrower pipe 5.0 m higher at 4.0 m/s. Find its pressure there.**

$$\begin{aligned}
p_2 &= p_1 + \frac12\rho(v_1^2 - v_2^2) + \rho g(h_1 - h_2) &&\text{put the values in} \\
&= 200\,000 + 500 \times (4.0 - 16.0) + 1000 \times 9.8 \times (0 - 5.0) &&\text{work out each part} \\
&= 200\,000 - 6000 - 49\,000 &&\text{subtract} \\
&= \mathbf{145\,000 \text{ Pa}}
\end{aligned}$$

The climb costs far more than the speed. This is why the shower upstairs is always weak.

![Pressure at the ground, minus a bit for speed, minus a lot for height.](images/ber-ex4.svg)

## Torricelli's theorem
<!-- bite: 7548067e-eca9-49d6-a1b9-51bd939447f7 -->

Make a small hole in the side of an open tank, at a depth $h$ below the surface. How fast does the water shoot out?

Compare the surface with the hole. Both touch the open air, so $p$ is the same. The surface is wide, so it sinks very slowly: $v_1 \approx 0$.

$$\begin{aligned}
\rho gh &= \frac12\rho v^2 &&\text{divide both sides by ρ, multiply by 2, and take the root} \\
v &= \mathbf{\sqrt{2gh}}
\end{aligned}$$

> **Torricelli's theorem: a liquid leaves a small hole as fast as if it had fallen freely from the surface.**

![A tank with a hole at depth h, and water shooting out at v.](images/ber-torr.svg)

## Worked example 5: a leaking tank
<!-- bite: e2ec418e-8ecf-4a2b-a990-d73ad302ce0c -->

**A tank has a small hole 2.5 m below the water surface. The hole has an area of 1.0 cm². How fast does the water come out, and how much is lost each second?**

$$\begin{aligned}
v &= \sqrt{2gh} &&\text{put the values in} \\
&= \sqrt{2 \times 9.8 \times 2.5} &&\text{multiply} \\
&= \sqrt{49} &&\text{take the root} \\
&= \mathbf{7.0 \text{ m/s}}
\end{aligned}$$

$$\begin{aligned}
Q &= Av &&\text{put the values in, with 1.0 cm² = 10⁻⁴ m²} \\
&= 1.0 \times 10^{-4} \times 7.0 &&\text{multiply} \\
&= \mathbf{7.0 \times 10^{-4} \text{ m}^3\text{/s}}
\end{aligned}$$

That is 0.70 litre every second, or 42 litres in a minute.

![The hole 2.5 m below the surface, and the jet at 7.0 m/s.](images/ber-ex5.svg)

## The Venturi meter
<!-- bite: b0652133-dd13-49f8-8e3a-01430304600b -->

A **Venturi meter** finds the speed of a fluid in a pipe. It has a narrow throat in the middle, and it measures the pressure in the wide part and in the throat. Bernoulli turns the drop into a speed.

The same trick pulls petrol into the air of a carburettor, and paint into the air of a spray gun.

![A pipe with a throat, and two tubes of liquid that stand at different heights.](images/ber-venturi.svg)

## Worked example 6: a Venturi meter
<!-- bite: 94b841c4-d866-45c1-8edf-85ceb63b7633 -->

**A level pipe has an area of 0.010 m², and its throat has 0.0050 m². The pressure of the water drops by 6000 Pa. Find the speed in the pipe, and the flow rate.**

The throat has half the area, so $v_2 = 2v_1$.

$$\begin{aligned}
p_1 - p_2 &= \frac12\rho(v_2^2 - v_1^2) &&\text{put v₂ = 2v₁ in} \\
6000 &= \frac12 \times 1000 \times (4v_1^2 - v_1^2) &&\text{simplify} \\
6000 &= 1500v_1^2 &&\text{divide both sides by 1500, and take the root} \\
v_1 &= \mathbf{2.0 \text{ m/s}}
\end{aligned}$$

$$\begin{aligned}
Q &= A_1v_1 &&\text{put the values in} \\
&= 0.010 \times 2.0 &&\text{multiply} \\
&= \mathbf{0.020 \text{ m}^3\text{/s}}
\end{aligned}$$

![2.0 m/s in the pipe, 4.0 m/s in the throat, and a drop of 6000 Pa.](images/ber-ex6.svg)

## Worked example 7: the roof in a storm
<!-- bite: 7049a22b-75c4-48e9-ae13-42559fd7d640 -->

**Wind blows over a flat roof of 100 m² at 30 m/s. The air inside the house is still. The air has a density of 1.2 kg/m³. Find the push on the roof.**

The roof is thin, so the height is the same.

$$\begin{aligned}
p_{\text{in}} - p_{\text{out}} &= \frac12\rho v^2 &&\text{put the values in} \\
&= \frac12 \times 1.2 \times 30^2 &&\text{work it out} \\
&= \mathbf{540 \text{ Pa}}
\end{aligned}$$

$$\begin{aligned}
F &= pA &&\text{put the values in} \\
&= 540 \times 100 &&\text{multiply} \\
&= \mathbf{54\,000 \text{ N}}
\end{aligned}$$

The storm doesn't press the roof in. The still air **inside** lifts it off, with the weight of more than 5 tonnes.

![Fast air above the roof, still air below it, and a big push up.](images/ber-ex7.svg)

## Common pitfalls
<!-- bite: bb5c164b-90bd-4e88-a125-aba95bcfec7d -->

- **"Fast means high pressure."** At one height it is the other way round.
- **Taking the ratio of the diameters in continuity.** Square it.
- **Forgetting the height part** when the pipe climbs.
- **Mixing gauge and absolute pressure** on the two sides. Use one kind.
- **Measuring $h$ in Torricelli's theorem from the ground.** It is the depth below the **surface**.
- **Using Bernoulli for honey.** It has no friction in it. Thick fluids need [[physics/30-viscosity|viscosity]].

## Check your understanding
<!-- bite: 3b68ddff-2e2e-4343-b983-a9f32a4880c8 -->

1. <!-- q: mcq id="b5636fab" -->
   A pipe gets narrow at the same height. In the narrow part the water has

   - [ ] a lower speed and a lower pressure
   - [ ] a lower speed and a higher pressure
   - [x] a higher speed and a lower pressure
   - [ ] a higher speed and a higher pressure

   <details><summary>Answer</summary>

   Continuity makes it faster, and Bernoulli then makes the pressure drop.

   </details>

2. <!-- q: mcq id="d27a0560" -->
   Bernoulli's equation is a form of the conservation of

   - [ ] mass
   - [ ] momentum
   - [x] energy
   - [ ] volume

   <details><summary>Answer</summary>

   Continuity is the one that conserves mass.

   </details>

3. <!-- q: mcq id="077984f5" -->
   The diameter of a pipe falls to a third. The speed becomes

   - [ ] 3 times as big
   - [ ] 6 times as big
   - [x] 9 times as big
   - [ ] a third as big

   <details><summary>Answer</summary>

   The area falls to a ninth.

   </details>

4. <!-- q: open id="970e7d7c" -->
   Name the four things we assume about an ideal fluid in Bernoulli's equation.

   <details><summary>Answer</summary>

   It is incompressible and non-viscous, and its flow is steady and streamline (no whirls).

   </details>

5. <!-- q: open id="6f344c17" -->
   Two lorries that pass close to each other at high speed are pulled together. Why?

   <details><summary>Answer</summary>

   The air between them is squeezed through a narrow gap, so it moves fast and its pressure drops. The air on the outer sides presses more, and pushes them together.

   </details>

## Check your understanding: worked problems
<!-- bite: b6d04da1-b0dc-4079-baea-6479da44aaea -->

1. <!-- q: exact id="868c7279" answer="6" -->
   Water flows at 2.0 m/s where a pipe has an area of 12 cm². How fast is it where the area is 4.0 cm², in m/s?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   v_2 &= v_1 \times \frac{A_1}{A_2} &&\text{put the values in} \\
   &= 2.0 \times \frac{12}{4.0} &&\text{work it out} \\
   &= \mathbf{6.0 \text{ m/s}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="03e71f2c" answer="4.2" -->
   How fast does water leave a small hole 0.90 m below the surface, in m/s?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   v &= \sqrt{2gh} &&\text{put the values in} \\
   &= \sqrt{2 \times 9.8 \times 0.90} &&\text{work it out} \\
   &= \mathbf{4.2 \text{ m/s}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="b7d0bf73" answer="8000" -->
   In a level pipe, water speeds up from 3.0 to 5.0 m/s. By how much does the pressure drop, in Pa?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   p_1 - p_2 &= \frac12\rho(v_2^2 - v_1^2) &&\text{put the values in} \\
   &= 500 \times (25 - 9) &&\text{work it out} \\
   &= \mathbf{8000 \text{ Pa}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="b55c87b4" answer="960" -->
   Wind blows at 40 m/s over a roof. The density of air is 1.2 kg/m³. Find the pressure difference in Pa.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \Delta p &= \frac12\rho v^2 &&\text{put the values in} \\
   &= \frac12 \times 1.2 \times 40^2 &&\text{work it out} \\
   &= \mathbf{960 \text{ Pa}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 08eac135-c9da-4b44-8ea2-979227985cc6 -->

1. <!-- card: id="bb301385" --> State Bernoulli's principle.

   <details><summary>Answer</summary>

   In a steady flow at one height, the pressure is low where the speed is high.

   </details>

2. <!-- card: id="ee02db23" --> Give Bernoulli's equation.

   <details><summary>Answer</summary>

   $p + \frac12\rho v^2 + \rho gh$ = constant along a streamline.

   </details>

3. <!-- card: id="ac542475" --> Give the equation of continuity.

   <details><summary>Answer</summary>

   $A_1v_1 = A_2v_2$ for an incompressible fluid.

   </details>

4. <!-- card: id="b7f0d54a" --> What is a streamline?

   <details><summary>Answer</summary>

   The path that a small bit of fluid follows in a steady flow.

   </details>

5. <!-- card: id="19df72bd" --> State Torricelli's theorem.

   <details><summary>Answer</summary>

   A liquid leaves a small hole at $v = \sqrt{2gh}$, as if it had fallen from the surface.

   </details>

6. <!-- card: id="1840b374" --> What does a Venturi meter do?

   <details><summary>Answer</summary>

   It finds the speed of a flow from the pressure drop in a narrow throat.

   </details>

7. <!-- card: id="930fdf72" --> What does incompressible mean?

   <details><summary>Answer</summary>

   The density stays the same.

   </details>

8. <!-- card: id="d8159f39" --> Why does a storm lift a roof?

   <details><summary>Answer</summary>

   Fast air above presses less than the still air inside.

   </details>

## Before moving on
<!-- bite: f9f973fd-5d16-4251-a650-c3a22f3a5377 -->

You are done when you can, with the lesson closed:

- [ ] Derive Bernoulli's equation from work and energy.
- [ ] Get Torricelli's theorem from it in two lines.
- [ ] Explain the two sheets of paper to a child.

We looked at water in pipes and tanks. But look at a single drop on a leaf. Why is it **round**? **Next:** [[physics/12-surface-tension-and-capillarity|Surface Tension and Capillarity]].

## Related
<!-- bite: 5ee47ac4-2163-450a-a018-f0e4e625539d -->

- [[physics/09-pressure-and-hydrostatics|Pressure and Hydrostatics]]: the same equation with $v = 0$
- [[fluid-mechanics/index|Fluid Mechanics]]: pipes with friction, pumps and more

## About this lesson
<!-- bite: a1af758f-bcb4-4ae9-983e-1f8b978295cb -->

**Level:** Foundation. **Covers:** ideal and incompressible flow, streamlines, flow rate, continuity, Bernoulli's equation and its derivation, Torricelli's theorem, the Venturi meter and wind on a roof. We take $g = 9.8$ m/s². Every answer is checked, and every picture drawn, by `scripts/diagrams/physics_102.py`.
