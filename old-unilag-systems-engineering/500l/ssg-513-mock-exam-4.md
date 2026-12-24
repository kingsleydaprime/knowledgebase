---
id: eb86d6fe-f252-41c9-a34d-4e163b89e797
kind: exam
minutes: 150
choose: 3
---

# SSG 513 Mock Exam 4

A practice paper in the format of the real 2024/25 and 2023/24 papers, with new questions across the whole subject. Take it after Mock 3. Sit it closed book, on paper, in one go.

**Instructions:** answer **Question 1 and any other two** questions. Question 1 carries 40 marks and each other question 30 marks, so the paper is out of 100 marks. Time allowed: **2 hours 30 minutes**. Show all working for calculations. Draw neat diagrams where a question asks for one. The app counts your best three questions, so answer Question 1: it is worth 40 marks and cannot be dropped. Worked answers open after you submit; mark long answers against them honestly.

## Question 1

### (a) Significance of resource constraining
<!-- q: open id="07da8a3d" marks="4" -->

Explain the significance of resource-constraining in project scheduling. (4 marks)

<details><summary>Solution</summary>

Real projects rarely have unlimited resources, and an activity can only start when the resources it needs are free (1). CPM ignores this and can produce a schedule needing more workers or machines on some days than exist, which cannot be carried out (1). Resource-constrained scheduling takes availability into account, so competing activities queue for scarce resources (1) and the project usually takes longer than the CPM duration — the CPM time is a lower bound, ignoring limits gives an over-optimistic finish (1).

**Revise:** [[planning-and-scheduling/28-resources-2|28 — Resources 2]].

</details>

### (b) Priority rule definitions
<!-- q: open id="b558185e" marks="8" -->

Define ACTRES, ROT, RAF and SAF, giving each formula. (8 marks)

<details><summary>Solution</summary>

Two marks each, formula plus what it favours: **ACTRES** $= t \times$ resources required — favours long, resource-hungry activities. **ROT** $=$ resources required $/ t$ — favours activities needing much resource for a short time. **RAF** $= (1/t)\sum_j x_{ij}/y_j$ — resource *shares* of what is available, totalled, per unit time; a high RAF blocks others, so it goes early. **SAF** $= t + s/t$ — duration plus uncertainty (standard deviation over duration, the coefficient of variation); a high SAF is long or unpredictable, so it goes early before it can cause late trouble.

**Revise:** [[planning-and-scheduling/30-priority-rules-1|30 — Priority Rules 1]].

</details>

### (c) Scaled CAF for four tasks
<!-- q: open id="f845ead8" marks="14" -->

Four tasks (w = 0.6 on RAF; availability Type 1 = 8, Type 2 = 10): P (a,m,b = 2,4,6; needs 4,5), Q (1,2,3; needs 6,3), R (3,5,7; needs 3,6), S (2,2,2; needs 5,5). Compute t and s for each, then RAF, scaled RAF, scaled SAF, CAF and scaled CAF, and rank them. (14 marks)

<details><summary>Solution</summary>

**Times (4 marks):** P $t = 4.0$, $s = 0.67$; Q $t = 2.0$, $s = 0.33$; R $t = 5.0$, $s = 0.67$; S $t = 2.0$, $s = 0$.

**RAF and scaled RAF (4 marks):** P $(1/4)(4/8 + 5/10) = 0.25$ → $44.4$; Q $(1/2)(6/8 + 3/10) = 0.525$ → $93.3$; R $(1/5)(3/8 + 6/10) = 0.195$ → $34.7$; S $(1/2)(5/8 + 5/10) = 0.5625$ → $100$ (largest RAF is S).

**Scaled SAF (3 marks):** longest $t = 5$, largest $s/t = 0.167$. P: $(4/5)50 + (0.167/0.167)50 = 90$; Q: $20 + 50 = 70$; R: $50 + 40 = 90$; S: $20 + 0 = 20$.

**CAF and scaled CAF (3 marks):** P $0.6(44.4) + 0.4(90) = 62.7$ → $74.6$; Q $0.6(93.3) + 0.4(70) = 84$ → $\mathbf{100}$; R $0.6(34.7) + 0.4(90) = 56.8$ → $67.6$; S $0.6(100) + 0.4(20) = 68$ → $81.0$.

