---
id: c464f2d8-015c-49b1-894b-d4ab602cb263
kind: exam
minutes: 120
choose: 4
---

# BUS 430 Mock Exam 2

One project runs through most of this paper: solar street lights for a town. It covers the process groups, the work breakdown structure, PERT, the transport problem, ergonomics, the environment, the project cycle, change and leadership. Sit it closed book, on paper, in one go. You need a simple calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Five process groups
<!-- q: open id="fb50cece" marks="5" -->

A town will put up solar street lights. Name the five PMBOK process groups in order, and give one thing that happens in each for this job. (5 marks)

<details><summary>Solution</summary>

1. **Initiating** (1 mark): the council agrees to pay, and names a project manager.
2. **Planning** (1 mark): list the poles, their places, dates and costs.
3. **Executing** (1 mark): dig, put up the poles and fit the lamps.
4. **Monitoring and controlling** (1 mark): count the lamps that work, against the plan.
5. **Closing** (1 mark): hand over to the council, and pay the last bill.

Any sensible example in the right group earns the mark.

**Revise:** [[planning-and-scheduling/04-pmbok-1|PMBOK 1]].

</details>

### (b) Add up the cost
<!-- q: open id="1ca20d29" marks="5" -->

The work packages of the job, in thousands of naira, are: foundations 1,200 and poles 3,600 (both under *Poles*); lamps and panels 5,400 and wiring 800 (both under *Lights*); training 300 and final test 200 (both under *Handover*). Find the cost of each part, and of the whole project. (5 marks)

<details><summary>Solution</summary>

**What we want:** poles $= ?$, lights $= ?$, handover $= ?$, project $= ?$ (all in thousands of naira)

$$\begin{aligned}
\text{Poles} &= \text{foundations} + \text{poles} &&\text{put the values in} \\
\text{Poles} &= 1200 + 3600 &&\text{add} \\
\text{Poles} &= \mathbf{4{,}800}
\end{aligned}$$

$$\begin{aligned}
\text{Lights} &= \text{lamps} + \text{wiring} &&\text{put the values in} \\
\text{Lights} &= 5400 + 800 &&\text{add} \\
\text{Lights} &= \mathbf{6{,}200}
\end{aligned}$$

$$\begin{aligned}
\text{Handover} &= \text{training} + \text{test} &&\text{put the values in} \\
\text{Handover} &= 300 + 200 &&\text{add} \\
\text{Handover} &= \mathbf{500}
\end{aligned}$$

Each part earns 1 mark (3 marks).

$$\begin{aligned}
\text{Project} &= \text{poles} + \text{lights} + \text{handover} &&\text{put the values in} \\
\text{Project} &= 4800 + 6200 + 500 &&\text{add 6,200} \\
\text{Project} &= 11{,}000 + 500 &&\text{add} \\
\text{Project} &= \mathbf{11{,}500}
\end{aligned}$$

The project costs **₦11,500,000** (2 marks). Price the lowest boxes, and add upwards.

**Revise:** [[planning-and-scheduling/06-work-breakdown-structure|Work Breakdown Structure]].

</details>

### (c) "Just one more street"
<!-- q: open id="7b194195" marks="5" -->

Halfway through, the chairman asks by phone for lights on one more street. What is this kind of growth called if nobody controls it? List the steps that the request should go through. (5 marks)

<details><summary>Solution</summary>

It is called **scope creep** (1 mark). The steps earn (4 marks), 1 each:

1. **Write it down** as a change request.
2. **Find its effect** on cost, time, quality and safety.
3. **Decide**: the person with the authority says yes or no.
4. **Update the plan**, then **tell everybody** it touches, the chairman too.

**Revise:** [[engineers-in-society/05-community-relations|Community Relations]].

</details>

## Question 2

The street-light job has four activities. The times are in days.

| Activity | After | Optimistic $a$ | Most likely $m$ | Pessimistic $b$ |
| --- | --- | --- | --- | --- |
| A: survey the streets | - | 2 | 4 | 6 |
| B: buy the lamps | A | 6 | 9 | 18 |
| C: dig the holes | A | 3 | 5 | 7 |
| D: put up and test | B, C | 4 | 7 | 10 |

### (a) Expected times and the critical path
<!-- q: open id="c6eda35d" marks="8" -->

