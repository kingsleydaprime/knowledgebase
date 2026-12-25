---
id: ffb04373-27e7-4f4b-b5f5-3c14a6502a05
---

# The Master Schedule

**The master schedule is the one agreed timetable for the whole project, bringing the WBS, network, times and resource plans together into the plan everyone works from.**

## Before you start
<!-- bite: c441ddc2-94fa-40d7-9ace-64df67260cb9 -->

You should have read [[planning-and-scheduling/35-bar-charts-line-of-balance-and-time-location-charts|35 — Bar Charts, Line of Balance and Time-Location Charts]].

After this lesson you will be able to:

1. list the steps to prepare a project schedule;
2. name the schedules derived from the master schedule and say what each is for;
3. explain why a schedule must be revised regularly, and what scheduling software does.

## What the master schedule is
<!-- bite: 7bb70bd9-c461-42f9-bfb7-5d5bce938c98 -->

A WBS, a network, a bar chart, a worker histogram — which one document do they all answer to, and what happens when it changes?

Look at everything you've built for the fence: a WBS, a network, times from CPM or PERT, a crash plan, a smoothed worker profile and a bar chart. Each is a piece. The **master schedule** is where they come together into one agreed timetable for the whole project, the one everyone works from.

On a big job with several sub-projects (the fence, a gatehouse and a driveway, say), each sub-project has its own detailed schedule, and the master schedule sits above them, showing the main activities and milestones of all of them on one page.

## Think of it like this
<!-- bite: d4d245bb-0050-41c6-8f44-051a7f6736b8 -->

Think of an orchestra conductor's score. Every instrument has its own part — strings, brass, percussion — all printed from the one master score, all starting and stopping together. If the conductor changes the tempo, every part changes with it; a parts-player who quietly plays the old tempo is not being independent, just wrong.

The master schedule is that score: the one agreed timetable from which the construction, material, labour, equipment, financial and invoice schedules are all read off, and to which every revision propagates.

**Where the analogy stops working.** Musicians cannot renegotiate the tempo mid-piece, but a project can revise its master schedule when reality drifts — the wood arrives late, the painter is fast. The score is authoritative, not frozen; [[planning-and-scheduling/37-ms-project|lesson 37]]'s tools exist largely to keep all the parts in step when it changes.

## Terms used in the master schedule
<!-- bite: a04cd4b3-8010-4409-8aee-80766af835a7 -->

1. **Master schedule**: This is the project's main timetable, tying sub-projects and milestones together on one page. Everything else is derived from it.
2. **Derived schedule**: This is a department's view of the same timetable — material when things arrive, labour how many workers, finance when cash is spent.
3. **Milestone**: This is a significant point in the timetable, such as handover, often where invoicing happens.
4. **Revision**: This is updating the schedule to match actual progress. A schedule that is never revised stops describing reality and stops being trusted.

## Worked example 1: preparing the fence master schedule in seven steps
<!-- bite: 563c7916-25bf-41b4-959d-acdc41f0bc66 -->

**The rule in words.** Follow the seven steps in order; each step's output is the next step's input, and the subject itself follows this order.

**Knowns:** the fence and gate, with its scope, WBS, CPM network (12 days), crash-free plan and smoothed labour profile already built in earlier lessons.

**Want:** the seven steps traced on the fence, ending in one agreed timetable $=$ ?

## The steps to prepare it
<!-- bite: fafd2739-96dc-44d0-a72a-a6d33e791630 -->

In order:

1. **Study the scope.** Know exactly what is to be delivered ([[planning-and-scheduling/03-the-triple-constraint|lesson 03]] to [[planning-and-scheduling/07-rolling-wave-planning-and-reserves|lesson 07]]).
2. **Decide the method.** How will the work be done: by hand or with a hired digger?
3. **Break the scope into work packages and activities.** The WBS ([[planning-and-scheduling/06-work-breakdown-structure|lesson 06]]).
4. **Build the CPM or PERT network.** Logic, durations and the critical path (parts 3 to 5).
5. **Derive a week-by-week or month-by-month schedule** from the network, usually as a bar chart.
6. **Add a master schedule** if there are sub-projects, tying them together.
7. **Revise it regularly**, because real progress always differs from the plan.

Notice how the steps line up with this subject. That's not an accident: the subject follows the order a planner actually works in.

## The schedules that come out of it
<!-- bite: ec4bdafd-934a-46bf-a777-99be52c1d5c7 -->

Once the master schedule fixes when each activity happens, other teams can plan from it:

1. **Construction schedule**: This is when each piece of physical work happens, for the site team.
2. **Material schedule**: This is when each material must arrive on site. The wood must be there by day 3, the paint by day 4.
3. **Labour schedule**: This is how many workers of each trade are needed in each period: the loading histogram of [[planning-and-scheduling/27-resources-1|lesson 27]], made official.
4. **Equipment schedule**: This is when each machine is needed, so it can be hired for exactly those days.
5. **Financial schedule**: This is when money will be spent, so the owner knows how much cash is needed each month.
6. **Invoice schedule**: This is when the contractor will bill the client, usually at milestones.

