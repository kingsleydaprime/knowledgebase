---
id: b2515076-48bb-4c0f-b08b-9accf7dd5b28
---

# Bar Charts, Line of Balance and Time-Location Charts

**Bar charts, line-of-balance charts and time-location charts are schedule pictures with time along one axis, so anyone can see what should be happening on a given day.**

## Before you start
<!-- bite: a9861c82-42ad-4722-88ce-94aeb3c3d8a2 -->

You should have read [[planning-and-scheduling/15-critical-path-method-2|15 — Critical Path Method 2]].

After this lesson you will be able to:

1. draw a project as a bar (Gantt) chart, with float shown;
2. explain what a line-of-balance chart shows and when to use it;
3. explain what a time-location chart shows and when to use it.

## What these charts are for
<!-- bite: 280bc015-7c9f-4472-b2d0-3fa3c75fa437 -->

"What's happening on Thursday?" — the network hides the calendar. Which chart answers the foreman, and which answers the estate manager?

A network diagram is good for logic: who waits for whom. It is bad at answering "what's happening on Thursday?" You have to run the passes in your head. The site foreman wants a picture with time running across, so they can see at a glance what should be going on today.

All three charts here put time on one axis. They differ in what goes on the other.

## Think of it like this
<!-- bite: 94943e72-8bbc-4fe3-9503-88fbd60fbba8 -->

Think of three planning walls in a site office. The first is a calendar wall-planner: each job is a coloured strip pinned across its days, so anyone can see what is on today. The second is a production board for identical houses: one sloping line per trade climbing as houses are completed, so a trade that falls behind visibly flattens against the others. The third is a road map unrolled with time running up it: each crew is a diagonal dash moving along the road, and if two dashes cross, two crews would collide in the same place.

**Where the analogy stops working.** A wall-planner shows strips, not reasons: it cannot tell you that F waits for E, only that F's strip starts on day $8$. The bar chart is drawn *from* the network ([[planning-and-scheduling/08-network-diagrams-1|lesson 08]]) precisely because the network carries the logic the planner is missing.

## Terms used in schedule charts
<!-- bite: bfda84ed-f653-419c-8c04-21f4c1d509c0 -->

1. **Bar chart (Gantt chart)**: This is activities listed down one axis and drawn as horizontal bars over time, each bar from its start to its finish. A thin line after a bar shows its float.
2. **Line of balance**: This is a chart for repetitive units plotting units completed against time, one line per trade. A line's slope is that trade's rate.
3. **Buffer**: This is the gap between two trades' lines on a line-of-balance chart — how many finished units separate them.
4. **Time-location chart**: This is also called a time-chainage chart. Position along a linear route is one axis and time the other; each crew moving along the route is a sloping line.
5. **Clash**: This is two crews' lines crossing on a time-location chart: both would occupy the same place at the same time.

## Worked example 1: the fence as a bar chart
<!-- bite: e07fb559-314c-407a-9473-5b7bd0e41cde -->

**Formula.** Bar for each activity from its ES to its EF ([[planning-and-scheduling/14-critical-path-method-1|lesson 14]]), float line from EF to LF where float exists.

**Knowns:** the fence's earliest times: A $0$–$3$, B $3$–$5$, C $3$–$4$, D $5$–$8$, E $4$–$5$, F $8$–$9$, G $9$–$11$, H $11$–$12$, with C and E holding $3$ days of float each.

**Want:** the bar chart read back — each bar's span and the float lines $=$ ?

## The bar chart (Gantt chart)
<!-- bite: 381d37bb-bfd8-45a8-9b58-6359bb9998be -->

A bar chart lists the activities down the side and draws each one as a horizontal bar on a time axis, from its start to its finish. It is also called a **Gantt chart**, after Henry Gantt, who made it popular around 1910.

Here is the fence at its earliest start times, with the float shown as a thin line after each bar.

