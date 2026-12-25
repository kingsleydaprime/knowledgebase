---
id: 7603b392-8473-4730-9c40-c3b7a50c2e78
---

# Thermal Conductivity

**A metal spoon in hot soup burns your fingers and a wooden one doesn't, because metal passes heat along far better.**

## Before you start
<!-- bite: d2c91cd9-c8a9-4c28-8729-50b2e5dc500a -->

- You know what heat is, and $Q = mL$: [[physics/04-heat-and-temperature|Heat and Temperature]].
- You know that power is energy per second, in watts (W).

**What you will be able to do after this lesson:**

1. Name the three ways in which heat travels.
2. Use the conduction equation.
3. Find the heat through a wall of two layers.
4. Find the temperature where two materials meet.

## How heat travels
<!-- bite: 55cb01c6-a6a7-41b5-85f5-c22555c21be5 -->

There are three ways:

1. **Conduction**: heat passes from molecule to molecule, and the material itself stays in place. A spoon in soup.
2. **Convection**: a warm liquid or gas moves and carries its heat along. Hot air above a fire.
3. **Radiation**: heat travels as waves and needs nothing in between. The sun on your face.

This lesson is about the first one.

![A pot on a fire: conduction through its base, convection in the water, radiation from the flames.](images/con-three.svg)

## What thermal conductivity is
<!-- bite: 03c7d295-9468-4599-b0b8-fe484eebee19 -->

Imagine a line of people who pass buckets of water. Nobody walks, but the water travels. Conduction is like that. Hot molecules shake hard and shake their neighbours. In metals, free electrons run along too, which is why metals are so good at it.

> **Conduction is the flow of heat through a material from the hotter part to the colder part, without the material itself moving along.**

> **The thermal conductivity, $k$, of a material is the heat that flows each second through each square metre of it, for a temperature gradient of 1 °C per metre.**

The **temperature gradient** is how fast the temperature falls along the way: the drop divided by the distance. Think of the slope of a hill, but for hotness.

![A bar with a hot end and a cold end; the temperature falls steadily along it.](images/con-bar.svg)

## The conduction equation
<!-- bite: 4346af6a-9b86-4c4b-b909-d3e7a003b7cb -->

Heat flows faster when

- the **area** $A$ is bigger (a wider road);
- the **temperature difference** $\theta_1 - \theta_2$ is bigger (a steeper hill);
- the **thickness** $L$ is smaller (a shorter way).

$$\begin{aligned}
\frac Qt &= \frac{kA(\theta_1 - \theta_2)}{L}
\end{aligned}$$

- $\frac Qt$ is the heat per second, in watts.
- $k$ is the thermal conductivity, in W/m K.

It holds in the **steady state**: every point has reached its final temperature and stays there. It also needs a bar whose sides lose no heat. We say that it is **lagged**, which means wrapped up.

![A slab with area A and thickness L, with one hot face and one cold face.](images/con-slab.svg)

## Good and bad conductors
<!-- bite: bc9f3bfa-af49-491d-b04f-75d340207419 -->

| Material | $k$ (W/m K), roughly | Use |
| --- | --- | --- |
| Copper | 400 | pipes, good pots |
| Aluminium | 200 | pots, engine fins |
| Steel | 50 | cookers |
| Concrete | 1.0 | walls |
| Glass | 0.8 | windows |
| Wood | 0.15 | handles |
| Foam | 0.025 | cold rooms |
| Still air | 0.025 | sweaters, double windows |

A bad conductor is called an **insulator**. Foam works because it is full of trapped, still air.

![The conductivities as bars, each step ten times the last.](images/con-k.svg)

## Worked example 1: a window with the AC on
<!-- bite: 11fc361d-23be-4cd7-97cf-65964f0fdc6c -->

**A window has an area of 1.5 m², and its glass is 4 mm thick. Its outside face is at 30 °C and its inside face is at 22 °C. For glass, $k = 0.8$ W/m K. How much heat comes in each second?**

$$\begin{aligned}
\frac Qt &= \frac{kA(\theta_1 - \theta_2)}{L} &&\text{put the values in, with L in metres} \\
&= \frac{0.8 \times 1.5 \times (30 - 22)}{0.004} &&\text{multiply the top} \\
&= \frac{9.6}{0.004} &&\text{divide} \\
&= \mathbf{2400 \text{ W}}
\end{aligned}$$

