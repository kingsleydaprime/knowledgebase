---
id: 793161ea-3306-4c49-8e3c-9525e67b067f
---

# MS Project

**MS Project is Microsoft's project scheduling software: you enter tasks, links, resources and a calendar, and it runs the passes, finds the critical path and tracks progress against a saved baseline.**

## Before you start
<!-- bite: 8ca0f320-a42a-4a1d-9d88-3521c77146da -->

You should have read [[planning-and-scheduling/36-the-master-schedule|36 — The Master Schedule]].

After this lesson you will be able to:

1. say what MS Project computes and what it leaves to the planner;
2. enter tasks, durations and links, and read back the finish and the critical path;
3. save a baseline, enter progress against it, and read the resulting slip;
4. spot resource overallocation in the schedule the tool produces.

## What MS Project is
<!-- bite: 7456246b-e436-4857-ad26-2460b0804ead -->

You have run every pass by hand for 34 lessons. What changes when software runs them — and what must you still supply yourself?

Everything in it is built on the objects this subject has taught: tasks with durations, links between them, resources assigned to tasks, a calendar of working days, and a saved **baseline** to track against.

Those concepts are the same in every version. Button names, menus and ribbon layouts differ between versions and editions, so map each concept to your own version's label when you sit at the machine, and follow your lab instructions for the clicks.

## Think of it like this
<!-- bite: ffe19542-2154-45f4-b8f7-af751303e108 -->

Think of a drawing office that owns a very fast adding machine. You hand the draughtsman the drawings — tasks and their order — and he hands back every measurement instantly: earliest dates, the longest chain, what slips if one piece moves. Insult the drawings, though, and the measurements are confidently wrong: he cannot tell that two rooms should connect, only where you drew the doors.

**Where the analogy stops working.** The adding machine never forgets, and it recalculates the *whole* network from one changed link. That is the gain over hand passes. The loss is the same as the gain: one wrong predecessor, faithfully computed over a thousand tasks, produces a thousand-task schedule that is wrong in exactly the same way.

## Terms used in MS Project
<!-- bite: 91f60b35-1d45-4ef8-b9e6-ee2b37a448eb -->

1. **Task**: This is one piece of work with a duration, entered in task order from the WBS ([[planning-and-scheduling/06-work-breakdown-structure|lesson 06]]). Summary tasks group detail tasks; the work sits in the detail tasks.
2. **Link (predecessor)**: This is the dependency entered between tasks, usually finish-to-start ([[planning-and-scheduling/12-precedence-relationships-1|lesson 12]]). The schedule is computed from links, not from row order.
3. **Baseline**: This is a saved copy of the plan's dates (and costs) at one moment, kept unchanged so later progress can be compared against it.
4. **Resource**: This is a worker or machine assigned to tasks with an amount per task, so loading and overallocation (more assigned than exists) become visible.
5. **Actuals (progress)**: This is what really happened entered against tasks — actual starts and finishes, remaining duration, or percent complete — compared by the tool with the baseline.
6. **Critical path flag**: This is the tool's marking of zero-float tasks ([[planning-and-scheduling/15-critical-path-method-2|lesson 15]]), recomputed whenever a link, duration or actual changes.

## Step 1 and 2: enter tasks, then link them
<!-- bite: d7408ebc-1048-4d00-832b-c05a98e0a852 -->

Enter the tasks in WBS order with their durations, then add the links. Two habits matter more than any button:

1. **Links carry the logic.** Tasks sitting one below another in the list do not run in sequence unless they are linked. An unlinked task starts at the project start, whatever its row says.
2. **Durations are working time, not dates.** Enter how long each task takes; the tool places it on the calendar. Editing a bar by dragging dates apart silently fights the links — edit durations and links, let dates follow.

## Worked example 1: the fence entered and scheduled
<!-- bite: 720a9f2f-4ebc-4c15-a376-2d48cc90100a -->

**Formula.** The same CPM passes as [[planning-and-scheduling/14-critical-path-method-1|lesson 14]] and [[planning-and-scheduling/15-critical-path-method-2|lesson 15]], run by the tool on the entered data.

**Knowns:** the fence tasks, durations and predecessors from [[planning-and-scheduling/08-network-diagrams-1|lesson 08]]: A Dig holes $3$; B Buy wood $2$ after A; C Buy gate $1$ after A; D Erect fence $3$ after B; E Buy paint $1$ after C; F Erect gate $1$ after D and E; G Paint fence $2$ after F; H Paint gate $1$ after G.

**Want:** the computed finish and critical path, read back from the tool $=$ ?

## Worked example 1 continued: read back, don't re-derive
<!-- bite: fb823da2-8fd9-4860-bd28-77426221513d -->

| Task | Duration | Linked after | Tool computes |
|---|---|---|---|
| A Dig holes | $3$ | — | Days $0$–$3$ |
| B Buy wood | $2$ | A | Days $3$–$5$ |
| C Buy gate | $1$ | A | Days $3$–$4$ |
| D Erect fence | $3$ | B | Days $5$–$8$ |
| E Buy paint | $1$ | C | Days $4$–$5$ |
| F Erect gate | $1$ | D, E | Days $8$–$9$ |
| G Paint fence | $2$ | F | Days $9$–$11$ |
| H Paint gate | $1$ | G | Days $11$–$\mathbf{12}$ |

