---
id: a013b111-19d1-47cb-ac0a-52af4a7d6afa
kind: exam
minutes: 120
choose: 4
---

# GET 501 Mock Exam 2

One project runs through this paper: a ferry jetty on a river. It covers the work breakdown structure, the critical path, Gantt charts, a transport problem, risk, change, communication and the environment. Sit it closed book, on paper, in one go. You need a simple calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Break the jetty down
<!-- q: sketch id="60016ad7" marks="6" -->

Draw a work breakdown structure for a ferry jetty, with three levels. Level 2 has the river works, the waiting hall and the safety part. Give each one two work packages. (6 marks)

<details><summary>Solution</summary>

![A work breakdown structure for the jetty. Under it are river works, waiting hall and safety, each with two work packages](../../planning-and-scheduling/images/get501-m2-wbs.svg)

**What to check in your drawing:**

- One box, the jetty, is at the top (1 mark).
- The three parts are on level 2 (2 marks).
- Each part has two packages under it (2 marks).
- No package is under two parts (1 mark).

Your packages can be different, if they fit under their part.

**Revise:** [[planning-and-scheduling/06-work-breakdown-structure|Work Breakdown Structure]].

</details>

### (b) Price it from the bottom
<!-- q: open id="a8cfd06b" marks="5" -->

The packages of a jetty cost, in millions of naira: piles 9 and deck 6 (river works); roof 3.5 and seats 1.5 (waiting hall); rails 0.8 and life jackets 0.2 (safety). Find the cost of each part, and of the whole jetty. (5 marks)

<details><summary>Solution</summary>

**What we want:** river works $= ?$, hall $= ?$, safety $= ?$, jetty $= ?$ (all in millions of naira)

$$\begin{aligned}
\text{River works} &= \text{piles} + \text{deck} &&\text{put the values in} \\
\text{River works} &= 9 + 6 &&\text{add} \\
\text{River works} &= \mathbf{15}
\end{aligned}$$

$$\begin{aligned}
\text{Hall} &= \text{roof} + \text{seats} &&\text{put the values in} \\
\text{Hall} &= 3.5 + 1.5 &&\text{add} \\
\text{Hall} &= \mathbf{5}
\end{aligned}$$

$$\begin{aligned}
\text{Safety} &= \text{rails} + \text{jackets} &&\text{put the values in} \\
\text{Safety} &= 0.8 + 0.2 &&\text{add} \\
\text{Safety} &= \mathbf{1}
\end{aligned}$$

Each part earns 1 mark (3 marks).

$$\begin{aligned}
\text{Jetty} &= \text{river works} + \text{hall} + \text{safety} &&\text{put the values in} \\
\text{Jetty} &= 15 + 5 + 1 &&\text{add 5} \\
\text{Jetty} &= 20 + 1 &&\text{add} \\
\text{Jetty} &= \mathbf{21}
\end{aligned}$$

The jetty costs **₦21 million** (2 marks).

**Revise:** [[planning-and-scheduling/06-work-breakdown-structure|Work Breakdown Structure]].

</details>

### (c) What does "roof" mean?
<!-- q: open id="d1f603dc" marks="4" -->

What is a WBS dictionary? Write a short entry for the package "roof of the waiting hall". (4 marks)

<details><summary>Solution</summary>

It is a document that describes each element of the WBS: what is in it, what it hands over, and often its dates, cost and quality (2 marks).

**Roof of the waiting hall:** 120 m² of aluminium sheets on steel beams, with a gutter. It starts after the columns are up. 6 days, 4 workers. Done when water poured on it runs only to the gutter.

An entry that says what is included, and how we know that it's done, earns (2 marks).

**Revise:** [[planning-and-scheduling/06-work-breakdown-structure|Work Breakdown Structure]].

</details>

## Question 2

The jetty has six activities.

| Activity | After | Days |
| --- | --- | --- |
| A: measure the river | - | 5 |
| B: drive the piles | A | 7 |
| C: order steel and wood | A | 4 |
| D: build the deck | B, C | 6 |
| E: build the waiting hall | C | 8 |
| F: fit rails and test | D, E | 3 |

