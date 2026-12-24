---
id: 0693e599-1238-5a3d-9ca7-e616f54fd2f9
kind: exam
minutes: 150
choose: 3
---

# SSG 513 Mock Exam 3: The 2023/24 Paper

This is the real 2023/2024 SSG 513 (Techniques of Planning and Scheduling) exam, set out as a timed paper. Take it after Mock 2. Sit it closed book, on paper, with a calculator and a normal table, in one go.

**Instructions:** answer **Question 1 and any other two questions**. Question 1 carries 40 marks and the others 30 each, so the paper is out of 100 marks. Time allowed: **2 hours 30 minutes**. Show all your working, because most of the marks are for the steps. Draw neat diagrams where a question asks for one. The app counts your best three questions, so answer Question 1: it is worth the most. Worked answers open after you submit; mark your long answers against them honestly.

## Question 1

### (a) Why resources are constrained
<!-- q: open id="c78dddb0" marks="4" -->

Discuss the significance of resource-constraining in project scheduling. (4 marks)

<details><summary>Solution</summary>

CPM lets every activity start as soon as the ones before it finish. It never asks if there are enough people or machines.

- **Resources decide the real start time.** If two jobs need the one crane, one of them must wait, even when the network says they can run together (1 mark).
- **It keeps the plan possible.** A plan that needs six workers on a day when you have four can't be carried out (1 mark).
- **It shows the true finish date.** The project usually takes longer once activities wait for each other, and the client should know that early (1 mark).
- **It shows where to spend.** You can see which resource is holding the project up, and decide if hiring one more is worth it (1 mark).

**Revise:** [[planning-and-scheduling/28-resources-2|28 — Resources 2]].

</details>

### (b) Crashing the software project
<!-- q: open id="32edc8ae" marks="36" -->

A software development project in Main One Cable networks, with a fixed cost of ₦100,000, is described by the table below.

| Activity | Predecessor | Normal time (days) | Crash time (days) | Normal cost (₦'000) | Crash cost (₦'000) |
| --- | --- | --- | --- | --- | --- |
| A | - | 5 | 4 | 100 | 200 |
| B | A | 3 | 2 | 300 | 350 |
| C | A | 2 | 1 | 200 | 325 |
| D | B, C | 2 | 1 | 250 | 300 |
| E | C | 1 | 1 | 400 | 400 |
| F | D | 4 | 2 | 500 | 900 |
| G | E | 4 | 2 | 150 | 350 |

(i) Draw the arrow diagram and compute the normal project cost. (7 marks)

(ii) Identify the critical path and compute the normal project duration. (6 marks)

(iii) Compute the cost slope for each activity per day and determine the full crash project duration. Indicate the new critical path. (8 marks)

(iv) Use a crashing algorithm to determine the project duration which results in minimum total cost of the project. Compare the total costs in (iii) and (iv) above. (15 marks)

<details><summary>Solution</summary>

All money below is in thousands of naira. The paper doesn't say if the fixed cost is per day. Read it as **₦100,000 per day**, because a single payment would never make crashing worth it, and write that down in your answer.

**(i) Arrow diagram and normal cost (7 marks).** D waits for both B and C, but E waits for C only. A dummy arrow from the end of C to the start of D shows this.

![Arrow diagram of the software project: a dummy runs from event 3 to event 4 so that D waits for both B and C; A-B-D-F is critical at 14 days](../../planning-and-scheduling/images/ssg513-software-aoa.svg)

$$\begin{aligned}
\text{Direct} &= C_A + C_B + C_C + C_D + C_E + C_F + C_G &&\text{put the normal costs in} \\
\text{Direct} &= 100 + 300 + 200 + 250 + 400 + 500 + 150 &&\text{add} \\
\text{Direct} &= \mathbf{1{,}900}
\end{aligned}$$

The activities cost **₦1,900,000**. With 14 days of fixed cost, found in (ii), the whole project costs:

$$\begin{aligned}
\text{Total} &= \text{direct} + (100 \times \text{days}) &&\text{put the values in} \\
\text{Total} &= 1{,}900 + (100 \times 14) &&\text{multiply} \\
\text{Total} &= 1{,}900 + 1{,}400 &&\text{add} \\
\text{Total} &= \mathbf{3{,}300}
\end{aligned}$$

That is **₦3,300,000**.

**(ii) Critical path and normal duration (6 marks).** There are three paths:

- A-B-D-F: $5 + 3 + 2 + 4 = 14$ days
- A-C-D-F: $5 + 2 + 2 + 4 = 13$ days
- A-C-E-G: $5 + 2 + 1 + 4 = 12$ days

The longest is critical: **A-B-D-F, 14 days**.

**(iii) Cost slopes and full crash (8 marks).** Activity A in full:

$$\begin{aligned}
\text{Slope} &= \frac{\text{crash cost} - \text{normal cost}}{\text{normal time} - \text{crash time}} &&\text{put the values in} \\
\text{Slope} &= \frac{200 - 100}{5 - 4} &&\text{subtract, top and bottom} \\
\text{Slope} &= \frac{100}{1} &&\text{divide} \\
\text{Slope} &= 100\text{ per day}
\end{aligned}$$