Find the expected time of each activity. Then find the critical path and the expected project time. (8 marks)

<details><summary>Solution</summary>

**What we know:** $a$, $m$ and $b$ from the table. **What we want:** $t_A = ?$, $t_B = ?$, $t_C = ?$, $t_D = ?$, $T_e = ?$

$$\begin{aligned}
t_A &= \frac{a + 4m + b}{6} &&\text{put the values in} \\
t_A &= \frac{2 + 4 \times 4 + 6}{6} &&\text{multiply 4 by 4} \\
t_A &= \frac{2 + 16 + 6}{6} &&\text{add 16 on top} \\
t_A &= \frac{18 + 6}{6} &&\text{add on top} \\
t_A &= \frac{24}{6} &&\text{divide} \\
t_A &= \mathbf{4 \text{ days}}
\end{aligned}$$

$$\begin{aligned}
t_B &= \frac{a + 4m + b}{6} &&\text{put the values in} \\
t_B &= \frac{6 + 4 \times 9 + 18}{6} &&\text{multiply 4 by 9} \\
t_B &= \frac{6 + 36 + 18}{6} &&\text{add 36 on top} \\
t_B &= \frac{42 + 18}{6} &&\text{add on top} \\
t_B &= \frac{60}{6} &&\text{divide} \\
t_B &= \mathbf{10 \text{ days}}
\end{aligned}$$

$$\begin{aligned}
t_C &= \frac{a + 4m + b}{6} &&\text{put the values in} \\
t_C &= \frac{3 + 4 \times 5 + 7}{6} &&\text{multiply 4 by 5} \\
t_C &= \frac{3 + 20 + 7}{6} &&\text{add 20 on top} \\
t_C &= \frac{23 + 7}{6} &&\text{add on top} \\
t_C &= \frac{30}{6} &&\text{divide} \\
t_C &= \mathbf{5 \text{ days}}
\end{aligned}$$

$$\begin{aligned}
t_D &= \frac{a + 4m + b}{6} &&\text{put the values in} \\
t_D &= \frac{4 + 4 \times 7 + 10}{6} &&\text{multiply 4 by 7} \\
t_D &= \frac{4 + 28 + 10}{6} &&\text{add 28 on top} \\
t_D &= \frac{32 + 10}{6} &&\text{add on top} \\
t_D &= \frac{42}{6} &&\text{divide} \\
t_D &= \mathbf{7 \text{ days}}
\end{aligned}$$

The four times earn (4 marks), 1 each.

![The street-light network. A, 4 days, leads to B, 10, and C, 5, and both lead to D, 7. The critical path A, B, D is red](../../planning-and-scheduling/images/bus430-m2-network.svg)

$$\begin{aligned}
\text{A-B-D} &= t_A + t_B + t_D &&\text{put the values in} \\
\text{A-B-D} &= 4 + 10 + 7 &&\text{add 10} \\
\text{A-B-D} &= 14 + 7 &&\text{add} \\
\text{A-B-D} &= \mathbf{21 \text{ days}}
\end{aligned}$$

$$\begin{aligned}
\text{A-C-D} &= t_A + t_C + t_D &&\text{put the values in} \\
\text{A-C-D} &= 4 + 5 + 7 &&\text{add 5} \\
\text{A-C-D} &= 9 + 7 &&\text{add} \\
\text{A-C-D} &= \mathbf{16 \text{ days}}
\end{aligned}$$

The two paths earn (2 marks). The longest one decides, so the critical path is **A-B-D** and $T_e =$ **21 days** (2 marks).

**Revise:** [[planning-and-scheduling/19-pert-1|PERT 1]].

</details>

### (b) Ready for the festival?
<!-- q: open id="fea1790d" marks="5" -->

The festival is in 24 days. Find the chance that the lights are ready. Use $\Phi(1.29) = 0.9015$. (5 marks)

<details><summary>Solution</summary>

**What we know:** the critical path is A-B-D, $T_e = 21$ days and $T = 24$ days. **What we want:** $\sigma^2 = ?$, $Z = ?$, $P = ?$

$$\begin{aligned}
V_A &= \left(\frac{b - a}{6}\right)^2 &&\text{put the values in} \\
V_A &= \left(\frac{6 - 2}{6}\right)^2 &&\text{subtract on top} \\
V_A &= \left(\frac{4}{6}\right)^{2} &&\text{divide} \\
V_A &= 0.66667^{2} &&\text{square 0.66667} \\
V_A &\approx \mathbf{0.4444}
\end{aligned}$$

