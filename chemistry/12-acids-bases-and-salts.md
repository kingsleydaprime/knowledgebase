---
id: 7d7fc0c2-f4ac-4a18-b965-d389825c26ba
---

# Acids, Bases and Salts

**An acid gives a proton away and a base takes it, and pH counts how many protons are around.**

## Before you start
<!-- bite: 3f7001a5-652c-4461-bdd1-44cdf9cb4eb7 -->

- You can use $K_c$ and a table of start, change and end: [[chemistry/11-chemical-equilibrium|Chemical Equilibrium]].
- You know moles and concentration: [[chemistry/07-chemical-equations-and-stoichiometry|Chemical Equations and Stoichiometry]].
- You know $\log_{10}$: the power of ten that gives a number, so $\log_{10}1000 = 3$ and $\log_{10}0.01 = -2$.

**What you will be able to do after this lesson:**


1. Recognise acids and bases by three definitions.
2. Find the pH of strong and weak acids and bases.
3. Work out a titration, and a buffer.
4. Say how salts are made, and whether their solutions are acidic.

## What acids and bases are
<!-- bite: fc47fd29-c8c1-40c4-8462-a82a901500fe -->

Lemon juice is sour. So are vinegar and unripe mango. They contain acids. Soap and wood ash feel slippery. They contain bases.

> **An Arrhenius acid gives hydrogen ions $\text{H}^{+}$ in water. An Arrhenius base gives hydroxide ions $\text{OH}^{-}$.**

- $\text{HCl} \rightarrow \text{H}^{+} + \text{Cl}^{-}$
- $\text{NaOH} \rightarrow \text{Na}^{+} + \text{OH}^{-}$

A base that dissolves in water is an **alkali**.

## What acids do
<!-- bite: ccd8f9ce-84ca-4399-8f67-b4d6b262aa64 -->

What acids do:

- acid + metal → salt + hydrogen
- acid + base → salt + water
- acid + carbonate → salt + water + $\text{CO}_2$

They turn blue litmus **red**, and bases turn red litmus **blue**.

![Things from the kitchen: sour ones and slippery ones.](images/c12-what.svg)

## Two wider definitions
<!-- bite: 61e15913-2cd3-4821-8338-d8064f6be335 -->

Ammonia has no OH, but it is a base. So a better definition was needed:

> **A Brønsted–Lowry acid gives a proton to another substance. A Brønsted–Lowry base takes a proton.**

A **proton** here is just $\text{H}^{+}$: a hydrogen atom without its electron.

$$\text{NH}_3 + \text{H}_2\text{O} \rightleftharpoons \text{NH}_4^{+} + \text{OH}^{-}$$

Water gives a proton: it is the acid. Ammonia takes it: it is the base. Backwards, $\text{NH}_4^{+}$ is the acid. $\text{NH}_4^{+}$ and $\text{NH}_3$ are a **conjugate pair**: they differ by one proton.

## The Lewis definition
<!-- bite: b1ac2cbc-7662-49b5-a9ca-519fa336610f -->

> **A Lewis acid takes an electron pair. A Lewis base gives one.**

This is the widest one. $\text{BF}_3$ has no hydrogen at all, but it takes the lone pair of ammonia, so it is a Lewis acid.

![Water passes a proton to ammonia like a ball.](images/c12-bronsted.svg)

## Strong or weak?
<!-- bite: 864bb671-7746-4db4-916d-a5fb095c9149 -->

- A **strong** acid gives away **all** its protons: $\text{HCl}$, $\text{HNO}_3$, $\text{H}_2\text{SO}_4$.
- A **weak** acid gives away only a **few**. The rest stay together, in equilibrium: ethanoic acid (vinegar), carbonic acid.

Strong bases: $\text{NaOH}$, $\text{KOH}$. A weak base: $\text{NH}_3$.

**Strong is not the same as concentrated.** Strong tells what **share** splits. Concentrated tells how **much** you dissolved. A drop of strong acid in a bucket is strong, but dilute.

