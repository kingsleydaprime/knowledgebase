---
id: 8d3c1f6e-c9af-4768-b33e-0be85fb225ff
kind: exam
minutes: 120
choose: 4
---

# LAG-SSG 152 Mock Exam 1

This mock covers all of LAG-SSG 152: what systems engineering is, the process and the life cycle, problem definition, requirements, functional analysis and architecture, MBSE, choosing between designs, risk, software, verification and validation, production to disposal, specialty engineering, and systems of systems, enterprises and agile. Sit it closed book, on paper, in one go. You need a simple calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Give reasons, because most of the marks are for them. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them. Where a question asks for your own example, any sensible one earns the marks.

## Question 1

### (a) Two good parts, one dead fridge
<!-- q: open id="f6a7ec2c" marks="5" -->

A clinic orders a fridge for vaccines. One team builds a motor that needs 24 volts. Another team builds a battery that gives 12 volts. Each part passes its own tests, but the fridge never starts. (i) Where is the mistake? (ii) What is systems engineering? (iii) What should the systems engineer have done? (5 marks)

<details><summary>Solution</summary>

**(i)** Not in the motor, and not in the battery. It is at the **join between them, the interface** (1 mark).

**(ii)** Systems engineering is deciding what should be built for a need, **splitting it so that specialists can build the parts, and making sure that the whole works** when the parts come together (2 marks).

**(iii)** Write down exactly what crosses the join, here the voltage, in an **interface control document** that both teams agree to (1 mark). Then join the two parts early and test them **together** (1 mark).

**Revise:** [[systems-engineering/01-what-systems-engineering-is|What Systems Engineering Is]], [[systems-engineering/07-architecture-and-interfaces|Architecture and Interfaces]].

</details>

### (b) Draw the V
<!-- q: sketch id="800a09f5" marks="10" -->

Draw the V-model with these levels: needs, system requirements, architecture, parts, and building at the bottom. Join each level on the left to its partner on the right. Then say (i) what the lines across mean, (ii) what the difference is between verification and validation. (10 marks)

<details><summary>Solution</summary>

![The V-model. Down the left: needs, system requirements, architecture, parts. At the bottom: build. Up the right: test each part, join and test, test the whole system, use it for real. Dashed lines join each level to its partner](../../systems-engineering/images/ssg152-m1-v.svg)

The left side, going down in the right order, earns (2 marks). Building at the bottom earns (1 mark). The right side, going up in the right order, earns (2 marks).

**(i)** Each line joins something you wrote to the test that proves it. So you **plan the test when you write the requirement**, not two years later (2 marks).

**(ii)** **Verification** asks, "Did we build it right?" It checks the system against what was written down. **Validation** asks, "Did we build the right thing?" It checks the system against what people really need (3 marks).

**What to check in your drawing:**

- The left side breaks things into smaller pieces. The right side puts them together again.
- "Needs" is across from "use it for real", and "parts" is across from "test each part".

**Revise:** [[systems-engineering/06-the-lifecycle-and-the-v-model|The Lifecycle and the V-Model]].

</details>

## Question 2

### (a) Sort the statements
<!-- q: open id="2f607bc4" marks="6" -->

A team wants to help pupils who walk home in the dark. It writes: **A.** "Pupils should get home safely after evening classes." **B.** "The lamp must shine for 3 hours after one day in the sun." **C.** "Each lamp must cost less than ₦4,000 to make." **D.** "After one term, 9 out of 10 pupils still use the lamp every night." (i) Say which is the objective, the requirement, the constraint and the criterion for success. (ii) Name one method that the team can use to learn more about the problem, and say how. (6 marks)

<details><summary>Solution</summary>

**(i)**

- A is the **objective**: what they want to achieve (1 mark).
- B is a **requirement**: what the design must do (1 mark).
- C is a **constraint**: a limit on their choices, here money (1 mark).
- D is the **criterion for success**: the number that tells them whether it worked (1 mark).

**(ii)** One method is **user research**. The team walks home with some pupils, watches what they do in the dark, and asks what frightens them (2 marks). Benchmarking (studying lamps that are already sold), mind mapping and SCAMPER also earn the marks.

