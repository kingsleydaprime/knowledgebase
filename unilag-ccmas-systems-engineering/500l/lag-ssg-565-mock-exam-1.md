---
id: 541df556-4829-4f7c-ad5c-a3b10392ebdc
kind: exam
minutes: 120
choose: 4
---

# LAG-SSG 565 Mock Exam 1

This paper covers work breakdown, arrow and box networks, precedence links, the critical path, critical resource diagrams, PERT, crashing, line of balance, earned value and MS Project. Sit it closed book, on paper, in one go. You need a calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Start every calculation with the formula, and show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Forty graduation gowns
<!-- q: sketch id="1ddfd50e" marks="6" -->

A tailor will make 40 graduation gowns and deliver them to a faculty. Draw a work breakdown structure with three levels. Use three major parts, and give each one two work packages. (6 marks)

<details><summary>Solution</summary>

![A tree with 40 gowns at the top. Materials splits into buy cloth and buy zips, Gowns splits into cut cloth and sew gowns, and Handover splits into pack gowns and deliver gowns](../../planning-and-scheduling/images/lag565-m1-wbs.svg)

**What to check in your drawing:**

- The whole project is alone at the top (1 mark).
- Three major parts stand under it (2 marks).
- Each part has two work packages, small enough to time and price (2 marks).
- Delivery is in the tree, because the client asked for it (1 mark).

Your parts may have other names.

**Revise:** [[planning-and-scheduling/06-work-breakdown-structure|The Work Breakdown Structure]].

</details>

### (b) Something is missing
<!-- q: open id="051f54e1" marks="4" -->

A tailor's work breakdown structure for 40 gowns has only Cloth, Sewing and Packing. The contract also says that the gowns must be delivered. Which rule is broken, and what will happen if nobody notices? (4 marks)

<details><summary>Solution</summary>

- The **100% rule** is broken (1 mark). A work breakdown structure must hold all the work of the project, and nothing outside it (1 mark).
- Delivery has no time and no cost in the plan (1 mark), so it will turn up at the end as extra work, and the job will be late or over budget (1 mark).

**Revise:** [[planning-and-scheduling/06-work-breakdown-structure|The Work Breakdown Structure]].

</details>

### (c) Boxes or arrows?
<!-- q: open id="8cdbb7ba" marks="5" -->

A network can be drawn as activity on node (AON) or as activity on arrow (AOA). Give two differences between them. Then say which one MS Project uses, and which one may need a dummy activity. (5 marks)

<details><summary>Solution</summary>

- In AON a box is an activity, and an arrow only shows who waits. In AOA the arrow is the activity, and a circle is an event (2 marks).
- AON can show all four links (FS, SS, FF and SF). AOA shows only finish to start (1 mark).
- MS Project uses **AON** (1 mark).
- **AOA** may need dummies (1 mark).

**Revise:** [[planning-and-scheduling/09-network-diagrams-2|Network Diagrams 2]].

</details>

## Question 2

A shop floor has four activities.

| Activity | Days | Link |
| :-- | --: | :-- |
| A Pour concrete | 3 | starts on day 0 |
| B Lay tiles | 4 | FS(A,B) with a lag of 2 |
| C Paint walls | 5 | SS(B,C) = 1 |
| D Fit shelves | 2 | after B and C finish |

### (a) When will the shop be ready?
<!-- q: open id="4b683083" marks="8" -->

Find the earliest start and finish of every activity, and the project time. (8 marks)

<details><summary>Solution</summary>

**What we know:** the days and links in the table. **What we want:** ES and EF of A, B, C and D $= ?$, project time $= ?$

A runs from day 0 to day **3** (1 mark).

$$\begin{aligned}
ES_B &= EF_A + \text{lag} &&\text{put the values in} \\
ES_B &= 3 + 2 &&\text{add} \\
ES_B &= \mathbf{5}
\end{aligned}$$

So B runs from day 5 to day $5 + 4 = 9$ (2 marks).

$$\begin{aligned}
ES_C &= ES_B + \text{gap} &&\text{put the values in} \\
ES_C &= 5 + 1 &&\text{add} \\
ES_C &= \mathbf{6}
\end{aligned}$$

So C runs from day 6 to day $6 + 5 = 11$ (2 marks).

$$\begin{aligned}
ES_D &= \max(EF_B,\ EF_C) &&\text{put the values in} \\
ES_D &= \max(9,\ 11) &&\text{take the bigger one} \\
ES_D &= \mathbf{11}
\end{aligned}$$

So D runs from day 11 to day $11 + 2 = 13$ (2 marks). The project takes **13 days** (1 mark).

