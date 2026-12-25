---
id: 6398e988-3236-4aec-a169-80e43e57d331
---

# Radioactivity

**Some nuclei are unstable and break up by themselves, at a steady rate that nothing can change.**

## Before you start
<!-- bite: 782a7e12-4559-4421-ba2e-5db601a50db8 -->

- You know protons, neutrons, isotopes and the u: [[chemistry/02-atomic-structure|Atomic Structure]].
- You know the half-life of a first-order change, and $e^{-kt}$: [[chemistry/10-rates-of-reaction|Rates of Reaction]].

**What you will be able to do after this lesson:**


1. Tell alpha, beta and gamma rays apart.
2. Write and complete nuclear equations.
3. Use the half-life, also to find the age of old things.
4. Find a binding energy, and say what fission and fusion are.

## What radioactivity is
<!-- bite: f096b57b-5d2b-4e77-b016-e151a3fa8625 -->

In 1896 **Becquerel** left a uranium salt on a wrapped photographic plate in a dark drawer. The plate turned black. Something had come out of the salt, through the paper, with no light at all. **Marie and Pierre Curie** then found polonium and radium.

> **Radioactivity is the breaking up of unstable nuclei by themselves, with the emission of radiation.**

**Emission** means "sending out". An isotope that does this is a **radioisotope**.

It comes from the **nucleus**, so heat, pressure or a chemical bond change nothing. Burn uranium, and its oxide is just as radioactive.

![A nucleus throws out a particle and rays.](images/c14-what.svg)

## Three kinds of rays
<!-- bite: 644f0553-b6bb-45a0-81a2-d1e756594fbf -->

| | Alpha $\alpha$ | Beta $\beta$ | Gamma $\gamma$ |
| :--- | :--- | :--- | :--- |
| what it is | a helium nucleus ${}^{4}_{2}\text{He}$ | a fast electron | an electromagnetic wave |
| charge | $+2$ | $-1$ | 0 |
| stopped by | paper, skin | a few mm of aluminium | thick lead or concrete |
| ionises | strongly | less | weakly |
| in an electric field | bends a little, to $-$ | bends a lot, to $+$ | goes straight |

To **ionise** is to knock electrons out of atoms. That is what harms your cells.

Alpha can't even get through your skin. But breathe it in or swallow it, and it is the worst of the three.

![Paper stops alpha, aluminium stops beta, lead weakens gamma.](images/c14-rays.svg)

## Why is a nucleus unstable?
<!-- bite: 6e90d84a-0a21-4df2-8c94-5eeb3cf19d26 -->

Protons push each other away. The **strong nuclear force** holds them, but only over a very short distance. Neutrons help: they pull without pushing.

- Light nuclei are stable with about **one** neutron for each proton.
- Heavy ones need about **1.5**.
- Above $Z = 83$ (bismuth), no nucleus is stable for ever.

Too many neutrons: **beta** decay. Too big: **alpha** decay.

![Stable nuclei lie on a band that bends towards more neutrons.](images/c14-band.svg)

## Nuclear equations
<!-- bite: bbc0ab3e-2b06-45e0-ae00-ac9e69dcff61 -->

Two things must balance: the **mass numbers** on top, and the **charges** below.

- **Alpha**: $A$ falls by 4, $Z$ falls by 2.

$${}^{238}_{92}\text{U} \rightarrow {}^{234}_{90}\text{Th} + {}^{4}_{2}\text{He}$$

- **Beta**: a neutron turns into a proton and an electron. $A$ stays, $Z$ goes **up** by 1.

$${}^{14}_{6}\text{C} \rightarrow {}^{14}_{7}\text{N} + {}^{0}_{-1}\text{e}$$

- **Gamma**: only energy leaves. $A$ and $Z$ stay.

So the element changes into another one! That is what the old alchemists dreamed of.

![Alpha moves two steps down, beta one step up.](images/c14-equations.svg)

## Worked example 1: complete the equations
<!-- bite: 04ef874a-b536-4898-ab97-ede2c3a32761 -->

**Find X in (a) ${}^{226}_{88}\text{Ra} \rightarrow \text{X} + {}^{4}_{2}\text{He}$ and (b) ${}^{131}_{53}\text{I} \rightarrow \text{X} + {}^{0}_{-1}\text{e}$.**

(a) $A_{\text{before}} = 226$, $A_{\text{ray}} = 4$, $A = ?$.

$$\begin{aligned}
A_{\text{before}} &= A + A_{\text{ray}} &&\text{take the ray from both sides} \\
A &= A_{\text{before}} - A_{\text{ray}} &&\text{put the values in} \\
&= 226 - 4 &&\text{subtract} \\
&= \mathbf{222}
\end{aligned}$$

