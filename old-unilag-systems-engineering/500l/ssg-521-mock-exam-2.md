---
id: 5d9b4453-b2bd-4391-af32-b390dbe537d5
kind: exam
minutes: 120
choose: 4
---

# SSG 521 Mock Exam 2

This one follows a bus shelter for a campus, a solar street-light job and a clinic. It covers the project environment, the triple constraint, the critical path, risk, project scoring, cost estimates with PERT, MS Project, and leading a team. Sit it closed book, on paper, in one go. You need a simple calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Inside or outside?
<!-- q: open id="024cccff" marks="6" -->

A company is building a bus shelter on campus. Say whether each of these is part of its internal or its external environment: (i) a rise in the price of steel, (ii) its own welders, (iii) a week of rain, (iv) the company's safety policy, (v) the university's building rules, (vi) the templates it used for the last shelter. State the one question that sorts them. (6 marks)

<details><summary>Solution</summary>

Ask: **can the company change this by deciding to?** Yes means internal, and no means external.

1. (i) Price of steel: **external** (1 mark).
2. (ii) Its welders: **internal** (1 mark).
3. (iii) Rain: **external** (1 mark).
4. (iv) Its safety policy: **internal** (1 mark).
5. (v) The university's rules: **external** (1 mark).
6. (vi) Its templates: **internal** (1 mark).

**Revise:** [[planning-and-scheduling/02-the-project-environment|The Project Environment]].

</details>

### (b) The owner wants more seats
<!-- q: open id="4576cb36" marks="6" -->

The shelter was agreed as 8 seats, 10 days and ₦900,000. On day 3 the university asks for 14 seats. Explain the triple constraint with a labelled drawing, then give the project manager two honest choices. (6 marks)

<details><summary>Solution</summary>

![The triple constraint as a triangle. Scope, time and cost are the three sides, and quality is in the middle](../../planning-and-scheduling/images/ssg521-m2-triangle.svg)

**What to check in your drawing** (2 marks): scope, time and cost on the three sides, and quality in the middle.

> **The triple constraint says that scope, time and cost are tied together, so changing one forces a change in at least one of the others.**

That earns (2 marks). More seats means the **scope** grew. So:

1. **Keep 10 days**, and pay for more workers and steel. Cost goes up (1 mark).
2. **Keep the workers**, and take more days. Time goes up, and the extra steel must still be paid for (1 mark).

If nobody agrees to either one, the quality will quietly drop.

**Revise:** [[planning-and-scheduling/03-the-triple-constraint|The Triple Constraint]].

</details>

### (c) Two reserves
<!-- q: open id="1707519a" marks="3" -->

What is the difference between a contingency reserve and a management reserve? Give one example of each for the shelter. (3 marks)

<details><summary>Solution</summary>

- **Contingency reserve:** for risks you have already listed. It is inside the baseline, and the project manager can use it. Example: money for two days of rain (1 mark).
- **Management reserve:** for surprises nobody listed. It is outside the baseline, and senior management must release it. Example: the diggers hit an old cable that is on no drawing (1 mark).

The key words "known risks" and "unknown risks" earn (1 mark).

**Revise:** [[planning-and-scheduling/07-rolling-wave-planning-and-reserves|Rolling Wave Planning and Reserves]].

</details>

## Question 2

A campus wants solar street lights. The activities are:

| Activity | After | Days |
| --- | --- | --- |
| A: mark the points | - | 2 |
| B: dig the holes | A | 5 |
| C: order the lamps | A | 8 |
| D: set the poles | B | 4 |
| E: fix the lamps | C, D | 3 |
| F: tidy the site | D | 2 |

### (a) Forward pass, backward pass and float
<!-- q: open id="37547177" marks="10" -->

Find the earliest start (ES), earliest finish (EF), latest start (LS), latest finish (LF) and total float of every activity. Give the project duration and the critical path. (10 marks)

<details><summary>Solution</summary>

**Forward pass.** Each activity starts when the last one before it finishes. $EF = ES + \text{days}$.

**Backward pass.** Start from the end, day 14. Each activity must finish before the earliest LS after it. $LS = LF - \text{days}$.

**Float** $= LS - ES$.

| Activity | Days | ES | EF | LS | LF | Float |
| --- | --- | --- | --- | --- | --- | --- |
| A | 2 | 0 | 2 | 0 | 2 | **0** |
| B | 5 | 2 | 7 | 2 | 7 | **0** |
| C | 8 | 2 | 10 | 3 | 11 | 1 |
| D | 4 | 7 | 11 | 7 | 11 | **0** |
| E | 3 | 11 | 14 | 11 | 14 | **0** |
| F | 2 | 11 | 13 | 12 | 14 | 1 |

