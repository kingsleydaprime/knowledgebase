---
id: 28094a1b-04f3-4af6-8bab-af20fdbf7314
---

# Reaction Mechanisms

**A mechanism tells the story of a reaction step by step: which bond breaks, which one forms, and in what order.**

## Before you start
<!-- bite: 5a760b43-8057-4354-b32a-e54b94fb8ee0 -->

- You know nucleophiles, electrophiles, curly arrows and carbocations: [[chemistry/19-electronic-effects-in-organic-molecules|Electronic Effects in Organic Molecules]].
- You know rate laws, activation energy and the rate-determining step: [[chemistry/10-rates-of-reaction|Rates of Reaction]].
- You know *R* and *S*: [[chemistry/21-stereochemistry|Stereochemistry]].

**What you will be able to do after this lesson:**


1. Sort reactions into four kinds.
2. Follow a radical chain.
3. Tell SN1 from SN2 by their kinetics.
4. Predict substitution or elimination.

## What a mechanism is
<!-- bite: 8832d113-a7b6-4be8-819d-0d813109cfd6 -->

> **A reaction mechanism is the series of single steps by which the reactants turn into the products.**

An equation shows only the first and the last picture of a film. The mechanism is the film.

## Hilltops and valleys
<!-- bite: 651cea72-be4c-40a1-93e6-451c39a730d7 -->

- A **transition state** is the top of a hill: bonds half broken and half formed. It lives for no time at all.
- An **intermediate** is a valley between two hills: a real particle that lives a short while, such as a carbocation.

Nobody can watch it directly. We measure **rates**, look at the products, and work backwards like a detective.

![An energy profile with two hills and a valley.](images/c22-profile.svg)

## Four kinds of reactions
<!-- bite: c7ac3201-ac2f-417c-832f-ed3a57fed26f -->

- **Substitution**: one group goes, another takes its place. $\text{CH}_3\text{Br} + \text{OH}^{-} \rightarrow \text{CH}_3\text{OH} + \text{Br}^{-}$
- **Addition**: two molecules become one; a pi bond opens. $\text{CH}_2{=}\text{CH}_2 + \text{Br}_2 \rightarrow \text{CH}_2\text{Br}{-}\text{CH}_2\text{Br}$
- **Elimination**: one molecule loses a small one; a pi bond forms. $\text{C}_2\text{H}_5\text{OH} \rightarrow \text{CH}_2{=}\text{CH}_2 + \text{H}_2\text{O}$
- **Rearrangement**: the atoms of one molecule change places. $\text{NH}_4\text{OCN} \rightarrow (\text{NH}_2)_2\text{CO}$

![Swap, join, split off and shuffle.](images/c22-kinds.svg)

## Worked example 1: which kind?
<!-- bite: fdb93371-6bfc-4dbd-bdc3-c0dfc12d5ddf -->

**(a) $\text{CH}_4 + \text{Cl}_2 \rightarrow \text{CH}_3\text{Cl} + \text{HCl}$, (b) $\text{CH}_2{=}\text{CH}_2 + \text{H}_2\text{O} \rightarrow \text{C}_2\text{H}_5\text{OH}$, (c) $\text{C}_2\text{H}_5\text{Br} + \text{KOH} \rightarrow \text{CH}_2{=}\text{CH}_2 + \text{KBr} + \text{H}_2\text{O}$**

- (a) $\text{Cl}$ takes the place of one $\text{H}$: **substitution**.
- (b) Two become one, and the double bond is gone: **addition**.
- (c) $\text{HBr}$ leaves, and a double bond appears: **elimination**.

![One way to decide: count the molecules and the pi bonds.](images/c22-ex1.svg)

## Radical substitution: a chain
<!-- bite: a54b0595-6e8d-4c46-9a69-44b3723c3f28 -->

Methane and chlorine do nothing in the dark. Open the curtain, and they react.

1. **Initiation** (start): light breaks chlorine. $\text{Cl}_2 \rightarrow 2\,\text{Cl}\cdot$
2. **Propagation** (carrying on):
   - $\text{CH}_4 + \text{Cl}\cdot \rightarrow \text{CH}_3\cdot + \text{HCl}$
   - $\text{CH}_3\cdot + \text{Cl}_2 \rightarrow \text{CH}_3\text{Cl} + \text{Cl}\cdot$
