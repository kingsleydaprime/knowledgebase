---
id: fe3300f6-1fcd-4c72-91ed-c2e240ac7736
---

# Heat and Temperature

**Temperature says how hot a body is, and heat is the energy that moves because one body is hotter than another.**

## Before you start
<!-- bite: 36942857-a536-4d86-8a93-c28cffffa857 -->

- You can rearrange a simple formula: [[physics/01-units-and-dimensions|Units and Dimensions]].
- You know that energy is measured in joules (J).

**What you will be able to do after this lesson:**

1. Tell heat and temperature apart.
2. Change between Celsius, Kelvin and Fahrenheit.
3. Turn the reading of any thermometer into a temperature.
4. Find the heat that warms a body, melts it or boils it.

## What temperature is
<!-- bite: 9c5d0a83-4a52-4615-a41e-bcb3c497517b -->

A spark from a welder's torch lands on your arm. Its temperature is above 1000 °C, yet you hardly feel it. A cup of tea at 80 °C over the same arm sends you to the clinic. The spark is much **hotter**, but the tea carries much more **heat**.

> **The temperature of a body is its degree of hotness, and it decides which way heat flows.**

> **Heat is energy that flows from a hotter body to a colder one because of the difference in their temperatures.**

A body doesn't "have" heat, the way you don't "have" rain. Heat is energy **on the move**. What the body has inside is **internal energy**: the energy of its moving, jiggling molecules.

![A tiny spark at 1000 degrees with little energy, and a cup of tea at 80 degrees with a lot.](images/heat-spark.svg)

## When does heat stop flowing?
<!-- bite: b45fef50-9af3-44fc-9972-146d05213e43 -->

Put a hot spoon in cold water. Heat leaves the spoon and enters the water. The spoon cools, the water warms, and then nothing changes any more.

> **Two bodies are in thermal equilibrium when they have the same temperature, so that no heat flows from one to the other.**

*Equilibrium* just means balance. This is how every thermometer works: you wait until it has the same temperature as you, and then you read **it**.

![Heat flows from a hot block to a cold block until both have the same temperature.](images/heat-balance.svg)

## How a thermometer measures
<!-- bite: b0384eda-89d7-4777-afeb-5e668655a07a -->

You can't see hotness. So a thermometer uses something that you **can** see or measure, and that changes steadily with temperature.

> **A thermometric property is a property of a substance that changes in a regular way with temperature.**

| Thermometer | What changes |
| --- | --- |
| Liquid in glass | the length of the liquid column |
| Gas | the pressure of a gas in a closed bottle |
| Resistance | the electrical resistance of a platinum wire |
| Thermocouple | the voltage between two joined metals |

![Four thermometers and the property that each one uses.](images/heat-meters.svg)

## Fixed points
<!-- bite: d4ca511e-891b-416e-9e15-fee66d5535f9 -->

A thermometer with no numbers is only a decoration. To mark it, we need temperatures that are the same everywhere.

> **A fixed point is a temperature at which something always happens under the same conditions, such as the melting of ice.**

1. The **ice point**: pure ice melts at normal air pressure. We call it 0 °C.
2. The **steam point**: pure water boils at normal air pressure. We call it 100 °C.

The gap between the two is the **fundamental interval**. On the Celsius scale it is cut into 100 equal degrees.

![A thermometer in melting ice and the same one in steam, with the gap cut into 100 parts.](images/heat-fixed.svg)

## The three scales
<!-- bite: b8019bfe-5175-4c91-a636-31467be5fc8b -->

1. **Celsius** (°C): ice point 0, steam point 100.
2. **Fahrenheit** (°F): ice point 32, steam point 212. The gap is 180 degrees.
3. **Kelvin** (K): starts at **absolute zero**, the lowest temperature there can be, which is −273 °C. Its degrees are as big as Celsius degrees.

$$T = \theta + 273$$

$$F = \frac95\,\theta + 32$$

- $\theta$ ("theta") is the temperature in °C.
- $T$ is the temperature in kelvin, and $F$ is the temperature in °F.

The more exact number is 273.15, but 273 is enough for our work. We write "300 K", with no degree sign.

![The three scales side by side, from absolute zero to the steam point.](images/heat-scales.svg)

## Worked example 1: a healthy body
<!-- bite: 9fd76f4e-a5b0-4cfb-8aee-a6202b254345 -->

**Your body is at 37 °C. Write this in kelvin and in degrees Fahrenheit.**

