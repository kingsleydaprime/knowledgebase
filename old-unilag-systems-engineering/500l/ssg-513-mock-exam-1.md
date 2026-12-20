---
id: 5d0df32a-dc4f-4e24-b0fd-f1991364328c
kind: exam
minutes: 180
choose: 3
---

# SSG 513 Mock Exam 1: The 2024/25 Paper

This mock follows the real SSG 513 format: a compulsory Question 1 and four optional questions, worked as a timed paper. Sit it closed book, on paper, in one go.

**Instructions:** answer **Question 1 and any other two** questions. Question 1 carries 40 marks and each other question 30 marks, so the paper is out of 100 marks. Time allowed: **3 hours**. Show all working for calculations — method marks are in the steps, not only the final figure. Draw neat diagrams where a question asks for one. The app counts your best three questions, so answer Question 1: it is worth 40 marks and cannot be dropped. Worked answers open after you submit; mark long answers against them honestly.

## Question 1

### (a) The triple constraint
<!-- q: open id="912a39b8" marks="8" -->

Explain the triple constraint, giving one example in which changing one constraint forces another to move. (8 marks)

<details><summary>Solution</summary>

Scope, time and cost are the three linked limits on a project: change one and at least one other must move (4 marks for the three named with the link stated). Example (4 marks): a client adds a second gate to a fence (scope grows) with the date fixed — either cost rises for extra hands, or something else comes out of the scope. Naming which two are held and which moves earns the example marks.

**Revise:** [[planning-and-scheduling/03-the-triple-constraint|03 — The Triple Constraint]].

</details>

### (b) CPM and PERT compared
<!-- q: open id="ed774b66" marks="4" -->

Give four differences between CPM and PERT. (4 marks)

<details><summary>Solution</summary>

Any four, one mark each: CPM uses one fixed (deterministic) time per activity, PERT three times on a beta distribution (probabilistic); CPM suits repetitive known work such as construction, PERT new uncertain work such as research; CPM answers how to trade time against cost (crashing), PERT the chance of finishing by a date; CPM came from Du Pont in 1957 for plant shutdowns, PERT from the US Navy in 1958 for Polaris.

**Revise:** [[planning-and-scheduling/23-cpm-and-pert-compared|23 — CPM and PERT Compared]].

</details>

### (c) Dangote refinery maintenance network
<!-- q: open id="bc7f7cf1" marks="20" -->

An AOA network (hours) has activities: A 1-2 24; B 2-3 16; C 2-6 16; D 2-8 40; E 2-9 24; F 3-4 16; G 3-5 8; H 4-5 dummy; I 5-7 6; J 6-7 dummy; K 6-14 12; L 7-14 36; M 8-14 8; N 9-10 16; O 9-13 4; P 10-11 16; Q 10-12 24; R 11-12 dummy; S 12-13 8; T 13-14 16; U 14-15 8. Find every event's earliest and latest time, every activity's float, the critical path and the duration. (20 marks)

<details><summary>Solution</summary>

**Forward pass (8 marks).** Event earliest times, largest arrival at each merge: $1{:}0$, $2{:}24$, $3{:}40$, $4{:}56$, $5{:}\max(48,56)=56$, $6{:}40$, $7{:}\max(62,40)=62$, $8{:}64$, $9{:}48$, $10{:}64$, $11{:}80$, $12{:}\max(88,80)=88$, $13{:}\max(52,96)=96$, $14{:}\max(52,98,72,112)=112$, $15{:}120$. Duration $120$ hours (2 marks for the duration).

**Backward pass (6 marks).** Latest times from $120$: $14{:}112$, $13{:}96$, $12{:}88$, $11{:}88$, $10{:}64$, $9{:}48$, $8{:}104$, $7{:}76$, $6{:}76$, $5{:}70$, $4{:}70$, $3{:}54$, $2{:}24$, $1{:}0$ — smallest requirement at each split.

**Floats (4 marks, by group).** Zero: A, E, N, Q, S, T, U. $14$: B, F, H, I, L. $36$: C, J. $40$: D, M. $22$: G. $60$: K. $44$: O. $8$: P, R.

**Critical path (2 marks).** A-E-N-Q-S-T-U: $1$-$2$-$9$-$10$-$12$-$13$-$14$-$15$, length $24 + 24 + 16 + 24 + 8 + 16 + 8 = 120$ hours.

**Revise:** [[planning-and-scheduling/16-critical-path-method-3|16 — Critical Path Method 3]].

</details>

### (d) Choosing projects with a scoring model
<!-- q: open id="7b1a6bbf" marks="8" -->

