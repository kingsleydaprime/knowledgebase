---
id: 0211f95e-fdd0-4068-9f20-9a953677f926
---

# The Laws of Thermodynamics 1: Heat, Work and Energy

**Heat that goes into a gas doesn't disappear: part of it warms the gas, and the rest does work.**

## Before you start
<!-- bite: 9a0db96a-21e1-4834-bf35-450832e1421e -->

- You know thermal equilibrium: [[physics/04-heat-and-temperature|Heat and Temperature]].
- You know $pV = nRT$: [[physics/05-the-gas-laws|The Gas Laws]].
- You know that work is force × distance, in joules.

**What you will be able to do after this lesson:**

1. State the zeroth and the first law.
2. Use $\Delta U = Q - W$ with the right signs.
3. Find the work of a gas from $p\,\Delta V$ and from a graph.
4. Tell four kinds of change apart.

## What thermodynamics is
<!-- bite: 850edd4d-bbe1-4424-bec8-f5260b564301 -->

A pot of water boils, and its lid starts to jump. Nobody touches it. The fire gave **heat**, and the steam turned some of it into **work**: it lifted the lid. The first steam engines did the same, only with a bigger lid.

> **Thermodynamics is the study of heat, work and energy, and of how one changes into another.**

Two words come up all the time:

- The **system** is the thing we look at, such as the gas in a cylinder.
- The **surroundings** are everything else.

![Steam lifts the lid of a pot: heat goes in, and work comes out.](images/law-lid.svg)

## The zeroth law
<!-- bite: 76ff8180-29a1-42c9-8fe1-2d686848f9da -->

> **The zeroth law of thermodynamics: if two bodies are each in thermal equilibrium with a third body, they are in thermal equilibrium with each other.**

It sounds too simple to be a law. But your thermometer depends on it. If the thermometer agrees with the soup, and the same thermometer agrees with the tea at the same mark, then the soup and the tea have the same temperature. They never had to touch.

It got its number late. The first and second laws already had their names when people saw that this one comes **before** them.

![Body A and body B both agree with the thermometer C, so they agree with each other.](images/law-zero.svg)

## Internal energy
<!-- bite: 7f51bc08-8500-4200-b995-6d04ba47d569 -->

> **The internal energy, $U$, of a body is the total energy of all its molecules.**

For an ideal gas it is all kinetic energy, so it depends only on the **temperature**. Remember this one line, because it solves half of the problems:

**The temperature stays the same → $\Delta U = 0$.**

The sign $\Delta$ ("delta") means "the change in".

![Internal energy: slow molecules in a cool gas, and fast ones in a warm gas.](images/law-u.svg)

## The first law
<!-- bite: 5435d61f-cd6a-4712-9844-bd94f90bae6e -->

Think of a bank account. The change in your balance is what comes in minus what goes out.

> **The first law of thermodynamics: the change in the internal energy of a system is the heat put into it minus the work it does.**

$$\Delta U = Q - W$$

| Sign | Meaning |
| --- | --- |
| $Q$ positive | heat goes **into** the gas |
| $Q$ negative | heat leaves the gas |
| $W$ positive | the gas **does** work: it expands |
| $W$ negative | work is done **on** the gas: it is squeezed |

It is only the law of conservation of energy, with heat included. Some books write $\Delta U = Q + W$. They count the work done **on** the gas. The physics is the same.

![Heat Q goes in, work W comes out, and the rest stays as internal energy.](images/law-first.svg)

## Worked example 1: heat in, work out
<!-- bite: a2c9337b-b9cb-4cdc-9c13-44d5ef456065 -->

**A gas takes in 500 J of heat, and does 200 J of work as it expands. Find the change in its internal energy.**

$$\begin{aligned}
\Delta U &= Q - W &&\text{put the values in} \\
&= 500 - 200 &&\text{subtract} \\
&= \mathbf{300 \text{ J}}
\end{aligned}$$

The answer is positive, so the gas got warmer.

![500 J in, 200 J out as work, 300 J kept.](images/law-ex1.svg)

## Worked example 2: a hot pump
<!-- bite: 42b04155-28e5-42e1-8ea3-e6fda51b1672 -->

