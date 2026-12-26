---
id: f96425b1-a663-49fe-b319-96ced347d43d
kind: exam
minutes: 120
choose: 4
---

# SSG 521 Mock Exam 1

One project runs through most of this paper: a borehole for a village school. It covers what a project is, PERT, crashing, cost estimation, resource smoothing, earned value and closure. Sit it closed book, on paper, in one go. You need a simple calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) What makes it a project?
<!-- q: open id="e7520550" marks="5" -->

A contractor drills one borehole for a village school. A water company then pumps and sells water from its own boreholes every day. Define a project, and say which of the two jobs is a project and which is an operation. Give two reasons for each. (5 marks)

<details><summary>Solution</summary>

> **A project is a temporary effort to create a unique product, service or result.**

That definition earns (1 mark).

**The school's borehole is a project** (2 marks, 1 for each reason):

1. It is **temporary**. It starts, and it ends when the water flows and the school signs.
2. It is **unique**. This site, this depth and this school happen once.

**Selling water every day is an operation** (2 marks, 1 for each reason):

1. It is **ongoing**. There is no day when it is meant to end.
2. It is **repeated**. Today's work is the same as yesterday's.

**Revise:** [[planning-and-scheduling/01-what-a-project-is|What a Project Is]].

</details>

### (b) The five process groups
<!-- q: open id="e09cc749" marks="5" -->

Name the five PMBOK process groups in order. For each one, give one thing the borehole contractor does in it. (5 marks)

<details><summary>Solution</summary>

1. **Initiating** (1 mark): the school agrees to pay, and the contractor gets permission to start.
2. **Planning** (1 mark): list the activities, their times, their costs and the workers.
3. **Executing** (1 mark): drill the hole and fit the pump.
4. **Monitoring and controlling** (1 mark): compare the metres drilled with the plan, and correct a delay.
5. **Closing** (1 mark): test the water, hand over, and settle the bills.

Any sensible example in the right group earns the mark.

**Revise:** [[planning-and-scheduling/04-pmbok-1|PMBOK 1]].

</details>

### (c) Three kinds of project office
<!-- q: open id="d8eee943" marks="5" -->

What is a project management office (PMO)? Describe the three types, and say which one would run the borehole job itself. (5 marks)

<details><summary>Solution</summary>

A **PMO** is the office in an organisation that oversees its projects (1 mark).

1. **Supportive**: gives templates, guidance and advice. The project manager still runs the job (1 mark).
2. **Controlling**: sets rules that every project must follow, and checks that they are followed (1 mark).
3. **Directive**: takes direct charge of the project (1 mark).

So the **directive** PMO would run the borehole job itself (1 mark).

**Revise:** [[planning-and-scheduling/02-the-project-environment|The Project Environment]].

</details>

## Question 2

The borehole job has four activities. The times are in days.

| Activity | After | Optimistic $a$ | Most likely $m$ | Pessimistic $b$ |
| --- | --- | --- | --- | --- |
| A: survey the site | - | 1 | 2 | 3 |
| B: drill the hole | A | 4 | 6 | 14 |
| C: buy the pump | A | 2 | 3 | 4 |
| D: fit and test the pump | B, C | 1 | 2 | 3 |

### (a) Expected times and the critical path
<!-- q: open id="a630d09a" marks="8" -->

Find the expected time of each activity. Draw the network (activity on node), and find the critical path and the expected project time. (8 marks)

<details><summary>Solution</summary>

**What we know:** $a$, $m$ and $b$ from the table. **What we want:** $t_A = ?$, $t_B = ?$, $t_C = ?$, $t_D = ?$, $T_e = ?$

Activity B in full:

$$\begin{aligned}
t_B &= \frac{a + 4m + b}{6} &&\text{put the values in} \\
t_B &= \frac{4 + 4 \times 6 + 14}{6} &&\text{multiply 4 by 6} \\
t_B &= \frac{4 + 24 + 14}{6} &&\text{add 24 on top} \\
t_B &= \frac{28 + 14}{6} &&\text{add on top} \\
t_B &= \frac{42}{6} &&\text{divide} \\
t_B &= \mathbf{7 \text{ days}}
\end{aligned}$$

