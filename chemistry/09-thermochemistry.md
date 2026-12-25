---
id: efd4cc78-6652-4875-9d7a-85c9c78368be
---

# Thermochemistry

**Breaking bonds costs energy and making bonds pays it back, and the difference is the heat of a reaction.**

## Before you start
<!-- bite: 43a2baef-4eeb-4386-8266-556893fbea00 -->

- You can work with moles and equations: [[chemistry/07-chemical-equations-and-stoichiometry|Chemical Equations and Stoichiometry]].
- You know the specific heat capacity, $Q = mc\Delta T$: [[physics/04-heat-and-temperature|Heat and Temperature]].

**What you will be able to do after this lesson:**


1. Tell exothermic from endothermic reactions, and draw their energy pictures.
2. Find an enthalpy change from a temperature rise.
3. Use Hess's law, enthalpies of formation and bond energies.

## Heat in and heat out
<!-- bite: a3345f9a-a3ae-4611-8893-986fa063adab -->

Strike a match: it gets hot. Crush an instant cold pack for a footballer's knee: it gets cold. Both are chemical reactions.

> **Thermochemistry is the study of the heat that is given out or taken in by chemical reactions.**

- An **exothermic** reaction gives heat **out**. The surroundings get hotter. Burning, rusting and your own breathing are exothermic.
- An **endothermic** reaction takes heat **in**. The surroundings get colder. Photosynthesis and baking limestone are endothermic.

*Exo* is like "exit": the heat leaves. *Endo* means "inside".

![A hot and a cold beaker with arrows of heat.](images/c09-exo.svg)

## What enthalpy is
<!-- bite: 144d91f0-02f7-4791-afd2-e0c0d9345a05 -->

> **The enthalpy $H$ of a substance is its heat content at constant pressure. The enthalpy change $\Delta H$ is the heat that a reaction takes in at constant pressure.**

"$\Delta$" (delta) means "change in": products minus reactants.

$$\Delta H = H_{\text{products}} - H_{\text{reactants}}$$

- Exothermic: the products have **less**, so $\Delta H$ is **negative**.
- Endothermic: the products have **more**, so $\Delta H$ is **positive**.

Think of your bank account. If money goes out, the change is negative.

![Energy level diagrams of an exothermic and an endothermic reaction.](images/c09-levels.svg)

## Reading a thermochemical equation
<!-- bite: ab8ff5af-8346-46a7-b7a0-563e904d198e -->

$$\text{CH}_4\text{(g)} + 2\,\text{O}_2\text{(g)} \rightarrow \text{CO}_2\text{(g)} + 2\,\text{H}_2\text{O(l)} \qquad \Delta H = -890\ \text{kJ/mol}$$

This says that **one mole** of methane gives out 890 kJ. Three rules follow:

1. **Twice** the amount: twice the heat.
2. Turn the equation **round**: change the **sign**.
3. The **states** matter. If the water stays as steam, you get only 802 kJ.

![One flame gives 890 kJ and two flames give 1780 kJ.](images/c09-equation.svg)

## Worked example 1: a pot of cooking gas
<!-- bite: 76352a9f-2af7-4b93-8686-d3ae43cfa810 -->

**How much heat do 40 g of methane give when they burn? ($\Delta H = -890$ kJ/mol, C = 12, H = 1)**

$m = 40$ g, $M = 16$ g/mol, $n = ?$.

$$\begin{aligned}
n &= \frac mM &&\text{put the values in} \\
&= \frac{40}{16} &&\text{divide} \\
&= 2.5 \text{ mol}
\end{aligned}$$

$n = 2.5$ mol, $\Delta H = -890$ kJ/mol, $Q = ?$.

$$\begin{aligned}
Q &= n\Delta H &&\text{put the values in} \\
&= 2.5 \times (-890) &&\text{multiply} \\
&= \mathbf{-2225 \text{ kJ}}
\end{aligned}$$

The minus says that the heat comes **out**: 2225 kJ, enough to boil 6 or 7 litres of cold water.

![2.5 moles of methane give 2225 kJ.](images/c09-ex1.svg)

## Standard names
<!-- bite: 6c8468c5-41b3-4876-9438-e509f8a40c31 -->

Heat depends on the conditions, so chemists agreed on standard ones: 100 kPa and 25 °C. The small circle in $\Delta H^\circ$ says so.

