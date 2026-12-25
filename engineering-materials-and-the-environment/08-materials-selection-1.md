---
id: 386fd5b2-26e2-4aed-bed4-a776a5f54707
---

# Materials Selection 1: The Basis

**Nobody makes a frying pan's handle out of the same stuff as the pan, and materials selection is knowing why.**

## Before you start
<!-- bite: de9014af-288a-4ece-b671-56d3ace74773 -->

- You know the families of materials: [[engineering-materials-and-the-environment/01-what-engineering-materials-are|What Engineering Materials Are]].
- You know what strength, stiffness and density are: [[engineering-materials-and-the-environment/05-mechanical-properties|Mechanical Properties]].
- You can multiply and divide.

**What you will be able to do after this lesson:**

1. Say why the choice of material matters.
2. Turn "what the part must do" into a list of requirements.
3. Work out the material cost of a part in two ways.
4. Add up what a part costs over its whole life.
5. Score the materials that are left, and choose.

## What materials selection is
<!-- bite: a4cc623f-06b8-4b94-9cfc-25222969fe68 -->

A bucket can be plastic, steel or aluminium. All three hold water. So which one? That depends on who carries it, how long it must last, and how much is in your pocket.

> **Materials selection is choosing, from all the materials available, the one that meets the needs of a part at the lowest total cost.**

"**Total**" is the word to notice. Cheap to buy isn't always cheap to own.

![A plastic, a steel and an aluminium bucket, with what each is good and bad at.](images/sel-buckets.svg)

## Why the choice matters
<!-- bite: aa1c28a8-2fc4-45d0-bcc0-cd1fcc8e783c -->

1. **Safety.** A brittle hook can break without a warning.
2. **Cost.** In many products the material is a large part of the price.
3. **Weight.** Every extra kilogram in a bus burns fuel for years.
4. **Life.** Plain steel near the sea at Lekki rusts much faster than in Kaduna.
5. **Making it.** Some materials can't be welded, or can't be bent.
6. **The environment.** Can it be recycled? What does it leave behind?

People choose again when a part fails, when the price changes, when a rule changes, or when a new material comes out. So it isn't done once for ever.

## The method in five steps
<!-- bite: 900b8fbf-20dd-44b2-8deb-09e47ff1038c -->

1. **Requirements:** write down what the part must do.
2. **Screen:** throw out every material that fails a **must**.
3. **Rank:** put the rest in order by cost or weight.
4. **Research:** read about the best few. Do they rust? Can you buy them here?
5. **Test and decide:** make one, try it, and write down why you chose it.

![A funnel: many materials go in, a few survive the screen, they are ranked, and one comes out.](images/sel-steps.svg)

## Service requirements
<!-- bite: f411a34c-1d1d-440f-a66c-1c626f709276 -->

> **The service requirements of a part are everything that it must stand up to and do while it is in use.**

**Service** here means "working life". Ask these questions:

1. **Load:** how big is the force? Is it steady, sudden, or repeated?
2. **Shape:** how much may it bend? How heavy may it be?
3. **Temperature:** how hot, and how cold?
4. **Surroundings:** water, salt, acid, sunlight?
5. **Wear:** does something rub on it?
6. **Electricity and heat:** should it carry them, or stop them?
7. **Life:** how many years, or how many uses?
8. **Making and law:** how many pieces? Which standards apply?

![A frying pan with its requirements: the pan carries heat, and the handle stops it.](images/sel-pan.svg)

Look at the pan. One product, two parts, **opposite** needs. So select for each **part**, not for the product.

## Musts, wants and what you are free to change
<!-- bite: 9d04207d-4512-421d-8104-9b14954cdb75 -->

Sort the list into three:

1. **Constraints**, or **musts:** if it fails one, it is out. "It must survive 200 °C."
2. **Objectives**, or **wants:** more or less of something is better. "As cheap as possible."
3. **Free variables:** what you may still change, such as the thickness.

A must needs a **number**. "It should be strong" can't be checked. "It must carry 5000 N without bending for good" can.

## Worked example 1: throw some out
<!-- bite: ae0236da-d781-4779-b786-b241308874f5 -->

**A kettle handle must survive 120 °C, must not carry heat (less than 1 W/m K), and must not shatter when dropped. Screen these four:**

| Material | Highest temperature (°C) | Carries heat (W/m K) | Shatters? |
| --- | --- | --- | --- |
| Aluminium | 200 | 200 | no |
| Polyethylene (bag plastic) | 80 | 0.4 | no |
| Phenolic (black, hard plastic) | 170 | 0.2 | no |
| Glass | 400 | 1.1 | yes |