A and D have the same three times:

$$\begin{aligned}
t_A &= \frac{a + 4m + b}{6} &&\text{put the values in} \\
t_A &= \frac{1 + 4 \times 2 + 3}{6} &&\text{multiply 4 by 2} \\
t_A &= \frac{1 + 8 + 3}{6} &&\text{add 8 on top} \\
t_A &= \frac{9 + 3}{6} &&\text{add on top} \\
t_A &= \frac{12}{6} &&\text{divide} \\
t_A &= \mathbf{2 \text{ days}}
\end{aligned}$$

$$\begin{aligned}
t_C &= \frac{a + 4m + b}{6} &&\text{put the values in} \\
t_C &= \frac{2 + 4 \times 3 + 4}{6} &&\text{multiply 4 by 3} \\
t_C &= \frac{2 + 12 + 4}{6} &&\text{add 12 on top} \\
t_C &= \frac{14 + 4}{6} &&\text{add on top} \\
t_C &= \frac{18}{6} &&\text{divide} \\
t_C &= \mathbf{3 \text{ days}}
\end{aligned}$$

So $t_A = 2$, $t_B = 7$, $t_C = 3$ and $t_D = 2$ days (4 marks, 1 each).

![The network of the borehole job. A, 2 days, leads to B, 7 days, and C, 3 days, and both lead to D, 2 days. The critical path A, B, D is drawn in red](../../planning-and-scheduling/images/ssg521-m1-network.svg)

**What to check in your drawing** (2 marks): A comes first, B and C both follow A, D follows both of them, and each box shows its time.

**The two paths:**

$$\begin{aligned}
\text{A-B-D} &= t_A + t_B + t_D &&\text{put the values in} \\
\text{A-B-D} &= 2 + 7 + 2 &&\text{add 7} \\
\text{A-B-D} &= 9 + 2 &&\text{add} \\
\text{A-B-D} &= \mathbf{11 \text{ days}}
\end{aligned}$$

$$\begin{aligned}
\text{A-C-D} &= t_A + t_C + t_D &&\text{put the values in} \\
\text{A-C-D} &= 2 + 3 + 2 &&\text{add 3} \\
\text{A-C-D} &= 5 + 2 &&\text{add} \\
\text{A-C-D} &= \mathbf{7 \text{ days}}
\end{aligned}$$

The longest path decides, so the critical path is **A-B-D** and $T_e =$ **11 days** (2 marks).

**Revise:** [[planning-and-scheduling/19-pert-1|PERT 1]].

</details>

### (b) Will it finish in 14 days?
<!-- q: open id="4aaeefd7" marks="5" -->

The school opens in 14 days. Find the chance that the borehole is ready by then. Use $\Phi(1.73) = 0.9582$. (5 marks)

<details><summary>Solution</summary>

**What we know:** the critical path is A-B-D, $T_e = 11$ days, $T = 14$ days. **What we want:** $\sigma = ?$, $Z = ?$, $P = ?$

Each variance is $\left(\frac{b - a}{6}\right)^2$, and we add them along the critical path only:

$$\begin{aligned}
V_B &= \left(\frac{b - a}{6}\right)^2 &&\text{put the values in} \\
V_B &= \left(\frac{14 - 4}{6}\right)^2 &&\text{subtract on top} \\
V_B &= \left(\frac{10}{6}\right)^{2} &&\text{divide} \\
V_B &= 1.66667^{2} &&\text{square 1.66667} \\
V_B &\approx \mathbf{2.7778}
\end{aligned}$$

$$\begin{aligned}
V_A = V_D &= \left(\frac{b - a}{6}\right)^2 &&\text{put the values in} \\
V_A = V_D &= \left(\frac{3 - 1}{6}\right)^2 &&\text{subtract on top} \\
V_A = V_D &= \left(\frac{2}{6}\right)^{2} &&\text{divide} \\
V_A = V_D &= 0.333333^{2} &&\text{square 0.333333} \\
V_A = V_D &\approx \mathbf{0.1111}
\end{aligned}$$

