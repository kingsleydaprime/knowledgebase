---
id: c1a4c945-7938-46aa-8229-13b0d319a4fa
kind: exam
minutes: 120
choose: 4
---

# LAG-SSG 565 Mock Exam 2

This paper covers costs in a work breakdown structure, crashing, critical resource diagrams, arrow networks with dummies, resource levelling, bar charts, MS Project and earned value. Sit it closed book, on paper, in one go. You need a calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) What will the free clinic cost?
<!-- q: open id="b2198442" marks="5" -->

A church plans a one-day free clinic. Its work packages cost: hire tents ₦60,000, set up tents ₦15,000, buy medicine ₦180,000, hire a cold box ₦25,000, pay nurses ₦120,000, transport nurses ₦40,000. The major parts are Tents, Medicine and Staff. Find the cost of each part and of the whole project. (5 marks)

<details><summary>Solution</summary>

**What we know:** the six package costs. **What we want:** the cost of each part $= ?$, the total $= ?$

- Tents: $60{,}000 + 15{,}000 = \mathbf{₦75{,}000}$ (1 mark).
- Medicine: $180{,}000 + 25{,}000 = \mathbf{₦205{,}000}$ (1 mark).
- Staff: $120{,}000 + 40{,}000 = \mathbf{₦160{,}000}$ (1 mark).

$$\begin{aligned}
\text{total} &= \text{Tents} + \text{Medicine} + \text{Staff} &&\text{put the values in} \\
\text{total} &= 75{,}000 + 205{,}000 + 160{,}000 &&\text{add} \\
\text{total} &= \mathbf{₦440{,}000}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[planning-and-scheduling/06-work-breakdown-structure|The Work Breakdown Structure]].

</details>

### (b) Split it the other way
<!-- q: open id="a7f87e87" marks="5" -->

A free clinic has six work packages: hire tents, buy medicine, hire a cold box, set up tents, transport nurses, treat patients. Group them by **phase** instead of by part, with the phases Before the day, Morning and During. Then name the other way of splitting, and say what it uses. (5 marks)

<details><summary>Solution</summary>

- **Before the day:** hire tents, buy medicine, hire a cold box (1 mark).
- **Morning:** set up tents, transport nurses (1 mark).
- **During:** treat patients (1 mark).
- The other way is the **deliverable-based** split (1 mark). It uses the major parts that are handed over, such as Tents, Medicine and Staff (1 mark).

**Revise:** [[planning-and-scheduling/06-work-breakdown-structure|The Work Breakdown Structure]].

</details>

### (c) Two words are not enough
<!-- q: open id="84f99fbe" marks="5" -->

One box of a work breakdown structure says only "Cold box". What document explains it? Write a useful entry for this box, with four facts in it. (5 marks)

<details><summary>Solution</summary>

- The document is the **WBS dictionary** (1 mark).
- Any four clear facts, one mark each (4 marks). For example: one 40-litre cold box, hired for one day; kept between 2 °C and 8 °C; collected by 6 a.m. by the pharmacist; done when the medicine is inside and the temperature is written down.

**Revise:** [[planning-and-scheduling/06-work-breakdown-structure|The Work Breakdown Structure]].

</details>

## Question 2

A road sign company has this job. Keeping the site open costs ₦4,000 a day.

| Activity | After | Normal time (days) | Crash time (days) | Normal cost (₦) | Crash cost (₦) |
| :-- | :-- | --: | --: | --: | --: |
| A | — | 4 | 2 | 8,000 | 14,000 |
| B | A | 6 | 3 | 12,000 | 18,000 |
| C | A | 5 | 4 | 10,000 | 12,500 |
| D | B, C | 3 | 3 | 6,000 | 6,000 |

### (a) The normal plan
<!-- q: open id="62b3452e" marks="6" -->

Find the cost slope of each activity, the normal duration, and the total cost of the normal plan. (6 marks)

<details><summary>Solution</summary>

**What we know:** the times and costs in the table, ₦4,000 a day. **What we want:** the slopes $= ?$, duration $= ?$, total cost $= ?$