- **Aluminium** carries too much heat: out.
- **Polyethylene** goes soft at 80 °C: out.
- **Glass** shatters, and it also carries slightly too much heat: out.
- **Phenolic** passes all three.

So the handle is **phenolic**. Go and touch one in the kitchen (gently).

![A table of ticks and crosses. Only phenolic has three ticks.](images/sel-ex1.svg)

## The material cost of a part
<!-- bite: 344fd217-4e82-4d82-8530-a80d25d00601 -->

Materials are sold by the kilogram, but a part has a **volume**. So first find the mass:

$$C = \rho V p$$

- $C$ is the cost of the material in the part.
- $\rho$ ("rho") is the density, in kg/m³.
- $V$ is the volume, in m³.
- $p$ is the price of one kilogram.

![A block with volume V becomes a mass on a scale, and the mass becomes money.](images/sel-cost.svg)

## Worked example 2: the same size
<!-- bite: eb4cf9eb-3219-4d3c-94cd-3d5235e8d34b -->

**A cover plate has a volume of 0.002 m³. Steel has a density of 7850 kg/m³ and costs ₦1,500 per kg. Aluminium has a density of 2700 kg/m³ and costs ₦5,000 per kg. Which material costs less for this plate?**

Steel:

$$\begin{aligned}
C &= \rho V p &&\text{put the values in} \\
&= 7850 \times 0.002 \times 1500 &&\text{multiply the first two} \\
&= 15.7 \times 1500 &&\text{multiply} \\
&= \mathbf{₦23\,550}
\end{aligned}$$

Aluminium:

$$\begin{aligned}
C &= \rho V p &&\text{put the values in} \\
&= 2700 \times 0.002 \times 5000 &&\text{multiply the first two} \\
&= 5.4 \times 5000 &&\text{multiply} \\
&= \mathbf{₦27\,000}
\end{aligned}$$

![Two bars: steel at 23,550 naira and aluminium at 27,000 naira.](images/sel-ex2.svg)

Per kilogram, aluminium costs more than **three times** as much. For the plate, it costs only 15% more, because it is so light. So **never compare prices per kilogram alone**.

## Cost for the same strength
<!-- bite: d59d876f-072a-42b4-9d34-f2dd51c5d5db -->

But is a plate of the same size a fair fight? A stronger material can be made **thinner**. For a bar that is pulled, the area it needs is

$$A = \frac{F}{\sigma}$$

$F$ is the load, and $\sigma$ ("sigma") is the stress that the material may carry. For a bar of length $L$, the volume is $AL$, so

$$\begin{aligned}
C &= \rho V p &&\text{put V = AL in} \\
&= \rho A L p &&\text{put A = F/σ in} \\
&= \mathbf{FL \times \frac{\rho p}{\sigma}}
\end{aligned}$$

$F$ and $L$ are the same for every material. So the cheapest is the one with the **smallest** $\dfrac{\rho p}{\sigma}$. This number is a **cost index**.

![Three bars that carry the same load: the stronger the material, the thinner the bar.](images/sel-same.svg)

## Worked example 3: a tie bar
<!-- bite: cb11bca4-cc48-4e9f-a3b1-f38b02e1565c -->

**A bar 2 m long carries 60 000 N. Mild steel may carry 150 MPa and costs ₦1,500 per kg. A high-strength steel may carry 400 MPa and costs ₦2,400 per kg. Both have a density of 7850 kg/m³. Find the material cost of each.**

1 MPa is $10^6$ N/m². For mild steel:

$$\begin{aligned}
A &= \frac{F}{\sigma} &&\text{put the values in} \\
&= \frac{60\,000}{150 \times 10^6} &&\text{divide} \\
&= \mathbf{4 \times 10^{-4} \text{ m}^2}
\end{aligned}$$

$$\begin{aligned}
C &= \rho A L p &&\text{put the values in} \\
&= 7850 \times 4 \times 10^{-4} \times 2 \times 1500 &&\text{multiply} \\
&= \mathbf{₦9\,420}
\end{aligned}$$

For the strong steel:

$$\begin{aligned}
A &= \frac{F}{\sigma} &&\text{put the values in} \\
&= \frac{60\,000}{400 \times 10^6} &&\text{divide} \\
&= \mathbf{1.5 \times 10^{-4} \text{ m}^2}
\end{aligned}$$