3. **Termination** (end): two radicals meet. $\text{CH}_3\cdot + \text{Cl}\cdot \rightarrow \text{CH}_3\text{Cl}$

The second step gives back a $\text{Cl}\cdot$, which starts again. One flash of light makes thousands of molecules. It is like a rumour: each listener tells the next.

![The circle of propagation.](images/c22-chain.svg)

## SN2: in one push
<!-- bite: 5bb38462-4c65-4f5a-afce-64ae74a2a8d2 -->

$\text{OH}^{-}$ meets $\text{CH}_3\text{Br}$. It comes from **behind**, and as it comes in, $\text{Br}^{-}$ goes out on the other side.

> **An SN2 reaction is a nucleophilic substitution in one step, in which two particles meet.**

**S** substitution, **N** nucleophilic, **2** two particles in the deciding step.

$$\text{rate} = k\lbrack\text{RBr}\rbrack\lbrack\text{OH}^-\rbrack$$

- The three other groups flip over, like an umbrella in a storm. *R* becomes *S*: **inversion**.
- It needs **room**. Methyl and primary carbons are best. Tertiary ones never do it.

![The nucleophile comes from behind and the umbrella flips.](images/c22-sn2.svg)

## SN1: wait, then grab
<!-- bite: 20e75a42-fbd4-4a50-9f5d-9a50788fb251 -->

$(\text{CH}_3)_3\text{CBr}$ is too crowded for that. Here $\text{Br}^{-}$ leaves **first**, by itself. That is slow.

- **Step 1, slow:** $(\text{CH}_3)_3\text{CBr} \rightarrow (\text{CH}_3)_3\text{C}^{+} + \text{Br}^{-}$
- **Step 2, fast:** $(\text{CH}_3)_3\text{C}^{+} + \text{OH}^{-} \rightarrow (\text{CH}_3)_3\text{COH}$

> **An SN1 reaction is a nucleophilic substitution in two steps. Only the starting molecule takes part in the slow one.**

## What SN1 needs, and what it gives
<!-- bite: d57ebf52-de45-448d-a1f9-7d904c2d3851 -->

$$\text{rate} = k\lbrack\text{RBr}\rbrack$$

- More $\text{OH}^{-}$ doesn't help! It has to wait for the slow step.
- The carbocation is **flat**, so the nucleophile comes from both sides: a **racemic** mixture.
- It needs a **stable** carbocation: tertiary carbons.

![The bromide leaves first, and the flat ion is hit from both sides.](images/c22-sn1.svg)

## Worked example 2: ask the rate
<!-- bite: ec4cbebb-2b44-4db1-b547-744066ac3ce7 -->

**Three runs of $\text{RBr} + \text{OH}^- \to \text{ROH} + \text{Br}^-$ gave these rates. Which mechanism is it, and what is $k$?**

| $\lbrack\text{RBr}\rbrack$ mol/dm³ | $\lbrack\text{OH}^-\rbrack$ mol/dm³ | rate mol/dm³ s |
| :-: | :-: | :-: |
| 0.10 | 0.10 | $4.0 \times 10^{-4}$ |
| 0.20 | 0.10 | $8.0 \times 10^{-4}$ |
| 0.20 | 0.30 | $8.0 \times 10^{-4}$ |

$\text{RBr}$ doubles, the rate doubles: order 1. $\text{OH}^{-}$ triples, nothing changes: order 0. So it is **SN1**.

$\text{rate} = 4.0 \times 10^{-4}$ mol/dm³ s, $\lbrack\text{RBr}\rbrack = 0.10$ mol/dm³, $k = ?$.

$$\begin{aligned}
k &= \frac{\text{rate}}{\lbrack\text{RBr}\rbrack} &&\text{put the first row in} \\
&= \frac{4.0 \times 10^{-4}}{0.10} &&\text{divide} \\
&= \mathbf{4.0 \times 10^{-3} \text{ 1/s}}
\end{aligned}$$