Read back from the tool: finish day $\mathbf{12}$, critical path **A-B-D-F-G-H** — the hand results of [[planning-and-scheduling/14-critical-path-method-1|lesson 14]] and [[planning-and-scheduling/15-critical-path-method-2|lesson 15]], obtained without a single pass by hand. The value of the tool is not the answer (you already had it) but that the *next* change is also free, which worked example 3 uses.

## Worked example 2: resources entered, overallocation flagged
<!-- bite: 3e204c6d-9a6e-4b79-9d5c-58e0fe18b002 -->

**Formula.** Loading per day $=$ sum of assigned workers over running tasks; overallocation is any day the total exceeds the crew available.

**Knowns:** the example 1 schedule with [[planning-and-scheduling/27-resources-1|lesson 27]]'s worker numbers — A $3$, B $2$, C $2$, D $1$, E $2$, F $2$, G $2$, H $1$ — and a crew of $3$.

**Want:** the loading profile and the overallocated days $=$ ?

Assign those numbers and the tool builds the loading profile and flags overallocation wherever assigned workers exceed the crew that exists. With a crew of $3$, days $3$ to $5$ are overallocated: B and C together need $4$ workers on day $3$ to $4$, and B with E need $4$ on day $4$ to $5$.

The fixes are the ones this subject taught, now applied inside the tool: smooth C and E within their float ([[planning-and-scheduling/29-smoothing-and-levelling|lesson 29]]), or level by delaying work past float and accepting a later finish ([[planning-and-scheduling/32-brooks-algorithm-1|lesson 32]]–[[planning-and-scheduling/33-brooks-algorithm-2|lesson 33]]). The tool displays the clash and can suggest levelling; *which* move is right remains the planner's judgement.

## Worked example 3: save the baseline, then work slips
<!-- bite: 410657bf-0c78-4bbd-898b-312031e6cecc -->

**Formula.** Baseline $=$ the computed plan saved unchanged. Forecast after a slip $=$ recompute the linked chain with the actual start entered; variance $=$ forecast finish $-$ baseline finish.

**Knowns:** the example 1 schedule saved as baseline (finish day $12$). In execution, B's wood arrives a day late: B actually starts day $4$ instead of day $3$, still taking $2$ days. Every successor link is unchanged.

**Want:** the forecast finish and the baseline variance $=$ ?

## Seeing baseline against forecast
<!-- bite: de77bc1d-d289-4ce7-a99f-a299c9843972 -->

![The fence Gantt chart with baseline bars in pale blue and forecast bars after B slips one day: the chain B to H shifts one day later and the finish moves from day 12 to day 13](images/ps-msproject-gantt.svg)

Read the pairs: A, C and E sit exactly on their baseline bars; B, D, F, G and H each carry a forecast bar one day to the right of its pale baseline bar, and H's forecast ends at day $\mathbf{13}$ against the dashed baseline finish at day $\mathbf{12}$.

## Worked example 3 continued: the slipped chain
<!-- bite: 1ce9c5e0-840b-4920-9512-3cb9296db733 -->

| Task | Baseline | Actual / forecast |
|---|---|---|
| B Buy wood | Days $3$–$5$ | Starts day $4$, runs $4$–$6$ |
| D Erect fence | Days $5$–$8$ | Days $6$–$9$ |
| F Erect gate | Days $8$–$9$ | Days $9$–$10$ |
| G Paint fence | Days $9$–$11$ | Days $10$–$12$ |
| H Paint gate | Days $11$–$12$ | Days $12$–$\mathbf{13}$ |

Forecast finish day $\mathbf{13}$: a $\mathbf{+1}$ **day** variance against baseline, because B is critical — [[planning-and-scheduling/15-critical-path-method-2|lesson 15]]'s rule, now read off the tool instead of recomputed. E slips nothing: its chain (A-C-E) still finishes into F with float to spare, which the chart shows as C and E's forecast bars sitting on their baselines.

## Common pitfalls
<!-- bite: 7eed6ab9-e867-4722-80be-036d39d8d3fb -->

1. **Expecting row order to sequence the work.** Unlinked tasks all start together; only entered links create waits.
2. **Dragging bars instead of editing links and durations.** Dates are computed outputs; forcing them fights the network and hides broken logic.
3. **Tracking without a baseline.** Editing the plan in place erases the comparison; baseline first, then enter actuals against it.
4. **Entering percent complete and trusting it.** Percent complete is an estimate typed by a person; actual starts and finishes plus remaining duration track what really happened.
5. **Ignoring overallocation flags.** A schedule needing $4$ workers with a crew of $3$ is the [[planning-and-scheduling/27-resources-1|lesson 27]] impossibility, however neatly the Gantt chart draws it.
6. **Following another version's clicks.** Menus and labels differ by version; transfer the concepts (tasks, links, baseline, actuals), not somebody else's screenshots.

