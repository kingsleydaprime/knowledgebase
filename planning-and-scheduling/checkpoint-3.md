---
id: e2400780-8b73-4c5d-933f-1f84054172ad
kind: checkpoint
minutes: 60
---

# SSG 513 Checkpoint 3: Crashing, Resources and Priority Rules

A 1-hour test on [[planning-and-scheduling/01-what-a-project-is|lesson 01]] to [[planning-and-scheduling/33-brooks-algorithm-2|lesson 33]]: the early groundwork, networks, CPM and PERT, crashing and the time-cost trade, then resources in depth — allocation and loading, kinds of resource, smoothing and levelling, priority rules with scaled CAF, and Brooks' algorithm on one and two resources. Take it when you have finished [[planning-and-scheduling/33-brooks-algorithm-2|lesson 33]], before the tools and earned value lessons.

**Instructions:** answer **all 22 questions**. The paper is out of 65 marks. Time allowed: **1 hour**; you can pause it. Have paper, a pen and a calculator ready. The short questions are marked for you; for the longer ones, write your answer on paper, then mark yourself against the worked answer after you submit. All the questions use fresh examples, so you apply what you learned rather than remember the lessons' own examples.

## Question 1
<!-- q: exact id="7a0ed00c" marks="3" answer="76" -->
Musa works 5 days at 7 hours a day. Tunde works 2 hours a day less than Musa, for 4 days. Ngozi works half of Musa's daily hours, for 6 days. What is the team's total workload, in hours? (3 marks)

<details><summary>Solution</summary>

**76 hours**. Musa $5 \times 7 = 35$; Tunde $(7 - 2) \times 4 = 20$; Ngozi $(7/2) \times 6 = 21$. Total $35 + 20 + 21 = 76$.

**Revise:** [[planning-and-scheduling/27-resources-1|27 — Resources 1]].

</details>

## Question 2
<!-- q: exact id="84146b07" marks="3" answer="5" -->
At their earliest starts, P needs 3 workers and runs days 0 to 4, Q needs 2 workers and runs days 2 to 5, and R needs 1 worker and runs days 4 to 6. What is the peak number of workers needed on any day? (3 marks)

<details><summary>Solution</summary>

**5**. Days $2$ to $4$ have P and Q together: $3 + 2 = 5$. Days $4$ to $5$ have Q and R: $3$. The peak sits at the overlap, not at either activity's busiest-looking stretch.

**Revise:** [[planning-and-scheduling/27-resources-1|27 — Resources 1]].

</details>

## Question 3
<!-- q: mcq id="14bfb3af" marks="3" -->

Which of these is an installed item rather than a construction item?

- [ ] Scaffolding
- [x] Steel bars cast into columns
- [ ] A mobile crane
- [ ] Formwork

<details><summary>Solution</summary>

Steel bars stay in the finished columns. Scaffolding, the crane and formwork are used during the work and removed afterwards.

**Revise:** [[planning-and-scheduling/28-resources-2|28 — Resources 2]].

</details>

## Question 4
<!-- q: exact id="620b4555" marks="3" answer="20" accept="20%" -->
Smoothing cuts a machine fleet's peak demand from 5 machines to 4. By what percentage did the peak fall? (3 marks)

<details><summary>Solution</summary>

**20%**: $(5 - 4)/5 = 0.20$. The total work is unchanged — smoothing moves demand, it does not remove it.

**Revise:** [[planning-and-scheduling/29-smoothing-and-levelling|29 — Resource Smoothing and Levelling]].

</details>

## Question 5
<!-- q: exact id="25162660" marks="3" answer="0.1111" sigfigs="3" -->
An activity takes 6 weeks and needs 3 of 9 available Type 1 staff and 2 of 6 available Type 2 staff. What is its RAF? (3 marks)

<details><summary>Solution</summary>

$RAF = (1/6)(3/9 + 2/6) = (1/6)(0.333 + 0.333) \approx \mathbf{0.111}$.

**Revise:** [[planning-and-scheduling/30-priority-rules-1|30 — Priority Rules 1]].

</details>

## Question 6
<!-- q: exact id="47659b3d" marks="3" answer="10.2" sigfigs="3" -->
An activity has expected time 10 weeks and standard deviation 2 weeks. What is its SAF? (3 marks)

<details><summary>Solution</summary>

$SAF = 10 + 2/10 = \mathbf{10.2}$ weeks — standard deviation, not variance, in the second term.

**Revise:** [[planning-and-scheduling/30-priority-rules-1|30 — Priority Rules 1]].

</details>

## Question 7
<!-- q: exact id="b5c5a5ba" marks="3" answer="80" -->
Two activities have RAF 0.22 and 0.275. What is the scaled RAF of the first? (3 marks)

<details><summary>Solution</summary>