$Z_{\text{before}} = 88$, $Z_{\text{ray}} = 2$, $Z = ?$.

$$\begin{aligned}
Z_{\text{before}} &= Z + Z_{\text{ray}} &&\text{take the ray from both sides} \\
Z &= Z_{\text{before}} - Z_{\text{ray}} &&\text{put the values in} \\
&= 88 - 2 &&\text{subtract} \\
&= \mathbf{86}
\end{aligned}$$

Element 86 is radon: ${}^{222}_{86}\text{Rn}$.

(b) $A_{\text{before}} = 131$, $A_{\text{ray}} = 0$, $A = ?$.

$$\begin{aligned}
A_{\text{before}} &= A + A_{\text{ray}} &&\text{take the ray from both sides} \\
A &= A_{\text{before}} - A_{\text{ray}} &&\text{put the values in} \\
&= 131 - 0 &&\text{subtract} \\
&= \mathbf{131}
\end{aligned}$$

$Z_{\text{before}} = 53$, $Z_{\text{ray}} = -1$, $Z = ?$.

$$\begin{aligned}
Z_{\text{before}} &= Z + Z_{\text{ray}} &&\text{take the ray from both sides} \\
Z &= Z_{\text{before}} - Z_{\text{ray}} &&\text{put the values in} \\
&= 53 - (-1) &&\text{subtract} \\
&= \mathbf{54}
\end{aligned}$$

Element 54 is xenon: ${}^{131}_{54}\text{Xe}$.

![Radium to radon and iodine to xenon.](images/c14-ex1.svg)

## Worked example 2: a long family
<!-- bite: 94372420-3fa2-48b4-bf9a-0d199d4a3472 -->

**${}^{232}_{90}\text{Th}$ ends as ${}^{208}_{82}\text{Pb}$. How many alpha and beta particles are sent out?**

Only alpha changes $A$:

$A_1 = 232$, $A_2 = 208$, $\text{alphas} = ?$.

$$\begin{aligned}
\text{alphas} &= \frac{A_1 - A_2}{4} &&\text{put the values in} \\
&= \frac{232 - 208}{4} &&\text{subtract on top} \\
&= \frac{24}{4} &&\text{divide} \\
&= \mathbf{6}
\end{aligned}$$

6 alphas lower $Z$ by 12, to 78. But lead has 82. Each beta lifts it by 1:

$Z_1 = 90$, $Z_2 = 82$, $\text{alphas} = 6$, $\text{betas} = ?$.

$$\begin{aligned}
\text{betas} &= Z_2 - (Z_1 - 2 \times \text{alphas}) &&\text{put the values in} \\
&= 82 - (90 - 2 \times 6) &&\text{multiply} \\
&= 82 - (90 - 12) &&\text{subtract in the bracket} \\
&= 82 - 78 &&\text{subtract} \\
&= \mathbf{4}
\end{aligned}$$

![The steps from thorium to lead.](images/c14-ex2.svg)

## The law of decay
<!-- bite: 770b2f22-db0d-443b-b3c3-fed7a75ec3e2 -->

Nobody can say when one nucleus will break. But of many, the same **share** breaks in each second. It is like popping corn: you can't point at the next one, but you can say when half are done.

$$N = N_0e^{-\lambda t} \qquad t_{1/2} = \frac{0.693}{\lambda}$$

- $N_0$ is the number of nuclei at the start, and $N$ the number that is left.
- $\lambda$ ("lambda") is the **decay constant**: the share that breaks in unit time.

> **The half-life is the time in which half of the radioactive nuclei break up.**

> **The activity $\mathcal{A} = \lambda N$ is the number of nuclei that break up in each second.**

Its unit is the **becquerel** (Bq): one in each second. An older one is the curie, $3.7 \times 10^{10}$ Bq.

![The number of nuclei halves after each half-life.](images/c14-decay.svg)

## Worked example 3: how much is left?
<!-- bite: bd8a4c76-6e7e-4f65-87a0-071a6e2c8464 -->

**Iodine-131 has a half-life of 8.0 days. How much of 40 mg is left after 24 days?**

$t = 24$ days, $t_{1/2} = 8.0$ days, $\text{half-lives} = ?$.

$$\begin{aligned}
\text{half-lives} &= \frac{t}{t_{1/2}} &&\text{put the values in} \\
&= \frac{24}{8.0} &&\text{divide} \\
&= 3
\end{aligned}$$