## Limits: what the software will not do for you
<!-- bite: eeefc9f5-94ae-4beb-93c3-d98018e15fb2 -->

- **It computes logic, it does not supply it.** Wrong predecessors, guessed durations and missing tasks pass through the passes untouched — [[planning-and-scheduling/06-work-breakdown-structure|lesson 06]] to [[planning-and-scheduling/15-critical-path-method-2|lesson 15]] remain the planner's job.
- **Features and labels vary by version.** Manual versus automatic scheduling, field names and levelling controls differ between editions; this lesson's workflow is stated in version-neutral concepts for that reason.
- **A baseline is a photograph, not a freeze.** Re-saving over it destroys the variance history earned value ([[planning-and-scheduling/39-earned-value|lesson 39]]) depends on. Save a new baseline only as a deliberate, recorded decision.

## Check your understanding
<!-- bite: f69b275d-5bcc-4567-9f6e-f2bfcb14b1c3 -->

Try each one before you open the answer.

1. <!-- q: mcq id="76c378e8" -->
   What does saving a baseline in MS Project do?
   - [ ] Locks all task durations so they can never change
   - [x] Stores a copy of the plan's dates so later progress can be compared against them
   - [ ] Starts the project clock

   <details><summary>Answer</summary>

   It photographs the current computed plan. Actual progress is then compared with that photograph; the working plan itself keeps moving.

   </details>

2. <!-- q: mcq id="857c09c1" -->
   Two tasks are listed one below the other with no link between them. When does the second task start?
   - [ ] Immediately after the first finishes, because of the row order
   - [x] At the project start, like any other unlinked task
   - [ ] Never, until a link is added

   <details><summary>Answer</summary>

   Row order means nothing to the scheduler. Only entered links create waits; unlinked tasks start at the beginning.

   </details>

3. <!-- q: exact id="cd4ebcdc" answer="9" -->
   A project is entered as: A 3 days (no predecessor), B 2 days (after A), C 4 days (after B). What finish does the tool compute, in days from the start?

   <details><summary>Answer</summary>

   **9**: the single chain runs $3 + 2 + 4 = 9$ days, so the finish is day $9$.

   </details>

4. <!-- q: open id="b756ea57" -->
   Why must a baseline be saved before progress is entered, rather than edited as the work proceeds?
   <details><summary>Answer</summary>

   Without the saved plan there is nothing to compare actuals against: editing durations and dates in place rewrites history, the slip becomes invisible, and earned value ([[planning-and-scheduling/39-earned-value|lesson 39]]) loses its planned values. The baseline freezes the promise so variance can be measured.

   </details>

## Check your understanding: worked problems
<!-- bite: 16a6c6e5-7263-4129-9592-ee3a61cee0eb -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="f973460a" answer="7" -->
   Tasks are entered as: A 2 days (no predecessor), B 3 days (after A), C 1 day (after A), D 2 days (after B and C). What finish does the tool compute, in days from the start?

   <details><summary>Answer</summary>

   **7 days**: B finishes at $2 + 3 = 5$, C at $2 + 1 = 3$, so D starts at $\max(5, 3) = 5$ and finishes at $7$.

   </details>

2. <!-- q: exact id="6671fa7d" answer="8" -->
   A chain A (2 days) to B (3 days) to C (2 days) is baselined to finish at day 7. B is then entered as actually starting one day late, still taking 3 days. What forecast finish does the tool now show, in days from the start?

   <details><summary>Answer</summary>

   **8**: B is critical, so its one-day slip propagates: the chain finishes at $2 + 1 + 3 + 2 = 8$, a $+1$ day variance against the baseline.

   </details>

## Before moving on
<!-- bite: 9b332e5f-93e7-4c06-aa7b-743ffb9738e5 -->

You can enter a network, read back its finish and critical path, save a baseline, and read a slip off the comparison. **Next:** [[planning-and-scheduling/38-the-pmt-tool|38 — The PMT Tool]], the same workflow in the tool your SSG 521 course teaches.

## Related
<!-- bite: 1167b197-c4f9-4351-8687-bb95a39594e4 -->

- Previous: [[planning-and-scheduling/36-the-master-schedule|36 — The Master Schedule]] — the timetable this software maintains.
- [[planning-and-scheduling/index|Planning and scheduling map]]

## About this lesson
<!-- bite: 07d08c38-0b1f-48ff-9b82-bd0dee408efd -->

**Level:** Intermediate. **Covers:** MS Project as a planning tool in version-neutral concepts — enter tasks and links, read the computed schedule, assign resources and face overallocation, save a baseline, and track against it — traced on the fence project.

**Where it sits:** in part 8 (other planning tools).

**Source:** planned from the SSG 521 course outline in the [[old-unilag-systems-engineering/index|Old UNILAG Systems Engineering]] course guide; the stub's brief was *building, scheduling and tracking a project in Microsoft Project*. Written 2026-12-13 from that brief: the workflow is stated in concepts shared across versions, with no version-specific menu steps or prices invented, and every number (the fence finish, critical path, loading peak and one-day slip) is asserted in `scripts/diagrams/planning_scheduling.py`.
