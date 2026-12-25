---
id: edf66e6e-1c64-46a7-a04a-c8eeec6b6d57
---

# Gases and the Kinetic Theory

**One mole of any gas takes up the same room, so a chemist can count molecules by measuring a volume.**

## Before you start
<!-- bite: 0c06d2ab-485d-48e5-8d9f-40a14c883550 -->

- You know moles and molar mass: [[chemistry/07-chemical-equations-and-stoichiometry|Chemical Equations and Stoichiometry]].
- You know Boyle's and Charles's laws and $pV = nRT$: [[physics/05-the-gas-laws|The Gas Laws]].
- You know why a gas has pressure: [[physics/06-the-kinetic-theory-of-gases|The Kinetic Theory of Gases]].

**What you will be able to do after this lesson:**


1. Describe solids, liquids and gases by their particles.
2. Change between the volume, the moles and the mass of a gas.
3. Use Dalton's law of partial pressures and Graham's law of diffusion.
4. Say when a real gas stops behaving like an ideal one.

## The kinetic theory of matter
<!-- bite: a385f89a-b483-47ae-8bf9-25f55ae8e972 -->

> **The kinetic theory of matter says that all matter is made of tiny particles that are always moving, and that they move faster when it is hotter.**

**Kinetic** means "to do with movement".

| | Solid | Liquid | Gas |
| :--- | :--- | :--- | :--- |
| distance | touching | touching | far apart |
| order | a pattern | none | none |
| movement | they shake on the spot | they slide past each other | they fly freely |
| shape and volume | both fixed | only the volume | neither |

You can see it at work: open a bottle of perfume, and soon the whole room knows. Nobody carried it. The molecules walked.

![Particles in a solid, a liquid and a gas.](images/c08-states.svg)

## Melting and boiling
<!-- bite: 12a7b2ab-9b98-4177-a885-67167ddf0ea5 -->

Heat a solid. The particles shake harder until the pattern breaks: it **melts**. Heat the liquid. The fastest molecules get away: it **evaporates**, and in the end it **boils**.

While it melts or boils, the temperature **stays the same**, although the flame still burns. The heat goes into pulling the particles apart, and not into moving them faster.

> **A liquid boils when its vapour pressure is equal to the pressure of the air above it.**

The **vapour pressure** is the push of the vapour that leaves the liquid. On a mountain the air pushes less, so water boils below 100 °C and beans take for ever. A pressure cooker does the opposite.

![The heating curve of water with two flat parts.](images/c08-curve.svg)

## The gas equation for chemists
<!-- bite: cfa745e5-468b-46cf-b4d2-3facce053fde -->

Everything about an ideal gas is in one line:

$$pV = nRT$$

- $p$ is the pressure in Pa, and $V$ the volume in m³.
- $n$ is the number of moles, and $T$ the temperature in **kelvin**.
- $R = 8.31$ J/mol K.

If you use kPa with litres, the two thousands cancel, and $R$ is still 8.31. That is handy.

> **An ideal gas is a gas whose molecules take up no room and don't attract each other.**

No gas is perfectly ideal, but air in this room is very close.

![A cylinder with a piston and the four letters.](images/c08-ideal.svg)

## Worked example 1: a gas cylinder
<!-- bite: fdea9056-e823-4e46-b637-76a8a7bab3f9 -->

**A 12.0 dm³ cylinder holds oxygen at 27 °C and 1500 kPa. How many moles and how many grams are in it? (O = 16)**

$p = 1500$ kPa, $V = 12.0$ dm³, $R = 8.31$ J/(mol K), $T = 300$ K, $n = ?$.

$$\begin{aligned}
pV &= nRT &&\text{divide both sides by RT} \\
n &= \frac{pV}{RT} &&\text{put the values in, with T = 300 K} \\
&= \frac{1500 \times 12.0}{8.31 \times 300} &&\text{multiply 1500 by 12.0} \\
&= \frac{18\,000}{8.31 \times 300} &&\text{multiply below} \\
&= \frac{18\,000}{2493} &&\text{divide} \\
&= \mathbf{7.22 \text{ mol}}
\end{aligned}$$

$n = 7.22$ mol, $M = 32$ g/mol, $m = ?$.

$$\begin{aligned}
m &= nM &&\text{put the values in; oxygen is O₂, so M = 32} \\
&= 7.22 \times 32 &&\text{multiply} \\
&= \mathbf{231 \text{ g}}
\end{aligned}$$

![The cylinder with 7.22 mol of oxygen.](images/c08-ex1.svg)

## Avogadro's law and the molar volume
<!-- bite: 686c57bd-6ddb-43f3-85ae-56544f326460 -->