$$\begin{aligned}
V_B &= \left(\frac{b - a}{6}\right)^2 &&\text{put the values in} \\
V_B &= \left(\frac{18 - 6}{6}\right)^2 &&\text{subtract on top} \\
V_B &= \left(\frac{12}{6}\right)^{2} &&\text{divide} \\
V_B &= 2^{2} &&\text{square} \\
V_B &= \mathbf{4}
\end{aligned}$$

$$\begin{aligned}
V_D &= \left(\frac{b - a}{6}\right)^2 &&\text{put the values in} \\
V_D &= \left(\frac{10 - 4}{6}\right)^2 &&\text{subtract on top} \\
V_D &= \left(\frac{6}{6}\right)^{2} &&\text{divide} \\
V_D &= 1^{2} &&\text{square} \\
V_D &= \mathbf{1}
\end{aligned}$$

$$\begin{aligned}
\sigma^2 &= V_A + V_B + V_D &&\text{put the values in} \\
\sigma^2 &= 0.4444 + 4 + 1 &&\text{add 4} \\
\sigma^2 &= 4.4444 + 1 &&\text{add} \\
\sigma^2 &\approx \mathbf{5.4444}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
Z &= \frac{T - T_e}{\sqrt{\sigma^2}} &&\text{put the values in} \\
Z &= \frac{24 - 21}{\sqrt{5.4444}} &&\text{subtract on top} \\
Z &= \frac{3}{\sqrt{5.4444}} &&\text{take the square root} \\
Z &= \frac{3}{2.3333} &&\text{divide} \\
Z &\approx \mathbf{1.29}
\end{aligned}$$

This earns (2 marks).

From the table, $P = \Phi(1.29) = \mathbf{0.9015}$, about 90% (1 mark).

**Revise:** [[planning-and-scheduling/20-pert-2|PERT 2]].

</details>

### (c) Why three times?
<!-- q: open id="e60362ba" marks="2" -->

Buying lamps has $a = 6$, $m = 9$ and $b = 18$ days, and its expected time is 10 days. Why is the expected time later than the most likely one? (2 marks)

<details><summary>Solution</summary>

The bad side is longer than the good side: it can be 9 days late, but only 3 days early (1 mark). The late days pull the average up, past the most likely time (1 mark).

**Revise:** [[planning-and-scheduling/19-pert-1|PERT 1]].

</details>

## Question 3

A contractor keeps street-light poles in two stores and needs them in three towns. The table gives the cost of moving one pole, in thousands of naira.

| From | To Town 1 | To Town 2 | To Town 3 | Poles in store |
| --- | --- | --- | --- | --- |
| Ikorodu | 2 | 4 | 5 | 60 |
| Epe | 3 | 1 | 6 | 40 |
| **Poles needed** | **30** | **45** | **25** | |

### (a) Write the transport problem
<!-- q: open id="616930a6" marks="7" -->

Write this as a linear program. Use $x_{ij}$ for the number of poles that go from store $i$ to town $j$. (7 marks)

<details><summary>Solution</summary>

**Variables** (1 mark): $x_{ij}$ = poles moved from store $i$ (1 is Ikorodu, 2 is Epe) to town $j$.

**Objective** (2 marks): make the cost as small as possible, in thousands of naira:

$$C = 2x_{11} + 4x_{12} + 5x_{13} + 3x_{21} + x_{22} + 6x_{23}$$

**A store can't send more than it has** (1 mark):

- Ikorodu: $x_{11} + x_{12} + x_{13} \le 60$
- Epe: $x_{21} + x_{22} + x_{23} \le 40$

**Each town must get what it needs** (2 marks):

- Town 1: $x_{11} + x_{21} \ge 30$
- Town 2: $x_{12} + x_{22} \ge 45$
- Town 3: $x_{13} + x_{23} \ge 25$

**Nothing negative** (1 mark): every $x_{ij} \ge 0$.

**Revise:** [[operations-research/02-formulating-linear-programs|Formulating Linear Programs]].

</details>

### (b) Two plans, two prices
<!-- q: open id="e0531bd7" marks="5" -->