| Activity | Extra cost (₦'000) | Days saved | Slope (₦'000 per day) |
| --- | --- | --- | --- |
| A | 200 - 100 = 100 | 5 - 4 = 1 | 100 ÷ 1 = **100** |
| B | 350 - 300 = 50 | 3 - 2 = 1 | 50 ÷ 1 = **50** |
| C | 325 - 200 = 125 | 2 - 1 = 1 | 125 ÷ 1 = **125** |
| D | 300 - 250 = 50 | 2 - 1 = 1 | 50 ÷ 1 = **50** |
| E | 400 - 400 = 0 | 1 - 1 = 0 | can't be crashed |
| F | 900 - 500 = 400 | 4 - 2 = 2 | 400 ÷ 2 = **200** |
| G | 350 - 150 = 200 | 4 - 2 = 2 | 200 ÷ 2 = **100** |

Now put every activity at its crash time:

- A-B-D-F: $4 + 2 + 1 + 2 = 9$ days
- A-C-D-F: $4 + 1 + 1 + 2 = 8$ days
- A-C-E-G: $4 + 1 + 1 + 2 = 8$ days

The full crash duration is **9 days**. The critical path is still **A-B-D-F**.

**(iv) The cheapest duration (15 marks).** Each round, save one day in the cheapest way that shortens *every* longest path. Stop when a day costs more than the ₦100,000 it saves.

**Round 1, to 13 days.** Only A-B-D-F is critical. B and D are the cheapest on it, at 50. Crash B by one day.

$$\begin{aligned}
\text{Total} &= \text{direct} + (100 \times \text{days}) &&\text{put the values in} \\
\text{Total} &= (1{,}900 + 50) + (100 \times 13) &&\text{add the bracket} \\
\text{Total} &= 1{,}950 + (100 \times 13) &&\text{multiply} \\
\text{Total} &= 1{,}950 + 1{,}300 &&\text{add} \\
\text{Total} &= 3{,}250
\end{aligned}$$

**Round 2, to 12 days.** A-B-D-F and A-C-D-F are now both 13 days. D is on both, and costs 50. Crash D by one day.

$$\begin{aligned}
\text{Total} &= \text{direct} + (100 \times \text{days}) &&\text{put the values in} \\
\text{Total} &= (1{,}950 + 50) + (100 \times 12) &&\text{add the bracket} \\
\text{Total} &= 2{,}000 + (100 \times 12) &&\text{multiply} \\
\text{Total} &= 2{,}000 + 1{,}200 &&\text{add} \\
\text{Total} &= 3{,}200
\end{aligned}$$

**Round 3, to 11 days.** All three paths are now 12 days. A is on all of them, and costs 100. Crash A by one day.

$$\begin{aligned}
\text{Total} &= \text{direct} + (100 \times \text{days}) &&\text{put the values in} \\
\text{Total} &= (2{,}000 + 100) + (100 \times 11) &&\text{add the bracket} \\
\text{Total} &= 2{,}100 + (100 \times 11) &&\text{multiply} \\
\text{Total} &= 2{,}100 + 1{,}100 &&\text{add} \\
\text{Total} &= 3{,}200
\end{aligned}$$

That day cost 100 and saved 100, so the total is the same.

**Round 4, to 10 days.** A, B and D can't go any lower. Only F can shorten A-B-D-F, at 200. A-C-E-G needs a day too, and G is the cheapest, at 100. Crash F and G together for 300.

$$\begin{aligned}
\text{Total} &= \text{direct} + (100 \times \text{days}) &&\text{put the values in} \\
\text{Total} &= (2{,}100 + 300) + (100 \times 10) &&\text{add the bracket} \\
\text{Total} &= 2{,}400 + (100 \times 10) &&\text{multiply} \\
\text{Total} &= 2{,}400 + 1{,}000 &&\text{add} \\
\text{Total} &= 3{,}400
\end{aligned}$$

The total has gone up, so stop looking for the cheapest. One more day of F and G reaches 9 days, the shortest possible.

