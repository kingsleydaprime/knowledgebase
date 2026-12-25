---
id: c86b2b10-ce7d-48df-9c30-5c78bc60219e
---

# Brooks' Algorithm 1: Serial Priority Scheduling

**Brooks' algorithm is a serial scheduling procedure: each time resources free up, it starts the highest-priority ready activities that fit within what is available.**

## Before you start
<!-- bite: a2b4177d-0ba0-4305-a609-ebad4e3e1f15 -->

You should have read [[planning-and-scheduling/31-priority-rules-2|31 — Priority Rules 2]].

After this lesson you will be able to:

1. follow the six steps of Brooks' algorithm;
2. read the columns of an exam's Brooks table;
3. schedule a small project by hand and compare it with the unconstrained time.

## What Brooks' algorithm is
<!-- bite: ddc819f4-1078-4e4b-8ba1-4c13c39056e2 -->

Scores alone do not start any work — at each moment, which ready activities actually get the workers, and in what order?

Priority rules give each activity a score. That alone isn't a schedule. Brooks' algorithm is the procedure that turns scores into start times. It is called **serial** because it schedules one decision point at a time, moving forward through the project like a clock.

The idea in one line: whenever something finishes and frees resources, look at what's ready, and start the most important things that fit.

## Think of it like this
<!-- bite: bc8fd63b-e165-469d-8312-336e781b86fa -->

Think of dispatching lifts in a tall block at rush hour. Each time a lift arrives and empties, the dispatcher looks at the waiting queue in priority order and sends lifts to the highest-priority calls that the idle lifts can actually serve — skipping a call only to serve a lower one that fits a free lift right now. Nobody waits for a perfect plan; the clock ticks to the next arrival, and the queue is re-read.

Brooks' algorithm is that dispatcher for activities and resources: a clock that jumps from finish to finish, a ready list in priority order, and starts wherever everything needed is free.

**Where the analogy stops working.** Lifts serve one call at a time; an activity needs *every* resource type it lists, all at once, for its whole duration. And a lift call waits passively, while a Brooks activity whose predecessors are unfinished is not even on the ready list, however urgent its score.

## Terms used in Brooks' algorithm
<!-- bite: bc0dbc47-9148-43ed-a4f2-d9885e204a22 -->

1. **Serial scheduling**: This is building the schedule decision point by decision point, moving a clock forward from one activity finish to the next.
2. **Ready activity**: This is an activity whose predecessors have all finished, so resources are the only thing that can hold it back.
3. **TNOW**: This is the clock time of the current decision point in an exam table.
4. **Resource delay**: This is TSCHED minus TEARL for an activity — how much later than logic alone allowed it actually starts because resources were busy.

## Brooks' algorithm on one page
<!-- bite: 6da474c0-d43e-4f23-b6ca-afdf5a5f1fe7 -->

1. **Rank the activities** by priority (scaled CAF from [[planning-and-scheduling/31-priority-rules-2|lesson 31]], or the rule the question gives).
2. **Start the clock**, TNOW $= 0$. List the activities whose predecessors are all finished, in priority order.
3. **Go down that list.** Start an activity now if there is enough of **every** resource it needs; otherwise hold it and try the next one.
4. **Record each start:** TSCHED $=$ TNOW, TFIN $=$ TSCHED $+$ duration, and take its resources off what is available.
5. **Move the clock** to the next TFIN, release that activity's resources, and go back to step 2.
6. **Stop** when every activity is scheduled. The last TFIN is the project time.

**Traps:** a high-priority activity that doesn't fit does not stop the list; a lower one that fits starts. Check every resource, not just one. TSCHED later than TEARL is delay caused by resources, not logic.

## The table columns
<!-- bite: 5f8785c8-d6f7-4053-8a86-af5cf64f0991 -->

The table has these columns:

1. **TNOW**: the clock time of this step.
2. **TEARL**: an activity's earliest start from the logic alone (when its predecessors finish).
3. **TSCHED**: the time it was actually scheduled to start.
4. **TFIN**: when it finishes, TSCHED plus its duration.
5. **Resources available**: what is free at TNOW, before and after each start.
6. **Activities allowed**: the ready list at TNOW, in priority order.
7. **Iteration number**: which step this is.

