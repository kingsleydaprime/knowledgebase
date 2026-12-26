---
id: 32661379-00cf-4383-8039-ee2519298d49
kind: exam
minutes: 120
choose: 4
---

# GET 501 Mock Exam 3

One project runs through this paper: solar panels on a market's roof. It covers the process groups, leadership, PERT with an early deadline, a cheapest-cost linear program, the three objectives, payback, earned value, communication and teams. Sit it closed book, on paper, in one go. You need a simple calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Five humps
<!-- q: open id="a487036f" marks="5" -->

Name the five PMBOK process groups. Which one takes the most work, and when? Which one runs beside the others nearly all the way? (5 marks)

<details><summary>Solution</summary>

**Initiating, planning, executing, monitoring and controlling, closing** (2 marks, for all five in order).

- **Executing** takes the most work, in the middle of the project (1 mark). Most of the money goes there too (1 mark).
- **Monitoring and controlling** runs beside the others, from planning to the end (1 mark).

**Revise:** [[planning-and-scheduling/04-pmbok-1|PMBOK 1]].

</details>

### (b) Direct, coach, influence, decide
<!-- q: open id="0714cd83" marks="6" -->

A project manager puts solar panels on a market roof. For each case, name the best leadership move and say what the manager does: (i) a worker stands on the roof without a rope; (ii) the traders' union, which the manager can't order, must close the market for one Sunday; (iii) an apprentice joins the cables badly. (6 marks)

<details><summary>Solution</summary>

Each move earns 1 mark, and each action 1 mark (6 marks):

- **(i) Direct.** "Come down now, and put on the rope." Danger needs a clear order.
- **(ii) Influence.** Show the union what it gains, such as cheaper light, and offer two Sundays to choose from.
- **(iii) Coach.** Join one cable slowly, do the next one together, then watch the apprentice do the third.

**Revise:** [[planning-and-scheduling/40-leadership-and-project-management|Leadership and Project Management]].

</details>

### (c) One A only
<!-- q: open id="6517856a" marks="4" -->

In a RACI chart, one decision has two people marked A. What do the four letters mean, and what is wrong here? (4 marks)

<details><summary>Solution</summary>

**Responsible** does the work, **accountable** has the final say, **consulted** is asked before, and **informed** is told after (2 marks).

Each decision needs exactly **one A** (1 mark). With two, each may wait for the other, or they may give opposite answers, and nobody can settle it (1 mark).

**Revise:** [[planning-and-scheduling/40-leadership-and-project-management|Leadership and Project Management]].

</details>

## Question 2

The solar roof has four activities. The times are in days.

| Activity | After | Optimistic $a$ | Most likely $m$ | Pessimistic $b$ |
| --- | --- | --- | --- | --- |
| A: check the roof | - | 2 | 3 | 4 |
| B: make the steel frame | A | 3 | 6 | 9 |
| C: bring in the panels | A | 5 | 8 | 17 |
| D: fit, connect and test | B, C | 3 | 4 | 11 |

### (a) Expected times and variances
<!-- q: open id="46245444" marks="8" -->

Find the expected time of each activity, the critical path and the expected project time. Then find the variance of the critical path. (8 marks)

<details><summary>Solution</summary>

**What we know:** $a$, $m$ and $b$ from the table. **What we want:** $t_A = ?$, $t_B = ?$, $t_C = ?$, $t_D = ?$, $T_e = ?$, $\sigma^2 = ?$

$$\begin{aligned}
t_A &= \frac{a + 4m + b}{6} &&\text{put the values in} \\
t_A &= \frac{2 + 4 \times 3 + 4}{6} &&\text{multiply 4 by 3} \\
t_A &= \frac{2 + 12 + 4}{6} &&\text{add 12 on top} \\
t_A &= \frac{14 + 4}{6} &&\text{add on top} \\
t_A &= \frac{18}{6} &&\text{divide} \\
t_A &= \mathbf{3 \text{ days}}
\end{aligned}$$