![The rate grows with RBr and stays flat with hydroxide.](images/c22-ex2.svg)

## Worked example 3: how long does it take?
<!-- bite: d4396e57-128f-4529-a96e-735759812ffa -->

**That reaction is first order. How long until half of the $\text{RBr}$ is gone, and how much is left after 10 minutes?**

$k = 4.0 \times 10^{-3}$ per second, $t_{1/2} = ?$.

$$\begin{aligned}
t_{1/2} &= \frac{0.693}{k} &&\text{put k in} \\
&= \frac{0.693}{4.0 \times 10^{-3}} &&\text{divide} \\
&= \mathbf{173 \text{ s}}
\end{aligned}$$

$k = 4.0 \times 10^{-3}$ per second, $t = 600$ s, $\frac{\lbrack\text{RBr}\rbrack}{\lbrack\text{RBr}\rbrack_0} = ?$.

$$\begin{aligned}
\frac{\lbrack\text{RBr}\rbrack}{\lbrack\text{RBr}\rbrack_0} &= e^{-kt} &&\text{put t = 600 s in} \\
&= e^{-4.0 \times 10^{-3} \times 600} &&\text{multiply in the power} \\
&= e^{-2.4} &&\text{work out the power} \\
&= \mathbf{0.091}
\end{aligned}$$

9.1% is left.

![The curve of what is left, with the half-life.](images/c22-ex3.svg)

## Elimination: E1 and E2
<!-- bite: 43fb84a0-abbb-4e91-b2e7-3c739e0a10c3 -->

$\text{OH}^{-}$ can do something else: pull a **proton** from the neighbour carbon. Then $\text{Br}^{-}$ leaves, and a double bond forms.

- **E2**: all in one step. $\text{rate} = k\lbrack\text{RBr}\rbrack\lbrack\text{base}\rbrack$. It likes a strong base and heat.
- **E1**: $\text{Br}^{-}$ leaves first, as in SN1, then the proton. $\text{rate} = k\lbrack\text{RBr}\rbrack$.

> **Zaitsev's rule says that the main product of an elimination is the alkene with more alkyl groups on its double bond.**

So substitution and elimination compete. **Nucleophile** (attacks carbon) or **base** (takes a proton): the same $\text{OH}^{-}$ can play both.

![Hydroxide takes a proton, and the double bond closes.](images/c22-e2.svg)

## Which one wins?
<!-- bite: 73bc58b1-34d8-4388-9afa-d3d3997e3442 -->

| Carbon | Weak base ($\text{H}_2\text{O}$) | $\text{I}^{-}$, $\text{CN}^{-}$ | Strong base ($\text{OH}^{-}$, hot) |
| :--- | :--- | :--- | :--- |
| primary | hardly | **SN2** | SN2, some E2 |
| secondary | slow SN1 | **SN2** | **E2** |
| tertiary | **SN1** | SN1 | **E2** |

- **Heat** always favours elimination.
- $\text{KOH}$ in **water**: more substitution. $\text{KOH}$ in **ethanol**, hot: more elimination.
- The group that leaves matters too: $\text{I}^{-}$ goes more easily than $\text{Br}^{-}$, and that one than $\text{Cl}^{-}$. The weaker the base, the better it leaves.

![A map from the kind of carbon to the mechanism.](images/c22-map.svg)

## Worked example 4: predict
<!-- bite: 4f890e83-c3c8-4cc9-97ef-d22923f27214 -->

**Which mechanism, and which product? (a) $\text{CH}_3\text{CH}_2\text{Br}$ with $\text{CN}^{-}$. (b) $(\text{CH}_3)_3\text{CCl}$ in water. (c) $(\text{CH}_3)_3\text{CBr}$ with hot $\text{KOH}$ in ethanol.**

- (a) Primary, good nucleophile: **SN2**. $\text{CH}_3\text{CH}_2\text{CN}$, propanenitrile.
- (b) Tertiary, weak base: **SN1**. $(\text{CH}_3)_3\text{COH}$, 2-methylpropan-2-ol.
- (c) Tertiary, strong base, hot: **E2**. $(\text{CH}_3)_2\text{C}{=}\text{CH}_2$, 2-methylpropene.

