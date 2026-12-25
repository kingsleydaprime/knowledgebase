---
id: de60500e-8bcb-4dbf-bdc8-f6b516712192
---

# Chemical Equilibrium

**A reversible reaction doesn't stop, but it settles where the forward and the backward reaction are equally fast.**

## Before you start
<!-- bite: b1bad192-70b1-43fe-9d71-6136bf18ba3b -->

- You know rates of reaction: [[chemistry/10-rates-of-reaction|Rates of Reaction]].
- You know exothermic and endothermic: [[chemistry/09-thermochemistry|Thermochemistry]].
- You know concentration and partial pressure: [[chemistry/07-chemical-equations-and-stoichiometry|Chemical Equations and Stoichiometry]] and [[chemistry/08-gases-and-the-kinetic-theory|Gases and the Kinetic Theory]].

**What you will be able to do after this lesson:**


1. Say what dynamic equilibrium is.
2. Write and calculate $K_c$ and $K_p$.
3. Find the amounts at equilibrium from $K_c$.
4. Predict with Le Chatelier's principle what a change does.

## Reactions that go both ways
<!-- bite: 61e0c828-fb4b-44c6-80fb-1c71a0edcfd6 -->

Burnt yam never becomes raw again. But many reactions can run backwards.

> **A reversible reaction is one that can go in both directions.**

We write it with a double arrow: $\text{N}_2 + 3\,\text{H}_2 \rightleftharpoons 2\,\text{NH}_3$.

Put nitrogen and hydrogen in a closed box. At first only ammonia forms. As it collects, some of it falls apart again. The forward reaction gets slower, the backward one faster, until both are **equally fast**.

## Dynamic equilibrium
<!-- bite: 0bdc93c7-e13a-419c-b61b-52091f4a1a08 -->

> **Dynamic equilibrium is the state in which the forward and the backward reaction go at the same rate, so the concentrations stay constant.**

**Dynamic** means "moving". Think of a danfo that is always full: at each stop two people get off and two get on.

![Forward and backward rates meet and stay equal.](images/c11-rates.svg)

## Two things people get wrong
<!-- bite: 8ff08923-4c82-4346-8ea3-006b8979b3a4 -->

1. **Equal rates, not equal amounts.** At equilibrium there may be a lot of product or almost none. Only the amounts have stopped changing.
2. **It needs a closed container.** If the gas can escape, the reaction runs on in one direction. That's how a lime kiln works: the $\text{CO}_2$ flies away.

You can come from either side, from pure reactants or from pure products. You reach the same equilibrium.

![The concentrations change and then stay level, but not equal.](images/c11-conc.svg)

## The equilibrium constant
<!-- bite: 0fa9f5b6-2b36-4939-99fa-61f69725b235 -->

For $a\text{A} + b\text{B} \rightleftharpoons c\text{C} + d\text{D}$:

$$K_c = \frac{[C]^c[D]^d}{[A]^a[B]^b}$$

> **The equilibrium constant $K_c$ is the concentrations of the products multiplied together, divided by those of the reactants, each raised to its number in the equation.**

- Products on **top**.
- Use the concentrations **at equilibrium**, never those at the start.
- Leave out pure **solids** and pure **liquids**. Their concentrations can't change.
- $K_c$ changes only with the **temperature**.

## What the size of $K_c$ tells
<!-- bite: a216988b-998a-4880-85fa-47071ee54d5a -->

| $K_c$ | Meaning |
| :--- | :--- |
| much bigger than 1 | mostly products |
| about 1 | a good mix |
| much smaller than 1 | mostly reactants |

![Three boxes: mostly reactants, a mix, mostly products.](images/c11-k.svg)

## Worked example 1: find $K_c$
<!-- bite: bc5209f2-e81a-449c-a98b-020ab345a82b -->

**At equilibrium a 1 dm³ box holds 0.20 mol of $\text{N}_2$, 0.40 mol of $\text{H}_2$ and 0.080 mol of $\text{NH}_3$. Find $K_c$ for $\text{N}_2 + 3\,\text{H}_2 \rightleftharpoons 2\,\text{NH}_3$.**

