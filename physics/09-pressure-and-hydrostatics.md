---
id: 6b84e684-8770-42f2-bc1c-3caf8e33edf6
---

# Pressure and Hydrostatics

**The deeper you dive, the harder the water presses on you, and it presses from every side.**

## Before you start
<!-- bite: d4dfa253-da3e-446c-b822-fbc7b0ea7257 -->

- You know that $p = \frac FA$, and what one atmosphere is: [[physics/05-the-gas-laws|The Gas Laws]].
- You know that density is mass divided by volume: $\rho = \frac mV$.
- We take $g = 9.8$ m/s² in the whole lesson.

**What you will be able to do after this lesson:**

1. Find the pressure under a force and under a liquid.
2. Tell gauge pressure and absolute pressure apart.
3. Read a manometer and a barometer.
4. Work with a hydraulic lift, and find the push of water on a wall.

## What hydrostatics is
<!-- bite: 803821a8-cb25-4382-b205-1fdc59f87f85 -->

Fill your sink and push an empty bottle under the water. It fights back. Push deeper, and it fights harder. The water isn't moving, but it presses.

> **A fluid is a substance that flows, such as a liquid or a gas.**

> **Hydrostatics is the study of the pressure and forces in a fluid at rest.**

*Hydro* is water, and *static* means "standing still".

![A bottle pushed under water: small arrows near the top, bigger ones below.](images/pre-bottle.svg)

## Pressure on a surface
<!-- bite: 61d02445-78ac-421a-9869-540231d79bff -->

> **Pressure is the force that acts at right angles on each unit of area: $p = \frac FA$.**

The same force can be gentle or cruel. It depends on the area. This is why a nail has a point, and why a tractor has wide tyres.

![The same force on a wide area and on a small one.](images/pre-area.svg)

## Worked example 1: a heel or an elephant?
<!-- bite: 94f96d42-c2e5-498b-a1bd-4c21a5d621f3 -->

**A person of weight 600 N stands on one heel of 1.0 cm². An elephant of weight 40 000 N stands on four feet of 0.10 m² each. Who does more harm to the floor?**

$$\begin{aligned}
p &= \frac FA &&\text{put the heel in, with 1 cm² = 10⁻⁴ m²} \\
&= \frac{600}{1.0 \times 10^{-4}} &&\text{divide} \\
&= \mathbf{6.0 \times 10^6 \text{ Pa}}
\end{aligned}$$

$$\begin{aligned}
p &= \frac FA &&\text{put the elephant in} \\
&= \frac{40\,000}{4 \times 0.10} &&\text{divide} \\
&= \mathbf{1.0 \times 10^5 \text{ Pa}}
\end{aligned}$$

The heel presses 60 times harder. Now you know why some floors have a sign about shoes.