TSCHED can be later than TEARL. The gap is the delay caused by resources, not logic.

## Worked example 1: four activities, one scarce resource
<!-- bite: df62c57e-ca6d-4e30-a6e9-679a6aaff2ba -->

**Formula.** The six steps above: rank by priority, start at TNOW $= 0$, go down the ready list starting whatever fits *every* resource check, jump the clock to the next finish, repeat.

**Knowns:** four activities and $4$ workers, in the next section, priorities $4$ down to $1$.

**Want:** the Brooks schedule, its finish, and the resource delay hiding inside it $=$ ?

## A small example: the data
<!-- bite: 66e2be3c-a704-4c76-a4a7-640cb65ce554 -->

Four activities and one resource: 4 workers.

1. **A**: 2 days, 3 workers, no predecessor. Priority 4 (highest).
2. **B**: 3 days, 2 workers, no predecessor. Priority 3.
3. **C**: 2 days, 2 workers, no predecessor. Priority 2.
4. **D**: 1 day, 2 workers, after A. Priority 1.

Without the worker limit, A, B and C start together, D follows A, and the project takes max(2 + 1, 3, 2) = **3 days**.

## The example, step by step
<!-- bite: aaeda530-b5c5-42b2-96e4-7d34870cf9f8 -->

**TNOW = 0.** Ready: A, B, C. Free: 4.
1. A needs 3: fits. Start A (0 to 2). Free: 1.
2. B needs 2: doesn't fit. Hold.
3. C needs 2: doesn't fit. Hold.

**TNOW = 2** (A finishes). Free: 4. Ready: B, C, D.
1. B needs 2: fits. Start B (2 to 5). Free: 2.
2. C needs 2: fits. Start C (2 to 4). Free: 0.
3. D needs 2: doesn't fit. Hold.

**TNOW = 4** (C finishes). Free: 2. Ready: D. D fits: start D (4 to 5). Free: 0.

**TNOW = 5.** B and D finish. Everything is scheduled. Project time: **5 days**.

## The schedule as a picture
<!-- bite: e575a259-91e1-4c05-a4e3-fc7859a71f1b -->

![A bar chart of the four-activity Brooks example on a 0 to 5 day axis: A runs 0 to 2, B runs 2 to 5, C runs 2 to 4 and D runs 4 to 5; the worker count below never exceeds 4, against an unconstrained finish of 3 days](images/ps-brooks-small.svg)

The worker limit stretched the project from 3 days to 5. B and C had to wait for A to release its 3 workers, and D waited for C. Look at D: its TEARL was 2 (A finished at 2), but its TSCHED was 4. Those 2 days are pure resource delay.

The next lesson runs the same procedure on the eight-task, two-resource exam question from [[planning-and-scheduling/31-priority-rules-2|lesson 31]].

## Worked example 2: two resources, and a skip at time zero
<!-- bite: 71b55a54-0564-4f68-90ef-1b754c7ef13d -->

**Formula.** The same six steps, now checking *both* resource types before every start, and skipping (not stopping at) any activity that fails either check.

**Knowns:** availability $(5, 5)$, priority order A, then B, then C, then D. A: $3$ days, needs $(3, 2)$. B: $2$ days, needs $(3, 3)$. C: $4$ days, needs $(2, 2)$. D: $2$ days, needs $(2, 1)$, after A.

**Want:** the schedule step by step, its finish, and the unconstrained comparison $=$ ?

## Worked example 2 continued: B is held, C slips in
<!-- bite: 06e11e94-a988-448f-862f-151d58efce58 -->

**TNOW = 0.** Ready: A, B, C. Free: $(5, 5)$.
1. A needs $(3, 2)$: fits. Start A ($0$ to $3$). Free: $(2, 3)$.
2. B needs $(3, 3)$: only $2$ of the first resource free. Hold — and *carry on down the list*.
3. C needs $(2, 2)$: fits. Start C ($0$ to $4$). Free: $(0, 1)$.

**TNOW = 3** (A finishes). Free: $(3, 3)$. Ready: B, D.
1. B needs $(3, 3)$: fits exactly. Start B ($3$ to $5$). Free: $(0, 0)$.
2. D needs $(2, 1)$: hold.

