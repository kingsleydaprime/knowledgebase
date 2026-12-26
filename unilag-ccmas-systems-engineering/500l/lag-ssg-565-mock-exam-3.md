---
id: cf5bc73d-035f-4019-969a-8e01c77c3420
kind: exam
minutes: 120
choose: 4
---

# LAG-SSG 565 Mock Exam 3

This paper covers PERT, precedence links, critical resource diagrams, the critical path, scheduling with few workers, line of balance, crashing and reporting. Sit it closed book, on paper, in one go. You need a calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) The number that was wiped off
<!-- q: exact id="643aa164" marks="5" answer="8.5" -->

An engineer's board says that an activity has an optimistic time of 6 days, a pessimistic time of 20 days and an expected time of 10 days. Somebody wiped off the most likely time. Find it, in days. (5 marks)

<details><summary>Solution</summary>

**What we know:** $a = 6$, $b = 20$, $t_e = 10$ days. **What we want:** $m = ?$

$$\begin{aligned}
t_e &= \dfrac{a + 4m + b}{6} &&\text{multiply both sides by 6} \\
6t_e &= a + 4m + b &&\text{take the two end times to the other side} \\
6t_e - a - b &= 4m &&\text{divide both sides by 4} \\
\dfrac{6t_e - a - b}{4} &= m &&\text{put the values in} \\
\dfrac{6 \times 10 - 6 - 20}{4} &= m &&\text{multiply} \\
\dfrac{60 - 6 - 20}{4} &= m &&\text{subtract on top} \\
\dfrac{34}{4} &= m &&\text{divide} \\
\mathbf{8.5 \text{ days}} &= m
\end{aligned}$$

**Revise:** [[planning-and-scheduling/19-pert-1|PERT 1]].

</details>

### (b) How sure is it?
<!-- q: open id="96731c07" marks="4" -->

An activity has an optimistic time of 6 days and a pessimistic time of 20 days. Find its standard deviation and its variance. (4 marks)

<details><summary>Solution</summary>

**What we know:** $a = 6$, $b = 20$ days. **What we want:** $\sigma = ?$, $V = ?$

$$\begin{aligned}
\sigma &= \dfrac{b - a}{6} &&\text{put the values in} \\
\sigma &= \dfrac{20 - 6}{6} &&\text{subtract on top} \\
\sigma &= \dfrac{14}{6} &&\text{divide} \\
\sigma &= \mathbf{2.33 \text{ days}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
V &= \sigma^2 &&\text{put the value in, as a fraction} \\
V &= \left(\dfrac{14}{6}\right)^2 &&\text{square the top and the bottom} \\
V &= \dfrac{196}{36} &&\text{divide} \\
V &= \mathbf{5.44}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[planning-and-scheduling/19-pert-1|PERT 1]].

</details>

### (c) Same average, different worry
<!-- q: open id="b7eba90f" marks="6" -->

Supplier X says his delivery takes 8, 10 or 12 days (optimistic, most likely, pessimistic). Supplier Y says 4, 9 or 20 days. Show that both have the same expected time. Then say which one you would choose for a critical job, and why. (6 marks)

<details><summary>Solution</summary>

**What we know:** X: $a = 8$, $m = 10$, $b = 12$; Y: $a = 4$, $m = 9$, $b = 20$. **What we want:** $t_e = ?$ and $\sigma = ?$ for each

$$\begin{aligned}
t_e &= \dfrac{a + 4m + b}{6} &&\text{put in the values of X} \\
t_e &= \dfrac{8 + 40 + 12}{6} &&\text{add on top} \\
t_e &= \dfrac{60}{6} &&\text{divide} \\
t_e &= \mathbf{10 \text{ days}}
\end{aligned}$$

$$\begin{aligned}
t_e &= \dfrac{a + 4m + b}{6} &&\text{put in the values of Y} \\
t_e &= \dfrac{4 + 36 + 20}{6} &&\text{add on top} \\
t_e &= \dfrac{60}{6} &&\text{divide} \\
t_e &= \mathbf{10 \text{ days}}
\end{aligned}$$

The two expected times earn (2 marks). With $\sigma = \dfrac{b - a}{6}$, X has $4/6 = \mathbf{0.67}$ days and Y has $16/6 = \mathbf{2.67}$ days (2 marks).

Choose **X** (1 mark). A late delivery on a critical job delays the whole project, and Y's time spreads four times as widely (1 mark).

![Two curves with the same expected time, 10 days, marked by a dashed line. Supplier X's curve is tall and narrow. Supplier Y's is low and wide, with a long tail to 20 days](../../planning-and-scheduling/images/lag565-m3-spread.svg)