$$\begin{aligned}
\text{slope}_A &= \dfrac{C_c - C_n}{T_n - T_c} &&\text{put the values in} \\
\text{slope}_A &= \dfrac{14{,}000 - 8{,}000}{4 - 2} &&\text{subtract on top} \\
\text{slope}_A &= \dfrac{6{,}000}{4 - 2} &&\text{subtract below} \\
\text{slope}_A &= \dfrac{6{,}000}{2} &&\text{divide} \\
\text{slope}_A &= \mathbf{₦3{,}000 \text{ a day}}
\end{aligned}$$

In the same way, B is $6{,}000/3 = \mathbf{₦2{,}000}$ and C is $2{,}500/1 = \mathbf{₦2{,}500}$ a day. D can't be crashed (3 marks).

The paths are A-B-D, $4 + 6 + 3 = 13$ days, and A-C-D, $4 + 5 + 3 = 12$ days. So the job takes **13 days** (1 mark).

$$\begin{aligned}
\text{total cost} &= \text{normal costs} + \text{days} \times \text{site cost} &&\text{put the values in} \\
\text{total cost} &= 36{,}000 + 13 \times 4{,}000 &&\text{multiply} \\
\text{total cost} &= 36{,}000 + 52{,}000 &&\text{add} \\
\text{total cost} &= \mathbf{₦88{,}000}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[planning-and-scheduling/24-crashing-1|Crashing 1]].

</details>

### (b) Down to the cheapest day
<!-- q: open id="a4f6d41c" marks="9" -->

The normal plan takes 13 days and costs ₦88,000. The slopes are A ₦3,000, B ₦2,000 and C ₦2,500 a day, and D can't be crashed. Crash one day at a time. Show the total cost at each duration, and stop when it starts to rise. (9 marks)

<details><summary>Solution</summary>

Each day saved takes ₦4,000 off the site cost, and adds the slope of what we crash.

| Duration | Critical paths | Crash | Slope (₦) | Total cost (₦) |
| --: | :-- | :-- | --: | --: |
| 13 | A-B-D | — | — | 88,000 |
| 12 | A-B-D, A-C-D | B | 2,000 | 86,000 |
| 11 | both | A | 3,000 | 85,000 |
| 10 | both | A | 3,000 | **84,000** |
| 9 | both | B and C | 4,500 | 84,500 |

- **To 12 days:** B is the cheapest on the only critical path (2 marks). Now both paths take 12 days (1 mark).
- **To 11, then 10:** B alone would leave A-C-D long. B and C together cost ₦4,500, but A shortens both paths for ₦3,000 (3 marks). A then reaches its limit of 2 days.
- **To 9:** only B and C together are left, and ₦4,500 is more than the ₦4,000 it saves (1 mark).

The best plan takes **10 days** and costs **₦84,000** (2 marks).

![Total cost against duration. It falls from 88,000 naira at 13 days to 84,000 at 10 days, then rises to 84,500 at 9](../../planning-and-scheduling/images/lag565-m2-cost.svg)

**Revise:** [[planning-and-scheduling/25-crashing-2|Crashing 2]].

</details>

## Question 3

Two villages share **one** ultrasound machine for a day. Each village has its own nurse, who registers the mothers and later advises them.

| Village | Register | Scan (machine) | Advise |
| :-- | --: | --: | --: |
| P | 1 hour | 4 hours | 2 hours |
| Q | 2 hours | 2 hours | 5 hours |

### (a) Which village first?
<!-- q: open id="2dbd8204" marks="8" -->

Find the finishing time if the machine scans village P first, and if it scans Q first. Which order is better, and why? (8 marks)

<details><summary>Solution</summary>

**What we know:** the hours in the table, with one machine. **What we want:** the finish for each order $= ?$

**P first.** The machine leaves P at hour $1 + 4 = 5$. P is finished at $5 + 2 = 7$ (1 mark). Then Q:

$$\begin{aligned}
\text{finish} &= 5 + t_\text{scan} + t_\text{advise} &&\text{put in the hours of Q} \\
\text{finish} &= 5 + 2 + 5 &&\text{add} \\
\text{finish} &= \mathbf{12 \text{ hours}}
\end{aligned}$$

