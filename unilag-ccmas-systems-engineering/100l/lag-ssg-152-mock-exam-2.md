---
id: c5e3e439-3780-4ac1-aebc-9ec54b9863ea
kind: exam
minutes: 120
choose: 4
---

# LAG-SSG 152 Mock Exam 2

This mock covers all of LAG-SSG 152: what systems engineering is, the process and the life cycle, problem definition, requirements, functional analysis and architecture, MBSE, choosing between designs, risk, software, verification and validation, production to disposal, specialty engineering, and systems of systems, enterprises and agile. Sit it closed book, on paper, in one go. You need a simple calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Give reasons, because most of the marks are for them. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them. Where a question asks for your own example, any sensible one earns the marks.

## Question 1

### (a) More than the parts
<!-- q: open id="5f22921c" marks="7" -->

(i) What is emergence? Give one good example and one bad one. (ii) By the time the design is finished, only a small part of the money has been spent, yet most of the cost is already decided. Explain how, using a school building. What does it teach an engineer? (7 marks)

<details><summary>Solution</summary>

**(i)** **Emergence** is when a whole has something that none of its parts has (2 marks). A good one: no part of a bicycle can carry you, but the bicycle can (1 mark). A bad one: each driver only slows down a little, but together they make a traffic jam (1 mark).

**(ii)** On paper, somebody chooses how many floors, which roof and which windows. Those choices **decide the cost** of building, cooling and repairing the school for 50 years, though no block has been bought yet (2 marks). So **think hardest at the start**, when a change is still cheap (1 mark).

**Revise:** [[systems-engineering/01-what-systems-engineering-is|What Systems Engineering Is]].

</details>

### (b) System, or system of systems?
<!-- q: open id="16f9e6b7" marks="8" -->

(i) For each one, say "one system" or "system of systems": a cargo ship; five airlines that accept each other's tickets; a huge cement factory; the hospitals, police and fire service sharing one emergency number. (ii) Eight airlines want to accept each other's tickets. How many agreements do they need, one for each pair? How many with a shared standard? (iii) The airlines have no central boss, and settle things at monthly meetings. What kind of system of systems is that? (8 marks)

<details><summary>Solution</summary>

**(i)**

- Cargo ship: **one system**. Its engine can't do its job alone (1 mark).
- Five airlines: **system of systems** (1 mark).
- Cement factory: **one system**. Being big isn't the test (1 mark).
- Emergency number: **system of systems** (1 mark).

**(ii)**

$$C = \frac{n(n - 1)}{2} = \frac{8 \times 7}{2} = \mathbf{28}$$

This earns (2 marks). With a shared standard, it is only **8** (1 mark).

**(iii)** **Collaborative:** the members choose to work together, with no central boss (1 mark).

**Revise:** [[systems-engineering/15-systems-of-systems-and-agile-systems-engineering|Systems of Systems and Agile Systems Engineering]].

</details>

## Question 2

### (a) Built right, or the right thing?
<!-- q: open id="5e2a7ca4" marks="5" -->

Say whether each one is verification or validation: **A.** You measure a door, and it is 90 cm wide, as the drawing says. **B.** People in wheelchairs try the door for a week and tell you how it went. **C.** You weigh a drone against its limit of 2 kg. **D.** Farmers use the drone for a season, to see whether it really saves them time. Then say why a system can pass one and fail the other. (5 marks)

<details><summary>Solution</summary>

- A: **verification** (1 mark).
- B: **validation** (1 mark).
- C: **verification** (1 mark).
- D: **validation** (1 mark).

Verification compares the system with what was written down. If the **wrong thing was written down**, the system can match it perfectly and still be no use to anybody (1 mark).

**Revise:** [[systems-engineering/09-verification-and-validation|Verification and Validation]].

</details>

### (b) Five gates
<!-- q: open id="35e86e88" marks="6" -->

A project passes five reviews: Test Readiness, System Requirements, Operational Readiness, Preliminary Design and Critical Design. (i) Put them in order. (ii) What makes a review worth having? (6 marks)

<details><summary>Solution</summary>

**(i)** One mark for each in its right place (5 marks):

