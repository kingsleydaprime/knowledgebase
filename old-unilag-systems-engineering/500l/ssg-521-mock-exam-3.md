---
id: 357c5714-514a-4935-9e80-8e7f37481a69
kind: exam
minutes: 120
choose: 4
---

# SSG 521 Mock Exam 3

The last of the three: a hostel, a footbridge and a poultry house. It covers the PMBOK knowledge areas, PERT with a promised date, scheduling with too few workers, crashing to a deadline, cost estimates that go wrong, the PMT tool and leadership. Sit it closed book, on paper, in one go. You need a simple calculator.

**Instructions:** answer **any four questions out of six**. Each question carries 15 marks, so the paper is out of 60 marks. Time allowed: **2 hours**, about 30 minutes a question. Show all your working, because most of the marks are for the steps. The app counts your best four questions. The worked answers open after you hand in; mark yourself honestly against them.

## Question 1

### (a) Which knowledge area?
<!-- q: open id="2d2ee8b2" marks="5" -->

Name the PMBOK knowledge area for each decision on a hostel project: (i) whether the hostel has a car park, (ii) which supplier sells the doors, (iii) how often the bursar gets a report, (iv) how to protect the site if it rains, (v) the crushing test for the blocks. (5 marks)

<details><summary>Solution</summary>

1. (i) **Scope**: what is in, and what is out (1 mark).
2. (ii) **Procurement**: buying from outside (1 mark).
3. (iii) **Communications**: who gets what news, and when (1 mark).
4. (iv) **Risk**: getting ready for something uncertain (1 mark).
5. (v) **Quality**: checking that the work meets its standard (1 mark).

**Revise:** [[planning-and-scheduling/05-pmbok-2|PMBOK 2]].

</details>

### (b) How busy is each group?
<!-- q: open id="fc0c1fa1" marks="5" -->

Draw the level of activity of the five process groups from the start to the end of a project. Say which one is the biggest, and why they overlap. (5 marks)

<details><summary>Solution</summary>

![Level of activity over the life of a project. Initiating is a short burst at the start, planning peaks early, executing is the biggest hump in the middle, monitoring and controlling runs low all through, and closing is a short burst at the end](../../planning-and-scheduling/images/ssg521-m3-groups.svg)

**What to check in your drawing** (3 marks): initiating is small and first, planning peaks before executing, monitoring runs all the way through, and closing is small and last.

**Executing** is the biggest, because most of the work and money go there (1 mark). They overlap because plans are corrected while the work goes on (1 mark).

**Revise:** [[planning-and-scheduling/04-pmbok-1|PMBOK 1]].

</details>

### (c) Three years is far away
<!-- q: open id="907ec888" marks="5" -->

A hostel will take three years. The engineer is told to plan every day of all three years before starting. Explain what rolling wave planning does instead, and give two reasons why it is better here. (5 marks)

<details><summary>Solution</summary>

> **Rolling wave planning is planning near work in detail and later work only roughly, then adding the detail as each part comes closer.**

That earns (2 marks). For the hostel, plan the foundation day by day, and leave "roof" as one rough package.

1. **The details will change.** The tiles chosen today may not be sold in year three (1 mark).
2. **Far estimates are guesses.** A day-by-day plan for year three looks exact, but nothing holds it up (1 mark).

It is still a plan: every later package has a rough time and cost, so the end date is visible (1 mark).

**Revise:** [[planning-and-scheduling/07-rolling-wave-planning-and-reserves|Rolling Wave Planning and Reserves]].

</details>

## Question 2

The critical path of a footbridge job has an expected time of 30 days and a variance of 9. The table gives $\Phi(1) = 0.8413$, $\Phi(1.5) = 0.9332$, $\Phi(1.64) = 0.95$ and $\Phi(2) = 0.9772$.

### (a) Finishing early
<!-- q: open id="5009b61e" marks="5" -->

