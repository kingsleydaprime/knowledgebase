---
id: e6902921-055d-494b-9f08-945705bdff68
---

# Simple Anisotropic Materials

**An anisotropic material has different properties in different directions, as wood does along and across its grain.**

## Before you start
<!-- bite: aa555d50-51ce-55cd-8cd1-a9e66caadbe1 -->

You should have worked through [[continuum-mechanics/14-linear-elasticity|14 — Linear Elasticity]] and [[continuum-mechanics/22-simplifying-by-symmetry|22 — Simplifying by Symmetry]]. You need Hooke's law, Poisson's ratio, sines and cosines.

After this lesson you will be able to:

1. say how many constants a material needs from its symmetry;
2. find the strains of a fibre sheet pulled along or across its fibres;
3. work out the stiffness of a composite from its fibre and its plastic;
4. find the stiffness at an angle to the fibres;
5. say why sheets are stacked at different angles.

## What an anisotropic material is
<!-- bite: 0f0bcd78-9f93-56d3-a9e3-4638d5985da9 -->

Every material so far had one $E$. Which $E$ would you use for a plank? You'd have to ask, "Pulled which way?"

> **An anisotropic material is one whose properties at a point depend on direction. A material with the same properties in every direction is isotropic.**

Don't mix this up with **homogeneous**, which means the same at every **place**. Plywood of one kind all over is homogeneous and still anisotropic.

## Think of it like this
<!-- bite: 8e9ace39-b05f-5c56-a2ad-a4665715df39 -->

You are splitting firewood. Bring the axe down along the grain and it opens in one blow. Turn the log and hit across the grain, and you only make a mark.

![A piece of wood struck by an axe in two ways. Along the grain it splits at once. Across the grain the axe only makes a mark. The wood is the same; the direction is not](images/ce-wood.svg)

Where it stops matching: this shows strength. Here we mostly deal with stiffness, though both depend on direction, and for the same reason.

## Symmetry decides how many numbers you need
<!-- bite: e6b6a3a5-5445-5717-ad24-2b9dc4129d96 -->

Hooke's law in full is $\sigma_{ij} = C_{ijkl}\,\varepsilon_{kl}$. With no symmetry at all it needs 21 separate constants. Each symmetry of the inner structure ties some of them together or makes them zero:

| Kind | Symmetry | Constants | Examples |
|---|---|---|---|
| **Triclinic** | none | 21 | some crystals |
| **Orthotropic** | three mirror planes at right angles | 9 | wood, woven cloth in plastic |
| **Transversely isotropic** | the same in every direction round one axis | 5 | plastic with fibres one way, bone (nearly) |
| **Isotropic** | the same in every direction | 2 | most cast or annealed metals, glass |

This is symmetry of **constitution**, from lesson 22, put to work. For a **thin sheet** it gets easier still: orthotropic needs only 4 numbers, $E_1$, $E_2$, $\nu_{12}$ and $G_{12}$.

## Hooke's law for a thin sheet
<!-- bite: bc320b78-f992-535a-aa9c-63e0bb028eac -->

Lay axis 1 along the fibres and axis 2 across them. For stresses in the plane of the sheet:

$$\varepsilon_1 = \frac{\sigma_1}{E_1} - \frac{\nu_{12}}{E_1}\,\sigma_2 \qquad\quad \varepsilon_2 = \frac{\sigma_2}{E_2} - \frac{\nu_{12}}{E_1}\,\sigma_1 \qquad\quad \gamma_{12} = \frac{\tau_{12}}{G_{12}}$$

Compare it with the isotropic law. There are two changes:

1. **Two stiffnesses** instead of one.
2. **$G_{12}$ stands alone.** For an isotropic material $G = \dfrac{E}{2(1+\nu)}$. Here you must measure it.

There are two Poisson's ratios. $\nu_{12}$ says how much the sheet shrinks along 2 when you pull along 1. The other one is not free: the stiffness table has to be symmetric, so

$$\frac{\nu_{21}}{E_2} = \frac{\nu_{12}}{E_1}$$

## Worked example 1: along and across
<!-- bite: 98721f0f-1010-5d30-bb41-7760ae6fb6d5 -->