$$\begin{aligned}
t_B &= \frac{a + 4m + b}{6} &&\text{put the values in} \\
t_B &= \frac{3 + 4 \times 6 + 9}{6} &&\text{multiply 4 by 6} \\
t_B &= \frac{3 + 24 + 9}{6} &&\text{add 24 on top} \\
t_B &= \frac{27 + 9}{6} &&\text{add on top} \\
t_B &= \frac{36}{6} &&\text{divide} \\
t_B &= \mathbf{6 \text{ days}}
\end{aligned}$$

$$\begin{aligned}
t_C &= \frac{a + 4m + b}{6} &&\text{put the values in} \\
t_C &= \frac{5 + 4 \times 8 + 17}{6} &&\text{multiply 4 by 8} \\
t_C &= \frac{5 + 32 + 17}{6} &&\text{add 32 on top} \\
t_C &= \frac{37 + 17}{6} &&\text{add on top} \\
t_C &= \frac{54}{6} &&\text{divide} \\
t_C &= \mathbf{9 \text{ days}}
\end{aligned}$$

$$\begin{aligned}
t_D &= \frac{a + 4m + b}{6} &&\text{put the values in} \\
t_D &= \frac{3 + 4 \times 4 + 11}{6} &&\text{multiply 4 by 4} \\
t_D &= \frac{3 + 16 + 11}{6} &&\text{add 16 on top} \\
t_D &= \frac{19 + 11}{6} &&\text{add on top} \\
t_D &= \frac{30}{6} &&\text{divide} \\
t_D &= \mathbf{5 \text{ days}}
\end{aligned}$$

The four times earn (4 marks), 1 each.

![The solar roof network. A, 3 days, leads to B, 6, and C, 9, and both lead to D, 5. The critical path A, C, D is red](../../planning-and-scheduling/images/get501-m3-network.svg)

$$\begin{aligned}
\text{A-B-D} &= t_A + t_B + t_D &&\text{put the values in} \\
\text{A-B-D} &= 3 + 6 + 5 &&\text{add 6} \\
\text{A-B-D} &= 9 + 5 &&\text{add} \\
\text{A-B-D} &= \mathbf{14 \text{ days}}
\end{aligned}$$

$$\begin{aligned}
\text{A-C-D} &= t_A + t_C + t_D &&\text{put the values in} \\
\text{A-C-D} &= 3 + 9 + 5 &&\text{add 9} \\
\text{A-C-D} &= 12 + 5 &&\text{add} \\
\text{A-C-D} &= \mathbf{17 \text{ days}}
\end{aligned}$$

The critical path is **A-C-D**, and $T_e =$ **17 days** (2 marks).

$$\begin{aligned}
V_A &= \left(\frac{b - a}{6}\right)^2 &&\text{put the values in} \\
V_A &= \left(\frac{4 - 2}{6}\right)^2 &&\text{subtract on top} \\
V_A &= \left(\frac{2}{6}\right)^{2} &&\text{divide} \\
V_A &= 0.33333^{2} &&\text{square 0.33333} \\
V_A &\approx \mathbf{0.1111}
\end{aligned}$$

$$\begin{aligned}
V_C &= \left(\frac{b - a}{6}\right)^2 &&\text{put the values in} \\
V_C &= \left(\frac{17 - 5}{6}\right)^2 &&\text{subtract on top} \\
V_C &= \left(\frac{12}{6}\right)^{2} &&\text{divide} \\
V_C &= 2^{2} &&\text{square} \\
V_C &= \mathbf{4}
\end{aligned}$$

$$\begin{aligned}
V_D &= \left(\frac{b - a}{6}\right)^2 &&\text{put the values in} \\
V_D &= \left(\frac{11 - 3}{6}\right)^2 &&\text{subtract on top} \\
V_D &= \left(\frac{8}{6}\right)^{2} &&\text{divide} \\
V_D &= 1.33333^{2} &&\text{square 1.33333} \\
V_D &\approx \mathbf{1.7778}
\end{aligned}$$