![A strong acid all split, and a weak one mostly whole.](images/c12-strong.svg)

## Water and the pH scale
<!-- bite: afde61f9-bd99-4da3-9ed1-dc10fe5857b3 -->

Even pure water splits a very little: $\text{H}_2\text{O} \rightleftharpoons \text{H}^{+} + \text{OH}^{-}$. At 25 °C:

$$K_w = \lbrack \text{H}^{+}\rbrack\lbrack \text{OH}^{-}\rbrack = 1.0 \times 10^{-14}$$

In pure water both are $1.0 \times 10^{-7}$ mol/dm³. If one goes up, the other must come down.

> **The pH of a solution is $-\log_{10}\lbrack \text{H}^{+}\rbrack$.**

The minus turns small numbers into friendly ones. $\lbrack \text{H}^{+}\rbrack = 10^{-3}$ gives pH 3.

- pH below 7: **acidic**. pH 7: **neutral**. pH above 7: **basic**.
- One step of pH is **ten times** as much acid.

In the same way $\text{pOH} = -\log_{10}\lbrack \text{OH}^{-}\rbrack$, and $\text{pH} + \text{pOH} = 14$.

![The pH scale from 0 to 14 with everyday things.](images/c12-ph.svg)

## Worked example 1: strong acid, strong base
<!-- bite: bb47d133-6904-4f57-85d3-b7d4d87bc943 -->

**Find the pH of (a) 0.020 mol/dm³ $\text{HCl}$ and (b) 0.0050 mol/dm³ $\text{NaOH}$.**

(a) $\text{HCl}$ is strong, so $\lbrack \text{H}^{+}\rbrack = 0.020$.

$\lbrack \text{H}^{+}\rbrack = 0.020$ mol/dm³, $\text{pH} = ?$.

$$\begin{aligned}
\text{pH} &= -\log_{10}\lbrack \text{H}^{+}\rbrack &&\text{put the value in} \\
&= -\log_{10}0.020 &&\text{take the log} \\
&= \mathbf{1.70}
\end{aligned}$$

(b) $\lbrack \text{OH}^{-}\rbrack = 0.0050$ mol/dm³, $\text{pOH} = ?$.

$$\begin{aligned}
\text{pOH} &= -\log_{10}\lbrack \text{OH}^{-}\rbrack &&\text{put the value in} \\
&= -\log_{10}0.0050 &&\text{take the log} \\
&= 2.30
\end{aligned}$$

$\text{pOH} = 2.30$, $\text{pH} = ?$.

$$\begin{aligned}
\text{pH} &= 14 - \text{pOH} &&\text{put the value in} \\
&= 14 - 2.30 &&\text{subtract} \\
&= \mathbf{11.70}
\end{aligned}$$

![Both on the pH scale.](images/c12-ex1.svg)

## Worked example 2: go backwards
<!-- bite: 7c5a1c3a-62cf-4039-8724-b65d3e457c02 -->

**The pH of a cola is 2.5. Find $\lbrack \text{H}^{+}\rbrack$.**

$\text{pH} = 2.5$, $\lbrack \text{H}^{+}\rbrack = ?$.

$$\begin{aligned}
\lbrack \text{H}^{+}\rbrack  &= 10^{-\text{pH}} &&\text{put the pH in} \\
&= 10^{-2.5} &&\text{work out the power} \\
&= \mathbf{3.2 \times 10^{-3} \text{ mol/dm}^3}
\end{aligned}$$

That is about 30 000 times as much as in pure water. Your teeth know it.

![Cola at 2.5 on the scale.](images/c12-ex2.svg)

## Weak acids
<!-- bite: 2e46502f-7654-483d-875b-394150a5b303 -->

For a weak acid $\text{HA} \rightleftharpoons \text{H}^{+} + \text{A}^{-}$ the equilibrium constant has its own name:

> **The acid dissociation constant is $K_a = \dfrac{\lbrack \text{H}^{+}\rbrack\lbrack \text{A}^{-}\rbrack}{\lbrack \text{HA}\rbrack}$.**

**Dissociation** means "splitting apart". A bigger $K_a$ is a stronger acid. We often use $\text{p}K_a = -\log_{10}K_a$. There, **smaller** is stronger.

Only little splits, so $\lbrack \text{HA}\rbrack$ stays about $c$, and $\lbrack \text{H}^{+}\rbrack = \lbrack \text{A}^{-}\rbrack$. That gives a short cut:

$$\lbrack \text{H}^{+}\rbrack = \sqrt{K_ac}$$

![A weak acid with three of a hundred molecules split.](images/c12-weak.svg)

## Worked example 3: vinegar
<!-- bite: 2db06532-990d-41d8-8f88-a2b8bc34b720 -->

**Find the pH of 0.10 mol/dm³ ethanoic acid. ($K_a = 1.8 \times 10^{-5}$) What share of it is split?**

$K_a = 1.8 \times 10^{-5}$, $c = 0.10$ mol/dm³, $\lbrack \text{H}^{+}\rbrack = ?$.

$$\begin{aligned}
\lbrack \text{H}^{+}\rbrack  &= \sqrt{K_ac} &&\text{put the values in} \\
&= \sqrt{1.8 \times 10^{-5} \times 0.10} &&\text{multiply under the root} \\
&= \sqrt{1.8 \times 10^{-6}} &&\text{take the square root} \\
&= 1.34 \times 10^{-3} \text{ mol/dm}^3
\end{aligned}$$

$\lbrack \text{H}^{+}\rbrack = 1.34 \times 10^{-3}$ mol/dm³, $\text{pH} = ?$.

$$\begin{aligned}
\text{pH} &= -\log_{10}\lbrack \text{H}^{+}\rbrack &&\text{put the value in} \\
&= -\log_{10}(1.34 \times 10^{-3}) &&\text{take the log} \\
&= \mathbf{2.87}
\end{aligned}$$

$\lbrack \text{H}^{+}\rbrack = 1.34 \times 10^{-3}$ mol/dm³, $c = 0.10$ mol/dm³, $\text{share} = ?$.

$$\begin{aligned}
\text{share} &= \frac{\lbrack \text{H}^{+}\rbrack }{c} &&\text{put the values in} \\
&= \frac{1.34 \times 10^{-3}}{0.10} &&\text{divide} \\
&= 0.0134 &&\text{multiply by 100 to get per cent} \\
&= \mathbf{1.3\%}
\end{aligned}$$

A strong acid of the same concentration would have pH 1.

![The strong acid at pH 1 and vinegar at 2.87.](images/c12-ex3.svg)

## Neutralisation and titration
<!-- bite: d238ecd6-5e58-400b-85e8-d81c919bb33f -->

> **Neutralisation is the reaction of an acid with a base to give a salt and water.**

At its heart it is always $\text{H}^{+} + \text{OH}^{-} \rightarrow \text{H}_2\text{O}$. When your stomach burns, you swallow a base: antacid.

> **A titration finds the concentration of a solution by adding another one of known concentration until the reaction is just complete.**

You let the acid run from a **burette** into the base. An **indicator** changes its colour at the end. For $a$ moles of acid to $b$ moles of base:

$$\frac{c_AV_A}{c_BV_B} = \frac ab$$

![A burette over a flask with an indicator.](images/c12-titration.svg)

## Worked example 4: a titration
<!-- bite: c85af1f7-991a-4990-9756-2c7ed483130b -->

**25.0 cm³ of $\text{NaOH}$ need 20.0 cm³ of 0.050 mol/dm³ $\text{H}_2\text{SO}_4$. Find the concentration of the $\text{NaOH}$.**

$$\text{H}_2\text{SO}_4 + 2\,\text{NaOH} \rightarrow \text{Na}_2\text{SO}_4 + 2\,\text{H}_2\text{O}$$

