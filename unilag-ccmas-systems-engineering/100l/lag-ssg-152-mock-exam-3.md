---
id: 50585c86-c16f-4573-a4d4-0fa788f4fb0b
kind: exam
minutes: 120
choose: 4
---

# LAG-SSG 152 Mock Exam 3

This mock covers all of LAG-SSG 152: what systems engineering is, the process and the life cycle, problem definition, requirements, functional analysis and architecture, MBSE, choosing between designs, risk, software, verification and validation, production to disposal, specialty engineering, and systems of systems, enterprises and agile. Sit it closed book, on paper, in one go. You need a simple calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Give reasons, because most of the marks are for them. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them. Where a question asks for your own example, any sensible one earns the marks.

## Question 1

### (a) Three jobs
<!-- q: open id="71cb069f" marks="6" -->

An ambulance service wants to reach sick people faster. Name the three things that systems engineering does on every project, and say what each one means here. (6 marks)

<details><summary>Solution</summary>

1. **Turn a need into a specification** (1 mark). "Faster" becomes something you can test, such as: "In 9 calls out of 10, an ambulance arrives within 15 minutes" (1 mark).
2. **Split the system, and look after the joins** (1 mark). The call centre, the vehicles, the maps and the hospitals each get a team, and somebody owns what passes between them, such as how an address is written (1 mark).
3. **Show that the whole works** (1 mark). Make a real test call, at a busy hour, and time it from the first ring to the hospital's door (1 mark).

**Revise:** [[systems-engineering/01-what-systems-engineering-is|What Systems Engineering Is]].

</details>

### (b) Big steps or small steps?
<!-- q: open id="b26e64e5" marks="5" -->

Three teams are starting work on a river bridge, a homework app and the program inside a car's brakes. (i) Put them in order, from the smallest steps to the biggest. (ii) What decides the size of the step? (iii) "The V-model and agile are enemies." Is this true? (5 marks)

<details><summary>Solution</summary>

**(i)** **Homework app, car brakes, bridge** (2 marks).

**(ii)** The **cost of being wrong**. A mistake in the app is corrected tonight. A mistake in the brakes brings back every car. A mistake in the bridge can't be undone (2 marks).

**(iii)** **No.** The V says which test proves which requirement. You can go through it once in three years, or once every two weeks (1 mark).

**Revise:** [[systems-engineering/06-the-lifecycle-and-the-v-model|The Lifecycle and the V-Model]].

</details>

### (c) The cheap one
<!-- q: open id="89014130" marks="4" -->

A shop will use its power supply for 5 years, and then sell or throw away what is left. Which one costs less in the end?

| | Generator | Solar |
|---|---|---|
| Buying | ₦400,000 | ₦1,500,000 |
| Fuel, each year | ₦300,000 | 0 |
| Repairs, each year | ₦60,000 | ₦40,000 |
| Safe disposal | 0 | ₦30,000 |
| Sold at the end for | ₦50,000 | ₦200,000 |

(4 marks)

<details><summary>Solution</summary>

In words: add everything you pay over the whole life, and take away what you get back.

$$\begin{aligned}
\text{Generator} &= 400\,000 + 5 \times (300\,000 + 60\,000) - 50\,000 &&\text{multiply} \\
&= 400\,000 + 1\,800\,000 - 50\,000 &&\text{add, then subtract} \\
&= \mathbf{2\,150\,000}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\text{Solar} &= 1\,500\,000 + 5 \times 40\,000 + 30\,000 - 200\,000 &&\text{multiply} \\
&= 1\,500\,000 + 200\,000 + 30\,000 - 200\,000 &&\text{add, then subtract} \\
&= \mathbf{1\,530\,000}
\end{aligned}$$

This earns (1 mark). **Solar** costs ₦620,000 less (1 mark). The buying price is only the beginning: most of the generator's cost comes in the **years of use** (1 mark).