1. **System Requirements:** do we agree on what is needed?
2. **Preliminary Design:** can this plan meet the needs?
3. **Critical Design:** is the detailed design ready to be built?
4. **Test Readiness:** are we ready to test, and do we agree on what a pass is?
5. **Operational Readiness:** is it ready for real use, with trained people?

**(ii)** The review must really be able to **stop the project**. If it has never said no, it is only a meeting (1 mark).

**Revise:** [[systems-engineering/06-the-lifecycle-and-the-v-model|The Lifecycle and the V-Model]].

</details>

### (c) The end of a phone
<!-- q: open id="76e4fad4" marks="4" -->

A company sells a million phones. (i) Give two reasons why it should plan the disposal of the phones while it's still designing them. (ii) Give one design choice that makes disposal easier, and one that makes repair easier. (4 marks)

<details><summary>Solution</summary>

**(i)** Old batteries can **catch fire or poison the soil** (1 mark). And the metals inside are **worth money**, but only if somebody can get them out (1 mark). "The law may demand it" also earns a mark.

**(ii)** Disposal: a battery that comes out without glue (1 mark). Repair: ordinary screws, and spare screens on sale for years (1 mark).

**Revise:** [[systems-engineering/06-the-lifecycle-and-the-v-model|The Lifecycle and the V-Model]].

</details>

## Question 3

### (a) Rain at the market
<!-- q: open id="be1bba8e" marks="8" -->

When it rains, traders at an open market cover their goods with nylon and lose an hour of sales. Write a problem definition: one objective, two requirements, two constraints and one criterion for success. Then say why "We need a big metal roof" is a bad way to start. (8 marks)

<details><summary>Solution</summary>

One good answer:

- **Objective:** traders go on selling when it rains (1 mark).
- **Requirements:** it keeps goods dry in heavy rain (1 mark); customers can still walk between the tables (1 mark).
- **Constraints:** it costs less than ₦15,000 for each trader (1 mark); it must come down every evening, because the road opens at night (1 mark).
- **Criterion for success:** after one rainy month, traders lose **less than 10 minutes** of sales each time it rains (1 mark).

"We need a big metal roof" is already a **solution**. It stops you from thinking of others, such as big umbrellas or covers that fold (1 mark). It may also break a limit you haven't found yet, here the road that opens at night (1 mark).

**Revise:** [[engineering-design-and-prototyping/04-problem-definition|Problem Definition]].

</details>

### (b) Follow the thread
<!-- q: open id="acd179db" marks="7" -->

A school-bus tracker has this table:

| Need | Requirement | Test |
|---|---|---|
| Parents know where the bus is | R1: show the bus on a map, at most 30 s late | T1 |
| Pupils are safe | R2: tell the school when the bus goes above 80 km/h | — |
| — | R3: the app shall play music | T3 |
| Parents without smartphones are included | — | — |

(i) What is this kind of table for? (ii) Find the three problems in it, and say what to do about each one. (7 marks)

<details><summary>Solution</summary>

**(i)** It is for **traceability**: following each need to its requirement and to the test that proves it (1 mark).

**(ii)**

- **R2 has no test.** Nobody will know whether it works (1 mark). Write one: drive at 85 km/h on a test track, and check that the school is told (1 mark).
- **R3 has no need.** Somebody just liked the idea, and it will cost money (1 mark). Remove it, or find the need behind it (1 mark).
- **The last need has no requirement**, so nobody is building it (1 mark). Write one, such as: "The system shall send a text message to any parent who asks, when the bus is 10 minutes away" (1 mark).

**Revise:** [[systems-engineering/05-requirements|Requirements]].

</details>

## Question 4

### (a) Who talks to whom?
<!-- q: sketch id="555dc8bb" marks="8" -->

A tank fills itself. It has a **sensor**, a **controller**, a **pump** and a **phone app**. The sensor tells the controller the water level. The controller tells the pump to start or stop, and the pump tells the controller whether it's running. The controller sends the level to the app, and the app can tell the controller to start by hand. Draw the N² diagram, in which the one in the row sends and the one in the column receives. Then say why this diagram finds mistakes that an ordinary drawing hides. (8 marks)

<details><summary>Solution</summary>

