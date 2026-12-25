---
id: 69d1d56b-6053-4452-b762-d1b1b04fa7e7
---

# Units and Dimensions

**Every measurement is a number times a unit, and mixing up two units once cost NASA a spacecraft.**

## Before you start
<!-- bite: c212b92f-a484-4073-ba31-dfd8b91e670c -->

- You can work with powers of ten and negative powers: [[mathematics/01-core/01-numbers/03-indices-and-logarithms/01-indices-and-logarithms|Indices and Logarithms]].

**What you will be able to do after this lesson:**

1. Name the seven base quantities and their units.
2. Read and use prefixes such as *kilo* and *micro*.
3. Change any unit into another without guessing.
4. Find the dimensions of any quantity from its formula.

## What a unit is
<!-- bite: 57f4c109-b109-4028-8b3c-a8691a0aae2a -->

Go to the market and ask for "five rice". Five what? Grains? Bags? The seller waits.

> **A physical quantity is anything that can be measured. A unit is a fixed amount of that quantity, with which we compare all the others.**

So "5 kg" means "five times the mass that everybody calls one kilogram".

$$\text{quantity} = \text{number} \times \text{unit}$$

![A bag of rice on a scale balanced by five one-kilogram blocks.](images/uni-scale.svg)

In 1999 the Mars Climate Orbiter was lost. One team's program gave its answers in an American unit of push, and the other team's program read them as metric. The number was right, and the unit was wrong.

## Space, time and mass
<!-- bite: 7aec4061-b533-4f30-ac5e-219583abcb40 -->

Mechanics needs only three basic ideas:

- **Space** is where things are. We measure it with **length**.
- **Time** is the order in which things happen, and how long they last. We measure it with a clock.
- **Mass** is how much matter a thing has, and how hard it is to speed up.

![A point fixed by three distances x, y and z, with a clock beside it.](images/uni-space.svg)

To say *where* a mosquito is in your room, you need **three** lengths: along, across and up. That is why we say that space has three dimensions. To say *when*, you need one more number.

## The seven base units
<!-- bite: f9614ed9-a2ca-4933-8e36-edf26886ce2a -->

> **A base quantity is one that isn't defined by using other quantities. A derived quantity is made from base quantities by multiplying and dividing.**

The world agreed on one system, the **SI** (from the French for *International System*).

| Base quantity | Unit | Sign |
| :--- | :--- | :-: |
| length | metre | m |
| mass | kilogram | kg |
| time | second | s |
| electric current | ampere | A |
| temperature | kelvin | K |
| amount of substance | mole | mol |
| brightness of light | candela | cd |

The units are now tied to things in nature that never change. A second is 9 192 631 770 swings of the light from a caesium atom. A metre is how far light goes in $\frac{1}{299\,792\,458}$ of a second. Nobody will ask you to count the swings.

## Derived units
<!-- bite: f260ee67-df61-4c52-8228-9f99ed98d4e7 -->

Read the formula, and put the units in.

| Quantity | Formula | Unit | Name |
| :--- | :--- | :--- | :--- |
| speed | distance ÷ time | m/s | |
| acceleration | speed ÷ time | m/s² | |
| force | mass × acceleration | kg m/s² | newton, N |
| energy | force × distance | kg m²/s² | joule, J |
| power | energy ÷ time | kg m²/s³ | watt, W |
| pressure | force ÷ area | kg/(m s²) | pascal, Pa |

![Three base units, kg, m and s, feed into the newton, the joule, the watt and the pascal.](images/uni-tree.svg)

A unit that is named after a person has a capital sign (N for Newton), but the word is written small: *newton*.

## Prefixes: big and small
<!-- bite: 5b6d2c12-0828-4cc0-a706-fa36ce980445 -->

> **A prefix is a word put before a unit to multiply it by a power of ten.**

| Big | Sign | × | Small | Sign | × |
| :--- | :-: | :-: | :--- | :-: | :-: |
| kilo | k | $10^3$ | centi | c | $10^{-2}$ |
| mega | M | $10^6$ | milli | m | $10^{-3}$ |
| giga | G | $10^9$ | micro | µ | $10^{-6}$ |
| tera | T | $10^{12}$ | nano | n | $10^{-9}$ |

![A ladder of powers of ten: an atom, a hair, an ant, a person, a town and the Earth.](images/uni-ladder.svg)

Capital and small letters matter. 1 mW lights a tiny lamp. 1 MW lights a small town.