**TNOW = 4** (C finishes). Free: $(2, 2)$. Ready: D. D needs $(2, 1)$: fits. Start D ($4$ to $6$).

## Seeing worked example 2 continued
<!-- bite: 1b376ecd-30e5-4cc8-beb9-25e0b79ae9af -->

![A two-resource Brooks schedule: A runs 0 to 3 and C runs 0 to 4 together, B is held at time 0 then runs 3 to 5, and D runs 4 to 6, finishing at 6 against an unconstrained finish of 5 marked dashed](images/ps-brooks-mini.svg)

The project finishes on day $\mathbf{6}$, against an unconstrained CPM time of $5$ (A-D $= 3 + 2$). B's skip at time $0$ is the step most answers fumble: holding B and starting C immediately is exactly what step 3 prescribes, and delaying everything instead would finish even later.

## Worked example 3: the clock jumps to a decimal finish
<!-- bite: e1acf370-b263-45c5-ac56-dff5b9f3c364 -->

**The rule in words.** TNOW moves to the next activity *finish*, whatever that time is — with PERT durations in weeks, finishes land on decimals like $2.5$, and rounding the clock to whole days starts work early on paper.

**Knowns:** $5$ workers. A takes $2.5$ days needing $3$ workers, priority first. B takes $1.5$ days needing $3$ workers, priority second. Neither has a predecessor.

**Want:** the Brooks schedule and finish, against the unconstrained time $=$ ?

| TNOW | Decision | Free after |
|---|---|---|
| $0$ | A fits ($3$), start A. B held ($3$ needed, $2$ free) | $2$ |
| $2.5$ (A finishes) | B fits, start B ($2.5$ to $4$) | $2$ |

The project finishes at day $\mathbf{4}$, against an unconstrained $\max(2.5, 1.5) = 2.5$ days. The half-days are not decoration: rounding TNOW $2.5$ down to $2$ would start B with A still holding its workers, and rounding up to $3$ would invent half a day idle. Exam tables with PERT times ([[planning-and-scheduling/33-brooks-algorithm-2|lesson 33]]) live on exactly these decimals.

## Common pitfalls
<!-- bite: 1ea856ae-d653-4aa4-9a71-77c5a64a9977 -->

1. **Stopping at the first activity that doesn't fit.** Keep going down the list.
2. **Checking only one resource type.** An activity needs enough of **every** type.
3. **Forgetting to release resources** when an activity finishes.
4. **Jumping the clock by one day.** Jump to the next finish time, which may be a decimal like 4.33.
5. **Starting an activity whose predecessors are unfinished because its score is high.** Priority orders the *ready* list (step 2); logic admits activities to that list, scores only rank them.
6. **Forgetting the every-resource check on the second type.** An activity fitting Type 1 but not Type 2 is held — and the scan continues to lower priorities that fit both (worked example 2).

## Limits: a good greedy schedule is not a proven best one
<!-- bite: 063cd4f7-a330-4488-baef-560a3fe30a7d -->

- **Serial greedy can paint itself into a corner.** Starting whatever fits now can strand a later activity whose predecessors finish into a resource wall — [[planning-and-scheduling/33-brooks-algorithm-2|lesson 33]]'s task F is the extreme case. The priority rule is the defence, not a guarantee.
- **The clock only stops at finishes.** Between finishes nothing changes, so no decision made mid-interval could improve the schedule; that is exactly Brooks' serial assumption.
- **Scores are only as good as their rule.** Feed CAF priorities in ([[planning-and-scheduling/31-priority-rules-2|lesson 31]]) and Brooks inherits every choice made there, weights included.

## Check your understanding
<!-- bite: adb1b318-2296-450a-aa5f-766e085b03ad -->

Try each one before you open the answer.

1. <!-- q: exact id="5d8b2e6f" answer="5" -->
   One resource: 5 workers. P (3 days, 4 workers, priority 1st), Q (2 days, 3 workers, priority 2nd) and R (3 days, 1 worker, priority 3rd) all have no predecessors. With Brooks' algorithm, when does the project finish?

   <details><summary>Answer</summary>

   Day 5. At 0: P fits (4, free 1); Q needs 3, held; R needs 1, fits (free 0). At 3: P and R finish, free 5; Q starts, runs 3 to 5. Finish 5.

   </details>

