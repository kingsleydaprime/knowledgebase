---
id: 2c3e609a-2448-567e-a0c6-18d72821882c
kind: exam
minutes: 150
choose: 4
---

# SSG 513 Mock Exam 1: The 2025/26 Paper

This is the real 2025/2026 SSG 513 (Techniques of Planning and Scheduling) exam, set out as a timed paper. Sit it closed book, on paper, with a calculator and a normal table, in one go.

**Instructions:** answer **any four questions out of six**. Each question carries 25 marks, so the paper is out of 100 marks. Time allowed: **2 hours 30 minutes**. Show all your working, because most of the marks are for the steps. Draw neat diagrams where a question asks for one. The app counts your best four questions. Worked answers open after you submit; mark your long answers against them honestly.

## Question 1

### (a) Seven characteristics
<!-- q: open id="f451fb06" marks="5" -->

Outline any seven characteristics of a project. (5 marks)

<details><summary>Solution</summary>

**Any seven, each with one line of meaning.** Naming all seven earns 3.5 marks, half a mark each, and the meanings earn the rest.

1. **Objectives:** it has a goal to reach, such as a closed, painted compound.
2. **Lifecycle:** it moves through stages: plan it, build it, hand it over.
3. **Definite time:** it has a start date and a finish date.
4. **Uniqueness:** no two are the same; the next fence has different ground and a different length.
5. **Teamwork:** people must work together; the painter waits for the builder.
6. **Complexity:** it is many activities joined together, and some must wait for others.
7. **Risk and uncertainty:** the future is not fully known; rain may stop the digging.

You can also use **change** (the owner asks for a second gate halfway) and **response to its environment** (a new estate rule on fence height).

**Marks:** seven names (3.5 marks), clear meanings (1.5 marks).

**Revise:** [[planning-and-scheduling/01-what-a-project-is|01 — What a Project Is]].

</details>

### (b) Rolling wave planning
<!-- q: open id="1a6a788f" marks="4" -->

Explain rolling wave planning. (4 marks)

<details><summary>Solution</summary>

**Rolling wave planning means planning the near work in detail and the far work only roughly, then adding detail as the project moves forward.**

- **How it works:** next month's work is broken into full activities. Work that is a year away stays as one big work package (2 marks).
- **Why it is used:** you don't know enough about the far work yet, so a detailed plan for it would only be a guess (1 mark).
- **Example:** in a three-year estate, this month's site clearing is planned day by day, but the finishes of the last houses wait until buyers choose them (1 mark).

**Revise:** [[planning-and-scheduling/07-rolling-wave-planning-and-reserves|07 — Rolling Wave Planning and Reserves]].

</details>

### (c) Workload in terms of x and h
<!-- q: open id="f5c9dbb5" marks="10" -->

Four engineers, Ayomide, Bisola, Caroline and Daniel, are working on a project.

- Ayomide works for $x$ days at $(h + 2)$ hours per day.
- Bisola works for $(x - 1)$ days at $(h - 1)$ hours per day.
- Caroline works for $(x + 2)$ days at $\frac{h}{2}$ hours per day.
- Daniel works for $(x + 3)$ days at $(h + 4)$ hours per day.

Develop an expression for the total workload $W$ of the four engineers in terms of $x$ and $h$. If the total workload is known to be $W = 200$ hours, express $h$ in terms of $x$. (10 marks)

<details><summary>Solution</summary>

**Workload is days multiplied by hours per day**, so each engineer's work is the area of a rectangle.

![Four rectangles, one per engineer, days across and hours a day up: Ayomide x by h + 2, Bisola x - 1 by h - 1, Caroline x + 2 by half of h, Daniel x + 3 by h + 4; the workload is the total area](../../planning-and-scheduling/images/ssg513-workload.svg)

**The expression for $W$ (6 marks).**

$$\begin{aligned}
W &= W_{\text{Ayomide}} + W_{\text{Bisola}} + W_{\text{Caroline}} + W_{\text{Daniel}} &&\text{put days times hours in for each} \\
W &= x(h + 2) + (x - 1)(h - 1) + (x + 2)\tfrac{h}{2} + (x + 3)(h + 4) &&\text{open the first bracket} \\
W &= xh + 2x + (x - 1)(h - 1) + (x + 2)\tfrac{h}{2} + (x + 3)(h + 4) &&\text{open the next pair} \\
W &= xh + 2x + xh - x - h + 1 + (x + 2)\tfrac{h}{2} + (x + 3)(h + 4) &&\text{open the next bracket} \\
W &= xh + 2x + xh - x - h + 1 + \tfrac{xh}{2} + h + (x + 3)(h + 4) &&\text{open the last pair} \\
W &= xh + 2x + xh - x - h + 1 + \tfrac{xh}{2} + h + xh + 4x + 3h + 12 &&\text{add the $xh$ terms} \\
W &= 3.5xh + 2x - x - h + 1 + h + 4x + 3h + 12 &&\text{add the $x$ terms} \\
W &= 3.5xh + 5x - h + 1 + h + 3h + 12 &&\text{add the $h$ terms} \\
W &= 3.5xh + 5x + 3h + 1 + 12 &&\text{add the numbers} \\
W &= \mathbf{3.5xh + 5x + 3h + 13}
\end{aligned}$$