**Revise:** [[planning-and-scheduling/19-pert-1|PERT 1]].

</details>

## Question 2

### (a) Drain, pipes, cover
<!-- q: open id="8f5c6894" marks="8" -->

A crew digs a long drain in 6 days, from day 0. Laying pipes takes 5 days. It may start 2 days after digging starts, but it can't finish until 2 days after digging finishes: SS(A,B) = 2 and FF(A,B) = 2. Covering takes 2 days, and starts 1 day after the pipes finish. Find when each job starts and finishes. (8 marks)

<details><summary>Solution</summary>

**What we know:** A takes 6 days, B 5 days, C 2 days; SS(A,B) = 2, FF(A,B) = 2, FS(B,C) with a lag of 1. **What we want:** the times of A, B and C $= ?$

A runs from day 0 to day **6** (1 mark).

B has two links, so try both. SS allows a start on day $0 + 2 = 2$ (1 mark). FF asks for a finish on day $6 + 2 = 8$ (1 mark), so:

$$\begin{aligned}
ES_B &= EF_B - t_B &&\text{put in the FF finish} \\
ES_B &= 8 - 5 &&\text{subtract} \\
ES_B &= 3
\end{aligned}$$

This earns (1 mark). Both links must hold, so take the later start. B runs from day **3** to day **8** (2 marks).

$$\begin{aligned}
ES_C &= EF_B + \text{lag} &&\text{put the values in} \\
ES_C &= 8 + 1 &&\text{add} \\
ES_C &= \mathbf{9}
\end{aligned}$$

C runs from day 9 to day $9 + 2 = \mathbf{11}$ (2 marks).

![Bars for the drain. Digging runs from day 0 to 6, pipes from 3 to 8, and covering from 9 to 11](../../planning-and-scheduling/images/lag565-m3-drain.svg)

**Revise:** [[planning-and-scheduling/13-precedence-relationships-2|Precedence Relationships 2]].

</details>

### (b) Wait, or hurry?
<!-- q: open id="6f6e6b90" marks="4" -->

Explain the difference between a lag and a lead, with one example of each from a building site. (4 marks)

<details><summary>Solution</summary>

- A **lag** is a delay added to a link (1 mark). For example, wait 3 days after pouring concrete before you load it (1 mark).
- A **lead** is an overlap: the next job starts before the first one ends (1 mark). For example, start painting the first rooms 2 days before the last rooms are plastered (1 mark).

**Revise:** [[planning-and-scheduling/12-precedence-relationships-1|Precedence Relationships 1]].

</details>

### (c) When can the guard go home?
<!-- q: exact id="8be4cce5" marks="3" answer="19" -->

The day guard starts at hour 18 of the clock (6 p.m.). The other guard must stay for at least 1 hour after that to hand over: SF = 1. What is the earliest hour at which the other guard can finish? (3 marks)

<details><summary>Solution</summary>

**What we know:** the new guard starts at hour 18, SF gap 1 hour. **What we want:** earliest finish $= ?$

$$\begin{aligned}
\text{finish} &= \text{start of the new guard} + \text{gap} &&\text{put the values in} \\
\text{finish} &= 18 + 1 &&\text{add} \\
\text{finish} &= \mathbf{19}
\end{aligned}$$

That is 7 p.m. In start to finish, one job's start controls the other job's finish.

**Revise:** [[planning-and-scheduling/12-precedence-relationships-1|Precedence Relationships 1]].

</details>

## Question 3

Three people are building a small shop. Musa is the only mason.

| Who | Job | Days | After |
| :-- | :-- | --: | :-- |
| Musa | Lay blocks | 4 | — |
| Ife | Make doors | 3 | — |
| Musa | Plaster | 3 | Lay blocks |
| Ife | Fit doors | 1 | Lay blocks, Make doors |
| Zara | Paint | 2 | Plaster, Fit doors |
| Musa | Build fence | 2 | — |

### (a) The fence goes last
<!-- q: open id="916ccbc0" marks="8" -->

Musa lays the blocks, then plasters, then builds the fence. Find the times and the float of every box. Give the finish and the critical resources. (8 marks)

<details><summary>Solution</summary>

**What we know:** the days in the table, with a resource arrow from Plaster to Build fence. **What we want:** the times $= ?$, finish $= ?$