$$\begin{aligned}
\sigma^2 &= V_A + V_B + V_D &&\text{put the values in} \\
\sigma^2 &= 0.1111 + 2.7778 + 0.1111 &&\text{add 2.7778} \\
\sigma^2 &= 2.8889 + 0.1111 &&\text{add} \\
\sigma^2 &= \mathbf{3}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
Z &= \frac{T - T_e}{\sqrt{\sigma^2}} &&\text{put the values in} \\
Z &= \frac{14 - 11}{\sqrt{3}} &&\text{subtract on top} \\
Z &= \frac{3}{\sqrt{3}} &&\text{take the square root} \\
Z &= \frac{3}{1.73205} &&\text{divide} \\
Z &\approx \mathbf{1.73}
\end{aligned}$$

This earns (2 marks).

From the table, $P = \Phi(1.73) = \mathbf{0.9582}$, about 96% (1 mark).

**Revise:** [[planning-and-scheduling/20-pert-2|PERT 2]].

</details>

### (c) What the 96% leaves out
<!-- q: open id="c2bd1fa6" marks="2" -->

Why is the real chance a little lower than the PERT answer? (2 marks)

<details><summary>Solution</summary>

PERT looked only at the critical path. The job is finished only when **every** path is finished (1 mark). If buying the pump runs very late, A-C-D could become the longest path, and the 96% ignores that (1 mark).

**Revise:** [[planning-and-scheduling/21-pert-3|PERT 3]].

</details>

## Question 3

Another contractor offers to build a water-tank stand. It costs ₦4,000 a day to keep the site open.

| Activity | After | Normal time (days) | Crash time (days) | Normal cost (₦) | Crash cost (₦) |
| --- | --- | --- | --- | --- | --- |
| A | - | 4 | 2 | 10,000 | 16,000 |
| B | A | 6 | 4 | 20,000 | 24,000 |
| C | A | 5 | 3 | 12,000 | 15,000 |
| D | B, C | 3 | 2 | 8,000 | 13,000 |

### (a) Slopes and the normal plan
<!-- q: open id="848ae94f" marks="5" -->

Find the cost slope of each activity, the normal duration, and the total cost of the normal plan. (5 marks)

<details><summary>Solution</summary>

**What we know:** the table, and ₦4,000 a day. **What we want:** the four slopes $= ?$, duration $= ?$, total cost $= ?$

$$\begin{aligned}
\text{Slope of A} &= \frac{C_c - C_n}{T_n - T_c} &&\text{put the values in} \\
\text{Slope of A} &= \frac{16000 - 10000}{4 - 2} &&\text{subtract on top} \\
\text{Slope of A} &= \frac{6000}{4 - 2} &&\text{subtract below} \\
\text{Slope of A} &= \frac{6000}{2} &&\text{divide} \\
\text{Slope of A} &= \mathbf{3{,}000 \text{ naira a day}}
\end{aligned}$$

$$\begin{aligned}
\text{Slope of B} &= \frac{C_c - C_n}{T_n - T_c} &&\text{put the values in} \\
\text{Slope of B} &= \frac{24000 - 20000}{6 - 4} &&\text{subtract on top} \\
\text{Slope of B} &= \frac{4000}{6 - 4} &&\text{subtract below} \\
\text{Slope of B} &= \frac{4000}{2} &&\text{divide} \\
\text{Slope of B} &= \mathbf{2{,}000 \text{ naira a day}}
\end{aligned}$$

$$\begin{aligned}
\text{Slope of C} &= \frac{C_c - C_n}{T_n - T_c} &&\text{put the values in} \\
\text{Slope of C} &= \frac{15000 - 12000}{5 - 3} &&\text{subtract on top} \\
\text{Slope of C} &= \frac{3000}{5 - 3} &&\text{subtract below} \\
\text{Slope of C} &= \frac{3000}{2} &&\text{divide} \\
\text{Slope of C} &= \mathbf{1{,}500 \text{ naira a day}}
\end{aligned}$$

