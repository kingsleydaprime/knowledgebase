---
id: ce1f5eac-c08b-47ce-9196-3347cee5d54b
kind: checkpoint
minutes: 60
---

# SSG 513 Checkpoint 2: Networks, CPM and PERT

A 1-hour test on [[planning-and-scheduling/01-what-a-project-is|lesson 01]] to [[planning-and-scheduling/23-cpm-and-pert-compared|lesson 23]]: dependency types and precedence relationships, the full critical path method on box and arrow diagrams, PERT estimates, probabilities, all-paths chances, costs and parameters, and CPM against PERT. Take it when you have finished [[planning-and-scheduling/23-cpm-and-pert-compared|lesson 23]], before crashing.

**Instructions:** answer **all 20 questions**. The paper is out of 60 marks. Time allowed: **1 hour**; you can pause it. Have paper, a pen and a calculator ready. The short questions are marked for you; for the longer ones, write your answer on paper, then mark yourself against the worked answer after you submit. All the questions use fresh examples, so you apply what you learned rather than remember the lessons' own examples.

## Question 1
<!-- q: exact id="5bd2db4d" marks="3" answer="6.6667" sigfigs="3" -->
An activity has a = 2, m = 6 and b = 14 days. What is its expected time? (3 marks)

<details><summary>Solution</summary>

$t_e = (2 + 4 \times 6 + 14)/6 = 40/6 \approx \mathbf{6.67}$ **days**.

**Revise:** [[planning-and-scheduling/19-pert-1|19 — PERT 1]].

</details>

## Question 2
<!-- q: exact id="9e1350b3" marks="3" answer="2.25" sigfigs="3" -->
An activity has a = 3, m = 5 and b = 12 days. What is its variance? (3 marks)

<details><summary>Solution</summary>

$\sigma = (12 - 3)/6 = 1.5$, so $V = 1.5^2 = \mathbf{2.25}$. The most likely time plays no part in the variance.

**Revise:** [[planning-and-scheduling/19-pert-1|19 — PERT 1]].

</details>

## Question 3
<!-- q: exact id="5c0adf3a" marks="3" answer="0.8413" sigfigs="3" -->
A project's critical path has expected time 25 days and variance 9. Given Φ(1) = 0.8413, what is the probability of finishing within 28 days? (3 marks)

<details><summary>Solution</summary>

$\sigma = 3$, so $Z = (28 - 25)/3 = 1$ and $P = \Phi(1) = \mathbf{0.8413}$, about $84\%$.

**Revise:** [[planning-and-scheduling/20-pert-2|20 — PERT 2]].

</details>

## Question 4
<!-- q: exact id="27203b38" marks="3" answer="3" -->
A critical path has activities with variances 1, 4 and 4. What is the project's standard deviation, in days? (3 marks)

<details><summary>Solution</summary>

**3 days**. Add variances, then take one square root: $\sqrt{1 + 4 + 4} = \sqrt{9} = 3$. Adding standard deviations ($1 + 2 + 2 = 5$) would be wrong.

**Revise:** [[planning-and-scheduling/20-pert-2|20 — PERT 2]].

</details>

## Question 5
<!-- q: exact id="dccc90a1" marks="3" answer="0.5884" sigfigs="3" -->
A project has two independent paths. Path 1: mean 20 days, variance 4. Path 2: mean 22 days, variance 9. Given Φ(1.5) = 0.9332 and Φ(0.33) = 0.6306, what is the probability both finish within 23 days? (3 marks)

<details><summary>Solution</summary>

Path 1: $Z = (23 - 20)/2 = 1.5$, $P = 0.9332$. Path 2: $Z = (23 - 22)/3 = 0.33$, $P = 0.6306$. Both must finish: $0.9332 \times 0.6306 \approx \mathbf{0.5884}$. The near-critical path nearly halves the confidence.

**Revise:** [[planning-and-scheduling/21-pert-3|21 — PERT 3]].

</details>

## Question 6
<!-- q: exact id="7304e224" marks="3" answer="38.28" sigfigs="3" -->
A project has expected time 35 days and standard deviation 2 days. Using Z = 1.64, what completion time gives 95% confidence? (3 marks)

<details><summary>Solution</summary>