![A bar chart of the fence on a 0 to 12 day axis: A 0 to 3, B 3 to 5, C 3 to 4, D 5 to 8, E 4 to 5, F 8 to 9, G 9 to 11 and H 11 to 12; critical bars are orange, and C and E each have a thin float line reaching 3 days past their bar](images/ps-gantt-fence.svg)

## What a bar chart is good and bad at
<!-- bite: d9e4db67-cb67-4a92-8738-f5f4d41753fe -->

The bar chart is the most used of the three, and it has one big weakness.

1. **Strengths**: easy for anyone to read, and good for progress reporting. Shade each bar as work is done and you see at once who is behind.
2. **Weakness**: it shows dependencies poorly. Looking at the bars, you can't tell that F waits for E as well as D. That's why planners build the network first and then draw the bar chart from it.

## Line of balance
<!-- bite: 95569f2a-7982-401c-83b5-c6df254da496 -->

A line-of-balance chart is for **repetitive** work: many identical units, like 20 houses on an estate or 50 identical fences. It plots the **number of units completed** against time, with one line per trade.

![A line-of-balance chart for a 10-house estate: three sloping lines show foundations, walls and roofing each completing houses over time, with walls following foundations and roofing following walls; the gap between the lines is the buffer between trades](images/ps-line-of-balance.svg)

## Reading a line-of-balance chart
<!-- bite: ff850651-fe03-4241-b660-1517f6f2505f -->

Three things on the chart tell you whether the trades are keeping pace.

Read it like this:

1. **The slope of a line** is that trade's rate: houses finished per week. A steep line is a fast crew.
2. **The gap between two lines** is the buffer between trades. If the walls line catches up with the foundations line, the bricklayers are waiting for foundations to be ready.
3. **Balance** means each trade keeps pace with the target rate, so the lines stay roughly parallel and nobody waits.

## Worked example 2: reading rates and finishes off the estate chart
<!-- bite: 86dc65a1-05ca-4c29-8cde-c3724c922504 -->

**Formula.** Finish time for a trade $=$ its start offset $+$ units $/$ rate. A trade's rate is the inverse of its line's slope in weeks per house.

**Knowns:** the $10$-house estate in the picture above: foundations start week $0$ at $1.0$ house/week; walls start week $3$ at $0.8$/week; roofing starts week $8$ at $0.9$/week.

**Want:** each trade's finish week, the bottleneck, and the roofing rate needed to finish by week $18$ $=$ ?

| Trade | Start | Rate | Finish (10 houses) |
|---|---|---|---|
| Foundations | Week $0$ | $1.0$/week | $0 + 10/1.0 = 10$ |
| Walls | Week $3$ | $0.8$/week | $3 + 10/0.8 = 15.5$ |
| Roofing | Week $8$ | $0.9$/week | $8 + 10/0.9 \approx \mathbf{19.1}$ |

The slowest rate is walls at $0.8$/week, but the finish is set by roofing at about week $\mathbf{19.1}$ because it starts last. To finish by week $18$, roofing would need $10/(18 - 8) = 1.0$ house/week. That is the chart's management use: read the slopes, find the trade that sets the finish, and speed *that* rate — not every crew at once.

## Time-location charts
<!-- bite: 712f7336-e10a-422f-8298-b03504582925 -->

A time-location chart (also called a **time-chainage chart**) is for **linear** projects: roads, pipelines, railways, power lines. One axis is the position along the route (in kilometres or chainage); the other is time.

![A time-location chart for a 10 kilometre road: clearing, earthworks and surfacing each appear as a sloping line moving along the route over time; earthworks starts after clearing and surfacing after earthworks, and the lines never cross](images/ps-time-location.svg)

Each crew's work becomes a sloping line as it moves down the road. Its slope is the crew's speed. If two lines **cross**, two crews would be in the same place at the same time: a clash you can see before it happens on site. That is the chart's whole value.

## Worked example 3: finding a clash before it happens
<!-- bite: 22994a59-c4c7-44d1-add5-7bbf73671742 -->

**Formula.** Crew position over time is a line: weeks $=$ start offset $+$ (weeks per km) $\times$ km. A clash is where two crews' lines meet inside the route.