$$\begin{aligned}
T &= \theta + 273 &&\text{put θ in} \\
&= 37 + 273 &&\text{add} \\
&= \mathbf{310 \text{ K}}
\end{aligned}$$

$$\begin{aligned}
F &= \frac95\,\theta + 32 &&\text{put θ in} \\
&= \frac95 \times 37 + 32 &&\text{multiply} \\
&= 66.6 + 32 &&\text{add} \\
&= \mathbf{98.6 °F}
\end{aligned}$$

![37 °C, 310 K and 98.6 °F at the same height on the three scales.](images/heat-ex1.svg)

## Worked example 2: a fever
<!-- bite: 04491743-1864-4f08-9f5f-cd982f3a822c -->

**An old thermometer reads 100.4 °F. What is this in °C?**

Known: $F = 100.4$. Unknown: $\theta = {?}$

$$\begin{aligned}
F &= \frac95\,\theta + 32 &&\text{take 32 from both sides} \\
F - 32 &= \frac95\,\theta &&\text{multiply both sides by 5/9} \\
\theta &= \frac59(F - 32) &&\text{put F in} \\
&= \frac59(100.4 - 32) &&\text{subtract} \\
&= \frac59 \times 68.4 &&\text{multiply} \\
&= \mathbf{38 °C}
\end{aligned}$$

That is a small fever. Take the 32 away **first**, and then multiply.

![Take away 32, then multiply by five ninths.](images/heat-ex2.svg)

## Any thermometer at all
<!-- bite: 346c1503-6545-448c-89f5-7059ee365379 -->

Suppose that the property is $X$. It is $X_0$ at the ice point, $X_{100}$ at the steam point, and $X_\theta$ now. Equal steps of $X$ mean equal steps of temperature, so the share of the climb is the same:

$$\begin{aligned}
\frac{\theta}{100} &= \frac{X_\theta - X_0}{X_{100} - X_0} &&\text{multiply both sides by 100} \\
\theta &= \mathbf{\frac{X_\theta - X_0}{X_{100} - X_0} \times 100}
\end{aligned}$$

Read it as "how far up the climb am I, out of 100?"

![A straight line from the ice point to the steam point, with a reading part of the way up.](images/heat-any.svg)

## Worked example 3: no numbers on the glass
<!-- bite: 387301d8-3cfa-40a4-bf4a-033063a8f227 -->

**The liquid in an unmarked thermometer is 4 cm long in melting ice and 24 cm long in steam. In a room it is 11 cm long. How warm is the room?**

$$\begin{aligned}
\theta &= \frac{X_\theta - X_0}{X_{100} - X_0} \times 100 &&\text{put the lengths in} \\
&= \frac{11 - 4}{24 - 4} \times 100 &&\text{subtract} \\
&= \frac{7}{20} \times 100 &&\text{divide and multiply} \\
&= \mathbf{35 °C}
\end{aligned}$$

![Three lengths of liquid: 4 cm, 11 cm and 24 cm.](images/heat-ex3.svg)

## Worked example 4: a platinum wire
<!-- bite: a5d479ed-dc6c-48a2-b29a-223f2d90fad3 -->

**A platinum wire has a resistance of 5.0 Ω in ice, 7.0 Ω in steam and 5.9 Ω in a bath of oil. Find the temperature of the oil.**

$$\begin{aligned}
\theta &= \frac{X_\theta - X_0}{X_{100} - X_0} \times 100 &&\text{put the resistances in} \\
&= \frac{5.9 - 5.0}{7.0 - 5.0} \times 100 &&\text{subtract} \\
&= \frac{0.9}{2.0} \times 100 &&\text{divide and multiply} \\
&= \mathbf{45 °C}
\end{aligned}$$

![The graph of resistance from 5.0 to 7.0 ohms, with 5.9 ohms at 45 degrees.](images/heat-ex4.svg)

## How much heat?
<!-- bite: 98ce1988-7e4d-4299-9add-e6665645146b -->

To **warm** a body, use its specific heat capacity $c$, which [[physics/26-lab-work-3-heat|Lab Work 3]] measures:

$$Q = mc\,\Delta\theta$$

While ice melts or water boils, something strange happens. The fire is on, but the temperature **stays the same**. The heat is busy pulling the molecules apart.

> **The specific latent heat, $L$, of a substance is the heat that changes the state of 1 kg of it without changing its temperature.**

*Latent* means hidden: the thermometer doesn't see this heat.

$$Q = mL$$

For water: melting $L_f = 336\,000$ J/kg, and boiling $L_v = 2\,260\,000$ J/kg.