**What we know:** a sheet of carbon fibre in plastic has $E_1 = 140\,000$ MPa, $E_2 = 10\,000$ MPa and $\nu_{12} = 0.3$. Pull it (a) along the fibres with 280 MPa, then (b) across them with 20 MPa.

**What we want:** $\varepsilon_1,\ \varepsilon_2 = ?$

1. **(a) Along.** Here $\sigma_2 = 0$:

$$\begin{aligned}
\varepsilon_1 &= \dfrac{\sigma_1}{E_1} &&\text{put the values in} \\
\varepsilon_1 &= \dfrac{280}{140\,000} &&\text{divide} \\
\varepsilon_1 &= \mathbf{0.002}
\end{aligned}$$

It shrinks sideways:

$$\begin{aligned}
\varepsilon_2 &= -\nu_{12}\,\varepsilon_1 &&\text{put the values in} \\
\varepsilon_2 &= -0.3 \times 0.002 &&\text{multiply} \\
\varepsilon_2 &= \mathbf{-0.0006}
\end{aligned}$$

2. **(b) Across.** Here $\sigma_1 = 0$:

$$\begin{aligned}
\varepsilon_2 &= \dfrac{\sigma_2}{E_2} &&\text{put the values in} \\
\varepsilon_2 &= \dfrac{20}{10\,000} &&\text{divide} \\
\varepsilon_2 &= \mathbf{0.002}
\end{aligned}$$

The same stretch, with 14 times less stress.

![A sheet of carbon fibre pulled in two directions. Along the fibres it takes 280 MPa to stretch it by 0.002. Across them 20 MPa is enough. That is 14 times easier](images/ce-lamina.svg)

## Worked example 2: the other Poisson's ratio
<!-- bite: 8b2b04c3-269b-50e3-91fd-2aed1f1beaa0 -->

**What we know:** the same sheet. Pull it across the fibres. How much does it shrink along them?

**What we want:** $\nu_{21} = ?$

$$\begin{aligned}
\dfrac{\nu_{21}}{E_2} &= \dfrac{\nu_{12}}{E_1} &&\text{multiply both sides by $E_2$} \\
\nu_{21} &= \dfrac{\nu_{12}\,E_2}{E_1} &&\text{put the values in} \\
\nu_{21} &= \dfrac{0.3 \times 10\,000}{140\,000} &&\text{multiply} \\
\nu_{21} &= \dfrac{3000}{140\,000} &&\text{divide} \\
\nu_{21} &= \mathbf{0.021}
\end{aligned}$$

Almost nothing. The stiff fibres won't let the sheet get shorter along them.

## Where the numbers come from: mixing
<!-- bite: 6682333e-8192-5153-90eb-88840bca9162 -->

A composite is a strong fibre in a soft plastic, the **matrix**. Let $f$ be the share of the volume that is fibre. You can estimate both stiffnesses from the two parts.

**Along the fibres** both parts stretch by the same amount and share the load, like two springs side by side:

$$E_1 = f\,E_f + (1-f)\,E_m$$

**Across them** both carry the same stress and share the stretch, like two springs end to end:

$$\frac{1}{E_2} = \frac{f}{E_f} + \frac{1-f}{E_m}$$

These are the **rules of mixtures**. The first is good to a few per cent. The second is rough and often a bit low.

## Worked example 3: carbon in plastic
<!-- bite: 4cdd899b-307b-599f-8ae4-dd11864945c5 -->

**What we know:** the fibre has $E_f = 230$ GPa, the plastic $E_m = 3.5$ GPa, and $f = 0.6$.

**What we want:** $E_1,\ E_2 = ?$

1. **Along:**

$$\begin{aligned}
E_1 &= f\,E_f + (1-f)\,E_m &&\text{put the values in} \\
E_1 &= 0.6 \times 230 + (1 - 0.6) \times 3.5 &&\text{subtract} \\
E_1 &= 0.6 \times 230 + 0.4 \times 3.5 &&\text{multiply the first pair} \\
E_1 &= 138 + 0.4 \times 3.5 &&\text{multiply} \\
E_1 &= 138 + 1.4 &&\text{add} \\
E_1 &= \mathbf{139.4} \text{ GPa}
\end{aligned}$$