$N_0 = 40$ mg, 3 half-lives, $N = ?$.

$$\begin{aligned}
N &= N_0\left(\tfrac12\right)^{3} &&\text{put the value in} \\
&= 40 \times \left(\tfrac12\right)^{3} &&\text{cube one half} \\
&= 40 \times \tfrac18 &&\text{multiply} \\
&= \mathbf{5.0 \text{ mg}}
\end{aligned}$$

![40, 20, 10, 5 mg.](images/c14-ex3.svg)

## Worked example 4: how old is the wood?
<!-- bite: d9a2bd06-c0fd-40b0-9672-3b1fba82911d -->

**Living wood takes in carbon-14 all the time. When the tree dies, the carbon-14 only decays, with a half-life of 5730 years. An old Nok carving has 72% of the activity of fresh wood. How old is it?**

$t_{1/2} = 5730$ years, $\lambda = ?$.

$$\begin{aligned}
\lambda &= \frac{0.693}{t_{1/2}} &&\text{put the half-life in} \\
&= \frac{0.693}{5730} &&\text{divide} \\
&= 1.209 \times 10^{-4} \text{ per year}
\end{aligned}$$

$\frac{N}{N_0} = 0.72$, $\lambda = 1.209 \times 10^{-4}$ per year, $t = ?$.

$$\begin{aligned}
N &= N_0e^{-\lambda t} &&\text{divide both sides by N₀} \\
\frac{N}{N_0} &= e^{-\lambda t} &&\text{take ln of both sides} \\
\ln\frac{N}{N_0} &= -\lambda t &&\text{divide both sides by −λ} \\
t &= -\frac{\ln(N/N_0)}{\lambda} &&\text{put the values in} \\
&= -\frac{\ln 0.72}{1.209 \times 10^{-4}} &&\text{take ln} \\
&= \frac{0.3285}{1.209 \times 10^{-4}} &&\text{divide} \\
&= \mathbf{2720 \text{ years}}
\end{aligned}$$

![The decay curve of carbon-14 with 72% marked.](images/c14-ex4.svg)

## Where does the energy come from?
<!-- bite: d54fae82-4cfe-49d1-8463-ba5a62bd185b -->

Weigh a helium nucleus. Then weigh its 2 protons and 2 neutrons one by one. The nucleus is **lighter**! The missing mass became energy when they joined:

$$E = mc^2$$

> **The mass defect is the difference between the mass of the separate protons and neutrons and the mass of the nucleus. The binding energy is the energy that belongs to it.**

1 u of mass gives 931 MeV (1 MeV is a million eV). The higher the binding energy **for each nucleon** (proton or neutron), the more stable the nucleus. Iron is at the top.

![Binding energy for each nucleon against the mass number, with iron at the top.](images/c14-binding.svg)

## Worked example 5: helium
<!-- bite: b9a87a01-8afb-4a70-ba3c-2db12a7d0549 -->

**The masses are: proton 1.00728 u, neutron 1.00866 u, helium-4 nucleus 4.00151 u. Find the binding energy for each nucleon.**

$m_p = 1.00728$ u, $m_n = 1.00866$ u, $m_{\text{nucleus}} = 4.00151$ u; 2 protons and 2 neutrons, $\Delta m = ?$.

$$\begin{aligned}
\Delta m &= 2m_p + 2m_n - m_{\text{nucleus}} &&\text{put the values in} \\
&= 2 \times 1.00728 + 2 \times 1.00866 - 4.00151 &&\text{multiply 2 by 1.00728} \\
&= 2.01456 + 2 \times 1.00866 - 4.00151 &&\text{multiply 2 by 1.00866} \\
&= 2.01456 + 2.01732 - 4.00151 &&\text{add 2.01732} \\
&= 4.03188 - 4.00151 &&\text{subtract} \\
&= 0.03037 \text{ u}
\end{aligned}$$

$\Delta m = 0.03037$ u, $\frac EA = ?$.

$$\begin{aligned}
E &= \Delta m \times 931 &&\text{put the value in} \\
&= 0.03037 \times 931 &&\text{multiply} \\
&= 28.3 \text{ MeV} &&\text{divide by the 4 nucleons} \\
\frac EA &= \mathbf{7.07 \text{ MeV}}
\end{aligned}$$

![Four free particles weigh more than a helium nucleus.](images/c14-ex5.svg)

## Fission and fusion
<!-- bite: 8e02930c-e594-413c-b77c-3ef07662f349 -->

> **Nuclear fission is the splitting of a heavy nucleus into two lighter ones. Nuclear fusion is the joining of light nuclei into a heavier one.**

