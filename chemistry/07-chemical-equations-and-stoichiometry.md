---
id: 91bdad7c-4f85-4b12-9ea1-0a7966201cfb
---

# Chemical Equations and Stoichiometry

**A balanced equation is a recipe, and the mole lets you measure its ingredients on a scale.**

## Before you start
<!-- bite: c6cb6ea7-bc72-4b3d-b561-98aa6cebf32b -->

- You can read formulas and count atoms: [[chemistry/01-atoms-molecules-elements-and-compounds|Atoms, Molecules, Elements and Compounds]].
- You know relative atomic mass: [[chemistry/02-atomic-structure|Atomic Structure]].

**What you will be able to do after this lesson:**


1. Balance a chemical equation.
2. Change between grams, moles, particles and concentration.
3. Work out how much product you get, also when one reactant runs out.
4. Find a formula from percentages.

## What a balanced equation is
<!-- bite: 72a48546-9467-4957-b1b5-9ae4d72e7d7e -->

> **A chemical equation describes a reaction with formulas: the reactants on the left, the products on the right.**

Atoms don't appear or vanish. So each element must have the **same number of atoms on both sides**. Then the equation is **balanced**.

The letters behind the formulas tell the state: (s) solid, (l) liquid, (g) gas, (aq) dissolved in water. "aq" comes from *aqua*, water.

$$2\,\text{H}_2\text{(g)} + \text{O}_2\text{(g)} \rightarrow 2\,\text{H}_2\text{O(l)}$$

## What stoichiometry is
<!-- bite: 5159ca5d-f650-47d2-bef3-9fb0b647654f -->

> **Stoichiometry is the calculation of the amounts of substances in a reaction.**

A long word for something every cook does: 2 cups of rice need 4 cups of water, so 5 cups need 10.

![Two hydrogen molecules and one oxygen molecule make two water molecules.](images/c07-equation.svg)

## How to balance
<!-- bite: 63dc89d5-5b6c-4a6f-8cfa-5349c848f264 -->

1. Write the correct formulas. **Never** touch the small numbers again.
2. Count each element on both sides.
3. Put big numbers **in front**. Start with the most crowded formula. Leave single elements such as $\text{O}_2$ for the end.
4. Got a half? Multiply everything by 2.
5. Count again.

![The steps of balancing as a chain.](images/c07-steps.svg)

## Worked example 1: cooking gas
<!-- bite: 56d8d907-f1c6-4d7d-a68f-e82dd222f4b0 -->

**Balance the burning of propane: $\text{C}_3\text{H}_8 + \text{O}_2 \rightarrow \text{CO}_2 + \text{H}_2\text{O}$.**

- C: 3 on the left, so $3\,\text{CO}_2$.
- H: 8 on the left, so $4\,\text{H}_2\text{O}$ (because $4 \times 2 = 8$).
- O: the right has $3 \times 2 + 4 = 10$, so $5\,\text{O}_2$.

$$\text{C}_3\text{H}_8 + 5\,\text{O}_2 \rightarrow 3\,\text{CO}_2 + 4\,\text{H}_2\text{O}$$

Check: C 3 and 3, H 8 and 8, O 10 and 10.

![The count of C, H and O on both sides.](images/c07-ex1.svg)

## The mole
<!-- bite: 68cd75b0-28fa-41f4-8390-dcade3850161 -->

A trader sells eggs by the crate, not one by one. A crate is 30 eggs. Chemists have a crate too, but atoms are tiny, so it is a big one:

> **A mole is the amount of a substance that contains $6.02 \times 10^{23}$ particles.**

This number is the **Avogadro constant**, $N_A$.

Now the beautiful part. One mole of a substance weighs exactly its relative mass **in grams**. Carbon has $A_r = 12$, so one mole weighs 12 g.

## The molar mass
<!-- bite: 27d91f48-77c3-4be5-951f-96a707ff123e -->

> **The molar mass $M$ is the mass of one mole of a substance, in g/mol.**

For a compound, add up its atoms: $\text{H}_2\text{O}$ has $2 \times 1 + 16 = 18$ g/mol.

$$n = \frac mM \qquad N = nN_A$$

- $n$ is the number of moles, $m$ the mass in grams, and $N$ the number of particles.

![One mole of carbon, water and salt: 12 g, 18 g and 58.5 g.](images/c07-mole.svg)

## Worked example 2: a cup of water
<!-- bite: e5a9a37f-3ae5-42ad-936c-97e9d522521f -->