2. <!-- q: mcq id="c13a7f40" -->
   At TNOW = 6, the top-priority ready activity needs more workers than are free, but the third one fits. What does the algorithm do?

   - [ ] Waits until the top one fits, starting nothing
   - [x] Holds the top one and starts the third one now
   - [ ] Starts the top one anyway
   - [ ] Moves the clock forward by one day

   <details><summary>Answer</summary>

   It goes down the list and starts anything that fits. The top one waits for the next release.

   </details>

3. <!-- q: exact id="9e04b5a3" answer="3" -->
   In a Brooks table, activity K has TEARL = 4 and TSCHED = 7. How many days of delay were caused by resources rather than logic?

   <details><summary>Answer</summary>

   3: TSCHED − TEARL.

   </details>

4. <!-- q: open id="2f6c8d1e" -->
   Why is Brooks' algorithm called serial?

   <details><summary>Answer</summary>

   Because it builds the schedule one decision point at a time, moving a clock forward from one activity finish to the next, and at each point it decides which ready activities start, in priority order.

   </details>

## Check your understanding: worked problems
<!-- bite: 6b1f574a-e931-458f-98ee-7ac2ecd3c27d -->

Work each one out on paper first, then type or draw your answer. Every question carries its own data.

1. <!-- q: exact id="cfd31c16" answer="7" -->
   One resource: 6 workers. P (4 days, 4 workers, priority 1st), Q (3 days, 3 workers, priority 2nd) and R (2 days, 2 workers, priority 3rd) all have no predecessors. With Brooks' algorithm, when does the project finish?

   <details><summary>Answer</summary>

   Day **7**. At $0$: P fits (free $2$), Q needs $3$ held, R needs $2$ fits (free $0$). R finishes at $2$ (free $2$, still short for Q); P finishes at $4$ (free $6$), so Q runs $4$ to $7$.

   </details>

2. <!-- q: sketch id="feae190b" -->
   Draw the Brooks schedule (5 workers; priorities A first, then B, then C) for: A (2 days, 4 workers, no predecessor), B (3 days, 3 workers, no predecessor), C (1 day, 2 workers, after A).

   <details><summary>Answer</summary>

   ![A Brooks sketch answer: A runs 0 to 2 with 3 of 5 workers free afterwards less than B needs, then B runs 2 to 5 and C runs 2 to 3 together within the 5-worker limit, against an unconstrained finish of 3](images/ps-brooks-sketch.svg)

   What to check:
   - A alone from $0$ to $2$ (B held: $3$ needed, $1$ free);
   - at TNOW $= 2$, B starts ($2$ to $5$) and C, now ready, also starts ($2$ to $3$) — $3 + 2 = 5$ workers, exactly the limit;
   - the finish at day $5$, against the unconstrained $3$ days.

   </details>

## Before moving on
<!-- bite: 95752b5b-06ed-4849-a1e6-38d5cedf1228 -->

You can run Brooks' algorithm on a small project and read the table columns. **Next:** [[planning-and-scheduling/33-brooks-algorithm-2|33 — Brooks' Algorithm 2: The 2019/20 Exam Question]].

## Related
<!-- bite: e9be5672-053c-4bee-839c-407daade7893 -->

- Previous: [[planning-and-scheduling/31-priority-rules-2|31 — Priority Rules 2]] — the scores this algorithm consumes.
- [[planning-and-scheduling/index|Planning and scheduling map]]

## About this lesson
<!-- bite: 0aeba522-3fd8-4569-b0c4-9c519bfcc483 -->

**Level:** Intermediate. **Covers:** Brooks' algorithm on one page, the table columns, and a four-activity example worked step by step, plus a two-resource run with a skip at time zero.

**Where it sits:** in part 7 (resources). Part 6 of 7 on resources; part 1 of 2 on Brooks' algorithm.

**Source:** the author's own SSG 513 study notes, section 7. The four-activity example is added for this lesson. The chart comes from `scripts/diagrams/planning_scheduling.py`, which runs the algorithm. Brought to standard on 2026-12-13: an everyday picture, a terms list, the small example labelled as worked example 1, a second asserted two-resource example with its bar chart, pitfalls extended from four to six, a limits section, and a worked-problems set including a sketch. Existing quiz ids are unchanged.