In a real room, layers of still air on both sides cut this down a lot. Even so, windows are where the cool leaks away.

![The pane with 30 °C outside, 22 °C inside and 2400 W going in.](images/con-ex1.svg)

## Worked example 2: which metal is it?
<!-- bite: 9b36680d-ff77-41dd-88ed-538287dc7184 -->

**A lagged bar is 0.50 m long with an area of $4.0 \times 10^{-4}$ m². Its ends are at 100 °C and 20 °C. It carries 25.6 W. Find $k$.**

$$\begin{aligned}
\frac Qt &= \frac{kA(\theta_1 - \theta_2)}{L} &&\text{multiply both sides by L, and divide by A(θ₁ − θ₂)} \\
k &= \frac{Q}{t} \times \frac{L}{A(\theta_1 - \theta_2)} &&\text{put the values in} \\
&= \frac{25.6 \times 0.50}{4.0 \times 10^{-4} \times 80} &&\text{multiply top and bottom} \\
&= \frac{12.8}{0.032} &&\text{divide} \\
&= \mathbf{400} \text{ W/m K}
\end{aligned}$$

The table says copper.

![The bar with its two temperatures and 25.6 W.](images/con-ex2.svg)

## Worked example 3: a boiling pot
<!-- bite: 6004aa0a-43da-4ff4-8869-b78c810dc739 -->

**Water boils in an aluminium pot, and 0.50 g turns into steam every second. The base has an area of 0.030 m² and is 3.0 mm thick. How much hotter is the outside of the base than the inside? ($L_v = 2.26 \times 10^6$ J/kg, $k = 200$ W/m K.)**

First find the heat per second that boils the water:

$$\begin{aligned}
\frac Qt &= \frac{mL_v}{t} &&\text{put the values in, with the mass in kg} \\
&= 0.50 \times 10^{-3} \times 2.26 \times 10^6 &&\text{multiply} \\
&= \mathbf{1130 \text{ W}}
\end{aligned}$$

All of it comes through the base:

$$\begin{aligned}
\frac Qt &= \frac{kA\,\Delta\theta}{L} &&\text{multiply both sides by L, and divide by kA} \\
\Delta\theta &= \frac{Q}{t} \times \frac{L}{kA} &&\text{put the values in} \\
&= \frac{1130 \times 0.0030}{200 \times 0.030} &&\text{work it out} \\
&= \mathbf{0.565 °C}
\end{aligned}$$

Only half a degree. That is how well aluminium conducts.

![The base of the pot with 1130 W going through it.](images/con-ex3.svg)

## Two layers
<!-- bite: 0f57a84b-2e71-480d-a213-1e7b0dd87e6e -->

In the steady state, the **same** heat per second goes through both layers. None of it can pile up. Rearrange the equation:

$$\begin{aligned}
\theta_1 - \theta_2 &= \frac Qt \times \frac{L}{kA} &&\text{call the last fraction R} \\
R &= \mathbf{\frac{L}{kA}}
\end{aligned}$$

> **The thermal resistance, $R$, of a layer is $\frac{L}{kA}$: the temperature difference needed for each watt.**

Layers in a row add up, like resistors in series:

$$\frac Qt = \frac{\theta_1 - \theta_2}{R_1 + R_2}$$

![A wall of two layers with a steep fall of temperature in the insulator.](images/con-two.svg)

## Worked example 4: a cold room for fish
<!-- bite: e1925d7b-b1e4-4a72-8711-0987d4ec7185 -->

**A wall of a cold room has an area of 12 m². It has 0.10 m of concrete ($k = 1.0$) and 0.05 m of foam ($k = 0.025$). It is 32 °C outside and 2 °C inside. Find the heat that gets in each second, with and without the foam.**

$$\begin{aligned}
R_1 &= \frac{L}{kA} &&\text{put the concrete in} \\
&= \frac{0.10}{1.0 \times 12} &&\text{divide} \\
&= 0.0083 \text{ K/W}
\end{aligned}$$

$$\begin{aligned}
R_2 &= \frac{L}{kA} &&\text{put the foam in} \\
&= \frac{0.05}{0.025 \times 12} &&\text{divide} \\
&= 0.1667 \text{ K/W}
\end{aligned}$$

$$\begin{aligned}
\frac Qt &= \frac{\theta_1 - \theta_2}{R_1 + R_2} &&\text{put the values in} \\
&= \frac{32 - 2}{0.0083 + 0.1667} &&\text{add, and divide} \\
&= \mathbf{171 \text{ W}}
\end{aligned}$$

