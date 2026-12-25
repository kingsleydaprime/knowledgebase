---
id: b83d424a-efb8-4483-ae58-f9bb98059467
---

# Redox and Electrochemistry

**When electrons pass from one substance to another, you can send them through a wire and use them.**

## Before you start
<!-- bite: 9024c746-a5ae-4417-8a47-9b9c41c7d504 -->

- You know ions and how metals lose electrons: [[chemistry/03-electron-configuration-and-the-periodic-table|Electron Configuration and the Periodic Table]] and [[chemistry/04-chemical-bonding|Chemical Bonding]].
- You can balance equations and use moles: [[chemistry/07-chemical-equations-and-stoichiometry|Chemical Equations and Stoichiometry]].
- You know current and charge: 1 ampere is 1 coulomb each second, so $Q = It$.

**What you will be able to do after this lesson:**


1. Find oxidation numbers, and say what is oxidised.
2. Balance a redox equation with half-equations.
3. Find the voltage of a cell, also with the Nernst equation.
4. Calculate the mass that electrolysis sets free.

## What redox is
<!-- bite: 51ef23a9-9e0b-40b8-a76c-bb972a6c507a -->

Long ago, oxidation meant "joins with oxygen", like iron that rusts. Today it means more:

> **Oxidation is the loss of electrons. Reduction is the gain of electrons.**

Remember **OIL RIG**: Oxidation Is Loss, Reduction Is Gain.

## Always a pair
<!-- bite: 72114c91-a261-46be-87c9-2aad04cd6553 -->

Electrons don't float around alone. If one loses them, another takes them. So the two always happen together: **red**uction and **ox**idation, redox.

- The **oxidising agent** takes the electrons. (It is reduced itself.)
- The **reducing agent** gives them. (It is oxidised itself.)

$$\text{Zn} + \text{Cu}^{2+} \rightarrow \text{Zn}^{2+} + \text{Cu}$$

Zinc loses 2 electrons: oxidised. Copper ions gain 2: reduced.

![Zinc hands two electrons to a copper ion.](images/c13-oil.svg)

## Oxidation numbers
<!-- bite: d991a14b-1990-4338-a74e-1944ccbe3b32 -->

> **The oxidation number of an atom is the charge it would have if all its bonds were ionic.**

It is bookkeeping for electrons. The rules:

1. A free element: **0**. ($\text{Fe}$, $\text{O}_2$)
2. A simple ion: its **charge**. ($\text{Fe}^{3+}$: $+3$)
3. Hydrogen: $+1$. Oxygen: $-2$. (In peroxides, such as $\text{H}_2\text{O}_2$, oxygen has $-1$. With metals, hydrogen has $-1$.)
4. Group IA: $+1$. Group IIA: $+2$. Fluorine: $-1$.
5. All numbers together make the **charge** of the particle.

Goes **up**: oxidised. Goes **down**: reduced.

![A ladder of oxidation numbers: up is oxidation, down is reduction.](images/c13-ladder.svg)

## Worked example 1: find the hidden number
<!-- bite: 4a522e1b-33fb-4a82-a881-f3c620690424 -->

**Find the oxidation number of (a) Mn in $\text{KMnO}_4$ and (b) Cr in $\text{Cr}_2\text{O}_7^{2-}$.**

K is $+1$, O is $-2$, $x = ?$.

$$\begin{aligned}
\text{sum of the oxidation numbers} &= \text{charge} &&\text{put the values in} \\
x + 1 + 4(-2) &= 0 &&\text{multiply 4 by −2} \\
x + 1 - 8 &= 0 &&\text{add the numbers} \\
x - 7 &= 0 &&\text{add 7 to both sides} \\
x &= \mathbf{+7}
\end{aligned}$$

O is $-2$, the charge is $-2$, $x = ?$.

$$\begin{aligned}
\text{sum of the oxidation numbers} &= \text{charge} &&\text{put the values in} \\
2x + 7(-2) &= -2 &&\text{multiply 7 by −2} \\
2x - 14 &= -2 &&\text{add 14 to both sides} \\
2x &= 12 &&\text{divide both sides by 2} \\
x &= \mathbf{+6}
\end{aligned}$$

![Two bars that add up: +1 +7 −8 = 0.](images/c13-ex1.svg)

## Half-equations
<!-- bite: 62adbfb7-5f2b-4124-badd-6bf220be6bf9 -->