### (a) The whole network
<!-- q: open id="ed6897e8" marks="9" -->

Draw the network. Find ES, EF, LS, LF and the total float of each activity, the critical path and the project duration. (9 marks)

<details><summary>Solution</summary>

**What we know:** the days and the order. **What we want:** duration $= ?$, critical path $= ?$, floats $= ?$

![The jetty network. A leads to B and C. B and C lead to D. C also leads to E. D and E lead to F. The critical path A, B, D, F is red](../../planning-and-scheduling/images/get501-m2-network.svg)

**What to check in your drawing** (2 marks): D waits for both B and C, and C has two arrows out, to D and to E.

Forward, at the merge D:

$$\begin{aligned}
ES_D &= \text{larger of } EF_B \text{ and } EF_C &&\text{put the values in} \\
ES_D &= \text{larger of } 12 \text{ and } 9 &&\text{take the larger} \\
ES_D &= \mathbf{12}
\end{aligned}$$

Backward, at C, which has two activities after it:

$$\begin{aligned}
LF_C &= \text{smaller of } LS_D \text{ and } LS_E &&\text{put the values in} \\
LF_C &= \text{smaller of } 12 \text{ and } 10 &&\text{take the smaller} \\
LF_C &= \mathbf{10}
\end{aligned}$$

| Activity | Days | ES | EF | LS | LF | Total float |
| --- | --- | --- | --- | --- | --- | --- |
| A | 5 | 0 | 5 | 0 | 5 | **0** |
| B | 7 | 5 | 12 | 5 | 12 | **0** |
| C | 4 | 5 | 9 | 6 | 10 | 1 |
| D | 6 | 12 | 18 | 12 | 18 | **0** |
| E | 8 | 9 | 17 | 10 | 18 | 1 |
| F | 3 | 18 | 21 | 18 | 21 | **0** |

The ES and EF columns earn (2 marks), the LS and LF columns (2 marks), and the floats (1 mark).

$$\begin{aligned}
\text{Duration} &= t_A + t_B + t_D + t_F &&\text{put the values in} \\
\text{Duration} &= 5 + 7 + 6 + 3 &&\text{add 7} \\
\text{Duration} &= 12 + 6 + 3 &&\text{add 6} \\
\text{Duration} &= 18 + 3 &&\text{add} \\
\text{Duration} &= \mathbf{21 \text{ days}}
\end{aligned}$$

The critical path is **A-B-D-F**, and the job takes **21 days** (2 marks).

**Revise:** [[planning-and-scheduling/14-critical-path-method-1|Critical Path Method 1]], [[planning-and-scheduling/15-critical-path-method-2|Critical Path Method 2]].

</details>

### (b) As a Gantt chart
<!-- q: sketch id="55c9c073" marks="4" -->

Activities A, B, C, D, E and F start at the end of days 0, 5, 5, 12, 9 and 18, and take 5, 7, 4, 6, 8 and 3 days. C and E can each finish 1 day late. Draw the Gantt chart, with the floats. (4 marks)

<details><summary>Solution</summary>

![A Gantt chart of the jetty. A runs from 0 to 5, B from 5 to 12, C from 5 to 9, D from 12 to 18, E from 9 to 17 and F from 18 to 21. C and E have a dashed float of one day](../../planning-and-scheduling/images/get501-m2-gantt.svg)

**What to check in your drawing:**

- Time goes across in days, with one row for each activity (1 mark).
- Every bar starts and ends on the right day (2 marks).
- C and E each have a dashed float of 1 day (1 mark).

**Revise:** [[planning-and-scheduling/35-bar-charts-line-of-balance-and-time-location-charts|Bar Charts, Line of Balance and Time-Location Charts]].

</details>

### (c) The hall takes longer
<!-- q: open id="46c1e0d1" marks="2" -->

A 21-day project has a waiting hall with a total float of 1 day. The hall takes 3 days longer than planned. When does the project end, if nothing else changes? (2 marks)