- ES and EF columns (3 marks).
- LS and LF columns (3 marks).
- Floats (2 marks).

Two places to be careful. E waits for the **later** of C (10) and D (11), so it starts at 11. D must finish before the **earlier** LS of E (11) and F (12), so its LF is 11.

The project takes **14 days**, and the critical path is **A-B-D-E** (2 marks).

**Revise:** [[planning-and-scheduling/14-critical-path-method-1|Critical Path Method 1]], [[planning-and-scheduling/15-critical-path-method-2|Critical Path Method 2]].

</details>

### (b) The bar chart
<!-- q: sketch id="dccf94b2" marks="5" -->

Draw a bar chart (Gantt chart) of this plan, with every activity at its earliest start. The runs are A: days 0 to 2, B: 2 to 7, C: 2 to 10, D: 7 to 11, E: 11 to 14, F: 11 to 13. The critical path is A-B-D-E. C and F have 1 day of float each. (5 marks)

<details><summary>Solution</summary>

![A Gantt chart. A runs from day 0 to 2, B from 2 to 7, C from 2 to 10, D from 7 to 11, E from 11 to 14 and F from 11 to 13. A, B, D and E are red because they are critical, and C and F have one day of float](../../planning-and-scheduling/images/ssg521-m2-gantt.svg)

**What to check in your drawing:**

- Days run across, and there is one row for each activity (1 mark).
- All six bars start and end on the right days (2 marks).
- A, B, D and E are marked as critical (1 mark).
- C and F show 1 day of float after the bar (1 mark).

**Revise:** [[planning-and-scheduling/15-critical-path-method-2|Critical Path Method 2]].

</details>

## Question 3

### (a) Which risk first?
<!-- q: open id="5d2f1e51" marks="6" -->

A team lists three ways that a clinic's solar power could fail. Each is scored from 1 to 10 for severity (S), occurrence (O) and detection (D), where a high D means it is **hard** to notice.

| Failure | S | O | D |
| --- | --- | --- | --- |
| Battery slowly loses strength | 8 | 5 | 7 |
| Panel gets dusty | 3 | 9 | 2 |
| Cable is stolen | 9 | 4 | 1 |

Find the risk priority number (RPN) of each, and put them in order. (6 marks)

<details><summary>Solution</summary>

**What we know:** the table. **What we want:** three RPNs $= ?$

$$\begin{aligned}
\text{Battery} &= S \times O \times D &&\text{put the values in} \\
\text{Battery} &= 8 \times 5 \times 7 &&\text{multiply 8 by 5} \\
\text{Battery} &= 40 \times 7 &&\text{multiply} \\
\text{Battery} &= \mathbf{280}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\text{Panel} &= S \times O \times D &&\text{put the values in} \\
\text{Panel} &= 3 \times 9 \times 2 &&\text{multiply 3 by 9} \\
\text{Panel} &= 27 \times 2 &&\text{multiply} \\
\text{Panel} &= \mathbf{54}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\text{Cable} &= S \times O \times D &&\text{put the values in} \\
\text{Cable} &= 9 \times 4 \times 1 &&\text{multiply 9 by 4} \\
\text{Cable} &= 36 \times 1 &&\text{multiply} \\
\text{Cable} &= \mathbf{36}
\end{aligned}$$

This earns (1 mark).

The order is **battery, panel, cable** (1 mark).

But look at the cable. It has the worst severity, and it comes last only because everybody notices it at once. RPN helps you to sort. It doesn't replace thinking (2 marks).

**Revise:** [[systems-engineering/11-risk-and-failure-analysis|Risk and Failure Analysis]].

</details>

### (b) Four answers to a risk
<!-- q: open id="ca9e4bbb" marks="4" -->

A clinic is worried about theft of its solar panels. Give the four responses to a risk, with one example of each for this worry. (4 marks)

<details><summary>Solution</summary>

1. **Avoid**: change the plan so it can't happen. Buy power from the grid, with no panels (1 mark).
2. **Mitigate**: make it less likely, or less painful. Fix the panels on the roof with special bolts (1 mark).
3. **Transfer**: let someone else carry it. Buy insurance (1 mark).
4. **Accept**: decide to live with it, and write that down (1 mark).

**Revise:** [[systems-engineering/11-risk-and-failure-analysis|Risk and Failure Analysis]].

</details>