**$h$ in terms of $x$ when $W = 200$ (4 marks).** Get $h$ alone on one side.

$$\begin{aligned}
W &= 3.5xh + 5x + 3h + 13 &&\text{put $W = 200$ in} \\
200 &= 3.5xh + 5x + 3h + 13 &&\text{take 13 from both sides} \\
187 &= 3.5xh + 5x + 3h &&\text{take $5x$ from both sides} \\
187 - 5x &= 3.5xh + 3h &&\text{take $h$ out as a common factor} \\
187 - 5x &= h(3.5x + 3) &&\text{divide both sides by $3.5x + 3$} \\
h &= \frac{187 - 5x}{3.5x + 3} &&\text{multiply top and bottom by 2} \\
h &= \mathbf{\frac{374 - 10x}{7x + 6}}
\end{aligned}$$

**Check** with $x = 4$: $h = \dfrac{334}{34} \approx 9.82$ hours, and putting both back into $W$ gives 200.

**Revise:** [[planning-and-scheduling/27-resources-1|27 — Resources 1]].

</details>

### (d) Level of activity
<!-- q: sketch id="e12d9ba2" marks="6" -->

With the aid of a diagram, analyse the level of activity progression in project management processes. (6 marks)

<details><summary>Solution</summary>

![Five overlapping humps against project time: Initiating is a small early hump, Planning rises early and peaks before the middle, Executing is the largest hump in the middle, Monitoring and Controlling runs from early to the end rising with executing, and Closing is a small hump at the end](../../planning-and-scheduling/images/ps-level-of-activity.svg)

**What to check in your drawing (3 marks):**

- time along the bottom and level of activity up the side
- five labelled humps that overlap, not five boxes in a row
- Executing is the tallest hump

**What the diagram says (3 marks):**

1. **Initiating** is a short, small burst at the start: the project is defined and approved.
2. **Planning** rises early and is heavy before the work begins: activities, order, times and costs are worked out.
3. **Executing** is the biggest hump, in the middle: most of the people and money are used here.
4. **Monitoring and Controlling** runs from early on to the end: progress is checked against the plan and corrected.
5. **Closing** is a small burst at the end: handover, final payments and lessons learned.

**Revise:** [[planning-and-scheduling/04-pmbok-1|04 — PMBOK 1]].

</details>

## Question 2

### (a) The three-point estimate
<!-- q: sketch id="6fc28de0" marks="6" -->

Explain the three-point estimate of activity duration. Include a diagram. (6 marks)

<details><summary>Solution</summary>

**The three-point estimate gives an activity three times instead of one, because nobody can be sure how long it will take.**

- **Optimistic time, $a$:** everything goes well.
- **Most likely time, $m$:** a normal run.
- **Pessimistic time, $b$:** things go badly.

Defining all three earns (3 marks).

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

### (b) PERT with a parameter
<!-- q: open id="a42c1249" marks="6" -->

The three time estimates $(a, m, b)$ of a certain PERT project are given in terms of a parameter $t$ as $(t^2 - t,\; t,\; t^2 + t)$. Calculate:

(i) the expected completion time $T_e$; (2 marks)

(ii) the standard deviation; (2 marks)

(iii) the probability of completing the project within a time period of $T = t^2 + 2t$. (2 marks)

<details><summary>Solution</summary>

**(i) Expected time (2 marks).**

$$\begin{aligned}
T_e &= \frac{a + 4m + b}{6} &&\text{put the three estimates in} \\
T_e &= \frac{(t^2 - t) + 4(t) + (t^2 + t)}{6} &&\text{open the brackets} \\
T_e &= \frac{t^2 - t + 4t + t^2 + t}{6} &&\text{add the $t^2$ terms} \\
T_e &= \frac{2t^2 - t + 4t + t}{6} &&\text{add the $t$ terms} \\
T_e &= \frac{2t^2 + 4t}{6} &&\text{divide top and bottom by 2} \\
T_e &= \mathbf{\frac{t^2 + 2t}{3}}
\end{aligned}$$

**(ii) Standard deviation (2 marks).**

$$\begin{aligned}
\sigma &= \frac{b - a}{6} &&\text{put the two estimates in} \\
\sigma &= \frac{(t^2 + t) - (t^2 - t)}{6} &&\text{open the brackets} \\
\sigma &= \frac{t^2 + t - t^2 + t}{6} &&\text{cancel $t^2$ and $-t^2$} \\
\sigma &= \frac{t + t}{6} &&\text{add} \\
\sigma &= \frac{2t}{6} &&\text{divide top and bottom by 2} \\
\sigma &= \mathbf{\frac{t}{3}}
\end{aligned}$$

**(iii) Probability of finishing by $T = t^2 + 2t$ (2 marks).** First find $Z$, the number of standard deviations between the expected time and the deadline.

$$\begin{aligned}
Z &= \frac{T - T_e}{\sigma} &&\text{put the values in} \\
Z &= \frac{(t^2 + 2t) - \frac{t^2 + 2t}{3}}{\frac{t}{3}} &&\text{multiply top and bottom by 3} \\
Z &= \frac{3(t^2 + 2t) - (t^2 + 2t)}{t} &&\text{subtract} \\
Z &= \frac{2(t^2 + 2t)}{t} &&\text{take $t$ out of the bracket} \\
Z &= \frac{2t(t + 2)}{t} &&\text{cancel $t$} \\
Z &= \mathbf{2(t + 2)}
\end{aligned}$$