![Bars for the shop floor. A runs from day 0 to 3, B from 5 to 9, C from 6 to 11, and D from 11 to 13](../../planning-and-scheduling/images/lag565-m1-floor.svg)

**Revise:** [[planning-and-scheduling/12-precedence-relationships-1|Precedence Relationships 1]].

</details>

### (b) Which link fits?
<!-- q: open id="5114f734" marks="4" -->

Name the link (FS, SS, FF or SF) for each case: (i) roofing begins when the walls are complete; (ii) the driver begins loading one hour after packing begins; (iii) cleaning can't end until the painting ends; (iv) the old generator can't be switched off until the new one has started. (4 marks)

<details><summary>Solution</summary>

- **(i)** **FS**, finish to start (1 mark).
- **(ii)** **SS**, start to start, with a gap of 1 hour (1 mark).
- **(iii)** **FF**, finish to finish (1 mark).
- **(iv)** **SF**, start to finish (1 mark). The new one's start controls the old one's finish.

**Revise:** [[planning-and-scheduling/12-precedence-relationships-1|Precedence Relationships 1]].

</details>

### (c) Cement that dries at once
<!-- q: open id="5430e665" marks="3" -->

With normal cement the shop is ready on day 13. A fast cement removes the lag of 2 days between A and B. What is the new project time, and why does the whole saving reach the end? (3 marks)

<details><summary>Solution</summary>

**What we know:** old time 13 days, lag removed 2 days. **What we want:** new time $= ?$

B, C and D each move 2 days earlier:

$$\begin{aligned}
\text{new time} &= \text{old time} - \text{lag removed} &&\text{put the values in} \\
\text{new time} &= 13 - 2 &&\text{subtract} \\
\text{new time} &= \mathbf{11 \text{ days}}
\end{aligned}$$

This earns (2 marks). Everything after A hangs on the start of B, and no other path is waiting to take over (1 mark).

**Revise:** [[planning-and-scheduling/12-precedence-relationships-1|Precedence Relationships 1]].

</details>

## Question 3

A faculty wants Wi-Fi in its new block.

| Activity | After | Days |
| :-- | :-- | --: |
| A Survey the block | — | 2 |
| B Buy routers | A | 5 |
| C Lay cables | A | 4 |
| D Put up brackets | A | 3 |
| E Fix routers | B, C | 2 |
| F Bring power | D | 3 |
| G Test | E, F | 2 |

### (a) The full table
<!-- q: open id="3c19d4d0" marks="9" -->

Find ES, EF, LS, LF and total float for every activity. Give the project time and the critical path. (9 marks)

<details><summary>Solution</summary>

**What we know:** the days in the table. **What we want:** ES, EF, LS, LF and float $= ?$, project time $= ?$

Going forward, $EF = ES + t$, and ES is the **biggest** EF before it. Going back, $LS = LF - t$, and LF is the **smallest** LS after it. Float is $LS - ES$.

| Activity | $t$ | ES | EF | LS | LF | Float |
| :-- | --: | --: | --: | --: | --: | --: |
| A | 2 | 0 | 2 | 0 | 2 | **0** |
| B | 5 | 2 | 7 | 2 | 7 | **0** |
| C | 4 | 2 | 6 | 3 | 7 | 1 |
| D | 3 | 2 | 5 | 3 | 6 | 1 |
| E | 2 | 7 | 9 | 7 | 9 | **0** |
| F | 3 | 5 | 8 | 6 | 9 | 1 |
| G | 2 | 9 | 11 | 9 | 11 | **0** |

- The ES and EF columns (3 marks).
- The LS and LF columns (3 marks).
- The float column (1 mark).
- The project takes **11 days** (1 mark), and the critical path is **A-B-E-G** (1 mark).

![The Wi-Fi network. The critical path A, B, E, G is red](../../planning-and-scheduling/images/lag565-m1-wifi.svg)

**Revise:** [[planning-and-scheduling/15-critical-path-method-2|Critical Path Method 2]].

</details>

### (b) The brackets are late
<!-- q: open id="e1c80f59" marks="3" -->

In a Wi-Fi project, "put up brackets" has a total float of 1 day, and the project time is 11 days. The brackets finish 3 days late. How long does the project take now? (3 marks)

<details><summary>Solution</summary>

**What we know:** delay 3 days, float 1 day, project time 11 days. **What we want:** new time $= ?$

$$\begin{aligned}
\text{new time} &= \text{old time} + (\text{delay} - \text{float}) &&\text{put the values in} \\
\text{new time} &= 11 + (3 - 1) &&\text{work out the bracket} \\
\text{new time} &= 11 + 2 &&\text{add} \\
\text{new time} &= \mathbf{13 \text{ days}}
\end{aligned}$$