So $a = 1$ and $b = 2$.

$b = 2$, $c_A = 0.050$ mol/dm³, $V_A = 20.0$ cm³, $a = 1$, $V_B = 25.0$ cm³, $c_B = ?$.

$$\begin{aligned}
\frac{c_AV_A}{c_BV_B} &= \frac ab &&\text{multiply both sides by b} \\
\frac{b\,c_AV_A}{c_BV_B} &= a &&\text{multiply both sides by the concentration of the base} \\
\frac{b\,c_AV_A}{V_B} &= a\,c_B &&\text{divide both sides by a} \\
c_B &= \frac{b\,c_AV_A}{a\,V_B} &&\text{put the values in} \\
&= \frac{2 \times 0.050 \times 20.0}{1 \times 25.0} &&\text{multiply 2 by 0.050} \\
&= \frac{0.1 \times 20.0}{1 \times 25.0} &&\text{multiply 0.1 by 20.0} \\
&= \frac{2}{1 \times 25.0} &&\text{multiply below} \\
&= \frac{2}{25} &&\text{divide} \\
&= \mathbf{0.080 \text{ mol/dm}^3}
\end{aligned}$$

![The burette reading of 20.0 and the flask with 25.0.](images/c12-ex4.svg)

## The titration curve and the indicator
<!-- bite: ac7fab62-c6d5-4d0c-835d-40ffc3ca1868 -->

Add a base to an acid, drop by drop. The pH creeps up, then **jumps** at the end point, and then creeps again. An indicator must change its colour **inside the jump**.

| Acid and base | The jump lies around | Indicator |
| :--- | :-: | :--- |
| strong and strong | 7 | methyl orange or phenolphthalein |
| weak acid, strong base | 9 | phenolphthalein (8.3–10) |
| strong acid, weak base | 5 | methyl orange (3.1–4.4) |

![The pH jumps when 25 cm³ of base are in.](images/c12-curve.svg)

## Buffers
<!-- bite: d32da1dd-b66d-40e1-a3ef-334f1c331e06 -->

Your blood has pH 7.4. If it falls to 7.0, you are in danger. You eat oranges and nothing happens, because blood is a buffer.

> **A buffer is a solution that keeps its pH nearly constant when a little acid or base is added.**

It is a mix of a **weak acid and its salt**. Added acid is caught by $\text{A}^{-}$, and added base is caught by $\text{HA}$. Take $K_a$, solve for $\lbrack \text{H}^{+}\rbrack$ and take logs:

$$\text{pH} = \text{p}K_a + \log_{10}\frac{\lbrack \text{A}^{-}\rbrack}{\lbrack \text{HA}\rbrack}$$

This is the **Henderson–Hasselbalch equation**.

![A buffer as two buckets that catch acid and base.](images/c12-buffer.svg)

## Worked example 5: a vinegar buffer
<!-- bite: e3502c0c-cdd7-4ff2-a0f0-2130ca702479 -->

**A solution has 0.10 mol/dm³ ethanoic acid (p$K_a = 4.74$) and 0.20 mol/dm³ sodium ethanoate. Find its pH.**

$\text{p}K_a = 4.74$, $\lbrack \text{A}^{-}\rbrack = 0.20$ mol/dm³, $\lbrack \text{HA}\rbrack = 0.10$ mol/dm³, $\text{pH} = ?$.

$$\begin{aligned}
\text{pH} &= \text{p}K_a + \log_{10}\frac{\lbrack \text{A}^{-}\rbrack }{\lbrack \text{HA}\rbrack } &&\text{put the values in} \\
&= 4.74 + \log_{10}\frac{0.20}{0.10} &&\text{divide} \\
&= 4.74 + \log_{10}2 &&\text{take the log} \\
&= 4.74 + 0.30 &&\text{add} \\
&= \mathbf{5.04}
\end{aligned}$$

![The buffer at 5.04, a bit above its pKa.](images/c12-ex5.svg)

