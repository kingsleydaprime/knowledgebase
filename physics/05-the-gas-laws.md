---
id: fd483241-778d-403a-a73f-90e2b6aa88c3
---

# The Gas Laws

**Squeeze a gas and its pressure goes up; warm it and it wants more room: the gas laws say exactly how much.**

## Before you start
<!-- bite: b965f0b6-8097-440d-8b3a-16e33a0daae2 -->

- You can change °C to kelvin: [[physics/04-heat-and-temperature|Heat and Temperature]].
- You can rearrange a formula with fractions.

**What you will be able to do after this lesson:**

1. State Boyle's law, Charles's law and the pressure law.
2. Choose the right one for a problem.
3. Use the general gas equation when everything changes.
4. Use $pV = nRT$ to count how much gas there is.

## What the gas laws are
<!-- bite: 3553200b-41b2-47e0-aefa-1716c03cad88 -->

Close the end of a bicycle pump with your thumb and push. At first it is easy. Then the air pushes back harder and harder. Three things describe that trapped air: its **pressure**, its **volume** and its **temperature**. Change one, and at least one other must follow.

> **The gas laws are rules that link the pressure, the volume and the temperature of a fixed mass of gas.**

> **Pressure is the force on each unit of area, $p = \frac FA$. Its unit is the pascal (Pa), which is one newton on one square metre.**

*A fixed mass* means that no gas gets in or out. Normal air presses with about 101 000 Pa, or 101 kPa. This is one **atmosphere**.

![A closed pump with trapped air, labelled with its pressure, volume and temperature.](images/gas-pump.svg)

## Boyle's law
<!-- bite: 76fd51ab-8672-4338-b243-2486dfd71d2f -->

Keep the **temperature** the same, and squeeze.

> **Boyle's law: the volume of a fixed mass of gas is inversely proportional to its pressure, if its temperature stays constant.**

*Inversely proportional* means that they go opposite ways in the same ratio. Half the room, twice the pressure.

$$p_1V_1 = p_2V_2$$

The 1 means "before", and the 2 means "after".

![Three pistons, each with half the volume and twice the pressure of the last, and the curve of p against V.](images/gas-boyle.svg)

## Worked example 1: a blocked syringe
<!-- bite: 5218992e-ae3f-4fd8-bf01-9cdba7b2e327 -->

**A nurse closes a syringe that holds 60 cm³ of air at 100 kPa. The nurse pushes slowly until 24 cm³ is left. What is the pressure now?**

Known: $p_1 = 100$ kPa, $V_1 = 60$ cm³, $V_2 = 24$ cm³. Unknown: $p_2 = {?}$

$$\begin{aligned}
p_1V_1 &= p_2V_2 &&\text{divide both sides by V₂} \\
p_2 &= \frac{p_1V_1}{V_2} &&\text{put the values in} \\
&= \frac{100 \times 60}{24} &&\text{multiply, and divide} \\
&= \mathbf{250 \text{ kPa}}
\end{aligned}$$

The volume may stay in cm³, because its unit cancels. "Slowly" tells you that the air has time to stay at the temperature of the room.

![The syringe before, 60 cm³ at 100 kPa, and after, 24 cm³ at 250 kPa.](images/gas-ex1.svg)

## Charles's law
<!-- bite: 3b87437d-f8cf-429f-a756-2459e329a9c3 -->

Keep the **pressure** the same, and warm the gas. It spreads.

> **Charles's law: the volume of a fixed mass of gas is directly proportional to its temperature in kelvin, if its pressure stays constant.**

$$\frac{V_1}{T_1} = \frac{V_2}{T_2}$$

Why kelvin? Draw the volume against °C, and the line doesn't start at 0 °C. Run it backwards, and it reaches zero volume at −273 °C. That point is **absolute zero**, where the Kelvin scale begins.

![Volume against temperature: a straight line that reaches zero at −273 °C.](images/gas-charles.svg)

## Worked example 2: a balloon in the sun
<!-- bite: 6ece4979-9aaf-4ea2-be14-d0325b527995 -->

**A balloon holds 3.0 litres of air at 27 °C. It lies in the sun until its air is at 47 °C. The pressure stays the same. Find its new volume.**

First the temperatures: $T_1 = 27 + 273 = 300$ K, and $T_2 = 47 + 273 = 320$ K.

$$\begin{aligned}
\frac{V_1}{T_1} &= \frac{V_2}{T_2} &&\text{multiply both sides by T₂} \\
V_2 &= V_1 \times \frac{T_2}{T_1} &&\text{put the values in} \\
&= 3.0 \times \frac{320}{300} &&\text{multiply} \\
&= \mathbf{3.2 \text{ litres}}
\end{aligned}$$