$\lbrack \text{NH}_3\rbrack = 0.080$ mol/dm³, $\lbrack \text{N}_2\rbrack = 0.20$ mol/dm³, $\lbrack \text{H}_2\rbrack = 0.40$ mol/dm³, $K_c = ?$.

$$\begin{aligned}
K_c &= \frac{\lbrack \text{NH}_3\rbrack ^2}{\lbrack \text{N}_2\rbrack \lbrack \text{H}_2\rbrack ^3} &&\text{put the values in} \\
&= \frac{0.080^2}{0.20 \times 0.40^3} &&\text{square 0.080} \\
&= \frac{0.0064}{0.20 \times 0.40^3} &&\text{cube 0.40} \\
&= \frac{0.0064}{0.20 \times 0.064} &&\text{multiply below} \\
&= \frac{0.0064}{0.0128} &&\text{divide} \\
&= \mathbf{0.50} \text{ dm}^6\text{/mol}^2
\end{aligned}$$

![The three concentrations as bars.](images/c11-ex1.svg)

## Working with a table
<!-- bite: d7864150-e29d-44d0-bce7-c68437a95676 -->

Often you know only the start. Then make a table with three rows:

- **Start**: what you put in.
- **Change**: $-x$ for the reactants, $+x$ for the products, each times its number.
- **End**: start plus change.

It is called an **ICE table** (initial, change, equilibrium). Put the last row into $K_c$ and solve for $x$.

![The three rows of the table with arrows.](images/c11-ice.svg)

## Worked example 2: how much forms?
<!-- bite: 426ed84c-9128-447a-9f80-db4427670010 -->

**1.00 mol of $\text{H}_2$ and 1.00 mol of $\text{I}_2$ are put into a 1 dm³ box at 700 K, where $K_c = 49$ for $\text{H}_2 + \text{I}_2 \rightleftharpoons 2\,\text{HI}$. How much $\text{HI}$ is there at equilibrium?**

| | $\text{H}_2$ | $\text{I}_2$ | $\text{HI}$ |
| :--- | :-: | :-: | :-: |
| start | 1.00 | 1.00 | 0 |
| change | $-x$ | $-x$ | $+2x$ |
| end | $1 - x$ | $1 - x$ | $2x$ |

$K_c = 49$, $x = ?$.

$$\begin{aligned}
K_c &= \frac{\lbrack \text{HI}\rbrack ^2}{\lbrack \text{H}_2\rbrack \lbrack \text{I}_2\rbrack } &&\text{put the last row in} \\
49 &= \frac{(2x)^2}{(1 - x)^2} &&\text{take the square root of both sides} \\
7 &= \frac{2x}{1 - x} &&\text{multiply both sides by 1 − x} \\
7(1 - x) &= 2x &&\text{open the bracket} \\
7 - 7x &= 2x &&\text{add 7x to both sides} \\
7 &= 9x &&\text{divide both sides by 9} \\
x &= 0.778
\end{aligned}$$

$x = 0.778$ mol/dm³, $\lbrack \text{HI}\rbrack = ?$.

$$\begin{aligned}
\lbrack \text{HI}\rbrack &= 2x &&\text{put x in} \\
&= 2 \times 0.778 &&\text{multiply} \\
&= \mathbf{1.56 \text{ mol/dm}^3}
\end{aligned}$$

![The amounts at the start and at the end.](images/c11-ex2.svg)

## The constant with pressures
<!-- bite: 3a15d762-bd5b-4e50-8965-93da55b2aa4f -->

For gases it is easier to measure pressures:

$$K_p = \frac{p_C^c\,p_D^d}{p_A^a\,p_B^b}$$

$p_A$ is the **partial pressure** of A. The two constants are linked:

$$K_p = K_c(RT)^{\Delta n}$$

$\Delta n$ is the number of gas molecules on the right minus the number on the left. If they are equal, $K_p = K_c$.

![Counting the gas molecules on both sides.](images/c11-kp.svg)

## Worked example 3: brown gas
<!-- bite: 98a55993-ed1a-4ac5-9b6c-1952e11f09df -->