So $P = \Phi(2(t + 2))$. The estimates must run in the order $a \le m \le b$ with $a$ not below 0, so $t$ is between 1 and 2, and $Z$ is between 6 and 8. The probability is **almost 1**: the project is practically sure to finish by then.

![Normal curve for t = 1: the expected time is 1, and the deadline 3 is six standard deviations to the right, so almost all of the area is before it](../../planning-and-scheduling/images/ssg513-parameter.svg)

**Revise:** [[planning-and-scheduling/22-pert-4|22 — PERT 4]].

</details>

### (c) The A to J network
<!-- q: open id="7d9cc9e3" marks="13" -->

The table below is for a PERT project, with times in days.

| Activity | A | B | C | D | E | F | G | H | I | J |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Predecessor | - | A | A | A | B | C | D | C, G | E | F, I, H |
| a | 1 | 1 | 2 | 1 | 2 | 4 | 1 | 2 | 4 | 3 |
| m | 2 | 1 | 6 | 4 | 2 | 5 | 3 | 8 | 6 | 3 |
| b | 3 | 1 | 10 | 7 | 2 | 6 | 5 | 14 | 8 | 3 |

(i) Construct the network diagram and compute the project duration. (5 marks)

(ii) Estimate the probability of completing the project in 21 days along the critical path. (3 marks)

(iii) Compute the probability of completing the project 20% and 50% later than the expected project duration along the critical path. (5 marks)

<details><summary>Solution</summary>

**(i) Network and duration (5 marks).** Find each expected time first. Activity H in full:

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

**(ii) Probability of finishing in 21 days (3 marks).** Add the variances along the critical path, then take the square root.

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

## Question 3

### (a) Resource short notes
<!-- q: open id="e67488f5" marks="6" -->

Write short notes on: (i) resource scheduling; (ii) resource allocation; (iii) resource loading. (6 marks)

<details><summary>Solution</summary>

- **Resource scheduling:** fixing the start and finish times of activities so that you never need more of a resource than you have, or so that the need is as even as possible (2 marks).
- **Resource allocation:** giving each activity the resources it needs, in the right amount and at the right time. For example, two workers to dig from day 0 to day 3 (2 marks).
- **Resource loading:** the amount of a resource the whole project needs in each period. Drawn as bars, day by day, it shows the busiest day (2 marks).

**Revise:** [[planning-and-scheduling/27-resources-1|27 — Resources 1]].

</details>

### (b) The Cappa & D'Alberto network
<!-- q: open id="ece6bb63" marks="19" -->

The work breakdown structure for a small construction project in Cappa D'Alberto Construction Company is described by the activity table below. Durations are in days.

| Activity | 1-2 | 1-3 | 1-4 | 2-4 | 3-5 | 3-6 | 4-6 | 4-7 | 4-8 | 5-6 | 6-8 | 6-9 | 7-8 | 8-9 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Duration | 0 | 11 | 6 | 5 | 7 | 5 | 9 | 10 | 12 | 2 | 8 | 12 | 4 | 8 |

(i) Draw the activity-on-arrow and activity-on-node diagrams for the project. (3 marks)

(ii) Evaluate the project duration. (2 marks)

(iii) Using both the forward and backward pass, compute the earliest and latest times (ES, EF, LS, LF). (14 marks)

<details><summary>Solution</summary>

**(i) The two diagrams (3 marks).** On the arrow diagram, 1-2 takes no time, so it is a dummy.

![An arrow network with events 1 to 9 and their earliest and latest times; the critical path 1-3-5-6-8-9 is orange and takes 36 days, and 1-2 is a dashed dummy](../../planning-and-scheduling/images/ps-aoa-craneburg.svg)

On the node diagram each activity is a box. The dummy 1-2 disappears, so 2-4 starts at the beginning.

![The same network with activities in boxes: 1-3, 3-5, 5-6, 6-8 and 8-9 are critical and add up to 36 days](../../planning-and-scheduling/images/ssg513-cappa-aon.svg)

**(ii) Project duration (2 marks).** The longest path is 1-3-5-6-8-9.

$$\begin{aligned}
T &= d_{13} + d_{35} + d_{56} + d_{68} + d_{89} &&\text{put the values in} \\
T &= 11 + 7 + 2 + 8 + 8 &&\text{add} \\
T &= \mathbf{36}\text{ days}
\end{aligned}$$

**(iii) Earliest and latest times.**

**Forward pass (6 marks).** An event happens when the last arrow into it finishes, so take the biggest sum. Event 6 has three arrows coming in:

$$\begin{aligned}
E_6 &= \max(E_3 + d_{36},\; E_4 + d_{46},\; E_5 + d_{56}) &&\text{put the values in} \\
E_6 &= \max(11 + 5,\; 6 + 9,\; 18 + 2) &&\text{add} \\
E_6 &= \max(16,\; 15,\; 20) &&\text{take the biggest} \\
E_6 &= 20
\end{aligned}$$

**Backward pass (6 marks).** Start from 36 at event 9 and go back. An event must happen in time for every arrow leaving it, so take the smallest answer. Event 6 has two arrows going out:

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

**Activity times (2 marks).** Every activity uses the times of the events at its two ends. Activity 4-7 in full:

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