### (c) A small fault tree
<!-- q: open id="6ef88d82" marks="5" -->

The clinic loses all power only if the solar system **and** the generator fail. The generator fails if it has no fuel **or** if it does not start. Draw the fault tree. Then say which gate shows a backup, and name one event that could defeat both sources at once. (5 marks)

<details><summary>Solution</summary>

![A fault tree. No power at all needs solar fails AND generator fails. Generator fails needs no fuel OR does not start](../../planning-and-scheduling/images/ssg521-m2-fault-tree.svg)

**What to check in your drawing** (3 marks): "no power" at the top, an AND gate under it, and an OR gate under "generator fails".

The **AND** gate shows the backup, because both must fail (1 mark). A flood in the room that holds the battery **and** the generator would defeat both. This is a **common cause** (1 mark).

**Revise:** [[systems-engineering/11-risk-and-failure-analysis|Risk and Failure Analysis]].

</details>

## Question 4

### (a) Which two contracts?
<!-- q: open id="1a1bcefe" marks="8" -->

A company can take only two of these contracts. It uses $\text{Score} = \dfrac{P + 2 \times \text{Payoff}}{\text{Cost}}$, where $P$ is the probability of success, and payoff and cost are in millions of naira.

| Contract | $P$ | Payoff | Cost |
| --- | --- | --- | --- |
| Market | 0.7 | 9 | 5 |
| Clinic | 0.9 | 6 | 3 |
| Bridge | 0.4 | 20 | 10 |
| Library | 0.8 | 7 | 4 |

Score all four, rank them, and pick two. (8 marks)

<details><summary>Solution</summary>

**What we know:** the table. **What we want:** four scores $= ?$

$$\begin{aligned}
\text{Market} &= \frac{P + 2 \times \text{Payoff}}{\text{Cost}} &&\text{put the values in} \\
\text{Market} &= \frac{0.7 + 2 \times 9}{5} &&\text{multiply 2 by 9} \\
\text{Market} &= \frac{0.7 + 18}{5} &&\text{add on top} \\
\text{Market} &= \frac{18.7}{5} &&\text{divide} \\
\text{Market} &= \mathbf{3.74}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\text{Clinic} &= \frac{P + 2 \times \text{Payoff}}{\text{Cost}} &&\text{put the values in} \\
\text{Clinic} &= \frac{0.9 + 2 \times 6}{3} &&\text{multiply 2 by 6} \\
\text{Clinic} &= \frac{0.9 + 12}{3} &&\text{add on top} \\
\text{Clinic} &= \frac{12.9}{3} &&\text{divide} \\
\text{Clinic} &= \mathbf{4.3}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\text{Bridge} &= \frac{P + 2 \times \text{Payoff}}{\text{Cost}} &&\text{put the values in} \\
\text{Bridge} &= \frac{0.4 + 2 \times 20}{10} &&\text{multiply 2 by 20} \\
\text{Bridge} &= \frac{0.4 + 40}{10} &&\text{add on top} \\
\text{Bridge} &= \frac{40.4}{10} &&\text{divide} \\
\text{Bridge} &= \mathbf{4.04}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\text{Library} &= \frac{P + 2 \times \text{Payoff}}{\text{Cost}} &&\text{put the values in} \\
\text{Library} &= \frac{0.8 + 2 \times 7}{4} &&\text{multiply 2 by 7} \\
\text{Library} &= \frac{0.8 + 14}{4} &&\text{add on top} \\
\text{Library} &= \frac{14.8}{4} &&\text{divide} \\
\text{Library} &= \mathbf{3.7}
\end{aligned}$$

This earns (1 mark).

Ranked: Clinic 4.30, Bridge 4.04, Market 3.74, Library 3.70 (2 marks). By the score, pick **Clinic and Bridge** (2 marks).

**Revise:** [[planning-and-scheduling/34-project-scoring-models|Project Scoring Models]].

</details>

### (b) Think like the manager
<!-- q: open id="fc30b5f1" marks="4" -->

A scoring model, $\text{Score} = \dfrac{P + 2 \times \text{Payoff}}{\text{Cost}}$, puts a bridge second out of four contracts. The bridge has only a 40% chance of success, and costs ₦10 million. As the manager, give two reasons to be careful before you accept it. (4 marks)

<details><summary>Solution</summary>

1. **The formula hardly looks at the chance.** $P$ is at most 1, but the payoff is doubled. So a 40% chance costs the bridge almost nothing in the score (2 marks).
2. **All the money is in one place.** ₦10 million on a job that fails more often than it succeeds could sink a small company. Two safer jobs may be better (2 marks).