2. **Across:**

$$\begin{aligned}
\dfrac{1}{E_2} &= \dfrac{f}{E_f} + \dfrac{1-f}{E_m} &&\text{put the values in} \\
\dfrac{1}{E_2} &= \dfrac{0.6}{230} + \dfrac{1 - 0.6}{3.5} &&\text{subtract} \\
\dfrac{1}{E_2} &= \dfrac{0.6}{230} + \dfrac{0.4}{3.5} &&\text{divide the first} \\
\dfrac{1}{E_2} &= 0.00261 + \dfrac{0.4}{3.5} &&\text{divide} \\
\dfrac{1}{E_2} &= 0.00261 + 0.11429 &&\text{add} \\
\dfrac{1}{E_2} &= 0.1169 &&\text{turn both sides over} \\
E_2 &= \mathbf{8.55} \text{ GPa}
\end{aligned}$$

The fibre decides the first number and the plastic decides the second.

![Stiffness of a carbon and plastic sheet against how much of it is fibre. Along the fibres it climbs in a straight line and is 139 GPa at 60 % fibre. Across them it stays low, 8.6 GPa at 60 %, because the soft plastic does the stretching](images/ce-mixture.svg)

## Pulling at an angle
<!-- bite: b377f32a-f381-537b-8e56-31690980ec49 -->

What if the pull is at an angle $\theta$ to the fibres? Turn the stress into the fibre axes, use the law there, and turn the strain back. With $c = \cos\theta$ and $s = \sin\theta$, the stiffness along the pull is:

$$\frac{1}{E_\theta} = \frac{c^4}{E_1} + \frac{s^4}{E_2} + \left(\frac{1}{G_{12}} - \frac{2\nu_{12}}{E_1}\right)c^2s^2$$

At $\theta = 0$ this is $E_1$ and at 90° it is $E_2$. Something else happens in between: the sheet also **shears**. Pull it at an angle and the square turns into a slanted shape. Isotropic materials never do that.

## Worked example 4: 45° to the fibres
<!-- bite: 181fe6af-aeed-5924-82cf-12619624911a -->

**What we know:** $E_1 = 140$, $E_2 = 10$ and $G_{12} = 5$ GPa, $\nu_{12} = 0.3$. At 45°, $c^2 = s^2 = 0.5$, so $c^4$, $s^4$ and $c^2s^2$ are all $0.25$.

**What we want:** $E_{45} = ?$

1. **The bracket:**

$$\begin{aligned}
B &= \dfrac{1}{G_{12}} - \dfrac{2\nu_{12}}{E_1} &&\text{put the values in} \\
B &= \dfrac{1}{5} - \dfrac{2 \times 0.3}{140} &&\text{multiply} \\
B &= \dfrac{1}{5} - \dfrac{0.6}{140} &&\text{divide the first} \\
B &= 0.2 - \dfrac{0.6}{140} &&\text{divide} \\
B &= 0.2 - 0.0043 &&\text{subtract} \\
B &= 0.1957
\end{aligned}$$

2. **The stiffness.** Every term has $0.25$ in it, so take it out:

$$\begin{aligned}
\dfrac{1}{E_{45}} &= 0.25\left(\dfrac{1}{E_1} + \dfrac{1}{E_2} + B\right) &&\text{put the values in} \\
\dfrac{1}{E_{45}} &= 0.25\left(\dfrac{1}{140} + \dfrac{1}{10} + 0.1957\right) &&\text{divide the first} \\
\dfrac{1}{E_{45}} &= 0.25\left(0.0071 + \dfrac{1}{10} + 0.1957\right) &&\text{divide} \\
\dfrac{1}{E_{45}} &= 0.25\,(0.0071 + 0.1 + 0.1957) &&\text{add the first two} \\
\dfrac{1}{E_{45}} &= 0.25\,(0.1071 + 0.1957) &&\text{add} \\
\dfrac{1}{E_{45}} &= 0.25 \times 0.3028 &&\text{multiply} \\
\dfrac{1}{E_{45}} &= 0.0757 &&\text{turn both sides over} \\
E_{45} &= \mathbf{13.2} \text{ GPa}
\end{aligned}$$

