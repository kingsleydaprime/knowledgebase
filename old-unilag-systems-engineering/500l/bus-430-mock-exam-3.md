---
id: 7ef6941a-c5d4-44b3-9cc2-6365c17525ac
kind: exam
minutes: 120
choose: 4
---

# BUS 430 Mock Exam 3

One project runs through most of this paper: a library for a school. It covers stakeholders, communication, the critical path with both floats, a cheapest-cost linear program, Gantt charts, risk, teams and human factors. Sit it closed book, on paper, in one go. You need a simple calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) When people want different things
<!-- q: open id="8e9a70f2" marks="5" -->

A school will get a library. The students want it open at night, and the security guards want the gate locked at 6 p.m. What is a stakeholder? Then give the steps for dealing with this conflict. (5 marks)

<details><summary>Solution</summary>

A **stakeholder** is any person or group who is affected by a design, or who can affect it (1 mark).

1. **Check that it's real** (1 mark). Ask the guards why. Maybe the problem is only the big gate.
2. **Weigh them** with the power-interest grid (1 mark).
3. **Say the trade-off openly**, and write down who agreed to it (1 mark).
4. **Look for a design that removes the conflict** (1 mark): a library with its own small door on the street.

**Revise:** [[engineering-design-and-prototyping/05-stakeholder-analysis|Stakeholder Analysis]].

</details>

### (b) How a message travels
<!-- q: sketch id="e26db5a3" marks="6" -->

Draw the communication process with its sender, message, channel, receiver, noise and feedback. Then a notice in English is put up for parents who read only Hausa. Say which part has failed, and how you would find out. (6 marks)

<details><summary>Solution</summary>

![A sender passes a message through a channel to a receiver. Noise enters at the channel, and feedback returns from the receiver to the sender](../../planning-and-scheduling/images/bus430-m3-message.svg)

**What to check in your drawing** (4 marks): the message goes from the sender, through the channel, to the receiver (2 of them); noise enters on the way (1 of them); feedback comes back (1 of them).

The language is **noise**: it spoils the message before it is understood (1 mark). You find out through **feedback**: ask two parents to tell you what the notice says (1 mark).

**Revise:** [[engineers-in-society/05-community-relations|Community Relations]].

</details>

### (c) A communication plan
<!-- q: open id="a1e3bdca" marks="4" -->

What does a communication plan say? Write its row for the parents of a school where a library is being built. (4 marks)

<details><summary>Solution</summary>

It says **who** needs to know **what**, **how** they will hear it, **how often**, and **who tells them** (2 marks).

| Who | What | How | How often | Who tells them |
| --- | --- | --- | --- | --- |
| Parents | which gate is closed, and when it's noisy | a letter in their language, and the parents' meeting | before each change | the head teacher |

A complete row, with a person in the last column, earns (2 marks).

**Revise:** [[engineers-in-society/05-community-relations|Community Relations]].

</details>

## Question 2

The library has seven activities.

| Activity | After | Days |
| --- | --- | --- |
| A: draw and approve | - | 4 |
| B: lay the foundation | A | 6 |
| C: choose the shelves | A | 3 |
| D: build the walls | B | 5 |
| E: make the shelves | C | 7 |
| F: fit and paint | D, E | 3 |
| G: make the book list labels | E | 2 |

### (a) Every time, every float
<!-- q: open id="82c065c1" marks="9" -->

Draw the network. Find ES, EF, LS, LF and the total float of each activity, the critical path and the project duration. (9 marks)

<details><summary>Solution</summary>

**What we know:** the days and the order. **What we want:** duration $= ?$, critical path $= ?$, floats $= ?$

![The library network. A leads to B and C, B to D, C to E, D and E to F, and E also to G. The critical path A, B, D, F is red](../../planning-and-scheduling/images/bus430-m3-network.svg)

**What to check in your drawing** (2 marks): F waits for both D and E, and both F and G are at the end.

F and G are both last, so their LF is the project's end, day 18. The merge at F:

$$\begin{aligned}
ES_F &= \text{larger of } EF_D \text{ and } EF_E &&\text{put the values in} \\
ES_F &= \text{larger of } 15 \text{ and } 14 &&\text{take the larger} \\
ES_F &= \mathbf{15}
\end{aligned}$$

E has two activities after it, F and G:

$$\begin{aligned}
LF_E &= \text{smaller of } LS_F \text{ and } LS_G &&\text{put the values in} \\
LF_E &= \text{smaller of } 15 \text{ and } 16 &&\text{take the smaller} \\
LF_E &= \mathbf{15}
\end{aligned}$$