**You push down a bicycle pump and do 60 J of work on the air inside. The air loses 15 J of heat to the metal. Find $\Delta U$.**

Work is done **on** the gas, so $W = -60$ J. Heat **leaves**, so $Q = -15$ J.

$$\begin{aligned}
\Delta U &= Q - W &&\text{put the values in, with their signs} \\
&= -15 - (-60) &&\text{two minuses make a plus} \\
&= \mathbf{45 \text{ J}}
\end{aligned}$$

The air got warmer although nobody heated it. Feel the end of a pump after ten strokes.

![60 J in as work, 15 J out as heat, 45 J kept.](images/law-ex2.svg)

## The work of a gas
<!-- bite: 81c7d999-4665-445e-b5a1-4c568702255e -->

A gas at pressure $p$ pushes a piston of area $A$ a distance $d$.

$$\begin{aligned}
W &= \text{force} \times \text{distance} &&\text{the force is pA} \\
&= pA \times d &&\text{A × d is the change in volume} \\
&= \mathbf{p\,\Delta V}
\end{aligned}$$

This holds while the pressure stays **constant**. In every case, the work is the **area under the graph** of $p$ against $V$.

![A piston moves a distance d, and the work is a rectangle under the p–V graph.](images/law-work.svg)

## Worked example 3: a rising piston
<!-- bite: 2d0ffacd-ed61-4100-a3f9-bb262cfbed7c -->

**A gas expands from 0.010 m³ to 0.015 m³ at a constant pressure of $2.0 \times 10^5$ Pa. It takes in 3500 J of heat. Find its work and $\Delta U$.**

$$\begin{aligned}
W &= p\,\Delta V &&\text{put the values in} \\
&= 2.0 \times 10^5 \times (0.015 - 0.010) &&\text{subtract, and multiply} \\
&= \mathbf{1000 \text{ J}}
\end{aligned}$$

$$\begin{aligned}
\Delta U &= Q - W &&\text{put the values in} \\
&= 3500 - 1000 &&\text{subtract} \\
&= \mathbf{2500 \text{ J}}
\end{aligned}$$

![The p–V graph: a level line, with 1000 J as the area under it.](images/law-ex3.svg)

## Four kinds of change
<!-- bite: 2c80dd24-b101-4b66-a972-fba4bbce6919 -->

| Name | What stays the same | First law becomes |
| --- | --- | --- |
| **Isothermal** | temperature | $\Delta U = 0$, so $Q = W$ |
| **Adiabatic** | no heat goes in or out | $Q = 0$, so $\Delta U = -W$ |
| **Isobaric** | pressure | $W = p\,\Delta V$ |
| **Isochoric** (also: isovolumetric) | volume | $W = 0$, so $\Delta U = Q$ |

*Iso* means "the same", *therm* is heat, *bar* is pressure and *chor* is space. An isothermal change is **slow**, so that heat has time to flow. An adiabatic one is **fast** or well wrapped.

![The four changes on one p–V graph.](images/law-four.svg)

## Worked example 4: name it, then solve it
<!-- bite: ff020a95-a7e2-474e-a7a8-0587c0e6818d -->

**(a) A gas expands quickly and does 120 J of work, with no time for heat to flow. Find $\Delta U$. (b) A gas expands slowly at a constant temperature and takes in 80 J. Find its work.**

(a) No heat flows, so it is **adiabatic**, and $Q = 0$.

$$\begin{aligned}
\Delta U &= Q - W &&\text{put the values in} \\
&= 0 - 120 &&\text{subtract} \\
&= \mathbf{-120 \text{ J}}
\end{aligned}$$

The gas cools. This is why the gas from a spray can feels cold.

(b) The temperature stays, so it is **isothermal**, and $\Delta U = 0$.

$$\begin{aligned}
\Delta U &= Q - W &&\text{put ΔU = 0 in, and add W to both sides} \\
W &= Q &&\text{put Q in} \\
&= \mathbf{80 \text{ J}}
\end{aligned}$$

![The adiabatic gas pays from its own energy; the isothermal gas passes all the heat on as work.](images/law-ex4.svg)