Find the chance that the critical path is finished in 27 days or less. (5 marks)

<details><summary>Solution</summary>

**What we know:** $T_e = 30$ days, variance $= 9$, $T = 27$ days. **What we want:** $\sigma = ?$, $Z = ?$, $P = ?$

$$\begin{aligned}
\sigma &= \sqrt{\text{variance}} &&\text{put the values in} \\
\sigma &= \sqrt{9} &&\text{take the square root} \\
\sigma &= \mathbf{3 \text{ days}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
Z &= \frac{T - T_e}{\sigma} &&\text{put the values in} \\
Z &= \frac{27 - 30}{3} &&\text{subtract on top} \\
Z &= \frac{-3}{3} &&\text{divide} \\
Z &= \mathbf{-1}
\end{aligned}$$

This earns (2 marks).

$Z$ is negative, and the table has only positive values. The bell curve is the same on both sides, so take the other side from 1:

$$\begin{aligned}
P &= 1 - \Phi(1) &&\text{put the values in} \\
P &= 1 - 0.8413 &&\text{subtract} \\
P &= \mathbf{0.1587}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[planning-and-scheduling/20-pert-2|PERT 2]].

</details>

### (b) A date you can promise
<!-- q: open id="a4bdb3a3" marks="5" -->

What finishing time can the contractor promise and be 95% sure of keeping? (5 marks)

<details><summary>Solution</summary>

**What we know:** $T_e = 30$ days, $\sigma = 3$ days, and 95% needs $Z = 1.64$ (1 mark). **What we want:** $T = ?$

$$\begin{aligned}
Z &= \frac{T - T_e}{\sigma} &&\text{multiply both sides by $\sigma$} \\
Z\sigma &= T - T_e &&\text{add $T_e$ to both sides} \\
Z\sigma + T_e &= T
\end{aligned}$$

That earns (2 marks).

$$\begin{aligned}
T &= Z \times \sigma + T_e &&\text{put the values in} \\
T &= 1.64 \times 3 + 30 &&\text{multiply} \\
T &= 4.92 + 30 &&\text{add} \\
T &= \mathbf{34.92 \text{ days}}
\end{aligned}$$

This earns (1 mark).

A part of a day doesn't help anybody, so promise **35 days** (1 mark).

**Revise:** [[planning-and-scheduling/21-pert-3|PERT 3]].

</details>

### (c) The other path
<!-- q: open id="3822c33b" marks="5" -->

A second path shares no activity with the first. Its expected time is 28 days and its variance is 16. Find the chance that **both** paths are finished in 36 days. (5 marks)

<details><summary>Solution</summary>

**What we know:** path 1: $T_e = 30$, $\sigma = 3$. Path 2: $T_e = 28$, $\sigma = 4$, the square root of 16. $T = 36$ days. **What we want:** $P_\text{both} = ?$

$$\begin{aligned}
Z_1 &= \frac{T - T_e}{\sigma} &&\text{put the values in} \\
Z_1 &= \frac{36 - 30}{3} &&\text{subtract on top} \\
Z_1 &= \frac{6}{3} &&\text{divide} \\
Z_1 &= \mathbf{2}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
Z_2 &= \frac{T - T_e}{\sigma} &&\text{put the values in} \\
Z_2 &= \frac{36 - 28}{4} &&\text{subtract on top} \\
Z_2 &= \frac{8}{4} &&\text{divide} \\
Z_2 &= \mathbf{2}
\end{aligned}$$

This earns (1 mark).

Both give $\Phi(2) = 0.9772$ (1 mark). The paths are independent, so multiply:

$$\begin{aligned}
P_\text{both} &= P_1 \times P_2 &&\text{put the values in} \\
P_\text{both} &= 0.9772 \times 0.9772 &&\text{multiply} \\
P_\text{both} &\approx \mathbf{0.9549}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[planning-and-scheduling/21-pert-3|PERT 3]].