## Changing units: multiply by one
<!-- bite: 34c4259b-4da0-4ae5-b829-33b4ecf4d749 -->

You may always multiply by 1. Since 1 km = 1000 m, the fraction $\dfrac{1000 \text{ m}}{1 \text{ km}}$ **is** 1.

**The trick:** write the 1 so that the unit you don't want is on the other side of the line. Then it cancels.

![Kilometres on top and kilometres below cross out, and metres are left.](images/uni-one.svg)

## Worked example 1: a car's speed
<!-- bite: 0688d486-96f6-4671-b7e9-c98a05e2f7d3 -->

**Change 90 km/h into m/s.**

$$\begin{aligned}
v &= 90\ \frac{\text{km}}{\text{h}} &&\text{multiply by 1000 m over 1 km} \\
&= 90\ \frac{\text{km}}{\text{h}} \times \frac{1000 \text{ m}}{1 \text{ km}} &&\text{multiply by 1 h over 3600 s} \\
&= 90\ \frac{\text{km}}{\text{h}} \times \frac{1000 \text{ m}}{1 \text{ km}} \times \frac{1 \text{ h}}{3600 \text{ s}} &&\text{cancel km and h} \\
&= \frac{90 \times 1000}{3600}\ \frac{\text{m}}{\text{s}} &&\text{divide} \\
&= \mathbf{25 \text{ m/s}}
\end{aligned}$$

![A car that covers 90 km in an hour covers 25 m in a second.](images/uni-ex1.svg)

Quick rule: **km/h ÷ 3.6 = m/s**.

## Worked example 2: squares and cubes
<!-- bite: 2bc230c8-0d2b-4344-b395-3e511bcda60b -->

**Aluminium has a density of 2.7 g/cm³. Change it into kg/m³.**

Here is the trap: 1 m = 100 cm, but 1 m³ is $100 \times 100 \times 100 = 10^6$ cm³. The prefix is cubed too.

$$\begin{aligned}
\rho &= 2.7\ \frac{\text{g}}{\text{cm}^3} &&\text{multiply by 1 kg over 1000 g} \\
&= 2.7\ \frac{\text{g}}{\text{cm}^3} \times \frac{1 \text{ kg}}{10^3 \text{ g}} &&\text{multiply by 10⁶ cm³ over 1 m³} \\
&= 2.7\ \frac{\text{g}}{\text{cm}^3} \times \frac{1 \text{ kg}}{10^3 \text{ g}} \times \frac{10^6 \text{ cm}^3}{1 \text{ m}^3} &&\text{cancel, and take the powers together} \\
&= 2.7 \times 10^3\ \frac{\text{kg}}{\text{m}^3} &&\text{multiply out} \\
&= \mathbf{2700 \text{ kg/m}^3}
\end{aligned}$$

![A cube with sides of one metre holds a hundred small cubes along each edge.](images/uni-ex2.svg)

## What dimensions are
<!-- bite: 3715134d-b0ea-4c0f-8c06-3045cb052066 -->

A length can be in metres, feet or footsteps. The unit changes, but it is still a **length**.

> **The dimensions of a quantity show which base quantities it is made from, and to what powers.**

Use three letters: **M** for mass, **L** for length, **T** for time. Square brackets mean "the dimensions of":

$$[\text{speed}] = \frac{\text{L}}{\text{T}} = \text{LT}^{-1}$$

Say it: "The dimensions of speed are L, T to the minus one."

![Metres, feet and footsteps are different units that share one dimension, L.](images/uni-dim.svg)

The unit tells you **how it was measured**. The dimensions tell you **what kind of thing it is**.

## Worked example 3: force, energy, pressure
<!-- bite: ea507c14-9cbf-4218-880a-b487ddd02595 -->

**Find the dimensions of force, energy and pressure.**

$$\begin{aligned}
[F] &= [m] \times [a] &&\text{put the dimensions in} \\
&= \text{M} \times \text{LT}^{-2} &&\text{write them together} \\
&= \mathbf{MLT^{-2}}
\end{aligned}$$

$$\begin{aligned}
[E] &= [F] \times [d] &&\text{put the dimensions in} \\
&= \text{MLT}^{-2} \times \text{L} &&\text{add the powers of L} \\
&= \mathbf{ML^2T^{-2}}
\end{aligned}$$