Both climb towards iron, so both give energy, millions of times more than burning.

**Fission:** a neutron hits uranium-235. It splits, and sends out 2 or 3 new neutrons, which split others: a **chain reaction**. In a power station, control rods swallow the extra neutrons. In a bomb nobody does.

$${}^{235}_{92}\text{U} + {}^{1}_{0}n \rightarrow {}^{141}_{56}\text{Ba} + {}^{92}_{36}\text{Kr} + 3\,{}^{1}_{0}n$$

**Fusion** runs the Sun: hydrogen becomes helium at millions of degrees.

$${}^{2}_{1}\text{H} + {}^{3}_{1}\text{H} \rightarrow {}^{4}_{2}\text{He} + {}^{1}_{0}n$$

![A chain reaction of uranium, and two hydrogen nuclei that join.](images/c14-fission.svg)

## Uses, and how to stay safe
<!-- bite: 41976b41-3fcf-4b38-a857-22de18af4ffb -->

- **Medicine:** cobalt-60 kills cancer cells. Iodine-131 shows and treats the thyroid.
- **Age:** carbon-14 for wood and bones, uranium for rocks.
- **Industry:** the thickness of paper and steel, leaks in pipes, sterile syringes.
- **Farming:** better seeds, and food that keeps longer.
- **Energy:** nuclear power stations.

Three words keep you safe: **time** (short), **distance** (far), **shielding** (lead in between).

We detect radiation with a **Geiger–Müller counter**: each particle ionises a gas, and it clicks.

![Three ways to stay safe: short time, long distance, a shield.](images/c14-uses.svg)

## Common pitfalls
<!-- bite: 679d40c0-f212-4419-9a2c-f12fdea82ba5 -->

- **"After two half-lives nothing is left."** A quarter is left.
- **Beta lowers $Z$.** It **raises** it by 1.
- **"The beta electron comes from the shells."** It is made in the nucleus, from a neutron.
- **"Heat makes it decay faster."** Nothing does.
- **Mixing up fission and fusion.** Fission splits, fusion joins.

## Check your understanding
<!-- bite: c90ba6d2-b795-4750-ba98-85665538a0ed -->

1. <!-- q: mcq id="a999f68e" -->
   Which radiation can a sheet of paper stop?

   - [x] alpha
   - [ ] beta
   - [ ] gamma
   - [ ] all three

   <details><summary>Answer</summary>

   Alpha particles are big and lose their energy at once.

   </details>

2. <!-- q: mcq id="af47aa82" -->
   When a nucleus sends out a beta particle, its atomic number

   - [ ] falls by 2
   - [ ] falls by 1
   - [ ] stays the same
   - [x] rises by 1

   <details><summary>Answer</summary>

   A neutron has become a proton.

   </details>

3. <!-- q: gap id="6cdfa0e3" answers="2;4" -->
   In alpha decay $Z$ falls by ___ and $A$ falls by ___.

   <details><summary>Answer</summary>

   The nucleus loses 2 protons and 2 neutrons.

   </details>

4. <!-- q: open id="2de90f94" -->
   Why is an alpha source harmless on your hand but deadly in your lungs?

   <details><summary>Answer</summary>

   Dead skin stops it. In the lungs nothing stands between it and the living cells, and it ionises very strongly.

   </details>

## Check your understanding: worked problems
<!-- bite: 619655c2-39bb-409e-9403-5cf8053eb5f0 -->

1. <!-- q: open id="ea1fc06b" -->
   Complete ${}^{210}_{84}\text{Po} \rightarrow \text{X} + {}^{4}_{2}\text{He}$.

   <details><summary>Answer</summary>

   $A_{\text{before}} = 210$, $A_{\text{ray}} = 4$, $A = ?$.

   $$\begin{aligned}
   A &= A_{\text{before}} - A_{\text{ray}} &&\text{put the values in} \\
   &= 210 - 4 &&\text{subtract} \\
   &= 206
   \end{aligned}$$

   And

   $Z_{\text{before}} = 84$, $Z_{\text{ray}} = 2$, $Z = ?$.

   $$\begin{aligned}
   Z &= Z_{\text{before}} - Z_{\text{ray}} &&\text{put the values in} \\
   &= 84 - 2 &&\text{subtract} \\
   &= 82
   \end{aligned}$$

   It is lead: ${}^{206}_{82}\text{Pb}$.

   </details>

