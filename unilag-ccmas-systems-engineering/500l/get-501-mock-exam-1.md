---
id: 1a834996-f6c3-4623-898c-bae9c8dba6b8
kind: exam
minutes: 120
choose: 4
---

# GET 501 Mock Exam 1

One project runs through this paper: a cold room for a town's tomatoes. It covers feasibility, the project cycle, PERT, linear programming, community relations, earned value and ergonomics. Sit it closed book, on paper, in one go. You need a simple calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Can it be done, and is it worth it?
<!-- q: open id="7da8e3b3" marks="6" -->

Farmers in a town want a cold room for their tomatoes. What is a feasibility study? Then write one question that it must answer on each of these sides: market, technical, financial, economic and ecological. (6 marks)

<details><summary>Solution</summary>

A **feasibility study** is the detailed study, made before the work, that asks whether a project can be done and is worth doing (1 mark).

Each question on the right side earns 1 mark (5 marks):

- **Market:** how many farmers will pay to keep tomatoes there?
- **Technical:** is there enough power to keep it cold day and night?
- **Financial:** will the fees pay for the power and the repairs?
- **Economic:** is it good for the whole town, with less food thrown away?
- **Ecological:** what happens to the old cooling gas and the bad tomatoes?

**Revise:** [[engineering-economics/37-projects-1|Projects 1]].

</details>

### (b) The six stages, mixed up
<!-- q: open id="a02a688e" marks="6" -->

Put these six events of a cold-room project in the right order, and name the stage of the project cycle that each one belongs to: (i) the room is built; (ii) a farmer says, "Half my tomatoes rot"; (iii) a report a year later says that the door is too small; (iv) the town chooses the cold room and not a drying shed; (v) someone writes down the size, the place and the users; (vi) engineers and accountants study the cost and the power. (6 marks)

<details><summary>Solution</summary>

Each event with its stage, in the right place, earns 1 mark (6 marks):

1. (ii) **Idea**
2. (v) **Identification**
3. (vi) **Evaluation**, or appraisal
4. (iv) **Selection**
5. (i) **Execution**, or implementation
6. (iii) **Operation and review**

**Revise:** [[engineering-economics/37-projects-1|Projects 1]].

</details>

### (c) Vision or mission?
<!-- q: open id="28b11fad" marks="3" -->

Which is a vision statement and which is a mission statement? (i) "We keep farmers' food cold at a fair price." (ii) "By 2035, no tomato in this state will rot on its way to market." Say how you know. (3 marks)

<details><summary>Solution</summary>

- **(i) Mission** (1 mark). It says what they do now, and for whom.
- **(ii) Vision** (1 mark). It is a picture of the future.

The test is the question, "Is it happening already?" (1 mark).

**Revise:** [[engineering-economics/37-projects-1|Projects 1]].

</details>

## Question 2

The cold room has five activities. The times are in days.

| Activity | After | Optimistic $a$ | Most likely $m$ | Pessimistic $b$ |
| --- | --- | --- | --- | --- |
| A: prepare the land | - | 1 | 3 | 5 |
| B: build the walls | A | 4 | 5 | 12 |
| C: buy the cooling machine | A | 6 | 8 | 16 |
| D: fit the roof and door | B | 2 | 4 | 6 |
| E: fit and test the machine | C, D | 2 | 3 | 4 |

### (a) Expected times and paths
<!-- q: open id="67d205b8" marks="9" -->

Find the expected time of each activity. Draw the network, and find the critical path and the expected project time. (9 marks)

<details><summary>Solution</summary>

**What we know:** $a$, $m$ and $b$ from the table. **What we want:** $t_A = ?$, $t_B = ?$, $t_C = ?$, $t_D = ?$, $t_E = ?$, $T_e = ?$