## Round trips
<!-- bite: ae83002f-2a5e-4f7c-a22a-46c020873e02 -->

Let a gas go through several changes and come back to where it started. Its temperature is the same as before, so $\Delta U = 0$ for the whole trip. So the **net heat** that went in equals the **net work** that came out.

> **A cycle is a series of changes that brings a gas back to its first state.**

On the $p$–$V$ graph, the net work is the **area inside the loop**.

![A closed loop on the p–V graph with its inside shaded.](images/law-cycle.svg)

## Worked example 5: a square loop
<!-- bite: 104f45c1-d19f-48f8-af6b-9500d2c32170 -->

**A gas goes round a rectangle on the $p$–$V$ graph. Its pressure goes between 100 kPa and 300 kPa, and its volume between 2 and 5 litres. Find the net work of one cycle, and the net heat.**

$$\begin{aligned}
W &= \text{height} \times \text{width} &&\text{put the values in, in Pa and m³} \\
&= (300 - 100) \times 10^3 \times (5 - 2) \times 10^{-3} &&\text{subtract} \\
&= 200 \times 3 &&\text{multiply} \\
&= \mathbf{600 \text{ J}}
\end{aligned}$$

$\Delta U = 0$ for the whole loop, so the net heat is $\mathbf{600}$ **J** too.

![The rectangle from 2 to 5 litres and from 100 to 300 kPa.](images/law-ex5.svg)

## Common pitfalls
<!-- bite: bbbacf94-3270-4bae-a794-844498b8f92d -->

- **Losing a sign.** Write "into the gas" or "out of the gas" next to each number **before** you use the formula.
- **Mixing up isothermal and adiabatic.** Isothermal: the temperature stays, and heat flows. Adiabatic: no heat flows, and the temperature changes.
- **Leaving litres with Pa.** Litres × kPa happens to give joules, but litres × Pa doesn't. Change to m³ and Pa to be safe.
- **Using $p\,\Delta V$ when the pressure changes.** Then use the area under the graph.

## Check your understanding
<!-- bite: 65ed5a36-94d0-4256-95aa-15e84450f898 -->

1. <!-- q: mcq id="67127a1a" -->
   Which law makes thermometers possible?

   - [x] the zeroth law
   - [ ] the first law
   - [ ] the second law
   - [ ] Boyle's law

   <details><summary>Answer</summary>

   It lets a third body, the thermometer, compare two others.

   </details>

2. <!-- q: mcq id="487a0235" -->
   The first law is really the law of conservation of

   - [ ] mass
   - [ ] momentum
   - [x] energy
   - [ ] heat

   <details><summary>Answer</summary>

   Heat alone isn't conserved, because part of it becomes work.

   </details>

3. <!-- q: mcq id="b9a96831" -->
   A gas is squeezed very quickly. Its temperature

   - [x] rises
   - [ ] falls
   - [ ] stays the same
   - [ ] first falls, then rises

   <details><summary>Answer</summary>

   There is no time for heat to leave, so $\Delta U = -W$. $W$ is negative, so $\Delta U$ is positive.

   </details>

4. <!-- q: gap id="59d7e859" answers="volume;zero" -->
   In an isochoric change the ___ stays the same, so the work is ___.

   <details><summary>Answer</summary>

   A gas that doesn't move anything does no work.

   </details>

5. <!-- q: open id="73a84cf5" -->
   Why does the internal energy of an ideal gas not change in an isothermal expansion, although heat goes in?

   <details><summary>Answer</summary>

   For an ideal gas the internal energy depends only on the temperature, and the temperature stays the same. All the heat that goes in leaves again as work.

   </details>

## Check your understanding: worked problems
<!-- bite: d318c269-09e8-40f9-a145-a550f9af78c0 -->

