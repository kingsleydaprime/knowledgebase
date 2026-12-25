---
id: 9ed7585a-4d4c-4684-9622-b891442ebbad
---

# Isolating and Identifying Organic Compounds

**To know a compound, you first get it pure, then find which atoms it has, and last find how they are joined.**

## Before you start
<!-- bite: b7515ecd-c140-4dcd-ad8a-bc01e1a2419d -->

- You know empirical and molecular formulas: [[chemistry/07-chemical-equations-and-stoichiometry|Chemical Equations and Stoichiometry]].
- You know intermolecular forces and boiling: [[chemistry/06-intermolecular-forces-and-solids|Intermolecular Forces and Solids]] and [[chemistry/08-gases-and-the-kinetic-theory|Gases and the Kinetic Theory]].
- You know the functional groups: [[chemistry/18-naming-organic-compounds|Naming Organic Compounds]].

**What you will be able to do after this lesson:**


1. Choose a way to purify a compound.
2. Work with $R_f$ and with an extraction.
3. Find a formula from a combustion.
4. Read simple spectra and put a structure together.

## The three questions
<!-- bite: 65c596e4-2108-49cc-928a-3b6a216e9688 -->

A healer gives you a leaf against fever. Which substance in it works? You need three steps:

1. **Isolate**: get it out, and **purify** it.
2. **Which atoms**, and how many? The formula.
3. **How are they joined?** The structure.

> **Purification is the separation of a substance from everything that is mixed with it.**

Every method uses a **difference**: in boiling point, in solubility, or in how well things stick.

![From a leaf to a structure in steps.](images/c20-steps.svg)

## Crystals: for solids
<!-- bite: 68c7e394-9c63-4ae2-bb47-b9f23e36b0c9 -->

> **Recrystallisation purifies a solid by dissolving it in a hot solvent and letting it crystallise as it cools.**

1. Dissolve the solid in as little **hot** solvent as possible.
2. Filter it hot: sand and dust stay behind.
3. Cool it. The substance crystallises. The small impurities stay **dissolved**.
4. Filter, wash with a little cold solvent, and dry.

A good solvent dissolves a lot when hot, and little when cold.

![Hot solution, cooling, crystals, filter.](images/c20-crystals.svg)

## Distillation: for liquids
<!-- bite: 137dcaaf-f6c8-4856-94d7-c2997bc1e29d -->

> **Distillation separates liquids by boiling the mixture and cooling the vapour back to a liquid.**

The one with the **lower** boiling point comes over first.

- **Simple**: when the boiling points lie far apart.
- **Fractional**: when they are close. The vapour climbs a column and boils again and again on the way. Refineries split crude oil like this, and it lifts ethanol from palm wine.
- **Vacuum**: under low pressure things boil at a lower temperature, so they don't burn.
- **Steam**: steam carries oily substances over below 100 °C. That is how people win the oil of lemon grass.

![A distillation: flask, thermometer, condenser and receiver.](images/c20-distil.svg)

## Extraction: let another liquid take it
<!-- bite: 13b1f8a1-52eb-438d-84cd-b5ea23d89ae8 -->

Shake a water solution with a liquid that doesn't mix with water, such as ether. The substance goes to the liquid it **likes better**.

$$K_D = \frac{\text{concentration in ether}}{\text{concentration in water}}$$

$K_D$ is the **partition coefficient**. If $V_w$ is the volume of water and $V_e$ that of ether, the share that **stays** in the water after one shake is

$$q = \frac{V_w}{V_w + K_DV_e}$$

![A separating funnel with ether on top of water.](images/c20-funnel.svg)

## Worked example 1: once or twice?
<!-- bite: 1ef6bc6a-48a6-481d-a975-bcf924358927 -->

**100 cm³ of water holds a compound with $K_D = 4.0$. You have 50 cm³ of ether. How much stays in the water if you use it (a) all at once, (b) in two parts of 25 cm³?**

