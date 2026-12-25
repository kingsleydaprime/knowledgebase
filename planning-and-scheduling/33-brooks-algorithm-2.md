---
id: 56b399d3-f39c-454f-8279-454afdd25517
---

# Brooks' Algorithm 2: The 2019/20 Exam Question

**Running Brooks' algorithm in full means stepping the clock from one finish to the next and, at each stop, starting the highest-priority ready tasks the free staff can cover.**

## Before you start
<!-- bite: df833e9e-3a08-4bb6-8757-8b83810b5530 -->

You should have read [[planning-and-scheduling/32-brooks-algorithm-1|32 — Brooks' Algorithm 1]] and [[planning-and-scheduling/31-priority-rules-2|31 — Priority Rules 2]].

After this lesson you will be able to:

1. schedule a two-resource project with Brooks' algorithm;
2. compare the result with the unconstrained CPM time;
3. explain which task causes the delay and why.

## What a full Brooks run is
<!-- bite: 7ee3c6a3-763c-4743-96bc-6964b5a3f03d -->

What does an exam mean by "run Brooks' algorithm"? It wants every clock stop written down. With unlimited staff every task starts the moment its predecessors finish. With a fixed number of staff of each type, some ready tasks have to wait until others finish and hand their people back.

The table of those stops is the answer: when each task starts, which ones waited, and why.

## Worked example 1: the 2019/20 question, run in full
<!-- bite: 11750f1f-9da0-4d7e-8910-5a6135dfd075 -->

Unconstrained, this network takes 13.33 weeks. With the staff limits it takes 30.83 — where did seventeen weeks go?

**Formula.** Brooks' six steps ([[planning-and-scheduling/32-brooks-algorithm-1|lesson 32]]) on two resources, priorities from [[planning-and-scheduling/31-priority-rules-2|lesson 31]]'s scaled CAF, clock jumping finish to finish.

**Knowns:** the eight tasks with durations, predecessors, staff needs and scaled CAF in the next section; availability $(8, 10)$.

**Want:** the full schedule, its finish, the unconstrained comparison, and the task that causes the delay $=$ ?

## What we're scheduling
<!-- bite: 7c6ea725-92c3-45fc-8562-93dfb5b106f2 -->

Here are the eight tasks again, now with what matters for scheduling: duration (weeks), predecessors, staff needed (Type 1, Type 2), and the priority from [[planning-and-scheduling/31-priority-rules-2|lesson 31]]. Available: **Type 1 = 8, Type 2 = 10**.

## Think of it like this
<!-- bite: da29aa1b-f723-488a-8c7c-086cd5ccfa50 -->

Think of rush hour at a bus park. Dispatchers send buses out as they fill and drivers report back; a big bus that needs a whole lane either leaves nearly empty at its turn or keeps being bumped by smaller buses that can squeeze out of smaller gaps. When the big bus finally leaves at the end, everything queued behind it leaves late too.

Task F in this lesson is that big bus: long, hungry for both staff types, and bumped at every clock stop until almost everything else has gone. The seventeen lost weeks are its bumped trips, added up.

**Where the analogy stops working.** Buses that bump F are at least moving; here, bumped tasks also *block* their successors (G waits for F), so one hungry task can hold up a whole branch behind it long after the park has emptied.

## Terms used in the exam Brooks run
<!-- bite: 3db0c569-6662-47c4-8b54-98c93159e0dc -->

1. **Unconstrained time**: This is the CPM duration with unlimited resources — here $13.33$ weeks along F-G. Every Brooks finish is measured against it.
2. **Resource limit cost**: This is the Brooks finish minus the unconstrained time, here about $17.5$ weeks. It is time, not money, unless staff are priced.
## Terms used in the exam Brooks run continued
<!-- bite: 615e73a5-e565-48ae-9194-7c569b93835d -->

3. **TEARL / TSCHED / TFIN**: These are an activity's logic-only earliest start, its actual Brooks start, and that start plus its duration. TSCHED $-$ TEARL is its resource delay.
4. **Culprit task**: This is the long, resource-hungry activity repeatedly held back because almost anything else running leaves too little for it — task F below.

| Task | t | After | Needs (T1, T2) | Scaled CAF |
| --- | --- | --- | --- | --- |
| A | 5.83 | - | 4, 5 | 48.1 |
| B | 4.33 | - | 6, 3 | 62.3 |
| C | 3.00 | A | 4, 5 | 68.5 |
| D | 2.17 | B | 5, 4 | 100.0 |
| E | 2.83 | B | 3, 5 | 71.2 |
| F | 10.33 | - | 6, 6 | 53.4 |
| G | 3.00 | E, F | 5, 4 | 58.4 |
| H | 2.17 | C, D | 5, 4 | 100.0 |

## The first three steps
<!-- bite: 989a060c-9f32-4a92-a081-d3550d5f1fd0 -->

**TNOW = 0.** Ready: A, B, F. In priority order: B (62.3), F (53.4), A (48.1). Free: (8, 10).
1. B needs (6, 3): fits. Start B, 0 to 4.33. Free: (2, 7).
2. F needs (6, 6): only 2 Type 1 left. Hold.
3. A needs (4, 5): only 2 Type 1 left. Hold.

**TNOW = 4.33** (B finishes). Free: (8, 10). Ready: D, E, F, A.
1. D (100) needs (5, 4): fits. Start D, 4.33 to 6.50. Free: (3, 6).
2. E (71.2) needs (3, 5): fits. Start E, 4.33 to 7.17. Free: (0, 1).
3. F and A: no Type 1 left. Hold.

**TNOW = 6.50** (D finishes). Free: (5, 5). Ready: F, A.
1. F needs 6 Type 1: hold.
2. A needs (4, 5): fits. Start A, 6.50 to 12.33. Free: (1, 0).

## The rest of the run
<!-- bite: 92cf8a87-1c96-4672-b1a6-2c6640523c67 -->

**TNOW = 7.17** (E finishes). Free: (4, 5). F needs 6 Type 1: hold.

**TNOW = 12.33** (A finishes). Free: (8, 10). Ready: C, F. C (68.5) needs (4, 5): start C, 12.33 to 15.33. Free: (4, 5). F: hold.

**TNOW = 15.33** (C finishes). Free: (8, 10). Ready: H, F. H (100) needs (5, 4): start H, 15.33 to 17.50. Free: (3, 6). F: hold.

**TNOW = 17.50** (H finishes). Free: (8, 10). F finally fits: start F, 17.50 to 27.83.

**TNOW = 27.83** (F finishes). G is ready (E and F done): start G, 27.83 to 30.83.

## The final schedule
<!-- bite: 5ee4451c-1da5-403a-bf2b-c8e2be9d00c0 -->

| Task | Start | Finish |
| --- | --- | --- |
| B | 0 | 4.33 |
| D | 4.33 | 6.50 |
| E | 4.33 | 7.17 |
| A | 6.50 | 12.33 |
| C | 12.33 | 15.33 |
| H | 15.33 | 17.50 |
| F | 17.50 | 27.83 |
| G | 27.83 | 30.83 |

The project takes **30.83 weeks** with the staff limits.

## Seeing where the time went
<!-- bite: 4f21d9a9-2037-45a6-b6a9-9a7ba54dc609 -->

![A bar chart of the resource-constrained 2019/20 schedule from week 0 to about 31: B 0 to 4.33, D 4.33 to 6.5, E 4.33 to 7.17, A 6.5 to 12.33, C 12.33 to 15.33, H 15.33 to 17.5, F 17.5 to 27.83 and G 27.83 to 30.83, with a marker at 13.33 weeks for the unconstrained finish](images/ps-brooks-2019.svg)

Without resource limits the same network needs only **13.33 weeks**: the longest path is F-G = 10.33 + 3. The limit costs about **17.5 weeks**.

The culprit is F. It is long (10.33 weeks) and hungry (6 Type 1 and 6 Type 2), so it can't run alongside anything that needs more than 2 Type 1 staff. Every time the clock stops, something else of higher priority, or smaller, fits first. F ends up at the very end, and G waits behind it. In the exam, saying *why* the time grew earns the last marks.

## Worked example 3: reading F's holds out of the run
<!-- bite: 9c56e2ca-352c-4f5f-bcc7-6e995f8342e0 -->

**The rule in words.** A task is delayed at a clock stop whenever the free staff fall short of its needs — so diagnosis is reading, stop by stop, which resource was short and by how much.

**Knowns:** worked example 1's run. F needs $(6, 6)$ and is ready from time $0$, but starts only at $17.50$.

**Want:** the stops where F was held, and the binding shortage at each $=$ ?

## Worked example 3 continued: stop by stop
<!-- bite: dcd913ff-bea1-44e8-9ec8-9038fced2f3d -->

| TNOW | Free (Type 1, Type 2) | Why F waits |
|---|---|---|
| $0$ | $(2, 7)$ after B starts | Type 1 short by $4$ |
| $4.33$ | $(0, 1)$ after D and E start | Both short |
| $6.50$ | $(1, 0)$ after A starts | Both short |
| $7.17$ | $(4, 5)$ | Type 1 short by $2$ |
| $12.33$ | $(4, 5)$ after C starts | Type 1 short by $2$ |
| $15.33$ | $(3, 6)$ after H starts | Type 1 short by $3$ |
| $17.50$ | $(8, 10)$ | Fits $(6, 6)$: F finally starts |

Type 1 is the binding resource at every single stop. That sentence — "F needs $6$ of the $8$ Type 1 staff, so it fits only when almost nothing else is running, which is why it starts at $17.50$ and drags G, and the finish, with it" — is the exam's explanatory mark, earned by reading the table, not by recomputing it.

## The 2020/21 version
<!-- bite: ddb5547e-a08a-4891-890d-e8e410b50eb9 -->

The 2020/21 paper (Question 4) asks the same thing with w = 0.4 and limits of 10 and 12. Its marking scheme's table ends at 31.34 weeks; running the algorithm with the question's own figures gives 29.33 weeks. The scheme gives activity S a Type 1 need of 7 where the question says 0, which probably explains the gap. Use a clear layout, and if your figure differs, say why. Either way the conclusion is the one the scheme wants: **limiting resources doesn't shorten a project; it usually lengthens it**, because activities have to wait for each other.

## Worked example 2: a fresh two-resource run with a starved task
<!-- bite: 2d0c8cd0-8b38-4d95-886e-88f06b36b463 -->

**Formula.** Brooks' six steps on two resources, priorities given, clock jumping from finish to finish.

**Knowns:** availability $(6, 4)$. M: $4$ days, needs $(3, 2)$, priority $80$. N: $3$ days, needs $(4, 2)$, priority $60$. O: $5$ days, needs $(2, 2)$, priority $40$. P: $2$ days, needs $(3, 1)$, after M, priority $90$.

**Want:** the schedule step by step, its finish, and the unconstrained comparison $=$ ?

## Worked example 2 continued: N waits through three clock stops
<!-- bite: 1991a059-b4e1-458d-80a2-ac10b1b3d8b6 -->

**TNOW = 0.** Ready: M, N, O in priority order M ($80$), N ($60$), O ($40$). Free: $(6, 4)$.
1. M needs $(3, 2)$: fits. Start M ($0$ to $4$). Free: $(3, 2)$.
2. N needs $(4, 2)$: only $3$ of Type 1 free. Hold.
3. O needs $(2, 2)$: fits. Start O ($0$ to $5$). Free: $(1, 0)$.

**TNOW = 4** (M finishes). Free: $(4, 2)$. Ready: P ($90$), N ($60$).
1. P needs $(3, 1)$: fits. Start P ($4$ to $6$). Free: $(1, 1)$.
2. N: hold.

**TNOW = 5** (O finishes). Free: $(3, 1)$. N needs $(4, 2)$: short of both. Hold.
**TNOW = 6** (P finishes). Free: $(6, 4)$. N fits at last: start N ($6$ to $9$).

## Seeing worked example 2 continued
<!-- bite: b775410c-f077-4cd4-afcf-94e17dd3e40d -->

![A two-resource Brooks schedule: M runs 0 to 4 and O runs 0 to 5, the high-priority P runs 4 to 6 after M, and N is held at three clock stops then runs 6 to 9, against an unconstrained finish of 6 marked dashed](images/ps-brooks-exam-mini.svg)

The project finishes on day $\mathbf{9}$, against an unconstrained $6$ days (M-P $= 4 + 2$). N is this run's small F: not the longest task, but at $4$ of $6$ Type 1 staff it fits only when the site is nearly empty, so three separate finishes — M's, O's, P's — each release too little, too late. Naming that mechanism, not just the $9$, is what the exam's last marks pay for.

## Common pitfalls
<!-- bite: d56586df-ea3f-4014-9ad4-e722952c1e13 -->

1. **Releasing resources at the wrong time.** D releases at 6.50, E at 7.17: handle them as separate clock stops.
2. **Letting F start at 17.50 alongside nothing.** Check it really fits: (6, 6) against (8, 10), yes.
3. **Forgetting G needs both E and F.** E was done long before; G waits for F.
4. **Releasing both resources at one clock stop.** D finishes at $6.50$ and E at $7.17$; merging them invents free staff between the two stops.
5. **Starting F whenever it is ready.** Ready is not enough: F needs $(6, 6)$ against what is *free*, and at several stops only $4$ or $5$ Type 1 staff are free.
6. **Reporting only the constrained finish.** The comparison with the $13.33$-week unconstrained time, and *why* F caused the gap, carries the final marks.

## Limits: the longest exam question is still a greedy schedule
<!-- bite: 3cf23710-86ff-4909-bd35-4eb4a69407be -->

- **Priority order is inherited, not proven.** Brooks runs on [[planning-and-scheduling/31-priority-rules-2|lesson 31]]'s scaled CAF ranks; a different weight $w$ reshuffles the ready lists and can move the finish. The algorithm executes preferences faithfully, good or bad.
- **Hungry tasks starve structurally.** A task needing most of a resource fits only near-empty moments, so greedy serial scheduling can strand it at the end (F here, N in worked example 2) however high its terminal importance.
- **Scheme figures can disagree with the question.** The 2020/21 marking scheme's $31.34$ weeks rests on a need figure the question states differently; rerunning with the question's own numbers gives $29.33$. State your reading, as [[planning-and-scheduling/26-crashing-3|lesson 26]] does for fixed cost.

## Check your understanding
<!-- bite: a363da56-d4e2-45de-8f09-db404ef3edb4 -->

Try each one before you open the answer.

1. <!-- q: exact id="8c2f5a07" answer="5" -->
   Two resources, limits (8, 10). Running: D needs (5, 4) and E needs (3, 5). D finishes first. How many Type 1 staff are free right after D finishes?

   <details><summary>Answer</summary>

   5. While both ran, Type 1 free was 8 − 5 − 3 = 0. D releases its 5.

   </details>

2. <!-- q: exact id="3b97e4d1" answer="17.5" accept="17.50" -->
   A project takes 13.33 weeks without resource limits and 30.83 weeks with them. How many weeks does the resource limit cost?

   <details><summary>Answer</summary>

   17.5 weeks: 30.83 − 13.33.

   </details>

3. <!-- q: mcq id="e06d1c58" -->
   A long task needs 6 of the 8 available Type 1 staff. What usually happens to it under Brooks' algorithm?

   - [ ] It always starts first
   - [x] It keeps getting held back, because almost anything else running leaves too few Type 1 staff
   - [ ] It is split into smaller tasks
   - [ ] Its priority is raised automatically

   <details><summary>Answer</summary>

   It can only start when almost nothing else is using Type 1 staff, so smaller or higher-priority tasks keep fitting first.

   </details>

4. <!-- q: open id="5f1a9b3c" -->
   State the general conclusion about resource-constrained scheduling that the 2019/20 and 2020/21 results both show.

   <details><summary>Answer</summary>

   Limiting resources never shortens a project and usually lengthens it, because activities that could run in parallel by logic must wait for each other to free the resources they share. The CPM duration is a lower bound; the resource-constrained schedule is the realistic one.

   </details>

## Check your understanding: worked problems
<!-- bite: fef54c9a-a5db-4957-a109-ae27de8c7403 -->

Work each one out on paper first, then type or draw your answer.

1. <!-- q: exact id="5020eb75" answer="3" sigfigs="2" -->
   In a Brooks table, task K has TEARL = 9.5 and TSCHED = 12.5 (weeks). How many weeks of delay were caused by resources rather than logic?

   <details><summary>Answer</summary>

   **3 weeks**: $12.5 - 9.5 = 3$. TEARL is when logic alone allowed K to start; every week after that was spent waiting for staff.

   </details>

2. <!-- q: sketch id="65086000" -->
   Draw the Brooks schedule with 4 workers (priorities A first, then B, then C) for: A (3 days, 3 workers, no predecessor), B (2 days, 2 workers, no predecessor), C (2 days, 2 workers, after B).

   <details><summary>Answer</summary>

   ![A Brooks sketch answer: A runs 0 to 3 with 3 of 4 workers, B is held then runs 3 to 5, and C follows B at 5 to 7, against an unconstrained finish of 4 marked dashed](images/ps-brooks31-sketch.svg)

   What to check:
   - A alone from $0$ to $3$ (B held: $2$ needed, $1$ free);
   - at TNOW $= 3$ only B is ready (C still waits for B), so B runs $3$ to $5$;
   - C runs $5$ to $7$, finishing $3$ days after the unconstrained $4$.

   </details>

## Before moving on
<!-- bite: 97b9aa29-fe9e-46b0-989e-15f2447678ac -->

You can run Brooks' algorithm on a two-resource exam question and explain the delay. **Next:** [[planning-and-scheduling/34-project-scoring-models|34 — Project Scoring Models]].

## Related
<!-- bite: ac6ebfb1-6501-4c47-a671-b10cb03024ed -->

- Previous: [[planning-and-scheduling/32-brooks-algorithm-1|32 — Brooks' Algorithm 1]] — the procedure run here at exam size.
- [[planning-and-scheduling/index|Planning and scheduling map]]

## About this lesson
<!-- bite: 2685949e-ab41-4d4f-8b13-f5e9dd656e33 -->

**Level:** Advanced. **Covers:** the 2019/20 Brooks question run in full, the unconstrained comparison, and the 2020/21 version's discrepancy, plus a fresh two-resource run with a starved task.

**Where it sits:** in part 7 (resources). Part 7 of 7 on resources; part 2 of 2 on Brooks' algorithm.

**Source:** the author's own SSG 513 study notes, sections 7 and 9.4. The schedule is rerun in `scripts/diagrams/planning_scheduling.py`, which also draws the chart. Brought to standard on 2026-12-13: an everyday picture, a terms list, the 2019/20 run labelled as worked example 1, a second asserted run with its bar chart, pitfalls extended from three to six, a limits section, and a worked-problems set including a sketch. Existing quiz ids are unchanged.