With 47 and 27 in place of kelvin, you would get 5.2 litres. That is nonsense, because 47 °C isn't nearly twice as hot as 27 °C.

![The balloon at 300 K with 3.0 litres, and at 320 K with 3.2 litres.](images/gas-ex2.svg)

## The pressure law
<!-- bite: a2238a55-9f26-4806-adbf-f6e8b8c96b13 -->

Now keep the **volume** the same, such as in a closed tin, and warm it.

> **The pressure law, also known as Gay-Lussac's law: the pressure of a fixed mass of gas is directly proportional to its temperature in kelvin, if its volume stays constant.**

$$\frac{p_1}{T_1} = \frac{p_2}{T_2}$$

This is why you never throw a closed spray can into a fire.

![A closed tin on a fire: the same volume, a higher temperature and a higher pressure.](images/gas-pressure.svg)

## Worked example 3: a tyre on the expressway
<!-- bite: c01a52d6-37be-4b9f-9ed4-1fca1e207a72 -->

**The air in a tyre is at 300 kPa and 27 °C. After a long drive it is at 57 °C. The tyre doesn't stretch. Find the new pressure.**

$T_1 = 300$ K, and $T_2 = 330$ K.

$$\begin{aligned}
\frac{p_1}{T_1} &= \frac{p_2}{T_2} &&\text{multiply both sides by T₂} \\
p_2 &= p_1 \times \frac{T_2}{T_1} &&\text{put the values in} \\
&= 300 \times \frac{330}{300} &&\text{multiply} \\
&= \mathbf{330 \text{ kPa}}
\end{aligned}$$

So check your tyres in the morning, when they are cold.

![A cool tyre at 300 kPa and a hot tyre at 330 kPa.](images/gas-ex3.svg)

## The general gas equation
<!-- bite: 475c01ef-8bf9-413e-8b04-764ecdd5c81e -->

What if everything changes at once? Put the three laws together:

$$\frac{p_1V_1}{T_1} = \frac{p_2V_2}{T_2}$$

> **The general gas equation says that $\frac{pV}{T}$ stays constant for a fixed mass of gas.**

You need to remember only this one. Whatever stays the same cancels:

| Stays the same | What is left | Name |
| --- | --- | --- |
| $T$ | $p_1V_1 = p_2V_2$ | Boyle |
| $p$ | $\frac{V_1}{T_1} = \frac{V_2}{T_2}$ | Charles |
| $V$ | $\frac{p_1}{T_1} = \frac{p_2}{T_2}$ | pressure law |

![One equation in the middle, with the three laws that come out of it.](images/gas-one.svg)

## Worked example 4: inside a diesel engine
<!-- bite: 25866bf3-3978-4f88-9688-8d86783085b6 -->

**A cylinder takes in 2.0 litres of air at 100 kPa and 27 °C. The piston squeezes it to 0.5 litre, and the air heats up to 327 °C. Find its pressure.**

$T_1 = 300$ K, and $T_2 = 327 + 273 = 600$ K.

$$\begin{aligned}
\frac{p_1V_1}{T_1} &= \frac{p_2V_2}{T_2} &&\text{multiply both sides by T₂, and divide by V₂} \\
p_2 &= \frac{p_1V_1T_2}{T_1V_2} &&\text{put the values in} \\
&= \frac{100 \times 2.0 \times 600}{300 \times 0.5} &&\text{multiply top and bottom} \\
&= \frac{120\,000}{150} &&\text{divide} \\
&= \mathbf{800 \text{ kPa}}
\end{aligned}$$

A quarter of the room gives 4 times, and twice the temperature gives 2 times more: 8 times in all.

![The cylinder before and after: 2.0 litres at 100 kPa, and 0.5 litre at 800 kPa.](images/gas-ex4.svg)

## How much gas is there?
<!-- bite: 5000802d-c482-4e3b-b6fc-55264b6aca47 -->

So far the amount of gas stayed fixed. To count it, we use the **mole**.

> **One mole is $6.02 \times 10^{23}$ particles.**

It is a word for a number, like "dozen". The mass of one mole is the **molar mass**, $M$. For oxygen, $M = 0.032$ kg.

> **An ideal gas is a gas that obeys $pV = nRT$ exactly.**

$$pV = nRT \qquad n = \frac mM$$

- $n$ is the number of moles, and $m$ is the mass of the gas.
- $R = 8.31$ J/mol K is the **universal gas constant**. It is the same for every gas.
- Here $p$ must be in Pa, $V$ in m³ and $T$ in K.

Real gases come close to this unless they are very cold or under very high pressure.

![A box of gas with its p, V, n and T round the equation pV = nRT.](images/gas-ideal.svg)

## Worked example 5: an oxygen cylinder
<!-- bite: 9ab166bf-51a2-450e-9f11-b0ef8474a8fd -->

