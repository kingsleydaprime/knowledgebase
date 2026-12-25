---
id: fb767ebb-ff29-4ae8-90f9-581d6635122b
kind: exam
minutes: 120
choose: 4
---

# SSG 532 Mock Exam 4: Needs, Requirements, Selection and Refinement

This is our own SSG 532 (Engineering Design and Prototyping) paper, in the format of the 2025/2026 exam. It covers parts of the course that the past papers we hold don't ask. Sit it closed book, on paper, with a calculator, in one go.

**Instructions:** answer **any four of the six questions**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes for each question. Credit is given for orderly presentation. The app counts your best four questions. Worked answers open after you submit; mark your answers against them honestly.

## Question 1

A company wants to design a low-cost folding wheelchair for government clinics. The clinics' patients will use it, and the Ministry of Health will pay for it. The people involved are: the Ministry of Health (which pays, and approves the design), patients, nurses, the Standards Organisation of Nigeria (which only wants its safety rules met), and people who live near the factory.

### (a) The power-interest grid
<!-- q: sketch id="f685e79b" marks="6" -->

Draw a power-interest grid, place the five groups on it, and say how each box should be treated. (6 marks)

<details><summary>Solution</summary>

![A power-interest grid for the wheelchair: the Ministry is in manage closely, the Standards Organisation in keep satisfied, patients and nurses in keep informed, and the factory's neighbours in monitor](../../engineering-design-and-prototyping/images/ssg532-m4-grid.svg)

**What to check in your drawing:**

- Power on one axis and interest on the other, each running from low to high **(1 mark)**.
- The four treatments in the right boxes: manage closely, keep satisfied, keep informed, monitor **(2 marks)**.
- The five groups in sensible boxes **(3 marks; take off about half a mark for each group you can't defend)**.

Low power doesn't mean unimportant. Patients can't stop the project, but the chair is for them, so their needs come first in the design.

**Revise:** [[engineering-design-and-prototyping/05-stakeholder-analysis|Stakeholder Analysis]].

</details>

### (b) Kinds of stakeholder
<!-- q: open id="c5b880a9" marks="4" -->

Explain the difference between primary and secondary stakeholders, and between internal and external stakeholders. Give one example of each from this project. (4 marks)

<details><summary>Solution</summary>

**(4 marks, 1 each for the meaning with its example):**

1. **Primary:** uses or pays for the product directly. *The patients.*
2. **Secondary:** affected less directly. *The factory's neighbours.*
3. **Internal:** inside the company. *Its designers or factory workers.*
4. **External:** outside the company. *The Ministry of Health.*

One group can be two of these at once: the patients are primary *and* external.

**Revise:** [[engineering-design-and-prototyping/05-stakeholder-analysis|Stakeholder Analysis]].

</details>

### (c) When needs conflict
<!-- q: open id="0f8fecc8" marks="5" -->

Patients want a soft, thick seat. Nurses want a seat they can wipe clean in seconds. The Ministry wants the cheapest seat. Explain how the design team should deal with this conflict. (5 marks)

<details><summary>Solution</summary>

**(4 marks, 1 for each step applied to the seat):**

1. **Check that it's real.** Soft and easy to clean can go together: foam inside a sealed plastic cover.
2. **Use the grid.** The Ministry can stop the project, so there is a top price that can't be passed.
3. **Look for a design that removes the conflict.** A removable cushion with a wipe-clean cover can be cleaned or changed by itself.
4. **Write the trade-off down,** with who agreed to it.

**The outcome (1 mark):** turn it into requirements you can check, such as "the seat must be wiped clean in under 60 seconds" and "the cushion must cost at most ₦6,000".

**Revise:** [[engineering-design-and-prototyping/05-stakeholder-analysis|Stakeholder Analysis]], [[engineering-design-and-prototyping/08-concept-generation-1|Concept Generation 1: Brainstorming, Morphological Analysis and TRIZ]].

</details>

## Question 2

A school wants a machine that gives its pupils cool drinking water. The first notes say:

1. The machine should cool water fast.
2. It should hold enough water.
3. It should be safe.
4. It should be easy to clean.

### (a) Rewriting the requirements
<!-- q: open id="15fc1408" marks="6" -->

State four qualities of a good requirement, then rewrite each of the four notes as a good requirement. (6 marks)

<details><summary>Solution</summary>

**Four qualities (2 marks, half a mark each):** any four of clear, measurable, testable, feasible, consistent with the others, and traceable to a need.

**The rewrites (4 marks, 1 each).** Your numbers can differ, but each needs a test that can pass or fail:

1. The machine must cool 10 litres of water from 35 °C to 12 °C within 60 minutes.
2. The tank must hold at least 100 litres.
3. All electrical parts must be sealed against splashes, and the power must cut off within 0.1 seconds if current leaks.
4. One cleaner must be able to empty, wash and refill the tank in 20 minutes without tools.

**Revise:** [[engineering-design-and-prototyping/06-requirements-and-requirement-writing|Requirements and Requirement Writing]].

</details>

### (b) Sorting with MoSCoW
<!-- q: open id="607d79a4" marks="4" -->

Explain the four MoSCoW groups, and place one feature of the water machine in each. (4 marks)

<details><summary>Solution</summary>

**(4 marks, 1 for each group with its example):**

1. **Must have:** the product fails without it. *The water is safe to drink.*
2. **Should have:** important, but it can work without it. *It keeps water cold for 2 hours when light goes.*
3. **Could have:** nice, if time and money allow. *A counter that shows how many bottles were filled.*
4. **Won't have this time:** agreed to be left out of this version. *Flavoured drinks.*

**Revise:** [[engineering-design-and-prototyping/07-requirements-engineering|Requirements Engineering]].

</details>

### (c) The traceability matrix
<!-- q: open id="6cc9d563" marks="5" -->

Explain what a requirements traceability matrix is for, and draw one with two requirements for the water machine. (5 marks)

<details><summary>Solution</summary>

**What it is for (2 marks, 1 each):**

1. It links every requirement **backwards** to the need it came from, and **forwards** to the design that meets it and the test that proves it.
2. When something changes, it shows which parts and tests are affected.

**The matrix (3 marks: 1 for the columns, 1 for each row):**

| ID | Need | Requirement | Priority | Design element | Check |
| --- | --- | --- | --- | --- | --- |
| R1 | Cool water at break time | 10 litres from 35 °C to 12 °C in 60 minutes | Must | Compressor and insulated tank | Test with a thermometer |
| R2 | Little work for the cleaner | Emptied, washed and refilled in 20 minutes | Should | Wide lid and drain tap | Demonstration, timed |

**Revise:** [[engineering-design-and-prototyping/07-requirements-engineering|Requirements Engineering]].

</details>

## Question 3

A team is designing a shade for market traders. Three concepts are compared with the umbrella that traders use now, which is the reference. A score of +1 is better than the umbrella, 0 is the same, and −1 is worse.

| Criterion | Weight | X: metal frame | Y: pop-up tent | Z: wall awning |
| --- | --- | --- | --- | --- |
| Stands up to wind | 3 | +1 | 0 | +1 |
| Low cost | 2 | −1 | +1 | 0 |
| Quick to set up | 2 | 0 | +1 | −1 |
| Looks good | 1 | +1 | −1 | 0 |
| Easy to store | 1 | −1 | +1 | +1 |

### (a) The weighted totals
<!-- q: open id="0f61f89c" marks="7" -->

Calculate the weighted total of each concept, and say which one wins. (7 marks)

<details><summary>Solution</summary>

**Concept X (2 marks):**

$$\begin{aligned}
\text{Total} &= \text{sum of (weight} \times \text{score)} &&\text{put the values in} \\
\text{Total} &= 3(+1) + 2(-1) + 2(0) + 1(+1) + 1(-1) &&\text{multiply} \\
\text{Total} &= 3 - 2 + 0 + 1 - 1 &&\text{add} \\
\text{Total} &= \mathbf{1}
\end{aligned}$$

**Concept Y (2 marks):**

$$\begin{aligned}
\text{Total} &= \text{sum of (weight} \times \text{score)} &&\text{put the values in} \\
\text{Total} &= 3(0) + 2(+1) + 2(+1) + 1(-1) + 1(+1) &&\text{multiply} \\
\text{Total} &= 0 + 2 + 2 - 1 + 1 &&\text{add} \\
\text{Total} &= \mathbf{4}
\end{aligned}$$

**Concept Z (2 marks):**

$$\begin{aligned}
\text{Total} &= \text{sum of (weight} \times \text{score)} &&\text{put the values in} \\
\text{Total} &= 3(+1) + 2(0) + 2(-1) + 1(0) + 1(+1) &&\text{multiply} \\
\text{Total} &= 3 + 0 - 2 + 0 + 1 &&\text{add} \\
\text{Total} &= \mathbf{2}
\end{aligned}$$

**The winner (1 mark):** Y, the pop-up tent, with 4. All three beat the umbrella, which scores 0.

**Revise:** [[engineering-design-and-prototyping/11-concept-selection-1|Concept Selection 1: The Pugh Matrix]].

</details>

### (b) Is the winner safe to choose?
<!-- q: open id="3baa4500" marks="4" -->

The market is on open ground, where strong wind is common. Discuss whether the team should simply build the winner. (4 marks)

<details><summary>Solution</summary>

1. Y scores 0 on wind, the criterion with the biggest weight. So it is no better than today's umbrella there, and umbrellas blow away. **(1 mark)**
2. The total hides this, because good scores elsewhere cover it up. **(1 mark)**
3. The team can combine concepts: keep Y's quick frame, and add X's strong legs or weights at the feet. Then score the new concept again. **(1 mark)**
4. The matrix guides the choice; a prototype tested in real wind decides it. **(1 mark)**

**Revise:** [[engineering-design-and-prototyping/11-concept-selection-1|Concept Selection 1: The Pugh Matrix]], [[engineering-design-and-prototyping/14-concept-refinement|Concept Refinement]].

</details>

### (c) Pugh, decision matrix and AHP
<!-- q: open id="e860554b" marks="4" -->

State one weakness of the Pugh matrix. Explain how the decision matrix, and the analytic hierarchy process (AHP), go further. (4 marks)

<details><summary>Solution</summary>

- **The weakness (1 mark):** +1 says "better" but not *how much* better. A little better and far better score the same.
- **Decision matrix (1 mark):** each concept gets its own score on a scale, such as 1 to 5, with no reference. So the size of the difference shows.
- **AHP (2 marks):** the weights themselves are worked out, by comparing the criteria two at a time on a scale of 1 to 9. It also checks that your judgements agree with each other: if A beats B and B beats C, then A must beat C.

**Revise:** [[engineering-design-and-prototyping/13-concept-selection-3|Concept Selection 3: The Decision Matrix and AHP]].

</details>

## Question 4

A company is designing a power bank for students.

### (a) The Kano graph
<!-- q: sketch id="8f5c7e05" marks="5" -->

Draw the Kano graph, with its two axes and its three curves labelled. (5 marks)

<details><summary>Solution</summary>

![The Kano graph: fulfilment across and satisfaction up, with a basic curve that flattens at neutral, a straight rising performance line, and a delight curve that jumps up](../../engineering-design-and-prototyping/images/ed-kano-model.svg)

**What to check in your drawing:**

- How well the need is met goes across, and how satisfied the user is goes up **(1 mark)**.
- They cross in the middle, at neutral, so the bottom half means dissatisfied **(1 mark)**.
- *Basic* starts very low on the left, then flattens at neutral and never goes above it **(1 mark)**.
- *Performance* is a straight line that rises from bottom left to top right **(1 mark)**.
- *Delight* stays near neutral on the left, then shoots up on the right **(1 mark)**.

**Revise:** [[engineering-design-and-prototyping/12-concept-selection-2|Concept Selection 2: The Kano Model]].

</details>

### (b) Sorting the features
<!-- q: open id="1d52bd93" marks="4" -->

Classify each feature as basic, performance or delight, with a reason: (i) it does not catch fire; (ii) the number of phone charges it holds; (iii) it finds itself by ringing when you clap; (iv) it fits a normal charging cable. (4 marks)

<details><summary>Solution</summary>

**(4 marks, 1 each with a reason):**

- (i) **Basic.** Nobody praises it for not burning, but one fire ends the company.
- (ii) **Performance.** More charges, more satisfaction, steadily.
- (iii) **Delight.** Nobody expects it, so nobody misses it, but people love it when they find it.
- (iv) **Basic.** People assume it, and are angry if it is missing.

**Revise:** [[engineering-design-and-prototyping/12-concept-selection-2|Concept Selection 2: The Kano Model]].

</details>

### (c) The House of Quality
<!-- q: open id="0b73e16c" marks="6" -->

The table links what customers need to what engineers can measure (9 strong, 3 medium, 1 weak, 0 none). Calculate the importance of each engineering requirement, and say which one to work on first. (6 marks)

| Customer need | Weight | Output power | Mass | Cell quality |
| --- | --- | --- | --- | --- |
| Charges quickly | 5 | 9 | 0 | 3 |
| Light to carry | 3 | 1 | 9 | 0 |
| Lasts for years | 4 | 0 | 0 | 9 |

<details><summary>Solution</summary>

Multiply each link by the need's weight, and add down the column.

**Output power (1 mark):**

$$\begin{aligned}
\text{Importance} &= \text{sum of (weight} \times \text{link)} &&\text{put the values in} \\
\text{Importance} &= (5 \times 9) + (3 \times 1) + (4 \times 0) &&\text{multiply} \\
\text{Importance} &= 45 + 3 + 0 &&\text{add} \\
\text{Importance} &= \mathbf{48}
\end{aligned}$$

**Mass (1 mark):**

$$\begin{aligned}
\text{Importance} &= \text{sum of (weight} \times \text{link)} &&\text{put the values in} \\
\text{Importance} &= (5 \times 0) + (3 \times 9) + (4 \times 0) &&\text{multiply} \\
\text{Importance} &= 0 + 27 + 0 &&\text{add} \\
\text{Importance} &= \mathbf{27}
\end{aligned}$$

**Cell quality (1 mark):**

$$\begin{aligned}
\text{Importance} &= \text{sum of (weight} \times \text{link)} &&\text{put the values in} \\
\text{Importance} &= (5 \times 3) + (3 \times 0) + (4 \times 9) &&\text{multiply} \\
\text{Importance} &= 15 + 0 + 36 &&\text{add} \\
\text{Importance} &= \mathbf{51}
\end{aligned}$$

![Bars of the importance of each requirement: output power 48, mass 27 and cell quality 51](../../engineering-design-and-prototyping/images/ssg532-m4-importance.svg)

**What it means (3 marks, 1 each):**

1. Work on **cell quality** first, with 51.
2. It wins although "charges quickly" has the biggest weight, because good cells help two needs at once.
3. Output power (48) is close behind, so it needs attention too, while mass (27) can wait.

**Revise:** [[engineering-design-and-prototyping/15-the-house-of-quality|The House of Quality]].

</details>

## Question 5

A team has chosen a solar lantern as its concept. Its parts are: solar panel, battery, control board, LED lamp and case.

### (a) Functional decomposition
<!-- q: sketch id="be03e2f2" marks="6" -->

Draw a functional decomposition of the lantern: its overall function, at least three subfunctions, and the parts that do each one. (6 marks)

<details><summary>Solution</summary>

![A tree: give light without mains power splits into collect energy, store energy, control the light, make light, and protect and carry, each leading to the part that does it](../../engineering-design-and-prototyping/images/ssg532-m4-tree.svg)

**What to check in your drawing:**

- One overall function at the top, starting with a verb: "give light without mains power" **(1 mark)**.
- At least three subfunctions, each starting with a verb **(3 marks, 1 each)**.
- The right part under each subfunction **(2 marks)**.

"Battery" is a part. "Store energy" is a function. Functions come first, because a function can be done by different parts.

**Revise:** [[engineering-design-and-prototyping/14-concept-refinement|Concept Refinement]].

</details>

### (b) The design structure matrix
<!-- q: open id="34647fa9" marks="5" -->

These pairs of parts affect each other: panel and control board; battery and control board; lamp and control board; battery and case; panel and case. Draw the design structure matrix, and say what it shows. (5 marks)

<details><summary>Solution</summary>

**The matrix (3 marks: 1 for the same parts down the side and across the top, 2 for the marks):**

| | Panel | Battery | Board | Lamp | Case |
| --- | --- | --- | --- | --- | --- |
| **Panel** | | | X | | X |
| **Battery** | | | X | | X |
| **Board** | X | X | | X | |
| **Lamp** | | | X | | |
| **Case** | X | X | | | |

Each pair gives two crosses, one on each side of the diagonal, so 5 pairs give 10 crosses.

**What it shows (2 marks, 1 each):**

1. The control board touches the most parts (three), so a change to it spreads the furthest. Settle it early.
2. The lamp touches only the board, so it can be a separate module that is easy to improve or replace.

**Revise:** [[engineering-design-and-prototyping/14-concept-refinement|Concept Refinement]].

</details>

### (c) From DSM to QFD
<!-- q: open id="83fbbcbe" marks="4" -->

Explain what quality function deployment (QFD) adds after the first two methods, using the lantern as your example. (4 marks)

<details><summary>Solution</summary>

1. Functional decomposition says what the lantern must do, and the DSM says what depends on what. Neither one asks what the customer cares about. **(1 mark)**
2. QFD starts from the customer's words, such as "bright all evening". **(1 mark)**
3. It turns them into things engineers can measure: at least 200 lumens (a measure of brightness) for 5 hours. **(1 mark)**
4. It ranks those measurements, so the team improves what customers value most. **(1 mark)**

**Revise:** [[engineering-design-and-prototyping/14-concept-refinement|Concept Refinement]], [[engineering-design-and-prototyping/15-the-house-of-quality|The House of Quality]].

</details>

## Question 6

### (a) The total life cycle
<!-- q: open id="7c14aa04" marks="7" -->

State the seven phases of the total life cycle of a product, using a plastic water bottle as your example. (7 marks)

<details><summary>Solution</summary>

**(7 marks, 1 for each phase with its example):**

1. **Mining, drilling or harvesting:** crude oil is drilled.
2. **Refining the raw material:** the oil is refined into chemicals.
3. **Making the engineering material:** the chemicals become PET plastic pellets.
4. **Designing and manufacturing:** the pellets are melted and blown into bottles.
5. **Use:** the bottle is filled, sold and drunk from.
6. **End of life:** the bottle is empty and of no more use.
7. **Recycle or dispose:** it is melted down for new products, or dumped.

![The seven phases of the total life cycle, with recycling looping back to processing and disposal returning the material to the earth](../../engineering-design-and-prototyping/images/ed-life-cycle.svg)

**Revise:** [[engineering-design-and-prototyping/18-considerations-of-good-design-2|Considerations of Good Design 2: Total Life Cycle]].

</details>

### (b) Rules and people
<!-- q: open id="12a53436" marks="5" -->

Discuss the regulatory and social issues a designer of an electric pressing iron must consider. (5 marks)

<details><summary>Solution</summary>

**(5 marks, 1 for each issue applied to the iron):**

1. **Specifications and standards:** the plug, cable and voltage must meet national standards, such as those of SON.
2. **Codes of ethics:** if the iron can overheat, the engineer must say so, even if it delays the launch.
3. **Public health and safety:** it needs a cut-out for overheating, and warnings for the dangers that can't be designed out.
4. **Human factors:** a light body, a cool handle, and a dial you can read.
5. **Behaviour of the user:** people walk away and leave it on. So it should switch itself off, which also saves most of its lifetime energy.

**Revise:** [[engineering-design-and-prototyping/19-considerations-of-good-design-3|Considerations of Good Design 3: Regulatory and Social Issues]].

</details>

### (c) Learning from nature
<!-- q: open id="1cd995bd" marks="3" -->

Explain biomimicry, and give one engineering example. (3 marks)

<details><summary>Solution</summary>

**What it is (1 mark):** biomimicry means solving an engineering problem by copying a solution found in nature.

**Example (2 marks: 1 for the natural feature, 1 for the product):** burrs stick to animal fur with many tiny hooks. Velcro copies them: one strip has hooks, and the other has loops.

**Revise:** [[engineering-design-and-prototyping/10-concept-generation-3|Concept Generation 3: Ideas From Outside, and Evaluating Concepts]].

</details>

## About this mock exam

This is our own paper, not a real one. It follows the 2025/2026 format (any four of six, 15 marks each, 2 hours) and covers stakeholder analysis, requirements engineering, the Pugh matrix, the Kano model, the House of Quality, concept refinement and life cycle thinking. The numbers, marks and links are checked by `scripts/diagrams/ssg532_mocks.py`, which also draws the new pictures.