**Revise:** [[engineering-design-and-prototyping/04-problem-definition|Problem Definition]].

</details>

### (b) Repair three requirements
<!-- q: open id="73d36f39" marks="9" -->

Say what is wrong with each requirement for a vaccine fridge, and write a better one: (i) "The fridge shall keep vaccines cold enough." (ii) "The fridge shall be light and shall warn the nurse." (iii) "The fridge shall use a lithium battery." (9 marks)

<details><summary>Solution</summary>

**(i)** "Cold enough" can't be tested, because nobody knows what number it means (1 mark). Better: **"The fridge shall keep the vaccines between 2 °C and 8 °C when the air outside is 43 °C"** (2 marks).

**(ii)** It is two requirements in one, so it may pass one half and fail the other. "Light" also has no number (1 mark). Better: **"The fridge shall weigh 30 kg or less."** And: **"The fridge shall sound an alarm within 1 minute of the temperature going above 8 °C"** (2 marks).

**(iii)** It is a solution, not a need. It throws away other batteries that may be better (1 mark). Better: **"The fridge shall stay cold for 72 hours with no sun"** (2 marks). The team can then choose any battery that does it.

**Revise:** [[systems-engineering/05-requirements|Requirements]].

</details>

## Question 3

### (a) What it does, and what it is
<!-- q: sketch id="a1a7c7f5" marks="8" -->

(i) What is the difference between a functional and a physical architecture? (ii) Draw a tree of what a solar vaccine fridge must **do**, with "keep vaccines cold" at the top and four functions below it. Under each function, write one part that could do it. (8 marks)

<details><summary>Solution</summary>

**(i)** The **functional** architecture says what the system **does**, without naming any part. The **physical** architecture says what it **is made of** (2 marks).

**(ii)**

![A tree. At the top: keep vaccines cold. Below it, four functions: collect energy, store energy, take heat out, warn the nurse. Under them, one part each: solar panel, battery, cooler, alarm](../../systems-engineering/images/ssg152-m1-functions.svg)

The four functions earn (4 marks), one each, if none of them names a part. The four parts together earn (2 marks).

**What to check in your drawing:**

- Every function starts with a doing word, such as "store" or "warn".
- "Battery" is not a function. "Store energy" is, and a block of ice could do it too.

**Revise:** [[systems-engineering/07-architecture-and-interfaces|Architecture and Interfaces]].

</details>

### (b) One model, not fifty documents
<!-- q: open id="185f97f7" marks="7" -->

(i) What does MBSE stand for, and what does it mean? (ii) A requirement changes. Why is this a problem when a project lives in fifty separate documents, and how does a model help? (iii) Give one project that needs MBSE, and one that doesn't. (7 marks)

<details><summary>Solution</summary>

**(i)** Model-based systems engineering (1 mark). It means keeping the requirements, the parts and their behaviour in **one linked model**, and making the documents from it (1 mark).

**(ii)** Somebody corrects one document and forgets the others, so the documents **stop agreeing** and nobody knows which is right (2 marks). In a model, the thing is stored once and linked to everything it touches. So you change it in one place, and you can ask, **"What else does this change affect?"** (1 mark).

**(iii)** It is worth it for an aeroplane: big, long-lived and built by many companies (1 mark). It isn't worth it for a small school website built by two people (1 mark).

**Revise:** [[systems-engineering/10-mbse-and-modelling|MBSE and Modelling]].

</details>

## Question 4

### (a) Three batteries
<!-- q: open id="09660d4e" marks="10" -->

A team scores three batteries out of 10. The fridge has to be carried by hand, so the battery **must weigh 20 kg or less**.

| | Weight of the criterion | A | B | C |
|---|---|---|---|---|
| Long life | 0.40 | 8 | 6 | 9 |
| Low cost | 0.35 | 5 | 9 | 8 |
| Fast charging | 0.25 | 6 | 5 | 9 |
| **Mass** | must be 20 kg or less | 18 kg | 15 kg | 26 kg |