**Ranking (included above):** **Q, S, P, R**.

**Revise:** [[planning-and-scheduling/31-priority-rules-2|31 — Priority Rules 2]].

</details>

### (d) Brooks scheduling of the four tasks
<!-- q: open id="977dc9f8" marks="14" -->

Schedule the four tasks from part (c) with Brooks' algorithm (P, Q, S have no predecessors; R follows P; availability 8 and 10). Give the schedule, its finish, and the unconstrained time. (14 marks)

<details><summary>Solution</summary>

**TNOW = 0 (5 marks).** Ready S, Q, P are ranked Q ($100$), S ($81.0$), P ($74.6$). Q needs $(6, 3)$: fits, free $(2, 7)$. S needs $(5, 5)$ and P needs $(4, 5)$: only $2$ Type 1 free, both held.

**TNOW = 2 (4 marks).** Q finishes, free $(8, 10)$. S starts ($2$–$4$), free $(3, 5)$. P needs $4$ Type 1: still held.

**TNOW = 4 (3 marks).** S finishes, free $(8, 10)$. P starts ($4$–$8$). R is not yet ready (P unfinished).

**TNOW = 8 (2 marks).** P finishes; R needs $(3, 6)$, free $(8, 10)$: R runs $8$–$13$.

**Finish and comparison (in the steps above):** constrained finish **13** time units, against an unconstrained CPM time of $9$ (P-R path $4 + 5$). The limit costs $4$ units, mostly S and P queueing behind Q at the start.