| Activity | Days | ES | EF | LS | LF | Total float |
| --- | --- | --- | --- | --- | --- | --- |
| A | 4 | 0 | 4 | 0 | 4 | **0** |
| B | 6 | 4 | 10 | 4 | 10 | **0** |
| C | 3 | 4 | 7 | 5 | 8 | 1 |
| D | 5 | 10 | 15 | 10 | 15 | **0** |
| E | 7 | 7 | 14 | 8 | 15 | 1 |
| F | 3 | 15 | 18 | 15 | 18 | **0** |
| G | 2 | 14 | 16 | 16 | 18 | 2 |

The ES and EF columns earn (2 marks), the LS and LF columns (2 marks), and the floats (1 mark).

$$\begin{aligned}
\text{Duration} &= t_A + t_B + t_D + t_F &&\text{put the values in} \\
\text{Duration} &= 4 + 6 + 5 + 3 &&\text{add 6} \\
\text{Duration} &= 10 + 5 + 3 &&\text{add 5} \\
\text{Duration} &= 15 + 3 &&\text{add} \\
\text{Duration} &= \mathbf{18 \text{ days}}
\end{aligned}$$

The critical path is **A-B-D-F**, and the job takes **18 days** (2 marks).

**Revise:** [[planning-and-scheduling/14-critical-path-method-1|Critical Path Method 1]], [[planning-and-scheduling/15-critical-path-method-2|Critical Path Method 2]].

</details>

### (b) Total float and free float
<!-- q: open id="6a6833a8" marks="4" -->

An activity E finishes at day 14, with a latest finish of day 15. Two activities follow it: one can start at day 15 and the other at day 14, at the earliest. Find E's total float and its free float. What is the difference between the two? (4 marks)

<details><summary>Solution</summary>

**What we know:** $EF_E = 14$, $LF_E = 15$, and the earliest starts after E are 15 and 14. **What we want:** total float $= ?$, free float $= ?$

$$\begin{aligned}
\text{Total float} &= LF - EF &&\text{put the values in} \\
\text{Total float} &= 15 - 14 &&\text{subtract} \\
\text{Total float} &= \mathbf{1 \text{ day}}
\end{aligned}$$

$$\begin{aligned}
\text{Free float} &= \text{smallest next } ES - EF &&\text{put the values in} \\
\text{Free float} &= 14 - 14 &&\text{subtract} \\
\text{Free float} &= \mathbf{0 \text{ days}}
\end{aligned}$$

The two answers earn (2 marks).

- **Total float** is how late E can finish without delaying the **project** (1 mark).
- **Free float** is how late it can finish without delaying the **next activity** (1 mark).

**Revise:** [[planning-and-scheduling/15-critical-path-method-2|Critical Path Method 2]].

</details>

### (c) Almost critical
<!-- q: open id="2ef6f7c3" marks="2" -->

In an 18-day project, activity E has a total float of only 1 day. Why should the manager still watch it closely? (2 marks)

<details><summary>Solution</summary>

A delay of more than 1 day in E makes the whole project late (1 mark). The path through E then becomes the critical path, and the old one isn't any more (1 mark).

**Revise:** [[planning-and-scheduling/15-critical-path-method-2|Critical Path Method 2]].

</details>

## Question 3

A builder needs sand and gravel for the library. The builder can hire two kinds of lorry, by the trip.

| | Sand (tonnes a trip) | Gravel (tonnes a trip) | Cost (₦ thousand a trip) |
| --- | --- | --- | --- |
| Lorry X | 4 | 2 | 20 |
| Lorry Y | 2 | 4 | 25 |
| **Needed, at least** | **24** | **24** | |

### (a) Write the linear program
<!-- q: open id="4b5b2cd0" marks="5" -->

Write the problem of finding the cheapest trips as a linear program. (5 marks)

<details><summary>Solution</summary>

**Variables** (1 mark): $x$ = trips of lorry X, and $y$ = trips of lorry Y.

**Objective** (1 mark): make the cost as small as possible, in thousands of naira:

$$C = 20x + 25y$$

**Subject to** (3 marks, 1 for each line):

- sand, in tonnes: $4x + 2y \ge 24$
- gravel, in tonnes: $2x + 4y \ge 24$
- nothing negative: $x \ge 0$ and $y \ge 0$

**Revise:** [[operations-research/02-formulating-linear-programs|Formulating Linear Programs]].