![The heel at 6,000,000 Pa and the elephant's foot at 100,000 Pa.](images/pre-ex1.svg)

## Pressure under a liquid
<!-- bite: 1131d8f5-1790-4f7e-9b18-ace4789830bb -->

Think of a column of liquid with area $A$ and height $h$. The bottom must carry the whole weight of the column.

$$\begin{aligned}
p &= \frac{\text{weight}}{\text{area}} &&\text{the weight is mg, and m = ρV = ρAh} \\
&= \frac{\rho A h g}{A} &&\text{cancel A} \\
&= \mathbf{\rho g h}
\end{aligned}$$

- $\rho$ is the density of the liquid, in kg/m³. Water has 1000.
- $h$ is the **depth** below the surface.

The area is gone. So the pressure depends only on the liquid and on the depth, not on the shape or the size of the container.

![A column of liquid of height h standing on an area A.](images/pre-column.svg)

## Four facts about pressure in a liquid
<!-- bite: 22104a68-7bf0-4157-8207-6e72f271c89d -->

1. It grows steadily with depth.
2. At one depth it is the same everywhere, in a wide tank or in a thin tube.
3. At one point it is the same in **all directions**.
4. It pushes at right angles on every surface.

Fact 2 explains why the water in joined vessels always stands at the same level.

![Joined vessels of different shapes, with the water at one level.](images/pre-vessels.svg)

## Gauge and absolute pressure
<!-- bite: 3a63cacb-201b-4ac8-bc8c-252e0e586f40 -->

The air above the water presses too. So there are two ways to count:

> **Gauge pressure is the pressure above that of the air outside: $\rho gh$ for a liquid.**

> **Absolute pressure is the total pressure: $p = p_0 + \rho gh$.**

$p_0$ is the pressure of the air, about $1.01 \times 10^5$ Pa. A flat tyre has a gauge pressure of zero, yet it is still full of air at one atmosphere.

![One bar made of two parts: the air, and the water on top of it.](images/pre-gauge.svg)

## Worked example 2: the bottom of a tank
<!-- bite: a4b843b2-d229-48b4-bc67-a6b9363dc311 -->

**A water tank is 5.0 m deep. Find the gauge pressure and the absolute pressure at its bottom.**

$$\begin{aligned}
p &= \rho gh &&\text{put the values in} \\
&= 1000 \times 9.8 \times 5.0 &&\text{multiply} \\
&= \mathbf{49\,000 \text{ Pa}}
\end{aligned}$$

$$\begin{aligned}
p &= p_0 + \rho gh &&\text{put the values in} \\
&= 1.01 \times 10^5 + 0.49 \times 10^5 &&\text{add} \\
&= \mathbf{1.50 \times 10^5 \text{ Pa}}
\end{aligned}$$

![The tank with 5.0 m of water and its two pressures.](images/pre-ex2.svg)

## Worked example 3: oil on water
<!-- bite: 04d0ca68-12d4-48fd-86c5-543292bf8481 -->

**A tank holds 3.0 m of water with 2.0 m of oil on top. The density of the oil is 800 kg/m³. Find the gauge pressure at the bottom.**

Each layer adds its own $\rho gh$.

$$\begin{aligned}
p &= \rho_o g h_o + \rho_w g h_w &&\text{put the values in} \\
&= 800 \times 9.8 \times 2.0 + 1000 \times 9.8 \times 3.0 &&\text{multiply} \\
&= 15\,680 + 29\,400 &&\text{add} \\
&= \mathbf{45\,080 \text{ Pa}}
\end{aligned}$$

![Two layers: oil adds 15,680 Pa and water adds 29,400 Pa.](images/pre-ex3.svg)

## Manometer and barometer
<!-- bite: 56ba2bc8-f702-4e5c-9668-86d1845cf233 -->

A **manometer** is a U-shaped tube with liquid in it. One end goes to the gas, and the other is open to the air. The gas pushes the liquid up on the open side. The height difference $h$ gives its gauge pressure, $\rho gh$.

A **barometer** measures the air itself. A long tube of mercury is turned upside down in a dish. The air presses on the dish and holds the mercury up. Above the mercury there is nothing: a vacuum.

$$\begin{aligned}
p_0 &= \rho gh &&\text{divide both sides by ρg} \\
h &= \frac{p_0}{\rho g} &&\text{put mercury in, with ρ = 13 600 kg/m³} \\
&= \frac{1.01 \times 10^5}{13\,600 \times 9.8} &&\text{divide} \\
&= \mathbf{0.758 \text{ m}}
\end{aligned}$$

So normal air holds up about 76 cm of mercury.

![A U-tube with a height difference h, and a mercury column of 76 cm.](images/pre-tubes.svg)

## Worked example 4: cooking gas
<!-- bite: a1ad2a89-d33c-4d52-8354-3e0916817d48 -->

**A mercury manometer on a gas line shows a height difference of 15 cm. Find the gauge pressure of the gas.**

$$\begin{aligned}
p &= \rho gh &&\text{put the values in, with h in metres} \\
&= 13\,600 \times 9.8 \times 0.15 &&\text{multiply} \\
&= \mathbf{2.0 \times 10^4 \text{ Pa}}
\end{aligned}$$

![The U-tube with 15 cm of difference.](images/pre-ex4.svg)

## Pascal's principle
<!-- bite: db2db06d-c833-4d72-b03c-d658530b67a3 -->

> **Pascal's principle: extra pressure on a closed liquid is passed on, unchanged, to every part of it and to the walls.**

Now take two pistons joined by oil. The pressure is the same under both:

$$\begin{aligned}
\frac{F_1}{A_1} &= \frac{F_2}{A_2} &&\text{multiply both sides by A₂} \\
F_2 &= \mathbf{F_1 \times \frac{A_2}{A_1}}
\end{aligned}$$

A small force on a small piston lifts a big load on a big one. You don't get free energy, though. The small piston must move much further.

![A small piston and a big piston joined by oil, with a small and a big arrow.](images/pre-pascal.svg)

## Worked example 5: a car lift
<!-- bite: 46061540-92c3-4f57-be76-01163f8f6bea -->

**A car weighs 15 000 N and stands on a piston of 0.060 m². What force on a piston of 0.0020 m² lifts it? How far must the small piston move to lift the car by 1.0 cm?**

$$\begin{aligned}
\frac{F_1}{A_1} &= \frac{F_2}{A_2} &&\text{multiply both sides by A₁} \\
F_1 &= F_2 \times \frac{A_1}{A_2} &&\text{put the values in} \\
&= 15\,000 \times \frac{0.0020}{0.060} &&\text{multiply} \\
&= \mathbf{500 \text{ N}}
\end{aligned}$$

The same volume of oil moves on both sides:

$$\begin{aligned}
A_1d_1 &= A_2d_2 &&\text{divide both sides by A₁} \\
d_1 &= d_2 \times \frac{A_2}{A_1} &&\text{put the values in} \\
&= 1.0 \times \frac{0.060}{0.0020} &&\text{multiply} \\
&= \mathbf{30 \text{ cm}}
\end{aligned}$$

30 times less force, and 30 times more distance.

![500 N over 30 cm lifts 15,000 N by 1 cm.](images/pre-ex5.svg)

## Worked example 6: a gate that holds back water
<!-- bite: d15b762d-8c35-4a81-a2ae-c692df244f77 -->

**A gate is 4.0 m wide, and the water behind it is 3.0 m deep. Find the force of the water on the gate.**

The gauge pressure is 0 at the top and $\rho gh$ at the bottom. It grows steadily, so its average is half of that.

$$\begin{aligned}
F &= \text{average pressure} \times \text{area} &&\text{put both in} \\
&= \frac12\rho gh \times (\text{width} \times h) &&\text{put the values in} \\
&= \frac12 \times 1000 \times 9.8 \times 3.0 \times (4.0 \times 3.0) &&\text{multiply} \\
&= 14\,700 \times 12 &&\text{multiply} \\
&= \mathbf{1.76 \times 10^5 \text{ N}}
\end{aligned}$$

That is the weight of about 18 tonnes. And this is why dams are thickest at the **bottom**.

![The pressure on the gate grows from zero at the top to 29,400 Pa at the bottom.](images/pre-ex6.svg)

## Common pitfalls
<!-- bite: fd1e86aa-808d-4ab3-87a3-f75936c5583e -->

- **Measuring $h$ from the bottom.** It is the depth **below the surface**.
- **Leaving cm².** 1 cm² is $10^{-4}$ m², not $10^{-2}$.
- **Forgetting the air** when the question asks for the absolute pressure.
- **Thinking that a wide tank presses harder at its bottom.** The pressure is the same. Only the total force is bigger.
- **Using the bottom pressure for a whole wall.** Use the average.

## Check your understanding
<!-- bite: 2f229b31-5d17-4355-ae54-bed61b248edc -->

1. <!-- q: mcq id="84412d79" -->
   The pressure at a point in a liquid at rest depends on

   - [ ] the shape of the container
   - [ ] the area of its bottom
   - [x] the depth and the density
   - [ ] the total mass of the liquid

   <details><summary>Answer</summary>

   $p = \rho gh$ has nothing else in it.

   </details>

2. <!-- q: mcq id="4f922b31" -->
   A pipe joins a wide tank and a thin tube, and both are open at the top. The water stands

   - [ ] higher in the wide tank
   - [ ] higher in the thin tube
   - [x] at the same level in both
   - [ ] only in the wide tank

   <details><summary>Answer</summary>

   At the pipe both sides must have the same pressure, so they need the same depth. (In a tube as thin as a hair, another effect joins in: [[physics/12-surface-tension-and-capillarity|capillarity]].)

   </details>

3. <!-- q: mcq id="78b01bad" -->
   A hydraulic lift makes the force 20 times bigger. What happens to the distance?

   - [ ] it gets 20 times bigger too
   - [x] it gets 20 times smaller
   - [ ] it stays the same
   - [ ] it gets 400 times smaller

   <details><summary>Answer</summary>

   Work is force × distance, and you can't get more work out than you put in.

   </details>

4. <!-- q: gap id="88c06e74" answers="gauge;absolute" -->
   A tyre meter shows the ___ pressure. Add one atmosphere, and you have the ___ pressure.

   <details><summary>Answer</summary>

   The meter reads zero on a flat tyre, although there is air in it.

   </details>

5. <!-- q: open id="d3b49922" -->
   Why is a dam thicker at the bottom than at the top?

   <details><summary>Answer</summary>

   The pressure of the water grows with depth, so the push on each square metre is biggest at the bottom. The wall must be strongest there.

   </details>

## Check your understanding: worked problems
<!-- bite: a2a210e6-46d3-43c8-9bab-4a758850f362 -->

1. <!-- q: exact id="265acde4" answer="78400" -->
   Find the gauge pressure 8.0 m below the surface of a lake, in Pa.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   p &= \rho gh &&\text{put the values in} \\
   &= 1000 \times 9.8 \times 8.0 &&\text{multiply} \\
   &= \mathbf{78\,400 \text{ Pa}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="9b823657" answer="20" -->
   At what depth in water is the gauge pressure 196 000 Pa, in metres?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   p &= \rho gh &&\text{divide both sides by ρg} \\
   h &= \frac{p}{\rho g} &&\text{put the values in} \\
   &= \frac{196\,000}{1000 \times 9.8} &&\text{divide} \\
   &= \mathbf{20 \text{ m}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="c23dd3a7" answer="5000" -->
   A force of 100 N acts on a piston of 0.0010 m². What load does it lift on a piston of 0.050 m², in newtons?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   F_2 &= F_1 \times \frac{A_2}{A_1} &&\text{put the values in} \\
   &= 100 \times \frac{0.050}{0.0010} &&\text{multiply} \\
   &= \mathbf{5000 \text{ N}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="ebbbfec8" answer="2450" -->
   A water manometer shows a difference of 25 cm. Find the gauge pressure in Pa.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   p &= \rho gh &&\text{put the values in} \\
   &= 1000 \times 9.8 \times 0.25 &&\text{multiply} \\
   &= \mathbf{2450 \text{ Pa}}
   \end{aligned}$$

   </details>

5. <!-- q: exact id="c4311591" answer="11760" -->
   Kerosene (800 kg/m³) is 1.5 m deep in a drum. Find its gauge pressure at the bottom in Pa.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   p &= \rho gh &&\text{put the values in} \\
   &= 800 \times 9.8 \times 1.5 &&\text{multiply} \\
   &= \mathbf{11\,760 \text{ Pa}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: d639714e-1be1-4348-a80d-59d0f3aa650c -->

1. <!-- card: id="562a2f4c" --> What is a fluid?

   <details><summary>Answer</summary>

   A substance that flows: a liquid or a gas.

   </details>

2. <!-- card: id="7fc04f15" --> Give the pressure at a depth in a liquid.

   <details><summary>Answer</summary>

   $p = \rho gh$ (gauge pressure)

   </details>

3. <!-- card: id="c5ed88bc" --> Gauge or absolute: what is the difference?

   <details><summary>Answer</summary>

   Absolute = gauge + the pressure of the air outside.

   </details>

4. <!-- card: id="7c6a69a4" --> State Pascal's principle.

   <details><summary>Answer</summary>

   Extra pressure on a closed liquid is passed on, unchanged, to every part of it and to the walls.

   </details>

5. <!-- card: id="e8ded830" --> Give the force on the big piston of a hydraulic lift.

   <details><summary>Answer</summary>

   $F_2 = F_1 \times \frac{A_2}{A_1}$

   </details>

6. <!-- card: id="098605fa" --> What does a manometer measure?

   <details><summary>Answer</summary>

   The gauge pressure of a gas, from a height difference: $\rho gh$.

   </details>

7. <!-- card: id="3a9856ea" --> What does a barometer measure?

   <details><summary>Answer</summary>

   The pressure of the air. Normal air holds up about 76 cm of mercury.

   </details>

8. <!-- card: id="2c4b00e9" --> What is the force of water on an upright rectangular wall?

   <details><summary>Answer</summary>

   Average pressure × area: $\frac12\rho gh \times$ width $\times\ h$.

   </details>

## Before moving on
<!-- bite: 5033d4f2-f158-49d2-83ae-9dbe24d0b889 -->

You are done when you can, with the lesson closed:

- [ ] Derive $p = \rho gh$ from a column of liquid.
- [ ] Find the pressure under two layers.
- [ ] Explain a car lift, with its price in distance.

The water presses harder on the **bottom** of a bottle than on its top. So what happens when you let the bottle go? **Next:** [[physics/10-buoyancy-and-archimedes-principle|Buoyancy and Archimedes' Principle]].

## Related
<!-- bite: ab0e62f8-369b-4396-a574-668536dd1704 -->

- [[physics/29-elasticity|Elasticity]]: how pressure from all sides shrinks a body
- [[fluid-mechanics/index|Fluid Mechanics]]: forces on slanting and curved walls

## About this lesson
<!-- bite: e549dd87-dab9-455b-9dc4-c2315c2d9760 -->

**Level:** Foundation. **Covers:** pressure, $p = \rho gh$, gauge and absolute pressure, manometer and barometer, Pascal's principle, the hydraulic lift and the force on a wall. Every answer is checked, and every picture drawn, by `scripts/diagrams/physics_102.py`.