$$\begin{aligned}
C &= \rho A L p &&\text{put the values in} \\
&= 7850 \times 1.5 \times 10^{-4} \times 2 \times 2400 &&\text{multiply} \\
&= \mathbf{₦5\,652}
\end{aligned}$$

![Two bars with areas of 400 and 150 square millimetres, and their costs.](images/sel-ex3.svg)

The **dearer** steel makes the **cheaper** bar, and it is also lighter. That surprises people at every first meeting.

## Cost over the whole life
<!-- bite: 07161747-e613-41fe-9088-602bc2ce7990 -->

> **The life-cycle cost of a part is everything that it costs from buying it to throwing it away.**

$$\text{life cost} = \text{buying} + \text{running and repairs} + \text{disposal} - \text{scrap value}$$

![An iceberg: the price above the water, and repairs, painting, stoppages and disposal below it.](images/sel-iceberg.svg)

## Worked example 4: a railing by the sea
<!-- bite: f1dd3161-7975-4a6e-904a-ebf3aa5f2eb6 -->

**A railing must last 20 years. In painted mild steel it costs ₦200,000, and it must be repainted every 4 years for ₦60,000. In stainless steel it costs ₦420,000, and needs nothing. At the end, the scrap brings ₦20,000 for the mild steel and ₦80,000 for the stainless steel. Which is cheaper over its life?**

It is painted at 4, 8, 12 and 16 years: **4 times**. (Nobody paints it at year 20, when it comes down.)

Mild steel:

$$\begin{aligned}
\text{life cost} &= \text{buying} + \text{painting} - \text{scrap} &&\text{put the values in} \\
&= 200\,000 + 4 \times 60\,000 - 20\,000 &&\text{multiply} \\
&= 200\,000 + 240\,000 - 20\,000 &&\text{add and subtract} \\
&= \mathbf{₦420\,000}
\end{aligned}$$

Stainless steel:

$$\begin{aligned}
\text{life cost} &= \text{buying} + \text{painting} - \text{scrap} &&\text{put the values in} \\
&= 420\,000 + 0 - 80\,000 &&\text{subtract} \\
&= \mathbf{₦340\,000}
\end{aligned}$$

![The money spent over 20 years: mild steel climbs in steps past stainless steel.](images/sel-ex4.svg)

Stainless steel costs twice as much on the first day, and saves ₦80,000 in the end. (We left out interest, which makes later money worth less. [[engineering-economics/index|Engineering Economics]] puts it in.)

## Scoring the last few
<!-- bite: 9ebcfbc4-6feb-407d-9600-e221ee28e73c -->

Two materials pass, and each is better at something. Then use a **decision table**, also known as a **weighted scoring matrix**:

1. List the wants, and give each a **weight** for how much it matters. The weights add up to 1.
2. Give each material a mark out of 10 for each want.
3. Multiply each mark by its weight, and add.

$$S = \sum wm$$

$w$ is a weight, $m$ is a mark, and $\sum$ means "add them all up".

## Worked example 5: a bicycle basket
<!-- bite: 176dca07-2210-46b6-b3a6-67dc4c3134e2 -->

**Choose between steel, aluminium and plastic. The weights are cost 0.5, lightness 0.3 and life 0.2.**

| Want | Weight | Steel | Aluminium | Plastic |
| --- | --- | --- | --- | --- |
| Cost | 0.5 | 8 | 5 | 9 |
| Lightness | 0.3 | 3 | 8 | 9 |
| Life | 0.2 | 7 | 9 | 3 |

Steel:

$$\begin{aligned}
S &= \sum wm &&\text{put the values in} \\
&= 0.5 \times 8 + 0.3 \times 3 + 0.2 \times 7 &&\text{multiply} \\
&= 4 + 0.9 + 1.4 &&\text{add} \\
&= \mathbf{6.3}
\end{aligned}$$

Aluminium:

$$\begin{aligned}
S &= \sum wm &&\text{put the values in} \\
&= 0.5 \times 5 + 0.3 \times 8 + 0.2 \times 9 &&\text{multiply} \\
&= 2.5 + 2.4 + 1.8 &&\text{add} \\
&= \mathbf{6.7}
\end{aligned}$$

Plastic:

$$\begin{aligned}
S &= \sum wm &&\text{put the values in} \\
&= 0.5 \times 9 + 0.3 \times 9 + 0.2 \times 3 &&\text{multiply} \\
&= 4.5 + 2.7 + 0.6 &&\text{add} \\
&= \mathbf{7.8}
\end{aligned}$$