**How many moles and how many molecules are in 90 g of water? (H = 1, O = 16)**

$m = 90$ g, $M = 18$ g/mol, $n = ?$.

$$\begin{aligned}
n &= \frac mM &&\text{put the values in, with M = 18 g/mol} \\
&= \frac{90}{18} &&\text{divide} \\
&= \mathbf{5.0 \text{ mol}}
\end{aligned}$$

$n = 5.0$ mol, $N_A = 6.02 \times 10^{23}$ per mole, $N = ?$.

$$\begin{aligned}
N &= nN_A &&\text{put the values in} \\
&= 5.0 \times 6.02 \times 10^{23} &&\text{multiply} \\
&= \mathbf{3.01 \times 10^{24} \text{ molecules}}
\end{aligned}$$

That is far more than all the grains of sand on all the beaches of the world.

![A cup of water with 90 g, 5 moles and its number of molecules.](images/c07-ex2.svg)

## The recipe in moles
<!-- bite: 29242899-887e-4868-9df5-6d7c2aa38da1 -->

The big numbers in an equation count **moles**:

$$\text{N}_2 + 3\,\text{H}_2 \rightarrow 2\,\text{NH}_3$$

1 mole of nitrogen needs 3 moles of hydrogen, and gives 2 moles of ammonia. So every problem has three steps:

$$\text{grams} \rightarrow \text{moles} \rightarrow \text{moles of the other} \rightarrow \text{grams}$$

**Never** compare grams directly. A kilogram of beans and a kilogram of melons are not the same number of things.

![The bridge: grams, moles, moles, grams.](images/c07-bridge.svg)

## Worked example 3: how much quicklime?
<!-- bite: 4db1d9bb-1652-4bd5-8b0a-2c79f577530d -->

**How much quicklime $\text{CaO}$ comes from 250 g of limestone? (Ca = 40, C = 12, O = 16)**

$$\text{CaCO}_3 \rightarrow \text{CaO} + \text{CO}_2$$

$m = 250$ g, $M = 100$ g/mol, $n = ?$.

$$\begin{aligned}
n &= \frac mM &&\text{put limestone in; M = 40 + 12 + 48 = 100} \\
&= \frac{250}{100} &&\text{divide} \\
&= 2.5 \text{ mol}
\end{aligned}$$

1 mole gives 1 mole, so there are 2.5 mol of $\text{CaO}$, with $M = 56$ g/mol.

$n = 2.5$ mol, $M = 56$ g/mol, $m = ?$.

$$\begin{aligned}
m &= nM &&\text{put the values in} \\
&= 2.5 \times 56 &&\text{multiply} \\
&= \mathbf{140 \text{ g}}
\end{aligned}$$

![250 g of limestone, 2.5 mol, 2.5 mol, 140 g of quicklime.](images/c07-ex3.svg)

## Who runs out first?
<!-- bite: cd894c3b-c2bb-468d-968e-2711eb29d2f5 -->

You have 10 slices of bread and 3 eggs. An egg sandwich takes 2 slices and 1 egg. You can make 3, and 4 slices are left. The **eggs** set the limit.

> **The limiting reactant is the one that is used up first. It decides how much product you get.**

To find it, divide the moles of each reactant by its number in the equation. The **smallest** result is the limiting one.

![Ten slices of bread and three eggs make three sandwiches.](images/c07-limit.svg)

## Worked example 4: making ammonia
<!-- bite: 796cbd4f-f4a5-4088-99c6-c640c5e3a398 -->

**28 g of $\text{N}_2$ meet 9.0 g of $\text{H}_2$. How much ammonia forms, and what is left? (N = 14, H = 1)**

$$\text{N}_2 + 3\,\text{H}_2 \rightarrow 2\,\text{NH}_3$$

$m = 28$ g, $M = 28$ g/mol, $n = ?$.

$$\begin{aligned}
n &= \frac mM &&\text{put nitrogen in} \\
&= \frac{28}{28} &&\text{divide} \\
&= 1.0 \text{ mol}
\end{aligned}$$

$m = 9.0$ g, $M = 2$ g/mol, $n = ?$.

$$\begin{aligned}
n &= \frac mM &&\text{put hydrogen in} \\
&= \frac{9.0}{2} &&\text{divide} \\
&= 4.5 \text{ mol}
\end{aligned}$$

Divide by the numbers in the equation: $\frac{1.0}{1} = 1.0$ and $\frac{4.5}{3} = 1.5$. **Nitrogen** is the limiting one.