$V_w = 100$ cm³, $K_D = 4.0$, $V_e = 50$ cm³, $q = ?$.

$$\begin{aligned}
q &= \frac{V_w}{V_w + K_DV_e} &&\text{put 50 cm³ in} \\
&= \frac{100}{100 + 4.0 \times 50} &&\text{multiply 4.0 by 50} \\
&= \frac{100}{100 + 200} &&\text{add below} \\
&= \frac{100}{300} &&\text{divide} \\
&= \mathbf{0.33}
\end{aligned}$$

$V_w = 100$ cm³, $K_D = 4.0$, $V_e = 25$ cm³, $q^2 = ?$.

$$\begin{aligned}
q^2 &= \left(\frac{V_w}{V_w + K_DV_e}\right)^2 &&\text{put the values in} \\
&= \left(\frac{100}{100 + 4.0 \times 25}\right)^2 &&\text{multiply below} \\
&= \left(\frac{100}{100 + 100}\right)^2 &&\text{add below} \\
&= \left(\frac{100}{200}\right)^2 &&\text{divide} \\
&= 0.50^2 &&\text{square 0.50} \\
&= \mathbf{0.25}
\end{aligned}$$

Two small portions take **more** out than one big one. It is like rinsing soap from a cloth: twice with half a bucket beats once with a full one.

![33% stays after one shake, 25% after two small ones.](images/c20-ex1.svg)

## Chromatography
<!-- bite: 0558cfe4-6f21-4eab-a4f0-338d6c0a9998 -->

> **Chromatography separates substances by carrying them with a moving phase past a fixed phase, to which they stick differently.**

A **phase** here is simply a layer or a material. In **thin-layer chromatography** a liquid climbs up a white plate. Substances that stick to the plate stay behind. The others ride along.

$$R_f = \frac{\text{distance of the spot}}{\text{distance of the liquid}}$$

$R_f$ lies between 0 and 1. The same substance on the same plate with the same liquid always has the same $R_f$.

**Column** chromatography does it with grams, and **gas** chromatography finds drugs in an athlete's blood.

![A plate with a start line, two spots and the front of the liquid.](images/c20-tlc.svg)

## Worked example 2: is it the same dye?
<!-- bite: 73d6007e-c274-49c2-9a1d-5cee030812bc -->

**The liquid climbs 8.0 cm. A dye climbs 5.6 cm. Food colour A is known to have $R_f = 0.70$, and B has 0.45. Which one is it?**

$\text{distance of the spot} = 5.6$ cm, $\text{distance of the liquid} = 8.0$ cm, $R_f = ?$.

$$\begin{aligned}
R_f &= \frac{\text{distance of the spot}}{\text{distance of the liquid}} &&\text{put the values in} \\
&= \frac{5.6}{8.0} &&\text{divide} \\
&= \mathbf{0.70}
\end{aligned}$$

It fits **A**.

![The spot at 5.6 cm of 8.0 cm.](images/c20-ex2.svg)

## Is it pure?
<!-- bite: 7a25d9d1-f0c4-4654-8693-31ce51eeaf1d -->

- A pure solid melts **sharply**, within 1 °C. An impure one melts **lower**, and slowly, over several degrees. (That is why salt melts ice.)
- A pure liquid boils at **one** temperature.
- On a plate it gives only **one** spot.

![A sharp and a slow melting.](images/c20-pure.svg)

## Which elements?
<!-- bite: d1cf5618-b4df-4b76-8e14-9c315c32c921 -->

**Lassaigne's test**: melt the compound with sodium, and dissolve it in water. Now the elements are ions, and you can test for them:

- **nitrogen**: Prussian **blue** with iron salts,
- **sulfur**: **black** $\text{PbS}$ with a lead salt,
- **halogens**: with $\text{AgNO}_3$, white for $\text{Cl}$, cream for $\text{Br}$, yellow for $\text{I}$.