### (a) Five scheduling rules
<!-- q: open id="4575e3ae" marks="5" -->

Define the following resource-constrained scheduling rules: (i) ACTRES; (ii) Resource over Time (ROT); (iii) Scaled Stochastic Allocation Factor (Scaled SAF); (iv) Scaled Resource Allocation Factor (Scaled RAF); (v) Scaled Composite Allocation Factor (Scaled CAF). (5 marks)

<details><summary>Solution</summary>

In each one, $t$ is the activity's time, $x_j$ is how much of resource $j$ it needs, $y_j$ is how much is available, and $s$ is its standard deviation.

- **(i) ACTRES** is the activity's time multiplied by the resources it needs: $ACTRES = t \times \text{resources}$ (1 mark).
- **(ii) ROT**, resource over time, is the resources it needs divided by its time: $ROT = \text{resources} \div t$ (1 mark).
- **(iii) Scaled SAF** scores how long and how uncertain an activity is, out of 100: $\dfrac{t}{\max t} \times 50 + \dfrac{s/t}{\max(s/t)} \times 50$ (1 mark).
- **(iv) Scaled RAF** scores the share of the available resources it uses per unit of time, out of 100: $\dfrac{RAF}{\max RAF} \times 100$, with $RAF = \dfrac{1}{t}\displaystyle\sum_j \dfrac{x_j}{y_j}$ (1 mark).
- **(v) Scaled CAF** joins the two with a weight $w$, then scales the result: $CAF = w(\text{Scaled RAF}) + (1 - w)(\text{Scaled SAF})$, and $\text{Scaled CAF} = \dfrac{CAF}{\max CAF} \times 100$ (1 mark).

The activity with the highest score goes first when resources are short.

**Revise:** [[planning-and-scheduling/30-priority-rules-1|30 — Priority Rules 1]], [[planning-and-scheduling/31-priority-rules-2|31 — Priority Rules 2]].

</details>

### (b) Eight tasks and two kinds of staff
<!-- q: open id="f770c8ef" marks="20" -->

The development of a device in a systems planning unit was not constrained by the hardware and software to be used, but by human resources. The staff are in two groups, technical and supportive, and each group is made up of multi-skilled experts who can handle any part of the project. The tasks are in the table below, with PERT times in weeks.

| Task | Development task | Immediate predecessor | a | m | b | Type 1 (technical) | Type 2 (supportive) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A | Hardware selection | - | 4 | 6 | 7 | 4 | 5 |
| B | Software design | - | 3 | 4 | 7 | 6 | 3 |
| C | Install hardware | A | 2 | 3 | 4 | 4 | 5 |
| D | Code and test software | B | 1 | 2 | 4 | 5 | 4 |
| E | File take-on | B | 1 | 3 | 4 | 3 | 5 |
| F | Write user manual | - | 8 | 10 | 14 | 6 | 6 |
| G | User training | E, F | 3 | 3 | 3 | 5 | 4 |
| H | Install and test system | C, D | 1 | 2 | 4 | 5 | 4 |

The maximum numbers of Type 1 and Type 2 staff available are 8 and 10.

(i) Evaluate the scaled Resource Allocation Factor (RAF) component of CAF for each development task. (6 marks)

(ii) Evaluate the scaled Stochastic Allocation Factor (SAF) of CAF for each development task. (4 marks)

(iii) Using a weight of 0.6 for RAF, obtain the scaled CAF for each development task. (2 marks)

(iv) Using Brooks' algorithm with the scaled Composite Allocation Factor (CAF) values from (iii), schedule the resource-constrained tasks for the system development. (8 marks)

<details><summary>Solution</summary>

**(i) Scaled RAF (6 marks).** Task A in full. First its expected time:

$$\begin{aligned}
t &= \frac{a + 4m + b}{6} &&\text{put the values in} \\
t &= \frac{4 + 4(6) + 7}{6} &&\text{multiply} \\
t &= \frac{4 + 24 + 7}{6} &&\text{add} \\
t &= \frac{35}{6} &&\text{divide} \\
t &\approx 5.833\text{ weeks}
\end{aligned}$$

Then its RAF, the share of the staff it needs, divided by its time:

$$\begin{aligned}
RAF &= \frac{1}{t}\left(\frac{x_1}{y_1} + \frac{x_2}{y_2}\right) &&\text{put the values in} \\
RAF &= \frac{1}{5.833}\left(\frac{4}{8} + \frac{5}{10}\right) &&\text{divide inside the bracket} \\
RAF &= \frac{1}{5.833}(0.5 + 0.5) &&\text{add} \\
RAF &= \frac{1}{5.833}(1) &&\text{divide} \\
RAF &\approx 0.171
\end{aligned}$$

The biggest RAF is 0.473, for D and H. Scale every RAF against it:

$$\begin{aligned}
\text{Scaled RAF} &= \frac{RAF}{\max RAF} \times 100 &&\text{put the values in} \\
\text{Scaled RAF} &= \frac{0.1714}{0.4731} \times 100 &&\text{divide} \\
\text{Scaled RAF} &= 0.362 \times 100 &&\text{multiply} \\
\text{Scaled RAF} &= \mathbf{36.2}
\end{aligned}$$