Another good reason, such as "the next score is very close, and the estimates are not that exact", also earns 2.

**Revise:** [[planning-and-scheduling/34-project-scoring-models|Project Scoring Models]].

</details>

### (c) Does it fit the plan?
<!-- q: open id="75ab6e72" marks="3" -->

A profitable contract can still be the wrong one. Explain, using the word **portfolio**. (3 marks)

<details><summary>Solution</summary>

A **portfolio** is all the projects and operations that an organisation manages together to reach its goals (1 mark). A project must help those goals (1 mark). If the company wants to be known for clean energy, a contract to supply diesel generators pays, but it pulls the workers and the name the other way (1 mark).

**Revise:** [[planning-and-scheduling/02-the-project-environment|The Project Environment]].

</details>

## Question 5

The costs of three jobs at a clinic are uncertain. The estimates are in thousands of naira.

| Job | Lowest $a$ | Most likely $m$ | Highest $b$ |
| --- | --- | --- | --- |
| Roof | 200 | 260 | 380 |
| Wiring | 90 | 120 | 150 |
| Paint | 40 | 50 | 60 |

### (a) The expected total
<!-- q: open id="c10f7bc1" marks="7" -->

Find the expected cost of each job, and of the three jobs together. (7 marks)

<details><summary>Solution</summary>

**What we know:** the table. **What we want:** three expected costs $= ?$, total $= ?$