</details>

### (b) The cheapest trips
<!-- q: open id="fd980861" marks="6" -->

Make $C = 20x + 25y$ (thousand naira) as small as possible, when $4x + 2y \ge 24$, $2x + 4y \ge 24$, and $x$ and $y$ aren't negative. Draw the region, find its corners and give the best plan. (6 marks)

<details><summary>Solution</summary>

**What we want:** $x = ?$, $y = ?$, $C = ?$

![The region of possible plans is above both lines, with corners (0, 12), (4, 4) and (12, 0). The cheapest corner is (4, 4)](../../planning-and-scheduling/images/bus430-m3-lp.svg)

**What to check in your drawing** (2 marks): both lines are right, and the region is **above** them, because these limits say "at least".

Where the lines cross, both are equations. From the first, divide everything by 2: $2x + y = 12$, so $y = 12 - 2x$. Put that in the second:

$$\begin{aligned}
2x + 4y &= 24 &&\text{put 12 − 2x in place of y} \\
2x + 4(12 - 2x) &= 24 &&\text{open the bracket} \\
2x + 48 - 8x &= 24 &&\text{collect the } x \text{ terms} \\
48 - 6x &= 24 &&\text{add } 6x \text{ to both sides} \\
48 &= 24 + 6x &&\text{subtract 24 from both sides} \\
24 &= 6x &&\text{divide both sides by 6} \\
x &= \mathbf{4}
\end{aligned}$$

$$\begin{aligned}
y &= 12 - 2x &&\text{put the value in} \\
y &= 12 - 2 \times 4 &&\text{multiply} \\
y &= 12 - 8 &&\text{subtract} \\
y &= \mathbf{4}
\end{aligned}$$

The crossing point earns (2 marks).

| Corner | $20x$ | $25y$ | $C$ |
| --- | --- | --- | --- |
| (0, 12) | 0 | 300 | 300 |
| (4, 4) | 80 | 100 | **180** |
| (12, 0) | 240 | 0 | 240 |

The best plan is **4 trips of each lorry, for ₦180,000** (2 marks).

**Revise:** [[operations-research/03-the-geometry-of-linear-programs|The Geometry of Linear Programs]].

</details>

### (c) Two and a half lorries?
<!-- q: open id="58aa7ce0" marks="4" -->

A linear program says: hire 2.5 trips of a lorry. Which assumption of linear programming allows that? Give a case where rounding the answer is harmless, and one where it isn't, with a reason for each. (4 marks)

<details><summary>Solution</summary>

**Divisibility** allows it: the variables may be fractions (1 mark).

- **Harmless** (1 mark): 3,041.6 litres of paint. Rounding to 3,041 changes almost nothing.
- **Not harmless** (1 mark): 1.6 cranes. You have 1 or 2, and the cost is very different.

When the number is small and the thing can't be cut, rounding can break a limit or miss the best plan. Then use integer programming (1 mark).

**Revise:** [[operations-research/02-formulating-linear-programs|Formulating Linear Programs]].

</details>

## Question 4

### (a) Draw it and read it
<!-- q: sketch id="49d1be61" marks="5" -->

Four tasks run from the end of one day to the end of another: A from 0 to 3, B from 2 to 6, C from 5 to 9 and D from 8 to 10. Draw the Gantt chart. At the end of day 6, A is finished, B is half done, and C is a quarter done. Which task is late? (5 marks)

<details><summary>Solution</summary>

![A Gantt chart. A runs from 0 to 3, B from 2 to 6, C from 5 to 9 and D from 8 to 10. A line marks the end of day 6](../../planning-and-scheduling/images/bus430-m3-gantt.svg)

**What to check in your drawing** (3 marks): time across in days, one row for each task, and every bar from its start to its finish.

At day 6, B's bar has ended, so all of B should be done. It is half done, so **B is late** (1 mark). C has used 1 of its 4 days, and a quarter of it is done, so C is on time (1 mark).

**Revise:** [[planning-and-scheduling/35-bar-charts-line-of-balance-and-time-location-charts|Bar Charts, Line of Balance and Time-Location Charts]].

</details>

### (b) A Gantt chart or a network?
<!-- q: open id="feb4bf84" marks="4" -->

Give two things that a Gantt chart does well, and its big weakness. Which of the two, chart or network, should you make first, and why? (4 marks)

<details><summary>Solution</summary>