> **Avogadro's law says that equal volumes of all gases, at the same temperature and pressure, contain the same number of molecules.**

A balloon doesn't care whether it holds hydrogen or carbon dioxide. The molecules are so tiny that only their **number** counts.

> **The molar volume of a gas is 22.4 dm³ at STP.**

**STP** means standard temperature and pressure: 0 °C and 101.3 kPa (1 atm). Check it: $n = 1$ mol, $R = 8.31$ J/(mol K), $T = 273$ K, $p = 101.3$ kPa, $V = ?$.

$$\begin{aligned}
V &= \frac{nRT}{p} &&\text{put the values in} \\
&= \frac{1 \times 8.31 \times 273}{101.3} &&\text{multiply 1 by 8.31} \\
&= \frac{8.31 \times 273}{101.3} &&\text{multiply on top} \\
&= \frac{2269}{101.3} &&\text{divide} \\
&= 22.4 \text{ dm}^3
\end{aligned}$$

So for any gas at STP:

$$n = \frac{V}{22.4}$$

![Three balloons of 22.4 dm³ with three different masses.](images/c08-molar.svg)

## Worked example 2: gas from a stone
<!-- bite: d8090167-d13c-49a9-ab2a-13f3a154a424 -->

**What volume of $\text{CO}_2$ at STP comes from 25 g of limestone in acid? (Ca = 40, C = 12, O = 16)**

$$\text{CaCO}_3 + 2\,\text{HCl} \rightarrow \text{CaCl}_2 + \text{H}_2\text{O} + \text{CO}_2$$

$m = 25$ g, $M = 100$ g/mol, $n = ?$.

$$\begin{aligned}
n &= \frac mM &&\text{put limestone in} \\
&= \frac{25}{100} &&\text{divide} \\
&= 0.25 \text{ mol}
\end{aligned}$$

1 mole of limestone gives 1 mole of gas.

$n = 0.25$ mol, $V = ?$.

$$\begin{aligned}
V &= n \times 22.4 &&\text{put the moles in} \\
&= 0.25 \times 22.4 &&\text{multiply} \\
&= \mathbf{5.6 \text{ dm}^3}
\end{aligned}$$

![A flask with limestone and a syringe that fills with gas.](images/c08-ex2.svg)

## The density and the molar mass of a gas
<!-- bite: d9156a68-171b-49f9-b2a9-06225b1d90f9 -->

Put $n = \dfrac mM$ into $pV = nRT$, and solve for $\dfrac mV$, the density:

$$\rho = \frac{pM}{RT}$$

So a **heavier** molecule makes a denser gas, and a **hot** gas is thin. Hot air rises for this reason. And $\text{CO}_2$ (44) sinks in air (29), so it lies like a blanket on a fire.

![Balloons: hydrogen and helium rise, carbon dioxide sinks.](images/c08-density.svg)

## Worked example 3: which gas is it?
<!-- bite: 2c58bb21-aa8a-40b5-a659-f043dd908a2a -->

**A gas has a density of 1.96 g/dm³ at STP. Find its molar mass. Is it $\text{O}_2$, $\text{CO}_2$ or $\text{SO}_2$?**

$\rho = 1.96$ g/dm³, $M = ?$.

$$\begin{aligned}
M &= \rho \times 22.4 &&\text{put the density in; 22.4 dm³ hold one mole} \\
&= 1.96 \times 22.4 &&\text{multiply} \\
&= \mathbf{43.9 \text{ g/mol}}
\end{aligned}$$

$\text{O}_2$ has 32, $\text{CO}_2$ has 44 and $\text{SO}_2$ has 64. It is **carbon dioxide**.

![A scale of molar masses with the result at 43.9.](images/c08-ex3.svg)

## Dalton's law of partial pressures
<!-- bite: a42fd583-435f-446a-88f8-196fe49f8974 -->

In a mixture, each gas pushes as if it were alone.

> **Dalton's law says that the total pressure of a mixture of gases is the sum of the partial pressures of the gases.**

> **The partial pressure of a gas is the pressure it would have if it filled the whole container alone.**

$$p_A = x_A\,p \qquad x_A = \frac{n_A}{n}$$

$x_A$ is the **mole fraction**: the share of gas A among all the molecules.

![Two gases alone, and together in the same box: the pressures add up.](images/c08-dalton.svg)

## Worked example 4: air for a diver
<!-- bite: 8d9eeb88-c102-4de2-9216-febf1fc1f766 -->

**A tank holds 2.0 mol of oxygen and 6.0 mol of nitrogen at 400 kPa. Find both partial pressures.**