<details><summary>Solution</summary>

**What we want:** delay $= ?$

$$\begin{aligned}
\text{Project delay} &= \text{activity delay} - \text{float} &&\text{put the values in} \\
\text{Project delay} &= 3 - 1 &&\text{subtract} \\
\text{Project delay} &= \mathbf{2 \text{ days}}
\end{aligned}$$

This earns (1 mark). The project ends on day 21 + 2 = **23** (1 mark).

**Revise:** [[planning-and-scheduling/15-critical-path-method-2|Critical Path Method 2]].

</details>

## Question 3

Sand for the jetty and for a road comes from two quarries. The table gives the cost of moving one lorry-load, in ₦ ten thousand.

| From | To the jetty | To the road | Loads available |
| --- | --- | --- | --- |
| Quarry 1 | 3 | 5 | 50 |
| Quarry 2 | 4 | 2 | 70 |
| **Loads needed** | **60** | **40** | |

### (a) Write the transport problem
<!-- q: open id="36885c85" marks="7" -->

Write this as a linear program. Say what each variable means. (7 marks)

<details><summary>Solution</summary>

**Variables** (2 marks): $x_{ij}$ = loads moved from quarry $i$ to place $j$, where 1 is the jetty and 2 is the road.

**Objective** (1 mark): make the cost as small as possible, in ₦ ten thousand:

$$C = 3x_{11} + 5x_{12} + 4x_{21} + 2x_{22}$$

**A quarry can't send more than it has** (2 marks):

- Quarry 1: $x_{11} + x_{12} \le 50$
- Quarry 2: $x_{21} + x_{22} \le 70$

**Each place must get what it needs** (1 mark):

- Jetty: $x_{11} + x_{21} \ge 60$
- Road: $x_{12} + x_{22} \ge 40$

**Nothing negative** (1 mark): every $x_{ij} \ge 0$.

**Revise:** [[operations-research/02-formulating-linear-programs|Formulating Linear Programs]].

</details>

### (b) Two drivers, two plans
<!-- q: open id="4673622d" marks="5" -->

**Plan P:** quarry 1 sends 50 loads to the jetty; quarry 2 sends 10 to the jetty and 40 to the road. **Plan Q:** quarry 1 sends 10 loads to the jetty and 40 to the road; quarry 2 sends 50 to the jetty. Find the cost of each plan, and the saving. (5 marks)

<details><summary>Solution</summary>

**What we want:** $C_P = ?$, $C_Q = ?$, saving $= ?$ (all in ₦ ten thousand)

$$\begin{aligned}
C_P &= \text{sum of (cost} \times \text{loads)} &&\text{put the values in} \\
C_P &= 3 \times 50 + 4 \times 10 + 2 \times 40 &&\text{multiply 3 by 50} \\
C_P &= 150 + 4 \times 10 + 2 \times 40 &&\text{multiply 4 by 10} \\
C_P &= 150 + 40 + 2 \times 40 &&\text{multiply 2 by 40} \\
C_P &= 150 + 40 + 80 &&\text{add 40} \\
C_P &= 190 + 80 &&\text{add} \\
C_P &= \mathbf{270}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
C_Q &= \text{sum of (cost} \times \text{loads)} &&\text{put the values in} \\
C_Q &= 3 \times 10 + 5 \times 40 + 4 \times 50 &&\text{multiply 3 by 10} \\
C_Q &= 30 + 5 \times 40 + 4 \times 50 &&\text{multiply 5 by 40} \\
C_Q &= 30 + 200 + 4 \times 50 &&\text{multiply 4 by 50} \\
C_Q &= 30 + 200 + 200 &&\text{add 200} \\
C_Q &= 230 + 200 &&\text{add} \\
C_Q &= \mathbf{430}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\text{Saving} &= C_Q - C_P &&\text{put the values in} \\
\text{Saving} &= 430 - 270 &&\text{subtract} \\
\text{Saving} &= \mathbf{160}
\end{aligned}$$