$$\begin{aligned}
\text{Slope of D} &= \frac{C_c - C_n}{T_n - T_c} &&\text{put the values in} \\
\text{Slope of D} &= \frac{13000 - 8000}{3 - 2} &&\text{subtract on top} \\
\text{Slope of D} &= \frac{5000}{3 - 2} &&\text{subtract below} \\
\text{Slope of D} &= \frac{5000}{1} &&\text{divide} \\
\text{Slope of D} &= \mathbf{5{,}000 \text{ naira a day}}
\end{aligned}$$

The four slopes earn (2 marks).

Path A-B-D takes 4 + 6 + 3 = 13 days, and A-C-D takes 4 + 5 + 3 = 12 days. So the normal duration is **13 days** (1 mark).

$$\begin{aligned}
\text{Total} &= \text{sum of normal costs} + \text{site cost} \times \text{days} &&\text{put the values in} \\
\text{Total} &= 10000 + 20000 + 12000 + 8000 + 4000 \times 13 &&\text{multiply 4000 by 13} \\
\text{Total} &= 10000 + 20000 + 12000 + 8000 + 52{,}000 &&\text{add 20000} \\
\text{Total} &= 30{,}000 + 12000 + 8000 + 52{,}000 &&\text{add 12000} \\
\text{Total} &= 42{,}000 + 8000 + 52{,}000 &&\text{add 8000} \\
\text{Total} &= 50{,}000 + 52{,}000 &&\text{add} \\
\text{Total} &= \mathbf{102{,}000 \text{ naira}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[planning-and-scheduling/24-crashing-1|Crashing 1]].

</details>

### (b) The cheapest plan
<!-- q: open id="ca3faf50" marks="7" -->

Crash the project one day at a time. Show the total cost at each duration, and give the cheapest duration. (7 marks)

<details><summary>Solution</summary>

A day is worth buying only if it costs less than the ₦4,000 it saves.

| Step | What we crash | Extra cost | Duration | Direct cost | Site cost | Total |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | nothing | - | 13 | 50,000 | 52,000 | 102,000 |
| 1 | B, 1 day | 2,000 | 12 | 52,000 | 48,000 | 100,000 |
| 2 | A, 1 day | 3,000 | 11 | 55,000 | 44,000 | 99,000 |
| 3 | A, 1 day | 3,000 | 10 | 58,000 | 40,000 | 98,000 |
| 4 | B and C, 1 day each | 3,500 | 9 | 61,500 | 36,000 | **97,500** |
| 5 | D, 1 day | 5,000 | 8 | 66,500 | 32,000 | 98,500 |

- **Step 1:** B is the cheapest critical activity (1 mark).
- **Steps 2 and 3:** now both paths take 12 days. One day off must come from A, from D, or from B **and** C together. A is the cheapest at 3,000, and it can give 2 days (2 marks).
- **Step 4:** A is finished. B and C together cost 2,000 + 1,500 = 3,500, which is still less than 4,000 (2 marks).
- **Step 5:** only D is left, at 5,000. That is more than it saves, so stop (1 mark).

The cheapest plan is **9 days at ₦97,500** (1 mark).

**Revise:** [[planning-and-scheduling/25-crashing-2|Crashing 2]].

</details>

### (c) The total cost curve
<!-- q: sketch id="9ba9fbf5" marks="3" -->

A project's total cost is ₦102,000 at 13 days, ₦100,000 at 12, ₦99,000 at 11, ₦98,000 at 10, ₦97,500 at 9 and ₦98,500 at 8. Sketch total cost against duration, and mark the best point. (3 marks)

<details><summary>Solution</summary>

![Total cost against duration. It falls from 102,000 naira at 13 days to 97,500 at 9 days, then rises to 98,500 at 8 days](../../planning-and-scheduling/images/ssg521-m1-crash.svg)

**What to check in your drawing:**

- Duration is across and total cost is up, both with their units (1 mark).
- The six points are in the right places, and joined (1 mark).
- The lowest point, 9 days, is marked, and the curve rises on both sides of it (1 mark).