$n_{\text{O}} = 2.0$ mol, $n = 8.0$ mol, $x_{\text{O}} = ?$.

$$\begin{aligned}
x_{\text{O}} &= \frac{n_{\text{O}}}{n} &&\text{put the values in} \\
&= \frac{2.0}{8.0} &&\text{divide} \\
&= 0.25
\end{aligned}$$

$x_{\text{O}} = 0.25$, $p = 400$ kPa, $p_{\text{O}} = ?$.

$$\begin{aligned}
p_{\text{O}} &= x_{\text{O}}\,p &&\text{put the values in} \\
&= 0.25 \times 400 &&\text{multiply} \\
&= \mathbf{100 \text{ kPa}}
\end{aligned}$$

$p = 400$ kPa, $p_{\text{O}} = 100$ kPa, $p_{\text{N}} = ?$.

$$\begin{aligned}
p_{\text{N}} &= p - p_{\text{O}} &&\text{put the values in} \\
&= 400 - 100 &&\text{subtract} \\
&= \mathbf{300 \text{ kPa}}
\end{aligned}$$

![A bar of 400 kPa split into 100 and 300.](images/c08-ex4.svg)

## Diffusion and Graham's law
<!-- bite: e6c3dc40-6e17-4ba9-9bf1-3c8b13115354 -->

> **Diffusion is the spreading of a substance through another because its particles move. Effusion is the escape of a gas through a tiny hole.**

At the same temperature all molecules have the same average kinetic energy. So the light ones must be **faster**.

> **Graham's law says that the rate of diffusion of a gas is inversely proportional to the square root of its molar mass.**

$$\frac{r_1}{r_2} = \sqrt{\frac{M_2}{M_1}}$$

**Inversely proportional** means that when one grows, the other gets smaller. Look at the numbers: they change places.

A helium balloon is flat after a day, and one with air lasts a week. Now you know who escapes first.

![Light molecules leave through a hole faster than heavy ones.](images/c08-graham.svg)

## Worked example 5: the race in a tube
<!-- bite: 15b1fd4b-2442-46c8-9728-da93059e7bd6 -->

**Ammonia ($M = 17$) and hydrogen chloride ($M = 36.5$) start at the two ends of a glass tube. How many times as fast is ammonia? Where does the white ring form?**

$M_2 = 36.5$ g/mol, $M_1 = 17$ g/mol, $\frac{r_1}{r_2} = ?$.

$$\begin{aligned}
\frac{r_1}{r_2} &= \sqrt{\frac{M_2}{M_1}} &&\text{put ammonia on top} \\
&= \sqrt{\frac{36.5}{17}} &&\text{divide} \\
&= \sqrt{2.147} &&\text{take the square root} \\
&= \mathbf{1.47}
\end{aligned}$$

Ammonia gets 1.47 times as far. So the ring of $\text{NH}_4\text{Cl}$ forms **nearer to the $\text{HCl}$ end**. In a tube of 100 cm it stands at $\frac{1.47}{2.47} \times 100 = 59.5$ cm from the ammonia.

![The tube with the white ring nearer to the hydrogen chloride.](images/c08-ex5.svg)

## Real gases
<!-- bite: 03059810-dd96-4d77-b455-344ab15c720a -->

An ideal gas never turns liquid. Real gases do. So something in the model is not quite true:

1. Real molecules **take up room**. At a very high pressure this matters.
2. Real molecules **attract each other**. When it is cold and they are slow, this matters.

So a gas is most ideal at **low pressure and high temperature**. Van der Waals mended the equation:

$$\left(p + \frac{an^2}{V^2}\right)(V - nb) = nRT$$

- $a$ corrects the attraction. It is big for sticky molecules like water.
- $b$ corrects the room that the molecules take.

![Few fast molecules behave well, crowded slow ones stick.](images/c08-real.svg)

## Worked example 6: how wrong is the ideal gas?
<!-- bite: 4728f2e3-6334-418e-8d7b-de88446aea09 -->

**1.00 mol of $\text{CO}_2$ is squeezed into 0.500 dm³ at 300 K. Find the pressure (a) from $pV = nRT$, and (b) from van der Waals, with $a = 364$ kPa dm$^6$/mol$^2$ and $b = 0.0427$ dm³/mol.**

$n = 1.00$ mol, $R = 8.31$ J/(mol K), $T = 300$ K, $V = 0.500$ dm³, $p = ?$.