Each one is the same timetable seen by a different department. Change the master schedule, and all six change with it.

## Seeing the derived schedules
<!-- bite: 41cd4009-c57f-4075-aa6f-dc636215d9b0 -->

![The master schedule at the top with six derived schedules below it: construction, material, labour, equipment, financial and invoice, each the same timetable seen by one department](images/ps-master-schedule.svg)

One score, six parts. The next example reads the fence's six parts off its master schedule; the one after shows all six moving when the master moves.

## Worked example 2: the fence's six derived schedules
<!-- bite: a6cd522b-9c66-46b5-aa13-178744ce9530 -->

**The rule in words.** Read each department's question off the same activity dates: when is it built, when must things arrive, how many hands, which machines, when is money spent and billed.

**Knowns:** the fence master schedule: A days $0$–$3$, B $3$–$5$, C $3$–$4$, D $5$–$8$, E $4$–$5$, F $8$–$9$, G $9$–$11$, H $11$–$12$, finishing day $12$.

**Want:** each derived schedule's fence entry $=$ ?

| Derived schedule | Fence entry read off the master |
|---|---|
| Construction | Dig $0$–$3$; erect fence $5$–$8$; erect gate $8$–$9$; paint to day $12$ |
| Material | Wood needed by day $3$ (B starts); gate by $3$ (C); paint by $4$ (E) |
| Labour | Loading histogram of [[planning-and-scheduling/27-resources-1\|lesson 27]], smoothed: peak $3$ workers ([[planning-and-scheduling/29-smoothing-and-levelling\|lesson 29]]) |
| Equipment | Hired digger for A, days $0$–$3$ only — hired for exactly those days |
| Financial | Spend spread across days $0$–$12$ as activities run; nothing left after handover |
| Invoice | Billed at handover, day $12$ (the milestone) |

## Why revision never stops
<!-- bite: 8dcb98ec-4656-4347-ab2c-19e1048df63a -->

Step 7 matters more than it looks. The plan is a prediction, and predictions drift. The wood arrives a day late; the painter is faster than expected. If the schedule isn't updated, it stops describing reality, and people stop trusting it. A schedule nobody trusts is worse than none.

This is the Monitoring and Controlling process group from [[planning-and-scheduling/04-pmbok-1|lesson 04]] at work. Measuring how far reality has drifted from the plan, in both time and money, is what earned value does, in [[planning-and-scheduling/39-earned-value|lesson 39]].

## Worked example 3: one late delivery, six revised schedules
<!-- bite: 345cf40e-9958-404b-a3be-f8660b6f9796 -->

**The rule in words.** Revise the master first — the finish moves by the delay on the critical chain — then every derived schedule inherits the new dates. Nothing downstream is edited independently.

**Knowns:** the wood for B arrives a day late, so B starts day $4$ instead of day $3$ and runs $4$–$6$. B is critical ([[planning-and-scheduling/15-critical-path-method-2|lesson 15]]), so D, F, G and H each slip one day with it.

**Want:** the revised finish and the derived schedules' changes $=$ ?

## Worked example 3 continued: the revision ripples out
<!-- bite: 38af7e97-cde7-4763-8ff2-7dda27c3fd23 -->

| Schedule | Before | After revision |
|---|---|---|
| Master | Finish day $12$ | Finish day $\mathbf{13}$ ($4 + 2 + 3 + 1 + 2 + 1$ along A-B-D-F-G-H) |
| Construction | D $5$–$8$, F $8$–$9$, paint to $12$ | D $6$–$9$, F $9$–$10$, paint to $13$ |
| Material | Wood by day $3$ | Wood now needed day $4$ — the late delivery has landed |
| Labour | Smoothed peak $3$ | Same shape, shifted a day along the critical chain |
| Equipment | Digger days $0$–$3$, untouched | Unchanged — A was not delayed |
| Financial / Invoice | Spend to day $12$; invoice day $12$ | Spend and invoice both move to day $13$ |

One delivery, one master revision, six updated parts — and the equipment schedule correctly *not* changing, because revision follows the logic, not the calendar alone.

## Scheduling software
<!-- bite: a420869f-71ea-4479-807e-f14dae5cdff5 -->

The best-known software is **MS Project** and **Primavera**. They:

1. run the CPM forward and backward passes, however big the network;
2. draw Gantt charts and network diagrams from the same data;
3. let you assign resources to activities, see the loading, and level it;
4. compare actual progress against a saved baseline.

They do the arithmetic, not the thinking. The planner still has to get the logic, the durations and the resource needs right, which is everything this subject has been about.

## Common pitfalls
<!-- bite: 3e5524f2-2c73-40e4-b2ec-b39c7717bb38 -->

1. **Treating the schedule as fixed once approved.** It must be revised as the project runs.
2. **Thinking the derived schedules are separate plans.** They are views of the master schedule and must stay in step with it.
3. **Expecting software to fix bad logic.** Wrong dependencies give a wrong schedule, however neatly drawn.
4. **Editing a derived schedule directly.** Material and labour schedules are read off the master; editing one part alone desynchronises it from the other five (worked example 3).
5. **Revising only the dates that changed.** A critical slip moves successors, labour, spend and invoicing downstream — the whole chain, recomputed, not patched.
6. **Confusing the baseline with the current plan.** Software keeps the saved baseline for comparison ([[planning-and-scheduling/37-ms-project|lesson 37]]–[[planning-and-scheduling/38-the-pmt-tool|lesson 38]]); overwriting it at every revision destroys the variance earned value needs.