**Plan P** is cheaper, by 160 × ₦10,000 = **₦1,600,000** (1 mark).

**Revise:** [[operations-research/02-formulating-linear-programs|Formulating Linear Programs]].

</details>

### (c) Check the loads
<!-- q: open id="cc60736a" marks="3" -->

Quarry 1 has 50 loads and quarry 2 has 70. A plan sends 50 loads from quarry 1 to the jetty, and from quarry 2 it sends 10 to the jetty and 40 to the road. The jetty needs 60 and the road needs 40. Show that the plan is allowed, and say what is left over. (3 marks)

<details><summary>Solution</summary>

**What we want:** jetty gets $= ?$, quarry 2 sends $= ?$

$$\begin{aligned}
\text{Jetty gets} &= x_{11} + x_{21} &&\text{put the values in} \\
\text{Jetty gets} &= 50 + 10 &&\text{add} \\
\text{Jetty gets} &= \mathbf{60 \text{ loads}}
\end{aligned}$$

$$\begin{aligned}
\text{Quarry 2 sends} &= x_{21} + x_{22} &&\text{put the values in} \\
\text{Quarry 2 sends} &= 10 + 40 &&\text{add} \\
\text{Quarry 2 sends} &= \mathbf{50 \text{ loads}}
\end{aligned}$$

The jetty gets its 60 and the road gets its 40 (1 mark). Quarry 1 sends all of its 50, and quarry 2 sends 50 of its 70, so no quarry sends too much (1 mark). That leaves **20 loads** in quarry 2 (1 mark).

**Revise:** [[operations-research/02-formulating-linear-programs|Formulating Linear Programs]].

</details>

## Question 4

### (a) Three cases
<!-- q: open id="bbe6a010" marks="4" -->

Decisions are made under certainty, risk or uncertainty. Say which one each case is, with a reason: (i) a signed contract pays ₦2 million on 1 March; (ii) the river was too high to work in 8 of the last 40 weeks; (iii) a new floating material has never been used anywhere. What makes risk different from uncertainty? (4 marks)

<details><summary>Solution</summary>

- **(i) Certainty**: you know what will happen (1 mark).
- **(ii) Risk**: there are records, so the chance is 8 out of 40, or 0.2 (1 mark).
- **(iii) Uncertainty**: there is nothing to count (1 mark).

In risk you know the **probabilities**, or can estimate them. In uncertainty you don't (1 mark).

**Revise:** [[engineering-economics/22-risk-and-uncertainty-1|Risk and Uncertainty 1]].

</details>

### (b) Wood or concrete?
<!-- q: open id="160365df" marks="7" -->

The table gives the yearly profit of two kinds of jetty, in millions of naira, for three states of the river. Find the expected profit of each. Which one would you choose, and what else makes it attractive?

| River | Chance | Wood | Concrete |
| --- | --- | --- | --- |
| Low | 0.2 | −2 | 3 |
| Normal | 0.5 | 6 | 5 |
| High | 0.3 | 4 | 3 | (7 marks)

<details><summary>Solution</summary>

**What we know:** each profit $x$ and its chance $p$. **What we want:** $E_\text{wood} = ?$, $E_\text{concrete} = ?$