$$\begin{aligned}
p &= \frac{nRT}{V} &&\text{put the values in} \\
&= \frac{1.00 \times 8.31 \times 300}{0.500} &&\text{multiply 1.00 by 8.31} \\
&= \frac{8.31 \times 300}{0.500} &&\text{multiply on top} \\
&= \frac{2493}{0.500} &&\text{divide} \\
&= \mathbf{4990 \text{ kPa}}
\end{aligned}$$

$n = 1.00$ mol, $nRT = 2493$ kPa dm³, $V = 0.500$ dm³, $a = 364$ kPa dm⁶/mol², $b = 0.0427$ dm³/mol, $p = ?$.

$$\begin{aligned}
p &= \frac{nRT}{V - nb} - \frac{an^2}{V^2} &&\text{put the values in; n is 1.00} \\
&= \frac{2493}{0.500 - 0.0427} - \frac{364}{0.500^2} &&\text{subtract below} \\
&= \frac{2493}{0.4573} - \frac{364}{0.500^2} &&\text{divide 2493 by 0.4573} \\
&= 5452 - \frac{364}{0.500^2} &&\text{square 0.500} \\
&= 5452 - \frac{364}{0.250} &&\text{divide} \\
&= 5452 - 1456 &&\text{subtract} \\
&= \mathbf{4000 \text{ kPa}}
\end{aligned}$$

The ideal gas promises about 25% too much, because $\text{CO}_2$ molecules pull each other.

![The two pressures as bars.](images/c08-ex6.svg)

## Common pitfalls
<!-- bite: 3e15d0a0-4f23-4331-a3b6-9a3dec9ff3c1 -->

- **Celsius in the gas equation.** Add 273 first.
- **22.4 dm³ at room temperature.** That is for 0 °C. At 25 °C it is about 24.5 dm³.
- **$M = 16$ for oxygen gas.** It is $\text{O}_2$: 32.
- **Turning Graham's fraction the wrong way.** Ask: is the light one faster? It must be.
- **"The temperature rises while water boils."** It stays at 100 °C.

## Check your understanding
<!-- bite: ca9fb635-5a09-458e-b8b7-35645896f0d4 -->

1. <!-- q: mcq id="a5c22f25" -->
   A gas behaves most like an ideal gas at

   - [ ] high pressure and low temperature
   - [ ] high pressure and high temperature
   - [ ] low pressure and low temperature
   - [x] low pressure and high temperature

   <details><summary>Answer</summary>

   Then the molecules are far apart, and too fast to stick.

   </details>

2. <!-- q: mcq id="590bf832" -->
   Which gas diffuses fastest? (H = 1, C = 12, N = 14, O = 16)

   - [ ] $\text{O}_2$
   - [ ] $\text{N}_2$
   - [x] $\text{CH}_4$
   - [ ] $\text{CO}_2$

   <details><summary>Answer</summary>

   It has the smallest molar mass: 16.

   </details>

3. <!-- q: gap id="df3e3482" answers="22.4" -->
   At STP one mole of any gas has a volume of ___ dm³.

   <details><summary>Answer</summary>

   STP is 0 °C and 101.3 kPa.

   </details>

4. <!-- q: open id="d4a506e3" -->
   Why does water boil below 100 °C on a high mountain?

   <details><summary>Answer</summary>

   The air pressure is lower there. Water boils as soon as its vapour pressure is equal to the air pressure, so a lower temperature is enough.

   </details>

## Check your understanding: worked problems
<!-- bite: 9d707557-e9b8-476e-9199-17ff74160c50 -->

1. <!-- q: exact id="676b5b3d" answer="11.2" -->
   Find the volume of 14 g of nitrogen gas at STP, in dm³. (N = 14, molar volume 22.4 dm³)

   <details><summary>Answer</summary>

   $m = 14$ g, $M = 28$ g/mol, $n = ?$.

   $$\begin{aligned}
   n &= \frac mM &&\text{put the values in; nitrogen is N₂} \\
   &= \frac{14}{28} &&\text{divide} \\
   &= 0.50 \text{ mol}
   \end{aligned}$$

   $n = 0.50$ mol, $V = ?$.

   $$\begin{aligned}
   V &= n \times 22.4 &&\text{put the moles in} \\
   &= 0.50 \times 22.4 &&\text{multiply} \\
   &= \mathbf{11.2 \text{ dm}^3}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="3e28e434" answer="4.0" -->
   Find how many times as fast hydrogen ($M = 2$) diffuses as oxygen ($M = 32$).

   <details><summary>Answer</summary>

   $M_2 = 32$ g/mol, $M_1 = 2$ g/mol, $\frac{r_1}{r_2} = ?$.

   $$\begin{aligned}
