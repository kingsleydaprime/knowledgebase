---
id: 22ef9936-afbc-4385-bb27-838a2e422b37
kind: exam
minutes: 150
choose: 3
---

# SSG 513 Mock Exam 5

Another practice paper in the format of the real 2024/25 and 2023/24 papers, with new questions across the whole subject. Take it after Mock 4. Sit it closed book, on paper, in one go.

**Instructions:** answer **Question 1 and any other two** questions. Question 1 carries 40 marks and each other question 30 marks, so the paper is out of 100 marks. Time allowed: **2 hours 30 minutes**. Show all working for calculations. Draw neat diagrams where a question asks for one. The app counts your best three questions, so answer Question 1: it is worth 40 marks and cannot be dropped. Worked answers open after you submit; mark long answers against them honestly.

## Question 1

### (a) Normal plan and slopes
<!-- q: open id="192ff824" marks="12" -->

Chain A then B then C: A (Tn 3, Tc 2, Cn N1,000, Cc N1,200); B after A (4, 2, N2,000, N3,000); C after B (2, 1, N1,500, N1,600). Indirect cost is N300 per day. Find the normal duration, the normal total cost, and every cost slope. (12 marks)

<details><summary>Solution</summary>

**Normal (6 marks):** duration $3 + 4 + 2 = \mathbf{9}$ **days** (single chain). Direct $= 1{,}000 + 2{,}000 + 1{,}500 = 4{,}500$; total $= 4{,}500 + 300 \times 9 = \mathbf{₦7{,}200}$.

**Slopes (6 marks):** A $(1{,}200 - 1{,}000)/(3 - 2) = \mathbf{200}$; B $(3{,}000 - 2{,}000)/(4 - 2) = \mathbf{500}$; C $(1{,}600 - 1{,}500)/(2 - 1) = \mathbf{100}$ naira per day.

**Revise:** [[planning-and-scheduling/24-crashing-1|24 — Crashing 1]].

</details>

### (b) Cheapest slope
<!-- q: exact id="62ab1a5a" marks="8" answer="100" -->
For activity C in part (a), what is its cost slope, in naira per day? (8 marks)

<details><summary>Solution</summary>

**100**: $(1{,}600 - 1{,}500)/(2 - 1) = 100$ naira per day — the cheapest day in the project, and C is on the only (critical) path.

**Revise:** [[planning-and-scheduling/24-crashing-1|24 — Crashing 1]].

</details>

### (c) Crashing to the optimum
<!-- q: open id="85b910ab" marks="14" -->

Run the crashing algorithm on the project in part (a) and give the optimum duration and total cost, showing the total at each duration. (14 marks)

<details><summary>Solution</summary>

**Day-by-day totals (10 marks):** crash C ($100 < 300$): $8$ days, $₦7{,}000$. Crash A ($200 < 300$): $7$ days, $₦6{,}900$. Next only B remains at $500 > 300$: stop crashing for economy.

| Duration | Direct | Indirect | Total |
|---|---|---|---|
| $9$ | $4{,}500$ | $2{,}700$ | $7{,}200$ |
| $8$ | $4{,}600$ | $2{,}400$ | $7{,}000$ |
| $7$ | $4{,}800$ | $2{,}100$ | $\mathbf{6{,}900}$ |
| $6$ | $5{,}300$ | $1{,}800$ | $7{,}100$ |
| $5$ (full crash) | $5{,}800$ | $1{,}500$ | $7{,}300$ |

**Optimum (4 marks):** **7 days at N6,900**. Crashing B's two days costs $500$ to save $300$ each time, so the table turns up after day $7$ — shown in the sketch in part (d).

**Revise:** [[planning-and-scheduling/25-crashing-2|25 — Crashing 2]].

</details>

### (d) The total-cost curve
<!-- q: sketch id="9cdce56f" marks="6" -->

Sketch total cost against duration for the project in part (a) from 9 days down to full crash, and mark the optimum. (6 marks)

<details><summary>Solution</summary>

![Total cost in thousands of naira against duration for a three-activity chain: 7.2 at 9 days falling to an optimum of 6.9 at 7 days then rising to 7.3 at full crash on day 5](../../planning-and-scheduling/images/ps-mock5-crash.svg)

**What to check:**
- points plotted at each duration $9, 8, 7, 6, 5$ with totals $7.2, 7.0, 6.9, 7.1, 7.3$ (thousands);
- the U-shape: falling while slopes ($100$, $200$) beat the $₦300$ daily overhead, rising once only B's $500$ remains;
- the optimum marked at $7$ days, not at full crash.

**Revise:** [[planning-and-scheduling/24-crashing-1|24 — Crashing 1]].

</details>

## Question 2

### (a) FS with a lag
<!-- q: exact id="cd9bb8cc" marks="6" answer="15" -->
Activity A finishes on day 12. Activity B follows A by FS with a lag of 3 days. On what day can B start at the earliest? (6 marks)

<details><summary>Solution</summary>