**Knowns:** clearing starts at week $0$, progressing at $0.6$ weeks/km. Earthworks starts at week $1.5$, progressing faster at $0.4$ weeks/km, on a $10$ km road.

**Want:** where and when the lines cross, and whether it is a clash $=$ ?

Meeting point: clearing reaches km $x$ at $0.6x$ weeks; earthworks at $1.5 + 0.4x$ weeks. Setting them equal, $0.6x = 1.5 + 0.4x$, so $0.2x = 1.5$ and $x = \mathbf{7.5}$ **km**, at week $0.6 \times 7.5 = \mathbf{4.5}$. Km $7.5$ lies inside the $10$ km route, so this is a genuine clash: earthworks would catch clearing at kilometre $7.5$ in week $4.5$, weeks before anyone reaches site to discover it. Delay earthworks' start, slow it, or speed clearing — the chart shows the three levers as three changed lines.

## Which chart for which project?
<!-- bite: 9ef887ff-3110-4ea0-ab00-77d9e4d4160f -->

1. **The fence, a factory upgrade, a software release**: varied, one-off activities. Use a **bar chart**, drawn from the network.
2. **An estate of identical houses**: the same steps repeated per unit. Use a **line of balance**.
3. **A road, pipeline or rail line**: crews move along a route. Use a **time-location chart**.

These charts are views of the master schedule. The next lesson looks at that schedule itself, and at the other schedules that are built from it.

## Common pitfalls
<!-- bite: 1bcab936-96a1-41de-92da-cf77be650294 -->

1. **Using a bar chart to work out logic.** It hides dependencies; use the network for that.
2. **Reading a line-of-balance slope as time taken.** The slope is the rate, units per unit time.
3. **Ignoring crossing lines** on a time-location chart. A crossing is a clash.
4. **Reading a line-of-balance slope as a duration.** Slope is weeks per unit (or its inverse, units per week); the finish also needs the start offset (worked example 2).
5. **Omitting float lines on a bar chart.** Without the thin float line, C looks as urgent as B on the fence; with it, the spare three days are visible at a glance.
6. **Choosing the chart by habit.** Repetitive units want line of balance and linear routes want time-location, however familiar the bar chart feels; the wrong chart hides the very pattern that matters.

## Limits: charts show, networks decide
<!-- bite: 467a600d-279f-4965-8ad7-82369f957fe3 -->

- **A bar chart hides logic.** It cannot show that F waits for E as well as D, and it cannot be used to work out the critical path. Draw the network first, then view it as bars.
- **Line of balance assumes repetition.** Identical units at steady rates are its premise; varied work breaks the straight lines the chart depends on.
- **Time-location assumes linear movement.** Crews that jump around a site, or work areas rather than a route, do not draw as single sloping lines, and crossings lose their meaning.

## Check your understanding
<!-- bite: df18d33f-ea9d-465d-9358-b711921fca61 -->

Try each one before you open the answer.

1. <!-- q: mcq id="7b20e4c6" -->
   A contractor is laying 40 km of water pipeline with three crews: trenching, pipe-laying and backfilling. Which chart shows best where the crews will be each week?

   - [ ] A bar chart
   - [ ] A line of balance
   - [x] A time-location chart
   - [ ] A WBS

   <details><summary>Answer</summary>

   A time-location chart: a linear project with crews moving along a route.

   </details>

2. <!-- q: mcq id="f19c3a58" -->
   What is the main weakness of a bar chart?

   - [ ] It is hard to read
   - [x] It shows dependencies between activities poorly
   - [ ] It can't show float
   - [ ] It needs special software

   <details><summary>Answer</summary>

   It doesn't make clear which activity waits for which. Float can be shown with a thin line.

   </details>