2. <!-- q: exact id="8d6b50f6" answer="12.5" -->
   The half-life of a radioisotope is 6.0 hours. What percentage is left after 18 hours?

   <details><summary>Answer</summary>

   $\frac{18}{6.0} = 3$ half-lives.

   $n = 3$, $\frac{N}{N_0} = ?$.

   $$\begin{aligned}
   \frac{N}{N_0} &= \left(\frac12\right)^n &&\text{put n in} \\
   &= \left(\frac12\right)^3 &&\text{cube one half} \\
   &= \frac18 &&\text{divide} \\
   &= 0.125 &&\text{multiply by 100 to get per cent} \\
   &= \mathbf{12.5\%}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="bcb65eb5" answer="11460" -->
   A bone has 25% of the carbon-14 activity of a living one. The half-life is 5730 years. How old is it, in years?

   <details><summary>Answer</summary>

   $25\% = \left(\frac12\right)^2$: two half-lives.

   number of half-lives $= 2$, half-life $= 5730$ years, $t = ?$.

   $$\begin{aligned}
   t &= \text{number of half-lives} \times \text{half-life} &&\text{put the values in} \\
   &= 2 \times 5730 &&\text{multiply} \\
   &= \mathbf{11\,460 \text{ years}}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="084c2823" answer="8" -->
   ${}^{238}_{92}\text{U}$ ends as ${}^{206}_{82}\text{Pb}$. How many alpha particles are sent out?

   <details><summary>Answer</summary>

   $A_1 = 238$, $A_2 = 206$, $\text{alphas} = ?$.

   $$\begin{aligned}
   \text{alphas} &= \frac{A_1 - A_2}{4} &&\text{put the values in} \\
   &= \frac{238 - 206}{4} &&\text{subtract on top} \\
   &= \frac{32}{4} &&\text{divide} \\
   &= \mathbf{8}
   \end{aligned}$$

   The betas: $82 - (92 - 16) = 6$.

   </details>

## Flashcards
<!-- bite: 0468209f-6b06-4144-96e1-a0910aaf051a -->

1. <!-- card: id="ae5da05b" --> What is radioactivity?

   <details><summary>Answer</summary>

   Unstable nuclei breaking up by themselves, with the emission of radiation.

   </details>

2. <!-- card: id="f3c2104e" --> What are alpha, beta and gamma rays?

   <details><summary>Answer</summary>

   Helium nuclei, fast electrons and electromagnetic waves.

   </details>

3. <!-- card: id="261e4f12" --> What does alpha decay do to $A$ and $Z$?

   <details><summary>Answer</summary>

   $A$ falls by 4 and $Z$ by 2.

   </details>

4. <!-- card: id="417a9feb" --> What does beta decay do to $A$ and $Z$?

   <details><summary>Answer</summary>

   $A$ stays and $Z$ rises by 1.

   </details>

5. <!-- card: id="7e71e2eb" --> What is the half-life?

   <details><summary>Answer</summary>

   The time in which half of the radioactive nuclei break up: $\frac{0.693}{\lambda}$.

   </details>

6. <!-- card: id="cf8d21b9" --> What is the binding energy?

   <details><summary>Answer</summary>

   The energy that belongs to the mass defect of a nucleus.

   </details>

7. <!-- card: id="33041fb9" --> What are fission and fusion?

   <details><summary>Answer</summary>

   Splitting a heavy nucleus, and joining light ones.

   </details>

## Before moving on
<!-- bite: 2976e018-3ddf-4d36-b0e8-53f5570cd740 -->

You are done when you can, with the lesson closed:


- [ ] Complete an alpha and a beta equation.
- [ ] Find an age from a share of carbon-14.
- [ ] Say why both fission and fusion give energy.

You now have the tools: atoms, bonds, energy, rates and balances. Time to meet the elements themselves, one family after another. **Next:** [[chemistry/15-groups-ia-iia-and-iva|Groups IA, IIA and IVA]].

## Related
<!-- bite: e7bace12-6e6a-497f-b5df-810175ecf85d -->

- [[chemistry/10-rates-of-reaction|Rates of Reaction]]: first-order reactions, the same mathematics
- [[chemistry/02-atomic-structure|Atomic Structure]]: isotopes

## About this lesson
<!-- bite: 68ea49c4-8cc1-4ac6-8c96-99c5e2d7f808 -->

**Level:** Foundation. **Covers:** the discovery of radioactivity, alpha, beta and gamma rays, nuclear stability, nuclear equations, half-life, activity, carbon dating, mass defect and binding energy, fission, fusion, uses and safety. Every answer is checked, and every picture drawn, by `scripts/diagrams/chemistry_102.py`.