**Revise:** [[planning-and-scheduling/24-crashing-1|Crashing 1]].

</details>

## Question 4

### (a) A bigger water plant
<!-- q: open id="e9d4d196" marks="4" -->

A small water plant treats 500 m³ a day and cost ₦80 million. Estimate the cost of a plant that treats 800 m³ a day. Use the capacity exponent $n = 0.6$. (4 marks)

<details><summary>Solution</summary>

**What we know:** $C_1 =$ ₦80 million, $Q_1 = 500$ m³/day, $Q_2 = 800$ m³/day, $n = 0.6$. **What we want:** $C_2 = ?$

$$\begin{aligned}
C_2 &= C_1 \times \left(\frac{Q_2}{Q_1}\right)^n &&\text{put the values in} \\
C_2 &= 80 \times \left(\frac{800}{500}\right)^{0.6} &&\text{divide 800 by 500} \\
C_2 &= 80 \times 1.6^{0.6} &&\text{work out the power} \\
C_2 &= 80 \times 1.32578 &&\text{multiply} \\
C_2 &\approx \mathbf{106.1 \text{ million naira}}
\end{aligned}$$

The formula and the values earn (2 marks), and the answer (2 marks).

**Revise:** [[engineering-economics/20-cost-estimation-2|Cost Estimation 2]].

</details>

### (b) The same plant at today's prices
<!-- q: open id="57b5b239" marks="3" -->

A plant was estimated at ₦106 million using prices from a year when the price index was 120. The index is now 150. What is the estimate at today's prices? (3 marks)

<details><summary>Solution</summary>

**What we know:** $C_\text{old} =$ ₦106 million, $I_\text{old} = 120$, $I_\text{new} = 150$. **What we want:** $C_\text{new} = ?$

$$\begin{aligned}
C_\text{new} &= C_\text{old} \times \frac{I_\text{new}}{I_\text{old}} &&\text{put the values in} \\
C_\text{new} &= 106 \times \frac{150}{120} &&\text{divide} \\
C_\text{new} &= 106 \times 1.25 &&\text{multiply} \\
C_\text{new} &= \mathbf{132.5 \text{ million naira}}
\end{aligned}$$

The formula and the values earn (2 marks), and the answer (1 mark).

**Revise:** [[engineering-economics/20-cost-estimation-2|Cost Estimation 2]].

</details>

### (c) The eighth pump house
<!-- q: open id="089e99de" marks="3" -->

The first pump house takes a crew 200 hours. The crew follows an 80% learning curve. How long should the eighth one take? (3 marks)

<details><summary>Solution</summary>

**What we know:** first unit $a = 200$ hours, rate $r = 0.8$. Going 1, 2, 4, 8 is 3 doublings (1 mark). **What we want:** hours for unit 8 $= ?$

$$\begin{aligned}
\text{Hours} &= a \times r^{\text{doublings}} &&\text{put the values in} \\
\text{Hours} &= 200 \times 0.8^{3} &&\text{cube 0.8} \\
\text{Hours} &= 200 \times 0.512 &&\text{multiply} \\
\text{Hours} &= \mathbf{102.4 \text{ hours}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[engineering-economics/21-cost-estimation-3|Cost Estimation 3]].

</details>

### (d) Three ways to estimate
<!-- q: open id="76bf788f" marks="5" -->

A state wants to know what a new hospital will cost. Explain how you could estimate it by (i) expert judgement, (ii) analogy and (iii) detailed estimation. Say which is quickest and which is most accurate. (5 marks)

<details><summary>Solution</summary>

1. **Expert judgement**: ask people who have built hospitals before, and combine their answers (1 mark).
2. **Analogy**: take the cost of a similar finished hospital, and adjust it for size and for prices (1 mark).
3. **Detailed estimation**: list every part of the building, price each one, and add them (1 mark).

**Quickest:** expert judgement, because it needs no design (1 mark). **Most accurate:** detailed estimation, because nothing is left out, but it needs a complete design first (1 mark).