$T = 35 + 1.64 \times 2 = \mathbf{38.28}$ **days** — promise day $39$ in whole days, rounding up so the confidence is not dropped below.

**Revise:** [[planning-and-scheduling/21-pert-3|21 — PERT 3]].

</details>

## Question 7
<!-- q: exact id="d729f5c5" marks="3" answer="19" -->
An activity's cost estimates are optimistic N12,000, most likely N18,000 and pessimistic N30,000. What is its mean cost, in thousands of naira? (3 marks)

<details><summary>Solution</summary>

$(12 + 4 \times 18 + 30)/6 = 114/6 = \mathbf{19}$ thousand naira — the same weighted average as for times, on money (thousands throughout).

**Revise:** [[planning-and-scheduling/22-pert-4|22 — PERT 4]].

</details>

## Question 8
<!-- q: gap id="e2f22090" marks="3" answers="14t/3;t" -->
An activity's estimates are a = 3t, m = 4t, b = 9t. Its expected time is ___ and its standard deviation is ___. (3 marks)

<details><summary>Solution</summary>

$t_e = (3t + 16t + 9t)/6 = 28t/6 = \mathbf{14t/3}$; $\sigma = (9t - 3t)/6 = \mathbf{t}$.

**Revise:** [[planning-and-scheduling/22-pert-4|22 — PERT 4]].

</details>

## Question 9
<!-- q: mcq id="ae36d88c" marks="3" -->

A team is writing flight software for a satellite model that has never flown, and the funder asks the chance of readiness before the launch window. Which method fits best?

- [ ] CPM
- [x] PERT
- [ ] Finished-product costing

<details><summary>Solution</summary>

PERT: durations are genuinely uncertain with no timing history, and the question asked is a probability by a date — three estimates and a beta distribution, not one fixed time.

**Revise:** [[planning-and-scheduling/23-cpm-and-pert-compared|23 — CPM and PERT Compared]].

</details>

## Question 10
<!-- q: exact id="6c3e582b" marks="3" answer="7" -->
A project: A 2 days (no predecessor), B 3 days (after A), C 5 days (after A), D 2 days (after B and C). What is D's earliest start? (3 marks)

<details><summary>Solution</summary>

**7**: B finishes at $2 + 3 = 5$ and C at $2 + 5 = 7$, so D starts at $\max(5, 7) = 7$.

**Revise:** [[planning-and-scheduling/14-critical-path-method-1|14 — Critical Path Method 1]].

</details>

## Question 11
<!-- q: exact id="296d1002" marks="3" answer="2" -->
For the project in question 10 (A 2; B 3 after A; C 5 after A; D 2 after B and C; project time 9 days), what is B's total float? (3 marks)

<details><summary>Solution</summary>

**2 days**. Backwards: D runs $7$–$9$, so C's LF is $7$ (LS $2$) and B's LF is also D's LS, $7$, giving LS $= 7 - 3 = 4$. Float $= 4 - 2 = 2$.

**Revise:** [[planning-and-scheduling/15-critical-path-method-2|15 — Critical Path Method 2]].

</details>

## Question 12
<!-- q: exact id="192beefb" marks="3" answer="8" -->
An arrow network has activities 1-2 = 3, 1-3 = 6, 2-4 = 4 and 3-4 = 2 (days). How long does the project take? (3 marks)

<details><summary>Solution</summary>

**8 days**. Event $2$ is at $3$ and event $3$ at $6$, so event $4$ is $\max(3 + 4,\ 6 + 2) = 8$.

**Revise:** [[planning-and-scheduling/16-critical-path-method-3|16 — Critical Path Method 3]].

</details>

## Question 13
<!-- q: mcq id="dabf3641" marks="3" -->

A network's paths are 22, 25, 19 and 25 days long. Which statement is true?

- [ ] The project takes 22 days
- [x] The project takes 25 days and has two critical paths
- [ ] There is no critical path because two paths tie

<details><summary>Solution</summary>

The longest path sets the duration, and both $25$-day paths are critical. A tie doubles the watch-list; it does not remove the critical path.

**Revise:** [[planning-and-scheduling/18-critical-path-method-5|18 — Critical Path Method 5]].

</details>

