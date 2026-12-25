---
id: 5b8a7b2f-dfa3-4456-b9e1-b1b198178453
---

# The PMT Tool

**PMT is the project management tool taught in SSG 521: a planning workspace holding the task list, the links, the resource assignments, the computed schedule, a saved baseline and the actual progress.**

## Before you start
<!-- bite: b4ed8f00-515e-4083-b183-7df69a9dce1b -->

You should have read [[planning-and-scheduling/37-ms-project|37 — MS Project]], whose workflow this lesson mirrors in the PMT tool's own terms.

After this lesson you will be able to:

1. describe what a project management tool of this kind stores: tasks, links, durations, resources and a baseline;
2. run the taught workflow: enter, link, schedule, baseline, track;
3. read a computed finish and critical path back from the tool;
4. recognise overallocation and a baseline slip in its reports.

## What the PMT tool is
<!-- bite: ecbef1b6-fb5c-4b99-aa3c-45d677ef44c0 -->

Your SSG 521 course teaches a project management tool called PMT. Whatever its exact screens, what planning work does it do for you — and in what order?

Everything it holds is something this subject has already built by hand.

Your own version's manual governs the exact clicks. What transfers between versions, and what the exam tests, is the sequence below and the reading of its outputs: enter the work, link it, let the tool schedule it, freeze a baseline, then track reality against that baseline.

## Seeing the workflow in one line
<!-- bite: f2e234f8-02f8-4a8d-94a0-56ade42d1261 -->

![A six-stage planning workflow flowchart: enter tasks and durations, link predecessors, read the schedule and critical path, save the baseline, enter actual progress, and compare against the baseline](images/ps-pmt-workflow.svg)

Every stage feeds the next, and the last stage loops back: a comparison against baseline that shows a slip sends the planner back to the links and durations, not to the baseline itself.

## Think of it like this
<!-- bite: 72173f18-f0a6-4207-b589-ecd1223e207b -->

Think of a shared notebook for a building job. First you list every job and how long each takes. Then you draw arrows showing what must happen before what. From those two pages, anyone opening the notebook can work out the earliest finish and which jobs cannot slip. You photocopy that page — the baseline — before work starts. As days pass, you tick off what really happened and compare it with the photocopy: where reality has drifted, the notebook shows the drift.

**Where the analogy stops working.** A notebook does not recalculate when you change one arrow; the tool does, instantly and over the whole network. That power is also the trap: mislink two tasks in the notebook and a human spots the nonsense, while the tool schedules the nonsense neatly across five hundred tasks.

## Terms used in the PMT workflow
<!-- bite: bd6b0ad2-d753-4ad3-8d7d-7c4ff214c9ba -->

1. **Task list**: This is the entered work breakdown — tasks with durations, in WBS order ([[planning-and-scheduling/06-work-breakdown-structure|lesson 06]]). The tool schedules from this list plus its links.
2. **Link**: This is a dependency between tasks, usually finish-to-start ([[planning-and-scheduling/12-precedence-relationships-1|lesson 12]]). Links, not list order, create waits.
3. **Schedule (computed dates)**: This is the tool's output: start and finish for every task, the project finish, and the critical path, all derived from durations and links.
4. **Baseline**: This is the saved plan — dates and costs as scheduled at save time — kept unchanged for later comparison.
5. **Tracking**: This is entering actual starts, finishes and remaining work, then comparing the new forecast with the baseline.

## The workflow, stage by stage
<!-- bite: 21245a92-c043-43ff-8b36-a24cf85d8dfd -->

1. **Enter tasks and durations** from the WBS. Durations are amounts of working time, as in [[planning-and-scheduling/37-ms-project|lesson 37]].
2. **Link predecessors.** Finish-to-start unless the question gives another relationship ([[planning-and-scheduling/12-precedence-relationships-1|lesson 12]]). Check the first task has none and the last is linked from its real predecessors.
3. **Read the schedule.** The tool returns each task's dates, the project finish and the critical path. If the finish surprises you, the cause is in the data (a missing link, a wrong duration), never mere tool behaviour.
4. **Assign resources.** Workers or machines per task, as in [[planning-and-scheduling/27-resources-1|lesson 27]]; watch for overallocation flags where demand exceeds supply.
5. **Save the baseline** once the plan is approved. From here the plan is frozen for comparison purposes.
6. **Track actual progress.** Enter what happened; read the new forecast and the variance against baseline. Earned value (next lesson) is the money version of this comparison.

## Worked example 1: a school garden, entered and scheduled
<!-- bite: eda1016e-4fd4-46d3-a7ea-62b1ac0a6ab8 -->