</details>

## Question 3

A poultry house has five activities and only **5 workers**. The list is already in order of priority, with the highest first.

| Activity | After | Days | Workers |
| --- | --- | --- | --- |
| A | - | 3 | 3 |
| B | - | 2 | 2 |
| C | - | 4 | 3 |
| D | B | 2 | 2 |
| E | A | 3 | 4 |

### (a) Brooks' algorithm
<!-- q: open id="5bb2c876" marks="9" -->

Schedule the job with Brooks' algorithm. At every decision time, show the workers free and what you start. Give the project time. (9 marks)

<details><summary>Solution</summary>

| Time now | Free before | Ready, by priority | What starts | Free after |
| --- | --- | --- | --- | --- |
| 0 | 5 | A, B, C | A (0 to 3), B (0 to 2) | 0 |
| 2 | 2 | C, D | D (2 to 4); C needs 3, so it waits | 0 |
| 3 | 3 | C, E | C (3 to 7); E needs 4, so it waits | 0 |
| 4 | 2 | E | nothing: E needs 4 | 2 |
| 7 | 5 | E | E (7 to 10) | 1 |

- Time 0 (2 marks).
- Time 2, letting D pass C (2 marks).
- Time 3 (2 marks).
- Times 4 and 7 (2 marks).

The project takes **10 days** (1 mark).

