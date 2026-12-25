---
id: 9a3deb32-7217-4127-a7e7-b36ad215d723
---

# Rates of Reaction

**Molecules react only when they hit each other hard enough and the right way round, so everything that gives more good hits speeds a reaction up.**

## Before you start
<!-- bite: 8587a73c-57b7-434b-aee4-156471510353 -->

- You know moles and concentration: [[chemistry/07-chemical-equations-and-stoichiometry|Chemical Equations and Stoichiometry]].
- You know exothermic reactions and energy pictures: [[chemistry/09-thermochemistry|Thermochemistry]].

**What you will be able to do after this lesson:**


1. Find the rate of a reaction from a graph or a table.
2. Explain with collisions what speeds a reaction up.
3. Find a rate law from experiments, and use the half-life of a first-order reaction.
4. Use the Arrhenius equation.

## What the rate is
<!-- bite: 99d026e5-1d6c-4696-942d-729ed2985fff -->

A nail rusts for years. Petrol burns in a blink. Both are the same kind of reaction, with oxygen. Only the speed differs.

> **The rate of a reaction is the change in the concentration of a reactant or a product in unit time.**

$$\text{rate} = \frac{\text{change in concentration}}{\text{time}}$$

Its unit is mol/dm³ s. You can also follow the volume of a gas, or the mass that is lost.

![A rusting nail and a flame: slow and fast.](images/c10-what.svg)

## Reading the graph
<!-- bite: 13b4e673-6104-4b42-a11b-d9c363836309 -->

Plot the amount of product against time. The curve is **steep** at first, and then gets **flat**.

- Steep means fast. At the start there are many reactant molecules.
- Flat means finished. One reactant is used up.

The rate at one moment is the **slope of the tangent** there. (A tangent is a straight line that just touches the curve.)

![The volume of gas against time, steep first and flat at the end.](images/c10-graph.svg)

## Worked example 1: the rate in the first minute
<!-- bite: 0bc487b9-cbe0-4020-9580-0753492ba429 -->

**Zinc and acid give 48 cm³ of hydrogen in the first 60 s, and 12 cm³ more in the next 60 s. Find the average rate in each minute.**

$\text{volume} = 48$ cm³, $\text{time} = 60$ s, $\text{rate} = ?$.

$$\begin{aligned}
\text{rate} &= \frac{\text{volume}}{\text{time}} &&\text{put the first minute in} \\
&= \frac{48}{60} &&\text{divide} \\
&= \mathbf{0.80 \text{ cm}^3\text{/s}}
\end{aligned}$$

$\text{volume} = 12$ cm³, $\text{time} = 60$ s, $\text{rate} = ?$.

$$\begin{aligned}
\text{rate} &= \frac{\text{volume}}{\text{time}} &&\text{put the second minute in} \\
&= \frac{12}{60} &&\text{divide} \\
&= \mathbf{0.20 \text{ cm}^3\text{/s}}
\end{aligned}$$

The reaction is slower, because much of the acid is gone.

![Two chords on the curve, a steep one and a flat one.](images/c10-ex1.svg)

## Collision theory
<!-- bite: debd61eb-1c29-4e34-aa3f-c4feae454f4b -->

> **Collision theory says that particles react only when they collide with enough energy and in the right position.**

A **collision** is a hit. Think of a key and a lock. You must push it in (enough energy) and hold it the right way round (position). Most hits do nothing.

> **The activation energy $E_a$ is the smallest energy that colliding particles need in order to react.**

It is a hill between the reactants and the products. Your chair would love to burn, but it sits behind this hill. A match pushes the first molecules over. Then their heat pushes the next ones.

![The energy hill between reactants and products.](images/c10-hill.svg)

## Five things that change the rate
<!-- bite: d55fc169-1112-4dec-a5c3-a516e4f8fa64 -->

| Change | Why it is faster |
| :--- | :--- |
| more **concentration** | more particles in the same room, more hits |
| more **pressure** (gases) | the same |
| more **surface** (powder, not lumps) | more places to hit |
| more **temperature** | the particles are faster, and **far more** of them have enough energy |
| a **catalyst** | it opens a lower hill |

That is why you cut yam into small pieces, put fish in the fridge, and why the dust in a flour mill can explode.

![Few and many particles, a lump and a powder.](images/c10-factors.svg)

## What a catalyst does
<!-- bite: 30ee4591-f428-4526-a5ed-a721899f3bfd -->