**Plan P:** Ikorodu sends 30 poles to Town 1 and 30 to Town 2; Epe sends 15 to Town 2 and 25 to Town 3. **Plan Q:** Ikorodu sends 30 to Town 1, 5 to Town 2 and 25 to Town 3; Epe sends 40 to Town 2. Find the cost of each plan. Which one is cheaper, and by how much? (5 marks)

<details><summary>Solution</summary>

**What we want:** $C_P = ?$, $C_Q = ?$, saving $= ?$ (all in thousands of naira)

$$\begin{aligned}
C_P &= \text{sum of (cost} \times \text{poles)} &&\text{put the values in} \\
C_P &= 2 \times 30 + 4 \times 30 + 1 \times 15 + 6 \times 25 &&\text{multiply 2 by 30} \\
C_P &= 60 + 4 \times 30 + 1 \times 15 + 6 \times 25 &&\text{multiply 4 by 30} \\
C_P &= 60 + 120 + 1 \times 15 + 6 \times 25 &&\text{multiply 1 by 15} \\
C_P &= 60 + 120 + 15 + 6 \times 25 &&\text{multiply 6 by 25} \\
C_P &= 60 + 120 + 15 + 150 &&\text{add 120} \\
C_P &= 180 + 15 + 150 &&\text{add 15} \\
C_P &= 195 + 150 &&\text{add} \\
C_P &= \mathbf{345}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
C_Q &= \text{sum of (cost} \times \text{poles)} &&\text{put the values in} \\
C_Q &= 2 \times 30 + 4 \times 5 + 5 \times 25 + 1 \times 40 &&\text{multiply 2 by 30} \\
C_Q &= 60 + 4 \times 5 + 5 \times 25 + 1 \times 40 &&\text{multiply 4 by 5} \\
C_Q &= 60 + 20 + 5 \times 25 + 1 \times 40 &&\text{multiply 5 by 25} \\
C_Q &= 60 + 20 + 125 + 1 \times 40 &&\text{multiply 1 by 40} \\
C_Q &= 60 + 20 + 125 + 40 &&\text{add 20} \\
C_Q &= 80 + 125 + 40 &&\text{add 125} \\
C_Q &= 205 + 40 &&\text{add} \\
C_Q &= \mathbf{245}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\text{Saving} &= C_P - C_Q &&\text{put the values in} \\
\text{Saving} &= 345 - 245 &&\text{subtract} \\
\text{Saving} &= \mathbf{100}
\end{aligned}$$

**Plan Q** is cheaper, by **₦100,000** (1 mark).

**Revise:** [[operations-research/02-formulating-linear-programs|Formulating Linear Programs]].

</details>

### (c) Why Plan Q wins
<!-- q: open id="2d7744aa" marks="3" -->

In a transport plan, Epe can reach Town 2 for ₦1,000 a pole, and Ikorodu needs ₦4,000. Epe has 40 poles, and Town 2 needs 45. What should Epe do, and why does Ikorodu still send some poles to Town 2? (3 marks)

<details><summary>Solution</summary>

Epe should send **all 40** of its poles to Town 2, because each one saves ₦3,000 (2 marks). Town 2 then still needs 5 more, and Epe is empty, so Ikorodu must send them (1 mark).

**Revise:** [[operations-research/02-formulating-linear-programs|Formulating Linear Programs]].

</details>

## Question 4

### (a) What ergonomics is
<!-- q: open id="d1d55a8b" marks="5" -->

Define ergonomics. Then name its three kinds, and give one problem of each kind that a worker who fixes street lights may have. (5 marks)

<details><summary>Solution</summary>

> **Ergonomics is the scientific study of how people interact with the other parts of a system, and the use of that knowledge to design for people's well-being and for the good performance of the whole system.**

The definition earns (2 marks). Each kind with an example earns 1 mark (3 marks):

1. **Physical**, the body: working for hours with the arms above the head.
2. **Cognitive**, the mind: two wires of the same colour that do different jobs.
3. **Organisational**, how the work is arranged: night work after a full day.

**Revise:** [[human-factors-and-ergonomics/01-what-ergonomics-is|What Ergonomics Is]].

</details>

### (b) A lifting platform
<!-- q: open id="764f86b1" marks="5" -->