![Two bars, split into buying, running and disposal. The generator is cheap to buy, but its running costs make it the taller bar](../../systems-engineering/images/ssg152-m3-cost.svg)

**Revise:** [[systems-engineering/06-the-lifecycle-and-the-v-model|The Lifecycle and the V-Model]], [[systems-engineering/08-trade-studies|Trade Studies]].

</details>

## Question 2

### (a) Ask why
<!-- q: open id="83e599c3" marks="5" -->

A village chief tells you: "We need a footbridge over the stream." You ask why. "Because the children miss school when it rains." (i) What is the real problem? (ii) Give two other ways to solve it. (iii) Name two methods for learning more about the problem before you design anything. (5 marks)

<details><summary>Solution</summary>

**(i)** **Children miss school in the rainy season.** The footbridge is only one answer to that (1 mark).

**(ii)** Any two, one mark each (2 marks): a school bus that uses another road; stepping stones or a raised path; a second classroom on the village's side of the stream.

**(iii)** Any two, one mark each (2 marks): **user research** (walk to school with the children on a wet day), **benchmarking** (see what the next village did), **mind mapping**, **SCAMPER**.

**Revise:** [[engineering-design-and-prototyping/04-problem-definition|Problem Definition]].

</details>

### (b) What, and how well
<!-- q: open id="798008b4" marks="10" -->

(i) Say whether each requirement for a cash machine is functional or non-functional: **A.** "It shall give out cash." **B.** "It shall work 99% of the time." **C.** "It shall print a receipt." **D.** "It shall answer within 5 seconds." (ii) Which kind usually decides the shape of the design? Why? (iii) Rewrite these two so that they can be tested: "The machine shall be easy to use." "The machine shall be safe at night." (10 marks)

<details><summary>Solution</summary>

**(i)** A is **functional** (1 mark). B is **non-functional** (1 mark). C is **functional** (1 mark). D is **non-functional** (1 mark). A functional requirement says what it does. A non-functional one says how well.

**(ii)** The **non-functional** ones (1 mark). "Give out cash" to 10 people a day and to 10,000 people a day is the same function, but it needs two very different machines (1 mark).

**(iii)** Any versions with a number and a clear test earn the marks. For example:

- **"In a test with 20 first-time users, at least 18 shall take out cash within 2 minutes, with no help"** (2 marks).
- **"At night, the light on the ground within 3 m of the machine shall be at least 50 lux"** (2 marks). Lux is the unit for how bright a place is.

**Revise:** [[systems-engineering/05-requirements|Requirements]].

</details>

## Question 3

### (a) How a table can fool you
<!-- q: open id="2532eb46" marks="7" -->

A manager scores three phones for the company, and the manager's favourite wins. (i) Give three ways in which a scoring table like this can mislead people, and one cure for each. (ii) When is a scoring table not worth making? (7 marks)

<details><summary>Solution</summary>

**(i)** Any three, two marks each (6 marks):

- **The weights decide the answer.** Cure: agree on them **before** scoring, and then change them a little to see whether the winner stays.
- **A phone that breaks a "must" still gets a total.** Cure: use every "must" as a filter first.
- **The choice was already made**, and the other two phones were picked to lose. Cure: let somebody who disagrees choose one of the options.
- **The scores look exact, but they're guesses.** Cure: use real measurements, such as hours of battery life.

**(ii)** When the choice is **cheap to undo**. If you can change your mind this afternoon, just try one (1 mark).

**Revise:** [[systems-engineering/08-trade-studies|Trade Studies]].

</details>

### (b) Which diagram?
<!-- q: open id="70675e20" marks="8" -->

SysML is a set of standard drawings for systems. (i) Which SysML diagram answers each question? **A.** "Which test proves this requirement?" **B.** "What is the drone made of?" **C.** "What flows between the battery and the motor?" **D.** "When does the drone go from flying to landing?" **E.** "If the camera gets heavier, is the drone still under 2 kg?" (ii) MBSE costs a lot. Name three good habits that a small team can take from it for free. (8 marks)