This earns (2 marks).

**Q first.** The machine leaves Q at hour $2 + 2 = 4$. Q is finished at $4 + 5 = 9$ (1 mark). Then P:

$$\begin{aligned}
\text{finish} &= 4 + t_\text{scan} + t_\text{advise} &&\text{put in the hours of P} \\
\text{finish} &= 4 + 4 + 2 &&\text{add} \\
\text{finish} &= \mathbf{10 \text{ hours}}
\end{aligned}$$

This earns (2 marks). **Q first** is better by 2 hours (1 mark). Q has the long work after the scan, so it should leave the machine early, even though P is ready first (1 mark).

**Revise:** [[planning-and-scheduling/44-critical-resource-diagramming|Critical Resource Diagramming]].

</details>

### (b) One row for each
<!-- q: sketch id="9dd29154" marks="4" -->

A machine scans village Q from hour 2 to 4, then village P from hour 4 to 8. Nurse P registers from 0 to 1 and advises from 8 to 10. Nurse Q registers from 0 to 2 and advises from 4 to 9. Draw the resource schedule chart. (4 marks)

<details><summary>Solution</summary>

![A chart with rows for nurse P, nurse Q and the machine. The machine works from hour 2 to hour 8 without a gap, and nurse P advises from hour 8 to hour 10](../../planning-and-scheduling/images/lag565-m2-scan.svg)

**What to check in your drawing:**

- One row for each resource: two nurses and one machine (1 mark).
- Six bars in the right places (2 marks).
- No two bars overlap in one row (1 mark).

**Revise:** [[planning-and-scheduling/44-critical-resource-diagramming|Critical Resource Diagramming]].

</details>

### (c) How hard does it work?
<!-- q: exact id="3bef0c43" marks="3" answer="60" -->

An ultrasound machine works for 6 hours in a clinic day that lasts 10 hours. What is its utilisation, in percent? (3 marks)

<details><summary>Solution</summary>

**What we know:** 6 hours worked, 10 hours in the day. **What we want:** utilisation $= ?$

$$\begin{aligned}
\text{utilisation} &= \dfrac{\text{time worked}}{\text{project time}} \times 100\% &&\text{put the values in} \\
\text{utilisation} &= \dfrac{6}{10} \times 100\% &&\text{divide} \\
\text{utilisation} &= 0.6 \times 100\% &&\text{multiply} \\
\text{utilisation} &= \mathbf{60\%}
\end{aligned}$$

**Revise:** [[planning-and-scheduling/44-critical-resource-diagramming|Critical Resource Diagramming]].

</details>

## Question 4

A radio station is building a studio.

| Activity | After | Days |
| :-- | :-- | --: |
| A | — | 3 |
| B | — | 4 |
| C | A | 5 |
| D | A, B | 2 |
| E | C, D | 1 |

### (a) Draw it with arrows
<!-- q: sketch id="73649225" marks="6" -->

Draw the activity-on-arrow diagram, with numbered events and any dummy it needs. (6 marks)

<details><summary>Solution</summary>

![An arrow diagram. A goes from event 1 to 2, B from 1 to 3, a dashed dummy from 2 to 3, C from 2 to 4, D from 3 to 4, and E from 4 to 5](../../planning-and-scheduling/images/lag565-m2-aoa.svg)

**What to check in your drawing:**

- A and B both leave the first event (1 mark).
- C leaves the end of A only (1 mark).
- A dashed dummy runs from the end of A to the end of B, so that D waits for both (2 marks).
- C and D meet at one event, and E leaves it (1 mark).
- Every event has a number, and each arrow goes from a smaller number to a bigger one (1 mark).

**Revise:** [[planning-and-scheduling/10-network-diagrams-3|Network Diagrams 3]].

</details>

### (b) An arrow that does nothing
<!-- q: open id="80be8ef1" marks="3" -->

What is a dummy activity? In a diagram, D must wait for A and B, but C must wait for A only. What goes wrong if A and B simply end at the same event? (3 marks)

<details><summary>Solution</summary>

- A **dummy** is a dashed arrow that takes no time and no resources, and only shows who waits (1 mark).
- C would leave the event where both A and B end (1 mark), so C would have to wait for B as well, which is false (1 mark).