![Three starting molecules and their products.](images/c22-ex4.svg)

## Electrophilic addition
<!-- bite: b8b06d82-b3c3-4d5b-b655-47a8fe34e440 -->

A pi bond is a cloud of electrons that lies open. An electrophile smells it from afar.

$\text{CH}_2{=}\text{CH}_2 + \text{HBr} \rightarrow \text{CH}_3{-}\text{CH}_2\text{Br}$ goes in two steps:

1. The pi bond grabs $\text{H}^{+}$. One carbon gets the $\text{H}$, the other becomes a **carbocation**.
2. $\text{Br}^{-}$ comes and takes the plus.

With an alkene that has two different ends, the way goes through the **more stable** carbocation. Keep this in mind for the next lesson.

![The pi bond takes a proton, then bromide comes.](images/c22-addition.svg)

## Common pitfalls
<!-- bite: c39316b5-1da4-4200-8c4c-04628e0858f6 -->

- **"The 2 in SN2 means two steps."** It means two **particles** in the slow step. SN2 has **one** step.
- **"More $\text{OH}^{-}$ speeds up SN1."** It doesn't.
- **Confusing a transition state with an intermediate.** Top of the hill, and valley.
- **SN2 at a tertiary carbon.** No room.

## Check your understanding
<!-- bite: beb18331-fb82-413d-b51d-6f532e969e8d -->

1. <!-- q: mcq id="ca5839dc" -->
   What happens to the arrangement in SN2?

   - [ ] it stays
   - [x] it flips over
   - [ ] it becomes racemic
   - [ ] the molecule breaks

   <details><summary>Answer</summary>

   The nucleophile comes from behind.

   </details>

2. <!-- q: mcq id="0bae18f9" -->
   Which halide reacts fastest by SN1?

   - [ ] $\text{CH}_3\text{Br}$
   - [ ] $\text{C}_2\text{H}_5\text{Br}$
   - [ ] $(\text{CH}_3)_2\text{CHBr}$
   - [x] $(\text{CH}_3)_3\text{CBr}$

   <details><summary>Answer</summary>

   It gives the most stable carbocation.

   </details>

3. <!-- q: mcq id="be806387" -->
   What does light do in the chlorination of methane?

   - [x] breaks $\text{Cl}_2$ into radicals
   - [ ] warms the methane
   - [ ] removes $\text{HCl}$
   - [ ] nothing

   <details><summary>Answer</summary>

   That starts the chain.

   </details>

4. <!-- q: open id="450853b6" -->
   Why does one flash of light make thousands of molecules of $\text{CH}_3\text{Cl}$?

   <details><summary>Answer</summary>

   Each turn of the propagation gives back a chlorine radical, which starts the next turn. It ends only when two radicals meet.

   </details>

## Check your understanding: worked problems
<!-- bite: 39f69f40-9eaf-4e03-963f-6fbe7515514f -->

1. <!-- q: open id="f44bea24" -->
   The rate of a substitution doubles when $\text{RBr}$ doubles, and doubles again when $\text{OH}^{-}$ doubles. Which mechanism is it?

   <details><summary>Answer</summary>

   Order 1 in each: two particles in the slow step, so **SN2**.

   </details>

2. <!-- q: exact id="d2a75276" answer="0.006" -->
   An SN2 reaction has $k = 0.20$ dm³/mol s. Find the rate in mol/dm³ s for 0.10 mol/dm³ of $\text{RBr}$ and 0.30 mol/dm³ of $\text{OH}^{-}$.

   <details><summary>Answer</summary>

   $k = 0.20$ dm³/mol s, $\lbrack\text{RBr}\rbrack = 0.10$ mol/dm³, $\lbrack\text{OH}^-\rbrack = 0.30$ mol/dm³, $\text{rate} = ?$.

   $$\begin{aligned}
   \text{rate} &= k\lbrack\text{RBr}\rbrack\lbrack\text{OH}^-\rbrack &&\text{put the values in} \\
   &= 0.20 \times 0.10 \times 0.30 &&\text{multiply 0.20 by 0.10} \\
   &= 0.020 \times 0.30 &&\text{multiply} \\
   &= \mathbf{6.0 \times 10^{-3} \text{ mol/dm}^3\text{ s}}
   \end{aligned}$$

   </details>