## Limits: one timetable, honestly maintained
<!-- bite: b5b8c8b7-73ee-478b-b399-108ca0ba12e3 -->

- **The master schedule is only as current as its last revision.** Derived schedules inherit its errors instantly; a stale master desynchronises six departments at once, which is why step 7 never ends.
- **Sub-project detail lives below it.** The master shows main activities and milestones; each sub-project keeps its own detailed schedule underneath, and the two must be reconciled at every revision.
- **Software computes, planners decide.** MS Project and Primavera (next two lessons) run both passes and draw every view, but logic, durations and resource needs remain the planner's responsibility.

## Check your understanding
<!-- bite: 5417263d-f971-493a-99cf-d6393b9ab2b4 -->

Try each one before you open the answer.

1. <!-- q: mcq id="5e3b8d20" -->
   Which derived schedule tells the owner how much cash they need each month?

   - [ ] Material schedule
   - [ ] Labour schedule
   - [x] Financial schedule
   - [ ] Construction schedule

   <details><summary>Answer</summary>

   The financial schedule shows when money will be spent.

   </details>

2. <!-- q: mcq id="a1c7f964" -->
   A crane is hired by the day. Which derived schedule should the hire be based on?

   - [ ] Invoice schedule
   - [x] Equipment schedule
   - [ ] Material schedule
   - [ ] Financial schedule

   <details><summary>Answer</summary>

   The equipment schedule says when each machine is needed.

   </details>

3. <!-- q: gap id="0f8e2b5d" answers="MS Project|Microsoft Project|Primavera;Primavera|MS Project|Microsoft Project" -->
   Two well-known scheduling programs are ___ and ___.

   <details><summary>Answer</summary>

   MS Project and Primavera (in either order).

   </details>

4. <!-- q: open id="c96d1a37" -->
   List the steps to prepare a project schedule, and explain why the last step never really ends.

   <details><summary>Answer</summary>

   Study the scope; decide the method; break the scope into work packages and activities; build the CPM or PERT network; derive a week-by-week or month-by-month schedule; add a master schedule if there are sub-projects; revise regularly. Revision continues for the whole project because actual progress always differs from the plan, and an out-of-date schedule stops being trusted or useful.

   </details>

## Check your understanding: worked problems
<!-- bite: 70a2c563-1d94-4562-9cf9-8b54ed5031f1 -->

Work each one out on paper first, then type your answer.

1. <!-- q: exact id="9fc9a289" answer="4" -->
   On the fence network, E (Buy paint) starts at its earliest on day 4. By which day must the paint be on site, according to the material schedule?

   <details><summary>Answer</summary>

   **Day 4**: E's earliest start is day $4$ (C, Buy gate, runs $3$ to $4$), so the material schedule calls the paint in by day $4$.

   </details>

2. <!-- q: mcq id="a093b4d5" -->
   The timber for a critical activity arrives one day late. What is the correct way to revise the schedules?
   - [ ] Move only the construction schedule, leaving the others as printed
   - [x] Revise the master schedule first, then regenerate every derived schedule from it
   - [ ] Shorten a later activity to hide the delay and keep the original finish

   <details><summary>Answer</summary>

   Revise the master, then re-derive all six parts — labour, equipment, finance and invoicing move with it (worked example 3). Editing one part alone desynchronises the set.

   </details>

## Before moving on
<!-- bite: e22ec362-0068-4ed5-bc9b-372f6f417ece -->

You can prepare a schedule, name the derived schedules and explain why it must be revised. **Next:** [[planning-and-scheduling/37-ms-project|37 — MS Project]], which puts this whole timetable into scheduling software — tasks, links, baseline and tracking.

## Related
<!-- bite: 6ace2e82-8d27-416c-9f75-54c47688d38f -->

- Previous: [[planning-and-scheduling/35-bar-charts-line-of-balance-and-time-location-charts|35 — Bar Charts, Line of Balance and Time-Location Charts]] — the views drawn from this timetable.
- [[planning-and-scheduling/index|Planning and scheduling map]]

## About this lesson
<!-- bite: 21dcb3fc-02d9-489e-8679-487a6088698b -->

**Level:** Beginner to intermediate. **Covers:** the master schedule, the steps to prepare it, the six derived schedules, revision, and scheduling software, through three traced examples (preparing it, deriving the fence's six parts, and revising all six after one late delivery).

**Where it sits:** in part 8 (other planning tools).

**Source:** the author's own SSG 513 study notes, section 8. Brought to standard on 2026-12-13: an everyday picture, a terms list, a derived-schedules diagram, pitfalls extended from three to six, a limits section, a worked-problems set, and the Next hand-off corrected to [[planning-and-scheduling/37-ms-project|lesson 37]] now that the tool lessons are written. Existing quiz ids are unchanged.