![Ice heated steadily: the temperature stops at 0 while it melts and at 100 while it boils.](images/heat-latent.svg)

## Worked example 5: a forgotten kettle
<!-- bite: 981c3215-17e9-4b6f-89e8-c1c35045d378 -->

**A kettle holds 0.5 kg of water at 25 °C. How much heat brings it to 100 °C? How much more boils away 0.1 kg of it? Take $c = 4200$ J/kg K.**

$$\begin{aligned}
Q_1 &= mc\,\Delta\theta &&\text{put the values in} \\
&= 0.5 \times 4200 \times (100 - 25) &&\text{multiply} \\
&= \mathbf{157\,500 \text{ J}}
\end{aligned}$$

$$\begin{aligned}
Q_2 &= mL_v &&\text{put the values in} \\
&= 0.1 \times 2\,260\,000 &&\text{multiply} \\
&= \mathbf{226\,000 \text{ J}}
\end{aligned}$$

Boiling away one small cup takes more heat than warming the whole kettle.

![Two bars: 157,500 J to warm the water, and 226,000 J to boil away a fifth of it.](images/heat-ex5.svg)

## Common pitfalls
<!-- bite: 1bf06ee5-a1de-4aff-bdd8-73457232959a -->

- **Saying that heat and temperature are the same.** One is energy in joules, and the other is hotness in degrees.
- **Converting a temperature change like a temperature.** A **rise** of 10 °C is a rise of 10 K and of 18 °F. Don't add 273 or 32.
- **Multiplying before taking away 32.** To go from °F to °C, subtract first.
- **Writing °K.** It is just K.
- **Forgetting latent heat.** Melting or boiling needs heat even though the temperature stands still.

## Check your understanding
<!-- bite: 10f249dd-32ce-41d3-a48b-7dd6a67300a3 -->

1. <!-- q: mcq id="c61cb64c" -->
   Heat always flows by itself from

   - [ ] the bigger body to the smaller one
   - [x] the hotter body to the colder one
   - [ ] the body with more internal energy to the one with less
   - [ ] metal to water

   <details><summary>Answer</summary>

   Temperature decides the direction. A small hot spoon gives heat to a big cold lake.

   </details>

2. <!-- q: mcq id="b0f5c112" -->
   A body warms by 20 °C. By how much does its temperature rise in kelvin?

   - [x] 20 K
   - [ ] 293 K
   - [ ] 253 K
   - [ ] 36 K

   <details><summary>Answer</summary>

   The degrees have the same size. The 273 only moves the starting point, so it cancels in a difference.

   </details>

3. <!-- q: mcq id="b02c5cf5" -->
   Which property would make a bad thermometer?

   - [ ] the length of a mercury column
   - [ ] the resistance of a platinum wire
   - [x] the mass of a stone
   - [ ] the pressure of a gas in a closed bottle

   <details><summary>Answer</summary>

   The mass doesn't change with temperature, so it can tell you nothing.

   </details>

4. <!-- q: gap id="6d1fe337" answers="equal;equilibrium" -->
   No heat flows between two bodies when their temperatures are ___. We say that they are in thermal ___.

   <details><summary>Answer</summary>

   This is what makes a thermometer work.

   </details>

5. <!-- q: open id="c099dced" -->
   Why does a spark at 1000 °C hurt less than a cup of tea at 80 °C?

   <details><summary>Answer</summary>

   The spark has a very tiny mass, so only a very small amount of heat can flow from it to your skin. The tea has a much bigger mass, and water has a big specific heat capacity, so much more heat flows.

   </details>

## Check your understanding: worked problems
<!-- bite: c22d431d-ca1c-463f-8f23-b026f68405a3 -->