**A hospital cylinder has a volume of 0.0125 m³. It holds oxygen at $2.0 \times 10^6$ Pa and 27 °C. How many moles is that, and what is the mass?**

$$\begin{aligned}
pV &= nRT &&\text{divide both sides by RT} \\
n &= \frac{pV}{RT} &&\text{put the values in} \\
&= \frac{2.0 \times 10^6 \times 0.0125}{8.31 \times 300} &&\text{multiply top and bottom} \\
&= \frac{25\,000}{2493} &&\text{divide} \\
&= \mathbf{10.0 \text{ mol}}
\end{aligned}$$

$$\begin{aligned}
n &= \frac mM &&\text{multiply both sides by M} \\
m &= nM &&\text{put the values in} \\
&= 10.0 \times 0.032 &&\text{multiply} \\
&= \mathbf{0.32 \text{ kg}}
\end{aligned}$$

![The cylinder, its 10 moles and its 0.32 kg of oxygen.](images/gas-ex5.svg)

## Common pitfalls
<!-- bite: 49e4e05e-e963-4c70-a4dc-403c5b996a01 -->

- **Using °C.** Every gas law with a temperature needs **kelvin**.
- **Mixing units.** On the two sides, $p$ must have the same unit and $V$ must have the same unit. In $pV = nRT$, use only Pa, m³ and K.
- **Using gauge pressure.** A tyre gauge reads the pressure **above** the air outside. Add one atmosphere before you use a gas law.
- **Using the laws when gas leaks out.** They hold for a fixed mass.
- **Forgetting that 1 litre is 0.001 m³.**

## Check your understanding
<!-- bite: e55d2c19-e0e5-411e-a6b2-b5cc1b114ebd -->

1. <!-- q: mcq id="ff828a1b" -->
   Which quantity stays constant in Boyle's law?

   - [ ] pressure
   - [ ] volume
   - [x] temperature
   - [ ] all three

   <details><summary>Answer</summary>

   Boyle links $p$ and $V$, so the temperature must be held still.

   </details>

2. <!-- q: mcq id="7fa9c570" -->
   The temperature of a gas goes from 20 °C to 40 °C at constant pressure. Its volume

   - [ ] doubles
   - [x] grows by about 7%
   - [ ] halves
   - [ ] stays the same

   <details><summary>Answer</summary>

   In kelvin it goes from 293 to 313, and $313 \div 293 = 1.07$.

   </details>

3. <!-- q: mcq id="6277d06b" -->
   The graph of $p$ against $\frac1V$ at a constant temperature is

   - [ ] a curve that falls
   - [x] a straight line through the origin
   - [ ] a level line
   - [ ] a circle

   <details><summary>Answer</summary>

   $p = \frac{\text{constant}}{V}$, so $p$ is directly proportional to $\frac1V$.

   </details>

4. <!-- q: gap id="bc10afef" answers="kelvin;zero" -->
   In the gas laws, temperatures must be in ___. An ideal gas would have no volume at absolute ___.

   <details><summary>Answer</summary>

   Kelvin starts at absolute zero, so doubling the kelvins really doubles the volume.

   </details>

5. <!-- q: open id="971826a7" -->
   Why is it dangerous to throw a closed spray can into a fire?

   <details><summary>Answer</summary>

   The volume of the can stays the same while its temperature rises a lot. By the pressure law, the pressure rises in the same ratio as the kelvin temperature, until the can bursts.

   </details>

## Check your understanding: worked problems
<!-- bite: c5ca8db4-19ee-4342-8ba7-3e1e47af6486 -->