> **A catalyst is a substance that speeds up a reaction and is not used up by it.**

It gives another route with a **lower activation energy**, like a tunnel through the hill. It doesn't change $\Delta H$, and it doesn't give more product. You only get it sooner.

- Iron, for making ammonia.
- Platinum in the exhaust of a car.
- **Enzymes**, the catalysts of living things. The spit in your mouth begins to digest bread. Chew it for a minute, and it gets sweet.

![The hill with and without a catalyst.](images/c10-catalyst.svg)

## The rate law
<!-- bite: fa443a8a-1bd3-4a2a-831e-4f84ed747ee5 -->

How much faster does it go with twice the concentration? Only an experiment can tell.

> **The rate law shows how the rate depends on the concentrations of the reactants.**

$$\text{rate} = k[A]^x[B]^y$$

- $[A]$ means "the concentration of A".
- $k$ is the **rate constant**. It is bigger when it is hotter.
- $x$ and $y$ are the **orders**. $x + y$ is the **total order**.

| Order | Double $[A]$, and the rate |
| :-: | :--- |
| 0 | stays the same |
| 1 | doubles |
| 2 | becomes 4 times as big |

**The orders are not the numbers in the equation.** You must measure them.

![Three lines: order 0, 1 and 2.](images/c10-orders.svg)

## Worked example 2: find the rate law
<!-- bite: 7c25736b-a35c-4734-acf7-81c24dd9f28c -->

**Find the orders, the rate law and $k$ from this table.**

| Run | $[A]$ in mol/dm³ | $[B]$ in mol/dm³ | Rate in mol/dm³ s |
| :-: | :-: | :-: | :-: |
| 1 | 0.10 | 0.10 | 0.0020 |
| 2 | 0.20 | 0.10 | 0.0080 |
| 3 | 0.10 | 0.20 | 0.0040 |

- Runs 1 and 2: only $[A]$ doubles. The rate becomes $\frac{0.0080}{0.0020} = 4 = 2^2$ times as big. So $x = \mathbf{2}$.
- Runs 1 and 3: only $[B]$ doubles. The rate becomes $\frac{0.0040}{0.0020} = 2 = 2^1$ times as big. So $y = \mathbf{1}$.

The rate law is $\text{rate} = k[A]^2[B]$, of total order 3.

$\text{rate} = 0.0020$ mol/dm³ s, $\lbrack A\rbrack = 0.10$ mol/dm³, $\lbrack B\rbrack = 0.10$ mol/dm³, $k = ?$.

$$\begin{aligned}
\text{rate} &= k\lbrack A\rbrack ^2\lbrack B\rbrack &&\text{divide both sides by [A]²[B]} \\
k &= \frac{\text{rate}}{\lbrack A\rbrack ^2\lbrack B\rbrack } &&\text{put run 1 in} \\
&= \frac{0.0020}{0.10^2 \times 0.10} &&\text{square 0.10} \\
&= \frac{0.0020}{0.010 \times 0.10} &&\text{multiply below} \\
&= \frac{0.0020}{0.0010} &&\text{divide} \\
&= \mathbf{2.0} \text{ dm}^6\text{/mol}^2\text{ s}
\end{aligned}$$

![Bars for the three runs.](images/c10-ex2.svg)

## First-order reactions and the half-life
<!-- bite: 2d4a8c8e-d105-4beb-980d-de0ab0bf34e6 -->

In a **first-order** reaction the rate goes with what is left. So the same **share** disappears in each minute:

$$[A] = [A]_0e^{-kt}$$

- $[A]_0$ is the concentration at the start.

> **The half-life $t_{1/2}$ is the time in which half of the reactant is used up.**

For first order it is always the same, whether you begin with a lot or a little:

$$t_{1/2} = \frac{\ln 2}{k} = \frac{0.693}{k}$$

Your body clears many medicines like this. That is why you take a tablet every eight hours.

![The curve halves after each half-life.](images/c10-half.svg)

## Worked example 3: a medicine in the blood
<!-- bite: a6e7512b-62ce-4a0f-8659-ff792040dde9 -->

**A medicine disappears by first order with $k = 0.231$ per hour. Find its half-life. What share is left after 6 hours?**

$k = 0.231$ per hour, $t_{1/2} = ?$.

$$\begin{aligned}
t_{1/2} &= \frac{0.693}{k} &&\text{put k in} \\
&= \frac{0.693}{0.231} &&\text{divide} \\
&= \mathbf{3.0 \text{ h}}
\end{aligned}$$