Split the reaction into two halves, one for each side of the deal. To balance a half in acid:

1. Balance the atoms that are not O or H.
2. Balance O with $\text{H}_2\text{O}$.
3. Balance H with $\text{H}^{+}$.
4. Balance the charge with electrons.

Then multiply the halves so that the **electrons are equal**, and add them up.

![The steps of balancing a half-equation.](images/c13-half.svg)

## Worked example 2: purple turns colourless
<!-- bite: e0329bcd-6669-4360-b5f7-bc28dd7c834e -->

**Balance $\text{MnO}_4^{-} + \text{Fe}^{2+} \rightarrow \text{Mn}^{2+} + \text{Fe}^{3+}$ in acid.**

The manganese half: 4 O need $4\,\text{H}_2\text{O}$ on the right, and these need $8\,\text{H}^{+}$ on the left. The charge on the left is $-1 + 8 = +7$, on the right $+2$. So add 5 electrons on the left:

$$\text{MnO}_4^{-} + 8\,\text{H}^{+} + 5\text{e}^{-} \rightarrow \text{Mn}^{2+} + 4\,\text{H}_2\text{O}$$

The iron half: $\text{Fe}^{2+} \rightarrow \text{Fe}^{3+} + \text{e}^{-}$. Multiply it by **5**, and add:

$$\text{MnO}_4^{-} + 8\,\text{H}^{+} + 5\,\text{Fe}^{2+} \rightarrow \text{Mn}^{2+} + 4\,\text{H}_2\text{O} + 5\,\text{Fe}^{3+}$$

Check the charge: left $-1 + 8 + 10 = +17$, right $+2 + 15 = +17$.

![Five iron ions each give one electron to one permanganate.](images/c13-ex2.svg)

## A cell
<!-- bite: 5697ff40-595f-47ae-8b26-366743e2b24e -->

Put zinc into copper sulfate, and it gets warm. That is wasted. Better: put the two halves into **two** beakers, and make the electrons go through a wire.

> **A galvanic cell (voltaic cell) turns the energy of a redox reaction into electrical energy.**

- **Anode**: where **oxidation** happens. Here zinc. It is the $-$ pole.
- **Cathode**: where **reduction** happens. Here copper. It is the $+$ pole.
- **Salt bridge**: a tube with ions that keeps the charges balanced. Without it the current stops at once.

"An ox and a red cat": **An**ode **ox**idation, **red**uction **cat**hode.

We write it short, anode first: $\text{Zn} | \text{Zn}^{2+} || \text{Cu}^{2+} | \text{Cu}$.

This one is the **Daniell cell**. The battery in your torch works in the same way.

![The Daniell cell: two beakers, a wire and a salt bridge.](images/c13-cell.svg)

## Standard electrode potentials
<!-- bite: e8b0a30f-2c9c-4c93-adb3-a5a3503641c0 -->

How badly does a metal want to be rid of its electrons? Compare each half with hydrogen, whose value is set at 0.

> **The standard electrode potential $E^\circ$ is the voltage of a half-cell against the standard hydrogen electrode, at 25 °C and 1 mol/dm³.**

| Half (as reduction) | $E^\circ$ in V |
| :--- | :-: |
| $\text{Mg}^{2+} + 2\text{e}^{-} \rightarrow \text{Mg}$ | $-2.37$ |
| $\text{Al}^{3+} + 3\text{e}^{-} \rightarrow \text{Al}$ | $-1.66$ |
| $\text{Zn}^{2+} + 2\text{e}^{-} \rightarrow \text{Zn}$ | $-0.76$ |
| $\text{Fe}^{2+} + 2\text{e}^{-} \rightarrow \text{Fe}$ | $-0.44$ |
| $2\,\text{H}^{+} + 2\text{e}^{-} \rightarrow \text{H}_2$ | 0.00 |
| $\text{Cu}^{2+} + 2\text{e}^{-} \rightarrow \text{Cu}$ | $+0.34$ |
| $\text{Ag}^{+} + \text{e}^{-} \rightarrow \text{Ag}$ | $+0.80$ |

## The electrochemical series
<!-- bite: 6d7371f6-e0f6-45a6-bbf2-cc9a0aa96343 -->

At the top: loves to **give** electrons. At the bottom: loves to **take** them. This order is the **electrochemical series**. A metal pushes out any metal below it.