**In $\text{N}_2\text{O}_4 \rightleftharpoons 2\,\text{NO}_2$ at equilibrium, the partial pressures are 40 kPa for $\text{N}_2\text{O}_4$ and 60 kPa for $\text{NO}_2$. Find $K_p$.**

$p_{\text{NO}_2} = 60$ kPa, $p_{\text{N}_2\text{O}_4} = 40$ kPa, $K_p = ?$.

$$\begin{aligned}
K_p &= \frac{p_{\text{NO}_2}^2}{p_{\text{N}_2\text{O}_4}} &&\text{put the values in} \\
&= \frac{60^2}{40} &&\text{square 60} \\
&= \frac{3600}{40} &&\text{divide} \\
&= \mathbf{90 \text{ kPa}}
\end{aligned}$$

![Colourless and brown molecules in a box.](images/c11-ex3.svg)

## Is it there yet?
<!-- bite: 3aef0f70-e414-41f3-8bca-654477c38430 -->

Put **any** concentrations into the same fraction, and call it the **reaction quotient** $Q$.

- $Q < K$: too little product. It moves to the **right**.
- $Q = K$: it is at equilibrium.
- $Q > K$: too much product. It moves to the **left**.

![A ball that rolls towards K from both sides.](images/c11-q.svg)

## Worked example 4: which way?
<!-- bite: f5bca06b-929f-4956-aae9-098609cd13a2 -->

**For $\text{H}_2 + \text{I}_2 \rightleftharpoons 2\,\text{HI}$ at 700 K, $K_c = 49$. A box has $\lbrack \text{H}_2\rbrack = \lbrack \text{I}_2\rbrack = 0.10$ and $\lbrack \text{HI}\rbrack = 0.90$ mol/dm³. Which way does it go?**

$\lbrack \text{HI}\rbrack = 0.90$ mol/dm³, $\lbrack \text{H}_2\rbrack = 0.10$ mol/dm³, $\lbrack \text{I}_2\rbrack = 0.10$ mol/dm³, $Q = ?$.

$$\begin{aligned}
Q &= \frac{\lbrack \text{HI}\rbrack ^2}{\lbrack \text{H}_2\rbrack \lbrack \text{I}_2\rbrack } &&\text{put the values in} \\
&= \frac{0.90^2}{0.10 \times 0.10} &&\text{square 0.90} \\
&= \frac{0.81}{0.10 \times 0.10} &&\text{multiply below} \\
&= \frac{0.81}{0.01} &&\text{divide} \\
&= \mathbf{81}
\end{aligned}$$

$81 > 49$. There is too much $\text{HI}$, so it moves to the **left**.

![Q at 81 lies to the right of K at 49.](images/c11-ex4.svg)

## Le Chatelier's principle
<!-- bite: 4e3fb5a8-7feb-42cd-86f6-1a1ed20c84f0 -->

> **Le Chatelier's principle says that when a system at equilibrium is disturbed, it shifts in the direction that reduces the disturbance.**

Push somebody in a crowded bus, and they push back.

| Change | Shift |
| :--- | :--- |
| add a reactant | right: it uses it up |
| take away the product | right: it makes more |
| raise the **pressure** | to the side with **fewer gas molecules** |
| raise the **temperature** | in the **endothermic** direction |
| add a catalyst | **none**: both ways get faster |

Only the temperature changes $K$ itself.

![A seesaw that tips back after a push.](images/c11-chatelier.svg)

## Worked example 5: how to make cheap ammonia
<!-- bite: 954878ca-07af-4266-9638-c7a2ae2ad466 -->

**$\text{N}_2 + 3\,\text{H}_2 \rightleftharpoons 2\,\text{NH}_3$, $\Delta H = -92$ kJ. What do (a) high pressure, (b) high temperature and (c) iron do to the amount of ammonia?**

(a) Gas molecules: $1 + 3 = 4$ on the left, 2 on the right. High pressure shifts it to the **right**: more ammonia.

(b) The forward reaction is exothermic. Heat shifts it to the **left**: less ammonia.

(c) Iron is a catalyst: **no** change of the amount. It only comes sooner.