**Revise:** [[planning-and-scheduling/32-brooks-algorithm-1|Brooks' Algorithm 1]].

</details>

### (b) The schedule as a picture
<!-- q: sketch id="d69569e6" marks="3" -->

Five workers build a poultry house. The runs are A: days 0 to 3 with 3 workers, B: 0 to 2 with 2, D: 2 to 4 with 2, C: 3 to 7 with 3, and E: 7 to 10 with 4. Draw the number of workers busy on each day. (3 marks)

<details><summary>Solution</summary>

![Workers busy each day under a limit of 5. Days 1 to 4 use all 5, days 5 to 7 use 3 for activity C, and days 8 to 10 use 4 for activity E](../../planning-and-scheduling/images/ssg521-m3-brooks.svg)

**What to check in your drawing:**

- Ten days across and workers up, with a line at 5 (1 mark).
- The totals are 5 on days 1 to 4, 3 on days 5 to 7 and 4 on days 8 to 10 (2 marks).

**Revise:** [[planning-and-scheduling/32-brooks-algorithm-1|Brooks' Algorithm 1]].

</details>

### (c) The price of a small crew
<!-- q: open id="36ae6abd" marks="3" -->

With enough workers, the longest path in the poultry house job (A then E) would take 6 days. With 5 workers it takes 10. Name what caused the extra time, and give one way to win some of it back without hiring for the whole job. (3 marks)

<details><summary>Solution</summary>

**What we know:** time with 5 workers $= 10$ days, time by logic $= 6$ days. **What we want:** extra time $= ?$

$$\begin{aligned}
\text{Extra time} &= \text{time with 5 workers} - \text{time by logic} &&\text{put the values in} \\
\text{Extra time} &= 10 - 6 &&\text{subtract} \\
\text{Extra time} &= \mathbf{4 \text{ days}}
\end{aligned}$$

This earns (1 mark).

The cause is **resource delay**: activities that were ready had to wait for workers (1 mark). One answer is to borrow or hire extra workers only for the days when C and E are waiting. Another is to give part of the work to a subcontractor (1 mark).

**Revise:** [[planning-and-scheduling/32-brooks-algorithm-1|Brooks' Algorithm 1]].

</details>

## Question 4

### (a) Three days too long
<!-- q: open id="01f6d338" marks="8" -->

A footbridge has these activities:

| Activity | After | Normal days | Crash days | Cost of one day less (₦) |
| --- | --- | --- | --- | --- |
| A | - | 5 | 3 | 2,000 |
| B | A | 7 | 5 | 3,000 |
| C | A | 4 | 3 | 1,000 |
| D | B, C | 4 | 2 | 2,500 |

The chief wants it 3 days earlier than the normal time. Find the normal time and the cheapest way to save the 3 days. (8 marks)

<details><summary>Solution</summary>

**What we know:** the table. **What we want:** normal time $= ?$, cheapest extra cost $= ?$

$$\begin{aligned}
\text{A-B-D} &= A + B + D &&\text{put the values in} \\
\text{A-B-D} &= 5 + 7 + 4 &&\text{add 7} \\
\text{A-B-D} &= 12 + 4 &&\text{add} \\
\text{A-B-D} &= \mathbf{16 \text{ days}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\text{A-C-D} &= A + C + D &&\text{put the values in} \\
\text{A-C-D} &= 5 + 4 + 4 &&\text{add 4} \\
\text{A-C-D} &= 9 + 4 &&\text{add} \\
\text{A-C-D} &= \mathbf{13 \text{ days}}
\end{aligned}$$

This earns (1 mark).

The normal time is **16 days**, so the target is 13. Only A, B and D are critical.

- **A** is the cheapest at ₦2,000, and it can give 2 days (2 marks).
- **D** is next at ₦2,500. Take 1 day (2 marks).
- **C** costs least of all, but it isn't critical, so crashing it saves nothing.

$$\begin{aligned}
\text{Extra cost} &= 2 \times \text{A} + 1 \times \text{D} &&\text{put the values in} \\
\text{Extra cost} &= 2 \times 2000 + 1 \times 2500 &&\text{multiply 2 by 2000} \\
\text{Extra cost} &= 4000 + 1 \times 2500 &&\text{multiply} \\
\text{Extra cost} &= 4000 + 2500 &&\text{add} \\
\text{Extra cost} &= \mathbf{6{,}500 \text{ naira}}
\end{aligned}$$

This earns (1 mark).

A-C-D is now 3 + 4 + 3 = 10 days, still shorter than 13, so nothing else became critical (1 mark).

**Revise:** [[planning-and-scheduling/25-crashing-2|Crashing 2]].

</details>

### (b) Is it worth it?
<!-- q: open id="67f53e05" marks="3" -->

Saving 3 days costs ₦6,500. If the footbridge is late, the contractor pays ₦3,000 for each late day. Should they crash it? Show the money. (3 marks)

<details><summary>Solution</summary>

**What we know:** 3 days late, ₦3,000 a day, crash cost ₦6,500. **What we want:** money saved $= ?$

$$\begin{aligned}
\text{Saved} &= \text{days} \times \text{penalty} - \text{crash cost} &&\text{put the values in} \\
\text{Saved} &= 3 \times 3000 - 6500 &&\text{multiply} \\
\text{Saved} &= 9000 - 6500 &&\text{subtract} \\
\text{Saved} &= \mathbf{2{,}500 \text{ naira}}
\end{aligned}$$

This earns (2 marks).

It saves money, so **yes, crash it** (1 mark).

**Revise:** [[planning-and-scheduling/24-crashing-1|Crashing 1]].

</details>

### (c) Which one costs less by practice?
<!-- q: open id="4bda3deb" marks="4" -->

A crew takes 60 hours to build the first of eight identical handrail panels, and 45 hours to build the second. Find the learning rate, and the time for the fourth panel. (4 marks)

<details><summary>Solution</summary>

**What we know:** unit 1 $= 60$ hours, unit 2 $= 45$ hours. **What we want:** $r = ?$, hours for unit 4 $= ?$

$$\begin{aligned}
r &= \frac{\text{hours for unit 2}}{\text{hours for unit 1}} &&\text{put the values in} \\
r &= \frac{45}{60} &&\text{divide} \\
r &= \mathbf{0.75}
\end{aligned}$$

This earns (2 marks).

It is a 75% learning curve. Going from 2 to 4 is one more doubling:

$$\begin{aligned}
\text{Hours for unit 4} &= \text{hours for unit 2} \times r &&\text{put the values in} \\
\text{Hours for unit 4} &= 45 \times 0.75 &&\text{multiply} \\
\text{Hours for unit 4} &= \mathbf{33.75 \text{ hours}}
\end{aligned}$$

This earns (2 marks).

**Revise:** [[engineering-economics/21-cost-estimation-3|Cost Estimation 3]].

</details>

## Question 5

### (a) Pricing the poultry house
<!-- q: open id="a30b25f7" marks="5" -->

The parts of a poultry house cost: steel ₦1,200,000, cement ₦450,000, labour ₦600,000 and transport ₦150,000. Add a contingency of 10%. What is the full estimate, and which estimating technique is this? (5 marks)

<details><summary>Solution</summary>

**What we know:** the four costs, contingency rate $= 0.1$. **What we want:** base $= ?$, estimate $= ?$

$$\begin{aligned}
\text{Base} &= \text{the sum of the parts} &&\text{put the values in} \\
\text{Base} &= 1200000 + 450000 + 600000 + 150000 &&\text{add 450000} \\
\text{Base} &= 1{,}650{,}000 + 600000 + 150000 &&\text{add 600000} \\
\text{Base} &= 2{,}250{,}000 + 150000 &&\text{add} \\
\text{Base} &= \mathbf{2{,}400{,}000 \text{ naira}}
\end{aligned}$$

This earns (2 marks).

$$\begin{aligned}
\text{Estimate} &= \text{base} + \text{base} \times \text{rate} &&\text{put the values in} \\
\text{Estimate} &= 2400000 + 2400000 \times 0.1 &&\text{multiply} \\
\text{Estimate} &= 2400000 + 240{,}000 &&\text{add} \\
\text{Estimate} &= \mathbf{2{,}640{,}000 \text{ naira}}
\end{aligned}$$

This earns (2 marks).

This is **detailed estimation**, because every part is priced and added (1 mark).

**Revise:** [[engineering-economics/20-cost-estimation-2|Cost Estimation 2]].

</details>

### (b) What it really cost
<!-- q: open id="31d5aa11" marks="4" -->

A poultry house was estimated at ₦2,640,000 and cost ₦3,036,000. Find the overrun as a percentage. (4 marks)

<details><summary>Solution</summary>

**What we know:** estimate $=$ ₦2,640,000, final cost $=$ ₦3,036,000. **What we want:** overrun $= ?$

$$\begin{aligned}
\text{Overrun (\%)} &= \frac{\text{final} - \text{estimate}}{\text{estimate}} \times 100 &&\text{put the values in} \\
\text{Overrun (\%)} &= \frac{3036000 - 2640000}{2640000} \times 100 &&\text{subtract on top} \\
\text{Overrun (\%)} &= \frac{396{,}000}{2640000} \times 100 &&\text{divide} \\
\text{Overrun (\%)} &= 0.15 \times 100 &&\text{multiply} \\
\text{Overrun (\%)} &= \mathbf{15\%}
\end{aligned}$$

This earns (4 marks).

**Revise:** [[engineering-economics/19-cost-estimation-1|Cost Estimation 1]].

</details>

### (c) How estimates go wrong
<!-- q: open id="28f0ed6f" marks="6" -->

Give three reasons why a cost estimate can be far too low. For each one, say what the engineer could do about it. (6 marks)

<details><summary>Solution</summary>

Any three pairs like these. In each pair, the reason earns 1 and the cure earns 1, which makes (6 marks):

1. **Something was left out**, such as transport or permits. Use a checklist from past jobs.
2. **Prices rose** between the estimate and the work. Bring old prices to today with a price index, and add a contingency.
3. **Scope creep:** the owner kept adding things. Price every change, and get it signed before doing it.
4. **Hope:** people wanted the job, so they wrote a small number. Ask somebody outside the team to check it.

**Revise:** [[engineering-economics/21-cost-estimation-3|Cost Estimation 3]].

</details>

## Question 6

### (a) Working with the PMT tool
<!-- q: open id="48736032" marks="5" -->

Put these steps of planning with a project management tool in the right order, and say why "save the baseline" is where it is: assign workers; enter tasks and durations; track what really happened; link the tasks; save the baseline; read the schedule. (5 marks)

<details><summary>Solution</summary>

1. Enter tasks and durations.
2. Link the tasks.
3. Read the schedule.
4. Assign workers.
5. Save the baseline.
6. Track what really happened.

The right order earns (4 marks), losing 1 for each step out of place. The baseline comes after the plan is complete and before any work is tracked, because progress is measured **against** it (1 mark).

**Revise:** [[planning-and-scheduling/38-the-pmt-tool|The PMT Tool]].

</details>

### (b) Three days late, or one?
<!-- q: open id="ccbab82f" marks="5" -->

A plan has A (3 days), then B (4 days) and C (2 days) side by side after A, then D (3 days) after both. C really takes 5 days. Find the planned finish, the new finish, and how late the project is. (5 marks)

<details><summary>Solution</summary>

**What we know:** the times. **What we want:** planned finish $= ?$, new finish $= ?$, delay $= ?$

The longest path decides. In the plan, B (4) is longer than C (2):

$$\begin{aligned}
\text{Planned finish} &= A + B + D &&\text{put the values in} \\
\text{Planned finish} &= 3 + 4 + 3 &&\text{add 4} \\
\text{Planned finish} &= 7 + 3 &&\text{add} \\
\text{Planned finish} &= \mathbf{10 \text{ days}}
\end{aligned}$$

This earns (1 mark).

Now C takes 5, which is longer than B:

$$\begin{aligned}
\text{New finish} &= A + C + D &&\text{put the values in} \\
\text{New finish} &= 3 + 5 + 3 &&\text{add 5} \\
\text{New finish} &= 8 + 3 &&\text{add} \\
\text{New finish} &= \mathbf{11 \text{ days}}
\end{aligned}$$

This earns (1 mark).

$$\begin{aligned}
\text{Delay} &= \text{new finish} - \text{planned finish} &&\text{put the values in} \\
\text{Delay} &= 11 - 10 &&\text{subtract} \\
\text{Delay} &= \mathbf{1 \text{ day}}
\end{aligned}$$

This earns (1 mark).

C was 3 days late, but the project is only **1 day** late. C had 2 days of float, and it used them up first (2 marks).

**Revise:** [[planning-and-scheduling/38-the-pmt-tool|The PMT Tool]], [[planning-and-scheduling/37-ms-project|MS Project]].

</details>

### (c) Direct, coach or influence?
<!-- q: open id="d0b672d1" marks="5" -->

A project manager can lead by directing, by coaching or by influencing. Say which one fits each case, and why: (i) a trench wall starts to crack with two men inside, (ii) a new worker lays blocks slowly and unevenly, (iii) the electricity company, which doesn't work for you, must move a pole. (5 marks)

<details><summary>Solution</summary>

1. (i) **Direct.** There is danger, so give one clear order: "Come out now!" (2 marks).
2. (ii) **Coach.** The problem is skill. Show the worker, pair them with a good hand, and check the next row (1 mark).
3. (iii) **Influence.** You have no power to order them. Give them reasons, choices and a date that suits both of you (2 marks).

**Revise:** [[planning-and-scheduling/40-leadership-and-project-management|Leadership and Project Management]].

</details>

## About this mock exam

We hold no past paper for SSG 521, so this paper is our own, and the format (2 hours, any 4 of 6 questions, 15 marks each) is assumed. The three SSG 521 mocks together touch every topic on the course page. Every number is checked, and every picture drawn, by `scripts/diagrams/ssg521_mocks.py`.