$$E^\circ_{\text{cell}} = E^\circ_{\text{cathode}} - E^\circ_{\text{anode}}$$

If it is **positive**, the reaction runs by itself.

![A ladder of electrode potentials from magnesium to silver.](images/c13-series.svg)

## Worked example 3: the voltage of a cell
<!-- bite: 4a662324-3895-4b63-82b2-0009e69fd449 -->

**Find $E^\circ$ of (a) the Daniell cell, and (b) a cell of magnesium and silver.**

$E^\circ_{\text{cathode}} = 0.34$ V, $E^\circ_{\text{anode}} = -0.76$ V, $E^\circ_{\text{cell}} = ?$.

$$\begin{aligned}
E^\circ_{\text{cell}} &= E^\circ_{\text{cathode}} - E^\circ_{\text{anode}} &&\text{put copper and zinc in} \\
&= 0.34 - (-0.76) &&\text{subtract} \\
&= \mathbf{1.10 \text{ V}}
\end{aligned}$$

$E^\circ_{\text{cathode}} = 0.80$ V, $E^\circ_{\text{anode}} = -2.37$ V, $E^\circ_{\text{cell}} = ?$.

$$\begin{aligned}
E^\circ_{\text{cell}} &= E^\circ_{\text{cathode}} - E^\circ_{\text{anode}} &&\text{put silver and magnesium in} \\
&= 0.80 - (-2.37) &&\text{subtract} \\
&= \mathbf{3.17 \text{ V}}
\end{aligned}$$

You need two $\text{Ag}^{+}$ for one $\text{Mg}$. But you **don't** double the 0.80. A voltage is like a height: two stones on a roof are not twice as high.

![The two gaps on the scale: 1.10 V and 3.17 V.](images/c13-ex3.svg)

## The Nernst equation
<!-- bite: 276dec7b-3472-4ebd-9c7a-2da748aaafd3 -->

Batteries get weak. As the ions change, the voltage falls:

$$E = E^\circ - \frac{0.0592}{n}\log_{10}Q$$

- $n$ is the number of electrons that are passed on.
- $Q$ is the reaction quotient: products over reactants, without the solids.
- 0.0592 V is for 25 °C.

At equilibrium $E = 0$. The battery is dead.

![The voltage falls as Q grows.](images/c13-nernst.svg)

## Worked example 4: an old Daniell cell
<!-- bite: 38dbd3a2-02e8-4312-b430-ef783e5ff3ac -->

**A Daniell cell has $\lbrack \text{Zn}^{2+}\rbrack = 1.0$ and $\lbrack \text{Cu}^{2+}\rbrack = 0.010$ mol/dm³. Find its voltage.**

$\lbrack \text{Zn}^{2+}\rbrack = 1.0$ mol/dm³, $\lbrack \text{Cu}^{2+}\rbrack = 0.010$ mol/dm³, $Q = ?$.

$$\begin{aligned}
Q &= \frac{\lbrack \text{Zn}^{2+}\rbrack }{\lbrack \text{Cu}^{2+}\rbrack } &&\text{put the values in} \\
&= \frac{1.0}{0.010} &&\text{divide} \\
&= 100
\end{aligned}$$

$E^\circ = 1.10$ V, $n = 2$, $Q = 100$, $E = ?$.

$$\begin{aligned}
E &= E^\circ - \frac{0.0592}{n}\log_{10}Q &&\text{put the values in} \\
&= 1.10 - \frac{0.0592}{2}\log_{10}100 &&\text{take the log} \\
&= 1.10 - \frac{0.0592}{2} \times 2 &&\text{divide 0.0592 by 2} \\
&= 1.10 - 0.0296 \times 2 &&\text{multiply} \\
&= 1.10 - 0.0592 &&\text{subtract} \\
&= \mathbf{1.04 \text{ V}}
\end{aligned}$$

![1.10 V when new and 1.04 V now.](images/c13-ex4.svg)

## Electrolysis
<!-- bite: 328e73cd-e6be-40a5-b22a-fdd8b6487920 -->

Now do it backwards. Push electrons in with a battery, and force a reaction that doesn't want to go.

> **Electrolysis is the breaking up of a compound by an electric current that passes through it when it is melted or dissolved.**