![Stiffness of a carbon fibre sheet against the angle between the pull and the fibres. It is 140 GPa at 0°, 80 GPa at only 10°, 13 GPa at 45° and 10 GPa at 90°](images/ce-off-axis.svg)

Halfway round, almost all the stiffness is gone. Even 10° off loses more than two fifths of it, so fibres must be laid carefully.

## Stacking sheets
<!-- bite: d9494602-ce40-5119-93fd-cfb000acd9c6 -->

One sheet is wonderful in one direction and poor in the others. So people stack them at different angles: a **laminate**. Plywood has done it for centuries.

Two sheets at 0° and 90° share the load. Along either direction, half the thickness is stiff and half is not:

$$E \approx \frac{E_1 + E_2}{2} = \frac{140 + 10}{2} = 75 \text{ GPa}$$

![Four thin sheets stacked with the fibres turned by 90° each time, as in plywood. One sheet alone is stiff in one direction only. The stack is about 75 GPa both ways](images/ce-plywood.svg)

Three rules of the trade:

1. **Add sheets at ±45°** if the part must carry shear, as an aeroplane wing does. A 0°/90° stack is weak in shear.
2. **Keep the stack even about its middle.** If not, it curls as it cools from the oven.
3. **Watch the edges.** Neighbouring sheets want to shrink by different amounts, so they can peel apart: **delamination**.

## Strength depends on direction too
<!-- bite: ef2b5260-903b-53e2-a0d4-d67cea7a34f0 -->

Von Mises has one yield stress, so it can't be right here. A fibre sheet needs five: pulled and squeezed along the fibres, pulled and squeezed across them, and sheared.

1. **Maximum stress rule:** turn the stress into the fibre axes and compare each part with its own limit. It also tells you **how** it fails: fibres break, or the plastic cracks.
2. **Tsai–Hill rule:** one formula, like von Mises, that mixes them. With $X$, $Y$ and $S$ the strengths along, across and in shear, it fails when

$$\frac{\sigma_1^2}{X^2} - \frac{\sigma_1\sigma_2}{X^2} + \frac{\sigma_2^2}{Y^2} + \frac{\tau_{12}^2}{S^2} \ge 1$$

For a typical carbon sheet $X$ is about 1500 MPa and $Y$ about 40. A small pull across the fibres can break what a huge pull along them can't.

## Direction on one page
<!-- bite: a5c59f3b-cdb4-5b2e-ac04-8552511a8ff4 -->

1. **Is it anisotropic?** Think of how it was made: grown, woven, rolled, drawn, printed in layers.
2. **Find the axes** of the material and mark them on the part.
3. **Count the constants** from the symmetry: 21, 9, 5 or 2. Thin sheet: 4.
4. **Turn the stress into the material's axes**, use the law, then turn back.
5. **Check strength in those axes** as well.
6. **Model with symmetry only if the material allows it.** Fibres at 30° spoil a mirror line.

## Common pitfalls
<!-- bite: 7ea47522-d23e-50b7-a3b7-163245d3fee1 -->

1. **Using the isotropic formula for $G$.** $G_{12}$ has to be measured on its own.
2. **Taking $\nu_{21}$ to be the same as $\nu_{12}$.** They differ by the ratio of the stiffnesses.
3. **Quoting one stiffness for a composite** without saying in which direction.
4. **Checking it with von Mises.** Compare stresses in the fibre axes with their own strengths.

## Check your understanding
<!-- bite: 6236d2b7-0790-55ef-90d5-a502fe325b34 -->

1. <!-- q: exact id="76ba24da-b929-5299-b782-cf5112e0af05" answer="0.002" -->
   A sheet of glass fibre has a stiffness of 40 000 MPa along its fibres. What strain does a pull of 80 MPa along them give?

   <details><summary>Answer</summary>

   **What we want:** $\varepsilon_1 = ?$

   $$\begin{aligned}
   \varepsilon_1 &= \dfrac{\sigma_1}{E_1} &&\text{put the values in} \\
   \varepsilon_1 &= \dfrac{80}{40\,000} &&\text{divide} \\
   \varepsilon_1 &= 0.002
   \end{aligned}$$

   </details>