Then why does the factory (the **Haber process**) work at about 450 °C? Because in the cold it would take for ever. It is a deal between speed and amount, at about 200 atm. The ammonia is cooled out, and the rest goes round again. Half of the world's food depends on this one reaction, because it makes fertiliser.

![The yield of ammonia falls with the temperature and rises with the pressure.](images/c11-ex5.svg)

## Common pitfalls
<!-- bite: bac3449c-d82b-41cd-acf7-31dc0ab04b4b -->

- **"At equilibrium the reaction has stopped."** Both ways run on, equally fast.
- **"The amounts are equal."** The **rates** are.
- **Starting concentrations in $K_c$.** Use those at the end.
- **Forgetting the powers.** $2\,\text{NH}_3$ gives $\lbrack \text{NH}_3\rbrack^2$.
- **"A catalyst gives more product."** It only gets you there sooner.

## Check your understanding
<!-- bite: 4435b6db-e828-408f-84f1-1f1b503fb7c1 -->

1. <!-- q: mcq id="1d5ff252" -->
   At equilibrium

   - [ ] the reaction stops
   - [ ] the amounts of reactants and products are equal
   - [x] the forward and the backward rates are equal
   - [ ] only products are left

   <details><summary>Answer</summary>

   It is dynamic: both go on.

   </details>

2. <!-- q: mcq id="aa4428e8" -->
   $2\,\text{SO}_2 + \text{O}_2 \rightleftharpoons 2\,\text{SO}_3$. Higher pressure

   - [x] gives more $\text{SO}_3$
   - [ ] gives less $\text{SO}_3$
   - [ ] changes nothing
   - [ ] stops the reaction

   <details><summary>Answer</summary>

   There are 3 gas molecules on the left and 2 on the right. It shifts to the side with fewer.

   </details>

3. <!-- q: mcq id="53821498" -->
   What changes the value of $K_c$?

   - [ ] pressure
   - [ ] a catalyst
   - [ ] concentration
   - [x] temperature

   <details><summary>Answer</summary>

   The others move the amounts or the speed, but the constant stays.

   </details>

4. <!-- q: open id="33e3c875" -->
   Why does a bottle of soft drink fizz when you open it?

   <details><summary>Answer</summary>

   In the closed bottle, dissolved $\text{CO}_2$ and the gas above it are in equilibrium. Opening it takes the gas and the pressure away. So the system shifts to make more gas, and the bubbles rise.

   </details>

## Check your understanding: worked problems
<!-- bite: d061a221-3189-4405-87a2-09a032affca2 -->

1. <!-- q: exact id="6031ffd3" answer="4.0" -->
   For $\text{A} \rightleftharpoons \text{B}$ the concentrations at equilibrium are $[A] = 0.20$ and $[B] = 0.80$ mol/dm³. Find $K_c$.

   <details><summary>Answer</summary>

   $\lbrack B\rbrack = 0.80$ mol/dm³, $\lbrack A\rbrack = 0.20$ mol/dm³, $K_c = ?$.

   $$\begin{aligned}
   K_c &= \frac{\lbrack B\rbrack }{\lbrack A\rbrack } &&\text{put the values in} \\
   &= \frac{0.80}{0.20} &&\text{divide} \\
   &= \mathbf{4.0}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="079a9d9f" answer="0.75" -->
   1.00 mol of A is put into a 1 dm³ box. For $\text{A} \rightleftharpoons \text{B}$, $K_c = 3.0$. Find $[B]$ at equilibrium in mol/dm³.

   <details><summary>Answer</summary>

   At the end $\lbrack A\rbrack = 1 - x$ and $\lbrack B\rbrack = x$.

   $K_c = 3.0$, $x = ?$.

   $$\begin{aligned}
   K_c &= \frac{\lbrack B\rbrack }{\lbrack A\rbrack } &&\text{put the end values in} \\
   3.0 &= \frac{x}{1 - x} &&\text{multiply both sides by 1 − x} \\
   3.0(1 - x) &= x &&\text{open the bracket} \\
   3.0 - 3.0x &= x &&\text{add 3.0x to both sides} \\
   3.0 &= 4.0x &&\text{divide both sides by 4.0} \\
   x &= \mathbf{0.75 \text{ mol/dm}^3}
   \end{aligned}$$

   </details>