Four candidate projects (payoff and cost in millions of naira) are scored by Score = (P(success) + 2 × Payoff) / Cost: W (P 0.7, payoff 10, cost 5); X (P 0.9, payoff 8, cost 4); Y (P 0.6, payoff 14, cost 7); Z (P 0.5, payoff 6, cost 2). Compute each score, choose the best three, and comment as the project manager. (8 marks)

<details><summary>Solution</summary>

W: $(0.7 + 20)/5 = 4.14$. X: $(0.9 + 16)/4 = 4.225$. Y: $(0.6 + 28)/7 \approx 4.09$. Z: $(0.5 + 12)/2 = 6.25$. Ranking: **Z, X, W, Y** (3 marks for the scores and order). Choose Z, X and W (2 marks).

Comment (3 marks): Z wins on cheapness despite the lowest success chance — the formula barely rewards $P$, since it adds at most $1$ against a doubled payoff (1); X and W differ by only $0.085$, inside estimating error, so risk or strategic fit could reverse them (1); Y's biggest payoff is dragged down by its cost (1).

**Revise:** [[planning-and-scheduling/34-project-scoring-models|34 — Project Scoring Models]].

</details>

## Question 2

### (a) Characteristics of a project
<!-- q: open id="e23830a5" marks="6" -->

Explain six characteristics of a project, with an example of each. (6 marks)

<details><summary>Solution</summary>

Any six, one mark each for meaning plus example: objectives (a mission — a closed, painted compound); lifecycle (plan → build → hand over); definite time frame (start and finish dates); uniqueness (the next fence differs in ground and length); teamwork (the painter cannot start until builders finish); complexity (eight linked activities); risk and uncertainty (rain may stop digging); change (owner asks for a second gate mid-build); response to environment (new estate height rule).

**Revise:** [[planning-and-scheduling/01-what-a-project-is|01 — What a Project Is]].

</details>

### (b) The five process groups
<!-- q: open id="9bb82a55" marks="6" -->

Name the five PMBOK process groups in order and say what each does. (6 marks)

<details><summary>Solution</summary>

Initiating — defining the project and getting permission to start. Planning — working out activities, order, times, costs and workers. Executing — doing the work in the plan. Monitoring and Controlling — tracking progress against the plan and correcting it. Closing — formal finish: acceptance, payments settled, lessons learned. One mark per group with its job (order as listed).

**Revise:** [[planning-and-scheduling/04-pmbok-1|04 — PMBOK 1]].

</details>

### (c) Types of dependency
<!-- q: open id="bf299f01" marks="6" -->

Explain the four types of dependency, with one example of each. (6 marks)

<details><summary>Solution</summary>

Mandatory (hard logic): required by contract or the nature of the work — the ceiling cannot be built before the walls. Discretionary (soft/preferred logic): the team's chosen order, documented because it limits later options — painting rooms in a set sequence. External: depends on outsiders — a delivery or a permit. Internal: between the project's own activities — testing after the team's coding. Types can overlap: wood delivery is external and mandatory at once.

**Revise:** [[planning-and-scheduling/11-types-of-dependency|11 — Types of Dependency]].

</details>

### (d) PERT with a parameter
<!-- q: open id="eb8468d9" marks="12" -->

An activity's estimates are a = t² − t, m = t, b = t² + t. Find its expected time and standard deviation, and the probability of finishing by T = t² + 2t. (12 marks)

<details><summary>Solution</summary>

**Expected time (4 marks):** $T_e = \dfrac{(t^2 - t) + 4t + (t^2 + t)}{6} = \dfrac{2t^2 + 4t}{6} = \dfrac{t^2 + 2t}{3}$.

**Standard deviation (3 marks):** $\sigma = (b - a)/6 = 2t/6 = t/3$ (variance $t^2/9$).

**Probability (5 marks):** $Z = \dfrac{(t^2 + 2t) - (t^2+2t)/3}{t/3} = \dfrac{\frac{2}{3}(t^2 + 2t)}{t/3} = 2(t + 2)$, so $P = \Phi(2(t+2))$ — practically $1$ for any positive $t$ (at $t = 1$, $\Phi(6)$).

**Revise:** [[planning-and-scheduling/22-pert-4|22 — PERT 4]].

</details>

## Question 3

### (a) Short notes: network terms
<!-- q: open id="133ca582" marks="8" -->

Write short notes on: activity, event, critical path, and work breakdown structure. (8 marks)

<details><summary>Solution</summary>