Day **15**: $12 + 3$.

**Revise:** [[planning-and-scheduling/12-precedence-relationships-1|12 — Precedence Relationships 1]].

</details>

### (b) SS gap
<!-- q: exact id="e79d725a" marks="6" answer="7" -->
Activity A starts on day 5. Activity B is linked by SS(A,B) = 2. On what day can B start at the earliest? (6 marks)

<details><summary>Solution</summary>

Day **7**: $5 + 2$, counted from A's *start*.

**Revise:** [[planning-and-scheduling/12-precedence-relationships-1|12 — Precedence Relationships 1]].

</details>

### (c) FF back-calculation
<!-- q: exact id="e4541be0" marks="6" answer="7" -->
Activity A finishes on day 10. Activity B takes 4 days and is linked by FF(A,B) = 1. On what day does B start at the earliest? (6 marks)

<details><summary>Solution</summary>

Day **7**: B cannot finish before $10 + 1 = 11$, so it starts at $11 - 4 = 7$.

**Revise:** [[planning-and-scheduling/12-precedence-relationships-1|12 — Precedence Relationships 1]].

</details>

### (d) SF back-calculation
<!-- q: exact id="20c791b3" marks="6" answer="5" -->
Activity A starts on day 4. Activity B takes 2 days and is linked by SF(A,B) = 3. On what day does B start at the earliest? (6 marks)

<details><summary>Solution</summary>