## Question 14
<!-- q: exact id="551e2030" marks="3" answer="11" -->
A takes 5 days and starts the project. B takes 4 days, linked by SS(A,B) = 3. C takes 2 days, linked by FS(B,C) = 2. How long does the project take? (3 marks)

<details><summary>Solution</summary>

**11 days**. B starts at $0 + 3 = 3$ and finishes at $7$. C starts at $7 + 2 = 9$ and finishes at $11$.

**Revise:** [[planning-and-scheduling/13-precedence-relationships-2|13 — Precedence Relationships 2]].

</details>

## Question 15
<!-- q: exact id="269cadd7" marks="3" answer="7" -->
Activity A runs from day 0 to day 5. Activity B takes 3 days and is linked by FF(A,B) = 2. On what day does B finish at the earliest? (3 marks)

<details><summary>Solution</summary>

Day **7**: B cannot finish before A finishes ($5$) plus the gap ($2$). Its start is $7 - 3 = 4$.

**Revise:** [[planning-and-scheduling/12-precedence-relationships-1|12 — Precedence Relationships 1]].

</details>

## Question 16
<!-- q: sketch id="3ff4a1c0" marks="3" -->

Draw a bar chart at earliest start, showing float, for: A 2 days (no predecessor), B 3 days (after A), C 5 days (after A), D 2 days (after B and C). (3 marks)

<details><summary>Solution</summary>

![A bar chart on a 0 to 9 day axis: A runs 0 to 2, B runs 2 to 5 then a float line to day 7, C runs 2 to 7, and D runs 7 to 9; A, C and D are critical in orange](images/ps-cp2-gantt.svg)

What to check:
- A from $0$ to $2$, then B and C both starting at $2$;
- D starting at $7$, after both B (finishes $5$) and C (finishes $7$), ending the project at day $9$;
- B's float of $2$ days shown as the thin line from $5$ to $7$.

**Revise:** [[planning-and-scheduling/15-critical-path-method-2|15 — Critical Path Method 2]] (the times this chart is drawn from).

</details>

## Question 17
<!-- q: mcq id="b0558bd2" marks="3" -->

A team decides to paint office corridors block by block in one direction, because one crew moving that way wastes less time. Reversing the order would work fine physically. What type is this dependency?

- [x] Discretionary (soft logic), internal
- [ ] Mandatory (hard logic) only
- [ ] External, because paint is bought in

<details><summary>Solution</summary>

Discretionary and internal: a chosen order inside the project, possible the other way round — soft logic, which must be documented because it limits later options.

**Revise:** [[planning-and-scheduling/11-types-of-dependency|11 — Types of Dependency]].

</details>

## Question 18
<!-- q: mcq id="f38c9c9c" marks="3" -->

A client fixes both the scope and the budget of a website rebuild, then moves the launch two weeks earlier with no extra money. If nobody admits it, what quietly gives way?

- [ ] The scope grows to absorb it
- [x] Quality
- [ ] The budget, automatically

<details><summary>Solution</summary>

Quality sits in the middle of the triple constraint: squeeze scope, time and cost at once and the work thins out — rushed testing, patchy finish — while the three corners still look fixed on paper.

**Revise:** [[planning-and-scheduling/03-the-triple-constraint|03 — The Triple Constraint]].

</details>

## Question 19
<!-- q: exact id="edb5a9b0" marks="3" answer="250" -->
Under one WBS branch, three activities are estimated at N45,000, N75,000 and N130,000. What is the branch total, in thousands of naira? (3 marks)

<details><summary>Solution</summary>

$45 + 75 + 130 = \mathbf{250}$ thousand naira, summed bottom-up from the activities.

**Revise:** [[planning-and-scheduling/06-work-breakdown-structure|06 — The Work Breakdown Structure]].

</details>

## Question 20
<!-- q: gap id="45149755" marks="3" answers="contingency;management" -->
Rain stopping the digging is a listed risk, so its allowance comes from the ___ reserve. A supplier's warehouse burning down is covered by the ___ reserve. (3 marks)

<details><summary>Solution</summary>

**Contingency**, **management**. Known unknowns draw on contingency inside the baseline; unknown unknowns draw on management reserve outside it, with senior approval.

**Revise:** [[planning-and-scheduling/07-rolling-wave-planning-and-reserves|07 — Rolling Wave Planning and Reserves]].

</details>