2. <!-- q: exact id="3eb6740d-7253-5c5d-b619-daf8e0ed1d5d" answer="0.06" -->
   The same sheet has $E_2 = 8000$ MPa and $\nu_{12} = 0.3$. What is $\nu_{21}$?

   <details><summary>Answer</summary>

   **What we want:** $\nu_{21} = ?$

   $$\begin{aligned}
   \nu_{21} &= \dfrac{\nu_{12}\,E_2}{E_1} &&\text{put the values in} \\
   \nu_{21} &= \dfrac{0.3 \times 8000}{40\,000} &&\text{multiply} \\
   \nu_{21} &= \dfrac{2400}{40\,000} &&\text{divide} \\
   \nu_{21} &= 0.06
   \end{aligned}$$

   </details>

3. <!-- q: exact id="04d8dbeb-a0db-5749-b9b4-4a63dd174d9e" answer="36.5" -->
   A composite is half glass fibre (70 GPa) and half plastic (3 GPa). Estimate its stiffness along the fibres, in GPa.

   <details><summary>Answer</summary>

   **What we want:** $E_1 = ?$

   $$\begin{aligned}
   E_1 &= f\,E_f + (1-f)\,E_m &&\text{put the values in} \\
   E_1 &= 0.5 \times 70 + (1 - 0.5) \times 3 &&\text{subtract} \\
   E_1 &= 0.5 \times 70 + 0.5 \times 3 &&\text{multiply the first pair} \\
   E_1 &= 35 + 0.5 \times 3 &&\text{multiply} \\
   E_1 &= 35 + 1.5 &&\text{add} \\
   E_1 &= 36.5 \text{ GPa}
   \end{aligned}$$

   </details>

4. <!-- q: mcq id="06021cde-ab35-5aa2-b099-41351a54280d" -->
   How many elastic constants does an orthotropic material need in three dimensions?

   - [ ] 2
   - [ ] 5
   - [x] 9
   - [ ] 21

   <details><summary>Answer</summary>

   Three mirror planes at right angles leave 9: three stiffnesses, three Poisson's ratios and three shear stiffnesses.

   </details>

5. <!-- q: mcq id="01682038-7c29-5a8b-a7df-3c20f4b89293" -->
   A composite must be stiffer **across** its fibres. Which change helps most?

   - [ ] a stiffer fibre
   - [x] a stiffer plastic
   - [ ] longer fibres
   - [ ] a thicker sheet

   <details><summary>Answer</summary>

   Across the fibres the soft plastic does nearly all the stretching, so its stiffness decides the result. A stiffer fibre changes almost nothing there.

   </details>

6. <!-- q: open id="b2330652-0b92-5bc4-93d0-fcd350c22909" -->
   A sheet with all its fibres one way is pulled at 30° to them. Name two things it does that a steel sheet would not.

   <details><summary>Answer</summary>

   Its stiffness is much lower than along the fibres, because it depends on the angle. It also shears: a square drawn on it turns into a slanted shape, though the load is a plain pull. A steel sheet has the same stiffness at any angle and stays square.

   </details>

## Before moving on
<!-- bite: b5cac884-ebd9-5450-aa57-6a0713701248 -->

That is the last lesson of the course. You can describe how a body moves, balance what acts on it, choose a law for its material, and say how far to trust the answer. To test yourself, go to the [[continuum-mechanics/ssg-431-question-bank|SSG 431 question bank]]; to use it on something real, pick a task from [[continuum-mechanics/projects|Projects]].

## Related
<!-- bite: d9a1f2c0-1363-56b8-b658-a52ac10049de -->

- [[continuum-mechanics/13-constitutive-models|Constitutive Models]] — the table of symmetries
- [[continuum-mechanics/02-index-notation-and-tensors-3|Index Notation and Tensors 3]] — how components change when axes turn
- [[continuum-mechanics/18-failure-and-yield|Failure and Yield]] — strength when direction doesn't matter
- [[continuum-mechanics/index|Continuum mechanics map]]

## About this lesson
<!-- bite: cdf8911e-8864-4fd7-96eb-15a046833c7c -->

**Level:** Advanced. **Covers:** material symmetry, orthotropic sheets, rules of mixtures, stiffness at an angle, laminates and strength.
