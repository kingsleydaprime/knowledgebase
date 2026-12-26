---
id: d4737cde-cca6-49eb-ad70-ca2719ece13e
kind: exam
minutes: 120
choose: 4
---

# BUS 430 Mock Exam 1

One project runs through most of this paper: a maternity clinic for a small town. It covers what a project is, stakeholders, the critical path, risk, linear programming, earned value, work breakdown, community relations and human factors. Sit it closed book, on paper, in one go. You need a simple calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Which one is a project?
<!-- q: open id="edfdbfe5" marks="5" -->

A town builds one maternity clinic. When it opens, the nurses see mothers there every morning. Define a project, say which of the two jobs is a project, and give two reasons for each answer. (5 marks)

<details><summary>Solution</summary>

> **A project is a temporary effort to create a unique product, service or result.**

The definition earns (1 mark).

**Building the clinic is a project** (2 marks, 1 for each reason):

1. It is **temporary**. It ends on the day the clinic is handed over.
2. It is **unique**. This clinic, on this land, is built once.

**Seeing mothers every morning is an operation** (2 marks, 1 for each reason):

1. It is **ongoing**. Nobody has set a last day.
2. It is **repeated**. Tomorrow's work is like today's.

**Revise:** [[planning-and-scheduling/01-what-a-project-is|What a Project Is]].

</details>

### (b) Who gets how much attention?
<!-- q: sketch id="3892afdb" marks="6" -->

The clinic has these four stakeholders: the state health ministry, which must approve it and follows it every week; the electricity company, which can delay it but hardly thinks about it; the mothers of the town, who care a lot but can't stop it; and a shop two streets away. Draw a power-interest grid, place the four in it, and say how to treat each one. (6 marks)

<details><summary>Solution</summary>

![A power-interest grid for the clinic. The ministry has high power and high interest, the electricity company high power and low interest, the mothers low power and high interest, and the far shop low power and low interest](../../planning-and-scheduling/images/bus430-m1-grid.svg)

**What to check in your drawing** (2 marks): power goes up, interest goes across, and there are four boxes with one stakeholder in each.

1. **Health ministry**, high power and high interest: **manage closely**. Show it the design, and let it take part in decisions (1 mark).
2. **Electricity company**, high power and low interest: **keep satisfied**. Send the forms early and correctly (1 mark).
3. **Mothers**, low power and high interest: **keep informed**, and listen to them (1 mark).
4. **The far shop**, low power and low interest: **monitor** it. Check now and then that nothing has changed (1 mark).

**Revise:** [[engineering-design-and-prototyping/05-stakeholder-analysis|Stakeholder Analysis]].

</details>

### (c) RACI for one decision
<!-- q: open id="20b428e8" marks="4" -->

The clinic may get a bigger waiting room. The sponsor has the final say. The project manager prices the options. The senior nurse is asked before the decision, and the neighbours are told after it. Give each of the four a RACI letter, with its meaning. (4 marks)

<details><summary>Solution</summary>

1. **Sponsor: A, accountable.** Owns the final say. There is exactly one A (1 mark).
2. **Project manager: R, responsible.** Does the work of getting the decision ready (1 mark).
3. **Senior nurse: C, consulted.** Is asked before the decision (1 mark).
4. **Neighbours: I, informed.** Are told after the decision (1 mark).

**Revise:** [[planning-and-scheduling/40-leadership-and-project-management|Leadership and Project Management]].

</details>

## Question 2

The clinic job has six activities.

| Activity | After | Days |
| --- | --- | --- |
| A: clear the land | - | 3 |
| B: lay the foundation | A | 5 |
| C: order the doors and beds | A | 10 |
| D: build the walls and roof | B | 8 |
| E: fit the doors and beds | C, D | 4 |
| F: paint and clean | E | 2 |

### (a) The critical path
<!-- q: open id="15269fee" marks="9" -->

Draw the network (activity on node). Find ES, EF, LS, LF and the total float of each activity, the project duration and the critical path. (9 marks)

<details><summary>Solution</summary>

**What we know:** the days and the order. **What we want:** duration $= ?$, critical path $= ?$, floats $= ?$

![The clinic network. A, 3 days, leads to B, 5, and C, 10. B leads to D, 8. C and D lead to E, 4, then F, 2. The critical path A, B, D, E, F is red](../../planning-and-scheduling/images/bus430-m1-network.svg)

**What to check in your drawing** (2 marks): B and C both follow A, and E waits for **both** C and D.

**Forward:** a start waits for the latest activity before it. For E:

$$\begin{aligned}
ES_E &= \text{larger of } EF_C \text{ and } EF_D &&\text{put the values in} \\
ES_E &= \text{larger of } 13 \text{ and } 16 &&\text{take the larger} \\
ES_E &= \mathbf{16}
\end{aligned}$$

**Backward:** a finish must be ready for the earliest start after it. For A:

$$\begin{aligned}
LF_A &= \text{smaller of } LS_B \text{ and } LS_C &&\text{put the values in} \\
LF_A &= \text{smaller of } 3 \text{ and } 6 &&\text{take the smaller} \\
LF_A &= \mathbf{3}
\end{aligned}$$

| Activity | Days | ES | EF | LS | LF | Total float |
| --- | --- | --- | --- | --- | --- | --- |
| A | 3 | 0 | 3 | 0 | 3 | **0** |
| B | 5 | 3 | 8 | 3 | 8 | **0** |
| C | 10 | 3 | 13 | 6 | 16 | 3 |
| D | 8 | 8 | 16 | 8 | 16 | **0** |
| E | 4 | 16 | 20 | 16 | 20 | **0** |
| F | 2 | 20 | 22 | 20 | 22 | **0** |

The ES and EF columns earn (2 marks), and the LS and LF columns (2 marks). The floats come from this formula, here for C:

$$\begin{aligned}
\text{Float of C} &= LS - ES &&\text{put the values in} \\
\text{Float of C} &= 6 - 3 &&\text{subtract} \\
\text{Float of C} &= \mathbf{3 \text{ days}}
\end{aligned}$$

The floats earn (1 mark).

$$\begin{aligned}
\text{Duration} &= t_A + t_B + t_D + t_E + t_F &&\text{put the values in} \\
\text{Duration} &= 3 + 5 + 8 + 4 + 2 &&\text{add 5} \\
\text{Duration} &= 8 + 8 + 4 + 2 &&\text{add 8} \\
\text{Duration} &= 16 + 4 + 2 &&\text{add 4} \\
\text{Duration} &= 20 + 2 &&\text{add} \\
\text{Duration} &= \mathbf{22 \text{ days}}
\end{aligned}$$

The critical path is **A-B-D-E-F**, where the float is zero, and the job takes **22 days** (2 marks).

**Revise:** [[planning-and-scheduling/14-critical-path-method-1|Critical Path Method 1]], [[planning-and-scheduling/15-critical-path-method-2|Critical Path Method 2]].

</details>

### (b) The Gantt chart
<!-- q: sketch id="2274847c" marks="4" -->

Activities A, B, C, D, E and F start at the end of days 0, 3, 3, 8, 16 and 20, and take 3, 5, 10, 8, 4 and 2 days. C can finish up to 3 days late without harm. Draw the Gantt chart, and show C's float. (4 marks)

<details><summary>Solution</summary>

![A Gantt chart of the clinic. A runs from 0 to 3, B from 3 to 8, C from 3 to 13 with a dashed float to 16, D from 8 to 16, E from 16 to 20 and F from 20 to 22](../../planning-and-scheduling/images/bus430-m1-gantt.svg)

**What to check in your drawing:**

- Time goes across in days, and there is one row for each activity (1 mark).
- Every bar starts and ends on the right day (2 marks).
- C's float is a dashed part from day 13 to day 16 (1 mark).

**Revise:** [[planning-and-scheduling/35-bar-charts-line-of-balance-and-time-location-charts|Bar Charts, Line of Balance and Time-Location Charts]].

</details>

### (c) The beds come late
<!-- q: open id="1a25c3a8" marks="2" -->

A project lasts 22 days. One activity has a total float of 3 days, and it finishes 5 days late. Nothing else changes. When does the project end? (2 marks)

<details><summary>Solution</summary>

$$\begin{aligned}
\text{Project delay} &= \text{activity delay} - \text{float} &&\text{put the values in} \\
\text{Project delay} &= 5 - 3 &&\text{subtract} \\
\text{Project delay} &= \mathbf{2 \text{ days}}
\end{aligned}$$

**What we wanted:** new end $= ?$ The first 3 days are free, and the last 2 push the project (1 mark). So it ends on day 22 + 2 = **24** (1 mark).

**Revise:** [[planning-and-scheduling/15-critical-path-method-2|Critical Path Method 2]].

</details>

## Question 3

### (a) Risk or uncertainty?
<!-- q: open id="365623fa" marks="4" -->

Define risk and uncertainty. Then say which one each case is: (i) a river that flooded a site in 6 of the last 30 years; (ii) a new kind of roof that nobody has ever built. (4 marks)