$k = 0.231$ per hour, $t = 6$ hours, $\frac{\lbrack A\rbrack }{\lbrack A\rbrack _0} = ?$.

$$\begin{aligned}
\frac{\lbrack A\rbrack }{\lbrack A\rbrack _0} &= e^{-kt} &&\text{put the values in} \\
&= e^{-0.231 \times 6} &&\text{multiply in the power} \\
&= e^{-1.386} &&\text{work out the power} \\
&= \mathbf{0.25}
\end{aligned}$$

That fits: 6 hours are two half-lives, and $\frac12 \times \frac12 = \frac14$.

![The medicine falls to a half and then to a quarter.](images/c10-ex3.svg)

## Temperature and the Arrhenius equation
<!-- bite: f7659070-2b27-4fe5-96a7-8f80ef24e4b1 -->

A rule of thumb says that 10 degrees more make a reaction about **twice** as fast. Why so much? The molecules hit only a little more often. But the number that can cross the hill grows very quickly.

$$k = Ae^{-E_a/RT}$$

- $A$ is a constant for the reaction. It counts the hits that have the right position.
- $E_a$ is in J/mol, $R = 8.31$ J/mol K, and $T$ is in kelvin.
- $e^{-E_a/RT}$ is the share of the hits with enough energy.

For two temperatures:

$$\ln\frac{k_2}{k_1} = \frac{E_a}{R}\left(\frac{1}{T_1} - \frac{1}{T_2}\right)$$

![The energies of the molecules at two temperatures: more of them pass the hill when it is hot.](images/c10-arrhenius.svg)

## Worked example 4: how high is the hill?
<!-- bite: ed9da154-c074-4314-b8c8-d401a9f0d55c -->

**A reaction is twice as fast at 308 K as at 298 K. Find its activation energy.**

$\frac{k_2}{k_1} = 2$, $T_1 = 298$ K, $T_2 = 308$ K, $R = 8.31$ J/(mol K), $E_a = ?$.

$$\begin{aligned}
\ln\frac{k_2}{k_1} &= \frac{E_a}{R}\left(\frac{1}{T_1} - \frac{1}{T_2}\right) &&\text{put the values in} \\
\ln 2 &= \frac{E_a}{8.31}\left(\frac{1}{298} - \frac{1}{308}\right) &&\text{take ln on the left} \\
0.6931 &= \frac{E_a}{8.31}\left(\frac{1}{298} - \frac{1}{308}\right) &&\text{divide 1 by 298} \\
0.6931 &= \frac{E_a}{8.31}\left(3.3557 \times 10^{-3} - \frac{1}{308}\right) &&\text{divide 1 by 308} \\
0.6931 &= \frac{E_a}{8.31}(3.3557 \times 10^{-3} - 3.2468 \times 10^{-3}) &&\text{subtract in the bracket} \\
0.6931 &= \frac{E_a}{8.31} \times 1.089 \times 10^{-4} &&\text{multiply both sides by 8.31} \\
5.76 &= E_a \times 1.089 \times 10^{-4} &&\text{divide both sides by the number after E_a} \\
E_a &= \frac{5.76}{1.089 \times 10^{-4}} &&\text{divide} \\
&= \mathbf{5.29 \times 10^4 \text{ J/mol}}
\end{aligned}$$

That is 52.9 kJ/mol.

![Two temperatures, and a rate that doubles.](images/c10-ex4.svg)

## Worked example 5: milk in the heat
<!-- bite: 884e07bd-0f46-45ce-99ab-3ac7f43d2e20 -->

**Milk turns sour with $E_a = 75$ kJ/mol. How many times as fast does it go at 30 °C (303 K) as in a fridge at 4 °C (277 K)?**

$E_a = 75\,000$ J/mol, $R = 8.31$ J/(mol K), $T_1 = 277$ K, $T_2 = 303$ K, $\frac{k_2}{k_1} = ?$.

$$\begin{aligned}
\ln\frac{k_2}{k_1} &= \frac{E_a}{R}\left(\frac{1}{T_1} - \frac{1}{T_2}\right) &&\text{put the values in} \\
&= \frac{75\,000}{8.31}\left(\frac{1}{277} - \frac{1}{303}\right) &&\text{divide 75 000 by 8.31} \\
&= 9025.3 \left(\frac{1}{277} - \frac{1}{303}\right) &&\text{divide 1 by 277} \\
&= 9025.3 \left(0.0036101 - \frac{1}{303}\right) &&\text{divide 1 by 303} \\
&= 9025.3 (0.0036101 - 0.0033003) &&\text{subtract in the bracket} \\
&= 9025.3 \times 3.098 \times 10^{-4} &&\text{multiply} \\
&= 2.796 &&\text{take e to this power} \\
\frac{k_2}{k_1} &= \mathbf{16.4}
\end{aligned}$$