1. <!-- q: exact id="ac9fa2fe" answer="400" -->
   A gas fills 4.0 litres at 150 kPa. It is squeezed slowly to 1.5 litres. What is its pressure, in kPa?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   p_1V_1 &= p_2V_2 &&\text{divide both sides by V₂} \\
   p_2 &= \frac{p_1V_1}{V_2} &&\text{put the values in} \\
   &= \frac{150 \times 4.0}{1.5} &&\text{multiply, and divide} \\
   &= \mathbf{400 \text{ kPa}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="a26d5b94" answer="600" -->
   At constant pressure, 500 cm³ of a gas at −23 °C is warmed to 27 °C. Find the new volume in cm³.

   <details><summary>Answer</summary>

   $T_1 = 250$ K, and $T_2 = 300$ K.

   $$\begin{aligned}
   \frac{V_1}{T_1} &= \frac{V_2}{T_2} &&\text{multiply both sides by T₂} \\
   V_2 &= V_1 \times \frac{T_2}{T_1} &&\text{put the values in} \\
   &= 500 \times \frac{300}{250} &&\text{multiply} \\
   &= \mathbf{600 \text{ cm}^3}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="c61492e0" answer="117" -->
   A closed flask is at 200 kPa and 27 °C. It bursts at 260 kPa. At what temperature does it burst, in °C?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \frac{p_1}{T_1} &= \frac{p_2}{T_2} &&\text{turn both sides over, and multiply by p₂} \\
   T_2 &= T_1 \times \frac{p_2}{p_1} &&\text{put the values in} \\
   &= 300 \times \frac{260}{200} &&\text{multiply} \\
   &= 390 \text{ K} &&\text{take 273 away} \\
   \theta &= \mathbf{117 °C}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="2364bbc8" answer="10" -->
   A weather balloon holds 6.0 litres at 100 kPa and 300 K. High up, it is at 50 kPa and 250 K. Find its volume in litres.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \frac{p_1V_1}{T_1} &= \frac{p_2V_2}{T_2} &&\text{multiply both sides by T₂, and divide by p₂} \\
   V_2 &= \frac{p_1V_1T_2}{T_1p_2} &&\text{put the values in} \\
   &= \frac{100 \times 6.0 \times 250}{300 \times 50} &&\text{work it out} \\
   &= \mathbf{10 \text{ litres}}
   \end{aligned}$$

   </details>

5. <!-- q: exact id="e88bde78" answer="125000" sigfigs="3" -->
   What is the pressure of 0.50 mol of a gas in 0.010 m³ at 300 K, in Pa? ($R = 8.31$ J/mol K.)

   <details><summary>Answer</summary>

   $$\begin{aligned}
   pV &= nRT &&\text{divide both sides by V} \\
   p &= \frac{nRT}{V} &&\text{put the values in} \\
   &= \frac{0.50 \times 8.31 \times 300}{0.010} &&\text{work it out} \\
   &= \mathbf{1.25 \times 10^5 \text{ Pa}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 46f1d766-bb73-4c83-8397-01ac46cb5bdf -->

1. <!-- card: id="c549dea3" --> State Boyle's law.

   <details><summary>Answer</summary>

   At a constant temperature, the volume of a fixed mass of gas is inversely proportional to its pressure. $p_1V_1 = p_2V_2$.

   </details>

2. <!-- card: id="06c12a7d" --> State Charles's law.

   <details><summary>Answer</summary>

   At a constant pressure, the volume of a fixed mass of gas is directly proportional to its kelvin temperature. $\frac{V_1}{T_1} = \frac{V_2}{T_2}$.

   </details>

3. <!-- card: id="72bedf0b" --> State the pressure law.

   <details><summary>Answer</summary>

   At a constant volume, the pressure of a fixed mass of gas is directly proportional to its kelvin temperature. $\frac{p_1}{T_1} = \frac{p_2}{T_2}$.

   </details>

4. <!-- card: id="b41eb83f" --> Give the general gas equation.

   <details><summary>Answer</summary>

   $\frac{p_1V_1}{T_1} = \frac{p_2V_2}{T_2}$

   </details>

5. <!-- card: id="0775c94c" --> Give the ideal gas equation.

   <details><summary>Answer</summary>

   $pV = nRT$, with Pa, m³ and K.

   </details>

6. <!-- card: id="333bc503" --> What is one mole?

   <details><summary>Answer</summary>

   $6.02 \times 10^{23}$ particles.

   </details>

7. <!-- card: id="9fbc6024" --> What is absolute zero?

   <details><summary>Answer</summary>

   −273 °C, or 0 K: the lowest temperature there can be.

   </details>

8. <!-- card: id="c23c7b30" --> What must you do with a gauge pressure before using a gas law?

   <details><summary>Answer</summary>

   Add the pressure of the air outside.

   </details>

## Before moving on
<!-- bite: 4dae67a3-914a-4def-b28f-7fbcd341f245 -->

You are done when you can, with the lesson closed:

- [ ] Write the general gas equation and get the three laws out of it.
- [ ] Solve one problem with each law, in kelvin.
- [ ] Sketch $p$ against $V$, and $V$ against $T$.

The laws say **what** a gas does, but not **why**. Why does air push back on your thumb at all? **Next:** [[physics/06-the-kinetic-theory-of-gases|The Kinetic Theory of Gases]].

## Related
<!-- bite: e2059dd2-a2a9-4597-95de-a5aded3b3fcc -->

- [[physics/03-errors-and-graphs|Errors and Graphs]]: how to turn Boyle's curve into a straight line
- [[thermodynamics/index|Engineering Thermodynamics]]: gases that do work in engines

## About this lesson
<!-- bite: 1dc5f462-4ac3-4abb-b85f-b2821a2899da -->

**Level:** Foundation. **Covers:** pressure, Boyle's law, Charles's law, the pressure law, absolute zero, the general gas equation, the mole and $pV = nRT$. Every answer is checked, and every picture drawn, by `scripts/diagrams/physics_102.py`.