3. <!-- q: mcq id="4e8d0b13" -->
   On a line-of-balance chart, the roofing line is catching up with the walls line. What does that mean?

   - [ ] The roofers are slower than the bricklayers
   - [x] The roofers are faster and will soon be waiting for walls to finish
   - [ ] The project is ahead of schedule
   - [ ] Nothing, the lines don't relate

   <details><summary>Answer</summary>

   A steeper line is faster; if it closes the gap, the buffer shrinks and the roofers will soon have no walls to roof.

   </details>

4. <!-- q: sketch id="2c9a6f71" -->
   Draw a bar chart for this project, at earliest start, showing float: K 2 days (no predecessor), L 4 days (after K), M 3 days (after K), N 1 day (after L), O 2 days (after M and N).

   <details><summary>Answer</summary>

   ![A bar chart on a 0 to 9 day axis: K 0 to 2, L 2 to 6, M 2 to 5, N 6 to 7 and O 7 to 9; K, L, N and O are critical, and M has a thin float line from 5 to 7](images/ps-gantt-quiz.svg)

   What to check:
   - K from 0 to 2, then L and M both starting at 2;
   - N from 6 to 7, and O starting at 7, after both M and N;
   - the project ending at day 9;
   - M's float of 2 days shown after its bar, from 5 to 7.

   </details>

## Check your understanding: worked problems
<!-- bite: ad6c102a-e118-474d-acad-522e96b4bb36 -->

Work each one out on paper first, then type or draw your answer.

1. <!-- q: exact id="48289944" answer="15.5" sigfigs="3" -->
   On a line-of-balance chart for identical units, the walls trade starts in week 3 and completes 0.8 houses per week. In which week does it finish the 10th house?

   <details><summary>Answer</summary>

   **Week 15.5**: start $3 + 10/0.8 = 3 + 12.5 = 15.5$. The offset and the rate both count; slope alone is not a finish date.

   </details>

2. <!-- q: sketch id="e3bbb88e" -->
   Draw a time-location chart for a 10 km road: clearing starts at week 0 and progresses at 0.8 weeks per km; earthworks starts at week 2 and progresses at 0.5 weeks per km. Mark where the crews clash, if they do.

   <details><summary>Answer</summary>

   ![A time-location sketch: clearing reaches kilometre 10 at week 8 while earthworks starting at week 2 crosses its line at kilometre 6.67, week 5.33, marked with a red clash point](images/ps-timelocation-sketch.svg)

   What to check:
   - clearing's line from $(0, 0)$ to $(10, 8)$ and earthworks' from $(0, 2)$ to $(10, 7)$;
   - the crossing where $0.8x = 2 + 0.5x$, at km $6.67$, week $5.33$, marked as a clash;
   - axes labelled position (km) across and time (weeks) up.

   </details>

## Before moving on
<!-- bite: 715cc4eb-0799-4165-b60e-a980d842858b -->

You can draw a bar chart and say when a line of balance or time-location chart fits better. **Next:** [[planning-and-scheduling/36-the-master-schedule|36 — The Master Schedule]].

## Related
<!-- bite: 20eee56f-ffa8-4cf6-ae87-23133ca91e26 -->

- Previous: [[planning-and-scheduling/34-project-scoring-models|34 — Project Scoring Models]] — choosing the projects whose schedules these charts draw.
- [[planning-and-scheduling/index|Planning and scheduling map]]

## About this lesson
<!-- bite: ff6766c0-dd5d-4ef7-a93b-3e19d50c5345 -->

**Level:** Beginner to intermediate. **Covers:** bar (Gantt) charts with float, line-of-balance charts and time-location charts, and when to use each, through three read-the-chart worked examples (fence bars, estate rates, a road clash).

**Where it sits:** in part 8 (other planning tools).

**Source:** the author's own SSG 513 study notes, section 8. The slides and past papers don't cover these charts, so the explanations are general knowledge. The estate and road charts are illustrations added for this lesson; all charts come from `scripts/diagrams/planning_scheduling.py`. Brought to standard on 2026-12-13: an everyday picture, a terms list, three asserted chart-reading examples, pitfalls extended from three to six, a limits section, and a worked-problems set (one sketch with its own picture). Existing quiz ids are unchanged.