$$\begin{aligned}
t_A &= \frac{a + 4m + b}{6} &&\text{put the values in} \\
t_A &= \frac{1 + 4 \times 3 + 5}{6} &&\text{multiply 4 by 3} \\
t_A &= \frac{1 + 12 + 5}{6} &&\text{add 12 on top} \\
t_A &= \frac{13 + 5}{6} &&\text{add on top} \\
t_A &= \frac{18}{6} &&\text{divide} \\
t_A &= \mathbf{3 \text{ days}}
\end{aligned}$$

$$\begin{aligned}
t_B &= \frac{a + 4m + b}{6} &&\text{put the values in} \\
t_B &= \frac{4 + 4 \times 5 + 12}{6} &&\text{multiply 4 by 5} \\
t_B &= \frac{4 + 20 + 12}{6} &&\text{add 20 on top} \\
t_B &= \frac{24 + 12}{6} &&\text{add on top} \\
t_B &= \frac{36}{6} &&\text{divide} \\
t_B &= \mathbf{6 \text{ days}}
\end{aligned}$$

$$\begin{aligned}
t_C &= \frac{a + 4m + b}{6} &&\text{put the values in} \\
t_C &= \frac{6 + 4 \times 8 + 16}{6} &&\text{multiply 4 by 8} \\
t_C &= \frac{6 + 32 + 16}{6} &&\text{add 32 on top} \\
t_C &= \frac{38 + 16}{6} &&\text{add on top} \\
t_C &= \frac{54}{6} &&\text{divide} \\
t_C &= \mathbf{9 \text{ days}}
\end{aligned}$$

$$\begin{aligned}
t_D &= \frac{a + 4m + b}{6} &&\text{put the values in} \\
t_D &= \frac{2 + 4 \times 4 + 6}{6} &&\text{multiply 4 by 4} \\
t_D &= \frac{2 + 16 + 6}{6} &&\text{add 16 on top} \\
t_D &= \frac{18 + 6}{6} &&\text{add on top} \\
t_D &= \frac{24}{6} &&\text{divide} \\
t_D &= \mathbf{4 \text{ days}}
\end{aligned}$$

$$\begin{aligned}
t_E &= \frac{a + 4m + b}{6} &&\text{put the values in} \\
t_E &= \frac{2 + 4 \times 3 + 4}{6} &&\text{multiply 4 by 3} \\
t_E &= \frac{2 + 12 + 4}{6} &&\text{add 12 on top} \\
t_E &= \frac{14 + 4}{6} &&\text{add on top} \\
t_E &= \frac{18}{6} &&\text{divide} \\
t_E &= \mathbf{3 \text{ days}}
\end{aligned}$$

The five times earn (5 marks), 1 each.

![The cold-room network. A, 3 days, leads to B, 6, and C, 9. B leads to D, 4. C and D lead to E, 3. The critical path A, B, D, E is red](../../planning-and-scheduling/images/get501-m1-network.svg)

**What to check in your drawing** (1 mark): B and C follow A, and E waits for both C and D.

$$\begin{aligned}
\text{A-B-D-E} &= t_A + t_B + t_D + t_E &&\text{put the values in} \\
\text{A-B-D-E} &= 3 + 6 + 4 + 3 &&\text{add 6} \\
\text{A-B-D-E} &= 9 + 4 + 3 &&\text{add 4} \\
\text{A-B-D-E} &= 13 + 3 &&\text{add} \\
\text{A-B-D-E} &= \mathbf{16 \text{ days}}
\end{aligned}$$

$$\begin{aligned}
\text{A-C-E} &= t_A + t_C + t_E &&\text{put the values in} \\
\text{A-C-E} &= 3 + 9 + 3 &&\text{add 9} \\
\text{A-C-E} &= 12 + 3 &&\text{add} \\
\text{A-C-E} &= \mathbf{15 \text{ days}}
\end{aligned}$$

The two paths earn (2 marks). The critical path is **A-B-D-E**, and $T_e =$ **16 days** (1 mark).

**Revise:** [[planning-and-scheduling/19-pert-1|PERT 1]].

</details>

### (b) Before the harvest
<!-- q: open id="11acb098" marks="4" -->