1. <!-- q: exact id="dc628737" answer="450" -->
   A gas takes in 800 J of heat and does 350 J of work. Find $\Delta U$ in joules.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \Delta U &= Q - W &&\text{put the values in} \\
   &= 800 - 350 &&\text{subtract} \\
   &= \mathbf{450 \text{ J}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="5a4e35d2" answer="-150" -->
   A piston does 400 J of work on a gas, and its internal energy rises by 250 J. Find $Q$ in joules, with its sign.

   <details><summary>Answer</summary>

   Work is done on the gas, so $W = -400$ J.

   $$\begin{aligned}
   \Delta U &= Q - W &&\text{add W to both sides} \\
   Q &= \Delta U + W &&\text{put the values in} \\
   &= 250 + (-400) &&\text{add} \\
   &= \mathbf{-150 \text{ J}}
   \end{aligned}$$

   The gas **lost** 150 J of heat.

   </details>

3. <!-- q: exact id="ce1f9522" answer="600" -->
   A gas expands by 0.0040 m³ at a constant pressure of $1.5 \times 10^5$ Pa. Find its work in joules.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   W &= p\,\Delta V &&\text{put the values in} \\
   &= 1.5 \times 10^5 \times 0.0040 &&\text{multiply} \\
   &= \mathbf{600 \text{ J}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="f84fee02" answer="300" -->
   A cycle is a rectangle between 100 and 250 kPa and between 1 and 3 litres. Find the net work of one cycle in joules.

   <details><summary>Answer</summary>

   $$\begin{aligned}
   W &= \text{height} \times \text{width} &&\text{put the values in, in Pa and m³} \\
   &= 150 \times 10^3 \times 2 \times 10^{-3} &&\text{multiply} \\
   &= \mathbf{300 \text{ J}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 135d8406-6a62-4ce2-81e5-813cf525e160 -->

1. <!-- card: id="0932da05" --> State the zeroth law.

   <details><summary>Answer</summary>

   Two bodies that are each in thermal equilibrium with a third are in thermal equilibrium with each other.

   </details>

2. <!-- card: id="af073b7c" --> State the first law.

   <details><summary>Answer</summary>

   The change in internal energy is the heat put in minus the work done by the system: $\Delta U = Q - W$.

   </details>

3. <!-- card: id="7637c841" --> What is internal energy?

   <details><summary>Answer</summary>

   The total energy of all the molecules. For an ideal gas it depends only on the temperature.

   </details>

4. <!-- card: id="85501f6c" --> Give the work of a gas at constant pressure.

   <details><summary>Answer</summary>

   $W = p\,\Delta V$

   </details>

5. <!-- card: id="3499454c" --> What is an isothermal change?

   <details><summary>Answer</summary>

   The temperature stays the same: $\Delta U = 0$ and $Q = W$.

   </details>

6. <!-- card: id="66463952" --> What is an adiabatic change?

   <details><summary>Answer</summary>

   No heat goes in or out: $Q = 0$ and $\Delta U = -W$.

   </details>

7. <!-- card: id="c2ef6c6b" --> Isobaric and isochoric?

   <details><summary>Answer</summary>

   Same pressure, and same volume.

   </details>

8. <!-- card: id="ce0146fe" --> What is the area inside a loop on a p–V graph?

   <details><summary>Answer</summary>

   The net work of one cycle.

   </details>

## Before moving on
<!-- bite: cf8416cd-0b6d-4bfe-803d-aeb757c62fbc -->

You are done when you can, with the lesson closed:

- [ ] State both laws in your own words.
- [ ] Solve a problem in which the gas is squeezed **and** loses heat.
- [ ] Draw the four changes on one graph.

The first law lets heat turn into work, joule for joule. So why does no car on earth turn **all** its petrol into motion? **Next:** [[physics/28-heat-engines-and-entropy|The Laws of Thermodynamics 2: Heat Engines and Entropy]].

## Related
<!-- bite: 4fd2b2ae-67c1-4bb4-8005-675064c37d1d -->

- [[physics/06-the-kinetic-theory-of-gases|The Kinetic Theory of Gases]]: why internal energy goes with temperature
- [[thermodynamics/index|Engineering Thermodynamics]]: the full engineering course

## About this lesson
<!-- bite: 80e19d20-e039-43c6-a27a-6e4f02f8812c -->

**Level:** Foundation. **Covers:** system and surroundings, the zeroth law, internal energy, the first law and its signs, work as $p\,\Delta V$, isothermal, adiabatic, isobaric and isochoric changes, and cycles. Every answer is checked, and every picture drawn, by `scripts/diagrams/physics_102.py`.