| Task | $t$ | RAF | Scaled RAF |
| --- | --- | --- | --- |
| A | 5.833 | 0.171 | 36.2 |
| B | 4.333 | 0.242 | 51.2 |
| C | 3.000 | 0.333 | 70.5 |
| D | 2.167 | 0.473 | 100.0 |
| E | 2.833 | 0.309 | 65.3 |
| F | 10.333 | 0.131 | 27.6 |
| G | 3.000 | 0.342 | 72.2 |
| H | 2.167 | 0.473 | 100.0 |

**(ii) Scaled SAF (4 marks).** This has two halves, each worth 50. Task A needs its standard deviation $s$:

$$\begin{aligned}
s &= \frac{b - a}{6} &&\text{put the values in} \\
s &= \frac{7 - 4}{6} &&\text{subtract} \\
s &= \frac{3}{6} &&\text{divide} \\
s &= 0.5
\end{aligned}$$

The longest time is 10.333 (F), and the biggest $s/t$ is 0.231 (D and H). For A, $s/t = 0.5 \div 5.833 = 0.0857$.

$$\begin{aligned}
\text{Scaled SAF} &= \frac{t}{\max t} \times 50 + \frac{s/t}{\max(s/t)} \times 50 &&\text{put the values in} \\
\text{Scaled SAF} &= \frac{5.833}{10.333} \times 50 + \frac{0.0857}{0.2308} \times 50 &&\text{work out each half} \\
\text{Scaled SAF} &= 28.2 + 18.6 &&\text{add} \\
\text{Scaled SAF} &= \mathbf{46.8}
\end{aligned}$$

| Task | $t$ | $s$ | $s/t$ | Scaled SAF |
| --- | --- | --- | --- | --- |
| A | 5.833 | 0.500 | 0.086 | 46.8 |
| B | 4.333 | 0.667 | 0.154 | 54.3 |
| C | 3.000 | 0.333 | 0.111 | 38.6 |
| D | 2.167 | 0.500 | 0.231 | 60.5 |
| E | 2.833 | 0.500 | 0.176 | 51.9 |
| F | 10.333 | 1.000 | 0.097 | 71.0 |
| G | 3.000 | 0.000 | 0.000 | 14.5 |
| H | 2.167 | 0.500 | 0.231 | 60.5 |

**(iii) Scaled CAF (2 marks).** The weight 0.6 goes on RAF, so 0.4 is left for SAF. For A:

$$\begin{aligned}
CAF &= w(\text{Scaled RAF}) + (1 - w)(\text{Scaled SAF}) &&\text{put the values in} \\
CAF &= 0.6(36.2) + 0.4(46.8) &&\text{multiply} \\
CAF &= 21.72 + 18.72 &&\text{add} \\
CAF &\approx 40.4
\end{aligned}$$

With unrounded figures it is 40.5, which is the value in the table. The biggest CAF is 84.2, so scale against that:

$$\begin{aligned}
\text{Scaled CAF} &= \frac{CAF}{\max CAF} \times 100 &&\text{put the values in} \\
\text{Scaled CAF} &= \frac{40.5}{84.2} \times 100 &&\text{divide} \\
\text{Scaled CAF} &= 0.481 \times 100 &&\text{multiply} \\
\text{Scaled CAF} &= \mathbf{48.1}
\end{aligned}$$

| Task | Scaled RAF | Scaled SAF | CAF | Scaled CAF |
| --- | --- | --- | --- | --- |
| A | 36.2 | 46.8 | 40.5 | 48.1 |
| B | 51.2 | 54.3 | 52.5 | 62.3 |
| C | 70.5 | 38.6 | 57.7 | 68.5 |
| D | 100.0 | 60.5 | 84.2 | 100.0 |
| E | 65.3 | 51.9 | 59.9 | 71.2 |
| F | 27.6 | 71.0 | 45.0 | 53.4 |
| G | 72.2 | 14.5 | 49.1 | 58.4 |
| H | 100.0 | 60.5 | 84.2 | 100.0 |

![Scaled CAF ranking of the eight tasks: D and H tie at 100, then E 71.2, C 68.5, B 62.3, G 58.4, F 53.4 and A 48.1](../../planning-and-scheduling/images/ps-caf-rank.svg)

The order of priority is **D and H, then E, C, B, G, F, A**.

**(iv) Brooks' algorithm (8 marks).** Stop the clock each time a task finishes. List the tasks that are ready, highest scaled CAF first, and start each one that fits the free staff.

| Clock (weeks) | Ready, in order | Started | Free after (Type 1, Type 2) | Why the others wait |
| --- | --- | --- | --- | --- |
| 0 | B, F, A | B | 2, 7 | F and A need more Type 1 staff |
| 4.33 | D, E, F, A | D, E | 0, 1 | no Type 1 staff left |
| 6.50 | F, A | A | 1, 0 | F needs 6 Type 1; 5 were free |
| 7.17 | F | none | 4, 5 | F needs 6 of each type |
| 12.33 | C, F | C | 4, 5 | F needs 6 of each type |
| 15.33 | H, F | H | 3, 6 | F needs 6 Type 1 |
| 17.50 | F | F | 2, 4 | nothing else is ready |
| 27.83 | G | G | 3, 6 | nothing is left |