**Revise:** [[planning-and-scheduling/33-brooks-algorithm-2|33 — Brooks' Algorithm 2]].

</details>

## Question 2

### (a) Forward pass: a merge
<!-- q: exact id="4a903a68" marks="8" answer="7" -->
A project: A 3 days (no predecessor), B 4 days (after A), C 2 days (after A), D 5 days (after B and C), E 3 days (after D). What is D's earliest start? (8 marks)

<details><summary>Solution</summary>

**7**: B runs $3$–$7$ and C runs $3$–$5$, so D starts at $\max(7, 5) = 7$ (and the project finishes at $7 + 5 + 3 = 15$).

**Revise:** [[planning-and-scheduling/14-critical-path-method-1|14 — Critical Path Method 1]].

</details>

### (b) Float from the same network
<!-- q: exact id="2032cc01" marks="8" answer="2" -->
For the project in part (a) (project time 15 days), what is C's total float, in days? (8 marks)

<details><summary>Solution</summary>

**2 days**. Backwards from $15$: D runs latest $7$–$12$, so C's LF is $7$ and LS $= 7 - 2 = 5$. Float $= LS - ES = 5 - 3 = 2$.

**Revise:** [[planning-and-scheduling/15-critical-path-method-2|15 — Critical Path Method 2]].

</details>

### (c) Arrow diagram with a dummy
<!-- q: sketch id="c57b7e13" marks="8" -->

Draw the AOA diagram, with every event's earliest and latest time, for activities 1-2 = 3, 1-3 = 5, 2-3 = 0 (dummy), 2-4 = 4, 3-4 = 2 and 4-5 = 3 (days), and mark the critical path. (8 marks)

<details><summary>Solution</summary>

![An arrow network sketch answer: 1-2 runs 3 days, 1-3 runs 5, a dummy runs 2 to 3, 2-4 runs 4, 3-4 runs 2 and 4-5 runs 3; event times are 0 and 0, 3 and 3, 5 and 5, 7 and 7, and 10 and 10; every arrow except the dummy is critical in orange](../../planning-and-scheduling/images/ps-mock4-aoa.svg)

What to check:
- event $3$ at $\max(5,\ 3 + 0) = 5$ — the dummy carries day $3$ in but does not set the event;
- both routes to event $5$ taking $10$ days ($1$-$2$-$4$-$5$ and $1$-$3$-$4$-$5$), so both are critical and the dummy, with float $2$, is the only non-critical arrow;
- backward times all equal to forward times at events $1$–$5$ except through the dummy's tail.

**Revise:** [[planning-and-scheduling/16-critical-path-method-3|16 — Critical Path Method 3]].

</details>

### (d) Why a dummy?
<!-- q: mcq id="c33d4d39" marks="6" -->

Activity X needs only P finished; activity Y needs both P and Q finished. P and Q both end at event 3 in a first draft, which would force X to wait for Q as well. What fixes the logic?

- [ ] Nothing — X must wait for Q anyway
- [x] End P at its own event and add a dummy from there to Y's start event
- [ ] Give the dummy a duration of 1 day
- [ ] Number the events in a different order

<details><summary>Solution</summary>

The dummy carries "P is also finished" into Y's start event (where Q ends), while X leaves P's own end event and never sees Q. A dummy always has duration $0$.

**Revise:** [[planning-and-scheduling/10-network-diagrams-3|10 — Network Diagrams 3]].

</details>

## Question 3

### (a) A symmetric beta curve
<!-- q: sketch id="ce438b72" marks="10" -->

Sketch the PERT duration curve for an activity with a = 3, m = 5 and b = 7 days, marking a, m, b and the expected time, and say where the expected time sits relative to m. (10 marks)

<details><summary>Solution</summary>

![A symmetric beta curve on a time axis from 2 to 8 days: it starts at a = 3, peaks above m = 5, and ends at b = 7, with the expected time t_e = 5 marked by an orange dashed line exactly at the peak, since both tails are equally long](../../planning-and-scheduling/images/ps-beta-symmetric.svg)

**What to check:**
- curve from $a = 3$ to $b = 7$, peaking over $m = 5$, symmetric (equal tails);
- $t_e = (3 + 20 + 7)/6 = 5$, exactly at $m$ — with equal tails nothing pulls the average away from the peak;
- contrast a skewed case, where $t_e$ sits right of $m$.

**Revise:** [[planning-and-scheduling/19-pert-1|19 — PERT 1]].

</details>

### (b) Expected time
<!-- q: exact id="e41f64e1" marks="5" answer="8.5" sigfigs="3" -->
An activity has a = 5, m = 8 and b = 14 days. What is its expected time? (5 marks)

<details><summary>Solution</summary>

$(5 + 32 + 14)/6 = 51/6 = \mathbf{8.5}$ **days**.

**Revise:** [[planning-and-scheduling/19-pert-1|19 — PERT 1]].

</details>

### (c) Variance
<!-- q: exact id="6735baf7" marks="5" answer="2.25" sigfigs="3" -->
For the activity in part (b) (a = 5, b = 14), what is its variance? (5 marks)

<details><summary>Solution</summary>

$\sigma = (14 - 5)/6 = 1.5$, so $V = 1.5^2 = \mathbf{2.25}$.

**Revise:** [[planning-and-scheduling/19-pert-1|19 — PERT 1]].

</details>

### (d) Probability by a deadline
<!-- q: exact id="9958a3e4" marks="10" answer="0.9332" sigfigs="3" -->
A project's critical path has expected time 30 days and variance 36. Given Φ(1.5) = 0.9332, what is the probability of finishing within 39 days? (10 marks)

<details><summary>Solution</summary>

$\sigma = \sqrt{36} = 6$; $Z = (39 - 30)/6 = 1.5$; $P = \Phi(1.5) = \mathbf{0.9332}$.

**Revise:** [[planning-and-scheduling/20-pert-2|20 — PERT 2]].

</details>

## Question 4

### (a) A cost slope
<!-- q: exact id="bb1e4f74" marks="6" answer="600" -->
Activity B normally takes 6 days and costs N3,000. Crashed, it takes 3 days and costs N4,800. What is its cost slope, in naira per day? (6 marks)

<details><summary>Solution</summary>

$(4{,}800 - 3{,}000)/(6 - 3) = 1{,}800/3 = \mathbf{₦600}$ per day.

**Revise:** [[planning-and-scheduling/24-crashing-1|24 — Crashing 1]].

</details>

### (b) Normal total cost
<!-- q: exact id="63e569b0" marks="8" answer="17100" accept="17,100" -->
A project is: A (4 days, N2,000) starts; B (6 days, N3,000) and C (3 days, N1,000) follow A; D (4 days, N2,000) follows B and C. Indirect cost is N650 per day. What is the normal total cost, in naira? (8 marks)

<details><summary>Solution</summary>

**N17,100**. Paths: A-B-D $= 14$ days (critical), A-C-D $= 11$. Direct $= 2{,}000 + 3{,}000 + 1{,}000 + 2{,}000 = 8{,}000$. Total $= 8{,}000 + 650 \times 14 = 8{,}000 + 9{,}100 = 17{,}100$.

**Revise:** [[planning-and-scheduling/25-crashing-2|25 — Crashing 2]].

</details>

### (c) Crashing to the optimum
<!-- q: open id="82bd54cc" marks="16" -->

For the project in part (b), crash costs are: A to 2 days at N3,200, B to 3 days at N4,800, C to 2 days at N1,900, D to 2 days at N3,400. Run the crashing algorithm and give the optimum duration and total cost. (16 marks)

<details><summary>Solution</summary>

**Slopes (4 marks):** A $600$, B $600$, C $900$, D $700$ naira/day. Indirect saving is $650$/day.

**Day-by-day (8 marks):** crash A (T13, total $17{,}050$), A again (T12, $17{,}000$), B (T11, $16{,}950$), B again (T10, $16{,}900$), B a third time (T9, $16{,}850$) — each day's slope $600 < 650$ pays $50$.

**Stop (4 marks):** at $9$ days only D ($700 > 650$) and C ($900$, non-critical) remain crashable on the critical path, so the next day loses money. **Optimum: 9 days at N16,850**, against $₦17{,}100$ normal.

**Revise:** [[planning-and-scheduling/25-crashing-2|25 — Crashing 2]].

</details>

## Question 5

### (a) Triple constraint
<!-- q: mcq id="87dad595" marks="6" -->

A client adds a second gate to a fence but holds both the date and the budget fixed. What most likely gives way?

- [ ] Nothing — the constraints are independent
- [ ] The date, automatically
- [x] Quality, or scope that is later quietly dropped

<details><summary>Solution</summary>

With scope grown and time and cost both fixed, the change has nowhere honest to go: quality in the middle of the triangle pays (thinner paint, shallower posts) unless the admission is made on paper.

**Revise:** [[planning-and-scheduling/03-the-triple-constraint|03 — The Triple Constraint]].

</details>

### (b) Schedule variance
<!-- q: exact id="f7df77cb" marks="6" answer="-15" accept="−15" -->
A project has PV = N300k, EV = N285k and AC = N310k. What is the schedule variance, in thousands of naira? (6 marks)

<details><summary>Solution</summary>

$SV = 285 - 300 = \mathbf{-15}$ — behind schedule.

**Revise:** [[planning-and-scheduling/39-earned-value|39 — Earned Value]].

</details>

### (c) Cost performance index
<!-- q: exact id="d1130040" marks="6" answer="0.9194" sigfigs="3" -->
For the project in part (b) (PV = N300k, EV = N285k, AC = N310k), what is the CPI? (6 marks)

<details><summary>Solution</summary>

$CPI = 285/310 \approx \mathbf{0.919}$ — about $92$ kobo of work per naira spent, so over budget as well.

**Revise:** [[planning-and-scheduling/39-earned-value|39 — Earned Value]].

</details>

### (d) Project score
<!-- q: exact id="e1294d9f" marks="6" answer="5.125" sigfigs="3" -->
A project has P(success) = 0.75, payoff N15 million and cost N6 million. What is its score with Score = (P + 2 × Payoff) / Cost? (6 marks)

<details><summary>Solution</summary>

$(0.75 + 30)/6 = 30.75/6 = \mathbf{5.125}$.

**Revise:** [[planning-and-scheduling/34-project-scoring-models|34 — Project Scoring Models]].

</details>

### (e) Line-of-balance finish
<!-- q: exact id="43751544" marks="6" answer="22" -->
On a line-of-balance chart, the roofing trade starts in week 6 and completes 0.75 houses per week. In which week does it finish the 12th house? (6 marks)

<details><summary>Solution</summary>

Week $\mathbf{22}$: start offset $6 + 12/0.75 = 6 + 16 = 22$.

**Revise:** [[planning-and-scheduling/35-bar-charts-line-of-balance-and-time-location-charts|35 — Bar Charts, Line of Balance and Time-Location Charts]].

</details>