$$\begin{aligned}
\sigma^2 &= V_A + V_C + V_D &&\text{put the values in} \\
\sigma^2 &= 0.1111 + 4 + 1.7778 &&\text{add 4} \\
\sigma^2 &= 4.1111 + 1.7778 &&\text{add} \\
\sigma^2 &\approx \mathbf{5.8889}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[planning-and-scheduling/19-pert-1|PERT 1]], [[planning-and-scheduling/20-pert-2|PERT 2]].

</details>

### (b) Before the holiday
<!-- q: open id="8db1df1e" marks="5" -->

The market wants the lights in 15 days. The critical path has $T_e = 17$ days and $\sigma^2 = 5.8889$. Find the chance. Use $\Phi(0.82) = 0.7939$. (5 marks)

<details><summary>Solution</summary>

**What we know:** $T = 15$, $T_e = 17$, $\sigma^2 = 5.8889$. **What we want:** $Z = ?$, $P = ?$

$$\begin{aligned}
Z &= \frac{T - T_e}{\sqrt{\sigma^2}} &&\text{put the values in} \\
Z &= \frac{15 - 17}{\sqrt{5.8889}} &&\text{subtract on top} \\
Z &= \frac{-2}{\sqrt{5.8889}} &&\text{take the square root} \\
Z &= \frac{-2}{2.4267} &&\text{divide} \\
Z &\approx \mathbf{-0.82}
\end{aligned}$$

This earns (3 marks). $Z$ is negative, because the date is **before** the expected time. The table gives the positive side, so take it from 1:

$$\begin{aligned}
P &= 1 - \Phi(0.82) &&\text{put the value in} \\
P &= 1 - 0.7939 &&\text{subtract} \\
P &= \mathbf{0.2061}
\end{aligned}$$

The chance is only about **21%** (2 marks).

**Revise:** [[planning-and-scheduling/20-pert-2|PERT 2]].

</details>

### (c) What date is a coin toss?
<!-- q: open id="b40a80dc" marks="2" -->

A project has $T_e = 17$ days. What is the chance, by PERT, that it finishes within 17 days? Would you promise that date to a client? (2 marks)

<details><summary>Solution</summary>

**50%**, because $Z = 0$ there (1 mark). No: it is like tossing a coin. Promise a later date, with a better chance (1 mark).

**Revise:** [[planning-and-scheduling/20-pert-2|PERT 2]].

</details>

## Question 3

The panels come with batteries and tools. Two kinds of vehicle can bring them.

| | Batteries (a trip) | Crates of panels (a trip) | Cost (₦ thousand a trip) |
| --- | --- | --- | --- |
| Van | 3 | 1 | 4 |
| Pickup | 1 | 2 | 6 |
| **Needed, at least** | **12** | **14** | |

### (a) Write the linear program
<!-- q: open id="b6ad1c35" marks="5" -->

Write the problem of finding the cheapest trips as a linear program. (5 marks)

<details><summary>Solution</summary>

**Variables** (1 mark): $x$ = trips of the van, and $y$ = trips of the pickup.

**Objective** (1 mark): make the cost as small as possible, in thousands of naira:

$$C = 4x + 6y$$

**Subject to** (3 marks, 1 for each line):

- batteries: $3x + y \ge 12$
- crates: $x + 2y \ge 14$
- nothing negative: $x \ge 0$ and $y \ge 0$

**Revise:** [[operations-research/02-formulating-linear-programs|Formulating Linear Programs]].

</details>

### (b) The cheapest trips
<!-- q: open id="a208ba78" marks="7" -->

Make $C = 4x + 6y$ (thousand naira) as small as possible, when $3x + y \ge 12$, $x + 2y \ge 14$, and $x$ and $y$ aren't negative. Draw the region, find its corners and give the best plan. (7 marks)

<details><summary>Solution</summary>

**What we want:** $x = ?$, $y = ?$, $C = ?$

![The region of possible plans is above both lines, with corners (0, 12), (2, 6) and (14, 0). The cheapest corner is (2, 6)](../../planning-and-scheduling/images/get501-m3-lp.svg)

**What to check in your drawing** (2 marks): both lines are right, and the region is **above** them, because these limits say "at least".