**Revise:** [[planning-and-scheduling/10-network-diagrams-3|Network Diagrams 3]].

</details>

### (c) The three paths
<!-- q: open id="f23a9b8c" marks="6" -->

A studio job has A (3 days) and B (4 days) at the start, C (5 days) after A, D (2 days) after A and B, and E (1 day) after C and D. List every path with its length. Give the project time, the critical path, and the total float of B. (6 marks)

<details><summary>Solution</summary>

**What we know:** the days and the order. **What we want:** the path lengths $= ?$, project time $= ?$, float of B $= ?$

- A-C-E: $3 + 5 + 1 = 9$ days (1 mark).
- A-D-E: $3 + 2 + 1 = 6$ days (1 mark).
- B-D-E: $4 + 2 + 1 = 7$ days (1 mark).

The project takes **9 days** (1 mark), and the critical path is **A-C-E** (1 mark). B is only on B-D-E:

$$\begin{aligned}
\text{float}_B &= \text{project time} - \text{longest path through B} &&\text{put the values in} \\
\text{float}_B &= 9 - 7 &&\text{subtract} \\
\text{float}_B &= \mathbf{2 \text{ days}}
\end{aligned}$$

This earns (1 mark).

**Revise:** [[planning-and-scheduling/16-critical-path-method-3|Critical Path Method 3]].

</details>

## Question 5

Painters are making a wall mural. A and C are critical, and B can move.

| Job | Days it takes | Painters each day | Earliest start (end of day) | Latest finish (end of day) |
| :-- | --: | --: | --: | --: |
| A Plaster | 5 | 2 | 0 | 5 |
| B Side panel | 3 | 3 | 0 | 8 |
| C Main picture | 3 | 1 | 5 | 8 |

### (a) As early as possible
<!-- q: open id="87462f88" marks="6" -->

Start every job as early as possible. Find the painters needed on each of the 8 days, the peak, and the total painter-days. (6 marks)

<details><summary>Solution</summary>

**What we know:** the days and painters in the table, with B on days 0 to 3. **What we want:** painters each day $= ?$, peak $= ?$, painter-days $= ?$

| Days | Running | Painters each day | Painter-days |
| :-- | :-- | --: | --: |
| 1 to 3 | A and B | $2 + 3 = 5$ | $3 \times 5 = 15$ |
| 4 to 5 | A | 2 | $2 \times 2 = 4$ |
| 6 to 8 | C | 1 | $3 \times 1 = 3$ |

The table earns (3 marks). The peak is **5 painters** (1 mark).

$$\begin{aligned}
\text{total} &= \text{sum of the last column} &&\text{put the values in} \\
\text{total} &= 15 + 4 + 3 &&\text{add} \\
\text{total} &= \mathbf{22 \text{ painter-days}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[planning-and-scheduling/27-resources-1|Resources 1]].

</details>

### (b) Slide the side panel
<!-- q: sketch id="bd1828f3" marks="5" -->

A needs 2 painters on days 1 to 5, and C needs 1 painter on days 6 to 8. B needs 3 painters for 3 days and must end by day 8. Place B so that the peak is as low as possible, and draw the number of painters on each day. (5 marks)

<details><summary>Solution</summary>

![Bars for eight days: 2 painters on days 1 to 5, and 4 painters on days 6 to 8](../../planning-and-scheduling/images/lag565-m2-mural.svg)

**What to check in your drawing:**

- B is on days 6 to 8, beside C (2 marks).
- The bars are 2, 2, 2, 2, 2, 4, 4, 4 (2 marks).
- The peak is **4 painters**, and the mural still ends on day 8 (1 mark).

Any earlier place puts B beside A for at least one day, which needs 5 painters.

**Revise:** [[planning-and-scheduling/29-smoothing-and-levelling|Resource Smoothing and Levelling]].

</details>

### (c) Only three painters
<!-- q: open id="dd5bf628" marks="4" -->

A mural needs A (2 painters, days 0 to 5), C (1 painter, days 5 to 8), and B (3 painters for 3 days). There are only 3 painters. When can B run, when does the mural end, and is this smoothing or levelling? (4 marks)