## Salts
<!-- bite: cf587604-ab76-4650-89f6-bc943a38f2a9 -->

> **A salt is an ionic compound formed when the hydrogen ions of an acid are replaced by metal ions or ammonium ions.**

| Kind | Example |
| :--- | :--- |
| **normal**: all H replaced | $\text{NaCl}$, $\text{Na}_2\text{SO}_4$ |
| **acid**: some H left | $\text{NaHSO}_4$, $\text{NaHCO}_3$ (baking soda) |
| **basic**: some OH left | $\text{Mg}(\text{OH})\text{Cl}$ |
| **double**: two salts in one crystal | alum, $\text{KAl}(\text{SO}_4)_2\cdot 12\,\text{H}_2\text{O}$ |

Make a soluble one from an acid and a base, metal or carbonate. Make an insoluble one by mixing two solutions: the salt falls out (**precipitation**): $\text{AgNO}_3 + \text{NaCl} \rightarrow \text{AgCl} + \text{NaNO}_3$.

![Four ways to make a salt.](images/c12-salts.svg)

## Is a salt neutral?
<!-- bite: b4b89b69-cbb4-4cec-b402-be5106c2aa6e -->

Not always! Some ions pull water apart. This is **hydrolysis** ("splitting with water").

| Salt of | Solution | Example |
| :--- | :--- | :--- |
| strong acid + strong base | neutral | $\text{NaCl}$ |
| weak acid + strong base | **basic** | $\text{Na}_2\text{CO}_3$, soap |
| strong acid + weak base | **acidic** | $\text{NH}_4\text{Cl}$ |

Remember: the **strong** parent wins.

![Three beakers: neutral, basic and acidic.](images/c12-hydrolysis.svg)

## A salt that hardly dissolves
<!-- bite: a062c9b0-38ed-4140-bcc8-667744303035 -->

A little of every "insoluble" salt does dissolve: $\text{AgCl(s)} \rightleftharpoons \text{Ag}^{+} + \text{Cl}^{-}$. The solid is left out of the constant:

> **The solubility product $K_{sp}$ is the product of the concentrations of the ions in a saturated solution, each raised to its number.**

**Saturated** means that no more will dissolve.

**Example:** $K_{sp} = 1.8 \times 10^{-10}$ for $\text{AgCl}$. If $s$ mol/dm³ dissolve, then both ions are $s$:

$$\begin{aligned}
K_{sp} &= s \times s &&\text{take the root of both sides} \\
s &= \sqrt{1.8 \times 10^{-10}} &&\text{take the square root} \\
&= \mathbf{1.3 \times 10^{-5} \text{ mol/dm}^3}
\end{aligned}$$

![A solid at the bottom, and few ions above it.](images/c12-ksp.svg)

## Common pitfalls
<!-- bite: 4854853a-768e-4b28-93e5-ef8f6305cba7 -->

- **"Strong means concentrated."** Strong tells the share that splits.
- **pH of a base with $-\log$ of $\lbrack \text{OH}^{-}\rbrack$.** That is pOH. Take it from 14.
- **$\lbrack \text{H}^{+}\rbrack = c$ for a weak acid.** Use $K_a$.
- **Forgetting the 2 in $\text{H}_2\text{SO}_4$.** One mole gives two protons.
- **"All salts are neutral."** Look at the parents.

## Check your understanding
<!-- bite: 04f4e145-654b-4b88-91ad-2df9e9e92207 -->

1. <!-- q: mcq id="167ec8a6" -->
   In $\text{HCl} + \text{H}_2\text{O} \rightarrow \text{H}_3\text{O}^{+} + \text{Cl}^{-}$, water is

   - [ ] an acid
   - [x] a base
   - [ ] a salt
   - [ ] a catalyst

   <details><summary>Answer</summary>

   It takes a proton.

   </details>

2. <!-- q: mcq id="e3942eba" -->
   A solution of pH 3 has how many times as much $\text{H}^{+}$ as one of pH 5?

   - [ ] 2
   - [ ] 20
   - [x] 100
   - [ ] 1000

   <details><summary>Answer</summary>

   Two steps of ten: $10 \times 10$.

   </details>