(i) Which battery wins? (ii) Now move 0.10 from low cost to long life. Which wins? (iii) What do the two answers together tell you? (10 marks)

<details><summary>Solution</summary>

**(i)** First use the "must" as a filter. C weighs 26 kg, so it is **out**, however good its scores are (2 marks). In words, the total is each weight times its score, all added up:

$$\begin{aligned}
A &= 0.40 \times 8 + 0.35 \times 5 + 0.25 \times 6 &&\text{multiply} \\
&= 3.20 + 1.75 + 1.50 &&\text{add} \\
&= \mathbf{6.45}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
B &= 0.40 \times 6 + 0.35 \times 9 + 0.25 \times 5 &&\text{multiply} \\
&= 2.40 + 3.15 + 1.25 &&\text{add} \\
&= \mathbf{6.80}
\end{aligned}$$

This earns (2 marks). **B wins** (1 mark).

**(ii)** The weights are now 0.50, 0.25 and 0.25.

- $A = 4.00 + 1.25 + 1.50 = \mathbf{6.75}$
- $B = 3.00 + 2.25 + 1.25 = \mathbf{6.50}$

Now **A wins** (2 marks).

**(iii)** A small change in the weights changes the winner, so the two are **nearly equal**. Ask the clinic which matters more, cost or life, and don't pretend that the table has decided (1 mark).

**Revise:** [[systems-engineering/08-trade-studies|Trade Studies]].

</details>

### (b) What could go wrong?
<!-- q: open id="276272b6" marks="5" -->

In an FMEA, each way of failing gets three scores from 1 to 10: severity (S), occurrence (O) and detection (D), where a **high** D means that it is **hard to notice**.

| Failure | S | O | D |
|---|---|---|---|
| The warning light is dead | 8 | 3 | 7 |
| The door is left open | 5 | 6 | 2 |
| The battery is flat | 7 | 4 | 3 |

Work out the risk priority number of each one. Which do you deal with first, and how? (5 marks)

<details><summary>Solution</summary>

$$\text{RPN} = S \times O \times D$$

- Dead warning light: $8 \times 3 \times 7 = \mathbf{168}$ (1 mark)
- Door left open: $5 \times 6 \times 2 = \mathbf{60}$ (1 mark)
- Flat battery: $7 \times 4 \times 3 = \mathbf{84}$ (1 mark)

Deal with the **dead warning light** first (1 mark). Its trouble is that nobody notices it, so make the failure loud: for example, the light blinks every minute while it's healthy, so a dark light means that something is wrong (1 mark).

**Revise:** [[systems-engineering/11-risk-and-failure-analysis|Risk and Failure Analysis]].

</details>

## Question 5

### (a) A message in time
<!-- q: open id="3e8c60b7" marks="7" -->