Any four points across the four terms, two marks each: **activity** — work that takes time (2), shown as a box (AON) or arrow (AOA) (1), with predecessors (1). **Event** — an instant with no duration marking an activity's start or end (2); in AOA activities are named by event pairs (1), events are numbered left to right (1). **Critical path** — the longest path in time (1), zero float throughout (1), its length is the project time (1), a delay on it delays the project (1). **WBS** — the project split level by level into work packages and activities (1), what-not-order, estimates roll up from the bottom (1), defined at dictionary level (1), activities feed the network (1).

**Revise:** [[planning-and-scheduling/08-network-diagrams-1|08 — Network Diagrams 1]], [[planning-and-scheduling/15-critical-path-method-2|15 — Critical Path Method 2]], [[planning-and-scheduling/06-work-breakdown-structure|06 — The Work Breakdown Structure]].

</details>

### (b) E-library PERT: all paths
<!-- q: open id="d2fa57f4" marks="22" -->

An eleven-activity project has expected times (days) A 5, B 6, C 3, D 5, E 4, F 2, G 1, H 4, I 3, J 1, K 7 and variances A 1.778, B 0.111, C 0.111, D 1.000, E 1.000, F 0.111, G 0, H 0.111, I 0.444, J 0, K 2.778. Predecessors: C after A, D after A, F after C and D, G after E, H after G, I after F and G, J after H, K after I and J; A, B start. Find the critical path and the probability that **all** paths finish by 25 days. (22 marks)

<details><summary>Solution</summary>

**Paths on expected times (8 marks):** A-C-F-I-K $= 20$ (variance $5.222$); A-D-F-I-K $= 22$ ($6.111$); B-E-G-H-J-K $= 23$ ($4.000$); B-E-G-I-K $= 21$ ($4.333$). Critical path B-E-G-H-J-K, $T_e = 23$, $V_p = 4.0$.

**Each path at 25 days (8 marks):** A-C-F-I-K: $Z = 5/\sqrt{5.222} = 2.19$, $P = 0.9857$. A-D-F-I-K: $Z = 3/\sqrt{6.111} = 1.21$, $P = 0.8875$. B-E-G-H-J-K: $Z = 2/2 = 1$, $P = 0.8413$. B-E-G-I-K: $Z = 4/\sqrt{4.333} = 1.92$, $P = 0.9727$.

**Multiply (4 marks):** $0.9857 \times 0.8875 \times 0.8413 \times 0.9727 \approx \mathbf{0.716}$, about $72\%$ (treating paths as independent).

**Comment (2 marks):** the critical path alone promises $84\%$; the three near-critical paths are three more ways to be late, which is why the joint figure is lower.

**Revise:** [[planning-and-scheduling/21-pert-3|21 — PERT 3]].

</details>

## Question 4

### (a) The three-point estimate, with a diagram
<!-- q: sketch id="fecc5942" marks="10" -->

Explain the three-point estimate and sketch the PERT duration curve for an activity with a = 2, m = 3 and b = 7 days, marking a, m, b and the expected time. (10 marks)

<details><summary>Solution</summary>

![A skewed beta curve on a time axis from 1 to 8 days for erecting the fence: it starts at a = 2, peaks above m = 3, and tails off to b = 7; a dashed line marks the expected time 3.5, slightly right of the peak](../../planning-and-scheduling/images/ps-beta.svg)

**What to check:**
- optimistic $a = 2$ if things go well, most likely $m = 3$, pessimistic $b = 7$ if things go badly (3 marks for the three estimates defined);
- the curve starts at $a$, peaks over $m$, ends at $b$, skewed right with a long tail (3 marks);
- $t_e = (2 + 4 \times 3 + 7)/6 = 3.5$, marked just right of the peak because $b$ pulls the average (4 marks).

**Revise:** [[planning-and-scheduling/19-pert-1|19 — PERT 1]].

</details>

### (b) Software network: duration
<!-- q: exact id="d88926e2" marks="4" answer="21" -->
A software project (weeks): A 3, B 5, C 7 (no predecessors); D 8 after A; E 5 after B; F 5 after C; G 4 after E; H 5 after F; I 6 after D; J 4 after G and H. What is the project duration in weeks? (4 marks)

<details><summary>Solution</summary>

**21 weeks**, along C-F-H-J: $7 + 5 + 5 + 4 = 21$ (the other paths are A-D-I $= 17$ and B-E-G-J $= 18$).

**Revise:** [[planning-and-scheduling/18-critical-path-method-5|18 — Critical Path Method 5]].

</details>

### (c) Software network: critical path
<!-- q: gap id="8f8bdbb7" marks="4" answers="C-F-H-J" -->
For the project in part (b), write the critical path with dashes, like X-Y-Z: ___. (4 marks)