1. <!-- q: exact id="0293f465" answer="25" -->
   A radio says that Abuja is at 77 °F. What is this in °C?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \theta &= \frac59(F - 32) &&\text{put F in} \\
   &= \frac59(77 - 32) &&\text{subtract} \\
   &= \frac59 \times 45 &&\text{multiply} \\
   &= \mathbf{25 °C}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="bbfb3fd8" answer="-23" -->
   Dry ice is kept in a store at 250 K. What is this in °C?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   T &= \theta + 273 &&\text{take 273 from both sides} \\
   \theta &= T - 273 &&\text{put T in} \\
   &= 250 - 273 &&\text{subtract} \\
   &= \mathbf{-23 °C}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="958bb654" answer="17" -->
   A liquid column is 2 cm long in ice and 27 cm long in steam. How long is it at 60 °C, in cm?

   <details><summary>Answer</summary>

   The column climbs $27 - 2 = 25$ cm for 100 °C.

   $$\begin{aligned}
   X_\theta &= X_0 + \frac{\theta}{100}(X_{100} - X_0) &&\text{put the values in} \\
   &= 2 + 0.6 \times 25 &&\text{multiply, and add} \\
   &= \mathbf{17 \text{ cm}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="8b3c94b3" answer="84000" -->
   How much heat melts 0.2 kg of ice at 0 °C and warms the water to 20 °C, in joules? ($L_f = 336\,000$ J/kg, $c = 4200$ J/kg K.)

   <details><summary>Answer</summary>

   $$\begin{aligned}
   Q &= mL_f + mc\,\Delta\theta &&\text{put the values in} \\
   &= 0.2 \times 336\,000 + 0.2 \times 4200 \times 20 &&\text{multiply} \\
   &= 67\,200 + 16\,800 &&\text{add} \\
   &= \mathbf{84\,000 \text{ J}}
   \end{aligned}$$

   </details>

5. <!-- q: exact id="fb7dd8e2" answer="-40" -->
   At which temperature do the Celsius and Fahrenheit scales show the same number?

   <details><summary>Answer</summary>

   Put $F = \theta$.

   $$\begin{aligned}
   F &= \frac95\,\theta + 32 &&\text{put θ in place of F} \\
   \theta &= \frac95\,\theta + 32 &&\text{take 9θ/5 from both sides} \\
   -\frac45\,\theta &= 32 &&\text{multiply both sides by −5/4} \\
   \theta &= \mathbf{-40°}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 5f981493-dc16-4d2c-b907-5f0bb837ae66 -->

1. <!-- card: id="7f9cbf15" --> What is temperature?

   <details><summary>Answer</summary>

   The degree of hotness of a body. It decides which way heat flows.

   </details>

2. <!-- card: id="ea76d7be" --> What is heat?

   <details><summary>Answer</summary>

   Energy that flows from a hotter body to a colder one because of the difference in temperature.

   </details>

3. <!-- card: id="19c1307a" --> What is thermal equilibrium?

   <details><summary>Answer</summary>

   Two bodies have the same temperature, so no heat flows between them.

   </details>

4. <!-- card: id="c162922b" --> Celsius to kelvin?

   <details><summary>Answer</summary>

   $T = \theta + 273$

   </details>

5. <!-- card: id="34e27443" --> Celsius to Fahrenheit?

   <details><summary>Answer</summary>

   $F = \frac95\,\theta + 32$

   </details>

6. <!-- card: id="f634f6a6" --> Give the formula for any thermometer.

   <details><summary>Answer</summary>

   $\theta = \frac{X_\theta - X_0}{X_{100} - X_0} \times 100$

   </details>

7. <!-- card: id="2806e85b" --> What is a thermometric property?

   <details><summary>Answer</summary>

   A property that changes in a regular way with temperature, such as length, pressure, resistance or voltage.

   </details>

8. <!-- card: id="8ff4c55f" --> What is specific latent heat?

   <details><summary>Answer</summary>

   The heat that changes the state of 1 kg without changing its temperature. $Q = mL$.

   </details>

## Before moving on
<!-- bite: 3d53348f-b7b0-4908-9c34-96153c641ed8 -->

You are done when you can, with the lesson closed:

- [ ] Explain the difference between heat and temperature to a friend, with the spark and the tea.
- [ ] Change 104 °F to °C and then to kelvin.
- [ ] Draw the heating curve of ice, and say what the flat parts mean.

You can now measure hotness. Next we heat something that fights back: air in a closed space. **Next:** [[physics/05-the-gas-laws|The Gas Laws]].

## Related
<!-- bite: b5b53c4a-0d5e-4efb-b2e4-e4533668e475 -->

- [[physics/26-lab-work-3-heat|Lab Work 3: Heat]]: how specific heat capacity is measured
- [[thermodynamics/index|Engineering Thermodynamics]]: where engineers take heat next

## About this lesson
<!-- bite: 5cfc3dba-c620-4663-b96c-c807c99e0e52 -->

**Level:** Foundation. **Covers:** heat and temperature, thermal equilibrium, thermometric properties, fixed points, the Celsius, Kelvin and Fahrenheit scales, the interpolation formula, heat capacity and latent heat. Every answer is checked, and every picture drawn, by `scripts/diagrams/physics_102.py`.