The liquid is the **electrolyte**. Positive ions (**cations**) go to the cathode, negative ones (**anions**) to the anode. The anode is still where **oxidation** happens, but now it is the $+$ pole.

## Who goes first?
<!-- bite: 4d5ec6d6-56ac-4da6-8cb5-27a6ab7e55f4 -->

In water, $\text{H}^{+}$ and $\text{OH}^{-}$ compete:

- At the cathode the ion **lower** in the series goes first: $\text{Cu}^{2+}$ before $\text{H}^{+}$, but $\text{H}^{+}$ before $\text{Na}^{+}$.
- At the anode chloride, if concentrated, goes before $\text{OH}^{-}$. Sulfate and nitrate never go: you get oxygen.

It is used to make aluminium and chlorine, to clean copper, and to put gold on cheap earrings (**electroplating**).

![Ions move to the two electrodes of an electrolysis cell.](images/c13-electrolysis.svg)

## Faraday's laws
<!-- bite: 2b62cec0-1ed0-4e35-b75b-ddd8858bf8da -->

> **Faraday's first law says that the mass set free at an electrode is proportional to the charge that passes.**

> **Faraday's second law says that the same charge sets free amounts of different substances in the ratio of their molar mass divided by the charge of the ion.**

One mole of electrons carries $F = 96\,500$ C, the **Faraday constant**. An ion of charge $z$ needs $z$ electrons. Both laws in one formula:

$$m = \frac{ItM}{zF}$$

- $I$ is the current in A, $t$ the time in **seconds**, and $M$ the molar mass in g/mol.

![Charge in, atoms out: one electron for silver, two for copper.](images/c13-faraday.svg)

## Worked example 5: plating with copper
<!-- bite: e93c423b-0cdb-44d7-a552-656805b0eb41 -->

**A current of 2.00 A runs through copper sulfate for 30 minutes. How much copper is set free? (Cu = 63.5)**

$I = 2.00$ A, $t = 1800$ s, $M = 63.5$ g/mol, $z = 2$, $F = 96\,500$ C/mol, $m = ?$.

$$\begin{aligned}
m &= \frac{ItM}{zF} &&\text{put the values in; 30 min = 1800 s, and z = 2} \\
&= \frac{2.00 \times 1800 \times 63.5}{2 \times 96\,500} &&\text{multiply 2.00 by 1800} \\
&= \frac{3600 \times 63.5}{2 \times 96\,500} &&\text{multiply 3600 by 63.5} \\
&= \frac{228\,600}{2 \times 96\,500} &&\text{multiply below} \\
&= \frac{228\,600}{193\,000} &&\text{divide} \\
&= \mathbf{1.18 \text{ g}}
\end{aligned}$$

![A spoon as the cathode gets 1.18 g of copper.](images/c13-ex5.svg)

## Worked example 6: two cells in a row
<!-- bite: 72100a44-13c2-4fc7-88a4-6064b674a2f7 -->

**The same current runs through a silver cell and a copper cell. 5.40 g of silver (Ag = 108) is set free. How much copper is set free?**

$m = 5.40$ g, $M = 108$ g/mol, $z = 1$, $n_{\text{electrons}} = ?$.

$$\begin{aligned}
n_{\text{electrons}} &= \frac mM \times z &&\text{put the values in} \\
&= \frac{5.40}{108} \times 1 &&\text{divide} \\
&= 0.05 \times 1 &&\text{multiply} \\
&= 0.0500 \text{ mol}
\end{aligned}$$

$n_{\text{electrons}} = 0.0500$ mol, $z = 2$, $M = 63.5$ g/mol, $m = ?$.

$$\begin{aligned}
m &= \frac{n_{\text{electrons}}}{z}\,M &&\text{put copper in, with z = 2} \\
&= \frac{0.0500}{2} \times 63.5 &&\text{divide} \\
&= 0.025 \times 63.5 &&\text{multiply} \\
&= \mathbf{1.59 \text{ g}}
\end{aligned}$$

![The same 0.0500 mol of electrons in both cells.](images/c13-ex6.svg)

## Rust is a cell too
<!-- bite: c94dff65-0df0-4e90-9316-f15b57624762 -->

One spot on a wet nail is the anode, $\text{Fe} \rightarrow \text{Fe}^{2+} + 2\text{e}^{-}$. At another spot oxygen takes the electrons. So iron rusts only with **both** water and oxygen, and salt makes it faster.