$$\begin{aligned}
[p] &= \frac{[F]}{[A]} &&\text{put the dimensions in} \\
&= \frac{\text{MLT}^{-2}}{\text{L}^2} &&\text{subtract the powers of L} \\
&= \mathbf{ML^{-1}T^{-2}}
\end{aligned}$$

![Blocks labelled M, L and T stacked for force, energy and pressure.](images/uni-ex3.svg)

## Worked example 4: a constant with dimensions
<!-- bite: 3adce87c-4100-40cc-905a-05f97d31ed4e -->

**Two masses attract with $F = \dfrac{Gm_1m_2}{r^2}$. Find the dimensions and the SI unit of $G$.**

$$\begin{aligned}
F &= \frac{Gm_1m_2}{r^2} &&\text{make G the subject} \\
G &= \frac{Fr^2}{m_1m_2} &&\text{put the dimensions in} \\
[G] &= \frac{\text{MLT}^{-2} \times \text{L}^2}{\text{M}^2} &&\text{add and subtract the powers} \\
&= \mathbf{M^{-1}L^3T^{-2}}
\end{aligned}$$

The unit follows letter by letter: **m³/(kg s²)**.

![The dimensions of G as blocks: L three times on top, M once and T twice below.](images/uni-ex4.svg)

## Quantities with no dimensions
<!-- bite: bedcdbf7-6ce1-4dd8-bb65-0224900eb694 -->

Divide a length by a length, and L cancels. The answer is a **pure number**.

> **A dimensionless quantity is one whose dimensions all cancel, so it has no M, L or T.**

- An **angle** in radians: arc ÷ radius.
- A **coefficient of friction**: force ÷ force.
- Numbers such as 2 and $\pi$.

![An angle as an arc divided by a radius: both are lengths, so L cancels.](images/uni-angle.svg)

## Same dimensions, different things
<!-- bite: 6dbd045a-f320-4e1a-960f-1f7ea5dd1495 -->

A moment (force × distance) and an energy (force × distance) are both ML²T⁻². They are **not** the same thing: in a moment the distance is **across** the force, and in work it is **along** it. That is why a moment is given in N m, and never in joules.

Dimensions are like a surname. Two people can share one.

![A spanner where the distance is across the force, and a pushed box where it is along the force.](images/uni-same.svg)

## Common pitfalls
<!-- bite: f4899204-acdf-4d54-88dc-07989e50990d -->

- **Cubing the number but not the prefix.** 1 m³ is a million cm³, not a hundred.
- **Mass and weight.** Mass is in kg, and weight is a force in N.
- **Kilogram is already a base unit.** Don't change it to grams in a formula.
- **M, m and m.** M is the dimension of mass, *m* a mass, and m a metre. Look at the company they keep.

## Check your understanding
<!-- bite: 11222b73-1f05-4fd3-9b82-8d728842b234 -->

1. <!-- q: mcq id="66ed8330" -->
   Which is a base unit of the SI?

   - [ ] newton
   - [x] ampere
   - [ ] joule
   - [ ] litre

   <details><summary>Answer</summary>

   The ampere is one of the seven. The newton and the joule are built from kg, m and s.

   </details>

2. <!-- q: mcq id="f9dc099b" -->
   What are the dimensions of acceleration?

   - [ ] LT⁻¹
   - [x] LT⁻²
   - [ ] MLT⁻²
   - [ ] L²T⁻²

   <details><summary>Answer</summary>

   A speed, LT⁻¹, divided by a time, T.

   </details>

3. <!-- q: mcq id="4ccc3106" -->
   Which pair has the same dimensions?

   - [ ] force and energy
   - [ ] power and pressure
   - [x] a moment and work
   - [ ] speed and acceleration

   <details><summary>Answer</summary>

   Both are force × distance: ML²T⁻².

   </details>

4. <!-- q: gap id="5c388971" answers="0.35;4500000|4 500 000|4.5e6" -->
   350 mm is ___ m. 4.5 MW is ___ W.

   <details><summary>Answer</summary>

   $350 \times 10^{-3} = 0.35$ and $4.5 \times 10^6 = 4\,500\,000$.

   </details>

5. <!-- q: open id="bbea0e82" -->
   Why has an angle in radians no dimensions?

   <details><summary>Answer</summary>

   It is an arc divided by a radius, which is a length divided by a length. L cancels.

   </details>

## Check your understanding: worked problems
<!-- bite: 79ea2d37-73e9-4b9d-a327-5e46f331dc93 -->