<details><summary>Solution</summary>

**(i)** One mark each (5 marks):

- A: the **requirement** diagram.
- B: the **block definition** diagram.
- C: the **internal block** diagram.
- D: the **state machine** diagram. (The activity diagram also shows behaviour.)
- E: the **parametric** diagram.

**(ii)** Any three, one mark each (3 marks): **follow every need to a test**; write down each join, and give it an **owner**; make drawings from **real data**, not by hand; **write down each decision** and its reason.

**Revise:** [[systems-engineering/10-mbse-and-modelling|MBSE and Modelling]].

</details>

## Question 4

### (a) Joined without a wire
<!-- q: open id="9aaeda3b" marks="10" -->

(i) In a small drone, say what kind of coupling each one is (thermal, mechanical, electrical, spatial or temporal): **A.** The motor heats the camera beside it. **B.** The propellers shake the compass. **C.** The radio must start before the motors. **D.** The battery is too thick for its slot. **E.** The lights and the radio share one weak battery. (ii) Why do such couplings surprise people late in a project? (iii) The drone needs 80 watts, and the team buys a battery that gives exactly 80 watts. What is missing, and why does it matter? (10 marks)

<details><summary>Solution</summary>

**(i)** One mark each (5 marks): A is **thermal**. B is **mechanical**. C is **temporal** (one must come before the other). D is **spatial**. E is **electrical**.

**(ii)** No wire or pipe shows them, so **nobody writes them down** (1 mark). Each team sees only its own part, and the trouble appears when the parts are put together (1 mark).

**(iii)** **Margin**, some spare on purpose (1 mark). Batteries get weaker with age, and somebody will add a new part. With no margin, **every small change means a new design** (2 marks).

**Revise:** [[systems-engineering/07-architecture-and-interfaces|Architecture and Interfaces]].

</details>

### (b) Four answers to a risk
<!-- q: open id="7f272e49" marks="5" -->

A school plans a sports day, and it may rain. (i) How is the size of a risk worked out? (ii) Give one thing the school can do for each of the four responses: avoid, mitigate, transfer, accept. (5 marks)

<details><summary>Solution</summary>

**(i)** **Risk = likelihood × consequence**: how likely it is, times how bad it would be (1 mark).

**(ii)**

- **Avoid:** hold it in the dry season (1 mark).
- **Mitigate**, or make it smaller: rent canopies (1 mark).
- **Transfer:** buy insurance that pays if it rains (1 mark).
- **Accept:** go ahead, and **write down** that everybody knows about the rain and agreed to it (1 mark).

**Revise:** [[systems-engineering/11-risk-and-failure-analysis|Risk and Failure Analysis]].

</details>

## Question 5

### (a) The lift's new program
<!-- q: open id="82fca99c" marks="8" -->

A company changes the program inside 600 lifts. (i) Say which kind of maintenance each change is: **A.** A lift stopped at the wrong floor, and they correct it. **B.** A new law asks for a voice that says the floor, and they add it. **C.** They tidy up an old, messy part before it gives trouble. (ii) The lift may carry up to 800 kg. Give three weights to test, and say why. (iii) How should they send the new program to 600 lifts? (8 marks)

<details><summary>Solution</summary>

**(i)** A is **corrective** (1 mark). B is **adaptive**, because something outside changed (1 mark). C is **preventive** (1 mark).

**(ii)** **799 kg, 800 kg and 801 kg** (2 marks). Mistakes hide at the edges, where the answer changes from "go" to "too heavy" (1 mark).

**(iii)** Send it to **a few lifts first**, watch them for some days, and only then send it to the rest (1 mark). Keep a list of which lift has which version, and **keep the old version**, so that they can go back (1 mark).

**Revise:** [[systems-engineering/13-software-systems-engineering|Software Systems Engineering]].

</details>

### (b) Look, calculate, show or test
<!-- q: open id="7add5761" marks="7" -->