| Days | Crashed | Direct (₦'000) | Fixed (₦'000) | Total (₦'000) |
| --- | --- | --- | --- | --- |
| 14 | none | 1,900 | 1,400 | 3,300 |
| 13 | B | 1,950 | 1,300 | 3,250 |
| 12 | D | 2,000 | 1,200 | 3,200 |
| 11 | A | 2,100 | 1,100 | 3,200 |
| 10 | F+G | 2,400 | 1,000 | 3,400 |
| 9 | F+G | 2,700 | 900 | 3,600 |

![Total, direct and indirect cost against duration for the software project from 9 to 14 days: total cost is lowest at 3,200, at both 11 and 12 days](../../planning-and-scheduling/images/ps-crash-software.svg)

The minimum total cost is **₦3,200,000, at 12 days**. Finishing in 11 days costs the same.

**Comparing (iii) and (iv).** With every activity crashed, the direct cost is the sum of the crash costs:

$$\begin{aligned}
\text{Total} &= \text{crash costs} + (100 \times \text{days}) &&\text{put the values in} \\
\text{Total} &= (200 + 350 + 325 + 300 + 400 + 900 + 350) + (100 \times 9) &&\text{add the bracket} \\
\text{Total} &= 2{,}825 + (100 \times 9) &&\text{multiply} \\
\text{Total} &= 2{,}825 + 900 &&\text{add} \\
\text{Total} &= 3{,}725
\end{aligned}$$

Full crash costs ₦3,725,000. That is **₦525,000 more** than the cheapest plan, for three days less. Even if you leave C alone, because 9 days doesn't need it, the 9-day plan still costs ₦3,600,000. The fastest plan is not the cheapest one.

**Revise:** [[planning-and-scheduling/26-crashing-3|26 — Crashing 3]].

</details>

## Question 2

### (a) Resource short notes
<!-- q: open id="2e7cae71" marks="8" -->

Write short notes on: (i) resource scheduling; (ii) resource allocation; (iii) resource loading; (iv) workload. (8 marks)

<details><summary>Solution</summary>

- **Resource scheduling:** fixing the start and finish times of activities so that you never need more of a resource than you have, or so that the need is as even as possible (2 marks).
- **Resource allocation:** giving each activity the resources it needs, in the right amount and at the right time. For example, two workers to dig from day 0 to day 3 (2 marks).
- **Resource loading:** the amount of a resource the whole project needs in each period. Drawn as bars, day by day, it shows the busiest day (2 marks).
- **Workload:** the total work done, which is the time worked multiplied by the hours per day. It is counted in person-hours (2 marks).

**Revise:** [[planning-and-scheduling/27-resources-1|27 — Resources 1]].

</details>

### (b) Four precedence relationships
<!-- q: open id="a2fc32ec" marks="8" -->

List four dependency relationships between activities in precedence diagramming. (8 marks)

<details><summary>Solution</summary>

Call the first activity A and the next one B. The first letter is about A and the second is about B.

1. **Finish to start (FS):** B can't start until A finishes. Pour the concrete, then build on it (2 marks).
2. **Start to start (SS):** B can't start until A starts. Once digging starts, laying the pipe behind it can start (2 marks).
3. **Finish to finish (FF):** B can't finish until A finishes. Testing can't end until the coding ends (2 marks).
4. **Start to finish (SF):** B can't finish until A starts. The night guard can't leave until the day guard's shift starts (2 marks).

![Four pairs of bars on a timeline: finish to start has B beginning when A ends; start to start has B beginning when A begins; finish to finish has B ending when A ends; and start to finish has B ending when A begins](../../planning-and-scheduling/images/ps-precedence-types.svg)

**Don't mix these up** with mandatory, discretionary, external and internal. Those are the *reasons* for a link. A precedence diagram asks *which ends* of the two activities are joined.

**Revise:** [[planning-and-scheduling/12-precedence-relationships-1|12 — Precedence Relationships 1]].

</details>

### (c) The A to D crash table
<!-- q: open id="35c33539" marks="14" -->

The network information for a small construction project is given below.

| Activity | Predecessor | Normal time (days) | Crash time (days) | Normal cost (₦) | Crash cost (₦) |
| --- | --- | --- | --- | --- | --- |
| A | - | 4 | 2 | 4,000 | 14,000 |
| B | A | 8 | 5 | 1,000 | 11,000 |
| C | A | 5 | 4 | 4,000 | 18,000 |
| D | C | 5 | 3 | 2,000 | 13,000 |

(i) Plot the arrow diagram and determine the normal duration of the project. (6 marks)

(ii) Compute the cost slope for each activity. (5 marks)

(iii) Calculate the normal total cost of the project, given a fixed cost of ₦3,500 per day. (3 marks)

<details><summary>Solution</summary>

**(i) Arrow diagram and normal duration (6 marks).** B and C both start when A finishes, and D follows C.

![Arrow diagram: A from 1 to 2, C from 2 to 3, D from 3 to 4 and B from 2 to 4; A-C-D is critical at 14 days](../../planning-and-scheduling/images/ssg513-abcd.svg)

$$\begin{aligned}
\text{A-C-D} &= T_A + T_C + T_D &&\text{put the values in} \\
\text{A-C-D} &= 4 + 5 + 5 &&\text{add} \\
\text{A-C-D} &= \mathbf{14}\text{ days}
\end{aligned}$$

$$\begin{aligned}
\text{A-B} &= T_A + T_B &&\text{put the values in} \\
\text{A-B} &= 4 + 8 &&\text{add} \\
\text{A-B} &= 12\text{ days}
\end{aligned}$$

The longer path decides, so the normal duration is **14 days** and A-C-D is critical.

**(ii) Cost slopes (5 marks).** The cost slope is the extra money you pay to save one day.

$$\begin{aligned}
\text{Slope of A} &= \frac{\text{crash cost} - \text{normal cost}}{\text{normal time} - \text{crash time}} &&\text{put the values in} \\
\text{Slope of A} &= \frac{14{,}000 - 4{,}000}{4 - 2} &&\text{subtract, top and bottom} \\
\text{Slope of A} &= \frac{10{,}000}{2} &&\text{divide} \\
\text{Slope of A} &= ₦\mathbf{5{,}000}\text{ per day}
\end{aligned}$$

$$\begin{aligned}
\text{Slope of B} &= \frac{\text{crash cost} - \text{normal cost}}{\text{normal time} - \text{crash time}} &&\text{put the values in} \\
\text{Slope of B} &= \frac{11{,}000 - 1{,}000}{8 - 5} &&\text{subtract, top and bottom} \\
\text{Slope of B} &= \frac{10{,}000}{3} &&\text{divide} \\
\text{Slope of B} &\approx ₦\mathbf{3{,}333}\text{ per day}
\end{aligned}$$

$$\begin{aligned}
\text{Slope of C} &= \frac{\text{crash cost} - \text{normal cost}}{\text{normal time} - \text{crash time}} &&\text{put the values in} \\
\text{Slope of C} &= \frac{18{,}000 - 4{,}000}{5 - 4} &&\text{subtract, top and bottom} \\
\text{Slope of C} &= \frac{14{,}000}{1} &&\text{divide} \\
\text{Slope of C} &= ₦\mathbf{14{,}000}\text{ per day}
\end{aligned}$$

$$\begin{aligned}
\text{Slope of D} &= \frac{\text{crash cost} - \text{normal cost}}{\text{normal time} - \text{crash time}} &&\text{put the values in} \\
\text{Slope of D} &= \frac{13{,}000 - 2{,}000}{5 - 3} &&\text{subtract, top and bottom} \\
\text{Slope of D} &= \frac{11{,}000}{2} &&\text{divide} \\
\text{Slope of D} &= ₦\mathbf{5{,}500}\text{ per day}
\end{aligned}$$

**(iii) Normal total cost (3 marks).**

$$\begin{aligned}
\text{Direct} &= C_A + C_B + C_C + C_D &&\text{put the normal costs in} \\
\text{Direct} &= 4{,}000 + 1{,}000 + 4{,}000 + 2{,}000 &&\text{add} \\
\text{Direct} &= ₦11{,}000
\end{aligned}$$

$$\begin{aligned}
\text{Total} &= \text{direct} + (\text{fixed cost per day} \times \text{days}) &&\text{put the values in} \\
\text{Total} &= 11{,}000 + (3{,}500 \times 14) &&\text{multiply} \\
\text{Total} &= 11{,}000 + 49{,}000 &&\text{add} \\
\text{Total} &= ₦\mathbf{60{,}000}
\end{aligned}$$

**Revise:** [[planning-and-scheduling/25-crashing-2|25 — Crashing 2]].

</details>

## Question 3

### (a) Rolling wave planning
<!-- q: open id="ed779f74" marks="4" -->

What do you understand by rolling wave planning? (4 marks)

<details><summary>Solution</summary>

**Rolling wave planning means planning the near work in detail and the far work only roughly, then adding detail as the project moves forward.**

- **How it works:** next month's work is broken into full activities. Work that is a year away stays as one big work package (2 marks).
- **Why it is used:** you don't know enough about the far work yet, so a detailed plan for it would only be a guess (1 mark).
- **Example:** in a three-year estate, this month's site clearing is planned day by day, but the finishes of the last houses wait until buyers choose them (1 mark).

**Revise:** [[planning-and-scheduling/07-rolling-wave-planning-and-reserves|07 — Rolling Wave Planning and Reserves]].

</details>

### (b) Two kinds of reserve
<!-- q: open id="69e5e444" marks="3" -->

Differentiate between a management reserve and a contingency reserve. (3 marks)

<details><summary>Solution</summary>

| | Contingency reserve | Management reserve |
| --- | --- | --- |
| **What it covers** | risks you already know about, such as rain (1 mark) | surprises nobody saw coming |
| **Where it sits** | inside the baseline, the approved plan (1 mark) | outside the baseline |
| **Who can use it** | the project manager (1 mark) | senior management must approve it |

Each row is one difference, so give both sides of it to earn its mark.

**Revise:** [[planning-and-scheduling/07-rolling-wave-planning-and-reserves|07 — Rolling Wave Planning and Reserves]].

</details>

### (c) The Craneburg network
<!-- q: open id="127a5bf8" marks="23" -->

The work breakdown structure for a small construction project in Craneburg Construction Company is described by the activity table below. Durations are in days.

| Activity | 1-2 | 1-3 | 1-4 | 2-4 | 3-5 | 3-6 | 4-6 | 4-7 | 4-8 | 5-6 | 6-8 | 6-9 | 7-8 | 8-9 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Duration | 0 | 11 | 6 | 5 | 7 | 5 | 9 | 10 | 12 | 2 | 8 | 12 | 4 | 8 |

(i) Draw the activity-on-arrow diagram for the project. (6 marks)

(ii) Identify the critical path and compute the project duration. (4 marks)

(iii) Using both the forward and backward pass, compute the earliest and latest times (ES, EF, LS, LF). (13 marks)

<details><summary>Solution</summary>

**(i) Arrow diagram (6 marks).** Activity 1-2 takes no time, so it is a dashed dummy.

![An arrow network with events 1 to 9 and their earliest and latest times; the critical path 1-3-5-6-8-9 is orange and takes 36 days, and 1-2 is a dashed dummy](../../planning-and-scheduling/images/ps-aoa-craneburg.svg)

**(ii) Critical path and duration (4 marks).** The longest path is **1-3-5-6-8-9**.

$$\begin{aligned}
T &= d_{13} + d_{35} + d_{56} + d_{68} + d_{89} &&\text{put the values in} \\
T &= 11 + 7 + 2 + 8 + 8 &&\text{add} \\
T &= \mathbf{36}\text{ days}
\end{aligned}$$

**(iii) Earliest and latest times.**

**Forward pass (5 marks).** An event happens when the last arrow into it finishes, so take the biggest sum. Event 6 has three arrows coming in:

$$\begin{aligned}
E_6 &= \max(E_3 + d_{36},\; E_4 + d_{46},\; E_5 + d_{56}) &&\text{put the values in} \\
E_6 &= \max(11 + 5,\; 6 + 9,\; 18 + 2) &&\text{add} \\
E_6 &= \max(16,\; 15,\; 20) &&\text{take the biggest} \\
E_6 &= 20
\end{aligned}$$

**Backward pass (5 marks).** Start from 36 at event 9 and go back. An event must happen in time for every arrow leaving it, so take the smallest answer. Event 6 has two arrows going out:

$$\begin{aligned}
L_6 &= \min(L_8 - d_{68},\; L_9 - d_{69}) &&\text{put the values in} \\
L_6 &= \min(28 - 8,\; 36 - 12) &&\text{subtract} \\
L_6 &= \min(20,\; 24) &&\text{take the smallest} \\
L_6 &= 20
\end{aligned}$$

| Event | Earliest time | Latest time |
| --- | --- | --- |
| 1 | $0$ | $\min(6 - 0, 11 - 11, 11 - 6) = 0$ |
| 2 | $0 + 0 = 0$ | $11 - 5 = 6$ |
| 3 | $0 + 11 = 11$ | $\min(18 - 7, 20 - 5) = 11$ |
| 4 | $\max(0 + 6, 0 + 5) = 6$ | $\min(20 - 9, 24 - 10, 28 - 12) = 11$ |
| 5 | $11 + 7 = 18$ | $20 - 2 = 18$ |
| 6 | $\max(11 + 5, 6 + 9, 18 + 2) = 20$ | $\min(28 - 8, 36 - 12) = 20$ |
| 7 | $6 + 10 = 16$ | $28 - 4 = 24$ |
| 8 | $\max(6 + 12, 20 + 8, 16 + 4) = 28$ | $36 - 8 = 28$ |
| 9 | $\max(20 + 12, 28 + 8) = 36$ | $36$ |

**Activity times (3 marks).** Every activity uses the times of the events at its two ends. Activity 4-7 in full:

$$\begin{aligned}
ES &= E_4 &&\text{put the value in} \\
ES &= 6
\end{aligned}$$

$$\begin{aligned}
EF &= ES + d &&\text{put the values in} \\
EF &= 6 + 10 &&\text{add} \\
EF &= 16
\end{aligned}$$

$$\begin{aligned}
LF &= L_7 &&\text{put the value in} \\
LF &= 24
\end{aligned}$$

$$\begin{aligned}
LS &= LF - d &&\text{put the values in} \\
LS &= 24 - 10 &&\text{subtract} \\
LS &= 14
\end{aligned}$$

$$\begin{aligned}
\text{Float} &= LS - ES &&\text{put the values in} \\
\text{Float} &= 14 - 6 &&\text{subtract} \\
\text{Float} &= 8
\end{aligned}$$

| Activity | Duration | ES | EF | LS | LF | Float |
| --- | --- | --- | --- | --- | --- | --- |
| 1-2 | 0 | 0 | 0 | 6 | 6 | 6 |
| **1-3** | 11 | 0 | 11 | 0 | 11 | 0 |
| 1-4 | 6 | 0 | 6 | 5 | 11 | 5 |
| 2-4 | 5 | 0 | 5 | 6 | 11 | 6 |
| **3-5** | 7 | 11 | 18 | 11 | 18 | 0 |
| 3-6 | 5 | 11 | 16 | 15 | 20 | 4 |
| 4-6 | 9 | 6 | 15 | 11 | 20 | 5 |
| 4-7 | 10 | 6 | 16 | 14 | 24 | 8 |
| 4-8 | 12 | 6 | 18 | 16 | 28 | 10 |
| **5-6** | 2 | 18 | 20 | 18 | 20 | 0 |
| **6-8** | 8 | 20 | 28 | 20 | 28 | 0 |
| 6-9 | 12 | 20 | 32 | 24 | 36 | 4 |
| 7-8 | 4 | 16 | 20 | 24 | 28 | 8 |
| **8-9** | 8 | 28 | 36 | 28 | 36 | 0 |

The activities in bold have no float, so they are critical.

**Revise:** [[planning-and-scheduling/16-critical-path-method-3|16 — Critical Path Method 3]], [[planning-and-scheduling/17-critical-path-method-4|17 — Critical Path Method 4]].

</details>

## Question 4

### (a) Level of activity
<!-- q: sketch id="1876a293" marks="7" -->

With the aid of a diagram, explain the level of activity progression in project management processes. (7 marks)

<details><summary>Solution</summary>

![Five overlapping humps against project time: Initiating is a small early hump, Planning rises early and peaks before the middle, Executing is the largest hump in the middle, Monitoring and Controlling runs from early to the end rising with executing, and Closing is a small hump at the end](../../planning-and-scheduling/images/ps-level-of-activity.svg)

**What to check in your drawing (3 marks):**

- time along the bottom and level of activity up the side
- five labelled humps that overlap, not five boxes in a row
- Executing is the tallest hump

**What the diagram says (4 marks):**

1. **Initiating** is a short, small burst at the start: the project is defined and approved.
2. **Planning** rises early and is heavy before the work begins: activities, order, times and costs are worked out.
3. **Executing** is the biggest hump, in the middle: most of the people and money are used here.
4. **Monitoring and Controlling** runs from early on to the end: progress is checked against the plan and corrected.
5. **Closing** is a small burst at the end: handover, final payments and lessons learned.

**Revise:** [[planning-and-scheduling/04-pmbok-1|04 — PMBOK 1]].

</details>

### (b) Five characteristics
<!-- q: open id="7c87b6b9" marks="5" -->

Mention any five characteristics of a project. (5 marks)

<details><summary>Solution</summary>

**Any five, 1 mark each: the name and one line of meaning.**

1. **Objectives:** it has a goal to reach, such as a closed, painted compound.
2. **Lifecycle:** it moves through stages: plan it, build it, hand it over.
3. **Definite time:** it has a start date and a finish date.
4. **Uniqueness:** no two are the same; the next fence has different ground and a different length.
5. **Teamwork:** people must work together; the painter waits for the builder.

You can also use **change** (the owner asks for a second gate halfway) and **response to its environment** (a new estate rule on fence height).

**Marks:** five characteristics, each explained (5 marks).

**Revise:** [[planning-and-scheduling/01-what-a-project-is|01 — What a Project Is]].

</details>

### (c) A 23-event network
<!-- q: open id="3e550a3d" marks="18" -->

The details of a construction project are given in the table below. Draw the network diagram and find the project duration. (18 marks)

| Activity | Duration | Activity | Duration | Activity | Duration | Activity | Duration |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1-2 | 1 | 5-7 | 9 | 12-13 | 3 | 17-22 | 36 |
| 2-3 | 10 | 6-7 | 8 | 12-14 | 18 | 18-19 | - |
| 2-4 | 4 | 7-8 | 1 | 13-22 | 1 | 18-21 | 20 |
| 2-12 | 1 | 8-9 | 1 | 14-22 | 24 | 19-20 | 2 |
| 2-15 | 3 | 9-10 | 1 | 15-16 | 1 | 20-22 | 11 |
| 3-22 | 28 | 9-22 | 3 | 15-18 | 1 | 21-22 | 30 |
| 4-5 | 7 | 10-11 | 1 | 16-17 | 24 | 22-23 | 1 |
| 4-6 | 6 | 11-22 | - | 16-19 | - |  |  |

<details><summary>Solution</summary>

**The network (8 marks).** The three activities with a dash, 11-22, 16-19 and 18-19, take no time. Draw them as dashed dummies.

![The 23-event construction network with earliest and latest times; the critical path 1-2-15-16-17-22-23 is orange and takes 66](../../planning-and-scheduling/images/ssg513-big-network.svg)

**The forward pass (7 marks).** Take the biggest sum at each event. The hard one is event 22, where eight arrows meet:

$$\begin{aligned}
E_{22} &= \max(E_i + d) &&\text{put in each arrow: 3, 9, 11, 13, 14, 17, 20, 21} \\
E_{22} &= \max(11 + 28,\; 23 + 3,\; 25 + 0,\; 5 + 1,\; 20 + 24,\; 29 + 36,\; 7 + 11,\; 25 + 30) &&\text{add} \\
E_{22} &= \max(39,\; 26,\; 25,\; 6,\; 44,\; 65,\; 18,\; 55) &&\text{take the biggest} \\
E_{22} &= 65
\end{aligned}$$

| Event | Earliest time |
| --- | --- |
| 1 | $0$ |
| 2 | $0 + 1 = 1$ |
| 3 | $1 + 10 = 11$ |
| 4 | $1 + 4 = 5$ |
| 5 | $5 + 7 = 12$ |
| 6 | $5 + 6 = 11$ |
| 7 | $\max(12 + 9, 11 + 8) = 21$ |
| 8 | $21 + 1 = 22$ |
| 9 | $22 + 1 = 23$ |
| 10 | $23 + 1 = 24$ |
| 11 | $24 + 1 = 25$ |
| 12 | $1 + 1 = 2$ |
| 13 | $2 + 3 = 5$ |
| 14 | $2 + 18 = 20$ |
| 15 | $1 + 3 = 4$ |
| 16 | $4 + 1 = 5$ |
| 17 | $5 + 24 = 29$ |
| 18 | $4 + 1 = 5$ |
| 19 | $\max(5 + 0, 5 + 0) = 5$ |
| 20 | $5 + 2 = 7$ |
| 21 | $5 + 20 = 25$ |
| 22 | $\max(11 + 28, 23 + 3, 25 + 0, 5 + 1, 20 + 24, 29 + 36, 7 + 11, 25 + 30) = 65$ |
| 23 | $65 + 1 = 66$ |

**The duration (3 marks).** The 65 at event 22 came from event 17, so the longest path is 1-2-15-16-17-22-23:

$$\begin{aligned}
T &= d_{1,2} + d_{2,15} + d_{15,16} + d_{16,17} + d_{17,22} + d_{22,23} &&\text{put the values in} \\
T &= 1 + 3 + 1 + 24 + 36 + 1 &&\text{add} \\
T &= \mathbf{66}
\end{aligned}$$

The project takes **66** time units. The paper doesn't name the unit.

**Revise:** [[planning-and-scheduling/10-network-diagrams-3|10 — Network Diagrams 3]], [[planning-and-scheduling/16-critical-path-method-3|16 — Critical Path Method 3]].

</details>

## Question 5

### (a) The three-point estimate
<!-- q: sketch id="66a3b51a" marks="5" -->

Explain the three-point estimate. Include a diagram. (5 marks)

<details><summary>Solution</summary>

**The three-point estimate gives an activity three times instead of one, because nobody can be sure how long it will take.**

- **Optimistic time, $a$:** everything goes well.
- **Most likely time, $m$:** a normal run.
- **Pessimistic time, $b$:** things go badly.

Defining all three earns (2 marks).

**The expected time (1 mark).** The most likely time counts four times. For $a = 2$, $m = 3$ and $b = 7$ days:

$$\begin{aligned}
t_e &= \frac{a + 4m + b}{6} &&\text{put the values in} \\
t_e &= \frac{2 + 4(3) + 7}{6} &&\text{multiply} \\
t_e &= \frac{2 + 12 + 7}{6} &&\text{add} \\
t_e &= \frac{21}{6} &&\text{divide} \\
t_e &= \mathbf{3.5}\text{ days}
\end{aligned}$$

![A skewed beta curve on a time axis from 1 to 8 days: it starts at a = 2, peaks above m = 3, and tails off to b = 7; a dashed line marks the expected time 3.5, slightly right of the peak](../../planning-and-scheduling/images/ps-beta.svg)

**What to check in your drawing (2 marks):** the curve starts at $a$, is highest at $m$ and ends at $b$, and $t_e$ is marked a little to the right of the peak because the long tail pulls it.

**Revise:** [[planning-and-scheduling/19-pert-1|19 — PERT 1]].

</details>

### (b) PERT on costs
<!-- q: open id="398ff0f1" marks="15" -->

The information below, for a small maintenance project, gives three cost estimates for each activity: the optimistic cost ($C_o$), the most likely cost ($C_m$) and the pessimistic cost ($C_p$).

| Activity | Predecessor | $C_o$ (₦) | $C_m$ (₦) | $C_p$ (₦) |
| --- | --- | --- | --- | --- |
| A | - | 80 | 100 | 150 |
| B | A | 40 | 50 | 75 |
| C | A | 200 | 200 | 200 |
| D | A | 50 | 60 | 60 |
| E | B, C, D | 30 | 40 | 60 |

Assuming that the costs of each activity follow a normal distribution, compute:

(i) the mean and variance cost for each activity; (5 marks)

(ii) the cost variance and expected total cost of the project; (5 marks)

(iii) the probability that the total cost of the project will be between ₦450 and ₦500. (5 marks)

<details><summary>Solution</summary>

**(i) Mean and variance of each activity (5 marks).** Activity A in full:

$$\begin{aligned}
\text{Mean} &= \frac{C_o + 4C_m + C_p}{6} &&\text{put the values in} \\
\text{Mean} &= \frac{80 + 4(100) + 150}{6} &&\text{multiply} \\
\text{Mean} &= \frac{80 + 400 + 150}{6} &&\text{add} \\
\text{Mean} &= \frac{630}{6} &&\text{divide} \\
\text{Mean} &= 105
\end{aligned}$$

$$\begin{aligned}
V &= \left(\frac{C_p - C_o}{6}\right)^2 &&\text{put the values in} \\
V &= \left(\frac{150 - 80}{6}\right)^2 &&\text{subtract} \\
V &= \left(\frac{70}{6}\right)^2 &&\text{divide} \\
V &= 11.667^2 &&\text{square} \\
V &\approx 136.11
\end{aligned}$$

| Activity | $C_o$, $C_m$, $C_p$ | Mean (₦) | Variance |
| --- | --- | --- | --- |
| A | 80, 100, 150 | 105.00 | 136.11 |
| B | 40, 50, 75 | 52.50 | 34.03 |
| C | 200, 200, 200 | 200.00 | 0.00 |
| D | 50, 60, 60 | 58.33 | 2.78 |
| E | 30, 40, 60 | 41.67 | 25.00 |

**(ii) Total cost and its variance (5 marks).** Every activity costs money, critical or not, so add all five.

$$\begin{aligned}
\text{Mean total} &= A + B + C + D + E &&\text{put the means in} \\
\text{Mean total} &= 105 + 52.5 + 200 + 58.33 + 41.67 &&\text{add} \\
\text{Mean total} &= ₦\mathbf{457.50}
\end{aligned}$$

$$\begin{aligned}
V_{\text{total}} &= V_A + V_B + V_C + V_D + V_E &&\text{put the variances in} \\
V_{\text{total}} &= 136.11 + 34.03 + 0 + 2.78 + 25 &&\text{add} \\
V_{\text{total}} &= \mathbf{197.92}
\end{aligned}$$

**(iii) Probability of a total between ₦450 and ₦500 (5 marks).**

$$\begin{aligned}
\sigma &= \sqrt{V_{\text{total}}} &&\text{put the value in} \\
\sigma &= \sqrt{197.92} &&\text{take the square root} \\
\sigma &\approx 14.07
\end{aligned}$$

$$\begin{aligned}
Z_{450} &= \frac{450 - \text{mean}}{\sigma} &&\text{put the values in} \\
Z_{450} &= \frac{450 - 457.5}{14.07} &&\text{subtract} \\
Z_{450} &= \frac{-7.5}{14.07} &&\text{divide} \\
Z_{450} &\approx -0.53
\end{aligned}$$

$$\begin{aligned}
Z_{500} &= \frac{500 - \text{mean}}{\sigma} &&\text{put the values in} \\
Z_{500} &= \frac{500 - 457.5}{14.07} &&\text{subtract} \\
Z_{500} &= \frac{42.5}{14.07} &&\text{divide} \\
Z_{500} &\approx 3.02
\end{aligned}$$

$$\begin{aligned}
P &= \Phi(Z_{500}) - \Phi(Z_{450}) &&\text{look both up in the normal table} \\
P &= 0.9987 - 0.297 &&\text{subtract} \\
P &\approx \mathbf{0.702}
\end{aligned}$$

There is about a **70%** chance. If you round $Z$ before using the table you get 0.2981 and 0.701, which is just as good.

![Normal curve for the total cost with mean 457.5 naira; the area between 450 and 500 is shaded and is about 0.70](../../planning-and-scheduling/images/ssg513-cost-450-500.svg)

**Revise:** [[planning-and-scheduling/22-pert-4|22 — PERT 4]].

</details>

### (c) The A to J network
<!-- q: open id="55b9c423" marks="10" -->

The table below is for a PERT project, with times in days.

| Activity | A | B | C | D | E | F | G | H | I | J |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Predecessor | - | A | A | A | B | C | D | C, G | E | F, I, H |
| a | 1 | 1 | 2 | 1 | 2 | 4 | 1 | 2 | 4 | 3 |
| m | 2 | 1 | 6 | 4 | 2 | 5 | 3 | 8 | 6 | 3 |
| b | 3 | 1 | 10 | 7 | 2 | 6 | 5 | 14 | 8 | 3 |

(i) Draw the network diagram and compute the project duration. (3 marks)

(ii) Estimate the probability of completing the project in 21 days along the critical path. (2 marks)

(iii) Compute the probability of completing the project 20% and 50% later than the expected project duration along the critical path. (5 marks)

<details><summary>Solution</summary>

**(i) Network and duration (3 marks).** Find each expected time first. Activity H in full:

$$\begin{aligned}
t_e &= \frac{a + 4m + b}{6} &&\text{put the values in} \\
t_e &= \frac{2 + 4(8) + 14}{6} &&\text{multiply} \\
t_e &= \frac{2 + 32 + 14}{6} &&\text{add} \\
t_e &= \frac{48}{6} &&\text{divide} \\
t_e &= 8
\end{aligned}$$

Its variance, which parts (ii) and (iii) need:

$$\begin{aligned}
V &= \left(\frac{b - a}{6}\right)^2 &&\text{put the values in} \\
V &= \left(\frac{14 - 2}{6}\right)^2 &&\text{subtract} \\
V &= \left(\frac{12}{6}\right)^2 &&\text{divide} \\
V &= 2^2 &&\text{square} \\
V &= 4
\end{aligned}$$

The others work the same way:

| Activity | a, m, b | $t_e$ | Variance |
| --- | --- | --- | --- |
| A | 1, 2, 3 | 2 | 0.111 |
| B | 1, 1, 1 | 1 | 0 |
| C | 2, 6, 10 | 6 | 1.778 |
| D | 1, 4, 7 | 4 | 1 |
| E | 2, 2, 2 | 2 | 0 |
| F | 4, 5, 6 | 5 | 0.111 |
| G | 1, 3, 5 | 3 | 0.444 |
| H | 2, 8, 14 | 8 | 4 |
| I | 4, 6, 8 | 6 | 0.444 |
| J | 3, 3, 3 | 3 | 0 |

![The A to J network with expected times in boxes; A-D-G-H-J is critical at 20 days](../../planning-and-scheduling/images/ssg513-pert-aj.svg)

| Path | Length (days) |
| --- | --- |
| **A-D-G-H-J** | **20** |
| A-C-H-J | 19 |
| A-C-F-J | 16 |
| A-B-E-I-J | 14 |

The longest path is critical, so the project duration is **20 days**.

**(ii) Probability of finishing in 21 days (2 marks).** Add the variances along the critical path, then take the square root.

$$\begin{aligned}
V_p &= V_A + V_D + V_G + V_H + V_J &&\text{put the values in} \\
V_p &= 0.111 + 1 + 0.444 + 4 + 0 &&\text{add} \\
V_p &\approx 5.556
\end{aligned}$$

$$\begin{aligned}
\sigma &= \sqrt{V_p} &&\text{put the value in} \\
\sigma &= \sqrt{5.556} &&\text{take the square root} \\
\sigma &\approx 2.357
\end{aligned}$$

$$\begin{aligned}
Z &= \frac{T - T_e}{\sigma} &&\text{put the values in} \\
Z &= \frac{21 - 20}{2.357} &&\text{subtract} \\
Z &= \frac{1}{2.357} &&\text{divide} \\
Z &= 0.42
\end{aligned}$$

From the normal table, $P = \Phi(0.42) \approx$ **0.664**, about 66%.

![A normal curve for the project time centred on 20 days with the area below 21 days shaded, about 0.66](../../planning-and-scheduling/images/ps-normal-21.svg)

**(iii) Finishing 20% and 50% later (5 marks).** Find each deadline, then its $Z$.

$$\begin{aligned}
T &= T_e \times 1.2 &&\text{put the value in} \\
T &= 20 \times 1.2 &&\text{multiply} \\
T &= 24\text{ days}
\end{aligned}$$

$$\begin{aligned}
Z &= \frac{T - T_e}{\sigma} &&\text{put the values in} \\
Z &= \frac{24 - 20}{2.357} &&\text{subtract} \\
Z &= \frac{4}{2.357} &&\text{divide} \\
Z &= 1.70
\end{aligned}$$

$P = \Phi(1.70) \approx$ **0.955**.

$$\begin{aligned}
T &= T_e \times 1.5 &&\text{put the value in} \\
T &= 20 \times 1.5 &&\text{multiply} \\
T &= 30\text{ days}
\end{aligned}$$

$$\begin{aligned}
Z &= \frac{T - T_e}{\sigma} &&\text{put the values in} \\
Z &= \frac{30 - 20}{2.357} &&\text{subtract} \\
Z &= \frac{10}{2.357} &&\text{divide} \\
Z &= 4.24
\end{aligned}$$

$P = \Phi(4.24) \approx$ **1**. The project is practically sure to finish within 30 days.

**Revise:** [[planning-and-scheduling/20-pert-2|20 — PERT 2]].

</details>

## About this mock exam

These are the questions and marks of the 2023/2024 SSG 513 paper. `scripts/diagrams/ssg513_mocks.py` works every number out again and draws the pictures.
