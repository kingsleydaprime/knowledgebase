---
id: 9a4a5c87-861d-421a-85ae-a6446a34d596
---

# Elasticity

**Every solid stretches a little when you pull it, and an elastic one goes back when you let go.**

## Before you start
<!-- bite: 277a6f99-29a6-4263-adf3-058a565a1e78 -->

- You know that pressure is force on each unit of area: [[physics/05-the-gas-laws|The Gas Laws]].
- You can find the area of a circle, $\pi r^2$, and use powers of ten.

**What you will be able to do after this lesson:**

1. Use Hooke's law.
2. Find stress, strain and Young's modulus.
3. Use the shear modulus and the bulk modulus.
4. Read a stress–strain graph, and find the energy in a stretched wire.

## What elasticity is
<!-- bite: 273b70f3-ec09-4432-b716-0cd4f01d2b8b -->

Pull a rubber band and let go. It snaps back. Pull a piece of chewing gum and let go. It just hangs there. The rubber is **elastic**, and the gum is **plastic**. Steel is elastic too. It only stretches so little that you don't see it.

> **Elasticity is the ability of a body to go back to its first size and shape when the force that changed it is taken away.**

> **The elastic limit is the largest force that a body can take and still go back completely.**

![A rubber band goes back after a pull, and chewing gum doesn't.](images/ela-gum.svg)

## Hooke's law
<!-- bite: 4472120e-e2f4-4f7a-b2dc-3d3647fc8f64 -->

> **Hooke's law: the extension of an elastic body is directly proportional to the force that stretches it, as long as the elastic limit isn't passed.**

$$F = ke$$

- $e$ is the **extension**: how much **longer** it got, not how long it is.
- $k$ is the **force constant** (also: stiffness), in N/m. A big $k$ is a stiff spring.

![Twice the load gives twice the extension, and the graph is a straight line.](images/ela-hooke.svg)

## Worked example 1: a kitchen scale
<!-- bite: e203e613-4dd2-448a-850e-75a58690152c -->

**A load of 4.0 N stretches a spring by 2.0 cm. Find $k$. What load stretches it by 5.0 cm?**

$$\begin{aligned}
F &= ke &&\text{divide both sides by e} \\
k &= \frac Fe &&\text{put the values in, with e in metres} \\
&= \frac{4.0}{0.020} &&\text{divide} \\
&= \mathbf{200} \text{ N/m}
\end{aligned}$$

$$\begin{aligned}
F &= ke &&\text{put the values in} \\
&= 200 \times 0.050 &&\text{multiply} \\
&= \mathbf{10 \text{ N}}
\end{aligned}$$

![The spring with 4 N and 2 cm, and with 10 N and 5 cm.](images/ela-ex1.svg)

## Stress and strain
<!-- bite: 5cb336c3-c275-47e3-9e3a-79445d224d0f -->

A thick wire stretches less than a thin one, and a long wire stretches more than a short one. So $k$ belongs to one wire only. To describe the **material**, we divide the size away.

> **Tensile stress is the force on each unit of area of the cross-section: $\sigma = \frac FA$. Its unit is the pascal.**

> **Tensile strain is the extension divided by the first length: $\varepsilon = \frac eL$. It has no unit.**

*Tensile* means "of pulling". Strain is like a percentage: how much longer, for each metre you had.

![A wire of length L and area A is pulled by F and gets longer by e.](images/ela-wire.svg)

## Young's modulus
<!-- bite: ec1e7cfc-d672-4762-bf59-97daeb7a5cec -->

> **Young's modulus, $E$, is the ratio of tensile stress to tensile strain, below the elastic limit.**

$$\begin{aligned}
E &= \frac{\text{stress}}{\text{strain}} &&\text{put both in} \\
&= \frac{F/A}{e/L} &&\text{turn the bottom over, and multiply} \\
&= \mathbf{\frac{FL}{Ae}}
\end{aligned}$$

It tells how **stiff** a material is. Rough values, in Pa:

| Steel | Copper | Aluminium | Wood | Rubber |
| --- | --- | --- | --- | --- |
| $2.0 \times 10^{11}$ | $1.2 \times 10^{11}$ | $7 \times 10^{10}$ | $1 \times 10^{10}$ | $10^6$ to $10^7$ |

![Lines of stress against strain: steel is the steepest, then copper, then aluminium.](images/ela-young.svg)

## Worked example 2: a steel wire
<!-- bite: 158d1fc6-6f0b-415e-90fe-d0c763e3dc2b -->

**A steel wire is 2.0 m long, and its area is $1.0 \times 10^{-6}$ m². It carries 100 N. Take $E = 2.0 \times 10^{11}$ Pa. Find the stress, the strain and the extension.**

$$\begin{aligned}
\sigma &= \frac FA &&\text{put the values in} \\
&= \frac{100}{1.0 \times 10^{-6}} &&\text{divide} \\
&= \mathbf{1.0 \times 10^8 \text{ Pa}}
\end{aligned}$$

$$\begin{aligned}
E &= \frac\sigma\varepsilon &&\text{swap E and ε} \\
\varepsilon &= \frac\sigma E &&\text{put the values in} \\
&= \frac{1.0 \times 10^8}{2.0 \times 10^{11}} &&\text{divide} \\
&= \mathbf{5.0 \times 10^{-4}}
\end{aligned}$$

$$\begin{aligned}
\varepsilon &= \frac eL &&\text{multiply both sides by L} \\
e &= \varepsilon L &&\text{put the values in} \\
&= 5.0 \times 10^{-4} \times 2.0 &&\text{multiply} \\
&= \mathbf{1.0 \times 10^{-3} \text{ m}}
\end{aligned}$$

A bag of 10 kg stretches the wire by only 1 mm.

![Force, stress, strain and extension in a chain.](images/ela-ex2.svg)

## Worked example 3: what is this wire made of?
<!-- bite: f72606af-a32b-4de7-bc48-6c089b7f78e5 -->

**A wire is 3.0 m long and 0.80 mm thick. A load of 50 N makes it 2.5 mm longer. Find Young's modulus.**

The radius is 0.40 mm.

$$\begin{aligned}
A &= \pi r^2 &&\text{put r in, in metres} \\
&= \pi \times (0.40 \times 10^{-3})^2 &&\text{work it out} \\
&= \mathbf{5.03 \times 10^{-7} \text{ m}^2}
\end{aligned}$$

$$\begin{aligned}
E &= \frac{FL}{Ae} &&\text{put the values in} \\
&= \frac{50 \times 3.0}{5.03 \times 10^{-7} \times 2.5 \times 10^{-3}} &&\text{work it out} \\
&= \mathbf{1.19 \times 10^{11} \text{ Pa}}
\end{aligned}$$

The table says copper.

![A long thin wire with a small load, and a scale that reads the extension.](images/ela-ex3.svg)

## The stress–strain graph
<!-- bite: 188d770e-5be7-4ab5-8207-9aa70980dce7 -->

Pull a metal wire until it breaks, and draw the stress against the strain:

1. **Straight part**, up to the limit of proportionality: Hooke's law holds. The slope is $E$.
2. **Elastic limit**: just after it. Up to here the wire goes back.
3. **Yield point**: the wire suddenly gives, and stretches a lot for almost no extra force. From here on it is **plastic**: it stays longer.
4. **Highest stress**: the most it can take. This is the **tensile strength**.
5. **Breaking point**: the wire gets thin in one place, a **neck**, and snaps.

![The curve with its straight part, elastic limit, yield point, highest stress and breaking point.](images/ela-curve.svg)

A **ductile** material, such as copper, stretches a lot before it breaks. A **brittle** one, such as glass or chalk, snaps with no warning.

## Shear modulus
<!-- bite: 397b17e4-7900-4722-8624-824f50b7f320 -->

Put your hand on a thick book and push the cover sideways. The pages slide, and the book leans. The **shape** changes, but not the volume.

> **The shear modulus, $G$, also known as the modulus of rigidity, is the ratio of shear stress to shear strain.**

$$\begin{aligned}
G &= \frac{\text{shear stress}}{\text{shear strain}} &&\text{put both in} \\
&= \mathbf{\frac{F/A}{x/h}}
\end{aligned}$$

- $F$ is the force **along** the top face, and $A$ is the area of **that face**.
- $x$ is how far the top moves, and $h$ is the height. For a small push, $\frac xh$ is the angle of lean in radians.

![A block pushed sideways along its top: it leans by x over its height h.](images/ela-shear.svg)

## Worked example 4: a rubber pad under a bridge
<!-- bite: 27b0215c-642c-403b-9972-449220a70e76 -->

**A rubber pad is 0.10 m by 0.10 m, and 0.020 m high. A sideways force of 500 N moves its top by 1.0 mm. Find $G$.**

$$\begin{aligned}
G &= \frac{F/A}{x/h} &&\text{put the values in} \\
&= \frac{500 / 0.010}{0.0010 / 0.020} &&\text{divide in each part} \\
&= \frac{5.0 \times 10^4}{0.050} &&\text{divide} \\
&= \mathbf{1.0 \times 10^6 \text{ Pa}}
\end{aligned}$$

Such pads let a bridge grow and shrink with the heat of the day.

![The pad leaning by 1 mm under 500 N.](images/ela-ex4.svg)

## Bulk modulus
<!-- bite: a4b1ba03-be85-4e3f-891f-e97ebdbb14aa -->

Take a ball down to the bottom of the sea. Water presses on it from **all sides**. It keeps its shape but gets smaller.

> **The bulk modulus, $K$, is the ratio of the extra pressure on a body to the fraction by which its volume shrinks.**

$$\begin{aligned}
K &= \frac{\text{pressure}}{\text{volume strain}} &&\text{put both in} \\
&= \mathbf{\frac{\Delta p}{\Delta V/V}}
\end{aligned}$$

A big $K$ means hard to squeeze. Its opposite, $\frac1K$, is the **compressibility**. Liquids have a $K$, but no $E$ and no $G$, because you can't pull or lean a liquid. Gases are easy to squeeze, so their $K$ is tiny.

![A ball pressed from all sides: same shape, smaller volume.](images/ela-bulk.svg)

## Worked example 5: water at the bottom of the sea
<!-- bite: 421c2d79-8e64-4b4d-923a-c5302c23e51e -->

**The extra pressure deep in the ocean is $4.4 \times 10^7$ Pa. For water, $K = 2.2 \times 10^9$ Pa. By how much does 1.0 m³ of water shrink?**

$$\begin{aligned}
K &= \frac{\Delta p}{\Delta V/V} &&\text{multiply by ΔV/V, and divide by K} \\
\frac{\Delta V}{V} &= \frac{\Delta p}{K} &&\text{put the values in} \\
&= \frac{4.4 \times 10^7}{2.2 \times 10^9} &&\text{divide} \\
&= \mathbf{0.020}
\end{aligned}$$

So $\Delta V = 0.020 \times 1.0 = \mathbf{0.020}$ **m³**, or 2%. That is almost nothing, and so we call water **incompressible**.

![1 m³ shrinks by 0.02 m³ under more than 400 atmospheres.](images/ela-ex5.svg)

## Energy in a stretched body
<!-- bite: ff5015d4-f5a1-435c-a6cd-20bcef7a1847 -->

The work you do to stretch a spring is stored in it. The force grows steadily from 0 to $F$, so its average is $\frac F2$.

$$\begin{aligned}
W &= \text{average force} \times \text{extension} &&\text{put both in} \\
&= \mathbf{\frac12Fe} &&\text{put F = ke in} \\
&= \frac12ke^2
\end{aligned}$$

It is the **area under** the force–extension graph.

![The triangle under the force–extension line.](images/ela-energy.svg)

## Worked example 6: a catapult
<!-- bite: 2f063005-e58e-4240-a771-ad4b6c62521f -->

**A catapult has $k = 500$ N/m and is pulled back by 0.20 m. How much energy does it store? How fast does it throw a 50 g stone, if all the energy goes into the stone?**

$$\begin{aligned}
W &= \frac12ke^2 &&\text{put the values in} \\
&= \frac12 \times 500 \times 0.20^2 &&\text{work it out} \\
&= \mathbf{10 \text{ J}}
\end{aligned}$$

$$\begin{aligned}
\frac12mv^2 &= W &&\text{multiply both sides by 2, divide by m, and take the root} \\
v &= \sqrt{\frac{2W}{m}} &&\text{put the values in} \\
&= \sqrt{\frac{2 \times 10}{0.050}} &&\text{work it out} \\
&= \mathbf{20 \text{ m/s}}
\end{aligned}$$

![The pulled catapult with 10 J, and the stone at 20 m/s.](images/ela-ex6.svg)

## Common pitfalls
<!-- bite: 8348c1d6-5af5-4407-a602-48f8fabba478 -->

- **Using the whole length for the extension.** $e$ is new length minus old length.
- **Leaving mm² alone.** 1 mm² is $10^{-6}$ m².
- **Using the diameter as the radius.**
- **Thinking that rubber is more elastic than steel because it stretches more.** Elastic means that it goes **back**. Steel has the bigger modulus.
- **Taking the wrong area for shear.** Use the face **along** which the force acts.

## Check your understanding
<!-- bite: 45b12063-29ef-491d-a289-7384c9f7b173 -->

1. <!-- q: mcq id="c3eb693f" -->
   What is the unit of strain?

   - [ ] pascal
   - [ ] newton
   - [ ] metre
   - [x] none

   <details><summary>Answer</summary>

   It is a length divided by a length.

   </details>

2. <!-- q: mcq id="f0a3c61a" -->
   Two wires of the same steel have the same length. One has twice the diameter. With the same load, it stretches

   - [ ] twice as much
   - [ ] half as much
   - [x] a quarter as much
   - [ ] the same

   <details><summary>Answer</summary>

   Twice the diameter is 4 times the area, and $e = \frac{FL}{AE}$.

   </details>

3. <!-- q: mcq id="fb7d7ff6" -->
   Which modulus does water have?

   - [ ] Young's modulus
   - [ ] shear modulus
   - [x] bulk modulus
   - [ ] all three

   <details><summary>Answer</summary>

   You can squeeze water from all sides, but you can't pull it like a wire or lean it like a book.

   </details>

4. <!-- q: gap id="7c502639" answers="elastic;ductile" -->
   Up to its ___ limit a wire goes back to its first length. A material that stretches a lot before it breaks is ___.

   <details><summary>Answer</summary>

   Copper is ductile, so it can be drawn into thin wires.

   </details>

5. <!-- q: open id="68093122" -->
   Which is more elastic in physics, steel or rubber? Explain.

   <details><summary>Answer</summary>

   Steel. It needs a much bigger stress for the same strain, so its Young's modulus is far bigger, and it goes back exactly. Rubber stretches further, but that isn't what "more elastic" means here.

   </details>

## Check your understanding: worked problems
<!-- bite: 04e420f0-3d76-4794-aecf-3c29de797f5b -->

1. <!-- q: exact id="47c102bb" answer="20" -->
   A spring has $k = 500$ N/m. What force stretches it by 4.0 cm, in newtons?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   F &= ke &&\text{put the values in} \\
   &= 500 \times 0.040 &&\text{multiply} \\
   &= \mathbf{20 \text{ N}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="bb09c270" answer="0.75" -->
   A wire is 1.5 m long, and its stress is $5.0 \times 10^7$ Pa. $E = 1.0 \times 10^{11}$ Pa. Find its extension in mm.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   e &= \frac{\sigma L}{E} &&\text{put the values in} \\
   &= \frac{5.0 \times 10^7 \times 1.5}{1.0 \times 10^{11}} &&\text{work it out} \\
   &= 7.5 \times 10^{-4} \text{ m} &&\text{times 1000} \\
   &= \mathbf{0.75 \text{ mm}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="090329f0" answer="3000000" -->
   A shear stress of $6.0 \times 10^4$ Pa gives a shear strain of 0.020. Find $G$ in Pa.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   G &= \frac{\text{shear stress}}{\text{shear strain}} &&\text{put the values in} \\
   &= \frac{6.0 \times 10^4}{0.020} &&\text{divide} \\
   &= \mathbf{3.0 \times 10^6 \text{ Pa}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="de25cda9" answer="2000000000" -->
   An extra pressure of $1.0 \times 10^6$ Pa shrinks a liquid by 0.05% of its volume. Find $K$ in Pa.

   <details><summary>Answer</summary>

   0.05% is $5.0 \times 10^{-4}$.

   $$\begin{aligned}
   K &= \frac{\Delta p}{\Delta V/V} &&\text{put the values in} \\
   &= \frac{1.0 \times 10^6}{5.0 \times 10^{-4}} &&\text{divide} \\
   &= \mathbf{2.0 \times 10^9 \text{ Pa}}
   \end{aligned}$$

   </details>

5. <!-- q: exact id="6b4265bf" answer="0.4" -->
   A spring with $k = 500$ N/m is stretched by 4.0 cm. How much energy does it store, in joules?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   W &= \frac12ke^2 &&\text{put the values in} \\
   &= \frac12 \times 500 \times 0.040^2 &&\text{work it out} \\
   &= \mathbf{0.40 \text{ J}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 7872479d-ff2b-4b24-a26c-56a6ac334f05 -->

1. <!-- card: id="849f88a2" --> State Hooke's law.

   <details><summary>Answer</summary>

   The extension is directly proportional to the force, as long as the elastic limit isn't passed. $F = ke$.

   </details>

2. <!-- card: id="2a7437c0" --> What is tensile stress?

   <details><summary>Answer</summary>

   Force divided by the area of the cross-section, in Pa.

   </details>

3. <!-- card: id="b6fec18e" --> What is tensile strain?

   <details><summary>Answer</summary>

   Extension divided by the first length. No unit.

   </details>

4. <!-- card: id="e1a71d3a" --> Give Young's modulus.

   <details><summary>Answer</summary>

   $E = \frac{\text{stress}}{\text{strain}} = \frac{FL}{Ae}$

   </details>

5. <!-- card: id="31f339d0" --> Give the shear modulus.

   <details><summary>Answer</summary>

   $G = \frac{F/A}{x/h}$: shear stress over shear strain.

   </details>

6. <!-- card: id="cabf2905" --> Give the bulk modulus.

   <details><summary>Answer</summary>

   $K = \frac{\Delta p}{\Delta V/V}$: extra pressure over volume strain.

   </details>

7. <!-- card: id="86d48828" --> What is the yield point?

   <details><summary>Answer</summary>

   The stress at which a material suddenly gives and starts to stretch for good.

   </details>

8. <!-- card: id="f853e896" --> Give the energy in a stretched spring.

   <details><summary>Answer</summary>

   $\frac12Fe = \frac12ke^2$

   </details>

## Before moving on
<!-- bite: ac279c1d-96f7-4070-a39c-d288de303d0c -->

You are done when you can, with the lesson closed:

- [ ] Draw the stress–strain graph and name its five points.
- [ ] Say which of $E$, $G$ and $K$ goes with pulling, leaning and squeezing from all sides.
- [ ] Find the extension of a wire from its load, length, area and $E$.

A solid pushes back when you lean it. A liquid doesn't; it flows away. So how can water hold up a ship of 100 000 tonnes? **Next:** [[physics/09-pressure-and-hydrostatics|Pressure and Hydrostatics]].

## Related
<!-- bite: bd121983-cd1c-42e7-beea-67c3efc7eed0 -->

- [[physics/13-simple-harmonic-motion|Simple Harmonic Motion]]: what a stretched spring does when you let go
- [[continuum-mechanics/14-linear-elasticity|Linear Elasticity]]: the same moduli, in three dimensions

## About this lesson
<!-- bite: b7589a00-23b3-4bff-b838-4fea8f78fba0 -->

**Level:** Foundation. **Covers:** Hooke's law, stress, strain, Young's modulus, the stress–strain graph, shear modulus, bulk modulus, compressibility and strain energy. Values are rounded. Every answer is checked, and every picture drawn, by `scripts/diagrams/physics_102.py`.