Three ways to stop it:

- Keep water and air **out**: paint, oil, a coat of tin.
- **Galvanise** it: a coat of zinc. Zinc stands above iron, so it goes first, even when it is scratched.
- Fix a block of magnesium to a ship or a pipe. It dies so that the steel can live: a **sacrificial anode**.

![A drop of water on iron with an anode and a cathode.](images/c13-rust.svg)

## Common pitfalls
<!-- bite: 95157f30-fd19-46ef-8780-07ad50f2e726 -->

- **"The oxidising agent is oxidised."** It takes electrons, so it is **reduced**.
- **"The anode is always negative."** In a galvanic cell yes, in electrolysis no. But it is always **oxidation**.
- **Multiplying $E^\circ$ when you multiply the half.** Never.
- **Minutes in $m = \frac{ItM}{zF}$.** Use seconds.
- **Forgetting $z$.** Aluminium needs three electrons for each atom.

## Check your understanding
<!-- bite: 92e1fe5e-d011-43f6-a251-7721a6dc64b1 -->

1. <!-- q: mcq id="5debaf22" -->
   In $\text{Mg} + 2\,\text{HCl} \rightarrow \text{MgCl}_2 + \text{H}_2$, magnesium is

   - [x] oxidised
   - [ ] reduced
   - [ ] a catalyst
   - [ ] the oxidising agent

   <details><summary>Answer</summary>

   It goes from 0 to $+2$: it loses electrons.

   </details>

2. <!-- q: mcq id="9a785c1e" -->
   Which metal can push copper out of copper sulfate, but not zinc out of zinc sulfate?

   - [ ] silver
   - [ ] magnesium
   - [x] iron
   - [ ] gold

   <details><summary>Answer</summary>

   Iron ($-0.44$ V) stands above copper and below zinc.

   </details>

3. <!-- q: mcq id="7f506cf1" -->
   What forms at the cathode when a solution of $\text{NaCl}$ is electrolysed?

   - [ ] sodium
   - [x] hydrogen
   - [ ] chlorine
   - [ ] oxygen

   <details><summary>Answer</summary>

   $\text{H}^{+}$ stands lower in the series than $\text{Na}^{+}$, so it is reduced first.

   </details>

4. <!-- q: open id="f4bf5aa0" -->
   Why does a galvanised roof not rust where it is scratched?

   <details><summary>Answer</summary>

   Zinc gives its electrons more easily than iron. So zinc is the anode and dissolves, and the iron is protected as long as there is zinc near it.

   </details>

## Check your understanding: worked problems
<!-- bite: 9d91aa38-55fc-44c7-a978-a7490c69289d -->

1. <!-- q: exact id="d29380a3" answer="5" -->
   Find the oxidation number of nitrogen in $\text{HNO}_3$.

   <details><summary>Answer</summary>

   H is $+1$, O is $-2$, $x = ?$.

   $$\begin{aligned}
   \text{sum of the oxidation numbers} &= \text{charge} &&\text{put the values in} \\
   x + 1 + 3(-2) &= 0 &&\text{multiply 3 by −2} \\
   x + 1 - 6 &= 0 &&\text{add the numbers} \\
   x - 5 &= 0 &&\text{add 5 to both sides} \\
   x &= \mathbf{+5}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="f806ae1c" answer="0.78" -->
   Find the standard voltage of a cell of iron ($-0.44$ V) and copper ($+0.34$ V).

   <details><summary>Answer</summary>

   $E^\circ_{\text{cathode}} = 0.34$ V, $E^\circ_{\text{anode}} = -0.44$ V, $E^\circ_{\text{cell}} = ?$.

   $$\begin{aligned}
E^\circ_{\text{cell}} &= E^\circ_{\text{cathode}} - E^\circ_{\text{anode}} &&\text{put the values in} \\
&= 0.34 - (-0.44) &&\text{subtract} \\
&= \mathbf{0.78 \text{ V}}
\end{aligned}$$

   </details>

3. <!-- q: exact id="2c1be667" answer="5.37" sigfigs="3" -->
   A current of 10.0 A runs through melted aluminium oxide for 96 minutes. How many grams of aluminium are set free? (Al = 27, $z = 3$, $F = 96\,500$ C/mol. Round to 3 figures.)

   <details><summary>Answer</summary>

   $I = 10.0$ A, $t = 5760$ s, $M = 27$ g/mol, $z = 3$, $F = 96\,500$ C/mol, $m = ?$.

   $$\begin{aligned}