**80**: $0.22 / 0.275 \times 100 = 80$. The largest in the set scores $100$.

**Revise:** [[planning-and-scheduling/31-priority-rules-2|31 — Priority Rules 2]].

</details>

## Question 8
<!-- q: exact id="a614f8b4" marks="3" answer="79" -->
An activity has scaled RAF 70 and scaled SAF 85. With w = 0.4 on RAF, what is its CAF? (3 marks)

<details><summary>Solution</summary>

$0.4 \times 70 + 0.6 \times 85 = 28 + 51 = \mathbf{79}$.

**Revise:** [[planning-and-scheduling/31-priority-rules-2|31 — Priority Rules 2]].

</details>

## Question 9
<!-- q: exact id="60890452" marks="3" answer="6" -->
One resource: 4 workers. A (2 days, 3 workers, priority 1st), B (4 days, 2 workers, priority 2nd) and C (2 days, 2 workers, after A, priority 3rd). With Brooks' algorithm, when does the project finish? (3 marks)

<details><summary>Solution</summary>

Day **6**. At $0$: A fits (free $1$), B needs $2$ held. At $2$ (A done, free $4$): B starts ($2$–$6$, free $2$) and C, now ready, fits too ($2$–$4$). Finish $6$.

**Revise:** [[planning-and-scheduling/32-brooks-algorithm-1|32 — Brooks' Algorithm 1]].

</details>

## Question 10
<!-- q: exact id="0dab4a3c" marks="3" answer="3.5" sigfigs="2" -->
In a Brooks table, task K has TEARL = 6.25 and TSCHED = 9.75 (weeks). How many weeks of delay were caused by resources rather than logic? (3 marks)

<details><summary>Solution</summary>

**3.5 weeks**: $9.75 - 6.25 = 3.5$. TEARL is when logic alone allowed the start; the gap is pure resource waiting.

**Revise:** [[planning-and-scheduling/33-brooks-algorithm-2|33 — Brooks' Algorithm 2]].

</details>

## Question 11
<!-- q: exact id="1b4a93d2" marks="3" answer="700" -->
An activity normally takes 6 days and costs N1,800. Crashed, it takes 3 days and costs N3,900. What is its cost slope, in naira per day? (3 marks)

<details><summary>Solution</summary>

$(3{,}900 - 1{,}800)/(6 - 3) = 2{,}100/3 = \mathbf{₦700}$ per day.

**Revise:** [[planning-and-scheduling/24-crashing-1|24 — Crashing 1]].

</details>

## Question 12
<!-- q: exact id="caf08193" marks="3" answer="5" -->
A chain A then B: A normally 4 days (N2,000; crash 2 days, N2,600), B normally 6 days (N3,000; crash 3 days, N3,900). Indirect cost is N400 per day. What duration gives the lowest total cost? (3 marks)

<details><summary>Solution</summary>

**5 days**. Both slopes are $300$/day, below the $400$ indirect saving, so every crashable day pays: totals run $9{,}000$ (10 days), $8{,}900$, $8{,}800$, $8{,}700$, $8{,}600$, $8{,}500$ at $5$ days — still falling when both activities hit their crash limits, so full crash is optimal here.

**Revise:** [[planning-and-scheduling/25-crashing-2|25 — Crashing 2]].

</details>

## Question 13
<!-- q: exact id="a1654122" marks="3" answer="250" -->
Three paths are tied as critical. Activity P (slope N250/day) lies on all three. Q (N100/day) lies on path 1 only and R (N180/day) on paths 2 and 3 only. What is the cheapest cost to cut one day off the project, in naira per day? (3 marks)

<details><summary>Solution</summary>

**N250 per day**, by crashing P, which shortens all three paths at once. The bundle Q + R costs $100 + 180 = 280$ for the same one day.

**Revise:** [[planning-and-scheduling/26-crashing-3|26 — Crashing 3]].

</details>

## Question 14
<!-- q: exact id="d9d6d307" marks="3" answer="9.3333" sigfigs="3" -->
An activity has a = 4, m = 9 and b = 16 days. What is its expected time? (3 marks)

<details><summary>Solution</summary>

$t_e = (4 + 4 \times 9 + 16)/6 = 56/6 \approx \mathbf{9.333}$ **days**.

**Revise:** [[planning-and-scheduling/19-pert-1|19 — PERT 1]].

</details>

## Question 15
<!-- q: exact id="7c92b991" marks="3" answer="0.1587" sigfigs="3" -->
A project's critical path has expected time 50 days and variance 25. Given Φ(1) = 0.8413, what is the probability of finishing within 45 days? (3 marks)

<details><summary>Solution</summary>

$\sigma = 5$, so $Z = (45 - 50)/5 = -1$ and $P = 1 - 0.8413 = \mathbf{0.1587}$ — below half, because the deadline sits *before* the expected time. Reading the negative $Z$ as positive would invert the answer.

**Revise:** [[planning-and-scheduling/20-pert-2|20 — PERT 2]].

</details>

## Question 16
<!-- q: exact id="6e6b4ce7" marks="3" answer="9" -->
A takes 4 days and starts the project. B takes 5 days, linked by SS(A,B) = 1. C takes 5 days, linked by FS(B,C) = 0. How long does the project take? (3 marks)

<details><summary>Solution</summary>

**9 days**. B starts at $0 + 1 = 1$ and finishes at $6$; C starts at $6 + 0 = 6$ and finishes at $9$.

**Revise:** [[planning-and-scheduling/13-precedence-relationships-2|13 — Precedence Relationships 2]].

</details>

## Question 17
<!-- q: exact id="94e97587" marks="3" answer="7" -->
An arrow network has activities 1-2 = 5, 1-3 = 3, 2-4 = 2 and 3-4 = 6 (days). What is the latest time of event 2? (3 marks)

<details><summary>Solution</summary>

**7**. Forward: event $4$ is at $\max(5 + 2,\ 3 + 6) = 9$, the project time. Backwards: event $2$'s latest time is $9 - 2 = 7$ (only arrow $2$-$4$ leaves it).

**Revise:** [[planning-and-scheduling/16-critical-path-method-3|16 — Critical Path Method 3]].

</details>

## Question 18
<!-- q: exact id="09aa89e9" marks="3" answer="17" -->
A project in days: A 4 (no predecessor), B 6 (after A), C 3 (after A), D 5 (after B and C), E 2 (after D). How long does the project take? (3 marks)

<details><summary>Solution</summary>

**17 days**, along A-B-D-E: $4 + 6 + 5 + 2 = 17$ (the A-C-D-E path is $14$). D starts at $\max(10, 7) = 10$ in either case.

**Revise:** [[planning-and-scheduling/18-critical-path-method-5|18 — Critical Path Method 5]].

</details>

## Question 19
<!-- q: sketch id="258ba401" marks="4" -->

Draw a bar chart at earliest start, showing float, for: X 3 days (no predecessor), Y 2 days (no predecessor), Z 4 days (after X), W 3 days (after Y and Z). (4 marks)

<details><summary>Solution</summary>

![A bar chart on a 0 to 10 day axis: X runs 0 to 3, Y runs 0 to 2 then a float line to day 7, Z runs 3 to 7, and W runs 7 to 10; X, Z and W are critical in orange](images/ps-cp3-gantt.svg)

What to check:
- X from $0$ to $3$ and Y from $0$ to $2$, both starting at $0$;
- Z starting at $3$ (after X) and W at $7$, after both Y and Z, ending the project at day $10$;
- Y's float of $5$ days shown as the thin line from $2$ to $7$;
- X, Z, W marked critical, Y not.

**Revise:** [[planning-and-scheduling/15-critical-path-method-2|15 — Critical Path Method 2]] (the times) and [[planning-and-scheduling/27-resources-1|27 — Resources 1]] (the histogram drawn from them).

</details>

## Question 20
<!-- q: mcq id="75da9004" marks="3" -->

The owner adds a second gate to the fence (scope grows) but holds both the date and the budget fixed. What most likely happens?

- [ ] Nothing — scope is independent
- [ ] The fence finishes earlier to compensate
- [x] Quality quietly gives way, or something is later admitted out of the scope

<details><summary>Solution</summary>

All three corners fixed means the change has nowhere honest to go: the paint goes on thinner, posts shallower — quality in the middle pays. The professional move is to name which corner *will* move before starting.

**Revise:** [[planning-and-scheduling/03-the-triple-constraint|03 — The Triple Constraint]].

</details>

## Question 21
<!-- q: exact id="42b1a30d" marks="2" answer="6" -->
Event 2 is reached at day 6. A dummy runs from event 2 to event 3. A direct activity 1-3 finishes into event 3 at day 4. What is the earliest time of event 3, in days? (2 marks)

<details><summary>Solution</summary>

**6**: the dummy arrives at $6 + 0 = 6$, later than the direct arrow's $4$. The event takes the larger arrival — dummies still carry time across.

**Revise:** [[planning-and-scheduling/10-network-diagrams-3|10 — Network Diagrams 3]].

</details>

## Question 22
<!-- q: exact id="9d2cb299" marks="2" answer="7" -->
Activity A finishes on day 9. Activity B follows A by FS with a lead of 2 days. On what day can B start at the earliest? (2 marks)

<details><summary>Solution</summary>

Day **7**: $9 - 2$. A lead overlaps, so it comes off the finish day instead of adding to it.

**Revise:** [[planning-and-scheduling/12-precedence-relationships-1|12 — Precedence Relationships 1]].

</details>