3. <!-- q: mcq id="b747be12" -->
   Which salt gives a basic solution?

   - [ ] $\text{NaCl}$
   - [ ] $\text{NH}_4\text{Cl}$
   - [x] $\text{CH}_3\text{COONa}$
   - [ ] $\text{KNO}_3$

   <details><summary>Answer</summary>

   Its parents are a weak acid and a strong base. The strong one wins.

   </details>

4. <!-- q: open id="e17cbf07" -->
   How does a buffer deal with a little added acid?

   <details><summary>Answer</summary>

   The ion $\text{A}^{-}$ of its salt takes the extra $\text{H}^{+}$ and becomes $\text{HA}$. So $\lbrack \text{H}^{+}\rbrack$, and the pH, hardly change.

   </details>

## Check your understanding: worked problems
<!-- bite: 4c969548-c0e8-4fd4-9474-1ac0ad7f4740 -->

1. <!-- q: exact id="21e0f499" answer="2.0" -->
   Find the pH of 0.0050 mol/dm³ $\text{H}_2\text{SO}_4$. (It gives both protons.)

   <details><summary>Answer</summary>

   Each molecule of the acid gives 2 $\text{H}^{+}$, so there are twice as many: 2 times 0.0050 mol/dm³.

   $\lbrack \text{H}^{+}\rbrack = 0.010$ mol/dm³, $\text{pH} = ?$.

   $$\begin{aligned}
\text{pH} &= -\log_{10}\lbrack \text{H}^{+}\rbrack &&\text{put the value in} \\
&= -\log_{10}0.010 &&\text{take the log} \\
&= \mathbf{2.0}
\end{aligned}$$

   </details>

2. <!-- q: exact id="9fa3c2f8" answer="0.12" -->
   25.0 cm³ of $\text{HCl}$ need 30.0 cm³ of 0.10 mol/dm³ $\text{NaOH}$. Find the concentration of the acid in mol/dm³.

   <details><summary>Answer</summary>

   One mole of acid takes one mole of base.

   $c_B = 0.10$ mol/dm³, $V_B = 30.0$ cm³, $V_A = 25.0$ cm³, $c_A = ?$.

   $$\begin{aligned}
c_AV_A &= c_BV_B &&\text{divide both sides by the volume of the acid} \\
c_A &= \frac{c_BV_B}{V_A} &&\text{put the values in} \\
&= \frac{0.10 \times 30.0}{25.0} &&\text{multiply on top} \\
&= \frac{3}{25.0} &&\text{divide} \\
&= \mathbf{0.12 \text{ mol/dm}^3}
\end{aligned}$$

   </details>

3. <!-- q: exact id="d6f0ac97" answer="3.0" sigfigs="2" -->
   A weak acid of 0.10 mol/dm³ has $K_a = 1.0 \times 10^{-5}$. Find its pH.

   <details><summary>Answer</summary>

   $K_a = 1.0 \times 10^{-5}$, $c = 0.10$ mol/dm³, $\text{pH} = ?$.

   $$\begin{aligned}
\lbrack \text{H}^{+}\rbrack  &= \sqrt{K_ac} &&\text{put the values in} \\
&= \sqrt{1.0 \times 10^{-5} \times 0.10} &&\text{multiply under the root} \\
&= \sqrt{1 \times 10^{-6}} &&\text{take the square root} \\
&= 1.0 \times 10^{-3} &&\text{take minus the log} \\
\text{pH} &= \mathbf{3.0}
\end{aligned}$$

   </details>

4. <!-- q: exact id="869680e8" answer="9.26" -->
   A buffer has equal concentrations of $\text{NH}_4^{+}$ (p$K_a = 9.26$) and $\text{NH}_3$. Find its pH.

   <details><summary>Answer</summary>

   $\text{p}K_a = 9.26$, $\frac{\lbrack \text{NH}_3\rbrack }{\lbrack \text{NH}_4^{+}\rbrack } = 1$, $\text{pH} = ?$.

   $$\begin{aligned}