It gives $2 \times 1.0 = 2.0$ mol of $\text{NH}_3$:

$n = 2.0$ mol, $M = 17$ g/mol, $m = ?$.

$$\begin{aligned}
m &= nM &&\text{put the values in} \\
&= 2.0 \times 17 &&\text{multiply} \\
&= \mathbf{34 \text{ g}}
\end{aligned}$$

Hydrogen used: 3.0 mol. Left: $4.5 - 3.0 = 1.5$ mol, which is **3.0 g**.

Check the mass: $28 + 9.0 = 37$ and $34 + 3.0 = 37$.

![Nitrogen is used up, and hydrogen is left over.](images/c07-ex4.svg)

## Percentage yield
<!-- bite: ec5242ff-f0f7-48b5-a836-7867a74d458d -->

Real reactions disappoint. Some product sticks to the glass, some reactions don't finish.

$$\text{percentage yield} = \frac{\text{what you got}}{\text{what the equation promised}} \times 100\%$$

If the equation promised 34 g and you got 27.2 g, the yield is $\frac{27.2}{34} \times 100\% = 80\%$.

![The promised 34 g and the 27.2 g that came out.](images/c07-yield.svg)

## Empirical and molecular formulas
<!-- bite: 4a67c724-cc9c-4e16-b4d8-5f8892613cf0 -->

> **The empirical formula gives the simplest whole-number ratio of the atoms. The molecular formula gives the real number of atoms in one molecule.**

Glucose is $\text{C}_6\text{H}_{12}\text{O}_6$. Divide by 6: its empirical formula is $\text{CH}_2\text{O}$.

To find it from percentages: imagine 100 g, turn each mass into moles, and divide by the smallest.

![Glucose and its empirical formula.](images/c07-empirical.svg)

## Worked example 5: a formula from percentages
<!-- bite: 2b870617-bafe-4ec7-8e8e-c53dc56e200c -->

**A compound has 40.0% C, 6.7% H and 53.3% O by mass. Its molar mass is 60 g/mol. Find both formulas.**

Take 100 g:

| | C | H | O |
| :--- | :-: | :-: | :-: |
| mass in g | 40.0 | 6.7 | 53.3 |
| divide by $A_r$ | $\frac{40.0}{12} = 3.33$ | $\frac{6.7}{1} = 6.7$ | $\frac{53.3}{16} = 3.33$ |
| divide by the smallest | 1 | 2 | 1 |

The empirical formula is **$\text{CH}_2\text{O}$**, with a mass of $12 + 2 + 16 = 30$.

$\text{molar mass} = 60$ g/mol, $\text{empirical mass} = 30$ g/mol, $\text{how many times} = ?$.

$$\begin{aligned}
\text{how many times} &= \frac{\text{molar mass}}{\text{empirical mass}} &&\text{put the values in} \\
&= \frac{60}{30} &&\text{divide} \\
&= \mathbf{2}
\end{aligned}$$

The molecular formula is **$\text{C}_2\text{H}_4\text{O}_2$**: the acid in vinegar.

![The three steps in a table of blocks.](images/c07-ex5.svg)

## Concentration
<!-- bite: c46c658e-6fa2-4632-ae05-91555a44fe26 -->

> **The molar concentration (molarity) of a solution is the number of moles of solute in one litre of solution.**

- The **solute** is what you dissolve, and the **solvent** is what it dissolves in.
- One litre is 1 dm³, or 1000 cm³.

$$c = \frac nV$$

- $c$ is in mol/dm³ (also written M), $n$ in mol, and $V$ in dm³.

When you add water, the moles stay the same: $c_1V_1 = c_2V_2$.

![The same number of dots in a small and in a big volume.](images/c07-conc.svg)

## Worked example 6: make a solution
<!-- bite: 8f5c305b-78cf-4b06-b061-1c78f6975b18 -->

**How many grams of $\text{NaOH}$ do you need for 250 cm³ of a 0.20 mol/dm³ solution? (Na = 23, O = 16, H = 1)**

$c = 0.20$ mol/dm³, $V = 0.250$ dm³, $n = ?$.

$$\begin{aligned}
n &= cV &&\text{put the values in; 250 cm³ = 0.250 dm³} \\
&= 0.20 \times 0.250 &&\text{multiply} \\
&= 0.050 \text{ mol}
\end{aligned}$$

$n = 0.050$ mol, $M = 40$ g/mol, $m = ?$.