Where the lines cross, both are equations. From the first, $y = 12 - 3x$. Put that in the second:

$$\begin{aligned}
x + 2y &= 14 &&\text{put 12 − 3x in place of y} \\
x + 2(12 - 3x) &= 14 &&\text{open the bracket} \\
x + 24 - 6x &= 14 &&\text{collect the } x \text{ terms} \\
24 - 5x &= 14 &&\text{add } 5x \text{ to both sides} \\
24 &= 14 + 5x &&\text{subtract 14 from both sides} \\
10 &= 5x &&\text{divide both sides by 5} \\
x &= \mathbf{2}
\end{aligned}$$

$$\begin{aligned}
y &= 12 - 3x &&\text{put the value in} \\
y &= 12 - 3 \times 2 &&\text{multiply} \\
y &= 12 - 6 &&\text{subtract} \\
y &= \mathbf{6}
\end{aligned}$$

The crossing point earns (3 marks).

| Corner | $4x$ | $6y$ | $C$ |
| --- | --- | --- | --- |
| (0, 12) | 0 | 72 | 72 |
| (2, 6) | 8 | 36 | **44** |
| (14, 0) | 56 | 0 | 56 |

The best plan is **2 trips of the van and 6 of the pickup, for ₦44,000** (2 marks).

**Revise:** [[operations-research/03-the-geometry-of-linear-programs|The Geometry of Linear Programs]].

</details>

### (c) Why look only at corners?
<!-- q: open id="1140e0ba" marks="3" -->

In a linear program with two variables, why is it enough to check the corners of the region? What are the decision variables, the objective and the constraints, in one line each? (3 marks)

<details><summary>Solution</summary>

The profit or cost is a straight line. Slide it across the region, and the last point that it touches is always a corner, or a whole edge between two corners (1 mark).

- **Decision variables**: the amounts that we may choose. **Objective**: what we want as big or as small as possible (1 mark).
- **Constraints**: the limits that every plan must respect (1 mark).

**Revise:** [[operations-research/03-the-geometry-of-linear-programs|The Geometry of Linear Programs]], [[operations-research/02-formulating-linear-programs|Formulating Linear Programs]].

</details>

## Question 4

### (a) Three corners that fight
<!-- q: sketch id="1553e311" marks="5" -->

Draw the triangle of the three objectives of a project. A client wants the solar roof two weeks earlier, for the same money. What gives way, and what should the manager say? (5 marks)

<details><summary>Solution</summary>

![A triangle with quality at the top, time at the left and cost at the right](../../planning-and-scheduling/images/get501-m3-triangle.svg)

**What to check in your drawing** (2 marks): the three corners are quality, time and cost, and they are joined.

If time is cut and the cost is fixed, **quality** gives way: the work is rushed, or tests are left out (1 mark). The manager should say so openly (1 mark), and offer choices: pay for overtime, do a smaller part first, or keep the date (1 mark).

**Revise:** [[engineering-economics/37-projects-1|Projects 1]].

</details>

### (b) Late, or overtime?
<!-- q: open id="570aae46" marks="5" -->

The roof will be 4 weeks late, and the contract takes ₦350,000 for each late week. A night team would remove the delay for ₦950,000. Is it worth paying? (5 marks)

<details><summary>Solution</summary>

**What we know:** 4 weeks, ₦350,000 a week, night team = ₦950,000. **What we want:** net gain $= ?$