Without the foam it is $\frac{30}{0.00833} = \mathbf{3600}$ **W**, which is 21 times more. A few centimetres of foam pay for themselves.

![3600 W with concrete only, and 171 W with foam.](images/con-ex4.svg)

## Worked example 5: where two bars meet
<!-- bite: d7f95920-6027-428c-ac2d-959360314708 -->

**A copper bar ($k = 400$) and a steel bar ($k = 50$) have the same length and the same area. They are joined end to end. The copper end is at 100 °C, and the steel end is at 10 °C. Find the temperature $\theta$ of the joint.**

The same heat goes through both, and $A$ and $L$ cancel:

$$\begin{aligned}
400(100 - \theta) &= 50(\theta - 10) &&\text{divide both sides by 50} \\
8(100 - \theta) &= \theta - 10 &&\text{open the bracket} \\
800 - 8\theta &= \theta - 10 &&\text{add 8θ and 10 to both sides} \\
810 &= 9\theta &&\text{divide both sides by 9} \\
\theta &= \mathbf{90 °C}
\end{aligned}$$

Most of the drop is in the steel, the poorer conductor.

![The temperature along the two bars: 100 to 90 in the copper, and 90 to 10 in the steel.](images/con-ex5.svg)

## How $k$ is measured
<!-- bite: 20b243d3-1638-4233-b01e-53c5d6d6c90b -->

- **Good conductors: Searle's bar.** A long lagged bar is heated with steam at one end and cooled with water at the other. Two thermometers in the bar give the gradient. The heat per second comes from how much the cooling water warms.
- **Bad conductors: Lees' disc.** Here little heat gets through, so we use a **thin, wide** disc. It lies between a steam chest and a metal plate.

A long bar gives a good conductor a temperature drop that you can measure. A thin disc gives a bad conductor enough heat flow to measure.

![Searle's long bar, and Lees' thin disc between a steam chest and a plate.](images/con-lab.svg)

## Common pitfalls
<!-- bite: 13d80ae5-6bb5-4e91-86cd-913546e9055f -->

- **Leaving the thickness in mm or cm.** Use metres.
- **Using the air temperature for the face of a wall.** The equation needs the temperatures of the two **faces**.
- **Adding conductivities.** Add the **resistances** $\frac{L}{kA}$, not the $k$'s.
- **Thinking that metal is colder than wood.** In one room both have the same temperature. The metal takes heat from your hand faster.
- **Using the equation before the steady state.**

## Check your understanding
<!-- bite: 5cf3fdd8-e71c-4d86-b15b-3ff9eeff9dc8 -->

1. <!-- q: mcq id="128a50de" -->
   Heat reaches the earth from the sun by

   - [ ] conduction
   - [ ] convection
   - [x] radiation
   - [ ] all three

   <details><summary>Answer</summary>

   Space is empty, and only radiation needs nothing in between.

   </details>

2. <!-- q: mcq id="4897b23c" -->
   A wall is made twice as thick. The heat through it each second

   - [ ] doubles
   - [x] halves
   - [ ] stays the same
   - [ ] falls to a quarter

   <details><summary>Answer</summary>

   $\frac Qt$ goes with $\frac1L$.

   </details>

3. <!-- q: mcq id="40999f73" -->
   Two layers in a wall are in the steady state. What is the same for both?

   - [ ] the temperature drop
   - [ ] the thermal conductivity
   - [x] the heat per second
   - [ ] the temperature gradient

   <details><summary>Answer</summary>

   Heat can't pile up between them, so what enters one must enter the other.

   </details>

4. <!-- q: gap id="6f6938a6" answers="air;insulator" -->
   A sweater keeps you warm because it traps still ___. Still air is a good ___.

   <details><summary>Answer</summary>

   The wool stops the air from moving, so there is almost no convection.

   </details>

5. <!-- q: open id="1c15c59a" -->
   The leg of a metal chair feels colder than its wooden seat. Are their temperatures different? Explain.

   <details><summary>Answer</summary>

   No. Both have the temperature of the room. Metal has a much bigger thermal conductivity, so it carries heat away from your hand faster, and your skin gets cold faster.

   </details>

## Check your understanding: worked problems
<!-- bite: 01c8a2ac-9b83-42d1-93d6-f45e37690e84 -->