Carbon and hydrogen: burn it. $\text{CO}_2$ turns lime water **milky**, and water turns white copper sulfate **blue**.

![Colours of the tests for nitrogen, sulfur and halogens.](images/c20-tests.svg)

## Worked example 3: burn it and weigh
<!-- bite: 1111ee3b-a410-46b4-a43a-fab9fa737c9d -->

**0.46 g of a compound of $\text{C}$, $\text{H}$ and $\text{O}$ burns to 0.88 g of $\text{CO}_2$ and 0.54 g of $\text{H}_2\text{O}$. Its molar mass is 46 g/mol. Find its formula.**

$m(\text{CO}_2) = 0.88$ g, $m(\text{H}_2\text{O}) = 0.54$ g, $m = 0.46$ g, $n(\text{C}) = ?$, $n(\text{H}) = ?$, $n(\text{O}) = ?$.

$$\begin{aligned}
n(\text{C}) &= \frac{m(\text{CO}_2)}{44} &&\text{put the value in} \\
&= \frac{0.88}{44} &&\text{divide} \\
&= 0.020 \text{ mol} &&\text{now the hydrogen; each water has two} \\
n(\text{H}) &= 2 \times \frac{m(\text{H}_2\text{O})}{18} &&\text{put the value in} \\
&= 2 \times \frac{0.54}{18} &&\text{divide} \\
&= 2 \times 0.03 &&\text{multiply} \\
&= 0.060 \text{ mol} &&\text{the rest of the mass is oxygen} \\
m(\text{O}) &= m - 12\,n(\text{C}) - 1\,n(\text{H}) &&\text{put the values in} \\
&= 0.46 - 12 \times 0.020 - 1 \times 0.060 &&\text{multiply 12 by 0.020} \\
&= 0.46 - 0.24 - 1 \times 0.060 &&\text{multiply 1 by 0.060} \\
&= 0.46 - 0.24 - 0.06 &&\text{take 0.24 away} \\
&= 0.22 - 0.06 &&\text{subtract} \\
&= 0.16 \text{ g} &&\text{divide by 16 to get moles} \\
n(\text{O}) &= \frac{m(\text{O})}{16} &&\text{put the value in} \\
&= \frac{0.16}{16} &&\text{divide} \\
&= 0.010 \text{ mol}
\end{aligned}$$

The ratio is $0.020 : 0.060 : 0.010 = 2 : 6 : 1$. The empirical formula is $\text{C}_2\text{H}_6\text{O}$, with 46 g/mol. So it is also the **molecular formula: $\text{C}_2\text{H}_6\text{O}$**.

Ethanol? Or $\text{CH}_3\text{OCH}_3$? The formula alone can't say.

![The mass is shared out among carbon, hydrogen and oxygen.](images/c20-ex3.svg)

## Worked example 4: rings and double bonds
<!-- bite: 528ee849-0e35-4297-ba34-f76bed126311 -->

> **The degree of unsaturation is the number of rings and pi bonds in a molecule.**

$$DU = \frac{2C + 2 + N - H - X}{2}$$

Here $C$, $N$, $H$ and $X$ are the numbers of carbon, nitrogen, hydrogen and halogen atoms. Oxygen doesn't count.

**Find it for (a) benzene $\text{C}_6\text{H}_6$ and (b) $\text{C}_4\text{H}_8\text{O}$.**

$C = 6$, $H = 6$, $DU = ?$.

$$\begin{aligned}
DU &= \frac{2C + 2 - H}{2} &&\text{put the values in} \\
&= \frac{2 \times 6 + 2 - 6}{2} &&\text{multiply 2 by 6} \\
&= \frac{12 + 2 - 6}{2} &&\text{add 2 on top} \\
&= \frac{14 - 6}{2} &&\text{subtract on top} \\
&= \frac{8}{2} &&\text{divide} \\
&= \mathbf{4}
\end{aligned}$$

