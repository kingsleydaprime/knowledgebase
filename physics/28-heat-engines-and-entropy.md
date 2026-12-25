---
id: 6b496a4a-c3e5-4e27-a75b-0ddbe258795c
---

# The Laws of Thermodynamics 2: Heat Engines and Entropy

**No engine can turn all its heat into work, because some heat must always be thrown away to a colder place.**

## Before you start
<!-- bite: 6b06a8d5-4c0b-4354-b81c-8afa81a65052 -->

- You know the first law, $\Delta U = Q - W$, and what a cycle is: [[physics/08-the-laws-of-thermodynamics-a-first-look|The Laws of Thermodynamics 1]].
- You can change °C to kelvin.

**What you will be able to do after this lesson:**

1. State the second law in three ways.
2. Find the efficiency of an engine.
3. Find the best efficiency that nature allows.
4. Work with a fridge, and find a change in entropy.

## What the second law is
<!-- bite: 8e6a0890-85fa-430a-90a2-b47149f122f9 -->

Leave a cup of tea on the table. It cools, and the room gets a tiny bit warmer. Now imagine the opposite: the tea gets **hotter** by itself, and the room pays for it. No energy would be lost, so the first law has no problem with it. But it never happens. Something else must forbid it.

> **The second law of thermodynamics, in the words of Clausius: heat can't flow by itself from a colder body to a hotter one.**

> **In the words of Kelvin and Planck: no engine that works in a cycle can take heat from one body and turn all of it into work.**

The first law says that you can't win. The second says that you can't even break even.

![Hot tea cools in a cool room; the picture run backwards never happens.](images/eng-tea.svg)

## Heat engines
<!-- bite: d02cf2a0-3ba8-4ff7-9186-548cf711ac70 -->

> **A heat engine is a machine that takes heat from a hot body, turns part of it into work, and gives the rest to a colder body.**

Petrol engines, diesel generators and steam turbines are all heat engines. The hot body is called the **source**, and the cold one is called the **sink**. For one cycle:

$$W = Q_h - Q_c$$

- $Q_h$ is the heat taken in from the hot side.
- $Q_c$ is the heat thrown away to the cold side: the hot exhaust and the hot radiator.

> **The efficiency of an engine, $\eta$, is the work it gives divided by the heat it takes in.**

$$\eta = \frac{W}{Q_h} = 1 - \frac{Q_c}{Q_h}$$

![Heat flows from the source into the engine; part leaves as work, and the rest goes to the sink.](images/eng-flow.svg)

## Worked example 1: a small engine
<!-- bite: a5cd8309-3974-45f2-8fe8-0871960072d3 -->

**In each cycle an engine takes in 2000 J and throws away 1400 J. Find its work and its efficiency.**

$$\begin{aligned}
W &= Q_h - Q_c &&\text{put the values in} \\
&= 2000 - 1400 &&\text{subtract} \\
&= \mathbf{600 \text{ J}}
\end{aligned}$$

$$\begin{aligned}
\eta &= \frac{W}{Q_h} &&\text{put the values in} \\
&= \frac{600}{2000} &&\text{divide} \\
&= \mathbf{0.30}
\end{aligned}$$

That is $\mathbf{30\%}$. The other 70% heats the street.

![2000 J in, 600 J of work, 1400 J thrown away.](images/eng-ex1.svg)

## Worked example 2: the generator behind the house
<!-- bite: c9cadeb2-6535-48e2-ab05-ea8b91b9f4da -->

**A generator gives 2.5 kW of power, and its efficiency is 25%. One kilogram of petrol gives $4.5 \times 10^7$ J. How much petrol does it burn in one hour?**

$$\begin{aligned}
\eta &= \frac{\text{power out}}{\text{power in}} &&\text{swap η and the power in} \\
\text{power in} &= \frac{2500}{0.25} &&\text{divide} \\
&= \mathbf{10\,000 \text{ W}}
\end{aligned}$$

$$\begin{aligned}
Q_h &= \text{power in} \times \text{time} &&\text{put one hour in, in seconds} \\
&= 10\,000 \times 3600 &&\text{multiply} \\
&= \mathbf{3.6 \times 10^7 \text{ J}}
\end{aligned}$$

$$\begin{aligned}
m &= \frac{Q_h}{\text{heat per kg}} &&\text{put the values in} \\
&= \frac{3.6 \times 10^7}{4.5 \times 10^7} &&\text{divide} \\
&= \mathbf{0.80 \text{ kg}}
\end{aligned}$$