The harvest starts in 18 days. The variances of A, B, D and E, the critical activities, are 0.4444, 1.7778, 0.4444 and 0.1111, and $T_e = 16$ days. Find the chance that the room is ready. Use $\Phi(1.20) = 0.8849$. (4 marks)

<details><summary>Solution</summary>

**What we know:** $T = 18$, $T_e = 16$ and the four variances. **What we want:** $\sigma^2 = ?$, $Z = ?$, $P = ?$

$$\begin{aligned}
\sigma^2 &= V_A + V_B + V_D + V_E &&\text{put the values in} \\
\sigma^2 &= 0.4444 + 1.7778 + 0.4444 + 0.1111 &&\text{add 1.7778} \\
\sigma^2 &= 2.2222 + 0.4444 + 0.1111 &&\text{add 0.4444} \\
\sigma^2 &= 2.6666 + 0.1111 &&\text{add} \\
\sigma^2 &\approx \mathbf{2.7777}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
Z &= \frac{T - T_e}{\sqrt{\sigma^2}} &&\text{put the values in} \\
Z &= \frac{18 - 16}{\sqrt{2.7777}} &&\text{subtract on top} \\
Z &= \frac{2}{\sqrt{2.7777}} &&\text{take the square root} \\
Z &= \frac{2}{1.6666} &&\text{divide} \\
Z &\approx \mathbf{1.20}
\end{aligned}$$

This earns (2 marks).

From the table, $P = \Phi(1.20) = \mathbf{0.8849}$, about 88% (1 mark).

**Revise:** [[planning-and-scheduling/20-pert-2|PERT 2]].

</details>

### (c) The other path
<!-- q: open id="d8f1b0f5" marks="2" -->

The critical path has an expected time of 16 days. The path A-C-E has 15 days, and C, buying the machine, has a pessimistic time of 16 days alone. Is 88% too high or too low? Why? (2 marks)

<details><summary>Solution</summary>

**Too high** (1 mark). PERT looked only at the critical path. The other path is just 1 day shorter, and C can run very late, so A-C-E may well become the longest one (1 mark).

**Revise:** [[planning-and-scheduling/20-pert-2|PERT 2]].

</details>

## Question 3

The cold room packs tomatoes in two kinds of box.

| | Packing time (minutes a box) | Space (units a box) | Profit (₦ hundred a box) |
| --- | --- | --- | --- |
| Small box | 1 | 3 | 5 |
| Tall box | 2 | 2 | 4 |
| **Available each hour, for one worker** | **16** | **24** | |

### (a) Write the linear program
<!-- q: open id="ee97a03c" marks="6" -->

Write the problem as a linear program. Say what each variable means, with its unit. (6 marks)

<details><summary>Solution</summary>

**Variables** (2 marks): $x$ = small boxes packed in an hour, and $y$ = tall boxes packed in an hour.

**Objective** (1 mark): maximise the profit, in hundreds of naira:

$$P = 5x + 4y$$

**Subject to** (3 marks, 1 for each line):

- packing time, in minutes: $x + 2y \le 16$
- space, in units: $3x + 2y \le 24$
- nothing negative: $x \ge 0$ and $y \ge 0$

**Revise:** [[operations-research/02-formulating-linear-programs|Formulating Linear Programs]].

</details>

### (b) Find the best plan
<!-- q: open id="fe8e1b03" marks="6" -->

Maximise $P = 5x + 4y$ (hundred naira), when $x + 2y \le 16$, $3x + 2y \le 24$, and $x$ and $y$ aren't negative. Draw the region, find its corners and give the best plan. (6 marks)

<details><summary>Solution</summary>

**What we want:** $x = ?$, $y = ?$, $P = ?$

![The region of possible plans, with corners (0, 0), (8, 0), (4, 6) and (0, 8). The best corner is (4, 6)](../../planning-and-scheduling/images/get501-m1-lp.svg)

**What to check in your drawing** (2 marks): both lines are right, and the region is below both of them.

At the crossing, both limits are used up. The first one says that $2y = 16 - x$. Put that in the second:

$$\begin{aligned}
3x + 2y &= 24 &&\text{put 16 − x in place of 2y} \\
3x + 16 - x &= 24 &&\text{collect the } x \text{ terms} \\
2x + 16 &= 24 &&\text{subtract 16 from both sides} \\
2x &= 8 &&\text{divide both sides by 2} \\
x &= \mathbf{4}
\end{aligned}$$

$$\begin{aligned}
x + 2y &= 16 &&\text{put 4 in place of x} \\
4 + 2y &= 16 &&\text{subtract 4 from both sides} \\
2y &= 12 &&\text{divide both sides by 2} \\
y &= \mathbf{6}
\end{aligned}$$

The crossing point earns (2 marks).

| Corner | $5x$ | $4y$ | $P$ |
| --- | --- | --- | --- |
| (0, 0) | 0 | 0 | 0 |
| (8, 0) | 40 | 0 | 40 |
| (4, 6) | 20 | 24 | **44** |
| (0, 8) | 0 | 32 | 32 |

The best plan is **4 small boxes and 6 tall ones, for ₦4,400 an hour** (2 marks).

**Revise:** [[operations-research/03-the-geometry-of-linear-programs|The Geometry of Linear Programs]].

</details>

### (c) Is this plan allowed?
<!-- q: open id="753e19ce" marks="3" -->

The limits are $x + 2y \le 16$ minutes and $3x + 2y \le 24$ units. A worker plans $x = 5$ and $y = 3$. Is the plan allowed? How much time and space are left? (3 marks)

<details><summary>Solution</summary>

**What we know:** $x = 5$, $y = 3$. **What we want:** time used $= ?$, space used $= ?$

$$\begin{aligned}
\text{Time used} &= x + 2y &&\text{put the values in} \\
\text{Time used} &= 5 + 2 \times 3 &&\text{multiply} \\
\text{Time used} &= 5 + 6 &&\text{add} \\
\text{Time used} &= \mathbf{11 \text{ minutes}}
\end{aligned}$$

$$\begin{aligned}
\text{Space used} &= 3x + 2y &&\text{put the values in} \\
\text{Space used} &= 3 \times 5 + 2 \times 3 &&\text{multiply 3 by 5} \\
\text{Space used} &= 15 + 2 \times 3 &&\text{multiply} \\
\text{Space used} &= 15 + 6 &&\text{add} \\
\text{Space used} &= \mathbf{21 \text{ units}}
\end{aligned}$$

These earn (2 marks). 11 is under 16 and 21 is under 24, so it **is allowed**. It leaves 5 minutes and 3 units (1 mark).

**Revise:** [[operations-research/02-formulating-linear-programs|Formulating Linear Programs]].

</details>

## Question 4

### (a) What went wrong?
<!-- q: open id="b8e35479" marks="6" -->

A company meets the king, takes a photograph, and sends the machines on Monday. On Tuesday, women who fetch water at a stream sit on the road: the cold room will close their path. Define the host community. Find two mistakes of the company, and say what it should do now, in order. (6 marks)

<details><summary>Solution</summary>

> **The host community is the people who live or earn their living where a project is built, and who feel its effects.**

The definition earns (1 mark).

**Mistakes** (2 marks): it treated one leader as the whole town, and it came after the design was final. Bringing machines before any agreement counts too.

**Now** (3 marks, 1 each):

1. Stop the machines, and **listen** to the women at the stream.
2. **Agree in writing** on a new path or a tap, with a date.
3. **Do it, and report back**, before the machines move again.

**Revise:** [[engineers-in-society/05-community-relations|Community Relations]].

</details>

### (b) What did silence cost?
<!-- q: open id="621a09f7" marks="4" -->

A site costs ₦620,000 a day, even when it stands still. A blockade stops it for 5 days. Meeting the people first would have cost ₦900,000. How much would that have saved? (4 marks)

<details><summary>Solution</summary>