<details><summary>Solution</summary>

> **Risk is a situation where the outcome is unknown, but the probability of each outcome is known or can be estimated.**

> **Uncertainty is a situation where the outcome is unknown, and the probabilities are unknown too.**

The two definitions earn (2 marks).

- **(i) Risk** (1 mark). There are records, so the chance is 6 out of 30, or 0.2.
- **(ii) Uncertainty** (1 mark). There are no records to count.

**Revise:** [[engineering-economics/22-risk-and-uncertainty-1|Risk and Uncertainty 1]].

</details>

### (b) Build now, or wait?
<!-- q: open id="9aacd036" marks="7" -->

A contractor can build now, in the rainy season, or wait. Building now gives a profit of ₦5 million if the rain is light (chance 0.6), and a loss of ₦1 million if it is heavy (chance 0.4). Waiting gives ₦2.5 million if prices stay the same (chance 0.9), and ₦1 million if they rise (chance 0.1). Find the expected value of each choice. Which one is better on average, and why might a careful contractor choose the other? (7 marks)

<details><summary>Solution</summary>

**What we know:** each profit $x$ and its chance $p$. **What we want:** $E_\text{now} = ?$, $E_\text{wait} = ?$

$$\begin{aligned}
E_\text{now} &= p_1 x_1 + p_2 x_2 &&\text{put the values in} \\
E_\text{now} &= 0.6 \times 5 + 0.4 \times (-1) &&\text{multiply 0.6 by 5} \\
E_\text{now} &= 3 + 0.4 \times (-1) &&\text{multiply 0.4 by -1} \\
E_\text{now} &= 3 + (-0.4) &&\text{add} \\
E_\text{now} &= \mathbf{2.6 \text{ million naira}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
E_\text{wait} &= p_1 x_1 + p_2 x_2 &&\text{put the values in} \\
E_\text{wait} &= 0.9 \times 2.5 + 0.1 \times 1 &&\text{multiply 0.9 by 2.5} \\
E_\text{wait} &= 2.25 + 0.1 \times 1 &&\text{multiply 0.1 by 1} \\
E_\text{wait} &= 2.25 + 0.1 &&\text{add} \\
E_\text{wait} &= \mathbf{2.35 \text{ million naira}}
\end{aligned}$$

This earns (2 marks).

**On average, building now is better**, by ₦0.25 million (1 mark).

But building now can **lose** ₦1 million, and waiting never loses (1 mark). A risk-averse contractor gives up a little of the average to be safe, and waits (1 mark).

**Revise:** [[engineering-economics/23-risk-and-uncertainty-2|Risk and Uncertainty 2]].

</details>

### (c) Where trouble comes from
<!-- q: open id="ab99bd31" marks="4" -->

Name the category of each risk: (i) the price of cement doubles; (ii) the bank raises its interest rate; (iii) the government bans imported doors; (iv) a flood covers the site. (4 marks)

<details><summary>Solution</summary>

- **(i)** Market risk (1 mark).
- **(ii)** Financial risk (1 mark).
- **(iii)** Regulatory or political risk (1 mark).
- **(iv)** Environmental risk (1 mark).

**Revise:** [[engineering-economics/22-risk-and-uncertainty-1|Risk and Uncertainty 1]].

</details>

## Question 4

A block maker sells two kinds of concrete block, in lots of 100.

| | Cement (bags for each lot) | Work (hours for each lot) | Profit (₦ thousand for each lot) |
| --- | --- | --- | --- |
| Small blocks | 2 | 1 | 3 |
| Big blocks | 3 | 1 | 4 |
| **Available each day** | **24** | **10** | |

### (a) Write the linear program
<!-- q: open id="f5ee3fdd" marks="6" -->

Write the problem as a linear program. Say what each variable means, with its unit. (6 marks)

<details><summary>Solution</summary>

**Variables** (2 marks): $x$ = lots of small blocks made in a day, and $y$ = lots of big blocks made in a day.

**Objective** (1 mark): maximise the profit, in thousands of naira:

$$P = 3x + 4y$$

**Subject to** (3 marks, 1 for each line):

- cement, in bags: $2x + 3y \le 24$
- work, in hours: $x + y \le 10$
- nothing negative: $x \ge 0$ and $y \ge 0$

**Revise:** [[operations-research/02-formulating-linear-programs|Formulating Linear Programs]].

</details>

### (b) Find the best plan
<!-- q: open id="750743c4" marks="6" -->

Maximise $P = 3x + 4y$ (thousand naira), when $2x + 3y \le 24$, $x + y \le 10$, and $x$ and $y$ aren't negative. Draw the region, find its corners and give the best plan. (6 marks)

<details><summary>Solution</summary>

**What we want:** $x = ?$, $y = ?$, $P = ?$

![The region of possible plans, with corners (0, 0), (10, 0), (6, 4) and (0, 8). The best corner is (6, 4)](../../planning-and-scheduling/images/bus430-m1-lp.svg)

**What to check in your drawing** (2 marks): both lines are right, and the region is below both of them.

The two lines cross where both limits are used up. From the second one, $x = 10 - y$. Put that in the first:

$$\begin{aligned}
2x + 3y &= 24 &&\text{put 10 − y in place of x} \\
2(10 - y) + 3y &= 24 &&\text{open the bracket} \\
20 - 2y + 3y &= 24 &&\text{collect the } y \text{ terms} \\
20 + y &= 24 &&\text{subtract 20 from both sides} \\
y &= \mathbf{4}
\end{aligned}$$

$$\begin{aligned}
x &= 10 - y &&\text{put the value in} \\
x &= 10 - 4 &&\text{subtract} \\
x &= \mathbf{6}
\end{aligned}$$

The crossing point earns (2 marks).

| Corner | $3x$ | $4y$ | $P$ |
| --- | --- | --- | --- |
| (0, 0) | 0 | 0 | 0 |
| (10, 0) | 30 | 0 | 30 |
| (6, 4) | 18 | 16 | **34** |
| (0, 8) | 0 | 32 | 32 |

The best plan is **6 lots of small blocks and 4 lots of big ones, for ₦34,000 a day** (2 marks).

**Revise:** [[operations-research/03-the-geometry-of-linear-programs|The Geometry of Linear Programs]].

</details>

### (c) When is it not linear?
<!-- q: open id="7348e183" marks="3" -->

A linear program assumes proportionality, additivity and divisibility. Say what each word means, in one line, for a block maker. (3 marks)

<details><summary>Solution</summary>

1. **Proportionality** (1 mark): 10 lots use ten times the cement of 1 lot, and earn ten times the profit.
2. **Additivity** (1 mark): the cement for both kinds is the cement for the small ones plus the cement for the big ones.
3. **Divisibility** (1 mark): half a lot is allowed.

**Revise:** [[operations-research/02-formulating-linear-programs|Formulating Linear Programs]].

</details>

## Question 5

### (a) Halfway through the clinic
<!-- q: open id="f3ccdff9" marks="7" -->

By today, ₦8 million of the clinic's work was planned. The work really done was budgeted at ₦7.2 million, and ₦7.5 million has been spent. Find SV, CV, SPI and CPI, and say how the project is doing. (7 marks)

<details><summary>Solution</summary>

**What we know:** $PV = 8$, $EV = 7.2$, $AC = 7.5$, all in millions of naira. **What we want:** $SV = ?$, $CV = ?$, $SPI = ?$, $CPI = ?$

$$\begin{aligned}
SV &= EV - PV &&\text{put the values in} \\
SV &= 7.2 - 8 &&\text{subtract} \\
SV &= \mathbf{-0.8 \text{ million naira}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
CV &= EV - AC &&\text{put the values in} \\
CV &= 7.2 - 7.5 &&\text{subtract} \\
CV &= \mathbf{-0.3 \text{ million naira}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
SPI &= \frac{EV}{PV} &&\text{put the values in} \\
SPI &= \frac{7.2}{8} &&\text{divide} \\
SPI &= \mathbf{0.9}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
CPI &= \frac{EV}{AC} &&\text{put the values in} \\
CPI &= \frac{7.2}{7.5} &&\text{divide} \\
CPI &= \mathbf{0.96}
\end{aligned}$$

This earns (1 mark).

SPI is below 1, so the job is **behind schedule**: 90% of the planned work is done (1 mark). CPI is below 1, so it is **over budget**: each naira buys 96 kobo of work (1 mark). Both are small, so a small correction now may be enough (1 mark).

**Revise:** [[planning-and-scheduling/39-earned-value|Earned Value]].

</details>

### (b) Break the clinic down
<!-- q: sketch id="b335198e" marks="5" -->

Draw a work breakdown structure for the clinic, with three levels. Level 2 has the site, the building, the equipment and the handover. Put two work packages under each one. (5 marks)

<details><summary>Solution</summary>

![A work breakdown structure for the clinic. Under it are site, building, equipment and handover, each with two work packages](../../planning-and-scheduling/images/bus430-m1-wbs.svg)

**What to check in your drawing:**

- The whole clinic is one box at the top (1 mark).
- The four parts are on level 2 (1 mark).
- Each part has two packages under it (2 marks).
- The boxes name things that will exist or be finished, and no package is under two parts (1 mark).

Your packages can be different, if they fit under their part.

**Revise:** [[planning-and-scheduling/06-work-breakdown-structure|Work Breakdown Structure]].

</details>

### (c) The 100% rule
<!-- q: open id="d927610b" marks="3" -->

State the 100% rule of a work breakdown structure. What goes wrong when it is broken (i) by leaving something out, and (ii) by putting in something extra? (3 marks)

<details><summary>Solution</summary>

The WBS must hold **100% of the project's scope, and nothing outside it** (1 mark).

- **(i)** The missing piece comes back later as work that nobody planned or priced (1 mark).
- **(ii)** Extra pieces start **scope creep**: the work grows with things that nobody agreed to pay for (1 mark).

**Revise:** [[planning-and-scheduling/06-work-breakdown-structure|Work Breakdown Structure]].

</details>

## Question 6

### (a) More people, more talk
<!-- q: open id="0626fc00" marks="5" -->

The clinic's team grows from 6 people to 10. How many new lines of communication does that make? (5 marks)

<details><summary>Solution</summary>

**What we know:** $n = 6$, then $n = 10$. **What we want:** new lines $= ?$

$$\begin{aligned}
L &= \frac{n \times (n - 1)}{2} &&\text{put 6 in} \\
L &= \frac{6 \times (6 - 1)}{2} &&\text{subtract in the bracket} \\
L &= \frac{6 \times 5}{2} &&\text{multiply on top} \\
L &= \frac{30}{2} &&\text{divide} \\
L &= \mathbf{15}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
L &= \frac{n \times (n - 1)}{2} &&\text{put 10 in} \\
L &= \frac{10 \times (10 - 1)}{2} &&\text{subtract in the bracket} \\
L &= \frac{10 \times 9}{2} &&\text{multiply on top} \\
L &= \frac{90}{2} &&\text{divide} \\
L &= \mathbf{45}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\text{New lines} &= \text{lines after} - \text{lines before} &&\text{put the values in} \\
\text{New lines} &= 45 - 15 &&\text{subtract} \\
\text{New lines} &= \mathbf{30}
\end{aligned}$$

This earns (1 mark).

**Revise:** [[engineers-in-society/05-community-relations|Community Relations]].

</details>

### (b) A door for a hospital bed
<!-- q: open id="61c0be9c" marks="4" -->

A hospital bed is 95 cm wide, and a nurse's hand needs 12 cm on each side of it. How wide must the doorway be? Why do we use the widest bed, and not the average one? (4 marks)

<details><summary>Solution</summary>

**What we know:** bed = 95 cm, hand space = 12 cm on each of 2 sides. **What we want:** door $= ?$

$$\begin{aligned}
\text{Door} &= \text{bed} + 2 \times \text{hand space} &&\text{put the values in} \\
\text{Door} &= 95 + 2 \times 12 &&\text{multiply} \\
\text{Door} &= 95 + 24 &&\text{add} \\
\text{Door} &= \mathbf{119 \text{ cm}}
\end{aligned}$$

This earns (2 marks). This is **clearance**: something must fit through, so we design for the **biggest** (1 mark). A door for the average bed stops every bed that is wider than average (1 mark).

**Revise:** [[human-factors-and-ergonomics/01-what-ergonomics-is|What Ergonomics Is]].

</details>

### (c) The road into the clinic
<!-- q: open id="456f1c67" marks="6" -->

The road to a new clinic must pass through a row of tomato stalls. Give five steps for working with the traders, in order, with what you would do in each. Then name one thing that you should not do. (6 marks)

<details><summary>Solution</summary>

Each step earns 1 mark (5 marks).

1. **Find out** who owns each stall, who speaks for them, and what the last project did to them.
2. **Meet** them before the road is final.
3. **Listen**, write it down, and read it back to them.
4. **Agree in writing**: the new place, who builds it, and the date.
5. **Do it and report back**, before the bulldozer comes.

**Don't** meet only the chief, or promise what you can't do, or pay the loudest group to be quiet. Any one earns (1 mark).

**Revise:** [[engineers-in-society/05-community-relations|Community Relations]].

</details>

## About this mock exam

We hold no past paper for BUS 430, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three BUS 430 mocks together touch every topic on the course page. The projects and prices are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/bus430_mocks.py`.