| Name | One mole of … |
| :--- | :--- |
| enthalpy of **formation** $\Delta H_f^\circ$ | a compound is made from its **elements** |
| enthalpy of **combustion** $\Delta H_c^\circ$ | a substance burns **completely** in oxygen |
| enthalpy of **neutralisation** | water is made from an acid and a base |
| enthalpy of **solution** | a substance dissolves in a lot of water |

An **element** in its usual form has $\Delta H_f^\circ = 0$. You don't have to make it: it is already there.

![Four small pictures: form, burn, neutralise, dissolve.](images/c09-names.svg)

## Measuring it with a cup
<!-- bite: 68b1937d-bed1-46fc-8e25-3fc7fa23734b -->

> **Calorimetry is the measurement of the heat of a reaction from a change of temperature.**

A plastic cup with a lid and a thermometer is enough: a simple **calorimeter**. The water catches the heat:

$$Q = mc\Delta T$$

- $m$ is the mass of the water, $c = 4.18$ J/g K, and $\Delta T$ is the rise in temperature.

What the water **gains**, the reaction **loses**. So $\Delta H = -\dfrac Qn$.

![A cup with a lid, a thermometer and a stirrer.](images/c09-cup.svg)

## Worked example 2: acid meets base
<!-- bite: 17d82527-7e3b-4fd8-a897-cb291a58ddb2 -->

**50 cm³ of 1.0 mol/dm³ $\text{HCl}$ and 50 cm³ of 1.0 mol/dm³ $\text{NaOH}$ are mixed. The temperature rises by 6.8 °C. Find the enthalpy of neutralisation.**

The mixture is 100 cm³, so about 100 g.

$m = 100$ g, $c = 4.18$ J/(g K), $\Delta T = 6.8$ K, $Q = ?$.

$$\begin{aligned}
Q &= mc\Delta T &&\text{put the values in} \\
&= 100 \times 4.18 \times 6.8 &&\text{multiply 100 by 4.18} \\
&= 418 \times 6.8 &&\text{multiply} \\
&= 2842 \text{ J} &&\text{change to kJ} \\
&= 2.84 \text{ kJ}
\end{aligned}$$

$c = 1.0$ mol/dm³, $V = 0.050$ dm³, $n = ?$.

$$\begin{aligned}
n &= cV &&\text{put the acid in} \\
&= 1.0 \times 0.050 &&\text{multiply} \\
&= 0.050 \text{ mol}
\end{aligned}$$

$Q = 2.84$ kJ, $n = 0.050$ mol, $\Delta H = ?$.

$$\begin{aligned}
\Delta H &= -\frac Qn &&\text{put the values in} \\
&= -\frac{2.84}{0.050} &&\text{divide} \\
&= \mathbf{-56.8 \text{ kJ/mol}}
\end{aligned}$$

The book says $-57.3$. A little heat went into the cup and the air.

![The thermometer before and after: 6.8 degrees higher.](images/c09-ex2.svg)

## Hess's law
<!-- bite: ce81a9f8-d874-4f44-a9c3-c92bad9366f4 -->

You can climb a hill straight up, or go round by the easy path. At the top you are equally high.

> **Hess's law says that the enthalpy change of a reaction is the same whichever route it takes.**

So you can **add** equations like sums. Do to $\Delta H$ whatever you do to the equation: turn it round, double it, add it.

That gives you numbers that nobody can measure. You can't burn carbon to pure $\text{CO}$: some always becomes $\text{CO}_2$. Hess finds the number anyway.

![Two routes from carbon to carbon dioxide.](images/c09-hess.svg)

## Worked example 3: the number nobody can measure
<!-- bite: 59e0612e-8a6c-46b5-a0ba-98adc00c53c2 -->

**Find $\Delta H$ for $\text{C} + \tfrac{1}{2}\,\text{O}_2 \rightarrow \text{CO}$, from**

1. $\text{C} + \text{O}_2 \rightarrow \text{CO}_2$, $\Delta H_1 = -394$ kJ/mol
2. $\text{CO} + \tfrac{1}{2}\,\text{O}_2 \rightarrow \text{CO}_2$, $\Delta H_2 = -283$ kJ/mol

We need $\text{CO}$ on the **right**. So turn equation 2 round, and change its sign: $\text{CO}_2 \rightarrow \text{CO} + \tfrac{1}{2}\,\text{O}_2$, $+283$. Add it to equation 1. $\text{CO}_2$ cancels:

$\Delta H_1 = -394$ kJ/mol, $\Delta H_2 = -283$ kJ/mol, $\Delta H = ?$.