So one hour on the table is like 16 hours in the fridge.

![Two bars: 1 in the fridge and 16.4 on the table.](images/c10-ex5.svg)

## The steps behind a reaction
<!-- bite: 7ca29585-38f0-480f-b271-9d46ec9ebb6a -->

Most reactions don't happen in one hit. They take a few simple steps, called the **mechanism**.

> **The rate-determining step is the slowest step of a mechanism. It decides the rate of the whole reaction.**

Ten people wash plates, and one person dries them. How fast is the kitchen? As fast as the one who dries.

This is why the rate law can look different from the equation: it shows only who takes part up to the slow step.

![A fast pipe, a narrow pipe and a fast pipe.](images/c10-steps.svg)

## Common pitfalls
<!-- bite: e5f0631e-3369-4f8d-b8e4-02c5bbd70b48 -->

- **Reading the orders off the equation.** They come from experiments.
- **"A catalyst gives more product."** It only gives it sooner.
- **"Hotter is faster only because there are more hits."** The energy of the hits matters far more.
- **Kilojoules with $R = 8.31$.** Change $E_a$ into joules.
- **Changing two concentrations at once.** Compare two runs in which only **one** changes.

## Check your understanding
<!-- bite: 1580e64a-03e2-4342-85fa-4aae54d7aab4 -->

1. <!-- q: mcq id="523daf83" -->
   Powdered marble reacts faster with acid than lumps because it has

   - [ ] a lower activation energy
   - [x] a bigger surface
   - [ ] a higher temperature
   - [ ] more moles

   <details><summary>Answer</summary>

   The acid can hit only what it can touch.

   </details>

2. <!-- q: mcq id="3abd2684" -->
   You double $[A]$, and the rate becomes 4 times as big. The order in A is

   - [ ] 0
   - [ ] 1
   - [x] 2
   - [ ] 4

   <details><summary>Answer</summary>

   $2^2 = 4$.

   </details>

3. <!-- q: mcq id="72ca30f9" -->
   A catalyst

   - [ ] raises $\Delta H$
   - [x] lowers the activation energy
   - [ ] is used up
   - [ ] gives more product

   <details><summary>Answer</summary>

   It opens another route with a lower hill.

   </details>

4. <!-- q: open id="6a6fd896" -->
   Why does wood not burn by itself in the air, although burning gives out heat?

   <details><summary>Answer</summary>

   The molecules first have to cross the activation energy. At room temperature almost none has enough. A flame gives the first ones the push.

   </details>

## Check your understanding: worked problems
<!-- bite: b0dc069c-4619-4f49-b3c1-e5680a1ebb44 -->