![A 4 by 4 grid with sensor, controller, pump and app on the diagonal. Filled cells: sensor to controller, level; controller to pump, start or stop; controller to app, level; pump to controller, running; app to controller, start by hand](../../systems-engineering/images/ssg152-m2-n2.svg)

The four names on the diagonal earn (2 marks). Each correct cell earns one mark, for five cells (5 marks).

It has a box for **every possible pair**, so you must think about each one, even the ones nobody remembered to draw (1 mark). Here the sensor and the app have an empty box, so ask: is that on purpose?

**What to check in your drawing:**

- The controller's row has two filled cells, and its column has three.
- Nothing is filled between the sensor and the pump.

**Revise:** [[systems-engineering/07-architecture-and-interfaces|Architecture and Interfaces]].

</details>

### (b) Clean hands
<!-- q: open id="a93cb0a0" marks="7" -->

A primary school needs a place for washing hands. (i) Write three things that it must **do**, without naming any part. (ii) For each one, name two different parts that could do it. (iii) Why is it better to do (i) before (ii)? (7 marks)

<details><summary>Solution</summary>

**(i) and (ii)** One mark for each function (3 marks), and one mark for each pair of parts (3 marks). For example:

| Function | Parts that could do it |
|---|---|
| Hold clean water | a tank on a stand, or a bucket with a tap |
| Let out a little water at a time | a push tap, or a foot pedal |
| Take the dirty water away | a pipe to a drain, or a pit filled with stones |

**(iii)** If you name a part first, you have **already chosen**, and you never see the other ways (1 mark).

**Revise:** [[systems-engineering/07-architecture-and-interfaces|Architecture and Interfaces]].

</details>

## Question 5

### (a) The twin
<!-- q: open id="6c161a3f" marks="6" -->

(i) A wind company keeps a computer copy of each of its real windmills. Live data from the windmill feeds the copy, and the copy helps to decide what the windmill does. What is this copy called? (ii) How does it differ from an ordinary computer model of a windmill? (iii) Give one good use, and one danger. (6 marks)

<details><summary>Solution</summary>

**(i)** A **digital twin** (1 mark).

**(ii)** An ordinary model shows the **design**, so it stands for any windmill of that kind (1 mark). A twin stands for **one real windmill**, and keeps changing with that windmill's live data (2 marks).

**(iii)** Use: it can warn you that a part is wearing out before it breaks (1 mark). Danger: if the copy stops matching the real thing, it is **sure of itself and wrong**, which is worse than having no copy (1 mark).

**Revise:** [[systems-engineering/10-mbse-and-modelling|MBSE and Modelling]].

</details>

### (b) Where does the answer flip?
<!-- q: open id="b4f9330b" marks="9" -->

A clinic must choose its power. The scores are out of 10:

| | Low cost | Quiet |
|---|---|---|
| Generator | 8 | 5 |
| Solar | 4 | 9 |

Let the weight of low cost be $w$. Then the weight of quiet is $1 - w$. (i) Which one wins when $w = 0.3$? (ii) For which $w$ do the two score the same? (iii) How would you explain this to the head of the clinic, in one or two sentences? (9 marks)

<details><summary>Solution</summary>

**(i)** The weights are 0.3 and 0.7.

- Generator: $0.3 \times 8 + 0.7 \times 5 = 2.4 + 3.5 = \mathbf{5.9}$ (1 mark)
- Solar: $0.3 \times 4 + 0.7 \times 9 = 1.2 + 6.3 = \mathbf{7.5}$ (1 mark)

**Solar** wins (1 mark).

**(ii)** Write each score with $w$ in it:

- Generator: $8w + 5(1 - w) = 5 + 3w$ (1 mark)
- Solar: $4w + 9(1 - w) = 9 - 5w$ (1 mark)

$$\begin{aligned}
5 + 3w &= 9 - 5w &&\text{add } 5w \text{ to both sides} \\
5 + 8w &= 9 &&\text{subtract 5 from both sides} \\
8w &= 4 &&\text{divide both sides by 8} \\
w &= \mathbf{0.5}
\end{aligned}$$

This earns (2 marks).

![Two straight lines against the weight of cost. Solar falls from 9 to 4 and the generator rises from 5 to 8. They cross at 0.5](../../systems-engineering/images/ssg152-m2-flip.svg)