3. <!-- q: open id="14ff6961" -->
   Write $K_c$ for $2\,\text{SO}_2\text{(g)} + \text{O}_2\text{(g)} \rightleftharpoons 2\,\text{SO}_3\text{(g)}$ and for $\text{CaCO}_3\text{(s)} \rightleftharpoons \text{CaO(s)} + \text{CO}_2\text{(g)}$.

   <details><summary>Answer</summary>

   $K_c = \dfrac{\lbrack \text{SO}_3\rbrack^2}{\lbrack \text{SO}_2\rbrack^2\lbrack \text{O}_2\rbrack}$. In the second one the solids are left out: $K_c = \lbrack \text{CO}_2\rbrack$.

   </details>

4. <!-- q: open id="5bb84275" -->
   $\text{N}_2 + \text{O}_2 \rightleftharpoons 2\,\text{NO}$ has $\Delta H = +181$ kJ. What do a higher temperature and a higher pressure do to the amount of $\text{NO}$?

   <details><summary>Answer</summary>

   The forward reaction is endothermic, so heat gives **more** $\text{NO}$. (That is why hot engines make it.) There are 2 gas molecules on each side, so the pressure changes **nothing**.

   </details>

## Flashcards
<!-- bite: e0d23079-4f55-4605-ae5a-1c82f6b2f360 -->

1. <!-- card: id="9943ab5b" --> What is dynamic equilibrium?

   <details><summary>Answer</summary>

   Forward and backward reactions go at the same rate, so the concentrations stay constant.

   </details>

2. <!-- card: id="05f8ceeb" --> What is $K_c$?

   <details><summary>Answer</summary>

   Products over reactants, each concentration raised to its number in the equation.

   </details>

3. <!-- card: id="8cc37f94" --> What is left out of $K_c$?

   <details><summary>Answer</summary>

   Pure solids and pure liquids.

   </details>

4. <!-- card: id="2fbed0a3" --> What does a big $K_c$ mean?

   <details><summary>Answer</summary>

   Mostly products at equilibrium.

   </details>

5. <!-- card: id="3c77149c" --> What does Le Chatelier's principle say?

   <details><summary>Answer</summary>

   A disturbed equilibrium shifts in the direction that reduces the disturbance.

   </details>

6. <!-- card: id="7fcc4f3e" --> Where does higher pressure shift it?

   <details><summary>Answer</summary>

   To the side with fewer gas molecules.

   </details>

7. <!-- card: id="757a9a0a" --> Which change alters $K$?

   <details><summary>Answer</summary>

   Only the temperature.

   </details>

8. <!-- card: id="0ca188f4" --> What does $Q < K$ mean?

   <details><summary>Answer</summary>

   Too little product, so the reaction moves to the right.

   </details>

## Before moving on
<!-- bite: 420850ae-a021-4ff1-8cc9-1cd5ebf11d1c -->

You are done when you can, with the lesson closed:


- [ ] Write $K_c$ for the making of ammonia.
- [ ] Use a table to find the amounts at equilibrium.
- [ ] Say what heat, pressure and a catalyst do.

One equilibrium runs in every glass of water, and it decides whether something is sour or soapy. **Next:** [[chemistry/12-acids-bases-and-salts|Acids, Bases and Salts]].

## Related
<!-- bite: dcc86d55-2014-4d4a-8b1b-311861c16f6b -->

- [[chemistry/10-rates-of-reaction|Rates of Reaction]]: the rates behind the balance
- [[chemistry/09-thermochemistry|Thermochemistry]]: the sign of $\Delta H$

## About this lesson
<!-- bite: 5bff4db4-d356-4c60-aba7-78d2afa6dac7 -->

**Level:** Foundation. **Covers:** reversible reactions, dynamic equilibrium, $K_c$ and $K_p$, ICE tables, the reaction quotient, Le Chatelier's principle and the Haber process. Every answer is checked, and every picture drawn, by `scripts/diagrams/chemistry_102.py`.