| Task | Start | Finish |
| --- | --- | --- |
| B | 0.00 | 4.33 |
| D | 4.33 | 6.50 |
| E | 4.33 | 7.17 |
| A | 6.50 | 12.33 |
| C | 12.33 | 15.33 |
| H | 15.33 | 17.50 |
| F | 17.50 | 27.83 |
| G | 27.83 | 30.83 |

![A bar chart of the staff-limited schedule from week 0 to about 31, ending with F from 17.5 to 27.83 and G from 27.83 to 30.83, with a marker at 13.33 weeks for the finish with unlimited staff](../../planning-and-scheduling/images/ps-brooks-2019.svg)

The project takes **30.83 weeks**. With unlimited staff it would take 13.33 weeks. F causes most of the delay: it is long and needs 6 of each type, so it keeps waiting.

**Revise:** [[planning-and-scheduling/31-priority-rules-2|31 — Priority Rules 2]], [[planning-and-scheduling/33-brooks-algorithm-2|33 — Brooks' Algorithm 2]].

</details>

## Question 5

### (a) The triple constraint
<!-- q: open id="fafae13e" marks="5" -->

Analyse the triple constraints that affect a project. (5 marks)

<details><summary>Solution</summary>

**The triple constraint is the three linked limits on every project: scope, time and cost. Change one, and at least one of the others must change too (3 marks).**

- **Scope:** what the project will deliver.
- **Time:** how long it may take.
- **Cost:** how much money it may use.

![The triple constraint drawn as a triangle with scope, time and cost](../../planning-and-scheduling/images/ps-triple-triangle.svg)

**How they pull on each other (2 marks):**

- **More scope:** the owner adds a second gate. The fence costs more, or takes longer.
- **Less time:** the owner wants it a week earlier. You hire more hands, so it costs more, or you leave the painting out.
- **Less cost:** the budget is cut. You build a shorter fence, or use fewer workers and finish later.

**Revise:** [[planning-and-scheduling/03-the-triple-constraint|03 — The Triple Constraint]].

</details>

### (b) The A to D crash table
<!-- q: open id="529cca16" marks="11" -->

The network information for a small construction project is given below.

| Activity | Predecessor | Normal time (days) | Crash time (days) | Normal cost (₦) | Crash cost (₦) |
| --- | --- | --- | --- | --- | --- |
| A | - | 3 | 1 | 4,000 | 14,000 |
| B | A | 7 | 3 | 1,000 | 11,000 |
| C | A | 4 | 2 | 4,000 | 18,000 |
| D | C | 5 | 2 | 2,000 | 13,000 |

(i) Plot the arrow diagram and determine the normal duration of the project. (4 marks)

(ii) Compute the cost slope for each activity. (4 marks)

(iii) Calculate the normal total cost of the project, given a fixed cost of ₦4,500 per day. (3 marks)

<details><summary>Solution</summary>

**(i) Arrow diagram and normal duration (4 marks).** B and C both start when A finishes, and D follows C.

![Arrow diagram: A from 1 to 2, C from 2 to 3, D from 3 to 4 and B from 2 to 4; A-C-D is critical at 12 days](../../planning-and-scheduling/images/ssg513-abcd-2025.svg)

$$\begin{aligned}
\text{A-C-D} &= T_A + T_C + T_D &&\text{put the values in} \\
\text{A-C-D} &= 3 + 4 + 5 &&\text{add} \\
\text{A-C-D} &= \mathbf{12}\text{ days}
\end{aligned}$$

$$\begin{aligned}
\text{A-B} &= T_A + T_B &&\text{put the values in} \\
\text{A-B} &= 3 + 7 &&\text{add} \\
\text{A-B} &= 10\text{ days}
\end{aligned}$$

The longer path decides, so the normal duration is **12 days** and A-C-D is critical.

**(ii) Cost slopes (4 marks).** The cost slope is the extra money you pay to save one day.

$$\begin{aligned}
\text{Slope of A} &= \frac{\text{crash cost} - \text{normal cost}}{\text{normal time} - \text{crash time}} &&\text{put the values in} \\
\text{Slope of A} &= \frac{14{,}000 - 4{,}000}{3 - 1} &&\text{subtract, top and bottom} \\
\text{Slope of A} &= \frac{10{,}000}{2} &&\text{divide} \\
\text{Slope of A} &= ₦\mathbf{5{,}000}\text{ per day}
\end{aligned}$$

$$\begin{aligned}
\text{Slope of B} &= \frac{\text{crash cost} - \text{normal cost}}{\text{normal time} - \text{crash time}} &&\text{put the values in} \\
\text{Slope of B} &= \frac{11{,}000 - 1{,}000}{7 - 3} &&\text{subtract, top and bottom} \\
\text{Slope of B} &= \frac{10{,}000}{4} &&\text{divide} \\
\text{Slope of B} &= ₦\mathbf{2{,}500}\text{ per day}
\end{aligned}$$

$$\begin{aligned}
\text{Slope of C} &= \frac{\text{crash cost} - \text{normal cost}}{\text{normal time} - \text{crash time}} &&\text{put the values in} \\
\text{Slope of C} &= \frac{18{,}000 - 4{,}000}{4 - 2} &&\text{subtract, top and bottom} \\
\text{Slope of C} &= \frac{14{,}000}{2} &&\text{divide} \\
\text{Slope of C} &= ₦\mathbf{7{,}000}\text{ per day}
\end{aligned}$$

$$\begin{aligned}
\text{Slope of D} &= \frac{\text{crash cost} - \text{normal cost}}{\text{normal time} - \text{crash time}} &&\text{put the values in} \\
\text{Slope of D} &= \frac{13{,}000 - 2{,}000}{5 - 2} &&\text{subtract, top and bottom} \\
\text{Slope of D} &= \frac{11{,}000}{3} &&\text{divide} \\
\text{Slope of D} &\approx ₦\mathbf{3{,}667}\text{ per day}
\end{aligned}$$

**(iii) Normal total cost (3 marks).**

$$\begin{aligned}
\text{Direct} &= C_A + C_B + C_C + C_D &&\text{put the normal costs in} \\
\text{Direct} &= 4{,}000 + 1{,}000 + 4{,}000 + 2{,}000 &&\text{add} \\
\text{Direct} &= ₦11{,}000
\end{aligned}$$

$$\begin{aligned}
\text{Total} &= \text{direct} + (\text{fixed cost per day} \times \text{days}) &&\text{put the values in} \\
\text{Total} &= 11{,}000 + (4{,}500 \times 12) &&\text{multiply} \\
\text{Total} &= 11{,}000 + 54{,}000 &&\text{add} \\
\text{Total} &= ₦\mathbf{65{,}000}
\end{aligned}$$

**Revise:** [[planning-and-scheduling/25-crashing-2|25 — Crashing 2]].

</details>

### (c) The Ota-Idiroko bridge
<!-- q: open id="93582878" marks="9" -->

The construction of the Ota-Idiroko bridge in Ota, Ogun State assumes a probabilistic approach and has the following activities and time estimates.

| Activity | A | B | C | D | E | F | G | H | I | J | K |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Predecessor | - | - | A | A | B | C, D | E | G | F, G | H | I, J |
| a (days) | 1 | 5 | 2 | 2 | 1 | 1 | 1 | 3 | 1 | 1 | 2 |
| b (days) | 5 | 6 | 3 | 5 | 4 | 2 | 1 | 4 | 3 | 1 | 7 |
| C (days) | 9 | 7 | 4 | 8 | 7 | 3 | 1 | 5 | 5 | 1 | 12 |

(i) Draw the network diagram and compute the project duration. (4 marks)

(ii) Determine the probability of completing all paths in the network in $T_e + 2$ days if all paths are considered to be independent, where $T_e$ is the expected duration. (5 marks)

<details><summary>Solution</summary>

**The labels first.** The rows are marked $a$, $b$ and $C$. By size they are the optimistic, most likely and pessimistic times, so the middle row is the one that counts four times.

**(i) Network and duration (4 marks).** Activity K in full:

$$\begin{aligned}
t_e &= \frac{\text{optimistic} + 4(\text{most likely}) + \text{pessimistic}}{6} &&\text{put the values in} \\
t_e &= \frac{2 + 4(7) + 12}{6} &&\text{multiply} \\
t_e &= \frac{2 + 28 + 12}{6} &&\text{add} \\
t_e &= \frac{42}{6} &&\text{divide} \\
t_e &= 7
\end{aligned}$$

$$\begin{aligned}
V &= \left(\frac{\text{pessimistic} - \text{optimistic}}{6}\right)^2 &&\text{put the values in} \\
V &= \left(\frac{12 - 2}{6}\right)^2 &&\text{subtract} \\
V &= \left(\frac{10}{6}\right)^2 &&\text{divide} \\
V &= 1.6667^2 &&\text{square} \\
V &\approx 2.778
\end{aligned}$$

| Activity | Three times | $t_e$ | Variance |
| --- | --- | --- | --- |
| A | 1, 5, 9 | 5 | 1.778 |
| B | 5, 6, 7 | 6 | 0.111 |
| C | 2, 3, 4 | 3 | 0.111 |
| D | 2, 5, 8 | 5 | 1 |
| E | 1, 4, 7 | 4 | 1 |
| F | 1, 2, 3 | 2 | 0.111 |
| G | 1, 1, 1 | 1 | 0 |
| H | 3, 4, 5 | 4 | 0.111 |
| I | 1, 3, 5 | 3 | 0.444 |
| J | 1, 1, 1 | 1 | 0 |
| K | 2, 7, 12 | 7 | 2.778 |

![The A to K network with expected times in boxes; B-E-G-H-J-K is critical at 23 days](../../planning-and-scheduling/images/ssg513-elibrary.svg)

$$\begin{aligned}
T_e &= t_B + t_E + t_G + t_H + t_J + t_K &&\text{put the values in} \\
T_e &= 6 + 4 + 1 + 4 + 1 + 7 &&\text{add} \\
T_e &= \mathbf{23}\text{ days}
\end{aligned}$$

The other three paths are shorter (22, 21 and 20 days), so **B-E-G-H-J-K** is critical.

**(ii) All paths finished in $T_e + 2$ days (5 marks).** The deadline is $23 + 2 = 25$ days. Each path has its own $Z$. The path A-D-F-I-K in full:

$$\begin{aligned}
V_p &= V_A + V_D + V_F + V_I + V_K &&\text{put the values in} \\
V_p &= 1.778 + 1 + 0.111 + 0.444 + 2.778 &&\text{add} \\
V_p &\approx 6.111
\end{aligned}$$

$$\begin{aligned}
Z &= \frac{T - T_e}{\sqrt{V_p}} &&\text{put the values in} \\
Z &= \frac{25 - 22}{\sqrt{6.111}} &&\text{subtract, and take the square root} \\
Z &= \frac{3}{2.472} &&\text{divide} \\
Z &\approx 1.21
\end{aligned}$$

| Path | Expected time | Variance | $Z$ at 25 days | Probability |
| --- | --- | --- | --- | --- |
| B-E-G-H-J-K | 23 | 4.000 | 1.00 | 0.8413 |
| A-D-F-I-K | 22 | 6.111 | 1.21 | 0.8875 |
| B-E-G-I-K | 21 | 4.333 | 1.92 | 0.9727 |
| A-C-F-I-K | 20 | 5.222 | 2.19 | 0.9857 |

The paths are taken as independent, so multiply the four probabilities:

$$\begin{aligned}
P(\text{all}) &= P_1 \times P_2 \times P_3 \times P_4 &&\text{put the values in} \\
P(\text{all}) &= 0.8413 \times 0.8875 \times 0.9727 \times 0.9857 &&\text{multiply} \\
P(\text{all}) &\approx \mathbf{0.716}
\end{aligned}$$

There is about a **72%** chance. It is lower than the critical path's own 84%, because three other paths can also be late.

**Revise:** [[planning-and-scheduling/21-pert-3|21 — PERT 3]].

</details>

## Question 6

### (a) Why resources are constrained
<!-- q: open id="e5215841" marks="3" -->

Discuss the significance of resource-constraining in project scheduling. (3 marks)

<details><summary>Solution</summary>

CPM lets every activity start as soon as the ones before it finish. It never asks if there are enough people or machines.

- **Resources decide the real start time.** If two jobs need the one crane, one of them must wait, even when the network says they can run together (1 mark).
- **It keeps the plan possible.** A plan that needs six workers on a day when you have four can't be carried out (1 mark).
- **It shows the true finish date.** The project usually takes longer once activities wait for each other, and the client should know that early (1 mark).

**Revise:** [[planning-and-scheduling/28-resources-2|28 — Resources 2]].

</details>

### (b) Four precedence relationships
<!-- q: open id="784a89f6" marks="4" -->

Outline four dependency relationships between activities in precedence diagramming. (4 marks)

<details><summary>Solution</summary>

Call the first activity A and the next one B. The first letter is about A and the second is about B.

1. **Finish to start (FS):** B can't start until A finishes. Pour the concrete, then build on it (1 mark).
2. **Start to start (SS):** B can't start until A starts. Once digging starts, laying the pipe behind it can start (1 mark).
3. **Finish to finish (FF):** B can't finish until A finishes. Testing can't end until the coding ends (1 mark).
4. **Start to finish (SF):** B can't finish until A starts. The night guard can't leave until the day guard's shift starts (1 mark).

![Four pairs of bars on a timeline: finish to start has B beginning when A ends; start to start has B beginning when A begins; finish to finish has B ending when A ends; and start to finish has B ending when A begins](../../planning-and-scheduling/images/ps-precedence-types.svg)

**Don't mix these up** with mandatory, discretionary, external and internal. Those are the *reasons* for a link. A precedence diagram asks *which ends* of the two activities are joined.

**Revise:** [[planning-and-scheduling/12-precedence-relationships-1|12 — Precedence Relationships 1]].

</details>

### (c) Crashing the software project
<!-- q: open id="d3d73003" marks="18" -->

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

(i) Draw the arrow diagram and compute the normal project cost. (5 marks)

(ii) Identify the critical path and compute the normal project duration. (3 marks)

(iii) Compute the cost slope for each activity per day and determine the full crash project duration. (4 marks)

(iv) Use a crashing algorithm to determine the project duration which results in minimum total cost of the project. (6 marks)

<details><summary>Solution</summary>

All money below is in thousands of naira. The paper doesn't say if the fixed cost is per day. Read it as **₦100,000 per day**, because a single payment would never make crashing worth it, and write that down in your answer.

**(i) Arrow diagram and normal cost (5 marks).** D waits for both B and C, but E waits for C only. A dummy arrow from the end of C to the start of D shows this.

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

**(ii) Critical path and normal duration (3 marks).** There are three paths:

- A-B-D-F: $5 + 3 + 2 + 4 = 14$ days
- A-C-D-F: $5 + 2 + 2 + 4 = 13$ days
- A-C-E-G: $5 + 2 + 1 + 4 = 12$ days

The longest is critical: **A-B-D-F, 14 days**.

**(iii) Cost slopes and full crash (4 marks).** Activity A in full:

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

**(iv) The cheapest duration (6 marks).** Each round, save one day in the cheapest way that shortens *every* longest path. Stop when a day costs more than the ₦100,000 it saves.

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

**Revise:** [[planning-and-scheduling/26-crashing-3|26 — Crashing 3]].

</details>

## About this mock exam

These are the questions of the 2025/2026 SSG 513 paper, copied from the paper itself. It prints no marks for the last part of Question 2(b). The other marks already add up to 25, so the 6 marks for 2(b) are shared equally between its three parts here. `scripts/diagrams/ssg513_mocks.py` works every number out again and draws the pictures.