$$\begin{aligned}
\Delta H &= \Delta H_1 - \Delta H_2 &&\text{put the values in} \\
&= -394 - (-283) &&\text{subtract} \\
&= \mathbf{-111 \text{ kJ/mol}}
\end{aligned}$$

![The triangle with −394, −283 and −111.](images/c09-ex3.svg)

## With enthalpies of formation
<!-- bite: dfb27bcd-d885-47e7-aaeb-2ba20dcafbe2 -->

Hess's law gives a short cut. Imagine that you break the reactants into elements, and build the products from them:

$$\Delta H^\circ = \sum\Delta H_f^\circ(\text{products}) - \sum\Delta H_f^\circ(\text{reactants})$$

"$\sum$" means "add them all up". Don't forget the numbers in front.

| Substance | $\Delta H_f^\circ$ in kJ/mol |
| :--- | :-: |
| $\text{H}_2\text{O(l)}$ | $-286$ |
| $\text{CO}_2\text{(g)}$ | $-394$ |
| $\text{C}_3\text{H}_8\text{(g)}$ | $-104$ |
| $\text{O}_2\text{(g)}$ | 0 |

![Reactants go down to the elements, and up to the products.](images/c09-formation.svg)

## Worked example 4: burning propane
<!-- bite: 84330c15-16c6-4e81-9c71-18671d54e7f1 -->

**Find the enthalpy of combustion of propane: $\text{C}_3\text{H}_8 + 5\,\text{O}_2 \rightarrow 3\,\text{CO}_2 + 4\,\text{H}_2\text{O(l)}$.**

$\Delta H_f^\circ$ in kJ/mol: $\text{CO}_2$ $-394$, $\text{H}_2\text{O}$ $-286$, propane $-104$, $\text{O}_2$ $0$, $\Delta H^\circ = ?$.

$$\begin{aligned}
\Delta H^\circ &= \sum\Delta H_f^\circ(\text{products}) - \sum\Delta H_f^\circ(\text{reactants}) &&\text{put the values in} \\
&= \lbrack 3(-394) + 4(-286)\rbrack - \lbrack -104 + 0\rbrack &&\text{multiply 3 by −394} \\
&= \lbrack -1182 + 4(-286)\rbrack - \lbrack -104 + 0\rbrack &&\text{multiply 4 by −286} \\
&= \lbrack -1182 - 1144\rbrack - \lbrack -104 + 0\rbrack &&\text{subtract in the first bracket} \\
&= -2326 - \lbrack -104 + 0\rbrack &&\text{add in the second bracket} \\
&= -2326 - (-104) &&\text{taking away a minus is adding} \\
&= -2326 + 104 &&\text{add} \\
&= \mathbf{-2222 \text{ kJ/mol}}
\end{aligned}$$

![Bars for the products, the reactants and the difference.](images/c09-ex4.svg)

## Bond energies
<!-- bite: 5a697717-42d6-4d94-bf39-2cd6ccaaa637 -->

> **The bond energy is the energy needed to break one mole of a bond in the gas state.**