One ring and three pi bonds.

$C = 4$, $H = 8$, $DU = ?$.

$$\begin{aligned}
DU &= \frac{2C + 2 - H}{2} &&\text{put the values in} \\
&= \frac{2 \times 4 + 2 - 8}{2} &&\text{multiply 2 by 4} \\
&= \frac{8 + 2 - 8}{2} &&\text{add 2 on top} \\
&= \frac{10 - 8}{2} &&\text{subtract on top} \\
&= \frac{2}{2} &&\text{divide} \\
&= \mathbf{1}
\end{aligned}$$

One ring **or** one double bond.

![Benzene: one ring and three pi bonds.](images/c20-ex4.svg)

## Four machines
<!-- bite: 0f03aac9-a5f0-496f-86ba-ca75f54d6f02 -->

> **Spectroscopy finds out about a substance from the way it takes in or sends out radiation.**

- **Mass spectrometer**: breaks the molecule into charged pieces and weighs them. The heaviest piece gives the **molar mass**.
- **Infrared (IR)**: bonds shake. Each kind of bond takes its own frequency. It shows the **functional groups**.
- **NMR**: hydrogens in a strong magnet answer differently, depending on their neighbours. It shows the **skeleton**. (A hospital's MRI does the same with your body.)
- **Ultraviolet (UV)**: shows double bonds that stand in a row.

![What each of the four machines tells you.](images/c20-machines.svg)

## Reading an IR spectrum
<!-- bite: d61e99fc-93ec-4fbc-ae75-34992a866666 -->

IR is given in **wavenumbers**, cm⁻¹:

| Bond | cm⁻¹ |
| :--- | :-: |
| $\text{O}{-}\text{H}$ in alcohols | 3200–3600, broad |
| $\text{O}{-}\text{H}$ in acids | 2500–3300, very broad |
| $\text{N}{-}\text{H}$ | 3300–3500 |
| $\text{C}{\equiv}\text{N}$ | about 2250 |
| $\text{C}{=}\text{O}$ | about 1700, strong |

## Reading an NMR spectrum
<!-- bite: 6e3d250e-a9f4-44c0-918c-79e68cfbed94 -->

In ¹H-NMR:

- The **number of signals** is the number of different kinds of $\text{H}$.
- The **area** tells how many $\text{H}$ each kind has.
- The **splitting**: $n$ neighbours split a signal into $n + 1$ lines.
- The place, in ppm: $\text{CH}_3$ about 1, next to $\text{C}{=}\text{O}$ about 2, next to $\text{O}$ about 4, ring 7, $\text{CHO}$ 10, $\text{COOH}$ 11.

![An infrared spectrum with a deep band at 1715.](images/c20-ir.svg)

## Worked example 5: put it together
<!-- bite: d0f3bf93-9dfa-4541-b7d0-715d3b1fb445 -->

**A compound $\text{C}_2\text{H}_4\text{O}_2$ shows IR bands at 1715 and a very broad one at 3000 cm⁻¹. Its NMR has a signal at 2.1 ppm (3 $\text{H}$, one line) and one at 11.4 ppm (1 $\text{H}$). What is it?**

1. $DU = \frac{2 \times 2 + 2 - 4}{2} = 1$: one double bond.
2. 1715: $\text{C}{=}\text{O}$. Very broad at 3000: $\text{O}{-}\text{H}$ of an **acid**.
3. 11.4 ppm: $\text{COOH}$. 2.1 ppm with 3 $\text{H}$: a $\text{CH}_3$ next to $\text{C}{=}\text{O}$. One line, so no neighbours with $\text{H}$.

It is **ethanoic acid, $\text{CH}_3\text{COOH}$**.

![The NMR spectrum with its two signals and the molecule.](images/c20-ex5.svg)

## Common pitfalls
<!-- bite: 88c56e0f-2c3b-4ed0-8a28-bbccd7695613 -->

- **Too much solvent in a recrystallisation.** Then nothing crystallises.
- **"$R_f$ can be above 1."** The spot never overtakes the liquid.
- **Forgetting that water has two $\text{H}$.** Double the moles.
- **Taking all the oxygen in $\text{CO}_2$ and $\text{H}_2\text{O}$ for the compound's.** Most came from the air. Use the missing mass.
- **$n + 1$ with the wrong $n$.** Count the $\text{H}$ on the **neighbour** carbons.

## Check your understanding
<!-- bite: 69456092-ca84-449b-9eed-5f950bf22f36 -->

1. <!-- q: mcq id="2b534cec" -->
   You want to separate two liquids that boil at 78 °C and 100 °C. What do you use?

   - [ ] recrystallisation
   - [x] fractional distillation
   - [ ] filtration
   - [ ] a magnet

   <details><summary>Answer</summary>

   The boiling points are close.

   </details>

2. <!-- q: mcq id="35e3b2c2" -->
   What does an impure solid do?

   - [ ] melts higher
   - [x] melts lower and slowly
   - [ ] melts sharply
   - [ ] doesn't melt

   <details><summary>Answer</summary>

   Impurities disturb the crystal.

   </details>

3. <!-- q: mcq id="aa42a503" -->
   A strong IR band near 1700 cm⁻¹ shows

   - [ ] $\text{O}{-}\text{H}$
   - [ ] $\text{C}{-}\text{H}$
   - [x] $\text{C}{=}\text{O}$
   - [ ] $\text{C}{\equiv}\text{N}$

   <details><summary>Answer</summary>

   The carbonyl band is the easiest one to see.

   </details>

4. <!-- q: open id="95567d96" -->
   Why is it better to extract three times with a little solvent than once with a lot?

   <details><summary>Answer</summary>

   Each time fresh solvent takes its share of what is left, and the shares multiply. So less stays behind.

   </details>

## Check your understanding: worked problems
<!-- bite: ae034e4f-89e6-4e0d-8e96-10d608c60c51 -->

1. <!-- q: exact id="40f0e705" answer="0.60" accept="0.6" -->
   The liquid climbs 10.0 cm and a spot 6.0 cm. Find $R_f$.

   <details><summary>Answer</summary>

   $d_{\text{spot}} = 6.0$ cm, $d_{\text{solvent}} = 10.0$ cm, $R_f = ?$.

   $$\begin{aligned}
   R_f &= \frac{d_{\text{spot}}}{d_{\text{solvent}}} &&\text{put the values in} \\
   &= \frac{6.0}{10.0} &&\text{divide} \\
   &= \mathbf{0.60}
   \end{aligned}$$

   </details>

2. <!-- q: open id="4703eb51" -->
   0.30 g of a compound of $\text{C}$, $\text{H}$ and $\text{O}$ gives 0.44 g of $\text{CO}_2$ and 0.18 g of $\text{H}_2\text{O}$. Its molar mass is 60 g/mol. Find its molecular formula.

   <details><summary>Answer</summary>

   $\text{C}$: $\frac{0.44}{44} = 0.010$ mol. $\text{H}$: $2 \times \frac{0.18}{18} = 0.020$ mol. $\text{O}$: $0.30 - 0.12 - 0.02 = 0.16$ g, or 0.010 mol. So $\text{CH}_2\text{O}$, with 30 g/mol, and twice that: **$\text{C}_2\text{H}_4\text{O}_2$**.

   </details>

3. <!-- q: exact id="2a41d20b" answer="5" -->
   Find the degree of unsaturation of $\text{C}_7\text{H}_6\text{O}$, the smell of almonds.

   <details><summary>Answer</summary>

   $C = 7$, $H = 6$, $DU = ?$.

   $$\begin{aligned}
   DU &= \frac{2C + 2 - H}{2} &&\text{put the values in} \\
   &= \frac{2 \times 7 + 2 - 6}{2} &&\text{multiply 2 by 7} \\
   &= \frac{14 + 2 - 6}{2} &&\text{add 2 on top} \\
   &= \frac{16 - 6}{2} &&\text{subtract on top} \\
   &= \frac{10}{2} &&\text{divide} \\
   &= \mathbf{5}
   \end{aligned}$$

   A benzene ring (4) and a $\text{C}{=}\text{O}$ (1).

   </details>

4. <!-- q: open id="9f7e89e5" -->
   How many signals has $\text{CH}_3{-}\text{CH}_2{-}\text{CO}{-}\text{CH}_2{-}\text{CH}_3$ in ¹H-NMR, and into how many lines are they split?

   <details><summary>Answer</summary>

   Two halves are alike, so **2 signals**. $\text{CH}_3$ has 2 neighbours: **3 lines**. $\text{CH}_2$ has 3 neighbours: **4 lines**.

   </details>

## Flashcards
<!-- bite: b1d0f6ca-19e9-4a41-a0cf-2798b69c7f32 -->

1. <!-- card: id="5d00cb8f" --> How does recrystallisation work?

   <details><summary>Answer</summary>

   Dissolve in little hot solvent, filter, cool; the pure solid crystallises and the impurities stay dissolved.

   </details>

2. <!-- card: id="5bc9b8d9" --> When do you need fractional distillation?

   <details><summary>Answer</summary>

   When the boiling points lie close together.

   </details>

3. <!-- card: id="f098ab53" --> What is $R_f$?

   <details><summary>Answer</summary>

   The distance of the spot divided by the distance of the liquid.

   </details>

4. <!-- card: id="3b906aa9" --> How do you see that a solid is pure?

   <details><summary>Answer</summary>

   It melts sharply, at the right temperature.

   </details>

5. <!-- card: id="fc3a585a" --> What is the degree of unsaturation?

   <details><summary>Answer</summary>

   The number of rings and pi bonds: $\frac{2C + 2 + N - H - X}{2}$.

   </details>

6. <!-- card: id="d104a9fc" --> What do mass, IR and NMR spectra show?

   <details><summary>Answer</summary>

   The molar mass, the functional groups, and the skeleton with its hydrogens.

   </details>

7. <!-- card: id="2498a290" --> What does the $n + 1$ rule say?

   <details><summary>Answer</summary>

   $n$ hydrogens on the neighbours split a signal into $n + 1$ lines.

   </details>

## Before moving on
<!-- bite: 0401e3f6-5acd-4825-8e45-17ddb9060273 -->

You are done when you can, with the lesson closed:


- [ ] Choose a method for a solid, and for two liquids.
- [ ] Find a formula from the masses of $\text{CO}_2$ and $\text{H}_2\text{O}$.
- [ ] Find a structure from a formula, two IR bands and two NMR signals.

$\text{C}_2\text{H}_6\text{O}$ was two things at once. How many molecules can hide behind one formula? More than you think, and some differ only like your two hands. **Next:** [[chemistry/21-stereochemistry|Stereochemistry]].

## Related
<!-- bite: 0bea3394-9a1e-4825-bbd9-742abe80f494 -->

- [[chemistry/07-chemical-equations-and-stoichiometry|Chemical Equations and Stoichiometry]]: empirical formulas
- [[physics/23-wave-optics|Wave Optics]]: light and its spectrum

## About this lesson
<!-- bite: 919df056-a209-439d-bc2b-bc57c6164741 -->

**Level:** Foundation. **Covers:** isolation and purification (recrystallisation, distillation, extraction, chromatography), qualitative and quantitative analysis, degree of unsaturation, and mass, IR, UV and NMR spectra. Every answer is checked, and every picture drawn, by `scripts/diagrams/chemistry_103.py`.