| Who | Job | $t$ | ES | EF | LS | LF | Float |
| :-- | :-- | --: | --: | --: | --: | --: | --: |
| Musa | Lay blocks | 4 | 0 | 4 | 0 | 4 | **0** |
| Ife | Make doors | 3 | 0 | 3 | 3 | 6 | 3 |
| Musa | Plaster | 3 | 4 | 7 | 4 | 7 | **0** |
| Ife | Fit doors | 1 | 4 | 5 | 6 | 7 | 2 |
| Zara | Paint | 2 | 7 | 9 | 7 | 9 | **0** |
| Musa | Build fence | 2 | 7 | 9 | 7 | 9 | **0** |

- The forward times (3 marks), and the backward times and floats (3 marks).
- The shop is finished on **day 9** (1 mark).
- The critical resources are **Musa and Zara** (1 mark).

![The shop diagram. Musa's blocks, plaster and fence and Zara's painting are red. Ife's two boxes are blue, with 3 and 2 days of float](../../planning-and-scheduling/images/lag565-m3-shop.svg)

**Revise:** [[planning-and-scheduling/44-critical-resource-diagramming|Critical Resource Diagramming]].

</details>

### (b) The owner wants the fence first
<!-- q: open id="e4e644d3" marks="3" -->

One mason has three jobs: a fence (2 days), blocks (4 days) and then plaster (3 days). Painting (2 days) follows the plaster. With the fence last, everything ends on day 9. When does everything end if he builds the fence first? How many days are lost? (3 marks)

<details><summary>Solution</summary>

**What we know:** fence 2, blocks 4, plaster 3, paint 2 days, in that order. **What we want:** finish $= ?$, days lost $= ?$

$$\begin{aligned}
\text{finish} &= t_\text{fence} + t_\text{blocks} + t_\text{plaster} + t_\text{paint} &&\text{put the values in} \\
\text{finish} &= 2 + 4 + 3 + 2 &&\text{add} \\
\text{finish} &= \mathbf{11 \text{ days}}
\end{aligned}$$

This earns (2 marks). So $11 - 9 = \mathbf{2}$ days are lost (1 mark). Nobody waits for the fence, but the painter waits for the plaster.

**Revise:** [[planning-and-scheduling/44-critical-resource-diagramming|Critical Resource Diagramming]].

</details>

### (c) The man with no free day
<!-- q: open id="5826cea9" marks="4" -->

A mason works on all 9 days of a 9-day project. What is his utilisation, and why should that worry the manager? Suggest one way to help him. (4 marks)

<details><summary>Solution</summary>

**What we know:** 9 days worked, 9 project days. **What we want:** utilisation $= ?$

$$\begin{aligned}
\text{utilisation} &= \dfrac{\text{days worked}}{\text{project days}} \times 100\% &&\text{put the values in} \\
\text{utilisation} &= \dfrac{9}{9} \times 100\% &&\text{divide} \\
\text{utilisation} &= 1 \times 100\% &&\text{multiply} \\
\text{utilisation} &= \mathbf{100\%}
\end{aligned}$$

This earns (2 marks). He has no spare time, so if he is sick for one day, the project is a day late (1 mark). Hire another mason for a job that stands alone, such as a fence, or give him a helper (1 mark).

**Revise:** [[planning-and-scheduling/44-critical-resource-diagramming|Critical Resource Diagramming]].

</details>

## Question 4

A village is building a small jetty for its ferry.

| Activity | After | Days |
| :-- | :-- | --: |
| A Clear the bank | — | 3 |
| B Cast slabs | A | 4 |
| C Drive piles | A | 6 |
| D Cure slabs | B | 5 |
| E Fix beams | C | 2 |
| F Lay slabs | D, E | 3 |

### (a) Draw the network
<!-- q: sketch id="921865c7" marks="5" -->

Draw the activity-on-node network, with the duration in each box, and mark the critical path. (5 marks)

<details><summary>Solution</summary>

![The jetty network. A leads to B and C, B to D, C to E, and D and E to F. The critical path A, B, D, F is red](../../planning-and-scheduling/images/lag565-m3-jetty.svg)

**What to check in your drawing:**

- Six boxes with their days (2 marks).
- The arrows: A to B, A to C, B to D, C to E, D to F, E to F (2 marks).
- The critical path **A-B-D-F** is marked, $3 + 4 + 5 + 3 = 15$ days (1 mark).

**Revise:** [[planning-and-scheduling/08-network-diagrams-1|Network Diagrams 1]].

</details>

### (b) Walk back from the end
<!-- q: open id="5cad97e7" marks="7" -->

The forward pass of a jetty project gives the times below. A leads to B and C, B to D, C to E, and D and E to F. Find LS, LF and the total float of every activity. (7 marks)

| Activity | Days | ES | EF |
| :-- | --: | --: | --: |
| A | 3 | 0 | 3 |
| B | 4 | 3 | 7 |
| C | 6 | 3 | 9 |
| D | 5 | 7 | 12 |
| E | 2 | 9 | 11 |
| F | 3 | 12 | 15 |

<details><summary>Solution</summary>

**What we know:** ES and EF, and a project time of 15 days. **What we want:** LS, LF and float $= ?$

Start at F with $LF = 15$. Then $LS = LF - t$, and LF is the **smallest** LS of the activities after it. A has two after it, B and C:

$$\begin{aligned}
LF_A &= \min(LS_B,\ LS_C) &&\text{put the values in} \\
LF_A &= \min(3,\ 4) &&\text{take the smaller one} \\
LF_A &= \mathbf{3}
\end{aligned}$$

| Activity | $t$ | ES | EF | LS | LF | Float |
| :-- | --: | --: | --: | --: | --: | --: |
| A | 3 | 0 | 3 | 0 | 3 | **0** |
| B | 4 | 3 | 7 | 3 | 7 | **0** |
| C | 6 | 3 | 9 | 4 | 10 | 1 |
| D | 5 | 7 | 12 | 7 | 12 | **0** |
| E | 2 | 9 | 11 | 10 | 12 | 1 |
| F | 3 | 12 | 15 | 12 | 15 | **0** |

One mark for each right row (6 marks), and one for using the smaller LS at A (1 mark).

**Revise:** [[planning-and-scheduling/15-critical-path-method-2|Critical Path Method 2]].

</details>

### (c) The piles are stubborn
<!-- q: open id="10b0c0db" marks="3" -->

In a 15-day jetty project, driving the piles has 1 day of total float. The ground is hard, and it takes 2 days longer. How long does the project take, and what happens to the critical path? (3 marks)

<details><summary>Solution</summary>

**What we know:** old time 15 days, delay 2 days, float 1 day. **What we want:** new time $= ?$

$$\begin{aligned}
\text{new time} &= \text{old time} + (\text{delay} - \text{float}) &&\text{put the values in} \\
\text{new time} &= 15 + (2 - 1) &&\text{work out the bracket} \\
\text{new time} &= 15 + 1 &&\text{add} \\
\text{new time} &= \mathbf{16 \text{ days}}
\end{aligned}$$

This earns (2 marks). The critical path now runs through the piles, and the old one has a day of float (1 mark).

**Revise:** [[planning-and-scheduling/15-critical-path-method-2|Critical Path Method 2]].

</details>

## Question 5

A farm has **4 workers**. The jobs are listed in order of priority, with the highest first.

| Job | After | Days | Workers |
| :-- | :-- | --: | --: |
| A | — | 2 | 3 |
| B | — | 3 | 2 |
| C | A | 2 | 2 |
| D | B, C | 1 | 4 |

### (a) Four workers, four jobs
<!-- q: open id="75b3e63a" marks="7" -->

Schedule the jobs. At each decision time, show the workers who are free and what you start. Give the project time, and compare it with the time if there were enough workers. (7 marks)

<details><summary>Solution</summary>

**What we know:** 4 workers, and the table. **What we want:** the schedule $= ?$, project time $= ?$

| Day | Free workers | Ready | Start |
| --: | --: | :-- | :-- |
| 0 | 4 | A, B | A. One worker is left, so B waits |
| 2 | 4 | B, C | B and C, which use all 4 |
| 4 | 2 | — | nothing, since D still waits for B |
| 5 | 4 | D | D |

The four rows earn (4 marks). D ends on day $5 + 1 = 6$, so the project takes **6 days** (1 mark).

With enough workers, B could start on day 0. The longest path is then A-C-D, $2 + 2 + 1 = \mathbf{5}$ days (1 mark). So the small crew costs 1 day (1 mark).

**Revise:** [[planning-and-scheduling/32-brooks-algorithm-1|Brooks' Algorithm 1]].

</details>

### (b) Draw the crew
<!-- q: sketch id="63f0624e" marks="4" -->

A farm schedule has A on days 0 to 2 with 3 workers, C on days 2 to 4 with 2, B on days 2 to 5 with 2, and D on day 5 to 6 with 4. Draw the number of workers busy on each day, and the limit of 4. (4 marks)

<details><summary>Solution</summary>

![Bars for six days: 3, 3, 4, 4, 2 and 4 workers, with a dashed line at 4](../../planning-and-scheduling/images/lag565-m3-crew.svg)

**What to check in your drawing:**

- Six bars: 3, 3, 4, 4, 2, 4 (3 marks).
- The limit at 4, with no bar above it (1 mark).

**Revise:** [[planning-and-scheduling/27-resources-1|Resources 1]].

</details>

### (c) Paid to sit down
<!-- q: open id="effacf06" marks="4" -->

Four workers are paid for all 6 days of a job. The job needs 3, 3, 4, 4, 2 and 4 workers on the six days. How many worker-days are paid for but not used? What share is that? (4 marks)

<details><summary>Solution</summary>

**What we know:** 4 workers for 6 days, and the daily needs. **What we want:** idle worker-days $= ?$, share $= ?$

The work done is $3 + 3 + 4 + 4 + 2 + 4 = 20$ worker-days (1 mark).

$$\begin{aligned}
\text{idle} &= \text{workers} \times \text{days} - \text{work done} &&\text{put the values in} \\
\text{idle} &= 4 \times 6 - 20 &&\text{multiply} \\
\text{idle} &= 24 - 20 &&\text{subtract} \\
\text{idle} &= \mathbf{4 \text{ worker-days}}
\end{aligned}$$

This earns (2 marks). The share is $\dfrac{4}{24} = \dfrac{1}{6}$, about **17%** (1 mark).

**Revise:** [[planning-and-scheduling/27-resources-1|Resources 1]].

</details>

## Question 6

### (a) How fast must the painters be?
<!-- q: exact id="63882092" marks="5" answer="5" -->

A market will have 30 identical stalls. The painters start in week 2, and the market opens at the end of week 8. How many stalls must they finish each week? (5 marks)

<details><summary>Solution</summary>

**What we know:** 30 stalls, start 2, finish 8, in weeks. **What we want:** rate $= ?$

$$\begin{aligned}
\text{finish} &= \text{start} + \dfrac{\text{stalls}}{\text{rate}} &&\text{take the start to the other side} \\
\text{finish} - \text{start} &= \dfrac{\text{stalls}}{\text{rate}} &&\text{swap the rate and the time} \\
\text{rate} &= \dfrac{\text{stalls}}{\text{finish} - \text{start}} &&\text{put the values in} \\
\text{rate} &= \dfrac{30}{8 - 2} &&\text{subtract below} \\
\text{rate} &= \dfrac{30}{6} &&\text{divide} \\
\text{rate} &= \mathbf{5 \text{ stalls a week}}
\end{aligned}$$

**Revise:** [[planning-and-scheduling/35-bar-charts-line-of-balance-and-time-location-charts|Bar Charts, Line of Balance and Time-Location Charts]].

</details>

### (b) Two critical paths
<!-- q: open id="70621bc1" marks="5" -->

A project has two critical paths: X-Z and Y-Z. One day less costs ₦3,000 on X, ₦5,000 on Y and ₦7,000 on Z. The site costs ₦7,500 a day. What is the cheapest way to save one day, and is it worth it? (5 marks)

<details><summary>Solution</summary>

**What we know:** slopes ₦3,000, ₦5,000 and ₦7,000 a day; site ₦7,500 a day. **What we want:** the cheapest way $= ?$, saving $= ?$

- Crashing X alone does nothing, because Y-Z stays as long as before (1 mark).
- X and Y together cost $3{,}000 + 5{,}000 = ₦8{,}000$ (1 mark).
- Z is on both paths, and costs **₦7,000**. So crash **Z** (1 mark).

$$\begin{aligned}
\text{saving} &= \text{site cost} - \text{slope}_Z &&\text{put the values in} \\
\text{saving} &= 7{,}500 - 7{,}000 &&\text{subtract} \\
\text{saving} &= \mathbf{₦500}
\end{aligned}$$

It is worth it, but only just (2 marks).

**Revise:** [[planning-and-scheduling/25-crashing-2|Crashing 2]].

</details>

### (c) "We are 90% done"
<!-- q: open id="00dc37e6" marks="5" -->

Every week a contractor reports, "We are 90% done." Why is that a poor progress report? Name three numbers that he should report instead, and say what each one tells you. (5 marks)

<details><summary>Solution</summary>

- "90%" is a feeling. It doesn't say what was planned or what was spent (2 marks).
- **Planned value**: the budget of the work that should be done by now (1 mark).
- **Earned value**: the budget of the work that is really done (1 mark).
- **Actual cost**: the money that was really spent on it (1 mark).

**Revise:** [[planning-and-scheduling/39-earned-value|Earned Value]].

</details>

## About this mock exam

We hold no past paper for LAG-SSG 565, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three LAG-SSG 565 mocks together touch every topic on the course page. The projects and their numbers are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ccmas565_mocks.py`.