\frac{r_1}{r_2} &= \sqrt{\frac{M_2}{M_1}} &&\text{put hydrogen on top} \\
&= \sqrt{\frac{32}{2}} &&\text{divide} \\
&= \sqrt{16} &&\text{take the square root} \\
&= \mathbf{4.0}
\end{aligned}$$

   </details>

3. <!-- q: exact id="a0c4a0bc" answer="60" -->
   A mixture of 3.0 mol of helium and 2.0 mol of argon has a pressure of 100 kPa. Find the partial pressure of helium in kPa.

   <details><summary>Answer</summary>

   $n_{\text{He}} = 3.0$ mol, $n_{\text{Ar}} = 2.0$ mol, so $n = 5.0$ mol; $p = 100$ kPa, $p_A = ?$.

   $$\begin{aligned}
p_A &= x_A\,p &&\text{put the values in} \\
&= \frac{3.0}{5.0} \times 100 &&\text{divide} \\
&= 0.6 \times 100 &&\text{multiply} \\
&= \mathbf{60 \text{ kPa}}
\end{aligned}$$

   </details>

4. <!-- q: exact id="dc6f0cd0" answer="64" sigfigs="2" -->
   0.80 g of a gas takes up 0.280 dm³ at STP. Find its molar mass in g/mol. (molar volume 22.4 dm³)

   <details><summary>Answer</summary>

   $V = 0.280$ dm³, $n = ?$.

   $$\begin{aligned}
   n &= \frac{V}{22.4} &&\text{put the volume in} \\
   &= \frac{0.280}{22.4} &&\text{divide} \\
   &= 0.0125 \text{ mol}
   \end{aligned}$$

   $m = 0.80$ g, $n = 0.0125$ mol, $M = ?$.

   $$\begin{aligned}
   M &= \frac mn &&\text{put the values in} \\
   &= \frac{0.80}{0.0125} &&\text{divide} \\
   &= \mathbf{64 \text{ g/mol}}
   \end{aligned}$$

   It is $\text{SO}_2$.

   </details>

## Flashcards
<!-- bite: 389544ca-6178-4d81-9285-8e0b8f6b60f0 -->

1. <!-- card: id="50996dd3" --> What does the kinetic theory of matter say?

   <details><summary>Answer</summary>

   All matter is made of tiny moving particles, which move faster when it is hotter.

   </details>

2. <!-- card: id="c794203c" --> When does a liquid boil?

   <details><summary>Answer</summary>

   When its vapour pressure is equal to the pressure above it.

   </details>

3. <!-- card: id="df144a97" --> What does Avogadro's law say?

   <details><summary>Answer</summary>

   Equal volumes of gases at the same temperature and pressure hold the same number of molecules.

   </details>

4. <!-- card: id="2d9d12bd" --> What is the molar volume at STP?

   <details><summary>Answer</summary>

   22.4 dm³.

   </details>

5. <!-- card: id="b5e0261a" --> What does Dalton's law say?

   <details><summary>Answer</summary>

   The total pressure is the sum of the partial pressures.

   </details>

6. <!-- card: id="e5e948eb" --> What does Graham's law say?

   <details><summary>Answer</summary>

   The rate of diffusion is inversely proportional to the square root of the molar mass.

   </details>

7. <!-- card: id="880edc4e" --> When is a real gas nearly ideal?

   <details><summary>Answer</summary>

   At low pressure and high temperature.

   </details>

## Before moving on
<!-- bite: 1f6145b8-e73a-4d32-b742-2e76c84fb800 -->

You are done when you can, with the lesson closed:


- [ ] Go from grams of a gas to its volume at STP.
- [ ] Split a total pressure into partial pressures.
- [ ] Say what $a$ and $b$ mend in van der Waals' equation.

Methane and oxygen are only two gases, until you strike a match. Where does all that heat come from? **Next:** [[chemistry/09-thermochemistry|Thermochemistry]].

## Related
<!-- bite: 014757e1-327c-458e-aaa7-140ff22db2eb -->

- [[chemistry/10-rates-of-reaction|Rates of Reaction]]: why molecules must hit hard to react
- [[physics/06-the-kinetic-theory-of-gases|The Kinetic Theory of Gases]]: the pressure worked out from single molecules

## About this lesson
<!-- bite: 72355c9c-5375-4618-9ec7-b7defef838cd -->

**Level:** Foundation. **Covers:** the kinetic theory of matter, melting, boiling and vapour pressure, the ideal gas equation in chemistry, Avogadro's law and the molar volume, gas density, Dalton's law, diffusion and Graham's law, and real gases. Every answer is checked, and every picture drawn, by `scripts/diagrams/chemistry_102.py`.