**Formula.** The tool's computed dates are the CPM forward pass of [[planning-and-scheduling/14-critical-path-method-1|lesson 14]]–[[planning-and-scheduling/15-critical-path-method-2|lesson 15]] on the entered links.

**Knowns:** A Clear site, $2$ days, no predecessor. B Dig beds, $3$ days, after A. C Buy plants, $1$ day, after A. D Plant beds, $2$ days, after B and C. E Water beds, $1$ day, after D.

**Want:** the computed finish, each task's dates, and the critical path $=$ ?

## Worked example 1 continued: the computed dates
<!-- bite: ce5e6061-6c58-4cf1-9f38-02e582ed451f -->

| Task | Duration | After | Computed run |
|---|---|---|---|
| A Clear site | $2$ | — | Days $0$–$2$ |
| B Dig beds | $3$ | A | Days $2$–$5$ |
| C Buy plants | $1$ | A | Days $2$–$3$ |
| D Plant beds | $2$ | B, C | Days $5$–$7$ |
| E Water beds | $1$ | D | Days $7$–$\mathbf{8}$ |

Read back: finish day $\mathbf{8}$, critical path **A-B-D-E**. C's plant-buying finishes day $3$ and waits two days for the digging — float the chart shows but the task list alone would not.

## Worked example 2: baseline saved, digging slips a day
<!-- bite: 92b282b2-8f6a-41a9-b023-b0b970ab5b3d -->

**Formula.** Forecast $=$ recomputed linked chain with the actual duration entered; variance $=$ forecast finish $-$ baseline finish.

**Knowns:** worked example 1 baselined at day $8$. In execution B actually takes $4$ days instead of $3$; all links unchanged.

**Want:** the new forecast finish and the variance $=$ ?

| Task | Baseline | Forecast after the slip |
|---|---|---|
| B Dig beds | Days $2$–$5$ | Days $2$–$6$ |
| D Plant beds | Days $5$–$7$ | Days $6$–$8$ |
| E Water beds | Days $7$–$8$ | Days $8$–$\mathbf{9}$ |

Forecast day $\mathbf{9}$: a $\mathbf{+1}$ **day** variance, because B is critical — the same [[planning-and-scheduling/15-critical-path-method-2|lesson 15]] rule the tool now applies itself. C is untouched: buying plants still finishes day $3$, its float shrinking from $2$ days to $1$ against D's later start.

## Worked example 3: two workers are not enough on day 2
<!-- bite: 675ea056-1f43-4524-af5e-5a72569f248f -->

**Formula.** Loading per day $=$ sum of assigned workers over running tasks; overallocation is any day the total exceeds the crew.

**Knowns:** worked example 1's computed dates, with workers assigned: A $2$, B $2$, C $1$, D $2$, E $1$. The team has $2$ workers.

**Want:** the daily loading, and where the team is overallocated $=$ ?

## Worked example 3 continued: the overloaded day
<!-- bite: 279ddab1-69ff-4192-a363-f715e7e9146a -->

| Days | Running | Workers needed |
|---|---|---|
| $0$–$2$ | A | $2$ |
| $2$–$3$ | B + C | $2 + 1 = \mathbf{3}$ |
| $3$–$5$ | B | $2$ |
| $5$–$7$ | D | $2$ |
| $7$–$8$ | E | $1$ |

Day $2$ to $3$ is overallocated by one worker. The tool's fixes are this subject's fixes: smooth C later within its float (it has until day $5$ before D needs it), or level by delaying B and accepting the later finish of worked example 2's kind. The tool flags the day; the planner chooses the trade.

## Common pitfalls
<!-- bite: 5e1a41de-2023-45d5-9c95-ce3f43dd2a41 -->

1. **Treating list order as sequence.** Only links create waits; unlinked tasks all start at the beginning.
2. **Saving the baseline after progress has started.** A baseline saved late photographs a plan nobody approved, and every variance after it is meaningless.
3. **Editing the baseline to hide a slip.** Overwriting the saved plan erases the drift tracking exists to show.
4. **Guessing at surprising finishes.** A wrong finish always traces to entered data — a missing link, a mistyped duration — never to tool caprice.
5. **Ignoring overallocation in a green-looking Gantt chart.** The bars can look tidy while day $2$ needs three workers from a crew of two.
6. **Memorising screens instead of workflow.** Versions differ; the enters–links–schedule–baseline–track sequence, and reading its outputs, is what transfers and what is examined.

## Limits: a tool schedules what it is told
<!-- bite: f5d994d9-309f-4eaa-ac7c-8e837a3a4abf -->