**Revise:** [[engineering-economics/19-cost-estimation-1|Cost Estimation 1]], [[engineering-economics/20-cost-estimation-2|Cost Estimation 2]].

</details>

## Question 5

A small building job lasts 9 days. A, B and C are critical, and D and E can move.

| Activity | Days it takes | Workers each day | Earliest start (end of day) | Latest finish (end of day) |
| --- | --- | --- | --- | --- |
| A | 3 | 4 | 0 | 3 |
| B | 4 | 3 | 3 | 7 |
| C | 2 | 2 | 7 | 9 |
| D | 2 | 2 | 0 | 7 |
| E | 2 | 3 | 0 | 9 |

### (a) The workers needed each day
<!-- q: open id="c5a420f1" marks="6" -->

Start every activity as early as possible. Find the number of workers needed on each day, and the peak. Then find the total worker-days. (6 marks)

<details><summary>Solution</summary>

**What we want:** workers each day $= ?$, peak $= ?$, worker-days $= ?$

| Days | Running | Workers |
| --- | --- | --- |
| 1 and 2 | A, D, E | 4 + 2 + 3 = **9** |
| 3 | A | **4** |
| 4 to 7 | B | **3** |
| 8 and 9 | C | **2** |

The table earns (3 marks). The peak is **9 workers**, on days 1 and 2 (1 mark).

$$\begin{aligned}
\text{Worker-days} &= \text{sum of (days} \times \text{workers)} &&\text{put the values in} \\
\text{Worker-days} &= 3 \times 4 + 4 \times 3 + 2 \times 2 + 2 \times 2 + 2 \times 3 &&\text{multiply 3 by 4} \\
\text{Worker-days} &= 12 + 4 \times 3 + 2 \times 2 + 2 \times 2 + 2 \times 3 &&\text{multiply 4 by 3} \\
\text{Worker-days} &= 12 + 12 + 2 \times 2 + 2 \times 2 + 2 \times 3 &&\text{multiply 2 by 2} \\
\text{Worker-days} &= 12 + 12 + 4 + 2 \times 2 + 2 \times 3 &&\text{multiply 2 by 2} \\
\text{Worker-days} &= 12 + 12 + 4 + 4 + 2 \times 3 &&\text{multiply 2 by 3} \\
\text{Worker-days} &= 12 + 12 + 4 + 4 + 6 &&\text{add 12} \\
\text{Worker-days} &= 24 + 4 + 4 + 6 &&\text{add 4} \\
\text{Worker-days} &= 28 + 4 + 6 &&\text{add 4} \\
\text{Worker-days} &= 32 + 6 &&\text{add} \\
\text{Worker-days} &= \mathbf{38 \text{ worker-days}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[planning-and-scheduling/27-resources-1|Resources 1]].

</details>

### (b) Smoothing the peak
<!-- q: open id="ce6da11f" marks="6" -->

Move D and E inside their float so that the peak is as low as possible and the job still ends on day 9. Give the new daily numbers, and draw them. (6 marks)

<details><summary>Solution</summary>

A, B and C can't move, so days 1 to 3 already need 4 workers, days 4 to 7 need 3, and days 8 and 9 need 2.

- **E** needs 3 workers. The quietest days are 8 and 9, where only C runs: 2 + 3 = 5 (1 mark).
- **D** needs 2 workers and must finish by day 7. Put it beside B, on days 4 and 5: 3 + 2 = 5 (1 mark).

| Days | Running | Workers |
| --- | --- | --- |
| 1 to 3 | A | 4 |
| 4 and 5 | B, D | 5 |
| 6 and 7 | B | 3 |
| 8 and 9 | C, E | 5 |

The new peak is **5 workers**, down from 9 (2 marks).

![Workers needed each day before and after smoothing. Before, days 1 and 2 need 9. After, no day needs more than 5](../../planning-and-scheduling/images/ssg521-m1-smooth.svg)

**What to check in your drawing** (2 marks): nine days across, workers up, and no bar above 5.

**Revise:** [[planning-and-scheduling/29-smoothing-and-levelling|Smoothing and Levelling]].

</details>