$$\begin{aligned}
\text{Roof} &= \frac{a + 4m + b}{6} &&\text{put the values in} \\
\text{Roof} &= \frac{200 + 4 \times 260 + 380}{6} &&\text{multiply 4 by 260} \\
\text{Roof} &= \frac{200 + 1040 + 380}{6} &&\text{add 1040 on top} \\
\text{Roof} &= \frac{1240 + 380}{6} &&\text{add on top} \\
\text{Roof} &= \frac{1620}{6} &&\text{divide} \\
\text{Roof} &= \mathbf{270 \text{ thousand naira}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\text{Wiring} &= \frac{a + 4m + b}{6} &&\text{put the values in} \\
\text{Wiring} &= \frac{90 + 4 \times 120 + 150}{6} &&\text{multiply 4 by 120} \\
\text{Wiring} &= \frac{90 + 480 + 150}{6} &&\text{add 480 on top} \\
\text{Wiring} &= \frac{570 + 150}{6} &&\text{add on top} \\
\text{Wiring} &= \frac{720}{6} &&\text{divide} \\
\text{Wiring} &= \mathbf{120 \text{ thousand naira}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\text{Paint} &= \frac{a + 4m + b}{6} &&\text{put the values in} \\
\text{Paint} &= \frac{40 + 4 \times 50 + 60}{6} &&\text{multiply 4 by 50} \\
\text{Paint} &= \frac{40 + 200 + 60}{6} &&\text{add 200 on top} \\
\text{Paint} &= \frac{240 + 60}{6} &&\text{add on top} \\
\text{Paint} &= \frac{300}{6} &&\text{divide} \\
\text{Paint} &= \mathbf{50 \text{ thousand naira}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\text{Total} &= \text{roof} + \text{wiring} + \text{paint} &&\text{put the values in} \\
\text{Total} &= 270 + 120 + 50 &&\text{add 120} \\
\text{Total} &= 390 + 50 &&\text{add} \\
\text{Total} &= \mathbf{440 \text{ thousand naira}}
\end{aligned}$$

This earns (1 mark).

**Revise:** [[planning-and-scheduling/22-pert-4|PERT 4]].

</details>

### (b) Will ₦480,000 be enough?
<!-- q: open id="baddbde7" marks="8" -->

Find the standard deviation of the total. Then find the chance that the three jobs cost ₦480,000 or less. Use $\Phi(1.26) = 0.8962$. (8 marks)

<details><summary>Solution</summary>

**What we know:** expected total $= 440$ thousand naira, budget $= 480$ thousand naira. **What we want:** $\sigma = ?$, $Z = ?$, $P = ?$

Costs have no critical path. **Every** job costs money, so add every variance.

$$\begin{aligned}
V_\text{roof} &= \left(\frac{b - a}{6}\right)^2 &&\text{put the values in} \\
V_\text{roof} &= \left(\frac{380 - 200}{6}\right)^2 &&\text{subtract on top} \\
V_\text{roof} &= \left(\frac{180}{6}\right)^{2} &&\text{divide} \\
V_\text{roof} &= 30^{2} &&\text{square 30} \\
V_\text{roof} &= \mathbf{900}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
V_\text{wiring} &= \left(\frac{b - a}{6}\right)^2 &&\text{put the values in} \\
V_\text{wiring} &= \left(\frac{150 - 90}{6}\right)^2 &&\text{subtract on top} \\
V_\text{wiring} &= \left(\frac{60}{6}\right)^{2} &&\text{divide} \\
V_\text{wiring} &= 10^{2} &&\text{square 10} \\
V_\text{wiring} &= \mathbf{100}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
V_\text{paint} &= \left(\frac{b - a}{6}\right)^2 &&\text{put the values in} \\
V_\text{paint} &= \left(\frac{60 - 40}{6}\right)^2 &&\text{subtract on top} \\
V_\text{paint} &= \left(\frac{20}{6}\right)^{2} &&\text{divide} \\
V_\text{paint} &= 3.33333^{2} &&\text{square 3.33333} \\
V_\text{paint} &\approx \mathbf{11.1}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\sigma &= \sqrt{V_\text{roof} + V_\text{wiring} + V_\text{paint}} &&\text{put the values in} \\
\sigma &= \sqrt{900 + 100 + 11.1} &&\text{add 100 under the root} \\
\sigma &= \sqrt{1000 + 11.1} &&\text{add under the root} \\
\sigma &= \sqrt{1011.1} &&\text{take the square root} \\
\sigma &\approx \mathbf{31.8 \text{ thousand naira}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
Z &= \frac{\text{budget} - \text{expected}}{\sigma} &&\text{put the values in} \\
Z &= \frac{480 - 440}{31.8} &&\text{subtract on top} \\
Z &= \frac{40}{31.8} &&\text{divide} \\
Z &\approx \mathbf{1.26}
\end{aligned}$$

This earns (2 marks).

From the table, $P = \Phi(1.26) = \mathbf{0.8962}$, about 90% (1 mark).

**Revise:** [[planning-and-scheduling/22-pert-4|PERT 4]].

</details>

## Question 6

### (a) Strangers on Monday
<!-- q: open id="f431f922" marks="6" -->

Six people who have never met will build a clinic's waiting room. Name the four stages a new team goes through, in order. Say what happens in each one, and one thing the project manager should do in the second. (6 marks)

<details><summary>Solution</summary>

1. **Forming**: people meet, get their roles, and watch one another (1 mark).
2. **Storming**: arguments come out over who does what, and how (1 mark).
3. **Norming**: they agree on how to work together (1 mark).
4. **Performing**: the work flows with little supervision (1 mark).

In **storming**, the manager should bring the argument into the open and make the roles clear, for example by writing down who owns each job (2 marks).

**Revise:** [[planning-and-scheduling/41-managing-project-teams|Managing Project Teams]].

</details>

### (b) One name for each decision
<!-- q: open id="423dcb21" marks="5" -->

What do the letters R, A, C and I mean in a RACI table? The clinic's owner must approve the paint colour. The project manager prepares the samples, the nurses are asked what they think, and the visitors are told later. Give each of them a letter. (5 marks)

<details><summary>Solution</summary>

- **R, responsible**: does the work. The project manager (1 mark).
- **A, accountable**: has the final say. The owner (1 mark).
- **C, consulted**: asked before the decision. The nurses (1 mark).
- **I, informed**: told after it. The visitors (1 mark).

Each decision has exactly **one A**, or nobody knows who decides (1 mark).

**Revise:** [[planning-and-scheduling/40-leadership-and-project-management|Leadership and Project Management]].

</details>

### (c) A plan in MS Project
<!-- q: open id="69479be9" marks="4" -->

A student types five tasks into MS Project, one under the other. All five bars start on the same day. (i) What was left out? (ii) What is a baseline, and when should it be saved? (4 marks)

<details><summary>Solution</summary>

**(i)** The **links** between the tasks. The order of the rows means nothing to the program. Only a link, such as "B starts after A finishes", makes a task wait (2 marks).

**(ii)** A **baseline** is a saved copy of the plan that is not changed any more, so that later progress can be compared with it (1 mark). Save it when the plan is approved, **before** the work starts (1 mark).

**Revise:** [[planning-and-scheduling/37-ms-project|MS Project]].

</details>

## About this mock exam

We hold no past paper for SSG 521, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three SSG 521 mocks together touch every topic on the course page. Every number is checked, and every picture drawn, by `scripts/diagrams/ssg521_mocks.py`.