![Three stacked bars: plastic 7.8, aluminium 6.7 and steel 6.3.](images/sel-ex5.svg)

**Plastic** wins, with these weights. If life mattered most, it would lose. So agree on the weights **before** you see the scores.

## Common pitfalls
<!-- bite: fc26fd62-0018-450c-a5f4-4baa291996b0 -->

- **Comparing prices per kilogram.** Compare the cost of the **part**.
- **Choosing for the whole product.** Choose for each part.
- **Requirements without numbers.** "Strong" can't be checked.
- **Looking only at the purchase price.** Add the repairs.
- **Choosing what you can't buy or can't make.** Ask the market and the workshop first.
- **Copying the old choice.** "We have always used it" isn't a reason.

## Check your understanding
<!-- bite: b42f6ccc-5f89-49d8-8cd6-c63fe83b6bdf -->

1. <!-- q: mcq id="92ced007" -->
   What are the service requirements of a part?

   - [ ] the price of its material
   - [x] everything it must stand up to and do in use
   - [ ] the tools that make it
   - [ ] the colour the customer wants

   <details><summary>Answer</summary>

   Service means its working life: load, temperature, surroundings, wear and so on.

   </details>

2. <!-- q: mcq id="89cf3cd7" -->
   "It must survive 200 °C" is

   - [x] a constraint
   - [ ] an objective
   - [ ] a free variable
   - [ ] a cost index

   <details><summary>Answer</summary>

   A material either passes it or is thrown out.

   </details>

3. <!-- q: mcq id="0bd52d6a" -->
   Two materials can carry the same load as a tie bar. Which index picks the cheaper one?

   - [ ] the smallest price per kilogram
   - [ ] the largest density
   - [x] the smallest ρp/σ
   - [ ] the smallest σ

   <details><summary>Answer</summary>

   The cost of the bar is $FL \times \frac{\rho p}{\sigma}$, and $F$ and $L$ are fixed.

   </details>

4. <!-- q: gap id="32d81bc0" answers="screen;rank" -->
   First you ___ the materials: any that fails a must is out. Then you ___ the ones that are left.

   <details><summary>Answer</summary>

   A long list becomes a short one, and the short one gets an order.

   </details>

5. <!-- q: open id="5c7fb846" -->
   Give four reasons why an engineer may have to choose a new material for an old product.

   <details><summary>Answer</summary>

   Any four: the part fails in use; the price goes up or the supply stops; a new law or standard forbids it; a better material comes out; customers want it lighter or cheaper; the way of making it changes.

   </details>

6. <!-- q: open id="64309d87" -->
   Why can a dearer material make a cheaper part?

   <details><summary>Answer</summary>

   If it is stronger, the part can be thinner, so less of it is needed. The part's cost is the mass times the price, and the mass may fall by more than the price rises.

   </details>

## Check your understanding: worked problems
<!-- bite: 3b4e3732-e415-42c7-bc8e-55fc0a8c5a9c -->

1. <!-- q: exact id="4d6e9ac5" answer="11700" -->
   A part has a volume of 0.001 m³. Its material has a density of 7800 kg/m³ and costs ₦1,500 per kg. What does the material cost, in naira?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   C &= \rho V p &&\text{put the values in} \\
   &= 7800 \times 0.001 \times 1500 &&\text{multiply the first two} \\
   &= 7.8 \times 1500 &&\text{multiply} \\
   &= \mathbf{₦11\,700}
   \end{aligned}$$

   </details>

2. <!-- q: exact id="e4785cd6" answer="250" -->
   A tie bar carries 50 000 N. Its material may carry 200 MPa, which is 200 N/mm². What area does it need, in mm²?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   A &= \frac{F}{\sigma} &&\text{put the values in} \\
   &= \frac{50\,000}{200} &&\text{divide} \\
   &= \mathbf{250 \text{ mm}^2}
   \end{aligned}$$

   </details>

3. <!-- q: exact id="00d37e02" answer="300000" -->
   A gate costs ₦180,000. It is painted 3 times in its life, for ₦50,000 each time, and its scrap brings ₦30,000. What is its life cost, in naira?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   \text{life cost} &= \text{buying} + \text{painting} - \text{scrap} &&\text{put the values in} \\
   &= 180\,000 + 3 \times 50\,000 - 30\,000 &&\text{multiply} \\
   &= 180\,000 + 150\,000 - 30\,000 &&\text{add and subtract} \\
   &= \mathbf{₦300\,000}
   \end{aligned}$$

   </details>