- **It is easy to read**, even for people who aren't engineers (1 mark).
- **It shows progress well**: shade what is done, and the late task is plain to see (1 mark).
- **Its weakness**: it hardly shows which task waits for which (1 mark).

Make the **network first**, because it finds the dates. Then draw them as bars (1 mark).

**Revise:** [[planning-and-scheduling/35-bar-charts-line-of-balance-and-time-location-charts|Bar Charts, Line of Balance and Time-Location Charts]].

</details>

### (c) On time, but at what price?
<!-- q: open id="e35a29f6" marks="6" -->

By today, ₦5 million of work was planned, the work done was budgeted at ₦5 million, and ₦6.25 million has been spent. Find SV, CV, SPI and CPI. The builder says, "We're on time, so all is well." Is it? (6 marks)

<details><summary>Solution</summary>

**What we know:** $PV = 5$, $EV = 5$, $AC = 6.25$, all in millions of naira. **What we want:** $SV = ?$, $CV = ?$, $SPI = ?$, $CPI = ?$

$$\begin{aligned}
SV &= EV - PV &&\text{put the values in} \\
SV &= 5 - 5 &&\text{subtract} \\
SV &= \mathbf{0 \text{ million naira}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
CV &= EV - AC &&\text{put the values in} \\
CV &= 5 - 6.25 &&\text{subtract} \\
CV &= \mathbf{-1.25 \text{ million naira}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
SPI &= \frac{EV}{PV} &&\text{put the values in} \\
SPI &= \frac{5}{5} &&\text{divide} \\
SPI &= \mathbf{1}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
CPI &= \frac{EV}{AC} &&\text{put the values in} \\
CPI &= \frac{5}{6.25} &&\text{divide} \\
CPI &= \mathbf{0.8}
\end{aligned}$$

This earns (1 mark).

The builder is right about **time**: $SPI$ is exactly 1 (1 mark). But each naira buys only 80 kobo of work, so the job is **well over budget** (1 mark). All isn't well.

**Revise:** [[planning-and-scheduling/39-earned-value|Earned Value]].

</details>

## Question 5

### (a) Rain in the records
<!-- q: open id="ff001072" marks="3" -->

Rain stopped work in 6 of the last 24 months. Find the chance that it stops work next month, and the chance that it doesn't. (3 marks)

<details><summary>Solution</summary>

**What we know:** it happened 6 times in 24 months. **What we want:** $p = ?$, $1 - p = ?$

$$\begin{aligned}
p &= \frac{\text{times it happened}}{\text{times checked}} &&\text{put the values in} \\
p &= \frac{6}{24} &&\text{divide} \\
p &= \mathbf{0.25}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\text{Chance of no stop} &= 1 - p &&\text{put the value in} \\
\text{Chance of no stop} &= 1 - 0.25 &&\text{subtract} \\
\text{Chance of no stop} &= \mathbf{0.75}
\end{aligned}$$

This earns (1 mark).

**Revise:** [[engineering-economics/22-risk-and-uncertainty-1|Risk and Uncertainty 1]].

</details>

### (b) Computers in dollars
<!-- q: open id="ac738b1e" marks="6" -->

The library will pay 12,000 dollars for its computers. The dollar goes from ₦1,500 to ₦1,650 before it pays. How much more must it find, in naira? Which category of risk is this, and how could the library have protected itself? (6 marks)

<details><summary>Solution</summary>

**What we know:** price = 12,000 dollars, old rate = ₦1,500, new rate = ₦1,650. **What we want:** extra $= ?$

$$\begin{aligned}
\text{Old price} &= \text{dollars} \times \text{old rate} &&\text{put the values in} \\
\text{Old price} &= 12{,}000 \times 1{,}500 &&\text{multiply} \\
\text{Old price} &= \mathbf{18{,}000{,}000 \text{ naira}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\text{New price} &= \text{dollars} \times \text{new rate} &&\text{put the values in} \\
\text{New price} &= 12{,}000 \times 1{,}650 &&\text{multiply} \\
\text{New price} &= \mathbf{19{,}800{,}000 \text{ naira}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\text{Extra} &= \text{new price} - \text{old price} &&\text{put the values in} \\
\text{Extra} &= 19{,}800{,}000 - 18{,}000{,}000 &&\text{subtract} \\
\text{Extra} &= \mathbf{1{,}800{,}000 \text{ naira}}
\end{aligned}$$

This earns (2 marks). It is a **financial risk**, because the exchange rate moved (1 mark). The library could have paid early, agreed on a price in naira, or kept some money for it (1 mark, for any one).

**Revise:** [[engineering-economics/22-risk-and-uncertainty-1|Risk and Uncertainty 1]].

</details>

### (c) Should we insure it?
<!-- q: open id="4bafa0b0" marks="6" -->

The chance of a fire during the work is 0.02, and a fire would cost ₦40 million. Insurance costs ₦1.1 million. Find the expected loss without insurance. Why might a sensible school still buy the insurance? (6 marks)

<details><summary>Solution</summary>

**What we know:** $p = 0.02$, loss = ₦40 million, insurance = ₦1.1 million. **What we want:** expected loss $= ?$

$$\begin{aligned}
\text{Expected loss} &= p \times \text{loss} &&\text{put the values in} \\
\text{Expected loss} &= 0.02 \times 40 &&\text{multiply} \\
\text{Expected loss} &= \mathbf{0.8 \text{ million naira}}
\end{aligned}$$

This earns (3 marks). The insurance costs ₦0.3 million **more** than the expected loss (1 mark).

But the school won't lose ₦0.8 million. It will lose nothing, or ₦40 million, and ₦40 million would end the project (1 mark). A **risk-averse** school pays a little extra to be sure (1 mark).

**Revise:** [[engineering-economics/23-risk-and-uncertainty-2|Risk and Uncertainty 2]].

</details>

## Question 6

### (a) A team finds its feet
<!-- q: open id="ad0d6347" marks="4" -->

Name the four stages that a new team goes through, in order. Which one is this: "The painters and the carpenters argue every morning about who works first"? What should the manager do? (4 marks)

<details><summary>Solution</summary>

**Forming, storming, norming, performing** (2 marks).

This is **storming** (1 mark). The manager should get both groups together, agree on an order of work, and write it down, so that the team can move on to norming (1 mark).

**Revise:** [[planning-and-scheduling/41-managing-project-teams|Managing Project Teams]].

</details>

### (b) The host communities trust
<!-- q: open id="6c606946" marks="5" -->

An oil company spent ₦60 billion on running its operations last year. By law, 3% goes to its host communities' trust this year. Of the trust, 75% builds things and 20% is saved. Find the trust and both amounts. (5 marks)

<details><summary>Solution</summary>

**What we know:** spending = ₦60 billion, rate = 3%, building share = 75%, saving share = 20%. **What we want:** trust $= ?$, building $= ?$, saved $= ?$

$$\begin{aligned}
\text{Trust} &= \text{rate} \times \text{last year's spending} &&\text{put the values in} \\
\text{Trust} &= 0.03 \times 60 &&\text{multiply} \\
\text{Trust} &= \mathbf{1.8 \text{ billion naira}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\text{Building} &= \text{share} \times \text{trust} &&\text{put the values in} \\
\text{Building} &= 0.75 \times 1.8 &&\text{multiply} \\
\text{Building} &= \mathbf{1.35 \text{ billion naira}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\text{Saved} &= \text{share} \times \text{trust} &&\text{put the values in} \\
\text{Saved} &= 0.2 \times 1.8 &&\text{multiply} \\
\text{Saved} &= \mathbf{0.36 \text{ billion naira}}
\end{aligned}$$

This earns (1 mark).

**Revise:** [[engineers-in-society/05-community-relations|Community Relations]].

</details>

### (c) Two switches in the library
<!-- q: open id="46101d85" marks="6" -->

In a library, the switch for the fans and the switch for the fire alarm are side by side and look the same. Staff keep setting off the alarm. The head says, "They're careless." Explain what is really wrong, tell how a similar problem in the B-17 bomber was solved, and give two changes for the library. (6 marks)

<details><summary>Solution</summary>

Many careful people make the same mistake, so the fault is in the **design**, not in the people (1 mark). The two controls look and feel alike and are close together (1 mark).

In the B-17, the control for the wheels and the control for the flaps felt the same, and pilots pulled up the wheels after landing (1 mark). Alphonse Chapanis put a small **wheel** on one and a **wedge** on the other, so that the hand could tell them apart. This is **shape coding** (1 mark).

For the library, any two (2 marks): move the alarm switch away; put a cover over it; give it a different shape and colour.

**Revise:** [[human-factors-and-ergonomics/01-what-ergonomics-is|What Ergonomics Is]].

</details>

## About this mock exam

We hold no past paper for BUS 430, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three BUS 430 mocks together touch every topic on the course page. The projects and prices are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/bus430_mocks.py`.