1. <!-- q: exact id="753fa1ab" answer="15" -->
   A lagged bar has $k = 50$ W/m K, an area of 0.0020 m² and a length of 0.40 m. Its ends differ by 60 °C. Find the heat per second in watts.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \frac Qt &= \frac{kA\,\Delta\theta}{L} &&\text{put the values in} \\
   &= \frac{50 \times 0.0020 \times 60}{0.40} &&\text{work it out} \\
   &= \mathbf{15 \text{ W}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="4a7a6369" answer="0.2" -->
   A brick wall ($k = 0.6$ W/m K) of area 10 m² lets 450 W through when its faces differ by 15 °C. How thick is it, in metres?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \frac Qt &= \frac{kA\,\Delta\theta}{L} &&\text{swap L and Q/t} \\
   L &= \frac{kA\,\Delta\theta}{Q/t} &&\text{put the values in} \\
   &= \frac{0.6 \times 10 \times 15}{450} &&\text{work it out} \\
   &= \mathbf{0.20 \text{ m}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="782692f8" answer="250" -->
   Two layers have thermal resistances of 0.02 and 0.08 K/W. The faces differ by 25 °C. Find the heat per second in watts.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \frac Qt &= \frac{\Delta\theta}{R_1 + R_2} &&\text{put the values in} \\
   &= \frac{25}{0.02 + 0.08} &&\text{work it out} \\
   &= \mathbf{250 \text{ W}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="26eeb847" answer="54000" -->
   A bar carries 15 W. How much heat passes in one hour, in joules?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   Q &= \frac Qt \times t &&\text{put the values in, with the time in seconds} \\
   &= 15 \times 3600 &&\text{multiply} \\
   &= \mathbf{54\,000 \text{ J}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 503392d1-1331-475e-8afd-16b686ea346f -->

1. <!-- card: id="d26b5407" --> Name the three ways in which heat travels.

   <details><summary>Answer</summary>

   Conduction, convection and radiation.

   </details>

2. <!-- card: id="f2862fb1" --> What is thermal conductivity?

   <details><summary>Answer</summary>

   The heat per second through each square metre, for a temperature gradient of 1 °C per metre. Unit: W/m K.

   </details>

3. <!-- card: id="a8126496" --> Give the conduction equation.

   <details><summary>Answer</summary>

   $\frac Qt = \frac{kA(\theta_1 - \theta_2)}{L}$

   </details>

4. <!-- card: id="41a8a652" --> What is a temperature gradient?

   <details><summary>Answer</summary>

   The temperature drop divided by the distance.

   </details>

5. <!-- card: id="d86c7c73" --> What is the steady state?

   <details><summary>Answer</summary>

   Every point keeps its temperature, so the same heat flows through every cross-section.

   </details>

6. <!-- card: id="008f813c" --> What is thermal resistance?

   <details><summary>Answer</summary>

   $\frac{L}{kA}$. Layers in a row add up.

   </details>

7. <!-- card: id="dfa0b2c5" --> Why is a thin disc used for a bad conductor?

   <details><summary>Answer</summary>

   So that enough heat gets through to measure.

   </details>

## Before moving on
<!-- bite: dc3808d6-bed4-4d6e-8085-031124d3caba -->

You are done when you can, with the lesson closed:

- [ ] Write the conduction equation, and say what each letter does.
- [ ] Find the joint temperature of two bars.
- [ ] Explain why a cooler box is thick and light.

Heat always ran from hot to cold here, and only warmed things up. But in a car engine, heat pushes a two-tonne car along. **Next:** [[physics/08-the-laws-of-thermodynamics-a-first-look|The Laws of Thermodynamics 1]].

## Related
<!-- bite: 3c585a0d-f7a3-4fce-a505-e63d7545b680 -->

- [[physics/26-lab-work-3-heat|Lab Work 3: Heat]]: other experiments with heat
- [[continuum-mechanics/23-thermal-stress-and-strain|Thermal Stress and Strain]]: what uneven heat does to a solid

## About this lesson
<!-- bite: dd6767dd-e12a-40ce-8da4-0948594228e3 -->

**Level:** Foundation. **Covers:** conduction, convection and radiation, the conduction equation, thermal resistance, layers, joint temperature, and Searle's and Lees' methods. The values of $k$ are rounded. Every answer is checked, and every picture drawn, by `scripts/diagrams/physics_102.py`.