$$\begin{aligned}
m &= nM &&\text{put the values in; M = 40 g/mol} \\
&= 0.050 \times 40 &&\text{multiply} \\
&= \mathbf{2.0 \text{ g}}
\end{aligned}$$

![2.0 g of sodium hydroxide in a flask filled up to 250 cm³.](images/c07-ex6.svg)

## Common pitfalls
<!-- bite: 06d58fd8-75d2-47c0-8204-674ec8b6b0dc -->

- **Changing small numbers to balance.** That makes another substance.
- **Comparing grams with grams.** Go through moles.
- **"The smaller mass runs out first."** Divide the **moles** by the numbers in the equation.
- **Using $M = 14$ for nitrogen gas.** It is $\text{N}_2$: 28.
- **cm³ in $c = \frac nV$.** Divide by 1000 first.

## Check your understanding
<!-- bite: c8684a49-dd4a-4511-aa69-d74d3b4bfff7 -->

1. <!-- q: mcq id="a6a14e87" -->
   Which equation is balanced?

   - [ ] $\text{Mg} + \text{O}_2 \rightarrow \text{MgO}$
   - [x] $2\,\text{Mg} + \text{O}_2 \rightarrow 2\,\text{MgO}$
   - [ ] $\text{Mg} + \text{O}_2 \rightarrow 2\,\text{MgO}$
   - [ ] $2\,\text{Mg} + \text{O}_2 \rightarrow \text{MgO}$

   <details><summary>Answer</summary>

   2 $\text{Mg}$ and 2 $\text{O}$ on each side.

   </details>

2. <!-- q: mcq id="fbf26ede" -->
   Which has the most molecules?

   - [ ] 18 g of $\text{H}_2\text{O}$
   - [ ] 44 g of $\text{CO}_2$
   - [x] 4 g of $\text{H}_2$
   - [ ] 28 g of $\text{N}_2$

   <details><summary>Answer</summary>

   4 g of $\text{H}_2$ is 2 mol. The others are 1 mol each. (H = 1, C = 12, N = 14, O = 16)

   </details>

3. <!-- q: gap id="cd9c8bf5" answers="limiting" -->
   The reactant that is used up first is the ___ reactant.

   <details><summary>Answer</summary>

   It decides how much product you get.

   </details>

4. <!-- q: open id="2efbf8ac" -->
   Why must an equation be balanced?

   <details><summary>Answer</summary>

   A reaction only changes the partners of the atoms. None appears and none is lost, so both sides must have the same atoms.

   </details>

## Check your understanding: worked problems
<!-- bite: 952dba7f-c1d6-4453-985f-617fd0b87a20 -->

1. <!-- q: exact id="7349442c" answer="6" -->
   Ethane burns: $\text{C}_2\text{H}_6 + \text{O}_2 \rightarrow \text{CO}_2 + \text{H}_2\text{O}$. Balance it with the smallest whole numbers. What number stands in front of $\text{H}_2\text{O}$?

   <details><summary>Answer</summary>

   One $\text{C}_2\text{H}_6$ gives 2 $\text{CO}_2$ and 3 $\text{H}_2\text{O}$, which need 7 $\text{O}$, so $3\frac12$ $\text{O}_2$. Multiply everything by 2: $2\,\text{C}_2\text{H}_6 + 7\,\text{O}_2 \rightarrow 4\,\text{CO}_2 + 6\,\text{H}_2\text{O}$. The number is **6**.

   </details>