A platform that lifts workers up to the lamps costs ₦600,000. Now, 5 workers each miss 4 days a year because of sore shoulders, and a missed day costs ₦10,000. The platform ends that, and it also saves ₦40,000 a year in broken lamps. After how long is the money back? (5 marks)

<details><summary>Solution</summary>

**What we know:** cost = ₦600,000, 5 workers, 4 days, ₦10,000 a day, and ₦40,000 a year in lamps. **What we want:** yearly saving $= ?$, payback time $= ?$

$$\begin{aligned}
\text{Yearly saving} &= \text{workers} \times \text{days} \times \text{cost of a day} + \text{lamps} &&\text{put the values in} \\
\text{Yearly saving} &= 5 \times 4 \times 10{,}000 + 40{,}000 &&\text{multiply 5 by 4} \\
\text{Yearly saving} &= 20 \times 10{,}000 + 40{,}000 &&\text{multiply} \\
\text{Yearly saving} &= 200{,}000 + 40{,}000 &&\text{add} \\
\text{Yearly saving} &= \mathbf{240{,}000 \text{ naira}}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
\text{Payback time} &= \frac{\text{cost}}{\text{yearly saving}} &&\text{put the values in} \\
\text{Payback time} &= \frac{600{,}000}{240{,}000} &&\text{divide} \\
\text{Payback time} &= \mathbf{2.5 \text{ years}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[human-factors-and-ergonomics/01-what-ergonomics-is|What Ergonomics Is]].

</details>

### (c) Lights and the neighbours
<!-- q: open id="8beaa29c" marks="5" -->

Bright lamps will shine into people's bedrooms, and four old trees stand where poles should go. Give one answer at each of the four steps for an environmental impact, in the right order. Which step comes first, and why? (5 marks)

<details><summary>Solution</summary>

1. **Avoid** (1 mark): move the poles a few metres, so that the trees stay.
2. **Reduce** (1 mark): put a shade on each lamp, so that the light falls on the road only.
3. **Repair** (1 mark): fill the holes, and plant grass again where the machines stood.
4. **Compensate** (1 mark): if one tree must still go, plant several new ones.

**Avoid** comes first, because then the harm never happens (1 mark).

**Revise:** [[human-factors-and-ergonomics/01-what-ergonomics-is|What Ergonomics Is]].

</details>

## Question 5

### (a) Round the project cycle
<!-- q: open id="65a2f3e1" marks="6" -->

Name the six stages of the project cycle in order, and say what happens at each one for a town's street lights. (6 marks)

<details><summary>Solution</summary>

Each stage with its example earns 1 mark (6 marks):

1. **Idea:** people are robbed on dark streets.
2. **Identification:** 100 solar lights, on the five busiest streets.
3. **Evaluation:** count the people, test the sun, and study the cost.
4. **Selection:** it is chosen instead of a new gate for the council.
5. **Execution:** buy, dig, fit and test.
6. **Operation and review:** the lights work every night, and a year later a report says what to do better.

**Revise:** [[engineering-economics/37-projects-1|Projects 1]].

</details>

### (b) Pay for overtime?
<!-- q: open id="09e87931" marks="5" -->

The job is 3 weeks late. The contract takes ₦400,000 for each late week. Overtime would remove the delay for ₦900,000. Should the contractor pay for it? Which of the three objectives is now in danger? (5 marks)

<details><summary>Solution</summary>

**What we know:** 3 weeks, ₦400,000 a week, overtime = ₦900,000. **What we want:** net gain $= ?$