- **No logic is checked for sense.** The tool cannot know that planting before digging is nonsense; it will schedule it beautifully.
- **This lesson omits version specifics on purpose.** The SSG 521 outline names the tool without fixing screens here, so clicks, prices and version features are your lab manual's business — the planning objects and their order are the transferable content.
- **Tracking quality bounds tracking truth.** Actuals entered late or generously (percent complete by eye) produce variances that measure the bookkeeping, not the work. Earned value in the next lesson is only as honest as these entries.

## Check your understanding
<!-- bite: 001e5f08-bc75-45ec-b109-44c3f6323cae -->

Try each one before you open the answer.

1. <!-- q: mcq id="4b133fff" -->
   In the PMT workflow, what must happen before progress is tracked against a plan?
   - [ ] The plan must be printed
   - [x] A baseline of the scheduled plan must be saved
   - [ ] The project must be finished

   <details><summary>Answer</summary>

   The baseline freezes the scheduled dates for comparison. Tracking then measures actuals against that frozen copy.

   </details>

2. <!-- q: mcq id="8cbe2fe1" -->
   Tasks are entered in a list, one below another, with no links added yet. How does the tool schedule them?
   - [ ] Each after the one above it, in list order
   - [x] All starting at the project start, since nothing links them
   - [ ] It refuses to schedule unlinked tasks

   <details><summary>Answer</summary>

   List order carries no logic. Only entered predecessor links make a task wait for another.

   </details>

3. <!-- q: exact id="c7b0a288" answer="8" -->
   A project is entered as: A 2 days (no predecessor), B 3 days (after A), C 1 day (after A), D 2 days (after B and C), E 1 day (after D). What finish does the tool compute, in days from the start?

   <details><summary>Answer</summary>

   **8**: B runs $2$–$5$, C runs $2$–$3$, so D starts at $\max(5, 3) = 5$ and the chain finishes at $5 + 2 + 1 = 8$.

   </details>

4. <!-- q: open id="c262a818" -->
   The tool shows a finish two days earlier than your hand calculation of the same network. What do you check first?
   <details><summary>Answer</summary>

   The entered data, in order: missing or wrong links (an unlinked task starts at $0$ and shortens everything downstream of the error), mistyped durations, then wrong predecessors. The tool computes faithfully from what was entered; a surprise finish is a data discrepancy until proven otherwise.

   </details>

## Check your understanding: worked problems
<!-- bite: cb58541a-ad11-4837-aec4-bbf988c51181 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="b7bd7f3b" answer="6" -->
   Tasks are entered as: A 1 day (no predecessor), B 2 days (after A), C 3 days (after B). What finish does the tool compute, in days from the start?

   <details><summary>Answer</summary>

   **6**: the single chain runs $1 + 2 + 3 = 6$ days.

   </details>

2. <!-- q: exact id="40f7fc13" answer="3" -->
   At their computed dates, P (2 workers) runs days 0 to 4, Q (1 worker) runs days 2 to 5, and R (2 workers) runs days 5 to 7. What is the peak number of workers needed on any day?

   <details><summary>Answer</summary>

   **3**: days $2$ to $4$ carry P and Q together, $2 + 1 = 3$ workers. No other day reaches $3$.

   </details>

## Before moving on
<!-- bite: 7439b8fa-baed-4ac5-9ab9-97acb30bb6b9 -->

You can run the workflow — enter, link, schedule, baseline, track — and read a finish, a critical path, an overallocation day and a baseline slip back out of it. **Next:** [[planning-and-scheduling/39-earned-value|39 — Earned Value]], which measures that drift in money instead of days.

## Related
<!-- bite: bc950b47-d4d7-4f26-935b-03e657ef9f9b -->

- Previous: [[planning-and-scheduling/37-ms-project|37 — MS Project]] — the same workflow in Microsoft's tool.
- [[planning-and-scheduling/index|Planning and scheduling map]]

## About this lesson
<!-- bite: 8ec04054-4095-497a-b59c-3b233ea59597 -->

**Level:** Intermediate. **Covers:** the PMT tool taught in SSG 521 as a planning workflow — task list, links, computed schedule, resources, baseline and tracking — traced on a school-garden mini-project.

**Where it sits:** in part 8 (other planning tools).

**Source:** planned from the SSG 521 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide; the stub's brief was *the project management tool taught in SSG 521*. Written 2026-12-13 from that brief: the course guide's own review notes that the outline does not specify the tool further, so this lesson teaches the shared workflow in version-neutral terms and invents no screens, clicks or prices; every number in the traced project is asserted in `scripts/diagrams/planning_scheduling.py`.