m &= \frac{ItM}{zF} &&\text{put the values in; 96 min = 5760 s} \\
&= \frac{10.0 \times 5760 \times 27}{3 \times 96\,500} &&\text{multiply 10.0 by 5760} \\
&= \frac{57\,600 \times 27}{3 \times 96\,500} &&\text{multiply 57 600 by 27} \\
&= \frac{1\,555\,200}{3 \times 96\,500} &&\text{multiply below} \\
&= \frac{1\,555\,200}{289\,500} &&\text{divide} \\
&= \mathbf{5.37 \text{ g}}
\end{aligned}$$

   </details>

4. <!-- q: open id="d5344295" -->
   Balance in acid: $\text{Cr}_2\text{O}_7^{2-} \rightarrow \text{Cr}^{3+}$.

   <details><summary>Answer</summary>

   2 $\text{Cr}$ on the right, $7\,\text{H}_2\text{O}$ for the oxygen, $14\,\text{H}^{+}$ for the hydrogen. The charge on the left is $-2 + 14 = +12$, and on the right $+6$. So 6 electrons on the left: $\text{Cr}_2\text{O}_7^{2-} + 14\,\text{H}^{+} + 6\text{e}^{-} \rightarrow 2\,\text{Cr}^{3+} + 7\,\text{H}_2\text{O}$.

   </details>

## Flashcards
<!-- bite: 25834995-535f-4954-82bc-fcd40de73b12 -->

1. <!-- card: id="f1197912" --> What is oxidation?

   <details><summary>Answer</summary>

   Loss of electrons. The oxidation number goes up.

   </details>

2. <!-- card: id="1930298f" --> What is an oxidising agent?

   <details><summary>Answer</summary>

   A substance that takes electrons and is reduced itself.

   </details>

3. <!-- card: id="cd7993d4" --> What happens at the anode and at the cathode?

   <details><summary>Answer</summary>

   Oxidation at the anode, reduction at the cathode.

   </details>

4. <!-- card: id="e94ecc4a" --> How do you find the voltage of a cell?

   <details><summary>Answer</summary>

   $E^\circ_{\text{cell}} = E^\circ_{\text{cathode}} - E^\circ_{\text{anode}}$.

   </details>

5. <!-- card: id="b800927e" --> What is the Nernst equation at 25 °C?

   <details><summary>Answer</summary>

   $E = E^\circ - \frac{0.0592}{n}\log_{10}Q$.

   </details>

6. <!-- card: id="36121952" --> What is electrolysis?

   <details><summary>Answer</summary>

   Breaking up a compound with an electric current.

   </details>

7. <!-- card: id="83d2e86a" --> How much is set free in electrolysis?

   <details><summary>Answer</summary>

   $m = \frac{ItM}{zF}$, with $F = 96\,500$ C/mol.

   </details>

8. <!-- card: id="14d13bf2" --> Why does zinc protect iron?

   <details><summary>Answer</summary>

   It loses electrons more easily, so it goes first.

   </details>

## Before moving on
<!-- bite: 688a90c4-c24f-42fa-871d-c7204a69e765 -->

You are done when you can, with the lesson closed:


- [ ] Find an oxidation number in an ion.
- [ ] Draw the Daniell cell with its anode and cathode.
- [ ] Work out the mass from a current and a time.

So far only electrons have moved. The nucleus never took part. But some nuclei break by themselves, and no flask, flame or catalyst can stop them. **Next:** [[chemistry/14-radioactivity|Radioactivity]].

## Related
<!-- bite: e385b8ec-7fa4-45cc-ac7b-940f38344d46 -->

- [[chemistry/16-transition-metals|Transition Metals]]: metals with many oxidation numbers
- [[engineering-materials-and-the-environment/06-chemical-properties-and-corrosion|Chemical Properties and Corrosion]]: rust in engineering

## About this lesson
<!-- bite: 2a7753cf-2a7b-4d39-9529-b81e29ca0a1e -->

**Level:** Foundation. **Covers:** oxidation numbers, half-equations, galvanic cells, electrode potentials, the Nernst equation, electrolysis, Faraday's laws and corrosion. Every answer is checked, and every picture drawn, by `scripts/diagrams/chemistry_102.py`.