$$\begin{aligned}
\text{Penalty avoided} &= \text{weeks} \times \text{penalty a week} &&\text{put the values in} \\
\text{Penalty avoided} &= 3 \times 400{,}000 &&\text{multiply} \\
\text{Penalty avoided} &= \mathbf{1{,}200{,}000 \text{ naira}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\text{Net gain} &= \text{penalty avoided} - \text{overtime} &&\text{put the values in} \\
\text{Net gain} &= 1{,}200{,}000 - 900{,}000 &&\text{subtract} \\
\text{Net gain} &= \mathbf{300{,}000 \text{ naira}}
\end{aligned}$$

This earns (2 marks). It is positive, so **yes**, pay for it (1 mark). Time and cost get better, but **quality** is in danger, because tired workers make mistakes (1 mark).

**Revise:** [[engineering-economics/37-projects-1|Projects 1]].

</details>

### (c) Three questions before the money
<!-- q: open id="4d77b740" marks="4" -->

What is a feasibility study? For the street lights, write one question on each of these sides: technical, financial and social. (4 marks)

<details><summary>Solution</summary>

A **feasibility study** is the detailed study, made before the work, that asks whether a project can be done and is worth doing (1 mark).

- **Technical** (1 mark): is there enough sun, and can the town repair the lamps?
- **Financial** (1 mark): is there money for the lamps now, and for new batteries later?
- **Social** (1 mark): do the people want them, and who loses land or sleep?

Any sensible question on the right side earns the mark.

**Revise:** [[engineering-economics/37-projects-1|Projects 1]].

</details>

## Question 6

### (a) The lamps are on, but nobody reports the dead ones
<!-- q: open id="7a3b7dbf" marks="5" -->

Residents get a phone number for reporting dead lamps. They know why it matters, they want to help, and they were shown how. Many tried it, and it worked. After two months the calls stop, because nobody ever came to repair a lamp. Go through the five parts of ADKAR in order, find the missing one, and give a repair. (5 marks)

<details><summary>Solution</summary>

1. **Awareness:** yes, they know why. 2. **Desire:** yes, they want to help. 3. **Knowledge:** yes, they were shown (2 marks).
4. **Ability:** yes, they tried it and it worked (1 mark).
5. **Reinforcement: no.** Nothing keeps them doing it (1 mark).

**Repair** (1 mark): fix each lamp within a few days, and send the caller a message that says so.

**Revise:** [[engineers-in-society/05-community-relations|Community Relations]].

</details>

### (b) Fast, but is it cheap?
<!-- q: open id="badb89c3" marks="6" -->

By week 5, ₦4 million of work was planned. The work done was budgeted at ₦4.8 million, and ₦5 million has been spent. Find SV, CV, SPI and CPI. Is the job ahead or behind, and is it over or under budget? (6 marks)

<details><summary>Solution</summary>

**What we know:** $PV = 4$, $EV = 4.8$, $AC = 5$, all in millions of naira. **What we want:** $SV = ?$, $CV = ?$, $SPI = ?$, $CPI = ?$

$$\begin{aligned}
SV &= EV - PV &&\text{put the values in} \\
SV &= 4.8 - 4 &&\text{subtract} \\
SV &= \mathbf{0.8 \text{ million naira}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
CV &= EV - AC &&\text{put the values in} \\
CV &= 4.8 - 5 &&\text{subtract} \\
CV &= \mathbf{-0.2 \text{ million naira}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
SPI &= \frac{EV}{PV} &&\text{put the values in} \\
SPI &= \frac{4.8}{4} &&\text{divide} \\
SPI &= \mathbf{1.2}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
CPI &= \frac{EV}{AC} &&\text{put the values in} \\
CPI &= \frac{4.8}{5} &&\text{divide} \\
CPI &= \mathbf{0.96}
\end{aligned}$$

This earns (1 mark).

$SPI$ is above 1, so the job is **ahead of schedule** (1 mark). $CPI$ is below 1, so it is **over budget** (1 mark). They are buying speed with money.

**Revise:** [[planning-and-scheduling/39-earned-value|Earned Value]].

</details>

### (c) Four moves of a leader
<!-- q: open id="b8afa234" marks="4" -->

Which leadership move, direct, coach, influence or decide, fits each case? (i) A live wire falls on the road. (ii) A new worker fits lamps slowly and badly. (iii) The electricity company must switch off a line, and you can't order it to. (iv) It may rain tomorrow, and the concrete is ordered. (4 marks)

<details><summary>Solution</summary>

- **(i) Direct** (1 mark): "Everybody back. You, stop the cars." There is no time to discuss.
- **(ii) Coach** (1 mark): show, do it together, then watch.
- **(iii) Influence** (1 mark): give reasons that matter to the company.
- **(iv) Decide** (1 mark): compare the options, choose one, and say what would change your mind.

**Revise:** [[planning-and-scheduling/40-leadership-and-project-management|Leadership and Project Management]].

</details>

## About this mock exam

We hold no past paper for BUS 430, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three BUS 430 mocks together touch every topic on the course page. The projects and prices are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/bus430_mocks.py`.