1. <!-- q: exact id="f9c6760f" answer="0.0050" -->
   The concentration of a reactant falls from 0.80 to 0.50 mol/dm³ in 60 s. Find the average rate in mol/dm³ s.

   <details><summary>Answer</summary>

   concentration at first $= 0.80$, at the end $= 0.50$ mol/dm³, time $= 60$ s, $\text{rate} = ?$.

   $$\begin{aligned}
   \text{rate} &= \frac{\text{change in concentration}}{\text{time}} &&\text{put the values in} \\
   &= \frac{0.80 - 0.50}{60} &&\text{subtract on top} \\
   &= \frac{0.30}{60} &&\text{divide} \\
   &= \mathbf{0.0050 \text{ mol/dm}^3\text{ s}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="18276b82" answer="0.018" -->
   A reaction has $\text{rate} = k[A][B]^2$ with $k = 1.5$. Find the rate at $[A] = 0.30$ and $[B] = 0.20$ mol/dm³, in mol/dm³ s.

   <details><summary>Answer</summary>

   $k = 1.5$ dm⁶/mol² s, $\lbrack A\rbrack = 0.30$ mol/dm³, $\lbrack B\rbrack = 0.20$ mol/dm³, $\text{rate} = ?$.

   $$\begin{aligned}
   \text{rate} &= k\lbrack A\rbrack \lbrack B\rbrack ^2 &&\text{put the values in} \\
   &= 1.5 \times 0.30 \times 0.20^2 &&\text{square 0.20} \\
   &= 1.5 \times 0.30 \times 0.040 &&\text{multiply 1.5 by 0.30} \\
   &= 0.45 \times 0.040 &&\text{multiply} \\
   &= \mathbf{0.018 \text{ mol/dm}^3\text{ s}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="ab7cfb16" answer="12.5" -->
   A first-order reaction has a half-life of 20 minutes. What percentage of the reactant is left after 60 minutes?

   <details><summary>Answer</summary>

   60 minutes are 3 half-lives.

   $n = 3$, $\frac{N}{N_0} = ?$.

   $$\begin{aligned}
   \frac{N}{N_0} &= \left(\frac12\right)^n &&\text{put n in} \\
   &= \left(\frac12\right)^3 &&\text{cube one half} \\
   &= \frac18 &&\text{divide} \\
   &= 0.125 &&\text{multiply by 100 to get per cent} \\
   &= \mathbf{12.5\%}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="7dc4313a" answer="0.0231" sigfigs="3" -->
   A first-order reaction has a half-life of 30.0 s. Find its rate constant in 1/s.

   <details><summary>Answer</summary>

   $t_{1/2} = 30.0$ s, $k = ?$.

   $$\begin{aligned}
   t_{1/2} &= \frac{0.693}{k} &&\text{multiply both sides by k} \\
   k\,t_{1/2} &= 0.693 &&\text{divide both sides by the half-life} \\
   k &= \frac{0.693}{t_{1/2}} &&\text{put the value in} \\
   &= \frac{0.693}{30.0} &&\text{divide} \\
   &= \mathbf{0.0231 \text{ 1/s}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: 8482ed19-b68a-4bc3-a978-d7dc1484ffb8 -->

1. <!-- card: id="070e11af" --> What is the rate of a reaction?

   <details><summary>Answer</summary>

   The change in concentration in unit time.

   </details>

2. <!-- card: id="2265deb7" --> What does collision theory say?

   <details><summary>Answer</summary>

   Particles react only when they collide with enough energy and in the right position.

   </details>

3. <!-- card: id="28eabdb5" --> What is the activation energy?

   <details><summary>Answer</summary>

   The smallest energy that colliding particles need to react.

   </details>

4. <!-- card: id="9c7cfe7b" --> What does a catalyst do?

   <details><summary>Answer</summary>

   It gives another route with a lower activation energy, and it isn't used up.

   </details>

5. <!-- card: id="f0388451" --> What is the rate law?

   <details><summary>Answer</summary>

   $\text{rate} = k[A]^x[B]^y$, with orders found by experiment.

   </details>

6. <!-- card: id="7c81bf52" --> What is the half-life of a first-order reaction?

   <details><summary>Answer</summary>

   $t_{1/2} = \frac{0.693}{k}$, always the same.

   </details>

7. <!-- card: id="09d60d76" --> What does the Arrhenius equation say?

   <details><summary>Answer</summary>

   $k = Ae^{-E_a/RT}$: hotter or a lower hill means faster.

   </details>

8. <!-- card: id="3c4d7775" --> What is the rate-determining step?

   <details><summary>Answer</summary>

   The slowest step of the mechanism.

   </details>

## Before moving on
<!-- bite: 20ce0e97-51ee-4140-aa96-887bab4b9079 -->

You are done when you can, with the lesson closed:


- [ ] Explain with collisions why food keeps longer in the cold.
- [ ] Find two orders from a table of three runs.
- [ ] Use the half-life of a first-order reaction.

Some reactions can run backwards too. When both ways are equally fast, who wins? **Next:** [[chemistry/11-chemical-equilibrium|Chemical Equilibrium]].

## Related
<!-- bite: 83eadb7d-c2b5-4137-a071-f8a0d867ec6c -->

- [[chemistry/22-reaction-mechanisms|Reaction Mechanisms]]: the steps of organic reactions
- [[chemistry/14-radioactivity|Radioactivity]]: a first-order change that nothing can speed up

## About this lesson
<!-- bite: 241b4ae6-a72c-460d-8d0a-30fdeebdb1f8 -->

**Level:** Foundation. **Covers:** measuring rates, collision theory, activation energy, the factors that change the rate, catalysts, rate laws and orders, first-order reactions and half-life, the Arrhenius equation and the rate-determining step. Every answer is checked, and every picture drawn, by `scripts/diagrams/chemistry_102.py`.