<details><summary>Solution</summary>

- B needs all 3 painters, so nothing can run beside it (1 mark).
- With A and C in their places, B runs after them, from day 8 to day **11** (1 mark). The mural ends on day 11, which is 3 days late (1 mark).
- This is **levelling**, because the limit on painters moved the end date (1 mark).

**Revise:** [[planning-and-scheduling/29-smoothing-and-levelling|Resource Smoothing and Levelling]].

</details>

## Question 6

### (a) What a bar chart hides
<!-- q: open id="259b579e" marks="5" -->

Give two things that a bar chart (Gantt chart) shows well, and one thing that it hides. A site manager must explain the plan to the workers, and an engineer must find out what a delay will do. Which one needs the bar chart, and which one needs the network? (5 marks)

<details><summary>Solution</summary>

- It shows when each job starts and ends (1 mark), and which jobs run at the same time (1 mark).
- It hides why a job waits: the links between the jobs (1 mark).
- The manager needs the **bar chart**, since anyone can read it (1 mark). The engineer needs the **network**, since a delay travels along the links (1 mark).

**Revise:** [[planning-and-scheduling/35-bar-charts-line-of-balance-and-time-location-charts|Bar Charts, Line of Balance and Time-Location Charts]].

</details>

### (b) Read the MS Project table
<!-- q: open id="cc264e23" marks="5" -->

A plan in MS Project has these rows. The project starts at the beginning of day 1, and every link is finish to start.

| ID | Task | Duration | Predecessors |
| --: | :-- | --: | :-- |
| 1 | Book the hall | 1 day | — |
| 2 | Print posters | 3 days | 1 |
| 3 | Buy drinks | 2 days | 1 |
| 4 | Set up | 1 day | 2, 3 |

How many days does the plan take? What does the plan show if the student forgets to fill in the last column? (5 marks)

<details><summary>Solution</summary>

**What we know:** the durations and links in the table. **What we want:** plan length $= ?$

- Row 1 ends after 1 day. Then row 2 ends after $1 + 3 = 4$ days, and row 3 after $1 + 2 = 3$ days (2 marks).
- Row 4 waits for the later one, so the plan ends after $4 + 1 = \mathbf{5}$ days (1 mark).
- With no links, all four tasks start on day 1 (1 mark), and the plan wrongly shows **3 days**, the longest single task (1 mark).

**Revise:** [[planning-and-scheduling/37-ms-project|MS Project]].

</details>

### (c) Backwards from the report
<!-- q: open id="7b73b95e" marks="5" -->

A report says that a project's planned value is ₦250,000, its SPI is 0.8 and its CPI is 1.25. Find the earned value and the actual cost. Is the project late? Is it over budget? (5 marks)

<details><summary>Solution</summary>

**What we know:** $PV = 250{,}000$ naira, $SPI = 0.8$, $CPI = 1.25$. **What we want:** $EV = ?$, $AC = ?$

$$\begin{aligned}
SPI &= \dfrac{EV}{PV} &&\text{multiply both sides by the planned value} \\
EV &= SPI \times PV &&\text{put the values in} \\
EV &= 0.8 \times 250{,}000 &&\text{multiply} \\
EV &= \mathbf{₦200{,}000}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
CPI &= \dfrac{EV}{AC} &&\text{multiply both sides by the actual cost} \\
CPI \times AC &= EV &&\text{divide both sides by the index} \\
AC &= \dfrac{EV}{CPI} &&\text{put the values in} \\
AC &= \dfrac{200{,}000}{1.25} &&\text{divide} \\
AC &= \mathbf{₦160{,}000}
\end{aligned}$$

This earns (2 marks). The project is **behind schedule**, since the SPI is below 1, but **under budget**, since the CPI is above 1 (1 mark).

**Revise:** [[planning-and-scheduling/39-earned-value|Earned Value]].

</details>

## About this mock exam

We hold no past paper for LAG-SSG 565, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three LAG-SSG 565 mocks together touch every topic on the course page. The projects and their numbers are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ccmas565_mocks.py`.