<details><summary>Solution</summary>

**C-F-H-J** — the $21$-week path above, zero float throughout.

**Revise:** [[planning-and-scheduling/18-critical-path-method-5|18 — Critical Path Method 5]].

</details>

### (d) Software network: float
<!-- q: exact id="2f007b56" marks="4" answer="4" -->
For the project in part (b), what is activity A's float, in weeks? (4 marks)

<details><summary>Solution</summary>

**4 weeks**. A-D-I is $17$ weeks against the $21$-week critical path, and on that side path each activity's float equals the $21 - 17 = 4$ gap (check: A has ES $0$, LF $7$, LS $4$).

**Revise:** [[planning-and-scheduling/18-critical-path-method-5|18 — Critical Path Method 5]].

</details>

### (e) Exam layout and checks
<!-- q: open id="e63a6db2" marks="8" -->

How should a full CPM answer be laid out in the exam, and how do you check it before moving on? (8 marks)

<details><summary>Solution</summary>

Layout (4 marks): draw the network neat with durations (Start/End nodes included); list paths if the network is small; give one table with ES, EF, LS, LF and float; state duration *and* critical path in words, with units. Checks (4 marks): the longest listed path equals the table's project time; $LS - ES = LF - EF$ in every row; floats along a simple side path equal how much shorter that path is than the critical one.

**Revise:** [[planning-and-scheduling/18-critical-path-method-5|18 — Critical Path Method 5]].

</details>

## Question 5

### (a) Resource short notes
<!-- q: open id="9722ede5" marks="8" -->

Write short notes on: resource allocation, resource loading, resource scheduling, and workload. (8 marks)

<details><summary>Solution</summary>

Two marks per term: **allocation** — assigning required resources to each activity, right amount at the right time (1), e.g. two workers to B for its duration (1). **Loading** — the amount of a resource the project needs activity by activity and period by period (1), plotted as a histogram/profile (1). **Scheduling** — fixing start/finish times so resource limits are respected or demand is evened (2). **Workload** — total work done, time worked times hours per day (1), in person-hours (1).

**Revise:** [[planning-and-scheduling/27-resources-1|27 — Resources 1]].

</details>

### (b) Workload of the team
<!-- q: exact id="a3057372" marks="10" answer="114" -->
Josiah works 6 days at 8 hours a day. Oluwatobi and Ginika work 2 hours a day less than Josiah, for 4 and 5 days respectively. Jesuseun works half of Josiah's daily hours, for 3 days. What is the team's total workload, in hours? (10 marks)

<details><summary>Solution</summary>

**114 hours**. Convert first: the others work $8 - 2 = 6$ h/day, Jesuseun $8/2 = 4$ h/day. Then Josiah $6 \times 8 = 48$; Oluwatobi $4 \times 6 = 24$; Ginika $5 \times 6 = 30$; Jesuseun $3 \times 4 = 12$. Total $48 + 24 + 30 + 12 = 114$.

**Revise:** [[planning-and-scheduling/27-resources-1|27 — Resources 1]].

</details>

### (c) The A to D crash table
<!-- q: open id="2557a635" marks="12" -->

Crash table (naira): A (Tn 4, Tc 2, Cn 4,000, Cc 14,000) starts; B after A (8, 5, 1,000, 11,000); C after A (5, 4, 4,000, 18,000); D after C (5, 3, 2,000, 13,000). Fixed cost N3,500 per day. Draw the network; find the normal duration, the cost slopes, the normal total cost, and whether crashing pays. (12 marks)

<details><summary>Solution</summary>

**Normal (4 marks):** paths A-B $= 12$ and A-C-D $= \mathbf{14}$ **days** (critical). Normal direct $= 4{,}000 + 1{,}000 + 4{,}000 + 2{,}000 = 11{,}000$; normal total $= 11{,}000 + 3{,}500 \times 14 = \mathbf{₦60{,}000}$.

**Slopes (4 marks):** A $5{,}000$; B $10{,}000/3 \approx 3{,}333$; C $14{,}000$; D $5{,}500$ naira per day.

**Whether crashing pays (4 marks):** the critical activities are A, C, D; the cheapest critical slope is A's $5{,}000$, above the $3{,}500$ overhead saved per day — so crashing never pays here, and the cheapest plan is the normal $14$ days at $₦60{,}000$. B's $3{,}333$ slope is cheaper but B is not critical; crashing it buys only float. (Forced to $13$ days, crash A once: total $₦61{,}500$.)

**Revise:** [[planning-and-scheduling/25-crashing-2|25 — Crashing 2]].

</details>