2. <!-- q: exact id="b1b7cfc0" answer="0.25" -->
   How many moles are in 25 g of $\text{CaCO}_3$? (Ca = 40, C = 12, O = 16)

   <details><summary>Answer</summary>

   $m = 25$ g, $M = 100$ g/mol, $n = ?$.

   $$\begin{aligned}
   n &= \frac mM &&\text{put the values in} \\
   &= \frac{25}{100} &&\text{divide} \\
   &= \mathbf{0.25 \text{ mol}}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="5a7db974" answer="10.2" -->
   5.4 g of aluminium reacts with plenty of oxygen: $4\,\text{Al} + 3\,\text{O}_2 \rightarrow 2\,\text{Al}_2\text{O}_3$. How many grams of oxide form? (Al = 27, O = 16)

   <details><summary>Answer</summary>

   $m = 5.4$ g, $M = 27$ g/mol, $n = ?$.

   $$\begin{aligned}
   n &= \frac mM &&\text{put aluminium in} \\
   &= \frac{5.4}{27} &&\text{divide} \\
   &= 0.20 \text{ mol}
   \end{aligned}$$

   4 mol of $\text{Al}$ give 2 mol of oxide, so there is half as much: 0.10 mol, with $M = 102$ g/mol.

   $n = 0.10$ mol, $M = 102$ g/mol, $m = ?$.

   $$\begin{aligned}
   m &= nM &&\text{put the values in} \\
   &= 0.10 \times 102 &&\text{multiply} \\
   &= \mathbf{10.2 \text{ g}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="d3b5f4e1" answer="0.50" -->
   50 cm³ of a 2.0 mol/dm³ acid is made up to 200 cm³ with water. Find the new concentration in mol/dm³.

   <details><summary>Answer</summary>

   $c_1 = 2.0$ mol/dm³, $V_1 = 50$ cm³, $V_2 = 200$ cm³, $c_2 = ?$.

   $$\begin{aligned}
c_1V_1 &= c_2V_2 &&\text{divide both sides by V₂} \\
c_2 &= \frac{c_1V_1}{V_2} &&\text{put the values in} \\
&= \frac{2.0 \times 50}{200} &&\text{multiply on top} \\
&= \frac{100}{200} &&\text{divide} \\
&= \mathbf{0.50 \text{ mol/dm}^3}
\end{aligned}$$

   </details>

5. <!-- q: open id="29499bd3" -->
   An oxide of iron has 70% iron and 30% oxygen by mass. Find its empirical formula. (Fe = 56, O = 16)

   <details><summary>Answer</summary>

   In 100 g: $\frac{70}{56} = 1.25$ mol of $\text{Fe}$ and $\frac{30}{16} = 1.875$ mol of $\text{O}$. Divide by 1.25: $1$ and $1.5$. Multiply by 2: $2$ and $3$. The formula is **$\text{Fe}_2\text{O}_3$**, rust.

   </details>

## Flashcards
<!-- bite: 1805b6e8-b7ef-4f21-8c14-662eee238fa5 -->

1. <!-- card: id="233ddebe" --> What is a mole?

   <details><summary>Answer</summary>

   The amount of a substance with $6.02 \times 10^{23}$ particles.

   </details>

2. <!-- card: id="729fa9de" --> How do you change grams into moles?

   <details><summary>Answer</summary>

   $n = \frac mM$.

   </details>

3. <!-- card: id="e7fd1b74" --> What is the limiting reactant?

   <details><summary>Answer</summary>

   The one that is used up first and decides the amount of product.

   </details>

4. <!-- card: id="d67e80a1" --> What is the percentage yield?

   <details><summary>Answer</summary>

   What you got, divided by what the equation promised, times 100%.

   </details>

5. <!-- card: id="9ddd30df" --> What is the empirical formula?

   <details><summary>Answer</summary>

   The simplest whole-number ratio of the atoms.

   </details>

6. <!-- card: id="b0dc696f" --> What is molar concentration?

   <details><summary>Answer</summary>

   $c = \frac nV$, the moles in one litre of solution.

   </details>

7. <!-- card: id="8abe1148" --> What stays the same when you dilute?

   <details><summary>Answer</summary>

   The number of moles: $c_1V_1 = c_2V_2$.

   </details>

## Before moving on
<!-- bite: 0b3dc5b8-f6d1-4570-b0ed-e30a4ad1db2c -->

You are done when you can, with the lesson closed:


- [ ] Balance the burning of propane.
- [ ] Go from grams of one substance to grams of another.
- [ ] Find the limiting reactant.

You can weigh salt, but how do you weigh a gas? You don't. You measure its volume. **Next:** [[chemistry/08-gases-and-the-kinetic-theory|Gases and the Kinetic Theory]].

## Related
<!-- bite: 6d925912-e109-4b15-9032-1ca0252c4359 -->

- [[chemistry/12-acids-bases-and-salts|Acids, Bases and Salts]]: finding an unknown concentration by titration
- [[engineering-materials-and-the-environment/18-flue-gas-and-carbon-dioxide|Flue Gas and Carbon Dioxide]]: the same sums for a power station

## About this lesson
<!-- bite: 7f5b2eee-5c28-4e34-9dd7-5fe467979cb1 -->

**Level:** Foundation. **Covers:** balancing equations, the mole, molar mass, reacting masses, the limiting reactant, percentage yield, empirical and molecular formulas, concentration and dilution. Every answer is checked, and every picture drawn, by `scripts/diagrams/chemistry_101.py`.