The bracket earns (2 marks), and the answer earns (1 mark). The float swallows the first day only.

**Revise:** [[planning-and-scheduling/15-critical-path-method-2|Critical Path Method 2]].

</details>

### (c) Whose float is it?
<!-- q: open id="c3bbf121" marks="3" -->

Job D (day 2 to 5) is followed only by job F (day 5 to 8), and F is followed by a critical job that starts on day 9. Find the free float of D and of F. If D uses up one day, how much is left for F? (3 marks)

<details><summary>Solution</summary>

**What we know:** $EF_D = 5$, $ES_F = 5$, $EF_F = 8$, and the next job starts on day 9. **What we want:** free float of D $= ?$, free float of F $= ?$

$$\begin{aligned}
\text{free float}_D &= ES_F - EF_D &&\text{put the values in} \\
\text{free float}_D &= 5 - 5 &&\text{subtract} \\
\text{free float}_D &= \mathbf{0 \text{ days}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\text{free float}_F &= ES_\text{next} - EF_F &&\text{put the values in} \\
\text{free float}_F &= 9 - 8 &&\text{subtract} \\
\text{free float}_F &= \mathbf{1 \text{ day}}
\end{aligned}$$

This earns (1 mark). The two jobs share that one day. If D uses it, **nothing** is left for F (1 mark).

**Revise:** [[planning-and-scheduling/15-critical-path-method-2|Critical Path Method 2]].

</details>

## Question 4

Three people prepare a hall for an event.

| Who | Job | Hours | After |
| :-- | :-- | --: | :-- |
| Kemi | Sweep hall | 1 | — |
| Uche | Carry chairs | 3 | Sweep hall |
| Kemi | Hang lights | 2 | Sweep hall |
| Uche | Set sound | 2 | Hang lights |
| Tola | Test sound | 1 | Set sound |

### (a) Draw the people
<!-- q: sketch id="795c8dde" marks="6" -->

Draw the critical resource diagram. Uche carries the chairs before he sets the sound. Show the resource arrow differently from the job arrows. (6 marks)

<details><summary>Solution</summary>

![The hall diagram. Kemi sweeps, then arrows go to Uche's chairs and to Kemi's lights. The lights and a dashed arrow from the chairs both reach Uche's sound, and then Tola tests it](../../planning-and-scheduling/images/lag565-m1-hall.svg)

**What to check in your drawing:**

- Five boxes, each with a name, a job and its hours (2 marks).
- Kemi and Uche each have two boxes (1 mark).
- The four job arrows: Sweep to Chairs, Sweep to Lights, Lights to Sound, Sound to Test (2 marks).
- One resource arrow, from Uche's chairs to Uche's sound (1 mark). Kemi needs none, since her jobs already follow each other.

**Revise:** [[planning-and-scheduling/44-critical-resource-diagramming|Critical Resource Diagramming]].

</details>

### (b) Who can't be late?
<!-- q: open id="47033e40" marks="6" -->

Find the times of every box when Uche carries the chairs before he sets the sound. Give the finish and name the critical resources. (6 marks)

<details><summary>Solution</summary>

**What we know:** the hours in the table, with Uche's chairs before his sound. **What we want:** the times $= ?$, finish $= ?$

$$\begin{aligned}
ES_\text{sound} &= \max(EF_\text{lights},\ EF_\text{chairs}) &&\text{put the values in} \\
ES_\text{sound} &= \max(3,\ 4) &&\text{take the bigger one} \\
ES_\text{sound} &= \mathbf{4}
\end{aligned}$$

| Who | Job | $t$ | ES | EF | LS | LF | Float |
| :-- | :-- | --: | --: | --: | --: | --: | --: |
| Kemi | Sweep hall | 1 | 0 | 1 | 0 | 1 | **0** |
| Uche | Carry chairs | 3 | 1 | 4 | 1 | 4 | **0** |
| Kemi | Hang lights | 2 | 1 | 3 | 2 | 4 | 1 |
| Uche | Set sound | 2 | 4 | 6 | 4 | 6 | **0** |
| Tola | Test sound | 1 | 6 | 7 | 6 | 7 | **0** |

- The forward times (2 marks), and the backward times (2 marks).
- The hall is ready after **7 hours** (1 mark).
- All three people are critical: Kemi through her sweeping, Uche through both his jobs, and Tola (1 mark). Kemi's lights can wait an hour.

**Revise:** [[planning-and-scheduling/44-critical-resource-diagramming|Critical Resource Diagramming]].

</details>

### (c) Meet and spread
<!-- q: open id="ca30a5cd" marks="3" -->

What is a bottleneck node, and what is a burst node? In a diagram where Sweep leads to Chairs and to Lights, and Chairs and Lights both lead to Sound, name one of each. (3 marks)

<details><summary>Solution</summary>

- Two or more arrows meet at a **bottleneck node**, and two or more leave a **burst node** (1 mark).
- **Sound** is the bottleneck node (1 mark).
- **Sweep** is the burst node (1 mark).

**Revise:** [[planning-and-scheduling/44-critical-resource-diagramming|Critical Resource Diagramming]].

</details>

## Question 5

### (a) Will the play open on time?
<!-- q: open id="96bcbccf" marks="8" -->

A drama club has three jobs, one after the other. The times are in days.

| Job | $a$ | $m$ | $b$ |
| :-- | --: | --: | --: |
| Write the script | 1 | 4 | 13 |
| Rehearse | 2 | 5 | 14 |
| Build the stage | 3 | 6 | 9 |

Find the expected time and the variance of the whole path. Then find the chance of finishing within 20 days. Use $\Phi(1) = 0.8413$. (8 marks)

<details><summary>Solution</summary>

**What we know:** $a$, $m$ and $b$ of each job, and a target of 20 days. **What we want:** $T_e = ?$, $V = ?$, $P(T \le 20) = ?$

For each job, $t_e = \dfrac{a + 4m + b}{6}$ and $V = \left(\dfrac{b - a}{6}\right)^2$.

| Job | $t_e$ | $V$ |
| :-- | --: | --: |
| Write the script | $30/6 = 5$ | $2^2 = 4$ |
| Rehearse | $36/6 = 6$ | $2^2 = 4$ |
| Build the stage | $36/6 = 6$ | $1^2 = 1$ |

The expected times earn (2 marks), and the variances (2 marks). Added up, $T_e = \mathbf{17}$ days and $V = \mathbf{9}$ (1 mark).

$$\begin{aligned}
\sigma &= \sqrt{V} &&\text{put the value in} \\
\sigma &= \sqrt{9} &&\text{take the square root} \\
\sigma &= \mathbf{3 \text{ days}}
\end{aligned}$$

$$\begin{aligned}
Z &= \dfrac{T_s - T_e}{\sigma} &&\text{put the values in} \\
Z &= \dfrac{20 - 17}{3} &&\text{subtract on top} \\
Z &= \dfrac{3}{3} &&\text{divide} \\
Z &= \mathbf{1}
\end{aligned}$$

$\sigma$ earns (1 mark) and $Z$ earns (1 mark). The chance is $\Phi(1) = 0.8413$, about **84%** (1 mark).

**Revise:** [[planning-and-scheduling/20-pert-2|PERT 2]].

</details>

### (b) Which day should we buy?
<!-- q: open id="c53a59d5" marks="7" -->

P and Q are critical, one after the other. R is on another path and has 2 days of float. Running the site costs ₦3,500 a day.

| Job | Normal time | Crash time | Normal cost (₦) | Crash cost (₦) |
| :-- | --: | --: | --: | --: |
| P | 5 | 3 | 20,000 | 28,000 |
| Q | 4 | 3 | 15,000 | 18,000 |
| R | 6 | 4 | 10,000 | 12,000 |

Find the three cost slopes. Say which jobs you will crash, by how much, and how much money that saves. (7 marks)

<details><summary>Solution</summary>

**What we know:** the times and costs in the table, ₦3,500 a day for the site. **What we want:** the slopes $= ?$, saving $= ?$

$$\begin{aligned}
\text{slope}_P &= \dfrac{C_c - C_n}{T_n - T_c} &&\text{put the values in} \\
\text{slope}_P &= \dfrac{28{,}000 - 20{,}000}{5 - 3} &&\text{subtract on top} \\
\text{slope}_P &= \dfrac{8{,}000}{5 - 3} &&\text{subtract below} \\
\text{slope}_P &= \dfrac{8{,}000}{2} &&\text{divide} \\
\text{slope}_P &= \mathbf{₦4{,}000 \text{ a day}}
\end{aligned}$$

In the same way, Q is $3{,}000/1 = \mathbf{₦3{,}000}$ a day and R is $2{,}000/2 = \mathbf{₦1{,}000}$ a day (3 marks).

- **R** is the cheapest, but it isn't critical. Crashing it saves no time (1 mark).
- **P** costs ₦4,000 to save ₦3,500, so leave it (1 mark).
- **Q** costs ₦3,000 to save ₦3,500, so crash it by **1 day**, which is its limit (1 mark).

$$\begin{aligned}
\text{saving} &= \text{site cost} - \text{slope}_Q &&\text{put the values in} \\
\text{saving} &= 3{,}500 - 3{,}000 &&\text{subtract} \\
\text{saving} &= \mathbf{₦500}
\end{aligned}$$

This earns (1 mark).

**Revise:** [[planning-and-scheduling/25-crashing-2|Crashing 2]].

</details>

## Question 6

### (a) Painters in front, electricians behind
<!-- q: open id="7a9e7a9d" marks="7" -->

A school has 12 classrooms. Painters start on day 0 and finish 2 rooms a day. Electricians finish 3 rooms a day, and must never enter a room before the painters have left it for at least 1 day. When do the painters finish? What is the earliest day the electricians can start? (7 marks)

<details><summary>Solution</summary>

**What we know:** 12 rooms, painters 2 a day from day 0, electricians 3 a day, a gap of 1 day. **What we want:** painters' finish $= ?$, electricians' start $= ?$

$$\begin{aligned}
\text{finish} &= \text{start} + \dfrac{\text{rooms}}{\text{rate}} &&\text{put in the painters' values} \\
\text{finish} &= 0 + \dfrac{12}{2} &&\text{divide} \\
\text{finish} &= \mathbf{6 \text{ days}}
\end{aligned}$$

This earns (2 marks). The electricians are faster, so they get closer with every room. The **last** room is the danger (1 mark). They may finish it on day $6 + 1 = 7$ at the earliest (1 mark).

$$\begin{aligned}
\text{start} &= \text{finish} - \dfrac{\text{rooms}}{\text{rate}} &&\text{put in the electricians' values} \\
\text{start} &= 7 - \dfrac{12}{3} &&\text{divide} \\
\text{start} &= 7 - 4 &&\text{subtract} \\
\text{start} &= \mathbf{3}
\end{aligned}$$

They can start on **day 3** (3 marks).

![Two rising lines. The painters go from day 0 to room 12 on day 6, and the steeper line of the electricians goes from day 3 to room 12 on day 7](../../planning-and-scheduling/images/lag565-m1-lob.svg)

**Revise:** [[planning-and-scheduling/35-bar-charts-line-of-balance-and-time-location-charts|Bar Charts, Line of Balance and Time-Location Charts]].

</details>

### (b) A week of good news
<!-- q: open id="aa4e7814" marks="5" -->

By today a project should have done work worth ₦400,000. It has done work worth ₦440,000, and has spent ₦400,000. Find SV, CV, SPI and CPI, and say in plain words how the project is doing. (5 marks)

<details><summary>Solution</summary>

**What we know:** $PV = 400{,}000$, $EV = 440{,}000$, $AC = 400{,}000$, all in naira. **What we want:** $SV$, $CV$, $SPI$ and $CPI = ?$

$$\begin{aligned}
SV &= EV - PV &&\text{put the values in} \\
SV &= 440{,}000 - 400{,}000 &&\text{subtract} \\
SV &= \mathbf{₦40{,}000}
\end{aligned}$$

This earns (1 mark). AC is the same number as PV, so $CV = EV - AC = \mathbf{₦40{,}000}$ too (1 mark).

$$\begin{aligned}
SPI &= \dfrac{EV}{PV} &&\text{put the values in} \\
SPI &= \dfrac{440{,}000}{400{,}000} &&\text{divide} \\
SPI &= \mathbf{1.1}
\end{aligned}$$

This earns (1 mark), and $CPI = \mathbf{1.1}$ in the same way (1 mark). The project is **ahead of schedule and under budget**: each naira spent has bought ₦1.10 of work (1 mark).

**Revise:** [[planning-and-scheduling/39-earned-value|Earned Value]].

</details>

### (c) A red mark in MS Project
<!-- q: open id="2ad6f294" marks="3" -->

MS Project marks Uche as **overallocated**. What does that mean, and what are two ways to fix it? (3 marks)

<details><summary>Solution</summary>

- Uche has been given more work on some day than he can do in that day (1 mark).
- Any two earn (2 marks): move one job to a later day, inside its float if you can; give one job to another person; share one job between two people.

**Revise:** [[planning-and-scheduling/37-ms-project|MS Project]].

</details>

## About this mock exam

We hold no past paper for LAG-SSG 565, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three LAG-SSG 565 mocks together touch every topic on the course page. The projects and their numbers are made up. Every number is checked, and every picture drawn, by `scripts/diagrams/ccmas565_mocks.py`.