\text{pH} &= \text{p}K_a + \log_{10}\frac{\lbrack \text{NH}_3\rbrack }{\lbrack \text{NH}_4^{+}\rbrack } &&\text{put equal values in} \\
&= 9.26 + \log_{10}1 &&\text{take the log} \\
&= 9.26 + 0 &&\text{add} \\
&= \mathbf{9.26}
\end{aligned}$$

   </details>

## Flashcards
<!-- bite: 5b222219-e439-4f44-b2d6-527afa0e0801 -->

1. <!-- card: id="1ca4d2a0" --> What is a Brønsted–Lowry acid?

   <details><summary>Answer</summary>

   A substance that gives a proton.

   </details>

2. <!-- card: id="a0e0c9e4" --> What is a Lewis acid?

   <details><summary>Answer</summary>

   A substance that takes an electron pair.

   </details>

3. <!-- card: id="20a35549" --> What is pH?

   <details><summary>Answer</summary>

   $-\log_{10}\lbrack \text{H}^{+}\rbrack$.

   </details>

4. <!-- card: id="68b3f438" --> What is $K_w$ at 25 °C?

   <details><summary>Answer</summary>

   $\lbrack \text{H}^{+}\rbrack\lbrack \text{OH}^{-}\rbrack = 1.0 \times 10^{-14}$, so pH + pOH = 14.

   </details>

5. <!-- card: id="108b5c8b" --> How do you find $\lbrack \text{H}^{+}\rbrack$ of a weak acid?

   <details><summary>Answer</summary>

   $\lbrack \text{H}^{+}\rbrack = \sqrt{K_ac}$.

   </details>

6. <!-- card: id="e30e5271" --> What is a buffer?

   <details><summary>Answer</summary>

   A weak acid with its salt, which keeps the pH nearly constant.

   </details>

7. <!-- card: id="8a4979d8" --> What is the buffer equation?

   <details><summary>Answer</summary>

   $\text{pH} = \text{p}K_a + \log_{10}\frac{\lbrack \text{A}^{-}\rbrack}{\lbrack \text{HA}\rbrack}$.

   </details>

8. <!-- card: id="82915097" --> What is a salt?

   <details><summary>Answer</summary>

   An ionic compound in which metal or ammonium ions replace the H of an acid.

   </details>

## Before moving on
<!-- bite: 5e61f6c3-7f8e-457f-83ac-a939e6ebbe23 -->

You are done when you can, with the lesson closed:


- [ ] Find the pH of a strong base.
- [ ] Work out a titration with $\text{H}_2\text{SO}_4$.
- [ ] Say whether $\text{NH}_4\text{Cl}$ is acidic, and why.

Here one substance handed a proton to another. In the next kind of reaction they hand over electrons, and you can light a lamp with that. **Next:** [[chemistry/13-redox-and-electrochemistry|Redox and Electrochemistry]].

## Related
<!-- bite: 594af915-60c9-4a53-b424-7860a93e5423 -->

- [[chemistry/11-chemical-equilibrium|Chemical Equilibrium]]: the balance behind $K_a$, $K_w$ and $K_{sp}$
- [[chemistry/25-aldehydes-ketones-and-carboxylic-acids|Aldehydes, Ketones and Carboxylic Acids]]: acids of organic chemistry

## About this lesson
<!-- bite: 3afb7301-7e9f-421f-8045-a65c075f22bd -->

**Level:** Foundation. **Covers:** Arrhenius, Brønsted–Lowry and Lewis acids and bases, strong and weak acids, pH, $K_w$, $K_a$, neutralisation, titration, indicators, buffers, kinds of salts, hydrolysis and the solubility product. Every answer is checked, and every picture drawn, by `scripts/diagrams/chemistry_102.py`.