3. <!-- q: open id="b8be1db1" -->
   Give the kind of reaction: $\text{CH}_2{=}\text{CH}_2 + \text{H}_2 \rightarrow \text{C}_2\text{H}_6$, and $\text{C}_2\text{H}_5\text{Cl} + \text{NH}_3 \rightarrow \text{C}_2\text{H}_5\text{NH}_2 + \text{HCl}$.

   <details><summary>Answer</summary>

   **Addition** and **substitution**.

   </details>

4. <!-- q: exact id="cefb389e" answer="347" sigfigs="3" -->
   An SN1 reaction has $k = 2.0 \times 10^{-3}$ per second. Find its half-life in seconds.

   <details><summary>Answer</summary>

   $k = 2.0 \times 10^{-3}$ per second, $t_{1/2} = ?$.

   $$\begin{aligned}
   t_{1/2} &= \frac{0.693}{k} &&\text{put the values in} \\
   &= \frac{0.693}{2.0 \times 10^{-3}} &&\text{divide} \\
   &= \mathbf{347 \text{ s}}
   \end{aligned}$$

   </details>

## Flashcards
<!-- bite: cbba3425-283b-4a9c-bb95-7036a701db8d -->

1. <!-- card: id="e76378c0" --> What is a mechanism?

   <details><summary>Answer</summary>

   The series of single steps by which reactants turn into products.

   </details>

2. <!-- card: id="33a9aa46" --> What are the four kinds of organic reactions?

   <details><summary>Answer</summary>

   Substitution, addition, elimination, rearrangement.

   </details>

3. <!-- card: id="aca85ed1" --> What are the three stages of a radical chain?

   <details><summary>Answer</summary>

   Initiation, propagation, termination.

   </details>

4. <!-- card: id="2d87d197" --> What are the rate laws of SN1 and SN2?

   <details><summary>Answer</summary>

   $k\lbrack\text{RX}\rbrack$ and $k\lbrack\text{RX}\rbrack\lbrack\text{Nu}\rbrack$.

   </details>

5. <!-- card: id="1b72baf0" --> What happens to a chiral centre in SN1 and SN2?

   <details><summary>Answer</summary>

   A racemic mixture; an inversion.

   </details>

6. <!-- card: id="004d99aa" --> Which carbons like SN2, and which SN1?

   <details><summary>Answer</summary>

   Methyl and primary; tertiary.

   </details>

7. <!-- card: id="eb1de9bf" --> What does Zaitsev's rule say?

   <details><summary>Answer</summary>

   The alkene with more alkyl groups on its double bond is the main product.

   </details>

8. <!-- card: id="8671c69f" --> What is the difference between an intermediate and a transition state?

   <details><summary>Answer</summary>

   A real particle in a valley; the top of a hill.

   </details>

## Before moving on
<!-- bite: 30bed4af-ca5b-4bae-9e0a-07b68bcaa2fc -->

You are done when you can, with the lesson closed:


- [ ] Write the three stages of the chlorination of methane.
- [ ] Tell SN1 from SN2 with a table of rates.
- [ ] Choose between substitution and elimination for a tertiary halide.

With these few stories you can understand whole families. The simplest one runs the danfo and cooks the beans. **Next:** [[chemistry/23-hydrocarbons|Hydrocarbons]].

## Related
<!-- bite: 7cd6111b-f53e-4644-8ee4-337fb2e5ca1c -->

- [[chemistry/10-rates-of-reaction|Rates of Reaction]]: rate laws and mechanisms
- [[chemistry/19-electronic-effects-in-organic-molecules|Electronic Effects in Organic Molecules]]: why carbocations differ

## About this lesson
<!-- bite: 0f35370a-75a2-428d-8d96-a6446f67be5e -->

**Level:** Foundation. **Covers:** kinds of organic reactions, radical chains, SN1, SN2, E1, E2, electrophilic addition, and the kinetics that tells them apart. Every answer is checked, and every picture drawn, by `scripts/diagrams/chemistry_104.py`.