When a vaccine fridge gets too warm, the nurse's phone must get a message **within 60 seconds**. The program measures the temperature every 20 seconds, so the worst wait is 20 s. Deciding takes 1 s. The phone network takes 30 s. (i) Find the margin in the worst case. (ii) To save the battery, somebody wants to measure every 30 seconds. Is that allowed? (iii) One day the fridge's program sends "40", and the phone says "too hot!", though the fridge is fine. Suggest what went wrong at the join. (7 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
\text{margin} &= \text{limit} - \text{total} &&\text{put the values in} \\
&= 60 - (20 + 1 + 30) &&\text{add} \\
&= 60 - 51 &&\text{subtract} \\
&= \mathbf{9 \text{ s}}
\end{aligned}$$

This earns (3 marks).

**(ii)** Now the total is $30 + 1 + 30 = 61$ s, which is **1 s too long**. So it isn't allowed (2 marks).

**(iii)** The two programs may use **different units**. 40 °F is about 4 °C, which is fine for vaccines, but the phone read it as 40 °C. The unit was never written into the interface agreement (2 marks).

**Revise:** [[systems-engineering/13-software-systems-engineering|Software Systems Engineering]].

</details>

### (b) It passed every test
<!-- q: open id="0c06e2db" marks="8" -->

A water pump for villages passes every test in the factory. After six months, half of the villages have stopped using it. The handle is too stiff for children, and children are the ones who fetch the water. (i) Did it fail verification, or validation? Explain. (ii) Put these in order, from first to last: the whole system, one part alone, the customer accepts it, parts joined together. (iii) Give two ways in which the factory's tests could have been more like real life. (8 marks)

<details><summary>Solution</summary>

**(i)** It failed **validation** (1 mark). It does what the written requirements say, so it passed verification. But it doesn't meet the real need of the people who use it (2 marks).

**(ii)** **One part alone, parts joined together, the whole system, the customer accepts it** (3 marks).

**(iii)** Any two, one mark each (2 marks): let children pump the water; test it in a real village for some weeks; test it with sandy water, dust and heat; run it all day long, as a village would.

**Revise:** [[systems-engineering/09-verification-and-validation|Verification and Validation]].

</details>

## Question 6

### (a) A second battery
<!-- q: open id="8a9f9f49" marks="6" -->

For one week, a solar fridge's panel has a reliability of 0.96, its battery 0.90 and its cooler 0.95. It needs all three. (i) Find the reliability of the fridge. (ii) Find it again with two batteries, when either one is enough. (iii) Why was the battery the right part to double? (6 marks)

<details><summary>Solution</summary>

**(i)** All three must work, so multiply:

$$\begin{aligned}
R &= R_1 \times R_2 \times R_3 &&\text{put the values in} \\
&= 0.96 \times 0.90 \times 0.95 &&\text{multiply} \\
&= \mathbf{0.821}
\end{aligned}$$

This earns (2 marks).

**(ii)** The pair fails only if both fail: $1 - (1 - 0.90)(1 - 0.90) = 1 - 0.01 = \mathbf{0.99}$ (2 marks). Then $R = 0.96 \times 0.99 \times 0.95 = \mathbf{0.903}$ (1 mark).

![The solar panel, then two batteries side by side, then the cooler, giving 0.903](../../systems-engineering/images/ssg152-m1-fridge.svg)

**(iii)** It was the **weakest** part, so making it better helps the whole the most (1 mark).

**Revise:** [[systems-engineering/14-specialty-engineering|Specialty Engineering]].

</details>

### (b) After the design is finished
<!-- q: open id="74d617d3" marks="4" -->

A fridge has been designed and tested. For each of these stages, give one thing that the engineers must have planned: production, deployment, operation, disposal. (4 marks)

<details><summary>Solution</summary>

- **Production:** how to make 500 fridges that are all the same, and how to check each one (1 mark).
- **Deployment:** how to carry them to the clinics, fit them, and train the nurses (1 mark).
- **Operation:** who repairs them, and where the spare parts are (1 mark).
- **Disposal:** how to get rid of old batteries and the cooling gas without poisoning anybody (1 mark).

**Revise:** [[systems-engineering/06-the-lifecycle-and-the-v-model|The Lifecycle and the V-Model]].

</details>

### (c) From the factory to the arm
<!-- q: open id="21fc7f4c" marks="5" -->

A vaccine passes through seven organisations, among them a factory, an airline, a state store and a clinic. Each has its own boss. (i) Is this a system of systems? Give two reasons. (ii) How many agreements are there if each organisation makes one with every other one? And with one shared standard? (5 marks)

<details><summary>Solution</summary>

**(i)** **Yes.** Each one **works on its own**: the airline flies without vaccines too (1 mark). And each one has its **own managers**, so nobody can order all of them around (1 mark).

**(ii)**

$$\begin{aligned}
C &= \frac{n(n - 1)}{2} &&\text{put in } n = 7 \\
&= \frac{7 \times 6}{2} &&\text{multiply, then divide} \\
&= \mathbf{21}
\end{aligned}$$

This earns (2 marks). With one shared standard, each needs only one, so there are **7** (1 mark).

**Revise:** [[systems-engineering/15-systems-of-systems-and-agile-systems-engineering|Systems of Systems and Agile Systems Engineering]].

</details>

## About this mock exam

We hold no past paper for LAG-SSG 152, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Between them, its six questions touch every topic in the course content. The people, places and prices are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/lag_ssg152_mocks.py`.