### (c) Smoothing or levelling?
<!-- q: open id="0bb40db8" marks="3" -->

What is the difference between resource smoothing and resource levelling? Which one did we just do? (3 marks)

<details><summary>Solution</summary>

- **Smoothing** keeps the end date. Activities move only inside their float (1 mark).
- **Levelling** keeps to the workers you have. If there aren't enough, the end date may move later (1 mark).

We kept day 9, so it was **smoothing** (1 mark).

**Revise:** [[planning-and-scheduling/29-smoothing-and-levelling|Smoothing and Levelling]].

</details>

## Question 6

### (a) Halfway through the borehole
<!-- q: open id="fb18ee02" marks="7" -->

The borehole's budget is ₦3,000,000. By today, ₦1,500,000 worth of work was planned. The work really done was budgeted at ₦1,200,000, and ₦1,350,000 has been spent. Find SV, CV, SPI and CPI, and say in plain words how the project is doing. (7 marks)

<details><summary>Solution</summary>

**What we know:** $PV =$ ₦1,500,000, $EV =$ ₦1,200,000, $AC =$ ₦1,350,000. **What we want:** $SV = ?$, $CV = ?$, $SPI = ?$, $CPI = ?$

$$\begin{aligned}
SV &= EV - PV &&\text{put the values in} \\
SV &= 1200000 - 1500000 &&\text{subtract} \\
SV &= \mathbf{-300{,}000 \text{ naira}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
CV &= EV - AC &&\text{put the values in} \\
CV &= 1200000 - 1350000 &&\text{subtract} \\
CV &= \mathbf{-150{,}000 \text{ naira}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
SPI &= \frac{EV}{PV} &&\text{put the values in} \\
SPI &= \frac{1200000}{1500000} &&\text{divide} \\
SPI &= \mathbf{0.8}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
CPI &= \frac{EV}{AC} &&\text{put the values in} \\
CPI &= \frac{1200000}{1350000} &&\text{divide} \\
CPI &\approx \mathbf{0.89}
\end{aligned}$$

This earns (1 mark).

Only 80% of the planned work is done, so it is **behind schedule** (1 mark). Each naira spent has given only 89 kobo of work, so it is **over budget** (1 mark). The manager should find out why before spending more, starting with the critical activities (1 mark).

**Revise:** [[planning-and-scheduling/39-earned-value|Earned Value]].

</details>

### (b) Partnering with the pump supplier
<!-- q: open id="664ec170" marks="4" -->

What is partnering? Give three things the contractor and the pump supplier could agree on as partners. (4 marks)

<details><summary>Solution</summary>

> **Partnering is a working relationship, on top of the contract, in which the parties share objectives, communicate openly and solve problems together before they become disputes.**

The definition earns (1 mark). Any three of these earn (3 marks), 1 each:

1. **Shared objectives**, in writing: the right pump, on site by the agreed day.
2. **Early warning**: the supplier calls the moment a delivery may be late.
3. **Regular updates**, both ways, every week.
4. **An escalation ladder**: who settles a disagreement first, and who next.

**Revise:** [[planning-and-scheduling/42-partnering|Partnering]].

</details>

### (c) Closing the job
<!-- q: open id="5c7ff3cb" marks="4" -->

The pump works, but the school finds a leaking tap. Put these in the right order, and say why the order matters: sign the acceptance, list the snag with an owner and a date, record the lessons learned, fix the snag. (4 marks)

<details><summary>Solution</summary>

1. List the snag, with an owner and a date.
2. Fix the snag.
3. Sign the acceptance.
4. Record the lessons learned.

The right order earns (2 marks). If the school signs first, the contractor has no reason to hurry back, and the leak becomes the school's problem (1 mark). Lessons come before the team scatters, or they are lost (1 mark).

**Revise:** [[planning-and-scheduling/43-project-closure|Project Closure]].

</details>

## About this mock exam

We hold no past paper for SSG 521, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three SSG 521 mocks together touch every topic on the course page. Every number is checked, and every picture drawn, by `scripts/diagrams/ssg521_mocks.py`.