(i) Requirements are checked in four ways: inspection, analysis, demonstration and test. Which one suits each of these best? **A.** "The label shall be red." **B.** "The bridge shall last 60 years." **C.** "A nurse shall be able to change the battery." **D.** "The motor shall turn 3,000 times a minute." (ii) Why should people who didn't build a system also check it? (7 marks)

<details><summary>Solution</summary>

**(i)**

- A: **inspection**. Just look at it (1 mark).
- B: **analysis**. You can't wait 60 years, so you calculate (1 mark).
- C: **demonstration**. Let a nurse do it while you watch (1 mark).
- D: **test**. Measure it with an instrument (1 mark).

**(ii)** The builders **believe the same things** that led to a mistake, so their own tests have the same blind spot (2 marks). Somebody from outside doesn't share those beliefs, and asks the questions that the builders never thought of (1 mark).

**Revise:** [[systems-engineering/09-verification-and-validation|Verification and Validation]].

</details>

## Question 6

### (a) The gate that opens by itself
<!-- q: open id="76616000" marks="8" -->

A school fits an electric gate. (i) The gate could crush a child. Give one measure of each kind, in the right order, starting with the best: remove, guard, warn. (ii) What should the gate do when the power fails? What is this idea called? (iii) The security expert wants the gate locked all day. The safety expert wants everyone out fast if there's a fire. Suggest a design that suits both. (8 marks)

<details><summary>Solution</summary>

**(i)**

- **Remove the danger:** use a motor so weak that a child can push the gate back (1 mark).
- **Guard against it:** a sensor that stops the gate when something is in the way (1 mark).
- **Warn people:** a bell and a notice (1 mark).

This is the right order, because a notice works only if people read it (1 mark).

**(ii)** People must be able to **push it open by hand** (1 mark). This is called **fail-safe**: when it fails, it fails into the state that hurts nobody (1 mark).

**(iii)** **Locked from outside, but it pushes open from inside**, with an alarm that sounds when somebody uses it (2 marks).

**Revise:** [[systems-engineering/14-specialty-engineering|Specialty Engineering]].

</details>

### (b) A hospital goes digital
<!-- q: open id="40a942d3" marks="7" -->

A hospital replaces its paper records with computers. (i) Technology is one of the four parts of an enterprise. Name the other three, and say what must change in each. (ii) The team works in 3-week cycles, and the whole job is 84 points. The first three cycles finish 10, 12 and 14 points. At their average speed, how many weeks will the whole job take? (7 marks)

<details><summary>Solution</summary>

**(i)**

- **People:** nurses and doctors need training and time to learn (1 mark).
- **Process:** the steps for admitting a patient change, because no paper form moves with the patient (1 mark).
- **Information:** the old records must be copied in, and somebody decides who may see them (1 mark).

**(ii)** So far: $10 + 12 + 14 = 36$ points in 3 cycles, an average of $\dfrac{36}{3} = \mathbf{12}$ points a cycle (1 mark). There are $84 - 36 = \mathbf{48}$ points left (1 mark).

$$\begin{aligned}
\text{cycles left} &= \frac{\text{points left}}{\text{points in each cycle}} &&\text{put the values in} \\
&= \frac{48}{12} &&\text{divide} \\
&= \mathbf{4}
\end{aligned}$$

This earns (1 mark). That makes $3 + 4 = 7$ cycles, which is $7 \times 3 = \mathbf{21}$ **weeks** (1 mark).

![Points left after each cycle: 84, 74, 62 and 48 so far, and then a dashed line down to 0 at the seventh cycle](../../systems-engineering/images/ssg152-m3-cycles.svg)

**Revise:** [[systems-engineering/15-systems-of-systems-and-agile-systems-engineering|Systems of Systems and Agile Systems Engineering]].

</details>

## About this mock exam

We hold no past paper for LAG-SSG 152, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Between them, its six questions touch every topic in the course content. The people, places and prices are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/lag_ssg152_mocks.py`.