Day **5**: B cannot finish before $4 + 3 = 7$ (A's *start* plus the gap), so it starts at $7 - 2 = 5$.

**Revise:** [[planning-and-scheduling/12-precedence-relationships-1|12 — Precedence Relationships 1]].

</details>

### (e) FS with a lead
<!-- q: exact id="ea8443e9" marks="6" answer="7" -->
Activity A finishes on day 11. Activity B follows A by FS with a lead of 4 days. On what day can B start at the earliest? (6 marks)

<details><summary>Solution</summary>

Day **7**: $11 - 4$. A lead overlaps, so it comes off the finish day.

**Revise:** [[planning-and-scheduling/12-precedence-relationships-1|12 — Precedence Relationships 1]].

</details>

## Question 3

### (a) Joint probability of two paths
<!-- q: exact id="b4bc9d11" marks="12" answer="0.7445" sigfigs="3" -->
Two independent paths have means 40 days (variance 25) and 44 days (variance 4). Given Φ(1.2) = 0.8849 and Φ(1) = 0.8413, what is the probability both finish within 46 days? (12 marks)

<details><summary>Solution</summary>

Path 1: $\sigma = 5$, $Z = (46 - 40)/5 = 1.2$, $P = 0.8849$. Path 2: $\sigma = 2$, $Z = (46 - 44)/2 = 1$, $P = 0.8413$. Both must finish (independent): $0.8849 \times 0.8413 \approx \mathbf{0.7445}$.

**Revise:** [[planning-and-scheduling/21-pert-3|21 — PERT 3]].

</details>

### (b) A promised date
<!-- q: exact id="738a8b33" marks="8" answer="68.2" sigfigs="3" -->
A project has expected time 60 days and standard deviation 5 days. Using Z = 1.64, what completion time gives 95% confidence? (8 marks)

<details><summary>Solution</summary>

$T = 60 + 1.64 \times 5 = \mathbf{68.2}$ **days** — promise day $69$ in whole days.

**Revise:** [[planning-and-scheduling/21-pert-3|21 — PERT 3]].

</details>

### (c) Independence and near-critical paths
<!-- q: open id="591c36cf" marks="10" -->

Explain why multiplying path probabilities needs an independence assumption, and why a path two days shorter than the critical path can matter as much as the critical path itself. (10 marks)

<details><summary>Solution</summary>

**Independence (5 marks):** the product rule $P(\text{all}) = \prod P_i$ is valid only if one path finishing late tells nothing about another. Paths sharing activities violate this — a shared activity running late drags several paths at once — so the assumption must be stated.

**Near-critical paths (5 marks):** the project finishes only when *every* path finishes. A path $2$ days shorter but with a much larger variance has a substantial chance of running past the deadline — sometimes as large as the expected-critical path's (its $Z$ at the deadline can be smaller). Ignoring it, as critical-path-only PERT does, overstates the finishing chance.

**Revise:** [[planning-and-scheduling/21-pert-3|21 — PERT 3]].

</details>

## Question 4

### (a) Workload
<!-- q: exact id="434836f4" marks="10" answer="85" -->
Sule works 6 days at 8 hours a day. Ada works 3 hours a day less than Sule, for 5 days. Bello works half of Sule's daily hours, for 3 days. What is the team's total workload, in hours? (10 marks)

<details><summary>Solution</summary>

**85 hours**. Convert first: Ada $8 - 3 = 5$ h/day; Bello $8/2 = 4$ h/day. Sule $6 \times 8 = 48$; Ada $5 \times 5 = 25$; Bello $3 \times 4 = 12$. Total $48 + 25 + 12 = 85$.

**Revise:** [[planning-and-scheduling/27-resources-1|27 — Resources 1]].

</details>

### (b) Loading peak
<!-- q: exact id="fa49ecad" marks="8" answer="5" -->
At their earliest starts, X needs 3 workers and runs days 0 to 5, Y needs 2 workers and runs days 3 to 7, and Z needs 2 workers and runs days 5 to 8. What is the peak number of workers needed on any day? (8 marks)

<details><summary>Solution</summary>

**5**. Days $3$ to $5$ carry X and Y together: $3 + 2 = 5$. Days $5$ to $7$ carry Y and Z: $4$. The peak sits at the X–Y overlap.

**Revise:** [[planning-and-scheduling/27-resources-1|27 — Resources 1]].

</details>

### (c) Brooks finish
<!-- q: exact id="189e2b73" marks="12" answer="6" -->
One resource: 6 workers. A (3 days, 4 workers, priority 1st), B (2 days, 3 workers, priority 2nd), C (4 days, 2 workers, priority 3rd) and D (2 days, 3 workers, after A, priority 4th). With Brooks' algorithm, when does the project finish? (12 marks)

<details><summary>Solution</summary>

Day **6**. At $0$: A fits (free $2$); B needs $3$ held; C needs $2$ fits (free $0$). At $3$ (A done, free $4$): B starts ($3$–$5$, free $1$); D, now ready, needs $3$, held. At $4$ (C done, free $3$): D fits ($4$–$6$). Finish $6$, against an unconstrained $5$ (A-D).

**Revise:** [[planning-and-scheduling/32-brooks-algorithm-1|32 — Brooks' Algorithm 1]].

</details>

## Question 5

### (a) Choosing the chart
<!-- q: mcq id="aa715043" marks="6" -->

An estate developer is building 60 identical houses with the same three trades on each. Which chart best shows whether the trades are keeping pace with each other?

- [ ] A bar chart
- [x] A line of balance
- [ ] A time-location chart

<details><summary>Solution</summary>

Line of balance: repetitive identical units, one line per trade, slopes are rates and gaps are buffers — a trade falling behind shows immediately as its line flattening against the others.

**Revise:** [[planning-and-scheduling/35-bar-charts-line-of-balance-and-time-location-charts|35 — Bar Charts, Line of Balance and Time-Location Charts]].

</details>

### (b) Line-of-balance finish
<!-- q: exact id="63591f20" marks="6" answer="17" -->
On a line-of-balance chart, the foundations trade starts in week 1 and completes 1.25 houses per week. In which week does it finish the 20th house? (6 marks)

<details><summary>Solution</summary>

Week $\mathbf{17}$: $1 + 20/1.25 = 1 + 16 = 17$.

**Revise:** [[planning-and-scheduling/35-bar-charts-line-of-balance-and-time-location-charts|35 — Bar Charts, Line of Balance and Time-Location Charts]].

</details>

### (c) Reading a time-location chart
<!-- q: exact id="d70e3a7f" marks="6" answer="4.8" sigfigs="3" -->
On a time-location chart, a clearing crew starts at week 0 and progresses at 0.6 weeks per kilometre. At what week does it reach kilometre 8? (6 marks)

<details><summary>Solution</summary>

Week $\mathbf{4.8}$: $8 \times 0.6 = 4.8$ weeks from its start. The line's slope is weeks per kilometre, so position times slope gives the week.

**Revise:** [[planning-and-scheduling/35-bar-charts-line-of-balance-and-time-location-charts|35 — Bar Charts, Line of Balance and Time-Location Charts]].

</details>

### (d) Leadership: coaching
<!-- q: mcq id="a716802e" marks="6" -->

A painter's coats are uneven because he is inexperienced, not careless. What should the project manager do as leader?

- [ ] Reprimand him in front of the crew
- [x] Show the technique, pair him with an experienced painter, and review the first panel together
- [ ] Redo the painting himself and move on

<details><summary>Solution</summary>

Coach: build the capability. Blame misreads a skill gap as carelessness, and silent rework teaches nothing ([[planning-and-scheduling/40-leadership-and-project-management|lesson 40]]).

**Revise:** [[planning-and-scheduling/40-leadership-and-project-management|40 — Leadership and Project Management]].

</details>

### (e) Closure order
<!-- q: mcq id="8d868e8d" marks="6" -->

At final inspection a snag is found on the gate. What is the correct closure order?

- [ ] Sign acceptance, then fix the snag at leisure
- [x] List the snag with owner and date, clear it, then sign acceptance
- [ ] Ignore it — handover day is today

<details><summary>Solution</summary>

Inspect, list, clear, *then* accept ([[planning-and-scheduling/43-project-closure|lesson 43]]). Signing first transfers the defect to the owner and spends the team's leverage to fix it.

**Revise:** [[planning-and-scheduling/43-project-closure|43 — Project Closure]].

</details>