$$\begin{aligned}
E_\text{wood} &= p_1 x_1 + p_2 x_2 + p_3 x_3 &&\text{put the values in} \\
E_\text{wood} &= 0.2 \times (-2) + 0.5 \times 6 + 0.3 \times 4 &&\text{multiply 0.2 by -2} \\
E_\text{wood} &= (-0.4) + 0.5 \times 6 + 0.3 \times 4 &&\text{multiply 0.5 by 6} \\
E_\text{wood} &= (-0.4) + 3 + 0.3 \times 4 &&\text{multiply 0.3 by 4} \\
E_\text{wood} &= (-0.4) + 3 + 1.2 &&\text{add 3} \\
E_\text{wood} &= 2.6 + 1.2 &&\text{add} \\
E_\text{wood} &= \mathbf{3.8 \text{ million naira}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
E_\text{concrete} &= p_1 x_1 + p_2 x_2 + p_3 x_3 &&\text{put the values in} \\
E_\text{concrete} &= 0.2 \times 3 + 0.5 \times 5 + 0.3 \times 3 &&\text{multiply 0.2 by 3} \\
E_\text{concrete} &= 0.6 + 0.5 \times 5 + 0.3 \times 3 &&\text{multiply 0.5 by 5} \\
E_\text{concrete} &= 0.6 + 2.5 + 0.3 \times 3 &&\text{multiply 0.3 by 3} \\
E_\text{concrete} &= 0.6 + 2.5 + 0.9 &&\text{add 2.5} \\
E_\text{concrete} &= 3.1 + 0.9 &&\text{add} \\
E_\text{concrete} &= \mathbf{4 \text{ million naira}}
\end{aligned}$$

This earns (2 marks).

Choose **concrete**: ₦4 million is more than ₦3.8 million on average (1 mark). It also never loses money (1 mark), and its profits are close together, between 3 and 5, so it is less risky (1 mark).

**Revise:** [[engineering-economics/23-risk-and-uncertainty-2|Risk and Uncertainty 2]].

</details>

### (c) What can go wrong?
<!-- q: open id="2c687721" marks="4" -->

Name the category of each risk, and what it does to the project: (i) the price of steel rises by 30%; (ii) the piling machine breaks down again and again. (4 marks)

<details><summary>Solution</summary>

- **(i) Market risk** (1 mark). The jetty costs more to build (1 mark).
- **(ii) Technical risk** (1 mark). They pay for repairs and lose working days (1 mark).

**Revise:** [[engineering-economics/22-risk-and-uncertainty-1|Risk and Uncertainty 1]].

</details>

## Question 5

### (a) A roof for the walkway
<!-- q: open id="cdfa0c4c" marks="6" -->

Passengers ask for a roof over the walkway. It costs ₦3.2 million and adds 4 days, and each day on site costs ₦450,000. The project has ₦5.5 million left for surprises. Find the full cost and the money left. Would you approve it? (6 marks)

<details><summary>Solution</summary>

**What we know:** building cost = ₦3,200,000, extra days = 4, daily cost = ₦450,000, money for surprises = ₦5,500,000. **What we want:** full cost $= ?$, money left $= ?$

$$\begin{aligned}
\text{Full cost} &= \text{building cost} + \text{extra days} \times \text{daily cost} &&\text{put the values in} \\
\text{Full cost} &= 3{,}200{,}000 + 4 \times 450{,}000 &&\text{multiply} \\
\text{Full cost} &= 3{,}200{,}000 + 1{,}800{,}000 &&\text{add} \\
\text{Full cost} &= \mathbf{5{,}000{,}000 \text{ naira}}
\end{aligned}$$

This earns (3 marks).

$$\begin{aligned}
\text{Money left} &= \text{money for surprises} - \text{full cost} &&\text{put the values in} \\
\text{Money left} &= 5{,}500{,}000 - 5{,}000{,}000 &&\text{subtract} \\
\text{Money left} &= \mathbf{500{,}000 \text{ naira}}
\end{aligned}$$

This earns (2 marks). The money is there, but only ₦500,000 would be left for every later surprise. So approve it only if the work is nearly finished, or if the client adds money. A clear decision with a reason earns (1 mark).

**Revise:** [[engineers-in-society/05-community-relations|Community Relations]].

</details>

### (b) The boat drivers say no
<!-- q: open id="80716464" marks="5" -->

Boat drivers must start to sell tickets on a phone. They know how to use the app, and they can do it. But they think that the government will use it to tax them, so they refuse. Name the five parts of ADKAR in order. Which one is missing, and what would you do? (5 marks)

<details><summary>Solution</summary>

**Awareness, desire, knowledge, ability, reinforcement** (2 marks).

**Desire** is missing: they don't **want** it, because they fear losing money (1 mark). Another lesson on the app won't help, because they already know how to use it (1 mark). Sit with them, answer the tax question honestly, and show what they gain, such as no lost cash (1 mark).

**Revise:** [[engineers-in-society/05-community-relations|Community Relations]].

</details>

### (c) Nine people talking
<!-- q: open id="0ad98e06" marks="4" -->

The jetty's team has 9 people. How many lines of communication does it have? Give one way to stop news from getting lost. (4 marks)

<details><summary>Solution</summary>

**What we know:** $n = 9$. **What we want:** $L = ?$

$$\begin{aligned}
L &= \frac{n \times (n - 1)}{2} &&\text{put 9 in} \\
L &= \frac{9 \times (9 - 1)}{2} &&\text{subtract in the bracket} \\
L &= \frac{9 \times 8}{2} &&\text{multiply on top} \\
L &= \frac{72}{2} &&\text{divide} \\
L &= \mathbf{36}
\end{aligned}$$

This earns (3 marks). Write a **communication plan** that says who tells whom, what, how and how often (1 mark).

**Revise:** [[engineers-in-society/05-community-relations|Community Relations]].

</details>

## Question 6

### (a) The river pays too
<!-- q: open id="0f8cd2e9" marks="6" -->

Building a jetty stirs up mud, kills some fish and removes a strip of mangrove trees. Name the four steps for dealing with an environmental impact, in order, with one answer for the jetty at each. Why is the order important? (6 marks)

<details><summary>Solution</summary>

Each step with an answer earns 1 mark (4 marks):

1. **Avoid:** build where there are no mangroves.
2. **Reduce:** hang a cloth curtain in the water to hold the mud, and don't drive piles when the fish lay eggs.
3. **Repair:** plant mangroves again on the bare bank.
4. **Compensate:** pay the fishers for the lost season, and put young fish in the river.

Start at the top, because harm that never happens needs no repair (1 mark). Money at the end doesn't bring the fish back (1 mark).

**Revise:** [[human-factors-and-ergonomics/01-what-ergonomics-is|What Ergonomics Is]].

</details>

### (b) Loads on the head
<!-- q: open id="b6862cea" marks="5" -->

The tallest porter at a jetty is 194 cm. Sandals add 2 cm, a load on the head adds 45 cm, and you want 9 cm to spare. How high must the roof beam be? Would the average porter do for this calculation? (5 marks)

<details><summary>Solution</summary>

**What we know:** height = 194 cm, sandals = 2 cm, load = 45 cm, spare = 9 cm. **What we want:** beam $= ?$

$$\begin{aligned}
\text{Beam} &= \text{height} + \text{sandals} + \text{load} + \text{spare} &&\text{put the values in} \\
\text{Beam} &= 194 + 2 + 45 + 9 &&\text{add 2} \\
\text{Beam} &= 196 + 45 + 9 &&\text{add 45} \\
\text{Beam} &= 241 + 9 &&\text{add} \\
\text{Beam} &= \mathbf{250 \text{ cm}}
\end{aligned}$$

This earns (4 marks). **No.** This is clearance, so we use the tallest. With the average, about half of the porters would hit the beam with their loads (1 mark).

**Revise:** [[human-factors-and-ergonomics/01-what-ergonomics-is|What Ergonomics Is]].

</details>

### (c) Two goals together
<!-- q: open id="8a5d5226" marks="4" -->

What are the two goals of ergonomics? Why isn't a hall with very soft beds a good design for a jetty's ticket seller? (4 marks)

<details><summary>Solution</summary>

The goals are people's **well-being** (1 mark) and the good **performance** of the whole system (1 mark).

A bed serves only the first one: the seller is comfortable, but falls asleep and can't reach the tickets (1 mark). A good chair at the right height serves both (1 mark).

**Revise:** [[human-factors-and-ergonomics/01-what-ergonomics-is|What Ergonomics Is]].

</details>

## About this mock exam

We hold no past paper for GET 501, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three GET 501 mocks together touch every topic on the course page. The projects and prices are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/get501_mocks.py`.