**Breaking** costs energy: plus. **Making** gives energy: minus. (Many people think it is the other way round. It isn't. Pulling two magnets apart is work.)

$$\Delta H = \sum E(\text{bonds broken}) - \sum E(\text{bonds made})$$

| Bond | $E$ in kJ/mol | Bond | $E$ in kJ/mol |
| :--- | :-: | :--- | :-: |
| H–H | 436 | O–H | 463 |
| O=O | 498 | C–H | 413 |
| Cl–Cl | 242 | C=O | 805 |
| H–Cl | 431 | N≡N | 945 |

![Bonds break on the way up and form on the way down.](images/c09-bonds.svg)

## Worked example 5: from bonds
<!-- bite: 837a915e-160c-45a2-93dc-0765f07dd6b4 -->

**Find $\Delta H$ for $\text{H}_2 + \text{Cl}_2 \rightarrow 2\,\text{HCl}$.**

$E$ in kJ/mol: H–H $436$, Cl–Cl $242$, H–Cl $431$, $\Delta H = ?$.

$$\begin{aligned}
\Delta H &= \sum E(\text{broken}) - \sum E(\text{made}) &&\text{put the values in} \\
&= (436 + 242) - 2 \times 431 &&\text{add in the bracket} \\
&= 678 - 2 \times 431 &&\text{multiply} \\
&= 678 - 862 &&\text{subtract} \\
&= \mathbf{-184 \text{ kJ/mol}}
\end{aligned}$$

The new bonds are stronger than the old ones. So energy is left over: **exothermic**.

![678 kJ go in, 862 kJ come out.](images/c09-ex5.svg)

## Common pitfalls
<!-- bite: fc2dbe93-450b-41b6-8ce6-b1d97c4c0dbf -->

- **Losing the sign.** Exothermic is negative.
- **"Breaking bonds gives energy."** It costs energy.
- **Products and reactants in the wrong order.** Formation: products minus reactants. Bonds: broken minus made.
- **Forgetting the numbers in front.** Three $\text{CO}_2$ count three times.
- **The mass of the acid only.** In a cup, the **whole** mixture gets warm.

## Check your understanding
<!-- bite: f6c70eaa-1667-4902-aea9-99a230bea8fd -->

1. <!-- q: mcq id="86b2cf51" -->
   A reaction makes its beaker feel cold. It is

   - [ ] exothermic, $\Delta H < 0$
   - [ ] exothermic, $\Delta H > 0$
   - [ ] endothermic, $\Delta H < 0$
   - [x] endothermic, $\Delta H > 0$

   <details><summary>Answer</summary>

   It takes heat from the beaker and from your hand.

   </details>

2. <!-- q: mcq id="3901f653" -->
   The enthalpy of formation of oxygen gas is

   - [ ] $-286$ kJ/mol
   - [x] 0
   - [ ] 498 kJ/mol
   - [ ] unknown

   <details><summary>Answer</summary>

   It is an element in its usual form.

   </details>

3. <!-- q: mcq id="84f2aa9c" -->
   $\text{A} \rightarrow \text{B}$ has $\Delta H = +50$ kJ/mol. For $2\,\text{B} \rightarrow 2\,\text{A}$ it is

   - [ ] $+100$
   - [ ] $-50$
   - [x] $-100$
   - [ ] $+25$

   <details><summary>Answer</summary>

   Turning it round changes the sign, and doubling it doubles the number.

   </details>

4. <!-- q: open id="b9ffef5b" -->
   Why is Hess's law useful?

   <details><summary>Answer</summary>

   It gives the enthalpy change of a reaction that can't be measured, from others that can. The route doesn't matter.

   </details>

## Check your understanding: worked problems
<!-- bite: f813c224-911e-4428-a6af-8005d9f2c368 -->

1. <!-- q: exact id="64431e7f" answer="-572" -->
   How much heat, in kJ, goes with burning 2.0 mol of hydrogen to liquid water? ($\Delta H = -286$ kJ for each mole of $\text{H}_2$. Keep the sign.)

   <details><summary>Answer</summary>

   $n = 2.0$ mol, $\Delta H = -286$ kJ/mol, $Q = ?$.

   $$\begin{aligned}
   Q &= n\Delta H &&\text{put the values in} \\
   &= 2.0 \times (-286) &&\text{multiply} \\
   &= \mathbf{-572 \text{ kJ}}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="b73e4e77" answer="-1368" -->
   Find the enthalpy of combustion of ethanol, $\text{C}_2\text{H}_5\text{OH} + 3\,\text{O}_2 \rightarrow 2\,\text{CO}_2 + 3\,\text{H}_2\text{O}$, in kJ/mol. (Enthalpies of formation in kJ/mol: ethanol $-278$, $\text{CO}_2$ $-394$, water $-286$)

   <details><summary>Answer</summary>

   $\Delta H_f^\circ$ in kJ/mol: ethanol $-278$, $\text{CO}_2$ $-394$, $\text{H}_2\text{O}$ $-286$, $\Delta H^\circ = ?$.

   $$\begin{aligned}
   \Delta H^\circ &= \sum\Delta H_f^\circ(\text{products}) - \sum\Delta H_f^\circ(\text{reactants}) &&\text{put the values in} \\
   &= \lbrack 2(-394) + 3(-286)\rbrack - (-278) &&\text{multiply 2 by −394} \\
   &= \lbrack -788 + 3(-286)\rbrack - (-278) &&\text{multiply 3 by −286} \\
   &= \lbrack -788 - 858\rbrack - (-278) &&\text{subtract in the bracket} \\
   &= -1646 - (-278) &&\text{taking away a minus is adding} \\
   &= -1646 + 278 &&\text{add} \\
   &= \mathbf{-1368 \text{ kJ/mol}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="688b14f2" answer="-93" -->
   Use bond energies to find $\Delta H$ for $\text{N}_2 + 3\,\text{H}_2 \rightarrow 2\,\text{NH}_3$, in kJ. (N≡N 945, H–H 436, N–H 391 kJ/mol; each $\text{NH}_3$ has 3 N–H bonds)

   <details><summary>Answer</summary>

   $E$ in kJ/mol: N≡N $945$, H–H $436$, N–H $391$, $\Delta H = ?$.

   $$\begin{aligned}
   \Delta H &= \sum E(\text{broken}) - \sum E(\text{made}) &&\text{put the values in} \\
   &= (945 + 3 \times 436) - 6 \times 391 &&\text{multiply 3 by 436} \\
   &= (945 + 1308) - 6 \times 391 &&\text{add in the bracket} \\
   &= 2253 - 6 \times 391 &&\text{multiply} \\
   &= 2253 - 2346 &&\text{subtract} \\
   &= \mathbf{-93 \text{ kJ}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="78a2439c" answer="25.1" sigfigs="3" -->
   A fuel warms 200 g of water by 30.0 °C. How many kJ did the water take in? ($c = 4.18$ J/g K)

   <details><summary>Answer</summary>

   $m = 200$ g, $c = 4.18$ J/(g K), $\Delta T = 30.0$ K, $Q = ?$.

   $$\begin{aligned}
Q &= mc\Delta T &&\text{put the values in} \\
&= 200 \times 4.18 \times 30.0 &&\text{multiply 200 by 4.18} \\
&= 836 \times 30.0 &&\text{multiply} \\
&= 25\,080 \text{ J} &&\text{change to kJ} \\
&= \mathbf{25.1 \text{ kJ}}
\end{aligned}$$

   </details>

## Flashcards
<!-- bite: 2964a1ed-94fa-4a74-8b17-166c95a522e6 -->

1. <!-- card: id="f0f12605" --> What is an exothermic reaction?

   <details><summary>Answer</summary>

   One that gives out heat: $\Delta H$ is negative.

   </details>

2. <!-- card: id="99b0148e" --> What is the enthalpy change?

   <details><summary>Answer</summary>

   The heat that a reaction takes in at constant pressure.

   </details>

3. <!-- card: id="8a869741" --> What does Hess's law say?

   <details><summary>Answer</summary>

   The enthalpy change is the same whichever route the reaction takes.

   </details>

4. <!-- card: id="fbaa216b" --> What is the standard enthalpy of formation?

   <details><summary>Answer</summary>

   The enthalpy change when one mole of a compound is made from its elements.

   </details>

5. <!-- card: id="a6d1c2d1" --> How do you use enthalpies of formation?

   <details><summary>Answer</summary>

   $\Delta H = \sum\Delta H_f(\text{products}) - \sum\Delta H_f(\text{reactants})$.

   </details>

6. <!-- card: id="370a4847" --> How do you use bond energies?

   <details><summary>Answer</summary>

   $\Delta H = \sum E(\text{broken}) - \sum E(\text{made})$.

   </details>

7. <!-- card: id="211b0e3b" --> Does breaking a bond give or cost energy?

   <details><summary>Answer</summary>

   It costs energy.

   </details>

## Before moving on
<!-- bite: bb4e5706-851c-4fdb-8d1d-97db639d75b2 -->

You are done when you can, with the lesson closed:


- [ ] Draw the energy levels of an exothermic reaction.
- [ ] Find $\Delta H$ from a temperature rise in a cup.
- [ ] Use Hess's law with two equations.

Wood gives out heat when it burns. So why doesn't the chair you sit on catch fire this minute? **Next:** [[chemistry/10-rates-of-reaction|Rates of Reaction]].

## Related
<!-- bite: c92f90ec-05c5-4a9b-b64f-6e80457f3dfb -->

- [[physics/08-the-laws-of-thermodynamics-a-first-look|The Laws of Thermodynamics: A First Look]]: heat, work and energy for any system
- [[chemistry/11-chemical-equilibrium|Chemical Equilibrium]]: how heat shifts a balance

## About this lesson
<!-- bite: 40d5f1e0-d886-4dc7-93fd-d69eb6dec7db -->

**Level:** Foundation. **Covers:** exothermic and endothermic reactions, enthalpy, thermochemical equations, standard enthalpies, calorimetry, Hess's law, enthalpies of formation and bond energies. Every answer is checked, and every picture drawn, by `scripts/diagrams/chemistry_102.py`.