4. <!-- q: exact id="daa8a27e" answer="7.1" -->
   The weights are cost 0.6 and life 0.4. A material gets 5.5 for cost and 9.5 for life. What is its score?

   <details><summary>Answer</summary>

   $$\begin{aligned}
   S &= \sum wm &&\text{put the values in} \\
   &= 0.6 \times 5.5 + 0.4 \times 9.5 &&\text{multiply} \\
   &= 3.3 + 3.8 &&\text{add} \\
   &= \mathbf{7.1}
   \end{aligned}$$

   </details>

5. <!-- q: open id="af8ed36e" -->
   Material X: density 8000 kg/m³, ₦2,000 per kg, 400 MPa. Material Y: density 2800 kg/m³, ₦5,000 per kg, 250 MPa. Which makes the cheaper tie bar?

   <details><summary>Answer</summary>

   X:

   $$\begin{aligned}
   \frac{\rho p}{\sigma} &= \frac{8000 \times 2000}{400} &&\text{work it out} \\
   &= \mathbf{40\,000}
   \end{aligned}$$

   Y:

   $$\begin{aligned}
   \frac{\rho p}{\sigma} &= \frac{2800 \times 5000}{250} &&\text{work it out} \\
   &= \mathbf{56\,000}
   \end{aligned}$$

   **X** has the smaller index, so it is cheaper.

   </details>

## Flashcards
<!-- bite: 5c238973-f96c-4fa7-86e5-7c01221007fe -->

1. <!-- card: id="cd98251b" --> What is materials selection?

   <details><summary>Answer</summary>

   Choosing the material that meets the needs of a part at the lowest total cost.

   </details>

2. <!-- card: id="90e9b952" --> What are service requirements?

   <details><summary>Answer</summary>

   Everything a part must stand up to and do while it is in use.

   </details>

3. <!-- card: id="67dce66a" --> Constraint or objective: what is the difference?

   <details><summary>Answer</summary>

   A constraint is a must: fail it and you are out. An objective is something you want more or less of.

   </details>

4. <!-- card: id="a5afc3a4" --> Give the material cost of a part.

   <details><summary>Answer</summary>

   $C = \rho V p$: density × volume × price per kilogram.

   </details>

5. <!-- card: id="61445e87" --> What is the cost index for a tie bar?

   <details><summary>Answer</summary>

   $\frac{\rho p}{\sigma}$. The smallest is the cheapest.

   </details>

6. <!-- card: id="7033bae7" --> What is life-cycle cost?

   <details><summary>Answer</summary>

   Everything a part costs from buying it to throwing it away.

   </details>

7. <!-- card: id="174e117d" --> Name the five steps of selection.

   <details><summary>Answer</summary>

   Requirements, screen, rank, research, test and decide.

   </details>

8. <!-- card: id="c8c47648" --> How does a weighted score work?

   <details><summary>Answer</summary>

   Multiply each mark by its weight, and add.

   </details>

## Before moving on
<!-- bite: 6623bc91-8e65-4496-8125-d357c7ff4814 -->

You are done when you can, with the lesson closed:

- [ ] Write six service requirements for a bus seat, with numbers.
- [ ] Compare two materials for the same tie bar.
- [ ] Explain to a friend why a dearer railing can be cheaper.

Cost needed only one property here, the strength. Real parts also get hit, bent, shaken a million times and heated. **Next:** [[engineering-materials-and-the-environment/09-materials-selection-2|Materials Selection 2: Mechanical Demands]].

## Related
<!-- bite: e23acb76-e22f-4505-8a01-c0a0d8dd7e7a -->

- [[engineering-design-and-prototyping/24-materials-polymers-and-frames|Materials: Polymers and Frames]]: a full choice for a bicycle frame
- [[engineering-design-and-prototyping/13-concept-selection-3|Concept Selection 3]]: the same scoring, used on whole designs

## About this lesson
<!-- bite: 184b13e6-ed2a-43d3-8a6d-f805c19efd07 -->

**Level:** Foundation. **Covers:** why selection matters, the five steps, service requirements, musts and wants, material cost, the cost index of a tie bar, life-cycle cost and weighted scoring. The prices are made up for the examples, and the properties are rounded typical values. Every answer is checked, and every picture drawn, by `scripts/diagrams/cad_and_materials.py`.