**What we know:** daily cost = ₦620,000, days = 5, cost of talking = ₦900,000. **What we want:** saving $= ?$

$$\begin{aligned}
\text{Blockade cost} &= \text{daily cost} \times \text{days} &&\text{put the values in} \\
\text{Blockade cost} &= 620{,}000 \times 5 &&\text{multiply} \\
\text{Blockade cost} &= \mathbf{3{,}100{,}000 \text{ naira}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\text{Saving} &= \text{blockade cost} - \text{cost of talking} &&\text{put the values in} \\
\text{Saving} &= 3{,}100{,}000 - 900{,}000 &&\text{subtract} \\
\text{Saving} &= \mathbf{2{,}200{,}000 \text{ naira}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[engineers-in-society/05-community-relations|Community Relations]].

</details>

### (c) Place the four
<!-- q: sketch id="fb3cd882" marks="5" -->

Draw a power-interest grid. Place these four stakeholders of the cold room in it: the bank that pays for it and checks it every month; the food safety agency, which can close it but visits once a year; the farmers, who depend on it but can't stop it; and a school far away. (5 marks)

<details><summary>Solution</summary>

![A power-interest grid. The bank has high power and high interest, the agency high power and low interest, the farmers low power and high interest, and the far school low power and low interest](../../planning-and-scheduling/images/get501-m1-grid.svg)

**What to check in your drawing:**

- Power goes up, and interest goes across (1 mark).
- The bank is in "manage closely" (1 mark), the agency in "keep satisfied" (1 mark), the farmers in "keep informed" (1 mark), and the school in "monitor" (1 mark).

**Revise:** [[engineering-design-and-prototyping/05-stakeholder-analysis|Stakeholder Analysis]].

</details>

## Question 5

### (a) From percentages to earned value
<!-- q: open id="f7eadc43" marks="8" -->

The cold room's budget is ₦20 million. By today, 60% of the work was planned, and 45% is really done. ₦10 million has been spent. Find PV, EV, SV, CV, SPI and CPI. (8 marks)

<details><summary>Solution</summary>

**What we know:** budget = ₦20 million, planned = 60%, done = 45%, $AC =$ ₦10 million. **What we want:** $PV = ?$, $EV = ?$, $SV = ?$, $CV = ?$, $SPI = ?$, $CPI = ?$

$$\begin{aligned}
PV &= \text{planned share} \times \text{budget} &&\text{put the values in} \\
PV &= 0.6 \times 20 &&\text{multiply} \\
PV &= \mathbf{12 \text{ million naira}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
EV &= \text{share done} \times \text{budget} &&\text{put the values in} \\
EV &= 0.45 \times 20 &&\text{multiply} \\
EV &= \mathbf{9 \text{ million naira}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
SV &= EV - PV &&\text{put the values in} \\
SV &= 9 - 12 &&\text{subtract} \\
SV &= \mathbf{-3 \text{ million naira}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
CV &= EV - AC &&\text{put the values in} \\
CV &= 9 - 10 &&\text{subtract} \\
CV &= \mathbf{-1 \text{ million naira}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
SPI &= \frac{EV}{PV} &&\text{put the values in} \\
SPI &= \frac{9}{12} &&\text{divide} \\
SPI &= \mathbf{0.75}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
CPI &= \frac{EV}{AC} &&\text{put the values in} \\
CPI &= \frac{9}{10} &&\text{divide} \\
CPI &= \mathbf{0.9}
\end{aligned}$$

This earns (1 mark).

The job is **behind schedule** and **over budget** (2 marks).

**Revise:** [[planning-and-scheduling/39-earned-value|Earned Value]].

</details>

### (b) "We spent less than planned!"
<!-- q: open id="894247e9" marks="3" -->

A manager planned to spend ₦12 million by today, and has spent ₦10 million. The manager says, "We're under budget." The work done is worth ₦9 million. What is wrong with that sentence? (3 marks)

<details><summary>Solution</summary>

The manager compared **spending** with the **plan**, and forgot the **work** (1 mark). The work done is worth only ₦9 million, but it cost ₦10 million, so the job is ₦1 million **over** budget (1 mark). Little was spent because little was done (1 mark).

**Revise:** [[planning-and-scheduling/39-earned-value|Earned Value]].

</details>

### (c) Watching and judging
<!-- q: open id="6b219ce7" marks="4" -->

What is the difference between monitoring and evaluation? Then name two numbers (key performance indices) that the manager of a cold room could follow every week **after** it opens. (4 marks)

<details><summary>Solution</summary>

- **Monitoring** collects facts **while** the work goes on, and compares them with the plan (1 mark).
- **Evaluation** judges the worth of the work: was it worth it? (1 mark)

Any two numbers that show whether the room does its job earn (2 marks), 1 each: the percentage of tomatoes that rot; the hours below 12 °C in a week; the share of the space that is full; the money earned for each naira of power.

**Revise:** [[engineering-economics/38-projects-2|Projects 2]], [[planning-and-scheduling/39-earned-value|Earned Value]].

</details>

## Question 6

### (a) Body, mind or arrangement?
<!-- q: open id="8b1c67b4" marks="6" -->

Say whether each problem in a cold room is physical, cognitive or organisational, and give one repair that changes the **work** and not the worker: (i) boxes of 45 kg are lifted from the floor; (ii) the "heat" and "cool" buttons look the same; (iii) one worker does the night shift for three weeks without a day off. (6 marks)

<details><summary>Solution</summary>

Each kind earns 1 mark, and each repair 1 mark (6 marks):

- **(i) Physical.** Use smaller boxes, or a trolley and a raised platform.
- **(ii) Cognitive.** Give the buttons different shapes and colours, and put them apart.
- **(iii) Organisational.** Make a timetable that shares the nights, with days off.

**Revise:** [[human-factors-and-ergonomics/01-what-ergonomics-is|What Ergonomics Is]].

</details>

### (b) A better label
<!-- q: open id="4f1e1231" marks="5" -->

The room sends out 2,400 crates a month. With the old label, 5% go to the wrong buyer. A new label brings this down to 2%. Each wrong crate costs ₦3,000. How much does the label save in a month? (5 marks)

<details><summary>Solution</summary>

**What we know:** crates = 2,400, old rate = 5%, new rate = 2%, cost of a mistake = ₦3,000. **What we want:** saving $= ?$

$$\begin{aligned}
\text{Mistakes avoided} &= (\text{old rate} - \text{new rate}) \times \text{crates} &&\text{put the values in} \\
\text{Mistakes avoided} &= (0.05 - 0.02) \times 2{,}400 &&\text{subtract in the bracket} \\
\text{Mistakes avoided} &= 0.03 \times 2{,}400 &&\text{multiply} \\
\text{Mistakes avoided} &= \mathbf{72 \text{ crates}}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
\text{Saving} &= \text{mistakes avoided} \times \text{cost of a mistake} &&\text{put the values in} \\
\text{Saving} &= 72 \times 3{,}000 &&\text{multiply} \\
\text{Saving} &= \mathbf{216{,}000 \text{ naira}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[human-factors-and-ergonomics/01-what-ergonomics-is|What Ergonomics Is]].

</details>

### (c) Biggest or smallest?
<!-- q: open id="9bdc93ff" marks="4" -->

For each part of a cold room, say whether you design for the biggest or the smallest user, and why: (i) the height of the door; (ii) the height of the emergency bell. (4 marks)

<details><summary>Solution</summary>

- **(i) The biggest** (1 mark). The door is **clearance**: if the tallest passes, everybody passes (1 mark).
- **(ii) The smallest** (1 mark). The bell is **reach**: if the shortest can press it, everybody can (1 mark).

**Revise:** [[human-factors-and-ergonomics/01-what-ergonomics-is|What Ergonomics Is]].

</details>

## About this mock exam

We hold no past paper for GET 501, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three GET 501 mocks together touch every topic on the course page. The projects and prices are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/get501_mocks.py`.