1. <!-- q: open id="e8d0d000" -->
   Change 15 m/s into km/h.

   <details><summary>Answer</summary>

   $15 \times \dfrac{3600}{1000} = \mathbf{54}$ km/h.

   </details>

2. <!-- q: open id="07cafd87" -->
   A tank has a volume of 2.5 m³. How many litres is that? (1 litre = 1000 cm³.)

   <details><summary>Answer</summary>

   1 m³ is $10^6$ cm³, which is $\frac{10^6}{10^3} = 1000$ litres.

   So the tank holds $2.5 \times 1000 = \mathbf{2500}$ litres.

   </details>

3. <!-- q: open id="f48ae796" -->
   Find the dimensions of power, and check them with the watt, kg m²/s³.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   [P] &= \frac{[E]}{[t]} &&\text{put the dimensions in} \\
   &= \frac{\text{ML}^2\text{T}^{-2}}{\text{T}} &&\text{subtract the powers of T} \\
   &= \mathbf{ML^2T^{-3}}
   \end{aligned}$$

   kg, m², s⁻³: they match.

   </details>

4. <!-- q: open id="cb8047c4" -->
   For a spring, $F = kx$, where $x$ is a length. Find the dimensions and the SI unit of $k$.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   F &= kx &&\text{make k the subject} \\
   k &= \frac{F}{x} &&\text{put the dimensions in} \\
   [k] &= \frac{\text{MLT}^{-2}}{\text{L}} &&\text{cancel L} \\
   &= \mathbf{MT^{-2}}
   \end{aligned}$$

   The unit is N/m, which is the same as kg/s².

   </details>

5. <!-- q: open id="2d403369" -->
   A sheet of steel has an area of 400 cm². What is that in m²?

   <details><summary>Answer</summary>

   1 m² is $100 \times 100 = 10^4$ cm². So the area is $\dfrac{400}{10^4} = \mathbf{0.04}$ m².

   </details>

## Flashcards
<!-- bite: 85e34ef5-0880-48b7-8480-ac93e87a0472 -->

1. <!-- card: id="299354ab" --> Define a unit.

   <details><summary>Answer</summary>

   A fixed amount of a quantity, with which we compare all the others.

   </details>

2. <!-- card: id="5ae46af6" --> Name the seven SI base units.

   <details><summary>Answer</summary>

   Metre, kilogram, second, ampere, kelvin, mole, candela.

   </details>

3. <!-- card: id="ea257610" --> What are the dimensions of a quantity?

   <details><summary>Answer</summary>

   The base quantities it is made from, and their powers.

   </details>

4. <!-- card: id="cfaa1a17" --> Give the dimensions of force.

   <details><summary>Answer</summary>

   MLT⁻².

   </details>

5. <!-- card: id="5993a09d" --> Give the dimensions of energy.

   <details><summary>Answer</summary>

   ML²T⁻².

   </details>

6. <!-- card: id="18be32ec" --> How do you change km/h into m/s?

   <details><summary>Answer</summary>

   Divide by 3.6.

   </details>

7. <!-- card: id="50372fc4" --> How many cm³ are in 1 m³?

   <details><summary>Answer</summary>

   A million, $10^6$.

   </details>

8. <!-- card: id="cecefc90" --> What is a dimensionless quantity?

   <details><summary>Answer</summary>

   One whose dimensions all cancel, such as an angle in radians.

   </details>

## Before moving on
<!-- bite: 9e61bdc1-d723-411e-a685-378e699ae9c3 -->

You are done when you can, with the lesson closed:

- [ ] Name the base units of mechanics.
- [ ] Change a density from g/cm³ into kg/m³.
- [ ] Find the dimensions of any quantity from its formula.

Dimensions look like book-keeping. In fact they can catch a wrong formula in ten seconds, and even find a right one. **Next:** [[physics/02-dimensional-analysis|Dimensional Analysis]].

## Related
<!-- bite: ab853f7b-b177-4269-86cf-25e37e3940d5 -->

- [[english-writing/11-capitals-numbers-and-abbreviations|Capitals, Numbers and Abbreviations]]: how to write units in a report

## About this lesson
<!-- bite: 76ea8827-bb04-4652-8d5c-e26dd7468d57 -->

**Level:** Foundation. **Covers:** space, time and mass, SI base and derived units, prefixes, changing units, and dimensions. Every answer is checked, and every picture drawn, by `scripts/diagrams/physics_101.py`.