That is a little over a litre. Only a quarter of it reaches your fan and your fridge.

![10 kW of heat gives 2.5 kW of electricity, and 7.5 kW of noise and hot air.](images/eng-ex2.svg)

## The best engine there can be
<!-- bite: dfbeed3f-3554-4b14-9d29-3d295c38ab84 -->

In 1824 a young French engineer, Sadi Carnot, asked how good an engine could ever get. The answer doesn't depend on the fuel or on the maker. It depends only on **two temperatures**.

> **The Carnot efficiency is the highest efficiency that any engine can have between two given temperatures.**

$$\eta_{\max} = 1 - \frac{T_c}{T_h}$$

Both temperatures are in **kelvin**. To get closer to 1, make the hot side hotter or the cold side colder.

Carnot's ideal engine goes round four steps: an isothermal expansion, an adiabatic expansion, an isothermal compression and an adiabatic compression.

![Carnot's loop on the p–V graph: two isothermals joined by two adiabatics.](images/eng-carnot.svg)

## Worked example 3: is the salesman honest?
<!-- bite: ecee7a5b-97c2-4fcd-ac58-a99f0b95e8ea -->

**An engine works between 327 °C and 27 °C. The seller promises 60%. Should you buy it?**

$T_h = 600$ K, and $T_c = 300$ K.

$$\begin{aligned}
\eta_{\max} &= 1 - \frac{T_c}{T_h} &&\text{put the values in} \\
&= 1 - \frac{300}{600} &&\text{work it out} \\
&= \mathbf{0.50}
\end{aligned}$$

The very best is $\mathbf{50\%}$, so 60% is impossible. Keep your money.

![A bar for the limit of 50% and a crossed-out bar of 60%.](images/eng-ex3.svg)

## Engines that run backwards
<!-- bite: ef33414b-8f9f-4289-aa47-48dfe98d1bff -->

A fridge moves heat from a **cold** place to a **warm** one. Doesn't this break the second law? No. The law says that heat can't do it **by itself**. The compressor pays for it with work.

$$Q_h = Q_c + W$$

So the back of a fridge gives out **more** heat than it takes from the food.

> **The coefficient of performance, COP, of a fridge is the heat it takes from the cold side divided by the work it uses.**

$$\text{COP} = \frac{Q_c}{W}$$

It may be bigger than 1, and that is fine. The work only **moves** the heat; it doesn't turn into it.

![A fridge: heat from the food and work from the compressor go out together at the back.](images/eng-fridge.svg)

## Worked example 4: cold drinks
<!-- bite: 873c0ff3-7e9d-4d41-b84a-7208c91c8db5 -->

**A fridge takes 300 J from the drinks and uses 100 J of work. Find its COP and the heat that it gives to the kitchen.**

$$\begin{aligned}
\text{COP} &= \frac{Q_c}{W} &&\text{put the values in} \\
&= \frac{300}{100} &&\text{divide} \\
&= \mathbf{3}
\end{aligned}$$

$$\begin{aligned}
Q_h &= Q_c + W &&\text{put the values in} \\
&= 300 + 100 &&\text{add} \\
&= \mathbf{400 \text{ J}}
\end{aligned}$$

So if you leave the fridge open to cool the kitchen, the kitchen gets **warmer**.

![300 J from the drinks and 100 J of work become 400 J for the kitchen.](images/eng-ex4.svg)

## What entropy is
<!-- bite: bb419b67-2072-48de-b156-b0ce2ea7b979 -->

A new pack of cards is in order. Shuffle it, and it is a mess. Shuffle it again: does it ever come back in order? In theory yes, in practice never. There is **one** tidy order and a huge number of messy ones.

> **Entropy, $S$, is a measure of how spread out the energy of a system is, or of its disorder.**

When heat $Q$ goes into a body at a constant kelvin temperature $T$:

$$\Delta S = \frac QT$$

Its unit is J/K. Heat in: the entropy rises. Heat out: it falls.

> **The second law again: the total entropy of a system and its surroundings never decreases.**

![Molecules in one corner of a box, and the same molecules spread all over it.](images/eng-spread.svg)

## Worked example 5: a block of ice
<!-- bite: aad75c3f-55f2-4bf6-8823-8fd66af0e125 -->

**0.50 kg of ice melts at 0 °C. By how much does its entropy rise? ($L_f = 336\,000$ J/kg.)**

$$\begin{aligned}
Q &= mL_f &&\text{put the values in} \\
&= 0.50 \times 336\,000 &&\text{multiply} \\
&= \mathbf{168\,000 \text{ J}}
\end{aligned}$$

$$\begin{aligned}
\Delta S &= \frac QT &&\text{put the values in, with T = 273 K} \\
&= \frac{168\,000}{273} &&\text{divide} \\
&= \mathbf{615} \text{ J/K}
\end{aligned}$$

Water is less tidy than ice, so the answer must be positive.

![Tidy rows of molecules in ice become untidy water: plus 615 J/K.](images/eng-ex5.svg)

## Worked example 6: why heat runs downhill
<!-- bite: 073eb04d-cc32-4a84-a410-1e6efd504996 -->

**1200 J of heat goes from a body at 400 K to a body at 300 K. Find the total change in entropy.**

$$\begin{aligned}
\Delta S &= -\frac{Q}{T_h} + \frac{Q}{T_c} &&\text{put the values in} \\
&= -\frac{1200}{400} + \frac{1200}{300} &&\text{divide} \\
&= -3 + 4 &&\text{add} \\
&= \mathbf{+1} \text{ J/K}
\end{aligned}$$

It is positive, so this is allowed. Send the heat the other way, and you get −1 J/K. That is why it never happens by itself.

![The hot body loses 3 J/K and the cold one gains 4 J/K.](images/eng-ex6.svg)

## Common pitfalls
<!-- bite: 782a8f62-a08b-464c-9cfe-5b77c9a8d784 -->

- **Using °C for the Carnot efficiency.** With 27 and 327 you would get 92%. Use kelvin.
- **Dividing by $Q_c$.** The efficiency is work over the heat **taken in**.
- **Saying that entropy can never fall.** It falls in water that freezes. The **total**, with the surroundings, never falls.
- **Expecting a COP below 1.** Efficiency can't be above 1, but a COP can.
- **Using $\frac QT$ while the temperature changes.** It holds for a constant temperature.

## Check your understanding
<!-- bite: 2b88d849-fa26-4fcc-80ab-eb071a674199 -->

1. <!-- q: mcq id="31626c1b" -->
   An inventor says that a new engine turns all its heat into work. Which law forbids it?

   - [ ] the zeroth
   - [ ] the first
   - [x] the second
   - [ ] Boyle's law

   <details><summary>Answer</summary>

   No energy is created, so the first law allows it. The second law wants some heat to go to a colder body.

   </details>

2. <!-- q: mcq id="4eb3fbd3" -->
   How can you raise the Carnot efficiency?

   - [ ] make the engine bigger
   - [ ] use a dearer fuel
   - [x] make the source hotter
   - [ ] make the sink hotter

   <details><summary>Answer</summary>

   $1 - \frac{T_c}{T_h}$ grows when $T_h$ grows or when $T_c$ falls.

   </details>

3. <!-- q: mcq id="cfee611a" -->
   A fridge with its door open stands in a closed room. The room

   - [ ] gets colder
   - [x] gets warmer
   - [ ] stays the same
   - [ ] first warms, then cools

   <details><summary>Answer</summary>

   The back gives out $Q_c + W$, which is more than the front takes in.

   </details>

4. <!-- q: gap id="2a5575af" answers="never;disorder" -->
   The total entropy ___ decreases. Entropy is a measure of ___.

   <details><summary>Answer</summary>

   Nature shuffles, and it doesn't unshuffle.

   </details>

5. <!-- q: open id="8dba6676" -->
   Water in a freezer turns to ice, and its entropy falls. Why doesn't this break the second law?

   <details><summary>Answer</summary>

   The freezer gives heat to the kitchen, and the entropy of the kitchen rises by more than the entropy of the water falls. The total still goes up.

   </details>

## Check your understanding: worked problems
<!-- bite: ce9fdf63-a67a-4469-ab9f-ee81bd371f17 -->

1. <!-- q: exact id="e5adedda" answer="30" -->
   An engine takes in 5000 J and throws away 3500 J. What is its efficiency, in per cent?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \eta &= 1 - \frac{Q_c}{Q_h} &&\text{put the values in} \\
   &= 1 - \frac{3500}{5000} &&\text{work it out} \\
   &= 0.30 &&\text{times 100} \\
   &= \mathbf{30\%}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="bc90512d" answer="40" -->
   What is the highest possible efficiency between 500 K and 300 K, in per cent?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \eta_{\max} &= 1 - \frac{T_c}{T_h} &&\text{put the values in} \\
   &= 1 - \frac{300}{500} &&\text{work it out} \\
   &= 0.40 &&\text{times 100} \\
   &= \mathbf{40\%}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="8f10d1be" answer="1000" -->
   An air conditioner has a COP of 4 and uses 250 J of work. How much heat does it take from the room, in joules?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{COP} &= \frac{Q_c}{W} &&\text{multiply both sides by W} \\
   Q_c &= \text{COP} \times W &&\text{put the values in} \\
   &= 4 \times 250 &&\text{multiply} \\
   &= \mathbf{1000 \text{ J}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="97ea1f14" answer="10" -->
   A big lake at 300 K takes in 3000 J of heat. By how much does its entropy rise, in J/K?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \Delta S &= \frac QT &&\text{put the values in} \\
   &= \frac{3000}{300} &&\text{divide} \\
   &= \mathbf{10} \text{ J/K}
   \end{aligned}$$

   </details>

5. <!-- q: exact id="0ea98b4a" answer="1" -->
   600 J flows from a body at 300 K to one at 200 K. Find the total change in entropy in J/K.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \Delta S &= -\frac{Q}{T_h} + \frac{Q}{T_c} &&\text{put the values in} \\
   &= -\frac{600}{300} + \frac{600}{200} &&\text{divide} \\
   &= -2 + 3 &&\text{add} \\
   &= \mathbf{+1} \text{ J/K}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: b047dcf3-14ff-468a-9ffa-79deb0c09a48 -->

1. <!-- card: id="d4695729" --> State the second law (Clausius).

   <details><summary>Answer</summary>

   Heat can't flow by itself from a colder body to a hotter one.

   </details>

2. <!-- card: id="f33aeb46" --> State the second law (Kelvin and Planck).

   <details><summary>Answer</summary>

   No engine that works in a cycle can take heat from one body and turn all of it into work.

   </details>

3. <!-- card: id="dbe8426b" --> What is a heat engine?

   <details><summary>Answer</summary>

   A machine that takes heat from a hot body, turns part of it into work and gives the rest to a colder body.

   </details>

4. <!-- card: id="947a2555" --> Give the efficiency of an engine.

   <details><summary>Answer</summary>

   $\eta = \frac{W}{Q_h} = 1 - \frac{Q_c}{Q_h}$

   </details>

5. <!-- card: id="9234ca6e" --> Give the Carnot efficiency.

   <details><summary>Answer</summary>

   $1 - \frac{T_c}{T_h}$, in kelvin.

   </details>

6. <!-- card: id="d7dfe743" --> What is the COP of a fridge?

   <details><summary>Answer</summary>

   $\frac{Q_c}{W}$: the heat taken from the cold side for each joule of work.

   </details>

7. <!-- card: id="5756834c" --> What is entropy?

   <details><summary>Answer</summary>

   A measure of how spread out the energy of a system is, or of its disorder.

   </details>

8. <!-- card: id="fff05fbf" --> Give the entropy change at a constant temperature.

   <details><summary>Answer</summary>

   $\Delta S = \frac QT$

   </details>

## Before moving on
<!-- bite: cdde3275-7168-44c4-8e81-69eacca39b53 -->

You are done when you can, with the lesson closed:

- [ ] Give the second law in the words of Clausius, of Kelvin and Planck, and of entropy.
- [ ] Draw the energy flow of an engine and of a fridge.
- [ ] Check a seller's claim with two temperatures.

That closes heat. Now we leave gases, which fill any space you give them, and turn to solids. They keep their shape. But do they really? **Next:** [[physics/29-elasticity|Elasticity]].

## Related
<!-- bite: 1fe33160-4b02-4f10-a7fd-25230eaabe26 -->

- [[physics/07-thermal-conductivity|Thermal Conductivity]]: how fast the heat runs downhill
- [[thermodynamics/index|Engineering Thermodynamics]]: real cycles, steam and exergy

## About this lesson
<!-- bite: d938cbc4-719b-4bc2-9540-63b49e8c5ad7 -->

**Level:** Foundation. **Covers:** the second law in three forms, heat engines, efficiency, the Carnot limit, refrigerators, the coefficient of performance and entropy. Every answer is checked, and every picture drawn, by `scripts/diagrams/physics_102.py`.