**(iii)** "If low cost matters **more than half** of the decision, buy the generator. If quiet matters more, buy solar" (2 marks). That is something the head of the clinic can really decide.

**Revise:** [[systems-engineering/08-trade-studies|Trade Studies]].

</details>

## Question 6

### (a) How the lights go out
<!-- q: sketch id="7c7d7ac8" marks="5" -->

A clinic goes dark only if the public supply fails **and** its generator fails too. The generator fails if there is no fuel **or** if it won't start. On any night, the chance that the public supply fails is 0.20, the chance of no fuel is 0.10, and the chance that it won't start is 0.05. They don't depend on each other. (i) Draw the fault tree. (ii) Find the chance that the clinic goes dark. (5 marks)

<details><summary>Solution</summary>

**(i)**

![A fault tree. At the top: the clinic goes dark, through an AND gate, from "public supply fails" and "generator fails". The generator fails through an OR gate, from "no fuel" and "won't start"](../../systems-engineering/images/ssg152-m2-fault.svg)

The top event, with an AND below it, earns (1 mark). The generator, with an OR below it, earns (1 mark).

**(ii)** The generator is fine only if it has fuel **and** it starts: $0.90 \times 0.95 = 0.855$. So the chance that it fails is $1 - 0.855 = \mathbf{0.145}$ (2 marks). Both must fail for the lights to go out:

$$0.20 \times 0.145 = \mathbf{0.029}$$

This earns (1 mark). That is about 3 nights in 100.

**What to check in your drawing:**

- The disaster is at the top, and its causes are below.
- AND joins the two supplies. OR joins the two troubles of the generator.

**Revise:** [[systems-engineering/11-risk-and-failure-analysis|Risk and Failure Analysis]], [[systems-engineering/14-specialty-engineering|Specialty Engineering]].

</details>

### (b) Results day
<!-- q: open id="fb546583" marks="5" -->

A university releases its results online, and 54,000 students look in the first 30 minutes. In the worst minute, they come 4 times faster than the average. One computer can answer 25 students each second. (i) How many computers are needed, with one spare? (ii) Why is planning for the average a mistake? (5 marks)

<details><summary>Solution</summary>

**(i)** 30 minutes is 1800 seconds.

$$\begin{aligned}
\text{average} &= \frac{\text{students}}{\text{seconds}} &&\text{put the values in} \\
&= \frac{54\,000}{1800} &&\text{divide} \\
&= \mathbf{30} \text{ each second}
\end{aligned}$$

This earns (1 mark). The worst minute is $4 \times 30 = \mathbf{120}$ each second (1 mark). Then $\dfrac{120}{25} = 4.8$, so round up to 5 (1 mark). With one spare, that is **6 computers** (1 mark).

**(ii)** The average would give only 2 computers. They would stop **in the worst minute**, which is just when everybody is there (1 mark).

**Revise:** [[systems-engineering/13-software-systems-engineering|Software Systems Engineering]].

</details>

### (c) Ready when you need it
<!-- q: open id="2a2c65d7" marks="5" -->

A school-bus tracker runs for 290 hours, on average, before it fails, and then takes 10 hours to repair. (i) Find its availability. (ii) The driver now carries a spare, and a repair takes 3 hours. Find it again. (iii) Did the tracker become more reliable? (5 marks)

<details><summary>Solution</summary>

**(i)**

$$\begin{aligned}
A &= \frac{\text{MTBF}}{\text{MTBF} + \text{MTTR}} &&\text{put the values in} \\
&= \frac{290}{290 + 10} &&\text{add, then divide} \\
&= \mathbf{0.967}
\end{aligned}$$

This earns (2 marks).

**(ii)** $A = \dfrac{290}{290 + 3} = \dfrac{290}{293} = \mathbf{0.990}$ (2 marks).

**(iii)** **No.** It fails just as often as before. It is only repaired faster, so it is **ready** more of the time (1 mark).

**Revise:** [[systems-engineering/14-specialty-engineering|Specialty Engineering]].

</details>

## About this mock exam

We hold no past paper for LAG-SSG 152, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. Between them, its six questions touch every topic in the course content. The people, places and prices are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/lag_ssg152_mocks.py`.