$$\begin{aligned}
\text{Penalty avoided} &= \text{weeks} \times \text{penalty a week} &&\text{put the values in} \\
\text{Penalty avoided} &= 4 \times 350{,}000 &&\text{multiply} \\
\text{Penalty avoided} &= \mathbf{1{,}400{,}000 \text{ naira}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\text{Net gain} &= \text{penalty avoided} - \text{night team} &&\text{put the values in} \\
\text{Net gain} &= 1{,}400{,}000 - 950{,}000 &&\text{subtract} \\
\text{Net gain} &= \mathbf{450{,}000 \text{ naira}}
\end{aligned}$$

This earns (2 marks). It is positive, so **yes** (1 mark).

**Revise:** [[engineering-economics/37-projects-1|Projects 1]].

</details>

### (c) Does the sun pay?
<!-- q: open id="41b1607a" marks="5" -->

A solar roof costs ₦18 million. The market now spends ₦7.5 million a year on diesel, and the roof ends that. The roof needs ₦1.5 million a year for care. After how many years is the money back? Name one gain that this number leaves out. (5 marks)

<details><summary>Solution</summary>

**What we know:** cost = ₦18 million, diesel saved = ₦7.5 million a year, care = ₦1.5 million a year. **What we want:** yearly saving $= ?$, payback time $= ?$

$$\begin{aligned}
\text{Yearly saving} &= \text{diesel saved} - \text{care} &&\text{put the values in} \\
\text{Yearly saving} &= 7.5 - 1.5 &&\text{subtract} \\
\text{Yearly saving} &= \mathbf{6 \text{ million naira}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\text{Payback time} &= \frac{\text{cost}}{\text{yearly saving}} &&\text{put the values in} \\
\text{Payback time} &= \frac{18}{6} &&\text{divide} \\
\text{Payback time} &= \mathbf{3 \text{ years}}
\end{aligned}$$

This earns (2 marks). It leaves out the quiet, the clean air, or the light at night that keeps traders safe (1 mark, for any one).

**Revise:** [[human-factors-and-ergonomics/01-what-ergonomics-is|What Ergonomics Is]], [[engineering-economics/37-projects-1|Projects 1]].

</details>

## Question 5

### (a) Two contractors
<!-- q: open id="d03bf52a" marks="8" -->

Two contractors each work on half of the roof. All the numbers are in millions of naira.

| | PV | EV | AC |
| --- | --- | --- | --- |
| Contractor X | 10 | 9 | 9 |
| Contractor Y | 10 | 11 | 12.5 |

Find SPI and CPI for each. Say who is faster, and who gives more work for the money. (8 marks)

<details><summary>Solution</summary>

**What we want:** for X and for Y, $SPI = ?$ and $CPI = ?$

$$\begin{aligned}
SPI_X &= \frac{EV}{PV} &&\text{put the values in} \\
SPI_X &= \frac{9}{10} &&\text{divide} \\
SPI_X &= \mathbf{0.9}
\end{aligned}$$

$$\begin{aligned}
CPI_X &= \frac{EV}{AC} &&\text{put the values in} \\
CPI_X &= \frac{9}{9} &&\text{divide} \\
CPI_X &= \mathbf{1}
\end{aligned}$$

X earns (3 marks).

$$\begin{aligned}
SPI_Y &= \frac{EV}{PV} &&\text{put the values in} \\
SPI_Y &= \frac{11}{10} &&\text{divide} \\
SPI_Y &= \mathbf{1.1}
\end{aligned}$$

$$\begin{aligned}
CPI_Y &= \frac{EV}{AC} &&\text{put the values in} \\
CPI_Y &= \frac{11}{12.5} &&\text{divide} \\
CPI_Y &= \mathbf{0.88}
\end{aligned}$$

Y earns (3 marks).

- **Y is faster**: 1.1 is above 1, so Y is ahead, and X is a little behind (1 mark).
- **X gives more for the money**: X gets a full naira of work for each naira, and Y gets 88 kobo (1 mark).

**Revise:** [[planning-and-scheduling/39-earned-value|Earned Value]].

</details>

### (b) Reading a Gantt chart
<!-- q: open id="1e57702c" marks="4" -->

A Gantt chart has these bars, from the end of one day to the end of another: P from 0 to 4, Q from 4 to 9, R from 2 to 8, S from 9 to 12. (i) What runs on day 6? (ii) How long is the project? (iii) S waits for Q. Can you see that from the bars? Explain. (4 marks)

<details><summary>Solution</summary>

- **(i) Q and R** (1 mark). Day 6 lies between 5 and 6, and both bars cover it.
- **(ii) 12 days** (1 mark), where the last bar ends.
- **(iii) No** (1 mark). You see that S starts when Q ends, but the bars don't say whether S **waits** for Q. The network shows that (1 mark).

**Revise:** [[planning-and-scheduling/35-bar-charts-line-of-balance-and-time-location-charts|Bar Charts, Line of Balance and Time-Location Charts]].

</details>

### (c) Who is told?
<!-- q: open id="962f33b6" marks="3" -->

A solar roof's index for cost is 0.88 and falling every week. The manager waits for the monthly report to mention it. Why is that a mistake, and what should the manager do? (3 marks)

<details><summary>Solution</summary>

Bad news grows while it waits: each week, more money is lost (1 mark). The manager should find the cause now, starting with the biggest cost (1 mark), and tell the client early, with a plan for the repair (1 mark).

**Revise:** [[planning-and-scheduling/39-earned-value|Earned Value]], [[engineers-in-society/05-community-relations|Community Relations]].

</details>

## Question 6

### (a) Plan the talking
<!-- q: open id="e0f05e69" marks="5" -->

Make a communication plan for the solar roof, with five columns and three rows: the traders, the market union and the client. (5 marks)

<details><summary>Solution</summary>

| Who | What | How | How often | Who tells them |
| --- | --- | --- | --- | --- |
| Traders | which rows close, and when | a walk through the market with a loudspeaker | the day before | community officer |
| Union | progress and problems | meeting | every week | project manager |
| Client | cost, time and risks | written report | every month | project manager |

The five columns earn (2 marks). Each sensible row, with a person in the last column, earns 1 mark (3 marks).

**Revise:** [[engineers-in-society/05-community-relations|Community Relations]].

</details>

### (b) The team doubles
<!-- q: open id="6ed25853" marks="5" -->

The solar team has 7 people. A second team joins, and now there are 15. How many times more lines of communication are there? (5 marks)

<details><summary>Solution</summary>

**What we know:** $n = 7$, then $n = 15$. **What we want:** lines before $= ?$, lines after $= ?$, ratio $= ?$

$$\begin{aligned}
L &= \frac{n \times (n - 1)}{2} &&\text{put 7 in} \\
L &= \frac{7 \times (7 - 1)}{2} &&\text{subtract in the bracket} \\
L &= \frac{7 \times 6}{2} &&\text{multiply on top} \\
L &= \frac{42}{2} &&\text{divide} \\
L &= \mathbf{21}
\end{aligned}$$

$$\begin{aligned}
L &= \frac{n \times (n - 1)}{2} &&\text{put 15 in} \\
L &= \frac{15 \times (15 - 1)}{2} &&\text{subtract in the bracket} \\
L &= \frac{15 \times 14}{2} &&\text{multiply on top} \\
L &= \frac{210}{2} &&\text{divide} \\
L &= \mathbf{105}
\end{aligned}$$

These earn (4 marks), 2 each.

$$\begin{aligned}
\text{Ratio} &= \frac{\text{lines after}}{\text{lines before}} &&\text{put the values in} \\
\text{Ratio} &= \frac{105}{21} &&\text{divide} \\
\text{Ratio} &= \mathbf{5}
\end{aligned}$$

The team is about twice as big, with **5 times** as many lines (1 mark).

**Revise:** [[engineers-in-society/05-community-relations|Community Relations]].

</details>

### (c) A team in a storm
<!-- q: open id="054e1435" marks="5" -->

Name the four stages of a new team in order. The two solar teams now argue about tools and about who gives orders. Which stage is this? Give two things that the manager should do. (5 marks)

<details><summary>Solution</summary>

**Forming, storming, norming, performing** (2 marks).

This is **storming** (1 mark). Any two of these earn (2 marks):

- Write down who does what, and who decides.
- Bring both teams together, and agree on rules for the tools.
- Listen to both sides before choosing.
- Let them do one small job together, and praise it.

**Revise:** [[planning-and-scheduling/41-managing-project-teams|Managing Project Teams]].

</details>

## About this mock exam

We hold no past paper for GET 501, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three GET 501 mocks together touch every topic on the course page. The projects and prices are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/get501_mocks.py`.
